---
title: 'DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle'
short_name: DAComp-DA
year: 2025
authors: Fangyu Lei, Jinxiang Meng, Yiming Huang, Junjie Zhao, Yitong Zhang, Jianwen Luo, Xin Zou, Ruiyi Yang, Wenbo Shi, Yan Gao, Shizhu He, Zuo Wang, Qian Liu, Yang Wang, Ke Wang, Jun Zhao, Kang Liu (CASIA, UCAS, ByteDance Seed, TikTok, UC San Diego, NUS)
tags:
- Rubric 设计
- 开放域与交付物评审
- Judge 校准与对齐
category: 04-data-analysis-benchmark
one_liner: 剖析 DAComp 四级多路径 Rubric、文本视觉双通道 GSB、DuckDB 级联判分及四维校准实证。
links:
  paper: https://arxiv.org/abs/2512.04324
  site: https://da-comp.github.io/
  dataset: https://huggingface.co/datasets/DAComp/dacomp-da
  code: https://github.com/ByteDance-Seed/DAComp
---

# DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle

[English](./dacomp-da.md) | **中文**

> **核心提要**：**DAComp**（中科院自动化所、ByteDance Seed、TikTok 等，2025 年 12 月）在评测方法学上为“**确定性仓库级工程 + 开放域商业洞察与可视化**”混合型基准树立了极具工程深度的新标杆。面对全生命周期 **210 题**（DE 110 题 + DA 100 题，中英双语同构），团队构建了两套严密耦合的裁判体系：① 在 **DAComp-DE** 侧，基于 DuckDB 提出由松至严的 **CS（单节点隔离）→ CFS（DAG 级联归零）→ SR（全仓严苛通过）** 三级确定性执行指标，精准剥离“单文件代码准确率”与“跨层依赖编排完整性”；② 在 **DAComp-DA** 侧，提出“**四级多路径层级 Rubric（占 60%，同步审计最终报告与执行轨迹）+ 5 基准报告 Good-Same-Bad 对照（占 40%，拆分为文本通道 20% 与视觉图表通道 20%）**”的六维混合裁判，并通过 **300 份 8 模型回复、超 7,000 条 Rubric 细项、600 组 GSB 对照**的人工黄金标注完成四维校准（人机一致率、跨裁判家族一致性、超参稳健性与 8 轮随机方差 `<0.35`）。结合对 `ByteDance-Seed/DAComp` 开源评判源码（`rubric_scoring.py`、`pipeline.py`、`tasks.py`）的一手核验，本笔记完整拆解其裁判设计、指标权重细节与潜在盲区。

## 一、双模态混合裁判总架构（结合论文与开源源码核验）

DAComp 针对不同任务形态的确定性程度，精准匹配了两类差异化裁判机制，并通过代码层面细化出四条独立执行管线：

