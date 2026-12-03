---
title: 'How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild'
short_name: TableAgent-Bench
year: 2026
authors: Jingwang Huang, Jie Zhang, Haoyang Zeng, Changzai Pan, Xianjie Wu, Guanting Dong, Jiaheng Liu, Wei Zhang, Mingyu Zheng, Chunxiao Liu, Kaiwen Wei, Jiang Zhong, Jian Yang (Chongqing University, China Telecom AI, Beihang University, Renmin University of China, Nanjing University, IIE CAS)
tags:
- 任务设计
- 自动造题闭环
- 沙箱与 Runtime
category: 05-table-qa-benchmark
one_liner: ICML 2026 多轮表格基准，以 6 拓扑 10 模板构造 2,275 表、1,310 对话及十工具沙箱。
links:
  paper: https://proceedings.mlr.press/v306/huang26cf.html
  code: https://github.com/201983290498/TableAgentBench
  site: https://201983290498.github.io/TableAgentBench/
---

# How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild

[English](./tableagent-bench.md) | **中文**

> **核心提要**：现有表格问答（TableQA）基准大多将任务抽象为“单轮、被动、已给定目标表”的自然语言理解问题，无法考察真实企业分析中**自主找表、结构解析、代码计算与多轮意图演进**的闭环能力。发表于 **ICML 2026（PMLR Vol. 306）** 的 **TableAgent-Bench** 将 TableQA 重构为开放文件系统中的主动多轮 Agent 交互基准：依托 **2,275 张真实工业表格**（中文 1,549 张、英文 726 张，横跨 6 大领域 28 个子领域、按场景级目录组织，平均每目录 4.15 张表），采用**“10 类分析任务模板 $\times$ 6 类有向依赖拓扑结构”**的拓扑感知合成流水线，经三阶段 LLM 骨架生成、三套口语化/指代省略改写与两阶段质检（自动化初筛 + 25 名双语专家人工复核与得分点标注，Cohen's $\kappa=0.873$），产出 **1,310 组多轮对话、5,617 个子问题**（平均 4.29 轮）。论文同步开源了 **TAEF（Table-centric Agent Evaluation Framework）** 沙箱与 **10 类专用工具**（检索/解析/代码执行）。在 25 个前沿模型的统一评测中，即便榜首 **Gemini-3-Pro-Preview** 的信息覆盖率（IC）也仅 **53.40%**、端到端严格轨迹全对率（Avg@3）更是低至 **5.00%**，暴露出长程多表 Agent 在结构理解、意图覆盖与跨轮状态维护上的巨大鸿沟。

---

## 1. 研究动机与范式迁移：从被动单轮 TableQA 到主动多轮 Agent 交互

从早期的 WikiTableQuestions、TabFact，到垂直领域数据集 TAT-QA、FinQA、AIT-QA，再到近期强调复杂层次结构或多表关联的 HiTab、TableBench、[MiMoTable](./mimotable.zh.md)、RealHiTBench、MMTU 与 T2R-Bench，表格理解基准虽持续向工业真实感演进，却始终停留在**单轮静态问答（Single-Turn Passive NLU）**范式下。论文 Table 1 系统对比了 12 个包含工业表格的代表性基准，指出两大尚未攻克的建设瓶颈：

1. **基准构建瓶颈（Benchmarking Challenge）**：真实 BI 与企业数据分析极少是一问一答的孤立查询，而是由全局分析目标驱动的**多轮意图演进**——后一轮追问常依赖前一轮筛出的实体、横向分支对比、跨分支回跳或推翻初始假设。同时，分析师面对的是包含数十乃至上百个异构文件的原始目录，而非已被评测方手工挑好的单张干净表格。
2. **基础设施与环境瓶颈（Infrastructure Challenge）**：现有电子表格 Agent（如 SheetCopilot、SheetAgent、SheetBrain 等）普遍缺少**文件系统级自主找表能力**，也难以在 32K+ 上下文与数十步工具调用的长程轨迹中稳定处理非标准合并单元格、多 Sheet Excel 及交错子表。论文明确记录，正因现有专用表格 Agent 无法从目录树自主检索表格并支撑长序列多轮工具链，基线实验不得不将其排除在外，转而统一构建基于通用 Function Calling 的 TAEF 评测沙箱。

