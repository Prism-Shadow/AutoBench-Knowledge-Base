---
title: 'TableBench: A Comprehensive and Complex Benchmark for Table Question Answering'
short_name: TableBench
year: 2025
authors: Beihang University / M-A-P / Fudan University / BISTU — Xianjie Wu, Jian Yang, Linzheng Chai, Ge Zhang, Jiaheng Liu, Xeron Du, Di Liang, Daixin Shu, Xianfu Cheng, Tianzhen Sun, Tongliang Li, Zhoujun Li, Guanglin Niu
tags:
- 任务设计
- 自动造题闭环
- 真值与参考解
category: 05-table-qa-benchmark
one_liner: 面向工业级复杂推理的表格问答基准与2万条指令库，以4大类18子类、自启发造题与三模投票把均步数推至6.26步。
links:
  paper: https://arxiv.org/abs/2408.09174
  site: https://tablebench.github.io/
  dataset: https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench
  code: https://github.com/TableBench/TableBench
---

# TableBench: A Comprehensive and Complex Benchmark for Table Question Answering

[English](./tablebench.md) | **中文**

> **核心提要**：北航、M-A-P、复旦与北京信息科技大学联合团队发表于 AAAI 2025（arXiv:2408.09174，并于 2025 年 4 月发布清洗版与精细化指标，曾被 Qwen2.5-Coder 技术报告采用）的复杂表格问答基准与训练语料体系。针对传统学术 TableQA 基准（WTQ、SQA、TabFact 等）局限于浅层单元格查找、严重脱节于工业数据分析需求的痛点，TableBench 聚焦**“问题推理复杂度（Reasoning Complexity of Questions）”**单一主轴：从 6+ 既有公开集筛选出 **3,681 张高数值密度中等规模表格**（横跨 20 主题、均 16.71 行 × 6.68 列、数值单元格占比 **65.74%**），构建覆盖**事实核查、数值推理、数据分析、可视化 4 大类 18 子类**的体系，通过**“种子自启发迭代生题（Self-Inspiration）+ TCoT/SCoT/PoT 三范式自一致投票 + 100% 人工终审”**流水线，产出 **886 道测试题（TableBench，平均推理步数 6.26 步）**与 **19,661 条多范式训练指令（TableInstruct）**。全量微调开源 7B–8B 底座得到的 **TableLLM** 可在单轮文本推理上追平乃至超越 GPT-3.5-Turbo；原论文评测 34 个模型中，最强闭源 **GPT-4-Turbo (TCoT)** 仅得 **51.32**（人类 **85.91**），但截至 2026 年官方最新榜单，前沿多步表格 Agent 已逼近 84+ 分，展现出从单轮 LLM 到 Agentic 范式的完整能力爬坡与饱和轨迹。

---

## 一、研究动机：工业表格分析与学术 TableQA 的鸿沟

既有表格问答基准存在明显的“能力拼图缺口”（论文 Table 2）：WTQ、SQA、TabFact、FeTaQA 仅测基础事实核查；FinQA、AIT-QA 仅聚焦金融数值计算；WikiSQL、Spider 仅覆盖结构化查询；即便近期 BIRD 与 Text2Analysis 也分别缺失可视化或基础事实/数值推理。更重要的是，现有数据集的典型求解路径仅需 1–3 步浅层操作，远低于真实业务分析师在面对财务报表、赛事统计、科研实验表时常需执行的**多跳聚合、相关/回归趋势预测、异常诊断与图表编码**等 6 步以上复合推理链。

| 代表性 TableQA 数据集 | Fact Checking | Numerical Reasoning | Data Analysis | Visualization | 核心定位局限 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| WTQ / SQA / TabFact / FeTaQA | ✓ | ✗ | ✗ | ✗ | 局限于维基表单元格查找与浅层核验 |
| FinQA / AIT-QA | ✗ | ✓ | ✗ | ✗ | 聚焦金融垂域算术，缺乏广义分析与绘图 |
| WikiSQL / Spider | ✓ | ✓ | ✗ | ✗ | 面向 Text-to-SQL 逻辑表达，无高阶分析 |
| BIRD (2023) | ✗ | ✓ | ✓ | ✗ | 引入业务知识与数据库查询，缺失可视化 |
| Text2Analysis (2023) | ✗ | ✗ | ✓ | ✓ | 偏重分析与绘图，缺失基础核查与多跳数值 |
| **TableBench (2025)** | **✓** | **✓** | **✓** | **✓** | **4 大类 18 子类全覆盖，平均推理步数 6.26** |

