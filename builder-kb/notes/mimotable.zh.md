---
title: 'MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning'
short_name: MiMoTable
year: 2025
authors: Zheng Li, Yang Du, Mao Zheng, Mingyang Song (Tencent Hunyuan)
tags:
- 任务设计
- 难度与抗饱和
- 真值与参考解
category: 05-table-qa-benchmark
one_liner: 腾讯混元 COLING 2025 双语电子表格基准，构建 428 真实表、1,719 题与六类元操作难度体系。
links:
  paper: https://arxiv.org/abs/2412.11711
  code: https://github.com/jasonNLP/MiMoTable
---

# MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning

[English](./mimotable.md) | **中文**

> **核心提要**：现有表格推理基准大多基于维基百科等来源的“单文件、单 Sheet、单行简单表头”表格，且按 TableQA、Table2Text、Table Manipulation 与 Advanced Data Analysis 四大任务割裂构建，既脱离企业真实 Excel 工作簿的多尺度复杂形态，又无法量化同一任务下不同数据集之间的难度鸿沟。腾讯混元团队发表于 **COLING 2025** 的 **MiMoTable** 从“多尺度真实表格”与“元操作难度标尺”双轴破局：收集覆盖 **7 大真实行业领域** 的 **428 份中英双语 Excel 工作簿**（涵盖复杂层次表头、多 Sheet、多文件组合及单 Sheet 多表，均衡切分为 Simple / Medium / Hard 三档），并定义了 **6 类正交元操作**（Lookup、Edit、Calculate、Compare、Visualize、Reasoning）与 $[1, 4]$ 连续难度公式，经 GPT-4o 协同 Code Interpreter 生成 + 多次推理投票 + 10 名双语专家双盲标注（Cohen's $\kappa = 0.83$）产出 **1,719 组（工作簿、问题、答案/文件交付物）三元组**（其公开表库随后亦被 [TableAgent-Bench](./tableagent-bench.zh.md) 复用）。在 16 个主流 LLM 的评测中，榜首 **Claude-3.5-Sonnet** 准确率仅 **77.4%**，且首次系统揭示了**“文本直读（TXT）vs 代码沙箱（CI）在简单表与困难表上的性能大反转”**——GPT-4o-CI 在简单表高达 81.7%，到困难表却骤降至 50.8%（反被纯文本直读 62.1% 反超 11.3 个百分点）。

---

## 1. 研究动机：真实电子表格的“多尺度失真”与“任务分类失明”

尽管大语言模型在 WikiTableQuestions（WTQ）、WikiSQL、FeTaQA、ToTTo、HiTab、DAEval、WikiTableEdit 与 Text2Analysis 等基准上持续刷高分数，作者通过系统梳理（论文 Table 3）指出既有基准存在两类根本性构造盲区：

1. **表格结构严重理想化**：除 HiTab 和 AIT-QA 局部触及层次表头外，绝大多数传统基准均锁定在“单文件 + 单 Sheet + 单表 + 单行简单表头”的扁平二维矩阵，完全回避了真实办公 Excel 中俯拾皆是的**多层合并单元格表头、跨 Sheet 联动报表、多文件分期汇总以及单个 Sheet 内并排/上下错落排布的多个子表**；同时单一基准往往只测四类任务中的一两项，缺乏统一场景下的综合检验。
2. **粗粒度任务标签无法刻画同任务难度差**：例如 WikiSQL 与 WikiTableQuestions 同属简单表头 TableQA，但 Llama-3-70B 在两者上的准确率相差超过 15 个百分点（82.0% vs 66.7%）——因为 WikiSQL 仅限 SQL 子集可解查询，而 WTQ 包含更复杂的跨行计算与比较。单纯按“任务名称”分类既解释不了同任务内差异，也无法跨任务对齐基准难度。

---

## 2. 多尺度表格分类体系与六类元操作难度建模

### 2.1 四维多尺度电子表格分类法与三档难度配比

