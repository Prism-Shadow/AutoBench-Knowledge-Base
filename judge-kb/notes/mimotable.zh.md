---
title: 'MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning'
short_name: MiMoTable
year: 2025
authors: Zheng Li, Yang Du, Mao Zheng, Mingyang Song (Tencent Hunyuan)
tags:
- 性能与抗饱和指标
- Judge 校准与对齐
- 开放域与交付物评审
category: 05-table-qa-benchmark
one_liner: 剖析 COLING 2025 表格基准 MiMoTable：元操作难度标尺、GPT-4o 裁判隐患与范式反转。
links:
  paper: https://arxiv.org/abs/2412.11711
  code: https://github.com/jasonNLP/MiMoTable
---

# MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning

[English](./mimotable.md) | **中文**

> **核心提要**：在表格推理评测从“单表短答案精确匹配”迈向“多尺度真实 Excel 自由形态作答与文件交付”的转型期，腾讯混元团队发表于 **COLING 2025** 的 **MiMoTable**（428 份中英真实工作簿、1,719 题、7 大领域）给出了两项极具剖析价值的评测设计：其一是脱离任务名称、可跨基准通用的**六类元操作难度标尺（$qs_i \in [1,4]$ 与数据集难度 $ds$）**，首次量化解释了为何同一模型在 WikiSQL（$ds=1.5$）、WikiTableQuestions（$ds=2.0$）与 MiMoTable-Simple（$ds=2.2$）上呈严格单调衰退；其二是一套试图用单条 Prompt 统吃封闭题与开放题的 **GPT-4o 混合 LLM-as-a-Judge 评测协议**。然而，通过逐行审查论文 LaTeX 源码、Table 5 原始矩阵与开源仓 `src/*.py` 及 1,636 条公开数据，我们同时发现了**五大极具警示意义的 Judge 工程缺陷**：① Table 5 中 `[1,2)` 与 `Lookup`、`[3,4]` 与 `Reasoning` 因剔除 `Edit`/`Visualize` 而呈逐行完全等同的指标重叠；② GPT-4o 集出题、初始作答、元操作分类与唯一裁判于一身，存在严重同源偏置且缺少裁判人机一致率报告；③ 单条裁判 Prompt 兼管三分类离散判定与 0–1 连续打分，且 `"Uncertain"` 处置与数值容差未明；④ `Edit`/`Visualize` 交付物（`.xlsx`/`.jpg`）在主实验被整块跳过；⑤ `128000 / sheet_num` 等分 Markdown 截断将解析器劣化与模型推理能力严重混淆。

---

## 1. 评测核心问题：如何跨基准量化难度，并裁决多尺度表格的自由形态作答？

随着 LLM 在真实办公电子表格上的应用扩张，传统基于规则的 TableQA 评测框架（字符串 Exact Match、SQL 执行等价或表单元格精确比对）同时遭遇两重瓶颈：

1. **缺乏可跨基准横向对齐的难度标尺**：现有评测习惯按 TableQA、Table2Text、Table Manipulation、Advanced Data Analysis 四大任务分桶，却无法回答“同为简单表头 TableQA，为何 Llama-3-70B 在 WikiSQL 拿 82.0%，到 WikiTableQuestions 就掉到 66.7%？”——没有客观难度度量，就难以诊断基准是否已经饱和，也无法公平衡量模型在不同基准间的真实泛化退化。
2. **输出形态高度异构**：真实表格推理包含精确数值、自由自然语言论述（如分析贷款期限与月息关系）、修改后的 `.xlsx` 表格与 `.jpg` 统计图表。除早期的专训模型 TableLlama 输出紧凑短串外，主流通用 LLM（Claude-3.5-Sonnet、GPT-4o、Gemini-1.5-Pro、Llama-3.1、Qwen2）均输出自由形态长回复，迫使评测端转向 LLM-as-a-Judge。

MiMoTable 围绕这两大痛点提出了“元操作难度标尺 + GPT-4o 混合裁判”的评测体系，并在 16 个模型（含 GPT-4o 纯文本与 Code Interpreter 双范式）上进行了系统验证。

