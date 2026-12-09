# 他们的知识库与我们两棵树的对齐

> 来源：[Prism-Shadow/AutoBench-Knowledge-Base](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base)（main，2026-12-07 推送），抓取于 2026-12-08。由 `python3 atlas/kb_align/align.py` 从 `atlas/kb_align/alignment.yaml` 生成，勿手改。

## 结论

- 他们共 **94 条非空表格行**，去重后 **89 个独立作品**；64 个有精读笔记。类型：评测 60、管线 13、方法 11、科研系统 2、帖子 3。
- 与我们已有条目对上 **34** 个，我们没有的 **55** 个。
- 判定：前沿 **15**、前沿候选 **14**、保留 **46**、删除 **14**。
- 同一规则用到我们自己的树：归档 **20** 个 benchmark（legacy 17 个 + 不再被引用的 saturated 3 个），GPQA Diamond 仍被 5 家列出，保留并标饱和。
- **已落到两棵树（2026-12-08）**：`taxonomy.yaml` 现有 **189** 个 benchmark（我们保留 160 + 新增 29，标 `via: abkb`），归档的 20 个移到文件末尾 `archive`；`pipelines.yaml` 新增 13 条管线 / 方法，归档 2 条。2 个科研系统（AutoAutoResearch (rekursiv.ai)、First Steps Toward Automated AI Research (Recursive)）两棵树都放不下，留在本文件等新 KB 的 system 类型。
- 管线对标边：85 条管线指向归档 benchmark 的边移入 `mirrors_archived`；只有 SWE-bench Verified / Multilingual 的边（25 条管线）同时改挂到 SWE-bench Pro，因为任务格式相同；其余边不改挂，旧 benchmark 上的增益不能当作后继上的增益。现在 **32 条**管线只剩归档边（见文末）。

## 判定规则

- **前沿**：我们的树标为 frontier，即出现在 2026 下半年旗舰模型发布评测表中。
- **前沿候选**：2025-12 及以后发布的评测，尚未进入旗舰表；收录并观察。
- **保留**：仍有价值。包括仍在维护或广泛使用的评测、谱系源头或仍为参照的管线、构造 / 审计 / 打分方法。
- **删除**：满足其一：(1) 饱和或已被旗舰表弃用，且 KB 里已保留更新更难的同方向后继；(2) 一手来源不可访问或不是实质性工作。删除只是移出活跃集，每条都记了后继，进归档清单，不会无痕消失。

说明：判定以我们 2026-12 整理的 9 家旗舰发布表为准；前沿候选的区分度大多只有论文自述，标了 `check` 的条目需要人工确认。

## 前沿：已在我们树中、旗舰表在用（15）

