---
title: 'How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild'
short_name: TableAgent-Bench
year: 2026
authors: Jingwang Huang, Jie Zhang, Haoyang Zeng, Changzai Pan, Xianjie Wu, Guanting Dong, Jiaheng Liu, Wei Zhang, Mingyu Zheng, Chunxiao Liu, Kaiwen Wei, Jiang Zhong, Jian Yang (Chongqing University, China Telecom AI, Beihang University, Renmin University of China, Nanjing University, IIE CAS)
tags:
- Rubric 设计
- Judge 校准与对齐
- 性能与抗饱和指标
category: 05-table-qa-benchmark
one_liner: ICML 2026 表格评测框架 TAEF，以 4 维 9 指标、三模型投票裁判与源码级审计诊断长程轨迹。
links:
  paper: https://proceedings.mlr.press/v306/huang26cf.html
  code: https://github.com/201983290498/TableAgentBench
  site: https://201983290498.github.io/TableAgentBench/
---

# How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild

[English](./tableagent-bench.md) | **中文**

> **核心提要**：在开放多表、多轮交互的真实工业表格问答（TableQA）场景中，仅依赖“终态精确匹配”或 ROUGE/BLEU 等字面重叠指标，既无法评判夹杂数值推导与趋势结论的开放式回答，更无法把“找错表”“代码报错耗尽步数”“中途推错连锁崩塌”等过程失效从黑盒总分中剥离。发表于 **ICML 2026（PMLR Vol. 306）** 的 **TableAgent-Bench**（2,275 张中英工业表、1,310 组多轮对话、5,617 个子问题）同步推出了自动化过程-结果联合评测框架 **TAEF（Table-centric Agent Evaluation Framework）**。TAEF 围绕**工具调用、表格定位、子问题回答质量与轨迹级可靠性**四大维度构建了 **9 项互补指标**（$R_{\text{success}}$、TRR、TRP、IC、CQ、$\text{Avg@3}_{\text{sub}}$、Avg@3、$T_{\text{total}}$、CR），其中 IC 与 CQ 由 **GPT-5 + Qwen-Max + DeepSeek-V3.2 三模型裁判团多数投票**裁决，并在 100 条抽样轨迹上达到 **Cohen's $\kappa=0.851$** 的人机一致性。25 个模型的评测结果显示：头部模型完成率（CR）高达 **95%–100%**，但信息覆盖率（IC）最高仅 **53.40%**、轨迹全轮严格通过率（Avg@3）被锁死在 **5.00%**。结合对其开源评估仓 `TableAgentBench` 的源码级深度审计，我们还系统梳理出固定绝对误差容差（$\le 0.1$）、表源 LLM 模糊匹配、OpenAI 工具格式解析空洞、CQ 提示词漂移以及进程内 `exec()` 隔离边界等 6 项一线评测工程教训。

---

## 1. 评测问题定义：为什么传统 TableQA 判分器在多轮 Agent 场景彻底失效？

传统 TableQA 基准（如 WTQ、TabFact、TAT-QA）默认单轮静态输入与短文本/单数值输出，因此靠字符串 Exact Match 或单一规则脚本即可判分。然而当任务升级为 TableAgent-Bench 中的真实工业多轮分析（平均每目录 4.15 张表、每对话 4.29 轮、6 种跨轮依赖拓扑）时，评测端立刻面临三重结构性难题：

1. **确定性与开放性混杂**：单个子问题的参考答案往往同时包含精确统计数值（如“每公里造价 41,459 万元，占比 10.89%”）、条件判断（如“数据缺失无法计算周转率”）与定性趋势结论，字面重叠指标（ROUGE-L / BLEU）完全失真；
2. **过程黑盒掩盖真实短板**：若只给最终答案打一个 0/1 分，无法区分 Agent 是靠参数记忆“蒙对”、在找表阶段漏掉关键 Sheet、还是因表格合并单元格导致 Python 代码反复 `KeyError` 而超时早停；
3. **刷分对冲（Hedging）与“全表倾倒（Table Dump）”**：如果裁判只按信息召回率（Information Coverage）给分，模型极易通过枚举多种相互矛盾的猜测（“可能是 A，也可能是 B”）或把整张 CSV 原样贴进回答里来骗取高覆盖分。

