---
title: 'WideSearch: Benchmarking Agentic Broad Info-Seeking'
short_name: WideSearch
year: 2025
authors: Ryan Wong, Jiawei Wang, Junjie Zhao, Li Chen, Yan Gao, Long Zhang, Xuan Zhou, Zuo Wang, Kai Xiang, Ge Zhang, Wenhao Huang, Yang Wang, Ke Wang (ByteDance Seed)
tags:
- Rubric 设计
- Judge 校准与对齐
- 确定性验证
category: 12-knowledge-retrieval-benchmark
one_liner: 200 题宽表查全基准，以主键语义 Join、列级混合批处理判分与逐题 ≥95% 人机校准打造结构化评测标杆。
links:
  paper: https://arxiv.org/abs/2508.07999
  code: https://github.com/ByteDance-Seed/WideSearch
  blog: https://widesearch-seed.github.io/
  dataset: https://huggingface.co/datasets/ByteDance-Seed/WideSearch
---

# WideSearch: Benchmarking Agentic Broad Info-Seeking

[English](./widesearch.md) | **中文**

> **核心提要**：**WideSearch**（ByteDance Seed，arXiv 2025）面向“宽搜索（Broad Info-Seeking）”任务——要求搜索 Agent 联网穷举并填充动辄数百至数千原子单元格的客观结构化 Markdown 表格（200 道中英双语任务，单题中文均值 2,001.2 格、英文均值 938.6 格）。从评测与裁判设计（Judge）视角看，WideSearch 是**大规模结构化交付物自动验收的工程标杆**：(1) **三阶段混合表格评判流水线**——语法与列数强校验（违约即 0 分）→ LLM 仅做非位置语义列名/主键映射对齐后执行确定性 Pandas Inner/Outer Join → 按列配置的混合验证路由（能用精确匹配、数值相对容差、日期容差、域名集合规则的列坚决不用 LLM，仅对高词面变体列按列批处理调用带专属自然语言 `criterion` 的二元 LLM Judge）；(2) **逐题 ≥95% 人机一致率前置校准闭环**——在 200 题跨四款不同裁判模型（含非思考模型）上取得 **97.8%–98.3%** 单元格级专家一致率；(3) **三粒度解耦指标（整表 SR + 行级 Row F1 + 格级 Item F1）× 三种采样聚合（`Avg@N / Pass@N / Max@N`）**，既用极严苛的 SR（顶尖 Multi-Agent 仅 5.1%，单人人类仅 20.0%）防止高分饱和，又借 Row/Item Precision-Recall 解耦精准定位“查全不足”的核心短板。同时，对官方 `src/evaluation/{evaluation,metric_utils}.py` 源码的一手审计也揭示了去重与主键映射顺序、URL 仅比对域名、`date_near` 双空值放行及超长单列批量判分截断风险等四项极具价值的实战避坑细节。

---

## 一、研究背景与结构化宽表评判的核心难点

在搜索 Agent 评测谱系中，WideSearch 填补了“窄范围深推理寻宝（DeepSearch）”与“广范围主观长报告（DeepResearch）”之间的空白象限——**广范围 × 客观原子事实**。每道任务给出查询 $Q$ 与目标表结构 $S = \{C_1, \dots, C_m\}$，要求 Agent 联网找齐全部实体 $E = \{e_1, \dots, e_n\}$ 并填满 $n \times m$ 的 Markdown 表格（经 30 人双盲人工研究实测，单题平均耗时 2.33 小时、查阅 44.10 个独立网页，中文均 2,001.2 格、英文均 938.6 格，9 题超过 5,000 格）。

对这样一张动辄上千单元格的交付物做自动化评判，传统 Judge 方案会遭遇三重崩溃：

