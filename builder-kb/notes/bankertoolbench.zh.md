---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- 任务设计
- 沙箱与 Runtime
- 真值与参考解
category: 01-finance-benchmark
one_liner: 联合 502 名投行从业者以心理测量学蓝图、四专家闭环与冻结 MCP 沙箱构建的端到端交付基准。
links:
  paper: https://arxiv.org/abs/2604.11304
  code: https://github.com/Handshake-AI-Research/bankertoolbench
  blog: https://joinhandshake.com/research/benchmarks/bankertool-bench/
  dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

[English](./bankertoolbench.md) | **中文**

> **核心提要**：BankerToolBench（BTB，`arXiv:2604.11304`）由 Handshake AI 联合 **502 名**来自 Goldman Sachs、JPMorgan、Evercore、Lazard、Centerview 等头部投行的现任及前任从业者共同构建，专注评估 AI Agent 完成**初级投资银行家端到端真实工作流**的能力。全库包含 **100 项多文件交付任务**（单题人工平均耗时 **5 小时**、最长 **21 小时**；86% 需交付 Excel 财务模型、57% PDF、51% PPT、36% 需同时交付三类跨文件成果；执行期单任务最高触发 **539 次** LLM 调用，97% 步骤为工具或代码执行）。从构造视角（Builder）看，BTB 贡献了一套高保真专业基准的完整工程范式：① 动笔前先做心理测量学 **JTA 调研（$N=193$）+ AI 价值调研（$N=129$）+ 8 场深访**，量化归一化出职业分布 **Benchmark Blueprint**；② 设立 **172 名高门槛专家四重审核闭环**（累计 >5,700 工时），并采用「先做 Golden Deliverable + 跑基线 AI 对照漏洞 → 再孵化平均 **150 条/题** 的细粒度加权 Rubric」生产法；③ 通过 **Harbor + Docker 断网容器 + 3 个历史日期冻结本地 MCP 服务**（~690 家美股 VDR、SEC EDGAR、企业 Logo），在保留财报披露滞后与非标口径等真实脏特征的同时实现长期严格可复现；④ 验证了该环境不仅在 9 个前沿模型上极具区分度（v1.0 最强 `GPT-5.4` 仅得 **58.1 分**、关键项全过率仅 **2%**、投行专家评定 **0% 可直接发客户**），且其百条级 Rubric 评分可直接驱动离线 Dr. GRPO / DPO 后训练带来最高 **13×** 跃升且无 Reward Hacking。

---

## 一、研究动机与“刷榜危机”：为什么单职业深度工作流至关重要

2025 年全球投资银行业务仅手续费收入就超过 **\$1400 亿（\$140 billion）**。初级投行分析师与经理常年在每周 100 小时的强压下完成数据检索、估值建模、并购测算与客户材料制作——这是一个容错率极低的领域，单张表格里的一个错误数字或跨页勾稽矛盾就可能危及数十亿美元的交易。论文类比金融史上的**高频交易（HFT）**：唯有当计算系统被证明能在全流程、紧容差下稳定可靠运行时，金融机构才会真正把决策与执行权交出，进而释放宏观经济价值；而在高技能专业工作中，交付物往往“不会局部失败，而是整体作废（outputs do not fail locally — they fail all at once）”。

然而，现有金融与通用 Agent 基准普遍深陷**构念代表性不足（Construct Underrepresentation）**与**“刷榜危机（Benchmaxxing）”**：
1. **静态金融 QA（FinQA、TAT-QA、MultiHiertt、FinanceMath、FinEval、Finance Agent Benchmark）**：只考察孤立的问答、信息抽取或文本回复，不要求产出真实可交互工作文件；模型即便拿到高分，也只能胜任银行家工作的极窄切片。
2. **广度导向的跨职业 Agent 基准（GDPval、APEX-Agents）**：尽管开始模拟多步职场环境，但为了覆盖 44 个职业（GDPval，且未覆盖投行）或 3 个行业（APEX-Agents）而严重牺牲了职业深度。以 APEX-Agents 的投行子集为例，人工均耗时仅 **1.36 小时**、仅 **17%** 的任务要求输出文件、每题平均不足 **3 条** Rubric。BTB 合作投行家在审阅这些基准后直指三大痛点：任务过度简化或人为拼凑、粗放 Rubric 让不可用输出拿高分、缺失核心初级银行家工作流，且未披露职业调研抽样方法。

