---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
- 检索语料构建
- 真值与参考解
- 难度与抗饱和
category: 12-knowledge-retrieval-benchmark
one_liner: Google DeepMind 构造的 17 域 900 题时间锚定因果链查全基准，65% 为集合答案。
links:
  paper: https://arxiv.org/abs/2601.20975
  code: https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md
  blog: https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/
  dataset: https://huggingface.co/datasets/google/deepsearchqa
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

[English](./deepsearchqa.md) | **中文**

> **核心提要**：现有深度搜索与事实性基准（SimpleQA、HLE、GAIA、BrowseComp）普遍采用“单点短答案（needle-in-a-haystack）”形式以换取低成本客观判分，却留下了严重的**完备性盲区（Comprehensiveness Gap）**——它们只激励“精度优先、找到即停”的搜寻轨迹，而不考核真实调研所需的系统性查全能力。DeepSearchQA 由 Google DeepMind、Google Search、Kaggle 与 Google Research 联合构建，包含 **900 道覆盖 17 个领域的专家手写多步因果链检索题**（`DSQA-full.csv`，Apache-2.0），其中 **584 题（64.9%）要求输出完整且去重的答案集合（`Set Answer`）**、**316 题（35.1%）为高冷门度或存在网页证据冲突的单答案题（`Single Answer`）**，且推理阶段严禁向模型泄露题型。每道题都通过显式时间锚定与指定权威信源抵御实时网页漂移，并经三阶段独立盲审交叉核验剔除歧义题。在 Kaggle 独立托管的 10 模型评测中，即便是榜首 **Gemini Deep Research Agent**（集合 $F_1 = 81.90\%$）与 **GPT-5 Pro High Reasoning**（$F_1 = 78.98\%$），其严格全对率（Fully Correct）也仅分别为 **66.09%** 与 **65.18%**，暴露出 13–15 个百分点的“最后一英里”鸿沟与显著的测试时计算扩展空间（200 题子集上采样 $n=1\to 8$ 使全对率从 **67.18%** 跃升至 **85.71%**）。

---

## 1. 研究动机与核心问题：为什么单点事实基准测不出“深度研究”？

传统事实检索与深度搜索评测长期卡在一种**两端极化的范式失衡**中：

- **一端是单点短答案范式（Precision-First Needle-in-a-Haystack）**：从早期 TruthfulQA、HaluEval、Natural Questions、TriviaQA、HotpotQA，到高精度事实基准 SimpleQA、动态实时问答 FreshLLMs / RealTime QA，再到主打极高难度的 GAIA、Humanity's Last Exam（HLE）与 BrowseComp，即便推理门槛不断抬升，答案形态依然锚定在**单一实体或数值**上。这种设计的直接好处是判分客观、便宜且易扩展，但它向 Agent 发出了单一方向的优化信号——只要顺着一条可行线索“摸到那根针”即可立即终止，完全不要求覆盖整个信息空间。
- **另一端是长报告生成范式（Long-Form Synthesis）**：FActScore、LongFact、VERISCORE、FactAlign 以及 TRUE、MiniCheck、CoverBench 等侧重长文声明归因或核验，虽然贴近真实调研报告，却不得不承担高昂的人工核验成本或依赖主观 LLM Judge，难以作为干净、可复现的工程化爬坡指标。

DeepSearchQA 的核心洞察是在两者之间开辟第三条道路：**“客观可验证的完备答案集合（Exhaustive Answer Set）”**。真实世界的高价值调研问题（例如“列出 2023 年人口在 100 万到 200 万、预期寿命 $\ge 75$ 岁且麻疹免疫率 $\ge 85\%$ 的全部国家”）几乎从不由单一网页给出，而是强迫 Agent 同时调动三项在单点基准中被系统性忽视的高阶能力：

1. **系统性跨源汇集（Systematic Collation）**：访问大量异构网页（往往数十乃至上百个页面），在没有任何单一页面包含完整清单的前提下，自底向上组装出一份主列表。
2. **实体消歧与去重（Entity Resolution / De-duplication）**：识别不同页面中以不同别名、缩写或时间口径出现的同一实体，防止重复计数拉低 Precision。
3. **认知不确定性下的停止准则推理（Stopping Criteria under Epistemic Uncertainty）**：在开放互联网检索空间中没有任何显式终止信号时，判断检索是否已经穷尽——本质上是在区分**“尚未搜到（absence of evidence）”**与**“确实不存在（evidence of absence）”**。