1. **直接扔给 LLM 整体打分必然失真**：面对 1,000–5,000 个单元格的两张大表，LLM 既数不清漏了哪几行、多了哪几行，也会因长上下文注意力衰减出现严重幻觉与分数漂移；
2. **纯字符串精确比对又会大面积误杀**：真实网页检索结果天然存在无害词面变体——例如列名多加了 Markdown 加粗符 `**University**`、主键实体写成 `"Harvard"` vs `"Harvard University"`、日期写成 `"July 4th, 2024"` vs `"2024-07-04"`、百分比写成 `"5.2%"` vs `"0.052"` 或多语言译名别名；
3. **单一二元指标无法诊断局部进步**：在数千单元格规模下，“整表零错漏”极其严苛（即便单人人类不限时也仅 20.0% 成功率，顶尖 Agent 仅 5.1%），若只有二元 Pass/Fail，绝大多数模型都会挤在 0%–4% 之间完全拉不开区分度。

WideSearch 通过**“规则定骨架、LLM 仅消歧、逐列分治批处理、三粒度解耦汇总、逐题 ≥95% 前置人机校准”**五重设计，彻底破解了上述三大难题。

---

## 二、混合表格自动判分流水线与源码级机制拆解（Judge 核心）

结合论文 §3.5、Appendix 11 及官方开源代码 `src/evaluation/evaluation.py`、`src/evaluation/metric_utils.py` 和 HuggingFace 真实任务配置（如 `ws_en_001`），WideSearch 的端到端评判架构如下：

```text
Agent 输出文本 ──▶ extract_dataframe() 解析 Markdown 表格
  │
  ├─▶ [Stage 1 · 语法与列结构强校验（Fail-Closed = 0 分）]
  │     1) 无法解析为合法 Markdown 表格 ──▶ 直接判 0.0
  │     2) norm_column() 标准化列名；若列名集合 ≠ required_columns：
  │        调用 LLM primary_key_preprocess（Mapping Prompt）做语义列名映射重命名
  │     3) 映射后若仍与 required_columns 集合不一致 ──▶ 直接判 0.0！
  │
  ├─▶ [Stage 2 · 预处理归一化 + 主键语义映射 + 确定性表 Join]
  │     1) 数值列类型对齐（int/float 统一转 float 再转 str）；按 unique_columns 去重
  │     2) 对配置了 llm_judge / exact_match 的主键列 unique_columns：
  │        调用 LLM primary_key_preprocess 做【非位置语义词表映射】（仅映射等价实体，保留 *_before_map 审计列）
  │     3) 逐列执行 eval_pipeline 注册预处理器：extract_number / norm_str / norm_date
  │     4) 快捷路径：若行列形状完全一致且排序后 DataFrame 完全相等 ──▶ 整表 score = 1.0
  │     5) 确定性 pd.merge(..., on=unique_columns)：
  │        • how="inner" ──▶ 匹配实体行集合（进入逐格评分）
  │        • how="outer" ──▶ 显式切分并落盘多出行 (FP) 与遗漏行 (FN) 至审计 CSV
  │
  ├─▶ [Stage 3 · 列级路由混合核验（Deterministic Rules + 按列批处理 LLM Judge）]
  │     • 主键列（unique_columns）：inner join 命中行直接赋 1.0 ("key_match")
  │     • 非主键列：按该列在 eval_pipeline 中预标定的验证器路由：
  │       ├─ 规则验证器（零 API 成本）：exact_match / url_match / in_match / number_near / date_near
  │       └─ 按列批处理 LLM Judge（llm_judge_column，默认 GPT-4.1-2025-04-14）：
  │          将整列匹配对 {"idx_0": {"response": r, "target": t}, ...} + 列专属 criterion 一次送评，
  │          要求逐项 CoT 分析后输出严格 0/1 JSON {"idx_k": 0|1}（解析失败 fail-closed 赋 0）
  │
  └─▶ [Stage 4 · 三粒度指标汇总 + 多次运行聚合]
        • Row TP = Σ_i min_j score(i, j)（整行所有列全为 1.0 才算 1 条 Row TP）
        • Item TP = Σ_i Σ_j score(i, j)（匹配格总和；分母分别除以预测/真值总格数 n×|S|）
        • SR = 1 iff Row P=R=F1=1.0 且 Item P=R=F1=1.0
        • 跨 N 次运行输出：Avg@N / Pass@N (SR) / Max@N (Row & Item F1)
```