---

## 2. 元操作难度标尺的数学性质与 Table 5 指标审计

### 2.1 六类元操作分级与难度公式

MiMoTable 定义 6 类互不重叠的元操作并赋予 1–3 级权重：**Grade 1**（`Lookup` 定位、`Edit` 编辑）、**Grade 2**（`Calculate` 数值计算、`Compare` 比较、`Visualize` 制图）、**Grade 3**（`Reasoning` 隐式推理）。对每道题 $q_i$，先由 GPT-4o 1-shot 分类器（`src/meta_operation_classification.py`）识别其去重元操作集合 $OP_{q_i}$，取最高等级 $ms_{q_i} = \max(S_{q_i})$，计算单题难度 $qs_i \in [1, 4]$ 与基准整体难度 $ds$：

$$qs_i = ms_{q_i} + \frac{\sum_{k=1}^{K_i} s_k - ms_{q_i}}{M_{ms_{q_i}}}, \qquad M_{ms_{q_i}} = \begin{cases} 1, & ms_{q_i} = 1 \\ 6, & ms_{q_i} = 2 \\ 8, & ms_{q_i} = 3 \end{cases}, \qquad ds = \frac{1}{N} \sum_{i=1}^{N} qs_i$$

论文将这套标尺迁移到外部简单表基准上做外部效度检验（Figure `ExpMetaOp`）：**WikiSQL（$ds = 1.5$）< WikiTableQuestions（$ds = 2.0$）< MiMoTable-Simple（$ds = 2.2$）**。在此标尺下，5 个跨梯队代表模型（Claude-3.5-Sonnet：~93% $\to$ ~85% $\to$ ~80%；GPT-4o-CI：~94% $\to$ ~83% $\to$ ~81%；Gemini-1.5-Pro：~85% $\to$ ~72% $\to$ ~63%；Llama-3-70B：82.0% $\to$ 66.7% $\to$ ~52%；TableLlama：~50% $\to$ ~35% $\to$ ~23%）全部呈现**严格单调下降曲线**，证实 $ds$ 能有效解释历史基准间的成绩鸿沟。

### 2.2 一手数学审计：揭示 Table 5 中两对完全重叠的指标列与公式边界瑕疵

对照论文 Table 5（17 行实验结果）与开源仓 `problems.json` 全量 1,636 条记录的元操作组合分布，我们发现三项极易被泛读忽略的量化诊断事实：

1. **Table 5 中 `[1, 2)` 列与 `Lookup` 列、`[3, 4]` 列与 `Reasoning` 列在全部 17 行中精确相等至小数点后一位**：例如 Claude-3.5-Sonnet 的 `[1, 2)` 与 `Lookup` 同为 **89.0%**、`[3, 4]` 与 `Reasoning` 同为 **63.3%**；GPT-4o-CI 分别为 **81.0%** / **45.8%**；TableLlama 分别为 **45.4%** / **9.9%**。其背后数学机制十分清晰：
   - 主实验为了与无法产出文件的模型公平对比，**剔除了全部 `Edit` 与 `Visualize` 题目**（在开源 1,636 题中余下 1,521 题：中文 880 + 英文 641）；
   - 剔除 `Edit` 后，Grade 1 只剩 `Lookup`，任何满足 $qs_i \in [1, 2)$ 的题目必为**纯 `Lookup` 单操作题**（$qs_i = 1.0$，开源集中共 175 ZH + 128 EN = 303 题）；而 Table 5 的 `Lookup` 列实际上仅统计了**纯 Lookup 子集**，而非所有包含 `Lookup` 的题目（占全集 93.6%）；
   - 剔除 `Edit` 与 `Visualize` 后，当 $ms = 2$ 时剩余可用低阶/同阶操作最多为另 1 个 Grade 2 + `Lookup`，分子上限 $2 + 1 = 3 < 6$，故 $qs_i \le 2.5 < 3$——由此导致 $qs_i \in [3, 4]$ 集合与含 `Reasoning` 题目集合完全等价。**这意味着 Table 5 的四列元操作指标与三列问题难度区间存在两对严格共线冗余**。