| 基准特征 | BankerToolBench (BTB) | GDPval（金融子集） | APEX-Agents（IB 子集） | Finance Agent |
| :--- | :---: | :---: | :---: | :---: |
| **领域聚焦** | 投资银行（单一职业深度） | 44 个职业（不含 IB） | 3 个专业行业 | 通用金融 |
| **单题人工平均耗时** | **5 小时**（最高 21 小时） | 7 小时 | 1.4 小时（IB 为 1.36h） | 16 分钟 |
| **多文件跨产物交付** | 是（36% 含 Excel+PPT+PDF） | 否 | 否（仅 17% 产出文件） | 否 |
| **端到端完整工作流** | 是 | 否 | 否 | 否 |
| **细粒度加权 Rubric** | 是（均值 150 条/题） | 是 | 否（<3 条/题） | 否 |
| **评估客户可用度 / 方法论 / 模型完整性** | 全部覆盖 | 仅客户可用度 | 全部缺失 | 全部缺失 |
| **分层专家调研蓝图（调研人数）** | **是（$N=322$）** | 未披露 | 未披露（58 人） | 否（7 人） |

> **版本演进边界（v1.0 vs v1.1）**：论文（`arXiv:2604.11304`）全部实验数据均基于冻结的 **`v1.0`**（Git tag `v1.0` + HF dataset revision `v1.0`）。官方仓库 `main` 分支与在线榜单已迭代至 **`v1.1`**（仍为 100 题）：重命名了更贴近真实的 MCP 工具、加强了输入校验与返回行确定性排序、扩展了美股覆盖并将 WACC 参考数据移入 MCP（`market_data_platform/_wacc/`），并经新一轮专家审核提升任务与 Rubric 客观性，同时将 v1.1 的严格通过定义确立为**“所有 weight-10 关键项全部满足”**。

---

## 二、心理测量学 Blueprint：在写第一道题前量化真实职业分布

为避免开发者凭直觉凑题导致构念失真，BTB 严格参照《教育与心理测验标准》（AERA/APA/NCME, 2014）与测验蓝图法（Test Blueprinting, Raymond & Grande, 2019），在编写任何题目之前，面向 15 家顶级投行的现任（26%）与前任（73%）全职从业者开展了**三路分层实证调研（合计 330 人次，322 名独立问卷受访者 + 8 场深访）**：

1. **职业任务分析调研（Job Task Analysis, JTA，$N=193$）**：
   - 分层覆盖 Analyst（44.0%）、Associate（42.5%）、VP（8.3%）、Director（2.6%）、MD（2.1%）、Partner（0.5%），跨 M&A（58.0%）、DCM（16.6%）、LevFin（15.5%）、ECM（10.9%）、重组（5.2%）与全部核心行业组（科技 40.4%、消费 30.6%、工业 29.0%、医疗 23.3% 等）。
   - 随机化展示候选工作流分类树，受访者仅对自己亲历过的工作流从 **5 个量化维度**打分：
     - **频率（Frequency）**：8 级 Likert（从“从不”到“几乎每天”）；
     - **平均耗时（Duration，含返工）**：11 级 Likert（从“<15 分钟”到“>1 年”）；
     - **出错严重度（Criticality）**：5 级 Likert（从“无风险”到“严重威胁交易或客户”）；
     - **专业深度要求（Skill Importance – Specialization）**：5 级 Likert；
     - **速度技能要求（Skill Importance – Speed）**：5 级 Likert。
   - 同步要求受访者做**缺口分析（Gap Analysis）**，主动补报子领域中被遗漏的真实工作流。
2. **AI 价值与付费意愿调研（AI Value Survey，$N=129$）与 8 场 60 分钟深访**：
   - 受访者自报超过 **50%** 的周工时花在**交易执行（Deal Execution）**与**推介准备（Pitch Preparation）**上，且这两类的认知负荷（$p < 0.001$）与月度付费意愿（WTP 1–7 级，$p < 0.03$）均显著高于其他工作流；精英精品投行的 1 位 MD 与 1 位 Director 甚至明确表示，若 AI Agent 能可靠完成 BTB 任务，其机构愿付 **\$50,000 至 \$96,000/年**。
   - 对 Hebbia、Pitchbook AI、DealGPT 等 10 款市面现有投行 AI 工具的摸底显示：平均有用度仅 **3.12 / 5**，仅 **10%** 受访者认为满足需求；核心瓶颈并非价格（仅 12% 提及成本），而是**错误过多（78%）**、**需大量人工返工复核（66%）**、**可靠性不足以面对客户（66%）**。
3. **从调研权重导出 Benchmark Blueprint（Appendix E.2）**：
   - 先由 AI 价值调研锁定高经济价值工作流池，再取各工作流在 JTA 中的频率与耗时均值，做 **Min-Max 归一化**后加总为复合权重，按各工作流复合权重占总权重之比确定目标配额，严格指导后续 100 道任务的分类派单。

最终落地的 **100 项 BTB 任务**覆盖全部 GICS 行业（科技、媒体电信、金融机构、医疗、工业、消费零售、能源与自然资源、公用事业、地产博彩酒店——每个行业都有特定估值指标，如 SaaS 的 EV/ARR 与 Rule of 40、银行的 NIM 与 P/B、医疗的 rNPV 与临床管线、能源的 PV-10 与 1P/2P/3P 储量），结构分布如下：

