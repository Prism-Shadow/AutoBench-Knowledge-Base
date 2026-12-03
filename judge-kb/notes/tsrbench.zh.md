---
title: 'TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models'
short_name: TSRBench
year: 2026
authors: UMD / UIUC / UCSD / MBZUAI — Fangxu Yu, Xingang Guo, Lingzhi Yuan, Haoqiang Kang, Hongyu Zhao, Lianhui Qin, Furong Huang, Bin Hu, Tianyi Zhou
tags:
- 题目真实性与去泄漏
- 确定性验证
- 性能与抗饱和指标
category: 04-data-analysis-benchmark
one_liner: 剖析多模态时序基准4125题的双重核验、5-gram去泄漏与尺度相关性指标，并源码审计判分口径漏洞。
links:
  paper: https://arxiv.org/abs/2601.18744
  site: https://tsrbench.github.io/
  dataset: https://huggingface.co/datasets/umd-zhou-lab/TSRBench
  code: https://github.com/tianyi-lab/TSRBench
---

# TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models

[English](./tsrbench.md) | **中文**

> **核心提要**：UMD、UIUC、UCSD 与 MBZUAI 联合发布（arXiv:2601.18744，ICML 2026）的通用大模型多任务多模态时序推理基准，涵盖 **4 大能力维度（Perception / Reasoning / Prediction / Decision-Making）、15 项细分任务、4,125 道多选题**，系统评测了 36 个闭源与开源 LLM/VLM/TSLLM。从 **Judge、验证器与评测方法学视角**审视，TSRBench 贡献了四套值得借鉴的评测工具：（1）**Code Verifier + Fact Verifier** 的生成期确定性校验与 MCQ 形态忠实度效度验证（用开放式 nMAE 复现 MCQ 的尺度相关性）；（2）**实体匿名化 + 5-gram 污染率审计**（GPT-5 仅 0.4%）；（3）**多维诊断分析框架**（模态交/并集互补度、跨维度 Spearman 相关性、跨模型均值—方差分化区、150 例四级人工归因）；（4）**面向多模态输入的分辨率与工具增强受控消融**。同时，通过对开源代码 `evaluation/evaluate.py` 及推理脚本的一手源码级审计，本文揭示出 `eval()` 缺失容错导致**不可解析样本被静默踢出分母**、类别拼写硬编码（`Anolmaly Detection`）、文本与多模态管线**降采样步长不一致**及二选一/五选一混合微平均基线失衡等 5 处高危评测隐患。

---

## 一、评测对象与 TSRBench 统一测试协议全景

TSRBench 面向四类架构迥异的模型建立统一评测框架：闭源通用/推理模型（DeepSeek-V3.2、Gemini-2.5-Flash、Claude-4.5-Haiku、o4-mini、GPT-5-mini、GPT-5，共 6 款）、开源 LLM（Qwen2.5/3、Gemma3、InternLM3、GPT-OSS、TimeOmni-1，共 13 款）、开源 VLM（Qwen2.5-VL/3-VL、InternVL3.5、Llama-4-Scout、Phi4-Multimodal、MiniCPM-V-4.5、MiMo-VL，共 13 款）以及专用时序语言模型 TSLLM（ChatTS-14B、TS-Reasoner-7B、两版 OpenTSLM-3B，共 4 款）。

为保证跨模型、跨模态的可比性，TSRBench 将全部 15 项任务统一收束为**多选题（MCQ）确定性准确率评测**：

```text
[原始时序 X = {x_1..x_m} + 上下文问题 Q + 候选选项 C]
         │
         ├─► Text (T) 适配器：转为逗号分隔 2 位小数文本序列，嵌入 <ts><ts/> 占位符
         ├─► Vision (V) 适配器：matplotlib 100 PPI JPEG（多变量垂直堆叠共享时间轴+网格+序列名）
         ├─► Multimodal (T+V) 适配器：同一次 Prompt 同时输入文本序列 + 100 PPI 折线图
         └─► Embedded 适配器：经各 TSLLM 专属 projector 映射为时序 token 嵌入
                │
                ▼
[结构化输出约束] OpenAI response_format json_schema → {"reasoning": str, "answer": str}
                │
                ▼
[确定性判分器] evaluation/evaluate.py → evaluate_MCQ(label, response)
                └─ 清洗标点/空格 → 取首字符小写比对真值标签 → 输出 15 子任务与 Overall 准确率
```