TableBench 的核心立意非常克制而清晰：**不刻意构造超大尺寸或极端合并单元格的“表格结构复杂度”，而是控制表格在中等复杂度（$\ge 8$ 行、$\ge 5$ 列且富含数值），把全部设计预算集中投向“问题推理复杂度”的广度与深度**。在此基础上，同时开源测试基准 **TableBench（886 题）**、配套 SFT 训练集 **TableInstruct（19,661 条）**以及 5 款微调基线 **TableLLM**，并系统对比 **DP（直接作答）、TCoT（文本思维链）、SCoT（符号模拟思维链）与 PoT（可执行代码思维）**四类推理范式。

---

## 二、4 大类 18 子类任务体系与数据统计全景

结合论文 Table 1 与对 Hugging Face 官方公开测试集 `TableBench.jsonl`（全量 886 条）的一手逐条核查，四大任务域的精确分布与核心特征如下：

| 一级大类（HF 实测题量） | 18 项细分能力子类（HF 实测题量） | 典型推理要求与难点特征 |
| :--- | :--- | :--- |
| **Fact Checking**<br>（96 题，10.8%） | Match-Based Fact Checking (46)<br>Multi-hop Fact Checking (50) | 跨行/跨列条件过滤与多跳实体关联核验，杜绝单单元格关键词匹配 |
| **Numerical Reasoning**<br>（397 题，44.8%） | Arithmetic Calculation (50), Comparison (50), Aggregation (50), Ranking (50), Counting (50), Time-based Calculation (47), Multi-hop Numerical Reasoning (51), Domain-Specific (49) | 融合日期时间差、分组聚合、排序极值、跨步骤算术与金融/商业领域指标公式计算 |
| **Data Analysis**<br>（343 题，38.7%） | Descriptive Analysis (51), Anomaly Detection (47), Statistical Analysis (50), Correlation Analysis (50), Causal Analysis (45), Trend Forecasting (50), Impact Analysis (50) | 高阶分析核心区：需计算方差/分位数、皮尔逊相关系数、线性回归外推趋势、离群值定位与归因分析 |
| **Visualization**<br>（50 题，5.6%） | Chart Generation (50)<br>*8 种图表分布：bar 24 / line 9 / pie 5 / radar 3 / scatter 3 / waterfall 3 / hbar 2 / area 1* | 根据自然语言需求从表格抽数并编写一次性可执行 Matplotlib 代码，精确渲染指定图型的 y 轴序列 |

- **底层表格画像（Table 1）**：3,681 张去重表格来源于 WTQ、SQA、TabFact、FeTaQA、FinQA、AIT-QA 等公开数据池，涵盖金融财报、竞技体育、科学实验等 20 个主题；平均 **16.71 行 × 6.68 列**，**数值单元格高达 65.74%**，平均问句长度 **20.30 词**、标准答案长度 **8.52 词**，**平均推理步数达 6.26 步**（显著高于同类数据集，其中 Data Analysis 与 Visualization 步数最深）。
- **典型样本形态（取自 HF `TableBench.jsonl` 一手核查）**：
  - *Numerical Reasoning / Aggregation*：给定热带气旋历史记录表，问 *"What is the average number of tropical cyclones per season?"*，答案被严格规范化为极简纯数值 `"10.6"`（剔除一切多余自然语言风格，以降低不同 LLM 措辞偏置）。
  - *Visualization / ChartGeneration*：要求依据气候表绘制各月最高温柱状图（`chart_type: "bar"`），真值直接以可执行参考数组形式存储：`y_references = [[24, 30, 36, 36, 35, 40, 44, 43, 41, 36, 32, 26]]`，便于后续代码注入校验。

---

## 三、人机协同造题流水线与 TableInstruct / TableLLM 构造