TAEF 的解法是将完整多轮交互日志（含用户提问、Agent 思考、工具调用参数与回执、最终 JSON 回答及 `data_source`）全部落盘，交由一套**“确定性轨迹解析 + 结构化得分点裁判 + 无参考内容质量防作弊裁判 + 表源依赖核验”**四管齐下的模块化评估流水线进行精细诊断。

---

## 2. TAEF 四维九指标评测体系与裁判流水线

结合论文 §4.2、Appendix D.3 与开源 `src/evaluation/`（`trace_analysis.py`、`base_metric.py`、`evaluation_judge.py`、`batch_evaluator.py`），TAEF 的端到端判分流水线如下：

```text
多轮轨迹 JSON (conversation_trace, metadata)  +  标注真值 (samples.json: checkout_list)
         │
         ▼
[Step 1: 轨迹解析与强制轮次对齐 (trace_analysis.py)]
  ├─ 自动探测格式: OpenAI Function-Call 格式 (tool_calls / role="tool") vs Legacy XML 标签格式
  ├─ 提取每轮 (query, tool_call_turns, answer, data_source)
  └─ 按 checkout_list 强制对齐: 若因耗尽 70 步未回答后续子问题 ──▶ 标记 is_missing = True
         │
         ├──▶ [维度 1: 工具调用 (ToolMetric, 确定性)]
         │      • R_success = N_success / N_total (全任务工具无报错执行成功率)
         │      • 附加源码指标: total_tokens, tool_parallelism (平均每轮并行工具数)
         │
         ├──▶ [维度 2: 表格定位 (TableDependMetric)]
         │      • 比对 Agent 自报 data_source (P) vs 人工核验 related_tables (G)
         │      • TRR = |P ∩ G| / |G| (表召回率), TRP = |P ∩ G| / |P| (表精确率)
         │
         ├──▶ [维度 3: 子问题质量 (AccuracyMetric + QualityMetric, 3-LLM 投票裁判)]
         │      • IC (Information Coverage): 命中得分点数 C / 总得分点数 N
         │      • CQ (Content Quality, 无参考 1–5+1–5): 回答内部一致性 + 任务无关冗余度
         │
         └──▶ [维度 4: 轨迹级汇总 (BatchEvaluator, Strict vs Non-Strict)]
                • Avg@3_sub: 子问题级严格全覆盖率 (coverage_ratio >= 1.0, 3 次运行均值)
                • Avg@3:     轨迹级严格全对率 (对话内所有子问题均满足 coverage_ratio >= 1.0)
                • T_total:   轨迹总工具调用步数  |  CR = N_complete / N_task (70 步内完成率)
```

### 2.1 四大维度九项指标的数学定义

1. **工具调用可靠性（Tool Calling）**：衡量全任务执行稳定性，定义为：
   $$R_{\text{success}} = \frac{N_{\text{success}}}{N_{\text{total}}}$$
   其中 $N_{\text{success}}$ 为无运行时报错成功执行的工具调用次数，$N_{\text{total}}$ 为总调用尝试次数。
2. **表格定位能力（Table Localization）**：设 $G$ 为人工核验的该步必需真值表集合，$P$ 为模型检索并使用的表集合，则表相关精确率（TRP）与表相关召回率（TRR）定义为：
   $$\text{TRP} = \frac{|P \cap G|}{|P|}, \qquad \text{TRR} = \frac{|P \cap G|}{|G|}$$
   论文将 **TRR** 与 **IC** 并列为最核心诊断指标——高 TRR 是下游分析不缺数的前提。