### 2.1 注册预处理器与列级验证器全谱（源码核验 `metric_utils.py`）

在 HuggingFace 官方数据（例如 `ws_en_001` 大学排名与申请表）中，每个任务自带 JSON 格式的 `eval_pipeline`，按列声明预处理链与校验器。源码共注册了 **3 个预处理器**与 **6 类验证器**：

| 组件类别 | 注册名称 | 源码精确实现逻辑与设计要点 |
| :--- | :--- | :--- |
| **预处理器** | `extract_number` | 去千分位逗号后正则抽取首个带符号小数/百分数；无数字返回 `"NULL"` |
| **预处理器** | `norm_str` | 转小写、去首尾空白、去全部空格与 Markdown 加粗星号 `*` |
| **预处理器** | `norm_date` | 用 `dateparser.parse(..., PREFER_DAY_OF_MONTH="first")` 统一格式化为 `YYYY-MM-DD` |
| **确定性验证** | `exact_match` | 忽略大小写的严格字符串相等（用于标准化排名、离散编码、主键等） |
| **确定性验证** | `url_match` | 正则抽取全部 `http(s)://...` 链接并比较**域名集合** `set(urlparse(url).netloc)` |
| **确定性验证** | `in_match` | 子串包含匹配（`response in target`） |
| **确定性验证** | `number_near` | 自动将 `%` 除以 `100.0` 归一化；校验相对容差 `abs(resp - tgt) <= abs(tgt) * criterion`；双非数字时要求 `resp == tgt` 才通过 |
| **确定性验证** | `date_near` | 用 `dateparser` 解析后允许 `abs((resp_date - tgt_date).days) <= 31`（容忍月粒度或轻微日期差） |
| **语义批验证** | `llm_judge_column` | 仅用于高词面变体列（如申请截止日期表述、多档申请费、场所译名），每列附带专属细则 `criterion`（例如 `ws_en_001` 的 `applicationfee` 规定 *“若参考答含多项费用，必须全部涵盖”*），按列打包为 `idx_0..k` 一次调用 LLM 先逐项推理再输出严格 `0/1` JSON |

### 2.2 为什么主键语义映射（`primary_key_preprocess`）是表格评测的胜负手

在宽表评测中，行顺序任意打乱、实体别名丛生（如 `"MIT"` vs `"Massachusetts Institute of Technology"`，或带 Markdown 粗体修饰的实名）。WideSearch 绝不让 LLM 直接对整张表打分，而是把 LLM 精准限制在一个极窄、极可审计的子任务上——**词表级非位置语义映射（Vocabulary Alignment）**：
- 输入仅是两列字符串列表：`response` 主键词表与 `reference` 真值主键词表；
- Prompt 明确指示：**只做语义对齐，绝不做位置对齐**；若某预测实体在真值词表中存在语义等价项，则映射为真值标准字符串；若不存在等价项（即多出来的假阳性实体），则保留原值不强行乱配；
- 代码将映射前原值完整备份到 `<col>_before_map` 列并导出审计 CSV，再通过完全确定性的 `pd.merge(..., how="inner" / "outer")` 切分出匹配行、FP 与 FN。这一设计把 LLM 的不确定性压缩到最低，同时保证了后续所有统计指标（Row/Item Precision & Recall）的绝对数学严密性。

### 2.3 三粒度指标数学定义与“逐题 ≥95% 人机校准”协议（§3.5.2 & §4.3）

设真值表行数为 $N_{\text{gt}}$、预测表去重后行数为 $N_{\text{pred}}$、列数为 $m = |S|$，内连接匹配行集合为 $I$，单格得分 $s_{i,j} \in \{0, 1\}$（主键列恒为 1）：

