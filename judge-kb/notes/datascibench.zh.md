---
title: 'DataSciBench: An LLM Agent Benchmark for Data Science'
short_name: DataSciBench
year: 2025
authors: Dan Zhang, Sining Zhoubian, Min Cai, Fengzu Li, Lekang Yang, Wei Wang, Tianjiao Dong, Ziniu Hu, Jie Tang, Yisong Yue (Tsinghua University, Zhipu AI, UC Berkeley, Caltech)
tags:
- 确定性验证
- 可解性与判分器自检
- 统计稳健性与防漂移
category: 04-data-analysis-benchmark
one_liner: 剖析 DataSciBench 的 TFC 验证、SR/CR/VLM 指标与源码审计，揭示量纲与分母偏差。
links:
  paper: https://arxiv.org/abs/2502.13897
  site: https://datascibench.github.io/
  dataset: https://huggingface.co/datasets/zd21/DataSciBench
  code: https://github.com/THUDM/DataSciBench
---

# DataSciBench: An LLM Agent Benchmark for Data Science

[English](./datascibench.md) | **中文**

> **核心提要**：**DataSciBench**（清华大学、智谱 AI、UC Berkeley、Caltech，arXiv 2025 年 2 月）面向多子任务串联的复合数据科学评测，提出以 **Task–Function–Code（TFC）程序化规则验证**取代黑盒纯 LLM-as-a-Judge 的混合裁判框架：将 222 道题拆解为 **519 个带真值 TFC 检查节点**与 **25 个标准聚合函数**，以 **SR（10 次运行无偏 Pass@1）** 与 **CR（0/1/2 三档步级完成率）** 作为粗粒度主指标（*注：经论文与源码一手核验，指标为 SR 与 CR，文中并不存在 CVR 缩写*），辅以 **5 项代表聚合函数（`F1`–`F5`）** 与 **VLM-as-a-judge（`gpt-4o-mini` 5 分视觉对照）** 合成综合得分，并在 **23 款模型**上完成系统横评。本笔记在完整呈现其多粒度评判体系与实验发现的基础上，进一步逐行审计了官方仓库 `THUDM/DataSciBench` 的核心评测源码（`calculate_final_metric.py`、`cr_evaluator.py`、`vlm_utils.py`、`metric.yaml`），精准定位出 **5 项极具警示意义的真实裁判工程缺陷**——包括 `S_VLM` 0–5 与 0–100 混加导致的实际权重萎缩 20 倍、自采 55 题脚本分母误用引发 Table 5 出现 `CR < SR` 数学反常、VLM 裁判 `temperature=1.0` 且误扣加注数据标签的好图、Matplotlib `get_title() is not None` 永真陷阱，以及 `CR` 给予“不报错但算错”50% 部分分叠加 65% 权重造成的榜单倾斜。

## 一、TFC 多粒度混合裁判架构全景

DataSciBench 试图在“纯黑盒 LLM-as-a-Judge 主观漂移”与“单点 Exact Match 无法覆盖多步数据科学流水线”之间找到中间道路，构建了一套以**可执行程序规则为主体、多模态 VLM 裁判补齐视觉评估、人工交叉验证兜底真值**的三层评测系统：

