---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- Rubric 设计
- 开放域与交付物评审
- Judge 校准与对齐
category: 01-finance-benchmark
one_liner: 面向多文件投行交付物的百条级加权 Rubric 与沙箱裁判 Gandalf，人机一致率超人类专家互评。
links:
  paper: https://arxiv.org/abs/2604.11304
  code: https://github.com/Handshake-AI-Research/bankertoolbench
  blog: https://joinhandshake.com/research/benchmarks/bankertool-bench/
  dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

[English](./bankertoolbench.md) | **中文**

> **核心提要**：BankerToolBench（BTB，`arXiv:2604.11304`）由 Handshake AI 联合 **502 名**顶级投行从业者构建，包含 **100 项**端到端初级投资银行家工作流任务（人工单题均耗时 **5 小时**、最长 **21 小时**；86% 要求交付 Excel 财务模型、57% PDF、51% PPT、36% 需同时交付三类跨文件成果）。从评测与裁判（Judge）视角看，BTB 针对“半可验证专业交付物如何自动、精准、可解释地判分”给出了一套完整标杆方案：① 每题配置经四专家闭环打磨的平均 **150 条**原子二元 Rubric（1/3/5/10 离散权重，覆盖 6 大质量维度）；② 开源运行在与被测 Agent 同一 Docker + MCP 沙箱中的反应式 Agent-as-a-Judge **Gandalf the Grader**，主动写脚本打开 Excel XML 核查动态公式、资产负债表配平与跨页勾稽，彻底克服传统“序列化再判分”抹平公式的死穴；③ 在 13 题 **1,356 条**标准的双盲三方仲裁 Meta-Eval 中，Gandalf（`Gemini 3 Flash Preview`）对人类共识一致率达 **88.22% ± 0.44%（F1 0.901，$\kappa=0.756$）**，**超越两名人类投行专家之间的原始一致率（84.6%，$\kappa=0.692$）**，而单题判分成本仅 **\$0.50**；④ 通过 21 名投行家 172 次独立可用度盲评与成对偏好对齐，用相对风险（$RR=3.35$）校准出可解释阈值 $T=0.8$，并反直觉地证明**细粒度程序化 Rubric 比人类粗粒度盲评更抗“漂亮版式掩盖 Excel 硬编码”的隐蔽漏洞**。

---

## 一、研究背景与半可验证多文件交付物的评测难题

投资银行属于典型的**高价值、低容错、半可验证（semi-verifiable）**专业领域（2025 年全球投行手续费超 \$1400 亿）。一份合并模型或客户 Pitchbook 并非只有一个标准答案字符串，但它也绝非可以泛泛打“综合印象分”的主观作文——资产负债表是否配平、预测期是否为动态链接公式、成本协同是否错误加进营收、第 3 页与第 4 页的 LTM Revenue 是否一致、配色是否符合投行模板，任何一处疏漏都会导致整份工作成果“整体作废”。

现有评测方法在这一场景下普遍失效：
1. **孤立金融 QA 与文本判分**：FinQA、TAT-QA、Finance Agent Benchmark 仅检查最终自然语言文本答案，无法评估端到端建模、排版与跨文件一致性，引发严重的**刷榜危机（Benchmaxxing）**与**构念代表性不足（Construct Underrepresentation）**。
2. **粗粒度 Rubric 与“序列化再判分（Serialize-then-Grade）”的致命短板**：即便 APEX-Agents 开始引入模拟职场任务，其投行子集平均每题不足 **3 条** Rubric、仅 17% 要求交付文件；更关键的是，其底层判分架构 Archipelago 采用“先将文件序列化为文本摘要再交给 LLM 打分”——论文一针见血地指出，**序列化会把 Excel 单元格的动态公式直接展平（flatten）为静态计算值**，裁判从根本上看不出模型究竟是写了可交互的金融模型，还是用 Python 算好死数贴进去敷衍过关。