3. **子问题回答质量（Sub-question Response Quality）**：
   - **信息覆盖率（IC）**：专家在阶段三质检时，将每条标准答案拆解为原子级 **Scoring Points**（数值、条件、趋势、结论，公开集中均 3.69 条/子问题）。裁判逐条判定是否被完整覆盖，计算 $\text{IC} = C / N$；
   - **内容质量（CQ，论文 Appendix D.3）**：专为反制“枚举对冲”与“整表倾倒”设计的**无参考（Reference-Free）双维度 5 分制 Rubric**（两项合计最高 10 分，直接对应 Table 4 中最高 6.79 分的量纲）：
     - **Answer-Internal Consistency（1–5 分）**：忽略事实真假，专查回答自身逻辑是否自洽——若分析写“销量上涨”而结论写“销量下降”记 1/5；若回避承诺、枚举多种可能（“可能是 A 也可能是 B”）以骗取 IC 记 3/5；严密一致记 5/5；
     - **Task-Irrelevant Redundancy（1–5 分）**：细分**数据冗余（Data Redundancy）**与**意图冗余（Intent Redundancy）**——直接把源表整张倾倒输出或完全跑题长篇大论记 1/5；附带无关列或轻度过度延伸记 3/5；精准紧扣核心问题记 5/5。
   - **多裁判多数投票与人机校准**：IC 与 CQ 在论文主实验中由 **GPT-5、Qwen-Max、DeepSeek-V3.2 三模型裁判团**经多数投票裁决（`temperature = 0`）。为验证可信度，3 名人工标注员在随机抽取的 **100 条完整轨迹**上对 IC、CQ 与 Avg@3 做盲评核验，自动化评测与人工评分的 **Cohen's $\kappa = 0.851$**（数据构建阶段的人机标注一致率为 $\kappa = 0.873$）。
4. **轨迹级指标（Trajectory-Level Metrics）**：
   - **解质量（$\text{Avg@}k$ 与 $\text{Avg@}k_{\text{sub}}$）**：受 VitaBench 启发，重复 $k=3$ 次评测取平均。在 `batch_evaluator.py` 中，单轮子问题仅当 `coverage_ratio >= 1.0`（即全部得分点 100% 覆盖）才判通过（记为 $\text{Avg@3}_{\text{sub}}$）；整条多轮对话**必须每一轮子问题全部满足 `coverage_ratio >= 1.0`** 才算轨迹通过（记为 $\text{Avg@3}$）。因此 IC 奖励局部进展，而 Avg@3 刻画工业交付所需的“零容错端到端可靠性”；
   - **效率（$T_{\text{total}}$）与流程完成率（CR）**：$T_{\text{total}}$ 记录整条轨迹平均工具调用总步数；$\text{CR} = N_{\text{complete}} / N_{\text{task}}$ 统计在 $S_{\max}=70$ 步预算内完整答完所有子问题的任务占比。对于提前撞上 70 步上限而缺失的后续子问题，`BatchEvaluator` 同时计算 **Strict（缺失轮次计 0 分并纳入分母）** 与 **Non-Strict（忽略缺失轮次）** 两组 Micro/Macro 均值，防止截断样本人为拔高分数。

### 2.2 真实子问题判分链路拆解（`samples.json` 一手样例）

以公开仓库 `dataset/samples.json` 第 0 条 Tree 拓扑样本的 Turn 3（工程成本维度对比）为例，可直观看到 TAEF 如何在单轮内串联四项裁判判定：

- **用户子问题**：对比凤鸣大道一期与皖江路两个项目的分项工程每公里造价，计算桥梁工程的成本占比，并指出哪个项目的桥梁成本绝对值和占比更高。
- **人工核验真值表（`related_tables`）**：`["生产制造 表格 (609)_Sheet62.csv"]`
- **人工标注得分点（`score_points`，共 $N=3$ 条）**：
  1. 凤鸣大道一期桥梁分项每公里造价为 `41459` 万元/公里，皖江路为 `17591.83` 万元/公里；
  2. 凤鸣大道一期桥梁分项每公里造价显著高于皖江路项目；
  3. 凤鸣大道一期是更突出的关键成本控制点，其桥梁工程成本占比为 `10.89%`，皖江路为 `5.65%`，凤鸣大道一期占比更高。