```text
+-----------------------------------------------------------------------------------------+
|                    DataSciBench TFC 多粒度裁判与指标聚合流水线（源码核验版）                |
+-----------------------------------------------------------------------------------------+
|  被测模型 (23 款 LLM) -> 接入 MetaGPT Data Interpreter (每题独立采样 n=10 次)             |
|        |                                                                                |
|        v  生成层级 DAG 计划 (JSON) + 分步执行代码 + 落地交付文件 (.csv/.png/.pdf/.h5)     |
|  +-----------------------------------------------------------------------------------+  |
|  | [裁判层 1: TFC 程序化确定性规则 (519 个用例, 25 个标准聚合函数)]                    |  |
|  |   - BCB-167 题: 运行官方 unittest + TMC-list Python 断言函数                       |  |
|  |   - 自采-55 题: 对比输出产物与人工核验 GT (Table 4 比较/阈值规则 -> Boolean 0/1)   |  |
|  |   - 步级三档赋分 (CR): 缺失/崩溃=0 | 执行成功但未过 GT=1 | 执行成功且过 GT=2        |  |
|  +-----------------------------------------------------------------------------------+  |
|  | [裁判层 2: VLM-as-a-Judge 图像对照 (src/vlm_utils.py)]                             |  |
|  |   - 模型: gpt-4o-mini (temperature=1.0, 最多重试 5 次解析 "### Total Score: x/5")  |  |
|  |   - 5 项逐条加分 (各 1 分): 数据一致 / 坐标轴与刻度 / 图形元素 / 图例标注 / 版式尺寸  |  |
|  +-----------------------------------------------------------------------------------+  |
|        |                                                                                |
|        v  指标聚合层 (Eq. 2–4 & evaluation_results/calculate_final_metric.py)           |
|   粗粒度: CR = sum(s_t) / (2T),   SR = E[1 - C(n-c,1)/C(n,1)] = E[c / 10]               |
|   细粒度: F1(数据质量), F2(绘图有效), F3(数据精度), F4(图存在性), F5(模型精度), S_VLM    |
|   总分:   Score = 0.05 * sum(F_1..F_5) + 0.05 * S_VLM + 0.05 * SR + 0.65 * CR           |
+-----------------------------------------------------------------------------------------+
```

## 二、指标体系、程序化规则与 VLM-as-a-Judge 细则拆解

### 2.1 粗粒度双指标（SR & CR）与细粒度六指标的数学口径

1. **Completion Rate（CR，完成率，Eq. 2）**：沿用 Data Interpreter 的步级完成度思想，为每道题中 $\mathbf{R}$ 包含的 $T$ 个 TFC 检查步赋予三档得分 $s_t \in \{0, 1, 2\}$——`missing`（0 分）、`fail`（0 分）、`success-non-compliant`（代码运行成功但未达到 GT 要求，**1 分**）、`success-compliant`（代码运行成功且通过 GT 验证，**2 分**），随后归一化为：

   $$\mathrm{CR} = \frac{\sum_{t=1}^{T} s_t}{2 T}$$

2. **Success Rate（SR，严苛成功率，Eq. 3）**：沿用 Codex 无偏 `Pass@k` 估计量，单题独立运行 $n=10$ 次、取 $k=1$，只有单次运行中 $\mathbf{R}$ 的**全部 TFC 均通过**才计入成功次数 $c$：

   $$\mathrm{SR} = \mathbb{E}_{\text{Prompts}}\!\left[1 - \frac{\binom{n - c}{k}}{\binom{n}{k}}\right] = \mathbb{E}_{\text{Prompts}}\!\left[\frac{c}{10}\right]$$

3. **程序化规则库（Appendix A.4 Table 4）**：将 25 个聚合函数的输出统一映射为 `0/1` 布尔值，下表完整梳理原论文 Table 4 披露的 12 条典型程序化规则：

| 聚合函数（Aggregate Function） | 检验子任务 | 输出类型 | 判定规则（Comparison） | 是否依赖 GT | 硬阈值 |
| :--- | :--- | :---: | :--- | :---: | :---: |
| Mean Squared Error / Data Quality (Loss) | 计算 MSE / Loss | Decimal | $\le \text{GT} \Rightarrow 1$；$> \text{GT} \Rightarrow 0$ | 是 | — |
| Data Cleaning Completeness | 清洗后行/列数 | Integer | $== \text{GT} \Rightarrow 1$；$\neq \text{GT} \Rightarrow 0$ | 是 | — |
| Data Cleaning Completeness | 剩余空值数量 | Integer | $== 0 \Rightarrow 1$；$> 0 \Rightarrow 0$ | 是 | — |
| Data Quality Score / Data Completeness | 离群值数 / 空值比例 | Int / Dec | $== \text{GT} \Rightarrow 1$；$\neq \text{GT} \Rightarrow 0$ | 是 | — |
| Silhouette Score | 聚类轮廓系数 | Decimal | $\ge \text{GT} \Rightarrow 1$；$< \text{GT} \Rightarrow 0$ | 是 | `0.5` |
| Model Accuracy / $R^2$ / Association Conf. | F1 / Acc / $R^2$ / 关联置信度 | Decimal | $\ge \text{GT}$ 或阈值判定 $\Rightarrow 1$ | 是 | `0.9` |
| Data Accuracy | 统计精度 MSE | Decimal | 阈值判定 $\Rightarrow 1/0$ | 是 | `0.05` |

