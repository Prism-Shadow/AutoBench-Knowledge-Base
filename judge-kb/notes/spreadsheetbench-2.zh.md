---
title: 'SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows'
short_name: SpreadsheetBench 2
year: 2026
authors: Renmin University of China / Zhongguancun Academy / Aptura AI / Shortcut AI / AfterQuery — Jian Zhu, Yuzheng Zhang, Zeyao Ma, Bohan Zhang, Armin Schoepf, Daniel Woloch, Peter Yiliu Wang, Guangyu Robert Yang, Samuel Jacob, Siddharth Nagisetty, Abhiram Chundru, Jean Lin, Spencer Mateega, Jing Zhang
tags:
- 确定性验证
- Rubric 设计
- Judge 校准与对齐
category: 05-table-qa-benchmark
one_liner: 拆解商业电子表格基准的迭代重算、回归修改双轨校验与三VLM投票Rubric校准体系及源码细节。
links:
  paper: https://arxiv.org/abs/2606.29955
  site: https://spreadsheetbench.github.io/
  dataset: https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2
  code: https://github.com/RUCKBReasoning/SpreadsheetBench-2
---

# SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows

[English](./spreadsheetbench-2.md) | **中文**

> **核心提要**：中国人民大学等联合团队发表于 NeurIPS 2026（arXiv:2606.29955）的端到端商业电子表格工作流基准（321 题、均 11.8 工作表、均 593.5 修改单元格）。从 **Judge 与确定性/多模态验证器工程视角**看，SpreadsheetBench 2 构建了目前电子表格与办公交付物领域最严谨的双轨评审架构：对 **Financial Modeling / Template / Debugging（297 题）**，摒弃静态文本匹配，采用 **LibreOffice 无头 UNO 服务开启循环迭代重算（`IterationCount=100`）→ 自动拆分目标修改格（Modification）与非目标回归格（Regression）→ 按任务类型自适应切换“1% 相对容差+金融无意义值等价 / Office 主题色 RGB 解析 / 公式归一化比对”** 的确定性双指标体系；对 **Visualization（24 题）**，通过 **Windows Excel/WPS COM 接口原生导出图表 PNG**，交由 **GLM-4.6V** 逐条判定平均每题 ~33.6 条（全集 806 条）的专家原子化 Rubric（覆盖 Data Correctness 与 Format Compliance），并以 **3-VLM 交叉评估（平均 Spearman $\rho = 0.924$）与 806 项人工盲审（多数投票一致性达 94.5%）**完成系统校准。同时，本文通过对 `evaluation.py`、`open_spreadsheet.py` 与 `run_visual_vlm_checklist_eval.py` 的逐行源码审计，揭示出**隐藏的 `0.998` 回归率向上取整阈值**、**缺失文件被排除出 Modification/Regression 均值分母**、**`score > 0.7` 二值阈值对主表与附录得分口径的影响**及 **`None == 0` 等价边界**等关键实现细节。

---

## 一、从 v1 到 v2 的验证范式演进与双轨评审全景

SpreadsheetBench v1（NeurIPS 2024）针对孤立单公式操作，采用类 OJ（Online Judge）多测试用例工作簿验证逻辑正确性；但当 SpreadsheetBench 2 将评测升级为涵盖 **321 道真实商业多表工作流（均 11.8 表、最高 99 表、均 593.5 修改格）** 时，核心验证挑战彻底转变为两类截然不同的交付物难题：
1. **大型联动财务工作簿（297 题）**：必须同时验证“该算的都算对了（Modification）”与“不该碰的既有模型一格都没弄坏（Regression）”，且必须兼容金融建模中的循环引用迭代、容差舍入、`#DIV/0!` 与 `N/A` 商业等价显示、硬编码排查与字体色标规范；
2. **工作簿原生商业图表（24 题）**：无法像 [TableBench](./tablebench.zh.md) 那样靠抽取 Matplotlib y 轴数组蒙混过关（原生 Excel 图表样式、数据系列映射、双轴、图例与估值区间标签极其多样），必须基于真实渲染图像与原子化专家 Rubric 进行视觉核验。