MiMoTable 沿**表头类型（简单 vs 复杂层次）**、**Sheet 数量（单 vs 多）**、**文件数量（单 vs 多，多文件为 2–5 个关联 `.xlsx` 组合）**与**单 Sheet 表数量（单表 vs 多表）**四个维度将真实电子表格划分为 7 种形态，并映射为均衡的三档结构难度（Table 1 与 Table 4）：

| 表格难度档位 | 占比 | 具体表格形态组合 | 工作簿/表组数 | 核心结构挑战 |
| :--- | :---: | :--- | :---: | :--- |
| **Simple** | **33.6%** | 单文件 + 单 Sheet + 简单表头 | 144 | 常规单行/单列表头二维结构 |
| **Medium** | **32.5%** | 单文件 + 单 Sheet + 复杂表头 | 72 | 跨行/跨列合并单元格与多级层次表头 |
| | | 多文件（2–5 个）+ 简单表头 | 37 | 跨文件实体对齐与多源汇总 |
| | | 单文件 + 多 Sheet + 简单表头 | 30 | 跨工作表查找、关联与相似表消歧 |
| **Hard** | **33.9%** | 单文件 + 多 Sheet + 复杂表头 | 63 | 跨 Sheet 关联叠加层次表头解析 |
| | | 单 Sheet 多表（无论简单/复杂表头） | 50 | 非规则分块边界切分，所有模型最陡峭短板 |
| | | 多文件 + 复杂表头 | 32 | 跨文件 + 复杂层次结构双重叠加 |

全库 **428 份工作簿/表组**（中文 246、英文 182）覆盖 7 大真实业务域（Figure `DomainDistribution`）：**建筑工程（23%）**、**教育（16%）**、**制造业（16%）**、**综合办公（15%）**、**电商（11%）**、**金融（10%）**与**会计核算（9%）**。

### 2.2 六类元操作（Meta Operations）与 $[1, 4]$ 连续难度公式

为打通四类传统任务（TableQA、Table2Text、Table Manipulation、Advanced Data Analysis）并实现跨基准难度量化，MiMoTable 将所有表格问题解构为 6 种互不重叠的原子元操作，按认知复杂度分为 3 个等级（Table 2 与 Figure `OperationDistribution`）：

```text
  [Grade 1: 基础定位与编辑]        [Grade 2: 逻辑运算与呈现]             [Grade 3: 隐式推理]
  ├─ Lookup (1,609 题, 93.6%)     ├─ Calculate (926 题, 53.9%)         └─ Reasoning (258 题, 15.0%)
  └─ Edit   (   78 题,  4.5%)     ├─ Compare   (613 题, 35.7%)             (推导表中未显式给出的
                                  └─ Visualize (104 题,  6.1%)              因果/趋势/规律结论)
         │                                     │                                     │
         ▼ 任意组合映射覆盖既有四大任务：
  • TableQA ◄── Lookup + Compare + Calculate        • Table Manipulation ◄── Lookup + Edit
  • Table2Text ◄── Lookup + Reasoning               • Advanced Data Analysis ◄── 全部 6 类组合
```

设第 $i$ 道题涉及 $K_i$ 个**去重后**的元操作序列 $OP_{q_i} = [op_1, \dots, op_{K_i}]$，对应等级序列为 $S_{q_i} = [s_1, \dots, s_{K_i}]$（$s_k \in \{1, 2, 3\}$），最高等级 $ms_{q_i} = \max(S_{q_i})$，则单题难度 $qs_i \in [1, 4]$ 与全集平均难度 $ds$ 定义为（Eq. 3–6）：

$$qs_i = ms_{q_i} + \frac{\sum_{k=1}^{K_i} s_k - ms_{q_i}}{M_{ms_{q_i}}}, \qquad M_{ms_{q_i}} = \begin{cases} 1, & ms_{q_i} = 1 \\ 6, & ms_{q_i} = 2 \\ 8, & ms_{q_i} = 3 \end{cases}, \qquad ds = \frac{1}{N} \sum_{i=1}^{N} qs_i$$

