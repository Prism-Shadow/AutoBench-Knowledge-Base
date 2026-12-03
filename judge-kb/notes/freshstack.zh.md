---
title: 'FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents'
short_name: FreshStack
year: 2025
authors: Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)
tags:
- Rubric 设计
- 可解性与判分器自检
- Judge 校准与对齐
category: 12-knowledge-retrieval-benchmark
one_liner: 用原子要点降维替代粗粒度相关性判分，结合多样性覆盖指标、三维校准与截止日污染探针评测 RAG。
links:
  paper: https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html
  code: https://github.com/fresh-stack/freshstack
  blog: https://fresh-stack.github.io/
  dataset: https://huggingface.co/datasets/freshstack/queries-oct-2024
---

# FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents

[English](./freshstack.md) | **中文**

> **核心提要**：滑铁卢大学与 Databricks 在 NeurIPS 2025 Datasets & Benchmarks Track 提出的 **FreshStack**，不仅是一套面向 5 个新兴技术领域（LangChain、YOLO v7/v8、Laravel 10/11、Angular 16–18、Godot4，共 672 题、271,842 文档块）的自动化 RAG 造题框架，更在 **复杂长查询的自动判分器（LLM Assessor）设计与校准方法论**上作出了极具示范性的革新。针对 350–500 token 混合代码/报错长问题难以直接做文档级连续相关性打分的痛点，FreshStack 将参考答案拆解为简短客观的原子事实点（**Nuggets**），把评判降维为批量 $n+k$ CoT 二元支撑核验（**Nugget-level Support**），用总计 **\$260–\$275** 取代近 **\$20,000** 人工标注；检索端摒弃单一独立相关性，改用 **`α-nDCG@10`、`Coverage@20`、`Recall@50`**（源码还内置 **`Hole@k`** 监控判断池空洞），端到端生成采用严格要点召回 **`A_strict`**；并由 ML 专家在 60 题样本上完成了 **`(Precision 90.1%, Recall 96.6%, Groundedness 96.4%)` + 支撑精确率（71.7% 相关 + 11.7% 部分相关 / 16.6% 误判）** 的定量校准审计。本文基于 NeurIPS 2025 Camera-Ready 全文与开源评测代码 `metrics.py`、`evaluation.py`、`util.py` 完成一手精读。

---

## 一、研究背景：传统 Cranfield 判分范式在复杂技术 RAG 中的失灵

传统信息检索评测（BEIR、TREC DL、MS MARCO）遵循经典 Cranfield 范式：假设每篇文档与查询的相关性可以**独立逐篇评判**，且查询短小单一（往往只需 1 篇包含答案的文档即可满足）。然而在 FreshStack 所瞄准的真实开发者技术排错场景（平均题干 350–497 tokens，含完整代码段与堆栈报错，横跨 34 个 GitHub 仓库的 2,048-token 代码/文档块）中，旧判分范式会遭遇三重崩溃：

1. **长查询—长代码块直接相关性判分高度歧义**：一篇 2,048-token 的仓库源码文件可能恰好包含解决报错所需的导入路径，却不涉及参数初始化；也可能只给了一个版本迁移示例。要求人类或 LLM Judge 对“500 token 复杂报错帖 vs 2,048 token 源码文件”直接打 0–3 级相关性，标准极难统一、标注一致性暴跌。
2. **传统 `Recall` / `nDCG` 纵容信息冗余**：如果一道题需要 4 个不同事实点（如报错原因、替代类名、导入路径、参数传参），一个检索器在 Top-10 里返回 10 篇都在讲“导入路径”的雷同文档，依然能刷出极高的传统 `nDCG@10`，但喂给下游 LLM 依然答不全问题。
3. **封闭语料可解性失控与静态污染隐形化**：当问题源自真实外部社区而非文档反向生成时，若不做严格的语料内证据闭合校验，测试集就会混入大量“语料里根本找不到答案”的噪声废题；而公开题库一旦跨过新模型的知识截止日期，闭卷记忆就会悄然拉高分数，掩盖检索系统的真实差距。

---

## 二、核心判分与验证架构：Nugget 降维、批量 CoT 与双阶段指标体系

FreshStack 的评测体系打通了**“原子要点抽取（Rubric 生成）→ 批量文档支撑判定 → 可解性门禁过滤 → 多样性检索评测 → 严格 RAG 生成评测”**完整链路：