- **联合判分机制**：
  - `SCORE_POINTS_ACC_JUDGE` 逐条校验上述 3 项（每条要求条内**全部子信息**同时满足才算命中，如第 3 条漏掉 `5.65%` 则整条记未命中，$\text{IC}$ 降至 `2/3 = 0.667`，同时触发 `Avg@3_sub = 0` 且**整条 5 轮对话的 `Avg@3` 直接归零**）；
  - `CQ` 裁判则脱离真值检查回答内部是否存在前后矛盾（如前文算占比 10.89% 后文却称皖江路更高）或把整张工程预算明细表倾倒进回复里；
  - `TableDependMetric` 利用 LLM 模糊匹配规则核验 Agent 自报的 `data_source`（即便 Agent 上报的是母文件 `生产制造 表格 (609).xlsx` 或清洗后的 `_Sheet62_merged.csv`，按规则 2–4 均计入命中，得 $\text{TRR} = 1.0$）。

---

## 3. 开源评测代码与论文协议的一手差异审计（Code-vs-Paper Verification）

直接审查 GitHub 仓 `TableAgentBench` 的核心评测源码，揭示了 6 项在论文正文中难以察觉、却对 Judge 工程实践至关重要的真实实现细节与潜在漏洞：

| 审计项 | 源码文件定位 | 一手核验发现 | 对评测效度与公平性的影响 |
| :--- | :--- | :--- | :--- |
| **1. IC 固定绝对容差 $\le 0.1$** | `AgentEvalPrompt.py` (`SCORE_POINTS_ACC_JUDGE`) | 数值覆盖规则硬编码为**绝对误差 $\le 0.1$**（非相对百分比容差），且 Prompt 示例 JSON 中漏写 `"reasoning"` 后的逗号并在末行多留了尾随逗号 | 对小数指标（如占比 `0.05` vs `0.14`）过于宽松，对亿级/万级财务数值（如 `41459` vs `41459.2`）又过于严苛；示例非法 JSON 可能诱发弱裁判解析报错（报错直接回退 0 分） |
| **2. 表定位依赖 LLM 模糊对齐 + 自报字段** | `base_metric.py` (`TableDependMetric`) & `TABLE_COVERAGE_EVAL_PROMPT` | 因 Agent 会执行 `.xlsx` 转 `.csv`、拆 Sheet、合表头产生 `_merged`/`_split`/`_partN` 衍生文件名，TRR/TRP 并非纯字符串交集，而是由 LLM 按 4 条规则（Exact/Variant/Sheet/Inclusion）比对 Agent 终态 JSON 自报的 `data_source` 与真值 `related_tables` | 巧妙解决了中间文件改名导致精确匹配失灵的问题，但仅核验**模型口头自报的 `data_source`**而非沙箱真实文件读取日志——若模型漏写或幻觉伪造文件名会扭曲 TRR/TRP；所幸 `batch_evaluator.py` 额外内置了 **`High Accuracy, Low Table Recall`（`cov>=1.0 & recall<1.0`）异常诊断清单**用于抓出“没找对表却答对”的可疑样本 |
| **3. CQ 提示词与裁判团配置漂移** | `AgentEvalPrompt.py` (`ANSWER_LLM_JUDGE`) & `evaluate.py` | 论文 Appendix D.3 是**无参考 2 维**（一致性 + 冗余度，共 10 分）+ **3 模型多数投票**；开源仓则是**带真值参考 3 维**（Richness / Redundancy / Contradiction，各 1–5 分）且 `evaluate.py` 默认单裁判（`eval_config_key`） | 外部研究者直接跑开源脚本无法 1:1 复现论文 Table 4 的 CQ 量纲与 3-Judge 抗偏置效果，且 `ANSWER_LLM_JUDGE` 依赖 `answer` 字段而公开 `samples.json` 中 379 条样本几乎只给了 `score_points` |
| **4. OpenAI 格式工具成功率判定空洞** | `trace_analysis.py` L263–275 (`_parse_openai_format`) | Legacy 标签格式会检查 `'[SUCCESS]' in result`；但在 OpenAI `role="tool"` 分支中，代码虽写了 `if 'Error' in content or 'Exception' in content: pass`，却紧接着**将 `item.success` 无条件写死为 `'success'`** | 直接用当前开源版评估 OpenAI Function-Call 轨迹会导致 $R_{\text{success}}$ 虚报为 100%，与论文 Table 4 中精确记录的 22.17%–94.57% 成功率明显存在代码同步落差 |
| **5. `UserAgent` 确定性回放** | `user_agent.py` L70–83 | 注释掉了 LLM 动态追问调用，改为直接原样返回 `current_item['info_item']` | 消除了用户模拟器的随机漂移，确保跨模型绝对公平；但与数据集中 V2“制造条件省略、逼迫 Agent 反问澄清”的设计意图冲突 |
| **6. 沙箱隔离边界较弱** | `code_generator.py` & `cmd_executor.py` | `PythonCodeExecutor` 直接在 Worker 进程内调用 `exec(code, exec_globals)` 且参数里的 `timeout=30` **并未实际强制中断执行**；`CmdExecutor` 使用 `shell=True` + 18 条正则黑名单 | 面对恶意指令、死循环代码或越权读取 `/tmp` 之外的评测文件（如 `samples.json` 真值）缺少容器/OS 级硬隔离，仅靠 System Prompt 软约束防作弊 |