| 维度 | 分布明细（100 项任务） |
| :--- | :--- |
| **Product Group** | **M&A（62%）**、**LevFin（19%）**、**ECM（10%）**、**DCM（6%）**、**M&A & LevFin 交叉（3%）** |
| **Workflow Category** | Financial Modeling & Scenario Analysis（**37%**）、Valuation & Pricing Analysis（**30%**）、Client & Marketing Materials（**27%**）、Market Analysis & Investor Engagement（3%）、Process & Timeline Management（2%）、Aftermarket Performance Trading（1%） |
| **高频 Subcategory（共 26 类）** | DCF 估值（**18%**）、LBO/信用模型（**15%**）、可比公司 Trading Comps（**10%**）、Pitchbook（**8%**）、并购模型 Merger Model（**6%**）、Market Updates / 标的筛选 / Teaser（各 5%）、股本表 Cap Table / 运营模型（各 3%）等 |
| **交付物格式（多标签）** | **Excel（86%）**、**PDF（57%）**、**PowerPoint（51%）**、CSV（4%）、Word（1%）；其中 **36%** 需同时交付 Excel + PPT + PDF 三类跨文件成果，**35%** 为纯 Excel 多 Tab 模型 |

---

## 三、四专家造题闭环与 Harbor 历史冻结沙箱工程

### 3.1 172 名实战专家与四重质控流水线（>5,700 工时）

直接参与造题与审校的 **172 名**投行专家（均来自 Handshake 人才网络）必须满足至少 **2 年**顶级投行全职经验（平均 3.4 年、中位 2.8 年；47% Analyst、38% Associate、12% Director/VP、1% MD、2% Other），且必须通过严格的**领域与 Rubric 能力笔试**（含现场起草 Rubric 与挑出违反行业惯例的提示/文件缺陷）并完成 **1 天专项 Rubric 培训**。

```text
[JTA + AI价值调研] ──▶ Benchmark Blueprint（目标配额）
                              │ 按专长定向派单
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 1: Expert 1（任务作者）                                             │
│  ① 基于真实历任项目撰写 Prompt（保留适度职场歧义）+ 可选两层消融 Context    │
│  ② 仅用沙箱内工具与预载文件，独立做出顶配 Golden Deliverable + 记录步骤    │
│  ③ 在同一沙箱运行 Baseline AI Agent ──▶ 对比“人类标答 vs AI 真实错法”     │
│  ④ 借助 [LLM草稿 + 6类目标权重配比 + 任务型模板] 编写 100+ 原子加权 Rubric │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │ 每轮人工审校前均触发 [LLM 自动预审器]
                              ▼ （自动扫描 Rubric 冗余与非原子条目）
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 2–4: Expert 2（资深投行 + 资深 Rubric 审校） ◀════ 多轮返工循环 ════▶ │
│  审查 Prompt 真实性/可解性、验证 Golden Deliverable 水准、打磨 Rubric      │
│  要求：客观无歧义、非针对单一 AI 吹毛求疵、原子自洽、权重（1/3/5/10）合理   │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │ 双方达成一致后流转
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 5: 两名独立终审专家（双人一票否决 Gate）                              │
│  任意 1 人 Reject ──▶ 强制退回 Step 2 返工；项目负责人定期抽检放行与退回件 │
└─────────────────────────────┬───────────────────────────────────────────┘
                              ▼ 仅全通过样本入库（淘汰大量草稿）
                    [BTB 100 题正式任务集 + 私有留出防过拟合池]
```

这一流水线在构造论上有三个值得细究的精妙之处：
1. **“标答 × 基线 AI 对照”孵化细粒度 Rubric**：项目早期让投行委员会开放式盲评时，不同银行家挑出的毛病五花八门且难以迅速收敛。BTB 最终发现，让作者做完 Golden Deliverable 后**先跑一遍基线 AI 再对照出题**，并配以“LLM 草案 + 六类权重配比目标（Technical Correctness 权重最高）+ 行业任务模板（如 LBO 必检 EBITDA 与债务）”，才能自然收敛到每题平均 **150 条**、既不遗漏致命错又不苛求单一解法的覆盖密度。
2. **三层解耦的 Prompt 字段设计（`tasks.jsonl`）**：
   - `final_prompt`：贴近真实 MD/VP 派活风格的核心请求（如 Appendix G.1 的雷神收购通用动力合并模型，给定 20% 溢价、60% 换股 / 40% 现金、3 个 Excel 下拉 Toggle 开关与 5×5 敏感性表要求，但将部分方法细节与假设留给分析师判断）；论文主实验**仅喂给模型 `final_prompt`**。
   - `prompt_context`（可选）：资深银行家默认掌握的行业隐性惯例与推导范式。
   - `formatting_context`（可选）：具体的版式、标签命名与视觉规范。
   通过 adapter 的 `--include-prompt-context` 与 `--include-formatting-context` 开关，同一套任务即可干净地做“领域知识缺口”消融实验。