为了彻底重构专业交付物评测，BTB 首先依托心理测量学 **JTA 调研（$N=193$）+ AI 价值调研（$N=129$）+ 8 场深访**量化生成 **Benchmark Blueprint**，确保 100 项任务贴合 M&A（62%）、LevFin（19%）、ECM（10%）、DCM（6%）等真实职业分布；所有任务封装于 **Harbor + Docker 断网沙箱**，通过 3 个锁定历史日期的本地离线 MCP 服务器（~690 家美股 VDR、SEC EDGAR、企业 Logo）运行并产出多文件交付物至 `banker_workspace/deliverables/`，再交由百条级加权 Rubric 与 **Gandalf** 代理式验证器完成端到端评分。

> **版本与通过口径区分（v1.0 vs v1.1）**：论文（`arXiv:2604.11304`）评测结果基于冻结的 **`v1.0`**，主指标为连续加权得分 `Score`，并配以基于人类可用度校准的阈值通过率 `Pass Rate`（$T=0.8$）与关键项全过率；官方仓库 `main` 与在线榜单已升级至 **`v1.1`**（仍 100 题，优化 MCP 命名与确定性排序、经新一轮专家审核提升 Rubric 客观一致性），并将严格通过条件直接定义为**所有 `weight=10` 关键标准全部通过**。

---

## 二、百条级加权原子 Rubric 体系与质量门控机制

### 2.1 六大正交质量维度与加权评分公式

BTB 的 Rubric 并非预先拍脑袋定下数量，而是在项目早期让投行专家委员会对彼此标答和 AI 产物进行开放式盲评时发现：**不同资深银行家在同一份复杂交付物上指出的致命缺陷截然不同，粗颗粒 Rubric 必然漏判**。最终经过多轮共识收敛，每道任务平均配备 **150 条**（绝大多数 >100 条）原子级二元（Pass/Fail）标准，并按业务后果赋予四档离散权重：`nice to have (1)`、`minor (3)`、`major (5)`、`critical (10)`。单任务得分及总分定义如下：

$$\mathrm{Score}_t = \frac{\sum_{i} w_i \, p_i}{\sum_{i} w_i} \cdot 100, \quad p_i \in \{0, 1\}, \quad \mathrm{Score}_{\text{BTB}} = \frac{1}{|\mathcal{T}|}\sum_{t \in \mathcal{T}} \mathrm{Score}_t$$

每条标准严格归属以下 **6 大质量维度**之一：

| 质量维度 | 核心审查内容 | 典型真实扣分示例（论文实录） |
| :--- | :--- | :--- |
| **Technical Correctness**（最高目标权重） | 估值/交易方法论合理性、Excel 模型结构完整性（动态公式、Toggle、敏感性表）与核心财务数值精度 | GPT-5.4 将 **\$75M 成本协同加到营收**而非扣减费用；RTX 合并模型漏掉少数股东权益 1,802 致资产负债表不平；Claude Opus 4.6 在 Uber DCF 中全表 **0 公式** |
| **Client Readiness & Presentation** | 客户即用性与视觉打磨：版式布局、Tab 命名规范、数字格式与投行标准配色 | Pitchbook 要求使用指定投行标准蓝色系，Agent 却误用 Netflix Red（`#E50914`）作为主强调色 |
| **Instruction Following** | 严格遵循 Prompt 显式要求的交付物清单、假设条件、单位与结构约束 | 要求所有公式使用单元格引用而非命名区域、要求按 3 种融资情景拆列 |
| **Transparency & Auditability** | 数据来源标注、关键假设披露与推导过程可审计性 | 缺失数据未披露来源，甚至直接硬编临床试验疗效数据且不加警示 |
| **Internal Consistency** | 跨 Tab、跨文件（Excel ↔ PPT ↔ PDF）的名称、口径、数字与链接勾稽一致 | CIM Pitchbook 相邻两页的 LTM Revenue 互相打架：Key Stats 为 **\$189.5bn**，Financial Statistics 表为 **\$201.0bn** |
| **Risk & Compliance** | 下行风险识别、必要免责声明与合规警示披露 | 缺少跨试验对比局限脚注或交易关键风险提示 |

### 2.2 Rubric 生产的标准化与四专家防漂移闭环