同时，DeepSearchQA 坚持与 SimpleQA、BrowseComp 一致的**严格结果导向（Outcome-Based）**原则：只评判最终提交集合的查准率（Precision）与查全率（Recall），不对内部搜索规划、记忆结构或浏览轨迹做任何架构约束，从而保留最大的 Agent 系统创新空间。

---

## 2. 数据集构造、因果链任务设计与质量核验机制

DeepSearchQA 的构建逻辑高度重视**“多步因果依赖”**、**“抗网页漂移”**与**“真值唯一性”**三根支柱，整套数据生产与环境封装流水线可概括为如下架构：

```text
[17 领域真实调研需求]
        │  专家按「三轴认知复杂度 + 因果依赖链」手写 Prompt 与初始真值
        ▼
[时间锚定 + 权威静态信源锁定]  ──▶ 固定统计年份 (如 2020 Census / 2023 World Bank / 2022 Eurostat)
        │                          显式指定唯一口径来源 (CDC / NHTSA / ONS / Statistics Canada)
        ▼
[三阶段独立盲审协议]
  ├─ Phase 1: Independent Research ── 3 名评审员在盲视原真值下各自独立检索解题
  ├─ Phase 2: Verification         ── 3 份独立解与出题人提交真值交叉比对
  └─ Phase 3: Conflict Resolution  ── 存在分歧即仲裁：修正真值 / 纠偏评审员 / 凡题干歧义直接剔除
        │
        ▼
[DSQA-full.csv (900 题, Apache-2.0)]
  ├─ Set Answer:    584 题 (64.9%，含枚举 Enumeration、复合子问 Composite 及 4 题字面 "None" 空集)
  └─ Single Answer: 316 题 (35.1%，高冷门度或多网页证据冲突)
        │  推理期严禁暴露 answer_type，仅传入原始 problem
        ▼
[开放实时互联网评测环境] ──▶ 原生 Google Search (官方 Kaggle) / Gemini Grounded Proxy (gbench)
```

### 2.1 三轴认知复杂度分类法（Task Complexity Taxonomy）

论文 Table 2 提出了用于刻画并刻意拉高任务难度的三维认知复杂度框架，将 DeepSearchQA 题目与传统浅层 QA 明确区分开来：

| 认知维度 | 核心子类型 | 传统基准简单题例 | DeepSearchQA 高难题例 |
| :--- | :--- | :--- | :--- |
| **结构化检索（Structured Retrieval / "The Search"）** | 多步检索策略、冷门长尾信息 | 线性单跳事实检索（高冗余）：“法国的首都是什么？” | 依赖图检索（Dependency Graph）：“LaMotte 建堡所在州的哪些城市设有 Amtrak 火车站？” |
| **上下文管理（Context Management / "The Assembly"）** | 整页/多文档综合理解与状态维护 | 短上下文抽取：“总结这篇新闻的第一段。” | 海量上下文“捞针”：“基于这 50 份 PDF 案卷，列出法官就责任上限引用 ‘Section 404’ 的每一处实例。” |
| **逻辑推理（Logical Reasoning / "The Thinker"）** | 分析推理、跨源冲突消解、约束求解 | 简单聚合：“列出市值最大的 5 家公司。” | 推理与排他约束求解：“找出人均《财富》500 强总部数量最高、且不征收零企业所得税的美国州。” |

### 2.2 因果依赖链（Causal Chain）与代表性任务模板

DeepSearchQA 最具工程借鉴价值的造题范式，是把单条 Prompt 编排成**多阶段因果管道（Filter / Rank / Intersect / Exclude）**——每一步的搜索目标集合严格依赖上一步筛选后的输出，迫使 Agent 跨多轮维护全局中间状态。论文 Table 1 与 Table 3 展示了 7 个典型用户画像与任务结构：