| 作品 | 类型 | 日期 | 引用 | 他们的位置 | 我们的条目 | 落位 | 理由 |
|---|---|---|---|---|---|---|---|
| [FrontierMath (incl. Erdős)](https://arxiv.org/abs/2411.04872) | bench | 2024-11-07 | 292 | 15#3 | `bench:frontiermath` |  | 我们已收录；合并 |
| [PaperBench](https://arxiv.org/abs/2504.01848) | bench | 2025-04-02 | 441 | 08#4 | `bench:paperbench`, `pipe:paperbench-rubric` |  | 我们已收录；合并 |
| [MathArena](https://arxiv.org/abs/2505.23281) | bench | 2025-05-29 | 445 | 15#4 | `bench:matharena-apex`, `pipe:matharena-apex-recipe`, `pipe:matharena-arxivmath` |  | 我们收录 Apex 及两条管线；合并为 MathArena 家族 |
| [τ²-bench](https://arxiv.org/abs/2506.07982) | bench | 2025-06-09 | 853 | 07#8 | `bench:tau-bench` |  | 我们已收录（τ²/τ³-Banking）；合并 |
| [WideSearch](https://arxiv.org/abs/2508.07999) | bench | 2025-08-11 | 87 | 12#3 | `bench:widesearch` |  | 我们已收录；合并 |
| [CritPt v2](https://arxiv.org/abs/2509.26574) | bench | 2025-09-30 | 35 | 15#5 | `bench:critpt`, `pipe:critpt-construction` |  | 我们已收录；合并 |
| [Terminal-Bench 4.0 / 4.1](https://arxiv.org/abs/2601.11868) | bench | 2026-01-17 | 850 | 06#5 | `bench:terminal-bench` |  | 我们已收录（2.1~4.1）；合并 |
| [DeepSearchQA](https://arxiv.org/abs/2601.20975) | bench | 2026-01-28 | 73 | 12#2 | `bench:deepsearchqa` |  | 我们已收录；合并 |
| [BankerToolBench](https://arxiv.org/abs/2604.11304) | bench | 2026-04-13 | 5 | 01#3 | `bench:banker-tool-bench`, `pipe:bankertoolbench-gandalf` |  | 我们已收录且在旗舰表中；合并 |
| [SpreadsheetBench 2](https://arxiv.org/abs/2606.29955) | bench | 2026-06-29 | 22 | 05#2 | `bench:spreadsheetbench` |  | 我们已收录（version 2）；合并 |
| [SWE-bench Pro V2](https://arxiv.org/abs/2610.24206) | bench | 2026-10-16 | 9 | 06#4 | `bench:swe-bench-pro`, `pipe:swe-bench-pro-pipeline` |  | 我们已收录 SWE-bench Pro；补充 V2 版本号（公开集 642 题，另报 HARD-51） |
| [RSIBench-Infra](https://arxiv.org/abs/2611.24395) | bench | 2026-11-18 | 0 | 09#6 | `bench:rsi-infra-bench`, `pipe:rsibench-infra` |  | 2026-11，训练/推理基础设施跨栈优化，最多 32 张异构加速卡；我们早先的管线调研已把它认作 MiniMax 所列 RSI-Infra Bench 的最接近项，合并而不新增 **待核：**名称不完全一致；树里 rsi-infra-bench 的主页 ai4ai-for-anything.github.io 现为 ResearchBoost 页面，与 rsibench-infra.github.io 不同，同一性仍待确认 |
| [FrontierCode 2.0](https://cognition.com/blog/frontier-code-2.0) | bench |  |  | 06#3 | `bench:frontiercode` |  | 我们已收录；合并 |
| [GDPx](https://gdpx.semianalysis.com/) | bench |  |  | 08#2 | `bench:gdpx` |  | 我们已收录；合并 |
| [BrowseComp-Plus](https://aclanthology.org/2026.acl-long.1023/) | bench |  |  | 12#1 | `bench:browsecomp` |  | BrowseComp 的固定语料版（10 万文档快照 + 难负例），可复现地评测深度检索；作为 browsecomp 家族变体合并 |

## 前沿候选：新评测，尚未进旗舰表（14）

| 作品 | 类型 | 日期 | 引用 | 他们的位置 | 我们的条目 | 落位 | 理由 |
|---|---|---|---|---|---|---|---|
| [DAComp-DA](https://arxiv.org/abs/2512.04324) | bench | 2025-12-03 | 24 | 04#2 | 新增 `bench:dacomp` | work.data | 2025-12 字节 Seed 全生命周期数据智能评测（数仓工程 + 开放式分析），同方向最新 |
| [Finch (FinWorkBench)](https://aclanthology.org/2026.findings-acl.523/) | bench | 2025-12-15 | 15 | 05#5 | 新增 `bench:finch` | work.finance | 2025-12，真实企业财会工作空间（172 个跨表格/邮件/PDF 长流程），发布时用于评测前沿模型 |
| [ODCV-Bench](https://arxiv.org/abs/2512.20798) | bench | 2025-12-23 | 21 | 18#5 | 新增 `bench:odcv-bench` | safety.alignment | 2025-12，40 个持久化 Docker 运维场景，考在结果压力下是否违反约束 |
| [FlashInfer-Bench](https://arxiv.org/abs/2601.00227) | bench | 2026-01-01 | 51 | 09#4 | 新增 `bench:flashinfer-bench` | airnd.systems | 2026-01，从 1,600 条真实 SGLang 负载挖出 41 个算子任务，可零侵入上线；引用 51 |
| [SOL-ExecBench](https://arxiv.org/abs/2603.19173) | bench | 2026-03-19 | 38 | 09#5 | 新增 `bench:sol-execbench` | airnd.systems | 2026-03 NVIDIA，B200 上 235 个内核任务，用光速上界打分取代失真的相对加速比 |
| [OmegaUse-OfficeVal](https://arxiv.org/abs/2607.27155) | bench | 2026-07-29 | 4 | 07#4 | 新增 `bench:omegause-officeval` | work.office | 2026-07 百度长流程办公评测，100 项真实需求（人工平均 2.32 小时），按工时与估价加权 |
| [EvoCowork](https://arxiv.org/abs/2610.14828) | bench | 2026-10-10 | 1 | 07#2,14#1 | 新增 `bench:evocowork` | work.office | 2026-10，240 项 PPT/Word/Excel/跨文档任务，原子 rubric + 确定性 judge |
| [VerifierBench](https://arxiv.org/abs/2610.28679) | bench | 2026-10-19 | 2 | 19#13 | 新增 `bench:verifierbench` | airnd.mle | 2026-10，评"生成可执行 verifier"的能力（6 个基准 222 任务 4,993 个候选），正对应我们管线里的 verifier 环节 |
| [FrontierPhysics](https://arxiv.org/abs/2611.06910) | bench | 2026-11-04 | 1 | 15#1 | 新增 `bench:frontierphysics` | science.agentic | 2026-11，42 位物理研究者用本人原研项目出的 56 道端到端科研任务，经 182→56 双审 |
| [Embodied First Exam](https://arxiv.org/abs/2611.12177) | bench | 2026-11-09 | 5 | 23#1 | 新增 `bench:embodied-first-exam` | engineering.robotics | 2026-11，Harbor 容器化机器人评测，35 套件 47 种机器人 1,156 任务 |
| [SWE-CoWork](https://arxiv.org/abs/2611.20218) | bench | 2026-11-15 | 0 | 07#5 | 新增 `bench:swe-cowork` | coding.swe | 2026-11 组织级协同软件工程（101 仓库、每题 26 位规则驱动数字同事）；据其笔记头部 F2P 约 63%、整题通过不足 8%，区分度高 |
| [SpecEngineeringBench](https://arxiv.org/abs/2611.32973) | bench | 2026-11-24 | 0 | 06#1 | 新增 `bench:specengineeringbench` | coding.swe | 2026-11，只给中立 PRD、去掉 issue 线索，考察自主写测试与多缺陷定位（78 仓库 531 个共存缺陷） |
| [FrontierCowork](https://arxiv.org/abs/2611.41685) | bench | 2026-11-30 | 0 | 07#3,08#1,14#2 | 新增 `bench:frontiercowork` | work.general | 2026-11，6 大领域 120 项 Harbor 专业交付任务；在他们 3 张表里重复出现，合并为一条 |
| [AgenticRL-Bench](https://agenticrl-bench.env-lab.ai/) | bench |  |  | 17#1 | 新增 `bench:agenticrl-bench` | airnd.training | 2026，22 个来自真实 agentic RL 事故的 Harbor 任务，考 agent 能否做 agentic RL **待核：**无 arXiv 版本，只有站点与代码 |

## 保留（46）

| 作品 | 类型 | 日期 | 引用 | 他们的位置 | 我们的条目 | 落位 | 理由 |
|---|---|---|---|---|---|---|---|
| [LiveCodeBench](https://arxiv.org/abs/2403.07974) | bench | 2024-03-12 | 2794 | 06#10 | `bench:livecodebench` |  | 我们标 active（仍常用但不在旗舰表）；与 LiveCodeBench Pro 合并为家族条目 |
| [OR-Bench](https://arxiv.org/abs/2405.20947) | bench | 2024-05-31 | 336 | 18#1 | 新增 `bench:or-bench` | safety.alignment | 过度拒答评测（8 万条看似有害的良性提示 + Hard-1K），KB 中没有同类替代；引用 336 |
| [AgentDojo](https://arxiv.org/abs/2406.13352) | bench | 2024-06-19 | 160 | 18#2 | `bench:agentdojo`, `pipe:agentdojo-envs` |  | 我们标 active；合并 |
| [TheAgentCompany](https://arxiv.org/abs/2412.14161) | bench | 2024-12-18 | 445 | 07#7 | 新增 `bench:theagentcompany` | work.general | 2024-12，175 项模拟公司任务（GitLab/ownCloud/RocketChat + 数字同事）；不在 2026 旗舰表，但其自托管公司环境仍是可复用的环境资产，按环境保留 |
| [KernelBench](https://arxiv.org/abs/2502.10517) | bench | 2025-02-14 | 365 | 09#1 | `bench:kernelbench` |  | 我们标 active；合并 |
| [TritonBench](https://arxiv.org/abs/2502.14752) | bench | 2025-02-20 | 117 | 09#2 | 新增 `bench:tritonbench` | airnd.systems | Triton 内核生成专项（真实开源内核 + PyTorch 对齐算子），KB 中没有可替代的 Triton 评测 |
| [SeePhys / SeePhys Pro](https://arxiv.org/abs/2505.19099) | bench | 2025-05-25 | 42 | 15#6 | 新增 `bench:seephys` | multimodal.reasoning | 需从图中读取信息的物理题（2,000 题），Pro 用模态切换验证是否真用了图；补视觉物理推理 **待核：**是否仍有区分度未核实 |
| [RedTeamCUA (RTC-Bench)](https://arxiv.org/abs/2505.21936) | bench | 2025-05-28 | 63 | 18#3 | 新增 `bench:redteamcua` | safety.robustness | OS 虚拟机 + Docker 网页副本混合沙箱，864 项 computer-use agent 对抗测试；补 CUA 安全 |
| [LiveCodeBench Pro](https://arxiv.org/abs/2506.11928) | bench | 2025-06-13 | 71 | 06#6 | `bench:livecodebench`, `pipe:livecodebench-pro` |  | 我们已收录；与 LiveCodeBench 合为一个家族条目，Pro 为难度更高的现行版本 |
| [RAS-Eval](https://arxiv.org/abs/2506.15253) | bench | 2025-06-18 | 21 | 18#4 | 新增 `bench:ras-eval` | safety.robustness | 真实工具上的 1,000 项容器化安全任务，用 LTL 规格判定 **待核：**Semantic Scholar 上该编号标题为《Specification-based Security Evaluation of Real-World Agents Tool-Call…》，与 RAS-Eval 名称不一致，需确认是否同一工作 |
| [DABstep](https://arxiv.org/abs/2506.23719) | bench | 2025-06-30 | 59 | 05#8 | 新增 `bench:dabstep` | work.data | HF 与 Adyen 维护官方榜单，真实支付风控数据 + 业务手册的多步数据分析，被 DS-STAR 等 data agent 工作采用 |
| [MultiKernelBench](https://arxiv.org/abs/2507.17773) | bench | 2025-07-20 | 56 | 09#3 | 新增 `bench:multikernelbench` | airnd.systems | 多平台内核（CUDA/AscendC/Pallas）评测，补跨硬件维度 |
| [IMO-Bench](https://arxiv.org/abs/2511.01846) | bench | 2025-11-03 | 107 | 15#2 | `bench:imo-bench`, `pipe:deepmind-imo-bench` |  | 我们标 active；合并 |
| [BizFinBench.v2](https://arxiv.org/abs/2601.06401) | bench | 2026-01-10 | 3 | 01#1 | 新增 `bench:bizfinbench` | work.finance | 真实中美股票用户提问挖出的双语金融题集，数据来源有价值；以单轮问答为主，不是 2026 金融前沿的交付物型评测 |
| [TSRBench](https://arxiv.org/abs/2601.18744) | bench | 2026-01-26 | 23 | 04#4 | 新增 `bench:tsrbench` | work.data | 2026-01 多模态时间序列推理，4,125 题；我们两棵树都没有时间序列能力，补位 |
| [Claw-Eval](https://arxiv.org/abs/2604.06132) | bench | 2026-04-07 | 79 | 07#6 | 新增 `bench:claw-eval` | agents.general | 2026-04，300 项人工核验任务（含 38 项模拟用户多轮），兼评安全与多次运行稳健性；引用 79，上升快 **待核：**是否已进入国产模型 2026 下半年发布表未核实，若已进入应升为 frontier |
| [MediaStormBench-CameraLog](https://arxiv.org/abs/2611.32172) | bench | 2026-11-24 | 0 | 22#1 | 新增 `bench:mediastormbench-cameralog` | multimodal.video | 小众的摄像机 Log 曲线识别；作为评测意义有限，主要价值是"从一个公式代码库同时导出正负样例与解析基线"的构造方法 |
| [TableAgent-Bench](https://proceedings.mlr.press/v306/huang26cf.html) | bench |  |  | 05#3 | 新增 `bench:tableagent-bench` | work.data | ICML 2026 多轮交互式表格问答 + 10 工具沙箱，2,275 张工业表；比单轮表格 QA 更接近 agent 场景 **待核：**未找到 arXiv 版本，发表时间按 ICML 2026 计 |
| [BFCL](https://proceedings.mlr.press/v267/patil25a.html) | bench |  |  | 07#10 | `bench:bfcl` |  | 我们标 active（v4）；合并 |
| [AgencyBench](https://aclanthology.org/2026.acl-long.337/) | bench |  |  | 08#3 | 新增 `bench:agencybench` | agents.general | ACL 2026，32 场景 138 任务，单场景约 90 次工具调用、上下文达百万 token，按交付物评分 **待核：**发布时间与区分度未核实 |
| [ViDoRe V3](https://aclanthology.org/2026.acl-long.755/) | bench |  |  | 12#5 | 新增 `bench:vidore-v3` | multimodal.chart | 视觉文档检索的标准评测最新版（10 领域 2.6 万页 6 语言）；评的是检索系统而非对话模型，需在树里挂到文档子域并标注 **待核：**我们的树没有"检索/嵌入"子域，是否新增 |
| [metabench (IRT sparse)](https://arxiv.org/abs/2407.12844) | method | 2024-07-04 | 60 | 19#2 | 新增 `pipe:metabench-irt` | infra.autobench | 用 IRT Fisher 信息从 6,875 个模型的作答里挑稀疏题集，Eval 层的选题技术 **待核：**与我们的 pipe:metabench-harness（arXiv 2609.33411）同名不同作，匹配时不要合并 |
| [AI Can Learn Scientific Taste](https://arxiv.org/abs/2603.14473) | method | 2026-03-15 | 16 | 20#1 | 新增 `pipe:scientific-taste` | airnd.mle | 用同领域同期引用对构造"科研品味"监督，开放式选题的奖励信号来源 |
| [Soft-SVeRL (Cohere)](https://arxiv.org/abs/2605.28561) | method | 2026-05-27 | 2 | 19#6 | 新增 `pipe:soft-sverl` | infra.recipe | 把半开放指令离线拆成冻结的原子 checklist 做软奖励，rubric 类 verifier 的代表做法 |
| [BenchHarness](https://arxiv.org/abs/2606.06462) | method | 2026-06-04 | 8 | 19#7 | `pipe:benchmark-agent` |  | 我们已作为管线收录；合并 |
| [EnvAudit](https://arxiv.org/abs/2606.16062) | method | 2026-06-14 | 9 | 19#4 | 新增 `pipe:envaudit` | infra.autobench | 2026-06，以金标执行为锚审计并加固代码 / Harbor 环境，筛掉弱测试、清洗可被 reward hack 的 RL 轨迹；正是我们管线 gate 环节要的工具 |
| [SPADE](https://arxiv.org/abs/2608.19197) | method | 2026-08-19 | 18 | 19#11 | `pipe:spade` |  | 我们已收录；合并 |
| [TraceDance](https://arxiv.org/abs/2609.33295) | method | 2026-09-27 | 3 | 19#10 | 新增 `pipe:tracedance` | infra.autobench | 从 25.2 万条部署轨迹按需挖异常行为造评测，不需重放环境；mined 类管线 |
| [AutoBenchmark (Meta RAM)](https://arxiv.org/abs/2610.38882) | method | 2026-10-28 | 0 | 19#1 | `pipe:meta-autobenchmark` |  | 我们已作为管线收录；结论（需细粒度规格 + 只读语料才能破饱和）是 AutoBench 的核心证据 **待核：**Semantic Scholar 上该编号标题为《Aligning Autoresearch - Co-Improvement between Agents and Humans》，需确认 AutoBenchmark 是否为该论文的一部分 |
| [Benchmarks' Last Exam](https://arxiv.org/abs/2611.27622) | method | 2026-11-20 | 0 | 19#9 | 新增 `pipe:benchmarks-last-exam` | infra.autobench | 审计 86 个基准寿命，2026 年半衰期降到 3.8 个月；"bench of bench"的直接证据，也是判定淘汰的依据 **待核：**与我们的 bench:agents-last-exam 名字相近但不是同一工作 |
| [EvalOpt](https://arxiv.org/abs/2612.02431) | method | 2026-12-01 | 0 | 19#8 | 新增 `pipe:evalopt` | infra.autobench | 2026-12，用人类反馈演化开放任务评测器，Eval 层直接相关；他们只在 judge 库有笔记 |
| [gbench (Google DeepMind)](https://github.com/google-deepmind/gbench) | method |  |  | 19#3 | 新增 `pipe:gbench` | infra.env | DeepMind 的统一评测与服务 harness（进度中继、双 UID 隔离沙箱），Control 层参考 |
| [SWE-Gym](https://arxiv.org/abs/2412.21139) | pipe | 2024-12-30 | 493 | 06#2,21#4 | `pipe:swe-gym` |  | 首个开放 SWE 训练环境集，管线谱系的根；他们放在代码评测表里，按管线归类 |
| [Multi-SWE-bench](https://arxiv.org/abs/2504.02605) | pipe | 2025-04-03 | 250 | 06#8 | `pipe:multi-swe-rl` |  | 合并为 Multi-SWE-RL 管线条目；作为评测不在 2026 下半年旗舰表中 |
| [SWE-smith](https://arxiv.org/abs/2504.21798) | pipe | 2025-04-30 | 439 | 21#10 | `pipe:swe-smith` |  | 我们已收录；合并 |
| [SWE-bench-Live](https://arxiv.org/abs/2505.23419) | pipe | 2025-05-29 | 117 | 06#7 | `pipe:swe-bench-live` |  | 按训练截止日期取新题的持续更新管线；评测侧随 SWE-bench 家族归档 |
| [OpenThoughts3](https://arxiv.org/abs/2506.04178) | pipe | 2025-06-04 | 290 | 21#9 | `pipe:openthoughts3` |  | 1,000+ 次受控消融得出的推理数据配方，仍是配方类参照；后续 OpenThoughts-Agent 另有条目 |
| [Agent World Model](https://arxiv.org/abs/2602.10090) | pipe | 2026-02-10 | 90 | 21#7 | `pipe:awm` |  | 我们已收录；合并 |
| [NeMo Data Designer](https://arxiv.org/abs/2609.17699) | pipe | 2026-09-15 | 1 | 21#6 | 新增 `pipe:nemo-data-designer` | infra.framework | NVIDIA 声明式列依赖 DAG 合成框架，Apache-2.0；我们有 NeMo Curator/Gym 但没有它 |
| [CoworkEnv](https://arxiv.org/abs/2610.24960) | pipe | 2026-10-18 | 1 | 07#1,21#1 | 新增 `pipe:coworkenv` | work.office | 2026-10，12 服务 Harbor 协作环境合成框架，SFT 示范收集与在线 RL 共用一套 runtime；新管线 |
| [EnvOpt](https://arxiv.org/abs/2611.41901) | pipe | 2026-11-30 | 0 | 21#5 | `pipe:envopt` |  | 我们已收录；合并 |
| [FinMathBench](https://doi.org/10.1609/aaai.v40i37.40358) | pipe |  |  | 01#2 | 新增 `pipe:finmathbench` | work.finance | 148 个公式驱动的程序化出题器（参数随机化、Mask-for-Solve 反解），按管线收录；作为评测本身不前沿 |
| [FreshStack](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) | pipe |  |  | 12#4 | 新增 `pipe:freshstack` | agents.search | 面向新技术领域的 RAG 评测工厂（GitHub 快照 + 多检索器 oracle 池化，约 270 美元一套），按管线收录 |
| [SWE-Craft](https://openreview.net/forum?id=JtQbtZVoHo) | pipe |  |  | 19#12 | 新增 `pipe:swe-craft` | coding.swe | 用代码属性图定位 agent 弱点并定向合成任务；只有 OpenReview 版本 |
| [AutoAutoResearch (rekursiv.ai)](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) | system |  |  | 20#2 | 新（未落树） | airnd.training | 开源多 agent 科研栈，3 天 6,164 次实验；其"继承配方混淆可解释 97.8%~100% 表观收益"的警告对 Evol 层很重要 |
| [First Steps Toward Automated AI Research (Recursive)](https://github.com/recursive-org/first-steps-toward-automated-ai-research) | system |  |  | 20#3 | 新（未落树） | airnd.training | 通用多线程开放式 AI 研究系统，提出三条基准准则 **待核：**只有博客与代码，没有论文 |

## 删除（14）

| 作品 | 类型 | 日期 | 引用 | 他们的位置 | 我们的条目 | 后继 | 理由 |
|---|---|---|---|---|---|---|---|
| [OTT-QA](https://arxiv.org/abs/2010.10439) | bench | 2020-10-20 | 296 | 05#9 | — | BrowseComp-Plus | 2020 开放域表格+文本问答，属检索 QA 早期经典，已无前沿区分度 |
| [HiTab](https://aclanthology.org/2022.acl-long.78/) | bench | 2021-08-15 | 297 | 05#6 | — | TableAgent-Bench | 2021/ACL 2022 层级表格问答经典，已无前沿区分度 |
| [SWE-bench (Verified / Multilingual / Multimodal)](https://arxiv.org/abs/2310.06770) | bench | 2023-10-10 | 5369 | 06#9 | `bench:swe-bench-verified`, `bench:swe-bench-multilingual` | bench:swe-bench-pro | Verified 头部已超 80%，他们的表格附了 OpenAI 停用 Verified 的说明链接；我们树里 Verified 为 saturated、Multilingual 为 legacy；保留为 SWE-bench Pro 的前身 |
| [BigCodeBench](https://arxiv.org/abs/2406.15877) | bench | 2024-06-22 | 828 | 06#11 | `bench:bigcodebench` | bench:aider-polyglot, bench:livecodebench | 我们标 legacy，只见于 DeepSeek 基座表；函数级代码生成整体已被仓库级 agentic 评测取代 |
| [ToolSandbox](https://arxiv.org/abs/2408.04682) | bench | 2024-08-08 | 450 | 07#9 | — | bench:tau-bench, bench:bfcl | 2024-08 有状态对话工具评测，已被 τ²/τ³-bench 与 BFCL v4 多轮部分取代，2026 旗舰表未见 |
| [TableBench](https://arxiv.org/abs/2408.09174) | bench | 2024-08-17 | 202 | 05#1 | — | TableAgent-Bench, SpreadsheetBench 2 | 2024-08 单轮表格问答，他们记录的采用方是 2024 年的 Qwen2.5-Coder 报告；被多轮、交付物型表格评测取代 |
| [DSBench-DA](https://arxiv.org/abs/2409.07703) | bench | 2024-09-12 | 161 | 04#1 | — | DAComp-DA, DABstep | 2024-09 发布，2026 旗舰表与主流榜单不再使用；同方向已有更新更难的 DAComp-DA、DABstep |
| [MiMoTable](https://arxiv.org/abs/2412.11711) | bench | 2024-12-16 | 24 | 05#4 | — | SpreadsheetBench 2, Finch | 2024-12 电子表格问答，引用 24；被 SpreadsheetBench 2 与 Finch 的长流程工作簿任务取代 |
| [DataSciBench](https://arxiv.org/abs/2502.13897) | bench | 2025-02-19 | 80 | 04#3 | — | DAComp-DA | 2025-02，222 题，引用与使用都少；被 DAComp-DA 覆盖。其 Task-Function-Code 半自动验真做法并入技术条目 |
| [T²-RAGBench](https://aclanthology.org/2026.eacl-long.8/) | bench | 2025-06-04 | 5 | 05#7 | — | bench:officeqa-pro, Finch | 2025-06 金融财报文本+表格 RAG 单轮问答，引用 5；财报文档问答已由 OfficeQA Pro 与 Finch 覆盖 |
| [大bench时代生存指南（从 agent 轨迹造 Terminal-Bench 级题目）](https://x.com/JamesZhu1102/status/2126350662892138733) | essay |  |  | 19#5 | — | technique:trajectory-to-task | 原 X 帖受限无法核验；"Find-Cut-Setup-Run 从失败日志切题"的做法并入技术条目，不单独成条 |
| [什么是好的数据 Taste?（DatumWell）](https://x.com/allen_datumwell/status/2123813175644782633) | essay |  |  | 21#2 | — |  | 原 X 帖受限，笔记靠站点旁证重构；观点性内容，不单独成条 |
| [Agent 环境合成收敛为 Recipe + Runtime](https://xhslink.cn/o/1NiK7fJbNnM) | essay |  |  | 21#3 | — | technique:recipe-runtime, pipe:harbor | 小红书短链已 404，原文不可访问；"Recipe 与 Runtime 解耦"的范式由 Harbor、EnvOpt、CoworkEnv 等条目承载 |
| [AIMO-2 / OpenMathReasoning](https://arxiv.org/abs/2504.16891) | pipe | 2025-04-23 | 195 | 21#8 | `pipe:openmathreasoning` | pipe:nemotron-math-v2 | 同一 NVIDIA 团队已发布 Nemotron-Math-v2（AoPS + StackExchange、分档推理含 TIR），覆盖其做法；其对标的 AIME/GSM8K 也在归档之列 |

## 我们树中按同一规则归档的 benchmark（20）

| id | 原状态 | 后继 | 理由 |
|---|---|---|---|
| `swe-bench-verified` | saturated | `swe-bench-pro` | 头部超 80%，2026 旗舰表基本弃用 |
| `swe-bench-multilingual` | legacy | `swe-bench-pro` | 不在 2026 下半年发布表 |
| `bigcodebench` | legacy | `aider-polyglot` | 仅 DeepSeek 基座表 |
| `humaneval` | legacy | `aider-polyglot` | 已饱和，仅基座表 |
| `gaia` | legacy | `browsecomp` | 不在 2026 下半年发布表，通用助理检索由 BrowseComp 等接替 |
| `legalbench` | legacy | `legal-research-bench` | 不在 2026 下半年发布表 |
| `agieval` | legacy | `mmlu-pro` | 仅基座表 |
| `ceval` | legacy | `mmlu-pro` | 仅基座表 |
| `mmlu` | legacy | `mmlu-pro` | 已饱和 |
| `bbh` | legacy | `bbeh` | 仅基座表，BBEH 为高难替代 |
| `aime` | saturated | `hmmt` | 头部接近满分，2026 下半年仅 GLM 仍列 |
| `gsm8k-math` | legacy | `matharena-apex` | 仅基座表 |
| `docvqa` | legacy | `omnidocbench` | 已饱和，仅基座表 |
| `cv-bench` | legacy | `perceptionbench` | 仅基座表 |
| `ruler` | legacy | `mrcr` | 不在 2026 下半年发布表 |
| `ifeval` | saturated | `ifbench` | 已饱和，2026 下半年发布表未见 |
| `mgsm` | legacy | `mmmlu` | 仅基座表 |
| `drop` | legacy |  | 仅基座表，无直接后继 |
| `hellaswag` | legacy |  | 仅基座表，无直接后继 |
| `arena-hard` | legacy | `arena-text` | 不在 2026 下半年发布表 |

## 只剩归档边的管线（32）

这些管线没有删：旧边保留在 `mirrors_archived`，页面上显示为「原对标（已归档）」。HellaSwag 系的对抗过滤与 GoldenSwag 质检随原子类「阅读理解与常识」一起归档后移到 `infra.autobench`。要给它们补上现役对标，需要找到在后继 benchmark 上报告过结果的证据。

| 管线 | 子域 | 原对标（已归档） |
|---|---|---|
| `asearcher` | agents.search | gaia |
| `chain-of-agents-afm` | agents.search | gaia |
| `cognitive-kernel-pro` | agents.search | gaia |
| `literesearcher` | agents.search | gaia |
| `miroverse` | agents.search | gaia |
| `searchgym` | agents.search | gaia |
| `taskcraft` | agents.search | gaia |
| `webaggregator` | agents.search | gaia |
| `acecoder` | coding.function | humaneval, bigcodebench |
| `kodcode` | coding.function | humaneval, bigcodebench |
| `opencodeinstruct` | coding.function | humaneval, bigcodebench |
| `selfcodealign` | coding.function | humaneval |
| `goldenswag` | infra.autobench | hellaswag |
| `hellaswag-adversarial-filtering` | infra.autobench | hellaswag |
| `metabench-harness` | infra.autobench | aime |
| `dataflow` | infra.framework | gsm8k-math, aime |
| `dclm` | infra.pretrain | mmlu |
| `nemotron-cc` | infra.pretrain | mmlu |
| `magpie` | infra.recipe | arena-hard |
| `m-arenahard` | language.multilingual | arena-hard |
| `arena-hard-benchbuilder` | language.preference | arena-hard |
| `prolong` | longctx.synthetic | ruler |
| `ruler-generator` | longctx.synthetic | ruler |
| `molmo-pixmo` | multimodal.perception | cv-bench, docvqa |
| `sat` | multimodal.perception | cv-bench |
| `sims-v` | multimodal.perception | cv-bench |
| `spar` | multimodal.perception | cv-bench |
| `sprite-300k` | multimodal.perception | cv-bench |
| `vlm-3r-spatial-qa` | multimodal.perception | cv-bench |
| `big-math` | science.math | gsm8k-math, aime |
| `gsm-infinite` | science.math | gsm8k-math |
| `numinamath-lean` | science.math | aime |