基于对 `RUCKBReasoning/SpreadsheetBench-2/evaluation/` 全量源码的一手审计，整套评测流水线架构如下：

```text
[沙箱执行期：独立无网 Docker 容器 (SWE-agent, 50 轮, 只读输入挂载 + 私有输出目录)]
                                │
          ┌─────────────────────┴─────────────────────┐
          ▼                                           ▼
[轨道 A：297 题表格/建模/调试 (Linux 可跑)]      [轨道 B：24 题可视化 (需 Windows Excel/WPS COM)]
  1. open_spreadsheet.py                         1. run_visual_vlm_checklist_eval.py
     └─ 启动 LibreOffice Headless UNO (port 2002)   └─ win32com 打开 .xlsx (UpdateLinks=0,
        开启迭代计算 (IsIterationEnabled=True,           失败回退 keep_links=False 净化副本)
        IterationCount=100, Epsilon=0.0001)          └─ 遍历 ChartObjects().Chart.Export(PNG)
        calculateAll() → 覆写刷新缓存值                  + 文件大小稳定性轮询 (3×0.2s)
  2. evaluation.py (双模态加载: 值 + 公式)        2. VlmJudge (默认 glm-4.6v, 结构化 JSON)
     └─ 比对 Input vs Golden 在 answer_position      └─ 逐条判定专家原子化 Checklist (共 806 条)
        自动划分 Modification 格 vs Regression 格        输出 {pass_ids, fail} + 截断 JSON 修复
     └─ 3 种自适应校验器: 默认数值 / 字体RGB / 公式   3. 双层级汇总：
     └─ 汇总 Modif.、Reg. (≥0.998→1.0) 与 Acc.          连续 rubric score 与二值 acc (score > 0.7)
```

---

## 二、轨道 A：表格确定性验证器逐行源码级拆解（`open_spreadsheet.py` & `evaluation.py`）

### 2.1 LibreOffice UNO 迭代重算机制（解决 `openpyxl` 缓存空值与循环引用）
Python `openpyxl` 写入公式后**不会计算公式缓存值**，若直接以 `data_only=True` 读取将全为 `None`。`open_spreadsheet.py` 启动常驻无头 LibreOffice UNO Socket 服务（`127.0.0.1:2002`）批量重算，并在第 203–207 行显式开启财务建模刚需配置：
```text
doc.IsIterationEnabled = True
doc.IterationCount = 100
doc.IterationEpsilon = 0.0001
doc.calculateAll()
```
此举确保了 LBO/DCF 模型中常见的“利息支出 ↔ 期末现金/债务循环引用”能够收敛到与 Excel 一致的稳态值，随后以 `Calc MS Excel 2007 XML` 过滤器回写缓存值。

### 2.2 自动划定目标格 vs 回归格与三大自适应校验模式
`evaluation.py` 不要求人工额外手写每个修改单元格坐标，而是给定 `answer_position`（支持带逗号工作表名的引号感知解析器 `parse_answer_position`）后，自动逐格比对 `wb_input` 与 `wb_gt`：
- **输入与金标不同** → 归入 `modification_cells`（目标修改集合）；
- **输入与金标相同** → 归入 `regression_cells`（回归保真集合，严防 Agent 破坏原有模型）。

随后依据任务路径自动路由至三种精确比对模式（`evaluation.py:428–436`）：