1. **四阶段级联漏斗（Relocation Planner）**：先按 2023 Hometrack 65 城房价指数筛选均价低于 £200k 的英国城市 $\to$ 按英国测绘局 2023 Open Greenspace Data 取绿地率 **Top 5** 英格兰城市 $\to$ 按 ONS 2022 年人口调查取就业率 **Top 3** $\to$ 剔除在 2024 年 1 月前引入清洁空气区（Clean Air Zone）的城市。任何中间步漏掉一个候选城或排名出错，后续全盘崩塌。
2. **多属性交集遍历（Vaccination Study）**：基于 2023 年世界银行数据，找出同时满足「人口 100–200 万 $\cap$ 预期寿命 $\ge 75$ 岁 $\cap$ 麻疹免疫率 $\ge 85\%$」且当年不缺免疫数据的**全部国家**，并要求纯逗号列表输出。
3. **跨站多表数值计算与交集（Financial Trend Hunter）**：分别从 `macrotrends.net` 提取 2020–2023 年 NVIDIA 年度股价涨幅，从 `worldometers.info` 提取同期美国 GDP 增长率，求同时满足 `Stock > 125%` 与 `GDP > 2.5%` 的年份集合。
4. **嵌套实体家族归并 + 财报核验（The Video Gamer）**：给定 8 款经典游戏机清单，要求按公司官网/新闻稿合并同系列全部变体销量 $>1$ 亿台 $\to$ 排除掌机并筛出 32 位 CPU 机型 $\to$ 按官方财报核查其母公司截至 2010 年 3 月 31 日总资产超过 1.76 万亿日元的名单。
5. **跨年份连续条件与隐式指标反查（Epidemiologist / Safety Auditor / Demographer）**：如先查 CDC 2019–2020 年美国首要死因，再查该死因死亡率落在 $[229.8, 268.1)$ 区间的全部州；或查 NHTSA 2000–2005 年连续两年及以上每亿英里死亡率低于 1 的州；或查 Statistics Canada 2016 年同时满足 $>30$ 个小人口中心、GDP 正增长且原住民人口 $>50,000$ 的加拿大省/地区。

### 2.3 数据集规模、真实领域分布与 Schema 实证审查

直接核验 Hugging Face 公开文件 `google/deepsearchqa`（`DSQA-full.csv`，pinned revision `b2623f8653065c2672de6d941fc5434cd652376c`），数据集包含 4 列：`problem`、`problem_category`、`answer`、`answer_type`，共 **900 题**。对其做全量统计可揭示若干论文正文未展开的细粒度结构事实：

- **题型配比与空集陷阱**：`Set Answer` 占 **584 题（64.9%）**（包含枚举型 Enumeration 与多子问复合型 Composite），`Single Answer` 占 **316 题（35.1%）**。特别值得注意的是，集合题中有 **4 道题的字面标准答案是 `"None"`**（例如“2020 年 IUCN 红色名录中地中海与黑海满足某条件的近危物种”“2021–22 与 2022–23 两个赛季均首发 $\ge 80$ 场且场均得分低于 17 分并满足附加约束的 NBA 球员”等），专门测试 Agent 在现实答案为空集时敢于判断“确实不存在”而非强行幻觉凑数的能力。
- **17 个领域的真实分布（并非完全均匀）**：论文 Figure 1 强调 17 域覆盖防止领域过拟合，但实测 CSV 分布呈明显头部集中 + 长尾结构：
  - **六大核心域共占 651 题（72.3%）**：`Politics & Government`（148，16.4%）、`Finance & Economics`（132，14.7%）、`Geography`（95，10.6%）、`Education`（94，10.4%）、`Health`（92，10.2%）、`Science`（90，10.0%）；
  - **中腰部七域共占 242 题（26.9%）**：`Other`（65，7.2%）、`History`（44，4.9%）、`Travel`（36，4.0%）、`Media & Entertainment`（29，3.2%）、`Arts`（26，2.9%）、`Technology`（22，2.4%）、`Sports`（20，2.2%）；
  - **极长尾与轻微标签漂移（7 题，0.8%）**：`Current Events`（3）、`Biology`（2）、`Linguistics`（1）、`Arts & Entertainment`（1 — 显然与 `Arts`、`Media & Entertainment` 存在人工标注 taxonomy 未归一化问题）。
