---
title: 'DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?'
short_name: DSBench-DA
year: 2025
authors: Liqiang Jing, Zhehui Huang, Xiaoyang Wang, Wenlin Yao, Wenhao Yu, Kaixin Ma, Hongming Zhang, Xinya Du, Dong Yu (UT Dallas, USC, Tencent AI Lab Seattle)
tags:
- 性能与抗饱和指标
- Judge 校准与对齐
- 确定性验证
category: 04-data-analysis-benchmark
one_liner: 剖析 DSBench 的 GPT-4o 语义判等、RPG 归一化与源码隐患，提炼数据科学裁判设计规范。
links:
  paper: https://arxiv.org/abs/2409.07703
  site: https://liqiangjing.github.io/dsbench.github.io/
  dataset: https://huggingface.co/datasets/liqiang888/DSBench
  code: https://github.com/LiqiangJing/DSBench
---

# DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?

[English](./dsbench-da.md) | **中文**

> **核心提要**：**DSBench**（Tencent AI Lab Seattle、UT Dallas、USC，ICLR 2025 录用，并被 OpenAI ChatGPT agent 评测采纳）覆盖 **466 道数据分析（DA，38 场 ModelOff 赛题）** 与 **74 道数据建模（DM，Kaggle 赛题）** 端到端任务。从评测与裁判（Judge）视角看，DSBench 构造了一套“**混合型双轨评估体系**”：在 DA 侧，由于多选与数值填空输出自由度高，论文放弃脆性正则提取，改用 **`gpt-4o-2024-05-13` 零温度语义等价裁判**同时汇报微平均（任务级）与宏平均（竞赛级）准确率；在 DM 侧，针对 74 场竞赛横跨 **18 种不可直接平均的异构评价指标**（ROC、RMSLE、RMSE、QWK、LogLoss 等），提出基于“基线—完美上限”线性缩放的 **RPG（Relative Performance Gap）** 指标，配合无报错产出提交文件的 **Task Success Rate** 实现全确定性脚本验真。本笔记在完整梳理原论文评判体系与实验结论的基础上，进一步直接审计了开源仓库 `compute_answer.py`、`show_result.py` 及评测 Notebook 源码，揭示出 **同族模型自评偏置、100 条 GPT-3.5 窄样本校准、子串匹配 `"true"` 脆弱解析、RPG 上界未截断及宿主机无沙箱执行** 等关键裁判工程隐患与可落地改进方案。

## 一、评测任务形式化与双轨裁判总架构

DSBench 的核心评测挑战在于：DA 任务的输入包含长规程（均值 815.44 词）、多 Sheet 脏数据工作簿与少量图像，模型输出的答案嵌在冗长推理或 Multi-Agent 对话总结中；DM 任务则要求模型在本地或云端代码解释器内端到端完成数据预处理、建模训练并落盘严格符合样例格式的预测 CSV，且每场竞赛指标方向（越大越好 vs 越小越好）与量纲完全不同。为此，DSBench 构建了如下双轨评测管线：

```text
+--------------------------------------------------------------------------------------+
|                        DSBench 双轨裁判与指标聚合流水线（代码核验版）                     |
+--------------------------------------------------------------------------------------+
| [轨 A: DA 语义等价裁判 (data_analysis/compute_answer.py)]                             |
|   模型输出 pre['response'] (纯模型) 或 pre['summary'] (AutoGen reflection 摘要)        |
|        |                                                                             |
|        v  输入: (question, ground_truth_answer, prediction)                           |
|   LLM Judge: gpt-4o-2024-05-13 (temp=0, top_p=1, max_tokens=256)                     |
|   约束: 必须给出明确最终结论，仅有计算过程/思路拆解判错；仅输出 True / False             |
|        |                                                                             |
|        v  后处理解析: "true" in result.lower()  (API 异常静默回退为 "False")            |
|   聚合指标: (1) Task-level Acc (466 题微平均)  (2) Competition-level Acc (38 赛宏平均)  |
+--------------------------------------------------------------------------------------+
| [轨 B: DM 确定性脚本 + RPG 归一化 (data_modeling/score4each_com.py & show_result.py)]  |
|   Agent 输出预测文件: ./output_model/{model}/{comp_name}.csv                          |
|        |                                                                             |
|        v  逐赛执行独立 Python 裁判脚本 {comp_name}_eval.py (18 种原生指标 m0-m17)       |
|   检查 1: 文件存在且成功算出非 NaN 指标 -> 计入 Task Success Rate                      |
|   检查 2: 读取同赛 sample_submission 基线分 b_i 与 GT 满分 g_i                         |
|        |                                                                             |
|        v  单赛归一化得分: sc_i = max(0, (p_i - b_i) / (g_i - b_i))  (缺文件/NaN 记 0)  |
|   聚合指标: RPG = (1 / 74) * sum(sc_i)，同步汇总总 API 费用与单题平均耗时                |
+--------------------------------------------------------------------------------------+
```