---

## 2. 三阶段数据与拓扑感知多轮对话构造流水线

TableAgent-Bench 的核心构造思想是把“多表数据组织”“全局分析任务”“跨轮逻辑依赖”与“真值得分点”拆解为可规模化、可审计的三阶段闭环：

```text
[Stage 1: 工业多表收集与场景目录建库]
  ├─ 来源: 公开数据平台 (World Bank/国家统计局/Kaggle/京沪开放数据/data.gov/CSRC/CAAM)
  │        + 公开表格库 (MiMoTable, WikiTQ) + 商用采购行业报表 + 脱敏企业应用表
  ├─ 组织: 保留自然物理/语义边界的「场景级文件夹」(平均 4.15 表/目录, 避免随机拼凑无关表)
  └─ 清洗: 人工覆盖度预筛 + 自动滤除稀疏/弱结构/噪声表 + 合规敏感信息脱敏
           ──▶ 2,275 张工业表 (中文 1,549 + 英文 726 | 6 大领域 / 28 子领域)
                                    │
                                    ▼
[Stage 2: 拓扑感知对话合成 (Task × Topology)]
  ├─ Step A: 10 类分析任务模板随机采样 (对比/趋势/分布/归因/诊断/排序/聚合/相关/预测/综合报告)
  ├─ Step B: 6 类有向依赖拓扑匹配 (Chain / Tree / Fork-Join / Star / Loop-back / Mesh)
  ├─ Step C: 三阶段多模型骨架生成 (DeepSeek-V3.2 / GPT-5.2 / Gemini-3-Pro, 每组 2–6 轮)
  │           Stage 1 规划 task + checkout_list + Mermaid 拓扑图
  │           Stage 2 压缩至 2–6 轮、升级复合指标/跨表推理难度
  │           Stage 3 复核答案、绑定每步 related_table、补齐全局 conclusion
  └─ Step D: 三套话术增强 Prompt (V1 冗余中间指标压缩 / V2 故意省略关键条件 / V3 极简人设+指代省略)
                                    │
                                    ▼
[Stage 3: 两阶段质量控制与得分点标注]
  ├─ Auto-Eval (DeepSeek-V3.2):
  │    • 子问题级: table_dependency 合理性 + type_difficulty (0–3 级) + answer correctness
  │    • 全局任务级: total_difficulty (多表题占比) + task_coverage (是否覆盖全局目标)
  └─ Human Review (25 名双语数据分析师, 8h/天, \$40/天, 培训+实操考核上岗):
       • 4 维人工审计修订 + 关键数值/逻辑/趋势「Scoring Points」结构化标注 (人机 κ = 0.873)
           ──▶ 1,310 组多轮对话 / 5,617 子问题 (平均 4.29 轮)
```

### 2.1 场景级多表目录与领域分布

区别于随机将几张无关表格凑成“伪多表”的做法，TableAgent-Bench 严格按原始数据的自然语义边界建文件夹（例如同一企业的多 Sheet 财务报表、同一统计局专题项目下的多份年报、同一主题行业报告）。文件夹在运行时只向 Agent 提供**弱结构先验**，并不告知哪几张表真正有用；最终用于定位评测的 `related_tables` 均由人工逐题核验。

全库 **2,275 张表**（含 `.xlsx`、`.xls`、`.csv`）覆盖 6 大领域、28 个子领域（Figure 3b 与 Table 8）：**工程科学（31.9%）**、**社会政策与公共管理（23.1%）**、**商业运营（18.6%）**、**金融服务（11.0%）**、**消费生活（8.1%）**与**宏观经济统计（7.3%）**，有效避免了金融/维基百科单一领域的分布偏置。值得一提的是，Table 7 显示该库复用了 [MiMoTable](./mimotable.zh.md) 与 WikiTQ 作为公开表源之一，并将其置于更复杂的多表目录与多轮对话框架中二次升维。

### 2.2 10 类任务模板 $\times$ 6 类有向拓扑结构的强耦合设计

为了避免多轮对话退化为“几道毫无关联的单轮题硬拼”，作者引入全局 `Task` 约束整体业务目标，并定义了 6 种刻画子问题间信息流的有向依赖图（Appendix C.4）：