---

## 4. 25 模型评测诊断洞察与失败模式剖析

论文 Table 4 在统一 32K 上下文、70 步上限、$T=0$ 重复 3 次条件下评测了 25 个 Thinking / Non-Thinking 模型，下表精选代表性梯队全指标数据：

| 模型（模式） | IC (%) $\uparrow$ | $\text{Avg@3}_{\text{sub}}$ (%) $\uparrow$ | CQ $\uparrow$ | Avg@3 (%) $\uparrow$ | CR (%) $\uparrow$ | $T_{\text{total}}$ $\downarrow$ | TRR / TRP (%) $\uparrow$ | $R_{\text{success}}$ (%) $\uparrow$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini-3-Pro-Preview** *(Think)* | **53.40** | **28.25** | **6.79** | **5.00** | 100.00 | 16.37 | **85.30** / **89.10** | **94.57** |
| **Claude-Haiku-4-5** *(Think)* | 51.10 | 24.38 | 5.57 | 0.00 | 97.50 | 36.62 | 76.50 / 74.50 | 94.24 |
| **GPT-5** *(Think)* | 50.20 | 24.29 | 6.23 | **5.00** | 100.00 | **16.23** | 83.80 / 82.10 | 90.77 |
| **GLM-4.7** *(Think)* | 47.40 | 26.11 | 5.75 | 4.68 | 98.12 | 28.68 | 81.80 / 83.50 | 83.60 |
| **DeepSeek-V3.2-Thinking** *(Think)* | 46.80 | 27.12 | 6.42 | 0.00 | 100.00 | 35.25 | 74.80 / 74.60 | 89.86 |
| **Kimi-K2-Thinking** *(Think)* | 45.50 | 25.42 | 5.91 | **5.00** | 100.00 | 22.15 | 82.90 / 79.80 | 88.86 |
| **Claude-Haiku-4-5** *(Non-Think)* | 41.00 | 22.60 | 5.31 | 0.00 | 80.00 | 40.20 | 72.20 / 73.00 | 43.72 |
| **DeepSeek-V3.2** *(Non-Think)* | 27.50 | 18.64 | 6.50 | 0.00 | 100.00 | 22.29 | 34.40 / 32.30 | 91.54 |
| **Qwen3-14B** *(Think / Non-Think)* | 5.15 / 3.30 | 1.61 / 0.87 | 1.71 / 1.39 | 0.00 / 0.00 | 83.9 / 92.5 | 39.5 / 44.0 | 52.9 / 44.4 (TRR) | 22.17 / 80.50 |