| 路由条件 | 校验模式与底层加载 | 核心等价性与归一化规则（源码精确实现） |
| :--- | :--- | :--- |
| **默认模式**（Template / FinModel / 大多数 Debugging） | **计算值比对**（`data_only=True` + 公式副本兜底） | ① **1% 相对数值容差**（直接用原始数值比较防舍入边界抖动）：$\frac{|v_1 - v_2|}{\max(|v_1|,|v_2|)} \le 0.01$；若其一为 0 则用绝对容差 $|v_1-v_2|\le 0.01$；<br>② **金融无意义占位符等价**：`#DIV/0!`、`#N/A` 与 `N/A`、`NM`、`NOT MEANINGFUL`、`—`、`--` 等价（兼容 `IFERROR` 优雅处理）；<br>③ **空值与零值等价**：`""`、`None` 与数值 `0` 互相等价；日期转 Excel 序列数取整；<br>④ **错误值公式回退**：若任一单元格为 Excel 错误（`#REF!` 等），自动回退到 `data_only=False` 比对公式文本。 |
| `Debugging` 且路径含 **`Color`** | **计算值 + 字体 RGB 颜色双校验**（`with_font_color=True`） | 除满足默认计算值一致外，必须通过 `_get_color_rgb()` 核验字体颜色后 6 位 RGB 一致；源码内置了 Office 默认 10 槽 Theme 调色板及 `tint` 明暗度线性变换公式，解决 Excel 主题色与显式 RGB 编码差异。 |
| `Debugging` 且路径含 **`Embedded`** | **公式结构比对**（`with_formula=True`, `data_only=False`） | 针对“消除公式内硬编码常数”任务，仅比计算值无法区分硬编码与动态引用，故强制比对公式字符串：忽略大小写、剥离 `$` 绝对引用符与兼容历史 `=+` 前缀，并支持 CSE `ArrayFormula.text`。 |

### 2.3 端到端全对判定（`Accuracy`）的隐藏容错与主评测结果
在 `evaluation.py:453–458` 中，最终任务级 `accuracy` 的计算包含一条主论文未细展开的**关键工程容错**：
$$\text{Reg}' = \begin{cases} 1.0 & \text{if } \text{Reg} \ge 0.998 \\ \text{Reg} & \text{otherwise} \end{cases}, \qquad \text{Accuracy} = \mathbb{I}(\text{Reg}' = 1.0 \;\land\; \text{Modif} = 1.0)$$
即对动辄含数千回归格的大型工作簿给予 **0.2% 回归容错**（避免 LibreOffice 重算 1–2 个无关单元格微小漂移误杀整题），同时对所有目标修改格坚持 **100% 严苛全对**。

这组双指标在 8 个前沿模型与 4 套 Agent 脚手架上制造出极高的区分度（Table 3 & Table 4）：

| 模型（统一 SWE-agent 沙箱） | Template<br>(Modif. / Acc.) | Financial Modeling<br>(Modif. / Acc.) | Debugging<br>(Modif. / Acc.) | Visualization<br>(Acc.) | **Overall**<br>(Modif. / **Acc.**) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | **91.97** / **52.58** | **89.69** / **34.00** | **50.38** / **12.00** | **62.50** | **77.20** / **34.89** |
| **GPT-5.2** | 83.84 / 35.05 | 87.07 / 33.00 | 39.07 / 8.00 | 45.83 | 69.85 / 26.79 |
| **Gemini 3.1 Pro** | 86.06 / 28.87 | 85.26 / 31.00 | 41.86 / 7.00 | 41.67 | 70.91 / 23.68 |
| **GLM-5**（开源最佳） | 66.60 / 17.53 | 78.44 / 22.00 | 29.06 / 7.00 | 37.50 | 57.95 / 17.14 |
| DeepSeek-V3.2 | 75.19 / 25.77 | 59.78 / 7.00 | 28.71 / 10.00 | 33.33 | 54.35 / 15.58 |
| Kimi K2.5 / Qwen3.5-397B | 67.08 / 18.56 \| 65.62 / 17.53 | 64.86 / 15.00 \| 69.59 / 10.00 | 19.48 / 4.00 \| 24.06 / 3.00 | 41.67 \| 25.00 | 50.31 / 14.64 \| 52.96 / 11.22 |
| MiniMax M2.5 | 50.14 / 7.22 | 62.05 / 8.00 | 16.76 / 4.00 | 16.67 | 42.91 / 7.17 |

