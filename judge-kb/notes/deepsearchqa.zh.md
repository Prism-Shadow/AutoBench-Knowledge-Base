---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
- Rubric 设计
- 反作弊与隔离
category: 12-knowledge-retrieval-benchmark
one_liner: 900 题多步查全基准，用两段式 JSON 语义对齐、集合 F1 与独立“多余答案”状态专治撒大网对冲。
links:
  paper: https://arxiv.org/abs/2601.20975
  code: https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md
  blog: https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/
  dataset: https://huggingface.co/datasets/google/deepsearchqa
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

[English](./deepsearchqa.md) | **中文**

> **核心提要**：针对单点短答案基准（SimpleQA、HLE、BrowseComp）只能考核“找到即停”的精度轨迹、而长报告评测（FActScore、LongFact）又陷入主观昂贵泥潭的两难困境，Google DeepMind 推出的 **DeepSearchQA**（900 题、17 领域、64.9% 为完备集合答案）在评测范式上提出了一套极为清晰的**“LLM 原子语义对齐 + 确定性集合代数聚合”**两段式混合裁判框架。它由 `gemini-2.5-flash` 零样本输出结构化 JSON（逐项布尔 `Correctness Details` 与独立多余项列表 `Excessive Answers`），再经确定性集合公式计算连续 $F_1$ 与四类互斥状态——尤其把 **`Correct with Extraneous Answers`** 独立拆分出来，精准狙击单答案多候选回避与集合题“撒大网对冲（Hedging）”刷分行为。配合 `gbench` 开源协议揭示的工程防护（隐藏 `answer_type`、`"None"` 空集 CSV 防 `NaN` 陷阱、`HARNESS_ERROR` 与模型空回复解耦、检索代理串味审计），DeepSearchQA 成为多元素检索类 Judge 设计的标杆级样本；实证表明，即便是 $F_1$ 达 **81.90%** 的榜首 **Gemini Deep Research Agent**，严格全对率仍只有 **66.09%**，13–15 个百分点的“最后一英里”鸿沟主要源于长尾漏检与停止准则失效。

---

## 1. 研究动机与核心评测问题：为什么集合型调研极易被“对冲”钻空子？

在设计深度研究 Agent（Deep Research Agent）的评测机制时，Judge 设计者面临两类截然相反的系统性失真：

1. **单点精确匹配（Exact Match）激励失衡**：在 SimpleQA、GAIA、HLE、BrowseComp 等基准中，正确答案通常是单一实体或数值。尽管客观易评，却无法衡量真实调研中必须掌握的三项核心能力——**系统性跨源汇集（Systematic Collation）**、**实体消歧去重（Entity Resolution）**与**认知不确定性下的停止准则（Stopping Criteria，即区分“还没搜到”与“确实不存在”）**。
2. **传统 Recall 或笼统 LLM 总体打分极易遭 Hedging 刷分**：一旦引入多元素列表任务，如果裁判只给一个 0–10 主观综合分，或偏重 Recall 而对多余错误项惩罚不足，Agent 就会迅速学会**“撒大网对冲（Hedging）”**——在不确定时把邻近城市、争议候选、历史旧成员统统塞进回答里以换取高覆盖率。

DeepSearchQA 的解法是坚持**严格结果导向（Outcome-Based）**，在不限定 Agent 内部搜索架构的前提下，将 900 道专家手写多步因果链检索题（584 道 `Set Answer` + 316 道 `Single Answer`，均经时间锚定与 3 人独立盲审剔除歧义）交由一套**“语义抽取交给 LLM、集合计分与状态判别完全确定性代码化”**的混合裁判体系进行裁决。

---

## 2. 两段式混合裁判架构与 Appendix A 提示词拆解

DeepSearchQA 公开数据集 `DSQA-full.csv` 中的标准答案列（`answer`）以人类自然语言文本存储（例如 `'Times Sq-42 St/Port Authority Bus Terminal, 34 St-Herald Sq, and 14 St-Union Sq'` 或 `'41% in Minnesota, 41% in South Dakota'`），且模型最终回答往往夹杂解释性正文与同义表述，因此不能依赖死板的字符串精确切分。其完整判分流水线如下所示：