```text
[Stack Overflow Query + Accepted Answer]
                  │
                  ▼ (GPT-4o, temp=0.1, Grading-Notes Prompt)
     [原子事实点列表 Nuggets: n_1, ..., n_m]  (均值 3.0–3.5 条/题)
                  │
                  ├──► [判断池构建: 4 异构模型融合 × 5 策略 (Inference + Oracle)]
                  │             │
                  │             ▼ (GPT-4o, temp=0.1, 批量 CoT: 单次调用评估 n+k, k≤20)
                  │    [二元 Nugget-Level Support 矩阵 (Yes/No)]
                  │             │
                  │             ├──► [两级可解性过滤门禁]
                  │             │     ① 剔除全题 0 支撑文档 (−11.8%)
                  │             │     ② 剔除含任一 0 支撑 Nugget (−34.2%) → 672 题
                  │             │
                  │             └──► [检索评测指标 (metrics.py)]
                  │                   ├─ α-nDCG@10 (pyndeval, α=0.5 去冗余多样性排序)
                  │                   ├─ Coverage@20 (Top-20 并集覆盖 Nugget 比例)
                  │                   ├─ Recall@50 (pytrec_eval, 支撑≥1 Nugget即正例)
                  │                   └─ Hole@k (源码内建: 监控 Top-k 中未标注文档空洞率)
                  │
                  └──► [端到端 RAG 回答评测 (AutoNuggetizer)]
                        喂入 Top-20 检索上下文生成回答 → 逐 Nugget 三分类
                        (support / partial_support / no_support) → 计算严格召回 A_strict
```

### 2.1 Grading-Notes 风格原子事实拆解与批量 $n+k$ CoT 支撑判分

1. **为什么拆成 Nuggets（Rubric 降维原则）**：借鉴 Pyramid SCU、TREC Nugget 评估与 Databricks 的 **Grading Notes** 提示词方法（Liu et al., 2024），先用 GPT-4o（`temperature=0.1`）把采纳答案拆解成 3–4 条短小、客观、可独立核验的原子事实点。以 Table 9 的 LangChain 案例（Query `78256389`）为例，原本一段包含 6 行修改代码的回答被拆为 5 条极清晰的核验项（报错签名根因、改用 `HuggingFaceEmbeddings`、导入模块路径、模型名参数、传入 `Chroma.from_documents`），把模糊的“整体相关性”彻底转化为客观的是非事实核查：**该文档块是否充分支撑（support）该条 Nugget？**
2. **批量 $n+k$ 联合推理降本提效（§3.5 & §4.2）**：若对每个 `(Nugget, Doc)` 对单独调用 LLM，成本随 $n \times k$ 爆炸。FreshStack 采用 **Chain-of-Thought 联合提示**，单次 GPT-4o 调用同时读入某题的全部 Nuggets 与最多 $k=20$ 篇候选文档块并输出每个文档—要点对的二元判断，把调用复杂度降至 $n+k$。作者在脚注 8 专门做了温度消融，验证 `temperature=0.1` 与 `0.7` 对下游检索排序精度影响完全一致。
3. **70 倍成本账本（§4.2）**：全 5 域 1,149 初始候选查询 × ~50 候选文档/题（57,450 查询—文档对）的 GPT-4o 标注总花费仅 **\$260–\$275**（Nugget 拆解 **\$10–\$15** + 文档支撑判断 **\$250–\$260**），相比人工同等精标（50–60h 拆要点 + 950–1,000h 逐对精读，按 \$20/h 计 **\$19,000–\$20,000**）实现近 **70 倍**降本。

### 2.2 兼顾排序、覆盖与去冗余的检索指标及 RAG 严格召回指标

结合论文 Appendix B 与源码 `freshstack/retrieval/metrics.py`，四项检索指标与一项生成指标各司其职：

1. **`α-nDCG@10`（去冗余多样性排序）**：源自 Clarke et al. (2008)，源码调用 `pyndeval.RelevanceEvaluator`（默认 $\alpha=0.5$，注意 `pyndeval` 上限 $k \le 20$）。将每个 Nugget 视作一个独立 subtopic：每当排名靠前的文档已覆盖某条 Nugget，后续文档再次覆盖同一条 Nugget 时增益按 $(1-\alpha)^r$ 几何衰减，强迫检索器在 Top-10 内把回答所需的**全部不同事实维度**尽早捞齐。
2. **`Coverage@20`（FreshStack 新提出，面向 RAG 上下文窗口）**：直接度量喂给 LLM 的 Top-$k$（默认 $k=20$）文档集合并集能够覆盖该题全部 Nuggets 的平均比例：
   $$\text{Coverage}@k = \frac{1}{|Q|} \sum_{q=1}^{|Q|} \frac{\left|\bigcup_{i=1}^{k} \text{Nuggets}(d_{q_i})\right|}{|\text{Nuggets}(q)|}$$
   它不关心排序内部的细微置换，直接刻画“送进生成器上下文里的 20 篇文档究竟凑齐了几成关键事实”。