4. **六项代表细粒度指标与总分聚合（Eq. 4）**：论文从 25 个聚合函数中精选 5 项跨任务核心指标——`F1`（Data Quality Score）、`F2`（Plot Validity）、`F3`（Data Accuracy）、`F4`（Visualization Completeness，仅验图像文件是否存在）、`F5`（Model Accuracy）——叠加 `S_VLM`（0–5 分），组成最终加权总分：

   $$\mathrm{Score} = 0.05 \sum_{i=1}^{5} \mathrm{F}_i + 0.05\,\mathrm{S}_{\mathrm{VLM}} + 0.05\,\mathrm{SR} + 0.65\,\mathrm{CR}$$

### 2.2 真值人工验证机制与 VLM-as-a-Judge 视觉裁判设计

- **真值生成与人工双重校验（Section 3.3）**：针对 167 道 BCB 源题，用原生 `unittest` 测试集跑通并通过人工复核确认 GT；针对 55 道自采无单测题，采用强 LLM 多次自一致性采样 + **6 位论文作者逐项核查**（任务类型、评估函数、验真代码、最终输出），对不确定样本交由 **3 位作者交叉验证**。
- **VLM-as-a-Judge 视觉对照协议（Appendix A.10 & `src/vlm_utils.py`）**：直接将 **GT 参考图像 A** 与 **模型生成图像 B** 以 Base64 共同喂给 `gpt-4o-mini`，要求逐项累加 5 个 1 分维度并输出 `### Explanation:` 与 `### Total Score: x/5`：

| VLM 视觉评分项（各 +1 分） | Prompt 明确核验要求（`src/vlm_utils.py`） | 实际案例暴露的误杀 / 精准拦截表现（Appendix A.10） |
| :--- | :--- | :--- |
| **1. Data Representation Consistency** | 两图底层数据点取值与数据范围完全一致 | **精准拦截**（例 3）：`o1-mini` 仅绘制局部预测日期而漏画真实值对比曲线，判 0 分 |
| **2. Axis Labels and Scales** | 横纵轴标签、单位与刻度（线性/对数）一致 | **精准拦截**（例 3）：日期区间与刻度步长不一致，判 0 分 |
| **3. Graphical Elements** | 线条、柱形、标记样式、线宽与配色须一致 | **潜在误杀风险**：合法配色/样式差异（如实线蓝 vs 虚线红）也会扣分 |
| **4. Legend and Annotations** | 图例、标题与文字标注（含数值标签）须与参考图一致 | **实证假阴性**（例 1）：`Claude-3.5-Sonnet` 在柱顶加注美元金额更清晰，反因 GT 未标注而被扣至 0 分 |
| **5. Chart Dimensions and Layout** | 图表宽高、长宽比与整体版式布局须一致 | **实证过严**（例 2）：`CodeLlama-13B` 数值/标签/图例全对，仅因画布长宽比不同被扣至 4/5 |

## 三、开源裁判源码深度审计：五项关键工程隐患实证

对照论文 Table 2 / Table 5 与官方开源代码 `THUDM/DataSciBench` 逐行核验，我们发现了 5 处对 Judge 工程实践极有警示意义的真实实现问题：