- **答案列采用自然语言文本而非 JSON 数组**：`DSQA-full.csv` 中的 `answer` 字段是人工书写的自由格式字符串（如 `'Austria, Switzerland, Singapore'`、`'Times Sq-42 St/Port Authority Bus Terminal, 34 St-Herald Sq, and 14 St-Union Sq'`、`'41% in Minnesota, 41% in South Dakota'`），并非规范化 JSON 列表。这一存储形态直接决定了下游评测必须依赖 LLM Judge 解析原子项并做语义对齐。

### 2.4 时间锚定与三阶段独立盲审流水线

开放实时网页基准的最大天敌是**口径冲突**与**时间漂移**。DeepSearchQA 通过两道前置机制加以收敛：

1. **强制时间锚定与权威静态信源声明**：几乎所有题干都在文本中显式锁定历史统计年份与唯一权威机构（如 2020 Census、2023 World Bank、Eurostat 2022、CDC 2019–2020、官方财报截至 2010 年 3 月 31 日、Statistics Canada 2016），尽量让实网检索退化为“在动态网络中查找静态历史快照”。
2. **三阶段盲审与分歧淘汰（Quality Verification Protocol）**：
   - **Phase 1 — Independent Research**：3 名独立评审员在**不接触原始参考答案**的盲视条件下，各自独立联网检索解题；
   - **Phase 2 — Verification & Comparison**：将 3 份独立结果与出题人提交的真值交叉核对；
   - **Phase 3 — Conflict Resolution**：只要出现任何分歧即触发仲裁，定位究竟是原真值需更新、评审员失误，还是题干本身存在表述歧义——**所有因题干歧义导致分歧的题目在此阶段被直接剔除**。

### 2.5 评测环境协议与搜索后端实现差异

- **官方 Kaggle 协议**：采用原始 `problem` 作为唯一输入消息（无 system prompt、无额外头尾包裹、严禁泄露 `answer_type`），评测环境为开放实时互联网。以 Kaggle 官方 starter notebook 为例，被测模型直接调用原生 `Tool(google_search=GoogleSearch())`，**不设搜索轮次上限、不设工具调用上限、不设 `max_output_tokens` 截断**，搜索循环在模型自主停止或触及上下文窗口极限时结束。
- **`gbench` 开源复现揭示的环境后端差异**（参见同库 [gbench](./gbench.zh.md)）：Google DeepMind 的开源评测框架 `gbench` 在复现 DeepSearchQA 时明确指出，若非原生 Gemini API 模型需要借助代理搜索工具（`gbench` 采用 Gemini Grounded Search 封装 `web_search(query)`，返回的是 Gemini 结合 grounding 改写后的片段而非原始网页正文），被测模型可能直接把整道题转包给搜索工具背后的 Gemini 模型，从而导致成绩混入辅助模型自身的研究能力（因此 `gbench` 强制将此类运行标记为 `leaderboard_comparable: false`）。与 [BrowseComp-Plus](./browsecomp-plus.zh.md) 采用固定离线语料库隔离检索器与模型不同，DeepSearchQA 选择拥抱开放实时互联网以保留最大真实度，代价是牺牲了跨时间与跨搜索后端的绝对可复现性。

---

## 3. 评测体系简述与全面实验结果分析

### 3.1 指标体系概要

DeepSearchQA 采用**“LLM 语义原子对齐 + 确定性集合代数”**的两步判分：使用零样本 `gemini-2.5-flash` 将模型回答与真值集合 $G_i$ 对齐，输出逐项布尔字典 `Correctness Details` 与多余幻觉列表 `Excessive Answers`，再确定性计算每题的 Precision $P_i = |S_i \cap G_i| / |S_i|$、Recall $R_i = |S_i \cap G_i| / |G_i|$ 与核心排序指标 $F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$（单答案题退化为 0/1 精确匹配），同时将每道题划入四个互斥状态：**Fully Correct**（$S_i = G_i$，Kaggle 榜单主指标）、**Fully Incorrect**（$S_i \cap G_i = \emptyset$）、**Partially Correct**（$\emptyset \neq (S_i \cap G_i) \subset G_i$）与 **Correct with Extraneous Answers**（$G_i \subset S_i$，专抓全召回但掺入多余项的对冲行为）。