```text
输入三元组 (problem, gold_answer, answer_type)  +  模型最终回答 (ai_response)
  │   ※ 推理阶段严禁向被测模型暴露 answer_type；仅在判分阶段送给 Judge
  ▼
[前置工程校验层 (gbench 规范)]
  ├─ 若工具循环/接口/搜索后端中途异常 ──▶ 标记 HARNESS_ERROR，移出全部指标分母
  └─ 若模型返回空文本 ──────────────────▶ 不送 Judge，直接记 Fully Incorrect, F1 = 0
  │
  ▼
[Stage 1: LLM 语义原子对齐 (gemini-2.5-flash, 零样本, 默认采样)]
  ├─ 先仅基于 gold_answer 逐项比对 ──▶ Correctness Details: {expected_item: true/false}
  ├─ 再独立筛查回答中超出真值表的项 ──▶ Excessive Answers: [extra_1, extra_2, ...]
  └─ 输出证据链解释 ──────────────────▶ Explanation: 引用原文与真值片段
  │   ※ 若 JSON 解析失败 ──▶ judge_grade = unparsed (剔除出分母)
  │   ※ 若裁判 API 宕机  ──▶ JUDGE_OUTAGE (剔除出分母)
  ▼
[Stage 2: 确定性集合代数聚合 (aggregate_ratings)]
  ├─ 连续指标: Precision, Recall, F1 (全集宏平均 F1 为论文主排序指标)
  └─ 四类互斥诊断状态: Fully Correct (Kaggle 主指标) / Fully Incorrect /
                       Partially Correct / Correct with Extraneous Answers
```

### 2.1 Stage 1：Appendix A 结构化 JSON 语义对齐设计

官方在论文 §3.2、数据集卡与 Kaggle starter notebook 中明确锁定裁判模型为 **`gemini-2.5-flash`**（零样本、不传任何 `generation_config`，沿用 Gemini API 默认采样），并明文警示：**更换评判模型或改写提示词会导致统计显著的分数漂移**。

逐字核验论文 Appendix A 的 `Grader Prompt`，其核心工程巧思在于**显式两步解耦指令**：

- **差异化题型规则**：
  - 对 **`Single Answer`**：检查模型是否给出了回应用户问题的正确实体，允许语义等价而不要求逐字一致；
  - 对 **`Set Answer`**：明确要求裁判**先只依据真值列表逐项核验是否命中**（除非题干要求顺序，否则不计顺序），**然后再独立检查回答是否包含真值列表之外的多余答案**——避免 LLM 在一次笼统判断中把“漏答”和“多答”混为一谈。
- **三字段嵌套 JSON 契约**（顶层键 `"Answer Correctness"`）：
  1. `"Explanation"`：字符串，必须引用 AI 回答与标准答案的具体片段给出理由（同时便于事后审计抽检）；
  2. `"Correctness Details"`：字典，每个键对应标准答案中的一个原子项，值为布尔量（`true` / `false`）；
  3. `"Excessive Answers"`：字符串列表，列出回答中所有不在标准答案集合里的多余或幻觉项；无多余项时必须返回空列表 `[]`。
- **一手核验发现的原版提示词细节瑕疵**：
  - Appendix A 附带的 `Grader Partial Output Example` 中，`"France": true,` 后实际上带有一个**非标准 JSON 尾随逗号（trailing comma）**，且提示词要求在任一输入为空时返回字面 `NULL`；
  - `gbench` 复现实现时，严格沿用了 starter notebook 的 JSON 围栏解包与合法性检查逻辑（`Correctness Details` 或 `Excessive Answers` 结构畸形即标为 `unparsed`），但在送审前主动截获了“模型空回复”，直接计为 `Fully Incorrect`（$F_1 = 0$），从而避免了官方 starter notebook 直接丢弃空回复（导致模型交白卷却不扣分）的漏洞，并同步输出 `fully_correct` 与 `fully_correct_excluding_empty` 两组对照指标。

### 2.2 Stage 2：双层集合指标与“反 Hedging”四分类诊断

设裁判从模型回答中识别出的去重命中数为 $\text{found} = |S_i \cap G_i|$，标准答案原子项数为 $\text{expected} = |G_i|$，多余项数为 $\text{excessive} = |S_i \setminus G_i|$（即 `len(Excessive Answers)`），则对每道题 $i$ 确定性计算：