- **Row-level TP / Precision / Recall / F1**：
  $$\text{TP}_{\text{row}} = \sum_{i \in I} \min_{1 \le j \le m} s_{i,j},\quad P_{\text{row}} = \frac{\text{TP}_{\text{row}}}{N_{\text{pred}}},\quad R_{\text{row}} = \frac{\text{TP}_{\text{row}}}{N_{\text{gt}}}$$
  可见 Row F1 对单行内任意一列错误均实行“一票否决”，严格衡量**完整实体记录的端到端保真度**。
- **Item-level TP / Precision / Recall / F1**：
  $$\text{TP}_{\text{item}} = \sum_{i \in I} \sum_{j=1}^{m} s_{i,j},\quad P_{\text{item}} = \frac{\text{TP}_{\text{item}}}{N_{\text{pred}} \cdot m},\quad R_{\text{item}} = \frac{\text{TP}_{\text{item}}}{N_{\text{gt}} \cdot m}$$
  平滑捕捉局部信息采集进度，并天然惩罚多预测的假阳性行（增大 $N_{\text{pred}} \cdot m$ 压低 $P_{\text{item}}$）与漏掉的假阴性行（不贡献 $\text{TP}_{\text{item}}$ 压低 $R_{\text{item}}$）。
- **Table-level Success Rate（SR）**：当且仅当 $P_{\text{item}} = R_{\text{item}} = F1_{\text{item}} = 1.0$ 且 $P_{\text{row}} = R_{\text{row}} = F1_{\text{row}} = 1.0$ 时 $\text{SR} = 1$，否则为 $0$。

**逐题 ≥95% 前置校准与跨裁判模型验证（Table 3）**：
1. 在数据入库前（Stage 5），每道题都必须通过 `evaluatation_consistency()` 函数检验——将自动判分结果表与人类专家精标结果表按 `unique_columns` 做 **Outer Join**，逐格检查每一评分列 `df[col+"_auto"] == df[col+"_human"]` 并取各列均值；**凡单题人机一致率 < 95%，立即打回修改题干、真值表或列 `criterion`**，直至全库 200 题全部达标！
2. 正式发布后，作者为全库 200 道题各随机抽取 1 份商业 Agent 回答（共 200 份）由人类专家逐格精标，横向切换 4 款不同裁判模型驱动同一评判流水线，结果惊人稳健：

| 裁判模型（Judge LLM） | 思考模式 | 单元格级人机一致率（%） | 关键结论 |
| :--- | :---: | :---: | :--- |
| **OpenAI o4-mini** (`o4-mini-2025-04-16`) | 推理模型 | **98.3%** | 最高一致率 |
| **Gemini 2.5 Pro** (`gemini-2.5-pro-preview-06-05`) | 推理模型 | **98.1%** | 跨家族高度稳定 |
| **GPT-4.1** (`gpt-4.1-2025-04-14`，默认) | 非思考模型 | **98.0%** | 性价比最优默认裁判 |
| **Doubao-Seed-1.6 (Non-Thinking)** | 非思考模型 | **97.8%** | **证明流水线几乎不依赖强推理裁判** |

四款跨家族、跨思考/非思考范式的模型一致率全部落在 **97.8%–98.3%** 极窄区间（最大差仅 0.5pp），说明评判精度主要由“确定性规则 + 窄域语义映射 + 清晰列级 Criterion”结构本身兜底，而不是靠昂贵推理模型硬猜。

---

## 三、核心实验结果与评价指标的诊断威力

### 3.1 多粒度指标如何协同刻画系统差距（Tables 2 & 5）