TableBench 在数据工程上设计了一套**“人工定锚 + LLM 自启发扩展 + 三范式交叉投票 + 人工全量兜底”**的半自动造题闭环，避免直接改写旧题带来的数据污染：

```text
[阶段 1：高数值密度表格筛选]
   WTQ / SQA / TabFact / FeTaQA / FinQA / AIT-QA 等公开池
   ──► 过滤条件：Rows ≥ 8, Cols ≥ 5, 高数值占比, 覆盖 20 主题 ──► 3,681 张标准表格
                │
                ▼
[阶段 2：Self-Inspiration 问题迭代生成]
   每个子类人工精写 1 条 Seed 问题 + 严格操作定义
   ──► 引导 GPT-4 Agent 每轮生成 ≤5 条遵循约束的新问题
   ──► 人工审核筛选新推理模式回灌种子池，迭代扩充至每子类 50 条高质量代表题 ──► TableBench 测试题 (886)
   ──► 其余扩增问题经 30% 人工抽检 + 另一 GPT-4 Verifier Agent 复核 ──────► TableInstruct 题源 (19,661)
                │
                ▼
[阶段 3：三范式自一致投票与人工精标]
   并行调用 3 个推理范式 Agent：TCoT / SCoT / PoT 分别作答
   ├─ 三者投票一致 ──► 人工复核与极简格式标准化（去模型口吻偏置）
   └─ 投票分歧（高难题）──► 随机抽取 30% 转人工从零精标回流训练集（防止难题丢失）
   *关键硬保证*：测试集 TableBench 全部 886 题的答案与推理链均经 100% 人工精标与逐条审校，无一遗漏。
```

**三种核心推理范式的形式化定义（用于评测与 TableInstruct 构造）**：

1. **Textual Chain-of-Thought（TCoT）**：纯文本逐步推理并输出最终答案：
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \{r_1, r_2, \dots, r_k, \mathcal{A}\}$$
2. **Symbolic Chain-of-Thought（SCoT）**：不真正运行代码解释器，而是循环执行“分析下一步 $r_{a_i}$ → 写出 Python 符号指令 $r_{p_i}$ → 在文本中**人脑模拟**执行结果 $r_{s_i}$”的三段式符号推理：
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \{(r_{a_1}, r_{p_1}, r_{s_1}), \dots, (r_{a_k}, r_{p_k}, r_{s_k}), \mathcal{A}\}$$
3. **Program-of-Thoughts（PoT）**：直接生成完整可执行 Python 代码 $\mathcal{P}$，通过外部解释器一次性运行（单次执行、无报错重试循环）产出最终答案：
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \mathcal{P} \rightarrow \mathcal{A}$$

**TableLLM 多范式联合微调与数据效率**：作者将 TCoT、SCoT、PoT 三类指令混合构成 19,661 条 TableInstruct，采用多任务负对数似然目标 $\mathcal{L}_{\text{all}} = -\sum_{n=1}^{N} \mathbb{E}_{(q^{R_n}, a^{R_n})\sim D^{R_n}}[\log P(a^{R_n}\mid q^{R_n}; \mathcal{M})]$ 对 5 款 7B–8B 开源底座全参微调（Adam、初始学习率 $2\times 10^{-5}$、余弦退火、3 epoch、batch size 512、最大长度 4096）。数据效率消融（Figure 6）表明：仅用 **60% 数据**即可保留完整训练集 **90% 以上**性能；且 **Llama3-8B 仅需不到 4,000 条样本**即超越未微调的 Qwen1.5-70B，验证了多推理范式高质量合成指令的高信息密度。

---

## 四、实验结果、范式对比与 2024→2026 榜单演进

原 AAAI 2025 论文（Table 3）在 34 个模型上采用 **ROUGE-L**（文本类）+ **Pass@1**（图表生成）评测，关键成绩如下（所有代码类方法严格限制**单次执行无自修复**）：