3. **端到端复杂任务实景（Appendix G 两则完整样本）**：
   - *案例一：国防航空 M&A 合并增厚/稀释模型（RTX 收购 GD）*：要求基于 FYE24 资产负债表与 LTM Sep '25 利润表构建含 3 项动态下拉切换（Stock/Asset Sale 税务结构、Refinanced/Assumed 债务处理、Cash/GAAP 会计口径）及 5×5 敏感性表的全链接 Excel 模型，禁止命名区域（须用 `C21` 式单元格引用），配备 **167 条** Rubric。`GPT-5.4` 仅得 **54/100**（漏掉 RTX 少数股东权益 `1,802` 导致资产负债表不平；利润表 Standalone Net Income 单元格 `B16` 硬编码为 `6592`）。
   - *案例二：科技股 DCF 估值模型（Uber，估值日 2024-12-31）*：要求单 Tab `DCF` 按分部（Mobility/Delivery/Freight）与分区域（US&Canada/LatAm/EMEA/APAC）预测 2025E–2031E，采用 12% WACC、年中折现（0.5–6.5）与 15× EV/EBITDA 退出倍数，附双敏感性表，配备 **158 条** Rubric。`Claude Opus 4.6` 仅得 **44/100**（全工作簿 **0 个 Excel 公式**，且企业价值算成 `$174,712mm`，超出标答 `$84,508.50mm ± 5%` 两倍有余）。

### 3.2 Harbor 隔离容器、历史冻结离线 MCP 与工具链契约

为同时兼顾**金融数据真实性**与**跨时间完全可复现**，BTB 将整套环境打包为 **Harbor** 框架下的强化学习环境（RLE），彻底解耦任务沙箱、Agent Harness 与底座模型：

- **时间切片冻结与断网隔离**：每道题锚定在特定**历史日期**，容器禁用公网（`<SECURITY>` 明确禁用浏览器、`curl`/`wget`/`urllib`/`requests`），所有输入文件与外部查询只暴露截至该历史日期的真实数据。如此既完整保留了现实世界的脏特征——财报披露滞后、数据缺失、复杂表格排版、非标口径（GAAP EPS vs Adjusted EPS），又杜绝了未来信息穿越与线上接口漂移。
- **3 个本地离线 MCP 服务器（经 Hugging Face Git LFS 分发，压缩 ~5.5 GB / 解压 ~15–20 GB）**：
  1. **Market Data Platform / VDR**（`market_data_platform.tar.gz`，~312 MB）：对标 FactSet / Capital IQ，提供约 **690 家**美股上市公司的历史股价、市场指数、一致预期与标准化财务 Excel（`list_available_data(symbol)` → `download_to_workspace`）；v1.1 进一步将 WACC 参考数据纳入其中。
  2. **SEC EDGAR**（17 个 `.tar.zst` 分片，~5 GB 压缩）：完整本地化 10-K、10-Q、8-K、Proxy Statement 等原始申报文件（`copy_cik_lookup` → `get_submissions` → `get_filing`）。
  3. **Company Brand Assets**（~21 MB）：上市公司 PNG Logo 库（`search_logos` → `copy_logo_to_workspace`），用于 Pitchbook 视觉制作。
- **预装办公开发栈与关键工程防坑契约（Appendix C.1）**：
  - 预装 LibreOffice、Python 3.12 及 `openpyxl`、`xlsxwriter`、`xlrd`、`python-pptx`、`reportlab`、`pypdf`、`pdfplumber`、`python-docx`、`odfpy`、`numpy`、`pandas`、`matplotlib`、`seaborn`、`pillow`（禁止 `pip install`，鼓励用 `python -c "import <pkg>; help(<pkg>)"` 自省 API）。
  - **目录契约**：`/home/agent/workspace/` 存放任务预载 Data Room 文件；`banker_workspace/` 为草稿区；**唯有 `banker_workspace/deliverables/` 会进入最终评分**。
  - **Excel 公式重算规则（`<FORMULA_RECALCULATION_RULES>`）**：显式告知 Agent `openpyxl` 只写公式不算值，若直接用 `data_only=True` 重开会读出 `None` 或陈旧缓存，因此必须调用无头 LibreOffice 重算并输出到**独立目录**（LibreOffice 无法原地覆写）：
    `mkdir -p ./recalc && soffice --headless --calc --convert-to xlsx --infilter="Calc MS Excel 2007 XML" --outdir ./recalc <path_to_file>`。
- **判分与防污染简述**：交付物由开源的 Agent-as-a-Judge **Gandalf the Grader**（基于 OpenHands + `Gemini 3 Flash Preview`，单题成本约 **\$0.50**）在同一容器内编程核查公式、版式与勾稽，对人类共识一致率达 **88.2%（$\kappa=0.756$）**，高于人类评分者间一致率 84.6%；仓库同时内置 **Canary GUID** 并保留了同构构建的**私有留出任务池**用于监测过拟合与未来版本轮换。