| 拓扑类型 | 数据集占比 | 依赖结构定义与典型流向 | 强关联任务类型（$\text{Lift} > 1.2$） |
| :--- | :---: | :--- | :--- |
| **Tree（树形展开）** | **32.88%** | 根节点先查宏观全貌，再沿多条独立子链逐层下钻（$A \to B, A \to C, B \to D, C \to F$） | 泛用性最强，覆盖多种复合分析 |
| **Fork-Join（平行+合并）** | **27.63%** | 多维度并行独立取数，末尾汇聚成综合决策结论（$A \to D, B \to D, C \to D$） | 综合报告、多实体对比决策 |
| **Chain（链式递进）** | **24.58%** | 严格线性递进，每轮过滤结果作为下轮输入（$A \to B \to C \to D$） | 趋势分析、因果归因、相关性分析 |
| **Mesh（网状回跳）** | **~7.0%** | 多分支展开后跨路径自由回跳引用历史分支结果（$E \dashrightarrow C$） | 对比分析（$\text{Lift} = 1.51$） |
| **Star（星型一对多）** | **~5.8%** | 围绕单一中心实体并行查询多个正交属性且不再下钻（$A \to B, C, D$） | 分布分析（$\text{Lift} = 3.47$） |
| **Loop-back（循环回填）** | **<1%** | 主链推进中临时回溯修订初始假设或参数后再继续（$D \dashrightarrow A \to E$） | 几乎专属于对比分析（$\text{Lift} = 2.22$） |
| **Hybrid / Mixed（混合）** | **1.86%** | 多种局部拓扑的复合组合 | 分布分析（$\text{Lift} = 3.58$） |

作者并非把 10 类任务模板与 6 类拓扑做均匀笛卡尔积，而是通过关联度指标 **Lift** 量化两者的自然匹配强度（Appendix C.6）：

$$\text{Lift}(T, \tau) = \frac{P(\tau \mid T)}{P(\tau)} = \frac{N_{T,\tau} / N_T}{N_\tau / N}$$

其中 $N = 1{,}310$，仅保留 $\text{Lift} > 1.2$ 的强语义耦合组合进行可视化与规律总结；在 10 类任务模板中，**对比分析（266 次）**、**综合报告（114 次）**与**趋势分析（83 次）**位列前三。此外，在相同表集上并行调度 **DeepSeek-V3.2、GPT-5.2、Gemini-3-Pro** 三个异构生成器，搭配不同任务模板与拓扑产生冗余候选池，供后续筛选留优。

### 2.3 三套话术增强与两阶段质检（含开源样本实证审计）

为贴近真实人类的自然追问习惯，Stage 2 末端设计了三套独立的话术增强 Prompt（Appendix C.8）：
- **V1（指标精简与复合化）**：删除可隐式推导的冗余中间指标（如只问“出口占比”而不再显式提示先算产量和出口量），并将多项分散指标合并为等价复合指标；
- **V2（故意省略关键约束）**：随机抽取 1–2 个子问题故意删去时间、地区或型号等限定条件（如将“2023 Q1 利润率”改为“利润率是多少？”），但真值仍保留完整条件下的答案，意在测试 Agent 能否主动向用户发起澄清追问；
- **V3（极简人设 + 指代省略）**：扮演言简意赅的分析师，大量注入代词指代（“它”“前者”）与主语省略，强迫 Agent 依赖历史上下文消歧。

在 Stage 3 中，DeepSeek-V3.2 先按 0–3 四级难度（0=简单查询、1=过滤/排序/聚合或常规多表、2=派生指标/计算推理、3=跨多表复合指标推理）剔除过易或依赖不合理的样本；随后 **25 名具备 $\ge$1 年数据分析经验的双语标注员**（本科及以上、雅思 6.0 / CET-6，日薪 \$40，经培训与实操考试后上岗，由资深成员终审）从表路径准确性、任务一致性、拓扑清晰度与事实正确性 4 个维度修订，并提炼出结构化的 **Scoring Points（得分点清单）**，与自动化评估的 Cohen's $\kappa$ 达 **0.873**。