面对“每题要写上百条高质量原子标准”的工程挑战，BTB 解决专家自由发挥导致标准参差不齐的方法非常体系化：
1. **AI 对照驱动暴露盲区**：172 名实战投行专家（最低 2 年、均 3.4 年经验，须先过领域与 Rubric 编审考试 + 1 天培训）先用沙箱工具独立做出 **Golden Deliverable** 并记录步骤，随后在同一沙箱跑一遍 **Baseline AI Agent**，对照“人类标答 vs AI 真实错法”编写有针对性的 Rubric。
2. **三大标准化脚手架**：为避免不同作者写法漂移，提供：① LLM 生成的候选 Rubric 初稿供专精改写；② 资深银行家预设的 6 维度权重/数量目标配比；③ 按任务类型沉淀的填空式标准模板（例如每个 LBO 任务必含 EBITDA、杠杆、债务偿还等核心检查项）。
3. **四专家闭环 + LLM 前置预审**：`Expert 1（作者）→ Expert 2（资深审校，多轮返工）→ 两名独立终审（任一 Reject 强制退回 Expert 2）`，且**每一轮人工审核前都先跑 LLM 自动质检器**，即时标出冗余条款与非原子条款；项目负责人定期抽检放行/拒收样本；所有 `weight=10` 关键项均经人工逐条把关，确认“只要挂掉这一条，交付物就绝不可发给客户”。

---

## 三、Agent-as-a-Judge 架构深解：Gandalf the Grader

为根治“序列化再判分”无法检查公式与复杂文件结构的顽疾，Handshake 基于生产级 **OpenHands SDK** 构建并开源了通用代理式判分器 **Gandalf the Grader**（PyPI `gandalf-the-grader`，配套工作 `arXiv:2611.22841`）。其核心建立在三大设计原则之上：
1. **环境同构对齐（Environment Alignment）**：Gandalf 直接运行在与被测 Rollout Agent 完全相同的容器文件系统、Python 解释器、预装库（LibreOffice、`openpyxl`、`python-pptx`、`pdfplumber` 等）及本地 MCP 工具环境中（依赖 `tmux` 维持稳定终端会话，未装 `tmux` 时主动拒绝降级运行以防静默失稳）。
2. **反应式编程核验（Reactive Verification）**：不依赖预先压缩的文本快照，而是在判分推理期**按 Rubric 条目动态决策需要打开哪些文件、运行什么验证脚本或查询哪个 MCP 工具状态**。例如，验证“Sensitivity table 是否使用 Excel Data Table 或等价公式数组”或“全表是否存在硬编码”时，Gandalf 会直接编写并执行 `count_formulas.py` 解析 `.xlsx` 底层 XML（如 Appendix G.2 实录：`count_formulas.py found 0 formulas in the XML of the worksheet`）；验证财务数据来源时，可直接调用同一离线 SEC/VDR MCP 工具反查真值。
3. **权重隔离与可插拔领域指南（Weight-Blind & Swappable Domain Guidance）**：
   - 运行时可通过 `judge_guidance` 注入特定行业规范（无需改动 OpenHands 底层不可变系统提示，领域指南与 Rubric 通过首轮 User Prompt 模板注入），使其可跨领域复用；
   - **裁判绝对不可见 Rubric 权重**（`The judge evaluates each criterion on its own merits; it never sees weights`），杜绝裁判因看到 `weight=10` 而产生放水或过度严苛的心理偏置；
   - 架构原生支持**正负权重**（正权重满足加分、负权重触发惩罚扣分），最终奖励标准化为 $\mathrm{reward} = \mathrm{clip}\!\left(0,\ 1,\ \frac{\text{raw\_score}}{\sum_{w_i > 0} w_i}\right)$。

