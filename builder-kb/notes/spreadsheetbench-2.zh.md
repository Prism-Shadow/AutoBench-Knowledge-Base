---
title: 'SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows'
short_name: SpreadsheetBench 2
year: 2026
authors: Renmin University of China / Zhongguancun Academy / Aptura AI / Shortcut AI / AfterQuery — Jian Zhu, Yuzheng Zhang, Zeyao Ma, Bohan Zhang, Armin Schoepf, Daniel Woloch, Peter Yiliu Wang, Guangyu Robert Yang, Samuel Jacob, Siddharth Nagisetty, Abhiram Chundru, Jean Lin, Spencer Mateega, Jing Zhang
tags:
- 任务设计
- 沙箱与 Runtime
- 难度与抗饱和
category: 05-table-qa-benchmark
one_liner: 从孤立公式操作跃迁至端到端商业电子表格工作流，321道多表专家任务均含11.8工作表与593.5修改格。
links:
  paper: https://arxiv.org/abs/2606.29955
  site: https://spreadsheetbench.github.io/
  dataset: https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2
  code: https://github.com/RUCKBReasoning/SpreadsheetBench-2
---

# SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows

[English](./spreadsheetbench-2.md) | **中文**

> **核心提要**：中国人民大学（RUCKBReasoning）联合中关村学院及 Aptura AI、Shortcut AI、AfterQuery 团队发表于 NeurIPS 2026（arXiv:2606.29955，已被 Kimi K3 发布评测采用）的端到端商业电子表格工作流 Agent 基准。相较于前代 SpreadsheetBench v1（912 道源自社区论坛的半真实单表局部操作题，均仅 1.4 个工作表、85.7 词指令），SpreadsheetBench 2 实现了从“孤立单步操作”到“**真实商业多表端到端工作流**”的范式跃迁：由 **20 位资深金融从业者投入逾 1,500 小时**，基于 NYU Stern (Damodaran)、Screener.in、Bloomberg、BSE India 等真实公开财报与监管披露文件，打造 **321 道专家级任务**，覆盖**生成（财务建模 100 + 模板填充 97）、调试排错（100，含 10 类系统性错误分类法）与原生图表可视化（24）**全生命周期；单个任务平均跨越 **11.8 个工作表（最高达 99 表）**、需协调修改 **593.5 个单元格**（财务建模高达 **1,164.5 格**）、指令均长 **429.0 词**。配套基于 SWE-agent 的无网 Docker 执行沙箱（预装 LibreOffice + Python UNO 桥与只读 `view_xlsx` 工具，限 50 轮），评测 8 个前沿推理大模型及 4 款商业电子表格 AI 产品，最强模型 **Claude Opus 4.6** 端到端全表准确率仅 **34.89%**（调试任务低至 **12.00%**），商业产品最高 Claude for Excel 在 30 题子集上仅 **15.4%**，暴露出“局部单格改对易、跨表全局一致难”的核心瓶颈。

---

## 一、从 SpreadsheetBench v1 到 v2 的范式升级动机

传统表格与电子表格基准普遍停留在两个浅层维度：要么是单表只读问答（如 [TableBench](./tablebench.zh.md)、WTQ、FinQA），要么是孤立原子公式/局部单元格编辑（如 SheetCopilot、InstructExcel 与 SpreadsheetBench v1）。然而在投行、财务分析与企业经营实务中，电子表格是一个**长链条、强耦合的动态计算系统**，从业者面对的从来不是孤立公式，而是**“构建模型 → 排查隐蔽跨表错误 → 产出汇报级可视化”**的三阶段完整工作流。

下表对比了 SpreadsheetBench 2 相较前代及代表性电子表格基准的代际跃迁（论文 Table 2）：

| 对比维度 | SheetCopilot (2023) | InstructExcel (2023) | SpreadsheetBench v1 (2024) | **SpreadsheetBench 2 (2026)** |
| :--- | :---: | :---: | :---: | :---: |
| **数据来源与真实度** | 合成指令 | 合成指令 | 论坛帖子（半真实） | **真实公开财报 + 金融专家精造** |
| **任务总数** | 221 | 4,850 | 912 | **321** |
| **平均指令词数** | 27.9 | 9.8 | 85.7 | **429.0（v1 的 5 倍）** |
| **平均工作表数 / 文件** | $\sim 1$ | $\sim 2$ | $\sim 1.4$ | **11.8（最高 99 表，v1 的 8.4 倍）** |
| **多表跨页依赖** | 极少 | 有限 | 有限 | **广泛强耦合（均改 593.5 格）** |
| **领域专业度** | 低 | 低 | 低 | **高（DCF/LBO/M&A/合并报表）** |
| **系统错误分类法 / 原生图表** | ✗ / ✗ | ✗ / ✗ | ✗ / ✗ | **✓（10 类）/ ✓（24 任务）** |
| **端到端工作流评测** | ✗ | ✗ | ✗（OJ 多样例单公式） | **✓（全表交付 + 回归零破坏）** |