## 二、核心判分机制、指标数学口径与源码级深度审计

### 2.1 DA 侧：LLM-as-a-Judge 语义判等与微/宏双层准确率

在 466 道 ModelOff 数据分析题中（混编多选如 A–I 九选项与精确数值填空如 `1661626`），DSBench 放弃硬规则正则抽取，定义语义判等函数 $S(A, \hat{A}) \in \{0, 1\}$ 并以两套准确率汇报结果：
- **任务级准确率（Task-level Accuracy）**：全部 466 道题的微平均，反映模型在总题量上的整体正确率；
- **竞赛级准确率（Competition-level Accuracy）**：先计算 38 场竞赛各自内部准确率，再对 38 场取宏平均。由于各竞赛题量极不均衡（最少 3 题、最多 50 题），宏平均可防止少数大题量简单竞赛主导总榜（实测中所有模型的竞赛级准确率均明显低于任务级准确率，如 AutoGen + GPT-4o 为 **26.72% vs 34.12%**，说明模型更擅长少量高频常规赛题，在长尾难赛上失分严重）。

通过一手审计论文 Appendix C、Appendix F 与 GitHub 仓库 `data_analysis/compute_answer.py`，我们识别出 DA 裁判的 **5 项关键实现细节与潜在风险**：

| 审计维度 | 论文与源码实际实现（`compute_answer.py`） | 对评测可信度的实际影响（Judge 诊断） |
| :--- | :--- | :--- |
| **判分 Prompt 与拼写瑕疵** | 要求“给出明确结论而非仅展示过程或思路”，强制仅输出 `True` 或 `False`；但原文与代码第 19 行均保留拼写错误 `"Otherwise output Flase."` | 虽未显著破坏强模型指令遵循，但暴露 Prompt 未经严格 CI 单测冻结 |
| **后处理子串匹配漏洞** | 第 103 行以 `if "true" in result.lower():` 判正，其余全判错 | 一旦裁判偶发输出解释性语句（如 `"Not true, the answer is False"`），子串命中 `"true"` 会直接制造**假阳性** |
| **同族裁判与异常静默归零** | 固定使用 **`gpt-4o-2024-05-13`** 评测含 GPT-4o 在内的全部模型；第 80–82 行捕获任意 API 异常后静默设为 `ans = "False"` | ① 存在潜在**同家族风格偏好**；② 网络抖动/限流会被静默记为模型答错而非重试或标为 `EVAL_ERROR` |
| **AutoGen 摘要二次损毁** | 第 76–79 行对纯模型传入 `pre['response']`，对 AutoGen 传入经 `reflection_with_llm` 压缩后的 `pre['summary']` | 若最终总结 LLM 遗漏或改写了前序代码算出的正确数字，裁判会误杀原本解对的轨迹 |
| **极窄校准样本（Appendix F）** | 仅随机抽检 **100 条 GPT-3.5 的预测结果**做人工复核，汇报 100% 一致率 | GPT-3.5 准确率仅 20.39%（约 80% 为明显错解且文本简短），**未覆盖强模型、AutoGen 长摘要、单位/四舍五入边界与近似数值容差**，100% 协议存在严重样本覆盖偏差 |