```text
[被测 Agent Rollout 结束]
  ├── /home/agent/workspace/banker_workspace/deliverables/  (Excel/PPT/PDF 交付物)
  └── agent/trajectory.json (ATIF 标准轨迹 ──▶ 提取末条无 tool_calls 的 agent 消息)
                                │
                                ▼  (可选: verifier-eval/run_verifier.py rollout 独立重放)
┌──────────────────────────────────────────────────────────────────────────────┐
│ Gandalf the Grader（OpenHands SDK + tmux + 同构 Docker & 本地离线 MCP）        │
│  • 并发与分片: mode = batch (支持 batch_splits 切块 + max_concurrency) / indiv │
│  • 权限隔离: 可配 sandbox_user (sudo) 运行内层判分；judge_retries 重试基建故障  │
│  • 权重隔离: 仅向 Judge 暴露 criterion 文本 + 任务指令 + 领域指南，隐藏权重     │
│  • 反应式取证: 写 Python/openpyxl/XML/pdfplumber/LibreOffice 脚本核查真状态    │
└───────────────────────────────┬──────────────────────────────────────────────┘
                                │ 写回结构化裁决 + OpenTelemetry 追踪
                                ▼
  ├── verifier/info.json   （必落盘：逐条 met + reasoning + evidence + token 用量）
  ├── verifier/reward.json （原子保障：仅当 errored_criterion_count == 0 才写出！）
  └── verifier/judge_trace_*.txt（完整 stdout/stderr 审计日志，便于复盘与重判）
```

> **一个极关键的工程保障**：若任意一条 Rubric 在重试后仍因基础设施故障报错，Gandalf 只写 `info.json`（含 `errored_criterion_count` 与 `evaluated_criteria_pct`），**绝不写出 `reward.json`** 并以退出码 1 报错，彻底防止残缺评分静默污染榜单均值或 RL 奖励队列。

---

## 四、Meta-Eval 裁判校准、人类可用度锚定与偏序对齐实证

### 4.1 独立 Meta-Eval：一致率超越人类专家互评，Flash 模型达成帕累托最优（Appendix D）

团队从 BTB 中抽取 **13 项任务**的 AI 交付物，共计 **1,356 条** Rubric 判定，组建了黄金校准集：**2 名资深投行专家完全独立盲评每一条，分歧项由第 3 名仲裁专家裁决形成共识真值（Consensus Ground Truth）**。随后将默认裁判（`Gemini 3 Flash Preview`）重复运行 3 次进行全面度量：

| 评测对象 / 指标 | Accuracy / 一致率 | Precision | Recall | F1 | FPR | Cohen's $\kappa$ | 单任务成本 / 时延 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **人类互评（Annotator 1 vs 2）** | 84.6% | — | — | — | — | 0.692 | — |
| **人类 vs 共识（Ann 1 / Ann 2）** | 90.9% / 85.8% | — | — | — | — | 0.815 / 0.717 | — |
| **Gandalf (`Gemini 3 Flash Preview`)** | **88.22% ± 0.44%** | 0.872 ± 0.006 | 0.933 ± 0.004 | **0.901 ± 0.004** | 18.61% ± 1.06% | **0.756 ± 0.010** | **\$0.50** / **406 s** |
| **Gandalf (`Gemini 3 Pro Preview`)** | 86.5% | — | — | 0.880 | — | 0.725 | \$2.03 / 957 s |
| **Gandalf (`Claude Sonnet 4.6`)** | **89.5%** | — | — | **0.912** | — | **0.781** | \$2.72 / 950 s |

- **超人类互评且高度稳健**：Gandalf 与人类共识的一致率（**88.2%**，$\kappa=0.756$）不仅超过两位人类投行专家之间的原始一致率（**84.6%**，$\kappa=0.692$），且跨 3 次重复运行的准确率标准差仅 **0.44 pp**、单任务均分标准差仅 **0.007**（0.648 ± 0.007），远高于 Plesner et al. (2026) 指出的约 **85%** RL 可用验证器精度下限。
- **显著的成本-精度帕累托最优**：换用更贵的 `Gemini 3 Pro` 反而准确率略降（86.5%）且贵 4 倍；换用 `Claude Sonnet 4.6` 仅换来 +1.3 pp 准确率，成本却暴涨 **5.4 倍（\$2.72）**、时延增至 **2.3 倍（950 s）**。
- **分维度诊断暴露薄弱环节（Table A9）**：