**两项关键评测协议效度论证**：

1. **MCQ 能否忠实代表开放式数值预测能力（Appendix F.3, Table 8）**：把 Time Series Forecasting（TSF）做成 4 选 1 多选题常被质疑过于简单或失真。作者专门在开放式数值预测设定下使用标准化平均绝对误差（nMAE）重测了全部 LLM 与 VLM，再比较模型参数量与成绩的 Spearman 秩相关 $\rho$：两种题型下的能力排序与尺度失效规律高度吻合，为“以高质量算法干扰项 MCQ 代理复杂数值外推”提供了严谨的统计效度背书。
2. **数据去污染与真实性审计（Appendix D.3–D.4, Table 7）**：一方面在构建期对真实新闻/体育语料强制做**实体匿名化**（如 `Lakers → Team A`、`James Harden → Player 1`）并用 Code Verifier / Fact Verifier 校验真值与算法构造必错干扰项（如反转真值走势序列）；另一方面借鉴 Xu et al. (2024)，将题干、文本序列与答案拼接后随机抽取 $K=20$ 个位置测试 5-gram 预测命中率，实测泄漏率极低：

| 效度校验：TSF 规模秩相关 $\rho$（Table 8） | MCQ 形式 | 开放式数值 (nMAE) | 去泄漏审计：5-gram 命中率（Table 7） | 命中率 (%) |
| :--- | :---: | :---: | :--- | :---: |
| **LLMs (13 款)** | $-0.55$ | $-0.61$ | **o4-mini** ($K=20$ 位置) | **0.3%** |
| **VLMs (13 款)** | $-0.03$ | $-0.05$ | **GPT-5-mini** ($K=20$ 位置) | **0.1%** |
| *结论* | *趋势高度一致* | *非题型伪影* | **GPT-5** ($K=20$ 位置) | **0.4%** |

---

## 二、核心评测结果与四套高价值诊断分析方法

在主榜单（Table 2）中，前沿模型呈现清晰的“感知尚可、高阶断崖”格局：闭源最高 **GPT-5 (T+V)** 总分 **55.6%**（PR 达 84.9%、AR 达 93.3%，但 TSF 仅 37.8%、QualDM 31.9%、QuantDM 34.3%）；推理预算放大收益明显（`GPT-5-mini-high` 54.1% 较基础版 +7.2%，`o4-mini-high` 52.5% 较基础版 +4.3%）；开源最佳为 **Qwen3-VL-32B（44.9%）** 与 **Qwen2.5-72B（42.4%）**，较 GPT-5 仍有 >10 个百分点鸿沟；4 款专用 TSLLM 最高仅 **36.4%**（TS-Reasoner-7B），说明小规模专项微调尚未跨越通用推理瓶颈。