| 模型分类与代表模型 | Fact Checking<br>(TCoT / SCoT / PoT) | Num-Reasoning<br>(TCoT / SCoT / PoT) | Data Analysis<br>(TCoT / SCoT / PoT) | Visualization<br>(TCoT / SCoT / PoT) | **Overall**<br>(TCoT / SCoT / PoT) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Human Performance** | 94.3 | 87.1 | 82.1 | 86.3 | **85.91** |
| **GPT-4-Turbo**（论文最佳） | 75.92 / **77.62** / 70.08 | 53.01 / 44.31 / 49.31 | **41.03** / 36.52 / 34.63 | **62.00** / 32.00 / 48.00 | **51.32** / 44.26 / 45.69 |
| **GPT-4o** | 72.63 / 71.01 / 62.31 | **54.46** / 42.20 / 47.83 | 38.90 / 34.65 / 30.03 | 56.00 / 38.00 / **54.00** | **50.39** / 42.22 / 42.92 |
| DeepSeek-Chat-V2 | 72.41 / 69.89 / 57.48 | 50.07 / 38.96 / 45.96 | 38.07 / 34.44 / 30.37 | 40.00 / 24.00 / 46.00 | **47.22** / 39.63 / 41.07 |
| DeepSeek-Coder-V2 | 73.90 / 70.17 / 63.00 | 47.22 / 38.24 / 47.26 | 33.09 / 31.82 / 31.56 | 40.00 / 26.00 / 44.00 | **44.26** / 38.57 / 42.75 |
| GPT-3.5-Turbo | 59.95 / 75.68 / 60.92 | 23.45 / 23.16 / 42.09 | 34.40 / 32.54 / 30.25 | 10.00 / 4.00 / 38.00 | 30.85 / 31.41 / **39.34** |
| Llama3.1-70B（开源最佳） | 76.32 / 77.65 / 59.05 | 44.89 / 38.93 / 34.04 | 35.88 / 33.87 / 23.15 | 26.00 / 6.00 / 34.00 | **43.85** / 39.22 / 32.52 |
| Qwen2-72B | 72.50 / 71.13 / 56.37 | 36.97 / 31.81 / 41.33 | 32.20 / 31.85 / 22.36 | 20.00 / 14.00 / 12.00 | **38.13** / 35.14 / 33.91 |
| Qwen2-7B（微调前） | 57.70 / 57.52 / 0.00 | 16.09 / 16.65 / 0.76 | 24.02 / 21.50 / 0.38 | 0.00 / 4.00 / 2.00 | 22.77 / 22.26 / 0.60 |
| **TableLLM (Qwen2-7B)** | 71.05 / 62.34 / 10.59 | 37.25 / 19.95 / 10.34 | 32.60 / 31.95 / 18.76 | 24.00 / 20.00 / 26.00 | **38.32** / 29.09 / 14.54 |
| TableLLM (Llama3.1-8B) | 68.15 / 65.17 / 25.67 | 30.51 / 17.86 / 28.64 | 33.47 / 30.20 / 19.77 | 24.00 / 18.00 / 44.00 | **35.29** / 27.70 / 25.76 |

**四大核心实验洞察与 2025–2026 演进**：
1. **单次执行的 PoT 瓶颈在于代码可执行率（ECR@1）**：尽管 PoT 在纯计算与图表任务潜力巨大，但受限于“一次性生成且无自纠错”，即使 **GPT-4-Turbo 的代码可执行率也仅 78.67%**，小参数模型（如 Qwen2-7B / CodeQwen1.5-7B）更因格式与语法失误几乎跌至 0 分；反而稳定不依赖解释器的 **TCoT 在几乎所有大模型上拿下最高综合分**，而靠“脑内模拟代码运行”的 SCoT 则因模拟误差整体逊于 TCoT。
2. **指令遵循（Parse@1）与能力上限的二次曲线（Figure 5）**：在 7B–13B 小模型上，无思维链的 Direct Prompting（DP）反而常胜过复杂推理模板，原因是 DP 格式简单、Parse@1 高；但曲线右端揭示 DP 存在明显性能天花板，而 TCoT/PoT 只要突破解析率门槛便具备远高于 DP 的上升空间。
3. **2025 年 4 月基准返修与 2025–2026 榜单逼近饱和**：2025 年 4 月 18 日团队清洗了测试集错误并将纯 ROUGE-L 升级为分任务混合指标 `Mix_Metric`（FC/NR 改用 EM，DA 按子类混用 EM / ±10% 容差 EM / ROUGE-L）。官网最新榜单纵向对比清晰展现了从单轮 LLM 到多轮代码 Agent 的能力跃迁与局部饱和轨迹：