| Rubric 维度 | 样本条数 $N$ | Accuracy | Precision | Recall | F1 | FPR（越低越好） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Risk & Compliance** | 11 | 96.9% | 1.000 | 0.667 | 0.800 | **0.00%** |
| **Technical Correctness** | 354 | **91.5%** | 0.877 | **0.964** | 0.918 | **13.2%** |
| **Client Readiness & Presentation** | 466 | **90.0%** | **0.919** | 0.926 | **0.922** | **14.4%** |
| **Internal Consistency** | 135 | 84.9% | 0.809 | 0.923 | 0.862 | 22.7% |
| **Transparency & Auditability** | 161 | 84.4% | 0.809 | 0.895 | 0.850 | 20.3% |
| **Instruction Following** | 229 | **83.5%** | 0.846 | 0.935 | 0.888 | **39.6%**（核心弱点） |

可见 Gandalf 对可程序化查验的技术精度与排版表现极佳，但在 **`Instruction Following` 上假阳性率（FPR）高达 39.6%**——模型倾向于宽容放行未严格遵守指令细则的产物，这是未来改进 Judge 提示词或引入专门断言脚本的头号靶点。

### 4.2 人类可用度阈值校准（$T=0.8$）与偏好盲评的反直觉发现（Appendix A.4 & A.5）

连续 `Score` 虽然区分度极好、没有平局，但“58.1 分到底离能发给客户有多远”并不直观。BTB 采用两项独立人类研究完成了指标语义锚定：

1. **业务可用度相对风险校准（$N=21$ 名投行家、172 次盲评，完全脱离 Rubric）**：
   - 评估三大问题：Readiness（1=不可用重做、2=需大改、3=需中改、4=仅需微调、5=可直接发送）、Usability（从头做 vs 基于 AI 改）、Risk（直接提交搞砸交易的概率 6 档）。
   - 结果触目惊心：**0% 的 AI 交付物被评为 5 分（Sendable as-is）**。因此团队放宽将 4–5 分界定为 `Acceptable`，通过最大化**相对风险（Relative Risk）**挑选得分阈值 $T$：
     $$\mathrm{Relative\ Risk}(T) = \frac{\Pr(\text{Acceptable} \mid \text{Score} \ge T)}{\Pr(\text{Acceptable} \mid \text{Score} < T)}$$
   - 最优阈值落在 **$T = 0.8$**（即 80 分），此时 **$RR = 3.35$**——几乎追平人类评分者之间的互评相对风险（**$RR = 3.68$**，且在较好评级子集上人类互评一致率本身低于 50%），证明 $T=0.8$ 的自动化 Pass Rate 预测人类可用性的能力已接近第二位人类银行家。在此阈值下，近半前沿模型 Pass@1 不足 **4%**，最强 `GPT-5.4` 仅 **16%**，要求 3 次全过的可靠度指标 **Pass^3 仅 13%**（Critical 全过率仅 **2%**）。
2. **双盲成对偏好对齐（Table A6）揭示“人类粗盲评的盲区”**：

| 对比模型对（不含平局） | 偏好评估维度 | BTB Rubric Score 与人类盲评一致率 | 核心解读 |
| :--- | :--- | :---: | :--- |
| **GPT-5.4 vs Grok 4**（$n=48$，分差大） | Formatting / Accuracy / Overall | **100.0%** / **97.7%** / **97.8%** | 分差明显时，Rubric 评分与人类偏好近乎完美重合 |
| **GPT-5.4 vs Claude Opus 4.6**（$n=30$，接近对决） | Formatting / Accuracy / Overall | **51.7%** / **82.6%** / **75.9%** | 精度高度对齐，版式对齐仅 51.7%——因 Rubric 权重故意重技术轻版式 |