3. **`Recall@50`**：只要某篇文档至少支撑 1 条 Nugget 即判定为该题相关文档（`nuggets_to_query_qrels`），通过 `pytrec_eval` 计算 Top-50 传统文档召回率，反映粗排阶段的天花板。
4. **`Hole@k`（开源 `metrics.py` 内建的判断池空洞探针）**：计算待评新模型返回的 Top-$k$ 文档中**完全未出现在已标注池（`annotated_corpus`）里的比例**，用于预警“池外未判正例被默认当负例误杀”的评估偏差。
5. **端到端 RAG 生成指标 `All Strict`（$A_{\text{strict}}$）**：沿用 TREC 2024 RAG Track 的 AutoNuggetizer 框架（Pradeep et al., 2025），将 Top-20 检索结果拼接送入 LLM 生成最终回答，再由 LLM 裁判逐条对 Nuggets 给出三档标签（`support` / `partial_support` / `no_support`），仅严格判定为 `support` 时记 $p_i = 1$（其余记 0）：
   $$A_{\text{strict}} = \frac{\sum_{i} p_i}{|\text{Nuggets}|}$$

---

## 三、Judge 人工校准审计与定量误差解剖（Section 5.2, Table 3）

FreshStack 的一大亮点是没有把 GPT-4o 标注当成黑箱神谕，而是由 ML 研究专家（第一作者）在 LangChain 域随机抽样 **60 道题**执行了两阶段定量校准体检：

### 3.1 阶段一：Nugget（自动 Rubric）质量三维体检

专家通读原始 SO 问题、采纳答案及 GPT-4o 生成的 Nuggets 列表后，逐题回答三个结构化诊断问题：
- **$A$（幻觉检测，Boolean）**：该条 Nugget 是否编造了超出原文答案范围的幻觉内容？
- **$B$（冗余/次要检测，Boolean）**：该条 Nugget 的信息是否过于琐碎或与其他条目重复？
- **$C$（漏缺计数，Integer）**：还需补充多少条额外 Nugget 才能覆盖答案的全部核心要点？

据此定义并测得三维 Rubric 质量指标：

$$P = \frac{|\text{Nuggets}| - \sum B}{|\text{Nuggets}|} = \mathbf{90.1\%}, \quad R = \frac{|\text{Nuggets}| - \sum B}{|\text{Nuggets}| - \sum B + C} = \mathbf{96.6\%}, \quad G = \frac{|\text{Nuggets}| - \sum A}{|\text{Nuggets}|} = \mathbf{96.4\%}$$

- **关键误差规律（末尾位置退化现象）**：GPT-4o 生成的原子要点在忠实度（仅 3.6% 幻觉）与完整性（仅 3.4% 遗漏）上极高；主要失误集中在 **9.9% 的冗余/次要条目（Precision 误差）**，且作者发现了极具工程指导意义的**位置偏置——近 50% 的冗余误差恰好出现在排在最后一条的 Nugget**（其余出现在第 1 或第 2 条），说明 LLM 在列举要点末尾有“凑数填充次要废话”的倾向。

### 3.2 阶段二：Nugget-Document 支撑判分精确率体检

因全量复核负例成本过高，专家对每题随机抽取 1 篇被 GPT-4o 标为正例的文档（共 60 个 Nugget—Document 对），按三档人工复核：

| 专家人工复核档位 | 占比 | 判分误差归因解析（Section 5.2.2） |
| :--- | :---: | :--- |
| **Relevant（完全相关支撑）** | **71.7%** | 准确命中核心证据 |
| **Partially Relevant（部分相关）** | **11.7%** | 文档覆盖了 Nugget 的部分要件，合计有效相关率达 **83.4%** |
| **Non-Relevant（假阳性误判）** | **16.6%** | 三大主因：① 文档仅覆盖长 Nugget 的一小部分却被判 `Yes`；② Nugget 自身表述存在措辞歧义；③ **字面接地但无答题语义相关性**（文档碰巧出现相同 API 名或关键词，但上下文并不能回答该排错问题） |

---

## 四、关键实验洞察：判断池偏差、重排器退化与时间污染探针

FreshStack 的评测实验不仅给 20+ 款检索与生成模型排了座次，还揭示了四个直接关乎 Judge 与评测设计的实证现象：

