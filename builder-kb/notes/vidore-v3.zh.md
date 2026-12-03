---
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors: António Loison, Quentin Macé, Antoine Edy, Victor Xing, Tom Balough, Gabriel Moreira, Bo Liu, Manuel Faysse, Céline Hudelot, Gautier Viaud (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
tags:
- 检索语料构建
- 难度与抗饱和
- 真值与参考解
category: 12-knowledge-retrieval-benchmark
one_liner: 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛闭环。
links:
  paper: https://aclanthology.org/2026.acl-long.755/
  code: https://github.com/illuin-tech/vidore-benchmark
  blog: https://huggingface.co/blog/QuentinJG/introducing-vidore-v3
  dataset: https://huggingface.co/collections/vidore/vidore-benchmark-v3
---

# ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios

[English](./vidore-v3.md) | **中文**

> **核心提要**：**ViDoRe V3**（ACL 2026 Long Papers，Illuin Technology × NVIDIA × CentraleSupélec）是面向企业级视觉富文档的全链路多模态 RAG 基准，投入 **12,000 人工标注小时**（76 名具备专业背景的母语标注员 + 13 名资深质控审核员）与 **3,000 NVIDIA H100 GPU 小时**，构建覆盖 **10 个专业文档语料库（8 公开 + 2 私有防污染盲测集）**、**26,000 页 PDF/页面图像/Markdown 文本三形态文档**、**3,099 条人工核验查询（全部翻译至英/法/西/德/意/葡 6 种西欧语言）**的大规模测试床。在数据集构造（Builder）层面，论文最核心的四项工程创新是：(1) **“盲上下文摘要出题”消除抽取偏置**——利用 Docling 解析 + `Qwen3-235B` 章节摘要 + `UMAP/HDBSCAN` 聚类合成单节/跨节摘要，让人工与合成管线在“看不到原页”的条件下按 **7 题型 × 3 句式**双正交采样出题，实证将单页直出题虚高的 NDCG@10（0.726）压回真实检索难度（人工盲出 0.565、合成盲出 0.521）；(2) **“召回优先 VLM 预筛 + 分布漂移审计 + 分级多重人工复审”漏斗**——宁选 98% Recall / 32% Precision 的 `Qwen2.5-VL-32B` 而弃 78% Recall 的 `Gemini-2.5-Flash`，并验证筛选前后题型/句式/模态分布无系统性扭曲；(3) **多标注员答案的证据锚定 VLM 择优融合**（经 GPT-5.2 抽检 86.3% 与至少一名专家完全信息等价）；(4) **80/20 公开+私有盲测双轨发布**与商用许可开源。评测揭示，视觉多向量检索优于同量级文本检索（ColEmbed-3B-v2 59.8 vs Qwen3-8B 51.0），但文本重排器反超全场（+13.2 → 63.6 vs 视觉重排 +0.2），多页分散与混合模态仍是硬瓶颈，而端到端页内边界框定位（模型 0.065–0.089 vs 人类上限 0.602）存在断崖式代差。

---

## 一、研究动机与现有 RAG 基准的三大割裂

企业生产环境中的检索增强生成（RAG）面对的并不是学术界最常见的纯文本维基段落，而是同时交织了以下三重复杂性的视觉富文档（Visually Rich Documents）：

1. **视觉布局与非文本事实耦合**：美军航维技术手册中的工程示意图、美国大行 10-K 年报中的嵌套财务报表、FDA 监管幻灯片中的临床曲线图，经传统 OCR/Markdown 切块管线解析后极易丢失视觉拓扑与图文对应关系。
2. **多页非抽取式信息需求**：真实用户提问并不局限于带问号的单一事实抽取，还包括关键词短语、分析型指令，且大量需要跨章节甚至跨文档的开放式综合、实体对比、多跳推理、数值衍生计算与全量枚举。
3. **可审计的页内视觉溯源（Visual Grounding）**：在金融、医药、航空维护等高风险场景中，只给出模糊的“参考第 14 页”远远不够，系统必须把答案论断精确锚定到页面上的像素级区域（Bounding Box）以供人工核查与防幻觉。

然而，既有基准呈现严重碎片化：早期视觉文档理解基准（DocVQA、InfographicVQA、CharXiv）仅限单页阅读，回避了大规模语料检索；近期视觉检索基准（ViDoRe V1/V2、Jina-VDR）只评检索不评生成与溯源；部分端到端多模态基准（M3DocRAG、ViDoSeek、REAL-MM-RAG）仍严重偏向简单抽取式短答，而同期 UniDocBench 依赖知识图谱合成、仅限英文且将定位框限定在预先解析的文档块而非自由区域。**ViDoRe V3** 因此定位为**管线无关（pipeline-agnostic）、商用许可、覆盖检索-生成-视觉定位全链路**的人工精标多模态 RAG 基准，每份文档同步提供 **PDF 原件、页面图像与文本转录**三种模态输入。

---

## 二、语料精选与三阶段 Human-in-the-Loop 数据构造流水线（Builder 核心拆解）

ViDoRe V3 投入 12,000 人工小时构建了全流程可审计的造题与标注引擎，其端到端数据构造流程如下：

```text
[Stage 1 · 10 大专业开放许可语料精选（26,000 页，PDF + 图像 + 文本三形态）]
  ├── 公开 8 域（2,419 条原语种查询）：Finance-EN, CS, Pharma, HR, Industrial, Physics-FR, Finance-FR, Energy-FR
  └── 私有盲测 2 域（680 条原语种查询）：Nuclear, Telecom（交 MTEB 团队托管评测，严防过拟合与污染）
            │
            ▼
[Stage 2 · 异构上下文准备 + 三路混合出题（7 Query Types × 3 Query Formats）]
  Docling PDF 解析（含图注）──▶ Qwen3-235B 章节摘要 ──▶ Qwen3-Emb-0.6B + UMAP + HDBSCAN 聚类
       │                                                       │
       │                                              每簇随机抽 2–3 节合成【跨章节摘要】
       │                                              严格平衡：单节 vs 跨节 & 文本/图像/表格模态
       ├── 路径 A（SDG+Summary）：NeMo Data Designer + Qwen3-235B 随机采样题型/句式/长度/难度
       │                          → 同模型 4 维自筛 → 50% 改写降词面重合（检索难度 0.521）
       ├── 路径 B（Human+Summary）：人类专家【仅看摘要、屏蔽原页】写 1 规定题 + 1 自选题（检索难度 0.565）
       └── 路径 C（Human+Image）：人类专家看原生 PDF 页写细粒度图表/数值锚定题（检索难度 0.726）
            │
            ▼
[Stage 3 · 高召回 VLM 预筛 → 分级多重人工标注 → VLM 答案融合 → 6 语种跨语言扩展]
  1) Qwen2.5-VL-32B-Instruct 逐页预筛（选 98% Recall 筛子而非 78% Recall 的 Gemini-Flash）
     → 凡命中 >30 页的过宽查询直接剔除 → 分布漂移审计确认未扭曲题型/模态分布
  2) 76 名领域专家 + 13 名资深质控（每域数百题 100% QC Pilot 校准）分级复审：
     - 抽取题：≥1 标注员 + 1 审核员；复杂非抽取题：≥2 标注员 + 1 审核员
     - 同步标注：页面三分级相关性（0/1/2）+ 自由像素级 Bounding Box + 7 类模态标签 + 参考答案
     - 保留准则：获“1 标 + 1 审”或“≥2 标”方记为相关页（Gwet's AC2 = 0.760）
  3) Qwen2.5-VL-32B 锚定相关页图像将多位标注员答案融合为单一金标准答案（GPT-5.2 抽检 86.3% 精确保真）
  4) 保留英/法源文档不变，Qwen3-235B 将全部 3,099 条查询翻译为 6 种西欧语言（保持专有缩写不变）
```

### 2.1 10 大专业语料库构成与 80/20 公开/私有防污染切分（Table 6）

作者人工甄选了 7 个英文语料与 3 个法文语料，全部来自政府机构、开源教材与上市公司公开许可文档，无个人隐私（GDPR 合规）并以商用友好许可发布：

| 语料名称 | 领域 | 语种 | 文档数 | 页数 | 原语种查询数 | 典型文档来源与核心视觉形态 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| U.S. Public Company Annual Reports | Finance-EN | en | 6 | 2,942 | 309 | 美国 6 大金融机构 2024 财年 10-K 年报（复杂财务报表、文本） |
| Computer Science Textbooks | CS / Education | en | 2 | 1,360 | 215 | OpenStax 开源同行评审计算机/Python/数据科学教材 |
| FDA Reports | Pharmaceuticals | en | 52 | 2,313 | 364 | 2016–2023 年 FDA 监管演示幻灯片与 Springer 专业书籍 |
| HR Reports from EU | HR | en | 14 | 1,110 | 318 | 欧盟委员会劳工市场、社会发展与就业政策报告 |
| USAF Technical Orders | Industrial Maint. | en | 27 | 5,244 | 283 | 美国空军 2025 修订版飞机维护、安全与物料处理技术手册 |
| French Physics Lectures | Physics | fr | 42 | 1,674 | 302 | 现代物理与复杂性科学法语教学幻灯片 |
| French Public Company Annual Reports | Finance-FR | fr | 5 | 2,384 | 320 | Dior/Hermès/Kering/L'Oréal/LVMH 2023–2024 年报 |
| French Governmental Energy Reports | Energy | fr | 42 | 2,229 | 308 | 法国公共机构能源、经济与环境报告及幻灯片 |
| **Nuclear & Telecom（私有盲测集）** | 核能 / 通信 | en | 私有 | ~6,744 | 680 | **留存 20% 领域交 MTEB 团队托管盲测，严防过拟合与数据污染** |

### 2.2 双正交查询分类体系与“盲上下文摘要出题”机制（§3.2 & Table 5）

为彻底打破传统 RAG 基准“清一色问句 + 单点抽取”的同质化陷阱，ViDoRe V3 建立了 **7 类信息需求（Query Type）× 3 类句法格式（Query Format）**的双正交分类矩阵：

- **7 类 Query Type**：`Open-ended`（开放式解释综合）、`Extractive`（特定事实抽取）、`Compare-Contrast`（多实体/多数据对比）、`Boolean`（需多步推理的是非题）、`Numerical`（需衍生计算的定量值，而非直接照抄数字）、`Multi-hop`（跨章节/跨来源集成推理）、`Enumerative`（列举满足共同属性的全部实例）。
- **3 类 Query Format**：`Question`（完整疑问句）、`Keyword`（无动词检索关键词片段，如 `"female employment rate European Union 2023"`）、`Instruction`（任务指令，如 `"Identify the use case of a drill point gauge."`）。

**最具洞见的造题机制在于根治“抽取式偏置（Extractive Bias）”**：当人类标注员直接盯着某一页 PDF 出题时，天然会照着眼前的词句和表格提出词汇重合极高的简单抽取题。为此，作者复刻并升级了 ViDoRe V2 的摘要聚类流水线：
1. 先用 **Docling** 提取 PDF 文本并附带图像描述，交由 `Qwen3-235B-Instruct` 为每个文档章节生成摘要；
2. 用 `Qwen3-Embedding-0.6B` 编码摘要，经 **UMAP 降维 + HDBSCAN 聚类**将语义相近章节聚成簇，在簇内随机抽 2–3 个章节合成**跨章节摘要（cross-section summaries）**；
3. 从单节摘要与跨节摘要池中严格平衡抽样，并依据 Docling 元素分类强制均衡 **文本 / 图像 / 表格** 三种模态占比；
4. 将生成的摘要分别喂给两条**盲上下文（Blind Contextual）**出题管道：
   - **合成盲上下文（`SDG+Summary`）**：在 NVIDIA **NeMo Data Designer** 中由 `Qwen3-235B` 随机采样 `query_type / query_format / difficulty / length / reasoning_type / answerability`，明确禁止查询中提及“该页/该表/该图”（Figure 20）；随后由同一模型按 4 项标准（信息丰富度、领域相关性、清晰度、题型/格式遵循度）自筛，并对 **50%** 的通过查询做二次改写以进一步压低词面重合；
   - **人工盲上下文（`Human+Summary`）**：让人类标注员只读摘要、完全看不到原页（模拟现实中不知原文措辞的真实检索用户），同时撰写 1 条指定类型/格式的查询与 1 条自选最适配查询；
   - **人工原页补充（`Human+Image`）**：另保留一路直接看 PDF 原页的标注员出题，专门锚定摘要难以覆盖的细粒度图表与数值细节。

**实证验证（Table 14）**：用最强检索器 `ColEmbed-3B-v2` 按出题来源拆分测试，结果极具说服力：

| 出题来源 | Boolean | Compare-Contrast | Open-Ended | Extractive | Enumerative | Numerical | Multi-Hop | **Mean NDCG@10** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`SDG+Summary`（合成盲上下文）** | 0.615 | 0.573 | 0.447 | 0.568 | 0.449 | 0.592 | 0.398 | **0.521** |
| **`Human+Summary`（人工盲上下文）** | 0.692 | 0.514 | 0.459 | 0.623 | 0.559 | 0.659 | 0.378 | **0.565** |
| **`Human+Image`（人工直视原页）** | 0.801 | 0.743 | 0.657 | 0.743 | 0.697 | 0.732 | 0.688 | **0.726** |

数据清晰证明两点：(1) 直接看原页出题（`Human+Image`，0.726）比盲上下文出题虚高 **+16.1 到 +20.5 个百分点**，哪怕同样标为 `Multi-Hop`，直视原页高达 0.688 而盲出仅 0.378–0.398；(2) `SDG+Summary`（0.521）与 `Human+Summary`（0.565）均值仅差 **0.044**，证明精心设计的盲上下文合成流水线**没有引入简单化偏置**，能与人类专家盲出题达到同等甚至略高的检索难度！

### 2.3 高召回 VLM 预筛漏斗、分布漂移审计与分级人工标注（§3.3 & Appendix C/G）

面对 26,000 页语料与数千查询，全量人工穷举查询-页面对（约数千万对）在算力与人力上均不可行。ViDoRe V3 采用了**“召回优先 VLM 初筛 + 人类专家终审”**的严谨人机协作漏斗：

1. **为什么选 32% 精确率的模型而弃 81% 精确率的模型（Table 16）**：作者先在 ViDoRe v2 的 697 个人工标注查询-页面对（103 正例 / 594 负例）上对比预筛模型：
   - `Gemini-2.5-Flash`：Precision 高达 **81%**，但 Recall 仅 **78%**（意味着会永久丢失 ~22% 真实相关页）；
   - `Qwen2.5-VL-32B-Instruct`：Precision 仅 **32%**，但 **Recall 高达 98%**！
   因为后续全部候选页都将由人类终审剔除假阳性，初筛阶段的唯一第一性目标是**不漏真阳性（High-Recall Sieve）**，故果断选用 `Qwen2.5-VL-32B-Instruct`（Figure 21 Prompt 输出 `fully answerable / partially answerable / unanswerable`），并直接淘汰命中超过 **30 页**的过宽泛查询。
2. **筛选前后分布漂移审计（Tables 17–19）**：为防 VLM 预筛悄悄把困难视觉页或复杂题型滤掉，作者对比了过滤前后的全量分布：
   - **题型分布（Table 17）**：除 `Open-Ended` 从 30.33% 合理降至 24.93%（$-5.41\%$，反映剔除了过于笼统无解的宽泛题）外，其余 6 类变化全部 $|\Delta| \le 3\%$（如 `Multi-Hop` 8.27% → 8.06%，几乎零损）；
   - **句式分布（Table 18）**：`Instruction` $-0.83\%$、`Keyword` $-2.49\%$、`Question` $+3.32\%$；
   - **模态分布（Table 19）**：相关页中文本 55.52%（原文档 54.10%）、表格 21.20%（原文档 15.81%）、图形元素 23.28%（原文档 30.09%，略降源于去除无语义的装饰性 Logo），证明复杂视觉内容未遭系统性排斥。
3. **专家准入、Pilot 校准与分级多重标注（Appendix C）**：76 名标注员全部具备对应领域本科及以上学历、行业从业经验、母语级语言能力及 RAG/VQA 标注背景；13 名资深专家负责质控；每个领域正式开工前均跑**数百题 100% 质控 Pilot**，反复打磨指南并标定一致率与工时基线。正式标注按题型分层投入人力：
   - 简单抽取题：`≥1 名标注员 + 1 名审核员`；
   - 复杂非抽取题：`≥2 名标注员 + 1 名审核员`；
   - 页面需获“1 标 + 1 审”或“≥2 标”才保留为相关页（三分级：`0=Not Relevant / 1=Critically Relevant / 2=Fully Relevant`）；同时为每相关页绘制自由边界框并标注 7 类模态（`Text / Table / Chart / Infographic / Image / Mixed / Other`）。
4. **多人工参考答案的 VLM 择优融合（Figure 22）**：不同专家面对同一复杂题往往各有侧重甚至略有疏漏，作者用 `Qwen2.5-VL-32B-Instruct` 结合已标注相关页图像与各位标注员答案，以严格 JSON（含逐条 `answer_correctness`、`reasoning` 与 `reformulated_answer`，严禁引入外部知识）汇总单一金标准答案。用独立裁判 **GPT-5.2** 验证保真度发现，**86.3%** 的融合答案与至少一名标注员的原始回答信息完全等价（说明 VLM 实质上扮演高保真“择优选择器”）；人工抽查剩余 13.7% 分歧案例发现融合版在多数情况下更优（合并了两份残缺回答的互补信息，或修正了单名标注员的可验证事实笔误）。
5. **跨语言扩展**：源文档保持英/法原文不变，用 `Qwen3-235B-Instruct` 将全部 3,099 题翻译成英、法、西、德、意、葡 6 语种（Figure 26 Prompt 强制保留原文格式与专有缩写），形成严格跨语言检索评测。

---

## 三、全链路实验结果与细粒度瓶颈剖析

### 3.1 检索平面：视觉多向量领跑初筛，文本重排器强势反超（Tables 1–2, 9–11）

在 10 域宏平均跨语言检索（NDCG@10，文本检索器输入经 NeMo Retriever 解析的页面 Markdown——作者脚注指出页内切块或附加图像描述均未提升效果，故报告最简页面级管线）中，核心格局如下：

| 检索管线 / 模型 | 架构与模态 | 参数量 | 10 域跨语言 Avg | EN 单语 Avg (7 域) | FR 单语 Avg (3 域) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **ColEmbed-3B-v2** | 视觉 · Late-Interaction 多向量 | 3B | **59.8** | **66.0** | **54.6** |
| Jina-v4 (visual) | 视觉 · 多向量 | 3B | 57.6 | 63.9 | 54.0 |
| ColNomic-7B | 视觉 · 多向量 | 7B | 57.4 | 63.0 | 54.5 |
| ColEmbed-1B | 视觉 · 多向量 | 1B | 55.6 | 64.3 | 52.4 |
| Nomic-7B (visual) | 视觉 · 单向量稠密 | 7B | 49.0 | 57.3 | 49.5 |
| Qwen3-Embedding-8B | 文本 · 单向量稠密 | 8B | 51.0 | 56.6 | 47.9 |
| Jina-v4 (textual) | 文本 · 多向量 | 3B | 50.4 | 56.7 | 50.7 |
| BM25S | 文本 · 稀疏词法 | - | 20.3 | 53.0 | 44.4 |
| **Jina-v4 (text) + `zerank-2`** | 文本检索 + 文本重排 | 3B + Rerank | **63.6 (+13.2)** | — | — |
| Jina-v4 (visual) + `jina-reranker-m0` | 视觉检索 + 视觉重排 | 3B + Rerank | 57.8 (+0.2) | — | — |

数据揭示了四个鲜明工程规律：
1. **同参量级下视觉多向量显著压制文本与单向量模型**：1B 的 `ColEmbed-1B`（55.6）就大幅击败 8B 文本单向量最强 `Qwen3-Embedding-8B`（51.0）；同骨架下 `ColNomic-7B`（57.4）高出单向量 `Nomic-7B`（49.0）足足 +8.4 分。
2. **重排阶段的剧烈模态分化（Table 2）**：给文本管线 `Jina-v4 textual` 叠加强力文本重排器 `zerank-2` 后，10 域均分狂飙 **+13.2** 至 **63.6**（Finance-EN 暴涨 +20.8、CS +17.8、Telecom +15.2），一举反超所有纯视觉检索器；反观视觉重排器 `jina-reranker-m0` 仅带来 **+0.2** 微弱增益，且在 **4 个数据集上倒退**（法语金融暴跌 -6.3、HR -3.5、Energy -2.3、英语金融 -0.1），暴露当前多语言视觉重排器极度滞后。
3. **视觉+文本混合去重并集稳胜单模态（Table 11）**：合并 Jina-v4 视觉 Top-5 与文本 Top-5 去重（平均 7.35 个唯一页面），无序集指标 **F1@10 达 30.2**，在几乎全部 10 个域上稳定超越纯视觉（27.8）与纯文本（25.0）。
4. **跨语言折损**：在 6 种查询语种上，ColEmbed-3B-v2 英语最高（60.8）、德语最低（57.9），跨语言整体比单语低 2–3 个百分点（而词法 BM25S 跨语言从 53.0 直接腰斩至 20.3）。

### 3.2 细粒度失败诊断：题型、模态与跨页分散的独立瓶颈（Figs 5–7, Tables 13 & 15）

论文用严谨的回归与残差分析拆解了 `ColEmbed-3B-v2` 的失败根源：
- **题型与句式阶梯（Figure 5）**：`Boolean`（70.3）> `Numerical`（65.8）> `Extractive`（65.4）> `Compare-contrast`（59.9）> `Enumerative`（59.7）> `Multi-hop`（53.9）> **`Open-ended`（48.1）**；句式上 `Question`（61.7）> `Keyword`（60.1）> **`Instruction`（57.1）**。
- **模态阶梯与加性独立性检验（Table 15 & Figures 13–14）**：`Text`（59.3）> `Chart`（56.3）> `Infographic`（55.2）> `Table`（53.9）> `Other`（50.8）> `Image`（49.3）> **`Mixed` 多模态混合页（45.1，最低）**。鉴于表格在数值题中超额出现 2.15–2.2×、图像在开放题中超额出现，作者拟合了无交互项的加性主效应模型，发现绝大多数残差在 ±5pp 以内（Figure 14），证实**视觉模态难度与题型推理难度近似独立叠加**。
- **跨页分散衰减的分层线性回归（Figure 7 & Table 13）**：随相关页数从 1 页增至 20+ 页，NDCG@10 从 **76.4 断崖跌至 39.0**（1p: 76.4 → 2p: 64.7 → 3p: 60.5 → 4p: 58.7 → 5–9p: 48.5 → 10–19p: 41.2 → 20+p: 39.0）。按 7 种题型分别拟合 OLS 回归 $\text{NDCG@10} = a \cdot P + b + \epsilon$ 发现，除 `Open-ended`（截距最低 0.577、斜率 $-0.0129$）与 `Enumerative`（截距 0.669、斜率 $-0.0172$）受固有综合难度主导外，其余 5 类题型斜率惊人一致地稳定在 **$a \approx -0.024/\text{页}$**（Boolean -0.0239、Numerical -0.0255、Extractive -0.0230、Compare-contrast -0.0247、Multi-hop -0.0237），证明**跨页分散证据聚合本身是一个独立于题型的结构性瓶颈**。

### 3.3 端到端生成与视觉溯源定位结果概览（Tables 3–4, 20–22）

1. **6 模型闭卷难易分层与端到端生成（Table 3 & Table 22）**：用 6 款闭卷 LLM 无文档作答，任意一款答对即划为 `Easy`（占 **48.6%**，CS 高达 86.5%、Physics 86.4%），全灭才划为 `Hard`（Finance-FR 70.0%、Finance-EN 68.3%、Energy 67.5% 均为 Hard）。在 Hard 子集上，固定 Gemini 3 Pro 生成器时：**图像上下文显著优于文本**（Oracle 图像 **64.7%** vs 文本 62.3%；ColEmbed-3B-v2 图像 **54.5%** vs 文本 51.7%）；**混合检索管线**（Top-5 文本 + Top-5 图像）拿下非 Oracle 最高分 **54.7%**，但距图像 Oracle 仍有 **10.0 个百分点**的检索提升空间。同时 `GPT-5.2` 在 Easy 占优（78.1% vs Gemini 3 Pro 74.1%）而在 Hard 略输（54.1% vs 54.5%），充分显现领域专业知识集与通用教材集在抗记忆性上的天壤之别。
2. **视觉边界框溯源断崖落后（Tables 4, 20–21）**：要求模型以内联 XML `<bboxes image="N">...</bboxes>` 输出页内证据框，采用区域合并 Best-Match F1 评估。人类标注员间一致率上限为 **F1 = 0.602（IoU = 0.497）**，而前沿 VLM `Qwen3-VL-30B-A3B` 仅 **0.089**、`Gemini 3 Pro` 仅 **0.065**；即便在人类高一致子集（两两 IoU $\ge 0.7$）上也仅 0.311 与 0.208。页级对齐表（Table 4）显示 **26%–27%** 人类标框页被模型彻底漏标，且定性分析（Appendix J）暴露 Gemini 3 Pro 频发 **页码错位 1 页（off-by-one）** 且画框过细、Qwen3-VL 倾向画整段大框。

---

## 四、局限边界与构建成本反思

1. **语种与文字系统覆盖局限**：尽管查询扩展至 6 语种，但源文档仅限英语（7 域）与法语（3 域），全部 6 语种均属高资源西欧拉丁语系，尚未覆盖中文、日文、阿拉伯文等非拉丁脚本与多方向排版文档。
2. **文档形态分布偏置**：语料全部来自规范排版的长篇公开 PDF（上市公司年报、教材、政府报告、军工技术手册），未包含企业私域高频出现的短文本与高噪声文档（邮件往来、客服工单、手写扫描件、低清晰度手机拍照件）。
3. **构建门槛与标注主观性**：12,000 人工小时 + 3,000 H100 小时（~200 kg $\text{CO}_2\text{e}$）的资源消耗使学术界极难全量复刻；且开放式多跳题与自由边界框存在客观主观性（人类两两 IoU 均值仅 0.50），需要借助多标注员最佳实践而非唯一标准框来消化粒度分歧。

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 用“盲上下文聚类摘要出题”根治直视原文导致的抽取式偏置

- **论文锚点**：Table 14 给出极为震撼的实证——当标注员直视原始 PDF 页面出题（`Human+Image`）时，检索器得分虚高达 **0.726**；而把原文解析、聚类并合成单节/跨节摘要后，在**屏蔽原始页面**条件下让人工（`Human+Summary`）或 LLM（`SDG+Summary`）按“7 题型 × 3 句式”出题，检索难度瞬间下探至 **0.565 / 0.521**，且合成盲出与人工盲出差距仅 0.044。
- **落地做法**：我们在构建任何知识检索、文档 RAG、代码库问答或数据库分析基准时，**绝不可直接把原始文档页/源码文件喂给标注员或造题 LLM 就地出题**。标准造题配方应改为：
  1. 先对语料做结构化解析与单元摘要，并用语义嵌入 + 密度聚类（UMAP + HDBSCAN）将跨文档相似主题聚簇；
  2. 合成**单单元摘要 + 跨单元（2–3 源）联合摘要**，强制按 1:1 比例配平单源与多源任务，并显式平衡内容模态；
  3. 在出题 Prompt 中硬性禁止指代词（禁提“文中/表中/图中/该文档”），同时随机正交采样“信息需求类型 × 表面句式（疑问/关键词/指令）”，并对 50% 合成题做二次改写降词面重合；
  4. 仅保留少量（如 20%–30%）`Human+Raw` 通道专门补齐细粒度数值/图表锚定题。
- **适用边界与避坑**：盲上下文摘要出题容易产生“看似合理但语料中实际找不到完整证据”的不可回答题或过泛开放题（正如 ViDoRe V3 过滤阶段淘汰了 >30 页命中的题与 -5.4% 过泛开放题），因此**必须**与下游的高召回回溯检验和“可答性拒答标签（unanswerable）”配对使用，切勿跳过回溯直接入库。

### 5.2 构建“召回优先模型筛子（98% Recall）+ 分布漂移审计 + 人类终审”的大规模标注漏斗

- **论文锚点**：在 26,000 页语料里，ViDoRe V3 拒绝了精确率高达 81% 但召回只有 78% 的 `Gemini-2.5-Flash`，反而选择了精确率仅 32% 但召回高达 **98%** 的 `Qwen2.5-VL-32B-Instruct` 做初筛，并专门出具 Tables 17–19 证明预筛没有悄悄剔除复杂题型或视觉图表页。
- **落地做法**：大规模造题遇到“候选证据空间太大、无法全量人工穷举”时，选用初筛模型的黄金法则与常规部署完全相反——**以 Recall@Threshold（目标 $\ge 95\%$）而非 Precision 或 F1 为第一选型指标**，先在小规模全标注金标验证集（如 500–1,000 对）上实测多款候选模型的 Precision-Recall 曲线；选定高召回筛子后，必须加跑一道**筛选前后分布漂移审计（题型分布 $\Delta$、格式分布 $\Delta$、模态/难度分布 $\Delta$）**，确保没有把最难的样本在初筛阶段误杀。
- **适用边界与避坑**：32% 精确率意味着人工审核员约 2/3 的浏览页最终是负例，会抬高标注工时（也是本项目耗费 12,000 小时的主因之一）；实操中应结合**单题最大候选页数硬上限**（如 ViDoRe V3 的 `>30 页即判过宽弃题`）与按难度分级投放审核人力（简单抽取题 1 标+1 审，复杂多跳题 2 标+1 审），将昂贵专家工时精准聚焦到高价值难题上。

### 5.3 用“闭卷参数记忆体检”指导语料选型，避开教材类通用知识陷阱

- **论文锚点**：Table 22 揭示了不同专业领域语料的惊人抗记忆分化——开源教科书与高校讲义类的 `Computer Science`（86.5% Easy）和 `Physics`（86.4% Easy）绝大部分题不需要检索就能被前沿 LLM 凭参数记忆答出；而细分实务类的 `Finance-FR`（仅 30.0% Easy）、`Finance-EN`（31.7% Easy）、`Energy`（32.5% Easy）和 `HR`（36.5% Easy）才是真正迫使模型依赖外部检索的硬核语料。
- **落地做法**：Builder 在项目立项和语料遴选阶段（而不是全量标注完之后！），就应对候选语料库抽样 50–100 道 Pilot 查询跑一次**跨家族多模型闭卷探针（Closed-Book Memorization Probe）**。优先倾斜预算给**近期更新、机构私有/细分监管、高实体密度与高数值时效性**的语料（如企业年报、监管审批幻灯片、技术维护手册、新发布技术文档，参见同库 [FreshStack](./freshstack.zh.md)），严格控制经典通识教材在基准中的权重。
- **适用边界与避坑**：闭卷答对并不总是“语料被预训练背过”，有时是因为问题本身问得太宽泛（如“什么是巴塞尔协议 III”），因此在发现某域 Easy 占比偏高时，应先复查是**语料本身太通识**还是**出题指令缺乏实体与年份限定**。

### 5.4 用“证据锚定多标注员答案融合 + 独立裁判保真核验”沉淀高质量开放域真值

- **论文锚点**：面对复杂开放式/枚举/多跳题，多位专家独立写出的答案常各含互补信息或偶发笔误。ViDoRe V3 用 `Qwen2.5-VL-32B` 锚定已核验的相关页图像，以严格结构化 JSON（先逐条判别各人工答对错并引页内证据，再禁外部知识融合）生成单一参考答，再用更强独立模型 `GPT-5.2` 审计保真率（86.3% 信息完全匹配至少一位专家）并人工复核 13.7% 分歧样本。
- **落地做法**：对于非唯一短答的复杂基准（开放综合、分析报告、长清单汇总），单人标注容易漏点、直接拼接多人答案又太冗余。可以复用 ViDoRe V3 的三步真值合成协议：(1) 2–3 名专家独立作答；(2) 由锚定源证据（图像/原文）的合成模型逐条核对事实并输出结构化合并版；(3) 用跨家族强模型做**事实忠实度审查（Faithfulness Audit）**，凡与任一专家存在新增/改写差异的条目全部进入人工抽检队列，阻断模型在融合环节偷偷注入参数知识或幻觉。
- **适用边界与避坑**：切忌让同一个模型既当生成被测对象又当真值融合器，防止风格自偏好（Self-Preference Bias）；同时融合 Prompt 必须显式包含 `information_in_pages` 布尔门禁，一旦源证据本身不足以支撑任何人工答，宁可打回弃题也绝不强行脑补真值。

### 5.5 建立“80/20 同构私有盲测 + 全形态文档开源 + 管线拓扑规范”的长期防饱和发布策略

- **论文锚点**：ViDoRe V3 同批同流程建造 10 个领域，公开 8 域商用开源，严格留存 2 域（Nuclear、Telecom）交由第三方 MTEB 团队托管盲测；每份语料同步发布 PDF/图像/文本三形态，并在 `vidore-benchmark` 中用 `BasePipeline` + `description.json` DAG 图规范支持任意多阶段/混合/OCR/Agentic 检索管线提交并强制记录延迟与硬件配置。
- **落地做法**：我们在规划任何需长期维护的 Benchmark 时，应在**建库第一天**就按同一标准多造 20% 完整独立领域作为永不公开的盲测保留集（Hold-out Private Split），而不是等主榜过拟合后再临时拼凑 v2；同时向被测系统暴露原始多模态工件（PDF/原图/解析文本），做到真正**管线无关（Pipeline-Agnostic）**，避免基准隐式绑定某一种 OCR 切块方案。
- **适用边界与避坑**：私有盲测集必须与公开集保持严格同构的难度与语种分布，且托管评测平台需控制单团队提交频次并仅返回汇总分，防止通过高频试探探测私有集分布。

---

## 六、原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 5，ViDoRe V3）
- 正式论文（ACL 2026 Long Papers）：[ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios](https://aclanthology.org/2026.acl-long.755/)（预印本：`arXiv:2601.08620`）
- 官方发布博客与 MTEB 榜单：[Introducing ViDoRe V3 (HuggingFace Blog)](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [ViDoRe (v3) MTEB Leaderboard](https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29)
- 官方数据合集与管线评测仓库：[HuggingFace ViDoRe V3 Collection](https://huggingface.co/collections/vidore/vidore-benchmark-v3) · [illuin-tech/vidore-benchmark](https://github.com/illuin-tech/vidore-benchmark)
- 核验范围说明：本次精读交叉核验了 ACL 2026 正式版 PDF（`2026.acl-long.755.pdf`）与 arXiv HTML 全文（正文 §1–§5、Tables 1–23、Figures 1–27 全部 Prompt 与标注指南）及 `illuin-tech/vidore-benchmark` 仓库 `README.md` 与 `pipeline_descriptions/` 结构，确认全部实验数据、回归参数与一致率指标完全一致。