**一手核验开源仓 `dataset/samples.json` 与 `dataset/tables/` 的实证发现**：目前仓库仅开放部分样本，共 **379 组对话 / 1,595 个子问题**（中文 356 组、英文 23 组；平均 4.21 轮、范围 2–6 轮），配套 **251 个目录、814 个表文件**（383 `.csv` + 243 `.xlsx` + 188 `.xls`）。每条样本包含 `file_path`、`task`、`design`（含 `type` 与 `checkout_list`）、`express_type`（`enhance` 147 / `normal` 142 / `augment` 90）与 `difficulty`（`hard` 202 / `easy` 177）；每个子问题平均标注 **3.69 个得分点**（0–18 个），且公开文件里几乎不再保留自由文本 `answer`（仅 1 条保留），直接以 `score_points` 数组作为真值载体。值得注意的是，实测公开 JSON 中 `design.type` 字段存在高达 **35 种未归一化的中英混杂写法**（如 `'Tree'`、`'树形展开（Tree）'`、`'树形展开 (Tree)'`、`'树形展开(Tree)'`、`'unknown'`、`'螺旋深入式'` 等），反映出 LLM 合成阶段未强制 Enum Schema 校验的典型数据卫生缺口。

---

## 3. TAEF 沙箱环境与十工具生态设计

TAEF（Table-centric Agent Evaluation Framework）将评测环境抽象为 **User（多轮提问者）— Table Agent（被测模型）— Sandbox Environment（表文件库 + ToolSet）** 三角架构。任务启动时，Agent **仅获得当前问题、历史对话与表数据库根目录路径**，没有任何预过滤表格列表或表摘要，必须完全自主完成探索、解析与计算。

### 3.1 环境隔离、上下文窗口与“无领域规则”系统提示

阅读开源实现 `evaluate.py`、`env_manager.py`、`context_manager.py` 与 `user_agent.py` 可还原 TAEF 的四项核心 Runtime 机制：
1. **符号链接临时工作区 + 快照回滚**：每个任务进程在 `/tmp/data/task_*` 创建 `tempfile.TemporaryDirectory`，通过 `link_files_recursively()` 递归建立原始表文件的符号链接避免全量拷贝开销；首轮启动时 `EnvManager.snapshot()` 记录初始文件集，会话结束后 `restore()` 删除 Agent 中途生成的中间 CSV 与空目录，保障多任务间零文件残留；
2. **主进程共享向量服务**：多进程并发评估时，由主进程独占加载 `Qwen3-Embedding-0.6B` 模型，各 Worker 子进程通过 `multiprocessing` 请求/响应队列远程调用嵌入服务，避免多 Worker 重复加载引发 GPU 显存爆炸；
3. **32K 滑动窗口 + 70 步硬上限**：主实验固定温度 $T=0$、$\text{top-p}=0.95$、随机种子 42、重复 3 次取均值；上下文上限设为 **32K tokens**（超限时滑动丢弃最早消息，并主动过滤孤立 `role="tool"` 消息防止 API 报错），同时把 `Current Question` 与 `Conversation History` 显式嵌入 System Prompt 防止原始用户意图被截断；总工具调用上限设为 $S_{\max}=70$ 步；
4. **“无领域规则”极简提示词与无状态代码执行器**：System Prompt（Appendix D.2）刻意摒弃传统表格 Agent 冗长的领域规则树，仅声明角色、**代码执行器无状态（不保留跨次变量）**、要求先思考再并行调工具、操作限定在工作目录绝对路径内，并约定终态固定输出 `{"answer": "...", "data_source": [...]}`。另外一手核查 `user_agent.py` 发现：尽管仓库内置了 `USER_Agent_PROMPT` 用于 LLM 拟人追问，但在实际执行代码（L70–83）中该 LLM 调用已被注释，改为**直接顺序回放 `checkout_list[idx]['info_item']`**——这一折中大幅提高了跨模型评测的可控性与复现性，但也意味着数据集中 V2“故意省略条件”增强题在当前脚本下无法触发真实多轮澄清交互。

### 3.2 三大类十工具设计及运行统计

模拟人类分析师“找表 $\to$ 拆表预处理 $\to$ 写代码分析”三步法，TAEF 集成了 10 个标准化工具（Table 3 与 Table 6）：

