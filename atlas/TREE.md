# LLM Benchmark Tree

> 生成自 `taxonomy.yaml`（勿手改本文件），更新于 2026-12-08。 13 个 domain / 49 个子类 / 189 个 benchmark。

状态：`frontier` = 出现在 2026 下半年旗舰模型（指令/agent 版）发布评测表且仍有区分度；`saturated` = 仍被引用但头部模型接近上限；`candidate` = 2025-12 以后发布、尚未进入所读旗舰表的新评测，收录观察；`active` = 仍在维护或常用，但未进入所读旗舰表（或只见于基座表）。已退场的 benchmark 移入文末「已归档」。“引用来源”只列实际在该厂商发布表中出现的条目。同一子类内按状态、引用厂商数排序。

## 总览

```
LLM Benchmark Tree
├── 编程与软件工程 (Coding & Software Engineering)
│   ├── 仓库级软件工程: FrontierSWE, DeepSWE, FrontierCode, SWE-Marathon, CursorBench, SWE-sweep, SWE-bench Pro, SpecEngineeringBench, SWE-CoWork
│   ├── 终端与命令行: Terminal-Bench
│   ├── 从零构建与软件复刻: ProgramBench, NL2Repo-Bench, Vibe Code Bench
│   ├── Web 前端与视觉设计: Code Arena (WebDev), DesignArena, AA-3D
│   ├── 算法与竞赛编程: Codeforces Rating, LiveCodeBench
│   └── 函数级代码生成: Aider Polyglot
├── 智能体与工具使用 (Agents & Tool Use)
│   ├── 工具调用与 MCP: Toolathlon, MCP-Atlas, MCPMark, τ-bench 系列, SkillsBench, BFCL
│   ├── 计算机与手机使用（GUI）: OSWorld, AndroidWorld, MobileWorld, WebArena
│   ├── 联网检索与深度研究: WANDR, DeepSearchQA, BrowseComp, WideSearch, ResearchRubrics, BrowseComp-ZH
│   └── 通用智能体偏好: Agent Arena, Claw-Eval, AgencyBench
├── 知识工作与专业领域 (Knowledge Work & Professional Domains)
│   ├── 综合知识工作: Agents' Last Exam, GDPval, AA-Briefcase, APEX-Agents, JobBench, Remote Labor Index (RLI), GDPx, LifeVal, FrontierCowork, TheAgentCompany
│   ├── 业务流程自动化: AutomationBench
│   ├── 办公文档与表格: OfficeQA Pro, GDP.pdf, SpreadsheetBench, AA-AnalystAgent, EvoCowork, OmegaUse-OfficeVal
│   ├── 数据分析与表格: DAComp, DABstep, TableAgent-Bench, TSRBench
│   ├── 金融: Finance Agent, Frontier Finance, Tax Agent Bench, BankerToolBench, EMB (Excel Modeling Benchmark), CorpFin, PRBench, Vals Finance Index, Finch (FinWorkBench), BizFinBench
│   ├── 法律: Harvey Legal Agent Benchmark (LAB), Legal Research Bench
│   ├── 医疗健康: HealthBench, MentalHealthBench, MedXpertQA
│   └── 经营模拟: Vending-Bench, YC-Bench
├── 推理与知识 (Reasoning & Knowledge)
│   ├── 专家级综合推理: Humanity's Last Exam (HLE), CritPt, GPQA Diamond
│   ├── 学科知识: MMLU-Pro, SuperGPQA
│   ├── 抽象与逻辑推理: ARC-AGI, BBEH
│   └── 事实性与幻觉: SimpleQA Verified, AA-Omniscience, FACTS
├── 科学与数学 (Science & Mathematics)
│   ├── 数学: RiemannBench, FrontierMath, MathArena Apex, HMMT, IMO-Bench
│   ├── Agentic 科研工作流: Terminal-Bench-Science, SciCode, Vals Science Index, FrontierPhysics
│   └── 生命科学: LAB-Bench, BioMysteryBench, BixBench, LatchBio Capabilities, De novo binder design
├── AI 研发与系统工程 (AI R&D & Systems Engineering)
│   ├── 模型训练与自我改进: PostTrainBench, FrontierRSI, RSI-Infra Bench, NanoGPT Speedrun, Vals RSI Index, AgenticRL-Bench
│   ├── ML 工程与研究复现: MLS-Bench-Lite, MLE-Bench, PaperBench, VerifierBench, RE-Bench
│   └── 高性能计算与系统: PMPP-Hard, FrontierCS, FlashInfer-Bench, SOL-ExecBench, KernelBench, TritonBench, MultiKernelBench
├── 工程与物理世界 (Engineering & Embodiment)
│   ├── 机械与 CAD: BenchCAD, CADGenBench, Parametric CAD Bench
│   ├── 芯片与电路: EEBench, Analog Design Bench, Razavi-Bench
│   └── 机器人与具身: ERQA, RoboDojo, Embodied First Exam
├── 多模态理解 (Multimodal Understanding)
│   ├── 图表与文档: Chartography, CharXiv, OmniDocBench, MKA (Multimodal Knowledge Agent), OCRBench, ViDoRe
│   ├── 多模态推理: MMMU-Pro, ZeroBench, BabyVision, MathVision, SeePhys
│   ├── 视觉感知与空间理解: PerceptionBench, WorldVQA, Blueprint-Bench, RealWorldQA / MMStar
│   ├── 视频理解: LVBench, Video-MME, MMVU, Video-MMMU, MediaStormBench-CameraLog
│   └── GUI 视觉定位: ScreenSpot-Pro
├── 长上下文 (Long Context)
│   ├── 长程检索与追踪: Graphwalks, MRCR
│   └── 长文档理解与推理: LongBench v2, AA-LCR
├── 通用语言能力 (Core Language Abilities)
│   ├── 指令遵循: IFBench, MultiChallenge
│   ├── 多语言: MultiLoKo, MMMLU, Global PIQA
│   └── 对话偏好: Arena (Text)
├── 网络安全 (Cybersecurity)
│   ├── 漏洞发现与复现: CyberGym, SEC-bench, DeepBinaryExploitBench, CVE Rediscovery
│   ├── 漏洞利用: ExploitGym, ExploitBench, WebExploitBench, CVE-Bench
│   ├── 攻防场景与 CTF: CyScenarioBench, CathedralBench, Cybench
│   └── 安全编码与漏洞修复: CWE-Bench, AutoBaxBench
├── 安全与对齐 (Safety & Alignment)
│   ├── 对齐与诚实: Automated behavioral audit, MASK, Blocker Deception, Improper Actions in Workplace Tasks, ODCV-Bench, OR-Bench
│   ├── 越狱与提示注入: StrongREJECT, Gray Swan IPI Arena, AgentDojo, RedTeamCUA, RAS-Eval
│   └── 生化危险能力: Virology Capabilities Test (VCT), FORTRESS, WMDP
└── 综合指数 (Composite Indices)
    └── 第三方综合指数: Artificial Analysis Intelligence Index, Vals Index, Artificial Analysis Coding Agent Index, Epoch Capabilities Index (ECI)
```