| 评测阶段与代表系统 | 评测模式 | Fact Checking | Num-Reasoning | Data Analysis | Visualization | **官方 Overall** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human Performance**（原论文） | 人工专家 | 94.30 | 87.10 | 82.10 | 86.30 | **85.91** |
| GPT-4-Turbo（2024 论文最佳） | 单轮 TCoT (ROUGE-L) | 75.92 | 53.01 | 41.03 | 62.00 | **51.32** |
| DeepSeek-R1 / GPT-5（2025 榜单） | 单轮 DP (Mix_Metric) | — | — | — | — | **56.31 / 59.94** |
| o4-mini-high（2025 单模型最佳） | 单轮 DP (Mix_Metric) | — | — | — | — | **61.69** |
| 字节飞书多维表格 Data Analysis Agent | 2026 多步 Agent | 88.54 | 88.41 | **77.98** | 76.00 | **79.44** |
| WPS AI (Kingsoft Office) | 2026 多步 Agent | 93.75 | 94.96 | **78.12** | 80.00 | **83.00** |
| AskRUI (Dipeak, 2026 榜首) | 2026 多步 Agent | **98.96** | **97.98** | 77.35 | **94.00** | **84.62** |

   可见在多步代码执行与自纠错 Agent 普及后，中等单表上的 FC（94%–99%）与 NR（95%–98%）已几近饱和，仅剩 Data Analysis（~74%–78%）尚留约 10% 区分空间。
4. **明确局限性**：论文明确指出两项结构性边界——未考察超大宽表、多表关联、跨工作表公式依赖等**表格自身结构复杂度**（这正是 [SpreadsheetBench 2](./spreadsheetbench-2.zh.md) 重点突破的方向），且未涉及**图片形态表格**；同时数据来源于开源旧表（WTQ/FinQA 等），存在底层表格表头和数值早已进入大模型预训练语料的潜在风险。

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 控制“单一复杂度主轴”立项，但必须预判并规划下一阶段的“第二维度扩容”
- **论文/一手锚点**：TableBench 有意识地将表格规模锁定在中等体量（$\ge 8$ 行 $\times 5$ 列），集中精力把“问题推理复杂度”从 1–2 步推高到 6.26 步（4 大类 18 子类）；这一策略在 2024 年非常成功，但到 2026 年面对具备代码沙箱自纠错的 Agent 时，中等单表上的 FC（99%）和 NR（98%）迅速饱和。
- **落地做法**：第一代基准建库完全可以效仿 TableBench，先锁定中等干净输入环境，把**任务能力分类树（Taxonomy）与推理步数深度**打透；同时在设计之初就为 v2 预留正交扩容轴——例如将单表平滑扩展为**多表联结、百万行大表采样、脏数据/层级复合表头、多轮追问**，避免整个基准因某一维度被工具链攻克而整体过时。
- **适用边界与避坑**：切忌在构建期直接复用 WTQ/FinQA 等经典公开表的原始数值而不做扰动——即便问题全新编写，模型仍可能因见过原表而降低真实表格解析难度，建议对复用源表做保分布数值重采样或引入最新年份真实财报。

### 5.2 “种子自启发迭代（Self-Inspiration）+ 人工模式回流”是高效扩充长尾题型的标准范式
- **论文/一手锚点**：TableBench 没有让 GPT-4 一次性批量吐出 1,000 道同质化题目，而是每子类仅先人工精写 1 条 Seed + 明确约束定义，每轮限产 5 题，人工挑出**全新推理模式**回灌种子池，逐步滚雪球至 50 条代表性测试题。
- **落地做法**：构建任何垂直领域多子类 Benchmark（如金融分析、日志排障、科研数据处理）时，应建立**“小批量生成 → 模式聚类去重 → 人工吸纳新模式入种子库 → 下一轮反重复采样”**的迭代工作流，把人工精力聚焦在“定义新能力边界和审核代表题”上，而非机械重复写相似题干。
- **适用边界与避坑**：若种子回灌缺乏强制多样性约束，LLM 极易围绕同一种算子（例如反复出求平均值/最大值题）打转；工程上应对每轮候选做算子/AST 模板指纹去重，确保 50 条种子真正覆盖该子类的长尾操作。