### 2.2 DM 侧：跨 18 种异构指标的确定性验证与 RPG 归一化

DSBench-DM 为 74 场 Kaggle 竞赛分别编写了独立的可执行 Python 评分脚本（`{comp_name}_eval.py`），涵盖 **18 种官方指标（`m0`–`m17`）**：Accuracy (`m0`)、ROC (`m1`)、Normalized Gini (`m2`)、RMSLE (`m3`)、RMSE (`m4`)、$R^2$ (`m5`)、MCRMSE (`m6`)、Macro F1 (`m7`)、Micro F1 (`m8`)、MAE (`m9`)、Word-level Jaccard (`m10`)、Quadratic Weighted Kappa (`m11`)、Pearson (`m12`)、Median AE (`m13`)、SMAPE (`m14`)、Mean Column-wise Spearman (`m15`)、MAP@3 (`m16`)、LogLoss (`m17`)。其中使用频率前三为 ROC、RMSLE 与 RMSE。

针对跨指标不可加问题，论文提出 **Relative Performance Gap（RPG）**：

$$\mathrm{RPG} = \frac{1}{N}\sum_{i=1}^{N}\max\!\left(\frac{p_i - b_i}{g_i - b_i},\, 0\right)$$

核验 `data_modeling/show_result.py` 源码可见该公式的精巧之处与边界特征：
1. **自动双向适配（Higher-is-better & Lower-is-better）**：在代码里 `gt`（$g_i$）是通过直接评测真值文件 `test_answer.csv` 得到的理论完美分（如 Accuracy 为 1.0、RMSE 为 0.0），`bl`（$b_i$）是评测原生 `sample_submission.csv` 的基线分。当指标越大越好时 $g_i > b_i$；当指标越小越好时（如 RMSE $g_i = 0 < b_i$），分子 $p_i - b_i < 0$ 与分母 $g_i - b_i < 0$ 同号相除，仍自然映射为正比例增益！
2. **完成率与质量解耦惩罚**：如果 Agent 未产出合规 CSV 或输出含 `NaN`，不仅 Task Success 记为失败，在 RPG 均值中该赛题也记为 `0`，从而同时惩罚“跑不通”和“跑通但模型比默认样例还差”两类低质解。
3. **代码审计发现的两项 RPG 边界盲区**：① `show_result.py` 仅用 `max(0, ...)` 做了下界截断，**未设上界 `min(1, ...)`**（通常 $p_i$ 不超过完美真值 $g_i$，但若自定义基线存在数值精度异常需防越界）；② `b_i` 取自 `sample_submission`（往往是全零或常量填充的极弱基线），在 RMSE/LogLoss 等无界损失指标上，只要模型给出稍好于全零的均值预测就可能获得偏高的相对比例分，导致不同指标家族间的“1 个 RPG 百分点”含金量并不完全等价（例如 Human 在 22 场赛题的 RPG 均值仅为 **65.02%** 而非逼近 100%）。

### 2.3 Harness 实现对榜单公平性的隐性影响（源码核验）

直接审读 `eval_Claude.ipynb`、`eval_GPT.ipynb` 与 `eva_autogen_gpt.ipynb` 还暴露了两处容易被只读论文者忽略的评测工程变量：
- **纯模型表格展平失真与限流异常**：Model-only 统一用 Pandas `df.to_string(index=False)` 将多 Sheet 工作簿拼成纯文本，不仅彻底丢弃 Excel 公式语义，还会引发极端 Token 膨胀与截断；表格中 `Claude-3.5-Sonnet` Model-only 仅得 **6.01%**（10 赛抽样仅 **0.96%**）且单题平均耗时高达 **668.1 秒**（代码中 `call_anthropic_v2` 遇到异常即 `time.sleep(5)` 返回 `None`），这提示异常高耗时伴随异常低分往往夹杂着 Harness/API 适配故障而非纯模型智力塌陷。
- **沙箱隔离缺失**：AutoGen 在宿主机直接启用 `LocalCommandLineCodeExecutor`，且仅靠文件名排除含 `"answer"` 的工作簿；尽管实验中未报告作弊案例，但面向强自主编码 Agent 评测时，无容器隔离存在严重的文件遍历越权与环境污染风险。