| 工具类别 | 工具名称 | 核心功能与底层实现要点 | 调用占比 | 均调用/轨迹 | 报错率 |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **代码执行（CE）** | `python_executor` | 预载 `pandas/numpy/math/re/datetime` 的无状态 Python `exec` 执行器 | **58.00%** | 17.93 | **27.60%** |
| | `cmd_executor` | 带高危正则黑名单（`rm -rf /`、`sudo` 等）的 Shell 命令执行器 | 6.57% | 2.48 | 1.06% |
| **表格检索（EM/SR）** | `table_selector` | `Qwen3-Embedding-0.6B` 编码表名 + 前 10 行表头 + 后 10 行表尾做向量找表 | 6.59% | 2.49 | 0.00% |
| | `semantic_row_retriever` | 逐行拼接列名向量化，支持派生指标/抽象概念的模糊行召回 | 5.55% | 2.10 | 0.00% |
| | `grep_search` | 基于正则表达式的精确关键词与指标跨文件检索（EM） | 5.31% | 2.01 | 0.87% |
| | `semantic_column_retriever` | 表名+列名向量检索，面向模糊字段定义定位 | 2.04% | 0.77 | 0.00% |
| **表格处理（TP）** | `table_reader` | 快速预览指定前 $N$ 行表内容 | 11.60% | 4.39 | 2.60% |
| | `xlsx_to_csv_converter` | 多 Sheet 拆分导出为 `{name}_{sheet}.csv` 并自动填充合并单元格 | 4.08% | 1.54 | 0.57% |
| | `header_merger` | 按指定 `header_rows` 向上/向左填充空值并用 `-` 拼接压平多层表头 | 2.55% | 0.96 | 0.00% |
| | `table_decomposer` | 内置 LLM（`complex_table_parser_v2.py`）先判 Type A（数据行含合并层级）或 Type B（多行表头），再重写为规范二维表 | 2.34% | 0.89 | 0.00% |

Table 6 揭示了一个极具启发性的运行特征：**检索与处理工具在整场多轮对话中通常只各调用 1–2 次**（跨轮上下文复用），而 **Python 执行器独占 58.00% 的全部调用且报错率高达 27.60%**——绝大部分工具失败并非参数填错，而是面对不规则表结构写出错误列名索引或类型转换代码，迫使 Agent 通过多轮迭代调试（平均 17.93 次/轨迹）逐步逼近正确分析代码。

---

## 4. 主实验结果、消融分析与失败模式

论文在 25 个开源/闭源及思考/非思考模型上运行完整评测（表 4 精选代表性结果，IC = 信息覆盖率，CQ = 内容质量满分 10，Avg@3 = 轨迹全轮全对率，CR = 70 步内完成率，TRR/TRP = 表定位召回/精确率，$R_{\text{success}}$ = 工具成功率）：

| 模型（模式） | IC (%) $\uparrow$ | $\text{Avg@3}_{\text{sub}}$ (%) $\uparrow$ | CQ $\uparrow$ | Avg@3 (%) $\uparrow$ | CR (%) $\uparrow$ | $T_{\text{total}}$ $\downarrow$ | TRR (%) $\uparrow$ | TRP (%) $\uparrow$ | $R_{\text{success}}$ (%) $\uparrow$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini-3-Pro-Preview** *(Thinking)* | **53.40** | **28.25** | **6.79** | **5.00** | 100.00 | 16.37 | **85.30** | **89.10** | **94.57** |
| **Claude-Haiku-4-5** *(Thinking)* | 51.10 | 24.38 | 5.57 | 0.00 | 97.50 | 36.62 | 76.50 | 74.50 | 94.24 |
| **GPT-5** *(Thinking)* | 50.20 | 24.29 | 6.23 | **5.00** | 100.00 | **16.23** | 83.80 | 82.10 | 90.77 |
| **GLM-4.7** *(Thinking)* | 47.40 | 26.11 | 5.75 | 4.68 | 98.12 | 28.68 | 81.80 | 83.50 | 83.60 |
| **DeepSeek-V3.2-Thinking** *(Thinking)* | 46.80 | 27.12 | 6.42 | 0.00 | 100.00 | 35.25 | 74.80 | 74.60 | 89.86 |
| **Kimi-K2-Thinking** *(Thinking)* | 45.50 | 25.42 | 5.91 | **5.00** | 100.00 | 22.15 | 82.90 | 79.80 | 88.86 |
| **Qwen3-235B-A22B-Thinking** *(Thinking)* | 36.50 | 17.80 | 6.12 | 1.25 | 100.00 | 18.05 | 68.85 | 75.90 | 82.56 |
| **Tongyi-DeepResearch-30B-A3B** *(Thinking)* | 15.50 | 13.03 | 2.75 | 0.00 | 45.66 | 61.13 | 36.50 | 20.30 | 88.20 |
| **Claude-Haiku-4-5** *(Non-Thinking)* | 41.00 | 22.60 | 5.31 | 0.00 | 80.00 | 40.20 | 72.20 | 73.00 | 43.72 |
| **Qwen3-Coder-Plus** *(Non-Thinking)* | 39.70 | 18.00 | 5.56 | 2.84 | 98.30 | 31.32 | 76.90 | 79.80 | 86.85 |
| **DeepSeek-V3.2** *(Non-Thinking)* | 27.50 | 18.64 | 6.50 | 0.00 | 100.00 | 22.29 | 34.40 | 32.30 | 91.54 |
| **Qwen3-32B / 14B / 8B** *(Thinking)* | 5.30 / 5.15 / 2.75 | 1.79 / 1.61 / 1.31 | 1.47–1.71 | 0.00 | 43–84 | 35–63 | 48–55 | 55–61 | 22–67 |