- **颠覆性发现**：事后追访盲评银行家时，**许多专家坦承自己在快速主观对比时漏查了“Excel 单元格究竟是动态公式还是硬编码静态值”等隐蔽致命错误**！因为 Claude Opus 4.6 做的版式很养眼（Client Readiness 63% 全场第一），容易在粗放盲评中占便宜，却逃不过 Gandalf 逐单元格扫 XML 的法眼。这有力证明：**在高专业度复杂交付物上，经过校准的细粒度 Rubric + 程序化 Agent-as-a-Judge 不仅可自动化，在防漏检方面甚至优于无清单的人类主观成对偏好！**

### 4.3 模型诊断结果、Harness 稳健性、RL 奖励验证与 Rigor 审计

- **9 模型评测与能力错位分化**：v1.0（OpenCode，3 次重复 std 仅 1–2 pp、排名完全锁定）综合分为 `GPT-5.4`（**58.1**）> `GPT-5.2`（56.1）> `Gemini 3.1 Pro`（53.6）> `Claude Opus 4.6`（53.2）> `Claude Opus 4.5`（52.3）> `GLM 5`（46.8）> `Qwen 3.5 397B`（42.6）> `Grok 4`（31.4）> `Gemini 2.5 Pro`（29.4）；无单一模型统治六大维度（GPT-5.4 领跑 Technical 57%、Consistency 66%、Transparency 53%，Claude Opus 4.6 领跑 Client Readiness 63%、Risk 46%）。
- **轨迹失效与 Harness 敏感性**：扎根理论三阶段编码识别 GPT-5.4 四大轨迹失误——Code & Formula（41%）、Reasoning & Logic（27%）、Retrieval & Persistence（18%）、Grounding & Fabrication（13%）；三 Harness（OpenCode/OpenHands/Goose）横向对比显示得分差异 ≤2.2 分但耗时/成本相差 >2×（OpenHands 单体脚本死循环、Goose 重复无效工具调用）。
- **RL 奖励有效性验证**：仅以 Gandalf 产出的 Rubric 均分做奖励，对 `Qwen 3 4B/32B` 用冻结 1,600 轨迹（滤除零方差任务）跑离线 Dr. GRPO / DPO，留出 20 题分别实现 **13×**（0.01→0.13）与 **5×**（0.03→0.14）跃升，且人工检查未发现针对 Gandalf 漏洞的 Reward Hacking。
- **Agentic Benchmark Checklist（Zhu et al., 2025）合规与局限**：零行动默认 0 分；3 次运行低方差；内置 Canary GUID 与私有留出任务池防污染；但仍有两类边界：① 强依赖付费裁判 API 与重型 Docker/本地存储，且 `Instruction Following` 39.6% FPR 尚待压低；② 评测为单人静态公开数据切片，未覆盖团队多轮迭代协同。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 复杂交付物严禁“序列化再判分”：构建与执行沙箱同构的反应式 Agent-as-a-Judge
- **论文锚点**：BTB 明确剖析了 Archipelago 等 `serialize-then-grade` 流水线把 Excel 动态公式展平为静态值的致命失真，并通过与被测 Agent 共享沙箱与 MCP 的 Gandalf 编程查 XML 公式、配平关系与跨文件数字，将裁判一致率推至超越人类互评的 **88.2%**。
- **落地做法**：只要 Benchmark 的输出不是纯文本（涵盖 Excel、PPT、PDF、代码仓、数据库状态、图表/网页），Judge 架构就必须升级为**沙箱内反应式验证器**：赋予 Judge 与被测 Agent 完全一致的本地只读工具与解析库（`openpyxl`/`python-pptx`/LibreOffice/SQL/AST 解析器），强制每条判定输出 `met + reasoning + 机器可执行 evidence`（如具体单元格坐标、XML 公式计数脚本输出），并保留离线重放入口（`run_verifier.py rollout`）以便升级 Judge 后无须重跑昂贵 Agent 即可重评历史产物。
- **适用边界与避坑**：Agent-as-a-Judge 的自由度也是风险源——必须以只读或独立副本方式挂载待评交付物（配置 `sandbox_user` 隔离），防止 Judge 脚本意外篡改产物；同时效仿 Gandalf 的**原子落盘纪律**（只要有任意 1 条标准基础设施报错就不写 `reward.json`），杜绝静默缺项均值污染分数。