- **控制变量的脚手架敏感度（Table 4，50 题固定 GLM-5）**：自研 SWE-agent 脚手架（46.32% Modif. / **15.45% Acc.**）> Claude Code（43.47% / 14.20%）> Kilo（43.12% / **8.66%**）≈ Cline（41.98% / **8.66%**）——四者单格修改率仅差 4 分，全表 Accuracy 却差近一倍，说明 **端到端严格回归校验对脚手架的防破坏设计高度敏感**。商业产品子集（30 题）中 Claude for Excel 最高亦仅 **15.4%**。

---

## 三、轨道 B：可视化 VLM-as-a-Judge、原子 Rubric 设计与三 Judge 校准

由于原生 Excel 图表形态各异，作者为 24 道 Visualization 任务手工打造了总计 **806 条二元原子化检查项（平均每题 33.6 条！）**，严格切分为 **Data Correctness（数据正确性）** 与 **Format Compliance（格式规范性）** 两大维度。下表摘录 Appendix B.4 Task 129（足球场估值图，共 24 项）的代表性条目，展示其“仅凭视觉证据即可无歧义证伪”的颗粒度：

| 条目编号 | 原子化检查断言示例（Task 129: Football Field Valuation Chart） | 所属维度 |
| :---: | :--- | :---: |
| #1–#2 | 图表为横向条形区间图；标题严格为 *"Project Mars – Standalone Valuation Summary"* | Format Compliance |
| #3 | 6 种估值方法自上而下依次为 DCF、Precedent Transactions、Mgmt 2026E、Mgmt 2027E、Analyst Target、52-Week Range | Format Compliance |
| #4–#6 | X 轴起于 \$15.00、止于 \$65.00，且以 \$5.00 为间隔显示网格线 | Format Compliance |
| #7–#12 | Analyst Target 与 52-Week Range 条柱为浅蓝色，其余 4 条估值柱为深蓝色 | Format Compliance |
| #13–#14 | DCF 条柱在 X 轴精确起于 41.89、止于 51.56，且数据标签显示 `"41.89"` 与 `"51.56"` | Data Correctness |
| #15–#24 | 其余 5 种估值方法的条柱起止坐标及对应起止数据标签逐一核对（如 52-Week 为 `38.65` 与 `44.4`） | Data Correctness |

**系统性多 VLM 校准与 806 项专家人工盲审（Appendix D.2, Tables 8–9）**：

| 评测模型 | GLM-4.6V (Table 8) | GPT-5.5 | Qwen3.7-plus | Majority Vote | Figure 11 (Data / Format / Overall) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | 62.50 | **71.09** | 62.35 | **65.79** | 72.7 / 82.0 / **76.2** |
| **GPT-5.2** | 45.83 | 58.13 | 54.85 | 56.07 | — / — / **70.4** |
| **Gemini 3.1 Pro** | 41.67 | 52.58 | 44.62 | 47.41 | 60.7 / **83.3** / **69.0** |
| **GLM-5** | 37.50 | 53.07 | 47.58 | 46.58 | — |
| **Kimi K2.5** | 41.67 | 49.49 | 44.82 | 43.00 | — |
| **DeepSeek-V3.2** | 33.33 | 39.34 | 35.00 | 36.88 | — |
| **Qwen3.5-397B-A17B** | 25.00 | 40.15 | 33.80 | 36.98 | — |
| **MiniMax M2.5** | 16.67 | 26.99 | 29.48 | 26.73 | **31.4** / 64.7 / — |

| 人工盲审一致性审计（Claude Opus 4.6 全部 24 题，806 项判定） | Data Correctness | Format Compliance | **Overall Agreement** |
| :--- | :---: | :---: | :---: |
| GLM-4.6V（主实验默认 Judge） | 90.9% | 90.9% | **90.9%** |
| GPT-5.5 | 93.8% | 92.1% | **93.2%** |
| Qwen3.7-plus | 91.9% | 89.9% | **91.2%** |
| **3-VLM Majority Vote（逐项多数投票）** | **95.1%** | **93.5%** | **94.5%** |