| 审计编号与问题类型 | 源码/论文精确位置 | 核验证据与量化影响 |
| :--- | :--- | :--- |
| **#1 综合总分存在 20× 量纲失配** | 论文 Eq. (4) & Table 2 | `F1–F5`、`SR`、`CR` 均为 **0–100 百分制**，而 `S_VLM` 为 **0–5 分制**，公式却以相同权重 `0.05` 直接相加！以 Table 2 `GPT-4o` 验算：$0.05 \times (75.93+56.14+69.33+71.35+57.67) + 0.05 \times 3.91 + 0.05 \times 66.31 + 0.65 \times 68.44 = 64.518 \approx 64.51$，**精准吻合论文数字**。这意味着 VLM 满分实际只贡献 `0.25` 分（0.25%），而非名义上的 5%！ |
| **#2 自采 55 题脚本分母错配致 `CR < SR`** | `evaluation_results/calculate_final_metric.py` L157 & L145；论文 Table 5 | 按数学定义，凡全对通过（计入 `SR`）的运行必有 `CR = 1`，故理论上 **$\mathrm{CR} \ge \mathrm{SR}$ 恒成立**。但 Table 5 中 `GPT-4o` 却出现 **`CR = 17.89% < SR = 19.82%`**（GLM-4-Flash、Llama-3.1-8B、Qwen2.5-7B 等共 5 个模型均现此反常）！审计源码第 157 行真相大白：`avg_cr = total_cr / (TOTAL_NUM_FUNC * 10) * 100` 误将 55 题的题级 CR 之和除以总函数数 `167 × 10` 而非总题数 `55 × 10`（使自采 CR 被人为压低约 3 倍）；且第 145 行对整型计数器 `success_dict[key]` 误判 `== "Success"` 导致 `dl_pass` 恒为 0。 |
| **#3 VLM 裁判高温随机 + 过度追求像素同构** | `src/vlm_utils.py` L40 & L53；Appendix A.10 Example #1 | 代码以 **`temperature = 1.0`** 调用 `gpt-4o-mini`（高方差），且保留了遗留的系统提示 `"Help me with my math homework!"`；更致命的是，Appendix A.10 例 1 中 `Claude-3.5-Sonnet` 贴心地在柱状图顶部标注了具体美元金额，反被裁判以“GT 原图没有数字标注”为由在 Legend & Annotations 项扣为 **0 分**——暴露出“单参考图视觉全同裁判”对合理增强解的系统性假阴性。 |
| **#4 Matplotlib 断言永真放水陷阱** | `metric/bcb1011/metric.yaml` L9–11 | `bar_plot_visibility` 检查代码为 `ax_output.get_title() is not None and ax_output.get_xlabel() is not None and ax_output.get_ylabel() is not None`——然而 Matplotlib 无标题/无轴标签时默认返回空字符串 `""` 而非 `None`，导致该校验逻辑**对空白无标签图表恒返回 `True`**！ |
| **#5 `CR` 65% 高权重放大“不报错假阳性”且 `F2` 样本过稀** | Eq. (4)；`src/evaluator/cr_evaluator.py`；`calculate_final_metric.py` L61 | `CR` 给“运行不报错但未过 GT”的步授予 50% 分值，且在最终 `Score` 中独占 **65%** 权重（`SR` 仅占 5%），容易拉高“只会跑通基础预处理却算错核心结论”的得分；同时自采 55 题中 `F2_NUM_FUNC = 1`，致使 Table 5 中 21/23 款模型 `F2 = 0.00%`。 |

## 四、23 款模型评测结果与错误归因深度解读

### 4.1 跨模型群组、细粒度指标与源集分裂对照（Table 2、5、6）

| 模型（群组） | 全量 SR / CR (%) | VLM | F1 / F2 / F3 / F4 / F5 (%) | **全量 Score** | **BCB-167 SR** | **自采-55 SR / CR** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o-2024-05-13** (API) | **66.31 / 68.44** | **3.91** | 75.93 / 56.14 / 69.33 / 71.35 / 57.67 | **64.51** | **81.62** | **19.82 / 17.89*** |
| **DeepSeek-Coder-33B** (开源代码) | 55.86 / 61.23 | 2.29 | 65.66 / 47.11 / 58.17 / 61.65 / 48.60 | **56.76** | 70.12 | 12.55 / 13.53 |
| **GPT-4-Turbo** (API) | 51.93 / 58.87 | 3.09 | 62.30 / 41.62 / 57.75 / 60.25 / 50.75 | 54.65 | 63.35 | 17.27 / 17.36 |
| **GPT-4o-mini** (API) | 50.63 / 57.78 | 3.05 | 60.30 / 48.02 / 57.84 / 59.24 / 53.54 | 54.18 | 63.11 | 12.73 / 17.35 |
| **Claude-3.5-Sonnet** (API) | 47.48 / 58.11 | 2.14 | 49.07 / 36.94 / 55.84 / 52.87 / 46.04 | 52.29 | 60.48 | 8.00 / 11.12 |
| **Qwen2.5-Coder-7B** (开源代码) | 45.18 / 53.11 | 1.48 | 51.58 / 43.21 / 43.87 / 42.50 / 35.23 | 47.67 | 58.02 | 6.18 / 7.87 |
| **Qwen2.5-7B-Instruct** (开源通用) | 43.83 / 50.74 | 1.43 | 51.18 / 36.41 / 47.25 / 45.24 / 34.77 | 45.99 | 54.43 | 11.64 / 10.11* |
| **o1-mini** (API 推理) | 29.77 / 45.26 | 2.87 | 44.63 / 19.27 / 36.01 / 30.94 / 23.81 | 38.78 | 35.15 | 13.45 / 15.43 |
| **CodeLlama-13B** (开源代码) | 10.49 / 14.64 | 0.04 | 11.67 / 11.34 / 9.43 / 14.43 / 5.15 | 12.64 | 13.71 | 0.73 / 0.50* |
| **CodeLlama-34B** (开源代码) | 0.90 / 1.47 | 0.00 | 1.02 / 0.84 / 1.98 / 1.54 / 1.19 | 1.33 | 1.20 | 0.00 / 0.03 |