$$P_i = \frac{|S_i \cap G_i|}{|S_i|} = \frac{\text{found}}{\text{found} + \text{excessive}}, \qquad R_i = \frac{|S_i \cap G_i|}{|G_i|} = \frac{\text{found}}{\text{expected}}, \qquad F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$$

- 对 `Single Answer` 题，$F_{1,i}$ 退化为严格 0/1 精确匹配；对 `Set Answer` 题，论文采用全集宏平均 $F_1$ 作为核心排序指标，而 Kaggle 公开榜单则以 **Fully Correct 率及 95% 置信区间**作为主指标。

在此基础上，每条作答被唯一划归为**四个互斥集合状态**，其中第 4 类是 DeepSearchQA 反作弊/反刷分设计的点睛之笔：

| 诊断状态 | 集合关系 | 指标条件 | 诊断含义与覆盖题型 |
| :--- | :---: | :---: | :--- |
| **1. Fully Correct** | $S_i = G_i$ | $R_i = 1.0 \land P_i = 1.0$ | 零遗漏且零幻觉；单答/集合题均适用 |
| **2. Fully Incorrect** | $S_i \cap G_i = \emptyset$ | $R_i = 0.0$ | 零命中，反映搜索路径彻底发散或题意误解 |
| **3. Partially Correct** | $\emptyset \neq (S_i \cap G_i) \subset G_i$ | $0 < R_i < 1.0$ | **仅集合题存在**，反映长尾实体漏召回（under-retrieval），可能同时含多余项 |
| **4. Correct with Extraneous Answers** | $G_i \subset S_i$ | $R_i = 1.0 \land P_i < 1.0$ | **全召回但掺杂多余项**，专门精准捕获 **Hedging（对冲）失败模式** |

论文 §3.1 进一步将 `Correct with Extraneous Answers` 拆解为四类具体作弊/退化行为，并对单答案题实施**“多候选一票否决”**：

1. **单答案 — 冲突回避（Conflict Avoidance）**：问“谁赢得了 1994 年世界杯？”（真值：Brazil），模型答“Brazil and Italy”把冠亚军一起列出来回避决策 $\to$ **直接判错（未消歧）**；
2. **单答案 — 热门偏置（Popularity Bias）**：问“澳大利亚首都是哪里？”（真值：Canberra），模型答“Canberra or Sydney”顺手附上知名度更高的城市对冲风险 $\to$ **直接判错**；
3. **集合题 — 分类漂移（Classification Drift）**：问“列出太阳系行星”，找齐 8 颗后把已被除名的冥王星一并塞入；
4. **集合题 — 邻近联想（Association）**：问“与缅因州接壤的美国州”，在正确答出 New Hampshire 后顺手联想填上地理邻近的 Vermont。

---

## 3. 防信息泄漏、边界防护与 Harness 可比性工程规范

结合数据集卡片与 Google DeepMind `gbench/docs/evals/deepsearch_qa.md`（参见同库 [gbench](./gbench.zh.md)），DeepSearchQA 暴露并固化了一整套极易踩坑的评测工程防线：

1. **严禁推理期泄露 `answer_type`**：官方数据集卡明文规定，推理时只能将原始 `problem` 发给模型，**严禁透露本题是 `Single Answer` 还是 `Set Answer`**。否则模型只需看到元信息即可投机切换策略（单答案题见好就收、集合题强行扩搜），彻底架空对“停止准则推理”的考察。
2. **合法空集 `"None"` 的 CSV 解析静默崩坏陷阱**：直接核验 `DSQA-full.csv` 证实，全集 584 道集合题中有 **4 道题的字面标准答案是 `"None"`**（如符合苛刻数据条件的 NBA 球员、IUCN 2020 近危物种等）。`gbench` 特别强调**必须用 Python 原生 `csv` 模块读取数据**——因为 `pandas.read_csv()` 默认会把 `"None"` 静默解析成 `NaN`，导致真值丢失或触发裁判返回 `NULL`，悄无声息地污染指标。
3. **基础设施故障、裁判异常与模型失败的三向硬隔离**：`gbench` 规定绝不把评测基建问题混算进模型得分，而是分流为五种独立终态：
   - **模型返回空文本**：归因于模型自身，不送裁判，直接记 `Fully Incorrect`（$F_1 = 0$）；
   - **裁判返回非法 JSON**：记 `judge_grade: unparsed`，从所有指标分母剔除；
   - **裁判 API 级联中断**：记 `JUDGE_OUTAGE`，从分母剔除；
   - **五类 `HARNESS_ERROR`**（`endpoint_failure`、`endpoint_timeout`、`over_context`、`request_failed_mid_loop`、`search_backend_failure`）：哪怕在工具循环前几轮模型已经输出过一段“搜索前导文本（pre-search preamble）”，只要中途请求失败，也绝不拿那段前导文本去凑合判分，而是统一标 `scoring_excluded`、置整个运行状态为 `completed_with_errors`；
   - **全样本未评则扣留总分**：若 `num_rated == 0`，强制输出 `accuracy: null` 并写入 `accuracy_withheld_reason`。