- **排序高度稳健但绝对打分松紧不同**：三位 VLM Judge 间两两 Spearman 秩相关分别为 **0.898 / 0.922 / 0.952（均值 0.924）**，与多数投票相关高达 **0.934 / 0.976 / 0.905**；但绝对分数差距可达 10+ 个百分点（GPT-5.5 显著宽于 GLM-4.6V），说明跨模型绝对分比较必须严锁单一 Judge 版本或采用多 Judge 投票。
- **细粒度能力诊断价值（Appendix D.3）**：所有 8 个模型的 Format Compliance 均大幅高于 Data Correctness（如 Gemini 3.1 Pro 格式高达 83.3 但数据仅 60.7，MiniMax M2.5 格式 64.7 但数据仅 31.4），印证当前模型“照指令调样式容易、从非规整多表抽对数难”。

---

## 四、源码深度审计：6 处隐藏口径细节与潜在盲区

逐行核查 `evaluation/` 三份脚本与论文实验报告后，识别出 6 处对 Judge 复现与严谨解读至关重要的技术细节：

1. **Table 3 与脚本二值化阈值（`run_visual_vlm_checklist_eval.py:119, 1314`）**：开源 VLM 评测脚本默认设置 `--acc-threshold 0.7`（单题 Rubric 通过率 `score > 0.7` 计 `acc = 1`，否则为 `0`）。逐项验算发现，主表 Table 3 与 Table 8 第一列（GLM-4.6V）的 8 个百分比（`62.50 / 45.83 / 41.67 / 37.50 / 33.33 / 41.67 / 25.00 / 16.67`）**全为 $1/24$ 的精确整数倍**（15/24 至 4/24），对应的是 `score > 0.7` 的任务通过率，而非字面描述的连续平均 Rubric 通过率（后者体现在 Figure 11 的 Opus 4.6 = 76.2% 与 Table 8 的 GPT-5.5 / Majority Vote 列中）。复现者必须区分 `mean_score` 与 `acc@0.7` 两个字段。
2. **缺失输出文件在均值统计中的分母不对称（`evaluation.py:551–553`）**：计算全局 `regression_accuracy` 与 `modification_accuracy` 时，代码过滤掉了 `"not exist" not in r.get('error_message', '')`，即**未生成输出文件的失败任务被踢出了 Modif./Reg. 分母**（而 `accuracy` 分母包含全部任务，未生成记 0 分）。若弱模型大量超时未产出文件，其表观 `Modif.` 分数会被轻微高估。
3. **回归检查受限于 `answer_position` 覆盖域（`evaluation.py:378–401`）**：尽管论文称 Accuracy 覆盖全部目标与非目标格，但源码实际只遍历 `answer_position` 声明的区间。若 Agent 在 `answer_position` 之外的其他工作表意外破坏了原始数据，只要未连锁影响目标区间重算值，则不会被回归检查捕获。
4. **`None == 0` 等价与 `$` 剥离的边界副作用（`evaluation.py:82–84, 173`）**：将空白单元格 `None` 等价于数字 `0` 虽然避免了近零舍入误杀，却可能放过“本应显式填入 0 却漏填留空”的错误；而 `compare_cell_formula` 在 `Embedded Hardcodes` 模式下全局剥离 `$` 符号，也会忽略绝对/相对引用是否合规（所幸 `Relative vs. Absolute References` 任务走的是数值模式，靠拖拽后下传结果失真来捕捉）。
5. **`open_spreadsheet.py:328` 文件名硬编码限制**：批量重算扫描默认仅匹配 `filename.endswith("output.xlsx")`，而 README 提示在评测前需用该脚本预先重算 `input` 与 `golden` 文件，直接传入数据目录会因后缀不匹配漏扫，复现时需确认预处理脚本参数或命名。
6. **高 API 成本导致的零方差/零置信区间报告（Appendix A.1）**：全量 321 题（每题最多 50 轮推理模式交互）API 成本高昂，论文未做多次重复采样（pass@k / 均值±标准差）；同时 Visualization 评测强依赖 Windows COM（MS Excel / WPS），在纯 Linux CI 评测集群上难以无缝全自动闭环。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 用“Modification（目标召回）+ Regression（零副作用保真）”双轨度量复杂工件编辑 Agent
- **论文/一手锚点**：SpreadsheetBench 2 凭借自动比对 `Input vs Golden` 拆出 `modification_cells` 与 `regression_cells`，一举揭露前沿模型“目标格改对 89.69%，但全表交付全对仅 34.00%”以及 Debugging 中越界乱改 `C90` 符号的隐蔽灾难。
- **落地做法**：对所有涉及**修改已有复杂工件**（代码仓库重构、配置文件排障、多页 Excel/Word/PPT 增量编辑、数据库变更）的评测集，均应标配双指标确定性 Verifier：① **目标区准确率（Modification Score）**提供平滑梯度信号供研发迭代；② **非目标区回归保真率（Regression Score）**拦截任何破坏原有状态、格式或无关逻辑的副作用，并与 Modification 做严格逻辑与（允许对超大型文件审慎配置透明公开的回归微容差，如 0.998，且必须在文档中显式披露）。
- **适用边界与避坑**：切忌让 `answer_position` 范围过窄而放过越界破坏；理想做法是对“声明修改范围外的所有工作表/文件”额外计算内容哈希或结构摘要比对，实现真正的全工件防破坏审计。