> **表注**：带 `*` 处即上述代码审计 #2 所定位的 `CR < SR` 分母错配反常值。横向对照可见四项核心评测发现：① **API 旗舰领先但分化明显**，`Claude-3.5-Sonnet` 在自采 55 题上 SR 骤降至 `8.00%`（远低于 `GPT-4o` 的 `19.82%`）；② **`o1-mini` 呈典型“高 CR / 低 SR 失配”**（CR `45.26%` 比 SR `29.77%` 高出 15.5 个百分点），Appendix B.2 四例实录显示其常把前置清洗写得很长却忘记 `return` 要求的 `Matplotlib` 图表对象、忘调 `sklearn.cluster.KMeans` 或漏写 `import`；③ **跨基准相关性强但有增量区分度（Table 3）**，与 LiveCodeBench（$r=0.853, \rho=0.673$）和 BigCodeBench（$r=0.823, \rho=0.808$）呈强正相关，但像 `Meta-Llama-3-8B` 与 `CodeLlama-34B` 在数据科学多步评测中暴露出传统代码基准未捕获的剧烈跌落；④ **单参考图视觉裁判存在两类对称误判（Appendix A.10）**，例 1 因 `Claude` 多标了柱顶数值而错扣 1 分，例 3 中 `o1-mini` 只画了局部预测区间而漏画真实值对比曲线，被准确判为 `0/5`。

### 4.2 框架耦合错误 vs 数据科学本体错误的边界（Appendix B）

论文 Appendix B 将错误归为两大类：**编码执行错误**（主因，如幻觉 CSV 列名引发 `KeyError`、遗忘导出目标对象）与 **JSON 格式错误**（来自 MetaGPT Data Interpreter 的 `WriteAnalysis` 等 Action 封装协议）。从 Judge 角度看，当一个 34B 模型（CodeLlama-34B）仅仅因为外层 JSON Action 包裹失败就跌至 `0.90%`、而其 13B 兄弟模型尚有 `10.49%` 时，评测结果实质上严重混杂了 **Harness 协议兼容性**与**数据科学推理能力**两大变量——这凸显了在榜单中分离“框架解析失败率”与“任务执行失败率”的极端必要性。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 综合加权评分公式必须经过“量纲归一化单测 + 数学不变量自检（如 $\mathrm{CR} \ge \mathrm{SR}$）”

- **论文/一手锚点**：DataSciBench 在 Eq. (4) 中无意将 `0–5` 分制的 `S_VLM` 与 `0–100` 百分制的 `F1–F5/SR/CR` 同乘 `0.05` 相加，使 VLM 实际最高贡献萎缩至 `0.25%`；同时 `calculate_final_metric.py` 错用总函数数 `167` 作题级 CR 的分母，导致 Table 5 多个模型出现违背公理的 `CR < SR` 倒挂。
- **落地做法**：在我们的 Judge 聚合模块上线前，强制建立一套**评分脚本形式化不变量 CI 测试套件（Judge Self-Test）**：
  1. **量纲统一断言**：所有子指标输入聚合函数前必须强制标准化到同一区间 `[0, 1]`（或 `[0, 100]`），并对空缺维度做显式断言而非静默归零；
  2. **数学偏序不变量自动巡检**：在真实评测流水线每次出表后，自动校验 `All-Pass SR <= Step-wise CR`、`Pass@1 <= Pass@k`、分桶加权和等于总均值、且无类型错配比较（如拦截整数与字符串 `"Success"` 比较），凡违反任意不变量直接阻断榜单发布。