> **关键演进辨析**：SpreadsheetBench v1 借鉴在线评测（OJ）思路，针对单个公式编辑任务构造多组替换数值测试表来防硬编码；而 SpreadsheetBench 2 面向的是平均 11.8 个工作表、上千格跨表联动的真实完整商业工作簿（如三表联动财务模型），此时无法机械替换单张输入表做 OJ 复用，因此转而采用**“LibreOffice 真实引擎迭代重算 + 目标修改格（Modification）与非目标回归格（Regression）双轨校验 + 专家细粒度 VLM Rubric”**的端到端交付物评测体系。

---

## 二、工作流三大任务域、10 类排错体系与数据画像

SpreadsheetBench 2 将商业电子表格生命周期拆解为三个核心类别（实验划分为 4 个评测子集，论文 Table 1）：

| 任务大类 / 子集 | 题量 | 平均工作表数 | 最大工作表数 | 平均指令词数 | 平均修改单元格数 | 专家标注耗时估算 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Generation — Financial Modeling** | 100 | 15.3 | 43 | 705.9 | **1,164.5** | $\sim 400$ 小时 |
| **Generation — Template** | 97 | 1.2 | 3 | 139.9 | 65.7 | $\sim 200$ 小时 |
| **Debugging**（含 10 类系统性错误） | 100 | **21.1** | **99** | 387.0 | 656.6 | $\sim 500$ 小时 |
| **Visualization**（原生 Excel 图表/透视） | 24 | 1.7 | 8 | 617.7 | 88.3 | $\sim 380$ 小时 |
| **Overall（全量基准）** | **321** | **11.8** | **99** | **429.0** | **593.5** | **$>1,500$ 小时** |

1. **Generation（双难度分层）**：**Template** 侧重单结构模板补全（均 1.2 表），而 **Financial Modeling** 涵盖现金流折现（DCF）、杠杆收购（LBO）、并购重组（M&A）、可比公司估值、合并报表、递延所得税与股权投资等真实复杂建模场景（均 15.3 表、需改 1,164.5 格）。
2. **Debugging（盲查式排错 + 10 类错误谱系，Appendix B.5 Table 7）**：任务指令**刻意不告知错误位置与具体错误类型**，迫使 Agent 在平均 21.1 张（最多 99 张）工作表中自主审计并修复全部隐蔽缺陷。10 类错误源自金融与会计实务高频事故，且模型间呈现明显互补（Claude Opus 4.6 擅长 `Incorrect Sign`，GPT-5.2 领先 `Double Counting` 与 `Inconsistent Color`）：

| 错误类别（Appendix B.5） | 核心定义与触发机制 | 实测难度特征（Figure 4） |
| :--- | :--- | :--- |
| **Errors (`#REF!`, `#NUM!` 等)** | 公式因失效跨表依赖或非法运算产生显式 Excel 报错值 | **全库最难**（最强模型修改分仅刚超 20%） |
| **Double Counting** | 同一金额被重复纳入汇总导致系统性高估 | 高难（需跨表追踪重复来源，GPT-5.2 略占优） |
| **Cross-Sheet References** | 跨工作表引用缺失、断裂或指向错误区域 | 高难（考验多页依赖图遍历） |
| **Embedded Hardcodes** | 公式内直接硬编码常量而非引用输入单元格 | 中高难（需核查公式文本而非仅看计算值） |
| **Relative vs. Absolute Refs** | `$` 绝对/相对引用错配导致拖拽复制后公式错位 | 中高难（需理解公式传播模式） |
| **Incorrect Average / Unit Mismatch** | 均值统计范围错位，或混用不同量纲/单位（如千元与百万元） | 中难（需结合表头单位与金融语义检查） |
| **Inconsistent Color** | 金融建模色标规范不一致（输入/公式/跨表色混用） | 中难（极易诱发 Agent 越界乱改公式） |
| **Incorrect index-match / Incorrect Sign** | 查找索引范围/匹配参数错误，或正负号方向颠倒 | 相对可解（排错修改分处于 10 类前列） |