2. **去重计数忽略多跳推理深度（Multiplicity Blindness）**：公式明确约定每种元操作在单题中最多出现一次。因此“查一次单价并求两数之和”与“跨 5 个 Sheet 连续聚合、求同比、算加权毛利率再排名”都被记为 `[Lookup, Calculate]`（$qs_i = 2.17$），难以刻画长链多跳的复合计算复杂度。
3. **边界跃迁非连续**：当全集包含 `Edit` 时，`[Lookup, Edit]` 组合得分 $1 + 1/1 = 2.0$，跨界跃升进入 `[2, 3)` 区间，与纯 `Calculate`（$2.0$）等价；而 `src/meta_operation_classification.py` 的分类 Prompt 中，`Visualize:` 与 `Reasoning:` 两行定义被拼接在同一行未换行（L12），存在轻微格式瑕疵。

---

## 3. GPT-4o 混合裁判流水线与五大 Judge 侧风险审计

结合论文 §4.1、Appendix Table 9 与开源源码 `src/model_inference.py`、`src/performance_evaluation.py`，MiMoTable 的完整推理与判分链路如下：

```text
原始 .xlsx 工作簿 (单表/多 Sheet/多文件/单 Sheet 多表)
    │
    ├──▶ [路径 A: 纯文本直读 (16 个通用 LLM, src/model_inference.py)]
    │      • pd.read_excel(path, sheet_name=None) ─▶ sheet.to_markdown()[:int(128000/sheet_num)]
    │      • 包装 <Table>/<Sheet> XML 标签 ─▶ 单轮自由文本生成 (官方默认解码参数)
    │
    └──▶ [路径 B: 代码沙箱 (GPT-4o-CI)]
           • 直接上传原始 .xlsx ─▶ ReAct 编写 Python 在 Code Interpreter 沙箱执行 ─▶ 归纳作答
                                    │
                                    ▼
[GPT-4o 单一裁判 (src/performance_evaluation.py)]
  输入: <Question> + <Correct Answer> (人工双盲核验, κ=0.83) + <Candidate answer>
  单条 Prompt 混合裁决:
    ├─ 封闭题 ──▶ 输出 "Correct" / "Incorrect" / "Uncertain"
    └─ 若裁判自行判定为开放题 ──▶ 输出 [0, 1] 区间连续分 ("Do not output any other content")
                                    │
                                    ▼
                        汇总 Accuracy (%) (未涵盖 Edit / Visualize 文件交付物)
```

逐行核验论文与源码后，我们提炼出 MiMoTable 评测体系中 **5 项值得 Judge 设计者高度警惕的结构性风险**：

| 风险类别 | 一手代码 / 论文定位 | 具体问题剖析 |
| :--- | :--- | :--- |
| **1. 同源模型全链路自判偏置** | §2.3 & §4.1（GPT-4o 四重身份） | GPT-4o 同时担任**问题生成器、Code Interpreter 初始参考答案生成器、外部基准元操作分类器、以及最终唯一 Judge**；尽管参考答案经 10 名专家双盲核验（$\kappa=0.83$），论文全文却**未披露 GPT-4o 裁判本身与人工打分的一致率**，无法排除语言风格与解题思路上的同源偏好（Self-Enhancement Bias）。 |
| **2. 封闭/开放边界临场自决与 `"Uncertain"` 黑箱** | `src/performance_evaluation.py` L4 / Table 9 | 数据集 `problems.json` **没有标注 `is_open_ended` 字段**，全凭 GPT-4o 在判分瞬间自行决定该题是输出 `"Correct"/"Incorrect"/"Uncertain"` 还是给一个 `0–1` 小数；且论文与代码均未公开 `"Uncertain"` 在汇总 Accuracy 时按 0 分、0.5 分还是剔除分母处理，也未给出任何数值舍入/百分比容差规则（如 `3.13%` vs `0.03125`）。 |
| **3. 多模态与文件交付物评测缺口** | §4.2 & `data/chinese/output_file/` | 数据集专门收集了 **182 道** `Edit`/`Visualize` 题（开源中文 115 题，含 53 个 `.xlsx` 与 65 张 `.jpg` 标准交付物，且无文本 `answer` 键），但主实验因多数模型无法输出文件而直接整块剔除，仓库亦未提供单元格状态 Diff 或图表视觉评估脚本，导致评测面与数据构建宣称的“四大任务全覆盖”脱节。 |
| **4. 输入解析劣化混淆推理评测** | `src/model_inference.py` L30–34 & Figure `markdown.pdf` | 纯文本路径依赖 `pandas.read_excel().to_markdown()` 且按 `128000 / sheet_num` 等分截断——而我们 XML 扫描证实 **62.1% 的工作簿含合并单元格（7,801 处）**、中文单表最高达 **30,556 行 / 15 Sheet**。这导致文本模型看到的是表头坍塌且被腰斩的残缺文本，而 `GPT-4o-CI` 拿到的是完整原始 `.xlsx`，两类路径的输入信息本身并不对等。 |
| **5. 专训模型格式隔离与未锁定解码参数** | §4.1 & §6 Limitations | TableLlama 沿用自身专有输入格式，其余 15 个模型共享同一 Prompt 且使用各自**官方默认采样参数**（未统一强制 `temperature=0` 与多次重复采样），在自由形态长回答 + 单次 LLM Judge 条件下会放大评估方差。 |