其中分母 $M_{ms_{q_i}}$ 为锁定最高等级 $ms_{q_i}$ 时其余所有不重复元操作等级之和的理论最大值（如 $ms=3$ 时其余 5 项和为 $2+2+2+1+1=8$；$ms=2$ 时其余两项 2 级与两项 1 级之和为 $2+2+1+1=6$）。该公式保证**高阶操作主导整数位，辅助复合操作决定小数位**。全集 1,719 题中，难度落在 $[1, 2)$ 区间占 **18.1%（311 题）**、$[2, 3)$ 占 **66.9%（1,150 题）**、$[3, 4]$ 占 **15.0%（258 题）**，中英文及总体平均难度均为 **$ds = 2.2$**。

### 2.3 真实三元组与多模态交付物样例拆解

论文 Figure 1（`Inbound and Outbound Management Details Form`——单文件、多 Sheet、含 `Inbound Details` / `Outbound Details` 二级合并表头的 **Hard Table**）直观展示了同一张复杂工作簿如何通过不同元操作组合派生出跨任务、跨形态的三元组：

| 任务形态 | 用户问题示例 | 元操作组合 | 难度 $qs_i$ | 标准答案载体 |
| :--- | :--- | :--- | :---: | :--- |
| **TableQA（单点定位）** | *What is the product code of product 1?* | `[Lookup]` | $1.00$ | 纯文本（`CP-001`） |
| **Table Manipulation** | *Highlight the "Product Name" column in red.* | `[Lookup, Edit]` | $2.00$ | 修改并染色的 `.xlsx` 文件 |
| **Visualization** | *Draw a line chart to visualize inbound quantity of different products.* | `[Lookup, Visualize]` | $2.17$ | 生成的折线图 `.jpg` 图像 |
| **复杂计算对比（开源中文真例）** | 哪个子目的综合单价最高？（`生产制造 表格 (594).xlsx`，复杂表头） | `[Lookup, Calculate, Compare]` | $2.50$ | 文本结论 + 数值（`现浇砼构件钢筋中12m内`，`5090元`） |

这种“一表多操作派生”范式不仅显著提高了高成本真实 Excel 的语料复用率，还天然在同一数据基座上对齐了读写、统计、推理与可视化四类能力的评测坐标。

---

## 3. 数据构造流水线、长表表示与开源仓一手结构审计

### 3.1 端到端数据生产与双盲核验闭环

```text
[1. 真实 Excel 采集与合规脱敏]
  ├─ 中文来自百度文库、英文来自 Google 检索 (均为真实 .xlsx)；随机抽取部分单表拼为 2–5 文件组
  └─ 人工剔除乱码/重噪/非表文件 ─▶ 敏感 PII (姓名/电话/地址) 由 GPT 随机替换但保留表头 ─▶ 法务复核
                                    │
                                    ▼
[2. 基于元操作的问题生成与两轮质检]
  ├─ 提取表内容为 XML+Markdown 格式 ─▶ 提示 GPT-4o 按多样元操作组合批量出题 (多 Sheet/多文件强制跨表)
  ├─ 先试产 50 题人工诊断缺陷并迭代 Prompt ─▶ 全量生成后经 GPT-4o 自检相关性/元操作 + 人工筛除劣题
  └─ 产出 1,719 题 (中文 1,048 + 英文 671)
                                    │
                                    ▼
[3. Code Interpreter 真值合成 + 投票过滤 + 双专家标注]
  ├─ 将原始 .xlsx 直接喂给带 Code Interpreter 插件的 GPT-4o，执行 Python 生成文本答案 / 修改后 Excel / 图表
  ├─ 三重质量门禁: ① 代码报错即判无效；② 多次推理取众数，若全部分歧则直接丢弃样本；
  └─               ③ 10 名数据分析专家 (中英母语各 5 名) 每题双人独立复核纠错，Cohen's κ = 0.83
```

### 3.2 长表表示策略与开源语料（`jasonNLP/MiMoTable`）一手实证审计