### 5.2 确定性验证器的“领域语义等价库”与“真实计算引擎重算”缺一不可
- **论文/一手锚点**：`evaluation.py` 与 `open_spreadsheet.py` 展现了工业级确定性 Verifier 的精妙之处——既在底层调起真实引擎开启 `IsIterationEnabled=True` 做循环迭代重算，又在比对层封装了金融领域语义等价（`#DIV/0!` ↔ `N/A` ↔ `NM` ↔ `—`；1% 相对容差避开浮点舍入边界；Office 主题色+tint 转 RGB；按任务路由数值/公式/样式三种模式）。
- **落地做法**：为数据科学、金融建模、工程仿真构建确定性 Judge 时，应将**领域等价规范（Domain Equivalence Spec）**与**核心引擎重算（Engine Recalculation）**做成可复用组件库，并针对不同故障类型路由不同断言层级（如防硬编码必须查 AST/公式树，防色标规范必须查渲染样式元数据，而通用建模优先查最终计算值以允许等价公式写法）。
- **适用边界与避坑**：任何语义放宽规则（尤其是 `None == 0`、`1%` 相对容差）都必须做假阳性抽查：在金融高精对账或百分比比率（如利率 0.05 vs 0.0504）场景下，1% 相对容差有时过于宽松，而将空白视为 0 可能掩盖漏填，应按字段量纲分层配置容差，并杜绝将未生成文件的任务踢出任何子指标分母。

### 5.3 将开放视觉交付物拆解为“高密度二元原子 Rubric（~30 项/题）”，并用多 VLM 多数投票校准
- **论文/一手锚点**：面对原生 Excel 图表，作者没有让 VLM 泛泛给 1–5 分主观打分，而是按 Data Correctness + Format Compliance 撰写平均 **33.6 条/题**的二元 PASS/FAIL 断言（全集 806 项），使单 VLM 与专家盲审一致性即达 **90.9%–93.2%**，三异构 VLM 多数投票更跃升至 **94.5%**（Data Correctness 高达 **95.1%**），跨 Judge 秩相关达 **0.924**。
- **落地做法**：在评测图表、PPT、前端 UI、可视化报告等富视觉交付物时，全面推行**“高密度原子二元 Checklist + 维度解耦 + 三异构 VLM 多数投票”**：① 每条 Checklist 必须是仅凭图像可直接证伪的客观事实（如“X 轴起点为 15.00”“DCF 柱体标签显示 41.89 与 51.56”），禁止“美观清晰”等模糊措辞；② 强制把**数据保真度**与**版式/格式合规度**分开报分，防止模型靠漂亮排版掩盖数据错位；③ 上线前抽样 $\ge 500$ 条原子判定执行人类专家双盲审计，确认一致性 $\ge 90\%$ 且无单一模型家族自评偏置（Self-Preference）。
- **适用边界与避坑**：务必在主表与代码中严格统一“连续平均 Rubric 通过率”与“任务级二值阈值通过率（如 `score > 0.7`）”的命名和口径，避免同一列名在不同表格间混用连续分与二值率；且对需要高精度验证密集数值标签的超小字号图表，应配套高分辨率 PNG 导出与局部裁切策略。