```text
+-----------------------------------------------------------------------------------------+
|                      DAComp 评测裁判与指标聚合总架构（源码一手核验版）                      |
+-----------------------------------------------------------------------------------------+
| [赛道 A: DE-Impl (30) & DE-Evol (50) — DuckDB 确定性执行裁判 (dacomp-de/evaluation_suite)] |
|   输入: 候选仓 run.py -> 产出 DuckDB 库  vs  Gold DuckDB 库 + evaluation_config.yaml      |
|   容错策略: 仅核对业务关键列 | 排除时间戳列 | 数值列统一四舍五入保留 2 位小数                |
|   三级递进指标:                                                                          |
|     (1) CS  : 注入 Gold 上游表逐节点独立核验 schema+data，按层加权 (测单点 SQL 生成)        |
|     (2) CFS : 沿预测 DAG 顺序执行，任一祖先失败则下游节点级联归零 (测全链路数据完整性)       |
|     (3) SR  : 全节点通过 (DE-Evol 设实用阈值 CFS_d >= 80)                                 |
+-----------------------------------------------------------------------------------------+
| [赛道 B: DA (100 题 EN/ZH) — 六维混合 LLM/VLM 裁判 (dacomp-da/evaluation_suite)]          |
|   输入交付物: <id>.md (最终报告) + <id>-traj.txt (轨迹) + 报告引用的多张 .png 图表         |
|   |-- 通道 1 (--rubrics-model): 四级多路径层级 Rubric (权重 0.60，同时读报告 + 轨迹)       |
|   |     子维度: Completeness (14%) + Accuracy (66%) + Insightfulness/Conclusiveness (20%)|
|   |     计分法: 每个 Standard 自动择优匹配唯一最佳 Path，按该 Path 叶子项自底向上汇总       |
|   |-- 通道 2 (--gsb-model-text): 文本 GSB 对照 5 份基线报告 (Readability 0.10 + Depth 0.10)|
|   |-- 通道 3 (--gsb-model-vis):  多模态视觉 GSB 对照 5 份基线图表 (Visualization 0.20)     |
|   |     阈值映射: raw > +3.0 -> G(+1), [-3, +3] -> S(0), < -3.0 -> B(-1); 无图默认 0 分   |
|   `-- 汇总: Score_DA = 0.60*Rubric + 0.10*GSB_Read + 0.10*GSB_Depth + 0.20*GSB_Vis       |
+-----------------------------------------------------------------------------------------+
| [赛道 C: DE-Arch (30 题) — 扁平证据优先 Rubric 裁判 (evaluation_suite_arch)]              |
|   三维度: 业务对齐与语义精度 / 技术可行性与结构完备性 / 设计质量 (无 GSB，坚持“无证据不得分”) |
+-----------------------------------------------------------------------------------------+
```

## 二、核心判分机制深度拆解

### 2.1 DAComp-DA 四级多路径层级 Rubric 与三级递进 Accuracy 验真

传统扁平 Checklist 裁判评测开放分析报告时常陷入两难：写太死会误杀合法替代方法（假阴性），写太宽又会放水算错数但行文漂亮的空洞报告（假阳性）。DAComp-DA 的解法由四层架构与三层 Accuracy 锚定组成：

1. **四级树状结构与择优路径路由（Max-Path Selection）**：
   - 将复杂业务题拆解为 **`Requirement → Standard（子需求） → Path（互斥方法论路径） → Sub-standard（叶子评分项）`**（全库均值 3.1 / 5.7 / 12.7 / 22.4，详见 Table 11 区域渗透率与盈利能力分析样例）。
   - 每个叶子项严格执行**能力维解耦（Dimensional Separation）**：将“做了哪些步骤（Completeness，占 14%）”、“算对没有（Accuracy，占 66%）”与“洞察是否深刻（Insightfulness，占 20%）”拆为独立扣分项，避免因为算错一个数就把步骤完整性与洞见全部一刀切归零，或反之放任“过程完整但算错数”拿高分。
   - 判分时，LLM 裁判为每个 Standard **识别并择优绑定最匹配的一条 Path**，仅激活该 Path 下的叶子项计分，随后自底向上归一化加权汇总：

   $$\mathrm{Score}_{\text{rubric}}(\mathcal{O}, \mathcal{R}) = \frac{\sum_{k=1}^{N} s_k}{\sum_{k=1}^{N} w_k}, \qquad s_k = \Lambda(c_k, \mathcal{O}) \in [0, w_k]$$

2. **同时审阅报告与轨迹（Trajectory-Aware Rubric Judging）**：核验 `dacomp-da/evaluation_suite/core/pipeline.py` 可知，Rubric 裁判不仅读取最终 Markdown 报告，还显式注入 `<instance_id>-traj.txt` 完整代码执行轨迹——这使裁判能够核查最终报告中引用的统计数字是否真由沙箱代码计算得出、计算公式是否正确（例如 Table 21 识别出模型把加权单价误写为简单均值），有效遏制“无依据编造数字”的幻觉。
3. **三级递进放松的 Accuracy 验证机制（Appendix 11.1）**：
   - **Tier-1 数值锚点（Numeric Anchors）**：可穷举确定结论直接内嵌预计算精确真值（如 `West-Consumer avg ≈ 29.72%`、`Central-Corporate ≈ 20.22%`）；
   - **Tier-2 伪代码锚点（Pseudo-code Anchors）**：计算规范明确但衍生加权方式多样时，用规范伪代码约束输入、排序、聚合与空值边界，实现过程级确定核验；
   - **Tier-3 方法论原则（Principle-based Soft Layer）**：对真正不可穷举的新颖分析策略（如未预先枚举的“梯度提升 + SHAP 归因”替代“线性回归系数解释”），按**方法适配度、实现严谨性、推论边界合理性**三条原则给予公平赋分，防止系统性假阴性。

### 2.2 文本/视觉双通道 GSB 对照判分（源码细节还原）

为了弥补绝对 Rubric 对“排版可读性、专业分析深度、可视化图表美感与信息传达力”难以定标打分的短板，DAComp 引入源自工业搜索评测的 **Good–Same–Bad（GSB）成对相对裁判**，仅比较最终分析交付物（不看轨迹）与 **5 份预置跨模型基线报告（`gsb_ref_0`–`gsb_ref_4`）**：

$$\mathrm{Score}_{\text{gsb}}(\mathcal{O}, \mathcal{O}_{\text{base}}) = \frac{\max(0,\, |G| - |B|)}{|G| + |S| + |B|}$$

审读 `core/rubric_scoring.py`、`core/pipeline.py` 与 `core/tasks.py` 源码揭示出论文正文未展开的 **4 项关键工程实现**：
- **显式细分权重（`WEIGHTED_COMPONENTS`）**：论文写 $\mathrm{Score}_{\text{da}} = \alpha \cdot \mathrm{Score}_{\text{rubric}} + (1 - \alpha) \cdot \mathrm{Score}_{\text{gsb}}$（$\alpha = 0.6$）；源码揭示 $0.4$ 的 GSB 权重进一步拆分为 **Readability `0.10` + Analytical Depth/Professionalism `0.10` + Visualization `0.20`**——即**可视化独立占据总分 20%**，成为拉开头部 Agent 与代码专精模型分差的关键杠杆！
- **对称死区阈值（`POS_THRESHOLD = 3.0`）**：每次成对比较裁判先输出连续偏序分 `raw`，在 `trans_gsb_score` 中经 `raw > 3.0 → +1 (Good)`、`[-3.0, 3.0] → 0 (Same)`、`raw < -3.0 → -1 (Bad)` 映射后取 5 份基线均值并截断下界 `max(0, avg)`，用 `[-3, +3]` 死区过滤微小随机抖动。
- **无图快速短路与多模态分离**：`pipeline.py` 对未检测到任何输出图表的候选答案直接短路返回 `_NO_IMAGE_VIS_RESPONSE`（可视化得 0 分），省去无效 VLM 调用；且 GSB 明确拆为 `--gsb-model-text` 与 `--gsb-model-vis` 两个通道（只有具备视觉能力的配置 `VISION_CAPABLE_MODEL_CONFIGS` 可评测图表）。
- **单序成对比较的潜在改进空间**：审计 `tasks.py` 中 `eval_gsb` 循环可见，每个基线参考报告执行单向提示比较（带 JSON 格式合法性校验与失败自动重试），尚未内置 A/B 位置互换双评；虽然 5 基线平均与 `[-3, +3]` 死区显著稀释了位置噪声，但在高敏感度榜单升级时仍值得补齐双序互换。

### 2.3 DAComp-DE 确定性执行三级指标：为什么需要 CS / CFS / SR 分层？

针对仓库级多阶段 SQL 管线（Staging / Intermediate / Marts），DAComp-DE 的执行脚本（DuckDB）精准定义了三条递增严格度的指标公式（Appendix 6.1）：

$$\mathrm{CS}_d = 100 \cdot \sum_{\ell \in \mathcal{L}} \alpha_\ell \frac{\sum_{t \in \mathcal{T}_{d,\ell}} w_{d,t} m_{d,t}^{\text{gold-up}}}{\sum_{t \in \mathcal{T}_{d,\ell}} w_{d,t}}, \quad s_{d,j}^{\mathrm{CFS}} = m_{d,j} \prod_{k \in \mathrm{Anc}_d(j)} s_{d,k}^{\mathrm{CFS}}, \quad \mathrm{SR}_d = \prod_{j \in V_d} m_{d,j}$$

其中 `CS` 在执行每个节点时强制喂入 **Gold 上游表**（隔离上游污染，测量“局部代码编写能力”，代价是内存消耗大、官方 README 建议至少 16 GB RAM）；`CFS` 按预测 DAG 端到端顺序运行，一旦任意祖先节点失败则所有后代节点得分递归清零；`SR` 要求全仓完美一致（在 DE-Evol 中放宽为实用阈值 $\mathrm{CFS}_d \ge 80$）。配套三项防假阴性容错规则：**仅验业务关键列、剔除时间戳列、数值统一四舍五入至 2 位小数**。这一组合将“局部代码会写但全仓编排崩溃”精确量化出来（Appendix 9.2 Table 16–19 核验）：

| 模型（DE-Impl 诊断切片） | CS ↑ | CFS ↑ | 数据类型错 (%) | 缺列错 (%) | SQL 遗漏 (%) | 依赖错误 (%) | 上游传播 / 自身逻辑错 (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-5** | **61.98** | **30.79** | 2.22 | **0.29** | **5.18** | 66.01 | **30.41 / 10.05**（~3.0×） |
| **Gemini-2.5-Pro** | 55.32 | 27.66 | 4.25 | 5.74 | 15.17 | 67.31 | **26.62 / 10.96**（~2.4×） |
| **Qwen3-Coder** | 54.21 | 23.64 | 5.54 | 1.38 | 22.88 | 66.13 | 26.03 / 10.88 |
| **DeepSeek-V3.1** | 50.04 | 22.33 | 6.88 | 3.00 | 28.58 | 65.68 | 25.77 / 11.68 |
| **Qwen3-235B-A22B** | 20.15 | 2.43 | 5.74 | 34.73 | 89.79 | 73.94 | 10.82 / 31.24 |
| **Qwen3-8B** | 15.33 | 1.31 | 4.57 | 16.82 | 95.74 | 70.55 | 5.77 / 28.85 |

由上表可见：所有模型（哪怕 GPT-5）的依赖错误率均超过 **65%**（DE-Impl 中“漏依赖”与“多依赖”大致均衡，而 DE-Evol 中弱模型明显偏向“漏依赖”）；且强模型下游 Marts 层的计算错误中，**上游传播错误是节点自身逻辑错误的 2.4–3.0 倍**（如 Appendix Fig. 15 中 Staging 层一个重复 `is_most_recent = true` 导致中间层双倍计费、最终高管汇总表全面虚高），这有力证明仅测孤立 SQL 节点根本无法捕捉企业级失败全貌。

## 三、四维 Judge 校准实证与关键实验洞察

DAComp 是数据科学基准中对 LLM-as-a-Judge 进行最系统统计审计的代表工作之一（Section 3.6 & Appendix 7.4），基于 **300 份 8 模型输出、7,000+ Rubric 项、600 组 GSB 配对** 的人类专家双盲标注展开四重验证：

### 3.1 维度一：多粒度人机一致性校准（Table 7）

| 评判主体 / 模型 | Rubric Item ($\kappa_w$/$\alpha$) ↑ | Rubric Case ($\mathrm{ICC}(A,1)$) ↑ | Model Rank ($\tau_b$) ↑ | GSB Read. ($\kappa_w$) ↑ | GSB Prof. ($\kappa_w$) ↑ | GSB Vis. ($\kappa_w$) ↑ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human Inter-rater** | **0.906** | **0.925** | **1.000** | **0.601** | **0.751** | **0.753** |
| **Gemini-2.5-Flash（选定默认）** | **0.834** | **0.890** | **1.000** | 0.604 | 0.759 | 0.735 |
| o4-mini | 0.827 | 0.881 | 1.000 | **0.609** | 0.758 | 0.742 |
| Gemini-2.5-Pro | 0.808 | 0.878 | 1.000 | 0.602 | 0.765 | **0.751** |
| GPT-4.1 | 0.797 | 0.848 | 1.000 | 0.596 | **0.786** | 0.748 |
| Kimi-K2-Thinking（纯文本） | 0.808 | 0.872 | 1.000 | 0.575 | 0.732 | — |
| DeepSeek-V3.1（纯文本） | 0.782 | 0.870 | 1.000 | 0.588 | 0.725 | — |
| Qwen3(-VL)-235B | 0.737 | 0.758 | 1.000 | 0.531 | 0.713 | 0.682 |
| Qwen3(-VL)-30B | 0.680 | 0.775 | 1.000 | 0.507 | 0.691 | 0.656 |

> **关键计量解读**：团队刻意选择 **$\mathrm{ICC}(A,1)$（双向单测绝对一致组内相关系数）** 而非 Pearson $r$ 衡量 Case 级一致性——因为 Pearson 只看线性趋势，即便裁判系统性抬高 15 分也能得高分，而 $\mathrm{ICC}(A,1)$ 严苛捕捉人机绝对分值对齐。结果表明 **Gemini-2.5-Flash** 以极低成本拿下全部候选裁判中最高的 Rubric Item（**0.834**）与 Case ICC（**0.890**），在 Readability/Depth/Visualization 三项 GSB 指标上几乎完全追平人类标注员间一致率（`0.604 vs 0.601`、`0.759 vs 0.751`、`0.735 vs 0.753`）。

### 3.2 维度二至四：跨裁判家族偏置、权重灵敏度与随机方差（Table 8–10）

1. **跨裁判绝对分漂移 vs 榜单排位零漂移（Table 8，50 题验证子集）**：用 5 个跨家族裁判对 7 个 Agent 打分，**Gemini-2.5-Flash、Gemini-2.5-Pro、GPT-4.1、Qwen-235B 之间的模型排位 Kendall $\tau_b$ 全部为 `1.00`**（仅小模型 Qwen-30B 为 `0.90`），且用 GPT-4.1 评 Gemini-2.5-Pro 排名丝毫不变，有力证伪了同家族自偏好主导榜单的担忧。但极值得 Judge 警惕的是：**不同裁判的绝对打分严苛度差异高达 15+ 分**（如 GPT-5 在 Flash 下得 **56.14**，在 Pro 下 **59.52**，在 GPT-4.1 下 **63.37**，在 Qwen-235B 下暴涨至 **71.57**！），证明**跨论文比较绝对分数必须锁定同一裁判模型与版本**。
2. **权重超参 $\alpha$ 完美保序（Table 9）**：将 Rubric 权重 $\alpha$ 在 $\{0.5, 0.6, 0.8, 0.9\}$ 大幅摆动，所有模型相对排位保持 **$\tau_b = 1.00$** 严格不变。
3. **极低随机漂移（Table 10）**：在固定模型输出上独立重复判分 **8 次**，所有模型在 DE-Arch 与 DA 上的标准差均 **`< 0.35`**（如 GPT-5 DA `56.1 ± 0.16`、DE-Arch `61.3 ± 0.18`），具备生产级复现稳定性。

### 3.3 六维诊断揭示的深度能力错配（Table 5 & 6、Appendix 9.4）

六维拆解裁判成功揭示出单一总分极易掩盖的模型画像分化：
- **计算器型推理模型（`o3`）**：Accuracy（29.54）与 Completeness（40.73）处于中游，但 Insightfulness（23.95）、Analytical Depth（23.81）与 Visualization（7.32）断崖坍塌——典型体现为 Table 22 “能精准算完高危学生压力指标，却只会复读表格数字、不归纳高危画像且遗漏安全免责声明”；
- **代码专精模型（`Qwen3-Coder`）**：DE 工程表现媲美 Gemini-2.5-Pro，但在 DA 中文版上 Readability（4.07）、Analytical Depth（1.55）与 Visualization（1.75）几乎全线归零；
- **规划—执行—解读三阶诊断**：跨模型统计显示 **Execution 占 59.05%、Planning 占 20.65%、Interpretation 占 20.30%**，证明“算对数字”只占开放分析成功的一半多，认知规划与结论综合同样不可或缺。

## 四、局限性与裁判风险审视

1. **GSB 相对分受限于 5 份静态基线天花板与单序比较**：GSB 以 5 份固定历史 LLM 报告为参照系，当未来新一代前沿模型全面碾压这 5 份参考报告时，GSB 维度将面临较早饱和（全胜逼近 1.0）的风险，需要周期性滚动升级参考基线池；同时开源代码中的 `eval_gsb` 为单序对比，尚未实施 A/B 双序互换审计。
2. **可视化评估的审美主观性与跨语种波动**：尽管 Vis 维度人类一致率达 0.753，但 Readability 人类自身 $\kappa_w$ 仅 **0.601**（天然具备较高主观性）；且中文版上多个模型 GSB 分数骤降，说明双语参考基线的文字/图表质量如果不完全等强，会引入跨语种评分尺度的不对称。
3. **文本摘要口径与正文小幅不一致**：论文 Section 3.2 文字描述 DA 最高分为 `56.14%`（实为 Table 8 的 50 题验证子集均值），而全量 100 题 Table 5/6 上 GPT-5 DA-Agent 分别为 `50.84` / `49.49`，引用榜单数据时需严分全量集与 50 题验证集口径。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 开放分析裁判标配“层级多路径 Rubric（锚定事实与轨迹）+ 多模态 GSB（锚定体验与呈现）”双引擎

- **论文/一手锚点**：DAComp-DA 用 60% 层级多路径 Rubric（读报告 + 轨迹，按 Accuracy 66% / Insightfulness 20% / Completeness 14% 解耦）守住事实精确与方法多样性，用 40% 文本/视觉双通道 GSB（Readability 10% + Depth 10% + Visualization 20%，配 `[-3, +3]` 死区）衡量报告质量与图表表达力，实现 `Case ICC = 0.890` 与 `Model \tau_b = 1.000`。
- **落地做法**：评审任何产出长文档、图表或综合交付物的 Agent 基准时，避免把事实正确性与表达质量揉进一张粗放的 1–10 分量表；应拆分为**两个物理分离的 Judge 引擎**：① **事实与逻辑裁判**（树状多路径 Rubric + 预计算数值/伪代码锚点 + 必须核验执行轨迹以防幻觉数字）；② **交付物呈现裁判**（面向最终成品的多模态成对对比，且将视觉/图表通道独立解耦并设“无图即 0 分”短路规则）。
- **适用边界与避坑**：成对 GSB 的参照基线池必须随模型代际升级定期版本化刷新（如每年滚动替换为当代中上水位参考报告），否则 1–2 代模型之后会迅速饱和失效；同时建议在 GSB 管线中追加 **A/B 位置互换双评**消除位置偏置。

### 5.2 用“三级递进 Accuracy 锚点（数值 → 伪代码 → 方法论原则）”攻克开放题假阴性顽疾

- **论文/一手锚点**：DAComp 在 Appendix 11.1 明确区分可穷举确定结论（Tier-1 数值锚点）、多等价推导流程（Tier-2 伪代码锚点）与不可穷举新方法（Tier-3 方法论三原则），并在定稿前用 5 个异构 LLM 试跑验证枚举路径无重大漏网。
- **落地做法**：编写开放域分析或科研推理 Rubric 时，为每条准确性检查项显式打上 **`tier: numeric | pseudocode | principle`** 标签：凡能跑代码算出确定参考值的绝不降级成模糊文本描述；对存在多种合理建模/检验路线的题目，将“验证流程伪代码 + 统计假设前提检查”写入 Rubric，并留出一个**低摩擦原则兜底层**（要求裁判必须先证明候选方案符合方法论适配性、代码无 bug 且推论不越界方可给分），在杜绝放水的同时不误杀创新解。
- **适用边界与避坑**：Tier-3 原则层占比必须严格封顶（如低于全题权重的 15%–20%），否则弱裁判模型容易被流畅专业术语迷惑而大面积给错误方案放行。

### 5.3 用“隔离分（CS）vs 级联分（CFS）vs 严格通过率（SR）”三层解剖多步系统失败根因

- **论文/一手锚点**：DAComp-DE 通过对照 `CS`（喂 Gold 上游单独测节点）与 `CFS`（沿预测 DAG 级联归零），一针见血地诊断出 GPT-5 在数仓构建上并非不会写单表 SQL（CS `61.98`），而是死于跨表依赖与上游错误传播（CFS 骤降 `30.79`，上游传播错误是自身错误的 3 倍）。
- **落地做法**：凡评测具备 DAG 或多阶段状态依赖的复杂工程/工作流 Benchmark（ETL 管线、多步骤软件重构、多 Agent 协作链），确定性 Verifier 不应只输出冷冰冰的 `Pass/Fail` 0-1 信号，而应内置**双模式评测引擎**：① **端到端级联模式**产出主榜指标（确保无妥协地衡量真实交付可靠性）；② **Gold-Prefix 节点隔离诊断模式**定位误差首次注入层与传播放大系数，并配套“仅核核心业务列、排除易变时间戳、统一小数精度容差”的防误杀规则。
- **适用边界与避坑**：Gold 上游注入隔离模式对运行内存与环境快照切换开销较大（如 DAComp-DE 要求 ≥16 GB RAM），建议作为深度诊断与周度回归分析模式按需开启，主榜日常 CI 默认跑端到端 `CFS/SR` 模式。

### 5.4 把“四维统计审计（绝对一致 ICC + 跨家族 $\tau_b$ + 权重灵敏度 + 8 轮重复方差）”立为 LLM Judge 准入硬门禁

- **论文/一手锚点**：DAComp 不仅用 300 样本 × 7,000+ 项人工标注分别度量了 Item（$\kappa_w$/$\alpha$）、Case（绝对一致 $\mathrm{ICC}(A,1)$）和 Model（$\tau_b$）三层一致性，更通过 Table 8 揭示了一个极端重要的现象：**跨裁判模型排位完全一致（$\tau_b = 1.00$），但同一模型绝对得分可相差 15+ 分（GPT-5 从 56.14 到 71.57）**。
- **落地做法**：我们自研或引入任何 LLM-as-a-Judge 裁判前，强制交付一张**四维 Judge 审计卡**：
  1. **人机三层校准**：Item 级 $\kappa_w$/Krippendorff's $\alpha$、Case 级严格绝对一致 **$\mathrm{ICC}(A,1)$**（禁用仅看线性相关的 Pearson $r$ 蒙混过关）以及榜单级 Kendall $\tau_b$；
  2. **跨家族偏置与尺度标定**：至少用 3 个不同模型家族做交叉评审，验证排位 $\tau_b \ge 0.90$ 且记录绝对分偏移量——**严格禁止跨不同裁判模型或不同版本直接横向拼接绝对分**；
  3. **超参与随机稳健性**：验证综合权重微调保序且固定输出重复评判 $k \ge 5$ 次标准差 `< 0.5`。
- **适用边界与避坑**：当模型间真实差距本身很小时（如前两名仅差 0.5 分），哪怕 Judge 随机标准差仅 0.25，单次跑分仍可能排位翻转；对榜首近身搏杀的模型，必须同时汇报**模型生成多次采样方差**（如 Table 5 GPT-5 `±3.12` 远大于裁判自身方差 `±0.16`！）与**裁判方差**，避免把生成噪声误读为显著领先。

### 5.5 推行“证据优先 JSON 输出 + 规划/执行/解读三阶归因”，让开放域 Judge 具备可审计与可指导性

- **论文/一手锚点**：DAComp 的 DE-Arch 与 DA Rubric 裁判均强制遵循**“无证据不得分（Evidence-First Policy）”**的规范 JSON 输出格式，要求为每个叶子项摘录原文或轨迹依据后再行赋分，且 DA 诊断体系能清晰切分 **Planning（20.65%）/ Execution（59.05%）/ Interpretation（20.30%）** 三阶错误来源（Table 20–22），一眼戳穿 `o3` 的“算对数却不会归纳与写安全免责声明”的计算器盲区。
- **落地做法**：设计我们的开放域交付物 Judge 时，强制每条原子 Rubric 返回结构化证据元组 `{"item_id", "selected_path", "evidence_quote", "stage_tag", "score", "max_score"}`，严禁只输出裸总分；同时将单题总分自动聚合成“**数据圈定与规划、代码与计算精度、洞察综合与合规边界、可视化表达**”四象限雷达诊断卡，既方便人工快速抽检裁判是否幻觉判分，又能直接反哺下游模型后训练与 Agent 提示词优化。
- **适用边界与避坑**：证据摘录与多路径推理会大幅增加裁判输出 Token（注意 DAComp 为 `gemini-2.5-flash` 配置了高达 `max_tokens: 16384`），若 `max_tokens` 设得过小极易在 JSON 尾部截断触发反复重试甚至解析失败；务必为复杂层级 Rubric 预留充裕的输出 Token 预算与自动 JSON 修复/重试队列。

## 六、原始资料与溯源

- **原始收录位置**：[`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md)（序号 2）
- **论文与官方主页**：[arXiv:2512.04324](https://arxiv.org/abs/2512.04324) · [项目主页](https://da-comp.github.io/)
- **开源代码与数据**：[GitHub: `ByteDance-Seed/DAComp`](https://github.com/ByteDance-Seed/DAComp) · [Hugging Face: `DAComp/dacomp-da`](https://huggingface.co/datasets/DAComp/dacomp-da)
- **同库关联阅读**：[`DSBench-DA`](./dsbench-da.zh.md) · [`DataSciBench`](./datascibench.zh.md) · [`WideSearch`](./widesearch.zh.md) · [`EvalOpt`](./evalopt.zh.md)
- **核验范围说明（全量一手核验）**：已全文精读 arXiv HTML `2512.04324`（含 Section 2–3 与 Appendix 6–11 全部指标公式、校准实验、Rubric 样例与错误剖析），并直接核验 GitHub 官方裁判源码（`dacomp-da/evaluation_suite/core/rubric_scoring.py`、`pipeline.py`、`tasks.py`、`config.py`、`get_score.py` 及 `dacomp-de/evaluation_suite/README.md`），文中全部公式、权重拆解（0.60/0.10/0.10/0.20）、阈值参数（`POS_THRESHOLD=3.0`）与校准数据均经一手核实。