结合 Table 5/6 与 Figures 5–9，上述指标矩阵揭示了极具评测设计价值的四层规律：

| 诊断现象 | 核心实证数据（Table 4 / Table 6 / Figures 5–6） | 评测归因与判分意义 |
| :--- | :--- | :--- |
| **1. “高完成、中覆盖、极低全对”的三阶断崖** | Gemini-3-Pro：CR **100%** $\to$ IC **53.40%** $\to$ $\text{Avg@3}_{\text{sub}}$ **28.25%** $\to$ Avg@3 **5.00%**；DeepSeek-V3.2-Thinking：CR **100%**、$\text{Avg@3}_{\text{sub}}$ **27.12%**，但轨迹级 Avg@3 归零（**0.00%**） | 多轮严格全对率随轮次呈指数衰减（$0.28^{4.29} \approx 0.4\%$，因难题相关性才维持在 5%）；**单看 CR 或 IC 会严重高估 Agent 生产可用性**，必须与 Avg@k 联立汇报 |
| **2. Thinking 模式对表定位与全局意图的拉升** | 论文正文报告 Kimi-K2-Thinking 较非思考版本提升 **+12.1% IC**（Table 4 所列非思考对照 Kimi-K2-0905-Preview 为 35.70%，Thinking 版为 45.50%，绝对差 +9.80 pp）；DeepSeek-V3.2 开启 Thinking 后 **TRR 从 34.40% 暴涨至 74.80%**、IC 从 27.50% 升至 46.80%；Claude-Haiku-4-5 的 $R_{\text{success}}$ 从 43.72% 跃升至 94.24% | 推理链显著改善了对多轮工具回执的综合消化与跨表定位，而非思考模型易陷入局部工具输出或过早给残缺结论 |
| **3. 工具失败率驱动步数爆炸与超时截断** | Python 执行器占 **58.00%** 调用且报错率 **27.60%**；低 $R_{\text{success}}$ 模型如 Qwen3-14B-Thinking（22.17%）、Qwen3-8B-Thinking（38.38%）均消耗 40–63 步并频撞 70 步上限，CR 跌至 43%–84% | **局部调试近视（Myopic Debugging）**：Agent 把大量预算耗在反复修语法/列名错误上，修完后忘记重新核对用户原始约束 |
| **4. 100 条人工抽样轨迹的四类失效占比** | **表格理解错误 38%**（如无状态执行器反复触发 `NameError: all_data`）、**问题理解偏差 36%**（答非所问，如要求均时长却只答课程数）、**表格定位错误 21%**（误把两张收费站表 `pd.concat` 合并）、**多轮累积传播 5%**（第 1 轮误判 6 月利润下跌沿用至第 4 轮终局报告） | 证明**仅靠检索召回（TRR 达 85%+）远远不够**——真正决定终局成败的 74% 误差发生在“拿到表之后的复杂结构解析与多维意图精准覆盖” |

---

## 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 1. 构建“定位 + 覆盖 + 质量 + 严格全对”四联指标面板，并用 `High-IC & Low-TRR` 探针防“蒙对”
- **论文/一手锚点**：TAEF 通过 `TRR/TRP`（找表）+ `IC`（局部得分点覆盖）+ `CQ`（内部一致性与冗余惩罚）+ `Avg@3`（全轮零容错全对率）四联指标，精准揭穿了“CR 100% 但 Avg@3 仅 0%–5%”的虚假繁荣；源码 `batch_evaluator.py` 还内置了自动筛查 `coverage >= 1.0 and recall < 1.0` 的异常案例报告段。
- **落地做法**：在评测任何多步检索、多表分析或长程 Agent 基准时，严禁只汇报单一总分。统一输出四联诊断表：① 过程输入准确率（证据/表源 Recall & Precision）；② 细粒度原子得分点覆盖率（提供平滑梯度避免梯度消失）；③ 严格端到端 Pass/Avg@k（衡量真实可交付底线）；④ 自动化审计钩子，专门把**“得分高但证据召回低”**与**“证据全找齐但得分低”**两类反常轨迹自动导出供人工抽检，前者抓参数记忆/数据泄漏/自报漏写，后者定位真实推理短板。
- **适用边界与避坑**：当模型整体处于爬坡早期、轨迹级 Avg@k 普遍接近 0% 时，切勿仅靠 Avg@k 做模型排序（极易因 1–2 道题波动导致名次随机翻转），应以 IC 与 $\text{Avg@k}_{\text{sub}}$ 作为主梯度指标、Avg@k 作为抗饱和高阶标尺。