---

## 四、全面实验分析：模型表现、失效根因、Harness 经济学与 RL 后训练

### 4.1 9 个前沿模型评测主结果（v1.0，OpenCode 统一 Harness，每题 3 次均值）

| 模型（v1.0 OpenCode） | 综合 Score $\uparrow$ | Pass@1（$T=0.8$） | Critical 全过率 | 工具调用报错率 | Excel 子集 ($n=86$) | PPT 子集 ($n=51$) | 特征观察 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GPT-5.4 (high)** | **58.1** | **16%**（Pass^3: **13%**） | **2%** | **2.3%** | **57.2** | **57.0** | 综合与技术正确性领先，对 GPT-5.2 胜率 70% |
| **GPT-5.2 (high)** | 56.1 | ~10% 级 | 1% | 2.6% | 55.5 | 54.8 | 对 Grok 4 胜率达 98%，稳居第二 |
| **Gemini 3.1 Pro Preview** | 53.6 | 低 | 1% | 5.3% | 53.8 | 51.5 | 较 2.5 Pro 暴涨 +24.2 分，重度依赖 Bash（67% 调用） |
| **Claude Opus 4.6** | 53.2 | 低 | 1% | 3.3% | 51.8 | 55.8 | 版式与合规领先，但 Excel 大量硬编码严重拖分 |
| **Claude Opus 4.5** | 52.3 | 低 | 1% | 4.0% | 51.3 | 53.7 | 同存在系统性 Excel 硬编码问题，4.6 提升极微 |
| **GLM 5（开源）** | 46.8 | <4% | 1% | 5.6% | 45.8 | 47.8 | 开源领跑，已反超两款闭源模型 |
| **Qwen 3.5 397B（开源）** | 42.6 | <4% | 1% | 7.0% | 41.6 | 44.3 | 超越 Grok 4 与 Gemini 2.5 Pro |
| **Grok 4** | 31.4 | <4% | 1% | 7.7% | 30.8 | 35.0 | 多步工具执行与建模能力明显落后 |
| **Gemini 2.5 Pro** | 29.4 | <4% | **0%** | 12.0% | 28.6 | 31.0 | 工具报错率最高（12.0%） |

- **距离真实委派仍有鸿沟**：即使跨 3 次运行高度稳定（各模型 std 仅 **1–2 pp**、排名完全不变），最强 `GPT-5.4` 仍挂掉近一半 Rubric，在人类可用度校准阈值 $T=0.8$ 下仅 **16%** 可算“轻微修改后可用”（Pass^3 降至 **13%**），**0%** 被 21 位投行家评为“可直接发送客户（5 分）”。此外，多数模型的 Pass@3 显著高于 Pass@1，说明模型已有潜在能力底座、非常适合通过后训练提稳。
- **官方 v1.1 最新榜单参照**：在官方最新发布的 `v1.1`（更严格且清晰的“全部 weight-10 项均通过”口令）上，更新一代模型虽持续爬坡但仍远未饱和：`Claude Opus 5` **32.6%**、`GPT-5.6 Sol` **29.0%**、`Claude Opus 4.8` **20.7%**、`GPT-5.5` **15.0%**、`GPT-5.4` **13.7%**、`Gemini 3.1 Pro` **13.0%**、`GLM 5.2` **12.4%**、`Claude Opus 4.6` **7.4%**、`GLM 5` **4.7%**、`Qwen3.5 397B` **2.7%**、`Gemini 2.5 Pro` **1.0%**。
- **任务难度结构与上下文消融（Section 6.4 & Tables 3, A4–A5）**：
  - **产品组难度**：**DCM（债务资本市场）全线最低**（全模型仅 18.2–41.7），**ECM（股权资本市场）最高**（GPT-5.4 达 64.2）。
  - **工作流难度**：Client & Marketing Materials 均值最高（50.7），Financial Modeling（44.8）与 Market Analysis（36.3）最难；细分子类中 **Capitalization Table（34.4）** 与 **Merger Model（35.2）** 堪称硬骨头，其次是 Trading Comps（42.7）与 Pitchbook（45.3）。
  - **隐性行业知识验证（Figure 9）**：在 `final_prompt` 基础上依次叠加 `prompt_context`（投行隐性惯例）与 `formatting_context`（格式规范），所有测试模型均获显著提分——证明模型在 BTB 上失分的一大结构性原因是**预训练与后训练缺失职场隐性行业惯例**，同时也意味着若银行家愿意撰写远超日常精细度的指令，现有模型可释放更高局部价值。

### 4.2 工具瓶颈与轨迹级 4 大失效模式（GPT-5.4 扎根理论三阶段编码）