| 系统范式与代表模型 | SR Avg@4 / Pass@4 | Row P / R / F1 (Avg@4) | Item P / R / F1 (Avg@4) | 诊断揭示 |
| :--- | :---: | :---: | :---: | :--- |
| *Single Agent* | | | | |
| OpenAI o3 | **4.5%** / **9.0%** | 40.07 / 32.25 / **34.00** | 62.79 / 49.76 / 52.61 | 整表与行级最强，但格级召回不足 50% |
| Claude Sonnet 4 (Thinking) | 2.3% / 5.0% | 36.46 / 30.52 / 31.69 | **67.44** / **55.26** / **57.89** | 单元格精准与召回双最高，输在尾格瑕疵 |
| DeepSeek-R1 | 0.4% / 1.5% | 28.09 / 18.72 / 20.66 | 57.31 / 37.22 / 41.26 | 工具调用极少（2.91 次搜索），召回坍塌 |
| *Multi-Agent* | | | | |
| **OpenAI o3** | **5.1%** / **9.5%** | **43.70** / 36.14 / 37.80 | 67.22 / 54.51 / 57.31 | 全场最高 SR（英文 Pass@4 达 13.0%） |
| **Claude Sonnet 4 (Thinking)** | 3.6% / 6.5% | 42.31 / **37.56** / **38.49** | 68.60 / **60.48** / **62.17** | Row/Item F1 双第一（Max@4 达 52.2 / 73.1） |
| Kimi K2 | 3.0% / 6.5% | 40.35 / 35.06 / 36.22 | **69.15** / 58.78 / 61.15 | 多智能体跃升最显著（SR 1.1%→3.0%） |
| *商业端到端浏览* | | | | |
| Gemini 2.5 Pro (Web) | **4.3%** / **8.0%** | 40.84 / 35.51 / 36.63 | 67.72 / 56.69 / 59.05 | 唯一逼近 Multi-Agent 的商业网页端模式 |
| *单人人类基线（20 题）* | **20.0%** / — | — / — / **69.2** | — / — / **82.4** | 单人同样受制于千格零失误约束 |

### 3.2 指标与轨迹联动揭示的三项关键裁判洞察

1. **三层指标呈现陡峭的“倒金字塔失真漏斗”**：以 Multi-Agent Claude Sonnet 4 为例，**Item F1 62.2% → Row F1 38.5% → SR 3.6%**。测试时扩展实验（Single-Agent Kimi K2，$N=1 \to 128$，Figure 7）更放大了这一现象：**Item F1 (`Max@128`) 逼近 80%，但 SR (`Pass@128`) 仍不足 20%**！这证明如果只用 Item F1，会误以为搜索 Agent 已经接近解决任务；如果只用 SR，又会以为所有模型都在 0%–5% 毫无进展——唯有三层同屏联报，才能同时提供科研梯度信号与工业可靠性底线。
2. **Precision/Recall 拆解直指“查全不足”核心病灶**：Table 5 在 7 模型 × 2 架构 × 中英分集共几十组数据中无一例外显示 `Precision > Recall`（普遍高出 8–20 个百分点），配合轨迹误差分析直接对应了“查询拆解遗漏属性列（如 `ws_en_001` 漏查截止日期与申请费）”与“遇聚合数据即放弃遍历（非洲各国 GDP）”两大系统性短板。
3. **商业 DeepResearch 产品的“格式不服从”盲区**：论文坦言原本想评专用 DeepResearch 商业系统，却发现它们普遍忽视单表指令、吐出带多张表的长篇报告，在 Stage 1 即被直接判 0——揭示了当前偏重主观长文评测的 DeepResearch 系统在**严格结构化指令遵循（Structured Instruction Following）**上的严重退化。

---

## 四、源码级判分器审计：四项边界缺陷与潜在风险

深入审计 `ByteDance-Seed/WideSearch` 的官方评测源码（`evaluation.py` 与 `metric_utils.py`）及实时评测设定，我们也发现了四项值得 Judge 设计者高度警惕的细微工程漏洞与局限：