### 3.2 主实验结果（Table 4，Kaggle 独立评测，900 题全集）

| 排名 | 模型 / Agent | Fully Correct ($\uparrow$) | Fully Incorrect ($\downarrow$) | Correct with Extraneous ($\downarrow$) | 集合 $F_1$ ($\uparrow$) | $F_1 - \text{FC}$ 落差 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | **Gemini Deep Research Agent** | **66.09 ± 3.16** | **9.95 ± 2.00** | 10.30 ± 2.03 | **81.90** | 15.81 pp |
| 2 | **GPT-5 Pro High Reasoning** | 65.18 ± 3.11 | 14.13 ± 2.28 | 8.12 ± 1.79 | 78.98 | 13.80 pp |
| 3 | **GPT-5 High Reasoning** | 59.41 ± 3.21 | 19.91 ± 2.61 | 6.56 ± 1.62 | 73.24 | 13.83 pp |
| 4 | **Gemini 3 Pro Preview** | 56.56 ± 3.24 | 12.78 ± 2.18 | 9.89 ± 1.95 | 76.86 | 20.30 pp |
| 5 | **o3 Deep Research** | 44.24 ± 3.27 | 20.09 ± 2.64 | 11.74 ± 2.12 | 66.45 | 22.21 pp |
| 6 | **o4 Mini Deep Research** | 40.36 ± 3.21 | 24.19 ± 2.80 | 7.80 ± 1.76 | 61.76 | 21.40 pp |
| 7 | **Gemini 2.5 Flash** | 25.92 ± 2.86 | 45.27 ± 3.25 | 5.90 ± 1.54 | 42.99 | 17.07 pp |
| 8 | **Claude 4.5 Opus** | 24.01 ± 2.89 | 50.66 ± 3.39 | 4.18 ± 1.36 | 40.20 | 16.19 pp |
| 9 | **Claude 4.5 Sonnet** | 16.04 ± 2.40 | 64.25 ± 3.13 | 2.90 ± 1.10 | 27.85 | 11.81 pp |
| 10 | **Claude 4.5 Haiku** | 12.78 ± 2.18 | 71.00 ± 2.96 | 1.89 ± 0.89 | 22.24 | 9.46 pp |

*(注：数值后为 95% 置信区间半宽；表末列为基于原表计算的 $F_1$ 与 Fully Correct 差值，直观体现“最后一英里”鸿沟。)*

### 3.3 四项核心实验发现

1. **迭代型深研 Agent 优于单体推理模型，且尾部灾难率分化显著**：Gemini Deep Research Agent（推理核心为 Gemini 3 Pro + 多步搜索强化学习）在全对率上大幅领先单体 Gemini 3 Pro Preview（**66.09% vs 56.56%**，+9.53 pp）；虽然它与 GPT-5 Pro High Reasoning 的全对率在统计上接近（66.09% vs 65.18%），但 Gemini Deep Research 在避免彻底搜偏方面优势显著——Fully Incorrect 率仅 **9.95%**，远低于 GPT-5 Pro 的 **14.13%**，同时推理成本更低。
2. **存在陡峭的“硬推理阈值（Step-Function Drop）”**：从旗舰级推理 Agent 降级到轻量模型并非平滑线性折损，而是**阶跃式崩塌**。Gemini 2.5 Flash 的 $F_1$ 几乎腰斩至 42.99%，Fully Incorrect 率飙升近 5 倍至 **45.27%**；Claude 4.5 Opus / Sonnet / Haiku 的 Fully Incorrect 率更是逐级恶化至 50.66% / 64.25% / 71.00%。论文指出，低于某一参数/推理阈值时，多步因果链极易在早期环节发生**轨迹发散（Trajectory Divergence）**，一路搜偏导致最终零命中。
3. **13–22 个百分点的“最后一英里”鸿沟（The Last Mile Problem）**：即便头部模型 $F_1$ 已达 77%–82%，其严格全对率仍落后 13–20+ 个百分点（例如 Gemini 3 Pro Preview $F_1$ 76.86% 但全对率仅 56.56%；o3 Deep Research $F_1$ 66.45% 但全对率仅 44.24%，Extraneous 率高达 11.74%）。这证明在多元素集合检索中，**补齐最后 1–2 个长尾冷门实体**（抗 under-retrieval）与**准确裁掉 1–2 个似是而非的邻近项**（抗 over-retrieval / hedging）是比“找到大半答案”困难得多的硬骨头。
4. **测试时并行采样（Pass@$n$）带来强劲单调收益**：据论文 Section 4 与官方发布博客补充说明，在 **200 题子集**上对 Gemini Deep Research Agent 扩大测试时采样次数 $n$，严格全对率呈显著单调上升：**$n=1$ 为 67.18% $\to$ $n=2$ 为 74.51% $\to$ $n=4$ 为 81.72% $\to$ $n=8$ 为 85.71%**（仅将采样翻倍即可净增 +7.33 pp）。这说明前沿深研模型在单次轨迹中经常因路径偶然性遗漏某些分支，多路径探索与交叉验证蕴含巨大提分空间。