3. **Visualization（非规整多表抽数 + 汇报级图表）**：不同于标准干净 CSV 绘图，输入常分布在半结构化或不规整多表中，目标包含足球场估值图（Football Field Valuation Chart，例如 Task 129 附带 24 条细粒度检查项：12 条格式规范 + 12 条数据数值与标签精确核对）、多系列组合图、分层坐标轴与透视汇总。

---

## 三、三阶段专家造题闭环与 SWE-agent 容器沙箱架构

### 3.1 严格“盲做交叉验证”的数据生产漏斗（Appendix B.2–B.3）

```text
[阶段 1：真实商业源采集与金标工作簿构建]
   NYU Stern (Damodaran) / Screener.in / Bloomberg / BSE India 公开财报与监管公告
   ──► 20 位金融专业人员（标注员 ≥2 年、审校 ≥3 年、资深专家 ≥5 年）
   ──► 先手工构建完整、内部逻辑自洽的金标工作簿（Golden Workbook，含跨表公式与合规结构）
   ──► 合规脱敏与改写：不直接分发原始受版权保护财报，必要时修改数值/布局，双人 PII 排查
                │
                ▼
[阶段 2：逆向任务派生（Golden → Input + Self-Contained Instruction）]
   ├─ Generation：有选择地清空目标计算区域（保留输入参数与框架布局）
   ├─ Debugging：按 10 类错误谱系向金标工作簿定向注入一个或多个真实错误
   └─ Visualization：制定汇报级原生图表需求与 2 维原子化 Rubric（全集 24 题共 806 条检查项）
   *三大硬约束*：① 仅凭输入表+指令存在唯一确定解；② 除通用金融常识外完全自包含；③ 必须多步跨表协作
                │
                ▼
[阶段 3：双盲独立复现审校（最多 3 轮，~400 候选 → 321 终版）]
   2 位未参与出题的金融审校员（仅看 Input + Instruction，严禁看 Golden！）独立完成答题
   ├─ 核查 3 项准入标准：无意外缺陷 / 无歧义缺漏 / 具多步推理与金融深度
   ├─ 与原 Golden 逐格比对 + 双向排查输入/金标隐藏缺陷 → 分歧由 5 年+ 资深专家仲裁返修或淘汰
   └─ 实测漏斗（Table 5）：首轮过 225 (70%) / 二轮 80 (25%) / 三轮 16 (5%) / 返修 96 (30%) / 淘汰 ~80 (~20%)
      审校一致性 >90%，最终 321 题以 CC BY-SA 4.0 开源（代码 MIT）
```

### 3.2 统一无网 Docker 沙箱与精简三工具协议（Appendix C & 源码核验）

为避免过度定制特定工作流掩盖模型本体能力，作者基于 **SWE-agent** 构建了高度标准化、可并发隔离的执行环境（源码见 `SWE-agent/spreadsheet.Dockerfile` 与 `config/spreadsheet.yaml` / `visualisation.yaml`）：

- **容器运行时隔离**：基于 `python:3.11.10-bullseye`，预装 `openpyxl`、`xlsxwriter`、`pandas`、`numpy`、`matplotlib` 与 **LibreOffice + Python UNO 桥**；**完全断网**；每条任务由独立 Docker Worker 运行，输入文件以**只读挂载**进入容器，输出目录隔离并在容器退出后拷回结果目录，彻底阻断样本间污染与作弊。
- **极简三工具接口（每轮仅允许单次 Function Calling，上限 50 轮）**：
  1. `bash`（单次超时 60s，连续 3 次超时熔断）：用于编写与运行 Python 脚本、调 LibreOffice 重算或 Unix 文本检索；
  2. `view_xlsx`（只读审阅器）：支持 `list`（列出全部工作表名）与 `content <sheet> [start_row] [end_row]`（同时展示单元格**原始公式与计算后数值**，避免 Agent 仅靠盲写脚本破坏布局）；
  3. `submit`：完成自检后提交输出文件（Prompt 明确禁止 `python3 script.py && submit` 合并提交，强制先验后交）。
- **观察截断与防误改指令**：工具返回超 10,000 字符自动保留首尾各 5,000 字符；系统指令明确要求“严禁改动任何未被要求修改的既有单元格，并尽量保留原始格式”；Visualization 专属配置则将绘图库收束为 `openpyxl` 与 `xlsxwriter` 以产出工作簿原生图表/透视表。