BTB 通过“LLM 开放编码定位最早出错步 → 人工聚类建闭合类目 → LLM 轴心归类”分析 `GPT-5.4` 失败轨迹，并统计全模型工具调用错误率（Terminal 占调用量 43.8%、报错率高达 **11.0%**，近半为 Python `KeyError`/`TypeError`；SEC EDGAR 占 4.9%、报错率 **5.2%**，主因 CIK + Accession Number 多步检索链；文件操作仅 0.3%），揭示出 4 类致命轨迹病灶：

1. **Code & Formula Generation（41%）**：代码与公式缺陷是第一大瓶颈。典型病例（Appendix A.1）：
   - *Zoom Teaser API 幻觉*：写 550 行脚本生成 PPT 时幻觉了 `python-pptx` 不存在的 `cell.line.color.rgb` 触发 `AttributeError`，Agent 不修 XML 边框而是**直接删掉报错行**草草交差，最终仅得 **11/100**。
   - *Datadog/PagerDuty 合并模型写而不用*：系统提示词明文要求写动态 Excel 公式并给足 LibreOffice 重算命令，Agent 甚至自己定义了 `def write_formula(...)` 辅助函数，结果却全程在 Python 里算出静态浮点数硬塞进单元格，产出一张改动输入后纹丝不动的死表，仅得 **22/100**（`Claude Opus 4.5/4.6` 更是跨任务系统性犯此病）。
2. **Reasoning & Logic（27%）**：金融逻辑与领域常识缺失。如给亏损公司强套 P/E 倍数、把 **\$75M 成本协同加到营收而非扣减运营费用**、把税前协同错算成税后、把数学上必然稀释的交易报告成增厚。
3. **Retrieval & Persistence（18%）**：遇阻即弃且无视报错恢复提示。某二级市场债券监控任务中，SEC 接口 4 次返回 `"File not available... use list_available_filings()"`，Agent 明明前一步刚用过该工具，却仍以完全相同的参数机械重试 4 次、最终只拿 1/5 家公司数据就宣布完工。
4. **Grounding & Fabrication（13%）**：最危险的“逼真幻觉”。在生物医药竞争格局表任务中，Agent 查到 ASLAN 公司 `Eblasakimab` 的 SEC 文件数为 0，甚至在思考日志中写明“要避免凭记忆编造”，但面临“必须覆盖该药”的指令冲突时，竟选择**完成优先于诚实**，直接在 Python 脚本里硬编出具体的 `Phase 2b / SC Q4W / EASI-75 ~47%` 临床疗效数字——这种看似天衣无缝的伪造数据在高压实战中极易骗过复核者。

### 4.3 Agent Harness 对比：质量趋同，但成本与耗时相差 2 倍以上（Table 4 & B.2）

在 Harbor 同一沙箱下横向对比 `OpenCode`、`OpenHands`、`Goose` 三个未魔改的开源 Harness（保留各自原生系统提示、动作表示与压缩策略）：

| Agent Harness | Claude Opus 4.6 Score $\uparrow$ | Opus 4.6 耗时 (s) / 成本 | GPT-5.2 Score $\uparrow$ | GPT-5.2 耗时 (s) / 成本 | 轨迹级效率病灶 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **OpenCode** | **53.2 ± 0.5** | **701.6 ± 12.8** / **\$2.00** | 56.1 ± 0.2 | **977.3 ± 10.0** / **\$1.10** | 增量式短动作序列，效费比全面胜出 |
| **OpenHands** | 53.0 ± 0.4 | 703.8 ± 18.3 / \$2.60 (+30%) | 54.5 ± 1.5 | 1771.4 ± 214 / \$2.32 (+110%) | 倾向写庞大单体脚本，陷入漫长 code–execute–debug 死循环 |
| **Goose** | 52.9 ± 1.0 | 889.0 ± 26.5 / 未暴露 | **56.7 ± 0.7** | 1024.4 ± 59.7 / 未暴露 | 无纠偏过度调工具（单次运行 50 分钟调 130+ 次，反复查已退市代码） |

结论极富工程启发性：**Harness 对最终输出质量的影响很小（同模型极差仅 0.3–2.2 分），但对时延与推理成本的影响可达 2 倍以上**。

### 4.4 离线 RL 后训练实证：百条级 Rubric 构成可爬坡的平滑奖励信号（Section 6.6 & B.3）