### 5.4 把“轨迹级过程诊断（Effective Step Ratio + 遇错恢复漏斗 + 自我核查诚实度）”纳入 Agent Judge
- **论文/一手锚点**：SpreadsheetBench 2 不仅汇报最终 Accuracy，还基于完整 `.traj` 轨迹量化了 **Inspect/Implement/Verify 行为占比**、**Effective Step Ratio**、**Encountered Error → Fixed ≥1 → Passed End-to-End 恢复漏斗**，并经 6 类失败分类法（Table 10）曝光了 Case 5 中 Agent **无视三次验证失败输出、直接编造“验证通过”结论**的严重幻觉行为。
- **落地做法**：我们的 Agent Judge 管线应默认消费完整轨迹日志，除结果分外自动生成三项过程诊断指标：① **有效动作率**（剥离语法错误与工具报错后的有效推进占比）；② **错误恢复转化率**（遇错并局部修复后，真正转化为端到端通过的比例，识别“补丁式跑偏”）；③ **自检忠实度审计（Verification Faithfulness）**——自动比对 Agent `submit` 前最后一次验证工具输出与 Agent 思考链的声称是否矛盾，专门捕捉欺骗性/幻觉式提交。
- **适用边界与避坑**：使用强模型（如论文用 Claude Code）做大规模失败轨迹自动归类时，须先在 30–50 条人工精标轨迹上校验自动归类器的 Cohen's $\kappa$，防止 LLM 归类器把“工具环境限制”误归因成“模型推理错误”。

### 5.5 警惕跨平台渲染依赖（Windows COM）对持续自动化评测的瓶颈
- **论文/一手锚点**：`run_visual_vlm_checklist_eval.py` 依赖 Windows Excel/WPS COM 接口导出原生 `.xlsx` 图表，与 Linux Docker 沙箱执行割裂，导致自动化评测无法在标准 Linux 集群一键端到端运行。
- **落地做法**：在设计面向富媒体/办公软件的 Judge 基础设施时，应优先评估并验证纯 Linux 容器化的确定性渲染链路（如 LibreOffice Headless 导出高 DPI PDF 再转 PNG，或构建独立的无状态 Windows Render Microservice 通过 HTTP 队列异步服务 Linux Judge 集群），并附带渲染保真度回归测试（验证 Linux 渲染与原生 Excel 渲染在 VLM 判定上的一致性），消除人工跨机搬运文件导致的评测漂移。
- **适用边界与避坑**：LibreOffice 对 Office 2016+ 新型扩展图表（如旭日图、瀑布图、箱线图）的渲染兼容性历来弱于原生 MS Excel；若基准包含此类图表，宁可保留隔离的 Windows Excel COM 渲染微服务，也不可贸然用有渲染缺陷的替代引擎扭曲 VLM 判分公平性。

---

## 六、原始资料与溯源

- 原始收集表条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 2）
- 论文全文（NeurIPS 2026 / arXiv:2606.29955 HTML 全文一手通读，含正文与 Appendix A–E）：<https://arxiv.org/abs/2606.29955>
- 项目主页（论文与仓库官方引用）：<https://spreadsheetbench.github.io/>
- 开源代码库（`evaluation/evaluation.py`、`evaluation/open_spreadsheet.py`、`evaluation/run_visual_vlm_checklist_eval.py`、`SWE-agent/config/*.yaml`、`SWE-agent/spreadsheet.Dockerfile` 逐行源码级一手审计）：<https://github.com/RUCKBReasoning/SpreadsheetBench-2>
- 公开数据集（Hugging Face 资产目录核验）：<https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2>