### 5.2 建立“权重盲评 + 业务可用度阈值校准 + 关键项硬门槛”的三层计分体系
- **论文锚点**：BTB 把高区分度的连续加权分（`Score`）、基于人类 172 次盲评相对风险（$RR=3.35$）校准出的可用度阈值（$T=0.8$ Pass Rate / Pass^3），以及“所有 weight-10 关键项全过”（v1.1 严判口径）三者解耦并行，且在判分期对 Judge 严格隐藏权重。
- **落地做法**：
  1. **判分与计分彻底解耦**：Judge 只负责逐条独立输出客观 Pass/Fail，严禁将权重写入 Judge Prompt，防止模型对高权重条目产生“于心不忍放水”或“过度挑刺”的偏置。
  2. **拒绝拍脑袋定及格线**：若要把连续 Rubric 分映射到业务“可交付 Pass Rate”，可复用 BTB 的 **Relative Risk 校准法**——抽 100–200 份产物让领域专家脱离 Rubric 独立打业务可用分，寻找最大化 $RR(T)$ 且逼近人类专家间 $RR$ 的阈值 $T$，同时对外并列报告连续 `Score`（用于研发迭代爬坡）、`Pass@1 / Pass^k`（用于业务上线可靠度）与 `Critical All-Pass`（用于高危零容错红线）。