### 4.1 关键实验发现与工具/上下文消融

1. **端到端可靠性悬崖**：头部模型 CR 普遍达 95%–100%，却无一突破 **5.00% Avg@3**（子问题全对率 $\text{Avg@3}_{\text{sub}} \le 28.25\%$）。在平均 4.29 轮交互中，哪怕单步出现一次选表遗漏、计算偏差或状态丢失，就会让整条轨迹失效；32B 及以下中小模型全线溃败（IC 均低于 16%，连专训深度研究模型 Tongyi-DeepResearch-30B 也仅 15.50%）。
2. **工具组合消融的“强模型反噬”现象（Table 5）**：在 DeepSeek-V3.2、Mimo-V2-Flash、Claude-Haiku-4-5 上依次叠加 `CE -> +EM -> +SR -> +TP` 表明：
   - 接入检索工具（EM+SR）带来最大收益与效率提升，例如 Mimo-V2-Flash 的 TRR 从 67.30% 跃升至 79.40%、IC 从 37.50% 升至 45.00%、步数从 38.31 降至 29.90；
   - **但接入表处理工具（TP）出现分化**：对 DeepSeek-V3.2（IC $44.90\% \to 46.80\%$）和 Mimo-V2-Flash（$45.00\% \to 45.60\%$）均有正向增益，却令 **Claude-Haiku-4-5 反向下降**（IC $53.40\% \to 51.10\%$、$\text{Avg@3}_{\text{sub}}$ $28.25\% \to 24.38\%$、步数 $32.80 \to 36.62$、TRR $80.6\% \to 76.5\%$）。作者指出原因在于**功能冗余与中间文件污染**——强编码模型原本可直接用 Python 检查和清洗表格，调用 TP 生成大量中间 CSV 反而放大了候选文件名歧义。
3. **交互步数与上下文窗口的效率-效果权衡（Figure 5）**：固定 128K 上下文，步数从 40 $\to$ 70 $\to$ 100 时，CR 从 **81.0% $\to$ 96.4% $\to$ 98.8%**、IC 从 **44.0% $\to$ 49.4% $\to$ 50.3%**，70 步后边际收益骤减；而固定 70 步、将上下文从 32K 扩至 64K / 128K 时，IC 从 **45.6% $\to$ 47.5% $\to$ 49.4%**，且总工具调用步数 $T_{\text{total}}$ 反而从 **~32.9 降至 ~28.0 / ~27.6**——更长上下文避免了滑动窗口提前逐出已读表结构，减少了重复读表浪费。
4. **四类失败根因（100 条轨迹人工抽样，Figure 6 & Figures 8–9）**：**表格理解错误（38%）**（结构复杂导致代码反复报错，典型如在无状态执行器里跨步反复引用未定义变量 `all_data` 陷入 `NameError` 死循环）、**问题理解偏差（36%）**（漏答多视角需求或曲解专业指标，如问“各产品平均培训时长及分布”却答“课程数量统计”）、**表格定位错误（21%）**（深层目录/模糊文件名引发错选或误拼接两张口径不同的收费站表）以及**多轮累积传播错误（5%）**（首轮算错成本收入比却被后续轮次当成既定事实写入终局优化方案）。