---

## 4. 典型失效案例深度拆解与方法局限

### 4.1 顶尖模型的三类真实失效剖析（Table 5）

论文 Table 5 精选了榜首两强（Gemini Deep Research Agent 与 GPT-5 Pro High Reasoning）在具体难题上的失败原文，直观暴露了数据构造与工具链设计中极易被忽视的真实瓶颈：

| 失败模式 | 题目核心要求 | 真实出错机制与片段 |
| :--- | :--- | :--- |
| **定量估算幻觉（Quantitative Estimation Error）** | 按 Eurostat 2022 数据，找出**不濒临地中海**、且**空/海/内河/铁/公五种货运均非零**的欧盟国家中，年度总货运量（千吨）最低者。 | **Gemini Deep Research** 准确筛出了满足条件的国家候选集，但未能找到精确货运吨位表格，转而靠“保守估算”硬排座次（*“Even a conservative estimate places this in the tens of millions ... Total Estimated Tonnage”*），导致最终排序出错。 |
| **工具能力受限引发早停（Tool Call Limitation）** | 按美国交通统计局（BTS）数据，找出 2023 $\to$ 2024 年准点率排名至少提升 1 位、且 2024 准点率在 77.0%–81.5% 之间的主要机场 IATA 代码。 | **GPT-5 Pro** 找到了存放完整数据的官方 Excel 文件，但因会话工具不支持直接解析 `.xlsx` 而立刻放弃停搜（*“only as an Excel download, and I can't open Excel files directly in this chat.”*）；Gemini Deep Research 遇到同一障碍后尝试寻找替代网页来源并拿到部分正确。 |
| **否定约束过滤与停止准则失效（Stopping Criterion Failure）** | 列出 Sherardian Library（`MSS. Sherard 26-448`）“植物学家个人文献”中**从未担任过 Sherardian Professor of Botany** 的所有植物学家全名（按馆藏顺序）。 | **GPT-5 Pro** 精准检索出了该馆藏节的全部植物学家原名单，却未能对列表中的每个人逐条核查否定约束（“never held the position”），原样照搬字母顺序输出，直接暴露出多步集合收尾验证的断层。 |

### 4.2 基准的固有局限与适用边界

1. **纯结果黑盒评估的归因盲区**：不强制采集也不评估中间轨迹（查询词序列、访问 URL、每步筛选的中间集合），无法区分“严谨多步推理”与“低效穷举/参数记忆蒙对”，也无法在实验层面把错因精细拆分为“检索失败 vs 文件解析失败 vs 逻辑交集失败”。
2. **实时网页的静态假设脆弱性**：即便通过年份与机构强锚定，政府/机构网站改版、URL 失效、统计口径事后修订仍会缓慢侵蚀真值，需定期人工维护；同时该策略也天然排除了“列出某委员会现任全部成员”这类真正动态变化的实时列表任务。
3. **等权集合计分假设**：当前对真值集合中所有元素一视同仁，难以区分“核心必答实体”与“边缘争议实体”，论文也在 Future Work 中提出未来可引入分级相关性与 nDCG 等排序感知指标。
4. **开放网跨 Harness 可比性隐患**：无固定离线语料隔离意味着搜索引擎排序随时间微调、不同模型所挂载的搜索工具能力不对称（例如能否下载解析 PDF/Excel、是否经由二层模型改写摘要），都会直接成为评测成绩的混淆变量。