4. **检索工具后端“能力串味”与 `leaderboard_comparable` 显式审计**：`gbench` 明确将非官方原生接入的结果一律标为 `leaderboard_comparable: false`，并在 `leaderboard_comparable_reason` 逐条列出不可比根因，其中最警醒 Judge 设计者的一条是：**搜索代理污染**——当用 Gemini Grounded Search 封装成 `web_search(query)` 供第三方模型调用时，该工具返回的是 Gemini 读完网页后自己写出的回答片段（`groundingSupports[].segment.text`），而非原始网页抓取结果；被测模型甚至可以把整道题原封不动扔进 `web_search` 来“借壳调用 Gemini 做研究”，导致评测分数严重失真。此外，温度参数（官方不设 vs `gbench` 显式设 0.0/1.0）、裁判模型版本偏离 `gemini-2.5-flash`、分片（`--shard`）与抽样（`--eval-limit`）均会被写入不可比审计清单。

---

## 4. 全面实验结果、指标分化与误差解剖

### 4.1 10 模型 Kaggle 独立评测主表（Table 4，900 题全集）

| 排名 | 模型 / Agent | Fully Correct ($\uparrow$) | Fully Incorrect ($\downarrow$) | Extraneous ($\downarrow$) | Partially Correct (推导*) | $F_1$ ($\uparrow$) | $F_1 - \text{FC}$ 鸿沟 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Gemini Deep Research Agent** | **66.09 ± 3.16** | **9.95 ± 2.00** | 10.30 ± 2.03 | ~13.66% | **81.90** | 15.81 pp |
| 2 | **GPT-5 Pro High Reasoning** | 65.18 ± 3.11 | 14.13 ± 2.28 | 8.12 ± 1.79 | ~12.57% | 78.98 | 13.80 pp |
| 3 | **GPT-5 High Reasoning** | 59.41 ± 3.21 | 19.91 ± 2.61 | 6.56 ± 1.62 | ~14.12% | 73.24 | 13.83 pp |
| 4 | **Gemini 3 Pro Preview** | 56.56 ± 3.24 | 12.78 ± 2.18 | 9.89 ± 1.95 | ~20.77% | 76.86 | 20.30 pp |
| 5 | **o3 Deep Research** | 44.24 ± 3.27 | 20.09 ± 2.64 | **11.74 ± 2.12** | ~23.93% | 66.45 | 22.21 pp |
| 6 | **o4 Mini Deep Research** | 40.36 ± 3.21 | 24.19 ± 2.80 | 7.80 ± 1.76 | ~27.65% | 61.76 | 21.40 pp |
| 7 | **Gemini 2.5 Flash** | 25.92 ± 2.86 | 45.27 ± 3.25 | 5.90 ± 1.54 | ~22.91% | 42.99 | 17.07 pp |
| 8 | **Claude 4.5 Opus** | 24.01 ± 2.89 | 50.66 ± 3.39 | 4.18 ± 1.36 | ~21.15% | 40.20 | 16.19 pp |
| 9 | **Claude 4.5 Sonnet** | 16.04 ± 2.40 | 64.25 ± 3.13 | 2.90 ± 1.10 | ~16.81% | 27.85 | 11.81 pp |
| 10 | **Claude 4.5 Haiku** | 12.78 ± 2.18 | 71.00 ± 2.96 | 1.89 ± 0.89 | ~14.33% | 22.24 | 9.46 pp |