**局限与边界**：当前任务聚焦文本主导的结构化读取、预处理与代码分析，尚未纳入视觉多模态电子表格（截图/图表/条件格式）以及写操作类任务（填表、校验、公式写入、样式排版）；此外 GitHub 目前仅公开 379 / 1,310 组样本，完整集尚待后续释放。

---

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 以“场景级自然目录 + 有向依赖拓扑图”替代孤立单表 QA，精准制造抗饱和难度
- **论文/一手锚点**：TableAgent-Bench 用自然语义边界的场景文件夹（平均 4.15 表/目录）+ 6 类依赖拓扑（Tree 32.88%、Fork-Join 27.63%、Chain 24.58% 等）与 Lift 强耦合任务模板，在 1,310 组对话上将顶级模型（Gemini-3-Pro、GPT-5）的 Avg@3 压制在 **5.00%**，彻底消除了传统单轮 TableQA 动辄 80%+ 的饱和困境。
- **落地做法**：在构建企业数据分析、深研检索或办公 Agent 基准时，避免把现成单表题简单堆砌成“多轮合集”；应先按真实业务场景沉淀多文件目录（保留干扰表与版本冗余表），再用显式 DAG 拓扑图生成跨轮依赖（尤其优先覆盖需要跨轮聚合的 `Fork-Join`、逐层钻取的 `Tree` 以及跨分支回跳的 `Mesh`），并在 Stage 2 强制加入“复合派生指标 + 跨表关联”升维改写。
- **适用边界与避坑**：拓扑步数宜控制在 **3–6 轮**，避免过度堆叠超过 7 轮导致早期微小口径歧义在下游指数级放大；且 `Loop-back` 与 `Mesh` 极易因模型合成幻觉产生自相矛盾的前提，必须配备强人工复核。

### 2. 合成数据中的“交互式话术增强（V2 省略条件）”必须与 Runtime User Simulator 对齐
- **论文/一手锚点**：Appendix C.8 的 `DATA AUGMENTATION PROMPT V2` 专门制造“省略年份/地区/型号等关键条件”的模糊子问题以逼迫 Agent 主动向用户追问澄清；但一手审查仓库 `src/agents/user_agent.py` 发现，正式评测时 LLM 驱动的 UserAgent 被注释掉，改成了固定顺序回放 `info_item`。
- **落地做法**：如果在造题管线中设计了“欠指定/歧义澄清类”任务，必须在需求立项时就同步决策评测 Runtime 形态——若评测采用**静态确定性回放**，应禁用 V2 条件省略改写，仅保留 V1（冗余压缩）与 V3（指代/主语省略，答案在历史上下文中仍唯一可解）；若确需评测澄清能力，则必须将 User Simulator 升级为持有隐藏槽位字典（Hidden Slot Ground Truth）的受控双角色对话协议，避免被测模型问了澄清却得不到有效回复而白白扣分。
- **适用边界与避坑**：动态 LLM User Simulator 会引入评测方差和额外 API 成本，通常建议将“明确多轮推理（确定性回放）”与“歧义澄清交互（可控槽位模拟器）”拆分为两个独立评测子集。