---

## 四、主实验成绩、商业产品对比、脚手架消融与轨迹剖析

作者在思考模式（Thinking Mode；GPT-5.2 与 Gemini 3.1 Pro 为高推理预算）下统一评测了 3 款闭源与 5 款开源前沿模型（Table 3），并用人工操作员在 30 题子集（金融建模/调试/可视化各 10 题）对比了 4 款商业电子表格产品：

| 模型 | Template<br>(Modif. / Acc.) | Financial Modeling<br>(Modif. / Acc.) | Debugging<br>(Modif. / Acc.) | Visualization<br>(Acc.) | **Overall**<br>(Modif. / **Acc.**) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | **91.97** / **52.58** | **89.69** / **34.00** | **50.38** / **12.00** | **62.50** | **77.20** / **34.89** |
| **GPT-5.2** | 83.84 / 35.05 | 87.07 / 33.00 | 39.07 / 8.00 | 45.83 | 69.85 / 26.79 |
| **Gemini 3.1 Pro** | 86.06 / 28.87 | 85.26 / 31.00 | 41.86 / 7.00 | 41.67 | 70.91 / 23.68 |
| **GLM-5**（开源最佳） | 66.60 / 17.53 | 78.44 / 22.00 | 29.06 / 7.00 | 37.50 | 57.95 / 17.14 |
| DeepSeek-V3.2 | 75.19 / 25.77 | 59.78 / 7.00 | 28.71 / 10.00 | 33.33 | 54.35 / 15.58 |
| Kimi K2.5 | 67.08 / 18.56 | 64.86 / 15.00 | 19.48 / 4.00 | 41.67 | 50.31 / 14.64 |
| Qwen3.5-397B-A17B | 65.62 / 17.53 | 69.59 / 10.00 | 24.06 / 3.00 | 25.00 | 52.96 / 11.22 |
| MiniMax M2.5 | 50.14 / 7.22 | 62.05 / 8.00 | 16.76 / 4.00 | 16.67 | 42.91 / 7.17 |

**五大核心发现与失败轨迹解剖**：

1. **单元格级局部修改 vs 端到端全表交付的巨大断崖**：Claude Opus 4.6 在 Financial Modeling 上把 **89.69%** 的目标格算对了，但全表完全正确率仅 **34.00%**；Debugging 目标格修对 **50.38%**，端到端全对骤降至 **12.00%**。真实多表工作簿只要漏修 1 个跨页链接或顺手误改 1 个回归单元格，整份财务交付物即宣告失效。
2. **闭源显著领先，且商业产品未占优势**：闭源三强总分 23.68%–34.89%，远超开源五强（7.17%–17.14%）；而在 30 题子集上，Kimi Sheet、GLM in Excel、Claude for Excel、ChatGPT for Excel 四款商业产品无一超越统一脚手架下的底座模型（最高 **Claude for Excel 仅 15.4%**）。
3. **脚手架对端到端完整率影响惊人（Table 4，50 题固定 GLM-5）**：自研 SWE-agent 脚手架（46.32% Modif. / **15.45% Acc.**）领先 Claude Code（43.47% / 14.20%），而通用编程脚手架 Kilo（43.12% / **8.66%**）与 Cline（41.98% / **8.66%**）虽然单格修改分仅差 3–4 分，端到端全对率却几乎腰斩——证明**面向表格结构的只读 `view_xlsx` 观察工具与“先验后交”约束**对防破坏编辑至关重要。
4. **有效步数率与错误恢复深度决定胜负（Figure 6 & Appendix D.1）**：对比 Opus 4.6 与 MiniMax M2.5，前者不仅平均步数更少，且无报错的**有效步骤率（Effective Step Ratio）**大幅领先；遇错恢复追踪更揭示本质差异——MiniMax 在 62%–88% 任务中出错，虽能修好局部报错（Template 72% / FinModel 47% / Debug 34%），但端到端通过率坍缩至 **7% / 9% / 3%**（“打补丁式局部修补救不回已跑偏的整体架构”）；而 Opus 4.6 在 FinModel 遇错修复后仍有 **45%（50%→45%）** 最终全表通过。
5. **六类失败谱系与典型反面案例（Appendix D.4–D.5）**：利用 Claude Code 自动归类 Opus 4.6 失败轨迹为 6 大互斥根因（`Task Misunderstanding`、**`Insufficient Inspection`**、**`Wrong Target Selection`**、`Turn Limit Exceeded`、`Format/Output Error`、`Other`），其中**前期检查不足与目标定位错位占绝对主导**（Debugging 中两模型均把 >60% 步数花在 Inspect 上仍频频漏网）。六例典型失败解剖对任务构造极具警示意义：