| 代表模型（模态与推理预算） | PR | AD | ER | CD | AR | NR | DR | TSF | EP | QualDM | QuantDM | **Overall** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GPT-5 (T) | 75.7 | 61.2 | 42.3 | 55.3 | 85.3 | **72.2** | **50.0** | 37.8 | **79.7** | 31.9 | 32.0 | **55.5** |
| GPT-5 (V) | 83.6 | **69.8** | 34.6 | 37.0 | 81.3 | 64.0 | 48.0 | **38.8** | 71.9 | 26.9 | 30.0 | **52.4** |
| **GPT-5 (T+V)** | **84.9** | 61.2 | 38.9 | 50.3 | **93.3** | 72.0 | 44.0 | 37.8 | 78.1 | 31.9 | 34.3 | **55.6** |
| GPT-5-mini (T+V) / **-high** | 78.4 / 80.3 | 63.6 / 63.6 | 38.9 / **47.4** | 36.3 / **69.0** | 76.0 / 82.0 | 66.2 / 71.8 | 30.0 / 42.0 | 24.4 / 32.5 | 65.6 / 68.9 | 34.3 / 32.8 | 29.7 / 24.3 | 46.9 / **54.1** |
| o4-mini (T+V) / **-high** | 79.0 / 82.5 | 65.1 / 64.3 | 37.4 / 44.0 | 38.0 / 66.3 | 64.0 / 76.7 | 66.8 / 70.8 | 24.8 / 30.8 | 29.3 / 33.6 | 74.4 / 71.9 | 29.9 / 25.4 | 36.0 / 24.3 | 48.2 / **52.5** |
| Gemini-2.5-Flash (T+V) | 75.2 | 69.0 | 36.0 | 31.0 | 86.7 | 39.8 | 36.8 | 26.7 | 66.7 | 34.3 | **49.7** | **46.5** |
| Claude-4.5-Haiku (T+V) | 57.1 | 48.8 | 24.0 | 19.7 | 78.0 | 50.0 | 45.2 | 22.2 | 48.3 | 18.1 | 28.0 | **37.1** |
| Qwen3-VL-32B（开源最佳） | 73.9 | 59.7 | 31.7 | 44.7 | 69.3 | 56.6 | 41.7 | 37.4 | 24.4 | 33.7 | 35.7 | **44.9** |
| Qwen2.5-72B（开源 LLM 最佳） | 55.3 | 47.3 | 20.9 | 58.0 | 62.0 | 38.2 | 36.8 | 30.7 | 70.3 | 34.0 | 30.3 | **42.4** |
| TS-Reasoner-7B（TSLLM 最佳） | 53.1 | 48.1 | 28.9 | 24.3 | 57.3 | 37.2 | 23.6 | 31.7 | 55.0 | 32.8 | 21.7 | **36.4** |

比榜单排名更具 Judge 方法论价值的，是论文内置的**四套定量诊断框架**：

### 2.1 维度级与任务级尺度相关性（Table 3 & Table 10）