---

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 用“因果依赖链 + 多源约束交集”打破单点检索基准的饱和天花板

- **论文锚点**：DeepSearchQA 用“Filter A $\to$ Rank Top-$k$ B $\to$ Filter C $\to$ Exclude D”级联管道与跨站 $A \cap B \cap C$ 集合交集，将任务从单点“捞针”升级为“跨源汇集 + 实体去重 + 停止准则”三维压力测试，使得连旗舰模型也在 $F_1$ 与全对率之间留出 13–20 pp 的可测量上升空间，且轻量模型出现阶跃式崩溃（区分度极强）。
- **落地做法**：在我们构建检索、调研或数据合成类 Benchmark（如结合 [WideSearch](./widesearch.zh.md) 的宽表收集与 DeepSearchQA 的深链过滤）时，应建立标准化的**四算子造题模板库**：① 阈值筛选（Filter）、② 相对排序截断（Top-$k$ Rank）、③ 跨源集合交集（Cross-Source Intersection）、④ 否定/排他约束（Exclusion / Negation）。特别要像 Sherardian Library 案例一样加入**否定约束**，它能精准击穿“找到母表即停”的伪深度搜索策略。
- **边界与避坑**：因果链条不宜无休止叠加超过 4–5 跳——若前两跳的统计口径存在微小歧义（如是否含海外领地、是否四舍五入），误差会在后续排序与交集步骤中指数级放大，导致整题失去唯一客观真值。

### 5.2 实时开放网 vs 固定离线语料的工程权衡：若必须连实网，强锁“时间 + 机构 + 档案格式”

- **论文锚点**：DeepSearchQA 选择真实开放网，通过显式锚定历史周期（2020 Census、Eurostat 2022 等）与唯一权威机构（CDC、NHTSA、Statistics Canada）抑制时间漂移；但 BTS 机场案例同时暴露了“关键数据仅以 Excel 附件存在”带来的工具不平等问题。
- **落地做法**：
  - 若目标是测**闭环模型规划与检索算法本身的可复现对比**，优先采用 [BrowseComp-Plus](./browsecomp-plus.zh.md) 式的**固定离线语料库**，彻底剥离搜索引擎变动与外部页面下线风险；
  - 若业务场景必须基于**开放实时互联网**建题，出题规范必须强制三条硬约束：① 每题显式锚定历史静止时间窗口；② 显式声明唯一权威信源消除多站数据打架；③ **主动审计数据源文件形态**（HTML 表格 vs PDF vs Excel/CSV），明确约定“基准是否意在考核附件解析工具”——若不考核，出题审核期即应剔除必须下载 `.xlsx` 才能获取精确数值的题，避免工具缺失污染推理评估。
- **边界与避坑**：即便强锚定历史年份，政府站点 URL 迁移与数据勘误仍不可避免；建议在构建数据集同步落盘一份**证据 URL 快照与 Wayback/本地存档哈希**，定期跑自动化死链巡检与真值保活。

### 5.3 引入“三阶段盲审淘汰 + 合法空集（`"None"`）题”，拉高真值信度与停止准则含金量

- **论文锚点**：DeepSearchQA 的三阶段质量协议要求 3 名评审员在**不看参考答案**的情况下独立解题，凡因题干歧义引发分歧者直接淘汰；同时全集刻意保留了 4 道合法标准答案为 `"None"` 的集合题，直接测试 Agent 能否区分“没搜到”与“真不存在”。
- **落地做法**：
  1. 在我们的数据验收流水线中，**绝对禁止“审核员看着参考答案点头确认”的确认偏误式质检**——至少安排 2–3 名独立标注员（或异构前沿 Agent + 人工仲裁）盲做复现，把“盲做分歧率”作为直接淘汰歧义题的硬门禁；
  2. 在所有集合/检索类 Benchmark 中系统性注入 **3%–5% 的“合法空集（None）”负例题**，并用严格规则确保其非“不可查”而是“在指定权威全集上逐条核验后确无满足者”，防止模型学会“宁可乱编几个也绝不答空”的投机先验。