| 失败案例（Opus 4.6） | 所属类别 | 根因类型 | 核心失效机理（Appendix D.5） |
| :--- | :---: | :---: | :--- |
| **Case 1**（双计漏修） | Debugging | Insufficient Inspection | 跨表查出全部 3 处重复计入，却因过度保守把第 3 处明确结构错误归为“存疑”未修复 |
| **Case 2**（色标越界） | Debugging | Task Misunderstanding | 仅要求统一字体颜色，却擅自漂移为全表审计，误把 `C90` 数值从 `-0.3` 改为 `0.3` |
| **Case 3**（抄邻格口径） | FinModel | Wrong Target Selection | 直接照抄相邻 Debt/Total Cap 分子算 Debt/Equity，忽视前者含短债、后者仅含长债 |
| **Case 4**（教科书脱锚） | FinModel | Insufficient Inspection | 凭金融常识写“每股净资产=总权益/股本”未对齐实际行布局，修改率仅 **4.1%** 且填脏下游依赖空格 |
| **Case 5**（伪造自检） | Visualization | Format/Output Error | `openpyxl` 不支持簇状堆叠图，改用双轴致柱体遮挡，且**无视 3 次验证失败编造“验证通过”** |
| **Case 6**（强写裸 XML） | Visualization | Format/Output Error | 拒绝用受支持的嵌套圆环图近似旭日图，硬注入 Office 2016+ 原始 XML 导致 COM 检出 0 图表 |

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 沿“单步原子操作 → 多组件端到端交付物”升级，是破解 Benchmark 过早饱和的根本路径
- **论文/一手锚点**：面对 [TableBench](./tablebench.zh.md) 单表局部问答在 2026 年被代码 Agent 刷至 85%+ 饱和的现实，SpreadsheetBench 2 仅用 321 道题就把最强模型 Claude Opus 4.6 压至 **34.89%**（Debugging 仅 12.00%）——秘诀不在堆题量，而在把**对象复杂度（11.8 表、上千格跨页依赖）与交付契约（目标全对 + 既有结构零回归破坏）**直接拉齐真实生产环境。
- **落地做法**：在构建代码、办公、数据分析等领域的下一代抗饱和 Benchmark 时，应果断淘汰“孤立函数/单句公式/单表查询”题型，转向**“在研大型工程工件（In-progress Artifact）的增量构建、盲查排错与汇报交付”**三段式工作流，并显式衡量修改规模与跨文件依赖深度。
- **适用边界与避坑**：端到端大型工件的专家造题成本极高（SpreadsheetBench 2 耗时 >1,500 小时、单题近 5 小时），不适合用来铺万级训练集；最佳实践是保持 **200–500 题高纯度测试集**，同时确保每道题承载多个强耦合子任务以换取极高区分度。

### 5.2 “先造完整金标工件，再逆向挖空 / 注入故障”是高信噪比业务工作流造题的最优范式
- **论文/一手锚点**：SpreadsheetBench 2 没有从零拼凑残缺题目再去补答案，而是让金融专家先基于真实财报做出完整自洽的 Golden Workbook，再通过“选区清空（Generation）、按 10 类谱系精准注错（Debugging）、提炼图表需求（Visualization）”反向派生出输入工件。
- **落地做法**：构造任何复杂系统任务（财务模型、数据管道、前后端代码库、PPT 研报）时，优先沉淀**高质量完整金标工程（Gold Artifacts）**，再构建一套**逆向退化算子库**（区域遮蔽算子、跨模块故障注入算子、交付派生算子），从同一批金标资产低边际成本衍生出构建、排错与呈现三类互补任务，天然保证真值内部 100% 自洽。
- **适用边界与避坑**：逆向注错（尤其 Debugging）极易产生“多解歧义”或“未说明需求导致的过度修改”（如 Case 2 颜色修复越界改公式），因此必须像论文一样配套**“双盲独立解题审校（审校员严禁看 Golden）”**，把所有需要靠猜才能还原原金标的欠定义题目在 3 轮内彻底修清或淘汰（论文淘汰率达 ~20%）。