| 模型族 | Overall ($\rho$) | Perception ($\rho$) | Reasoning ($\rho$) | Prediction ($\rho$) | Decision-Making ($\rho$) | TSF 单项 ($\rho$) | EP 单项 ($\rho$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LLM (13 款)** | **0.9248 (*)** | **0.8929 (*)** | **0.9795 (*)** | $-0.2415$ | **0.7380 (*)** | $-0.5525$ | $-0.0046$ |
| **VLM (13 款)** | **0.6436 (*)** | **0.8301 (*)** | **0.6389 (*)** | $-0.2612$ | $0.5596$ | $0.0280$ | $-0.3684$ |

> *注：`(*)` 表示 $p \le 0.05$ 统计显著。跨维度相关性（Figure 4）进一步证实：Perception、Reasoning 与 Decision-Making 三者内部高度正相关，而 Prediction 与其余三者近乎解耦。*

### 2.2 模态互补度（Intersection vs. Union）与融合失效检测（Figure 5）
仅看总分极易得出“文本与视觉差不多”的误判（GPT-5 文本 55.5% vs 视觉 52.4%）。作者引入**双模态答题交集（Intersection）与并集（Union）**指标，发现单模交集显著偏低、并集显著跃升，证明视觉（擅长全局形态感知）与文本（擅长局部精确数值推理）攻克的是高度互补的题集；但再计算 **T+V 联合输出与单模答案的重合率**（Figure 5 右）后发现，T+V 几乎只复现了某单一模态的既有答案，未能兑现并集上限。这套“单模交/并集 + 多模增益归因”可直接成为多模态 Judge 的标准诊断协议。

### 2.3 跨模型均分—方差象限与 150 例人工错误归因（Figure 6 & Figure 9）
- **方差分层**：通过聚合全部 36 个模型的任务得分均值与方差，精准分离出“高方差可蒸馏任务”（AR、EP）与“低均分低方差共性盲区”（QuantDM、TSF）。
- **四级人工失败归因（§4.5）**：从 GPT-5 (T+V)、Gemini-2.5-Flash (T+V) 与 Claude-4.5-Haiku (T+V) 的错题中按每任务 10 题分层随机抽样 **150 例**，归类为 **Reasoning、Perception、Question Understanding、Domain Knowledge** 四类。定量结果显示，**推理错误与时序感知错误占绝对主导**，而题干理解或领域知识缺失占比微乎其微——排除了“题目表述不清”或“考冷门百科知识”对评测效度的干扰。

### 2.4 外部工具增强与视觉分辨率敏感度消融（Table 4 & Figure 8）
- **静态统计工具注入（Appendix E & Table 4）**：为每个序列预计算描述性统计、OLS 趋势、动态显著峰谷（$P=0.5\sigma_X$）、变点（$|\Delta x_t|>2\,\text{std}(\Delta X)$）与多变量互相关/Welch's t 检验后拼接到 Prompt。三款前沿模型分任务增减幅如下（单位：百分点 $\Delta$）：

| 模型（T+V + 统计工具 $\Delta$） | PR | NU | AD | CD | AR | TR | NR | DR | IR | TSF | EP | QualDM | QuantDM | **Overall $\Delta$** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| o4-mini (T+V) | $-1.6$ | $0.0$ | $+1.6$ | $+1.3$ | **$+5.3$** | $+4.4$ | $-1.8$ | $+0.8$ | $-3.0$ | $+4.6$ | $-3.3$ | $+4.7$ | **$+5.3$** | **$+1.2$** |
| GPT-5-mini (T+V) | $-0.5$ | $+1.2$ | $+2.3$ | $-2.6$ | $-4.0$ | $+1.3$ | $+1.3$ | $-1.6$ | $-3.0$ | $+2.1$ | $-1.2$ | $+1.5$ | **$+5.0$** | **$+0.5$** |
| GPT-5 (T+V) | $-2.2$ | $-3.4$ | $+3.1$ | $-3.3$ | $-2.6$ | $+1.2$ | $+2.5$ | **$+14.0$** | $+4.0$ | $+1.4$ | $-0.9$ | $-3.2$ | $-1.3$ | **$+0.6$** |

  可见非按需静态特征注入总增益微弱，却在不同任务间造成剧烈正负震荡（GPT-5 在 DR 暴涨 +14.0% 的同时在 NU/CD/QualDM 掉点逾 3%），印证冗余工具输出本身会干扰注意力分配。
- **视觉分辨率倒 U 型敏感度**：测试 10 / 50 / 100 / 200 / 400 PPI 发现 **100 PPI 最优**；过低丢失局部波动，过高引入冗余视觉 token 干扰全局判断；而在 T+V 模式下，文本序列显著缓冲了低分辨率（10–50 PPI）带来的精度塌缩。
- **HF 全量 4,125 题选项基线与文件口径核查**：逐文件统计 Hugging Face 全量 12 个 JSONL 文件，可精准定位各任务随机盲猜基线差异及与 `evaluate.py` 命名失配点：

| 维度 | HF 实测文件（`evaluate.py` 预期名） | 题量 | 选项数 $K$ | 随机基线 $1/K$ | 关键口径提示 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Perception | `perception.jsonl`（4 子类合一） | 700 | 4 | 25.0% | `AD` 硬编码拼写为 `Anolmaly Detection` |
| Reasoning | `etiological_reasoning.jsonl` | 350 | 5 (200) / 6 (150) | 20.0% / 16.7% | 远难于 4 选 1，随机基线最低 |
| Reasoning | `causal` / `abductive` / `temporal` / `deductive` / `inductive` | 960 | 4 | 25.0% | 标准 4 选 1（`abductive` 嵌套在 `multiple_choice_question`） |
| Reasoning | `numerical_reasoning.jsonl`（预期 `math_reasoning`） | 400 | 2 (7) / 3 (19) / 4 (374) | 25.0%–50.0% | 文件名与脚本不一致，混有 2/3 选项 |
| Prediction | `time_series_forecasting.jsonl` | 720 | 4 | 25.0% | 全库题量最大单项（占比 17.5%） |
| Prediction | `event_prediction.jsonl`（预期 `event_forecast`） | 360 | **2** | **50.0%** | **全为二选一，盲猜即得 50 分** |
| Decision | `qualitative_decision.jsonl`（预期 `pattern_decision`） | 335 | 4 | 25.0% | 文件名与脚本不一致 |
| Decision | `quantitative_decision.jsonl` | 300 | **5** | **20.0%** | 5 选 1 策略回测，全行业近盲猜区 |

---

## 三、开源判分与推理管线源码级深度审计（5 处高危隐患）

我们对 `tianyi-lab/TSRBench` 的核心评测脚本 `evaluation/evaluate.py` 及推理脚本（`text_inference.py`、`text_inference_opensource.py`、`evaluate_gpt_multimodal.py`）和 Hugging Face 全量 12 个 JSONL 文件执行了逐行审计，发现 5 处对复现公平性与判分严谨性有实质影响的工程漏洞：

| 隐患编号 | 源码 / 数据定位 | 实测代码或数据行为 | 对判分公平性与榜单可比性的具体影响 |
| :--- | :--- | :--- | :--- |
| **漏洞 1（高危）** | `evaluation/evaluate.py:27–35, 112–113, 152–154` | `evaluate_MCQ` 用 `eval()` 解析 JSON，解析失败或缺少 `"answer"` 键时返回 `None`；主循环遇 `None` 直接 `continue`，**不计入 `total_count`** | **致命分母缩水漏洞（Selection Bias）**：若某弱模型或异常响应频发的模型在难题上输出非法 JSON，这些样本会被静默剔除分母而非判 0 分，人为虚高其准确率；且使用 `eval()` 解析不可信模型输出存在任意代码执行安全风险。 |
| **漏洞 2（高危）** | `text_inference.py:67–70, 104` vs `evaluate_gpt_multimodal.py:162–166` | 纯文本闭源脚本对浮点序列做 `[::4]` 降采样（非浮点 `[::6]`），且携带 `extra_body={"chat_template_kwargs": {"thinking": False}}`；多模态脚本则输入完整未降采样序列；开源文本脚本 `text_inference_opensource.py:66` 甚至存在漏写 `]` 的语法错误 | **跨模态输入信息量不对称**：复现者若直接运行仓库脚本对比 T 与 T+V，文本模态被静默丢弃了 75%–83% 的时间步，导致模态对比结论失真；而开源脚本的语法笔误表明开源版本与论文实跑版本存在手工修改漂移。 |
| **漏洞 3（中危）** | `evaluation/evaluate.py:38–42` | 仅清洗 `, $ * ( )` 与空格后取 `answer_idx[0].lower()` 比对标签 | **首字母误匹配风险**：若模型输出 `"Option B"`、`"The answer is C"` 或选项文本内容本身而非单字母，取首字符 `'o'`/`'t'` 将直接误判为错（即使 `json_schema` 约束降低了闭源模型概率，对未强制 grammar 解码的开源模型仍构成格式惩罚）。 |
| **漏洞 4（中危）** | `evaluation/evaluate.py:120, 206` & HF `perception.jsonl` | 硬编码匹配拼写错误类别名 `cat == "Anolmaly Detection"`，且 `evaluate.py` 中预期文件名 `math_reasoning` / `event_forecast` / `pattern_decision` 与 HF 实际文件名 `numerical_reasoning` / `event_prediction` / `qualitative_decision` 不一致 | 复现脚本直接对接 HF 数据集时将因文件名不匹配静默返回 `None`（跳过整个任务），极易在自动化流水线中造成“缺项总分”而不自知。 |
| **漏洞 5（统计口径）** | HF 全量 12 个 JSONL 实测选项数分布 | `event_prediction` 全部 360 题为 **2 选 1**（随机 50%），`quantitative_decision` 300 题为 **5 选 1**（随机 20%），`etiological_reasoning` 为 **5–6 选 1**，`numerical_reasoning` 混有 2/3/4 选项 | **微平均总分受不同随机基线扭曲**：弱模型单靠 EP 二选题即可拉高整体微平均分（如 Qwen3-1.7B 在 EP 获 67.8%、总分反超 32B 级部分单项），却未在主表中同时报告随机基线校正后的净增益（Adjusted Accuracy）或宏平均。 |

---

## 四、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 4.1 严禁“静默跳过不可解析样本”——固化判分器分母守恒与安全解析契约
- **论文/一手锚点**：源码审计发现 `evaluation/evaluate.py:112–113` 将 `evaluate_MCQ` 返回 `None` 的样本直接 `continue` 跳出循环，并用 `len(accuracy)` 而非 `len(dataset)` 做分母，同时使用高危的 `eval()` 解析响应。
- **落地做法**：在我们的 Judge 基础设施中，强制推行**“分母不可变断言（Invariant Denominator Assertion）”**：① 任何单测开始前锁定 `N_expected = len(dataset)`，缺失回答、API 超时或格式非法一律显式计为 `0.0` 并独立记录 `parse_error_rate` 与 `missing_rate`；② 彻底禁用 `eval()`，改用 `json.loads()` + 受控正则兜底抽取（同时兼容 `Option A` / `\boxed{A}`）；③ 在总分报告中强制附带 **Coverage = 已成功解析数 / 基准总题数**，杜绝“靠过滤失败样本刷分”。
- **适用边界与避坑**：对确实因推理框架基础设施故障（如偶发 API 503）导致的缺失，应在推理层完成断点重试直至 100% 覆盖后再进入判分层，绝不允许在判分器里用缩分母掩盖覆盖率缺口。

### 4.2 将“效度对标实验”设为代理题型（MCQ / Rubric）上线前的强制准入门槛
- **论文/一手锚点**：TSRBench 在 Appendix F.3 没有停留在口头宣称“预测改 MCQ 合理”，而是用开放式数值预测（nMAE）在全部 26 个 LLM/VLM 上做对照，以 Spearman $\rho$（$-0.55$ vs $-0.61$；$-0.03$ vs $-0.05$）实证了 MCQ 代理指标与真实连续预测能力的一致性。
- **落地做法**：每当我们为了降低判分成本或避免 LLM Judge 噪声，而将开放式分析/预测/代码交付物简化为 MCQ 或轻量代理指标时，必须在 10%–20% 分层子集上执行**代理效度校准实验（Surrogate Validity Audit）**：计算代理分数与真实端到端指标（如 nMAE、执行通过率或专家盲评）的秩相关 $\rho$ 与 Kendall's $\tau$，达标（如 $\rho \ge 0.85$）方可固化为官方评测协议。
- **适用边界与避坑**：秩相关高仅证明**相对排序一致**，不代表绝对难度等价——MCQ 的选项排除法仍可能抬高绝对得分，因此报告中必须明确标注题型形态，不得把 MCQ 预测准确率直接等同于生产环境数值预测精度。

### 4.3 多模态与多选项基准必须配套“模态归因切片”与“随机基线校正指标”
- **论文/一手锚点**：TSRBench 通过计算 T 与 V 的交/并集及 T+V 重合率（Figure 5），一举戳破“T+V 总分最高=实现跨模态融合”的假象；而对 HF 数据的核查也暴露出 2 选 1 与 5–6 选 1 混合微平均会稀释难任务权重。
- **落地做法**：在我们的 Judge 报告模板中新增两项标准派生指标：① 面向多模态输入，强制输出 **单模交集率、单模并集上限（Oracle Union）与跨模态净融合率** $\text{FusionGain} = \text{Acc}(T+V) - \max(\text{Acc}(T), \text{Acc}(V))$，定量评估模型是否真正融合了互补信号；② 面向选项数异构的 MCQ 基准，除原始准确率外，同步报告**机会校正准确率（Chance-Corrected Accuracy）**：
  $$\text{Acc}_{\text{adj}} = \frac{\text{Acc} - \frac{1}{K}}{1 - \frac{1}{K}}$$
  并同时给出按维度等权的 Macro-Avg，避免二选一子任务主导榜单。
- **适用边界与避坑**：当部分弱模型准确率低于随机基线 $1/K$ 时，$\text{Acc}_{\text{adj}}$ 会出现负值，需在可视化和榜单排序说明中清晰标注其含义（代表系统性误导或格式解析失败）。

### 4.4 建立“去污染审计 + 渲染/预处理一致性校验”双保险防漂移体系
- **论文/一手锚点**：TSRBench 实施了 $K=20$ 位置 5-gram 泄漏检测（Table 7）以及 5 档视觉 PPI 消融（Figure 8），但开源仓不同模态脚本中混入了未对齐的 `[::4]` 序列降采样和不一致的文件命名。
- **落地做法**：在 Judge 验收外部基准或内部发版时，运行两套自动化体检：① **真实性与泄漏体检**：对新模型定期复测 n-gram 记忆命中率与“去序列仅看题干”的 Blind Baseline，拦截靠记忆或语言先验得分的泄漏题；② **预处理哈希锁定**：把文本格式化精度、降采样策略（严禁隐式降采样）、图像 DPI/尺寸/字体封装为带版本哈希的确定性预处理模块，确保同一测试集在 T、V、T+V 三个评测轨上接收严格等价的底层信息。
- **适用边界与避坑**：5-gram 续写检测对经过指令改写或数值扰动的“语义级污染”灵敏度有限，必须辅以实体匿名化、参数重采样动态生成以及 Blind Baseline 联合监控。

### 4.5 用“跨模型方差 + 分层抽样人工归因”把榜单分数转化为可执行诊断报告
- **论文/一手锚点**：TSRBench 通过跨 36 模型的方差分析区分蒸馏机会区与预训练瓶颈区，又用每任务 10 题、总计 150 错例的四级人工分类（Reasoning / Perception / Question Understanding / Domain Knowledge）确认低分源自真实推理/感知缺陷而非题干歧义。
- **落地做法**：在 Judge 评估新基准或验收新模型版本时，不要只吐出一张 Accuracy 表格，应自动产出“**子任务难度—方差分布图 + 尺度相关性 $\rho$ + 100–150 错题分层归因表**”。只要人工抽检中 `Question Understanding` 或真值争议错误占比超过 5%，就必须先触发基准自身的质量返修，而非仓促给模型下结论。
- **适用边界与避坑**：尺度相关性 $\rho$ 对样本模型族覆盖度敏感（如仅测 3–4 个同量级模型统计极不稳定），应至少覆盖 8–10 个跨数量级（1B–200B+）的同族开源模型再计算尺度斜率。

---

## 五、原始资料与溯源

- 原始收集表条目：[04-data-analysis-benchmark.md](../../Material-Collection/04-data-analysis-benchmark.md)（序号 4）
- 论文全文（arXiv HTML 完整一手核读，含正文与 Appendix A–G）：<https://arxiv.org/abs/2601.18744>
- 项目主页（一手核验）：<https://tsrbench.github.io/>
- 开源代码库（`evaluation/evaluate.py`、`inference/text_gpt/text_inference.py`、`inference/text_opensource/text_inference_opensource.py`、`inference/multimodal_gpt/evaluate_gpt_multimodal.py` 逐行源码级一手审计）：<https://github.com/tianyi-lab/TSRBench>
- 公开数据集（Hugging Face 全量 12 个 JSONL 文件结构、题量、选项数与字段完整性一手核查）：<https://huggingface.co/datasets/umd-zhou-lab/TSRBench>