- **边界与避坑**：空集题若缺乏严格权威全集边界（例如全网开放式问“有哪些 X”却没有封闭母集可穷举），会变成哲学上不可证伪的“无解烂题”；空集题必须建立在**有限封闭母集**（如某赛季全部 NBA 球员、某年份 IUCN 名录）上才成立。

### 5.4 从 `DSQA-full.csv` 实证审查吸取的数据 Schema 与元信息卫生教训

- **论文锚点**：实测 `DSQA-full.csv` 暴露出三个微小却极具代表性的 Builder 工程细节：① 17 个 `problem_category` 中出现 `Arts`、`Media & Entertainment`、`Arts & Entertainment`（1 题）等标签不规范与严重长尾（前 6 域占 72.3%，后 4 域合计仅 7 题）；② `answer` 字段以自由逗号文本存储，导致必须靠 LLM 拆分原子项；③ 4 道 `"None"` 答案若用 `pandas.read_csv()` 默认读取会被静默吃成 `NaN`。
- **落地做法**：
  1. **强约束 Schema**：设计多元素答案数据集时，除保留人类可读摘要外，真值字段必须存为**结构化 JSON 数组**（含实体规范名 `canonical` + 合法别名 `aliases`），且领域标签用 Enum 严格校验、合并少于 15 题的碎片类别；
  2. **空集显式编码**：绝不把空集存成字面字符串 `"None"` 或 `"null"`，统一使用结构化空数组 `[]` 与独立布尔字段 `is_empty_set: true`，从源头消灭 `pandas` / JSON 解析器陷阱；
  3. **题型元信息物理隔离**：参考 DeepSearchQA 在数据集中保留 `answer_type` 供 Judge 与分层诊断使用，但在推理接口层**强制剥离该列**，防止任何模型或评测脚手架无意间将“本题是单答还是多答”泄露进 Prompt。

### 5.5 测试时计算（Pass@$n$）对自动造题难筛与“工具预算”设定的双重启示

- **论文锚点**：Gemini Deep Research 在 200 题子集上将采样从 $n=1$ 增至 $n=8$，全对率从 **67.18% 飙升至 85.71%**；同时 `gbench` 明确警告，DeepSearchQA 协议不设轮次与输出上限，失控循环会消耗海量搜索调用与 Token。
- **落地做法**：我们在用前沿模型做“自动化难度预筛（剔除过易题）”或“合成参考解”时，不能只看单次 $n=1$ 失败就认定题目不可解——应结合 $n=4\sim 8$ 并行采样区分**“路径偶然遗漏的可解难题”**与**“真正无解/坏题”**；另一方面，正式发布的评测协议必须把工具调用次数、外部搜索后端类型与上下文截断状态记录为显式元数据（参考 `gbench` 的 `tool_rounds`、`search_backend_calls` 与 `tool_loop_end`），以便在控制成本的同时横向审计“性能提升究竟来自算法更聪明，还是单纯烧了 10 倍搜索次数”。

---

## 6. 原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 2，DeepSearchQA）
- 论文原文（arXiv 2026）：<https://arxiv.org/abs/2601.20975>（HTML 全文：<https://arxiv.org/html/2601.20975>）
- Google 官方发布博客（2025-12-11）：<https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- 官方数据集与 Kaggle 排行榜：<https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google DeepMind `gbench` 评测协议工程文档：<https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
- 核验范围：已逐字核验 `arXiv:2601.20975` HTML 全文（含 Tables 1–5 与 Appendix A 判分提示词）、Google 官方发布博客、`gbench` `deepsearch_qa.md`、Hugging Face 数据集卡片及 `DSQA-full.csv` 原始 900 条记录统计。