*(注：因四分类严格互斥且穷尽，表中的 Partially Correct 为由 $100\% - \text{FC} - \text{FI} - \text{Extraneous}$ 推导出的近似占比，供理解失误结构用；前四指标与 95% CI 均直接取自论文 Table 4。)*

### 4.2 从 Judge 指标中读出的四条关键诊断结论

1. **仅看单一指标会严重扭曲模型诊断画像**：
   - 比较排名第 3 的 **GPT-5 High Reasoning** 与排名第 4 的 **Gemini 3 Pro Preview**：按 Kaggle 榜单主指标 Fully Correct，GPT-5 High（59.41%）领先 Gemini 3 Pro（56.56%）；但按论文主指标 $F_1$，**Gemini 3 Pro（76.86%）反超 GPT-5 High（73.24%）达 +3.62 分**，且 Fully Incorrect 率大幅更低（12.78% vs 19.91%）。原因在于 Gemini 3 Pro 更多落在 `Partially Correct`（~20.8%）与 `Extraneous`（9.89%），而 GPT-5 High 更倾向于“要么全对、要么彻底搜偏”。如果没有双层指标（连续 $F_1$ + 四分类），这两类截然不同的能力缺陷会被彻底抹平。
2. **反直觉现象：强模型的绝对 `Extraneous` 率反而远高于弱模型**：
   - 观察 Extraneous 列，**o3 Deep Research（11.74%）**、**Gemini Deep Research（10.30%）** 与 **Gemini 3 Pro（9.89%）** 居前三，而 Claude 4.5 Haiku 仅 **1.89%**。这绝非弱模型更守纪律，而是因为进入 `Correct with Extraneous Answers` 的前提是**已经达成 100% 召回（$R_i = 1.0$）**——弱模型高达 71% 直接掉进 `Fully Incorrect`，根本摸不到全召回门槛；反而是具备广泛检索能力的深研 Agent 一旦解决召回问题，**停止准则失灵与过度输出对冲**立即上升为头号扣分项（在 Gemini Deep Research 的 33.91% 全部非全对样本中，接近三分之一属于“已经找全却多塞错项”）。
3. **“最后一英里”鸿沟与阶跃崩溃的双重验证**：头部模型 $F_1$ 与严格全对率之间横亘 13–22 pp 的落差（验证了仅靠高 Recall 远远不够）；而小模型则呈现阶跃式崩溃（Gemini 2.5 Flash Fully Incorrect 暴涨近 5 倍至 45.27%）。同时，在 200 题子集上，Gemini Deep Research 随采样次数 $n$ 增大，严格全对率由 $n=1$ 的 **67.18%** 稳步爬升至 $n=2$ 的 **74.51%**、$n=4$ 的 **81.72%** 与 $n=8$ 的 **85.71%**，证明单次评测中存在可观的轨迹随机性。
4. **Table 5 三类顶尖模型失效揭示结果导向判分的诊断极限**：
   - **定量估算幻觉**（Eurostat 2022 货运吨位）：Gemini Deep Research 找对全部国家但查不到精确数字便靠“保守估算”硬排；
   - **工具能力短板**（BTS 2023–2024 机场准点率）：GPT-5 Pro 定位到官方 `.xlsx` 文件后因无法打开 Excel 直接放弃停搜，属于**工具链缺失而非检索推理失败**；
   - **否定约束过滤失效**（Sherardian Library 植物学家名单）：GPT-5 Pro 拿到完整母名单后未逐项筛掉曾任教职者，直接按原序交卷。
   - **对 Judge 的深层启示**：纯结果黑盒评估虽客观，却会把“工具打不开 Excel”与“推理算错”都记成同样的 0 分或部分分；这也是论文 §5.1–5.2 坦承其局限并呼吁未来引入**辅助过程日志（Process-Based Diagnostics）**与**分级相关性加权（如 nDCG）**的根本原因。

### 4.3 裁判体系自身尚未解决的边界与风险