1. **去重先于主键语义映射引发的“多对一映射重复行”隐患（`evaluation.py` L150–171）**：
   - 源码在 L150 先执行 `response_df.drop_duplicates(subset=unique_columns)`，然后在 L162 才调用 `primary_key_preprocess` 将别名实体映射为真值标准主键，之后直接做 `pd.merge(..., how="inner")` 而**未在映射后再次去重**！若模型误将同一实体以两种拼写输出两行（如 `"Harvard"` 与 `"Harvard Univ."`），映射后两者同变为 `"Harvard University"`，Inner Join 会把这两行都与真值匹配，理论上可能令单实体贡献双倍 `tp_by_item`（极端情况下甚至使 Recall 虚高）。
2. **规则验证器的两处边界宽松漏洞（`metric_utils.py`）**：
   - `date_near`（L145–147）：当预测值与真值**均无法解析为日期**（如真值为 `"NA"`，模型胡写 `"Unknown format"`）时，代码直接返回 `1.0` 而未像 `number_near`（L115）那样检查 `response == target`；且 31 天固定容差在精确到日的历史事件（如具体演唱会日期）上偏宽（实际任务若需精确日匹配应配置 `exact_match` 或 `norm_date + exact_match`）。
   - `url_match`（L74–77）：仅比对提取出的 URL **域名集合（`netloc`）**，不校验路径深度，且若预测与真值均不含合法 `http(s)://` 链接（`set() == set()`）会返回 `1.0`。
3. **整列单次批处理 LLM Judge 在超长表下的截断风险（`metric_utils.py` L344–379）**：
   - `llm_judge_column` 把整列所有匹配行打包进**单次** LLM 调用中要求逐行分析并输出全部 `idx_k` 的 JSON。虽然大幅降低了小/中表的 API 次数，但面对 500+ 行超长表（如 2010–2025 全部巡演场次），单次调用极易触发输出 token 上限截断导致 `parse_markdown_json` 返回 `None`，从而触发 fail-closed **将整列全部清零**！稳健工程实践应对大列执行分块批处理（chunk size = 20–50 行）。
4. **实时 Web 环境的外部漂移**：评测依赖实时 Bing Search API 与活网页，未绑定离线网页快照，网页内容更新或链接失效会对跨季度复现造成难以完全消除的环境噪声。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 将“逐题 Judge-Human ≥95% 一致率”升级为基准出厂的硬性准入门禁

- **论文锚点**：WideSearch 最具示范价值的裁判工程实践在于 Stage 5 闭环与 `evaluatation_consistency()`——不是在全库建完后算一个笼统相关系数了事，而是用真实 Agent 跑出脏回答，**逐题**按主键 Outer Join 比对自动判分器与人类专家的单元格一致率，任何低于 **95%** 的题目立刻打回修订题干、真值表或列级 `criterion`，最终在 4 款不同裁判模型上达成 **97.8%–98.3%** 稳定一致率。
- **落地做法**：在我们的 Judge 验收规范中，应将**“逐题/逐子集人机一致率门禁”**标准化为三步验收流水线：
  1. 抽取真实强/中/弱模型产出的多样化回答（避免全对或全错的退化分布）；
  2. 用自动化差分脚本导出每道题的分歧明细表（像 `evaluation.py` L409 打印具体哪一行的哪一列自动与人工判分不一致）；
  3. 对一致率低于阈值（如 `<95%`）的题目执行**根因三分类回炉**：是题干格式规范没写清？真值漏了合理同义表达？还是列 Rubric 规则太粗？修正后再复测直至全库达标。
- **适用边界与避坑**：切忌在“仅由某单一模型的输出”上过拟合调优 Rubric 规则，否则对其他风格模型会产生规则外推失效；至少应混入 2–3 个不同家族 Agent 的真实回答来做 Stage 5 校准。

### 5.2 坚持“确定性结构骨架 + 窄域 LLM 映射 + 列级混合验证”的结构化交付物判分范式