### 3.1 裁判 Prompt 在三类真实样例上的行为解剖

将 `src/performance_evaluation.py` 原文指令（`If it is correct, output "Correct"; if it is incorrect, output "Incorrect"; if it is uncertain..., output "Uncertain". ... If the question is open-ended, give a score between 0-1...`）代入开源 `problems.json` 中的三类典型真实样例，能直观暴露单条混合 Prompt 的脆弱边界：

1. **封闭精确数值题**（`生产制造 表格 (594).xlsx`：“哪个子目的综合单价最高？”；真值：“`现浇砼构件钢筋中12m内`，其综合单价为 `5090元`”）：若模型正确算出“现浇砼构件钢筋中 12m 内，约 5,090.00 元”或单位写作“0.509 万元”，裁判依赖隐式语义容错大概率放行，但对“5090 vs 5088”究竟算 `Correct` 还是 `Incorrect` 毫无显式容差锚点，完全取决于 GPT-4o 当次解码的宽严波动；
2. **开放关系推理题**（Table 2 `Reasoning` 例：“*Analyze the relationship between the loan term, monthly interest, and interest.*”）：因数据中未标明开放题属性且无分点 Rubric，裁判必须临场自我决定改打 `[0, 1]` 连续小数；不同长度、不同论述详略的回答极易触发“长度偏好”与分值扎堆（集中在 0.5 / 0.7 / 0.8），难以复现稳定的排序梯度；
3. **文件/图表交付物题**（中文 `problems.json` 115 条含 `output_file_list` 的样本，如“请绘制一个散点图，展示子目名称的综合单价与合计成本之间的关系”）：该类样本在 JSON 中根本没有文本 `answer` 字段，仅指向 `data/chinese/output_file/` 下的参考 `.jpg` / `.xlsx` 文件，现有纯文本裁判完全无法接入。

---

## 4. 16 模型评测结果与“范式反转”深度诊断

论文 Table 5 汇总了 16 个代表模型（含 GPT-4o 文本与代码双路径，剔除 `Edit`/`Visualize`）的全维度成绩（注意表格右侧两对括号标注的指标在全部 17 行中逐行完全一致）：