**长表序列化与截断机制**：核验仓库 `src/model_inference.py` 与论文 Figure `markdown.pdf` 可知，面对纯文本 LLM（非 Code Interpreter 路径），MiMoTable 并未引入专门的压缩编码算法，而是用 `pandas.read_excel(file_path, sheet_name=None)` 逐 Sheet 导出 Markdown，外层套用 `<Table><Table Name>...</Table Name><Table Content><Sheet><Sheet Name>...</Sheet Name><Sheet Content>...</Sheet Content></Sheet></Table Content></Table>` XML 标签，并按 **`per_sheet_len = int(128000 / sheet_num)` 做等分字符硬截断**。论文 Figure `markdown.pdf` 直观展示了这种扁平化的结构破坏力——例如原 Excel 中 `Product 1 / 2 / 3` 跨 4 列合并、纵轴 `Necklace Set / Pendant` 跨 4–5 行合并的“产品销售分析表”，一旦转成 Markdown 便充斥 `||||` 空单元格，肉眼尚难对齐父子层级，直接导致下游 LLM 频繁串行错位。

**对 GitHub 开源仓 `data/` 的全量扫描审计**：逐行解析 `problems.json` 并通过 XML 扫描全部 **501 个 `.xlsx` 磁盘文件**（零解析报错），我们发现若干论文正文未展开的一手数据特征与工程细节：

| 审计维度 | 中文子集（`data/chinese`） | 英文子集（`data/english`） | Builder 侧结构洞察 |
| :--- | :---: | :---: | :--- |
| **公开题目数（论文宣称）** | **995**（1,048） | **641**（671） | 开源集共 1,636 题，比论文少 83 题；全部 1,636 题按 Eq. 3–5 复算难度 **0 处误差** |
| **磁盘 `.xlsx` 数 / 唯一表组** | 295 文件 / 242 表组 | 206 文件 / 174 表组 | 合计 501 文件（因多文件组每组含 2–5 个文件，对应 416 个逻辑表组） |
| **含合并单元格工作簿占比** | **63.1%**（186/295，共 5,060 处合并区） | **60.7%**（125/206，共 2,741 处合并区） | 超六成真实工作簿含合并单元格（总计 7,801 处），印证复杂层次表头的高密度真实性 |
| **多 Sheet 占比 / 最大 Sheet 数** | 24.1%（71/295）/ 最多 **15** Sheet | 20.9%（43/206）/ 最多 **5** Sheet | 中文工作簿跨表纵深显著大于英文 |
| **行数规模（中位 / P90 / 最大）** | 26 / 142 / **30,556 行**（宽至 256 列） | 22 / 66 / **176 行**（宽至 57 列） | 中英表格规模明显不对称：超长宽表几乎全集中在中文子集，英文表体量偏轻 |
| **`Edit` / `Visualize` 题与交付物** | **115 题**（Edit 54 + Vis 71；含 53 `.xlsx` + 65 `.jpg`） | **0 题**（无 `output_file` 目录） | 交付物类题目仅存在于中文子集，且 JSON 字段名为 `output_file_list`（无文本 `answer` 键），与 README 所写 `output_files` 存在命名出入 |

---

## 4. 16 模型实验结果、TXT vs CI 反转规律与难度标尺验证

主实验（Table 5）评测了 16 个开源/闭源/专训表格模型（由于多数通用 LLM 无法直接生成修改后的 Excel 与统计图，评测统一剔除了 `Edit` 与 `Visualize` 两类元操作，并用 GPT-4o 担任裁判）：