- **论文锚点**：面对数千单元格交付物，WideSearch 拒绝“整表丢给 LLM 打分”，而是采用严格的职责切分：语法/列头强校验（违约 0 分）→ LLM 仅做词表语义映射并保留 `*_before_map` 审计痕迹 → Pandas 确定性 Inner/Outer Join → 优先走确定性规则（Exact / Numeric Tolerance / Date / URL），仅高变体列走带专属 Criterion 的按列批处理二元 Judge。其直接回报是**连非思考模型 Doubao-1.6（97.8%）都能逼近 o4-mini（98.3%）的裁判精度**！
- **落地做法**：对于任意结构化交付物评测（Markdown/CSV 报表、JSON API 抽取、代码漏洞清单、SQL 结果表、文献抽取矩阵），Judge 架构应遵循**“最小 LLM 权限原则（Least-LLM Principle）”**：
  1. 能用解析器、AST、正则、数值容差、规范化日期/URL 确定的维度，**100% 用确定性代码判分**；
  2. 需要对齐无序实体或变体列名时，让 LLM 仅输出可审计的 `origin -> canonical` 映射字典，映射后**必须再次对主键去重**（修复 WideSearch 源码 L150 的先后顺序隐患）再执行确定性 Join；
  3. 只有真正涉及自然语言语义等价的字段才调用 LLM Judge，且务必为每字段配置**可证伪的二元 `criterion`**（例如 *“若含多项费用必须全部涵盖”*），禁止泛泛而谈的 1–5 主观打分。
- **适用边界与避坑**：按列批处理调用 LLM Judge 时务必施加**批大小分块上限（如每批 25–50 项）**并支持单批重试，防止超长表一次塞入导致输出截断、全列静默归零。

### 5.3 建立“三粒度嵌套指标（整件 SR + 记录级 F1 + 原子级 F1）× 精准/召回解耦”防饱和与诊断矩阵

- **论文锚点**：WideSearch 用 `SR`（整表零失误，顶尖 5.1%）、`Row F1`（整行全对，顶尖 38.5%）与 `Item F1`（单格对，顶尖 62.2%）构建三层嵌套指标，再叠加 `Avg@N / Pass@N / Max@N` 与 Precision/Recall 拆解，既在测试时扩到 $N=128$ 时依然留出 >80% 的 SR 抗饱和空间，又精准暴露出所有模型 `Precision >> Recall` 的查全瓶颈。
- **落地做法**：对所有多子项复合交付物（多文件代码 PR、多步骤工作流、多指标财报汇总、多证据检索表），Judge 不应只汇报单一汇总分，而应标配三层嵌套度量：
  - **宏观严苛层（All-or-Nothing SR）**：衡量生产级零失误交付可靠性，提供长期抗饱和天花板；
  - **中观实体/模块层（Row / Record / File F1）**：按“单实体全属性无误”记 TP，捕捉“每个实体的多属性是否都补齐”；
  - **微观原子层（Item / Cell / Assertion Precision & Recall）**：提供平滑训练与消融梯度，并通过 $P$ vs $R$ 差值直接区分“过度保守漏查（低 Recall）”与“过度幻觉瞎填（低 Precision）”。
- **适用边界与避坑**：当任务规模方差很大（有的题 50 格、有的题 5,000 格）时，全库宏平均 SR 会向小表倾斜（模型只做对 50 格小表即可拿到 5% SR），因此 Judge 报告还应配套按**数据规模分桶**（如 `<500`、`500–2000`、`>2000` 格）拆分汇报 SR 与 F1。

### 5.4 对确定性规则验证器做“双空值/退化边界”防御性单元测试