- **适用边界与避坑**：当单题 `weight=10` 关键项过多且裁判存在非零假阴性时，All-Pass 乘积效应会成倍放大误杀（参见 [Benchmarks' Last Exam](./benchmarks-last-exam.zh.md) 对 FrontierPhysics Veto 放大的实证）；启用 v1.1 式关键项一票否决前，必须先把关键项本身的 Judge 误判率压到极低，并像 BTB 一样逐条人工审计每一条 `weight=10` 标准是否绝对客观无歧义。

### 5.3 将“三方仲裁共识 + 分维度 FPR 监控 + 成本帕累托选型”设为 Judge 上线准入门禁
- **论文锚点**：BTB Appendix D 在 13 题 1,356 条标准上执行“2 专家盲评 + 第 3 人仲裁共识”，不仅验证总一致率超过人类互评（88.2% vs 84.6%）及重复运行方差（0.44 pp），更通过分维度拆表抓出 `Instruction Following` **39.6% FPR** 的隐蔽短板，并通过三模型对比发现轻量 Flash 模型竟比 Pro 模型精度更高、成本仅 1/4–1/5。
- **落地做法**：任何自研 LLM/Agent Judge 上线前，必须交付一份四件套 **Meta-Eval 报告**：
  1. **人机对照基线**：至少双人独立盲评 + 第三方仲裁（建议 $\ge 500$ 条跨任务标准），硬指标设为 **Judge-Consensus 一致率 $\ge$ Human-Human 一致率** 且重复运行 std $< 1\text{ pp}$；
  2. **分维度 Precision / Recall / FPR 诊断表**：重点盯防高 FPR 维度（如指令遵循、格式约束），针对高 FPR 类别改写 Judge 指导语或用确定性正则/Python 脚本替换 LLM 主观判断；
  3. **成本-时延-精度帕累托对比**：绝不默认“最贵最强旗舰模型就是最好 Judge”（BTB 中 `Gemini 3 Pro` 反不如 `Flash`），实测至少 3 档价位模型与 `batch_splits` 并发分片策略，选出性价比拐点。
- **适用边界与避坑**：Meta-Eval 校准集必须包含**强强对决与典型作弊/半成品样本**；若校准集里全是显而易见的 0 分废稿或完美标答，极易刷出虚高的 95%+ 表面准确率，却掩盖在边界样本上高达 30%–40% 的 FPR。

### 5.4 警惕人类主观盲评的“漂亮版式光环”：用细粒度清单防漏检，而非盲从 Arena 偏好
- **论文锚点**：BTB Appendix A.5 中，面对分差接近的 `GPT-5.4 vs Claude Opus 4.6`，人类盲评偏好与 Rubric 评分在版式上对齐仅 51.7%、整体仅 75.9%；事后追访证实，盲评专家被 Opus 4.6 精致的外观迷惑，漏查了 Excel 全表硬编码无公式的致命缺陷。
- **落地做法**：在评测复杂工程、金融、数据科学或代码交付物时，**不要把无清单的人类主观成对投票（Vibe / Arena 偏好）当作唯一“黄金真相”来反向拟合 Judge**！如果人工偏好与细粒度 Rubric 出现分歧，必须先做**事后归因访谈**——核实究竟是 Rubric 权重失衡/咬文嚼字，还是人类评委在有限时间内漏看了底层不可见缺陷（公式、数据来源、边界漏洞、跨页矛盾）。
- **适用边界与避坑**：反过来，百条级 Rubric 也容易滑向“照单份范文死扣细节”的过度拟合（即 [Benchmarks' Last Exam](./benchmarks-last-exam.zh.md) 所警示的 `C2` 缺陷）。BTB 的平衡之道值得照搬：所有 Rubric 在冻结前须过“不针对单一 AI 吹毛求疵”专项审校，并配以容差区间（如 `+/- $0.05` 或 `+/- 5%`）及等价实现放行条款（如“Excel Data Table 或等价公式数组”）。

### 5.5 面向 RL / 自动演化的 Judge 防御：守住 85% 精度底线与高 FPR 类别加固
- **论文锚点**：BTB 引用 Plesner et al. (2026) 并实证，当 Judge 准确率达 88.2%（> ~85% 门槛）且 Rubric 达百条级多维约束时，可支撑离线 Dr. GRPO/DPO 无 Reward Hacking 爬坡；但同时提醒 `Instruction Following` 存在 39.6% FPR。
- **落地做法**：当我们的 Judge 不仅用来发榜单、还要接进 RL 训练或 Auto-Bench 反馈闭环时，须在架构上增加两道保险：① **按维度混合判分**——把可程序化断言的子项（公式数、资产负债表配平、文件存在性、数值容差）直接下沉为确定性 Python 检查器（0% FPR、零成本），只把真正需要语义与版式判断的条目留给 Agent-as-a-Judge，既砍成本又压低高 FPR 维度的可钻空子面；② **跨家族抽检审计**——定期用异构模型家族的 Judge 与人工专家抽查高分轨迹，防范策略模型针对单一裁判模型（如 Gemini 3 Flash）习得对抗性表面特征。
- **适用边界与避坑**：BTB 的离线 RL 仅从极低基线（0.01–0.03）爬升至 0.13–0.14，仍处早期能力建立期；在策略进入中高分、反复多轮在线迭代的强化阶段，单靠 88% 精度的单一裁判仍有可能被强策略钻空子，必须引入私有留出集监控与多裁判交叉验证。

---

## 六、原始资料与溯源

- **原始收集表**：[01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md)（序号 3）
- **论文原文（arXiv v1，对应 BTB v1.0）**：https://arxiv.org/abs/2604.11304
- **官方代码库与 Harbor 适配（当前 v1.1，v1.0 见 tag `v1.0`）**：https://github.com/Handshake-AI-Research/bankertoolbench
- **开源 Agent-as-a-Judge 裁判器（Gandalf the Grader）**：https://github.com/Handshake-AI-Research/gandalf-the-grader
- **Hugging Face 数据集**：https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- **官方主页与 v1.1 实时榜单**：https://joinhandshake.com/research/benchmarks/bankertool-bench/
- **相关对照笔记**：[Benchmarks' Last Exam](./benchmarks-last-exam.zh.md)
- **查阅核验范围**：已完整精读 `arXiv:2604.11304` 全文 HTML（Section 1–7、Table 1–5、Appendix A–G 含 Appendix D 全部 Meta-Eval 数据表 A7–A10、Appendix A.4/A.5 人类对齐数据与 Appendix G 判分实例），并核验 `bankertoolbench` README、`gandalf-the-grader` README 及官方 v1.1 榜单页。