### 5.3 “多推理范式交叉投票 + 30% 分歧难题人工兜底”可防高难题被静默筛丢
- **论文/一手锚点**：在构造 TableInstruct（19,661 条）与 TableBench（886 条）真值时，作者并行运行 TCoT、SCoT、PoT 三个异构范式 Agent 投票——三者一致的样本大幅节省标注工时，更重要的是**对投票分歧的高难题没有一刀切丢弃，而是抽样 30% 强制交由人工精标回流**，且测试集 886 题 100% 人工终审。
- **落地做法**：在使用“多模型一致性过滤（Consensus Filtering）”做半自动真值生产时，必须警惕**“一致性幸存者偏差”**——最简单、模型早就会做的题最容易达成一致，而最有区分度的高难题往往恰恰处于分歧区。我们的 Builder 流水线应把**高分歧桶（Disagreement Bucket）**设为优先人工标注队列，专门收割能拉大前沿模型差距的硬骨头。
- **适用边界与避坑**：对测试集真值严禁直接采纳模型多数投票结果（模型间存在共性幻觉与集体算术盲区），必须坚持“测试集 100% 独立人工/可执行代码双轨核验，训练集可采用共识+抽检”。

### 5.4 “基准测试集 + 配套多范式指令集（TableBench + TableInstruct）”双资产联动，验证能力可学习性
- **论文/一手锚点**：作者同步发布 886 题测试集与同分布但隔离的 19,661 条多范式训练集 TableInstruct，并证明 60% 数据即可保留 90%+ SFT 收益、不到 4,000 条样本便让 8B 小模型击败 70B 通用底座。
- **落地做法**：在内部构建新领域评测集时，可顺手沿同一套造题流水线按 1:10–1:20 比例衍生**严格防泄漏（按表格/实体哈希彻底隔离）的配套训练/开发集**，并包含多推理轨（纯文本 CoT + 代码执行 PoT）。这不仅赋能后续模型迭代，也能在建库期反向验证“基准定义的能力是否可被系统性学习，而非无规律随机噪声”。
- **适用边界与避坑**：务必要在表格级别（Table ID / 内容指纹）而非仅在问句级别做 Train/Test 切分——若同一张表格同时出现在训练集和测试集，极易产生隐性记忆泄漏，需在数据发布脚本中强制执行跨表去重断言。

### 5.5 规范化极简答案 Schema 与可执行真值断言，为下游评测铺平道路
- **论文/一手锚点**：TableBench 在标注答案时刻意强制极简核心格式（如 `"10.6"` 而非一整段话），并为 50 道可视化题直接将真值固化为可执行 Python 数组 `y_references = [...]`。
- **落地做法**：Builder 在设计数据 Schema 时，绝不能把“怎么打分”留给下游临时发挥，而应在造题阶段就为每个子类显式标注**答案数据类型（精确实体、数值+单位+精度要求、数值列表、可执行图表断言对象、开放分析要点清单）**，从而使后续确定性判分器天然无歧义。
- **适用边界与避坑**：对于开放式数据分析类问题（如 Causal Analysis / Anomaly Detection），强行压缩成极简短语会导致标准答案丢失关键推导依据；此类子类更适合在建库期直接配套原子化 Checklist/Rubric（类似 [SpreadsheetBench 2](./spreadsheetbench-2.zh.md) 的做法），而非依赖单一短文本参考答案。

---

## 六、原始资料与溯源

- 原始收集表条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 1）
- 论文全文（AAAI 2025 / arXiv:2408.09174 HTML 全文一手通读）：<https://arxiv.org/abs/2408.09174>
- 项目主页与 2025–2026 最新官方榜单（一手核验）：<https://tablebench.github.io/>
- 开源代码库（完整目录树、README 及核心解析/评测源码一手核验）：<https://github.com/TableBench/TableBench>
- 公开数据集（Hugging Face `TableBench.jsonl` 全量 886 条样本分布、18 子类与 8 类图表计数一手核查）：<https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench>