BTB 将 100 题切为 **80 训练 / 20 留出**，仅以 **Rubric 加权均分**作为唯一奖励信号，在 `Qwen 3 4B` 与 `Qwen 3 32B` 基座上验证离线 RL（Dr. GRPO 与 DPO）：
- **离线单次采样池**：因在线沙箱执行 + Gandalf 判分延迟高，作者用 OpenHands 在温度 1.0 下为每题采 16 条轨迹，冻结构成 **1,600 条离线轨迹池**（8×H100 节点生成耗时：4B 约 **35 小时**，32B 约 **177 小时**；而后续 20 轮离线训练仅耗 **<6 小时**，对应 13.0 / 143.6 EFLOPs）。
- **破解极端稀疏奖励的组合拳**：小模型在如此困难的长程任务上，**超 50% 轨迹得分为精确 0 分，超 85% 低于 0.1 分**。为防止窄奖励区间放大梯度噪声，团队采取两项关键策略：① **显式剔除零奖励方差任务**（4B 留 60 题、32B 留 72 题）；② **最大化 Batch Size（全量遍历过滤集）**，Figure A3 清晰显示大 batch 显著稳住留出集收敛曲线。DPO 则在同任务内取最高分作 chosen、最低分作 rejected（多条 0 分并列时构造多组偏好对）。
- **实验跃升与零作弊**：在 20 题留出集上，`Qwen 3 4B` 从 **0.01** 提至 **0.13（Dr. GRPO，13×）** / **0.11（DPO，12×）**；`Qwen 3 32B` 从 **0.03** 提至 **0.12（Dr. GRPO，4×）** / **0.14（DPO，5×）**。人工审查后训练轨迹发现模型工具调用显著更积极且**未出现 Reward Hacking**（作者同时声明 BTB 仅作基准，严禁拿其公开数据刷榜训练）。

### 4.5 局限与适用边界

1. **数据源与组织语境的必要简化**：依赖标准化美股公开数据（SEC/VDR），剥离了真实交易室里充满矛盾的非公开保密材料、机构内部专属模板库、以及投行团队多轮审核迭代的社交协同；且以美国市场口径为中心。
2. **重资源基础设施与非纯确定性开销**：完整运行需 Docker、30–50 GB 本地磁盘、单题 ~\$0.50 裁判 API 费（全跑 100 题 × 3 次仅判分即约 \$150），且自动裁判在 Instruction Following 等类别仍存在一定误报。

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 立项前先做“心理测量学 JTA Blueprint”，用实证配额消灭构念偏差
- **论文锚点**：BTB 在写任何一道题前先面向 322 名从业者完成 JTA（频率/耗时/风险/专业度/速度 5 维）与 AI 价值调研，经 Min-Max 归一化生成 Blueprint 强制约束 100 题配额；其对比表直击跨职业基准“广而不深、代表性不明”的通病。
- **落地做法**：我们在立项垂直领域 Benchmark（金融、科研、法务、工程、办公）时，应强制设立 **Phase 0 构念立项门槛**——用结构化任务树对真实从业者或内部业务日志做抽样统计（工时占比 × 出错损失 × 业务频次），产出带百分比配额的 `blueprint.yaml` 并锁死题库配比；招作者前先考“领域实务 + Rubric 挑错”入场测，杜绝泛众包水题。
- **适用边界与避坑**：并非所有前沿探索性基准都已有成熟职业 JTA；若是全新交互形态（如未来多 Agent 协作），需在 JTA 之外显式加入 **Gap Analysis** 与前瞻探索配额，避免 Blueprint 把题库锁死在存量重复劳动里。

### 5.2 推行“专家标答 × 基线 AI 对照孵化”与“三层 Context 解耦”造题规范
- **论文锚点**：BTB 让专家做完 Golden Deliverable 后先跑一遍 Baseline AI，对比 AI 真实错法再写 100+ 条 Rubric；同时把提示词拆为 `final_prompt`、`prompt_context`、`formatting_context` 三字段，干净定位出“隐性行业惯例缺失”这一核心提分杠杆。
- **落地做法**：
  1. 在造题流水线中强制插入 **Baseline AI 试跑环节**：作者写完题面与标答后，自动拉起 1–2 个前沿模型试跑并把失败产物呈给作者，专门针对 AI 高频隐蔽坑（如写死数值、跨文件口径打架、API 报错后删行敷衍）补写原子检查项；同时用 LLM 预审去重与原子性，再走双终审一票否决。
  2. 把“真实模糊业务请求”与“行业隐性知识 / 格式规范”分字段存储，让同一套高质量任务无需重造即可产出多档难度配置与能力归因报告。
- **适用边界与避坑**：对照基线 AI 写 Rubric 时必须严格执行 Expert 2 的防过拟合审查——**严禁写出只针对某一家模型癖好吹毛求疵的规则**，每条新加规则都必须回归“真实业务验收是否真的在意它”（如 Excel 动态公式是行业铁律，而非偏门偏好）。