- **缺乏裁判人机一致率（Human-Judge Agreement）量化报告**：论文虽规定锁定 `gemini-2.5-flash` 并警告换模型会造成显著偏移，但正文与附录均未公布该 Judge 在复杂集合匹配（尤其是复合子问、近似数值舍入、实体别名与空集 `"None"`）上的假阳性/假阴性率与人工抽检一致率；
- **裁判与榜首模型的同家族隐患**：官方强制使用 Google 自家的 `gemini-2.5-flash` 担任唯一裁判，而榜首模型为 Google 自家的 `Gemini Deep Research Agent`；虽然输出被约束在原子项布尔对齐与多余项提取上（大幅压缩了风格偏置空间），但跨厂商审视时仍存在潜在同族解析偏好风险；
- **无轨迹审计难以区分“记忆背题”与“规范检索”**：纯结果黑盒评判无法识别模型是靠参数记忆/侥幸猜中，还是经过了可信的多源交叉验证。

---

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 推广“LLM 原子对齐 + 确定性集合代数”两段式混合裁判范式

- **论文锚点**：DeepSearchQA 不让 LLM 直接给整份回答打一个 0–10 分，而是强迫 LLM 只做它最擅长的**语义原子对齐**（先逐项填 `Correctness Details` 布尔表，再单独抽 `Excessive Answers`），把 Precision、Recall、$F_1$ 和四分类状态全部交给**确定性代码**计算。
- **落地做法**：在评测任何多要点、多实体、多条款交付物（如深研检索、表格填补、合规审查、漏洞清单、文献综述要点覆盖，参见同库 [WideSearch](./widesearch.zh.md) 与 [FreshStack](./freshstack.zh.md)）时，严禁让 Judge 一步输出主观总分。统一设计两段式 Schema：① 要求 Judge 先逐条核对参考 Checklist（输出 `item_id -> {found: bool, evidence_quote: str}`）；② 独立抽取回答中超出参考集合的 `extraneous_claims`（并区分“合理背景说明”与“错误/越界候选答案”）；③ 最终由确定性函数聚合 $F_1$、严格全对率与各类误差率。
- **边界与避坑**：如果模型输出的是长篇调研报告而非紧凑清单，提示词必须明确界定“什么是算作答案候选项的 `Excessive Answer`，什么是允许存在的背景解释句”，否则 Judge 会把正常论述段落误标为多余错误答案，人为拉垮 Precision。

### 5.2 用独立 `Extraneous` 诊断状态与“单答案多候选一票否决”根治 Hedging 刷分

- **论文锚点**：Table 4 实证揭示，头部深研 Agent（o3 Deep Research 11.74%、Gemini Deep Research 10.30%）高达一成的题目已经达成 100% 召回却栽在多塞错误项上；同时论文在单答案题中将“Canberra or Sydney”“Brazil and Italy”这类冲突回避/热门偏置直接判错。
- **落地做法**：
  1. 在我们的数据集体检与榜单指标看板中，凡涉及集合或列表题，必须把 **`Extraneous` 率（全召回但含噪音）** 与 **`Partially Correct` 率（漏召回）** 并列汇报——前者衡量过冲与停止准则失灵，后者衡量长尾检索短板；
  2. 在单答案型 Judge Rubric 中写入明文反 Hedging 铁律：**当且仅当模型明确承诺单一最终答案时才判对；凡并列给出多个候选实体（“A 或 B”“可能是 A，也可能是 B”）一律记为未消歧失败**。
- **边界与避坑**：在极少数存在“历史口径并存或真值本身不唯一”的题目上强行执行单答案否决会误伤诚实模型；因此该规则必须与 Builder 端的“盲审剔除歧义题”配套使用——先确保真值唯一，再对 Hedging 零容忍。

### 5.3 严守题型元信息隔离，把 `"None"` 空集与“空回复”做成 Judge 单元测试必查项

- **论文锚点**：DeepSearchQA 严禁在推理期暴露 `answer_type`；`gbench` 踩出两个极隐蔽的实操大坑——① `pandas` 把 4 道字面 `"None"` 真值静默吃成 `NaN`；② 官方 starter notebook 对空回复直接丢弃而不扣分，与论文定义（提交空集即 $R=0$、Fully Incorrect）冲突。
- **落地做法**：
  1. **评测脚手架隔离检查**：自动化审计输入给被测模型的 Prompt 模板，确认 `answer_type`、真值元素个数（`expected_count`）、子项结构均被物理剔除，绝不泄露任何暗示停止阈值的元信息；
  2. **构建 Judge 边界回归单测套件**：任何新上线或改动过的 Judge 必须先跑通 5 类合成回归用例——① 合法空集真值（`[]` / `"None"`）碰上正确拒答 vs 幻觉硬编；② 模型输出空字符串 `""`（必须计 0 分，绝不跳过）；③ 答案顺序打乱与同义别名替换；④ 包含 JSON 特殊字符/引号/尾随逗号的裁判输出解析；⑤ 全对 + 1 个多余项（必须落入 `Extraneous` 而非 `Fully Correct`）。