1. **判断池构成决定评测天花板与无偏性（Table 2）**：
   - Oracle 池（SO Nuggets + 4 模型融合）在 4/5 域遥遥领先于任何纯问题 Inference 池（`Coverage@20` 达 `0.814–0.888`）；
   - **单一架构建池必然产生家族偏置**：在 Oracle Nuggets 单模型对比中，传统词法 **BM25 在全部 5/5 域的 `α-nDCG@10` 上均击败所有神经稠密模型**（LangChain 0.467 vs BGE 0.308 / E5 0.323 / Voyage 0.419），说明如果只用稠密编码器建判断池，会系统性漏判大量依赖精确代码符号与报错字面匹配的正例文档。
2. **神经 Reranker 的语言/强一阶失效边界（Table 4）**：
   - 用 16K 上下文的 **Voyage `rerank-2`** 重排 Top-100：当一阶检索较弱（BM25）时，重排在全部 5 域均显著涨点；但叠加于强稠密检索器（BGE-Gemma2、Voyage-large-2）及 4 模型融合之上时，虽在 Python 主导的 LangChain、YOLO、Godot4 涨点，却在 **Laravel（PHP）与 Angular（TypeScript）两域全面倒退**（Fusion `αN@10` 分别从 `0.426 → 0.319` 与 `0.385 → 0.318`，`C@20` 从 `0.748 → 0.671` 与 `0.719 → 0.641`）。这验证了强首阶段检索下商用重排器存在跨语言分布脆弱性。
3. **代码专用小模型未必胜过通用强底座（Appendix Table 7）**：
   - 后续评测 17 款新模型发现，大规模通用底座微调的 **Qwen3-Embedding-8B** 表现一骑绝尘（在 YOLO 与 Godot4 甚至反超 4 模型融合），而窄域代码对比模型 **`CodeRankEmbed`** 在 5 域全部垫底（`αN@10` 仅 `0.075–0.146`）。
4. **用闭卷跨代对比充当“时间窗口污染探针”（Table 5）**：
   - FreshStack 全部问题产生于 `2023.01–2024.06`。评测发现知识截止于 `2024.06` 的 **GPT-4.1**（甚至轻量版 `GPT-4.1-mini`）在**不提供任何检索上下文的闭卷设定下**，$A_{\text{strict}}$ 在全部 5 域全面跃升超越截止于 `2023.10` 的 **GPT-4o**（例如 YOLO `0.663/0.647` vs `0.591`，Laravel `0.646/0.621` vs `0.574`，Godot4 `0.616/0.573` vs `0.518`）。这一清晰信号量化了静态公开题库被时间窗口吞噬的速率。

**当前评测体系的已知局限**：
- 人工校准仅限于 LangChain 单域、60 题、第一作者 1 人复核，且未评估支撑判断的**假阴性率（Recall / 漏判率）**；
- 开源 `metrics.py` 中 `hole()` 实现将 `annotated_corpus` 取了全测试集查询的并集而非单查询已判集（实际应用时应修正为 per-query 判断池监控）；
- 端到端 RAG 评测仅覆盖了基于 Nugget 的召回率 $A_{\text{strict}}$，尚未纳入**幻觉/冗余惩罚、引用归因精确度（Citation Support）与修复代码可执行性验证**。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 用“Grading-Notes 原子事实降维 + 批量 $n+k$ CoT”改造长文本/复杂题 Rubric 判分

当被评任务输入长达数百 tokens 且包含多重子诉求（代码排错 + 迁移配置 + 约束说明）时，直接要求 LLM Judge 对“整题—整文档”或“整题—长回答”打 1–5 分 Likert 分数，极易陷入尺度漂移与标准模糊。FreshStack 验证了一条高性价比的标准解法：**先把参考解拆成 3–5 条简短、原子、无歧义的 Grading-Notes 事实清单（Nuggets），再将评判降维为二元/三档事实支撑核验（`support` / `partial_support` / `no_support`），并在单次 CoT 调用中联合评估全部要点与多个候选片段（$n+k$ 降本）**。**避坑警示**：必须强制约束每条 Nugget 本身足够“原子”（仅含单一可检验断言），因为 FreshStack 的人工误差解剖明确显示，“单条 Nugget 塞入复合长句导致文档只覆盖一半”是 16.6% 支撑误判的首要根源。

### 5.2 用 `(Precision, Recall, Groundedness)` 三指标体检自动 Rubric，并重点修剪“末尾凑数项”