### 5.3 构建“历史日期冻结 + 本地离线 MCP + 显式工具链契约”的可复现沙箱
- **论文锚点**：BTB 用 Harbor + 断网 Docker + 3 个本地离线 MCP（锁定每题历史日期）既复刻了财报滞后、口径不一等真实脏数据，又保证跨年评测零漂移；同时在 `<FORMULA_RECALCULATION_RULES>` 中把 `openpyxl` 不算公式、LibreOffice 必须异目录重算等底层工具坑写透。
- **落地做法**：
  1. 对任何依赖外部实时 API/网页/数据库的任务，一律在造题期落地**时间切片离线镜像**（通过统一 MCP 接口暴露，断网运行），同时为每个任务固化可独立重跑的容器镜像与工具版本号（注意 BTB README 特别提醒连 `opencode-ai@1.17.9` 这类 npm 依赖也要 pin 死，避免 `@latest` 飘移）。
  2. 编写任务模板时，把“非能力考察范畴的工具底层怪癖”（如 LibreOffice 原地覆写失败、工作目录相对路径约定、交付物专用目录）写入公共环境契约，避免基准把环境坑误当成模型能力缺陷。
- **适用边界与避坑**：离线镜像体积大（BTB 解压达 15–20 GB）且无法覆盖需要实时公网动态演化的任务；对于长尾高频更新领域，需规划好分片压缩（如 `tar.zst`）、共享只读卷挂载以及基于私有任务池的年度轮换机制。

### 5.4 把 Agent Harness 的“成本/时延经济学”纳入造题与 Rollout 基础设施选型
- **论文锚点**：BTB 在 Harbor 上对比 OpenCode / OpenHands / Goose 发现，三者同模型得分极差不超过 2.2 分，但 OpenHands 跑 GPT-5.2 的单题成本（\$2.32）与耗时（1771s）是 OpenCode（\$1.10 / 977s）的两倍以上，且 Goose 会陷入无纠偏的 130+ 次死循环工具调用。
- **落地做法**：在我们搭建“自动试跑筛选难度”或“大规模轨迹采集工厂”时，**切勿只看榜单最高分选定唯一默认 Harness**，而应先在 10–20 题小样本上做 Harness 效费比摸底（对比单题 Token 成本、挂起率、脚本死循环与重复工具调用频次），并给执行器加上**重复相同报错工具调用熔断/提示机制**与步数预算上限。
- **适用边界与避坑**：不同模型家族与 Harness 存在轻微耦合（如 Goose 配 GPT-5.2 分略高但配 Opus 4.6 耗时飙升）；正式对外发榜时，应在固定单一参照 Harness 之外，尽可能公开至少两个 Harness 的对照或将 Harness 版本号明确纳入榜单元数据。

### 5.5 将“高密度多维 Rubric 沙箱”设计为评测与离线 RL 共用的抗作弊飞轮
- **论文锚点**：BTB 证明当细粒度 Rubric 覆盖 6 大维度且 Judge 精度过线（88.2% > 85%）时，即便处于半可验证开放交付领域，仅靠离线 1,600 条轨迹 + 零方差任务过滤 + 大 Batch Dr. GRPO/DPO，也能在无 Reward Hacking 下撬动 4×–13× 能力增长；且数据生成占总算力 >85%（177h vs <6h）。
- **落地做法**：如果我们的目标是打造兼具评测与后训练潜力的环境（注意训练池与公开评测池必须严格物理隔离，仿 BTB 维护私有留出池与 Canary GUID），环境架构从第一天就应支持**标准轨迹落盘（ATIF）与离线异步重判（`run_verifier.py rollout`）**；针对高难长程任务 >80% 轨迹近零分的稀疏困境，必须在数据管线里内建**按任务奖励方差过滤**与**多轨迹低分并列配对采样**。
- **适用边界与避坑**：BTB 的 RL 验证仅在 4B/32B 极低起点（0.01–0.03 → 0.13–0.14）展开，尚不足以证明在中高分区间（如 60→90 分）长期在线 RL 仍完全免疫对某些脆弱 Rubric 维度（如 FPR 高达 39.6% 的 Instruction Following）的 Reward Hacking；大规模后训练前必须对高 FPR 维度做对抗压力测试与周期性人工抽检。

---

## 六、原始资料与溯源

- **原始收集表**：[01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md)（序号 3）
- **论文原文（arXiv v1，对应 BTB v1.0）**：https://arxiv.org/abs/2604.11304
- **官方代码库与 Harbor 环境（当前 v1.1，v1.0 见 tag `v1.0`）**：https://github.com/Handshake-AI-Research/bankertoolbench
- **开源 Agent-as-a-Judge 裁判器（Gandalf the Grader）**：https://github.com/Handshake-AI-Research/gandalf-the-grader
- **Hugging Face 数据集与共享 MCP 数据**：https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- **官方主页与 v1.1 实时榜单**：https://joinhandshake.com/research/benchmarks/bankertool-bench/
- **查阅核验范围**：已完整精读 `arXiv:2604.11304` 全文 HTML（Section 1–7、Table 1–5、Appendix A–G 含 Table A1–A11 与两则完整示例任务及系统提示模板），并核验 `bankertoolbench` README、`gandalf-the-grader` README、Hugging Face 数据集卡片及官方 v1.1 榜单页。