| 模型 | Overall | EN / ZH | Simple / Medium / Hard | `[1,2)` (= Lookup) | `[2,3)` | `[3,4]` (= Reasoning) | Compare / Calculate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude-3.5-Sonnet** | **77.4%** | **79.0%** / **76.2%** | 81.3% / **75.5%** / **72.1%** | **89.0%** | **77.1%** | **63.3%** | **79.7%** / **76.1%** |
| **GPT-4o-CI** *(代码沙箱)* | 69.2% | 70.8% / 68.1% | **81.7%** / 67.1% / **50.8%** | 81.0% | 71.1% | 45.8% | 73.1% / 70.6% |
| **GPT-4o-TXT** *(文本直读)* | 69.0% | 69.3% / 68.8% | 73.8% / 66.2% / **62.1%** | 85.1% | 67.6% | 53.9% | 73.1% / 64.5% |
| **Gemini-1.5-Pro** | 60.2% | 61.6% / 59.1% | 64.9% / 57.4% / 55.3% | 86.1% | 55.0% | 47.6% | 60.3% / 50.2% |
| **Llama-3.1-70B-Instruct** | 57.0% | 56.6% / 57.3% | 64.0% / 51.6% / 51.3% | 82.0% | 52.1% | 45.1% | 57.7% / 48.8% |
| **Qwen2-72B-Instruct** | 55.7% | 51.5% / 58.8% | 61.4% / 52.6% / 49.2% | 80.4% | 50.1% | 46.9% | 56.3% / 45.5% |
| **Llama-3-70B-Instruct** | 53.7% | 52.3% / 54.8% | 60.1% / 48.6% / 48.5% | 78.9% | 47.8% | 46.1% | 51.5% / 44.4% |
| **Llama-3.1-8B-Instruct** | 44.1% | 44.0% / 44.2% | 49.0% / 43.3% / 36.4% | 70.0% | 38.3% | 34.9% | 41.0% / 35.6% |
| **TableLlama** *(表格专训)* | 21.1% | 23.9% / 19.1% | 25.4% / 20.0% / 14.9% | 45.4% | 16.3% | 9.9% | 15.5% / 14.4% |

进一步将 GPT-4o 的两种范式沿“表格难度 $\times$ 元操作”交叉切片（Table 5 与 Figure `exp_two_approach`），可以清晰看到单一总分如何掩盖剧烈的结构反转：

| 对比切片 | GPT-4o-TXT（纯文本直读） | GPT-4o-CI（代码沙箱） | 差值（CI $-$ TXT） | 评测诊断结论 |
| :--- | :---: | :---: | :---: | :--- |
| **Overall（总分）** | **69.0%** | **69.2%** | $+0.2\text{ pp}$ | 单看总分几乎完全打平，**严重掩盖底层能力结构分化** |
| **Simple Table** | 73.8% | **81.7%** | **$+7.9\text{ pp}$** | 结构规整时，代码沙箱在计算（~86.2% vs ~66.8%）与比较上碾压纯文本 |
| **Medium Table** | 66.2% | **67.1%** | $+0.9\text{ pp}$ | 复杂表头/多 Sheet 削弱 CI 定位优势，Lookup 上 TXT 已反超（~79.9% vs ~70.3%） |
| **Hard Table** | **62.1%** | 50.8% | **$-11.3\text{ pp}$** | **剧烈反转**：多 Sheet 复杂表头与单 Sheet 多表导致代码索引大面积崩溃，TXT 在全 4 类操作完胜 CI |
| **Calculate** | 64.5% | **70.6%** | $+6.1\text{ pp}$ | 符号执行天然规避大模型心算误差 |
| **Reasoning** | **53.9%** | 45.8% | **$-8.1\text{ pp}$** | 全局语义推理需通览表上下文，代码局部切片反失全局视角 |

此外，全榜单还暴露出三项关键分布信号：① **顶尖闭源 vs 开源 70B 差距超过 20 个百分点**：Claude-3.5-Sonnet（77.4%）领先 Llama-3.1-70B（57.0%）20.4 pp、领先 Qwen2-72B（55.7%）21.7 pp；② **双语预训练配比引发显著语言偏置**：Claude-3.5-Sonnet 英文优于中文（79.0% vs 76.2%，+2.8 pp），而 Qwen2-72B 中文大幅优于英文（58.8% vs 51.5%，+7.3 pp），且结合我们一手审计发现的中文表体量远大于英文表（最高 30,556 行 vs 176 行），中英成绩差还叠加了**表格长度难度不对称**的混淆效应；③ **结构短板高度一致**：在 Radar 图 7 种表形态中，几乎所有模型都在**单 Sheet 多表（`multiple tables`）**上录得最低分，而专训表格模型 TableLlama（21.1%）的全面崩盘更警示——在简单 Wikipedia 单表上 SFT 刷出的高分极易在真实工业多尺度表上彻底归零。