### 3. 分层设计 Agent 工具集，并警惕专用预处理工具对强编码模型的“中间文件污染”
- **论文/一手锚点**：Table 5 消融显示，叠加正则/语义检索工具（EM+SR）对所有模型均大幅提升定位召回与步数效率；但叠加表处理工具（TP）却使强编码模型 Claude-Haiku-4-5 的 IC 反而下降 2.3 pp（53.40% $\to$ 51.10%）、TRR 下降 4.1 pp，根源是 TP 生成的中间 CSV 污染了工作区并诱发冗余调用。
- **落地做法**：构建数据/表格 Agent 评测沙箱时，**检索层（EM 正则 + SR 向量索引）与代码执行层（Python/Shell）是必配基座**；而面向复杂表结构的预处理工具（`xlsx_to_csv`、`header_merger`、`table_decomposer`）应遵守两项工程纪律：① 所有中间衍生文件强制写入独立隐藏目录（如 `.scratch/`），与原始只读表库物理隔离，避免污染后续 `grep`/`table_selector` 检索索引；② 报告中同步提供 `CE+EM+SR` 与全工具集的对照消融，识别工具脚手架对不同能力梯队模型的异质效应。
- **适用边界与避坑**：当 `table_decomposer` 内部嵌套调用另一个 LLM（如 `unimodel` 指定的辅助模型）时，若不固定或隔离辅助模型版本，极易造成“评测基准把辅助解析模型的能力混算进被测 Agent 成绩”的串味问题。

### 4. 用“符号链接临时目录 + 快照恢复 + 共享向量服务”搭建高并发、低开销沙箱基座
- **论文/一手锚点**：`evaluate.py` 与 `env_manager.py` 通过 `tempfile.TemporaryDirectory` + `os.symlink` 零拷贝挂载表库、主进程单实例加载 `Qwen3-Embedding-0.6B` 并用队列向多进程 Worker 提供远程嵌入服务、会话末由 `EnvManager.restore()` 清理衍生文件。
- **落地做法**：在自建多文件 Agent 评测集群时，完全可以复用这套轻量架构处理只读语料挂载与 Embedding 显存复用，大幅压低多 Worker 并发成本；但务必把 `os.symlink` 挂载的源文件权限设为只读（`chmod a-w` 或只读 bind mount），防止被测 Agent 通过跟随符号链接反向改写宿主机原始表文件。
- **适用边界与避坑**：一旦任务允许 Agent 执行写操作（如修改 Excel、写本地脚本），符号链接方案将不再安全，必须切换为 OverlayFS / Copy-on-Write 容器卷隔离，杜绝跨并发 Worker 互相篡改原始数据。

### 5. 从 `samples.json` 实证审计汲取的数据 Schema 规范化与发布治理纪律
- **论文/一手锚点**：实测公开 `dataset/samples.json`（379 条）暴露出 `design.type` 存在 35 种未归一化字符串（如 `'Tree'` / `'树形展开（Tree）'` / `'树形展开 (Tree)'` / `'unknown'`）、公开子集中英比例严重倾斜（356 ZH vs 23 EN，远偏离全库 1,549:726 的表比例），且极少数子问题 `score_points` 为空列表（最小长度 0）。
- **落地做法**：在数据合成入库前接入强校验 **Pydantic / JSON Schema 门禁**：① 拓扑类型、任务模板、难度等级、语言字段一律锁定严格 Enum，禁止自由文本写入；② 强制断言每个子问题 `len(score_points) >= 1` 且 `len(related_tables) >= 1`（或显式标注无表依赖标志）；③ 分批次公开 Sample 子集时按语言、领域、拓扑做分层抽样，确保公开子集与全集统计分布一致。
- **适用边界与避坑**：将 `score_points` 拆得过细（如单题高达 18 个得分点）会使不同题目的微观权重严重失衡，建议在标注规范中约束单轮得分点数量在 2–6 个可独立验证的原子命题之间。

---

## 原始资料与溯源

- 原始调研汇总条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 3，TableAgent-Bench）
- 正式论文（ICML 2026，PMLR Vol. 306，pp. 48385–48418）：<https://proceedings.mlr.press/v306/huang26cf.html>（PDF：<https://raw.githubusercontent.com/mlresearch/v306/main/assets/huang26cf/huang26cf.pdf>）
- 官方开源代码与公开样本：<https://github.com/201983290498/TableAgentBench>
- 官方项目主页：<https://201983290498.github.io/TableAgentBench/>
- 核验范围：已逐页核验 PMLR 34 页完整 PDF（正文 + Tables 1–8 + Figures 1–10 + Appendices A–D 全部提示词模板），并直接克隆审计 `TableAgentBench` 仓库源码（`evaluate.py`、`src/agents/*`、`src/tools/*`、`src/prompts/*`、`src/evaluation/*`）及公开 `dataset/samples.json`（379 条样本）与 `dataset/tables/`（814 个表文件）实证统计。