- **论文锚点**：对 `metric_utils.py` 的代码级审查发现了两个隐蔽但经典的规则验证器陷阱——`date_near` 在双方均解析失败（`None == None`）时直接给 `1.0`（未核对字符串是否同为 `"NA"`），`url_match` 仅比对域名且双空集合时返回 `1.0`。
- **落地做法**：Judge 工程团队绝不能以为“确定性规则比 LLM Judge 更安全就免于审计”！所有注册规则验证器（`number_near`、`date_near`、`url_match`、`exact_match`）上线前必须通过**四类对抗边界单测**：
  1. **双空/不可解析对抗**：真值为 `"NA"` 而预测为乱码/空串/编造文本时，严禁因双方 `parse() is None` 而判 `1.0`，必须显式校验规范化后的缺失值标签相等；
  2. **精度/粒度防穿透**：`url_match` 需按列语义区分“仅验官方域名（官网主页）”与“验完整路径（具体公告页）”；`date_near` 应允许像 `number_near` 一样按列配置容差天数 `criterion`（如历史精确日期 `days=0`，季度报告 `days=31`）；
  3. **去重幂等性测试**：检验主键语义映射前后是否存在“两行不同别名映射到同一真值主键”导致的 Join 膨胀；
  4. **证据归属核查扩展**：针对 Section 12 病例 3（休斯顿大学 GPA 误填哈佛），下一代宽搜索 Judge 可探索引入可选的**来源 URL 溯源校验列**，核查 Agent 填写的数值是否真正出自其所引用的权威页面，防止“凑巧数字蒙对但证据张冠李戴”。
- **适用边界与避坑**：规则过于严苛（如要求 URL 路径一字不差，忽略 `http/https`、尾部 `/` 或追踪参数）又会引发大量假阴性；正确解法是在 `url_match` 中做标准 URL 规范化（去 scheme/www/utm 参数/尾斜杠）并按列显式声明 `domain_only` vs `full_path` 模式。

### 5.5 规范“结构化格式遵循门禁”与商业端到端产品的公平对照协议

- **论文锚点**：WideSearch 实测发现专用 DeepResearch 商业产品普遍无视单表指令、输出带多表的长篇报告，在 Stage 1 被直接判 0；同时部分模型因任务规模过大直接拒答或反问缩小范围。
- **落地做法**：Judge 在面对“指令要求严格结构化输出（如单表 Markdown/JSON）”的评测时，应区分**主榜严格口径（Format-Strict）**与**诊断剥离口径（Format-Diagnostic）**：
  - 主榜坚持 WideSearch 的 **Fail-Closed 强校验**（不遵守输出契约即判 0，真实反映生产 API 集成可用性）；
  - 诊断面板额外统计四类基础失误占比（`Parse/Format Error`、`Missing/Extra Columns`、`Tool Invocation Error`、`Refusal / Context Overflow`），清晰区分模型究竟是“真查不到事实”还是“输出格式违约或被任务量吓到拒答”。
- **适用边界与避坑**：绝不要为了迁就商业长报告产品而在主榜引入一个“先用强 LLM 从长报告里重新整理拼表再评分”的后处理补丁——那会把被测系统的“信息组织与指令遵循缺陷”偷偷转嫁给外挂 LLM 替考，彻底破坏评测公平性。

---

## 六、原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 3，WideSearch）
- 论文全文（arXiv 2025）：[WideSearch: Benchmarking Agentic Broad Info-Seeking (arXiv:2508.07999)](https://arxiv.org/abs/2508.07999)
- 项目主页与官方数据集：[WideSearch Project Page](https://widesearch-seed.github.io/) · [HuggingFace ByteDance-Seed/WideSearch](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)
- 官方评测代码仓库：[ByteDance-Seed/WideSearch](https://github.com/ByteDance-Seed/WideSearch)（核心核验文件：`src/evaluation/evaluation.py`、`src/evaluation/metric_utils.py`）
- 核验范围说明：本次精读完整核验了 arXiv HTML 全文（正文 §1–§7、Tables 1–5 及 Sections 8–13 细分结果、Judge 校准与失败病例）、官方评测源码全部预处理/映射/规则/列级批处理 Judge 与人机一致性函数实现，以及 HuggingFace 官方数据集真实 `eval_pipeline` 配置样例。