- **适用边界与避坑**：不变量检查只针对定义明确的单调关系；若某指标经非线性惩罚（如对超时或幻觉施以负分扣减），需在测试契约中显式声明其理论上下界，避免误报阻断。

### 5.2 用“确定性不变量验证 + 语义感知视觉 Rubric”改造 TFC 验真脚本，杜绝永真断言与“像素全同误杀”

- **论文/一手锚点**：审计 DataSciBench 发现两类对称的 Verifier 失效：① **假阳性放水**——`metric.yaml` 用 `ax.get_title() is not None` 检验图表标题，因 Matplotlib 默认空串 `""` 而永真；② **假阴性误杀**——`vlm_utils.py` 以 `temperature=1.0` 要求生成图表在颜色、线宽、长宽比与标注元素上与单一参考图“完全一致”，结果给柱状图加上数值标签的更优图表反而被扣分。
- **落地做法**：
  1. **自动生成验真代码的双面突变测试（Mutation Testing）**：凡由 LLM 辅助生成的程序化验证函数（类似 TFC Code），入库前必须过两道自动探针——用**正确参考解**验证通过（防假阴性），同时用**空白输出 / 错列输出 / 无标签空白图**等退化对抗样本验证必判失败（直接拦截 `is not None` 这类永真 Bug）；
  2. **视觉图表裁判去“单图像素同构化”**：参考 [`DAComp-DA`](./dacomp-da.zh.md) 的多模态 GSB 与结构化视觉维度，将 VLM 裁判设定为 **`temperature = 0`** 并严格审校系统提示，评分聚焦**数据保真度、图表选型适配性、坐标可读性与洞察传达力**，明确允许合法配色、排版差异与有益的数据标签增强，避免把“和参考图长得不同”当成错误。
- **适用边界与避坑**：只有当题目明文指定精确视觉样式（如“必须用红色虚线、对数坐标轴”）时，才对颜色/刻度执行强匹配检查；未在题面声明的审美细节一律不得设为扣分项。

### 5.3 严控“部分完成分（CR）”与“严苛全通率（SR）”的权重配比，防止高权重部分分掩盖真失败

- **论文/一手锚点**：DataSciBench 的 `CR` 对“代码不崩溃但结果违背 GT”的子步骤仍给 50% 得分，并在 Eq. (4) 中占到 **65%** 权重（`SR` 仅占 5%），使得如 `o1-mini` 这样仅完成前期清洗就忘做建模的案例依然拿到 `45.26% CR` 与 `38.78` 总分。
- **落地做法**：在设计多步任务的综合指标时，坚持**“主榜以严苛端到端成功为核心，过程分仅作诊断或低权辅分”**：
  1. 严格区分**语法可执行分**（代码没报错）与**语义正确分**（中间产物过 GT 断言），绝不给“仅跑通未过 GT”分配高达 50% 的过程权重（或采用 [`DAComp-DA`](./dacomp-da.zh.md) DE 赛道的 `CS vs CFS` 双轨汇报，将上游失败后的下游级联清零）；
  2. 在最终榜单并列展示 `SR`、`Semantic-CR` 与细分源集成绩（如将改写旧题 BCB-167 与高难自采 55 题分栏列出），防止简单子集与宽松部分分共同制造虚高分数。
- **适用边界与避坑**：在强化学习（RL）训练信号或极难零分冷启动阶段，适度密集的过程奖励确实有助于梯度探索，但**训练奖励 shaping 不可直接照搬为对外评测主榜权重**，评测主榜必须守住终端真值门槛。

### 5.4 将“Agent 框架协议失败”与“任务本体能力失败”解耦归因，并保障细粒度分桶统计充足性