### 2. 把数值容差从“固定绝对值 $\le 0.1$”升级为“量纲感知混合容差”，并对 Judge Prompt 做语法与边界单测
- **论文/一手锚点**：源码 `SCORE_POINTS_ACC_JUDGE` 规定“数值绝对误差 $\le 0.1$ 即算覆盖”，面对百分比小数与亿级金额时量纲严重失真；且 Prompt 示例 JSON 存在缺逗号和尾随逗号两处语法错误，一旦解析失败即静默回退 `coverage_ratio = 0.0`。
- **落地做法**：
  1. 在表格/金融/科学计算类 Judge 规则中，统一改用**相对+绝对混合容差公式**（例如 $| \hat{y} - y | \le \max(\epsilon_{\text{abs}}, \epsilon_{\text{rel}} \cdot |y|)$，常用 $\epsilon_{\text{rel}}=1\%$ 或 $0.5\%$、$\epsilon_{\text{abs}}=10^{-3}$，同时显式规范百分比 `0.1089` 与 `10.89%`、单位换算“万元 vs 元”的等价判定）；
  2. 为所有 Judge Prompt 建立上线前 CI 单测：验证内置 JSON 示例能直接通过 `json.loads()`，并区分**“裁判解析失败（`JUDGE_PARSE_ERROR` 需重试或剔除分母）”**与**“被测模型答错（0 分）”**，绝不把裁判故障静默记成模型零分。
- **适用边界与避坑**：对于高精度会计核算、密码学或离散计数题（如“有多少家企业”），相对容差会放过差 1 家的错误，必须按得分点类型（离散计数/精确 ID vs 连续估算/浮点比率）分别标注容差级别。

### 3. 引入“无参考 CQ 裁判”根治枚举对冲与整表倾倒，同时锁死多裁判多数投票与代码-论文口径一致
- **论文/一手锚点**：论文 Appendix D.3 设计的无参考 CQ 裁判专门用 `Answer-Internal Consistency` 狙击“可能是 A 也可能是 B”的对冲刷分，用 `Task-Irrelevant Redundancy` 狙击“Table Dump（全表倾倒）”；并采用 GPT-5 + Qwen-Max + DeepSeek-V3.2 三模型多数投票压低单厂商偏置（人工抽检 $\kappa = 0.851$）。但开源仓却滞留在旧版 3 维单裁判脚本，造成复现口径分裂。
- **落地做法**：
  1. 凡采用“得分点召回率（IC）”的开放式问答基准，**必须配套一个独立的反刷分质量维度**（检查自相矛盾、模糊对冲、冗长倾倒），最好同时设置乘法门控或独立榜单列，防止模型靠写 3,000 字“全覆盖废话”刷爆 IC；
  2. 多裁判面板应跨厂商异构组合（如至少 3 家不同家族模型），并对开源评测脚本实施**版本哈希锁定 + 纸面/代码一致性审计**，确保公开仓库默认运行的 Prompt、模型列表与聚合公式和论文主表完全一致。
- **适用边界与避坑**：三模型裁判会让评测 API 成本翻 3 倍；工程落地可采用“日常迭代单轻量校准裁判 + 正式发榜三异构裁判全量投票 + 100 题人工盲审报告 $\kappa$”的成本分层策略。