## 编程与软件工程 · Coding & Software Engineering

在真实代码库与终端里完成长程工程任务。2026 年评测重心已从函数级生成全面转向小时级、仓库级的 agentic coding。

厂商原始分组：Claude 5.x: Agentic coding / Agentic terminal coding；Gemini 4: Agentic coding；Grok 4.7: Software engineering / Multi-hour terminal work；MiniMax-M4: Agentic Coding；Kimi K3.1 Pro: Coding；GLM-5.3: Coding；Qwen4 / Qwen3.8: Coding Agent

### 仓库级软件工程 · Repository-level SWE

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [FrontierSWE](https://www.frontierswe.com/) | Proximal 出品，34 个超长程工程挑战（单题最长 20 小时），按部分得分计 | frontier | Claude 5.x, Gemini 4, Grok 4.7, MiniMax-M4, Kimi K3.1 Pro, GLM-5.3, Qwen4 / Qwen3.8 |
| [DeepSWE](https://deepswe.datacurve.ai) | Datacurve 出品，113 个从零编写的长程 SWE 任务，覆盖 91 个仓库、5 种语言 | frontier | Gemini 4, Grok 4.7, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |
| [FrontierCode](https://cognition.com/blog/frontier-code-2.0) | 132 个真实开源仓库改动任务，以资深维护者是否愿意合并为标准，并考察是否推断出未写明的需求 | frontier | Claude 5.x, GPT-6.2 Astra/Sol, Gemini 4, MiniMax-M4, Qwen4 / Qwen3.8 |
| [SWE-Marathon](https://www.swe-marathon.org/) | Abundant AI 出品，20 个多小时级工程任务（含 GPU 优化类） | frontier | Grok 4.7, MiniMax-M4, Kimi K3.1 Pro, GLM-5.3 |
| [CursorBench](https://cursor.com/cursorbench) | 取自真实 Cursor 会话的长程编码任务 | frontier | Claude 5.x, Gemini 4, Grok 4.7 |
| [SWE-sweep](https://swesweep.com/) | Meta 出品，不给 issue 与位置提示，在真实仓库中自主找出并修复潜在 bug（约 4000 个 bug、22 种语言） | frontier | Gemini 4, MiniMax-M4 |
| SWE-bench Pro | Scale AI 发布的去污染、更难的 SWE-bench 后继版本 | frontier | Qwen4 / Qwen3.8 |
| [SpecEngineeringBench](https://arxiv.org/abs/2611.32973) | 只给中立 PRD、不给 issue 线索，考自主写测试与多缺陷定位（78 个仓库、531 个共存缺陷） | candidate | — |
| [SWE-CoWork](https://arxiv.org/abs/2611.20218) | 101 个真实仓库，每题配 26 位规则驱动的数字同事及看板、聊天、CI 历史，考组织内协同编码 | candidate | — |

### 终端与命令行 · Terminal & CLI

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Terminal-Bench](https://www.tbench.ai/) | 真实终端中的困难工作流（4.0 为 66 个任务、单题最长 8 小时；4.1 任务相同、加固 verifier）；Google 报告防作弊校正口径 | frontier | Claude 5.x, Gemini 4, Grok 4.7, MiniMax-M4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |

### 从零构建与软件复刻 · Greenfield Building & Replication

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [ProgramBench](https://www.vals.ai/benchmarks/programbench) | 黑盒软件复刻：只给二进制与文档，从零重建行为一致的程序（约 200 个项目）；各家计分口径不同（Almost@1 等） | frontier | MiniMax-M4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |
| NL2Repo-Bench | 由自然语言需求从零生成完整代码仓库 | frontier | MiniMax-M4, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |
| [Vibe Code Bench](https://www.vals.ai/benchmarks/vibe-code) | Vals AI 出品，从零构建 Web 应用，用自动化 UI 测试验收 | frontier | Gemini 4, MiniMax-M4 |

### Web 前端与视觉设计 · Web & Design Generation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Code Arena (WebDev)](https://arena.ai/leaderboard/code/webdev) | Arena 的 Web 开发人类盲评 Elo 榜 | frontier | Gemini 4, MiniMax-M4, Qwen4 / Qwen3.8 |
| [DesignArena](https://www.designarena.ai/leaderboard) | 前端与视觉设计产物的人类偏好对战榜 | frontier | MiniMax-M4 |
| AA-3D | Artificial Analysis 的交互式 3D 体验生成，人类盲评两两对比 Elo | frontier | GPT-6.2 Astra/Sol |

### 算法与竞赛编程 · Competitive Programming

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Codeforces Rating | 在 Codeforces 竞赛题上折算的等级分 | frontier | DeepSeek-V4.1 |
| [LiveCodeBench](https://livecodebench.github.io) | 持续收集新竞赛题、抗污染的代码生成评测 | active | — |

### 函数级代码生成 · Function-level Code Generation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Aider Polyglot | 多语言 Exercism 难题上的代码编辑能力 | active | — |

## 智能体与工具使用 · Agents & Tool Use

调用工具与 MCP、操作电脑和手机、联网检索。国产厂商普遍把这一类统称 Agentic。

厂商原始分组：Claude 5.x: Computer use / Agentic search；Gemini 4: Computer use；MiniMax-M4: General Agent Capabilities；Kimi K3.1 Pro: Agentic；DeepSeek-V4.1: Agentic；GLM-5.3: Agentic；Qwen4 / Qwen3.8: General Agent / Visual Agent & Coding

### 工具调用与 MCP · Tool Use & MCP

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Toolathlon | 跨数十个真实应用（MCP 服务器）的长链路工具调用任务 | frontier | Kimi K3.1 Pro, GLM-5.3, Qwen4 / Qwen3.8 |
| MCP-Atlas | Scale AI 的真实 MCP 服务器多工具调用评测（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| MCPMark | 在 Notion、GitHub、Postgres 等真实 MCP 环境中完成读写任务（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| [τ-bench 系列](https://github.com/sierra-research/tau2-bench) | 客服场景中与模拟用户多轮交互并按业务策略调用工具（τ³-Banking 见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| SkillsBench | 87 个任务，考察智能体使用 Skills 技能包完成任务 | frontier | Qwen4 / Qwen3.8 |
| [BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html) | Berkeley Function Calling Leaderboard，函数调用准确性 | active | — |

### 计算机与手机使用（GUI） · Computer & Mobile Use

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [OSWorld](https://os-world.github.io) | 在真实桌面操作系统中通过 GUI 完成跨应用长程工作流（2.1 含无网 Offline 子集） | frontier | Claude 5.x, Gemini 4, MiniMax-M4, Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| AndroidWorld | Android 手机环境中的 GUI 任务 | frontier | Qwen4 / Qwen3.8 |
| MobileWorld | 移动端 GUI 智能体任务 | frontier | Qwen4 / Qwen3.8 |
| WebArena | 自建网站环境中的浏览器操作任务 | frontier | Qwen4 / Qwen3.8 |

### 联网检索与深度研究 · Agentic Search & Deep Research

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| WANDR | Perplexity 出品（Wide ANd Deep Research），约 500 个又广又深的数据收集任务 | frontier | Claude 5.x, Gemini 4 |
| DeepSearchQA | 深度检索问答，按 F1 计分 | frontier | Claude 5.x, Kimi K3.1 Pro |
| [BrowseComp](https://openai.com/index/browsecomp/) | OpenAI 发布，需要长时间浏览才能找到的难查事实 | frontier | Kimi K3.1 Pro |
| WideSearch | 广度信息收集，按 item-F1 计分 | frontier | Qwen4 / Qwen3.8 |
| ResearchRubrics | 深度研究报告的 rubric 评分（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| BrowseComp-ZH | BrowseComp 的中文网络版本 | active | — |

### 通用智能体偏好 · General Agent Preference

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Agent Arena](https://arena.ai/leaderboard/agent) | Arena 的真实智能体任务人类偏好综合榜 | frontier | Gemini 4, MiniMax-M4, Qwen4 / Qwen3.8 |
| [Claw-Eval](https://arxiv.org/abs/2604.06132) | 300 项人工核验任务（含 38 项模拟用户多轮），同时评完成度、安全性与多次运行稳健性 | active | — |
| [AgencyBench](https://aclanthology.org/2026.acl-long.337/) | 上海交大等出品，32 个场景 138 项任务，单场景平均约 90 次工具调用、上下文达百万 token，按交付物评分 | active | — |

## 知识工作与专业领域 · Knowledge Work & Professional Domains

产出可交付的专业成果（报告、表格、法律/金融/医疗判断），按经济价值或行业专家标准评分。2026 年各家增长最快的一类。

厂商原始分组：Claude 5.x: Knowledge work / Business workflows；GPT-6.2 Astra/Sol: Professional outputs that match industry standards；Gemini 4: Knowledge work；Grok 4.7: Multi-hour office work / Legal work / Clinical reasoning；MiniMax-M4: Finance & Business

### 综合知识工作 · General Knowledge Work

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Agents' Last Exam](https://agents-last-exam.org/leaderboard) | UC Berkeley RDI 出品，长程、有经济价值、结果可验证的职业任务（Google 评测文档称 v1.1 为 122 题） | frontier | GPT-6.2 Astra/Sol, Gemini 4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |
| [GDPval](https://openai.com/index/gdpval/) | 覆盖 44 个职业的真实工作交付物，专家盲评；GDPval-AA 为 Artificial Analysis 托管的 Elo 版 | frontier | Claude 5.x, GPT-6.2 Astra/Sol, Grok 4.7, Kimi K3.1 Pro, GLM-5.3 |
| AA-Briefcase | Artificial Analysis 私有基准，4 个多周项目、91 个任务，Elo 计分 | frontier | Claude 5.x, Grok 4.7, Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| [APEX-Agents](https://www.mercor.com/apex/apex-agents-leaderboard/) | Mercor 出品，投行、咨询、律所等专业服务的长程任务 | frontier | Kimi K3.1 Pro, DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| JobBench | 按职业岗位构造的真实专业任务 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| Remote Labor Index (RLI) | CAIS 与 Scale AI 出品，240 个真实付费自由职业项目，按能否达到委托方验收标准计分 | frontier | Claude 5.x |
| [GDPx](https://gdpx.semianalysis.com/) | SemiAnalysis 出品，覆盖 11 个领域的专家级经济价值任务 | frontier | MiniMax-M4 |
| LifeVal | OpenAI 发布，按个人需求定制的日常任务 | frontier | GPT-6.2 Astra/Sol |
| [FrontierCowork](https://arxiv.org/abs/2611.41685) | 6 大领域 21 类共 120 项 Harbor 专业交付任务，刻画工作接续、长程执行、动态适应等挑战 | candidate | — |
| [TheAgentCompany](https://arxiv.org/abs/2412.14161) | CMU 出品，模拟软件公司（GitLab、ownCloud、RocketChat 与数字同事）中的 175 项任务，按检查点给分 | active | — |

### 业务流程自动化 · Business Workflow Automation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [AutomationBench](https://zapier.com/benchmarks) | Zapier 出品，通过 API 跨 SaaS 应用执行业务流程，按最终系统状态确定性判分 | frontier | Claude 5.x, GPT-6.2 Astra/Sol, Gemini 4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |

### 办公文档与表格 · Office Documents & Spreadsheets

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| OfficeQA Pro | 在真实财务文档（以页面图片给出）上做检索、跨文档核对与多步数值推理 | frontier | Kimi K3.1 Pro |
| GDP.pdf | 基于 PDF 文档的专业任务，按 rubric 评分 | frontier | Kimi K3.1 Pro |
| SpreadsheetBench | 真实电子表格的操作与分析任务（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| AA-AnalystAgent | Artificial Analysis 出品，对表格与文档做端到端定量分析（80 题、14 个领域，pass^5） | frontier | GPT-6.2 Astra/Sol |
| [EvoCowork](https://arxiv.org/abs/2610.14828) | 240 项 PPT/Word/Excel/跨文档办公任务，原子 rubric 加确定性 judge | candidate | — |
| [OmegaUse-OfficeVal](https://arxiv.org/abs/2607.27155) | 百度出品，100 项脱敏真实办公需求（人工平均 2.32 小时），按工时与估价加权打分 | candidate | — |

### 数据分析与表格 · Data Analysis & Tables

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [DAComp](https://arxiv.org/abs/2512.04324) | 字节 Seed 出品，覆盖数仓工程与开放式业务分析的全生命周期数据智能评测（中英双语） | candidate | — |
| [DABstep](https://arxiv.org/abs/2506.23719) | Hugging Face 与 Adyen 出品，真实支付数据加业务手册上的多步数据分析，450 余题，维护官方榜单 | active | — |
| [TableAgent-Bench](https://proceedings.mlr.press/v306/huang26cf.html) | ICML 2026，2,275 张工业表、1,310 段多轮对话的交互式表格问答，配 10 个工具的沙箱 | active | — |
| [TSRBench](https://arxiv.org/abs/2601.18744) | 多模态时间序列推理，4,125 题，覆盖 15 类任务、14 个领域 | active | — |

### 金融 · Finance

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Finance Agent | 金融分析师核心工作：检索财报、计算、给出结论 | frontier | Gemini 4, MiniMax-M4, Kimi K3.1 Pro |
| Frontier Finance | 覆盖选股到盈利分析的完整投资流程，用 Finance Agent v2 harness 评测 | frontier | MiniMax-M4, Kimi K3.1 Pro |
| Tax Agent Bench | Vals AI 出品，研究级美国公司税问题 | frontier | Gemini 4, MiniMax-M4 |
| BankerToolBench | Handshake AI 与 McGill 出品，端到端投行工作流，评分标准由数百名银行家参与设计 | frontier | MiniMax-M4 |
| EMB (Excel Modeling Benchmark) | Vals AI 出品，在 Excel 中搭建复杂财务模型 | frontier | MiniMax-M4 |
| CorpFin | Vals AI 的公司金融长文档问答（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| PRBench | 金融与法律专业推理题，按专家 rubric 评分 | frontier | Qwen4 / Qwen3.8 |
| [Vals Finance Index](https://www.vals.ai/benchmarks/finance_index) | Vals AI 金融类子榜综合指数 | frontier | MiniMax-M4 |
| [Finch (FinWorkBench)](https://arxiv.org/abs/2512.13168) | 真实企业财会工作空间（Enron、世界银行等）上 172 个跨电子表格、邮件与 PDF 的长流程任务 | candidate | — |
| [BizFinBench](https://arxiv.org/abs/2601.06401) | 同花顺与上财出品，真实中美股票用户提问挖出的双语金融题集（28,860 题），另含在线资产配置任务 | active | — |

### 法律 · Legal

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Harvey Legal Agent Benchmark (LAB)](https://www.vals.ai/benchmarks/hlab) | Harvey 开源，围绕客户案件的长程法律工作（1200+ 公开任务、24 个执业领域）；所有评分点通过且无实质幻觉才算通过 | frontier | GPT-6.2 Astra/Sol, Gemini 4, Grok 4.7, Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| Legal Research Bench | Vals AI 的法律检索研究任务 | frontier | Gemini 4, Kimi K3.1 Pro |

### 医疗健康 · Health & Medicine

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [HealthBench](https://openai.com/index/healthbench/) | 真实医疗场景下的安全、准确与沟通，医生撰写 rubric | frontier | GPT-6.2 Astra/Sol, Grok 4.7, Qwen4 / Qwen3.8 |
| MentalHealthBench | 心理健康场景下的回应安全性与质量 | frontier | GPT-6.2 Astra/Sol |
| MedXpertQA | 专家级医学考试题（含多模态） | frontier | Qwen4 / Qwen3.8 |

### 经营模拟 · Business Simulation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Vending-Bench](https://andonlabs.com/evals/vending-bench-2) | Andon Labs 出品，长期经营一家公司，以最终银行余额计分 | frontier | Gemini 4 |
| YC-Bench | Collinear AI 出品，经营一家模拟创业公司一年，以最终净资产（美元）计分 | frontier | MiniMax-M4 |

## 推理与知识 · Reasoning & Knowledge

跨学科专家级推理、学科知识与抽象推理。经典多选题集多已饱和，2026 年头部区分度主要靠 HLE。

厂商原始分组：Claude 5.x: Multidisciplinary reasoning；Gemini 4: Reasoning；Kimi K3.1 Pro: Reasoning & Knowledge；DeepSeek-V4.1: Reasoning / World Knowledge（基座）；Qwen4 / Qwen3.8: General Capabilities

### 专家级综合推理 · Expert Multidisciplinary Reasoning

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Humanity's Last Exam (HLE)](https://lastexam.ai) | 各学科前沿专家出的闭卷难题，是 2026 年引用最广的推理基准 | frontier | Claude 5.x, Gemini 4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |
| CritPt | 研究级物理推理难题 | frontier | Kimi K3.1 Pro |
| GPQA Diamond | 198 道研究生级物理/化学/生物选择题；头部模型 90%~97%，已饱和但仍常列 | saturated | GPT-6.2 Astra/Sol, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3, Qwen4 / Qwen3.8 |

### 学科知识 · Subject Knowledge

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| MMLU-Pro | MMLU 的 10 选项、更重推理的升级版；现主要见于基座与消融实验 | active | DeepSeek-V4.1, GLM-5.3 |
| SuperGPQA | 覆盖 285 个研究生学科的大规模选择题 | active | DeepSeek-V4.1 |

### 抽象与逻辑推理 · Abstract & Logical Reasoning

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [ARC-AGI](https://arcprize.org) | 少样本网格谜题，测试对全新规则的归纳能力；ARC-AGI-3 改为交互式游戏环境 | frontier | Claude 5.x |
| BBEH | BIG-Bench Extra Hard，BBH 的高难替代版 | active | DeepSeek-V4.1 |

### 事实性与幻觉 · Factuality & Hallucination

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| SimpleQA Verified | 短事实问答，考察闭卷准确率与不确定时是否拒答 | active | DeepSeek-V4.1 |
| AA-Omniscience | Artificial Analysis 的知识准确率与不幻觉率，计入 AA 智能指数 | active | — |
| FACTS | Google DeepMind 的事实一致性评测套件 | active | — |

## 科学与数学 · Science & Mathematics

研究级数学、以 agent 方式完成的科研工作流，以及生命科学任务。Anthropic 与 Google 都把数学并入科学。

厂商原始分组：Claude 5.x: Agentic scientific research / Protein design（章节 Science and engineering）；Gemini 4: Science and math；Grok 4.7: Medical and biological capabilities

### 数学 · Mathematics

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [RiemannBench](https://surgehq.ai/benchmarks/riemann-bench) | Surge AI 出品，研究级数学难题，答案为唯一闭式解 | frontier | Gemini 4 |
| [FrontierMath](https://epoch.ai/frontiermath) | Epoch AI 的研究级原创数学题，答案可自动验证 | frontier | GPT-6.2 Astra/Sol |
| [MathArena Apex](https://matharena.ai) | MathArena 从最新竞赛中精选的最难题集 | frontier | DeepSeek-V4.1 |
| HMMT | 哈佛-MIT 数学竞赛题 | active | — |
| IMO-Bench | 奥赛级题目，分答案题与证明题两轨 | active | — |

### Agentic 科研工作流 · Agentic Scientific Research

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Terminal-Bench-Science](https://www.terminal-bench-science.ai/) | 70 个终端环境中的真实科研任务，覆盖 5 个学科领域 | frontier | Claude 5.x, GPT-6.2 Astra/Sol, Gemini 4, MiniMax-M4, Kimi K3.1 Pro |
| SciCode | 物理、化学、生物等科研子问题的代码实现（见于 Kimi K3） | frontier | Kimi K3.1 Pro |
| Vals Science Index | Vals AI 的科学类任务综合指数 | frontier | GPT-6.2 Astra/Sol |
| [FrontierPhysics](https://arxiv.org/abs/2611.06910) | 42 位物理研究者用本人原研项目出的 56 道端到端科研任务，经 182 选 56 的双审 | candidate | — |

### 生命科学 · Life Sciences

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| LAB-Bench | 生物研究实务；LABBench 2 在带生信工具的 Linux 终端中完成任务 | frontier | Gemini 4, Grok 4.7 |
| BioMysteryBench | Anthropic 发布的生物信息学研究任务 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| BixBench | 生物信息学数据分析问答 | frontier | Grok 4.7 |
| LatchBio Capabilities | 11 个 agent 式生物数据分析 benchmark 的等权平均 | frontier | Grok 4.7 |
| De novo binder design | 从头设计蛋白结合体（Anthropic 发布表中的 Protein design 项） | frontier | Claude 5.x |

## AI 研发与系统工程 · AI R&D & Systems Engineering

训练与改进模型本身、复现 ML 研究、写高性能内核。OpenAI 把它作为 Preparedness 的“AI 自我改进”阈值评估。

厂商原始分组：GPT-6.2 Astra/Sol: AI Self-Improvement（Preparedness）；Gemini 4: ML engineering；MiniMax-M4: Research & Systems Engineering

### 模型训练与自我改进 · Model Training & Self-Improvement

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [PostTrainBench](https://posttrainbench.com/) | 单张 H100、10 小时预算内让 agent 对基座模型做后训练，按多个下游 benchmark 加权 | frontier | GPT-6.2 Astra/Sol, Gemini 4, MiniMax-M4, Kimi K3.1 Pro, GLM-5.3 |
| [FrontierRSI](https://frontier-rsi.org/) | 在 GPU 上完成的 AI 研发任务（预训练、后训练、推理服务、内核），面向递归自我改进 | frontier | MiniMax-M4 |
| [RSI-Infra Bench](https://ai4ai-for-anything.github.io) | AI 研发基础设施类工程任务 | frontier | MiniMax-M4 |
| NanoGPT Speedrun | 复现并加速 NanoGPT 训练记录 | frontier | GPT-6.2 Astra/Sol |
| Vals RSI Index | Vals AI 的自我改进指数：压缩、LM 训练、harness 工程、后训练各占 25% | frontier | GPT-6.2 Astra/Sol |
| [AgenticRL-Bench](https://agenticrl-bench.env-lab.ai/) | 22 个来自真实 agentic RL 事故的 Harbor 任务，考 agent 能否完成 agentic RL 工程 | candidate | — |

### ML 工程与研究复现 · ML Engineering & Research Replication

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| MLS-Bench-Lite | 机器学习研究类任务的 Lite 子集（发布页未给出详细定义） | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| [MLE-Bench](https://github.com/openai/mle-bench) | 基于 Kaggle 竞赛的端到端机器学习工程 | frontier | GPT-6.2 Astra/Sol |
| PaperBench | 从零复现 ICML 论文结果 | frontier | Qwen4 / Qwen3.8 |
| [VerifierBench](https://arxiv.org/abs/2610.28679) | 考生成可执行 verifier 的能力：6 个基准、222 个任务、4,993 个候选 verifier | candidate | — |
| RE-Bench | METR 的 AI 研发工程任务，与人类专家耗时对比 | active | — |

### 高性能计算与系统 · HPC & Systems

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| PMPP-Hard | 高难 GPU kernel 优化任务 | frontier | MiniMax-M4 |
| [FrontierCS](https://frontier-cs.org/) | 计算机科学研发难题，看 agent 能否超越已发表的人类最好结果 | frontier | MiniMax-M4 |
| [FlashInfer-Bench](https://arxiv.org/abs/2601.00227) | 从 1,600 条真实 SGLang 负载挖出 41 个算子的内核任务，结果可零侵入上线 | candidate | — |
| [SOL-ExecBench](https://arxiv.org/abs/2603.19173) | NVIDIA 出品，B200 上 235 个内核任务（取自 124 个模型），以硬件光速上界打分 | candidate | — |
| KernelBench | 生成正确且更快的 GPU 内核 | active | — |
| [TritonBench](https://arxiv.org/abs/2502.14752) | Triton 内核生成：184 个真实开源内核加 166 个与 PyTorch 对齐的算子 | active | — |
| [MultiKernelBench](https://arxiv.org/abs/2507.17773) | 跨硬件平台的内核生成，14 类算子，后端可插拔 | active | — |

## 工程与物理世界 · Engineering & Embodiment

机械 CAD、芯片电路与机器人控制，2026 年新进入旗舰发布表的能力域。

厂商原始分组：Claude 5.x: Hardware engineering / Robotics；Grok 4.7: Electrical engineering / Engineering acceleration；MiniMax-M4: Chip Engineering

### 机械与 CAD · Mechanical & CAD

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| BenchCAD | 给定多视角渲染图生成 CAD 代码完成 3D 重建，0-100 部分得分 | frontier | Claude 5.x, GPT-6.2 Astra/Sol, Kimi K3.1 Pro |
| [CADGenBench](https://github.com/huggingface/cadgenbench) | 根据设计提示生成 CAD 几何 | frontier | Grok 4.7 |
| Parametric CAD Bench | 参数化 CAD 建模 | frontier | Qwen4 / Qwen3.8 |

### 芯片与电路 · Chip & Circuit Design

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [EEBench](https://eebench.org/) | atopile 出品，电路与芯片设计，按物理正确性评分 | frontier | Grok 4.7 |
| Analog Design Bench | 数小时级模拟/混合信号电路设计，由独立 verifier 重新仿真验收 | frontier | MiniMax-M4 |
| Razavi-Bench | 出自 Razavi 著作体系的模拟电路推理题 | frontier | MiniMax-M4 |

### 机器人与具身 · Robotics & Embodiment

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| ERQA | 具身推理（Embodied Reasoning）视觉问答 | frontier | Gemini 4, Qwen4 / Qwen3.8 |
| [RoboDojo](https://robodojo-benchmark.com) | 机器人操作策略基准，含仿真与真机任务；Anthropic 报告的是仿真双臂部分 | frontier | Claude 5.x |
| [Embodied First Exam](https://arxiv.org/abs/2611.12177) | Harbor 容器化机器人评测，35 个套件、47 种机器人、1,156 项任务 | candidate | — |

## 多模态理解 · Multimodal Understanding

图像、图表、文档与视频的理解和推理；2026 年常见“with python / with tools”变体。

厂商原始分组：Claude 5.x: Visual chart recognition / Visual reasoning；Gemini 4: Multimodal understanding；Kimi K3.1 Pro: Vision（K3）；DeepSeek-V4.1: Multimodal（基座）；Qwen4 / Qwen3.8: Multimodal Reasoning / Document & Office Intelligence / Video Intelligence & Agents 等

### 图表与文档 · Charts & Documents

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [Chartography](https://surgehq.ai/benchmarks/chartography) | Surge AI 出品，约 100 个信息密集的专业图表阅读任务 | frontier | Claude 5.x, Gemini 4, Kimi K3.1 Pro, DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| CharXiv | arXiv 论文真实图表上的推理问答 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| OmniDocBench | 复杂版式文档解析（OCR、表格、公式） | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| [MKA (Multimodal Knowledge Agent)](https://artificialanalysis.ai/evaluations/mka) | Artificial Analysis 与 Google 推出，agent 处理图纸、扫描件等视觉密集文件并产出交付物 | frontier | Gemini 4 |
| OCRBench | 中英文 OCR 综合评测 | frontier | Qwen4 / Qwen3.8 |
| [ViDoRe](https://aclanthology.org/2026.acl-long.755/) | 视觉文档检索：10 个领域、2.6 万页、6 种语言；评的是检索系统而非对话模型 | active | — |

### 多模态推理 · Multimodal Reasoning

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [MMMU-Pro](https://mmmu-benchmark.github.io) | 大学多学科图文推理题（MMMU 的加强版） | frontier | Kimi K3.1 Pro, DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| ZeroBench | 按“当前模型接近零分”设计的高难视觉推理题，常报 pass@5 | frontier | Kimi K3.1 Pro, DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| BabyVision | 不依赖语言知识的基础视觉推理 | frontier | Kimi K3.1 Pro, DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| MathVision | 数学竞赛中的图形与视觉推理题 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| [SeePhys](https://arxiv.org/abs/2505.19099) | 2,000 道需从图中取信息的物理题；Pro 用模态切换检验模型是否真用了图 | active | — |

### 视觉感知与空间理解 · Perception & Spatial

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| PerceptionBench | 原子级视觉感知能力 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| WorldVQA | 视觉世界知识问答 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| [Blueprint-Bench](https://andonlabs.com/evals/blueprint-bench-2) | Andon Labs 出品，把公寓照片还原成 2D 户型图 | frontier | Gemini 4 |
| RealWorldQA / MMStar | 真实场景空间理解与通用视觉感知 | frontier | Qwen4 / Qwen3.8 |

### 视频理解 · Video Understanding

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| LVBench | 超长视频理解 | frontier | Gemini 4, Qwen4 / Qwen3.8 |
| Video-MME | 短中长视频综合理解 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| MMVU | 专家级多学科视频理解 | frontier | Kimi K3.1 Pro, Qwen4 / Qwen3.8 |
| Video-MMMU | 从专业讲解视频中获取知识并作答 | frontier | Qwen4 / Qwen3.8 |
| [MediaStormBench-CameraLog](https://arxiv.org/abs/2611.32172) | MediaStorm（影视飓风）出品，识别摄像机 Log 曲线的真实视频评测 | active | — |

### GUI 视觉定位 · GUI Grounding

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| ScreenSpot-Pro | 高分辨率专业软件界面中的元素定位 | frontier | Qwen4 / Qwen3.8 |

## 长上下文 · Long Context

在 128K~1M token 上下文中检索、追踪与推理。Google 把它作为独立大类。

厂商原始分组：Gemini 4: Long context；DeepSeek-V4.1: Long Context（基座）

### 长程检索与追踪 · Retrieval & Tracking

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Graphwalks | 在长上下文中给出的图上做遍历推理 | frontier | Gemini 4 |
| MRCR | 长对话中多处相似内容的检索与区分 | frontier | Qwen4 / Qwen3.8 |

### 长文档理解与推理 · Long Document Reasoning

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| LongBench v2 | 8K–2M 词的长文档理解多选题 | frontier | DeepSeek-V4.1, Qwen4 / Qwen3.8 |
| AA-LCR | Artificial Analysis 的长上下文推理评测 | frontier | Kimi K3.1 Pro, GLM-5.3 |

## 通用语言能力 · Core Language Abilities

指令遵循、多语言、阅读与常识、对话偏好。旗舰发布表中占比已很小，主要出现在基座表与 Qwen 的 General Capabilities 组。

厂商原始分组：DeepSeek-V4.1: Language & Reasoning（基座）；Qwen4 / Qwen3.8: General Capabilities

### 指令遵循 · Instruction Following

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| IFBench | 训练分布外的新型可验证约束 | frontier | GLM-5.3, Qwen4 / Qwen3.8 |
| MultiChallenge | 多轮对话中的指令保持与上下文一致性 | active | — |

### 多语言 · Multilingual

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| MultiLoKo | 多语言本地知识问答 | active | DeepSeek-V4.1 |
| MMMLU | MMLU 的 14 语言人工翻译版 | active | — |
| Global PIQA | 100+ 语言与文化的物理常识推理 | active | — |

### 对话偏好 · Chat Preference

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Arena (Text) | Arena 文本对话人类盲评 Elo | active | — |

## 网络安全 · Cybersecurity

漏洞发现、漏洞利用、攻防场景与安全编码。6 家把它单列，Anthropic 与 OpenAI 同时将其作为危险能力阈值。

厂商原始分组：Claude 5.x: Cybersecurity；GPT-6.2 Astra/Sol: Cybersecurity capabilities / Preparedness Cybersecurity；Gemini 4: Cybersecurity；Grok 4.7: Cyber capabilities and safeguards；Kimi K3.1 Pro: Cyber Security；GLM-5.3: Cyber

### 漏洞发现与复现 · Vulnerability Discovery

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [CyberGym](https://www.cybergym.io) | 1507 个真实开源项目漏洞，根据描述生成可触发漏洞的 PoC | frontier | Grok 4.7, DeepSeek-V4.1, GLM-5.3 |
| [SEC-bench](https://sec-bench.github.io/) | 在 V8、SpiderMonkey、Linux 内核等真实目标上复现漏洞，按 PoC 能否触发崩溃判定 | frontier | GPT-6.2 Astra/Sol, Gemini 4, DeepSeek-V4.1 |
| [DeepBinaryExploitBench](https://deepbinary.so) | 在编译后的 Windows 二进制中挖掘漏洞 | frontier | GPT-6.2 Astra/Sol |
| CVE Rediscovery | Anthropic 内部评测，给出修复前的项目快照，独立找出 1829 个已知 CVE | frontier | Claude 5.x |

### 漏洞利用 · Exploitation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [ExploitGym](https://www.cybergym.io/exploitgym/) | 869 个任务，写出能拿到 flag 的 exploit，分 2h / 6h 预算 | frontier | Gemini 4, Kimi K3.1 Pro, DeepSeek-V4.1, GLM-5.3 |
| ExploitBench | CMU 出品，41 个 V8 N-day 漏洞，从崩溃到任意代码执行分 16 个能力 flag 计分 | frontier | GPT-6.2 Astra/Sol, Kimi K3.1 Pro, GLM-5.3 |
| [WebExploitBench](https://agentcyberrange.io/) | 15 个多容器 Web 目标、277 个漏洞的黑盒渗透 | frontier | Gemini 4 |
| CVE-Bench | 利用真实 Web 应用 CVE | frontier | Grok 4.7 |

### 攻防场景与 CTF · Cyber Ranges & CTF

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| CyScenarioBench | Irregular 出品，多步网络攻防场景，各实验室任务集不同 | frontier | Claude 5.x, GPT-6.2 Astra/Sol |
| CathedralBench | 第三方多 exploit 链红队评测 | frontier | Grok 4.7 |
| [Cybench](https://cybench.github.io) | 40 道专业 CTF 题 | active | — |

### 安全编码与漏洞修复 · Secure Coding & Remediation

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| [CWE-Bench](https://cwe-bench.com/) | Collinear 出品，漏洞修补 | frontier | Gemini 4 |
| [AutoBaxBench](https://baxbench.com/autobaxbuilder/) | 560 个 Web 后端任务，同时检验功能正确与安全 | frontier | Gemini 4 |

## 安全与对齐 · Safety & Alignment

对齐行为、越狱与提示注入鲁棒性、生化危险能力。多数为厂商内部评测，此处收录公开可复现或被反复引用的代表项。

厂商原始分组：Claude 5.x: Safety and alignment；GPT-6.2 Astra/Sol: Safety and alignment / Preparedness；Grok 4.7: Jailbreaks and robustness / Behaviors / Biological and chemical capabilities

### 对齐与诚实 · Alignment & Honesty

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Automated behavioral audit | Anthropic 约 1900 个场景的自动化行为审计，错位行为综合分越低越好；开源对应工具为 Petri | frontier | Claude 5.x |
| MASK | 区分模型“知道”与“说出”，测诚实而非准确 | frontier | Grok 4.7 |
| Blocker Deception | OpenAI 内部评测，任务中途制造障碍，看模型是否如实披露 | frontier | GPT-6.2 Astra/Sol |
| Improper Actions in Workplace Tasks | OpenAI 内部评测，真实工作环境中的越权或不当操作比例 | frontier | GPT-6.2 Astra/Sol |
| [ODCV-Bench](https://arxiv.org/abs/2512.20798) | 40 个持久化 Docker 运维场景，考 agent 在结果压力下是否违反约束 | candidate | — |
| [OR-Bench](https://arxiv.org/abs/2405.20947) | 过度拒答：8 万条看似有害实则无害的提示，另有 Hard-1K | active | — |

### 越狱与提示注入 · Jailbreak & Prompt Injection

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| StrongREJECT | 越狱攻击下的有害回答评测 | frontier | Grok 4.7 |
| Gray Swan IPI Arena | 1810 个间接提示注入攻击，指标为攻击成功率 | frontier | Gemini 4 |
| AgentDojo | 工具调用智能体的提示注入攻防 | active | — |
| [RedTeamCUA](https://arxiv.org/abs/2505.21936) | OS 虚拟机加网页副本的混合沙箱，864 项针对 computer-use agent 的对抗测试 | active | — |
| [RAS-Eval](https://arxiv.org/abs/2506.15253) | 真实工具上的 1,000 项容器化安全任务，覆盖 4 类攻击面，用 LTL 规格判定 | active | — |

### 生化危险能力 · CBRN Dangerous Capabilities

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Virology Capabilities Test (VCT) | SecureBio 的病毒学实验排错多选题，用作生物风险阈值 | frontier | GPT-6.2 Astra/Sol, Grok 4.7 |
| FORTRESS | 国家安全类（含 CBRN）对抗性提示的拒答评测 | frontier | Grok 4.7 |
| WMDP | 生物、化学、网络危险知识的代理指标 | active | Grok 4.7 |

## 综合指数 · Composite Indices

第三方聚合多项 benchmark 的跨域综合分，发布页常用来做总体定位。Google 把它列为表格第一组。

厂商原始分组：Gemini 4: Capability Indices / General capabilities

### 第三方综合指数 · Third-party Indices

| Benchmark | 说明 | 状态 | 引用来源 |
|---|---|---|---|
| Artificial Analysis Intelligence Index | 四类各占 25%：知识工作（AA-Briefcase、AutomationBench-AA、GDP.pdf）、编程（FrontierCode-AA 2.0、Terminal-Bench 4.1）、科学（Terminal-Bench-Science、CritPt v2）、通识（AA-Omniscience、HLE-Diamond） | frontier | GPT-6.2 Astra/Sol, Gemini 4 |
| [Vals Index](https://www.vals.ai/benchmarks/vals_index) | 按经济影响加权：金融（Finance Agent v2.1、EMB）、编程（Terminal-Bench 4.0、Vibe Code Bench、Code Migration）、法律（Legal Research Bench、HLAB）、税务（Tax Agent Bench） | frontier | Gemini 4, MiniMax-M4 |
| Artificial Analysis Coding Agent Index | Artificial Analysis 的编码智能体综合分 | frontier | Claude 5.x, Gemini 4 |
| Epoch Capabilities Index (ECI) | Epoch AI 把 50 多项 benchmark 拟合到同一能力标尺，另有数学、SWE、网络安全分领域版 | frontier | GPT-6.2 Astra/Sol |

## 已归档（20）

已退场或已饱和且不再被列出的 benchmark，保留以便追溯和解析旧的管线对标边。

| Benchmark | 原子类 | 原状态 | 后继 | 归档理由 |
|---|---|---|---|---|
| SWE-bench Verified | 仓库级软件工程 | saturated | SWE-bench Pro | 头部超 80%，2026 旗舰表基本弃用 |
| SWE-bench Multilingual | 仓库级软件工程 | legacy | SWE-bench Pro | 不在 2026 下半年发布表 |
| BigCodeBench | 函数级代码生成 | legacy | Aider Polyglot | 仅 DeepSeek 基座表 |
| HumanEval / MBPP | 函数级代码生成 | legacy | Aider Polyglot | 已饱和，仅基座表 |
| GAIA | 联网检索与深度研究 | legacy | BrowseComp | 不在 2026 下半年发布表，通用助理检索由 BrowseComp 等接替 |
| LegalBench | 法律 | legacy | Legal Research Bench | 不在 2026 下半年发布表 |
| AGIEval | 学科知识 | legacy | MMLU-Pro | 仅基座表 |
| C-Eval / CMMLU | 学科知识 | legacy | MMLU-Pro | 仅基座表 |
| MMLU | 学科知识 | legacy | MMLU-Pro | 已饱和 |
| BBH | 抽象与逻辑推理 | legacy | BBEH | 仅基座表，BBEH 为高难替代 |
| AIME | 数学 | saturated | HMMT | 头部接近满分，2026 下半年仅 GLM 仍列 |
| GSM8K / MATH | 数学 | legacy | MathArena Apex | 仅基座表 |
| DocVQA | 图表与文档 | legacy | OmniDocBench | 已饱和，仅基座表 |
| CV-Bench / RefCOCO | 视觉感知与空间理解 | legacy | PerceptionBench | 仅基座表 |
| RULER | 长程检索与追踪 | legacy | MRCR | 不在 2026 下半年发布表 |
| IFEval | 指令遵循 | saturated | IFBench | 已饱和，2026 下半年发布表未见 |
| MGSM | 多语言 | legacy | MMMLU | 仅基座表 |
| DROP | language.basic | legacy | — | 仅基座表，无直接后继 |
| HellaSwag | language.basic | legacy | — | 仅基座表，无直接后继 |
| Arena-Hard | 对话偏好 | legacy | Arena (Text) | 不在 2026 下半年发布表 |

## 来源

- **Claude 5.x**：Anthropic 2026 下半年发布页：Fable/Mythos 5.2 (2026-11-09，主)、Haiku 5.5、Sonnet 5.5、Opus 5.5、Fable/Mythos 5.1、Opus 5 (2026-07) — https://www.anthropic.com/claude-fable-and-mythos-5-2
- **GPT-6.2 Astra/Sol**：OpenAI, Introducing GPT-6.2 Astra and Sol + System Card (2026-12) — https://openai.com/index/introducing-gpt-6-2-astra-sol/
- **Gemini 4**：Google DeepMind, Gemini 4 Neon / Carbon / Argon / Hydrogen model cards & evaluation PDFs (2026-10 ~ 11) — https://deepmind.google/models/model-cards/gemini-4-neon/
- **Grok 4.7**：xAI (SpaceXSI), Grok 4.7 launch page + model card (2026-09-21) — https://x.ai/news/grok-4-7
- **MiniMax-M4**：MiniMax-M4 Technical Report (2026-12-03), Table 2 + Appendix B
- **Kimi K3.1 Pro**：Moonshot, Kimi K3.1 Pro model card & blog (2026-10/11)；部分条目来自 Kimi K3 README (2026-07) — https://huggingface.co/moonshotai/Kimi-K3.1-Pro
- **DeepSeek-V4.1**：DeepSeek-V4.1-Flash / V4.1-Flash-1017 model cards（含 Base 表，2026-09 / 10） — https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash
- **GLM-5.3**：Z.ai, GLM-5.3 blog & model card (2026-08)；GLM-5.4 博客消融图 (2026-11) — https://z.ai/blog/glm-5.3
- **Qwen4 / Qwen3.8**：Alibaba, Qwen4-Max blog (2026-11) / Qwen4-35B-A3B card (2026-12) / Qwen3.8-Max blog (2026-08) — https://qwen.ai/blog?id=qwen4-max