| 模型 | Overall | EN / ZH | Simple / Medium / Hard | `[1,2)` / `[2,3)` / `[3,4]` | Lookup / Compare / Calculate / Reasoning |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude-3.5-Sonnet** | **77.4%** | **79.0%** / **76.2%** | 81.3% / **75.5%** / **72.1%** | **89.0%** / **77.1%** / **63.3%** | **89.0%** / **79.7%** / **76.1%** / **63.3%** |
| **GPT-4o-CI** *(Code Interpreter)* | 69.2% | 70.8% / 68.1% | **81.7%** / 67.1% / **50.8%** | 81.0% / 71.1% / 45.8% | 81.0% / 73.1% / 70.6% / 45.8% |
| **GPT-4o-TXT** *(Markdown 直读)* | 69.0% | 69.3% / 68.8% | 73.8% / 66.2% / **62.1%** | 85.1% / 67.6% / 53.9% | 85.1% / 73.1% / 64.5% / 53.9% |
| **Gemini-1.5-Pro** | 60.2% | 61.6% / 59.1% | 64.9% / 57.4% / 55.3% | 86.1% / 55.0% / 47.6% | 86.1% / 60.3% / 50.2% / 47.6% |
| **Llama-3.1-70B-Instruct** | 57.0% | 56.6% / 57.3% | 64.0% / 51.6% / 51.3% | 82.0% / 52.1% / 45.1% | 82.0% / 57.7% / 48.8% / 45.1% |
| **Qwen2-72B-Instruct** | 55.7% | 51.5% / 58.8% | 61.4% / 52.6% / 49.2% | 80.4% / 50.1% / 46.9% | 80.4% / 56.3% / 45.5% / 46.9% |
| **Llama-3-70B-Instruct** | 53.7% | 52.3% / 54.8% | 60.1% / 48.6% / 48.5% | 78.9% / 47.8% / 46.1% | 78.9% / 51.5% / 44.4% / 46.1% |
| **Llama-3.1-8B / Qwen2-7B** | 44.1% / 41.6% | 44.0 / 40.5 vs 44.2 / 42.4 | 49.0 / 45.6 $\to$ 36.4 / 35.5 | 70.0 / 70.9 $\to$ 34.9 / 35.1 | 70.0 / 70.9 $\to$ 34.9 / 35.1 |
| **TableLlama** *(表格专训模型)* | 21.1% | 23.9% / 19.1% | 25.4% / 20.0% / 14.9% | 45.4% / 16.3% / 9.9% | 45.4% / 15.5% / 14.4% / 9.9% |

1. **TXT vs CI 性能反转现象（Figure `exp_two_approach`）**：尽管 GPT-4o-CI（69.2%）与 GPT-4o-TXT（69.0%）总分几乎打平，分桶拆解却呈现剧烈反转——在 **Simple Table** 上，CI 凭借精确计算在 Calculate（~86.2% vs ~66.8%）与 Compare（~86.5% vs ~77.5%）大胜 TXT；但在 **Hard Table** 上，**TXT 在 Lookup、Compare、Calculate、Reasoning 全部四项全面反超 CI**（Hard 总体 62.1% vs 50.8%，领先 +11.3 pp），原因在于面对多层合并表头、多 Sheet 与单 Sheet 多表，代码模型根本写不出正确的行列索引与数据切片代码，而文本直读只要在窗口内即可借助全局语义“读懂”视觉布局；
2. **结构短板雷达图（Figure `Radar`）**：7 种表格形态中，**单 Sheet 多表（`multiple tables`）**是所有模型跌落最深的一致黑洞，其次为“多 Sheet + 复杂表头”与“多文件 + 复杂表头”；专训小模型 TableLlama 因强依赖已知规范表头格式，在真实复杂 Excel 上仅得 21.1%（Reasoning 低至 9.9%），传统神经符号方法如 Binder 甚至无法输入；
3. **跨基准元操作难度标尺验证（Figure `ExpMetaOp`）**：用 GPT-4o 按元操作对三个均为“简单表头”的数据集打分，得到 **WikiSQL（$ds = 1.5$）< WikiTableQuestions（$ds = 2.0$）< MiMoTable-Simple（$ds = 2.2$）**；所有 5 个被测代表模型（Claude-3.5-Sonnet、GPT-4o-CI、Gemini-1.5-Pro、Llama-3-70B、TableLlama）的准确率均随 $ds$ 严格单调下降（例如 Llama-3-70B：82.0% $\to$ 66.7% $\to$ ~52%），实证了元操作体系作为跨基准统一难度标尺的有效性。