## 三、核心实验发现与错误模式拆解

### 3.1 DA 与 DM 横向实证总览（含成本与效率维度）

| 框架 | 模型版本 | DA Task Acc (%) | DA Comp Acc (%) | DA 推理均时 (s) | DM Task Success (%) | DM RPG (%) | DM 推理均时 (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Model-only | GPT-3.5-turbo-0125 | 20.39 | 11.85 | 3.6 | — | — | — |
| Model-only | GPT-4-turbo-2024-04-09 | 25.97 | 17.21 | 20.9 | — | — | — |
| Model-only | GPT-4o-2024-05-13 | 28.11 | 19.26 | 14.9 | — | — | — |
| Model-only | Gemini-1.5-Pro-exp-0801 | **31.55** | **24.81** | 686.5 | — | — | — |
| Model-only | Claude-3.5-Sonnet-20240620 | 6.01 | 3.83 | 668.1 | — | — | — |
| AutoGen | GPT-4o-mini | 28.11 | 21.01 | 48.9 | 22.97 | 11.24 | 26.7 |
| AutoGen | GPT-4-turbo-2024-04-09 | 30.69 | 22.68 | 68.2 | **87.84** | **45.52** | 77.4 |
| AutoGen | **GPT-4o-2024-05-13** | **34.12** | **26.72** | 36.8 | 71.62 | 34.74 | 104.1 |
| Code Interpreter | GPT-4-turbo-2024-04-09 | 26.39 | 21.82 | 43.1 | 54.05 | 26.14 | 237.6 |
| Code Interpreter | GPT-4o-2024-05-13 | 23.82 | 22.65 | 30.4 | 44.59 | 19.87 | 268.6 |
| **Human\*** | DA 10 赛 / DM 22 赛 | **64.06** | **67.33** | 1,107.7 | **100.00** | **65.02** | — |

### 3.2 时间分层退化、人类抽样验证与四点量化诊断

为检验基准抗饱和度与小样本人类校准的代表性，论文分别在 DA 上汇报了 **AutoGen + GPT-4o 按赛题年份的分层准确率（Table 5）** 与 **10 场随机抽样竞赛的完整人机对照（Table 8）**：

| 维度切片 | 子分桶 / 对比项 | 代表成绩（Task Acc / Comp Acc） | Judge 侧关键解读 |
| :--- | :--- | :---: | :--- |
| **DA 年份分层（Table 5）** | 2012 / 2013（108 / 71 题） | **66.67% / 61.97%** | 早期基础财务表题区分度趋于减弱，且老题面临更高的历史暴露风险 |
| **DA 年份分层（Table 5）** | 2014 / 2015 / 2016 / 2017 | **17.78% / 17.86% / 14.29% / 13.01%** | 2014 年后多表联动与脏格式剧增，四档年份均保持强抗饱和梯度 |
| **DM 年份分层（Table 7）** | `<2019` / `2019–21` / `2021–23` / `>=2023` | 50.00% / 53.33% / 25.00% / 51.61%（完成率） | DM 完成率无明显年份单调趋势，说明 Kaggle 工程管线搭建主要受字段清晰度影响 |
| **10 赛抽样人机对照（Table 8）** | Human vs 最优 Agent（Code Interpreter + GPT-4o） | **64.06% / 67.33%** vs **33.65% / 33.04%** | 抽样集与全量集（AutoGen+GPT-4o `31.73%` vs 全量 `34.12%`）排序一致，人机落差高达 **30.41 个百分点** |

结合主表与切片诊断，可提炼四点极具指导意义的评测洞察：

1. **“能跑通”绝不等于“质量高”（Task Success vs RPG 分离）**：Code Interpreter + GPT-3.5 的 DM 任务完成率（**16.22%**）是 AutoGen + GPT-3.5（**8.11%**）的两倍，但二者的 RPG 几乎一致（**6.52% vs 6.02%**），说明 Code Interpreter 虽然更常产出格式合法的 CSV，但其建模效果明显更粗糙。这验证了“可执行完成率”与“相对性能增益”双指标解耦的必要性。
2. **工具框架并非对所有模型都正增益**：对 GPT-4 系列，AutoGen 在 DA 上带来显著提升（GPT-4o 由 28.11% 升至 34.12%，GPT-4 由 25.97% 升至 30.69%），但费用翻倍（GPT-4o 由 \$67.56 增至 \$114.05）；而对 Llama3-8B/70B，AutoGen 反而拉低准确率，且 Code Interpreter + GPT-4o（23.82%）在全量 DA 上落后于纯模型 GPT-4o（28.11%），暴露出沙箱交互策略与单轮摘要机制的损耗。
3. **高分模型与低分模型的解题集合高度非嵌套**：Llama3-8B（61 题对）与 GPT-3.5（79 题对）总分接近，但 GPT-3.5 仅覆写了 Llama3-8B 做对题目的 **64.21%**；此外在 10 赛人类抽样集（Table 8）上，各基线相对排序与全量集基本一致，验证了小规模人类抽样校准的方向有效性。
4. **“自我验证幻觉”是 DA Agent 最隐蔽的失败模式（Appendix I Table 14）**：在智能电表案中，AutoGen + GPT-4o 写出的正则解析仅从全月 672 小时里漏筛出 34 条记录，得出 `0.855 kWh` 与四个选项（`0.760–0.833 kWh`）全不匹配；模型虽然发起了多轮复核，却在打印 34 行后主观断定“数据已完整解析、题目选项可能有错”，最终自信输出错误结论——这类“静默丢行 + 伪自检”仅凭代码不报错根本无法拦截。

## 四、局限性与裁判风险总结

1. **单次采样（$k=1$）与缺失不确定性区间**：出于成本考虑，全量 DA 与 DM 均只运行 1 次，且 DA 依赖 GPT-4o LLM-Judge，未报告多轮置信区间或跨裁判家族的一致率（相比之下 [`DAComp-DA`](./dacomp-da.zh.md) 对 8 轮重复评判与 5 个异构裁判模型做了系统稳定性验证）。
2. **公开赛题污染与时间分层解读风险**：DA 2012–2013 年高分（62%–67%）与 2014–2017 年低分（13%–18%）虽主要归因于赛题难度攀升，但缺乏污染基线审计（如闭卷无数据猜测率），难以完全剥离早期老题被预训练记忆的贡献。
3. **仅验最终答案、缺乏过程归因**：DA 只评最终答案对错（0/1），无法区分“建模全对但最后一步舍入差 1 美分”与“完全胡猜”；DM 的 RPG 则未区分“特征工程欠佳”与“数据泄漏/过拟合”的成因。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 跨异构指标聚合时采用“双锚点归一化（RPG 范式）”，但须强化锚点对齐与上下界保护

- **论文/一手锚点**：DSBench-DM 用 $\mathrm{RPG}_i = \max((p_i - b_i)/(g_i - b_i), 0)$ 将 ROC、RMSLE、RMSE、QWK、LogLoss 等 18 种量纲与方向迥异的竞赛指标统一至单一可比较尺度，且同步保留 Task Success Rate 将“工程可运行性”与“预测质量”解耦，成功识别出 GPT-3.5 下“完成率翻倍但 RPG 无增益”的伪提升。
- **落地做法**：在设计多任务、多指标（回归误差、分类 F1、排序 NDCG、金融夏普比率等）的综合评分卡时：
  1. 强制**双指标并行报告**：拆离 `Execution/Format Validity Rate`（格式与运行合法率）与 `Normalized Quality Score`（归一化质量分）；
  2. 将下锚点 $b_i$ 从极弱的“全零/样例文件”升级为**简单确定性基线**（如中位数/众数预测或默认超参 LightGBM），并将上锚点 $g_i$ 设为**可复现人类专家解或理论最优解**，同时在代码里显式截断至 `[0, 1]`（或标注超越专家的增益），对无界误差指标（RMSE/LogLoss）先做对数或分位变换再线性缩放，确保各题权重公平。
- **适用边界与避坑**：如果 $g_i$ 取理论完美分（如误差为 0），则不可约噪声高的真实数据题天然得分偏低、易被噪声低的简单题拉偏宏平均；跨领域汇总时更推荐以“标准强基线”与“人类金牌分位”作为参考锚点，并披露分指标族明细。

### 5.2 严堵 LLM-as-a-Judge 语义判等的五大工程漏洞：结构化解析、异常分流与跨家族宽样本校准

- **论文/一手锚点**：源码审计 `data_analysis/compute_answer.py` 暴露出真实学术基准中极常见的 Judge 隐患——Prompt 拼写错误、`"true" in result.lower()` 宽松子串匹配、API 异常静默记 `False`、用 `gpt-4o-2024-05-13` 评判自身，以及仅用 100 条低准确率 GPT-3.5 样本宣称 100% 人工一致率。
- **落地做法**：我们的 Judge 流水线针对任何数值/选项语义判等任务，必须执行四条硬工程规范：
  1. **确定性优先 + 语义兜底**：先用严格规则/SymPy/数值容差引擎（如相对误差 $\le 10^{-3}$ 与单位换算表）处理结构化选项与数字，仅对解析失败的自由文本回退到 LLM Judge；
  2. **严格 Schema 解析与状态分离**：强制裁判输出 JSON（如 `{"verdict": "PASS"|"FAIL", "extracted_value": ..., "reason": ...}`），严禁子串匹配；所有 API 超时/限流归入独立 `INFRA_ERROR` 状态触发指数退避重试，绝不静默折算为模型答错；
  3. **分层宽覆盖校准集**：人工复核集必须跨强/中/弱模型、覆盖边界正确与边界错误样本（如正负例均衡抽样、含四舍五入/单位差异/长摘要截断案例），并汇报加权 $\kappa$ 或精确率/召回率而非单一全对率；
  4. **跨家族交叉审计**：禁止用待测同族旗舰模型作为唯一裁判，至少抽样 10%–20% 做跨家族裁判双审以监控自偏好漂移。
- **适用边界与避坑**：数值容差并非越宽越好——像 ModelOff 生物质电厂案那样九个选项仅相差 \$0.01（\$81.94–\$82.02），若盲目套用 `1%` 相对误差容差会彻底放水；容差必须与题目选项间距或业务精度要求动态绑定。

### 5.3 同时汇报“微平均 + 宏平均”与“分层切片”，防大题量简单案例掩盖长尾能力塌陷

- **论文/一手锚点**：DSBench-DA 因 38 场竞赛题量从 3 题到 50 题不等，刻意同时报告 **Task-level Accuracy（微平均）** 与 **Competition-level Accuracy（宏平均）**，揭示出所有模型在竞赛宏平均上普遍比微平均低 **5–8 个百分点**；再叠加按年份（2012–2017）和上下文长度切片，清晰定位到 2014 年后真实复杂题仍未饱和（仅 13%–18%）。
- **落地做法**：评测“一案多题”或分组不均的数据集（如每数据库/每财报/每代码库含多道子题）时，榜单必须标配 **Micro + Macro 双指标**，并默认输出按**难度分桶、年份/来源分桶与输入长度分桶**的诊断表，防止厂商用简单子集拉高综合均分掩盖长程难题退化。
- **适用边界与避坑**：当某些分组题量极少（如仅 1–3 题）时，宏平均方差会剧烈放大，因此对极小分组应设置最低题量门槛或报告 Bootstrap 置信区间。

### 5.4 把“Harness 保真度与异常熔断审计”前置为榜单准入卡口

- **论文/一手锚点**：DSBench 源码显示，Claude-3.5-Sonnet Model-only 录得反常的 **6.01%** 准确率与 **668.1 秒**均时（源码异常分支 `sleep(5)` 返回 `None`），而 AutoGen 仅将 `reflection_with_llm` 压缩后的 `summary` 交给裁判、且未向文本 Agent 原生传递图像模态——这些 Harness 层的实现细节足以制造数十个百分点的伪能力落差。
- **落地做法**：建立评测 Harness 准入自检门禁（Judge-of-Harness）：① 强制统计并公开每个模型的 **`API_ERROR_RATE`、`EMPTY_OUTPUT_RATE`、`CONTEXT_TRUNCATION_RATE` 与 `TIMEOUT_RATE`**，凡基础设施异常率超阈值（如 >2%）的成绩不得直接上榜；② 审计 Agent 摘要层是否丢失原始代码输出（要求裁判可直接核查原始最终回复或结构化交付槽位，而非二次重写摘要）；③ 严禁无沙箱宿主机执行，所有代码执行型评测统一跑在只读数据卷 + 无真值挂载 + 断网容器内。
- **适用边界与避坑**：不同模型原生上下文窗口与超时特性差异较大，统一硬超时（如 60s）可能误杀慢思考推理模型或合理的大数据训练脚本；应区分“模型推理超时”与“代码执行超时”，并公开记录超时截断比例。

### 5.5 警惕“闭卷猜中 + 过程静默丢行”两类隐性失真，补齐过程级检查与污染探测

- **论文/一手锚点**：DSBench-DA 一方面源自 2012–2017 年公开金融赛题，存在潜在历史记忆污染；另一方面在智能电表案中，模型运行代码“无报错退出（Exit code 0）”却因正则过严静默丢弃 95% 数据，最终输出错误答案但自认验证无误。
- **落地做法**：验收数据分析类 Benchmark 与 Judge 体系时：① 必跑**无数据文件闭卷基线（Data-ablated Probe）**，筛出仅凭题干文本或预训练记忆即可答对的多选题并降权/剔除；② 对多步清洗/计算题，在最终答案之外引入轻量级**中间不变量检查**（如清洗后行数完整性、时间跨度覆盖校验，借鉴 [`DAComp-DA`](./dacomp-da.zh.md) 的轨迹审计与 [`DataSciBench`](./datascibench.zh.md) 的 TFC 中间交付物断言），让裁判不仅能判对错，还能精准定位“静默丢数据”这类隐蔽缺陷。
- **适用边界与避坑**：过程检查必须锚定**数据不变式（如输出表行数、主键唯一性、目标口径）**而非锁死具体代码写法，否则会违背 DSBench 所倡导的“工具无关、允许多样化解法”原则，反而引入假阴性。

## 六、原始资料与溯源

- **原始收录位置**：[`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md)（序号 1）
- **论文与官方主页**：[arXiv:2409.07703 (v3, ICLR 2025)](https://arxiv.org/abs/2409.07703) · [项目主页](https://liqiangjing.github.io/dsbench.github.io/) · [OpenAI ChatGPT agent 发布博客](https://openai.com/index/introducing-chatgpt-agent/)
- **开源代码与数据**：[GitHub: `LiqiangJing/DSBench`](https://github.com/LiqiangJing/DSBench) · [Hugging Face: `liqiang888/DSBench`](https://huggingface.co/datasets/liqiang888/DSBench)
- **同库关联阅读**：[`DAComp-DA`](./dacomp-da.zh.md) · [`DataSciBench`](./datascibench.zh.md)
- **核验范围说明（全量一手核验）**：已全文精读 arXiv HTML `2409.07703`（含正文、实验表与 Appendix A–I）及 GitHub 官方评测脚本源码（`data_analysis/compute_answer.py`、`data_analysis/show_result.py`、`eval_Claude.ipynb`、`eva_autogen_gpt.ipynb`、`data_modeling/score4each_com.py`、`data_modeling/show_result.py`），所有裁判 Prompt、后处理逻辑、RPG 计算公式与代码隐患均经一手源码核实。