- **论文/一手锚点**：DataSciBench 实验中，`CodeLlama-34B` 与 `StarCoder2-15B` 并非完全丧失数据编程能力，而是因 MetaGPT Data Interpreter 的严格 JSON Action 格式解析失败直接跌至 1%–2%；同时自采 55 题中 `F2` 仅含 1 个样本，导致该列指标缺乏统计代表性。
- **落地做法**：在多模型评测报告与 Judge 诊断面板中强制增加两项标准输出：① **四层错误漏斗归因**——拆开 `Format/Protocol Error`（框架 JSON/工具调用封装失败）、`Runtime/Env Error`（缺包/超时/编码报错）、`Contract Error`（忘存指定文件名/返回类型错）与 `Logic/Data Error`（算错数/模型不达标），并对纯格式失败提供轻量级解析容错或双口径对照；② **分桶样本量标注与置信区间**——任何细分能力列必须标注样本量 $N$（如 $N \ge 15$ 才独立列分，样本过少则合并或标注低置信度警告），并结合多次采样（如 $n=10$）汇报标准差而非仅报点估计。
- **适用边界与避坑**：对 Agent 评测而言，“遵守工具调用格式”本身也是指令遵循能力的一部分，因此**不应为了照顾弱模型而无底线替模型修代码**；正确做法是主榜按统一协议严格计分，同时在诊断栏如实拆出 `Format-Failure Share`，让研究者一眼看清分数低是因为“不会套模板”还是“不会做分析”。

### 5.5 善用“$n=10$ 多次采样无偏 Pass@1”压低测量方差，并同步公开方差与裁判配置冻结清单

- **论文/一手锚点**：DataSciBench 值得肯定的统计实践之一是对每道题独立执行 **$n=10$ 次采样**来计算无偏 `SR (Pass@1)` 与平均 `CR`（大幅优于 [`DSBench-DA`](./dsbench-da.zh.md) 受限于成本仅测单次 `k=1`）；但同时在 VLM 裁判侧误设 `temperature = 1.0` 且未公开模型多次采样的标准差及 VLM-Judge 人工一致率。
- **落地做法**：对生成随机性强、涉及多轮代码执行与随机种子（如模型训练、K-means 聚类、蒙特卡洛模拟）的数据科学评测，应落实三项统计稳健性规范：① 核心子集至少执行 $n \ge 5\text{–}10$ 次重复 Rollout，同时汇报 `Avg@n`（无偏 `Pass@1`）、标准误（SE）与 `Pass@k`；② 凡涉及随机算法的任务在验真规则中改用**置信区间/分布稳定性容差**替代脆性精确单值匹配；③ 所有 LLM/VLM 裁判统一锁定 `temperature = 0`、固定模型快照 ID 并随榜单公开裁判系统提示词哈希与抽检人机一致率。
- **适用边界与避坑**：重型深度学习训练题（如 60 epoch 训练）全量跑 $n=10$ 次的算力成本极高；可采用**分层采样预算**——对秒级表格/统计题跑 $n=10$，对分钟级训练题固定随机种子跑 $n=3$ 并在报表列明各分桶采样次数。

## 六、原始资料与溯源

- **原始收录位置**：[`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md)（序号 3）
- **论文与官方主页**：[arXiv:2502.13897](https://arxiv.org/abs/2502.13897) · [项目主页](https://datascibench.github.io/)
- **开源代码与数据**：[GitHub: `THUDM/DataSciBench`](https://github.com/THUDM/DataSciBench) · [Hugging Face: `zd21/DataSciBench`](https://huggingface.co/datasets/zd21/DataSciBench)
- **同库关联阅读**：[`DSBench-DA`](./dsbench-da.zh.md) · [`DAComp-DA`](./dacomp-da.zh.md) · [`EnvAudit`](./envaudit.zh.md) · [`Benchmarks' Last Exam`](./benchmarks-last-exam.zh.md)
- **核验范围说明（全量一手核验）**：已全文精读 arXiv HTML `2502.13897`（含正文、公式 Eq. 1–4、Table 1–6 与 Appendix A–B），并直接逐行审计 GitHub 官方评测源码（`evaluation_results/calculate_final_metric.py`、`src/evaluator/cr_evaluator.py`、`src/vlm_utils.py` 与 `metric/bcb1011/metric.yaml`）。所有指标验算、量纲失配、分母错配、VLM 配置与断言漏洞均基于一手论文与源码直接核实；同时确认原文指标为 `SR / CR`，不含 `CVR`。