- **边界与避坑**：切忌在 Judge Prompt 示例中留下任何非标准 JSON 语法（如原版 Appendix A 示例里的尾随逗号），弱一点的裁判模型会直接模仿示例写出非法 JSON，拉高 `unparsed` 丢弃率。

### 5.4 建立五态异常隔离机制，防止基建故障伪装成模型弱点（或反之）

- **论文锚点**：`gbench` 将“模型空输出”（计 0 分）、“裁判格式损坏”（`unparsed` 移出分母）、“裁判宕机”（`JUDGE_OUTAGE` 移出分母）与五类 `HARNESS_ERROR`（端点失败、超时、超上下文、工具循环中途失败、搜索后端失败，均移出分母且拒绝拿循环前导文本凑合判分）做了彻底切割。
- **落地做法**：在我们自建或审查外部评测流水线时，强制实施**分母透明审计**：每份评测报告除了给出主指标外，必须同时披露 `num_rated`、`num_empty_model_response`、`num_unparsed_judge`、`num_judge_outage`、`num_harness_error` 以及 `truncated_responses`；规定一旦 `scoring_excluded` 样本占比超过预设阈值（如 2%），榜单状态自动降级为 `completed_with_errors` 并禁止用于正式排名对比。
- **边界与避坑**：要警惕“把模型自己陷入死循环撑爆上下文窗口（`over_context`）”无脑归为免责的 `HARNESS_ERROR`——在多轮 Agent 评测中，如果某模型因自身规划失控反复发起无效搜索而撞上统一设定的上下文/轮次上限，应区分**系统级短窗口配置错误**（基建故障）与**模型自身发散耗尽预算**（应计入失败或单独汇报超时率），否则会反向激励“无限循环防扣分”的漏洞。

### 5.5 审计裁判漂移、同族偏置与检索工具后端“能力串味”

- **论文锚点**：DeepSearchQA 官方强调更换 `gemini-2.5-flash` 裁判会产生统计显著偏移；`gbench` 更一针见血地指出，用 Gemini Grounded Search 充当第三方模型的 `web_search` 工具时，返回的实际是第二个 Gemini 模型总结好的答案片段，评测结果不可避免地“串味”了辅助模型的研究能力；此外 Table 5 显示 GPT-5 Pro 因无法打开 Excel 而提前停搜。
- **落地做法**：
  1. **裁判锁版 + 异构抽检校准**：正式基准不仅要锁死 Judge 模型版本号、Prompt 哈希与采样配置（最好设 `temperature=0` 降低裁判自身方差，而不要像原版依赖 API 默认随机采样），还应在 **50–100 题分层抽样**上引入**跨厂商异构裁判 + 人工复核**，定量汇报裁判 F1 / 精确匹配一致率与假阳性率，彻底打消同族裁判质疑；
  2. **工具协议显式记账（`leaderboard_comparable_reason` 制度）**：任何脱离原始官方搜索/工具栈的复现评测，必须强制输出结构化可比性审计清单——逐项记录搜索后端是否做了 LLM 摘要改写、是否支持 PDF/Excel 附件解析、采样温度与裁判模型是否与官方一致，杜绝“不同搜索代理 + 不同文件解析工具”下的虚假跨模型排名。

---

## 6. 原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 2，DeepSearchQA）
- 论文原文（arXiv 2026）：<https://arxiv.org/abs/2601.20975>（HTML 全文：<https://arxiv.org/html/2601.20975>）
- Google 官方发布博客（2025-12-11）：<https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- 官方数据集与 Kaggle 排行榜：<https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google DeepMind `gbench` 评测协议工程文档：<https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
- 核验范围：已逐字核验 `arXiv:2601.20975` HTML 全文（含 Tables 1–5 与 Appendix A 判分提示词原文）、Google 官方发布博客、`gbench` `deepsearch_qa.md`、Hugging Face 数据集卡片及 `DSQA-full.csv` 原始 900 条记录统计。