---

## 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 1. 借用“元操作难度标尺 $ds$”做跨基准健康体检，并修补共线冗余与跳数盲区
- **论文/一手锚点**：MiMoTable 用 $ds$ 定量排出了 WikiSQL（1.5）< WTQ（2.0）< MiMoTable-Simple（2.2）的难度梯度并验证所有模型单调衰减；但同时我们的审计也发现，剔除 `Edit`/`Visualize` 后 Table 5 出现了 `[1,2) == Lookup` 与 `[3,4] == Reasoning` 两对完全重叠列，且公式忽略单题多跳重复操作。
- **落地做法**：在评测或验收任意数据/表格类 Benchmark 时，引入类似元操作分类器自动计算全集的难度分布曲线，作为检测数据集是否“名义困难、实际全是一跳 Lookup”的客观体检工具；改进版难度公式可改为**加权多重集（Multiset）+ 结构因子联合打分**（既计入操作种类与阶数，也计入跨 Sheet/跨表跳数与派生步骤数），同时在报表设计中确保“难度分桶”与“能力切片”统计口径清晰无隐性重合（例如 `Lookup` 切片应显式写明是 `Lookup-Only` 还是 `Contains-Lookup`）。
- **适用边界与避坑**：用 LLM 给外部基准自动打元操作标签时，必须先在 100 题人工标注集上报告分类器宏平均 F1，避免分类器本身误判把不同基准的 $ds$ 拉偏。

### 2. 彻底禁止“同源模型自产自判”，并将封闭题与开放题拆分为显式 Schema 分流裁判
- **论文/一手锚点**：MiMoTable 中 GPT-4o 同时负责出题、CI 生成初始答案、元操作分类与唯一裁判，且 `src/performance_evaluation.py` 把封闭题三分类（`Correct`/`Incorrect`/`Uncertain`）与开放题 `[0, 1]` 连续打分塞进同一条 Prompt，既无 `is_open_ended` 数据标记，也无数值容差规范和裁判人机一致率校准。
- **落地做法**：
  1. **严守产评分离铁律**：若基准合成链条依赖模型家族 A（如 GPT 系列），主裁判必须采用异构家族模型 B（或跨厂商多模型多数投票团，参见同库 [TableAgent-Bench](./tableagent-bench.zh.md) 的三模型投票实践），并强制在 100–200 题分层样本上公开裁判与双人专家的 Cohen's $\kappa$ 与假阳性/假阴性率；
  2. **按题型物理分流裁判**：在数据 Schema 中显式固化 `eval_type`（`numeric_exact` / `entity_set` / `open_rubric` / `file_artifact`）——数值题交由确定性数值抽取 + 相对容差校验器（区分原始小数与百分比），开放推理题交由结构化 Rubric 得分点裁判；若保留 `"Uncertain"` 档位，必须在代码中明文约定其送人工复核或二次强模型仲裁的兜底路径，绝不静默混入主准确率。
- **适用边界与避坑**：开放题使用 0–1 连续打分若缺乏锚点档位描述（如 0 / 0.25 / 0.5 / 0.75 / 1.0 分别对应何种覆盖度），LLM 会高频集中输出 0.5 或 0.8 等偏好数，降低区分度。

### 3. 用“表格难度 $\times$ 元操作”交叉切片报表替代单一总分，精准捕获范式反转
- **论文/一手锚点**：GPT-4o-TXT（69.0%）与 GPT-4o-CI（69.2%）总分仅差 0.2 pp，但按“表格难度 $\times$ 元操作”切片后立刻暴露出 Simple 表 CI 领先 +7.9 pp、Hard 表 TXT 反超 +11.3 pp、Reasoning 项 TXT 反超 +8.1 pp 的剧烈反转。
- **落地做法**：在我们评测 Agent 系统（特别是对比“纯长上下文直读” vs “RAG 检索” vs “Python 代码执行” vs “多模态视觉读表”等不同范式）时，评测报告必须默认输出**二维能力热力矩阵（介质结构复杂度 $\times$ 认知操作类型）**。这一切片既能指导模型路由策略（简单规整表走代码计算，复杂多子表先做视觉/语义结构解析再写代码），也能防止团队被“总分打平”误导而错判工具链 ROI。
- **适用边界与避坑**：交叉分桶后单个格子的样本量可能偏小（如 Hard + Reasoning 仅数十题），必须同步标注每格样本量 $n$ 与 Bootstrap 95% 置信区间，避免对小样本噪声做过度解读。