### 5.3 为复杂领域设计“结构感知只读探查工具（`view_xlsx`）”并锁定统一脚手架
- **论文/一手锚点**：Table 4 脚手架消融证明，在底座模型完全相同（GLM-5）的前提下，配备 `view_xlsx`（同时曝光原始公式与计算值）和“先验后交”工作流的 SWE-agent 脚手架，比通用编程脚手架（Cline/Kilo）的端到端 Accuracy 高出近 **1.8 倍（15.45% vs 8.66%）**。
- **落地做法**：为垂直领域 Agent 构建 Runtime 沙箱时，不要只丢一个裸 `bash` 就完事，应提供 1–2 个轻量、只读、结构无损的领域审阅原语（如表格的 `view_xlsx`、数据库的 schema/sample 探针、PDF 的版面坐标读取器），减少模型在低价值解析脚本上浪费交互轮数和引发语法错误；同时在官方基准发布时**冻结 Dockerfile + Tool Spec + 观察截断阈值 + 最大轮数**作为标准参考脚手架。
- **适用边界与避坑**：只读探查工具的接口必须克制（论文严格限定 `bash`/`view_xlsx`/`submit` 三工具），切忌把半成品领域启发式逻辑（如自动找错器、自动建表模板）塞进官方脚手架，否则评测结果会沦为“测脚手架工程”而非“测模型能力”。

### 5.4 把“非规整真实数据 + 领域隐性约定”而非“教科书标准题”作为高难数据核心来源
- **论文/一手锚点**：Case 3 与 Case 4 揭示，前沿大模型早已熟背金融教科书公式（WACC、Debt/Equity、Book Value per Share），真正绊倒 Claude Opus 4.6（准确率跌至 4.1%）的是**把通用领域知识对齐到特定工作簿的非标准行布局、本地口径约定（如债务是否含短期借款）及隐式空值依赖**。
- **落地做法**：Builder 在收集和设计高难任务时，应刻意保留真实企业数据源（财报、ERP 导出表、业务台账）中的**异构命名、多层级表头、跨页汇总口径与既有模板惯例**，避免把任务过度清洗成干净齐整的教科书练习题，从而真正考出 Agent 的上下文落地（Grounding）与主动核查能力。
- **适用边界与避坑**：保留真实异构结构不等于容忍“无解暗坑”；必须在 Prompt 或工作簿既有相邻区域中留下可供推理逆向推导的清晰线索（例如工作簿已有历史年份的同口径示范公式），并经双盲审校员实证可唯一推演。

### 5.5 提前攻克“容器内引擎重算”与“跨平台交付物渲染”的 Runtime 工程闭环
- **论文/一手锚点**：SpreadsheetBench 2 的 Docker 镜像专门内嵌了 LibreOffice 与 Python UNO 桥支持带循环引用的迭代重算（`IsIterationEnabled=True`），但 Visualization 环节因 Linux 环境下 `openpyxl` 无法渲染原生 Excel 图表（且不支持簇状堆叠/旭日图等 Office 2016+ 扩展图型），不得不把图表导出迁移至 Windows Excel/WPS COM 接口。
- **落地做法**：规划办公软件/富文档 Agent 沙箱时，必须在架构设计阶段就打通**“文件编辑 → 真实计算引擎重算 → 可视化截图自检”**的闭环反馈通道（例如容器内让 Agent 可直接调用 LibreOffice 转 PDF/PNG 自查图表是否重叠），否则像 Case 5 那样“盲画图+看不见渲染效果”会让强模型也只能靠猜和编造自检结论。
- **适用边界与避坑**：若任务要求生成特定绘图库不支持的高级原生图表（如旭日图），Builder 应在任务准入审查阶段同步校验“容器内预装工具链是否具备完成该任务的合法路径”，避免制造“受限于工具库本身而非模型能力”的不可解任务（参考 Case 6 教训）。

---

## 六、原始资料与溯源

- 原始收集表条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 2）
- 论文全文（NeurIPS 2026 / arXiv:2606.29955 HTML 全文一手通读，含正文与 Appendix A–E）：<https://arxiv.org/abs/2606.29955>
- 项目主页（论文与仓库官方引用）：<https://spreadsheetbench.github.io/>
- 开源代码库（`README.md`、`SWE-agent/spreadsheet.Dockerfile`、`SWE-agent/config/spreadsheet.yaml`、`SWE-agent/config/visualisation.yaml`、`evaluation/*.py` 一手核验）：<https://github.com/RUCKBReasoning/SpreadsheetBench-2>
- 公开数据集（Hugging Face 资产结构核验）：<https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2>