### 4. 将“表源归因（TRR/TRP）”与“工具成功率（$R_{\text{success}}$）”从软自报升级为沙箱底层执行审计
- **论文/一手锚点**：开源实现中，`TableDependMetric` 仅核对 Agent 自己在 JSON 里填报的 `data_source` 字符串（用 LLM 做 4 规则模糊匹配）；`_parse_openai_format` 更在 OpenAI 工具分支里把 `item.success` 误写死为 `'success'`。
- **落地做法**：
  1. **工具成功率必须直接绑定执行器底层返回的结构化 `ToolResult.success` 布尔标志与进程退出码**，在轨迹落盘阶段就写入不可篡改的 `tool_exec_ok: true/false` 字段，绝不在事后靠解析自然语言日志猜成功与否；
  2. **表源定位采用“双轨核验”**：一方面保留 Agent 自报的 `data_source` 考核其溯源诚实度，另一方面在沙箱文件层记录真实被 `read`/`open`/工具访问过的物理表文件（并追踪 `xlsx -> csv -> merged` 的血缘映射表），用确定性血缘图替代纯 LLM 猜文件名，彻底封堵“偷读了表却漏报”或“压根没读却伪造表名”的评测失真。
- **适用边界与避坑**：追踪 `python_code_executor` 内实际打开的文件需通过 `sys.addaudithook` 或容器 `strace`/只读文件系统访问拦截实现，同时要排除单纯的 `ls`/`find` 目录遍历，只将发生实质内容读取的文件计入已用表集合 $P$。

### 5. 补齐容器级硬隔离与超时熔断，杜绝进程内 `exec()` 带来的评测安全与作弊隐患
- **论文/一手锚点**：源码审查发现 `PythonCodeExecutor` 直接在 Worker 进程内调用 `exec()` 且未实现 `timeout` 强制中断，`CmdExecutor` 依赖 `shell=True` + 18 条正则黑名单，仅靠 System Prompt 叮嘱“禁止操作 `/tmp` 之外的文件”。
- **落地做法**：任何允许被测 Agent 执行 Python 或 Shell 的评测框架，在用于外部模型提交或闭源模型排行榜时，必须将代码/命令执行迁入**无网络、只读挂表、强制 CPU/内存/Wall-Clock 超时熔断的独立容器或微虚拟机（如 Docker / gVisor / Firecracker）**，并确保 `samples.json` 真值文件与 API Key 绝对不存在于容器可见挂载路径及环境变量中；同时在报告中沿用 `BatchEvaluator` 的良性实践——显式并行披露 **Strict（含缺失步）** 与 **Non-Strict（剔除缺失步）** 两组统计与分母计数。
- **适用边界与避坑**：容器冷启动会拉高单任务延迟，可通过“预热容器池 + 按任务重置可写叠加层（OverlayFS）”在毫秒级恢复与强安全隔离之间取得平衡。

---

## 原始资料与溯源

- 原始调研汇总条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 3，TableAgent-Bench）
- 正式论文（ICML 2026，PMLR Vol. 306，pp. 48385–48418）：<https://proceedings.mlr.press/v306/huang26cf.html>（PDF：<https://raw.githubusercontent.com/mlresearch/v306/main/assets/huang26cf/huang26cf.pdf>）
- 官方开源代码与评测实现：<https://github.com/201983290498/TableAgentBench>
- 官方项目主页：<https://201983290498.github.io/TableAgentBench/>
- 核验范围：已逐页核验 PMLR 34 页完整 PDF（正文 + Tables 1–8 + Figures 1–10 + Appendices A–D），并逐行审计开源仓库 `evaluate.py`、`src/evaluation/base_metric.py`、`src/evaluation/batch_evaluator.py`、`src/evaluation/evaluation_judge.py`、`src/evaluation/trace_analysis.py`、`src/prompts/AgentEvalPrompt.py`、`src/agents/user_agent.py`、`src/tools/code_generator.py` 与 `src/tools/cmd_executor.py`。
