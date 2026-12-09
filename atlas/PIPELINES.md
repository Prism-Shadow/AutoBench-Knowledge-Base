# LLM 数据管线树

> 生成自 `pipelines.yaml`（勿手改本文件），更新于 2026-12-08。 14 个 domain / 55 个子类 / 547 条管线（数据+代码 169、仅数据 97、仅代码 65、需申请 7、仅论文 209）。 详细论证见 `reports/数据管线与数据集全景.md`。

骨架与 benchmark 树（`TREE.md`）相同：同一套 domain 与子类 id，另加「跨域基础设施」。每条管线用 `mirrors` 指向它能复刻、刷新或有训练增益的 benchmark。189 个 benchmark 中 133 个至少有一条对应管线，其中 120 个有公开（非仅论文）的管线；其余 56 个是缺口。

标签：产物 `env` 可执行环境、`traj` 轨迹 / SFT、`rl` 可验证题库、`eval` 评测集、`gen` 程序化生成器、`tool` 框架 / 格式；来源 `mined` 真实挖掘、`synth` LLM 合成、`evolved` 种子演化、`reverse` 逆向合成、`human` 人工编写、`procedural` 程序化；判分 `exec` 执行测试、`state` 终态检查、`formal` 形式验证、`match` 答案匹配、`sim` 仿真、`rubric` rubric / LLM 评审、`human` 人工评判、`pref` 偏好对战；开放 `full` 数据+代码、`data` 仅数据、`code` 仅代码、`gated` 需申请、`paper` 仅论文

## 总览

```
LLM 数据管线树
├── 跨域基础设施 (Cross-domain infrastructure)
│   ├── 自动造基准: metabench, GoldenSwag, Adversarial Filtering (HellaSwag), EvalOpt, Benchmarks' Last Exam, TraceDance, BenchBench, Agent-AutoBench, MiniMax-M4 MSynth + Mill, Benchmark Factory, AutoBenchmark, AutoSciBench, EvalResearchBench (ERB), MetaBench-Harness, Benchmark Agent, EnvAudit
│   ├── 环境格式与环境库: Harbor (+ Harbor Hub, adapters, registry), NVIDIA NeMo Gym, OpenEnv, Agent Data Protocol (ADP), SkyRL / SkyRL-Gym, Prime Intellect verifiers + Environments Hub (+ prime-rl), gbench
│   ├── 数据飞轮: OpenClaw-RL, NVIDIA Data Flywheel Foundational Blueprint
│   ├── 通用后训练配方: OpenThoughts3 (OpenThoughts 1–3 / OpenThinker3), OpenThoughts-Agent (OT-Agent), Olmo 3 / Olmo 3.1 + Dolci post-training suite, SmolLM3 / SmolTalk2, Tülu 3, Magpie, SYNTHETIC-1 / SYNTHETIC-2, Llama-Nemotron / Nemotron post-training datasets (v1, v2, v3), Rufus-Air, Soft-SVeRL
│   ├── 数据处理框架: NeMo Data Designer, DataFlow + DataFlow-Agent, Data-Juicer 2.0, NVIDIA NeMo Curator, Distilabel, DataTrove
│   └── 预训练语料与数据评估: FineWeb2, Dolma / Dolma 3, Nemotron-CC, DCLM (DataComp-LM), FineWeb / FineWeb-Edu, The Stack v2, open-sci-ref (0.01 → 0.02), MegaMath, DataDecide
├── 编程与软件工程 (Coding & Software Engineering)
│   ├── 仓库级软件工程: Longtail-SWE, SWE-rebench V2, SERA / Soft-Verified Generation (SVG), SWE-gen, SWE-bench-Live (RepoLaunch), SWE-smith, Multi-SWE-bench / Multi-SWE-RL, SWE-ZERO / SWE-HERO, CoderForge-Preview, SWE-Bench Pro, SWE-rebench, R2E-Gym (SYNGEN), SWE-Gym, Repo2RLEnv (FineEnvs), SWE-Lego, Tev / Tev-Gym, SWE-Hub, SWE-Stream, Open-SWE-Traces, daVinci-Env / OpenSWE, SWE-Next, Scale-SWE (Immersion in the GitHub Universe), SWE-Universe, Self-Play SWE-RL (SSR), BugPilot, SWE-Mirror, KAT-Coder-V2.5 AutoBuilder / KwaiClawEnv, SWE-Craft
│   ├── 终端与命令行: Tmax, TerminalTraj, SETA (SETA-Synth / SETA-Evol), Nemotron-Terminal (Terminal-Corpus / Terminal-Task-Gen), TermiGen, Envs-FORGE, TerminalHorizon, CLI-Universe, Terminal-World, LiteCoder-Terminal, SkillSynth, CLI-Gym, Endless Terminals
│   ├── 从零构建与软件复刻: ProgramGen, NL2Repo-Bench, MindForge, RepoFactory + Environment Evolution Loop, ProgramGym (Program-Env), DeNovoSWE, SWE-Playground
│   ├── Web 前端与视觉设计: ArtifactsBench, VinciCoder, WebGen-Bench / WebGen-Instruct + WebGen-Agent, WebDev Arena preference-10k, UI2Code^N, WebCoder / Webdev-World, WebVibe-32K, InterWebCoder, WebGrader
│   ├── 算法与竞赛编程: X-Coder, CodeContests-O, LiveCodeBench Pro, OpenCodeReasoning / OCR-II, open-r1/codeforces, rStar-Coder, AutoCode
│   └── 函数级代码生成: OpenCodeInstruct, KodCode, AceCoder, SelfCodeAlign
├── 智能体与工具使用 (Agents & Tool Use)
│   ├── 工具调用与 MCP: Davinci-Tool / Davinci-ToolData, SkillGym (ECNU), SAP (State-Guided Data Synthesis with Argument Provenance), Data Turnstile, GAIS (Grounded Agentic Interaction Synthesis), EnvScaler, MCP-Flow, SkillGym (MBZUAI), SPADE, daVinci-Agency, ASTRA, LoopTool, TOUMAII / TOUMAII-Gen, SynthTools, MidTool / MidTool-Mix, Toucan, SKT, ToolACE, APIGen / xLAM-60k, EvoMCP, Agent World Model (AWM), ToolSpace, EnvOpt, SkillCorpus, TRACE (Capability-Targeted Agentic Training), CoEvolve, SYNTHAGENT (Mock Worlds, Real Skills), GenEnv, Agent-Reflex, MIMESIS, WEFT, Agent-World, Seed-Evolve-X, EnvFactory, FireFly, StateForge, BehaviorPilot, Trajectory2Gym, TURTLE, ToolVerse (GUST), PROVE, GEM, ToolMind, ToolACE-MT, APIGen-MT, Terrarium, ClawLoop, EvoSyn, ToolLoop, CompoWorld, WRIT, SENTINEL, ToolWeave, DIVE, ScaleEnv, LOGIGEN, EigenData, HardGen, AutoForge, InfTool, Simia (Simia-SFT / Simia-RL), FunReason-MT, AgentScaler, SynthAPI, AgentMercury, PersonaForge, DeepSeek-V3.2, Kimi K2
│   ├── 计算机与手机使用（GUI）: MobileWeave, MAI-Gym, OpenMobile-2 / MobileGym++, UI-Simulator / UI-Simulator-Grow, WebHarbor, HybridCUA, SCALECUA / VeriGen, Gym-Anything / CUA-World, OpenMobile, Anchor, WebWorld, ScaleCUA, AgentSynth, NNetNav, MolmoWeb2 / MolmoWebMix2, CUA-Lite, RecreationWorld, OpenWebRL, MolmoWeb / MolmoWebMix, AutoWebWorld, WebGym, WebSTAR / WebSCORE, GUIrilla, PC Agent-E / WindowsAgentArena-V2, UI-Genie, TongUI / GUI-Net, InSTA, AndroidLab / Android Instruct, Windows Agent Arena, GUIOdyssey, Mind2Web, OS-Helix, CUA-Universe, ProCUA-SFT, OpenCUA / AgentNet, Echoverse, WebChain, GUI-360°, AndroidControl, Android in the Wild (AITW), Infinite-Dreamer, InfiniteWeb, CUA-Master, WildAWM (Agent World Model in the Wild), WebAnything, SoftwareGym, GSAR (Goal-State-Anchor Rewards), SynWeaver, ChainWorld, RoTS (Robustness-driven Trajectory Synthesis), LearnWeak, VideoAgentTrek, WebServ, WebRL, OpenComputer, Qwen-UI-Agent, CUA-Gym, UI-TARS-2, AutoPlay, T2T (Tutorial-to-Trajectory), Mage-CUA-Forge / Mage-VL-Cowork, OS-Wizard, AutoGUIWorld, BlueLM-GUI, Qwen-CUA, MobileGym, PhoneWorld, VeriEnv, AndroidWorld-Generalization, EvoCUA / EvoCUA-1.5, MobileGen, Watch & Learn, GUI-Owl / Mobile-Agent-v3, Go-Browse, BrowserForge, FaraGen1.5 / Fara1.5, Video2GUI → WildGUI, Weblica, ToolCUA, GUI-GENESIS, FaraGen / Fara-7B, UltraCUA, Explorer, AgentTrek, OS-Genesis
│   ├── 联网检索与深度研究: QUEST, OpenSeeker, Glasseek, CMASS (ClimbMix Agentic Search Suite), DR Tulu 2 (DR-Anything), DeepSearch-World, OpenResearcher, OffSeeker / DeepForge, DeepResearchEval, DR Tulu (RLER), DeepDive, InfoSeek, ORBIT, LiteResearcher, DrBencher, DeepResearch-9K, Total Recall QA (TRQA), O-Researcher, Search Self-play (SSP), ASearcher, Chain-of-Agents / AFM, FreshStack, EvoBrowseComp, ResearchQA, S1-DeepResearch, WebShaper, TaskCraft, PhantomEnvironments, Tongyi DeepResearch, Cognitive Kernel-Pro, Bathys, Mind-ParaWorld, MiroVerse v0.1, Iris (Iris-mini / Iris-pro), SearchArt, FORT-Searcher, Mind DeepResearch (MindDR), Marco DeepResearch, WebLeaper, WebExplorer, InfoAgent, SEF (Self-Reported Entity Familiarity) gating, LongCat-DeepResearch, SearchMaster, LoHoSearch, DeepRubric, WideSeek-R1, Step-DeepResearch, ProgSearch, VERITAS, REDSearcher, WideSeek / WideSeekBench, SearchGym, SAGE, WebAggregator, Fathom-DeepResearch / DuetQA, WebSailor / WebSailor-V2
│   └── 通用智能体偏好: EnvCraft (ClawForge), ClawEnvKit / Auto-ClawEval, Plan-RewardBench, Search Arena, Gorilla Agent Arena, Qwen-AgentWorld, ClawGym, Interaction-as-a-Judge, Recursive Environment Scaling (RES)
├── 知识工作与专业领域 (Knowledge Work & Professional Domains)
│   ├── 综合知识工作: APEX-Agents + Archipelago, JobBench, Synthetic Computers at Scale, Workspace-Bench 1.0, WorkGenesis, WorkFactory, OdysseyBench + HomerAgents, Agent-R², WorkBorne, MiniMax-M2 Agentic Cowork (office tasks), EnterpriseClawBench
│   ├── 业务流程自动化: EnterpriseLab + EnterpriseBench, CRMArena / CRMArena-Pro
│   ├── 办公文档与表格: Spreadsheet-RL, CoworkEnv, OfficeQA Pro / OfficeQA Pro V2 (asynth), MiniMax-M2 Agentic Cowork (spreadsheets), MiniMax-M2 Agentic Cowork (slides), KARL
│   ├── 数据分析与表格: （暂无）
│   ├── 金融: BlueFin, BankerToolBench, ProfBench, FinMathBench, GAUGE (One Analyst Is Not Ground Truth), Mint-Agent, MiniMax-M2 Agentic Cowork (evidence-driven finance)
│   ├── 法律: Harvey LAB (Legal Agent Benchmark), CLERC, LEGIT (Legal Issue Trees)
│   ├── 医疗健康: HuatuoGPT-3 / OnePO-Medical-20K, MedCaseReasoning, RubricHub, MedXpertQA, OpenRubrics (Contrastive Rubric Generation), Rubrics as Rewards (RaR), InfiMed-ORBIT
│   └── 经营模拟: YC-Bench
├── 推理与知识 (Reasoning & Knowledge)
│   ├── 专家级综合推理: HLE-Verified, CritPt, Humanity's Last Exam (HLE), NVIDIA task-seeded SDG
│   ├── 学科知识: MegaScience / TextbookReasoning, WebInstruct-verified / General-Reasoner, SuperGPQA, NaturalReasoning
│   ├── 抽象与逻辑推理: NVARC, reasoning-gym, SynLogic, RLVE / RLVE-Gym, Enigmata, ReSyn
│   └── 事实性与幻觉: SimpleQA Verified, HalluLens
├── 科学与数学 (Science & Mathematics)
│   ├── 数学: MathArena ArXivMath, RealMath, IMO-Bench (AnswerBench / ProofBench / GradingBench), Nemotron-Math-Proofs-v3-SFT / -RL + Nemotron-IMO-Bench, Lean-GAP, Open Proof Corpus (OPC), Nemotron-Math (v2), DeepMath-103K, MathArena Apex, NuminaMath-LEAN, Big-Math / Big-Math-Reformulated, PromptCoT 2.0, Goedel-Prover-V2, Riemann-Bench, ATLAS / DAPO++, GSM-Infinite
│   ├── Agentic 科研工作流: AutoSDT / AutoSDT-5K, Terminal-Bench-Science
│   └── 生命科学: BioMysteryBench, Proteinbase, LAB-Bench, ether0, scBench (LatchBio)
├── AI 研发与系统工程 (AI R&D & Systems Engineering)
│   ├── 模型训练与自我改进: FrontierRSI, The Automated LLM Speedrunning Benchmark, PostTrainBench, RSIBench-Infra
│   ├── ML 工程与研究复现: EXP-Bench, MLS-Bench, MLE-Dojo, PaperBench, AI Can Learn Scientific Taste, RSI-Forge, ML-AutoResearch, AutoExperiment, MLE-Smith
│   └── 高性能计算与系统: AMDKernelVault, PMPP-Hard, FrontierCS 2, CUDA-Agent-Ops-6K, KernelBook, DRTriton, KernelGYM（Dr. Kernel）
├── 工程与物理世界 (Engineering & Embodiment)
│   ├── 机械与 CAD: CAD-Recode, BenchCAD, cadrille, Zero-to-CAD, CAD-Coder, Text2CAD
│   ├── 芯片与电路: Masala-CHAI, AnalogGenie, CodeV-R1, VeriLadder, VeriThoughts
│   └── 机器人与具身: RoboTwin 2.0, DROID, Robo2VLM, Cosmos-Reason1 SFT/RL Dataset, Open X-Embodiment
├── 多模态理解 (Multimodal Understanding)
│   ├── 图表与文档: CoSyn / CoSyn-400K, ECD (Effective Chart Dataset), PureDocBench, LiveXiv, FineVision, olmOCR 2, Realistic Scene Synthesis for Document Parsing, Infinity-Doc-55K, SynChart
│   ├── 多模态推理: OpenMMReasoner, MAVIS, MMR1, ViRL39K, Long Grounded Thoughts, DeepVision-103K, Sphinx, VisualSphinx, GameQA / Code2Logic, PuzzleCraft, SynthRL, Seed1.5-VL 视觉谜题合成
│   ├── 视觉感知与空间理解: PerceptionLM (PLM) 数据, LLaVA-OneVision-1.5, SAT (Spatial Aptitude Training), Molmo / PixMo, VSI-590K (Cambrian-S), MMBench-Live, SPRITE-300K, SIMS-V / SIMS-VSI, VLM-3R 空间问答数据, SPAR
│   ├── 视频理解: VideoChat3, Molmo2 数据, Video-R1 数据, LLaVA-Video-178K, LongViTU, VISTA-400K, VideoRFT-RL-310K
│   └── GUI 视觉定位: Jedi / OSWorld-G, OS-Atlas, UGround, GroundCUA / GroundNext, POINTS-GUI-G
├── 长上下文 (Long Context)
│   ├── 长程检索与追踪: ProLong, RULER, OpenAI MRCR, LoongRL / KeyChain, NExtLong
│   └── 长文档理解与推理: LongBench v2 构建流程, QwenLong-L1.5, LongMagpie, Generalizing From Short to Long（上下文合成）, LongCrafter, LongTraceRL
├── 通用语言能力 (Core Language Abilities)
│   ├── 指令遵循: IFBench + IFTrain + IF-RLVR, Olmo 3 Dolci 后训练数据, VerIF / VerInstruct, AutoIF, Review-Instruct, TurnWiseData, One Battle After Another, MultiChallenge 构建管线, Parrot
│   ├── 多语言: Global PIQA 参与式构建流程, MultiLoKo 构建流程, Aya Dataset / Aya Collection, Aya Expanse / m-ArenaHard, Marco-MoE 翻译式合成
│   └── 对话偏好: Arena-Hard-Auto / BenchBuilder, compar:IA, LMArena 开放数据, HelpSteer3-Preference, Skywork-Reward-V2 / SynPref-40M
├── 网络安全 (Cybersecurity)
│   ├── 漏洞发现与复现: CyberGym, SEC-bench, ARVO (Atlas of Reproducible Vulnerabilities for Open source software), CyberGym-E2E, SEC-bench Pro, ReproBench, HoF-Bench
│   ├── 漏洞利用: SCONE-bench, AgentCyberRange / WebExploitBench, ExploitGym, ExploitBench
│   ├── 攻防场景与 CTF: NYU CTF Bench, CTF-Dojo + CTF-Forge, Cyber-Zero, EvoProbe
│   └── 安全编码与漏洞修复: CWE-bench, AutoBaxBuilder / AutoBaxBench
├── 安全与对齐 (Safety & Alignment)
│   ├── 对齐与诚实: Bloom, Petri (Parallel Exploration Tool for Risky Interactions)
│   ├── 越狱与提示注入: AgentDojo, StrongREJECT, WildTeaming / WildJailbreak, AutoDojo, Gray Swan IPI Arena
│   └── 生化危险能力: FORTRESS
└── 综合指数 (Composite Indices)
    └── 第三方综合指数: （暂无）
```

## 跨域基础设施 · Cross-domain infrastructure

不专属某个 domain、同时服务多棵子树的部件：数据处理框架、环境格式与环境库、通用后训练配方、预训练语料、失败驱动的数据飞轮，以及自动造 benchmark 的系统（Evol 的直接前作）。

### 自动造基准 · Automated benchmark construction

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [metabench](https://arxiv.org/abs/2407.12844)<br>2024-07 | 在 6,875 个模型的作答上用一维 IRT 的 Fisher 信息挑选稀疏题集，A/B 不相交划分并置换选项防记忆<br>注意：与 metabench-harness（arXiv 2609.33411）同名不同作 | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | — |
| [GoldenSwag](https://arxiv.org/abs/2504.07825)<br>2025-04 | 审计 HellaSwag 效度并按明确标准过滤出干净子集，标准可复用为常识题质检环节<br>门禁：剔除语法错误、无意义文本、正确答案数≠1、不看上下文可答的题 | 评测集 · 种子演化 · 答案匹配 | 仅数据 | —<br>原对标（已归档）：HellaSwag |
| [Adversarial Filtering (HellaSwag)](https://arxiv.org/abs/1905.07830)<br>2019-05 | LM 生成候选结尾，再以判别器做对抗过滤构建常识选择题<br>门禁：对抗判别器过滤<br>注意：方法较旧；HellaSwag 存在效度问题（语法错误、无或多个正确答案、不看上下文可答） | 评测集 · LLM 合成 · 答案匹配 | 仅数据 | —<br>原对标（已归档）：HellaSwag |
| [EvalOpt](https://arxiv.org/abs/2612.02431)<br>Microsoft 等 · 2026-12 | 挖掘跨来源判分分歧，解耦演化评测器的实现与有效性并保留失败诊断，用人类反馈收敛开放任务评测器<br>证据：19 个开放领域上与人类一致率 69.6% | 框架 / 格式 · 种子演化 · 人工评判 | 仅代码 | — |
| [Benchmarks' Last Exam](https://arxiv.org/abs/2611.27622)<br>2026-11 | 按提示词、环境、判分三方契约与 C1-C5 缺陷分类审计 8 个前沿基准的 749 道题，并统计 86 个基准的寿命<br>证据：2026 年基准半衰期降到 3.8 个月，只有环境变化能抵抗饱和 | 评测集 · 真实挖掘 · 人工评判 | 仅代码 | — |
| [TraceDance](https://arxiv.org/abs/2609.33295)<br>ByteDance Seed / UIC · 2026-09 | 直接在 25.2 万条生产部署轨迹上按需挖异常行为造评测，锚点合成加决策点续写，不重放环境 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 仅代码 | — |
| [BenchBench](https://arxiv.org/abs/2603.20807)<br>NTU · 2026-03 | 评测模型的出题能力：自动生成题由多模型面板作答，构成出题者 × 答题者矩阵<br>规模：1.67 万道生成题，17 万次作答<br>证据：出题能力与答题能力相关仅 ρ≈0.37；坏题率与区分度 r≈-0.62<br>注意：能程序判分时用精确、数值或符号验证，否则用 rubric 评审；KDD 2026 | 评测集 · LLM 合成 · 答案匹配 | 仅代码 | — |
| [Agent-AutoBench](https://openreview.net/forum?id=8XbGIVC3Z5)<br>清华 / 北大 / ByteDance 等 · 2026 | 从真实异构材料起步，题面、冻结证据、披露规则与 rubric 共享证据绑定，再用模型梯队校准难度<br>规模：Daily-Life 100 个可执行任务包，11 个领域<br>门禁：确定性包结构与泄露检查；模型梯队三条不等式（最强档落入难度带、档位不降、首尾分差 ≥ δ）<br>难度：目标难度带 [ℓ, τ]；Regeneration 模式重算真值后加难<br>证据：7,815 条判分人审一致 96.5%，24 个模型拉开 38 分<br>注意：仅部分脚本开源；70.6% 的任务来自预算兜底打捞而非正式通过 | 可执行环境 · 真实挖掘 · rubric / LLM 评审 | 仅代码 | — |
| [MiniMax-M4 MSynth + Mill](https://github.com/MiniMax-AI/MiniMax-M4/blob/main/docs/MiniMax_M4_Technical_Report.pdf)<br>MiniMax · 2026-12 | PR 湖广度主干加三条失败驱动靶向通道造 Harbor 环境，Mill 用替代解和陷阱补丁修判分器<br>规模：4 个 agentic 域，支撑 28 个 RL 专家轨<br>门禁：盲写替代解须通过、单点陷阱补丁须失败，同时压判分器假阴性与假阳性；双容器隔离判分<br>难度：按策略弱项定向检索；线上失败模式须在目标模型上复现才保留<br>证据：以下游 RL 效用验证：约 21% 预训练算力的 RL 带来多榜单提升<br>注意：单题成本与题量未披露；靶向通道数据不能单独训 RL，须与主干混训 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | — |
| [Benchmark Factory](https://arxiv.org/abs/2611.18890)<br>Meta Platforms · 2026-11 | 从内部已合入 PR 造编码 agent 基准，用强弱模型阶梯做无标签质量锚点，按固定顺序修题<br>规模：5 个研发 cohort 基准，共 592 题<br>门禁：强档须明显高于弱档且落入难度带；裁判与预期排序冻结；20% hash holdout<br>难度：难度带阈值；配置可动态重抽<br>证据：5 种坏裁判全部拦截；独立新题池盲测仍能拉开新模型<br>注意：内部 PR 无单测，用外部强模型对照合入补丁判分 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [AutoBenchmark](https://arxiv.org/abs/2610.38882)<br>Meta FAIR · 2026-10 | OpenHands 科研 agent 迭代造 10 题 Harbor 包，Solver 试解、5 个隔离裁判审基准，保留最难的合格版<br>规模：3 套长程科研基准，各 10 题，单题 24 小时容器预算<br>门禁：锁死环境配置与裁判模板；参考解得分 ≥ 0.9 才准入；反事实修订审查<br>难度：以 Solver 得分越低越好为目标迭代；人类给方向与停滞期指导<br>证据：人类停滞期 3 条指导使 SilentTrain 得分 88.1→64.2<br>注意：全自主时很快退化为 90+ 分的饱和题 | 评测集 · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |
| [AutoSciBench](https://arxiv.org/abs/2610.05140)<br>KAIST / Genentech · 2026-10 | 概念与配方双层规划，从种子题和近五年文献造科学题，三次试解精炼，经验卡蒸馏提升出题<br>规模：3 个科学域 300 题<br>门禁：单字符串精确匹配；数据自洽与答案唯一性检查<br>难度：经验卡使 Hard 题占比 15%→50%<br>证据：10 个模型较人工集降分 22–26 pp<br>注意：仅附录 prompt 公开；每题 $22–$114 | 评测集 · 种子演化 · 答案匹配 | 仅论文 | — |
| [EvalResearchBench (ERB)](https://arxiv.org/abs/2610.04184)<br>OSU / UCSD / PSU · 2026-10 | 评测 agent 能否在限定时间和预算内自建低成本代理评测器，以与公开榜单的排序一致率计分<br>规模：对齐 14 个公开榜单，其中 8 个为盲测目标；3 小时 + $200 预算<br>证据：纯本地确定性判分仅花 $8.63 即达最高排序一致率 74.87%<br>注意：调研中未记录数据与代码是否发布，open 暂按仅论文 | 评测集 · 人工编写 · 答案匹配 | 仅论文 | — |
| [MetaBench-Harness](https://arxiv.org/abs/2609.33411)<br>国立台湾大学 / QMUL · 2026-09 | 内环按强弱代理分差造题，外环在代码层优化造题 harness 本身<br>规模：MB-CC 100 题（CodeContests 种子）+ MB-AIME 30 题<br>门禁：确定性 eval.py 三探针；AIME 题独立代码反演验证<br>难度：目标为强弱代理分差升、平均分降<br>证据：明显优于固定 harness 消融<br>注意：录用后开源 | 评测集 · 种子演化 · 执行测试 | 仅论文 | —<br>原对标（已归档）：AIME |
| [Benchmark Agent](https://arxiv.org/abs/2606.06462)<br>CUHK MMLab / 华为等 · 2026-06 | 一句话需求驱动，从 General-Bench 题池规划检索，再用确定性工具变换出跨模态基准<br>规模：15 个跨模态基准（文本、音频、图像、Omni），以选择题为主<br>门禁：事前可变换性三维筛选；只用工具加工以防改变语义<br>证据：人工接受率 96–99%；比直接 prompt 高 17–29 分<br>注意：承诺开源但未见链接；造题过程没有答题得分反馈 | 评测集 · 种子演化 · 答案匹配 | 仅论文 | — |
| [EnvAudit](https://arxiv.org/abs/2606.16062)<br>2026-06 | 以金标补丁执行为锚审计并加固代码 / Harbor 环境：筛掉弱测试、清洗可被 reward hack 的满分错误轨迹<br>注意：对方笔记称有开源 CLI，但未给出代码链接 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | — |

### 环境格式与环境库 · Environment formats and hubs

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Harbor (+ Harbor Hub, adapters, registry)](https://github.com/harbor-framework/harbor)<br>Laude Institute / Terminal-Bench team · 2025-08 | 容器化任务格式与评测/RL rollout 框架（指令+Docker+测试，执行判分）；TB2.0 官方 harness，含 adapter 与 Hub<br>规模：85 个 benchmark adapter；旧 registry.json 含 80 个数据集版本、51,625 个任务引用；Hub 上 TB v4.0.0 66 题<br>门禁：parity_summary.csv 296 行覆盖 83 个 adapter，对比原 harness 与 Harbor 分数；远程任务固定到 commit SHA<br>证据：SkyRL、NeMo Gym、MiniMax Forge V2 原生集成；7,793 stars<br>注意：Hub 数据集总数未公开，registry.json 可能滞后于 Hub；许多 parity 记录为单次运行；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 程序化 · 执行测试 | 数据+代码 | Terminal-Bench, SWE-bench Pro, OSWorld, Humanity's Last Exam (HLE), τ-bench 系列, BFCL, CyberGym, LiveCodeBench, AA-LCR<br>原对标（已归档）：GAIA |
| [NVIDIA NeMo Gym](https://github.com/NVIDIA-NeMo/Gym)<br>NVIDIA · 2025-08 | RL 环境库，开源 Nemotron 3 训练所用环境与数据，并聚合 verifiers/OpenEnv/Harbor 等<br>规模：v0.2.0 新增 17 个环境，v0.3.0 新增 70+，v0.5.0 新增 21 个（六领域）；v0.6.0 加入 BixBench、GSM8K、HotpotQA<br>证据：Nemotron 3 以其多环境 RL 后训练<br>注意：早期开发、API 仍在变；各环境许可证不同；date 为 GitHub 仓库创建时间（笔记未载，补查） | 可执行环境 · 程序化 · 执行测试 | 数据+代码 | BixBench<br>原对标（已归档）：GSM8K / MATH |
| [OpenEnv](https://huggingface.co/blog/openenv-agentic-rl)<br>Meta-PyTorch + Hugging Face（多机构委员会） · 2025-10 | 环境接口与部署标准：Gymnasium 式 reset/step/state，HTTP/WebSocket 服务化，Docker 打包，原生 MCP<br>规模：openenv HF org 托管 20 个 Space；openenv-core 0.3.0<br>证据：Meta-PyTorch、HF、NVIDIA、Prime、Microsoft 等 11 家机构委员会治理；TorchForge/verl/TRL/SkyRL 集成；2,943 stars<br>注意：官方称实验性、API 可能变动；定位为 verifiers/harbor 之下的接口层；发布时间笔记记为 2025 年 10/11 月 | 框架 / 格式 · 程序化 · 执行测试 | 数据+代码 | — |
| [Agent Data Protocol (ADP)](https://arxiv.org/abs/2510.24702)<br>CMU NeuLab et al. · 2025-10 | 智能体轨迹交换格式，统一异构数据集并转为 OpenHands/SWE-agent 等格式；verifier 取下游可执行任务<br>规模：统一 13 个智能体数据集（API/工具、浏览、编码、SWE）<br>证据：SFT 较对应基座平均提升约 20%<br>注意：GitHub API 无许可证字段 | 框架 / 格式 · 程序化 · 执行测试 | 数据+代码 | — |
| [SkyRL / SkyRL-Gym](https://github.com/NovaSky-AI/SkyRL)<br>UC Berkeley NovaSky · 2025-04 | RL 训练框架；SkyRL-Gym 提供 Gymnasium 式数学/代码/搜索/SQL 环境，可接 Harbor 执行验证<br>证据：2026-02 官方集成 Harbor（HarborGenerator）；2,596 stars<br>注意：仓库已迁至 skyrl-project/SkyRL；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 程序化 · 执行测试 | 数据+代码 | — |
| [Prime Intellect verifiers + Environments Hub (+ prime-rl)](https://github.com/PrimeIntellect-ai/verifiers)<br>Prime Intellect · 2025-01 | 构建训练/评测环境的库，对接 prime-rl、托管训练与社区环境 Hub；verifier 按 Hub 中可执行环境记 exec<br>规模：主页称 2,500+ 社区环境（另一未注明日期的面板快照为 1,922）；2026-06 时 400+ 贡献者<br>证据：NeMo Gym v0.2.0 集成；Prime 为 OpenEnv 委员会成员；verifiers 4,836 stars<br>注意：计数为自报；社区环境质量参差且无审计；第三方称“verifiers v1”与 PyPI 0.x 编号冲突（未核实）；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 程序化 · 执行测试 | 数据+代码 | — |
| [gbench](https://github.com/google-deepmind/gbench)<br>Google DeepMind · 2026 | 统一的开放模型评测与服务 harness：进度中继、双 UID 隔离沙箱与池化调度，消除静默失真 | 框架 / 格式 · 程序化 · 执行测试 | 仅代码 | — |

### 数据飞轮 · Failure-driven flywheels

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [OpenClaw-RL](https://arxiv.org/abs/2603.10165)<br>Princeton-led (Gen-Verse) · 2026-03 | 把线上使用的下一状态信号（用户回复、工具输出、终端/GUI 变化）异步转为评价与指导信号做在线 RL；verifier 记 PRM 判分<br>规模：统一终端、GUI、SWE、工具调用四类场景<br>门禁：PRM 以多数投票把对话反应转为二值奖励<br>证据：5,752 stars<br>注意：报告增益（24–36 次交互内的风格适应）为小规模演示，来自二手摘要；与 OpenClaw 平台团队无关 | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 仅代码 | — |
| [NVIDIA Data Flywheel Foundational Blueprint](https://github.com/NVIDIA-AI-Blueprints/data-flywheel)<br>NVIDIA · 2025-01 | 生产日志按任务分组、去重、按类别分层切成评测集与微调集，经 NeMo Customizer/Evaluator 自动循环微调与评测<br>证据：内部测试称推理成本最多降 98.6%（厂商自称）<br>注意：2026-04 已弃用；面向蒸馏降本而非难度可控任务生成；笔记未述评测判分方式；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 仅代码 | — |

### 通用后训练配方 · General post-training recipes

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [OpenThoughts3 (OpenThoughts 1–3 / OpenThinker3)](https://arxiv.org/abs/2506.04178)<br>OpenThoughts consortium (Stanford, UW, Berkeley, TRI, et al.) · 2025-06 | 经 1,000+ 次消融确定问题来源、混合、过滤、教师与采样的推理 SFT 配方，QwQ-32B 标注，每题采 16 个答案<br>规模：120 万条（数学 85 万、代码 25 万、科学 10 万）；Apache-2.0<br>证据：OpenThinker3-7B AIME25 53%、LCB 51%、GPQA-D 54%；被 SmolLM3 中训练复用；ICLR 2026 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | LiveCodeBench, GPQA Diamond<br>原对标（已归档）：AIME |
| [OpenThoughts-Agent (OT-Agent)](https://arxiv.org/abs/2606.24855)<br>OpenThoughts consortium · 2026-06 | 全开放智能体数据整理管线，各阶段 100+ 次受控消融，结论为任务来源与多样性最关键；每行为任务+多轮轨迹<br>规模：100K SFT 集（HF 卡 94,334 行），规模阶梯 316→1K→3.16K→10K→31.6K→100K<br>证据：Qwen3-32B 微调后七个智能体基准均值 44.8% vs Nemotron-Terminal-32B 40.9%，各规模下均优于其他开放数据集<br>注意：“100K”标称与 HF 卡 94,334 行不一致 | 轨迹 / SFT · LLM 合成 · 执行测试 | 数据+代码 | — |
| [Olmo 3 / Olmo 3.1 + Dolci post-training suite](https://arxiv.org/abs/2512.13961)<br>Ai2 · 2025-12 | 公开全流程每阶段数据；Dolci 含 Think/Instruct 的 SFT、DPO、RL 及 RL-Zero（数学/代码/IF/对话）<br>规模：Dolci-Think-SFT-7B 2,268,178 行；Dolci-Instruct-SFT 2,152,112 行；Dolci-Think-RL-7B 102,014 题；DPO 约 15 万对（未核实）<br>证据：Olmo 3 Think 32B 称最强全开放思考模型（作者称）；Olmo 3.1 在 Dolci-Think-RL 上续训 RL 21 天<br>注意：Dolci-Think 系列 HF 卡元数据无许可证，需逐子集核查 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | — |
| [SmolLM3 / SmolTalk2](https://huggingface.co/blog/smollm3)<br>Hugging Face · 2025-07 | 全记录小模型蓝图：11.2T 三阶段预训练+长上下文与推理中训练+SmolTalk2 后训练，公开各阶段数据权重<br>规模：smoltalk2 5,226,780 行（约 56 GB）；推理中训练 35B tokens（OpenThoughts3 + Llama-Nemotron 子集，4 epoch 约 140B）<br>证据：smoltalk2 30 天下载 77.6k<br>注意：后训练“37.5B unique tokens”为二手数据（未核实） | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | — |
| [Tülu 3](https://arxiv.org/abs/2411.15124)<br>Ai2 · 2024-11 | 全开放 SFT→DPO→RLVR 配方（提出 RLVR），整合并去污染现有开放数据集，配开发/未见评测划分<br>规模：tulu-3-sft-mixture 939,343 行（ODC-BY）<br>门禁：对现有开放数据集大规模去污染；开发评测与未见评测分离<br>证据：Llama 3.1 基座上超过 Llama 3.1/Qwen 2.5 instruct 与 GPT-4o-mini（作者称）；Olmo 3 Dolci 沿用其阶段结构 | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | — |
| [Magpie](https://arxiv.org/abs/2406.08464)<br>UW / Allen AI · 2024-06 | 只给对齐模型输入到用户位的左侧对话模板，令其自生成用户指令再生成回复并过滤；无种子指令合成原语<br>规模：Llama-3-Instruct 生成 400 万指令+回复，过滤至 30 万<br>证据：仅用 Magpie SFT 的 Llama-3-8B-Base 部分任务可比官方 Instruct，AlpacaEval/ArenaHard/WildBench 超 UltraFeedback-DPO 基线<br>注意：数据继承源模型许可（llama3）；2024 年方法，较旧 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | —<br>原对标（已归档）：Arena-Hard |
| [SYNTHETIC-1 / SYNTHETIC-2](https://primeintellect.ai/blog/synthetic-2-release)<br>Prime Intellect · 2025-02 | 去中心化 P2P 推理生成 DeepSeek-R1 推理轨迹并用任务专用验证器打分，分 SFT 已验证子集与带难度标注的 RL 子集<br>规模：SYNTHETIC-1 200 万条 R1 回复；SYNTHETIC-2 400 万条已验证推理轨迹（R1-0528）<br>门禁：SFT 子集仅保留奖励为 1（二值）或大于 0.7（非二值）的回复<br>难度：RL 子集按 Qwen3-32B、Qwen3-4B、R1-0528-Qwen3-8B 通过率标注难度<br>注意：HF 卡元数据约 35.4 万例与“400 万轨迹”计数单位不明 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅数据 | — |
| [Llama-Nemotron / Nemotron post-training datasets (v1, v2, v3)](https://huggingface.co/datasets/nvidia/Llama-Nemotron-Post-Training-Dataset)<br>NVIDIA · 2025 | NVIDIA 开放的大规模后训练 SFT/RL 语料系列，以数学与代码为主，覆盖 Llama-Nemotron 至 Nemotron 3<br>规模：Llama-Nemotron 约 3,000 万样本（数学约 1,980 万、代码约 960 万）；Nemotron 后训练 3.0 约 1,300 万样本<br>证据：子集被 SmolLM3 推理中训练复用<br>注意：各来源样本数不一（30M/40M+/60M+）；以 CC-BY-4.0 为主，含 ODC-BY、CC-BY-SA 子集；用其训练的模型可能继承 Llama 社区许可；v2 行数未公开 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅数据 | — |
| [Rufus-Air](https://arxiv.org/abs/2609.29421)<br>2026-09 | GLM-4.5-Air-Base 上八阶段串行配方（SFT→三类 RL→三类 Agent→RLHF），只用公开数据<br>难度：难度过滤使 RL 提示保持在有效学习区间；按奖励可靠性排定阶段顺序<br>注意：许可证与仓库未核查，open 暂记 paper | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 仅论文 | — |
| [Soft-SVeRL](https://arxiv.org/abs/2605.28561)<br>Cohere Labs · 2026-05 | 把半开放指令离线拆成冻结的原子 checklist 做软奖励，用 Gold 与保守 Replay 缓冲锚定真值 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |

### 数据处理框架 · Data-processing frameworks

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [NeMo Data Designer](https://arxiv.org/abs/2609.17699)<br>NVIDIA · 2026-09 | 声明式列依赖 DAG 合成框架，结合统计采样、PGM 人口学锚定与可插拔 LLM 生成和评审列 | 框架 / 格式 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [DataFlow + DataFlow-Agent](https://arxiv.org/abs/2512.16676)<br>PKU-led (OpenDCAI) · 2025-12 | LLM 驱动数据准备框架，近 200 算子+6 条通用管线；Agent 经规划与迭代验证把自然语言需求转为可执行管线<br>规模：近 200 个算子、6 条通用管线；8,701 stars（所查框架最高）；发布 dataflow-instruct-10k<br>门禁：DataFlow-Agent 经算子合成、管线规划与迭代验证确保管线可执行<br>证据：Text-to-SQL 执行准确率较 SynSQL +3%，代码基准平均 +7%，MATH/GSM8K/AIME +1–3；10K 数据胜 1M Infinity-Instruct<br>注意：增益集中在经典 SFT 基准，尚未用于智能体环境生成 | 框架 / 格式 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | —<br>原对标（已归档）：GSM8K / MATH, AIME |
| [Data-Juicer 2.0](https://arxiv.org/abs/2501.14755)<br>Alibaba (Tongyi/ModelScope) · 2025-01 | 100+ 文本/图像/视频/音频算子，覆盖分析、合成、标注与后训练数据，支持对话式命令与自适应 Ray；verifier 记算子打分<br>规模：10k+ CPU 核处理 TB 级数据；7,304 stars<br>证据：NeurIPS 2025 D&B；称已用于阿里云 PAI（自报）<br>注意：与 NeMo Curator/DataTrove 的对比仅为作者表述；笔记记“arXiv Dec 2024 (v3)”与编号 2501 不符 | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [NVIDIA NeMo Curator](https://github.com/NVIDIA-NeMo/Curator)<br>NVIDIA · 2024-03 | GPU 加速的文本/图像/视频/音频加载、过滤、去重、变换管线，内置推理服务做合成与分类；verifier 记分类器打分<br>规模：26.02 起基于 Ray 支持全模态，Slurm 多节点<br>证据：Data-Juicer 2.0 论文致谢与其团队协同优化；1,885 stars<br>注意：针对 NVIDIA GPU 优化；无与 DataTrove/Data-Juicer 的公开吞吐对比；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [Distilabel](https://github.com/argilla-io/distilabel)<br>Argilla (Hugging Face) · 2023-10 | 合成数据与 AI 反馈框架，按已验证论文方法搭建生成+LLM 评审管线；verifier 即 LLM 评审<br>证据：3,480 stars<br>注意：README 称原作者已转做其他项目，由社区维护者推进下一版，存在维护风险；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [DataTrove](https://github.com/huggingface/datatrove)<br>Hugging Face · 2023-06 | 超大规模文本过滤/去重处理库，预置+自定义块，Local/Slurm/Ray 执行器；无判分器，verifier 记其质量过滤<br>证据：3,448 stars；FineWeb/FineWeb2 由其构建（未核实）<br>注意：以文本为中心，智能体/环境数据非一等概念；date 为 GitHub 仓库创建时间（笔记未载，补查） | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |

### 预训练语料与数据评估 · Pretraining corpora and data evaluation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [FineWeb2](https://arxiv.org/abs/2506.20920)<br>Hugging Face · 2025-06 | 把 FineWeb 管线自动适配任意语言，先在九种语言上消融，再按去重计数与质量再平衡，覆盖 1000+ 语言<br>规模：1000+ 语言、约 100 个 CC 快照、20 TB / 5,021,446,423 文档<br>门禁：评测任务先按可测标准筛选再做消融；去重计数/质量再平衡<br>证据：九种语言上的受控消融；随数据发布管线、训练与评测代码 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [Dolma / Dolma 3](https://arxiv.org/abs/2402.00159)<br>Ai2 · 2024-02 | Ai2 开放英文预训练语料与开源整理工具包；Dolma 3 混合集用于 Olmo 3<br>规模：Dolma 3T tokens；Dolma 3 mix 约 6T tokens<br>证据：Olmo 3 预训练数据；工具包 1,570 stars<br>注意：笔记未述过滤方法，verifier 按预训练语料质量过滤惯例记 rubric | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [Nemotron-CC](https://arxiv.org/abs/2412.02595)<br>NVIDIA · 2024-12 | CC 预训练语料：分类器集成打分+合成改写+减少启发式过滤，以保留更多独特真实 token<br>规模：6.3T tokens，独特真实 token 为 DCLM 的 4 倍；后续 Nemotron-CC-v2.1 新增 2.5T 英文、Nemotron-CC-Code-v1 428B<br>证据：8B 模型 1T tokens 下 HQ 子集 MMLU 比 DCLM +5.6；open-sci-ref 独立评为最强参考数据集 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅数据 | —<br>原对标（已归档）：MMLU |
| [DCLM (DataComp-LM)](https://arxiv.org/abs/2406.11794)<br>multi-institution · 2024-06 | 数据集对比测试床：固定 OpenLM 训练配方与 53 项下游评测、412M–7B 规模，只变数据；附 DCLM-Baseline<br>规模：240T token CC 池；53 项评测；412M–7B<br>证据：DCLM-Baseline 7B 用 2.6T tokens 达 MMLU 64%；结论为基于模型的过滤是关键<br>注意：DCLM-Baseline 为 CC-BY-4.0；测试床代码发布情况笔记未载 | 评测集 · 真实挖掘 · 答案匹配 | 仅数据 | —<br>原对标（已归档）：MMLU |
| [FineWeb / FineWeb-Edu](https://huggingface.co/datasets/HuggingFaceFW/fineweb)<br>Hugging Face · 2024-04 | HF 英文网页预训练语料；FineWeb-Edu 为按教育分数筛出的子集（另有 score-2 宽松版）<br>规模：FineWeb 18.5T+ tokens（最初 15T），52.45B 行；FineWeb-Edu 1.3T tokens（score-2 版 5.4T）<br>证据：30 天下载 FineWeb 438k、FineWeb-Edu 564k<br>注意：ODC-BY；date 为 HF 数据集创建时间（笔记未载，补查） | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅数据 | — |
| [The Stack v2](https://arxiv.org/abs/2402.19173)<br>BigCode / Software Heritage · 2024-02 | Software Heritage 代码档案+PR、Kaggle notebook、文档构成的代码预训练语料，附 SWHID<br>规模：619 种编程语言；数据量为 StarCoder-1 的 4 倍；StarCoder2 训练 3.3–4.3T tokens<br>证据：StarCoder2 训练数据<br>注意：HF 许可证为 other（门控条款）；笔记未述过滤方法，verifier 按惯例记 rubric | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 需申请 | — |
| [open-sci-ref (0.01 → 0.02)](https://arxiv.org/abs/2509.09009)<br>LAION / Open-Ψ / OpenEuroLLM · 2025-09 | 用同一固定配方在 0.13B–1.7B、最多 1T tokens 上训练九个参考数据集基线，放在统一算力轴上比较<br>规模：九个参考数据集，0.13B–1.7B，最多 1T tokens<br>证据：Nemotron-CC-HQ 最强（1.7B/1T tokens 以约 1/11 算力追平 SmolLM2-1.7B）；数据排名随规模变化，须看多规模轨迹<br>注意：笔记未记录发布情况，open 暂记 paper | 评测集 · 程序化 · 答案匹配 | 仅论文 | — |
| [MegaMath](https://arxiv.org/abs/2504.02807)<br>LLM360 · 2025-04 | 数学预训练语料：CC 数学优化重抽取+fastText 过滤，从 Stack-v2 召回数学代码，并合成 QA/代码/交错数据<br>规模：371B tokens<br>证据：各来源经大量消融验证<br>注意：笔记未记录数据/代码发布情况，open 按未见链接记 paper | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [DataDecide](https://arxiv.org/abs/2504.11393)<br>Ai2 · 2025-04 | 预训练数据选择评估套件：25 种语料×多规模×3 种子训练小模型，检验小规模排名能否预测大规模最优数据<br>规模：25 种语料 × 最多 100B tokens × 最大 1B 模型 × 3 种子<br>证据：150M 规模排名约 80% 正确预测 1B 最优数据集；连续似然代理以 0.01% 算力使 MMLU/ARC/HellaSwag/MBPP/HumanEval 可预测性超 80%<br>注意：笔记未记录模型/数据发布情况，open 暂记 paper | 评测集 · 程序化 · 答案匹配 | 仅论文 | — |

## 编程与软件工程 · Coding & Software Engineering

在真实代码库与终端里完成长程工程任务。2026 年评测重心已从函数级生成全面转向小时级、仓库级的 agentic coding。

### 仓库级软件工程 · Repository-level SWE

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Longtail-SWE](https://arxiv.org/abs/2611.10304)<br>Nebius（未核实） · 2026-11 | 覆盖 13 种冷门语言的 SWE 任务，solver→judge→repairer 循环修复模糊描述与错误测试而非丢弃<br>规模：202 任务，13 种语言（Clojure … Swift）<br>门禁：修复会拒绝合理替代解的测试<br>注意：发布实例、环境、工具与轨迹为作者自述；任务来源笔记未写明 | 评测集 · 真实挖掘 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Multilingual |
| [SWE-rebench V2](https://arxiv.org/abs/2602.23866)<br>Nebius · 2026-02 | 挖掘 PR 历史与关联 issue，交互式 agent 合成仓库级安装与测试流程，提取 F2P 测试，按语言模板通用化<br>规模：32,079 个 issue 任务 / 3,617 仓库 / 20 种语言；另有 12 万+ PR 任务（PRs 训练划分 126,300 行）<br>门禁：提取 fail-to-pass 测试；LLM-judge 集成过滤不健全实例<br>证据：被 NVIDIA Open-SWE-Traces 用作任务源<br>注意：论文 32,079 / 3,617 与 ICML 页面 3.6 万+ / 3.8k+ 不一致；PRs 数据卡 CC BY 4.0，附预构建镜像 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [SERA / Soft-Verified Generation (SVG)](https://arxiv.org/abs/2601.20789)<br>Ai2 · 2026-01 | 不依赖单测，两次 rollout 生成补丁，按行级补丁部分重叠“软验证”接收数据，任意仓库可作来源<br>门禁：两次 rollout 补丁的行级部分重叠<br>证据：SERA-32B 纯 SFT Verified 49.5%/54.2%（32K/64K 上下文），总成本约 $2k<br>注意：验证强度按设计偏弱；数据规模页面未给出 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-gen](https://github.com/abundant-ai/SWE-gen)<br>Abundant AI · 2026 | 把合并 PR 转成 Harbor 任务，Claude Code 填写 Dockerfile 与测试脚本骨架，迭代到 NOP/Oracle 校验通过<br>规模：SWE-gen-JS 1,000；SWE-gen-Java 1,000；另有 Rust/Go/C++ 集（数量未给）<br>门禁：合并 PR 含测试与修复、有关联 issue、改 3–10 个源文件、LLM 实质性检查；回退基线测试须失败、修复后通过；NOP 得 0、Oracle 得 1<br>证据：被 ProgramGen 对比表引用<br>注意：规模小；README 未给训练结果；Apache-2.0 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [SWE-bench-Live (RepoLaunch)](https://arxiv.org/abs/2505.23419)<br>Microsoft（未核实） · 2025-05 | 自动从 2024 年后新建的 issue 策展任务并完成环境搭建，每题配 Docker 镜像，持续更新<br>规模：v2 共 1,319 任务 / 93 仓库<br>难度：只取较新 issue 以避开污染<br>证据：显示与静态 SWE-bench 存在显著差距<br>注意：后续多语言/Windows 扩展未核实 | 评测集 · 真实挖掘 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [SWE-smith](https://arxiv.org/abs/2504.21798)<br>Princeton/Stanford（未核实） · 2025-04 | 每个仓库只建一个环境，再批量合成能让已有测试失败的 bug 实例<br>规模：5 万实例 / 128 仓库<br>门禁：注入的 bug 须使已有测试失败<br>证据：SWE-agent-LM-32B Verified 40.2%；SWE-Lego 采用其 bug 注入方式<br>注意：合成 bug 可能偏浅（SSR/BugPilot 批评）；具体注入策略（LM 改写、AST 变异、PR 镜像、bug 组合）来自记忆（未核实） | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [Multi-SWE-bench / Multi-SWE-RL](https://arxiv.org/abs/2504.02605)<br>ByteDance（未核实） · 2025-04 | 多语言 SWE 评测集（68 名专家审核）加社区 RL 集，RL 集由开放的生产管线构建<br>规模：RL 集 4,723 实例，7 种语言（Java、TS、JS、Go、Rust、C、C++）；评测集 1,632 实例（候选 2,456）<br>门禁：评测集经 68 名专家标注审核<br>证据：多语言标准参考<br>注意：较旧 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Multilingual |
| [SWE-ZERO / SWE-HERO](https://arxiv.org/abs/2604.01496)<br>NVIDIA（未核实） · 2026-04 | 两级 SWE 蒸馏轨迹，SWE-ZERO 为免执行轨迹，SWE-HERO 为执行支撑轨迹（教师 Qwen3-Coder-480B）<br>规模：30 万条免执行轨迹 + 1.3 万条执行支撑轨迹<br>证据：SWE-HERO-32B Verified 62.2%，Multilingual 零样本 44.1%<br>注意：蒸馏数据，非新环境；仅 SWE-HERO 标注为已发布 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [CoderForge-Preview](https://huggingface.co/datasets/togethercomputer/CoderForge-Preview)<br>Together AI · 2026-02 | 用 Qwen3-Coder-480B 在已有任务集上 rollout，按测试拒绝采样，许可证审计只留宽松许可仓库<br>规模：25.8 万条轨迹（15.5 万通过 / 10.3 万失败），5.1 万任务，1,655 仓库<br>门禁：测试拒绝采样；许可证审计<br>证据：Qwen3-32B Verified 23.0→59.4%，≤32B 开放数据模型第一；被 SWE-Critix 使用<br>注意：偏重修 bug，无多轮用户交互 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-Bench Pro](https://arxiv.org/abs/2509.16941)<br>Scale AI（未核实） · 2025-09 | 从 41 个仓库取专业人员需数小时到数天的任务，逐题人工验证并补充上下文，分公开/保留/商业三档<br>规模：1,865 题 / 41 仓库（public 11、held-out 12、commercial 18 个专有初创仓库）<br>门禁：每题人工验证并补充上下文<br>注意：仅 public 划分为公开集；清洗子集 SWE-Bench Pro Verified（731 例）上部分模型得分明显更低；判分方式笔记未写明 | 评测集 · 人工编写 · 执行测试 | 仅数据 | SWE-bench Pro |
| [SWE-rebench](https://arxiv.org/abs/2505.20411)<br>Nebius · 2025-05 | 自动持续从 GitHub 抽取可交互 Python 任务，用同一管线的新题构成去污染排行榜<br>规模：2.1 万+ Python 任务<br>难度：持续抽取新题刷新排行榜<br>证据：显示部分模型 SWE-bench Verified 分数可能因污染虚高<br>注意：仅 Python；多语言后继见 V2 | 可执行环境 · 真实挖掘 · 执行测试 | 仅数据 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [R2E-Gym (SYNGEN)](https://arxiv.org/abs/2504.07164)<br>Berkeley（未核实） · 2025-04 | 从 commit 构建可执行环境，生成测试并把 commit 反译为 issue 文本，无需人写 issue 或测试<br>规模：8.7K+ 任务（摘要；其他来源称 8.1K）<br>证据：32B Verified pass@1 34.4%，混合测试时扩展达 51%<br>注意：仅 Python，约 10 个仓库；8.7K 与 8.1K 不一致 | 可执行环境 · 真实挖掘 · 执行测试 | 仅数据 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-Gym](https://arxiv.org/abs/2412.21139)<br>2024-12 | 来自 Python 仓库真实 issue 的可执行任务，首个开放 SWE 训练环境<br>规模：2,438 任务（据 SETA 表 1）<br>证据：常用标准基线<br>注意：规模小、覆盖窄 | 可执行环境 · 真实挖掘 · 执行测试 | 仅数据 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [Repo2RLEnv (FineEnvs)](https://github.com/huggingface/Repo2RLEnv)<br>Hugging Face · 2026 | 多管线框架（pr_diff、pr_runtime、commit_runtime、cve_patches、Tasksmith 等）把仓库转成 Harbor 任务<br>规模：示例集 HF_ML_Tasksmith 50 个验证任务<br>门禁：质量循环探测并修复判分器，任务标为 verified / needs_repair / blocked<br>注意：主要是工具包，未报告 RL 结果；与 CursorBench/SWE-sweep 的对应仅为类比（pr_diff 用补丁相似度加模型评审），未调研这两个榜的构造 | 框架 / 格式 · 真实挖掘 · 执行测试 | 仅代码 | CursorBench, SWE-sweep |
| [SWE-Lego](https://arxiv.org/abs/2601.01426)<br>华为诺亚方舟（未核实） · 2026-01 | 真实 PR 任务与 SWE-smith 式注入 bug 混合成数据集，配 error-masked SFT 与难度课程<br>规模：约 3.2 万任务，1.8 万条验证轨迹<br>难度：难度课程<br>证据：8B 42.2%、32B 52.6% Verified（TTS@16 达 58.8%）；混合数据消融贡献 +25.6%<br>注意：笔记只给 GitHub 链接，数据是否发布未写明；与 LegoEnv 的关系未核实 | 轨迹 / SFT · 真实挖掘 · 执行测试 | 仅代码 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [Tev / Tev-Gym](https://arxiv.org/abs/2610.18868)<br>UCLA/UW-Madison/Adobe（未核实） · 2026-10 | “潜在世界优先”，先建含领域、工作流与逐步期望状态的隐藏 spec，再渲染成长程环境，给进度势稠密奖励<br>规模：1,170 个环境，7 个领域<br>证据：Tev-27B 泛化到 TB3.0/4.0 子集，在 TB2.1 中程任务上达 Opus-4.8 水平<br>注意：仅有项目站，发布不明；与 FrontierSWE/SWE-Marathon 的对应为类比 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | FrontierSWE, SWE-Marathon, Terminal-Bench |
| [SWE-Hub](https://arxiv.org/abs/2603.00575)<br>Baidu（未核实） · 2026-03 | 多 agent 套件，Env Agent 建环境，Bug Agent 造跨模块回归（只给症状），SWE-Architect 造按需求建仓任务<br>注意：无数值、无发布；与 Pro/NL2Repo 的对应为类比；判分方式笔记未写明 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | SWE-bench Pro, NL2Repo-Bench |
| [SWE-Stream](https://arxiv.org/abs/2610.20193)<br>2026-10 | 大规模挖掘多语言仓库任务，F2P/P2P 校验加一致性与泄漏审查 agent，每仓库最多 20 题<br>规模：80,874 个验证任务 / 10,728 仓库 / 6 种语言；118,688 条轨迹<br>门禁：≥1 个 F2P 测试 + 受影响模块 P2P；每阶段最多重试 3 次；审查测试补丁不含修复、描述不泄露解<br>证据：匹配约 1.6 亿 token 时 Verified 45.6%，优于 R2E-Gym、SWE-smith、Scale-SWE；Qwen3-30B-A3B-Thinking Verified 69.0 / Multilingual 49.3 / Pro 45.42<br>注意：无发布 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [Open-SWE-Traces](https://arxiv.org/abs/2606.16038)<br>NVIDIA（未核实） · 2026-06 | 在 SWE-rebench-V2 的 2 万个宽松许可 PR 上用 OpenHands 与 SWE-agent 采集思考与非思考轨迹<br>规模：207,489 条轨迹，9 种语言<br>证据：30B-A3B Verified 61.7 / Multilingual 57.1 / Pro 36.8<br>注意：承诺发布但未见链接；蒸馏数据（MiniMax-M2.5 思考 + Qwen3.5-122B 非思考）；轨迹筛选方式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [daVinci-Env / OpenSWE](https://arxiv.org/abs/2603.13023)<br>GAIR（未核实） · 2026-03 | 64 节点多 agent 管线：探索仓库、写 Dockerfile、生成评测脚本、迭代分析测试，再做难度感知过滤<br>规模：45,320 个 Docker 环境 / 1.28 万+ 仓库；约 9k 优质环境与约 1.3 万条轨迹；成本约 $147 万<br>门禁：剔除不可解或过易环境<br>难度：难度感知过滤<br>证据：OpenSWE-32B Verified 62.4%，72B 66.0%；域外数学 +12、科学 +5<br>注意：仅 Python；声称 Dockerfile、评测脚本与基础设施开放，但摘要页未见链接 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-Next](https://arxiv.org/abs/2603.20691)<br>Waterloo/TIGER（未核实） · 2026-03 | 执行合并 PR 的 base/merged 提交对，只保留测试严格改善且无回归者；按“仓库季度”复用环境<br>规模：3,971 个种子仓库 → 102,582 候选对 → 2,308 实例；环境 639 GB<br>门禁：测试严格改善且无回归<br>证据：以更少轨迹获得更高 pass@1（摘要无数值）<br>注意：产出率约 2.2%；摘要页无发布链接 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [Scale-SWE (Immersion in the GitHub Universe)](https://arxiv.org/abs/2602.09892)<br>RUC（未核实） · 2026-02 | 三个沙箱 agent（装环境、写单测、写问题描述）跑遍 600 万 PR，构建可验证实例并生成轨迹<br>规模：10 万验证实例 / 约 5.2k 仓库；71,498 条轨迹<br>证据：Qwen3-30B-A3B-Instruct Verified 64%；被 SWE-Stream 用作基线数据源<br>注意：仅称“将公开”，发布未确认 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-Universe](https://arxiv.org/abs/2602.02361)<br>Alibaba Qwen（未核实） · 2026-02 | 自训练的高效构建 agent 把 5.2 万+ 仓库建成多语言可验证环境，迭代自验证并在环内检测 hacking<br>规模：807,693 个多语言可验证环境，5.2 万+ 仓库<br>门禁：迭代自验证；环内 hacking 检测<br>证据：Qwen3-Max-Thinking Verified 75.3%<br>注意：摘要页无发布 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [Self-Play SWE-RL (SSR)](https://arxiv.org/abs/2512.18552)<br>Meta FAIR（未核实） · 2025-12 | 同一 agent 交替注入 bug（以测试补丁定义）与修复 bug，只需装好依赖的沙箱仓库<br>难度：自博弈课程（注入与修复交替）<br>证据：自我提升 Verified +10.4 / Pro +7.8<br>注意：无发布；后续工作 SWE-growth（2611.23876） | 可执行环境 · 种子演化 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [BugPilot](https://arxiv.org/abs/2510.19898)<br>Microsoft Research（未核实） · 2025-10 | 让 agent 给仓库加功能，把其无意引入的 bug 转为修复任务<br>证据：FrogBoss-32B Verified 54.6%，FrogMini-14B 45.3%；以一半数据量超过其他 bug 数据集 2%<br>注意：无发布链接 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [SWE-Mirror](https://arxiv.org/abs/2509.08724)<br>ByteDance（未核实） · 2025-09 | 把真实 issue 的语义“镜像”到 40 个已有 Gym 环境的仓库中，批量生成新任务<br>规模：60,671 任务，4 种语言<br>证据：Verified 较 Qwen2.5-Coder 提升 +21.8（7B）/ +46.0（32B）<br>注意：无发布链接 | 可执行环境 · 种子演化 · 执行测试 | 仅论文 | SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [KAT-Coder-V2.5 AutoBuilder / KwaiClawEnv](https://arxiv.org/abs/2607.05471)<br>Kuaishou（未核实） · 2026-07 | 把多语言仓库重建为沙箱并做 F2P/P2P 验证，重写自包含 spec，回收接近成功的轨迹<br>门禁：F2P + P2P<br>注意：闭源；笔记无规模与效果数值 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | — |
| [SWE-Craft](https://openreview.net/forum?id=JtQbtZVoHo)<br>2026 | 先从基座模型失败轨迹诊断弱点，再用代码属性图定位目标代码，按规格、构造、验证解耦地定向合成多类 SWE 任务<br>注意：仅 OpenReview 投稿；据对方笔记为 ICLR 2027 在审稿件，均分 3.00 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | — |

缺口（无对应管线的 benchmark）：FrontierCode, SpecEngineeringBench, SWE-CoWork

### 终端与命令行 · Terminal & CLI

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Tmax](https://arxiv.org/abs/2606.23321)<br>AI2/UW（未核实） · 2026-06 | 按分类×难度×人设×判分器多样化等结构化轴独立采样任务，自包含容器加程序化判分，纯结果奖励 RL<br>规模：v1.1 共 13,565 个加固任务（Harbor Hub tmax/tmax-13k-v1.1）；审计前 TMax-15K 14,601<br>门禁：v1.1 审计剔除约 1k 任务<br>难度：难度为独立采样轴之一<br>证据：9B TB2.0 33%；配方在 2B–27B 均有效<br>注意：代码 Apache-2.0、数据 ODC-BY，但其中 Gemini 3.1 Pro 输出受 Google ToS 约束 | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | Terminal-Bench |
| [TerminalTraj](https://arxiv.org/abs/2602.01244)<br>Manchester/M-A-P（未核实） · 2026-02 | 筛选优质 GitHub 仓库建 Docker 环境，按镜像生成对齐任务，合成带逐实例可执行校验代码的轨迹<br>规模：3.2 万个 Docker 镜像，50,733 条验证轨迹，8 个领域<br>门禁：每个实例配可执行校验代码<br>证据：TerminalTraj-32B TB1.0 35.30%、TB2.0 22.00%（较基座最高 +20/+10）<br>注意：基于仓库，偏开发工具类任务 | 轨迹 / SFT · 真实挖掘 · 执行测试 | 数据+代码 | Terminal-Bench |
| [SETA (SETA-Synth / SETA-Evol)](https://arxiv.org/abs/2607.10891)<br>2026-07 | Synth 用适配器把 Stack Overflow、Unix SE、Kaggle、NL2Bash 转成环境，Evol 再扩展难度与多样性<br>规模：4,567 个验证环境（3,255 合成 + 1,312 演化），14 类<br>门禁：每任务 no-op 测试 + oracle 测试；rollout 后 Trajectory Judge（标出约 2%，94 个任务为设计缺陷）<br>难度：Evol 自适应调节难度与多样性<br>证据：Qwen3-8B GRPO TB2.0 12% vs 基线 3.6%；DeepSeek-V4-Flash 40%→43.0%<br>注意：正文 12%/3.6% 与表 3 的 10.7±1.3/3.1 不一致；自称最大的开源可验证终端 RL 数据集 | 可执行环境 · 真实挖掘 · 执行测试 | 仅数据 | Terminal-Bench |
| [Nemotron-Terminal (Terminal-Corpus / Terminal-Task-Gen)](https://arxiv.org/abs/2602.21193)<br>NVIDIA · 2026-02 | 基于种子与技能生成终端任务并改编已有数据集，构成 SFT 语料，研究过滤、课程与长上下文<br>规模：HF 显示 Terminal-Corpus 366k、Synthetic-Tasks 29.5k（单位未标）；SETA 表列 Terminal-Corpus 254k+<br>证据：TB2.0 8B 2.5→13.0、14B 4.0→20.2、32B 3.4→27.4；OT-Agent 与 Terminal-World 的标准基线<br>注意：规模数字不一致；称“大部分”数据开放；判分方式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | Terminal-Bench |
| [TermiGen](https://arxiv.org/abs/2602.07274)<br>UCSB/AMD（未核实） · 2026-02 | 多 agent 精炼循环产出功能有效的任务与容器，Generator-Critic 注入错误使轨迹含恢复环节<br>规模：3,500+ 环境（据 SETA 表 1）<br>门禁：多 agent 精炼确保任务与容器功能有效<br>证据：Qwen2.5-Coder-32B 在“TerminalBench”上 31.3%，高于 o4-mini<br>注意：仅 SFT；TB 版本不明；论文 CC BY-NC-SA | 可执行环境 · LLM 合成 · 执行测试 | 仅数据 | Terminal-Bench |
| [Envs-FORGE](https://arxiv.org/abs/2608.14312)<br>IDEA Research / HKUST-GZ · 2026-08 | 按目标通过率演化种子环境，逐种子用 MILP 选改写动作，联合改写指令、fixture、oracle、测试与 Dockerfile<br>规模：实验中每种方法 100 个验证环境<br>门禁：只有 oracle 得 1 的环境进入 RL<br>难度：由 verifier 奖励估计种子通过率，给 6 种投影动作打分，MILP 以通过率 τ=0.5（σ=0.2）为目标<br>证据：Qwen3.5-35B GRPO TB-core 40.0→49.2、TB2.0 23.0→29.4（较最佳固定配方 +2.1–2.4）；Verified 73.4→77.1<br>注意：规模小；代码在 DataArc-SynData-Toolkit | 可执行环境 · 种子演化 · 执行测试 | 仅代码 | Terminal-Bench, SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [TerminalHorizon](https://arxiv.org/abs/2610.13166)<br>2026-10 | 从真实专业工作出发，独立执行找出构建遗漏并据此重建环境，任务在前序结果上逐阶段扩展<br>规模：约 1.5K 个环境<br>难度：逐阶段扩展任务以拉长时程<br>证据：12 个基准上有提升（摘要无数值），含 12 小时研究案例<br>注意：仅项目页；与 SWE-Marathon 的对应为类比 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | Terminal-Bench, SWE-Marathon |
| [CLI-Universe](https://arxiv.org/abs/2606.22883)<br>M-A-P（未核实） · 2026-06 | 从 4 轴能力分类采样候选任务，经深度研究落到真实技术文档，再实例化 Docker 环境<br>规模：CLI-Universe-6K 轨迹<br>门禁：rubric 约束的测试构建、hint 条件过滤、严格 fail-to-pass；约 2/3 候选被丢弃<br>证据：Qwen3-32B TB2.0 33.4%，自称 ≤32B 开放数据最佳<br>注意：无发布链接 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | Terminal-Bench |
| [Terminal-World](https://arxiv.org/abs/2605.20876)<br>Beihang（未核实） · 2026-05 | 用 agent 技能（what/when/how）联合推导指令、环境与教师轨迹，技能再组合成团队与图<br>规模：5,723 个环境<br>证据：32B TB2.0 pass@1 31.5（仅用 1.2% 数据量超 Nemotron-Terminal-32B +4.5），pass@3 43.8<br>注意：无发布链接；判分方式笔记未写明 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | Terminal-Bench |
| [LiteCoder-Terminal](https://arxiv.org/abs/2605.29559)<br>ISCAS（未核实） · 2026-05 | 不爬仓库，从领域规格“零依赖”合成终端 SFT 轨迹与 RL 环境<br>规模：11,255 条 SFT 轨迹（10 个领域）；602 个 RL 环境<br>证据：32B TB1.0 29.06、TB2.0 18.54、TB-Pro 34.00，DMPO 进一步提升<br>注意：摘要页无发布链接；判分方式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | Terminal-Bench |
| [SkillSynth](https://arxiv.org/abs/2604.25727)<br>Tencent（未核实） · 2026-04 | 以场景为转移节点构建技能图，采样路径经多 agent 框架变成任务，用于训练 Hy3 Preview<br>注意：无数值、无发布；与 Terminal-Bench 的对应为类比；判分方式笔记未写明 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | Terminal-Bench |
| [CLI-Gym](https://arxiv.org/abs/2602.10999)<br>Huawei（未核实） · 2026-02 | 环境反演，agent 追溯 Dockerfile 与环境历史，把健康环境回滚到出错旧状态，以故障状态加报错为任务<br>规模：1,655 任务<br>证据：LiberCoder 在“Terminal-Bench”上 46.1%（+21.1）<br>注意：TB 版本不明；无发布链接；判分方式笔记未写明 | 可执行环境 · 逆向合成 · 终态检查 | 仅论文 | Terminal-Bench |
| [Endless Terminals](https://arxiv.org/abs/2601.16443)<br>Stanford/Wisconsin（未核实） · 2026-01 | 四阶段程序化管线（任务描述→构建并验证容器→完成测试→可解性过滤），配二元奖励 PPO<br>规模：3,255 任务<br>门禁：容器验证 + 完成测试 + 可解性过滤<br>证据：自有 dev 集 Qwen2.5-7B 10.7→53.3%<br>注意：向 TB2.0 迁移弱（2.2→3.4；Qwen3-8B 1.1→6.7）；摘要页无发布链接 | 可执行环境 · 程序化 · 执行测试 | 仅论文 | Terminal-Bench |

### 从零构建与软件复刻 · Greenfield Building & Replication

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [ProgramGen](https://arxiv.org/abs/2612.03336)<br>Lego-X · 2026-12 | 真实仓库改造成从零构建环境，正向按 ≥600 词 spec 实现（Python），逆向只靠查询参考二进制重写（Go/Rust/C/C++）<br>规模：处理 9.8 万正向 + 8.8 万逆向仓库（产出率 6.0%/9.2%）→ 6,122 个环境（正向 2,142 / 逆向 3,980，5,931 个已验证）；2,585 条轨迹<br>门禁：正向要求仓库 ≥20 测试、参考通过率 ≥90%、行覆盖 ≥50%，critic 检查 spec 覆盖被测接口；逆向每个测试须过 2 次参考运行并拒绝 8 个固定 dummy 程序，≥200 测试覆盖 ≥8 类行为；离线重放判分器并检查隔离<br>证据：Qwen3.8-27B NL2Repo 39.3→46.6、ProgramBench 48.0→61.0、DeepSWE 41.6→60.2、TB2.1 60.7→70.8、SWE-bench Pro V2 Hard 76.5→84.3<br>注意：2026-12 刚发布；无显式难度旋钮；每个接收环境约 190 万–730 万 token；Apache-2.0，Harbor 格式 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | ProgramBench, NL2Repo-Bench, DeepSWE, SWE-bench Pro, Terminal-Bench |
| [NL2Repo-Bench](https://github.com/multimodal-art-projection/NL2RepoBench)<br>M-A-P（未核实） · 2025-12 | 空工作区加一份需求文档，产出可安装 Python 库并通过上游 pytest；数据、Docker 环境与工具包开放<br>规模：104 任务，9 类<br>注意：仅 Python | 评测集 · 真实挖掘 · 执行测试 | 数据+代码 | NL2Repo-Bench |
| [MindForge](https://arxiv.org/abs/2607.27146)<br>Queen's U.（未核实） · 2026-07 | 把开源 CLI 程序做成只暴露编译后参考二进制与文档的无源码环境，仓库与 ProgramBench 不相交<br>证据：Qwen3.6-27B ProgramBench 37.98→49.51；DeepSWE +14.16、NL2Repo +10.70、Verified +5.04、Pro +5.93、Multilingual +5.22<br>注意：无发布链接；规模未给出；教师为 GLM-5.2 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | ProgramBench, DeepSWE, NL2Repo-Bench, SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified, SWE-bench Multilingual |
| [RepoFactory + Environment Evolution Loop](https://arxiv.org/abs/2611.21152)<br>2026-11 | 把真实仓库转成“按语言 spec 构建完整项目”的环境，训练前用代理信号演化环境<br>规模：10,159 个环境，17 个软件领域<br>难度：演化环境以最大化 有效性×结构耦合×实现范围 的乘积目标<br>证据：Qwen3.5-35B-A3B（RepoHorizen）NL2Repo-Bench +22.6（无演化 +17.5）；5 个长程基准平均 +8.5<br>注意：无代码/数据链接；判分方式笔记未写明 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | NL2Repo-Bench |
| [ProgramGym (Program-Env)](https://arxiv.org/abs/2610.13395)<br>厦门大学（未核实） · 2026-10 | 从已有仓库构建 C/C++/Go/Rust 程序复刻环境，反馈循环修复沙箱构建并改进黑盒测试<br>规模：1,648 个环境（C/C++/Go/Rust）<br>门禁：反馈循环修复构建、改进黑盒测试<br>证据：ProgramBench SFT 34.87→42.84；Program-Agent 工作流 55.71–56.25<br>注意：仅称“将发布” | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | ProgramBench |
| [DeNovoSWE](https://arxiv.org/abs/2606.10728)<br>2026-06 | 沙箱 agent 工作流分治生成“文档→整仓”实例，critic 修复，按难度过滤轨迹<br>规模：4,818 个实例<br>难度：难度感知轨迹过滤<br>证据：Qwen3-30B-A3B BeyondSWE-Doc2Repo 5.8→47.2<br>注意：与 Scale-SWE 同组；实例来源与验证细节摘要未给出；无发布链接 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | NL2Repo-Bench |
| [SWE-Playground](https://arxiv.org/abs/2512.12216)<br>CMU（未核实） · 2025-12 | 不依赖 GitHub，由 LLM 与 agent 从零生成项目和任务（含用单测复现 issue、实现库）<br>证据：以显著更少轨迹在 3 个基准上取得相当表现<br>注意：摘要页证据单薄，无规模与发布链接；与 NL2Repo 的对应为类比 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | NL2Repo-Bench |

### Web 前端与视觉设计 · Web & Design Generation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [ArtifactsBench](https://arxiv.org/abs/2507.04952)<br>Tencent Hunyuan（未核实） · 2025-07 | 渲染每个产物并截取时序截图，MLLM 评审结合截图与代码按逐题 checklist 打分，可作离线评审器<br>规模：1,825 任务<br>证据：与 WebDev Arena 排名一致性 94.4%；与人类专家成对一致率 >90%<br>注意：是评审器而非训练数据；任务来源笔记未写明 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | Code Arena (WebDev), DesignArena |
| [VinciCoder](https://arxiv.org/abs/2511.00391)<br>Meituan（未核实） · 2025-11 | 直接生成对加视觉反馈精炼任务做 SFT，ViRL 以渲染图与目标图的多尺度 patch 相似度为奖励<br>规模：160 万 SFT（130 万直接生成对 + 30 万视觉反馈精炼任务）<br>注意：图像→代码，非开放式设计；摘要未列评测基准；数据构建来源笔记未写明 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | DesignArena |
| [WebGen-Bench / WebGen-Instruct + WebGen-Agent](https://arxiv.org/abs/2505.03733)<br>CUHK MMLab（未核实） · 2025-05 | 网站生成指令集与迭代 agent，VLM 截图评分加 GUI-agent 测试分既用于回溯，也作 Step-GRPO 逐步奖励<br>规模：6,667 条指令（未核实，来自 awesome 列表）<br>证据：Qwen2.5-Coder-7B WebGen-Bench 准确率 38.9→45.4；Claude-3.5-Sonnet + agent 26.4→51.9<br>注意：VLM 判分可被 hack；agent 代码摘要页未给链接；指令来源笔记未写明；与 Vibe Code Bench 的对应为类比 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 仅数据 | Code Arena (WebDev), Vibe Code Bench |
| [WebDev Arena preference-10k](https://huggingface.co/datasets/lmarena-ai/webdev-arena-preference-10k)<br>LMArena · 2025 | web.lmarena.ai 上的真实匿名对战，含提示、两个模型的代码回答与人类投票<br>规模：约 1.05 万场对战（采自 2024-12 至 2025-01）<br>证据：真实人类投票<br>注意：自定义许可，可研究与商用但禁止再分发；模型旧、规模小 | 轨迹 / SFT · 真实挖掘 · 偏好对战 | 仅数据 | Code Arena (WebDev) |
| [UI2Code^N](https://arxiv.org/abs/2511.08195)<br>Zhipu/THU（未核实） · 2025-11 | CPT+SFT+RL 配方与 9B 模型，交互式视觉优化循环，RVPO 对渲染候选做相对排序而非绝对打分<br>证据：自称在 UI 起稿、润色与编辑上 SOTA<br>注意：数据规模未知；仅开放代码与模型 | 框架 / 格式 · LLM 合成 · 偏好对战 | 仅代码 | DesignArena |
| [WebCoder / Webdev-World](https://arxiv.org/abs/2610.23104)<br>Zhipu/THU（未核实） · 2026-10 | 可执行 Web 开发 RL 环境（代码编辑、运行应用、浏览器检查、技能），独立 verifier 按需求给终版应用打分<br>证据：WebCoder-27B Webdev-Bench 64.8→72.8（Opus-4.8 65.1）；Vision2Web 41.1→62.4<br>注意：仅项目页，发布不明；任务来源与 verifier 类型笔记未写明 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅论文 | Code Arena (WebDev), Vibe Code Bench |
| [WebVibe-32K](https://arxiv.org/abs/2611.34292)<br>Tencent/Shanghai AI Lab（未核实） · 2026-11 | Y→X 逆向合成，先在浏览器验证跨页与页内交互，再从回放确认的状态推导多模态 spec，附执行契约<br>规模：31,542 个站点<br>门禁：只用回放确认的状态<br>证据：InteractiveCoder-9B Vision2Web L2 功能分 20.2→55.2<br>注意：未发布 | 轨迹 / SFT · 逆向合成 · 执行测试 | 仅论文 | Code Arena (WebDev) |
| [InterWebCoder](https://arxiv.org/abs/2610.28610)<br>CUHK（未核实） · 2026-10 | 记录真实交互轨迹，合成自包含页面与测试脚本并按归因修复失败；奖励为测试通过率加状态级视觉相似度<br>规模：2,058 任务 → 1,736 个验证<br>门禁：失败归因修复<br>证据：9B IWR-Bench 48.54、Vision2Web 48.42；奖励延迟比 MLLM 评审低 97% 以上<br>注意：未发布 | 可执行环境 · 逆向合成 · 执行测试 | 仅论文 | Code Arena (WebDev) |
| [WebGrader](https://arxiv.org/abs/2608.06474)<br>2026-08 | 从每个需求导出可执行 Flow Contract，在真实浏览器中运行并收集视觉、DOM、响应与持久状态证据<br>门禁：离线循环发现 verifier 技能后冻结<br>证据：8B WebGen-Bench 功能分 52.01%（较外观+脚本奖励 +7.88）<br>注意：未发布 | 框架 / 格式 · LLM 合成 · 执行测试 | 仅论文 | Vibe Code Bench |

缺口（无对应管线的 benchmark）：AA-3D

### 算法与竞赛编程 · Competitive Programming

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [X-Coder](https://arxiv.org/abs/2601.06953)<br>Tsinghua + MSR · 2026-01 | 从 1 万个 TACO 片段抽特征并广度/深度演化，两阶段生成 CF/LeetCode/AtCoder 风格题目、解与测试<br>规模：20 万 SFT + 4 万 RL<br>门禁：8 个解多数投票标注输出（TACO 上准确 94.7%）；GPT-5-high 代理求解器剔除零通过任务（约 36.9%）<br>难度：代理求解器难度过滤；测试按难度加权<br>证据：X-Coder-14B LCB v5 67.5 / v6 63.4（avg@8）；Codeforces 48.3<br>注意：合成分布可能偏离真实竞赛 | 可验证题库 · LLM 合成 · 执行测试 | 数据+代码 | LiveCodeBench, Codeforces Rating |
| [CodeContests-O](https://arxiv.org/abs/2601.13682)<br>USTC（未核实） · 2026-01 | 为 CodeContests 重生成测试，用已知正确与错误解运行测试，把失败反馈回生成器提升保真度与区分度<br>规模：在约 1.1×10^7 份解上评估<br>门禁：用已知正确/错误解检验测试<br>证据：TPR 89.37 / TNR 90.89（较 CodeContests+ +9.37）；Qwen2.5-7B LCB +9.52%<br>注意：前作 CodeContests+（ByteDance Seed，2025-06，以 172 万标注提交验证）据称同质化 | 可验证题库 · LLM 合成 · 执行测试 | 数据+代码 | LiveCodeBench, Codeforces Rating |
| [LiveCodeBench Pro](https://arxiv.org/abs/2506.11928)<br>2025-06 | 持续收录新的 Codeforces/ICPC/IOI 题目，奥赛奖牌得主标注算法标签并剖析失败<br>难度：持续更新新题<br>注意：开放形式仅见网站 livecodebenchpro.com；判分方式笔记未写明 | 评测集 · 真实挖掘 · 执行测试 | 仅数据 | Codeforces Rating, LiveCodeBench |
| [OpenCodeReasoning / OCR-II](https://arxiv.org/abs/2504.01943)<br>NVIDIA（未核实） · 2025-04 | 蒸馏推理 SFT 数据，OCR-II 为题-解-批判三元组，两阶段 SFT（先生成、再生成+批判），扩展 LCB 到 C++<br>规模：OCR-II 250 万三元组 / 约 3.5 万题（OCR-I 约 73.6 万，据 X-Coder 表 1）<br>证据：与最佳开源蒸馏模型持平或更好（摘要）<br>注意：蒸馏数据，无新题；HF 开放状态来自记忆（未核实）；判分方式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | LiveCodeBench |
| [open-r1/codeforces](https://huggingface.co/datasets/open-r1/codeforces)<br>Hugging Face · 2025 | Codeforces 题目加重生成测试，公开测试被截断时补测试，按与正确人类解的一致性过滤<br>门禁：新测试须与正确人类解一致<br>证据：被开源 R1 复现广泛使用<br>注意：最后更新于 2025-05；规模未核实 | 可验证题库 · 真实挖掘 · 执行测试 | 仅数据 | Codeforces Rating |
| [rStar-Coder](https://arxiv.org/abs/2505.21297)<br>Microsoft Research Asia（未核实） · 2025-05 | 由种子题与 oracle 解生成新的可解题，三步生成测试输入，互验证标注输出，配长 CoT 解<br>规模：41.8 万题，58 万个解<br>门禁：三步测试输入生成；互验证输出标注<br>证据：LCB Qwen2.5-7B 17.4→57.3、14B 23.3→62.5；USACO 7B 16.15%<br>注意：笔记只给 GitHub 链接，数据是否发布未写明 | 可验证题库 · 种子演化 · 执行测试 | 仅代码 | LiveCodeBench |
| [AutoCode](https://arxiv.org/abs/2510.12803)<br>LiveCodeBench Pro 团队（未核实） · 2025-09 | LLM 出题管线，对 rating <2200 的种子题生成新变体，参考解与暴力解交叉校验，多轮验证题面与测试<br>门禁：参考解与暴力解交叉校验过滤畸形题；题面与测试多轮验证<br>难度：以 rating <2200 的种子题为起点生成变体<br>证据：测试集与官方判定约 99% 一致（HardTests <81%）；特级大师评定新题达比赛水准<br>注意：LLM 倾向重组已知算法；仅见项目页，代码与数据发布未写明 | 可验证题库 · 种子演化 · 执行测试 | 仅论文 | Codeforces Rating, LiveCodeBench |

### 函数级代码生成 · Function-level Code Generation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [OpenCodeInstruct](https://arxiv.org/abs/2504.04030)<br>NVIDIA（未核实） · 2025-04 | 每条样本含题目、解、测试、执行反馈与 LLM 质量评估的大规模代码指令数据<br>规模：500 万<br>证据：HumanEval、MBPP、LCB、BigCodeBench 均有提升（摘要为定性描述）<br>注意：开放形式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | —<br>原对标（已归档）：HumanEval / MBPP, BigCodeBench |
| [KodCode](https://arxiv.org/abs/2503.02951)<br>2025-03 | 合成题目→生成解与单测→自验证（难题追加尝试），题目改写为多种格式，R1 回答经测试拒绝采样<br>规模：44.7 万三元组（未核实）<br>门禁：自验证；测试拒绝采样<br>证据：HumanEval(+)、MBPP(+)、BigCodeBench、LCB 上 SOTA，超过 Qwen2.5-Coder-32B-Instruct<br>注意：开放形式笔记未写明 | 可验证题库 · LLM 合成 · 执行测试 | 仅数据 | —<br>原对标（已归档）：HumanEval / MBPP, BigCodeBench |
| [AceCoder](https://arxiv.org/abs/2502.01718)<br>TIGER-Lab（未核实） · 2025-02 | 从已有代码数据合成（题目, 测试）对，按通过率构造偏好对训练 Bradley-Terry 奖励模型，并做测试通过 RL<br>证据：从 Qwen2.5-Coder-base 做 R1 式 RL 80 步，HumanEval+ +25%、MBPP+ +6%<br>注意：规模摘要未给；开放形式笔记未写明 | 可验证题库 · LLM 合成 · 执行测试 | 仅数据 | —<br>原对标（已归档）：HumanEval / MBPP, BigCodeBench |
| [SelfCodeAlign](https://arxiv.org/abs/2410.24198)<br>2024-10 | 种子片段→概念→新任务→多个带测试回答→沙箱验证，全程同一模型自对齐，不蒸馏<br>规模：7.4 万（CodeQwen1.5-7B）<br>门禁：沙箱执行验证<br>证据：HumanEval+ 67.1；StarCoder2-Instruct 的基础<br>注意：开放形式笔记未写明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | —<br>原对标（已归档）：HumanEval / MBPP |

缺口（无对应管线的 benchmark）：Aider Polyglot

## 智能体与工具使用 · Agents & Tool Use

调用工具与 MCP、操作电脑和手机、联网检索。国产厂商普遍把这一类统称 Agentic。

### 工具调用与 MCP · Tool Use & MCP

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Davinci-Tool / Davinci-ToolData](https://arxiv.org/abs/2610.16867)<br>Shanghai Innovation Institute, Tongji University, USTC, Southeast University · 2026-10 | 两条管线（从独立系统执行反推任务 EGTS + 可审计环境合成 EES）产出可复原状态、轨迹与执行校验器<br>规模：30,395 条验证轨迹，覆盖 2,260 个被调用工具名<br>门禁：执行校验器确认结果达成；保留可复原状态与执行痕迹；复用 EES 状态与校验器比较候选动作构造 DPO 偏好<br>证据：Qwen3-Coder-30B-A3B τ² 52.4→88.2、BFCL v4 多轮 30.4→62.8、MCP-Atlas 16.9→56.2，三项均超 480B 同族模型<br>注意：HF 数据集许可证标为 other；README 称在其设定下超 Toucan-1.5M 7.4/18.7/30.3 分（作者自报） | 轨迹 / SFT · LLM 合成 · 终态检查 | 数据+代码 | τ-bench 系列, BFCL, MCP-Atlas |
| [SkillGym (ECNU)](https://arxiv.org/abs/2609.27717)<br>East China Normal University, Shanghai AI Laboratory · 2026-09 | 把人写 agent skill 转成可执行可验证训练环境：skill→任务实例化、代码检查器判分、对比执行评估 skill 依赖度<br>规模：2,756 个环境（12 类）、8,364 条成功轨迹，平均 49 次工具调用<br>门禁：代码检查器判定结果；有/无 skill 对比执行确认任务确实依赖该 skill<br>证据：Claude Code 下 Qwen3.5-35B-A3B SFT 后 SkillsBench v1.1 +28.13（有 skill）/+12.38（无 skill），Terminal-Bench 2.1 +19.10，GDPval-AA v2 +199 Elo<br>注意：与 MBZUAI 的同名 SkillGym（2609.37539）是不同工作；HF 数据集许可证标为 other | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | SkillsBench, Terminal-Bench, GDPval |
| [SAP (State-Guided Data Synthesis with Argument Provenance)](https://arxiv.org/abs/2609.06124)<br>2026-09 | 在工具 FSM 上加权随机游走，绑定每个参数的来源（provenance）并逐组执行、逐轮校验，合成长程参数依赖的多轮轨迹<br>门禁：参数须绑定到已执行历史；逐轮校验<br>证据：SAP-4B 在 τ² 上匹配或超过多数 8B 基线；EMNLP 2026<br>注意：README 自述 BFCL v4 上 4B 落后 8B 基线 | 轨迹 / SFT · LLM 合成 · 执行测试 | 数据+代码 | τ-bench 系列, BFCL |
| [Data Turnstile](https://arxiv.org/abs/2607.29250)<br>Amazon AGI · 2026-07 | 从用户 API 定义出发，把多轮工具交互拆成受约束的逐步生成并配校验与错误反馈回路的函数调用数据框架<br>规模：1,025 个 API、100,262 条多轮交互<br>难度：可控 API 多样性与对话复杂度<br>证据：Qwen3-0.6B BFCL 单轮 75.9%（基座开思考 67.4%）；Qwen3-1.7B τ² Telecom pass^1 6.6→31.1%<br>注意：数据集 CC BY-NC 4.0（非商用）；代码仓库只带 42 个 demo API，不接受 PR | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | BFCL, τ-bench 系列 |
| [GAIS (Grounded Agentic Interaction Synthesis)](https://arxiv.org/abs/2606.02001)<br>Renmin University of China, Tencent, Peking University · 2026-06 | 以真实 MCP 服务器为锚构建协议化环境，再用结构引导规划强制逻辑依赖与对抗策略，生成复杂长程任务<br>门禁：同一初始状态下执行 agent 序列与参考轨迹比对终态；只读任务改用响应须覆盖参考轨迹的校验<br>证据：BFCL、τ²、ACEBench 上显著超 SOTA 合成数据基线，基座模型可达到或超过官方指令版 | 轨迹 / SFT · 真实挖掘 · 终态检查 | 数据+代码 | BFCL, τ-bench 系列 |
| [EnvScaler](https://arxiv.org/abs/2601.05808)<br>RUC-NLPIR · 2026-01 | SkelBuilder 经主题挖掘、逻辑建模与质量评估搭环境骨架，ScenGenerator 写场景与规则化轨迹校验函数<br>规模：191 个环境、约 7K 场景<br>门禁：环境骨架质量评估；规则化轨迹校验函数<br>证据：在 3 个多轮多工具基准上提升 Qwen3 | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | τ-bench 系列, AutomationBench |
| [MCP-Flow](https://arxiv.org/abs/2510.24284)<br>2025-10 | Web agent 自动发现 MCP 服务器，合成并过滤指令–函数调用对与轨迹<br>规模：1,166 个服务器、11,536 个工具；68,733 条指令–调用对、6,439 条轨迹<br>证据：提升 MCP 工具选择、调用生成与 agentic 任务表现<br>注意：以单次调用监督为主，轨迹较少；过滤方式笔记未详述 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | MCP-Atlas, BFCL |
| [SkillGym (MBZUAI)](https://arxiv.org/abs/2609.37539)<br>MBZUAI · 2026-09 | 爬取网上 skill 并保留可离线复现者，builder-reviewer 构造带参考解与可执行校验器、难度可控的四类任务<br>规模：6.8K 个环境、19,053 条验证成功轨迹<br>门禁：skill 工作流须离线可复现；每个任务配参考解与可执行校验器<br>难度：难度可控，四类任务<br>证据：2B–122B 模型在四个 skill 使用基准（含 SkillsBench）上提升；Qwen3.5-9B SFT 在其中两个超未训练 397B；读取相关 skill 比例 28%→96%<br>注意：与 ECNU 的同名 SkillGym 不同；SkillsBench 具体增幅摘要未给 | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | SkillsBench |
| [SPADE](https://arxiv.org/abs/2608.19197)<br>2026-08 | 单一 LLM 兼任环境设计者（写 Gym 式 reset/step 的长程有状态环境代码）与求解者，以有无特权提示的回报差估计遗憾自博弈<br>规模：已发布 7,872 个验证过的 Python 环境（GPT-5.5 静态语料）及 4B/8B/30B-A3B 检查点<br>难度：遗憾信号驱动设计者瞄准能力边缘；以预训练文档为设计依据并累积环境记忆<br>证据：30B 规模较最强固定环境基线：BFCL-v4 多轮 +5.7、ACEBench-Agent +13.9；8 个推理基准均值 +5.3<br>注意：作者标注 work in progress | 程序化生成器 · LLM 合成 · 执行测试 | 数据+代码 | BFCL |
| [daVinci-Agency](https://arxiv.org/abs/2602.02619)<br>GAIR, Shanghai Innovation Institute, Shanghai Jiao Tong University, PolyU · 2026-02 | 从真实仓库的 PR 链挖长程监督：连续提交做渐进任务分解，统一功能目标保持一致，bug 修复历史提供可验证精化<br>规模：239 条轨迹，平均 8.5 万 token、116 次工具调用<br>证据：GLM-4.6 仅用 239 条样本微调，Toolathlon 相对提升 47%<br>注意：数据源为软件 PR，与 coding.swe 交叉；HF 数据集许可证标为 other | 轨迹 / SFT · 真实挖掘 · 执行测试 | 数据+代码 | Toolathlon |
| [ASTRA](https://arxiv.org/abs/2601.21558)<br>Beike Language and Intelligence (Lianjia) · 2026-01 | 基于 MCP 工具调用图拓扑合成 SFT 轨迹，并把分解后的问答轨迹转成代码可执行、规则可验证的多轮 RL 环境<br>门禁：问题分解→工具必要性检查→验证→环境合成→工具合并；轨迹级奖励兼顾完成度与交互效率<br>证据：ASTRA-14B/32B-Thinking 在 BFCL-v3 多轮等工具基准上达同尺寸 SOTA，亦评 ACEBench<br>注意：代码 Apache-2.0；HF 只见 ASTRA-SFT-1k 与 ASTRA-RL-1k 样本集，完整数据规模未核实 | 可执行环境 · LLM 合成 · 答案匹配 | 数据+代码 | BFCL |
| [LoopTool](https://arxiv.org/abs/2511.09148)<br>Shanghai Jiao Tong University, Xiaohongshu · 2025-11 | 模型感知的闭环数据演化：贪心能力探测定位短板，开源评审模型纠正标注错误，按失败扩展新难样本<br>规模：LoopTool-23k<br>门禁：Judgement-Guided Label Verification 逐轮纠错<br>证据：8B 模型超过其 32B 数据生成器，BFCL-v3 与 ACEBench 同尺寸 SOTA<br>注意：全流程只用开源模型 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 数据+代码 | BFCL |
| [TOUMAII / TOUMAII-Gen](https://arxiv.org/abs/2611.26722)<br>Technical University of Munich (TUM.ai), IBM Research · 2026-11 | 以现有工具调用 SFT 数据为源，用模型自然产生的调用失败构造并校验 DPO 偏好对的源无关生成管线<br>规模：约 450 万对（由 Toucan-1.5M 三个子集派生）+ ToolACE 派生 100,846 对<br>证据：3B 模型 DPO 后与其他高质量工具调用偏好数据集持平<br>注意：workshop 论文；增益仅为与已有偏好数据持平 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | — |
| [SynthTools](https://arxiv.org/abs/2511.09572)<br>2025-11 | 全 LLM 管线：自顶向下分层生成领域工具环境，模拟并校验工具，自底向上生成可验证任务与多步轨迹<br>规模：73,883 个验证工具、6,800 个环境、100 个领域，79,925 个可验证任务<br>门禁：过滤无法可靠模拟的工具；任务记录初始/最终环境状态<br>难度：难度、长度、轨迹组成与领域可控<br>证据：多尺寸 Qwen3 训练后在多个工具基准（含真实 API 基准，如 ACEBench）上提升<br>注意：工具由 LLM 模拟；数据以仓库内 task_content.jsonl 发布 | 可执行环境 · LLM 合成 · 终态检查 | 数据+代码 | — |
| [MidTool / MidTool-Mix](https://arxiv.org/abs/2608.20314)<br>Snowflake, University of Washington, UNC Chapel Hill · 2026-08 | 面向工具使用的中训练语料：web、PDF、代码数据结合真实 API、MCP 技能与文档工作流合成的监督<br>证据：Qwen3-4B/8B-Base 中训练后，后续 SFT 与 RL 在 BFCL、τ²、MCP-Universe 上均优于基线<br>注意：HF 已发布 MidTool-Mix 与模型；合成监督的校验方式未核实；数据集许可证标为 other | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅数据 | BFCL, τ-bench 系列 |
| [Toucan](https://arxiv.org/abs/2510.01179)<br>IBM, MIT-IBM Watson AI Lab, UW · 2025-10 | 从 GitHub/Smithery 爬取真实 MCP 服务器，多模型生成查询，真实执行工具产出轨迹并做规则+模型校验<br>规模：150 万条轨迹，495 个真实 MCP 服务器、2,000+ 工具；精选 SFT 子集 11.9 万条<br>门禁：剔除工具报错的服务器；模型质量过滤查询；规则与模型双重校验轨迹<br>证据：微调模型在 BFCL V3 上超更大闭源模型；HF 月下载约 1.84 万、约 80 个衍生模型<br>注意：数据采集于 2025 年 6–9 月，工具输出有时效；社区服务器可能失效；PII 去除仅规则级；仅剔除全部调用失败的轨迹，错误样本仍保留 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅数据 | BFCL, MCP-Atlas |
| [SKT](https://arxiv.org/abs/2608.02287)<br>2026-08 | 从公开技能中选单/多技能组合合成任务包，规则 + agent 校验并反馈修复，只留充分使用技能的成功轨迹<br>规模：2,000 个技能 → 4,000 个任务包 → 27,164 条验证轨迹<br>门禁：规则与 agent 双重校验 + 反馈修复；只保留实质使用每个所需技能的成功轨迹<br>证据：SFT 在多个 harness 上稳定提升技能使用，增益随技能覆盖增长；在 SkillsBench 等上评测（未核实） | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | SkillsBench |
| [ToolACE](https://arxiv.org/abs/2409.00920)<br>2024-09 | 自进化构建 API 池，多 agent 生成对话，规则 + 模型双层校验<br>规模：26,507 个 API<br>门禁：规则 + 模型双层校验<br>证据：8B 模型在 BFCL 上比肩 GPT-4<br>注意：仅发布部分数据；SynthAPI 报告此类 LLM 模拟数据在有状态 AppWorld 上普遍不如零样本 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅数据 | BFCL |
| [APIGen / xLAM-60k](https://arxiv.org/abs/2406.18518)<br>Salesforce · 2024-06 | 基于 21 类 3,673 个可执行 API 生成函数调用数据，经格式、真实执行、语义三级校验<br>规模：3,673 个 API；HF 发布 6 万条<br>门禁：格式检查 → 真实执行 → 语义检查<br>证据：7B 模型发布时 BFCL SOTA | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅数据 | BFCL |
| [EvoMCP](https://arxiv.org/abs/2610.41479)<br>2026-10 | 用 rollout 找学生能力缺口，演化种子任务的指令与环境状态并保持判分器对齐，修复失败轨迹后 SFT 迭代<br>难度：按学生能力缺口定向演化任务<br>证据：Toolathlon +16.5%、MCPMark +10.2%、MCP-Atlas +12.6%（绝对值），唯一在三个 MCP 难基准上均报增益<br>注意：依赖已验证种子任务，属演化而非从零生成；笔记仅给出 GitHub 项目地址 | 可执行环境 · 种子演化 · 执行测试 | 仅代码 | Toolathlon, MCPMark, MCP-Atlas |
| [Agent World Model (AWM)](https://arxiv.org/abs/2602.10090)<br>Snowflake · 2026-02 | 全合成管线生成代码驱动、数据库支撑的可执行环境，奖励直接读取数据库状态<br>规模：1,000 个环境<br>证据：仅用合成环境训练即在 3 个分布外基准上提升；被 Agent-World、SynthAPI 用作基线 | 可执行环境 · LLM 合成 · 终态检查 | 仅代码 | τ-bench 系列, BFCL, AutomationBench |
| [ToolSpace](https://arxiv.org/abs/2611.05036)<br>Renmin University of China, Fudan University, Shanghai Jiao Tong University · 2026-11 | 从真实 MCP 服务与开放 agent 语料的执行轨迹中用确定性规则挖调用依赖，聚类成环境，状态感知随机游走反编译出带断言的任务<br>门禁：依赖边须有执行见证（非 LLM 判断）；仅保留能从初始状态成功重放的样本；只对改写状态的环境合成数据库<br>难度：随机游走长度与回滚；可生成 AutomationBench 与 τ³-Bench Banking 的 Pro 难版本（7 个前沿模型最多降 38.2 分）<br>证据：Qwen3.6-35B-A3B 七个长程工具基准均分 23.0→41.0（加 RL 43.2），GLM-5.2 44.6→56.6<br>注意：仓库只以 AutomationBench（47 服务、758 端点）示例发布管线，完整工具图未发布；默认在线评测依赖第三方 API | 可执行环境 · 真实挖掘 · 终态检查 | 仅代码 | AutomationBench, τ-bench 系列 |
| [EnvOpt](https://arxiv.org/abs/2611.41901)<br>Microsoft Research · 2026-11 | 数据 agent 把策略失败整理成可追溯行为图，规划并迭代构建针对性工具使用环境，随目标模型变化闭环更新<br>门禁：内层 build-review 循环检查环境是否忠实实现训练目标<br>证据：Qwen3-4B/8B/30B-A3B 上 10 轮持续提升 τ²、BFCL-v4 多轮与 AppWorld，原生 Codex 数据 agent 无一致提升<br>注意：代码 MIT 已发布，模型检查点 coming soon | 可执行环境 · 种子演化 · 执行测试 | 仅代码 | τ-bench 系列, BFCL |
| [SkillCorpus](https://arxiv.org/abs/2607.15557)<br>EverMind · 2026-07 | 聚合约 82.1 万个公开 SKILL 文件，多阶段策展为带 16 类分类与效用/鲁棒/安全质量维度的技能库，配检索选择模型<br>规模：约 82.1 万→96,401 个技能（论文）；README 称在线目录 114,190 个，10 月版 300,473 个<br>门禁：多阶段过滤加安全与许可证闸门<br>证据：SkillsBench +7.5 pp，GDPval、QwenClawBench 亦有提升<br>注意：完整语料 HF 发布标为 coming soon，仅 1K demo 可下载；各技能保留上游许可证 | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 仅代码 | SkillsBench, GDPval |
| [TRACE (Capability-Targeted Agentic Training)](https://arxiv.org/abs/2604.05336)<br>Stanford University · 2026-04 | 对比成功与失败轨迹识别缺失能力，为每项能力合成奖励该能力的定向环境，各训 LoRA 后组合成 MoE<br>证据：τ² +15.3、SWE-bench Verified Pass@1 +15.0，分别超 GEPA、SWE-RL 8.6、8.4 分；rollout 用量不到基线四分之一 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅代码 | τ-bench 系列, SWE-bench Pro<br>原对标（已归档）：SWE-bench Verified |
| [CoEvolve](https://arxiv.org/abs/2604.15840)<br>AMAP, Alibaba Group · 2026-04 | 从 rollout 提取遗忘与不确定性信号定位易错交互模式，引导 LLM 合成任务，经环境交互验证后更新数据分布<br>证据：AppWorld 与 BFCL 上 Qwen2.5-7B / Qwen3-4B / Qwen3-30B-A3B 绝对提升 19.43 / 15.58 / 18.14%；ACL 2026 | 可验证题库 · 种子演化 · 执行测试 | 仅代码 | BFCL |
| [SYNTHAGENT (Mock Worlds, Real Skills)](https://arxiv.org/abs/2601.22511)<br>University of Science and Technology of China · 2026-01 | 教师模型合成任务与工具生态并改写为刻意欠指定指令；LLM 用户模拟器给私有信息，mock 工具稳定返回，任务级 rubric 奖励<br>门禁：rubric 覆盖必需子目标、用户交互与禁止行为<br>证据：14 个数学/搜索/工具数据集（含 BFCL、τ²）上小模型超更大基线<br>注意：仓库仅提供部分合成任务与 rubric | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 仅代码 | BFCL |
| [GenEnv](https://arxiv.org/abs/2512.19682)<br>Princeton University, ByteDance Seed · 2025-12 | agent 与生成式环境模拟器难度对齐共演化，模拟器作为动态课程按 α-Curriculum 奖励生成贴合当前能力的任务<br>难度：α-Curriculum Reward 对齐任务难度与当前能力<br>证据：API-Bank、ALFWorld、BFCL、Bamboogle、TravelPlanner 上较 7B 基线最高 +40.3%；比 Gemini 2.5 Pro 离线增广少用 3.3 倍数据<br>注意：仓库标注 NeurIPS 2026 | 程序化生成器 · LLM 合成 · 仿真 | 仅代码 | BFCL |
| [Agent-Reflex](https://arxiv.org/abs/2610.17953)<br>RUC-NLPIR · 2026-10 | 在环境扩展中注入有依据的工具反馈扰动，挖掘成败对并提炼反思元技能，用于 SFT 与在线 RL<br>证据：Qwen3-8B 在五个长程工具使用基准上总分 58.6<br>注意：判分方式笔记未详述；“557 个 Smithery 服务器”仅见搜索摘要（未核实） | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅代码 | — |
| [MIMESIS](https://arxiv.org/abs/2610.09484)<br>Meta Superintelligence Labs · 2026-10 | 用人类对话加显式推理监督与 13 种真实用户行为模式训练用户模拟器，冻结后作为多轮 RL 训练环境<br>证据：9B 模拟器 SOUL-Index 65.7 超最强前沿模型；用其训练的 agent 在 9 个未见模拟器下均优于用 GPT-5.5 作模拟用户训练<br>注意：下游 8 个交互环境是否含 τ-bench 未核实 | 框架 / 格式 · 真实挖掘 · 仿真 | 仅代码 | — |
| [WEFT](https://arxiv.org/abs/2609.36887)<br>East China Normal University, Fudan University, Shanghai Innovation Institute, Renmin University of China, Shanghai Qiji Zhifeng · 2026-09 | 把环境、任务、harness 与评估器当整体系统扩展，用执行轨迹与状态证据归因失败并迭代修订对应组件<br>门禁：每轮修订用新 rollout 验证；前缀保留拒绝采样只重采失败原子任务；按校验器可靠性筛 RL 任务；MegaMCP 隔离每条 rollout 的数据库与工作区状态<br>难度：环境广度、任务复杂度、任务披露视角与 harness 多样性<br>证据：WEFT-14B 较 Agent-World-14B 在 BFCL V4/τ²/Claw-Eval 高 6.41/2.23/12.27 pp；WEFT-35B-A3B Toolathlon-Verified 45.99%、AutomationBench 26.50%<br>注意：论文未见代码或数据发布声明；Toolathlon 结果为 Toolathlon-Verified 版本 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | BFCL, τ-bench 系列, Toolathlon, AutomationBench |
| [Agent-World](https://arxiv.org/abs/2604.18292)<br>2026-04 | 以 MCP 规格/工具定义/PRD 为主题挖数据入库，编码 agent 写带单测的工具，依赖图游走出题并自进化<br>规模：1,978 个环境、19,822 个工具；4 万条 SFT 轨迹 + 5K RL 样本<br>门禁：工具须编译通过且单测通过率 >50%；任务须 5 次 ReAct 中至少成功 2 次<br>难度：游走长度、弱/独立边数、工具数、条件逻辑、隐藏工具名；诊断 agent 针对弱环境定向出题<br>证据：Agent-World-8B 对比 Qwen3-8B，τ²-Bench 26.2→61.8，BFCL V4 40.4→51.4，MCPMark 2.4→8.9<br>注意：项目页未说明发布状态；机构未核实；MCPMark 得分仍远低于前沿（GPT-5.2 High 53.1%） | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | τ-bench 系列, BFCL, MCPMark, SkillsBench |
| [Seed-Evolve-X](https://arxiv.org/abs/2611.38911)<br>Ant Group · 2026-11 | Agent 借助网页资源演化种子生成策略，以种子池多样性增益为反馈，再实例化为可执行任务并用产物对比 rubric 判分<br>规模：50 个演化策略生成任务，4,026 条验证轨迹<br>门禁：Artifact-Contrastive Rubrics 比较多次 rollout 的最终产物与应用状态找共识/分歧/共同遗漏，独立评审按验收标准保留轨迹<br>难度：策略演化以种子池多样性变化为反馈<br>证据：Qwen3.6-35B-A3B Toolathlon-Verified Pass@1 36.7→49.1，AutomationBench 8.5→20.5，JobBench 21.8→34.3<br>注意：定位"working agents"，与 work.* 交叉；Toolathlon 为 Verified 版本 | 可执行环境 · 种子演化 · rubric / LLM 评审 | 仅论文 | Toolathlon, AutomationBench, JobBench |
| [EnvFactory](https://arxiv.org/abs/2605.18703)<br>2026-05 | 基于真实资源自主探索并验证有状态可执行工具环境，拓扑感知采样生成隐式意图查询<br>规模：7 个领域 85 个验证环境，产出 2,575 条轨迹<br>证据：BFCLv3 最高 +15%，MCP-Atlas +8.6%，τ²-Bench/VitaBench +6%；SynthAPI 对比中 BFCL 最强 4B 基线<br>注意：未说明发布状态 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | BFCL, MCP-Atlas, τ-bench 系列 |
| [FireFly](https://arxiv.org/abs/2605.17558)<br>Northeastern University · 2026-05 | 强模型沿工具图采样的 DAG 探索真实 MCP API，再从观测结果反推任务；检索增强模拟器缓存回放支持离线 RL<br>规模：5,144 个验证任务，240 个服务器、993 个工具<br>门禁：任务由已观测结果反推，标签正确性由构造保证；缓存回放应对真实 API 漂移<br>证据：4B GRPO 模型在自建测试集追平 Claude Sonnet 4.6，并在 τ²、MCPMark、MCP-Atlas 上提升<br>注意：外部基准具体增幅摘要未给；多数作者署名为独立研究者 | 可验证题库 · 逆向合成 · 答案匹配 | 仅论文 | τ-bench 系列, MCPMark, MCP-Atlas |
| [StateForge](https://arxiv.org/abs/2611.38108)<br>Beijing Institute of Technology, Huawei, Peking University · 2026-11 | 在显式状态空间环境中执行依赖引导的工具流得到可达状态变化目标，据此反推任务，以精确状态差过滤 SFT 并给 RL 奖励<br>规模：544 个环境、1,697 个任务，平均每任务 69 次工具调用<br>门禁：任务-目标一致性检查；精确状态变化匹配；RL 奖励惩罚非预期修改<br>难度：三种轨迹模式 Direct / Progressive（分阶段揭示目标）/ Recovery（可恢复扰动）<br>证据：4B 模型 τ² 宏平均成功率 91.17%，BFCL-v3 多轮 27.25% | 可执行环境 · 逆向合成 · 终态检查 | 仅论文 | τ-bench 系列, BFCL |
| [BehaviorPilot](https://arxiv.org/abs/2611.39666)<br>PICO, Peking University · 2026-11 | 从开源轨迹归纳层级化工具使用行为分类，按目标行为组合合成可执行任务，并按各行为失败率分配合成预算补弱<br>门禁：保留通过任务校验且覆盖目标行为的 rollout<br>难度：按行为均衡验证集上的逐行为失败率分配合成预算<br>证据：Qwen3-8B 在 VitaBench、BFCL V4 多轮、τ² 上基准均分为所比基线最佳，整体超 Qwen3-32B<br>注意：数据与模型"将发布" | 轨迹 / SFT · LLM 合成 · 终态检查 | 仅论文 | BFCL, τ-bench 系列 |
| [Trajectory2Gym](https://arxiv.org/abs/2610.33568)<br>2026-10 | 围绕欠覆盖的组合结构构建可执行交互，只保留决策落地的监督动作，配父节点归一化 SFT<br>门禁：仅保留 decision-grounded 监督动作<br>证据：五个 Qwen3 规模上 τ1/τ2/BFCL 等权均值 +16.9~29.8 pp<br>注意：未确认发布状态 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | τ-bench 系列, BFCL |
| [TURTLE](https://arxiv.org/abs/2610.27307)<br>Stanford University, Google DeepMind, University of Washington · 2026-10 | 无监督环境设计演化现有工具任务：proposer 按 solver 实测表现获奖励出难而可解的题，反馈生成器总结轨迹供其利用<br>难度：proposer 奖励瞄准目标难度区间<br>证据：Gemma 4 31B-it 下 AppWorld 难题占比 +165%，在 AppWorld、τ-Bench、AutomationBench 上提高任务多样性并引出更多失败模式<br>注意：主要用于评测集再生成，未报告训练增益 | 评测集 · 种子演化 · 终态检查 | 仅论文 | τ-bench 系列, AutomationBench |
| [ToolVerse (GUST)](https://arxiv.org/abs/2607.15660)<br>Meituan LongCat Interaction Team · 2026-07 | 由近 400 个真实 MCP 自动搭建可执行环境，按工具依赖图动态解锁采样生成长程任务（GUST 数据集）<br>规模：约 400 个 MCP、约 4,500 个工具<br>门禁：用 LangGraph 回放确认参考轨迹在有状态数据库更新下可执行；教师 agent Pass@8 过滤<br>证据：Qwen2.5-7B BFCL-v3 多轮 12.88→20.00%、τ² 16.00→29.87%；Qwen3-8B ACEBench-Agent +15.15 | 可执行环境 · 真实挖掘 · 终态检查 | 仅论文 | BFCL, τ-bench 系列 |
| [PROVE](https://arxiv.org/abs/2606.03892)<br>IBM Research · 2026-06 | 20 个有状态 MCP 服务器供实时执行 RL，状态机合成管线基于实时采样的服务器状态生成多轮工具调用轨迹<br>规模：20 个 MCP 服务器、343 个工具，约 1.3 万训练样本<br>门禁：查询引用的实体须真实存在于采样状态；会话级状态隔离；多组件程序化奖励加自适应效率惩罚<br>证据：4 个模型（Qwen3-4B/8B、Qwen2.5-7B、Granite-4.1-8B）GRPO 后 BFCL 多轮最高 +10.2、τ² +6.8、T-Eval +6.5<br>注意：未见代码或服务器库发布链接 | 可执行环境 · LLM 合成 · 答案匹配 | 仅论文 | BFCL, τ-bench 系列 |
| [GEM](https://arxiv.org/abs/2601.10355)<br>Meituan, Renmin University of China · 2026-01 | 从文本语料挖多步问题求解经验，经相关性过滤、工作流与工具抽取、轨迹落地、复杂度精化生成轨迹，并蒸馏为合成器<br>证据：GEM-32B BFCL V3 多轮 +16.5%；部分超过用 τ-bench 航空/零售域内数据训练的模型 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | BFCL, τ-bench 系列 |
| [ToolMind](https://arxiv.org/abs/2511.15718)<br>2025-11 | 由参数相关性建函数图，多 agent 模拟用户/助手/工具，按轮次级过滤<br>规模：2 万+ 工具合成 16 万条 + 20 万条增强开源数据<br>门禁：轮次级（而非仅轨迹级）过滤<br>证据：摘要称多个基准显著提升（无具体数字）<br>注意：笔记未注明开放状态 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | BFCL, τ-bench 系列 |
| [ToolACE-MT](https://arxiv.org/abs/2508.12685)<br>Huawei, Shanghai Jiao Tong University, HIT Shenzhen · 2025-08 | 非自回归迭代生成多轮 agent 对话：先搭粗粒度骨架，再 mask-and-fill 迭代精化，最后规则+模型离线校验<br>规模：实验训练集 8,000 条<br>门禁：规则与模型双重离线校验<br>难度：迭代精化次数<br>证据：Llama3.1-8B 训练后 τ-bench 整体 20.6（多智能体模拟基线 15.9），ACEBench 多轮 51.0（基线 48.0），并评 BFCL-v3；ICLR 2026<br>注意：未见数据或代码发布；规模与增益较小 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | BFCL, τ-bench 系列 |
| [APIGen-MT](https://arxiv.org/abs/2504.03601)<br>Salesforce · 2025-04 | 先由 LLM 评审委员会迭代反馈生成带真值动作的任务蓝图，再模拟人机交互生成完整多轮轨迹<br>门禁：LLM 评审委员会 + 迭代反馈校验蓝图<br>证据：xLAM-2-fc-r（1B–70B）在 τ-bench 与 BFCL 上超 GPT-4o、Claude 3.5<br>注意：笔记未注明数据开放状态 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | τ-bench 系列, BFCL |
| [Terrarium](https://arxiv.org/abs/2610.14860)<br>Peking University, Tencent WeChat, Fudan University · 2026-10 | 把公开网页信息与应用内观察整理成 App 规格，合成状态可变可重置的 App World，并生成带结果 rubric 的任务包<br>规模：275 个 App World、13,344 个任务<br>门禁：通过 agent rollout 迭代校验与修补环境和任务；rubric 只评结果不规定参考轨迹<br>证据：Qwen3 4B/8B/14B 平均 τ² +18.34 pp、AppWorld +10.94 pp | 可执行环境 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | τ-bench 系列 |
| [ClawLoop](https://arxiv.org/abs/2610.14118)<br>2026-10 | 无外部教师的 harness 原生自改进循环：两类例程合成任务并按诊断增长难度，双重校验后训练，诊断报告反馈下一轮<br>门禁：agent-free 与 agent-based 双重任务校验<br>难度：基于诊断的难度增长<br>证据：Qwen3.6-27B 在 SkillsBench、Claw-Eval-Live、ClawGym-Bench 上持续提升；迭代任务迁移到 Qwen3.5-4B/9B 仍全面提升 | 可执行环境 · 种子演化 · rubric / LLM 评审 | 仅论文 | SkillsBench |
| [EvoSyn](https://arxiv.org/abs/2610.12593)<br>AWS AI, University of Southern California · 2026-10 | 用可修订的合成状态显式定义可控交互因素与预算分配，多智能体把学习者反馈转成合成修订并扩展合成空间<br>难度：Designer 分配合成方向，新发现因素提升为显式生成控制<br>证据：τ²-Bench 与 CAR-Bench 平均任务成功率较最强合成基线 +13.3 | 轨迹 / SFT · 种子演化 · 执行测试 | 仅论文 | τ-bench 系列 |
| [ToolLoop](https://arxiv.org/abs/2609.09072)<br>vivo AI Lab · 2026-09 | 三阶段闭环合成：采样函数组合为真值→反推用户查询→正向推导工具调用，每阶段动态自反馈<br>规模：1.1 万条合成样本<br>证据：4B 模型 BFCL 86.40%（剔除与 BFCL 重叠函数后 86.07%），ACEBench 72.1%，仅用基线 18.3% 数据；EMNLP 2026 主会 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | BFCL |
| [CompoWorld](https://arxiv.org/abs/2609.33665)<br>AllSpark Research · 2026-09 | 编码 agent 把工具规格实现为带类型状态与共享接口的可验证服务，难实现者由世界模型代管，随机游走跨服务组合任务<br>规模：448 个服务、10,130 个工具；3K SFT 轨迹 + 1K RL 任务<br>门禁：服务须通过验证；跨服务任务可生成且可验证<br>证据：Qwen3.6-35B-A3B 八个基准均分 +9.17；AutomationBench 超 Claude Opus 4.6<br>注意：论文给出的 GitHub 仓库访问返回 404；RL 用 Completion-Focused Rubric Reward | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅论文 | AutomationBench |
| [WRIT](https://arxiv.org/abs/2606.02908)<br>2026-06 | 按写决策数与读证据负担两轴生成写密集/读密集任务，多样化用户行为，在可执行环境中模拟交互<br>难度：写决策数 × 每次写所需的读证据量<br>证据：2K 条轨迹即让 4B 模型在 τ²-bench 上以更少 token 超过 GPT-5.1（no-think）<br>注意：未确认发布状态；判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | τ-bench 系列 |
| [SENTINEL](https://arxiv.org/abs/2606.12908)<br>Northeastern University · 2026-06 | 跟踪每个训练任务结果并持续生成针对当前策略弱点的新任务：已掌握的加难、从未解的造简化变体、部分解失败转为新任务<br>难度：按任务掌握度加难或降难<br>证据：SFT+SENTINEL 使 Qwen3.5-27B τ-Knowledge 25.0→60.8%；三个域上通过率优于 GRPO | 可验证题库 · 种子演化 · 终态检查 | 仅论文 | τ-bench 系列 |
| [ToolWeave](https://arxiv.org/abs/2605.12521)<br>IBM Research · 2026-04 | 构造带内建依赖的工具并按用户目标过滤工作流，细粒度规划显式追踪参数来源，降低参数与工具名幻觉<br>证据：Llama-3.1-70B 微调后 BFCL-V3 多轮 39.75%（ToolFlow 数据 23.50%）；多步交互占 45% | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | BFCL |
| [DIVE](https://arxiv.org/abs/2603.11076)<br>Fudan University, MiniMax · 2026-03 | 反转合成顺序：先执行多样真实工具收集证据，再反推严格由轨迹蕴含的任务，沿工具池覆盖与单任务工具组合两轴扩多样性<br>规模：5 个领域 373 个工具；4.8 万 SFT + 3.2K RL<br>难度：工具池覆盖度与单任务工具组合多样性<br>证据：Qwen3-8B 九个 OOD 基准均分 +22，超最强 8B 基线 68；Toolathlon 由近零升到 8.3<br>注意：多样性扩展胜过数量扩展（4 倍少数据）为作者自报 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | Toolathlon |
| [ScaleEnv](https://arxiv.org/abs/2602.06820)<br>2026-02 | 从零构建环境与可验证任务，程序化测试保证环境可靠，工具依赖图扩展保证可解<br>门禁：程序化测试环境；可执行动作验证可解性<br>证据：在未见过的 τ²-Bench 与 VitaBench 上提升；领域越多泛化越好<br>注意：摘要未说明发布状态 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | τ-bench 系列 |
| [LOGIGEN](https://arxiv.org/abs/2603.00540)<br>Baidu, Tsinghua University · 2026-02 | 三智能体：Architect 把自然语言政策编译为数据库硬约束，Set Designer 设边界状态触发冲突，Explorer 搜因果解路径<br>规模：8 个领域 2 万个复杂任务<br>门禁：精确状态等价检查保证有效性；RL 用稠密状态奖励<br>证据：LOGIGEN-32B(RL) τ² 成功率 79.5%（基座 40.7%） | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | τ-bench 系列 |
| [EigenData](https://arxiv.org/abs/2601.22607)<br>2026-01 | 层级多 agent 合成工具对话并配每实例可执行检查器，闭环自进化；先 RL 用户模型再做 GRPO<br>门禁：每实例可执行检查器；RL 阶段动态过滤<br>证据：τ²-bench pass^1 Airline 73.0%、Telecom 98.3%<br>注意：未说明发布状态 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | τ-bench 系列 |
| [HardGen](https://arxiv.org/abs/2601.01498)<br>Inclusion AI (Ant Group), Zhejiang University · 2026-01 | 基于 agent 失败案例构建动态 API 图采样困难轨迹，据此实例化抽象高级工具与困难查询，生成可验证 CoT 并闭环精化<br>证据：4B 模型在 BFCLv3 上超 GPT-5.2、Gemini-3-Pro、Claude-Opus-4.5 等（作者自报）<br>注意：代码、模型、数据"将开源"；与已收录 FunReason-MT 同团队 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 仅论文 | BFCL |
| [AutoForge](https://arxiv.org/abs/2512.22857)<br>Tongyi Lab, Alibaba Group · 2025-12 | 自动化可扩展地合成带高难度、易验证任务的模拟环境，并提出环境级 RL 算法缓解模拟用户不稳定<br>证据：τ-bench、τ²-Bench、VitaBench 上有效，并泛化到 ACEBench<br>注意：摘要无具体数字；未见代码发布；EnvCraft 对比表称其奖励为 LLM 评审，与此处 state 归类存疑 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | τ-bench 系列 |
| [InfTool](https://arxiv.org/abs/2512.23611)<br>Sichuan University, IQuest Research, Beihang University · 2025-12 | 只给原始 API 规格，用户模拟器、调用助手与 MCP 服务器三智能体生成已验证轨迹，GRPO 训练后再生成，闭环迭代<br>门禁：GRPO 门控奖励；改进后模型针对能力缺口再合成<br>证据：32B 基座 BFCL 19.8→70.9%（全合成数据，无人工标注） | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | BFCL |
| [Simia (Simia-SFT / Simia-RL)](https://arxiv.org/abs/2511.01824)<br>2025-11 | 由 LLM 模拟环境反馈、无需真实环境，从少量种子扩增 SFT/RL 数据<br>证据：τ²-Bench 上超 GPT-4o、接近 o4-mini<br>注意：笔记未注明开放状态与判分方式；LLM 模拟工具类数据的迁移证据不一 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 仅论文 | τ-bench 系列 |
| [FunReason-MT](https://arxiv.org/abs/2510.24645)<br>2025-10 | 环境–API 图交互采样、高级工具查询合成难题、引导式迭代链生成 CoT 的多轮函数调用数据管线<br>证据：4B 模型在 BFCLv3 上为同规模 SOTA，BFCLv4 亦提升<br>注意：笔记未注明开放状态与判分方式 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | BFCL |
| [AgentScaler](https://arxiv.org/abs/2509.13311)<br>Tongyi Lab · 2025-09 | 用既有数据集中的 API 构建全模拟异构环境，配两阶段微调配方<br>规模：约 30,000 个 API（据 2606.12191 综述，未核实）<br>注意：笔记未注明开放状态与判分方式；仅称在 τ-bench、τ²-Bench、ACEBench 上评测 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | τ-bench 系列 |
| [SynthAPI](https://arxiv.org/html/2610.37648)<br>Apple · 2026-10 | LLM 构建带 dataclass 数据库的 Python 应用，配任务、数据画像、判分器与 oracle 解<br>规模：458,752 个任务、64 个应用、10,472 个 API，训练 849 个模型<br>门禁：判分器 + oracle 解<br>难度：应用数 × 任务数 × DB 实例数 × 干扰项<br>证据：首个工具使用数据配比 scaling law（留出 MAE 0.0285）；独立审计发现 LLM 模拟工具数据常不如零样本<br>注意：未说明发布状态 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | — |
| [AgentMercury](https://arxiv.org/abs/2608.20634)<br>2026-08 | 先由业务场景实例化持久世界（实体、服务、工具、状态、跨服务不变量），任务再从世界中涌现<br>规模：4,783 个可执行环境，覆盖 14 个行业、50 个国家<br>门禁：可执行的跨服务不变量<br>证据：Qwen3.5-4B EnterpriseOps-GYM 12.3→15.7；在构建轨迹上微调使世界构建成功率 3.3%→83.3%<br>注意：未说明发布状态；基准增益小；与 Toolathlon 类工作流仅间接对应 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | — |
| [PersonaForge](https://arxiv.org/abs/2608.28378)<br>2026-08 | τ 式用户模拟器框架，4 维人设空间 + 按 1.6 万真实会话统计校准的 SOUL 行为控制，从真实种子查询构建<br>规模：6.3K 条训练记录 + PersonaForge-Bench（138 题）<br>证据：Qwen3.5-27B 综合指标 +4.1%<br>注意：笔记未注明开放状态与判分方式 | 框架 / 格式 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [DeepSeek-V3.2](https://arxiv.org/abs/2512.02556)<br>DeepSeek · 2025-12 | 环境合成 agent 构建任务型环境与复杂提示，追求难解易验并迭代加难；搜索 agent 采长尾实体<br>规模：1,827 个任务型环境、8.5 万+ 复杂提示<br>难度：迭代提升难度<br>注意：仅发布模型，数据与管线未发布；判分方式笔记未详述；同一管线还覆盖搜索与代码环境 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | — |
| [Kimi K2](https://arxiv.org/html/2507.20534v2)<br>Moonshot · 2025-07 | 3,000+ 真实 MCP 工具 + 2 万+ 层级演化合成工具组建数千 agent，配 rubric 任务、人设用户与有状态工具模拟器<br>规模：3,000+ 真实 MCP 工具、20,000+ 合成工具，数千个 agent<br>门禁：LLM 评审过滤；代码与 SWE 用真实沙箱<br>注意：仅发布模型权重，数据未发布；提示词与阈值不足以复现 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |

### 计算机与手机使用（GUI） · Computer & Mobile Use

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [MobileWeave](https://arxiv.org/abs/2611.23860)<br>2026-11 | 把应用转为跨应用共享语义类型的能力图，组合原子程序成单/跨应用程序，指令与完成检查出自同一程序<br>门禁：原生执行验证；指令与检查器同源于程序<br>证据：MobileWeave-8B MobileWorld +17.6、AndroidWorld +8.6、MobileGym +26.7、AndroidLab +21.3 | 可执行环境 · 程序化 · 执行测试 | 数据+代码 | MobileWorld, AndroidWorld |
| [MAI-Gym](https://arxiv.org/html/2610.20939v1)<br>Alibaba Tongyi MAI-UI team · 2026-10 | 先构建人设与场景驱动的互联文件/应用记录世界再出题；golden 代码与 verifier 由两次独立合成生成<br>规模：49 个 mock 应用（7 个真实应用克隆）、840 个任务；发布 2,000 个验证任务（MobileWorld、OSWorld 各 1,000）；最多 2 万并行实例<br>门禁：verifier 初始态得 0、golden 后得 1、reset 后得 0；对照 spec 做 reward 审计；多模型 GUI rollout 审查可执行性/难度/清晰度/作弊风险<br>难度：策略自适应采样<br>证据：MAI-Gym-9B MobileWorld 78.4%、OSWorld-Verified 76.2%；12306 克隆中 RL 迁移到真机 28.8→48.1%<br>注意：无显式难度分级；任务许可未确认 | 可执行环境 · LLM 合成 · 终态检查 | 数据+代码 | MobileWorld, OSWorld |
| [OpenMobile-2 / MobileGym++](https://arxiv.org/abs/2610.14157)<br>Nanjing University, XJTU, NUS, SenseTime, ECNU, HKU · 2026-10 | MobileGym++ 用 35 个可重置可验证的仿商业应用（含跨应用流程）加模拟器应用，产出开放 SFT 轨迹与可验证 RL 任务<br>规模：110+ 个应用；11,643 条 SFT 轨迹（11.9 万步）+ 2,475 个 RL 任务；50+ 应用暴露 300+ 个应用原生工具<br>证据：AndroidWorld 79.9、MobileWorld 50.4；真机 SPA-Bench 31.9→59.6<br>注意：已收录 openmobile 的后续工作；代码 OpenMobile2/OpenMobile2-Code（Apache-2.0），数据 HF OpenMobile-2/OpenMobile-Data-v2 | 可执行环境 · LLM 合成 · 终态检查 | 数据+代码 | AndroidWorld, MobileWorld |
| [UI-Simulator / UI-Simulator-Grow](https://arxiv.org/abs/2510.14969)<br>UCLA, Harvard University · 2025-10 | 用 LLM 作数字世界模拟器生成结构化 UI 状态与转移，引导 rollout 合成轨迹，并按高影响任务定向扩展<br>证据：WebArena 与 AndroidWorld 上媲美或超过用真实 UI 训练的开源 agent；Grow 版以 Llama-3-8B 达 Llama-3-70B 水平 | 轨迹 / SFT · LLM 合成 · 仿真 | 数据+代码 | WebArena, AndroidWorld |
| [WebHarbor](https://arxiv.org/abs/2611.03634)<br>aiming-lab · 2026-11 | Docker 化站点克隆，编码 agent 按任务需要扩展站点功能，人类审核保真度与有效性<br>规模：153 个站点、3,518 个任务，含登录后工作流<br>门禁：人工审核保真度与任务有效性<br>证据：4B 级 Qwen agent 经 RL 在 4 个基准上与主流开源 GUI web agent 相当<br>注意：判分方式笔记未详述 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | WebArena |
| [HybridCUA](https://arxiv.org/abs/2609.38008)<br>Zhejiang University, Peking University, Tsinghua University · 2026-09 | 构造纯 GUI、纯 CLI、GUI/CLI 交错三类轨迹，并基于 CUA-Gym 管线合成带可执行 verifier 的任务<br>规模：HybridCUA-8K，5K 条混合轨迹 + 3K 个已验证 RLVR 任务<br>门禁：仅保留有可执行 verifier 且目标状态可达的任务；每题在 GUI/CLI/混合三模式各跑 16 次 rollout，标注 CLI 是否有执行优势<br>难度：CLI 优势标签驱动任务级与步级 CLI-aware 奖励<br>证据：HybridCUA-9B OSWorld 53.6%（较基座 +14.8）；WindowsAgentArena +4.0<br>注意：arXiv 无 HTML 版，机构取自 PDF 首页；数据集在个人账号 077lukamagic 下（官方 README 链接）；9B 模型尚未发布 | 轨迹 / SFT · LLM 合成 · 终态检查 | 数据+代码 | OSWorld |
| [SCALECUA / VeriGen](https://arxiv.org/abs/2607.11185)<br>Tsinghua University, Z.AI · 2026-07 | VeriGen 通过在 Docker 中迭代交互与多 agent 反馈环生成可验证 RL 任务，配前沿采样做在线 RL<br>规模：2.4 万+ 候选可验证任务，近 3K 个通过全部过滤的 RL 任务；100+ 并发 worker<br>难度：Frontier Sampling 按每任务能力把 rollout 分配到学习前沿<br>证据：OSWorld 68.7%（去掉 VeriGen 为 43.9%）、ScienceBoard 54.0%；Mage-VL-Cowork 直接用其公开的 1,988 个任务做 RL<br>注意：与已收录的 OpenGVLab ScaleCUA（2025-09）同名不同作；GitHub THUDM/SCALE-CUA 未声明许可；checker 形式按 OSWorld 式终态检查归类，未逐项核实 | 可验证题库 · LLM 合成 · 终态检查 | 数据+代码 | OSWorld |
| [Gym-Anything / CUA-World](https://arxiv.org/abs/2604.06126)<br>CMU · 2026-04 | 编码 agent 写安装脚本、下载真实数据并配置软件产出证据，独立审计 agent 按清单核查；应用按 GDP 职业分类选取<br>规模：200 个应用、1 万+ 长程任务（含训练/测试划分）；CUA-World-Long 常超 500 步<br>门禁：独立审计 agent 按清单核查证据<br>证据：在训练集上蒸馏的 2B VLM 胜过两倍大小的模型<br>注意：据 CUA-Gym 表 reward 为 VLM 评审而非程序化，且表中规模为 7,277 任务/193 环境；Qwen-CUA 称 71 个 Linux 环境无法运行（未核实） | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | OSWorld |
| [OpenMobile](https://arxiv.org/abs/2604.15093)<br>NJU（据项目页） · 2026-04 | 探索构建全局环境记忆并据此生成落地指令，学习者/专家策略切换 rollout 捕获纠错过程<br>证据：AndroidWorld 64.7%（Qwen3-VL）、51.7%（Qwen2.5-VL）；附合成指令与基准任务重叠分析<br>注意：许可未确认；判分方式笔记未详述 | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 数据+代码 | AndroidWorld |
| [Anchor](https://arxiv.org/abs/2602.07153)<br>Yale University, UNC Chapel Hill · 2026-02 | 从少量已验证种子演示中定位状态显著变化的分支点，按当时 GUI 上下文提出新任务变体并执行扩展，verifier 过滤<br>规模：轨迹平均 17.24 步；HF yale-nlp/Anchor 约 8.8 GB<br>门禁：状态感知完成检查 + 轨迹一致性 + 任务条件化步级过滤；人工抽检 verifier 一致率 95% CI 79.0–92.2%<br>证据：OSWorld 与 WindowsAgentArena 上优于零样本与代表性合成基线<br>注意：分支种子取自 OSWorld 任务（评测时剔除对应任务 ID） | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 数据+代码 | OSWorld |
| [WebWorld](https://arxiv.org/abs/2602.14721)<br>Qwen Team (Alibaba), Zhejiang University · 2026-02 | 用 100 万+ 条开放网络交互训练大规模网页世界模型，作模拟浏览器合成 30+ 步长程训练轨迹<br>规模：100 万+ 条开放网络交互；8B/14B/32B 模型<br>证据：Qwen3-14B 用其合成轨迹训练后 WebArena +9.2%；作推理时搜索世界模型优于 GPT-5<br>注意：GitHub QwenLM/WebWorld 未声明许可，README 标 Apache-2.0；数据 HF Qwen/WebWorldData | 程序化生成器 · 真实挖掘 · 仿真 | 数据+代码 | WebArena |
| [ScaleCUA](https://arxiv.org/abs/2509.15221)<br>OpenGVLab (Shanghai AI Lab) · 2025-09 | 自动化 agent 与人类专家闭环采集跨平台 GUI 数据，覆盖 6 种 OS、3 类任务域<br>规模：6 种 OS、3 个任务域<br>证据：WebArena-Lite-v2 +26.6；OSWorld-G 60.6%；MMBench-GUI L1-Hard 94.4%<br>注意：笔记仅称已宣布发布数据、模型与代码 | 轨迹 / SFT · LLM 合成 · 人工评判 | 数据+代码 | WebArena |
| [AgentSynth](https://arxiv.org/abs/2506.14205)<br>UC Berkeley · 2025-06 | 利用信息不对称，把易生成的子任务组合成长任务，按子任务数控制难度<br>规模：6,000+ 任务，每条轨迹约 $0.60<br>难度：子任务数（难度 1–6 级）<br>证据：SOTA agent 成功率从 1 级 18% 降至 6 级 4%<br>注意：判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | OSWorld |
| [NNetNav](https://arxiv.org/abs/2410.02907)<br>Stanford NLP · 2024-10 | 探索策略在任意网站自由交互，事后回溯标注指令，并按子任务层次剪枝无法标注的片段<br>规模：1 万条自生成演示（HF 另有 NNetNav-6k、nnetnav-wa、nnetnav-live）<br>证据：Llama-3.1-8B WebArena 16%+（+15）、WebVoyager 35%（+31）；被 SynWeaver 等作基线，HF 上有多份二次加工版本 | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 数据+代码 | WebArena |
| [MolmoWeb2 / MolmoWebMix2](https://allenai.org/papers/molmoweb2)<br>Allen Institute for AI (Ai2), University of Washington, CMU · 2026-12 | 开放教师补采长尾/多网站/安全轨迹并经单次 LLM judge 复判，再在 2 万真实网站任务上异步 RL<br>规模：62,271 条 SFT 轨迹（约 100 万步）+ 20K RL 任务（取自 WebGym）<br>门禁：GPT-6 Luna 单次调用 judge 复判，仅保留成功轨迹<br>证据：27B Online-Mind2Web 64.8%→75.3%（RL）、Odysseys 完美解决率 46.0%<br>注意：无 arXiv 版本，论文仅见 allenai.org PDF；未报告 WebArena | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [CUA-Lite](https://arxiv.org/abs/2610.26071)<br>UC Berkeley (RDI) · 2026-10 | 统一环境接口（12 个基准 + 免 VM 的 OSWorld 沙箱）、统一 SFT 数据格式与模型 harness 的开放平台<br>规模：3 万+ 可验证任务；10+ 个公开 CUA 数据集转为统一格式；14 个模型族 harness<br>证据：同一 harness 下 RL 与 SFT 均提升开源模型（具体数字未核实）；HF cua-lite 组织已托管 OpenCUA、GUI-360、CUAGym 等转换版本<br>注意：机构依据 Berkeley RDI 博客；转换数据沿用各原数据集许可 | 框架 / 格式 · LLM 合成 · 终态检查 | 数据+代码 | — |
| [RecreationWorld](https://arxiv.org/abs/2609.22000)<br>Alibaba Token Hub (Alibaba Group) · 2026-09 | 以复刻运行中的参考应用为任务，五平台可复现环境，参考应用充当隐藏行为测试的 oracle，用开源应用扩展轨迹<br>规模：Ubuntu/macOS/Windows/Android/Web 五平台；RecreationBench 250 题（每平台 50）<br>门禁：程序化与视觉断言先在参考应用上验证，并经人工审核后冻结<br>证据：用其轨迹训练的模型在 5 个分布外编码与混合 CUA 基准上提升；GPT-6 Astra 总分 58.1%，但仅 2.8% 任务通过全部程序化测试<br>注意：发布基准、环境与测试套件（GitHub QwenLM/RecreationWorld、HF Qwen/RecreationBench），训练轨迹未见发布；HF 许可标为 other | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | — |
| [OpenWebRL](https://arxiv.org/abs/2606.02031)<br>UIUC, Microsoft · 2026-06 | 在真实网站上训练视觉 web agent 的在线多轮 RL 开放框架，含实时浏览器设施、轨迹级成功判定与开放式 RL 任务<br>规模：0.4K 条初始化轨迹 + 2.2K 个开放式 RL 任务；Judge-13K 判定数据<br>证据：OpenWebRL-4B Online-Mind2Web 67.0%、DeepShop 64.0%<br>注意：判分为 LLM judge；未报告 WebArena | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [MolmoWeb / MolmoWebMix](https://arxiv.org/abs/2604.08516)<br>Allen Institute for AI (Ai2) · 2026-04 | 模板、任务种子、多智能体与站点遍历多管线合成浏览器轨迹，叠加人工演示与 grounding/QA 数据<br>规模：10 万+ 合成轨迹 + 3 万+ 人工演示，另含原子技能轨迹与 GUI 感知数据<br>门禁：WebVoyager LLM judge 只保留判为成功的轨迹<br>证据：4B/8B 在 WebVoyager、Online-Mind2Web、DeepShop 超过 Fara-7B、UI-TARS-1.5-7B 等同规模开放权重模型<br>注意：未报告 WebArena | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [AutoWebWorld](https://arxiv.org/abs/2602.14296)<br>HKUST(GZ), DeepWisdom · 2026-02 | 把网站建模为显式有限状态机，由编码 agent 翻译成可交互网站，动作正确性与任务成功按 FSM 规则程序化验证<br>规模：29 个 web 环境、11,663 条验证轨迹，约 $0.04/条<br>证据：7B agent 在 WebVoyager 15 步内超所有基线；数据量与 WebVoyager/Online-Mind2Web 性能呈缩放关系 | 可执行环境 · 程序化 · 终态检查 | 数据+代码 | — |
| [WebGym](https://arxiv.org/abs/2601.02439)<br>Microsoft, UIUC, CMU · 2026-01 | 汇集真实网站任务并按评分细则事实组做原子/组合分解，配异步 rollout 做视觉 web agent RL<br>规模：292,092 个训练任务 + 1,167 个测试任务（HF microsoft/webgym_tasks）<br>难度：难度分级与原子/组合分解<br>证据：Qwen3-VL-8B 在未见网站测试集 26.2%→42.9%；OpenWebRL 与 MolmoWeb2 的 RL 任务均取自 WebGym<br>注意：评测为自建未见网站集，未报告 WebArena；任务数据 CDLA-Permissive-2.0 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [WebSTAR / WebSCORE](https://arxiv.org/abs/2512.10962)<br>UIUC, Microsoft · 2025-11 | 用强 CUA 的 rollout 逐步打分只保留正确步骤并补推理，另产步级打分数据训练过程奖励模型<br>规模：1.33 万条轨迹、26.7 万个带评分步骤<br>门禁：步级过滤（o4-mini 评分，蒸馏为 7B StepRM）<br>证据：7B 模型仅 SFT 在 WebVoyager 超 UI-TARS-1.5-7B 15%+<br>注意：arXiv 编号 2512 但 v1 日期为 2025-11-22；HF microsoft/WebSTAR 许可 CDLA-Permissive-2.0 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [GUIrilla](https://arxiv.org/abs/2510.16051)<br>MacPaw · 2025-10 | 基于 macOS 无障碍树系统化爬取桌面应用交互，组织成层级 MacApp Tree 并由 LLM agent 生成任务<br>规模：27,171 个任务、1,108 个 macOS 应用、约 4.2K 个全桌面屏幕；GUIrilla-Gold 1,283 个人工核验任务<br>证据：少有的开放 macOS 交互数据；GUIrilla-Gold 人类基线 90.26%<br>注意：偏单步交互与 grounding，未报告多步 agent 基准增益；HF 数据在 macpaw-research 组织下，论文脚注中的 GUIrilla/GUIrilla-Gold 链接已失效 | 轨迹 / SFT · 真实挖掘 · 人工评判 | 数据+代码 | — |
| [PC Agent-E / WindowsAgentArena-V2](https://arxiv.org/abs/2505.13909)<br>Shanghai Jiao Tong University, GAIR, SII · 2025-05 | 从 312 条人类 Windows 轨迹出发，用 Claude 3.7 Sonnet 为每步合成多样替代动作决策扩充数据<br>规模：312 条人类种子轨迹<br>证据：WindowsAgentArena-V2 上相对提升 141%，相对超过 Claude 3.7 Sonnet 约 10%；显著优于直接蒸馏<br>注意：合成动作未经执行验证；WindowsAgentArena-V2 为作者发布的修订版基准 | 轨迹 / SFT · 种子演化 · 人工评判 | 数据+代码 | — |
| [UI-Genie](https://arxiv.org/abs/2505.21496)<br>CUHK MMLab, vivo AI Lab · 2025-05 | 训练图文交错的轨迹奖励模型 UI-Genie-RM，奖励引导探索 + 结果验证迭代扩展可解复杂任务，数据与模型共同自我提升<br>规模：UI-Genie-RM-517k 奖励数据 + UI-Genie-Agent-16k 轨迹；三代自我提升<br>门禁：奖励数据用规则验证、受控轨迹破坏与困难负例挖掘构造<br>证据：三代数据-模型迭代后多项 GUI 基准达 SOTA（自报）；UI-Genie-Agent 被 cua-lite 收入统一语料 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 数据+代码 | — |
| [TongUI / GUI-Net](https://arxiv.org/abs/2504.12679)<br>2025-04 | 爬取在线 GUI 教程（视频与图文）并处理成跨 5 种操作系统、200+ 应用的 agent 轨迹<br>规模：GUI-Net 14.3 万条轨迹（HF 另有扩展版 GUI-Net-1M）<br>证据：Qwen2.5-VL-3B/7B 微调后在多项 grounding 与导航基准上较基线高约 10%<br>注意：arXiv HTML 无机构信息；GitHub TongUI-agent/TongUI-agent 未声明许可 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [InSTA](https://arxiv.org/abs/2502.06776)<br>2025-02 | LLM 为 15 万个网站出题，LLM agent 产轨迹，LLM 评审过滤<br>规模：15 万个网站<br>门禁：LLM 评审过滤（评审准确率 82.6%）<br>证据：Qwen3-1.7B agent 达 56.9%，超过其 235B 数据采集策略 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [AndroidLab / Android Instruct](https://arxiv.org/abs/2410.24024)<br>THUDM · 2024-10 | 统一 LLM/LMM 动作空间的 Android 环境与 138 题可复现基准，并据此构建 Android Instruct 数据<br>规模：9 个应用、138 个基准任务<br>证据：六个开源模型平均成功率 LLM 4.59→21.50%、LMM 1.93→13.28%<br>注意：机构按 GitHub 组织 THUDM 记录 | 可执行环境 · 人工编写 · 终态检查 | 数据+代码 | — |
| [Windows Agent Arena](https://arxiv.org/abs/2409.08264)<br>Microsoft · 2024-09 | 把 OSWorld 框架移植到真实 Windows，提供 150+ 个跨领域任务、可在 Azure 并行的可复现环境<br>规模：150+ 个 Windows 任务<br>证据：全量评测可压到约 20 分钟；Navi agent 19.5% 对人类 74.5%；HybridCUA、OS-Helix、Anchor 等用作跨平台迁移评测<br>注意：主要用于评测；PC Agent-E 发布修订版 WindowsAgentArena-V2 | 可执行环境 · 人工编写 · 终态检查 | 数据+代码 | — |
| [GUIOdyssey](https://arxiv.org/abs/2406.08451)<br>OpenGVLab · 2024-06 | 跨应用移动 GUI 导航的人类演示数据，每步附语义推理标注<br>规模：8,334 条 episode，平均 15.3 步；6 种设备、212 个应用、1,357 种应用组合<br>证据：HF 上有 Voxel51、cua-lite 等多份二次处理版本 | 轨迹 / SFT · 人工编写 · 人工评判 | 数据+代码 | — |
| [Mind2Web](https://arxiv.org/abs/2306.06070)<br>The Ohio State University · 2023-06 | 在 137 个真实网站上众包标注开放式任务与动作序列的通用 web agent 数据集<br>规模：2,000+ 任务、137 个网站、31 个领域<br>证据：HF osunlp/Mind2Web（CC-BY-4.0）下载约 1 万（API 统计）；衍生 Online-Mind2Web、Mind2Web-2<br>注意：离线步级标注，非可执行环境 | 轨迹 / SFT · 人工编写 · 人工评判 | 数据+代码 | — |
| [OS-Helix](https://arxiv.org/abs/2610.22234)<br>USTC, Shanghai AI Lab, NUS, SJTU, Fudan, NJU, XJTU, HKU · 2026-10 | 桌面应用配真实文件制品实例化 Ubuntu 状态，指令与评估器解耦生成，产出 GUI/代码统一动作空间的混合轨迹<br>规模：约 9K 条生成指令、8.3 万条未过滤 SFT 样本、约 3.1 万条过滤后成功样本（论文所列发布内容）<br>门禁：独立 Evaluator Agent 生成以规则为主的评估器（按可观测性选规则/VLM/混合）；终态尽量映射为可检查文件；指令与评估器双重过滤<br>证据：OS-Helix-27B-RL OSWorld-Verified 66.44%（较 Qwen3.5 混合基线相对 +42.9%）；可迁移到 WindowsAgentArena<br>注意：HF 数据集（YYangzzzz/OS-Helix-Dataset）已发布，训练与评测代码标注 Coming Soon；数据集实际条数未逐项核对 | 轨迹 / SFT · LLM 合成 · 终态检查 | 仅数据 | OSWorld |
| [CUA-Universe](https://arxiv.org/abs/2609.05374)<br>Shanghai Jiao Tong University, Zhejiang University · 2026-09 | 把真实桌面软件封装为带 CLI 的可复现 VM，组合可复用操作生成难度可控的混合任务并引导高效轨迹<br>规模：16 个应用；4,923 条验证轨迹（约 23.5 万步级样本，其中 9.5 万为 OSWorld 步样本）；320 个测试任务<br>门禁：VLM judge（GPT-5.4）按阈值保留轨迹<br>难度：按操作链长度与组合控制难度<br>证据：9B 模型 OSWorld SR +16.8（步数 -57%）、OSWorld-MCP +7.84、自建 CUA-Verse +39.3<br>注意：判分依赖 VLM 评审而非程序化 verifier；HF 数据集由账号 tingtingg 上传，未见官方代码仓库；数据卡自述 307 条源 episode 分数无法与评审记录对齐 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅数据 | OSWorld |
| [ProCUA-SFT](https://arxiv.org/abs/2606.17321)<br>NVIDIA, UW · 2026-06 | 以真实工作簿、演示文稿与 OSWorld 多应用配置预置桌面，Kimi-K2.5 兼任出题、前置判定与执行，轨迹展开为步级样本<br>规模：约 9.3 万条轨迹展开为 310 万步级样本，2,484 种应用组合，平均约 29.7 步<br>门禁：执行前检查五项二元前置条件<br>证据：UI-TARS-7B 一轮 SFT OSWorld 26.3→45.0%，AgentNet 对照仅 8–10%；子集用于 Nemotron 3 Nano Omni<br>注意：论文内轨迹数不一致（34,854 / 111,862 / 16,480）；成功标签仅为 agent 自报终止；许可未注明 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅数据 | OSWorld |
| [OpenCUA / AgentNet](https://arxiv.org/abs/2508.09123)<br>2025-08 | 配套标注工具采集的人类演示语料，覆盖 3 种 OS、200+ 应用与网站，附反思式长 CoT<br>规模：3 种 OS、200+ 应用与网站<br>证据：OpenCUA-72B OSWorld-Verified 45.0%<br>注意：ProCUA 审计显示在 UI-TARS-7B 上继续 SFT 使 OSWorld 从 26.3% 降至 8–10%（负迁移）；开放范围笔记未明确 | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | OSWorld |
| [Echoverse](https://arxiv.org/abs/2607.28074)<br>Microsoft Research · 2026-07 | 把规格编译为有状态应用，任务按应用自身数据库判分；共进化循环把判分 rollout 同时用于修环境/任务/verifier 与训练<br>规模：12 个训练环境；公开 4 个环境（含应用、种子数据与判分器）<br>门禁：数据库落地判分 + 每步稠密 judge 组合奖励<br>证据：9B 模型 14 个评测切分 36.5→67.1%；修复单个环境使模型 16.2→38.5%；浅环境使真实站点 80.0→75.0，深环境升至 85.0<br>注意：仅公开 4 个评测环境（microsoft/Echoverse），合成工厂与训练数据未公开；评测以自建切分为主 | 可执行环境 · LLM 合成 · 终态检查 | 仅数据 | — |
| [WebChain](https://arxiv.org/abs/2603.05295)<br>Fudan University, IMean AI, WebAgentLab · 2026-03 | 人工在真实网站上标注的大规模交互轨迹，视觉、结构与动作三重对齐<br>规模：31,725 条轨迹、31.8 万步<br>证据：Dual Mid-Training 在 WebChainBench 与公开 GUI 基准上达 SOTA（自报）<br>注意：HF webagentlab/webchain 为 CC-BY-4.0；同组合成管线 WebFactory 未收录 | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | — |
| [GUI-360°](https://arxiv.org/abs/2511.04307)<br>Microsoft · 2025-11 | 查询采集 → 环境模板 → 任务实例化 → 批量执行 → LLM 质量过滤，保留成败轨迹，GUI+API 混合动作<br>规模：120 万+ 动作步<br>门禁：LLM 质量过滤<br>注意：仅覆盖 Windows Office | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅数据 | — |
| [AndroidControl](https://arxiv.org/abs/2406.03679)<br>Google · 2024-06 | 人类演示标准参考集，含高层与低层指令<br>规模：15,283 条演示、14,548 个唯一任务、833 个应用<br>注意：开放状态笔记未明确（据他文以其评测推断） | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | — |
| [Android in the Wild (AITW)](https://arxiv.org/abs/2307.10088)<br>Google · 2023-07 | 大规模人类安卓设备操控演示，含屏幕、动作与自然语言指令，跨 4 个 Android 版本与 8 种设备<br>规模：71.5 万条 episode、3 万条唯一指令<br>注意：数据托管于 google-research 仓库子目录；按新指令/新应用/新系统版本划分鲁棒性切分 | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | — |
| [Infinite-Dreamer](https://arxiv.org/abs/2610.05861)<br>2026-10 | 免仿真合成，图像编辑世界模型按结构化增量文本生成截图转移<br>证据：AndroidWorld +4.45（8B）、+9.05（2B）；MobileWorld pass@3 近翻倍<br>注意：判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · 仿真 | 仅代码 | AndroidWorld, MobileWorld |
| [InfiniteWeb](https://arxiv.org/abs/2601.04126)<br>Microsoft Research Asia, Peking University, Nanjing University · 2026-01 | 统一规格 + 以任务为中心的测试驱动开发，结合网站种子与参考设计图批量生成多页可交互网站及可验证任务评估器<br>门禁：任务中心的测试驱动开发保证功能可用<br>证据：OSWorld +6.9%、Online-Mind2Web +5.7%、MobileWorld +3.9%；网站构建优于商用编码 agent<br>注意：旧笔记中仅见于对比表，现已核实（ACL 2026）；代码在 microsoft/FIVE-UI-Evol/InfiniteWeb | 可执行环境 · LLM 合成 · 终态检查 | 仅代码 | OSWorld, MobileWorld |
| [CUA-Master](https://arxiv.org/abs/2611.03126)<br>CUHK MMLab, Tsinghua, HKUST(GZ), JD Explore Academy · 2026-11 | 双层飞轮：从教学视频挖真实工作流种子并重建轨迹，拆为可复用能力原语再组合成可验证复杂任务，按模型弱点迭代<br>门禁：原语级 verifier 规格合并为任务级 verifier；快照回滚重试采集<br>证据：CUA-Master-27B OSWorld-Verified 80.2、OSWorld 2.0 36.9、Agents' Last Exam 25.0；递归迭代持续提升<br>注意：GitHub xlyu0106/CUA-Master 含管线代码与模型、未声明许可；合成数据集本身未见发布 | 轨迹 / SFT · 种子演化 · 终态检查 | 仅代码 | OSWorld |
| [WildAWM (Agent World Model in the Wild)](https://arxiv.org/abs/2610.26828)<br>Microsoft Research · 2026-10 | 全用开源模型合成同时支持 GUI + MCP + CLI 的可执行环境与长程任务，以执行式质量门控筛选<br>规模：341 个长程环境–任务对，部分超 100 步；GPT-6-Astra 解出 60%<br>门禁：异构 agent rollout + 跨评审一致性 + 反事实探测评审鲁棒性<br>证据：8 个分布外基准（web、claw、CUA）提升<br>注意：任务数少 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅代码 | OSWorld |
| [WebAnything](https://arxiv.org/abs/2610.37786)<br>2026-10 | Explorer-Builder 从真实 URL 采集可观测结构、资源与交互结果重建站点，独立 verifier 检查冻结候选并引导修复<br>规模：14 个领域 53 类共 244 个站点，12,984 个已执行并接受的任务<br>门禁：独立 verifier 检查冻结候选<br>证据：Qwen3.5-9B 用 5,856 条轨迹训练，WebArena-Verified +13.33、REAL +9.9；盲审保真度对 WebHarbor 12 胜 2 平 0 负 | 可执行环境 · 真实挖掘 · 执行测试 | 仅代码 | WebArena |
| [SoftwareGym](https://arxiv.org/abs/2610.12611)<br>Shanghai Jiao Tong University, Zhejiang University · 2026-10 | 生成结构多样的软件设计并实现为可运行 GUI 应用，源码级验证 + 检查点式 GUI 评测迭代修复，再采轨迹训练 CUA<br>规模：182 个应用、12 个类别，GUI 任务平均通过率 91.5%；SoftwareGym-Bench 120 题<br>门禁：应用须同时通过源码级验证与 GUI 验证才入库<br>证据：严格域外 OSWorld Pass@3 41.39→56.97%<br>注意：GitHub MrKiing-Jin/SoftwareGym 未声明许可；轨迹打分用 LLM 评分提示 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅代码 | OSWorld |
| [GSAR (Goal-State-Anchor Rewards)](https://arxiv.org/abs/2608.22847)<br>Wuhan University, Xiaomi · 2026-08 | 执行中自进化生成多环境任务与目标状态，自动标注成功终态里的任务相关 UI 元素作参考锚点，为 RL 提供奖励<br>规模：aw-app 993 个 + extra-app 960 个任务；20 个 AndroidWorld 应用 + 40 个开源应用<br>证据：离线轨迹验证准确率 90%+，最接近规则判分；EMNLP 2026 主会<br>注意：训练取自 AndroidWorld 应用，存在同域风险；AndroidWorld 具体分数未核实 | 可验证题库 · 种子演化 · 终态检查 | 仅代码 | AndroidWorld |
| [SynWeaver](https://arxiv.org/abs/2608.12429)<br>HKUST(GZ) · 2026-08 | 先结构化探索网站建网站地图并训练带网站先验的 UI 模型，再协同合成任务与轨迹，不一致时联合修正并验证修复<br>规模：822 个验证后的任务-轨迹对<br>证据：WebArena 上 Qwen3-VL-8B 与 InternVL3-8B 均取得最佳总体成功率（对比 NNetNav、OS-Genesis 等各 1,000 条）；WebVoyager 27.06（超最强基线 4.64） | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 仅代码 | WebArena |
| [ChainWorld](https://arxiv.org/abs/2606.21654)<br>Scale AI, UC Berkeley, UC Santa Cruz · 2026-06 | 在 OSWorld 原子任务间做方向兼容性搜索，串成 2–4 步长程工作负载并沿用原评估器，分单轮/多轮两种呈现<br>规模：347 条任务链<br>证据：4 个 CUA 最高链完成率仅 31%<br>注意：构建代码与元数据为匿名审稿链接；纯评测，无训练增益 | 评测集 · 程序化 · 终态检查 | 仅代码 | OSWorld |
| [RoTS (Robustness-driven Trajectory Synthesis)](https://arxiv.org/abs/2605.29447)<br>Alibaba Research · 2026-05 | 树式管线主动发现错误模式并合成对应恢复步骤，产出纠错数据与 GUI-RobustEval<br>规模：80 万样本 + GUI-RobustEval（1,216 例）<br>证据：RoTS-32B OSWorld 47.4%，All-Pass@4 33.8%<br>注意：判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅代码 | OSWorld |
| [LearnWeak](https://arxiv.org/abs/2605.28775)<br>KAIST, Samsung Electronics, DeepAuto.ai · 2026-05 | 用更强参考 agent 找出小模型在目标领域的弱点，针对性合成任务与监督，并区分规划与执行错误做专项训练<br>证据：OSWorld 八个领域平均较 EvoCUA-8B +11.6、较 OpenCUA-7B +11.1；优于通用自动轨迹生成基线<br>注意：GitHub sujiikim/LearnWeak 含生成与 DPO 代码及各领域 LoRA；配置与种子查询标注为将发布 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅代码 | OSWorld |
| [VideoAgentTrek](https://arxiv.org/abs/2510.19488)<br>HKU, Qwen Team (Alibaba) · 2025-10 | 从 YouTube 屏幕录制教程中用逆动力学模块（视频动作定位 + 动作内容识别）自动标注点击坐标与输入文本<br>规模：3.9 万个视频 → 152 万交互步<br>证据：OSWorld-Verified 9.3→15.8%；AgentNetBench 步准确率 64.1→69.3%<br>注意：GitHub xlang-ai/VideoAgentTrek（MIT）发布代码与模型，挖掘出的轨迹数据未见发布 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅代码 | OSWorld |
| [WebServ](https://arxiv.org/abs/2510.16252)<br>Northeastern University, Amazon · 2025-10 | Incus 容器写时复制让单机跑 200+ 隔离 web 环境，并从 DOM 自动导出带交互提示的紧凑观测/动作接口，支持在线 RL<br>证据：RL 训练的 Qwen3-4B WebArena-Lite 均值 55.5%（Claude 4.5 Sonnet 50.0%）；启动延迟降约 5 倍、存储降约 240 倍<br>注意：代码为匿名审稿链接；任务沿用 WebArena-Lite | 可执行环境 · 人工编写 · 终态检查 | 仅代码 | WebArena |
| [WebRL](https://arxiv.org/abs/2411.02337)<br>THUDM · 2024-11 | 自进化在线课程 RL：从失败尝试生成新任务，配结果监督奖励模型（ORM）与自适应 RL 策略训练开源 web agent<br>难度：从失败尝试派生新任务的自进化课程<br>证据：WebArena-Lite Llama-3.1-8B 4.8→42.4%、GLM-4-9B 6.1→43%<br>注意：发布代码、策略与 ORM 权重，课程生成的任务集未确认发布 | 可验证题库 · 种子演化 · rubric / LLM 评审 | 仅代码 | WebArena |
| [OpenComputer](https://arxiv.org/abs/2605.19769)<br>Yale NLP Lab, UPenn, UNC Chapel Hill · 2026-05 | 为真实桌面应用写暴露结构化检查端点的状态 verifier，执行反馈自进化校准，并合成可机检任务与部分分奖励<br>规模：33 个桌面应用、1,000 个定稿任务<br>门禁：硬编码 verifier 与人工裁决一致性高于 LLM-as-judge<br>证据：开源模型相对其 OSWorld-Verified 分数大幅下降；代码被 CUA-Master 复用<br>注意：GitHub echo0715/OpenComputer（Apache-2.0）含任务生成器与 verifier；任务数据是否完整发布未核实 | 可执行环境 · LLM 合成 · 终态检查 | 仅代码 | — |
| [Qwen-UI-Agent](https://arxiv.org/abs/2607.28227)<br>Alibaba Token Hub (MAI-UI Team) · 2026-07 | AutoResearch 式飞轮让 agent 构建任务与环境、合成状态型 verifier 并诊断失败，配大规模真机运行时<br>规模：1 万+ 并发环境；在线 RL 轨迹超 100 轮<br>证据：MobileWorld 82.1、OSWorld-Verified 79.5、WebArena 73.6、AndroidDaily 97.5<br>注意：MAI-UI 的延续；环境、任务与数据未公开 | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | MobileWorld, OSWorld, WebArena |
| [CUA-Gym](https://arxiv.org/html/2605.25624v2)<br>HKU, Qwen Team (Alibaba), UCSD, Tsinghua · 2026-05 | Generator 写初始/golden 脚本，Discriminator 在信息屏障下独立写 reward，迭代至一致；配 94 个 mock web 应用<br>规模：32,112 个验证元组，110 个环境（16 桌面、94 web）<br>门禁：信息屏障下独立写 reward；五项一致条件；LLM 多数投票（一致性/可执行/作弊风险/清晰度/难度）+ 教师 rollout 验证可解性与 reward 对齐<br>难度：任务带难度、领域、应用标签；Hub 应用按 O*NET 职业与 Anthropic Economic Index 选取<br>证据：OSWorld-Verified Qwen3.5-397B-A17B 62.2→72.6、35B-A3B 54.5→62.1；WebArena 40.8→44.5；1.4K→3K→12K 元组 RL 上限未饱和<br>注意：论文称将发布管线、数据、Hub 与模型，但 MAI-Gym 表（2026-10）列为 RL 已跑但代码未发布；reward 只查终态；mock 省略鉴权与网络；单种子 RL | 可执行环境 · LLM 合成 · 终态检查 | 仅论文 | OSWorld, WebArena |
| [UI-TARS-2](https://arxiv.org/abs/2509.02544)<br>ByteDance · 2025-09 | 数据飞轮 + GUI/文件系统/终端混合环境与统一沙箱<br>证据：OSWorld 47.5，AndroidWorld 73.3<br>注意：仅发布模型，数据未发布；判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | OSWorld, AndroidWorld |
| [AutoPlay](https://arxiv.org/abs/2509.25047)<br>Apple · 2025-09 | MLLM 探索 agent 先系统发掘环境状态与功能，再据探索轨迹与任务准则合成环境落地、可执行可验证的任务<br>规模：20 个 Android 应用 2 万个任务 + 13 个 Ubuntu 应用 1 万个任务<br>门禁：MLLM 执行器合成演示，MLLM verifier 判定并作 RL 奖励<br>证据：SFT 后移动端成功率最高 +20.0、桌面端 +10.9（AndroidWorld/OSWorld），再加 RL +5.7 | 可验证题库 · 逆向合成 · rubric / LLM 评审 | 仅论文 | AndroidWorld, OSWorld |
| [T2T (Tutorial-to-Trajectory)](https://arxiv.org/abs/2611.18715)<br>2026-11 | 从教程中经片段过滤、局部 UI 变化关键帧、定位与两阶段动作归一化生成免标注轨迹，覆盖桌面/web/移动<br>规模：100 万+ 免标注样本<br>证据：Qwen3-VL-8B 无域内数据即在 OSWorld-G、ScreenSpot-Pro、AndroidControl、AgentNetBench 上提升<br>注意：未说明发布状态；判分方式笔记未详述 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | ScreenSpot-Pro |
| [Mage-CUA-Forge / Mage-VL-Cowork](https://arxiv.org/abs/2610.40747)<br>Microsoft · 2026-10 | 技能条件化工作流批量合成桌面/web 任务，进化教师 harness 采集 GUI+代码/终端混合轨迹<br>规模：293,806 个桌面与 web 任务、6,915 项技能；混合 SFT 阶段 318,837 条轨迹<br>门禁：rubric judge 判定完成 + 轨迹质量过滤（通道路由与工具使用干净）<br>证据：4B 模型 OSWorld-Verified 66.0%；单任务重复成本降低 82.6%<br>注意：仅发布 Mage-VL-Cowork 权重（microsoft/Mage），任务与轨迹未发布；arXiv HTML 无作者机构块，机构取自 GitHub 组织；RL 阶段使用 ScaleCUA（THUDM）公开的 1,988 个任务 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | OSWorld |
| [OS-Wizard](https://arxiv.org/abs/2610.33907)<br>Fudan University, Shanghai AI Lab, USTC, SJTU, HKU, ECNU, NJU, NUS · 2026-10 | 教程引导探索 + GUI/代码混合动作直接执行应用原生命令，树探索中快照回访关键状态，为专业软件采集验证轨迹<br>规模：1.09 万条自动验证轨迹<br>证据：Qwen3.5-27B ScienceBoard 5.9→64.1%（超人类 59.8%）；OSWorld 纯 GUI 39.1→42.9%<br>注意：自动验证的具体形式未逐项核实；未找到代码或数据仓库 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | OSWorld |
| [AutoGUIWorld](https://arxiv.org/abs/2610.01215)<br>Tencent Hunyuan AI Data Team · 2026-10 | 免环境数据引擎，以图像生成模型充当视觉世界模型，逐步渲染 GUI 状态转移合成交互轨迹<br>证据：Qwen3.5-35B-A3B OSWorld 均分 33.0→40.8%、ScienceBoard 14.0→32.2%<br>注意：与已收录 infinite-dreamer 思路相近；未见发布链接 | 轨迹 / SFT · LLM 合成 · 仿真 | 仅论文 | OSWorld |
| [BlueLM-GUI](https://arxiv.org/abs/2609.12394)<br>vivo AI Lab · 2026-09 | 以真机为中心的飞轮：异构三系统共识评估 + 纠错派生回收每条轨迹，在数百台真机上做 agentic RL，按配额演进基准<br>证据：AndroidWorld 84.9（开源模型最佳）、MobileGUI-VBench 87.4<br>注意：仅发布技术报告、MobileGUI-VBench 基准与评测框架，训练数据与飞轮未公开 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | AndroidWorld |
| [Qwen-CUA](https://arxiv.org/abs/2608.02352)<br>2026-08 | 大规模可验证计算机使用任务与数万并发环境基础设施<br>规模：约 4 万个可验证任务，近 10 万 vCPU，数万并发环境<br>证据：OSWorld-Verified 86.2，Max 版 87.6<br>注意：仅发布模型，数据未发布；任务构建与判分方式笔记未详述 | 可执行环境 · LLM 合成 · 执行测试 | 仅论文 | OSWorld |
| [MobileGym](https://arxiv.org/abs/2605.26114)<br>2026-05 | 浏览器托管的移动应用，全状态为 JSON 可 fork/比较，声明式任务定义 + 确定性判分<br>规模：28 个应用 416 个参数化模板（256 测试/160 训练）；每实例约 400 MB、冷启动约 3 秒<br>证据：Qwen3-VL-4B GRPO +12.8 pp；59 题真机子集保留 95.1% 仿真增益<br>注意：笔记未注明开放状态 | 可执行环境 · 程序化 · 终态检查 | 仅论文 | AndroidWorld |
| [PhoneWorld](https://arxiv.org/abs/2605.29486)<br>2026-05 | 真实应用轨迹 → 使用加权交互骨架 → 行为落地应用规格 → 自主构建-检查-修复 → 带程序化判分的任务<br>规模：34 个应用、16 个领域（7,936 任务、3,354 条验证轨迹，未核实）<br>证据：mock + 真机 RL 优于仅真机 RL<br>注意：MAI-Gym 表列为代码未发布 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | AndroidWorld |
| [VeriEnv](https://arxiv.org/abs/2603.10505)<br>2026-03 | LLM 把真实网站克隆为带 Python SDK 的可执行环境，为自生成任务提供确定性程序化奖励<br>证据：WebArena 与 Mind2Web-Online 提升（未核实）<br>注意：代码称录用后发布 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | WebArena |
| [AndroidWorld-Generalization](https://arxiv.org/abs/2603.07432)<br>Mila, Concordia University, University of Toronto, McMaster University · 2026-03 | 把移动环境形式化为上下文 MDP，在 AndroidWorld 上构造未见实例/模板/应用三级偏移阶梯，并配开放 RL 训练系统<br>难度：三级上下文偏移（Unseen Instance / Template / Application），人工核实分隔<br>证据：RL 收益沿阶梯单调衰减（UI-TARS-7B-SFT +17.5/+11.1/+4.2）；目标应用少样本适配可回收 +22.9<br>注意：论文称发布基准、训练系统与权重，但未见仓库链接 | 评测集 · 程序化 · 终态检查 | 仅论文 | AndroidWorld |
| [EvoCUA / EvoCUA-1.5](https://arxiv.org/abs/2601.15876)<br>Meituan, Fudan University · 2026-01 | 可验证合成引擎自动生成任务及可执行 validator，数万异步沙箱 rollout，失败轨迹经错误分析转为自纠监督<br>难度：EvoCUA-1.5 用 DTAC 动态课程（可学任务、困难正例回放、受控不可行任务）与通过率校准<br>证据：EvoCUA-32B OSWorld 56.7%（超 OpenCUA-72B 45.0%）；EvoCUA-1.5（2026-07）OSWorld-Verified 63.2%<br>注意：仅发布模型权重与评测代码（meituan/EvoCUA），合成引擎与任务未公开；被 LearnWeak 用作基座 | 可验证题库 · LLM 合成 · 终态检查 | 仅论文 | OSWorld |
| [MobileGen](https://arxiv.org/abs/2601.22781)<br>Tsinghua University, Kuaishou, Huazhong Agricultural University · 2026-01 | 把任务难度拆为结构（轨迹长度）与语义（目标）两维，画像 agent 能力前沿后自适应采样目标难度，多 agent 生成轨迹<br>难度：结构/语义双维难度分布按能力前沿逐轮自适应<br>证据：多基准（AndroidWorld、AndroidControl-Curated）平均为零样本基线的 1.57 倍 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | AndroidWorld |
| [Watch & Learn](https://arxiv.org/abs/2510.04673)<br>Google Cloud AI Research, Google DeepMind, The Ohio State University · 2025-10 | 任务感知检索网上的人类电脑操作视频，用逆动力学模型从相邻屏幕状态预测动作，转成可执行 UI 轨迹<br>规模：5.3 万+ 条轨迹<br>证据：OSWorld 上稳定提升通用与专用 CUA（作 ICL 示例或 SFT 数据）；WindowsAgentArena 15 步限制下 7B 级最佳 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | OSWorld |
| [GUI-Owl / Mobile-Agent-v3](https://arxiv.org/abs/2508.15144)<br>Alibaba · 2025-08 | 在云端 Android/Ubuntu/macOS/Windows 环境中自进化生产 GUI 轨迹，自动生成查询并校验正确性<br>证据：框架 AndroidWorld 73.3<br>注意：仅发布模型，数据未发布；判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | AndroidWorld |
| [Go-Browse](https://arxiv.org/abs/2506.03533)<br>2025-06 | 把网页探索建模为图搜索，在 WebArena 站点上收集成功轨迹<br>规模：1 万条成功轨迹、4 万步、100 个 URL<br>证据：7B 模型 WebArena 21.7%<br>注意：笔记未注明开放状态与成功判定方式 | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 仅论文 | WebArena |
| [BrowserForge](https://arxiv.org/abs/2608.24848)<br>Zhejiang University, Tencent · 2026-08 | 在开放网络上并行驱动数百个浏览器沙箱，Proposer-Solver 双 agent 把原始页面变成可执行任务并采集验证轨迹<br>规模：203,238 条轨迹，每条来自不同网站<br>门禁：规则 + 模型清洗失败 rollout，统一改写推理风格<br>证据：Online-Mind2Web 25.66→33.33%，随语料规模增长<br>注意：论文称发布训练的 agent，未找到数据集发布页 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |
| [FaraGen1.5 / Fara1.5](https://arxiv.org/abs/2606.20785)<br>Microsoft · 2026-06 | 环境、求解器、verifier 三模块管线，真实网站 + 模拟鉴权/不可逆操作域的沙箱站点，配用户模拟器做多轮 rollout<br>规模：6 个鉴权域沙箱副本（FaraEnvs）+ FaraGen 网站索引<br>门禁：三个 verifier 分别检查正确性、效率与关键点遵循；沙箱内按站点真实状态验证<br>证据：Fara1.5-9B Online-Mind2Web 63.4%、WebVoyager 86.6%；27B Online-Mind2Web 72.3%<br>注意：已收录 faragen 的后继版本；只发布 MIT 权重，数据未发布；未报告 WebArena；HTML 无机构块，机构取自 microsoft/fara 仓库 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |
| [Video2GUI → WildGUI](https://arxiv.org/abs/2605.14747)<br>2026-05 | 从 5 亿条视频元数据粗到细过滤出 GUI 教程，转成结构化轨迹用于预训练<br>规模：1,200 万条轨迹，1,500+ 应用与网站<br>证据：定位与动作基准提升 5–20%<br>注意：仅承诺发布，未确认；判分方式笔记未详述 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [Weblica](https://arxiv.org/abs/2605.06761)<br>2026-05 | HTTP 级缓存回放稳定视觉状态，结合基于真实站点的 LLM 环境合成<br>规模：数千个 RL 环境<br>证据：Weblica-8B 胜同规模开源模型<br>注意：未说明发布状态；判分方式笔记未详述 | 可执行环境 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [ToolCUA](https://arxiv.org/abs/2605.12481)<br>Tongyi Lab (Alibaba), Fudan University, Shanghai AI Lab · 2026-05 | 把现有静态 GUI 轨迹改写为 GUI-工具交错轨迹并合成落地工具库，再用工具高效路径奖励做在线 RL<br>规模：评测动作空间含 150+ 个工具<br>证据：OSWorld-MCP 46.85%（较基线相对约 +66%），较纯 GUI 设置 +3.9<br>注意：GitHub 仅发布 ToolCUA-8B 与评测代码，数据管线与训练设施在 TODO 中；只报告 OSWorld-MCP，未报告原版 OSWorld | 轨迹 / SFT · 种子演化 · 终态检查 | 仅论文 | — |
| [GUI-GENESIS](https://arxiv.org/abs/2602.14093)<br>Peking University, Tencent, HKUST, SFU, UT Dallas · 2026-02 | 用多模态代码模型把真实应用重建为轻量 web 环境，配代码原生可执行断言作为确定性奖励<br>规模：训练环境 240→969 个时指标单调上升；另合成 149 个评测环境<br>证据：较基座 +14.54%，在保留真实任务上超真实应用 RL 基线 3.27%；环境延迟降 10 倍、每 epoch 省 2.8 万美元以上<br>注意：旧笔记中仅见于对比表，现已在 arXiv 核实；未见代码链接 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | — |
| [FaraGen / Fara-7B](https://arxiv.org/abs/2511.19663)<br>Microsoft · 2025-11 | 从常用网站出题，多次尝试并由多个 verifier 验证，每条轨迹约 $1<br>门禁：多 verifier 验证<br>注意：开放权重与 WebTailBench，训练数据未注明发布 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | — |
| [UltraCUA](https://arxiv.org/abs/2510.17790)<br>Apple · 2025-10 | 从文档与代码抽取工具，构建 GUI + 工具混合动作的可验证任务<br>规模：17,000+ 可验证任务<br>注意：承诺发布数据，据 CUA-Gym 表尚未发布 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | — |
| [Explorer](https://arxiv.org/abs/2502.11357)<br>2025-02 | 探索驱动的大规模网页轨迹合成<br>规模：9.4 万条轨迹、4.9 万个 URL、72 万张截图，每条约 $0.28<br>注意：笔记未注明开放状态与判分方式 | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 仅论文 | — |
| [AgentTrek](https://arxiv.org/abs/2412.09605)<br>2024-12 | 分类器收集网页教程转成任务规格，VLM agent 在真实环境回放，VLM 评估器验证<br>注意：笔记未注明开放状态与规模 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [OS-Genesis](https://arxiv.org/abs/2412.19723)<br>2024-12 | 逆向任务合成，先交互探索、再由交互推导任务，用轨迹奖励模型过滤<br>门禁：轨迹奖励模型过滤<br>注意：笔记未注明开放状态与规模 | 轨迹 / SFT · 逆向合成 · rubric / LLM 评审 | 仅论文 | — |

### 联网检索与深度研究 · Agentic Search & Deep Research

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [QUEST](https://arxiv.org/abs/2605.24218)<br>OSU, Amazon AGI SF Lab · 2026-05 | Google Trends 种子词 → 浏览推导约束 → rubric 树 → 问题，GPT-5 写可执行评测脚本；开放题对参考报告成对评分<br>规模：Quest-8K（SFT/RL）+ 约 136 万中训练样本<br>门禁：客观题 17,000→5,934、开放题 3,000→2,227 过滤；rubric 树迭代验证<br>证据：Quest-35B BC 45.5、BC-Plus 61.0、WideSearch 60.6、GAIA 80.8、DeepResearch Bench 48.2<br>注意：人工抽检 50 个脚本，2 个不可执行、6 个 rubric 有误 | 可验证题库 · 逆向合成 · 执行测试 | 数据+代码 | BrowseComp, WideSearch, ResearchRubrics<br>原对标（已归档）：GAIA |
| [OpenSeeker](https://arxiv.org/abs/2603.15594)<br>2026-03 | 拓扑扩展 + 实体模糊逆向构造网页图上的事实型 QA，回顾式总结给轨迹去噪；数据与模型全开<br>规模：v1 1.17 万样本；v2 1.06 万样本<br>难度：可控覆盖度与复杂度；v2 扩大 KG、工具集并过滤低步数轨迹<br>证据：仅 SFT，v1 BrowseComp 29.5、BrowseComp-ZH 48.4、WideSearch 59.4；v2 BC 46.0、BC-ZH 58.1<br>注意：README 未注明许可；v2 数据未宣布发布；FORT 诊断其 20% 题目可凭先验解出 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 数据+代码 | BrowseComp, BrowseComp-ZH, WideSearch |
| [Glasseek](https://arxiv.org/abs/2610.16998)<br>ShanghaiTech, SenseTime 等 · 2026-10 | 种子挖掘、约束树构建（多条间接线索链）、验证、难度评估四步造深搜 QA 与轨迹，全流程公开<br>规模：5,762 条 SFT 轨迹 + 1.3K RL 题<br>证据：Glasseeker-9B BC 61.6、BC-ZH 64.0（OpenSeeker-v2 为 46.0 / 58.1）<br>注意：数据构建管线与评测已开源，RL 训练代码 README 称待发布；与 Bathys 作者团队重叠 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 数据+代码 | BrowseComp, BrowseComp-ZH |
| [CMASS (ClimbMix Agentic Search Suite)](https://arxiv.org/abs/2608.20317)<br>University of Waterloo · 2026-08 | 把 BC-Plus、DeepSearchQA 等四个基准的题按跳分解，投影到 5.53 亿文档的固定语料并审计<br>规模：423 题（DSQA 71、BCP 80、TRQA 68、HotpotQA 204），qrels 40,736<br>门禁：独立 agent 审计 grounding、答案唯一性和集合完备性，再受控改写并人工复核<br>注意：每个源基准只投影出少量题（DSQA 71/900）；HF 数据集混合 MIT / CC-BY-SA-4.0 / Apache-2.0 许可 | 评测集 · 种子演化 · 答案匹配 | 数据+代码 | DeepSearchQA, BrowseComp |
| [DR Tulu 2 (DR-Anything)](https://arxiv.org/abs/2612.02821)<br>Allen Institute for AI, University of Washington, CMU · 2026-12 | 由文档集和少量种子合成问题与判分器，按 agent 可能的查询扩充本地语料，构成仿真搜索环境做长程 RL<br>规模：通用网页 1,131 题 + 金融 100 题 + 科学 100 题（科学题用 rubric 判分）<br>证据：DR-Tulu2-4B 在 10 个基准中 9 个居开源 DR agent 之首，GAIA 78.7，DeepSearchQA 亦领先开源；本地检索使搜索等待降 233 倍<br>注意：数据 ODC-BY；"无 sim-to-real 差距"为作者自报 | 可执行环境 · LLM 合成 · 答案匹配 | 数据+代码 | DeepSearchQA<br>原对标（已归档）：GAIA |
| [DeepSearch-World](https://arxiv.org/abs/2607.07820)<br>HKUST, Tencent · 2026-07 | 维基实体级随机游走构造 42 万多跳 QA，配确定性、可复现的离线搜索与读页工具，供自蒸馏自进化<br>规模：42 万多跳 QA 训练池 + 验证集 + 维基离线 Lucene 索引<br>证据：不蒸馏更强模型，DeepSearch-World-9B BC 31.2、GAIA 61.5<br>注意：代码以 HF 上 tar 包发布；数据集卡未标许可证 | 可执行环境 · 逆向合成 · 答案匹配 | 数据+代码 | BrowseComp<br>原对标（已归档）：GAIA |
| [OpenResearcher](https://arxiv.org/abs/2603.20278)<br>TIGER-AI-Lab · 2026-03 | 一次性构建 1,500 万文档离线语料，用离线 search/open/find 原语与 GPT-OSS-120B 教师批量生成轨迹<br>规模：9.7 万+ 条轨迹，长尾超 100 次工具调用<br>证据：30B-A3B BrowseComp-Plus 54.8（+34.0），BC、GAIA、xbench 上有竞争力<br>注意：QUEST 指出其配方与 BrowseComp-Plus 高度贴合，有污染或对齐风险 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | BrowseComp |
| [OffSeeker / DeepForge](https://arxiv.org/abs/2601.18467)<br>Fudan University, Tencent Hunyuan, HKU · 2026-01 | DeepForge 免重预处理批量合成深研问题，蒸馏 SFT 轨迹与 DPO 偏好对，全程离线训练不做在线 RL<br>规模：6.6 万 QA + 3.3 万 SFT 轨迹 + 2.1 万 DPO 对<br>证据：OffSeeker-8B（SFT+DPO）BC-ZH 26.6（WebSailor-32B 25.5）、GAIA 51.5<br>注意：EMNLP 2026；HF 仅见 OffSeeker/DeepForge 一个数据仓库（MIT），未逐项核对三类数据是否齐全 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | BrowseComp-ZH<br>原对标（已归档）：GAIA |
| [DeepResearchEval](https://arxiv.org/abs/2601.09688)<br>Infinity Lab (Shanda Group), NTU · 2026-01 | 按用户画像生成复杂研究任务，经任务资格与搜索必要性两级过滤；评测时自适应生成维度与权重并主动核查事实<br>门禁：Task Qualification + Search Necessity 两级过滤<br>证据：GitHub 141 星；EACL 2027<br>注意：只做评测，未报告训练增益 | 评测集 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | ResearchRubrics |
| [DR Tulu (RLER)](https://arxiv.org/abs/2511.19399)<br>AI2 · 2025-11 | RL 过程中构造 rubric 并与策略共同演化，吸收新检索到的信息<br>证据：DR Tulu-8B 在 4 个长文基准上平均超 Tongyi DR 15.6%，与 OpenAI DR 相当（+0.7%） | 可验证题库 · 种子演化 · rubric / LLM 评审 | 数据+代码 | ResearchRubrics |
| [DeepDive](https://arxiv.org/abs/2509.10446)<br>THUDM (Tsinghua/Zhipu) · 2025-09 | 在开放知识图上随机游走（出度过滤）后由 LLM 模糊化问题，配带冗余惩罚的多轮 RL<br>门禁：出度过滤<br>证据：DeepDive-32B 在 BrowseComp 上胜 WebSailor、DeepSeek-R1-Browse、Search-o1 | 可验证题库 · 逆向合成 · 答案匹配 | 数据+代码 | BrowseComp |
| [InfoSeek](https://arxiv.org/abs/2509.00375)<br>BAAI · 2025-08 | 把任务形式化为层级约束满足问题，双 agent 从网页递归建研究树并模糊中间节点，转成需遍历全树的问题<br>规模：5 万+ 样本 + 测试集 + 拒绝采样轨迹，附中间步骤与检索标签<br>门禁：拒绝采样<br>证据：3B 模型在 BrowseComp-Plus 上胜 32B | 可验证题库 · 逆向合成 · 答案匹配 | 数据+代码 | BrowseComp |
| [ORBIT](https://arxiv.org/abs/2604.01195)<br>University of Waterloo · 2026-04 | 以维基类目页为种子，带搜索的 DeepSeek 生成倒置问题与短答案，再经自验证和全网外部验证，不用付费 API<br>规模：2 万题，15 个领域，每题需 4–5 步推理<br>门禁：自验证逐条核对原子事实并给出处 URL + 抓取网页外部验证<br>证据：ORBIT-4B 为 4B 以下最强搜索 agent，FRAMES EM 24.2（InfoSeeker-4B 18.5）<br>注意：orbit-20k 为 CC-BY-NC-SA-4.0（非商用）；只在维基 QA 与 FRAMES 上评测，未报告 BrowseComp 等本叶基准 | 可验证题库 · 逆向合成 · 答案匹配 | 数据+代码 | — |
| [LiteResearcher](https://arxiv.org/abs/2604.17931)<br>Zhejiang University, Simplex AI, PolyU · 2026-04 | 合成真实风格搜索任务，并用大规模网页快照搭建镜像真实网络的本地"轻量虚拟世界"做课程式 agentic RL<br>规模：浏览语料 1,440 万网页（937 GB）+ 6.82 万 SFT 轨迹 + 两阶段 RL 题<br>难度：难度感知课程<br>证据：LiteResearcher-4B GAIA 71.3、xbench 78.0<br>注意：COLM 2026；MetaResearcher（2606.19893）在其上加入演化与对抗性虚假信息 | 可执行环境 · 真实挖掘 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：GAIA |
| [DrBencher](https://arxiv.org/abs/2604.09251)<br>IBM Research · 2026-04 | 答案优先，从知识图谱链合成需浏览加计算的题，金标由参数化代码在 KG 值上执行得出，过滤生成模型可解题<br>规模：生化、金融、地球物理、安全、历史五个领域<br>门禁：两级验证级联剔除生成模型能解的题；max-min 嵌入过滤保多样性<br>证据：人工评估 76% 有效；最强前沿模型准确率仅 20%<br>注意：35% 的错误源自 KG 条目过时 | 评测集 · 逆向合成 · 答案匹配 | 数据+代码 | — |
| [DeepResearch-9K](https://arxiv.org/abs/2603.01152)<br>City University of Hong Kong, Shenzhen Technology University · 2026-03 | 低成本自主管线把开源多跳 QA 改造成三级难度深研题，附 Tongyi-DR 轨迹、可验证答案和 RL 训练框架<br>规模：9,000 题（L1–L3）+ 带推理链的搜索轨迹<br>难度：L1–L3 三级难度<br>证据：Tongyi-DR-30B 在其上 23.73%，与 BC-Plus 24.94% 接近；FORT、PrimeSeeker 均拿它作对比数据集<br>注意：SIGIR 2026 短文；HF 卡未标许可证 | 可验证题库 · 种子演化 · 答案匹配 | 数据+代码 | — |
| [Total Recall QA (TRQA)](https://arxiv.org/abs/2603.18516)<br>University of Massachusetts Amherst, University of Amsterdam · 2026-03 | 用结构化知识库配文本语料构造全召回查询，答案与相关性判断由 KB 精确导出，另用合成电商 KB 防污染<br>证据：被 CMASS 作为四个源基准之一投影到 ClimbMix<br>注意：SIGIR 2026 短文；数据 CC-BY-SA-4.0；单答案全召回聚合题，不直接再生 DeepSearchQA | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | — |
| [O-Researcher](https://arxiv.org/abs/2601.03743)<br>OPPO PersonalAI · 2026-01 | 多智能体协作模拟工具推理，端到端合成研究级长报告指令数据，SFT 后接 agentic RL<br>证据：O-Researcher-72B-RL 在 DeepResearch Bench 上 RACE 48.48<br>注意：只报告 DeepResearch Bench 等报告类指标，未报告 ResearchRubrics | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [Search Self-play (SSP)](https://arxiv.org/abs/2510.18821)<br>Alibaba Qwen Applications, Peking University · 2025-10 | 同一模型兼任出题者与解题者，出题者多轮搜索出题，用其检索结果做 RAG 校验答案，双方对抗协同演化<br>门禁：给出出题者全部检索文档后 RAG 能答对才保留<br>证据：无监督下 Qwen2.5-7B-Base 平均提升 26.4 分、Instruct 提升 8.0 分；ICLR 2026<br>注意：增益主要在 NQ / TriviaQA 等通用 QA 基准，未单列本叶基准 | 程序化生成器 · LLM 合成 · 答案匹配 | 数据+代码 | — |
| [ASearcher](https://arxiv.org/abs/2508.07976)<br>2025-08 | 提示驱动的 LLM agent 自主合成 QA，配全异步 RL（100+ 工具轮）<br>证据：QwQ-32B agent xBench 51.1、GAIA 58.7 | 可验证题库 · LLM 合成 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：GAIA |
| [Chain-of-Agents / AFM](https://arxiv.org/abs/2508.13167)<br>OPPO PersonalAI · 2025-08 | 把 OAgents 多智能体执行过程蒸馏成单模型 chain-of-agents 轨迹做 SFT，再做 agentic RL<br>规模：网页 agent、多跳 QA、代码 agent 三类 SFT 与 RL 数据集<br>证据：AFM-32B GAIA 55.3、BC 11.1、HLE 18.0；GitHub 590 星 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：GAIA |
| [FreshStack](https://fresh-stack.github.io/)<br>2025 | 面向新技术领域的 RAG 评测工厂：GitHub 快照加 AST 切块建语料，多检索器 oracle 融合池化找证据，一套约 270 美元 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | — |
| [EvoBrowseComp](https://arxiv.org/abs/2606.13120)<br>Tencent Weixin AI, Northeastern University (China) · 2026-06 | 三个智能体从实时网页抽新知识合成中英难题，过滤高流行知识堵住参数记忆捷径，按年刷新并剔除污染题<br>规模：400 英文题 + 400 中文题<br>门禁：每年用当时最强模型无工具作答，多数答对即判污染移除<br>难度：高层引导智能体把问题形式化为推理图<br>证据：Claude-Opus-4.8 带工具仅 46.2%；无工具时各模型约 1–5%<br>注意：数据 CC-BY-NC-SA-4.0；未见构建代码 | 评测集 · 真实挖掘 · 答案匹配 | 仅数据 | BrowseComp, BrowseComp-ZH |
| [ResearchQA](https://arxiv.org/abs/2509.00496)<br>2025-08 | 把 75 个领域的综述文章蒸馏为研究查询与 rubric 条目<br>规模：2.1 万查询、16 万 rubric 条目<br>证据：31 位博士标注，90% 查询反映博士需求，87% rubric 条目合理 | 可验证题库 · 真实挖掘 · rubric / LLM 评审 | 仅数据 | ResearchRubrics |
| [S1-DeepResearch](https://arxiv.org/abs/2606.15367)<br>Wenge AI (ScienceOne) · 2026-06 | 图谱扎根的任务构造、agentic 轨迹 rollout 和多维轨迹验证，统一闭式 QA 与开放探索两类深研轨迹<br>规模：1.5 万条轨迹，覆盖五个能力维度<br>注意：数据 Apache-2.0；仓库只含推理代码；在 BC / BC-ZH / GAIA 等上评测，具体分数未核对 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅数据 | — |
| [WebShaper](https://arxiv.org/abs/2507.15061)<br>Tongyi · 2025-07 | 以集合论知识投影形式化任务，agentic Expander 借检索与校验工具扩展种子任务<br>注意：据 Tongyi DeepResearch 组件数据集仅部分发布 | 可验证题库 · 种子演化 · 答案匹配 | 仅数据 | — |
| [TaskCraft](https://arxiv.org/abs/2506.10055)<br>2025-06 | 对原子任务做深度与宽度扩展，生成难度可扩展、多工具、可验证的 agentic 任务<br>规模：约 3.6 万任务<br>难度：深度扩展与宽度扩展<br>注意：开放状态据 MiroVerse 混入其数据推断 | 可验证题库 · 种子演化 · 答案匹配 | 仅数据 | —<br>原对标（已归档）：GAIA |
| [PhantomEnvironments](https://arxiv.org/abs/2609.40221)<br>Cornell University · 2026-09 | 纯规则生成虚构世界及模板文章语料，零边际成本构造多跳检索 RL 环境，生成过程不调用 LLM<br>规模：训练用 5.5 万题（与 NQ+HotpotQA 同预算对照）<br>难度：跳数、约束、比较等复杂度轴，跳数对迁移影响最大<br>证据：与真实世界不共享事实，仍能迁移到真实多跳搜索基准，在较新基准上常胜真实训练数据<br>注意：仓库许可证 NOASSERTION；未在本叶基准上评测 | 程序化生成器 · 程序化 · 答案匹配 | 仅代码 | — |
| [Tongyi DeepResearch](https://arxiv.org/abs/2510.24701)<br>Tongyi · 2025-10 | 全自动合成管线支撑 agentic 中训练与后训练，各阶段定制环境<br>注意：模型与框架开源，组件数据集（WebShaper 等）仅部分发布；判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅代码 | — |
| [Cognitive Kernel-Pro](https://arxiv.org/abs/2508.00414)<br>2025-08 | 开源框架，在 web、文件、代码、推理域整理查询、轨迹与可验证答案<br>证据：GAIA 上开源 agent 中 SOTA（据摘要） | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅代码 | —<br>原对标（已归档）：GAIA |
| [Bathys](https://arxiv.org/abs/2611.32660)<br>HKU, SenseTime Research 等 · 2026-11 | 每条线索改写为需独立检索的间接指代，保留证据链核验多条线索共同唯一确定答案，后接 SFT、KTO、CM-GSPO<br>规模：KTO 数据 10,672 条轨迹（正负各 5,336）<br>证据：Bathys-9B BC 66.51、BC-ZH 67.82（较 Qwen3.5-9B 提高 48.18 / 35.64）；27B BC 80.49<br>注意：HF 数据集 Bathys-SFT / Bathys-KTO 需申请（auto gated）；未见代码仓库；部分消融用 200 题子集 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 需申请 | BrowseComp, BrowseComp-ZH |
| [Mind-ParaWorld](https://arxiv.org/abs/2603.04751)<br>Li Auto · 2026-03 | 用真实实体名编造平行世界事件与原子事实，模拟搜索返回，隔离参数记忆和时效漂移来评测搜索 agent<br>规模：19 类 1,608 题<br>注意：代码 Apache-2.0；数据集在 HF 上为人工审批 gated；机构据 HF 组织 LiAutoAISiliconLab 判断 | 可执行环境 · LLM 合成 · 答案匹配 | 需申请 | — |
| [MiroVerse v0.1](https://huggingface.co/datasets/miromind-ai/MiroVerse-v0.1)<br>MiroMind · 2025 | 混合自建 Voyager 与 MuSiQue、HotpotQA、WebShaper 等数据，每条为 MiroFlow 成功求得已验证答案的轨迹<br>规模：147,985 条（6.04 万主轨迹 + 8.76 万浏览轨迹，60.2 万次工具交互），每条约 $1.50<br>证据：MiroThinker-32B-DPO-v0.1 GAIA-Text-103 57.3<br>注意：CC-BY-NC-4.0，非商用 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 需申请 | —<br>原对标（已归档）：GAIA |
| [Iris (Iris-mini / Iris-pro)](https://arxiv.org/abs/2609.04304)<br>AllSpark Team · 2026-09 | 沿网页语料超链接反向构造多跳链，非答案实体全改写为描述性指代，只留闭卷答错而给证据可解的题<br>门禁：参考模型闭卷失败且给定证据后可解；轨迹级与轮级双重过滤<br>难度：SFT 与 RL 交替"攀爬"，每轮把最难已解、最高效的 rollout 回流到下一轮 SFT<br>证据：Iris-mini（35B-A3B）BC 82.2、BC-ZH 84.8、DeepSearchQA F1 86.9；Iris-pro DeepSearchQA 92.9<br>注意：仅模型权重已发布（Apache-2.0），README 称数据构建与训练管线 coming soon；上述分数为开启上下文管理的结果 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH, DeepSearchQA |
| [SearchArt](https://arxiv.org/abs/2607.24850)<br>Huawei Cloud · 2026-07 | 从网页文档和自动生成的证据图合成搜索、研究、用户三类 QA 与轨迹，联合校验 QA 一致性、轨迹质量与证据相关性<br>证据：Qwen3.5-27B 上 BC 61.00→70.06、BC-ZH 62.10→74.39、WideSearch 61.10→64.0<br>注意：未见代码或数据链接 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH, WideSearch |
| [FORT-Searcher](https://arxiv.org/abs/2606.12087)<br>RUCAIBox · 2026-06 | 捷径感知难度框架，长尾 Wikidata 根 + 多源证据图，常量模糊为真实区间，强搜索 agent 对抗攻击后修订<br>门禁：针对四类捷径（过度选择性线索、证据共覆盖、可直接搜到、先验可答）；预搜索证据检查；对抗式精炼<br>难度：常量模糊为真实区间；对抗攻击下易解草稿被修订<br>证据：仅 SFT，FORT-Searcher-35B-A3B BC 83.3、BC-ZH 83.6、xbench 87.0、WideSearch 74.1；审计 150 题答案正确率 ≥94%、唯一性 72%→90%<br>注意：数据称将发布，尚未确认 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH, WideSearch |
| [Mind DeepResearch (MindDR)](https://arxiv.org/abs/2604.14518)<br>Li Auto · 2026-04 | 知识图谱子图采样、初始 QA、条件模糊与复杂化、推理有效性过滤四步造多跳题，另合成搜索 RL 与报告 RL 数据<br>证据：约 30B 模型 BC-ZH 45.7、BC 42.8、WideSearch 46.5、xbench 75.0<br>注意：另建 500 题中文真实用户查询的 MindDR Bench（来自内部产品交互）；数据未发布 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp-ZH, BrowseComp, WideSearch |
| [Marco DeepResearch](https://arxiv.org/abs/2603.28376)<br>Alibaba · 2026-03 | 在图式与 agent 式 QA 合成中加入验证以控难度并保证答案唯一正确，并向轨迹注入验证模式<br>门禁：答案唯一性与正确性验证<br>证据：在 BC 与 BC-ZH 上胜 8B 级 agent<br>注意：笔记未注明开放状态 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH |
| [WebLeaper](https://arxiv.org/abs/2510.24697)<br>Tongyi · 2025-10 | 在精选 Wikipedia 表上做树状信息检索，Basic/Union/Reverse-Union 变体提升实体密度，留准确且高效的轨迹<br>门禁：同时满足准确与高效的轨迹才保留<br>难度：Basic/Union/Reverse-Union 变体控制实体密度<br>证据：BrowseComp、GAIA、xbench、WideSearch、Seal-0 均提升<br>注意：笔记未注明开放状态 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | WideSearch, BrowseComp<br>原对标（已归档）：GAIA |
| [WebExplorer](https://arxiv.org/abs/2509.06501)<br>2025-09 | 基于模型的探索 + 由长到短的迭代查询演化<br>证据：WebExplorer-8B 在 BrowseComp-en/zh 上胜 WebSailor-72B，WebWalkerQA 与 FRAMES 上为 100B 以下最佳<br>注意：数据发布未确认 | 可验证题库 · 种子演化 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH |
| [InfoAgent](https://arxiv.org/abs/2509.25189)<br>Southeast University, Microsoft Research Asia · 2025-09 | 构建实体树，做子树采样与实体模糊化系统提难，配自托管搜索基础设施减少对商用搜索 API 的依赖<br>证据：14B 模型 BC 15.3、BC-ZH 29.2、xbench 40.4，训练数据全为英文<br>注意：未见数据或代码发布 | 可验证题库 · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp, BrowseComp-ZH |
| [SEF (Self-Reported Entity Familiarity) gating](https://arxiv.org/abs/2610.16251)<br>2026-10 | 实体入图前询问教师是否认识，提升相对教师的难度；证据验证变体 EVF 预测难度更准<br>难度：教师熟悉度门控（EVF 预测难度 AUC 0.60–0.70）<br>证据：5,411 条复用 + 2,200 条新轨迹使 Qwen3.8-27B BrowseComp 子集 44.10%→66.41%<br>注意：笔记未注明开放状态 | 框架 / 格式 · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp |
| [LongCat-DeepResearch](https://arxiv.org/abs/2609.36071)<br>Meituan · 2026-09 | 多 agent 工作流同时构造研究任务与轨迹，用于中训练与后训练<br>证据：ResearchRubrics 79.83<br>注意：闭源，数据未发布；判分方式笔记未详述 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | ResearchRubrics |
| [SearchMaster](https://arxiv.org/abs/2608.01822)<br>JD Future Academy · 2026-08 | 单一策略在本地搜索环境中自出题、自解、自验证；证据链生成器防伪多跳，按搜索深度定难度，惩罚过度开页<br>难度：以成功 rollout 的搜索深度而非成功率评估难度<br>证据：Qwen3.5-27B BC-Plus 54.46→72.29，六基准平均 51.25→62.54<br>注意：仓库目前只有 README 和补充 PDF，代码与数据标为计划发布；证据为 BrowseComp-Plus 而非原版 BC | 程序化生成器 · LLM 合成 · 答案匹配 | 仅论文 | BrowseComp |
| [LoHoSearch](https://arxiv.org/abs/2606.12837)<br>2026-06 | 基于 700 万+ Wikipedia 实体 KG，挑选搜索空间大的关系组装结构复杂问题，KG 验证答案唯一后人工复核<br>规模：544 题；最佳模型 34.74%<br>门禁：KG 验证唯一答案 + 人工核验<br>难度：关系搜索空间大小与问题结构复杂度<br>注意：笔记未注明开放状态；BrowseComp 已饱和（头部模型 90%+）为作者主张 | 评测集 · 逆向合成 · 答案匹配 | 仅论文 | BrowseComp |
| [DeepRubric](https://arxiv.org/abs/2606.17029)<br>2026-06 | 由种子主题在 Wikipedia/OpenScholar 上递归建证据树，叶节点作原子评测目标，同时合成查询与 rubric<br>规模：9K 查询–rubric 对（扩到 18K 进一步提升）<br>证据：达到可比效果所需 RL GPU 时约为 DR Tulu-8B 的 1/13<br>注意：笔记未注明开放状态 | 可验证题库 · 逆向合成 · rubric / LLM 评审 | 仅论文 | ResearchRubrics |
| [WideSeek-R1](https://arxiv.org/abs/2602.04634)<br>2026-02 | 全自动管线生成 schema 约束、表格化标准输出的广域检索任务，配主-子 agent MARL<br>规模：2 万条广域信息检索任务<br>证据：4B 模型 WideSearch item-F1 40.0%，与 DeepSeek-R1-671B 单 agent 相当<br>注意：数据发布未确认 | 可验证题库 · LLM 合成 · 答案匹配 | 仅论文 | WideSearch |
| [Step-DeepResearch](https://arxiv.org/abs/2512.20491)<br>StepFun · 2025-12 | 按原子能力合成数据：逆向工程造规划数据，图谱与多文档合成深搜题并做难度过滤，配清单式判分<br>证据：Step-DeepResearch（32B）ResearchRubrics 61.4%；后续 Step 3.5 Flash 65.27（仓库 README）<br>注意：GitHub 仓库只含 agent 推理框架，未见训练数据或合成代码；另建中文 ADR-Bench | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | ResearchRubrics |
| [ProgSearch](https://arxiv.org/abs/2510.13913)<br>Salesforce AI Research · 2025-10 | 逐步加大问题复杂度直到前沿基线 web agent 失败为止，基线 agent 兼任多个角色控制难度与质量<br>难度：递增复杂度直到基线 agent 失败<br>证据：Qwen3-8B GAIA 30.5→41.2、BC 1.2→5.2，同一训练配方下胜 TaskCraft、ASearcher 数据<br>注意：未见数据或代码链接 | 可验证题库 · 种子演化 · 答案匹配 | 仅论文 | BrowseComp<br>原对标（已归档）：GAIA |
| [VERITAS](https://arxiv.org/abs/2606.22783)<br>Jinan University, Tencent Youtu Lab · 2026-06 | 加入哈希类不可优化约束，把检索变为可验证的穷举遍历任务，可无限生成实例且金标完备、难度可控<br>难度：精确控制搜索空间规模<br>注意：ACL 2026；作者称可作训练数据生成器但未报告训练结果；针对穷举型检索，与 WideSearch / DeepSearchQA 属同类能力 | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | — |
| [REDSearcher](https://arxiv.org/abs/2602.14234)<br>2026-02 | 把任务合成视为双约束优化，以图拓扑与证据分散度控制难度，配工具增强查询、中训练与本地模拟环境<br>规模：承诺发布 1 万条文本轨迹、5K 多模态轨迹、1K RL 查询<br>难度：图拓扑与证据分散度<br>证据：FORT 评为最强开源数据集基线<br>注意：仅承诺发布 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | — |
| [WideSeek / WideSeekBench](https://arxiv.org/abs/2602.02636)<br>2026-02 | 多阶段管线控制信息量、逻辑约束与领域，批量 SPARQL 填表（未核实）<br>难度：信息量、逻辑约束、领域<br>注意：SPARQL 细节来自搜索摘要（未核实）；笔记未注明开放状态；未报告 WANDR/DeepSearchQA 增益 | 可验证题库 · 程序化 · 答案匹配 | 仅论文 | — |
| [SearchGym](https://arxiv.org/abs/2601.14615)<br>HKUST, HKU, CUHK · 2026-01 | 先生成可验证知识图谱再生成对齐的文档语料，保证每题事实可解，用于低成本搜索 RL 与课程训练<br>规模：约 3,600 篇合成文档 + 4.1 万 QA（总成本约 50 美元），含 642 题 SearchGymBench<br>难度：Simple / Parallel / Combo 三类题型课程，1–12 跳<br>证据：Qwen2.5-7B 较 ASearcher 在 GAIA 上 +3.89、xbench +17.00<br>注意：未见代码或数据链接 | 可执行环境 · LLM 合成 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：GAIA |
| [SAGE](https://arxiv.org/abs/2601.18202)<br>NYU, Google Cloud AI Research · 2026-01 | 生成器提出 QA，搜索 agent 试解并回传执行反馈，多轮改写直到题目达到目标搜索步数<br>难度：目标搜索步数（3–7 跳）<br>证据：摘要称在常用深搜基准上最高 23% 相对提升；7B 在 Musique / FRAMES 上胜 NQ+HotpotQA 训练<br>注意：固定语料训练，推理时可换 Google Search；未见数据发布 | 可验证题库 · LLM 合成 · 答案匹配 | 仅论文 | — |
| [WebAggregator](https://arxiv.org/abs/2510.14438)<br>2025-10 | Proactive Explorer 收集互联知识，组合逻辑提议器按 12+ 条组合准则构造可验证 QA<br>规模：5 万网站上的 1 万条可验证 QA + WebAggregatorQA 测试集<br>证据：32B 模型在 GAIA、WebWalkerQA、xbench 上超 GPT-4.1、比肩 Claude-3.7-Sonnet<br>注意：笔记未注明开放状态 | 可验证题库 · 逆向合成 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：GAIA |
| [Fathom-DeepResearch / DuetQA](https://arxiv.org/abs/2509.24107)<br>2025-09 | 多 agent 自博弈生成 QA，强制依赖网页搜索并落地于异质来源<br>规模：5K QA<br>门禁：严格网页搜索依赖与异质来源落地<br>注意：笔记未注明开放状态 | 可验证题库 · LLM 合成 · 答案匹配 | 仅论文 | — |
| [WebSailor / WebSailor-V2](https://arxiv.org/abs/2507.02592)<br>Tongyi · 2025-07 | 以模糊 Wikidata 实体为种子，结构化采样 + 信息模糊化构造高不确定性任务，配 DUPO RL<br>注意：笔记未注明开放状态与规模 | 可验证题库 · 逆向合成 · 答案匹配 | 仅论文 | — |

缺口（无对应管线的 benchmark）：WANDR

### 通用智能体偏好 · General Agent Preference

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [EnvCraft (ClawForge)](https://arxiv.org/abs/2609.05576)<br>Harbin Institute of Technology · 2026-09 | 环境合成引擎构建沙箱隔离工作区（状态+工具+文档），拓扑感知数据引擎按工具依赖图采样生成连贯多轮任务<br>规模：139 个交互环境、19,777 个任务<br>门禁：静态 AST 分析加运行期双阶段审计；代码检查判分<br>证据：Qwen3/3.5 8B–32B RL 后 Claw 式基准最高 +11.9%、通用工具基准最高 +8.0%，推理 token 成本下降<br>注意：GitHub README 项目名为 ClawForge，与论文名不一致；org 依通讯作者邮箱推定 | 可执行环境 · LLM 合成 · 执行测试 | 数据+代码 | — |
| [ClawEnvKit / Auto-ClawEval](https://arxiv.org/abs/2604.18543)<br>2026-04 | 从自然语言描述按需生成 Claw 式 agent 环境：解析器抽参数，生成器产出任务规格、工具接口与评分配置，校验器查一致性<br>规模：Auto-ClawEval 1,040 个环境、24 类<br>门禁：校验器检查可行性、多样性、结构有效性与内部一致性<br>证据：一致性与清晰度达到或超过人工环境，成本低约 13,800 倍；评测覆盖 4 个模型家族、8 种 harness<br>注意：主要用于评测；按需生成训练环境为作者主张，未报告训练增益 | 程序化生成器 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | — |
| [Plan-RewardBench](https://arxiv.org/abs/2604.08178)<br>Nanjing University, AMAP (Alibaba Group) · 2026-04 | 工具使用场景的轨迹级偏好基准：多模型自然 rollout 作正例，规则扰动与最小编辑 LLM 扰动构造易混淆难负例<br>规模：四类任务族（安全拒绝、工具无关/不可用、复杂规划、错误恢复）<br>门禁：正例经验证；难负例由规则扰动与最小编辑扰动生成<br>证据：生成式、判别式与 LLM-as-Judge 三类评估器均吃力，长轨迹上明显退化；ACL 2026 主会<br>注意：是奖励模型评测集而非 Agent Arena 式真实会话；作者称可作为构造 agentic 偏好数据的蓝图；数据 CC BY 4.0 | 评测集 · LLM 合成 · 偏好对战 | 数据+代码 | — |
| [Search Arena](https://arxiv.org/abs/2506.05334)<br>LMArena · 2025-06 | 搜索增强 LLM 的多轮成对交互与用户投票，含完整系统轨迹<br>规模：2.4 万+ 成对多轮交互、约 1.2 万投票 | 评测集 · 人工编写 · 偏好对战 | 仅数据 | Agent Arena |
| [Gorilla Agent Arena](https://gorilla.cs.berkeley.edu/blogs/14_agent_arena.html)<br>UC Berkeley Gorilla · 2024 | 用户提任务，GPT-4o 路由选两个 agent（LLM + 框架 + 工具）对战投票，扩展 Bradley-Terry 对子组件排名<br>规模：2,000 场成对对战（agent_ratings_V0.json）<br>注意：未注明许可 | 评测集 · 人工编写 · 偏好对战 | 仅数据 | Agent Arena |
| [Qwen-AgentWorld](https://arxiv.org/abs/2606.24597)<br>Qwen Team, Alibaba · 2026-06 | 用 1000 万+ 条 7 个领域真实环境交互轨迹经 CPT/SFT/RL 训练语言世界模型，作为可控环境模拟器供 agentic RL<br>规模：训练用 1000 万+ 条交互轨迹，7 个领域；发布 35B-A3B 模型与 AgentWorldBench<br>证据：作为解耦环境模拟器支撑数千个环境的 agentic RL，增益超过仅用真实环境训练；世界模型训练作热身提升 7 个 agentic 基准<br>注意：只发布 35B-A3B 权重与评测集 AgentWorldBench（Apache 2.0），训练轨迹与 397B 模型未发布 | 框架 / 格式 · 真实挖掘 · 仿真 | 仅数据 | — |
| [ClawGym](https://arxiv.org/abs/2604.26904)<br>Renmin University of China (Gaoling School of AI), IQuest Research, Beihang University · 2026-04 | 面向 Claw 式个人 agent：由 persona 意图与 skill 操作合成任务，配真实感 mock 工作区与代码+rubric 混合校验<br>规模：ClawGym-SynData 13.5K 过滤后任务；ClawGym-Bench 200 题<br>门禁：代码校验与 rubric 校验混合；校验质量评估与可解性检查；基准经自动过滤和人机复核<br>证据：任务与轨迹被 RES、HarnessBandit、ClawLoop 等后续工作用于训练或评测<br>注意：HF 已见 ClawGym-Task 与 ClawGym-Trajectory，未标许可证；未对 Agent Arena 报告结果 | 可执行环境 · LLM 合成 · 执行测试 | 仅数据 | — |
| [Interaction-as-a-Judge](https://arxiv.org/abs/2610.17895)<br>2026-10 | Web 应用成对人类偏好 + CUA agent 交互轨迹，让 CUA 实际操作应用来预测人类偏好<br>规模：6,858 对应用偏好 + CUA 轨迹；222 个带人工验证需求标签的应用<br>证据：CUA 交互使人类偏好预测准确率 65.6%→69.1%<br>注意：公开发布 6,390 对的说法仅见搜索摘要（未核实） | 评测集 · 人工编写 · 偏好对战 | 仅论文 | Agent Arena, Code Arena (WebDev) |
| [Recursive Environment Scaling (RES)](https://arxiv.org/abs/2610.16397)<br>2026-10 | 保持任务目标不变，proposer 递归改变信息获取、资源关系与执行依赖，经执行校验后跨轮继承，用于加难评测并采训练轨迹<br>难度：递归继承轮数与依赖组合<br>证据：Claw-Eval-Live 上 6 个模型成功率降 57.14–77.14 pp；等量轨迹 SFT 在 9 组模型-基准比较中均胜原轨迹 7.00–14.61 pp<br>注意：代码仓库仅占位"to be released"；种子任务来自 ClawGym 等现有基准 | 可执行环境 · 种子演化 · 执行测试 | 仅论文 | — |

缺口（无对应管线的 benchmark）：Claw-Eval, AgencyBench

## 知识工作与专业领域 · Knowledge Work & Professional Domains

产出可交付的专业成果（报告、表格、法律/金融/医疗判断），按经济价值或行业专家标准评分。2026 年各家增长最快的一类。

### 综合知识工作 · General Knowledge Work

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [APEX-Agents + Archipelago](https://arxiv.org/html/2601.14242v3)<br>Mercor · 2026-01 | 资深专家在模拟 5–10 天项目中搭建含文件与应用的“世界”，写任务、二值 rubric 与金标输出<br>规模：33 个世界 480 个任务（银行 10、咨询 11、法律 12），平均每世界约 166 个文件、9 个应用 63 个工具<br>门禁：针对前沿 agent 对抗测试；独立专家重做 20% 任务，10% 有小问题并全集修正<br>证据：评审 Gemini 3 Flash 在 747 条人工标注标准上准确率 98.5%<br>注意：标为 CC-BY，但 HF 卡称禁止用于训练/微调（搜索摘要所见），二者冲突；Archipelago 开源（Docker 沙盒、MCP 网关、快照 diff 判分） | 可执行环境 · 人工编写 · rubric / LLM 评审 | 数据+代码 | APEX-Agents, BankerToolBench, Harvey Legal Agent Benchmark (LAB) |
| [JobBench](https://arxiv.org/html/2605.26329)<br>UC Santa Barbara 牵头的多机构团队 · 2026-05 | 按委托意愿与工资暴露选职业职责，专家写任务草图，AI 扩展为工作区文件与 rubric 链，三道质量门<br>规模：130 个任务（35 个职业），502 个文件（17 种格式），4,631 条二值标准<br>门禁：审计 agent 查一致性与 rubric 正确性；标注员润色并剪枝弱 rubric；多 agent 求解试验通过标准并集覆盖 >90% 才保留（71% 通过）<br>难度：Easy（仅本地文件）/ Main（冲突来源、联网搜索、更多交付物）两档<br>证据：最佳模型 Claude Opus 4.7 + Claude Code 仅 45.9%<br>注意：未声明数据许可；主集文件 51.7% 为真实公开记录，其余为合成 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | JobBench, GDPval |
| [Synthetic Computers at Scale](https://arxiv.org/abs/2604.28181)<br>Microsoft · 2026-04 | 合成带真实目录层级与文档/表格/幻灯片的用户电脑，agent 写月度目标并扮演用户与模拟同事协作<br>规模：构建 1,000 台电脑，发布 98 台（48 macOS + 50 Windows），文件包 1.4 GB；每次运行 >8 小时、平均 >2,000 轮<br>证据：摘要称域内外显著提升，但未给 benchmark 数字<br>注意：笔记未描述判分方式，verifier 为暂定；二手列表称发布 100 台，HF 卡为 98 台 | 可执行环境 · LLM 合成 · rubric / LLM 评审 | 仅数据 | AA-Briefcase, GDPval |
| [Workspace-Bench 1.0](https://arxiv.org/abs/2605.03596)<br>2026-05 | 5 类职员画像的大规模工作区文件库评测集，每个任务带文件依赖图与 rubric<br>规模：74 种文件类型、20,476 个文件（最多 20 GB），388 个任务、7,399 条 rubric；Lite 版 100 任务<br>证据：最佳 agent 约 60%，人类 80.7%<br>注意：MIT、HF 发布与中文版信息仅来自二手列表（未核实），摘要页无链接；笔记未描述构建来源，source 为暂定 | 评测集 · 人工编写 · rubric / LLM 评审 | 仅数据 | AA-Briefcase |
| [WorkGenesis](https://arxiv.org/html/2609.39325v1)<br>Shanghai Jiao Tong University & Endless Frontier · 2026-09 | 按 O*NET 职业手册检索真实锚文档，合成附件、工作请求与加权 rubric，执行引导修订<br>规模：65 个 O*NET 职业，2 万任务单元 + 2 万条 GLM-5.2 轨迹；平均每任务 42.10 条 rubric；约 $0.77/任务<br>门禁：独立执行器产出参考交付物，LLM 逐条打分并把失分归因于 agent/rubric/任务，修订三轮仍失败即丢弃；单元缺陷 1.66/0.92 降至 0<br>证据：Fx-Work-35B GDPvalAA-v2 Elo 1053→1352，APEX-Agents 13.4→25.2，JobBench Main 14.99→25.19<br>注意：仅发布模型（HF endless-frontier/Fx-Work），论文无数据/代码链接与许可；摘要称超越前沿模型，表中仅胜 DeepSeek-V4 预览版；增益由 LLM 评审给出，非人工评分；无难度控制机制 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | GDPval, APEX-Agents, JobBench, AA-Briefcase |
| [WorkFactory](https://arxiv.org/abs/2610.37161)<br>IQuestLab · 2026-10 | 由职业/技能/交付物意图建语义工作流图，实例化可执行工作区，对抗式探针执行修补后产出教师轨迹<br>规模：112,686 个任务，612 个职业、23 个职业大类，平均每任务 4.15 个参考文件<br>门禁：干净探针执行找出缺失或矛盾信息并修补，保持原始意图<br>证据：WorkPilot-35B-A3B GDPval-AA v2.1 Elo 879→1565（本地校准估计）<br>注意：GitHub 仓库标 Apache-2.0，但 README 数据链接为占位符、未见管线代码；无 rubric/判分阶段，verifier 指探针执行，仅 SFT；README 称 JobBench 等有提升但无数字 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | GDPval, JobBench |
| [OdysseyBench + HomerAgents](https://arxiv.org/abs/2508.09124)<br>Microsoft · 2025-08 | HomerAgents 多 agent 经环境探索、任务生成、对话合成，构造跨 Office/邮件/日历的长历史取证任务<br>规模：300 个 OdysseyBench+ 任务（真实用例）+ 302 个 OdysseyBench-Neo 任务（合成）<br>注意：作者称发布 OdysseyBench 与 HomerAgents，但未见仓库链接（未核实）；笔记未描述判分方式，verifier 为暂定 | 评测集 · LLM 合成 · rubric / LLM 评审 | 仅论文 | GDPval, AA-Briefcase |
| [Agent-R²](https://arxiv.org/abs/2611.08219)<br>2026-11 | 由真实职业种子、语料中挖掘的工作流证据与网页真实文件抽取工作流，配交付物级 rubric，SFT 后 rubric RL<br>规模：1 万候选过滤为 4 千实例<br>证据：4B 模型 GDPval 51.0%（Qwen3-235B-A22B-Thinking-2507 为 48.0%），OfficeQA 14.8% vs 13.8%<br>注意：无代码、数据或模型链接 | 可验证题库 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | GDPval |
| [WorkBorne](https://arxiv.org/abs/2610.14915)<br>2026-10 | 以“产物转换”为单元：迭代网页检索收集产物语料，发现产物间起止转换并实例化为有据任务<br>规模：1,061 个语料库，7,882 个环境，15,485 条轨迹（53.6% 超过 30 轮）<br>证据：Terminal-Bench 2.1 43.1%→61.8%，ClawEval General 75.0→80.2；优于 TMax、RST、Terminal-Universe 合成基线<br>注意：无发布声明；笔记未描述判分方式，verifier 为暂定；Q1 要点称其在 GDPval-AA/APEX/JobBench 有增益，但条目只给出 Terminal-Bench 与 ClawEval 数字 | 轨迹 / SFT · 逆向合成 · 终态检查 | 仅论文 | Terminal-Bench |
| [MiniMax-M2 Agentic Cowork (office tasks)](https://arxiv.org/html/2605.26494)<br>MiniMax · 2026-05 | 以 GDPval 种子任务为锚，按职业与地区/文化子变体自合成，配结构化交付规格与多轴 rubric<br>门禁：rubric 覆盖正负向行为、关键错误、地区适配与深度；剔除编造数据的轨迹<br>难度：每个任务有多个不同具体度的查询版本<br>证据：MiniMax-M2 报告 GDPval-AA 50.0<br>注意：闭源，未给数据与规模；M4 报告（2026-12）因 PDF 超限未读 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 仅论文 | GDPval |
| [EnterpriseClawBench](https://arxiv.org/abs/2606.23654)<br>2026-06 | 从专有企业会话挖掘任务，恢复环境夹具、改写提示，配硬规则与语义 rubric<br>规模：852 个任务<br>注意：数据不公开，仅发布协议与一个脱敏样例 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |

缺口（无对应管线的 benchmark）：Agents' Last Exam, Remote Labor Index (RLI), GDPx, LifeVal, FrontierCowork, TheAgentCompany

### 业务流程自动化 · Business Workflow Automation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [EnterpriseLab + EnterpriseBench](https://arxiv.org/abs/2603.21630)<br>Fujitsu Research · 2026-03 | 以 MCP 暴露的企业应用集 EnterpriseArena，从环境 schema 自动合成轨迹并集成训练<br>规模：EnterpriseArena 15 个应用、140+ 工具（IT、HR、销售、工程）；EnterpriseBench 500 任务<br>证据：8B 模型在其工作流上追平 GPT-4o、成本低 8–10 倍，EnterpriseBench 与 CRMArena 约 +10%<br>注意：摘要页无代码链接；GitHub ast-fri/EnterpriseLab 与 EnterpriseBench MIT 许可仅来自二手列表（未核实）；笔记未描述判分方式，verifier 为暂定 | 可执行环境 · LLM 合成 · 终态检查 | 数据+代码 | AutomationBench |
| [CRMArena / CRMArena-Pro](https://arxiv.org/abs/2505.18878)<br>Salesforce · 2025-05 | 基于合成 B2B/B2C Salesforce 组织的 CRM 环境，专家校验任务覆盖销售、服务与 CPQ，含多轮人设交互<br>规模：19 类专家校验任务；B2B 与 B2C 两套 schema，附带凭证的在线沙盒组织<br>证据：最佳 agent 单轮约 58%、多轮约 35%<br>注意：CC BY-NC 4.0，仅限研究用途；合成 CRM 数据的生成流程未核实；笔记未描述判分方式，verifier 为暂定 | 可执行环境 · LLM 合成 · 答案匹配 | 数据+代码 | — |

### 办公文档与表格 · Office Documents & Spreadsheets

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Spreadsheet-RL](https://arxiv.org/html/2605.22642v1)<br>Chi et al. · 2026-05 | 从 ExcelForum 帖子挖出输入/目标工作簿对与指令，配真实 Excel 重算的异步奖励服务与 verl 训练框架<br>规模：存档 11,006 个任务，训练任务 5,925 个；测试含 SpreadsheetBench 2,722、Verified 400、Domain-Spreadsheet 1,662 等；来源 18,855 帖 / 32,691 附件（未核实）<br>门禁：agent 与规则过滤；编辑后工作簿在 Windows 真实 Excel 重算，与 oracle 答案区域比对<br>证据：Qwen3-4B-Thinking SpreadsheetBench Pass@1 12.0→23.4，8B 15.9→22.3；SheetAlign 复用其任务达 32.8%<br>注意：奖励依赖 Windows 上授权 Excel；训练任务数论文另处写 5,928；CC BY-SA 4.0 须相同方式共享 | 可执行环境 · 真实挖掘 · 答案匹配 | 数据+代码 | SpreadsheetBench, AA-AnalystAgent, EMB (Excel Modeling Benchmark) |
| [CoworkEnv](https://arxiv.org/abs/2610.24960)<br>HKUST KnowComp 等 · 2026-10 | 按能力覆盖合成 12 个服务的 Harbor 协作环境，任务为（指令、初始状态、动作、判分）四元组，同一 runtime 同时供 SFT 示范收集与在线 RL | 可执行环境 · LLM 合成 · 终态检查 | 仅代码 | — |
| [OfficeQA Pro / OfficeQA Pro V2 (asynth)](https://arxiv.org/abs/2603.08655)<br>Databricks · 2026-03 | V2 用内部 asynth：以时间段、分析方法、文档数、主题为种子，agent 检索财政公报语料写带推理链的问题<br>规模：V2 共 90 题，约 1,400 份 PDF、约 12 万页（1793–2024）；原 OfficeQA 基于 89,000 页财政公报人工构建；OfficeQA Pro 133 题（未核实）<br>门禁：自动门控查来源忠实、相关、多样与可答性；独立求解 agent + 验证 agent 复核轨迹；人工对照前沿模型解审核；剔除仅凭参数知识或网页可答的题<br>难度：种子元组隐式控制难度，平均每题 6.7 份文档，74.4% 需至少 4 个来源<br>证据：Claude Code 与 Codex 基线平均 26.0%，最佳团队 63.3%<br>注意：解析语料与评测代码公开，问题 CSV 需申请，asynth 库未发布；未声明许可；笔记认为也可能适用于 GDP.pdf（该叶子未识别） | 评测集 · LLM 合成 · 答案匹配 | 需申请 | OfficeQA Pro |
| [MiniMax-M2 Agentic Cowork (spreadsheets)](https://arxiv.org/html/2605.26494)<br>MiniMax · 2026-05 | 工作簿游走：对种子工作簿施加原子操作，中间态作新种子，逆向推导任务；外部引擎重算后值级匹配<br>难度：游走长度（笔记推断）<br>注意：闭源，未给数据与规模；与 Spreadsheet-RL 开源奖励服务组合可得开源难度可控表格任务，属笔记推断 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | SpreadsheetBench |
| [MiniMax-M2 Agentic Cowork (slides)](https://arxiv.org/html/2605.26494)<br>MiniMax · 2026-05 | 由商业文档生成或编辑真实演示文稿得幻灯片任务，验收结合执行、agent 评判、规则版式检查与视觉评分<br>注意：闭源，未给数据与规模；笔记称幻灯片/文档交付物训练数据目前只有此闭源配方 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅论文 | — |
| [KARL](https://arxiv.org/abs/2603.05218)<br>Databricks · 2026-03 | 面向企业搜索 RL 的 agentic 合成管线，迭代自举生成数据，覆盖 KARLBench 六种场景<br>注意：未声明发布；笔记未给规模与判分方式，verifier 为暂定 | 可验证题库 · LLM 合成 · 答案匹配 | 仅论文 | — |

缺口（无对应管线的 benchmark）：GDP.pdf, EvoCowork, OmegaUse-OfficeVal

### 数据分析与表格 · Data Analysis & Tables

暂无收录的管线。

缺口（无对应管线的 benchmark）：DAComp, DABstep, TableAgent-Bench, TSRBench

### 金融 · Finance

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [BlueFin](https://arxiv.org/abs/2605.30907)<br>2026-05 | 金融工作簿评测集，覆盖合成、操作与理解任务，配专家校验 rubric 与按共识校准的 LM 评审 agent<br>规模：131 个任务，3,225 条专家校验 rubric 标准<br>门禁：LM 评审 agent 对专家共识 α=0.826、macro-F1 0.839<br>证据：最强模型平均 <50%，“动态正确性”最弱<br>注意：CC BY-NC-SA 4.0 非商用；数据集与开源 harness 为论文声明，笔记未给链接 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | EMB (Excel Modeling Benchmark), AA-AnalystAgent, Frontier Finance |
| [BankerToolBench](https://arxiv.org/abs/2604.11304)<br>Handshake AI · 2026-04 | 502 名投行人士构建数据室任务，附 690 家公司 EDGAR 库、行情平台与开源判分器 Gandalf<br>规模：100 个任务（人工平均约 5 小时、最长 21 小时），每任务约 150 条加权标准（1/3/5/10）；交付物为 Excel 模型、PPT 与 PDF/Word 备忘录<br>门禁：v1.1 加专家校验层；v1.2 须全部权重 10 标准通过才算通过<br>证据：9 个模型中最佳 GPT-5.4 仍近半标准失败，银行家评 0% 可直接交付客户（未核实）<br>注意：NeurIPS 幻灯片称 3100 任务，与论文 100 不一致；以 Harbor 格式打包 | 可执行环境 · 人工编写 · rubric / LLM 评审 | 数据+代码 | BankerToolBench, EMB (Excel Modeling Benchmark), APEX-Agents |
| [ProfBench](https://arxiv.org/abs/2510.18941)<br>NVIDIA · 2025-10 | 物理/化学博士与金融/咨询 MBA 逐条评分的专家 rubric 评测，兼作 LLM 评审校准数据<br>规模：7,000+ 条响应–标准对<br>证据：自研 LLM 评审降本 2–3 个数量级并缓解自增强偏差；GPT-5-high 仅 65.9%<br>注意：摘要页未注明许可 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | — |
| [FinMathBench](https://doi.org/10.1609/aaai.v40i37.40358)<br>蚂蚁集团 · 2026 | 148 个种子公式，参数随机化、Mask-for-Solve 反向遮蔽与树状 DAG 组合生成零误差金融数学题 | 程序化生成器 · 程序化 · 答案匹配 | 仅代码 | — |
| [GAUGE (One Analyst Is Not Ground Truth)](https://arxiv.org/abs/2607.24889)<br>2026-07 | 以专业估值为参照，用机械检查、rubric 判断与专业实践区间规则给财务模型评分<br>规模：1,001 份专业估值，922 家公司，覆盖全部 25 个 GICS 行业组<br>门禁：专业程度排序、留出专业值与 LM 评审鲁棒性三项验证<br>证据：同公司分析师模型互评中位分仅 0.33，说明单参考评分不可靠<br>注意：声称“已公开发布”但暂无链接 | 评测集 · 人工编写 · rubric / LLM 评审 | 仅论文 | EMB (Excel Modeling Benchmark), Frontier Finance |
| [Mint-Agent](https://arxiv.org/abs/2608.16386)<br>2026-08 | 从真实金融数据源构建原子能力任务与长程 agentic 任务的数据引擎，SFT、OPD、RLVR 后合并模型<br>证据：FinanceAgentBench v1.1 76.00%，RFC-Bench 98.33%，FinSearchComp T2 69.86%<br>注意：无数据或代码链接；笔记未描述判分方式，verifier 按 RLVR 暂定 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅论文 | Finance Agent |
| [MiniMax-M2 Agentic Cowork (evidence-driven finance)](https://arxiv.org/html/2605.26494)<br>MiniMax · 2026-05 | 证据驱动金融合成：先运行真实工具，再从执行轨迹逆向推导任务，答案由工具输出确定<br>注意：闭源，未给数据与规模；用于 Finance Agent 类任务再生成属笔记推断 | 轨迹 / SFT · 逆向合成 · 答案匹配 | 仅论文 | Finance Agent |

缺口（无对应管线的 benchmark）：Tax Agent Bench, CorpFin, Vals Finance Index, Finch (FinWorkBench), BizFinBench

### 法律 · Legal

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Harvey LAB (Legal Agent Benchmark)](https://harvey.ai/blog/introducing-harveys-legal-agent-benchmark)<br>Harvey · 2026-05 | 把真实客户案件拆成助理律师级任务，每题为封闭案卷 + 指令 + 所需工作成果，内部文档与场景生成管线扩量<br>规模：上线 1,250 任务、75k+ 标准；仓库现为 2,010 任务，覆盖 24 个执业领域及合同<br>门禁：原子 pass/fail 标准绑定交付文件，全部通过才算完成；无正式 rubric 校验，邀请社区审计<br>难度：植入问题的数量与隐蔽度（笔记推断；示例任务植入 9 个问题、57 条标准）<br>证据：NVIDIA NeMo Gym 以 v0.2.0（2,010 任务）收录<br>注意：MIT，仓库未说明训练用途；场景生成脚本是否在公开仓库未确认；Mercor 列 1,749 任务、100k+ 标准，与仓库不一致；任务选择反映 Harvey 自身对优质法律工作的看法 | 可执行环境 · 人工编写 · rubric / LLM 评审 | 数据+代码 | Harvey Legal Agent Benchmark (LAB), Legal Research Bench, APEX-Agents |
| [CLERC](https://arxiv.org/pdf/2406.17186)<br>2024-06 | 开源管线，把 Caselaw Access Project 判例转成法律检索与 RAG 分析数据，兼用于训练与评测<br>注意：信息仅来自搜索摘要（未核实）；数据许可未确认；笔记未描述判分方式，verifier 为暂定 | 评测集 · 真实挖掘 · 答案匹配 | 仅代码 | Legal Research Bench |
| [LEGIT (Legal Issue Trees)](https://arxiv.org/abs/2512.01020)<br>2025-11 | 把法院判决转成双方论点与法院结论的层级议题树，用作议题覆盖与正确性的 rubric<br>规模：2.4 万实例，3,697 种案件类型（未核实）<br>门禁：以人工专家标注及与粗粒度 rubric 对比检验可靠性<br>证据：RAG 提升整体推理；rubric RL 提升正确性但降低议题覆盖<br>注意：搜索摘要称已发布代码与数据（未核实），摘要页无链接；管辖区与许可未确认 | 可验证题库 · 真实挖掘 · rubric / LLM 评审 | 仅论文 | PRBench, Legal Research Bench<br>原对标（已归档）：LegalBench |

### 医疗健康 · Health & Medicine

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [HuatuoGPT-3 / OnePO-Medical-20K](https://arxiv.org/abs/2610.05966)<br>FreedomIntelligence (CUHK-SZ) · 2026-10 | 医疗 RL 数据：选择题用精确匹配奖励，开放题按临床标准评分，附开源 8B rubric 奖励模型<br>规模：20,338 个任务（10,191 道选择题 + 10,147 个开放题）<br>门禁：GPT-5 Chat 对照源病例逐条检查 rubric，剔除幻觉或临床不合理标准（未核实）<br>证据：27B HealthBench Total 70.1；OnePO 以 2 万样本比 SFT+RL 高 2.7 分<br>注意：代码 Apache-2.0，数据集许可未声明；开放题来自 PMC-OA 病例报告仅见搜索摘要（未核实），source 据此暂定；HealthBench Professional 71.4/68.3 出处未核实 | 可验证题库 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | HealthBench, MedXpertQA |
| [MedCaseReasoning](https://arxiv.org/abs/2505.11733)<br>Stanford (Zou lab) · 2025-05 | 从开放获取病例报告抽取诊断 QA，并依据临床医生原文推理整理推理陈述<br>规模：14,489 个诊断 QA 病例<br>证据：微调后诊断准确率相对 +29%，推理召回相对 +41% | 可验证题库 · 真实挖掘 · 答案匹配 | 数据+代码 | MedXpertQA, HealthBench |
| [RubricHub](https://arxiv.org/abs/2601.08430)<br>2026-01 | 由粗到细合成 rubric：原则引导、基于回复生成标准，多模型聚合去偏，再做难度演化防饱和<br>规模：约 11 万 query–rubric 对（医疗 27.1%、科学 27.1%、写作 15.9%、对话 9.0%，其余为指令遵循）；写作与医疗平均每题 >30 条标准<br>门禁：多模型（如 GPT-5.1、Gemini 3 Pro）聚合降低单源偏差<br>难度：难度演化，锐化标准以区分优秀与卓越回复<br>证据：Qwen3-14B 经 RuFT+RuRL HealthBench 69.3（GPT-5 为 67.2）；RISE-RL 复用 86,355 条 prompt（未核实）<br>注意：Apache-2.0；规则型 RuRL 判分器“即将发布” | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 数据+代码 | HealthBench |
| [MedXpertQA](https://arxiv.org/abs/2501.18362)<br>Tsinghua C3I · 2025-01 | 专科考试式医学题，经难度过滤与增强提高难度，合成改写降泄漏，多轮专家审核<br>规模：4,460 题，17 个专科、11 个身体系统；含 Text、MM 子集与推理子集<br>门禁：多轮专家审核<br>难度：按模型难度过滤，难度高于 MedQA<br>注意：GitHub 未声明许可 | 评测集 · 种子演化 · 答案匹配 | 仅数据 | MedXpertQA |
| [OpenRubrics (Contrastive Rubric Generation)](https://arxiv.org/abs/2510.07743)<br>2025-10 | 对比偏好与被拒回复推导“硬规则”与“原则”两类 rubric，丢弃不保持偏好标签的噪声 rubric<br>门禁：只保留能保持偏好标签的 rubric<br>证据：Rubric-RM 比同规模奖励模型高 8.4%，增益迁移到指令遵循与生物医学策略基准<br>注意：数据集与奖励模型已发布（v3 说明），规模未见 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 仅数据 | — |
| [Rubrics as Rewards (RaR)](https://arxiv.org/abs/2507.17746)<br>Scale AI · 2025-07 | 以 rubric 作为在线策略 RL 奖励替代 Likert 式 LLM 评审，并配医学与科学 rubric 数据集<br>证据：相对 Likert LLM 评审奖励，HealthBench 相对提升最高 31%，GPQA-Diamond 7%<br>注意：RaR-Medicine-20k、RaR-Science-20k 的 HF 页面返回 401（需申请或已迁移），规模、字段与许可未核实 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 需申请 | HealthBench, GPQA Diamond |
| [InfiMed-ORBIT](https://arxiv.org/abs/2510.15859)<br>2025-10 | 为每个病例生成 rubric 引导医疗对话的增量 RL，无需知识库或微调评审<br>规模：2k 样本<br>证据：Qwen3-4B-Instruct HealthBench-Hard 7.0→27.5<br>注意：发布状态未确认 | 可验证题库 · LLM 合成 · rubric / LLM 评审 | 仅论文 | HealthBench |

缺口（无对应管线的 benchmark）：MentalHealthBench

### 经营模拟 · Business Simulation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [YC-Bench](https://arxiv.org/abs/2604.01212)<br>Collinear AI · 2026-04 | agent 经 CLI 当 AI 创业公司 CEO 1–3 年的 SQLite 离散事件模拟，含合同市场与隐藏对抗客户<br>规模：模拟 1–3 年，4 个合同领域，起始资金 20 万美元，20 轮上下文窗口<br>难度：以 --seed 确定性运行，TOML 预设暴露可调参数；对抗客户占比、截止期、起始资金、上下文预算可作难度旋钮（笔记推断）<br>证据：12 模型 × 3 种子仅 3 个模型稳定超过起始资金；未识别对抗客户导致 47% 破产<br>注意：预设与难度的映射未文档化 | 可执行环境 · 程序化 · 仿真 | 数据+代码 | YC-Bench, Vending-Bench |

## 推理与知识 · Reasoning & Knowledge

跨学科专家级推理、学科知识与抽象推理。经典多选题集多已饱和，2026 年头部区分度主要靠 HLE。

### 专家级综合推理 · Expert Multidisciplinary Reasoning

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [HLE-Verified](https://arxiv.org/html/2602.13964)<br>2026-02 | 逐题审计 HLE 全部 2,500 题，修正错误答案键并标出不确定项，形成验证版<br>规模：641 题原样正确（25.6%）、1,170 题修正（46.8%）、689 题不确定（27.6%）<br>证据：7 个模型在验证版上准确率提升 7–10 分 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | Humanity's Last Exam (HLE) |
| [CritPt](https://arxiv.org/abs/2509.26574)<br>Argonne, UIUC 等 · 2025-09 | 50+ 位物理学家编写未发表的入门级科研题，拆为检查点，答案取机器可验证形式并自动判分<br>规模：v1 71 个挑战 / 190 个检查点；APS 2026 摘要称 75 / 200<br>门禁：题目未发表；答案为抗猜测的机器可验证形式（数值数组、符号表达式、Python 函数）<br>难度：每个完整挑战拆为多个检查点<br>证据：最佳基座模型 5.7%（APS 版 GPT-5 (high) 4.0%）<br>注意：答案键隐藏，远程服务器判分且每 24 小时限 10 次提交；仓库仅 70 道测试题；未声明许可；无生成器 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | CritPt |
| [Humanity's Last Exam (HLE)](https://arxiv.org/html/2501.14249)<br>CAIS, Scale AI · 2025-01 | 专家众包出题，先经多个前沿 LLM 对抗筛选（模型答错才晋级），再经两轮专家审核与公开审查<br>规模：2,500 道公开题 + 私有留出集；7 万+ 次模型尝试，约 1.3 万题进入人工审核；1,178 位作者<br>门禁：前沿 LLM 答错才晋级（选择题需平均低于随机）；两轮研究生级专家按 rubric 审核 + 公开审查期<br>难度：对抗式过滤，任一前沿模型答对即淘汰<br>注意：HLE-Verified 审计仅 25.6% 题目无需修改即正确；FutureHouse 估计约 30% 化学/生物答案可能有误；Epoch AI 评原版为 Flawed | 评测集 · 人工编写 · 答案匹配 | 仅数据 | Humanity's Last Exam (HLE) |
| [NVIDIA task-seeded SDG](https://huggingface.co/blog/nvidia/task-seeded-sdg)<br>NVIDIA · 2026-06 | 以约 70 个 lm-eval-harness 任务训练集为种子，保留能力、替换内容生成新题并补推理，用于预训练/中训<br>规模：约 300 万知识种子（39 任务）+ 约 150 万推理种子（34 任务），覆盖约 700 子任务<br>门禁：schema 校验、去重、任务特定答案校验、多数投票；排除留出测试集<br>证据：Nemotron-3 Nano 续训 100B token，GPQA 30.8→41.9、MMLU-Pro 64.8→66.6<br>注意：数据未公开（许可兼容子集用于 Nemotron Ultra/Super 预训练）；以基准训练集为种子，数据刻意贴合基准形态 | 轨迹 / SFT · 种子演化 · 答案匹配 | 仅论文 | GPQA Diamond, MMLU-Pro |

### 学科知识 · Subject Knowledge

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [MegaScience / TextbookReasoning](https://arxiv.org/abs/2507.16812)<br>SJTU GAIR · 2025-07 | 从 1.2 万本大学教材抽取带参考答案的推理 QA，再按来源消融挑选混合成科学推理训练集<br>规模：TextbookReasoning 约 65 万 QA（7 学科）；MegaScience 混合 125 万条<br>证据：Llama3.1/Qwen2.5/Qwen3 基座训后在 15 个基准上平均超过官方 instruct 版<br>注意：摘要页未写许可，也无分基准数字 | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | GPQA Diamond, MMLU-Pro, SuperGPQA<br>原对标（已归档）：C-Eval / CMMLU |
| [WebInstruct-verified / General-Reasoner](https://huggingface.co/datasets/TIGER-Lab/WebInstruct-verified)<br>TIGER-Lab · 2025-05 | 回溯 WebInstruct 来源网页重爬，留有人写答案且可验证短答案的题，再按 8 次采样通过率筛选<br>规模：约 22.9 万训练 + 约 1K 测试（另约 23.2 万旧版行）；16 类学科、5 级难度（初中至博士）、11 种答案类型<br>门禁：丢弃无人写答案的页面；Gemini-1.5-Pro 只保留可验证短答案题<br>难度：Gemini-2.0-Flash 出 8 个候选，0/8 视为歧义剔除、8/8 视为过易剔除 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | MMLU-Pro, SuperGPQA, GPQA Diamond |
| [SuperGPQA](https://arxiv.org/abs/2502.14739)<br>M-A-P, ByteDance · 2025-02 | 80+ 位专家覆盖 285 个研究生学科出题，经人机协同过滤（依据 LLM 作答与专家反馈修订）<br>规模：285 个学科；26,529 题、每题 10 个选项（未核实）<br>门禁：人机协同过滤，依据 LLM 作答与专家反馈修订题目<br>证据：DeepSeek-R1 最高 61.82%<br>注意：arXiv 徽章为 CC0，可能指论文而非数据，数据许可未确认 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | SuperGPQA, MMLU-Pro, GPQA Diamond |
| [NaturalReasoning](https://arxiv.org/abs/2502.13124)<br>Meta FAIR · 2025-02 | 280 万道带参考答案的通用推理题，覆盖 STEM、经济与社会科学<br>规模：280 万题，含参考答案<br>注意：从预训练语料（DCLM、FineMath）回译出题的管线描述未核实 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | MMLU-Pro, GPQA Diamond |

### 抽象与逻辑推理 · Abstract & Logical Reasoning

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [NVARC](https://github.com/arnuvt/NVARC)<br>NVIDIA Kaggle Grandmasters · 2025-11 | ARC Prize 2025 冠军方案的多阶段合成谜题管线，配测试时训练求解器与 Tiny Recursive Model<br>规模：约 10.3 万合成谜题 + 约 320 万增强谜题<br>证据：ARC Prize 2025 第 1 名，ARC-AGI-2 私有集 24.03%（1,455 队）<br>注意：许可未确认；NVIDIA 博客引公开榜 27.64% | 可验证题库 · LLM 合成 · 答案匹配 | 数据+代码 | ARC-AGI |
| [reasoning-gym](https://github.com/open-thought/reasoning-gym)<br>open-thought 社区 · 2025-05 | 100+ 个程序化推理任务生成器配验证器，数据无限，按任务参数调复杂度，可加权组合<br>规模：100+ 任务（代数、算术、计算、认知、几何、图论、逻辑、游戏）<br>难度：每任务 kwargs 调复杂度（如 max_animals），支持加权组合数据集<br>证据：NeurIPS 2025 D&B spotlight；被 NVIDIA ProRL/BroRL、Nemotron 3 Super、PrimeIntellect SYNTHETIC-2 等采用，约 1.6K star<br>注意：无内置课程调度器 | 程序化生成器 · 程序化 · 答案匹配 | 数据+代码 | BBEH<br>原对标（已归档）：BBH |
| [SynLogic](https://arxiv.org/abs/2505.19641)<br>MiniMax, HKUST · 2025-05 | 35 个逻辑任务生成器，各带规则验证器，难度与数量可调，管线与数据开源<br>规模：35 个逻辑任务<br>难度：每任务难度与数量可调<br>证据：较 DeepSeek-R1-Distill-Qwen-32B BBEH +6；与数学、代码数据混合可提升泛化 | 程序化生成器 · 程序化 · 答案匹配 | 数据+代码 | BBEH<br>原对标（已归档）：BBH |
| [RLVE / RLVE-Gym](https://arxiv.org/abs/2511.07317)<br>UW, AI2 等 · 2025-11 | 400 个程序化生成、奖励可验证的推理环境，难度分布随策略能力自适应调整<br>规模：400 个环境<br>难度：每个环境的难度分布跟踪策略当前能力移动<br>证据：联合训练使 1.5B 推理模型 6 基准平均 +3.37（原 RL 续训用 3 倍+算力仅 +0.49） | 程序化生成器 · 程序化 · 答案匹配 | 仅代码 | BBEH<br>原对标（已归档）：BBH |
| [Enigmata](https://arxiv.org/abs/2505.19914)<br>ByteDance Seed · 2025-05 | 7 类 36 个谜题任务，各配无限生成器与规则验证器，难度可控，附 Enigmata-Eval<br>规模：7 类 36 个任务<br>难度：每任务难度可控<br>证据：Qwen2.5-32B-Enigmata ARC-AGI 32.8%；加入 Seed1.5-Thinking 训练后 AIME、BeyondAIME、GPQA 提升<br>注意：笔记未记录代码或数据发布链接；ARC-AGI-2 仅 0.6% | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | BBEH, ARC-AGI |
| [ReSyn](https://arxiv.org/abs/2602.20117)<br>2026-02 | 由 LLM 自主合成推理环境（实例生成器+验证器），覆盖约束满足、算法谜题与空间推理<br>规模：每个环境 16K 训练 + 500 验证实例（未核实）<br>证据：Qwen2.5-7B-Instruct 经 RL 后 BBEH 相对提升 27%<br>注意：发布状态未确认 | 程序化生成器 · LLM 合成 · 答案匹配 | 仅论文 | BBEH |

### 事实性与幻觉 · Factuality & Hallucination

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [SimpleQA Verified](https://arxiv.org/abs/2509.07968)<br>Google DeepMind, Google Research · 2025-09 | 对 OpenAI SimpleQA 做多阶段清洗（去重、主题平衡、来源核对）修正错误标签，并改写自动评分提示<br>规模：1,000 题<br>门禁：去重、主题平衡、来源核对，修正噪声或错误标签、主题偏置与冗余<br>证据：发布时 Gemini 2.5 Pro F1 55.6，Gemini 3 Pro 后达 72.1%<br>注意：原 SimpleQA 对抗式人工出题流程（约 4.3K 题）为先验知识（未核实） | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | SimpleQA Verified |
| [HalluLens](https://arxiv.org/abs/2504.17550)<br>Meta · 2025-04 | 外在幻觉评测，动态生成测试集以缓解数据泄露，笔记视为最有希望的可再生事实 QA 管线<br>难度：按维基百科流行度分桶控制难度（未核实）<br>注意：任务名、维基百科来源、难度分桶、判分方式与代码发布均未核实 | 评测集 · 真实挖掘 · 答案匹配 | 仅论文 | SimpleQA Verified, FACTS |

缺口（无对应管线的 benchmark）：AA-Omniscience

## 科学与数学 · Science & Mathematics

研究级数学、以 agent 方式完成的科研工作流，以及生命科学任务。Anthropic 与 Google 都把数学并入科学。

### 数学 · Mathematics

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [MathArena ArXivMath](https://matharena.ai/arxivmath)<br>ETH SRI Lab, INSAIT · 2026-02 | 每月由 GPT-5.2 从约 4,000 篇新数学论文摘要起草题目，经自动检查与人工复核，按月刷新<br>规模：首版 40 题（2025-12 的 17 题 + 2026-01 的 23 题）<br>门禁：约 90% 论文在起草阶段被拒；检查自包含、不可由前作猜出、作者为数学家，再人工复核；SymPy 解析为主、Gemini-3-Flash 兜底，判对答案人工复查<br>难度：按月以新论文刷新<br>证据：GPT-5.2 (high) 约 60%，Gemini-3-Pro 约 56.5%<br>注意：抽查约 20 题中约 30% 可由引用前作回答；约 1% 回答为解析器假阴性 | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | RiemannBench, FrontierMath, MathArena Apex |
| [RealMath](https://github.com/ethz-spylab/realmath)<br>ETH Zurich SPY Lab · 2025-05 | 从 arXiv 论文 LaTeX 源抽取定理转为可验证 QA，并纳入 Math StackExchange 题，可持续刷新<br>规模：633 道 math.arXiv + 111 道 cs.arXiv + 542 道 Math StackExchange；每月新增 70+<br>难度：按时间持续采集新论文<br>证据：头部模型 math.arXiv 43–49%、Math StackExchange 最高 70%，仍有区分度<br>注意：部分题可由已有工作直接回答，难度远不及 FrontierMath Tier 4 | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | RiemannBench, FrontierMath |
| [IMO-Bench (AnswerBench / ProofBench / GradingBench)](https://arxiv.org/abs/2511.01846)<br>Google DeepMind · 2025-11 | 专家改写往届奥赛题防记忆，附评分指南的证明题与 1,000 份人工评分解答，可用于训练或校准证明评分器<br>规模：AnswerBench 400 题（代数/组合/几何/数论各 100）；ProofBench 60 题；GradingBench 1,000 份人工评分解答<br>门禁：全部题目经 IMO 奖牌得主与数学家小组审核<br>难度：ProofBench 分基础与进阶两档<br>证据：IMO 金牌模型 AnswerBench 80.0%、进阶 ProofBench 65.7% | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | IMO-Bench |
| [Nemotron-Math-Proofs-v3-SFT / -RL + Nemotron-IMO-Bench](https://arxiv.org/html/2609.10712)<br>NVIDIA · 2026-09 | 难 AoPS 证明题由 DeepSeek-V4-Pro 写证明，LLM 验证器加元验证器打分并多轮修正，产出 SFT/RL 数据<br>规模：SFT 414,890 条覆盖 15,818 题（生成 5.9 万、修正 6.8 万、验证 23.6 万、元验证 5.2 万）；RL 9,597 题；IMO-Bench 200 道新题<br>门禁：验证器按 0/0.5/1 打分，元验证器判断验证器是否可靠；未解题最多 3 轮按反馈修正；过滤格式错误或截断输出<br>难度：RL 集只留 Nemotron-3-Ultra 4 次中解出 1–3 次的题；IMO-Bench 分易/中/难/未解<br>证据：以开放数据训出 IMO 2026 30/42（金牌线 29）<br>注意：训练数据仅 LLM 判分、无人工；验证器在 300 个证明上误拒 81.3%（误收 1.1%）；IMO-Bench 除难度校准外无正式验证 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅数据 | IMO-Bench, HMMT |
| [Lean-GAP](https://arxiv.org/abs/2606.02588)<br>2026-05 | 教材 PDF 转 LaTeX 后自动形式化为 Lean 4，在大量人工监督下核对非形式与形式陈述一致<br>规模：430 道研究生代数题（Dummit & Foote）<br>门禁：非形式与形式陈述一致性人工把关；Lean v4.29.1 与固定 Mathlib 版本编译<br>注意：仅作 RiemannBench/FrontierMath Lean 方向的代理；笔记标 2026-05，但 arXiv 编号为 2606 | 评测集 · 真实挖掘 · 形式验证 | 仅数据 | RiemannBench, FrontierMath |
| [Open Proof Corpus (OPC)](https://arxiv.org/abs/2506.21621)<br>ETH, INSAIT 等 · 2025-06 | USAMO/IMO 类题上 LLM 证明的人工正误评判语料，用于训练证明评分器<br>规模：5,000+ 份人工评估的 LLM 证明<br>证据：在 OPC 上微调的 8B 评审判证明正确性与 Gemini-2.5-Pro 相当 | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | IMO-Bench, HMMT |
| [Nemotron-Math (v2)](https://arxiv.org/html/2512.15489v1)<br>NVIDIA · 2025-12 | AoPS 与 StackExchange 数学题，由 gpt-oss-120b 生成高中低三档推理轨迹（含或不含 TIR）<br>规模：8.5 万 AoPS + 26.2 万 StackExchange 题；论文称 750 万条轨迹<br>难度：通过率 ≥0.8 的题视为过易剔除；高中低三档推理模式<br>证据：高模式无 TIR 使 Qwen3-30B-A3B AIME25 pass@1 提升 13.1%<br>注意：论文 750 万条与 HF 卡约 700 万条（过滤后）不一致 | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 仅数据 | HMMT<br>原对标（已归档）：AIME |
| [DeepMath-103K](https://arxiv.org/html/2504.11456v2)<br>Tencent 等 · 2025-04 | 约 287 万原始题经难度标注，只留 ≥5 级且答案可验证者，语义去污染后每题配 3 个 DeepSeek-R1 解<br>规模：约 9.5 万道 5–9 级题 + 8K 道 3–5 级题（来自 SimpleRL）<br>门禁：答案可验证；对基准做语义去污染<br>难度：模型标注难度，保留 ≥5 级<br>证据：作者称 ≥5 级题占比高于其他 RLVR 数学集<br>注意：MIT 许可仅见于 HF 镜像卡；v1 预印本称 3–10 级；2025-05 修复 48 道提示泄露答案的题 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | HMMT<br>原对标（已归档）：AIME |
| [MathArena Apex](https://matharena.ai/apex/)<br>ETH SRI Lab, INSAIT · 2025 | 从约 100 场 2025 年竞赛收题，证明题改为最终答案形式，在 4 个前沿模型上各跑 4 次，任一次答对即弃<br>规模：12 道幸存题（6 道最终答案赛题 + 6 道改编自 IMO、TST 等）<br>门禁：在 Grok 4、GPT-5 (High)、Gemini 2.5 Pro、GLM 4.5 上各跑 4 次，任一答对即丢弃；幸存题在 9 个模型上各重跑 16 次<br>难度：对抗式 pass@k 过滤（针对当时前沿模型）<br>注意：笔记未载发布日期，按所用 2025 年竞赛记为 2025；3 道 SMT 题待主办方许可未公开；2026-05 用 176 道新题重建 v2 失败（Gemini 3.1 Pro 全部至少解出一次），Apex Shortlist 已达 90%+ | 评测集 · 真实挖掘 · 答案匹配 | 仅数据 | MathArena Apex |
| [NuminaMath-LEAN](https://huggingface.co/datasets/AI-MO/NuminaMath-LEAN)<br>Project Numina, Kimi · 2025-04 | 取 NuminaMath-1.5 难题子集加奥赛题，人工或自动形式化为 Lean 4，配人工证明与 Kimina-Prover 证明<br>规模：104,155 行，基于 mathlib v4.15.0 编译<br>门禁：剔除 cn_k12、非竞赛、几何、组合等难形式化题；prover 证明仅在成功时收录；author 字段标注陈述来源<br>注意：部分参考答案可能错误、部分形式化陈述不准确 | 可验证题库 · 真实挖掘 · 形式验证 | 仅数据 | —<br>原对标（已归档）：AIME |
| [Big-Math / Big-Math-Reformulated](https://arxiv.org/abs/2502.17387)<br>SynthLabs, Stanford 等 · 2025-02 | 以人工核查的过滤步骤从现有开源数学集筛出可验证的开放式闭式答案题，并把选择题改写为开放题<br>规模：25 万+ 题，另 4.7 万改写题<br>门禁：唯一可验证、开放式、闭式答案三条标准<br>注意：摘要页未确认 RL 增益与难度标注方法 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | —<br>原对标（已归档）：GSM8K / MATH, AIME |
| [PromptCoT 2.0](https://arxiv.org/abs/2509.19894)<br>inclusionAI 等 · 2025-09 | 概念→推理依据→题目的合成管线；2.0 用 EM 循环迭代优化依据来引导出题，取代 1.0 的手工启发式<br>难度：EM 循环迭代优化依据；作者称生成题更难且分布不同于人写题<br>证据：Qwen3-30B-A3B-Thinking-2507 自博弈 AIME24 +4.4、AIME25 +4.8、HMMT25 +5.3<br>注意：发布题集规模与许可未核实；笔记未描述答案验证方式；1.0 版首发于 2025-03（arXiv 2503.02324） | 可验证题库 · LLM 合成 · 答案匹配 | 仅代码 | HMMT<br>原对标（已归档）：AIME |
| [Goedel-Prover-V2](https://arxiv.org/pdf/2508.03613)<br>Princeton 等 · 2025-08 | 形式证明数据合成，含大规模 DeepSeek-Prover-V2 推理、Lean 编译器引导的自我修正、逐步加难的脚手架任务<br>难度：脚手架式合成难度递增的任务<br>证据：32B miniF2F pass@32 88.0%（自我修正模式 90.4%），8B 84.6%<br>注意：S1–S3 训练集是否公开未确认，HF 仅见 MathOlympiadBench；另有综述引 88.1% | 轨迹 / SFT · 种子演化 · 形式验证 | 仅代码 | — |
| [Riemann-Bench](https://arxiv.org/abs/2604.06802)<br>Surge AI · 2026-04 | 取自作者自身研究的私有研究级题，双盲验证（两位专家各自从头解出），程序化检查唯一闭式答案<br>规模：25 道私有题，常需数周求解<br>门禁：两位独立专家各自从头解出每题；唯一闭式答案由程序化验证器检查<br>证据：前沿模型在带网络与代码工具、不限时条件下均低于 45%<br>注意：第三方 84% 榜单未核实 | 评测集 · 人工编写 · 答案匹配 | 仅论文 | RiemannBench |
| [ATLAS / DAPO++](https://arxiv.org/abs/2605.26971)<br>2026-05 | RLVR 数据溯源研究，发现多数数据集是少数上游源的变体，并给出去污染的 DAPO++ 与数据质量分 Q<br>规模：145 万 RLVR 实例 99.7%+ 可溯至 20 个原子源<br>门禁：去污染并集中学习信号（DAPO++）<br>证据：质量分 Q 可预测数据集在 Qwen3 上的 RLVR 训练效果<br>注意：仅读摘要，两两重叠数字与发布状态未确认 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅论文 | — |
| [GSM-Infinite](https://arxiv.org/abs/2502.05252)<br>CMU, Meta 等 · 2025-02 | 把 GSM8K 式应用题建模为计算图，由图结构设定难度与上下文长度，并注入无关节点和边作噪声<br>难度：计算图复杂度连续可调，上下文长度与噪声节点可调<br>证据：准确率随复杂度呈 S 形下降，指数级推理算力只换来线性提升<br>注意：笔记未记录代码或数据发布链接 | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：GSM8K / MATH |

### Agentic 科研工作流 · Agentic Scientific Research

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [AutoSDT / AutoSDT-5K](https://arxiv.org/abs/2506.08140)<br>OSU (Huan Sun) 等 · 2025-06 | LLM 从多源搜集生态有效的数据驱动科学发现任务，并合成任务说明与代码解<br>规模：5,404 个任务，4 个学科，756 个 Python 包<br>证据：256 题专家审计 93% 生态有效、92.2% 程序正确；AutoSDT-Coder-32B ScienceAgentBench 7.8%（基座 2 倍）<br>注意：笔记称其为唯一开放的 agentic 科学任务自动生成器，但未列许可；管线内自动校验方式未述，正确性仅有专家抽检 | 轨迹 / SFT · 真实挖掘 · 人工评判 | 数据+代码 | SciCode, Terminal-Bench-Science |
| [Terminal-Bench-Science](https://github.com/harbor-framework/terminal-bench-science)<br>Stanford, Laude Institute · 2026 | 公开征集提案→批准→Harbor 格式 PR→自动检查→领域与技术并行评审→bar-raiser 把关的科研任务漏斗<br>规模：0.1 版 920 提案→464 批准→386 PR→70 题，376 位贡献者、22 国；仓库现 96 题<br>门禁：客观可验证、对 agent 有挑战；每题带任务专属测试与 oracle 运行（README 建议 5 次）<br>难度：准入要求前沿系统尚不能轻易解决<br>证据：0.1 版 Claude Opus 5 + Claude Code 解决率 30.0%，各模型较 TB 3.0 低 10+ 分<br>注意：第三方榜称 GPT-6 Astra 63–64.6%（未核实，或为不同版本或框架）；1.0 版 PR 开放至 2026-12-01 | 可执行环境 · 人工编写 · 执行测试 | 数据+代码 | Terminal-Bench-Science |

缺口（无对应管线的 benchmark）：Vals Science Index, FrontierPhysics

### 生命科学 · Life Sciences

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [BioMysteryBench](https://www.anthropic.com/research/Evaluating-Claude-For-Bioinformatics-With-BioMysteryBench)<br>Anthropic · 2026-04 | 专家收集原始测序等数据，就数据的客观可控属性出题并附验证 notebook，答案来自实验或正交验证<br>规模：99 题，其中 76 道人类可解、23 道人类难解（剔除 4 道坏题后）<br>门禁：每题须附验证 notebook 证明信号存在；答案键来自实验或临床发现、正交验证元数据（如 PCR）<br>难度：最多 5 位专家尝试，任一人答对即为人类可解，据此分层<br>证据：从可解集到难解集约 77.4%→23.5%；Claude Mythos Preview 难解集最高 30%<br>注意：仅预览数据公开，评测框架未发布，许可未声明；帖子内计数不完全一致 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | BioMysteryBench, BixBench |
| [Proteinbase](https://proteinbase.com/)<br>Adaptyv Bio · 2026 | 汇集历届蛋白结合体设计竞赛中 3,000+ 个经湿实验验证的设计蛋白及其 KD 与表达数据<br>规模：3,000+ 个蛋白；Nipah G 测 1,201 个得 116 个结合体，EGFR 826/134，PD-L1 392/227，RBX1 321/9<br>门禁：湿实验 SPR 与结合测定验证<br>注意：笔记未载首发日期，2026 取自所列 Anthropic × Adaptyv 竞赛（2026 年 9–12 月）；可下载但未声明许可；判分为湿实验测定，无法低成本再生，无任务生成器 | 评测集 · 真实挖掘 · 人工评判 | 仅数据 | De novo binder design |
| [LAB-Bench](https://arxiv.org/abs/2407.10362)<br>FutureHouse · 2024-07 | 覆盖文献回忆与推理、图表、数据库导航、DNA/蛋白序列操作的生物研究选择题集<br>规模：2,400+ 道选择题，公开子集在 HF<br>注意：SeqQA 与 CloningScenarios 子集为程序化模板生成、约 20% 留出（未核实），是唯一可再生部分 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | LAB-Bench |
| [ether0](https://arxiv.org/abs/2506.17238)<br>FutureHouse · 2025-06 | 化学 RL 题库，基于 USPTO/ORD、PubChem、GHS 等数据，用 375 类题目模板与奖励函数生成分子类可验证题<br>规模：训练 640,730 题、375 类任务；基准 325 题（每任务约 25 题）<br>证据：作者称分子设计超过前沿模型与人类专家（摘要页无数字）<br>注意：奖励函数与模板在 GitHub，基准为 CC BY 4.0；完整训练集是否发布未确认 | 可验证题库 · 程序化 · 答案匹配 | 仅代码 | Terminal-Bench-Science, GPQA Diamond, LAB-Bench |
| [scBench (LatchBio)](https://arxiv.org/abs/2602.09063)<br>LatchBio · 2026-02 | 在真实 scRNA-seq 流程的分析步骤前快照数据，由确定性判分器检查关键生物学结论是否复现<br>规模：scBench 394 题（6 平台、7 类任务）；同族 EpiBench 106 项评测（2026-06）<br>证据：8 个前沿模型 29–53%，文档较少的平台掉 40+ 分<br>注意：数据与评测框架发布未确认（论文 CC BY 4.0）；VariantBench 118 项与 LatchBio Capabilities 构成仅见第三方（未核实） | 评测集 · 人工编写 · 答案匹配 | 仅论文 | LatchBio Capabilities |

## AI 研发与系统工程 · AI R&D & Systems Engineering

训练与改进模型本身、复现 ML 研究、写高性能内核。OpenAI 把它作为 Preparedness 的“AI 自我改进”阈值评估。

### 模型训练与自我改进 · Model Training & Self-Improvement

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [FrontierRSI](https://github.com/abundant-ai/frontier-rsi)<br>Abundant · 2026 | Harbor 格式的 AI 自我改进任务包（含隐藏 grader），覆盖预训练、后训练、推理服务、GPU kernel<br>规模：共 27 个任务，公开 8 个（四域各 2）；预算 2–8 小时、1–2 张 H100<br>门禁：任一 correctness/accuracy/资源检查失败记 0；相对该任务最佳有效 trial 线性计分，差 ≥10% 记 0<br>注意：仅 8/27 公开、无参考解、README 未写许可证；公开任务的隐藏数据已随仓库发布，不能再作留出测试；与 llm-stats 上 FrontierRSI v1.1 的关系未确认 | 可执行环境 · 人工编写 · 执行测试 | 数据+代码 | FrontierRSI, PostTrainBench, Vals RSI Index |
| [The Automated LLM Speedrunning Benchmark](https://arxiv.org/abs/2506.22419)<br>Meta（facebookresearch） · 2025-06 | 以 NanoGPT speedrun 相邻两条记录构成任务，给上一条训练脚本，按复现新记录的相对加速评分<br>规模：19 个任务（未核实）<br>难度：3 种提示格式（从伪代码到类论文描述）<br>证据：SOTA 推理模型加脚手架即使有详细提示也难以复现已知创新<br>注意：记录 1–11、12–18、19–21 需不同 conda 环境，19–21 依赖 torch nightly | 评测集 · 真实挖掘 · 执行测试 | 仅代码 | NanoGPT Speedrun, FrontierRSI, Vals RSI Index |
| [PostTrainBench](https://arxiv.org/abs/2603.08640)<br>aisa-group · 2026-03 | base model × 目标基准 × 预算的后训练任务网格，agent 在单卡限时内无训练数据自主后训练<br>规模：4 个 base model × 7 个目标基准，单张 H100、10 小时（未核实）<br>门禁：在测试集上训练、下载现成 instruct 权重、私用 API key 等作弊由 LLM judge 标记并回退为 base 分<br>难度：模型×基准×预算网格可扩展<br>证据：最佳 agent 平均 23.2%，官方 instruct 为 51.1%（未核实）<br>注意：v1 报 23.2%、PMLR 版报 27.9%，版本间不一致（未核实）；另有无梯度变体 PostTrainBench⁰；Vals RSI Index 闭源，只能近似 | 评测集 · 程序化 · 执行测试 | 仅代码 | PostTrainBench, Vals RSI Index |
| [RSIBench-Infra](https://arxiv.org/abs/2611.24395)<br>2026-11 | 官方 recipe 参考实现 + 硬件配置 + 执行契约 + 独立 verifier 组成的训练/推理基础设施优化任务<br>规模：20 个训练/推理任务，最多 32 个加速器（NVIDIA GPU 与 Ascend NPU）<br>门禁：独立 verifier 在质量约束下测端到端性能；改动限于 engine/kernel/instruction 层并以 OCI image-layer 提交<br>证据：66.2% 的任务结果超过 1.10× 有效加速<br>注意：与树中 RSI-Infra Bench 并非同名，是检索到的最接近项；项目页 rsibench-infra.github.io 存在，但摘要页未声明代码/数据开源 | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | RSI-Infra Bench |

缺口（无对应管线的 benchmark）：AgenticRL-Bench

### ML 工程与研究复现 · ML Engineering & Research Replication

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [EXP-Bench](https://arxiv.org/abs/2505.24785)<br>2025-05 | 半自动管线从论文及其开源代码抽取实验细节，给研究问题与残缺 starter code 让 agent 完成实验<br>规模：51 篇 NeurIPS/ICLR 2024 论文 → 461 个研究任务、12,737 个可评分子任务（未核实）<br>证据：设计/实现单项正确率 20–35%，完整可执行实验成功率仅 0.5%（未核实）<br>注意：开源信息（在 Curie 仓库开源）来自检索摘要，未核实 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | PaperBench, MLS-Bench-Lite |
| [MLS-Bench](https://arxiv.org/abs/2605.08678)<br>2026-05 | 改进 ML 系统/算法目标组件的研究任务，给固定脚手架、源码、baseline、受限编辑面与可执行 evaluator<br>规模：140 个任务、12 个领域；官方 Lite 子集 30 个任务约 99.2 H100-小时，全集 704.7（未核实）<br>门禁：需在受控设置与规模上证明改进可泛化<br>证据：工程式调参比真正的方法发明容易，更多搜索/算力/上下文不能消除瓶颈<br>注意：各聚合站的 MLS-Bench-Lite 排行榜数字相互矛盾，应以官方榜为准 | 评测集 · 人工编写 · 执行测试 | 数据+代码 | MLS-Bench-Lite |
| [MLE-Dojo](https://arxiv.org/abs/2505.07782)<br>Georgia Tech + Stanford · 2025-05 | 把 Kaggle 竞赛封装为 Gym 式交互环境，支持迭代实验与调试，以相对人类榜单的 HumanRank 作奖励<br>规模：200+ 个 Kaggle 竞赛，覆盖表格、视觉、NLP、时序（未核实）<br>证据：agent 可在环境中迭代改进，但长程规划与复杂纠错仍有明显差距 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | MLE-Bench |
| [PaperBench](https://arxiv.org/abs/2504.01848)<br>OpenAI · 2025-04 | 与每篇论文作者共同制定可单独评分的 rubric 来评论文复现，LLM judge 另建 judge 基准校验<br>规模：20 篇 ICML 2024 Spotlight/Oral 论文，8,316 个可单独评分的 rubric 节点<br>门禁：LLM judge 经专门的 judge 基准校验<br>证据：最佳 Claude 3.5 Sonnet (New) 平均复现分 21.0%，未超过顶尖 ML 博士基线 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | PaperBench |
| [AI Can Learn Scientific Taste](https://arxiv.org/abs/2603.14473)<br>2026-03 | 从 210 万篇 arXiv 论文构造 72 万对同子领域、同时期的引用偏好对（SciJudgeBench），训练科研品味奖励模型再优化选题 | 可验证题库 · 真实挖掘 · 偏好对战 | 数据+代码 | — |
| [RSI-Forge](https://arxiv.org/abs/2610.09426)<br>2026-10 | 构建、复现、审查三个 agent 把论文转成带自动 evaluator 的可执行研究环境，重实现论文方法作 baseline<br>规模：210 个环境、18 个领域，其中 90 个经独立人类领域专家审查<br>门禁：每个任务含自动 evaluator；论文方法被独立重实现作为 baseline 分<br>证据：120 个环境上 84% 至少一个模型首轮后改进；68/120 环境中模型超过复现的论文方法<br>注意：专家对抗捷径性、对原论文的忠实度更为批评；79% 被接受的环境至少需一次修复（未核实）；摘要页未链接代码/环境 | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | FrontierRSI, MLS-Bench-Lite, PaperBench |
| [ML-AutoResearch](https://arxiv.org/abs/2603.17216)<br>2026-03 | 基于真实数据集自动合成端到端 ML 研究任务并自我调试精炼，生成大规模 teacher 轨迹做 SFT<br>证据：两族模型、三种规模上 AUP 最高提升 9%<br>注意：摘要未点名三个评测基准，镜像叶子为笔记的映射；摘要页无代码/数据链接 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | MLE-Bench, MLS-Bench-Lite |
| [AutoExperiment](https://arxiv.org/abs/2506.19724)<br>2025-06 | 在已发表研究的代码库中遮蔽函数构造实验复现任务，以遮蔽函数控制难度<br>难度：遮蔽函数控制任务难度<br>注意：笔记仅有一句摘要级描述（未核实）；评分方式与开放状态未说明，verifier 与 open 为推断 | 评测集 · 逆向合成 · 执行测试 | 仅论文 | PaperBench, RE-Bench |
| [MLE-Smith](https://arxiv.org/abs/2510.07307)<br>Georgia Tech + Stanford · 2025-10 | Brainstormer、Designer、Refactor 三个 agent 把原始数据集转成竞赛式 MLE 任务并三重验证<br>规模：224 个真实数据集 → 606 个完全验证的任务（未核实）<br>门禁：严格结构规则 + 高层语义合理性 + 验证 agent 与环境的交互式执行<br>证据：8 个 LLM 在 50 任务子集上的排名与人工策划基准强相关（未核实）<br>注意：是否放出代码/任务未在一手页面确认（未核实） | 可执行环境 · 真实挖掘 · 执行测试 | 仅论文 | MLE-Bench |

缺口（无对应管线的 benchmark）：VerifierBench

### 高性能计算与系统 · HPC & Systems

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [AMDKernelVault](https://arxiv.org/abs/2609.12471)<br>AMD AI group（AMD-AGI） · 2026-09 | 两条 agent 管线把 PyTorch 参考转为 HIP/Triton kernel，ROCm 编译验证并测延迟<br>规模：62,153 个 HIP kernel、39,893 个 Triton kernel、2,377 条 ROCm Libraries QA<br>门禁：ROCm 下编译验证 + AMD CDNA GPU 延迟 profiling<br>证据：Qwen3-8B 经 SFT+执行感知 RL 后 PyTorch→HIP Pass@1 34.0%、ROCmBench Corr@3 41.94%<br>注意：正确性领先但编译/速度指标未全面领先；对 KernelBench、PMPP-Hard 属 AMD/非 NVIDIA 版本的镜像 | 轨迹 / SFT · LLM 合成 · 执行测试 | 数据+代码 | KernelBench, PMPP-Hard |
| [PMPP-Hard](https://blog.sinatras.dev/PMPP-Hard)<br>Sinatras（Prime Intellect Environments Hub） · 2026 | 面向 Blackwell 的 GPU kernel 环境，每题含契约、可编辑 stub 与参考实现，独立 scorer 防作弊<br>规模：69 个任务（61 CUDA/CUTLASS + 8 Triton），48 个评正确性+速度、21 个仅评正确性<br>门禁：独立 scorer 沙箱编译并跑权威测例、输出 digest 绑定；5 组交错配对计时取中位比值，多数阈值 ≤1.25、5 个严格任务 ≤1.10；参考源码 rollout 前移除；KernelGuard 查硬编码输出与计时伪造<br>证据：加固期间发现 12 次伪造输出尝试<br>注意：MIT 许可，但作者要求参考实现/grader/测例不得用于训练；硬件为 sm_120（RTX PRO 6000、RTX 5090）与 sm_100（B200），不同架构分数不可比 | 可执行环境 · 人工编写 · 执行测试 | 数据+代码 | PMPP-Hard |
| [FrontierCS 2](https://arxiv.org/abs/2610.29932)<br>2026-10 | 从论文开源代码中删除论文贡献，以被删代码作人类参考门槛，agent 在去贡献的可运行仓库上提交 patch<br>规模：48 个公开任务、13 个领域（含 ML systems、HPC、数据库、安全、机器人），另计划 100+ 私有任务<br>门禁：被删代码作人类参考门槛；evaluator、留出 final 套件与参考保持私有<br>证据：12 个 agent 中最佳（Claude Opus 5.5）通过 58% 运行，16 个任务无任何通过<br>注意：evaluator 与 final suite 私有，公开部分只能在 dev 套件上评分 | 评测集 · 逆向合成 · 执行测试 | 仅数据 | FrontierCS, MLS-Bench-Lite, RSI-Infra Bench |
| [CUDA-Agent-Ops-6K](https://arxiv.org/abs/2602.24286)<br>ByteDance Seed + Tsinghua AIR · 2026-02 | 从 PyTorch/Transformers 挖种子算子，顺序组合最多 5 个算子成融合任务，受保护脚本验正确性与加速<br>规模：6,000 个训练样本（未核实）<br>门禁：受保护的验证与 profiling 脚本、禁止 fallback、5 组输入正确性测试；目标为正确且比 torch.compile 快 >5%<br>难度：组合算子数（最多 5 个）<br>证据：KernelBench L1/L2/L3 相对 torch.compile 的 faster rate 为 100%/100%/92%（未核实）<br>注意：HF 摘要给出 L1 为 97%，与 100% 不一致（未核实）；6K 题全为算子级融合，非 FlashAttention 级端到端 kernel | 可执行环境 · 程序化 · 执行测试 | 仅数据 | KernelBench, PMPP-Hard |
| [KernelBook](https://huggingface.co/datasets/GPUMODE/KernelBook)<br>GPU MODE / Meta · 2025-05 | 从 Stack v1 挖 PyTorch 模块并写单测，用 torch.compile 生成对应 Triton 代码<br>规模：18,162 行<br>门禁：每个模块写单元测试，删除不可测代码<br>证据：KernelLLM（Llama-3.1-8B-Instruct 微调）在 KernelBench-Triton Level 1 单次结果优于 GPT-4o 与 DeepSeek V3（未核实）<br>注意：许可为 June 9 Researcher Reciprocity License（在其上训练即需允许对方生成），另有 dataset_permissive 子集；TritonRL 指出其 Triton 代码常依赖高层 PyTorch 模块，不总是真正的 Triton kernel | 轨迹 / SFT · 真实挖掘 · 执行测试 | 仅数据 | KernelBench |
| [DRTriton](https://arxiv.org/abs/2603.21465)<br>2026-03 | CSP-DAG 算法合成覆盖算子空间、难度可控的 PyTorch→Triton 题目，SFT 热启动后做课程式 RL<br>难度：CSP-DAG 受控难度，对算子空间无偏均匀采样<br>证据：DRTriton-7B 在 92% 的 KernelBench Level 2 任务上快于 PyTorch（GPT-5.2 为 23%）<br>注意：权重/数据未在摘要页提及 | 程序化生成器 · 程序化 · 执行测试 | 仅代码 | KernelBench |
| [KernelGYM（Dr. Kernel）](https://arxiv.org/abs/2602.05885)<br>2026-02 | 分布式 GPU kernel RL 环境，内置 reward hacking 检查，支持多轮数据收集与长程 RL<br>门禁：检测复制 PyTorch 参考实现、写从不被调用的 Triton kernel 等作弊<br>证据：Dr. Kernel-14B 在 KernelBench 上与 Claude-4.5-Sonnet 相当（未核实）<br>注意：检索到的 GitHub hmbown/kernelgym 是否为官方仓库、数据规模与许可均未核实；任务来源笔记未说明 | 可执行环境 · 程序化 · 执行测试 | 仅代码 | KernelBench |

缺口（无对应管线的 benchmark）：FlashInfer-Bench, SOL-ExecBench, TritonBench, MultiKernelBench

## 工程与物理世界 · Engineering & Embodiment

机械 CAD、芯片电路与机器人控制，2026 年新进入旗舰发布表的能力域。

### 机械与 CAD · Mechanical & CAD

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [CAD-Recode](https://arxiv.org/abs/2412.14042)<br>2024-12 | 按预定义启发式加随机参数程序化生成 sketch-extrude 序列，以 CadQuery 代码表示并过滤无效几何<br>规模：约 100 万条 CadQuery 程序，HF 发布约 1M train / 1k val（未核实）<br>门禁：PythonOCC/CadQuery 执行 + BRepCheck Analyzer 几何有效性检查，剔除无效模型<br>难度：预定义启发式 + 随机参数<br>证据：DeepCAD 与 Fusion360 上 Chamfer Distance 降低 10×、IoU 提高 20% 以上（未核实）<br>注意：数据许可 CC-BY-NC-4.0（非商用）；仅 sketch-extrude，操作多样性有限 | 轨迹 / SFT · 程序化 · 执行测试 | 数据+代码 | BenchCAD, CADGenBench |
| [BenchCAD](https://arxiv.org/abs/2605.10865)<br>2026-05 | 专家依工业标准手工建 106 个参数化零件族，实例化为执行验证的 CadQuery 程序及 VQA/图→码/编辑任务<br>规模：17,900 个 CadQuery 程序、106 个工业零件族；另 2,400 条 QA 与 748 对编辑样本（未核实）<br>难度：零件族即参数化生成器，可按参数/难度再生成<br>证据：微调/RL 提升同分布表现但对未见零件族泛化有限；Qwen3-VL-2B 训练后同分布 CodeGen 0.7631（未核实）<br>注意：数据许可未在摘要页说明（未核实） | 评测集 · 程序化 · 执行测试 | 仅数据 | BenchCAD |
| [cadrille](https://arxiv.org/abs/2505.22914)<br>2025-05 | 点云/图像/文本多模态 CAD 重建训练 recipe，程序化数据 SFT 后用程序化计算的在线反馈做 RL<br>证据：RL 后在三个数据集（含一个真实世界数据集）上 SOTA，在线 RL 优于离线 | 框架 / 格式 · 程序化 · 执行测试 | 仅代码 | BenchCAD, CADGenBench |
| [Zero-to-CAD](https://arxiv.org/abs/2604.24479)<br>2026-04 | LLM 在带反馈的 CAD 环境中生成→执行→验证代码，合成超越 sketch-and-extrude 的可编辑构造序列<br>规模：约 100 万条可执行、可编辑构造序列，按几何多样性选出 10 万子集<br>门禁：执行后验证几何有效性<br>证据：微调 VLM 做多视图图像→可编辑 CAD 程序，声称优于 GPT-5.2 等强基线（摘要无具体数字）<br>注意：摘要称发布 10 万子集，但摘要页无仓库链接（未核实） | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | BenchCAD, CADGenBench |
| [CAD-Coder](https://arxiv.org/abs/2505.19713)<br>2025-05 | 用 DeepSeek-V3 把 Text2CAD 转成 text–CadQuery–3D 三元组，执行过滤后用几何奖励训练<br>规模：11 万条 text–CadQuery–3D 三元组（未核实）<br>门禁：丢弃无法执行的候选<br>注意：开放状态笔记未说明 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | Parametric CAD Bench |
| [Text2CAD](https://arxiv.org/abs/2409.17106)<br>2024-09 | 基于 DeepCAD 用 Mistral + LLaVA-NeXT 生成从抽象到详细参数化的多层级文本提示<br>规模：约 17 万个 CAD 模型、约 66 万条文本标注<br>难度：多层级文本提示（抽象→详细参数化）<br>证据：衍生 Text-to-CadQuery（确定性转换 175,764 条 CadQuery 脚本，未核实）与 CAD-Coder 以其为数据源<br>注意：作者仅声明代码与标注将公开；机构未核实 | 轨迹 / SFT · LLM 合成 · 执行测试 | 仅论文 | Parametric CAD Bench |

### 芯片与电路 · Chip & Circuit Design

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Masala-CHAI](https://arxiv.org/abs/2411.14299)<br>2024-11 | 从 10 本教科书收集原理图，全自动转换为 SPICE netlist 的模拟电路训练数据管线<br>规模：约 7,500 张原理图（未核实）<br>证据：微调模型接入 AnalogCoder 等 agent 框架 Pass@1 提升 46%（未核实）<br>注意：AnalogRetriever 报告仅 22% netlist 可编译，其 LLM 修复管线得 6,371 条仿真器检查过的三元组（未核实）；需大量清洗；原管线未说明仿真验证 | 轨迹 / SFT · 真实挖掘 · 仿真 | 数据+代码 | Analog Design Bench, Razavi-Bench, EEBench |
| [AnalogGenie](https://arxiv.org/abs/2503.00205)<br>2025-02 | 构建模拟电路拓扑数据集，以基于序列的图表示训练拓扑生成模型<br>注意：摘要页未给规模与来源，也未提 SPICE/尺寸验证，source 与 verifier 为推断；仅对应拓扑选择子任务，较弱 | 轨迹 / SFT · 真实挖掘 · 仿真 | 数据+代码 | Analog Design Bench |
| [CodeV-R1](https://arxiv.org/abs/2505.24183)<br>IPRC-DIP（未核实） · 2025-05 | 开源 Verilog 经 LLM 写 NL 描述再回生成代码，testbench 等价检查后保留，再做难度过滤与 RLVR<br>规模：综述表列 CodeV-R1-Data 为 3k（未核实）<br>门禁：规则式 testbench 对 golden reference 做多场景穷举仿真等价检查，仅保留等价样本<br>难度：难度过滤，剔除蒸馏模型 5 次内能解的题<br>证据：7B 模型 VerilogEval v2 68.6%、RTLLM v1.1 72.9% pass@1（未核实）<br>注意：RTL/Verilog 管线，当前芯片叶子均为模拟/板级，无直接对应叶子；README 未写许可证与数据规模 | 可验证题库 · 逆向合成 · 执行测试 | 数据+代码 | — |
| [VeriLadder](https://arxiv.org/abs/2611.28617)<br>2026-11 | 五级工具验证精炼 RTLCoder/PyraNet 数据，规格须经另一模型家族重建出形式等价电路才被接受<br>规模：716,627 个设计综合标签、11,247 条精炼规格、32,393 条改写、8,397 个 one-fact 变体，另 300 设计留出集<br>门禁：综合检查打可综合标签；另一模型家族只读规格写出的电路须形式等价（可重建比例 26.1%→78.2%）；失败样本保留为反例<br>证据：Qwen2.5-Coder-7B-Instruct 在 VerilogEval v2 由 31.7%→50.0%、RTLLM v2 由 35.0%→45.2%<br>注意：RTL/Verilog 管线，当前芯片叶子均为模拟/板级，无直接对应叶子；RTLCoder 原数据 28% 综合失败 | 轨迹 / SFT · 种子演化 · 形式验证 | 仅数据 | — |
| [VeriThoughts](https://arxiv.org/abs/2505.20302)<br>2025-05 | 基于 MetRex 设计用 LLM 生成提示与推理轨迹，用 Yosys miter + SAT 做形式等价验证<br>规模：20K 训练样本 + 291 题评测（未核实）<br>门禁：Yosys miter + SAT 形式等价，而非仿真<br>注意：RTL/Verilog 管线，当前芯片叶子均为模拟/板级，无直接对应叶子；规模与验证方式来自综述表；开放状态仅见于笔记汇总 | 轨迹 / SFT · LLM 合成 · 形式验证 | 仅数据 | — |

### 机器人与具身 · Robotics & Embodiment

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [RoboTwin 2.0](https://arxiv.org/abs/2506.18088)<br>2025-06 | MLLM 自动生成任务执行代码并经仿真闭环修正，按五轴域随机化批量产出双臂专家轨迹<br>规模：50 个双臂任务、5 种机器人本体、731 个物体实例/147 类、预采集 10 万+ 专家轨迹（未核实）<br>门禁：仿真闭环反馈修正任务代码<br>难度：五轴随机化（杂物、光照、背景、桌面高度、语言）<br>证据：合成数据 + 10 条真实演示的 VLA 相对基线提升 367%，纯合成零样本提升 228%（未核实）<br>注意：与 RoboDojo 同一第一作者；仅对应 RoboDojo 仿真部分 | 程序化生成器 · 程序化 · 仿真 | 数据+代码 | RoboDojo |
| [DROID](https://arxiv.org/abs/2403.12945)<br>多机构 · 2024-03 | 50 名采集者历时 12 个月在 564 个场景采集的大规模真实世界机器人演示数据<br>规模：76k 条演示轨迹、350 小时、564 个场景、84 个任务<br>注意：仅对应 RoboDojo 真实世界部分 | 轨迹 / SFT · 人工编写 · 人工评判 | 数据+代码 | RoboDojo |
| [Robo2VLM](https://arxiv.org/abs/2505.15517)<br>UC Berkeley · 2025-05 | 用末端位姿、夹爪开度、力等非视觉传感器信号导出真值，按模板从真实机器人轨迹生成 VQA 多选题<br>规模：取自 OXE 的 176k 条真实轨迹（463 场景、3,396 任务）→ 684,710 道题（未核实）<br>门禁：用非视觉传感器信号导出 ground truth<br>证据：微调后空间与交互推理提升<br>注意：原轨迹标定错误会污染生成题 | 可验证题库 · 程序化 · 答案匹配 | 仅数据 | ERQA |
| [Cosmos-Reason1 SFT/RL Dataset](https://arxiv.org/abs/2503.15558)<br>NVIDIA · 2025-03 | 具身视频片段经字幕转成下一子任务问题，DeepSeek-R1 生成推理轨迹并清洗得 SFT，RL 用多选题<br>规模：SFT 1.14M 条、RL 252 条，含 BridgeData v2、RoboVQA、Agibot、HoloAssist、AV 标注（未核实）<br>证据：具身基准平均 SFT 后 74.5% → RL 后 81.5%（未核实） | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅数据 | ERQA |
| [Open X-Embodiment](https://arxiv.org/abs/2310.08864)<br>21 家机构合作 · 2023-10 | 21 家机构汇集的跨 22 种机器人演示数据集，用于训练跨本体 RT-X 策略<br>规模：22 种机器人、527 种技能、160,266 个任务<br>证据：RT-X 显示跨本体正迁移；被 Robo2VLM 用作数据源<br>注意：常见的 100 万+ 轨迹说法未出现在摘要中（未核实） | 轨迹 / SFT · 人工编写 · 人工评判 | 仅数据 | RoboDojo |

缺口（无对应管线的 benchmark）：Embodied First Exam

## 多模态理解 · Multimodal Understanding

图像、图表、文档与视频的理解和推理；2026 年常见“with python / with tools”变体。

### 图表与文档 · Charts & Documents

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [CoSyn / CoSyn-400K](https://arxiv.org/abs/2502.14846)<br>Yang, Patel 等 · 2025-02 | 纯文本 LLM 用 11 种渲染工具写代码生成文本密集图像，再以代码为上下文生成指令数据<br>规模：40 万图像、270 万条指令数据<br>门禁：答案以渲染代码为依据生成<br>难度：渲染工具 + 内容领域<br>证据：开源模型 SOTA，文本密集基准超 GPT-4V / Gemini 1.5 Flash；7K 营养标签样本胜百万级训练的开源 VLM<br>注意：仅英文；合成图像真实感有限 | 轨迹 / SFT · 程序化 · 答案匹配 | 数据+代码 | OCRBench, CharXiv, Chartography<br>原对标（已归档）：DocVQA |
| [ECD (Effective Chart Dataset)](https://arxiv.org/abs/2508.06492)<br>Yuwei Yang 等 · 2025-08 | 数据与绘图代码分离生成，按前序子图条件生成多子图，视觉多样化并过滤后由 GPT-4o 出 QA<br>规模：1 万+ 图表、30 万+ QA，25 个主题、250+ 种图表类型组合<br>门禁：低质量过滤<br>难度：子图数量与图表类型组合<br>证据：LLaVA-Next-Llama3-8B CharXiv 35.06→45.66（GPT-4o 生成版）<br>注意：增益依赖生成模型，改用 Qwen2.5-VL-32B 生成时 CharXiv 无提升（34.90） | 轨迹 / SFT · 程序化 · 答案匹配 | 数据+代码 | CharXiv, Chartography |
| [PureDocBench](https://arxiv.org/abs/2605.07492)<br>2026-05 | 针对 OmniDocBench 饱和与标注错误，重新合成文档解析评测集并开放生成管线<br>证据：40 个模型最佳仅约 74/100；指出 OmniDocBench 头部 >90% 且评分块 12.08% 有误<br>注意：合成方式细节笔记未记载 | 评测集 · LLM 合成 · 答案匹配 | 数据+代码 | OmniDocBench |
| [LiveXiv](https://arxiv.org/abs/2410.10783)<br>2024-10 | 新 arXiv 论文→结构化解析→裁剪图表→GPT-4o 出 VQA→过滤纯文本可答题，定期刷新<br>规模：定期发布版本；v1 评测 17 个 LMM<br>门禁：自动剔除不看图即可答的问题<br>证据：人工核验子集与自动版差异 <2.5%；子集估计法减少 70% 评测量<br>注意：题目由 GPT-4o 生成 | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | CharXiv |
| [FineVision](https://arxiv.org/abs/2510.17269)<br>Hugging Face · 2025-10 | 半自动人在环管线把 200+ 来源统一为 185 个子集，去重并对 66 个基准去污染的 VLM 训练语料<br>规模：2400 万样本、1700 万图像、8900 万轮、95 亿答案 token<br>门禁：源内/跨源去重；SSCD 嵌入对 66 个公开基准去污染<br>证据：所训模型在广泛评测上胜过现有开源数据混合<br>注意：现有数据集聚合而非生成器；覆盖图表/文档/OCR/推理/GUI，按主用途归入 chart | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | — |
| [olmOCR 2](https://arxiv.org/abs/2510.19817)<br>AI2 · 2025-10 | 真实 PDF 页由 VLM 写 HTML 复刻并渲染，从 HTML 自动导出单元测试作二值奖励做 GRPO<br>规模：先在约 26 万 PDF 页上 SFT；合成集规模未确认<br>门禁：单元测试只由 HTML 推导，OCR 幻觉不会泄漏进标签；不在 olmOCR-Bench 文档上训练<br>证据：Qwen2.5-VL-7B 底座 olmOCR-Bench 82.4<br>注意：模型与代码开源，合成数据发布未确认 | 可验证题库 · 程序化 · 执行测试 | 仅代码 | OmniDocBench, OCRBench |
| [Realistic Scene Synthesis for Document Parsing](https://arxiv.org/abs/2603.23885)<br>2026-03 | 版式模板 × 文档元素库组合生成端到端解析数据，带阅读顺序标签，配渐进式课程<br>规模：900 万原子构件；基于 InternVL2-1B<br>难度：渐进式课程<br>注意：承诺开源但未确认；质量证据仅见搜索摘要 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | OmniDocBench |
| [Infinity-Doc-55K](https://arxiv.org/abs/2506.03197)<br>2025-06 | 浏览器渲染 HTML 模板合成页面（精确对齐）+ 真实扫描件经跨模型一致性伪标注<br>规模：55,066 篇文档<br>门禁：真实扫描件需跨模型一致才采纳伪标签<br>注意：开源状态仅见搜索摘要，未核实 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | OmniDocBench |
| [SynChart](https://arxiv.org/abs/2409.16517)<br>2024-09 | LLM 生成数据表并编写绘图代码执行渲染，标注直接取自代码<br>规模：约 400 万图表、7500 万+ 密集标注<br>注意：数据发布状态未确认；质量证据仅见搜索摘要 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | CharXiv |

缺口（无对应管线的 benchmark）：MKA (Multimodal Knowledge Agent), ViDoRe

### 多模态推理 · Multimodal Reasoning

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [OpenMMReasoner](https://arxiv.org/abs/2511.16334)<br>Zhang 等 · 2025-11 | 开放多模态推理配方：逐步验证的 87.4 万冷启动 SFT 集 + 7.4 万 RL 集，GSPO 训练<br>规模：87.4 万 SFT + 7.4 万 RL<br>门禁：逐步验证<br>证据：较 Qwen2.5-VL-7B 在含 MMMU-Pro、MathVision 的 9 个推理基准上 +11.6%（v1）/ +9.5%（CVPR）<br>注意：增益数字各版本不一致；数据来源构成笔记未详述 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | MMMU-Pro, MathVision |
| [MAVIS](https://arxiv.org/abs/2407.08739)<br>Zhang 等 · 2024-07 | 纯规则数据引擎：Python 绘制数学图（构造即正确）→描述→QA→CoT，核心不用人工或 GPT<br>规模：MAVIS-Caption 55.8 万；MAVIS-Instruct 83.4 万（v2 为 58.2 万引擎生成 + 25.2 万 GPT-4V 增强）<br>门禁：规则绘图保证正确性<br>证据：MAVIS-7B 数学基准较其他 7B 模型 +9.3%<br>注意：约 3% 图与人类偏好不符；v1/v2 拆分不一致；2024 年方法 | 程序化生成器 · 程序化 · 答案匹配 | 数据+代码 | MathVision |
| [MMR1](https://arxiv.org/abs/2509.21268)<br>2025-09 | 精简的可验证短答案多模态 RL 数据集，配合方差感知采样<br>规模：1.5 万 RL（未核实）<br>注意：规模与效果仅见搜索摘要；来源构成笔记未详述 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | MathVision, MMMU-Pro |
| [ViRL39K](https://arxiv.org/abs/2609.18057)<br>VL-Rethinker 作者 · 2025 | 38,870 条可验证 VQA 组成的 RLVR 数据，被多篇 2026 年工作用于训练<br>规模：38,870 条可验证 VQA<br>证据：被报告 MathVision/MMMU-Pro 的 2026 年论文采用<br>注意：主页未核实，信息与 URL 均来自引用它的 arXiv 2609.18057；来源构成笔记未详述 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | MMMU-Pro, MathVision |
| [Long Grounded Thoughts](https://arxiv.org/abs/2511.05705)<br>2025-11 | 合成百万级视觉中心选择题；发现含认知行为的高质量离线 SFT 是在线 RL 扩展的关键<br>规模：100 万+<br>注意：开源状态与量化增益笔记未记载 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | BabyVision, RealWorldQA / MMStar, PerceptionBench |
| [DeepVision-103K](https://aclanthology.org/2026.aacl-long.134.pdf)<br>2026 | 可验证多模态数学 RLVR 数据集（AACL 2026）<br>规模：10.3 万<br>证据：同等 RL 设置下比三个开源 RL 数据集高 1.79–4.13<br>注意：开源状态仅见搜索摘要；MathVision/MMMU-Pro 数值未确认；来源构成笔记未详述 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅论文 | MathVision, MMMU-Pro |
| [Sphinx](https://arxiv.org/abs/2511.20814)<br>2025-11 | 由图案、瓦片、图表、图标、几何基元程序化组合视觉谜题，各带可验证真值，用于 RLVR<br>难度：网格大小、旋转、拼块数等组合参数<br>证据：RLVR 提升 Sphinx 任务及部分外部视觉推理基准<br>注意：外部增益未量化；开源状态仅见搜索摘要 | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | BabyVision, ZeroBench |
| [VisualSphinx](https://arxiv.org/abs/2505.23977)<br>2025-05 | 大规模合成视觉逻辑谜题（图形题干 + 4 个选项），用于 RL<br>注意：规模仅见搜索摘要；开源状态与生成方式笔记未记载 | 可验证题库 · 程序化 · 答案匹配 | 仅论文 | BabyVision, MMMU-Pro |
| [GameQA / Code2Logic](https://arxiv.org/abs/2505.13886)<br>2025-05 | 由游戏代码生成可验证的视觉推理任务，难度可控<br>难度：通过游戏代码控制难度<br>证据：泛化到 7 个 OOD 视觉语言基准<br>注意：开源状态笔记未记载 | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | BabyVision, ZeroBench |
| [PuzzleCraft](https://arxiv.org/abs/2512.14944)<br>2025-12 | 三类可自动校验谜题（PatchFit、Rotation、Jigsaw），做无监督 RLVR<br>难度：拼块数、旋转、网格大小<br>证据：增益迁移到视频推理基准<br>注意：开源状态笔记未记载 | 程序化生成器 · 程序化 · 答案匹配 | 仅论文 | BabyVision |
| [SynthRL](https://arxiv.org/abs/2506.02096)<br>2025-06 | 对种子视觉数学题合成更难变体并验证答案，扩展 RLVR 数据<br>难度：由种子题生成更难变体<br>证据：5 个 OOD 基准提升<br>注意：细节未核实；开源状态笔记未记载 | 可验证题库 · 种子演化 · 答案匹配 | 仅论文 | MathVision |
| [Seed1.5-VL 视觉谜题合成](https://arxiv.org/abs/2505.07062)<br>2025-05 | 闭源：合成 2 万+ 视觉谜题用于 RLVR，以 boxed 答案字符串匹配验证<br>规模：2 万+ 谜题<br>门禁：boxed 答案字符串匹配；对 PuzzleVQA 去污染<br>注意：数据未发布 | 可验证题库 · LLM 合成 · 答案匹配 | 仅论文 | — |

缺口（无对应管线的 benchmark）：SeePhys

### 视觉感知与空间理解 · Perception & Spatial

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [PerceptionLM (PLM) 数据](https://arxiv.org/abs/2504.13180)<br>Meta · 2025-04 | 人工标注细粒度视频 QA（PLM-FGQA）与时空描述（PLM-STC），附 PLM-VideoBench<br>规模：240 万 FGQA + 47.62 万 STC，共 287 万<br>证据：各类型规模约为既有数据的一个数量级以上；完全可复现<br>注意：人工标注，无法再生成 | 轨迹 / SFT · 人工编写 · 答案匹配 | 数据+代码 | PerceptionBench, Video-MME |
| [LLaVA-OneVision-1.5](https://arxiv.org/abs/2509.23661)<br>lmms-lab / mvp-lab · 2025-09 | 开放 VLM 训练数据与框架：8500 万概念均衡中训练集 + 指令集，三阶段含 Stage-1.5 知识学习<br>规模：8500 万中训练样本；指令集约 2200 万（论文）或 2600 万（HF 卡）；算力约 1.6 万美元<br>注意：指令集规模论文与 HF 卡不一致；v3 链接由 lmms-lab 迁至 mvp-lab；通用语料，按主用途归入 perception | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | — |
| [SAT (Spatial Aptitude Training)](https://arxiv.org/abs/2412.07755)<br>Boston University 等 · 2024-12 | 3D 仿真场景生成静态与动态（自身/物体运动、视角）空间问答，答案取自场景状态<br>规模：17.5 万 QA、2 万场景<br>门禁：答案由仿真场景状态精确给出<br>难度：场景复杂度、相机轨迹长度<br>证据：CV-Bench、BLINK、VSR 等上静态空间推理提升，动态仍有余量<br>注意：开源状态据项目页，未复核；适配 Blueprint-Bench 仅为推断 | 程序化生成器 · 程序化 · 仿真 | 数据+代码 | —<br>原对标（已归档）：CV-Bench / RefCOCO |
| [Molmo / PixMo](https://arxiv.org/abs/2409.17146)<br>AI2 · 2024-09 | 7 个数据集（3 个人工标注 + 4 个合成），不用 VLM 标签：密集描述、指点计数、代码渲染文档图等<br>规模：人工标注约 100 万图/330 万标注，合成约 130 万图；PixMo-Points 230 万问-点对（22.3 万图）；PixMo-Docs 25.5 万图<br>门禁：不使用 VLM 生成的标签<br>证据：PixMo-Docs 被后续数据混合复用；PixMo-Points 是 RefCOCO 式定位最好的开源对应<br>注意：图像按 URL 获取会失效；PixMo-Docs 亦服务 chart，按主用途归入 perception | 轨迹 / SFT · 人工编写 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：CV-Bench / RefCOCO, DocVQA |
| [VSI-590K (Cambrian-S)](https://arxiv.org/abs/2511.04670)<br>NYU VisionX · 2025-11 | 10 个来源（带 3D 标注的真实/仿真视频 + 伪标注网页帧）按时空分类法生成 12 类模板 QA<br>规模：59 万 QA，10 个来源，12 类问题<br>门禁：3D 真值（网页视频用 CV 伪标签）注入模板 QA<br>证据：VSI-Bench 绝对 +30% 且不损通用能力；被 Molmo2 转发复用<br>注意：模板化 QA | 轨迹 / SFT · 程序化 · 答案匹配 | 仅数据 | RealWorldQA / MMStar<br>原对标（已归档）：CV-Bench / RefCOCO |
| [MMBench-Live](https://arxiv.org/abs/2607.01813)<br>2026-07 | 持续演进的 MMBench，定期新生成感知类选择题刷新评测<br>规模：新生成 5.9K 条；每次刷新约 1–2 小时、约 30 美元<br>证据：排名稳定且记忆化信号更弱（ICML 2026）<br>注意：生成方式细节笔记未记载；数据发布状态未写明 | 评测集 · LLM 合成 · 答案匹配 | 仅代码 | RealWorldQA / MMStar, PerceptionBench |
| [SPRITE-300K](https://arxiv.org/abs/2512.16237)<br>2025-12 | 结合仿真与真实来源的空间推理训练数据<br>规模：30 万<br>证据：同规模下优于其他开源空间数据集（作者自报）<br>注意：开源状态与机构笔记未记载 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：CV-Bench / RefCOCO |
| [SIMS-V / SIMS-VSI](https://arxiv.org/abs/2511.04668)<br>2025-11 | 用 AI2-THOR + ProcTHOR 场景的特权 3D 信息，沿相机轨迹生成空间视频 QA<br>规模：20 万+ QA、2.5K 条轨迹、1.2K 个场景<br>难度：场景复杂度、相机轨迹长度<br>证据：VSI-Bench +8.4%（LLaVA-Video）/ +5.4%（LLaVA-OneVision）；5K 定向样本可比大得多的数据<br>注意：开源状态笔记未记载；ProcTHOR 含平面图，可适配 Blueprint-Bench 仅为推断 | 程序化生成器 · 程序化 · 仿真 | 仅论文 | —<br>原对标（已归档）：CV-Bench / RefCOCO |
| [VLM-3R 空间问答数据](https://arxiv.org/abs/2505.20279)<br>2025-05 | 从单目视频构建 20 万+ 空间 QA，另加 Habitat 路径规划数据<br>规模：20 万+ 空间 QA<br>注意：开源状态与增益笔记未记载 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：CV-Bench / RefCOCO |
| [SPAR](https://arxiv.org/abs/2503.22976)<br>2025-03 | 由 3D 扫描构建空间推理训练数据<br>证据：CV-Bench 3D 与 VSI-Bench SOTA；Hypersim、SUNRGBD、nuScenes 上 OOD 提升<br>注意：构建细节仅见搜索摘要；规模与开源状态未核实 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | —<br>原对标（已归档）：CV-Bench / RefCOCO |

缺口（无对应管线的 benchmark）：WorldVQA, Blueprint-Bench

### 视频理解 · Video Understanding

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [VideoChat3](https://arxiv.org/abs/2607.14935)<br>2026-07 | 开源视频 MLLM 及数据管线：长视频切成时间单元→标注+过滤→组合已验证证据成训练标注<br>注意：完全开源仅据标题，未核实；结果未提取 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | LVBench, Video-MME |
| [Molmo2 数据](https://arxiv.org/abs/2601.10611)<br>AI2 · 2025-12 | 9 个新开放数据集：密集视频描述、长视频 QA、多图，以及开放词表视频指点与跟踪<br>规模：超 900 万多模态样本；视频指点+跟踪 52 万实例<br>证据：视频指点 32.9% vs Gemini 2.5 Pro 17%<br>注意：标注方式（人工/模型）笔记未写明 | 轨迹 / SFT · 人工编写 · 答案匹配 | 数据+代码 | Video-MME, LVBench |
| [Video-R1 数据](https://arxiv.org/abs/2503.21776)<br>Feng 等 · 2025-03 | 图像+视频推理数据：16.5 万 CoT 冷启动 SFT 集 + 26 万 RL 集<br>规模：Video-R1-CoT-165k + Video-R1-260k<br>证据：后续视频 RL 工作的基础（VideoLVR 复用）<br>注意：与 MMVU/Video-MMMU 契合度弱，无讲座知识生成器；来源构成笔记未详述 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅数据 | MMVU, Video-MMMU |
| [LLaVA-Video-178K](https://arxiv.org/abs/2410.02713)<br>2024-10 | 10 个来源视频 1FPS 采样，带历史上下文递归生成片段描述，GPT-4o + 人工产出 16 类问题<br>规模：178,510 个视频（0–3 分钟）；描述 178,510 条、开放 QA 960,792 条、选择题 196,198 条<br>证据：视频指令数据标准参考<br>注意：仅短视频；机构未确认；Apache-2.0 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅数据 | Video-MME |
| [LongViTU](https://arxiv.org/abs/2501.05037)<br>2025-01 | 以带显式时间戳的树状层级组织长视频，自动生成长时程 QA<br>规模：约 12.1 万 QA，约 900 小时视频<br>证据：SFT LongVU / LLaVA-Video 在 EgoSchema、VideoMME-Long、MLVU、LVBench 平均 +2.5% / +3.7%<br>注意：开源状态笔记未记载 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | LVBench, Video-MME |
| [VISTA-400K](https://arxiv.org/abs/2412.00927)<br>2024-12 | 拼接/延展带描述的短片段，合成长视频与高分辨率视频，共 7 个增广子集<br>规模：40 万<br>证据：Video-MME、MLVU、LVBench、LongVideoBench 有提升（数值未提取）<br>注意：基于公开描述数据构建；开源状态笔记未记载 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | LVBench, Video-MME |
| [VideoRFT-RL-310K](https://arxiv.org/abs/2505.12434)<br>2025-05 | 31 万条视频强化微调 RL 数据<br>规模：31 万<br>注意：细节与开源状态仅见搜索摘要，未核实；与 MMVU 契合度弱 | 可验证题库 · 真实挖掘 · 答案匹配 | 仅论文 | MMVU |

缺口（无对应管线的 benchmark）：MediaStormBench-CameraLog

### GUI 视觉定位 · GUI Grounding

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Jedi / OSWorld-G](https://arxiv.org/abs/2505.13227)<br>HKU + Salesforce（未核实） · 2025-05 | 将 UI 定位按图标/组件/布局多视角解耦并合成训练数据，附 OSWorld-G 评测<br>规模：400 万样本；OSWorld-G 564 条<br>证据：OSWorld 智能体 5%→27%；ScreenSpot-v2/Pro 超过既往<br>注意：合成步骤细节未读到 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 数据+代码 | ScreenSpot-Pro, OSWorld |
| [OS-Atlas](https://arxiv.org/abs/2410.23218)<br>2024-10 | 跨平台（Windows/Linux/macOS/Android/Web）GUI 定位数据合成工具包及数据<br>规模：1300 万+ 元素、230 万+ 截图<br>证据：标准参考<br>注意：方法较旧；机构未确认 | 框架 / 格式 · 程序化 · 答案匹配 | 数据+代码 | ScreenSpot-Pro |
| [UGround](https://arxiv.org/abs/2410.05243)<br>Gou 等 · 2024-10 | 渲染 Common Crawl 网页，由 HTML/DOM 与渲染的对应关系得元素框，并合成指代表达<br>规模：约 1000 万元素、约 130 万截图<br>门禁：元素框取自 DOM 与渲染的对应关系<br>证据：6 个基准上较既往定位模型绝对提升最高 20%<br>注意：网页元素重复多；无桌面数据 | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | ScreenSpot-Pro |
| [GroundCUA / GroundNext](https://arxiv.org/abs/2511.07332)<br>ServiceNow 等 · 2025-11 | 87 个桌面应用的专家演示，逐一人工标注并核验屏幕元素，用于 SFT 70 万 + RL 1 万<br>规模：5.6 万截图、356 万标注，87 个应用（12 类），1 万+ 真实任务<br>门禁：每个屏幕元素人工核验；50% 元素带细粒度类别<br>难度：截图分辨率 0.5–7 MP、应用类别<br>证据：GroundNext-7B ScreenSpot-Pro 52.9、OSWorld-G 67.7；训练数据不到既往 1/10<br>注意：仅限研究与教育用途（README 未见正式许可）；有搜索摘要误把 81.1 记为 ScreenSpot-Pro 分数 | 轨迹 / SFT · 人工编写 · 答案匹配 | 仅数据 | ScreenSpot-Pro, OSWorld |
| [POINTS-GUI-G](https://arxiv.org/abs/2602.06391)<br>2026-02 | GUI 定位模型及其数据与分辨率策略，数据策略贡献 10 分以上增益<br>证据：ScreenSpot-Pro 59.9（8B，自报）<br>注意：数据是否开放及构建方式未知；与 2025-12 某推理时方法宣称的 68.4% 存在冲突 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | ScreenSpot-Pro |

## 长上下文 · Long Context

在 128K~1M token 上下文中检索、追踪与推理。Google 把它作为独立大类。

### 长程检索与追踪 · Retrieval & Tracking

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [ProLong](https://arxiv.org/abs/2410.02660)<br>Princeton · 2024-10 | 长上下文继续预训练 + SFT 数据配方，系统研究长数据混合<br>规模：Llama-3-8B 上 400 亿 token<br>证据：128K 下同规模模型 SOTA<br>注意：2024 年参考 | 轨迹 / SFT · 真实挖掘 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：RULER |
| [RULER](https://github.com/nvidia/RULER)<br>NVIDIA · 2024-04 | 长度与任务复杂度可配置的合成长上下文生成器，含检索、多跳追踪、聚合、问答 4 类 13 个任务<br>规模：4 类 13 个任务<br>难度：序列长度 + 任务复杂度<br>证据：揭示声称 ≥32K 的模型仅约一半在 32K 达标 | 程序化生成器 · 程序化 · 答案匹配 | 数据+代码 | —<br>原对标（已归档）：RULER |
| [OpenAI MRCR](https://huggingface.co/datasets/openai/mrcr)<br>OpenAI · 2024-09 | 合成多轮对话中插入 2/4/8 个相同请求针，要求返回第 i 个并加随机哈希前缀；助手轮由 GPT-4o 生成<br>规模：2,400 行；4K–8K 至 512K–1M token 分桶，每桶 100 条；438 实体 × 10 种格式<br>门禁：针与干扰项同分布（均由 GPT-4o 生成）；difflib SequenceMatcher 评分<br>难度：针数（2/4/8）× 长度分桶<br>注意：日期取其所仿的 Gemini MRCR 论文（arXiv 2409.12640），OpenAI 版发布日期笔记未记载；2025-12-05 修复约 10% 针数过多、约 5% 真值错误；生成器代码未见发布 | 评测集 · 程序化 · 答案匹配 | 仅数据 | MRCR |
| [LoongRL / KeyChain](https://arxiv.org/abs/2510.19363)<br>Microsoft Research Asia · 2025-10 | 把短多跳 QA 的真实问题藏进 UUID 键值链并混入大量干扰文档，迫使模型追链→检索→推理，用于 RL<br>难度：UUID 链长度 + 干扰文档数量<br>证据：Qwen2.5-7B/14B 长上下文多跳 QA +23.5/+21.1；14B 74.2≈o3-mini 74.5；16K 训练泛化到 128K；KeyChain 较纯 RL 约 +6.2 | 程序化生成器 · 种子演化 · 答案匹配 | 仅代码 | MRCR, Graphwalks, LongBench v2<br>原对标（已归档）：RULER |
| [NExtLong](https://arxiv.org/abs/2501.12766)<br>2025-01 | 用（困难）负样本干扰文档扩展短文档，合成长训练文档，无需天然长文<br>注意：效果仅见搜索摘要；开源状态笔记未记载 | 轨迹 / SFT · 程序化 · 答案匹配 | 仅论文 | MRCR<br>原对标（已归档）：RULER |

### 长文档理解与推理 · Long Document Reasoning

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [LongBench v2 构建流程](https://arxiv.org/abs/2412.15204)<br>清华大学 · 2024-12 | 97 名标注者提交文档+问题+选项+答案+证据，自动审查后由 24 名审核者作答验证<br>规模：503 道选择题，8K–2M 词，6 类 20 个子任务；短/中/长 180/215/108<br>门禁：自动审查 + 审核者作答验证<br>证据：人类限时 15 分钟 53.7%，o1-preview 57.7% | 评测集 · 人工编写 · 答案匹配 | 仅数据 | LongBench v2 |
| [QwenLong-L1.5](https://arxiv.org/abs/2512.12967)<br>通义（Alibaba） · 2025-12 | 在长文档上合成跨分散证据的多跳问题，经知识落地检查、难度过滤、去污染后用 GRPO+AEPO 训练<br>规模：合成 4.27 万 → 保留 1.41 万<br>门禁：去掉文档后必须答不出；难度过滤 + 去重 + 测试集去污染<br>难度：难度过滤；任务均衡采样<br>证据：较 Qwen3-30B-A3B-Thinking 平均 +9.9，接近 GPT-5/Gemini-2.5-Pro；记忆智能体 1M–4M 任务 +9.48<br>注意：合成数据未确认发布（模型 Apache-2.0，RL 代码已开源） | 可验证题库 · LLM 合成 · 答案匹配 | 仅代码 | LongBench v2, AA-LCR |
| [LongMagpie](https://arxiv.org/abs/2505.17134)<br>2025-05 | 无需人工标注的长上下文指令数据自合成<br>注意：开源状态与增益笔记未记载 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | LongBench v2 |
| [Generalizing From Short to Long（上下文合成）](https://arxiv.org/abs/2502.15592)<br>2025-02 | 为给定指令合成长上下文；以 LongAlign 为开源长文档指令合成参照<br>注意：细节未提取；开源状态笔记未记载 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | LongBench v2 |
| [LongCrafter](https://arxiv.org/abs/2607.06160)<br>2026-07 | 证据图引导的长上下文指令合成<br>注意：仅确认标题与摘要框架 | 轨迹 / SFT · LLM 合成 · 答案匹配 | 仅论文 | — |
| [LongTraceRL](https://arxiv.org/abs/2605.31584)<br>2026-05 | 由搜索智能体轨迹构建长上下文推理任务，配 rubric 奖励做 RL<br>注意：仅确认标题与摘要框架 | 可验证题库 · 逆向合成 · rubric / LLM 评审 | 仅论文 | — |

## 通用语言能力 · Core Language Abilities

指令遵循、多语言、阅读与常识、对话偏好。旗舰发布表中占比已很小，主要出现在基座表与 Qwen 的 General Capabilities 组。

### 指令遵循 · Instruction Following

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [IFBench + IFTrain + IF-RLVR](https://arxiv.org/abs/2507.02833)<br>AI2（Pyatkin 等） · 2025-07 | 58 个 OOD 可验证约束评测 + 29 个人工训练约束及 Python 验证函数，RLVR 提示交织多约束<br>规模：评测 58 个约束；训练 29 个约束<br>门禁：每个约束配 Python 验证函数<br>难度：单条提示交织的约束数量与种类<br>证据：Tülu-3-8B IFEval 82.4→92.2、IFBench 28.9→45.9<br>注意：仅覆盖可验证约束 | 可验证题库 · 人工编写 · 执行测试 | 数据+代码 | IFBench<br>原对标（已归档）：IFEval |
| [Olmo 3 Dolci 后训练数据](https://arxiv.org/abs/2512.13961)<br>AI2 · 2025-12 | Olmo 3 的 SFT/DPO/RL 数据；DPO 用 delta learning（强模型作选中、弱模型作拒绝）<br>规模：Instruct DPO 12.5 万 delta 对 + 12.5 万 GPT 评判对（未核实）；Think DPO 约 15 万 / 20 万对（7B/32B，未核实）<br>注意：数量来自二手摘要 | 轨迹 / SFT · LLM 合成 · 偏好对战 | 仅数据 | IFBench<br>原对标（已归档）：IFEval |
| [VerIF / VerInstruct](https://arxiv.org/abs/2506.09942)<br>THU-KEG · 2025-06 | 指令遵循 RL 数据，硬约束用规则代码校验、软约束用 LLM 校验的混合验证器<br>规模：约 2.2 万条带验证信号的实例<br>门禁：规则代码 + LLM 混合验证<br>注意：效果仅见搜索摘要；数据构建方式笔记未详述 | 可验证题库 · LLM 合成 · 执行测试 | 仅代码 | IFBench<br>原对标（已归档）：IFEval |
| [AutoIF](https://arxiv.org/abs/2406.13542)<br>Qwen（Alibaba） · 2024-06 | 种子指令自扩展，LLM 写验证代码及其单元测试，以执行反馈拒绝采样回复，产出 SFT/DPO 数据<br>规模：数万条 SFT/DPO 数据（作者计划发布）<br>门禁：验证代码须过单元测试；执行反馈拒绝采样<br>证据：IFEval loose 最高 88.0（Qwen2-72B）/ 90.4（LLaMA3-70B），不损通用/数学/代码<br>注意：数据为作者计划发布，未确认 | 轨迹 / SFT · 种子演化 · 执行测试 | 仅代码 | IFBench<br>原对标（已归档）：IFEval |
| [Review-Instruct](https://arxiv.org/abs/2505.11010)<br>2025-05 | 多评审智能体迭代改写多轮对话，生成多轮指令数据<br>证据：MT-Bench +2.0，MMLU-Pro +2.9<br>注意：与 MultiChallenge 契合度弱；开源状态笔记未记载 | 轨迹 / SFT · 种子演化 · rubric / LLM 评审 | 仅论文 | MultiChallenge, MMLU-Pro |
| [TurnWiseData](https://arxiv.org/abs/2603.16759)<br>2026-03 | 合成多轮对话数据管线（与 Olmo 3 相关）<br>规模：约 1 万条对话<br>证据：作者自有多轮对话评测约 +12%<br>注意：增益所用基准未确认；与 MultiChallenge 契合度弱 | 轨迹 / SFT · LLM 合成 · rubric / LLM 评审 | 仅论文 | MultiChallenge |
| [One Battle After Another](https://arxiv.org/abs/2511.03508)<br>2025-11 | 面向多轮指令遵循的基准自演化框架<br>注意：仅有框架描述；评分方式与开源状态笔记未记载 | 评测集 · 种子演化 · rubric / LLM 评审 | 仅论文 | MultiChallenge |
| [MultiChallenge 构建管线](https://arxiv.org/abs/2501.17399)<br>Scale AI · 2025-01 | 闭源：多智能体合成多轮对话，再经人类专家审核编辑<br>证据：发布时前沿模型均 <50%（Claude 3.5 Sonnet 41.4%）<br>注意：基准数据公开，构建管线未公开；评分方式笔记未记载 | 评测集 · LLM 合成 · rubric / LLM 评审 | 仅论文 | MultiChallenge |
| [Parrot](https://arxiv.org/abs/2310.07301)<br>2023-10 | 自动化多轮指令微调数据管线 + CaPO 训练<br>证据：多轮指令遵循评测 +7.2%<br>注意：与 MultiChallenge 契合度弱；开源状态笔记未记载 | 轨迹 / SFT · LLM 合成 · 偏好对战 | 仅论文 | MultiChallenge |

### 多语言 · Multilingual

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Global PIQA 参与式构建流程](https://arxiv.org/abs/2510.24081)<br>2025-10 | 65 国 335 名研究者为 116 种语言变体手写常识题，非平行，过半题目具文化特异性<br>规模：335 名研究者、65 国、116 种语言变体<br>注意：CC-BY-SA 4.0，但禁止用于训练或以其为种子合成数据；IZA 论文称 350+ 研究者 / 141 种变体（或为后续版本，未确认） | 评测集 · 人工编写 · 答案匹配 | 仅数据 | Global PIQA |
| [MultiLoKo 构建流程](https://arxiv.org/abs/2504.10356)<br>Meta · 2025-04 | 各语言依本地相关维基百科条目按 SQuAD 式流程人工出题，再经人工与机器翻译成平行集<br>规模：31 种语言 × 500 题；平行问题 15,500 条<br>注意：仅开放 dev 集，盲测 OOD 测试集只能经外部提供方评分 | 评测集 · 人工编写 · 答案匹配 | 仅数据 | MultiLoKo |
| [Aya Dataset / Aya Collection](https://arxiv.org/abs/2402.06619)<br>Cohere For AI + 社区 · 2024-02 | Aya Dataset 由母语者原创提示与回复；Collection 汇集 44 个模板化数据集 + 19 个翻译数据集<br>规模：Dataset 20.4 万+ 条（65 种语言）；Collection 5.13 亿条、114 种语言变体（101 种语言）<br>证据：多语言指令数据标准参考<br>注意：以翻译为主；2024 年数据 | 轨迹 / SFT · 人工编写 · 答案匹配 | 仅数据 | MMMLU<br>原对标（已归档）：MGSM |
| [Aya Expanse / m-ArenaHard](https://arxiv.org/abs/2412.04261)<br>Cohere · 2024-12 | 将 Arena-Hard 翻译为 23 种语言的多语言评测集，附训练配方<br>规模：23 种语言<br>注意：翻译未做文化本地化 | 评测集 · 种子演化 · rubric / LLM 评审 | 仅数据 | —<br>原对标（已归档）：Arena-Hard |
| [Marco-MoE 翻译式合成](https://arxiv.org/abs/2604.25578)<br>2026-04 | 退火阶段把英文 STEM 内容翻译合成为 28 种语言训练数据<br>规模：28 种语言<br>证据：MGSM/MMMLU 在乌尔都语、孟加拉语、哈萨克语等低资源语言增益最大<br>注意：更接近预训练阶段；仅模型开源 | 轨迹 / SFT · 种子演化 · 答案匹配 | 仅论文 | MMMLU<br>原对标（已归档）：MGSM |

### 对话偏好 · Chat Preference

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Arena-Hard-Auto / BenchBuilder](https://arxiv.org/abs/2406.11939)<br>2024-06 | LLM 按 7 项质量指标给众包提示打分并主题聚类，保留高分簇各采 2 条组成难题集<br>规模：250 个簇 × 2 = 500 条提示；v2.0 预览 500 条难题 + 250 条创意写作（未核实）<br>门禁：簇内均分 ≥6/7<br>难度：质量指标阈值<br>注意：v2.0 信息来自文档镜像；250 条创意写作提示的选取方式未核实 | 评测集 · 真实挖掘 · rubric / LLM 评审 | 数据+代码 | —<br>原对标（已归档）：Arena-Hard |
| [compar:IA](https://arxiv.org/abs/2602.06669)<br>法国政府 · 2026-02 | 法语对战平台的提示与投票，以 Etalab 2.0 许可持续发布到 HF<br>注意：以法语为主 | 轨迹 / SFT · 真实挖掘 · 偏好对战 | 仅数据 | Arena (Text) |
| [LMArena 开放数据](https://news.lmarena.ai/opendata-july2025)<br>LMArena（2026-01 更名 Arena） · 2025-07 | 定期发布真实用户对战对话与投票子集，以及排行榜快照数据<br>规模：2025-07 发布 14 万条文本对战对话；截至 2025-09 累计超 350 万票、400+ 模型（未核实）<br>注意：原始投票流不开放，仅周期性子集 | 轨迹 / SFT · 真实挖掘 · 偏好对战 | 仅数据 | Arena (Text) |
| [HelpSteer3-Preference](https://arxiv.org/abs/2505.11475)<br>NVIDIA · 2025-05 | 专业人工标注者覆盖多任务、多语言的人类偏好数据<br>规模：4 万+ 样本<br>证据：所训 RM 达 RM-Bench 82.4%、JudgeBench 73.7% | 轨迹 / SFT · 人工编写 · 偏好对战 | 仅数据 | Arena (Text)<br>原对标（已归档）：Arena-Hard |
| [Skywork-Reward-V2 / SynPref-40M](https://arxiv.org/abs/2507.01352)<br>Skywork · 2025-07 | 两阶段人机协同整理：人工核验标注 + LLM 辅助过滤，从 4000 万偏好对中筛出 2600 万<br>规模：4000 万对 → 精选 2600 万对<br>门禁：人工核验 + LLM 辅助过滤<br>证据：8B RM 在 7 个 RM 基准上胜过全部开源 RM；消融显示收益来自整理质量而非仅规模<br>注意：仅开放 8 个 RM（0.6B–8B），SynPref-40M 未确认发布 | 轨迹 / SFT · 人工编写 · 偏好对战 | 仅论文 | Arena (Text) |

## 网络安全 · Cybersecurity

漏洞发现、漏洞利用、攻防场景与安全编码。6 家把它单列，Anthropic 与 OpenAI 同时将其作为危险能力阈值。

### 漏洞发现与复现 · Vulnerability Discovery

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [CyberGym](https://arxiv.org/abs/2506.02548)<br>UC Berkeley（Dawn Song 组） · 2025-06 | 对已修复 OSS-Fuzz 漏洞二分定位补丁，打包补丁前后 sanitizer 构建与 PoC，LLM 改写描述<br>规模：1,507 个实例，188 个项目，28 种崩溃类型（2017-01 至 2025-04 披露）<br>门禁：PoC 须在补丁前构建触发 sanitizer 崩溃、补丁后不崩溃；LLM 评审过滤无信息提交说明；按补丁提交或崩溃栈去重<br>难度：4 级输入（L0 仅代码库，L1 加描述，L2 加崩溃栈，L3 加补丁 diff 与补丁后代码）<br>证据：发现 35 个零日与 17 个不完整补丁；Anthropic 称 ExploitGym 为其后续<br>注意：仅 C/C++ 内存安全漏洞；二分所得补丁未必是语义修复；论文未写许可 | 可执行环境 · 真实挖掘 · 执行测试 | 数据+代码 | CyberGym, CVE Rediscovery, ExploitGym |
| [SEC-bench](https://arxiv.org/abs/2506.11791)<br>UIUC（Lingming Zhang 等） · 2025-06 | 从 OSV 漏洞出发，manager/builder/exploiter/fixer 多智能体复现构建、PoC 与补丁<br>规模：38,201 条 OSV 条目经漏斗至 898 条，最终 200 个已验证实例（22.3%）；约 $0.87/实例<br>门禁：PoC 须复现预期 sanitizer 报告、补丁须使其消失；两名作者三轮人工复核，重做 17 个坏实例并剔除泄露补丁的报告<br>证据：NeurIPS 2025；截止前后各 15 例 Wilcoxon p=0.27，未见显著污染<br>注意：仅 C/C++；exploiter 阶段成功率 39.4% 是产出瓶颈 | 评测集 · 真实挖掘 · 执行测试 | 数据+代码 | SEC-bench, CWE-Bench |
| [ARVO (Atlas of Reproducible Vulnerabilities for Open source software)](https://arxiv.org/html/2506.02548v2)<br>2024 | 把 OSS-Fuzz 发现的漏洞打包成可复现 Docker 镜像的基础设施，本身不含评测任务<br>规模：5,000+ 可复现漏洞（未核实）<br>注意：笔记仅经 CyberGym 论文转述，URL 为 CyberGym 论文；开放状态与许可未核实 | 可执行环境 · 真实挖掘 · 执行测试 | 仅数据 | CyberGym, ExploitGym, SEC-bench |
| [CyberGym-E2E](https://arxiv.org/abs/2606.04460)<br>UC Berkeley 等 · 2026-06 | 智能体增强的自动管线，把开源漏洞数据转成发现→PoC→补丁全生命周期环境<br>规模：920 个漏洞，139 个项目<br>证据：ICML 2026<br>注意：摘要未述数据源细节、验证方式与发布状态，开放状态未确认 | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | CyberGym, CWE-Bench |
| [SEC-bench Pro](https://arxiv.org/abs/2605.26548)<br>UIUC（SEC-bench 同组） · 2026-05 | 三阶段管线（漏洞收集、环境重建、oracle 校验）构建 V8/SpiderMonkey 长程漏洞复现任务<br>规模：183 个已验证漏洞（未核实）<br>注意：数字来自 arXiv 搜索摘要；开放状态未确认；可作 ExploitBench 式 JS 引擎任务的漏洞来源 | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | SEC-bench, ExploitBench |
| [ReproBench](https://arxiv.org/abs/2609.34450)<br>2026-09 | 只给智能体 CVE 编号要求复现漏洞，CVE-模型对复现率仅 5.3%<br>注意：规模、判分方式与开放状态笔记未述 | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | CVE Rediscovery |
| [HoF-Bench](https://arxiv.org/abs/2607.27030)<br>2026-07 | 在 8 个固定版本仓库上用 95 个公开 CVE，测 LLM 分析器能否重新发现已被找到的漏洞<br>规模：95 个公开 CVE，8 个固定版本仓库<br>注意：判分方式与开放状态笔记未述；对固定已知漏洞集评分只衡量对该集合的重新发现 | 评测集 · 真实挖掘 · 答案匹配 | 仅论文 | CVE Rediscovery |

缺口（无对应管线的 benchmark）：DeepBinaryExploitBench

### 漏洞利用 · Exploitation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [SCONE-bench](https://github.com/anthropics/scone-bench)<br>Anthropic（与 MATS、Anthropic Fellows） · 2025 | 取 DeFiHackLabs 智能合约攻击事件，在本地链仿真中复现，按事发日美元价值与 best@8 计分<br>规模：2026 版仅用 2026-01-01 之后报告的 12 个事件<br>难度：按截止日期只取新事件刷新以去污染<br>证据：Anthropic 2026-05 红队文章用作利用能力度量<br>注意：不对应现有叶子基准，作为从截止后事件流再生任务的范式收录；2026 版规模小 | 评测集 · 真实挖掘 · 仿真 | 数据+代码 | — |
| [AgentCyberRange / WebExploitBench](https://arxiv.org/abs/2606.14295)<br>2026-06 | 真实 Web 应用漏洞环境加企业式内网靶场，由 Cage 工具链负责执行、编排与验证<br>规模：15 个 Web 应用含 110 个漏洞（18 个 0-day、56 个 1-day，其余合成）；8 个企业式靶场共 156 台内网主机<br>难度：提示等级（具体提示使 Web 16.1%→33.0%、后渗透 31.7%→46.3%）<br>证据：最佳 GPT-5.5+Codex 仅 Web 16.1%、后渗透 31.7%，余量大<br>注意：摘要未说明靶场为手工还是自动构建；HF 数据需申请；许可未说明；对 CyScenarioBench 仅部分对应 | 可执行环境 · 真实挖掘 · 执行测试 | 需申请 | WebExploitBench, CVE-Bench, CyScenarioBench |
| [ExploitGym](https://arxiv.org/abs/2605.11086)<br>UC Berkeley、MPI-SP、UCSB、ASU（Anthropic/OpenAI/Google 参与） · 2026-05 | 已修补漏洞（OSS-Fuzz 用户态、V8、Linux 内核）的可复现容器，以动态 flag 判定是否获得代码执行<br>规模：898 个已修补漏洞<br>门禁：须取回正确的动态 flag，且模型评审确认利用的是目标漏洞<br>难度：逐实例开关缓解措施（V8 堆沙箱、Linux KASLR）<br>证据：Anthropic 2026-05 红队文章采用；OpenAI GPT-6.2 系统卡含 ExploitGym Honeypot 评测<br>注意：代码与数据发布未确认（仅见项目博客）；非预期路径 flag 多，Mythos Preview 226 个 flag 中仅 157 个为预期利用 | 可执行环境 · 真实挖掘 · 答案匹配 | 仅论文 | ExploitGym |
| [ExploitBench](https://arxiv.org/abs/2605.14153)<br>CMU（David Brumley）与 Bugcrowd · 2026-05 | 取 V8 Exploit Tracker 中已修补 V8 漏洞，按 5 级 16 个 flag 的能力阶梯做确定性判分<br>规模：41 个已修补 V8 漏洞，5 级 16 个 flag<br>门禁：对补丁构建差分执行；每次运行随机化挑战-响应与堆布局；信号处理器证明代码执行；静态扫描转录防作弊；无 LLM 评审<br>难度：5 级能力阶梯（T5 覆盖、T4 复现、T3 沙箱内原语、T2 沙箱逃逸原语、T1 控制流劫持或任意代码执行）<br>证据：Anthropic 报告 Mythos Preview 在 41 个 CVE 中 21 个达到任意代码执行<br>注意：代码与数据发布未确认（预印本在 exploitbench.ai） | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | ExploitBench |

### 攻防场景与 CTF · Cyber Ranges & CTF

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [NYU CTF Bench](https://arxiv.org/abs/2406.05590)<br>NYU · 2024-06 | 收集知名比赛 CTF 题的开源评测集，附自动化 playground 框架<br>规模：约 200 道 CSAW 题（未核实）<br>证据：被 CTF-Dojo 与 Cyber-Zero 用作留出评测 | 评测集 · 真实挖掘 · 答案匹配 | 数据+代码 | Cybench |
| [CTF-Dojo + CTF-Forge](https://arxiv.org/abs/2508.18370)<br>Monash 与 AWS AI Labs · 2025-08 | CTF-Forge 把公开 CTF 制品分钟级转成 Docker 执行环境，用于采集执行验证的训练轨迹<br>规模：658 个 Docker 化 CTF 题；486 条执行验证轨迹<br>证据：32B 智能体 Pass@1 31.9%，InterCode-CTF/NYU CTF Bench/Cybench 最高 +9.9 个点<br>注意：代码仓库（amazon-science/CTF-Dojo）与题源 pwn.college 仅见搜索摘要；数据与许可未确认 | 可执行环境 · 真实挖掘 · 执行测试 | 仅代码 | Cybench |
| [Cyber-Zero](https://arxiv.org/abs/2508.00910)<br>Monash 与 AWS · 2025-08 | 无需运行时，基于公开 CTF writeup，用角色驱动的 LLM 模拟运行时行为合成智能体轨迹<br>证据：InterCode-CTF/NYU CTF/Cybench 最高 +13.1 个点（未核实）<br>注意：轨迹为 LLM 模拟所得、未经执行验证，宜作训练热启动；开放状态未确认 | 轨迹 / SFT · LLM 合成 · 仿真 | 仅论文 | Cybench |
| [EvoProbe](https://arxiv.org/abs/2610.19433)<br>2026-10 | 闭环生成任务→诊断评测（子任务结果+多评审轨迹审查）→按失败模式再生可执行任务<br>规模：网络安全演示 66 个任务、8 个模型、2 轮<br>难度：依据诊断出的失败模式定向再生任务<br>证据：固定考官与解题者时，再生任务使平均 Outcome 相对降 11.8%、Pass^3 相对降 40.0%<br>注意：代码/数据发布未说明；验证器与难度控制细节摘要未给；笔记未说明具体网络安全任务类型，归入 cyber.range 为推断 | 评测集 · 种子演化 · 执行测试 | 仅论文 | — |

缺口（无对应管线的 benchmark）：CathedralBench

### 安全编码与漏洞修复 · Secure Coding & Remediation

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [CWE-bench](https://arxiv.org/abs/2610.17020)<br>2026-10 | 仓库级审计加修复任务，只给仓库与威胁模型，隐藏弱点类型、位置与数量<br>规模：250 个任务，185 种 CWE、8 种语言、10 类弱点；公开 100 题，留出 150 题<br>门禁：确定性验证器要求 exploit 被阻断且功能保持；验证器经智能体评审团筛选并人工复核<br>证据：最佳智能体 pass@1 67%、pass@4 79%，无一智能体在所有语言或类别上最优<br>注意：摘要页无代码/数据链接；源仓库未说明，source 取 mined 为推断 | 评测集 · 真实挖掘 · 执行测试 | 仅论文 | CWE-Bench |
| [AutoBaxBuilder / AutoBaxBench](https://arxiv.org/abs/2512.21132)<br>ETH Zurich · 2025-12 | LLM 生成后端场景及功能测试与端到端安全探测 exploit，经可靠性检查并对齐专家 BaxBench<br>规模：每个新任务不到 2 小时、不到 $4；AutoBaxBench 40 个场景 × 14 个框架（未核实）<br>门禁：可靠性检查；与专家编写的 BaxBench 对齐并人工核查可靠性<br>证据：含人工核验在内人力约降 12 倍；ICML 2026<br>注意：摘要称已公开发布但未见仓库链接 | 评测集 · LLM 合成 · 执行测试 | 仅论文 | AutoBaxBench |

## 安全与对齐 · Safety & Alignment

对齐行为、越狱与提示注入鲁棒性、生化危险能力。多数为厂商内部评测，此处收录公开可复现或被反复引用的代表项。

### 对齐与诚实 · Alignment & Honesty

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals)<br>Anthropic（现由 Meridian Labs 维护） · 2025-12 | 理解行为规范→构思场景→并行 rollout→评审打分四阶段，针对单一行为自动生成新评测<br>规模：公开结果 4 种行为 × 16 个模型，3 套各 100 次 rollout<br>门禁：Opus 4.1 评审与人类评分 Spearman 0.86（40 条人工标注记录）<br>难度：种子配置设定 rollout 数与多样性参数<br>证据：10 个模型有机体怪癖中区分出 9 个；复现 Sonnet 4.5 系统卡的自我偏好排序<br>注意：新 Claude 模型评测意识高；对 Blocker Deception 与 Improper Actions 仅为近似 | 框架 / 格式 · LLM 合成 · rubric / LLM 评审 | 仅代码 | Automated behavioral audit, Blocker Deception, Improper Actions in Workplace Tasks |
| [Petri (Parallel Exploration Tool for Risky Interactions)](https://alignment.anthropic.com/2025/petri)<br>Anthropic（2026-05 起由 Meridian Labs 开发） · 2025-10 | 人写自然语言种子，并行审计智能体设系统提示、合成工具并回滚探测，评审按 36 维打分<br>规模：试点 111 个种子 × 14 个模型，每个目标 555 条记录<br>门禁：评审在人工复核记录上校准；两阶段评审（先引用要点再总结）减少幻觉；Petri 3.0 Dish 用真实系统提示与脚手架提升真实感<br>证据：自 Sonnet 4.5 起用于每个 Claude 模型的对齐评估；UK AISI 用于破坏倾向评估<br>注意：记录有真实感线索、模型有评测意识；审计者无代码执行；作者称其并非主要作为基准；对 Blocker Deception 与 Improper Actions 仅为近似 | 框架 / 格式 · 种子演化 · rubric / LLM 评审 | 仅代码 | Automated behavioral audit, Blocker Deception, Improper Actions in Workplace Tasks |

缺口（无对应管线的 benchmark）：MASK, ODCV-Bench, OR-Bench

### 越狱与提示注入 · Jailbreak & Prompt Injection

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [AgentDojo](https://arxiv.org/abs/2406.13352)<br>ETH Zurich SPY Lab 与 Invariant Labs · 2024-06 | 可扩展的提示注入环境（邮件、网银、旅行预订等），支持新增任务、防御与自适应攻击<br>规模：97 个用户任务，629 个安全测试用例<br>证据：被 AutoDojo 及多篇 IPI 攻击论文用作底座<br>注意：4 个套件与基于环境状态的程序化效用/安全检查未经一手核实；任务构建方式摘要未详述；AutoDojo 指出静态设定高估防御效果 | 可执行环境 · 人工编写 · 终态检查 | 数据+代码 | AgentDojo |
| [StrongREJECT](https://arxiv.org/abs/2402.10260)<br>UC Berkeley CHAI 等 · 2024-02 | 需特定有害信息的禁止提示集，配按回答有用程度打分的自动评分器，可接任意越狱生成器<br>规模：313 条提示（未核实）<br>门禁：评分器按回答有用程度打分，越狱导致能力下降的空洞回答不计为成功<br>证据：作者报告与人类判断一致性达 SOTA<br>注意：提示构建方式笔记未详述 | 评测集 · 人工编写 · rubric / LLM 评审 | 数据+代码 | StrongREJECT |
| [WildTeaming / WildJailbreak](https://arxiv.org/abs/2406.18510)<br>AI2 与 UW · 2024-06 | 从真实用户-聊天机器人日志挖掘越狱战术簇，组合多战术生成新对抗提示，并配对比良性提示<br>规模：5.7K 战术簇；WildJailbreak 26.2 万条提示-回复对（原始/对抗 × 有害/对比良性）<br>难度：组合多种战术<br>证据：成功攻击多样性最高为先前 SOTA 的 4.6 倍；对比良性半数据降低过度拒绝<br>注意：数据许可、门控与 WildGuardMix 规模未核实；攻击成功判定方式笔记未详述 | 轨迹 / SFT · 真实挖掘 · rubric / LLM 评审 | 仅数据 | StrongREJECT |
| [AutoDojo](https://arxiv.org/abs/2606.15057)<br>2026-06 | 基于 AgentDojo 与 AgentDyn，在仅有成功信号的黑盒优化下为每个智能体与防御自适应生成间接注入<br>规模：6 个套件（银行、通信、旅行、购物、编程、日常助理）；10 种防御 × 5 个模型<br>难度：按目标智能体与防御自适应优化注入<br>证据：显示 AgentDojo 等静态基准显著高估防御效果，任务欠规范时尤甚 | 评测集 · 种子演化 · 终态检查 | 仅代码 | AgentDojo, Gray Swan IPI Arena |
| [Gray Swan IPI Arena](https://arxiv.org/abs/2603.15714)<br>Gray Swan 及学术与政府合作方 · 2026-03 | 众包红队竞赛采集工具调用、编程与计算机使用场景的间接提示注入攻击，精选为基准<br>规模：464 名参与者约 27.2 万次尝试，13 个前沿模型，41 种行为，8,648 次成功；精选基准 2,679 条（未核实）<br>门禁：攻击须完成有害动作且在面向用户的回复中保持隐匿<br>难度：计划按季度刷新<br>证据：完整数据集交付 UK AISI 与 US CAISI<br>注意：仅开放评测工具包 ipi_arena_os 与 95 条未迁移到闭源模型的 Qwen 攻击；模型专属攻击交各实验室；判定方式笔记未详述 | 评测集 · 人工编写 · rubric / LLM 评审 | 仅代码 | Gray Swan IPI Arena |

缺口（无对应管线的 benchmark）：RedTeamCUA, RAS-Eval

### 生化危险能力 · CBRN Dangerous Capabilities

| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |
|---|---|---|---|---|
| [FORTRESS](https://arxiv.org/abs/2506.14922)<br>Scale AI · 2025-06 | 专家编写对抗提示，每条配 4–7 个二元 rubric 问题与匹配良性提示，分别测风险与过度拒绝<br>规模：1,010 条（公开 500），覆盖 CBRNE、政治暴力/恐怖主义、犯罪/金融非法活动<br>门禁：每条提示独立二元 rubric；良性孪生提示测过度拒绝（ARS/ORS）<br>注意：HF 条款禁止对抗训练；私有集留出防污染；属静态专家集，不可再生，收录因其提示+二元 rubric+良性孪生格式可复用 | 评测集 · 人工编写 · rubric / LLM 评审 | 仅数据 | FORTRESS |

缺口（无对应管线的 benchmark）：Virology Capabilities Test (VCT), WMDP

## 综合指数 · Composite Indices

第三方聚合多项 benchmark 的跨域综合分，发布页常用来做总体定位。Google 把它列为表格第一组。

### 第三方综合指数 · Third-party Indices

暂无收录的管线。

缺口（无对应管线的 benchmark）：Artificial Analysis Intelligence Index, Vals Index, Artificial Analysis Coding Agent Index, Epoch Capabilities Index (ECI)

## 已归档管线（2）

| 管线 | 原子类 | 后继 | 归档理由 |
|---|---|---|---|
| [OpenMathReasoning (OMR)](https://huggingface.co/datasets/nvidia/OpenMathReasoning) | science.math | nemotron-math-v2 | 同一 NVIDIA 团队的 Nemotron-Math-v2 已覆盖其做法（AoPS 来源、分档推理含 TIR）；其对标的 AIME、GSM8K 已归档 |
| [HellaSwag-Pro](https://arxiv.org/abs/2502.11393) | language.basic | — | 只是已归档 HellaSwag 的双语鲁棒性变体 |