**局限与边界**：论文坦言未通过 SFT 验证各元操作的迁移增益、未针对不同模型做 Prompt/超参调优，且评测暂未纳入超长上下文表格截断下的专门压缩方法，也未覆盖所构建的 `Edit`/`Visualize` 题型实测。

---

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 以“表格结构复杂度 $\times$ 元操作组合难度”双正交轴统筹造题，彻底告别粗粒度任务标签
- **论文/一手锚点**：MiMoTable 把真实表格按四维拆出 Simple/Medium/Hard（33.6% / 32.5% / 33.9% 近似等比），同时把用户查询解构为 6 类带等级权重的元操作（Eq. 3–6），成功量化了同属 TableQA 的 WikiSQL（1.5）、WTQ（2.0）与 MiMoTable-Simple（2.2）之间的真实难度阶梯。
- **落地做法**：在我们构建表格、文档、SQL 或多模态数据基准时，出题立项阶段就应建立**“数据介质复杂度轴 $\times$ 认知元操作轴”二维采样矩阵**：介质轴强制配比合并单元格、多 Sheet、跨文件与单 Sheet 多表；操作轴显式配额高阶复合操作（尤其是 Grade 2–3 的 Calculate + Compare + Reasoning 组合），并在合成 Prompt 中直接下发目标元操作集合，避免 LLM 自由出题扎堆在低价值纯 Lookup 题上。
- **适用边界与避坑**：MiMoTable 原始公式对每个元操作去重计次（连做 5 步嵌套计算与 1 步简单求和同记 1 个 `Calculate`），若要构建面向深度推理的高阶基准，应在元操作轴外补充**“推理跳数/中间派生指标数”**作为第二深度因子。

### 2. 把“单 Sheet 多表 + 合并单元格层次表头”作为低成本抗饱和核武器
- **论文/一手锚点**：一手 XML 审计显示 62.1% 的真实工作簿含合并单元格（7,801 处），Radar 图与 TXT-vs-CI 实验证实 `multiple tables`（单 Sheet 多表）与 `complex header` 直接击穿了代码沙箱模型（GPT-4o-CI 在 Hard 表暴跌 30.9 pp 至 50.8%）。
- **落地做法**：搜集工业表格语料时，切勿用“能被 `pandas.read_excel()` 一键干净读入”作为入库清洗标准——那样会把最有区分度的真实复杂表格全部滤掉！相反，应保留原始 `.xlsx` 二进制文件及其合并单元格、多区域分块、标题说明行与汇总脚标，专门设立“脏布局/多子表”硬核分区，同时对代码型和文本型 Agent 形成真实压力测试。
- **适用边界与避坑**：真实网络爬取的 Excel 往往混有打印排版空行、纯截图插图、损坏公式缓存值（`openpyxl` `data_only=True` 读出 `None`），入库前必须过一道**“公式重算落盘（如 LibreOffice headless 重算保存）+ 非空有效数据占比校验”**，防止坏表污染真值。

### 3. 复用“Code Interpreter 多采样执行 + 众数投票 + 专家双盲核验”的半自动真值生产闭环
- **论文/一手锚点**：MiMoTable 面对带数值计算、文件编辑与画图的题目，采用“GPT-4o Code Interpreter 执行 $\to$ 报错直接淘汰 $\to$ 多次推理众数投票（全分歧样本直接丢弃） $\to$ 10 名双语专家双盲复核（$\kappa = 0.83$）”四步漏斗，显著降低了人工从零写代码验算的标注成本。
- **落地做法**：在构建需要精确统计答案或文件产物的 Benchmark 时，将**“沙箱代码可执行性”**与**“多采样自一致性（Self-Consistency Voting）”**前置为廉价自动过滤器，只把通过一致性筛选的候选样本与执行代码一并推给领域专家复核；特别值得借鉴的是论文中**“先试产 50 题做人工复盘再迭代合成 Prompt”**的冷启动纪律，能以极小成本堵住 80% 的系统性造题偏差。
- **适用边界与避坑**：单纯用同一模型（GPT-4o）的 Code Interpreter 跑多次采样，在面对复杂表头时容易出现**“系统性一致算错”**（每次都错选了同一列但结果彼此一致！）。更稳妥的做法是采用**异构双模型交叉求解**（例如 Claude + GPT 各自写代码求解，或文本直读与代码执行结果交叉比对），凡跨范式分歧样本必须标红送人工仲裁。