### 4. 补齐 `Edit` 与 `Visualize` 多模态交付物的自动化验证器，消灭“建了却不测”的断层
- **论文/一手锚点**：MiMoTable 耗费人力构建了 182 道 `Edit`（生成修改后 `.xlsx`）与 `Visualize`（生成 `.jpg` 统计图）样本，却因主实验缺少自动化文件/视觉裁判而整块跳过，且开源英文集直接缺失该类样本。
- **落地做法**：针对电子表格操作与可视化交付物，设计两类确定性优先的专用验证器：
  - **`Edit` 电子表格验证器**：采用沙箱执行后由 LibreOffice 无头重算全部公式 $\to$ 按目标单元格坐标集合执行**值 + 公式语义 + 格式属性（字体颜色/高亮填充/条件格式）确定性 Diff**（对不限插入行序的编辑题支持主键对齐 Diff）；
  - **`Visualize` 图表验证器**：采用**“代码数据抽取校验 + VLM 多维 Rubric 评审”双轨制**——先验证绘图表数据源与聚合数值完全无误（确定性），再用校准后的 VLM 核查图表类型（散点/折线/柱状）、坐标轴标签、图例与视觉可读性。
- **适用边界与避坑**：切忌直接对生成图表与参考 `.jpg` 做像素级 SSIM/PSNR 比对——换个配色方案或字号就会导致完全正确的图表被判 0 分。

### 5. 把“表格解析器与截断协议”与“解码随机性”纳入 Harness 公平性审计
- **论文/一手锚点**：`src/model_inference.py` 的 `pd.read_excel().to_markdown()[:int(128000/sheet_num)]` 在 62.1% 含合并单元格的真实表上造成严重信息丢失，且中英子集表格体量悬殊（最大 30,556 行 vs 176 行），而实验未锁定温度并沿用各模型默认采样参数。
- **落地做法**：任何对比多模型的表格基准 Harness 必须建立**输入保真度与解码卫生审计**：① 显式记录被测样本因上下文截断导致的**截断触发率（`truncation_rate`）**与信息留存率，区分“模型读到了但推错了”和“表尾答案直接被截断删掉了”；② 对比纯文本路径与工具/代码路径时，明确标示两者的输入形态差异（Markdown 近似文本 vs 原始 `.xlsx` 二进制文件），避免得出失真的“文本不如代码”或反之结论；③ 统一锁定确定性解码参数（`temperature=0`）或汇报 $k \ge 3$ 次重复运行均值及标准差。
- **适用边界与避坑**：部分推理模型（如某些仅支持固定温度的闭源 API）无法设置 `temperature=0`，此时应强制走多次独立运行（`Avg@k`）并公示方差，而非拿单次随机抽样结果参与微弱分差排名。

---

## 原始资料与溯源

- 原始调研汇总条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 4，MiMoTable）
- 论文原文（arXiv 2412.11711 / COLING 2025 主会 `2025.coling-main.173`）：<https://arxiv.org/abs/2412.11711> · <https://aclanthology.org/2025.coling-main.173/>
- 官方开源代码与数据仓：<https://github.com/jasonNLP/MiMoTable>
- 核验范围：已逐行核验 arXiv LaTeX 源码 `coling_latex.tex`（含 Tables 1–9、Eq. 1–6 及全部图表精确数值），并逐行审计 `jasonNLP/MiMoTable` 仓库 `src/meta_operation_classification.py`、`src/model_inference.py`、`src/performance_evaluation.py` 与全部 1,636 条 `problems.json` 记录及 501 个 `.xlsx` 工作簿 XML 结构特征。