很多团队用 GPT-4o / Claude 自动生成 Rubric 检查项后就直接投入评测，却从不检验 Rubric 本身的质量。FreshStack §5.2.1 给出了一套极轻量（60 题即可跑出高置信诊断）的 **Rubric 自动生成器三维体检公式**：逐项检查 $A$（是否幻觉编造）、$B$（是否冗余/次要）与 $C$（漏掉几条核心点），算出 `(P, R, G)`。更关键的是它暴露出的**“末尾位置冗余规律（近 50% Precision 错误落在最后一条 Nugget）”**——我们在搭建自己的自动 Rubric 流水线时，应专门增加一道**“去重剪枝 + 重要性二次自检（尤其审视末尾条目是否属废话补充）”**的反思步骤，在几乎不增加成本的前提下把 Rubric Precision 从 90% 推向 95%+。

### 5.3 在检索与证据收集评测中，用“多样性 + 覆盖率 + 池空洞率”替代单一相关性

面向 Agentic RAG 或深度研究系统（对照同库 [BrowseComp-Plus](./browsecomp-plus.zh.md) 与 [DeepSearchQA](./deepsearchqa.zh.md)），检索层的核心使命不是“返回 10 篇彼此雷同的相关文章”，而是“在有限上下文预算内凑齐拼图的所有关键碎片”。因此 Judge 指标面板必须成套部署三类互补信号：① **`α-nDCG@k`** 惩罚冗余堆砌；② **`Coverage@k`** 直接衡量 Top-$k$ 上下文拼图完整度；③ **`Hole@k`**（修正为 per-query 已判文档集）持续监测判断池老化——一旦某款新检索器（例如 Qwen3-8B 或多向量 ColBERT）在 Top-10 中的 `Hole@10` 超过警戒线（如 >15%），就必须触发增量补标，绝不能把池外新发现的优质文档静默判 0 分。

### 5.4 防范“字面接地假阳性”与单人单域校准盲区

FreshStack 人工审计揭示的 16.6% 假阳性中，最隐蔽的一类是**“字面接地但无答题语义相关性”**（文档碰巧包含与 Nugget 相同的函数名和参数，但处于完全无关的业务上下文，不构成有效解答）。我们在设计 RAG Support Judge Prompt 时，绝不能只问“文档是否包含 Nugget 的信息”，而必须把**原始问题摘要/报错语境一并作为条件注入**，要求 Judge 在 CoT 中先验证“该文档片段针对原问题是否构成有效可迁移证据”，再输出 `support` 判定；同时，人工校准必须覆盖**至少 2 名独立评审员（报告 Cohen's $\kappa$ / Krippendorff's $\alpha$）**，跨不同子域（如 Python vs PHP/TS）抽检，并同时抽查一部分被判 `No` 的负例以量化**假阴性率（漏杀率）**。

### 5.5 将“知识截止日闭卷跃升探针”与“激进全要点可解门禁”纳入基准健康度审计

FreshStack 提供了两枚极实用的基准治理工具：
1. **闭卷知识截止日探针**：在每轮新基准发布与后续年度体检时，固定对比两个不同知识截止日期同家族模型（如 `GPT-4o Oct-2023` vs `GPT-4.1 Jun-2024`）的**纯闭卷得分差 $\Delta_{\text{closed}}$**。一旦观测到闭卷分数跨越发布时间窗显著跳升，即自动触发“污染预警”，提醒团队用低成本流水线刷新题目或淘汰旧域；
2. **全要点可解门禁**：对任何封闭语料检索/RAG 基准，在发布前执行“是否每条必需评分要点在语料库内至少存在 1 份可验证正例证据”的自动扫描，彻底清除因隐性外部知识依赖导致的“不可解假负例题”。**适用边界**：在端到端 RAG 生成评测中，切忌只停留在 `A_strict` 召回率——一旦仅奖召回不罚冗余与编造，长篇大论“撒网式作答”就能刷高分；因此正式 Judge 必须把 **`A_strict`（要点召回）与 Citation Precision（引用精确率）/ Hallucination Penalty（幻觉扣分）** 成对绑定。

---

## 六、原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 4，FreshStack）
- 正式论文（NeurIPS 2025 Datasets & Benchmarks Track Camera-Ready PDF 全文一手精读）：<https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html>（预印本：`arXiv:2504.13128`）
- 项目主页与实时榜单：<https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- 开源代码库（含 `metrics.py`、`evaluation.py`、`util.py`、`data_loader.py` 源码审计）：<https://github.com/fresh-stack/freshstack>
- HuggingFace 官方数据集：<https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024>
- 相关同库工作对比：[BrowseComp-Plus](./browsecomp-plus.zh.md) · [DeepSearchQA](./deepsearchqa.zh.md) · [ViDoRe v3](./vidore-v3.zh.md)