### 4. 长表格序列化不能止步于均分字符截断，需为文本路径设计结构感知压缩表示
- **论文/一手锚点**：`src/model_inference.py` 用 `pd.read_excel().to_markdown()[:int(128000/sheet_num)]` 粗暴截断，导致 30,556 行的中文大表与 15-Sheet 工作簿大量丢尾，且合并单元格退化为 `||||` 空串（Figure `markdown.pdf`）。
- **落地做法**：若基准同时面向非工具纯文本 LLM 与代码 Agent，数据工具包应内置**结构保真表序列化器**：① 读取 `.xlsx` 原生 `merged_cells` 区间，采用“父级路径填充”或 HTML `rowspan`/`colspan` / 坐标索引锚点（如 `A1:D1`）保留层次语义；② 超过窗口时改用**表头+首尾行+按 Sheet 有效单元格数按比例配额**或基于 `SheetCompressor` 式的锚点压缩，绝不机械按 Sheet 数均分字符预算。
- **适用边界与避坑**：序列化改写本身不能改变原始 `.xlsx` 文件，基准仓库应始终以**原生未改写 `.xlsx`**作为唯一标准数据载体，把 Markdown/HTML 转换作为可替换的基线前处理模块解耦存放。

### 5. 严守双语对称性与发布前 Schema 一致性巡检
- **论文/一手锚点**：一手审计开源仓发现中英子集存在显著隐性不对称——中文表最高 30,556 行 / 15 Sheet 且独占全部 115 道 `Edit`/`Visualize` 题，而英文表最高仅 176 行 / 5 Sheet 且 0 道编辑/画图题；此外 JSON 字段 `output_file_list` 与 README 文档的 `output_files` 不一致，公开总数（1,636）较论文（1,719）少了 83 题且未附 changelog 说明。
- **落地做法**：构建双语/多语 Benchmark 时，应制定**跨语种结构分布对齐清单**（按行数分位数、Sheet 数、合并单元格比例与全部元操作类别分别监控中英偏差），并在仓库发布前跑自动化验证脚本，逐项校验 README 字段声明、磁盘文件引用完整性（确保每条 `spreadsheet_list` 和 `output_file_list` 100% 可打开）及论文统计数与开源版本的差异说明。
- **适用边界与避坑**：切忌通过把中文真实报表粗暴机翻成英文来“凑”双语对称——机翻会引入生造领域术语与币种/会计准则错位（观察英文目录中已隐约出现若干中式场景表名如 `TaobaoAffiliate`、`YoungPioneers`），真正高质量的双语基准应坚持各语种独立原生态采集与等量纲抽样。

---

## 原始资料与溯源

- 原始调研汇总条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 4，MiMoTable）
- 论文原文（arXiv 2412.11711 / COLING 2025 主会 `2025.coling-main.173`）：<https://arxiv.org/abs/2412.11711> · <https://aclanthology.org/2025.coling-main.173/>
- 官方开源代码与完整数据集：<https://github.com/jasonNLP/MiMoTable>
- 核验范围：已逐行核验 arXiv LaTeX 源码 `coling_latex.tex`（正文 + Tables 1–9 + Eq. 1–6 + 全部渲染图表精确数值），并直接克隆审计 `jasonNLP/MiMoTable` 仓库源码（`src/*.py`）与全量 `data/chinese`、`data/english` 下的 `problems.json`（1,636 条）及 501 个 `.xlsx` 工作簿底层 XML 结构统计。
