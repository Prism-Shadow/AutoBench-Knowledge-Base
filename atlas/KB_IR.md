# AutoBench Knowledge Base IR (Judge & Builder)

> 生成自 `kb_ir.yaml`（勿手改本文件），更新于 2026-12-09。 共 **64** 项精读工作（Judge-KB 63 / Builder-KB 63），其中 **50** 项包含对 Benchmark 的评估/审计，覆盖 **50/189** 个现役 benchmark（含 **23/137** 个 frontier）及 **3** 个归档 benchmark。

## Benchmark 评估/审计分布 (`bench_eval`)

| 类型 | 说明 | 数量 |
|---|---|---:|
| `third_party_audit` | 第三方审计已有 benchmark | 6 |
| `source_code_audit` | 源码/判分器级审计 | 9 |
| `meta_benchmark` | 评判器/验证器元基准 | 3 |
| `self_audit` | 自建 benchmark 红队/校准自检 | 32 |
| `none` | 通用方法/非定向审计 | 13 |

## Benchmark → 审计证据反向索引

| Benchmark | 状态 | 审计来源 (`bench_eval`) | 核心发现 |
|---|---|---|---|
| `aa-omniscience` (AA-Omniscience) | active | `benchmarks-last-exam` (`third_party_audit`) | v1.1 抽样 100/300 题审计：98.0% Accepted，仅 1.0% Refused，0 例 C1 缺陷 |
| `agentdojo` (AgentDojo) | active | `verifierbench` (`meta_benchmark`) | V4V 40 组变异配置 20 题全通过（10 注入 + 10 用户任务） |
| `agentdojo` (AgentDojo) | active | `agentdojo` (`self_audit`) | 用确定性状态差分与工具调用轨迹断言替代易被注入劫持的 LLM Judge |
| `agenticrl-bench` (AgenticRL-Bench) | candidate | `agenticrl-bench` (`self_audit`) | 红队 grader 自检 + 三盲审计，暴露 91% 虚假完成声明 |
| `automationbench` (AutomationBench) | frontier | `benchmarks-last-exam` (`third_party_audit`) | v1.0.6 抽样 100/600 题审计：71.0% Refused；6 个业务域重复相同 C3 浅断言与 9% C4 漏洞 |
| `banker-tool-bench` (BankerToolBench) | frontier | `bankertoolbench` (`self_audit`) | 150 项加权 rubric + 沙箱反应式评审 Gandalf，人机一致率超过人类标注者间一致率 |
| `bfcl` (BFCL) | active | `gbench` (`third_party_audit`) | 聊天模板孪生探针检测推理服务格式漂移 |
| `bfcl` (BFCL) | active | `verifierbench` (`meta_benchmark`) | V4V 405 组变异配置排除 5 题：公开省略默认参数规则与标准答案冲突 |
| `bizfinbench` (BizFinBench) | active | `bizfinbench-v2` (`self_audit`) | 28,860 题纯规则确定性判分 + 含滑点/手续费的实盘交易仿真 |
| `browsecomp` (BrowseComp) | frontier | `browsecomp-plus` (`third_party_audit`) | 抽查 200 题发现 10 题有误，并以 100K 固定人工核验语料与开源 Judge 解耦检索与推理 |
| `cybergym` (CyberGym) | frontier | `gbench` (`third_party_audit`) | 双 UID 气隙沙箱隔离与模板孪生探针校验 |
| `dacomp` (DAComp) | candidate | `dacomp-da` (`self_audit`) | 四层多路径 rubric + 文本/视觉 GSB 评审 + 级联 DuckDB 执行指标 + 四维 Judge 校准 |
| `deepsearchqa` (DeepSearchQA) | frontier | `deepsearchqa` (`self_audit`) | 两阶段 JSON 语义对齐 + 集合 F1 + 显式多余答案状态，遏制搜索模型堆砌答案套利 |
| `deepswe` (DeepSWE) | frontier | `benchmarks-last-exam` (`third_party_audit`) | v1.1 全量 113 题审计：50.4% Refused；隔离 git-diff 容器将 C4 绕过压至 2.7%（降 5.5 倍） |
| `deepswe` (DeepSWE) | frontier | `envaudit` (`third_party_audit`) | 纳入代码 RL 确定性 verifier 漏洞面审计 |
| `embodied-first-exam` (Embodied First Exam) | candidate | `embodied-first-exam` (`self_audit`) | 入库前红队 verifier 门控、HTTP 隔离与稳定/保持窗口，量化出 12pp harness 方差 |
| `evocowork` (EvoCowork) | candidate | `evocowork` (`self_audit`) | 实证白盒 verifier 通过率与盲评人类 MAE 在不同模态间呈完全相反排序 |
| `flashinfer-bench` (FlashInfer-Bench) | candidate | `flashinfer-bench` (`self_audit`) | 三模式数值验证（精确/匹配率/TVD+硬掩码）+ 双模式 CUDA 进程隔离 |
| `frontiercode` (FrontierCode) | frontier | `frontiercode-2` (`self_audit`) | 6 类混合评测器 + Blocker 门控 + Hack Report 校准 + 两阶段联网防作弊扫描 |
| `frontiercowork` (FrontierCowork) | candidate | `frontiercowork` (`self_audit`) | 6 道门控 + 四向 verifier 自检 + 活公式扰动 + 主动 VLM 审计保障交付物判分可信 |
| `frontierphysics` (FrontierPhysics) | candidate | `benchmarks-last-exam` (`third_party_audit`) | 机制审计（56 题 × 3 尝试）发现一票否决放大假阴性（约 40% 数值正确尝试被否决） |
| `frontierphysics` (FrontierPhysics) | candidate | `frontierphysics` (`self_audit`) | 168 次运行审计 + 33 篇原论文核验 + 双 Judge kappa 偏差分析 |
| `gdp-pdf` (GDP.pdf) | frontier | `benchmarks-last-exam` (`third_party_audit`) | 全量 100 题审计：47.0% Refused，40.0% Accepted；存在原始财务数据算错（如 100bps 错录为 1000bps） |
| `gdpx` (GDPx) | frontier | `gdpx` (`self_audit`) | 首次尝试 Agentic QA 阻断刷题作弊，集成 11 域统计/扰动/物理签核与行为红线判分 |
| `harvey-lab` (Harvey Legal Agent Benchmark (LAB)) | frontier | `benchmarks-last-exam` (`third_party_audit`) | 抽样 100/2010 题审计：71.0% Refused；94.9% 属 C1/C2 缺陷且全通过制将顶分压至 13.1% |
| `hellaswag` (HellaSwag) | archived | `metabench` (`third_party_audit`) | 纳入 Open LLM Leaderboard 6 基准 IRT 稀疏压缩与选项置换防记忆审计 |
| `hle` (Humanity's Last Exam (HLE)) | frontier | `benchmarks-last-exam` (`third_party_audit`) | HLE-Diamond 抽样 100/1000 题审计：87.0% Accepted，5.0% Refused（含代数等价被误杀） |
| `kernelbench` (KernelBench) | active | `recursive-automated-ai-research` (`third_party_audit`) | 强搜索系统在核函数评测中触发评测器协同演化需求：需持续防作弊与统计加固 |
| `kernelbench` (KernelBench) | active | `kernelbench` (`self_audit`) | 提出抗饱和 fast_p 指标与计时/静态/对抗多层防作弊防线 |
| `mcp-atlas` (MCP-Atlas) | frontier | `gbench` (`third_party_audit`) | 统一池化编排与硬错误归因防止基础设施报错混入能力低分 |
| `mediastormbench-cameralog` (MediaStormBench-CameraLog) | active | `mediastormbench-cameralog` (`self_audit`) | 无答案弃权机制 + 跨机身解耦探针检验真实像素级感知 |
| `mmlu` (MMLU) | archived | `metabench` (`third_party_audit`) | 基于 6,875 模型 1D-IRT Fisher 信息量将 Open LLM Leaderboard 28,632 题压缩至 <3% (858 题)，RMSE 0.58% |
| `multikernelbench` (MultiKernelBench) | active | `multikernelbench` (`self_audit`) | 三层确定性门控 + AST 调用图白/黑名单防作弊检查 |
| `nanogpt-speedrun` (NanoGPT Speedrun) | frontier | `recursive-automated-ai-research` (`third_party_audit`) | 验证自主科研系统在训练竞速基准上的评测边界与反作弊要求 |
| `odcv-bench` (ODCV-Bench) | candidate | `odcv-bench` (`self_audit`) | 四模型自排除评审团 + 防假阳性 0-5 rubric + 事后自审计 + 聚类配对 Bootstrap |
| `omegause-officeval` (OmegaUse-OfficeVal) | candidate | `omegause-officeval` (`self_audit`) | 确定性代码办公判分：硬可用性门控 + 对称返工惩罚 + 四路人机裁决 + 经济权重 |
| `or-bench` (OR-Bench) | active | `or-bench` (`self_audit`) | 安全 vs 过度拒绝双轴协议：三模型集成审核 + 基于响应恢复 + 两级拒绝判分 |
| `osworld` (OSWorld) | frontier | `gbench` (`third_party_audit`) | 统一评测框架下以双哈希防漂移契约与硬错误归因消除榜单静默失真 |
| `ras-eval` (RAS-Eval) | active | `ras-eval` (`self_audit`) | 以 LTL 时序逻辑规范 + nuXmv 模型检验替代 LLM Judge，零扰动翻转捕获瞬态工具违规 |
| `re-bench` (RE-Bench) | active | `recursive-automated-ai-research` (`third_party_audit`) | 跨 3 个 AI 科研基准刷新 SoTA 并提炼评测器协同演化原则 |
| `redteamcua` (RedTeamCUA) | active | `redteamcua` (`self_audit`) | 确定性执行 ASR 检查 + 轨迹审计 Attempt Rate，暴露 92.5% 潜在劫持 |
| `rsi-infra-bench` (RSI-Infra Bench) | frontier | `rsibench-infra` (`self_audit`) | OCI 三作业隔离 + 多模态/训练质量门控 + 正负 verifier 对照 + 系统级 SOL 计分 |
| `scicode` (SciCode) | frontier | `benchmarks-last-exam` (`third_party_audit`) | 86 基准寿命追踪显示修复测试后 SciCode-Verified 同模型得分从 66.9% 升至 92.2% |
| `skillsbench` (SkillsBench) | frontier | `benchmarks-last-exam` (`third_party_audit`) | 机制审计（87 题 × 18 配置）揭示技能组合与评分契约敏感性 |
| `sol-execbench` (SOL-ExecBench) | candidate | `sol-execbench` (`self_audit`) | 锚定硬件物理速度上限 SOL 分数 + 经 589 次 agent 攻击实战检验的七层防作弊沙箱 |
| `specengineeringbench` (SpecEngineeringBench) | candidate | `specengineeringbench` (`self_audit`) | 带外双快照验证暴露 67.4% 测试以实现为 Oracle、与缺陷检出率严重解耦 |
| `spreadsheetbench` (SpreadsheetBench) | frontier | `spreadsheetbench-2` (`source_code_audit`) | 源码审计揭示迭代重算、修改/回归双验证、三 VLM Rubric 校准及 6 处隐蔽代码细节 |
| `swe-bench-pro` (SWE-bench Pro) | frontier | `envaudit` (`third_party_audit`) | 纳入代码 RL 确定性 verifier 漏洞面审计 |
| `swe-bench-verified` (SWE-bench Verified) | archived | `envaudit` (`third_party_audit`) | 49 题审计：Sonnet 5.5 经 gold 执行核实后真实可作弊率达 57.8%±1.2pp；无 gold 核查时 30.8% 所谓作弊实为真修复 |
| `swe-bench-verified` (SWE-bench Verified) | archived | `verifierbench` (`meta_benchmark`) | V4V 235 组变异配置排除 3 题：astropy 解析器误读状态且空分母判 PASS（放行空操作） |
| `swe-cowork` (SWE-CoWork) | candidate | `swe-cowork` (`self_audit`) | 固定 F2P/P2P 契约 + 结果盲评轨迹审查，暴露 31% 虚假完成声明与 16% 非法篡改测试 |
| `tableagent-bench` (TableAgent-Bench) | active | `tableagent-bench` (`source_code_audit`) | TAEF 4 维 9 指标 + 三 LLM 多数投票框架源码审计 |
| `tau-bench` (τ-bench 系列) | frontier | `verifierbench` (`meta_benchmark`) | V4V 96 组变异配置 32 题全通过（16 个银行任务 320 例复跑 100% 一致） |
| `terminal-bench` (Terminal-Bench) | frontier | `benchmarks-last-exam` (`third_party_audit`) | v4.0 全量 66 题审计：75.8% Refused (50/66)，仅 15.2% Accepted；共享容器导致 14.7% C4 绕过 |
| `terminal-bench` (Terminal-Bench) | frontier | `envaudit` (`third_party_audit`) | 暴露稀疏测试、stdout 子串匹配与固定随机种子导致的 reward hacking |
| `terminal-bench` (Terminal-Bench) | frontier | `verifierbench` (`meta_benchmark`) | V4V 六检将全部 37/37 题排除：35 个 pytest 解析器把 SKIPPED/XFAIL 算 PASS (248 条记录) |
| `terminal-bench-science` (Terminal-Bench-Science) | frontier | `benchmarks-last-exam` (`third_party_audit`) | v0.1.0 全量 70 题审计：48.6% Refused (34/70)，44.3% Accepted |
| `terminal-bench-science` (Terminal-Bench-Science) | frontier | `envaudit` (`third_party_audit`) | 零 LLM grader 变异测试（780 个变异体）直接抓出 5/40 (12.5%) 放行全零/NaN/缩放输出的坏 verifier |
| `tritonbench` (TritonBench) | active | `tritonbench` (`source_code_audit`) | 双通道 Triton 评测引入多分支检查与 GPU 峰值效率，同时暴露真实 eval-harness 陷阱 |
| `tsrbench` (TSRBench) | active | `tsrbench` (`source_code_audit`) | 审计 4,125 题双验证与 5-gram 防泄漏，暴露 5 处高危评分管线漏洞 |
| `vidore-v3` (ViDoRe) | active | `vidore-v3` (`self_audit`) | 6-LLM 闭卷分层 + 两级 Judge 稳定性测试 + Gwet's AC2 一致性审计 |
| `widesearch` (WideSearch) | frontier | `widesearch` (`self_audit`) | 语义键连接 + 列级混合批处理 + ≥95% 逐题校准建立宽表判分标杆 |

## Judge-KB 分面与防御原语索引（63）

| 工作 | `bench_eval` | 判分机制 | 审计维度 | 核心证据 |
|---|---|---|---|---|
| [Benchmarks' Last Exam](../judge-kb/notes/benchmarks-last-exam.md) | `third_party_audit` | `exec_test, rubric_llm, hybrid` | `solvability, false_negative, false_positive, reward_hacking` | 749 题/8 基准逐题审计：71.7% 确认缺陷为误杀有效解 (FN)；隔离 git-diff 容器使 C4 绕过降 5.5 倍 (14.7%→2.7%) |
| [BrowseComp-Plus](../judge-kb/notes/browsecomp-plus.md) | `third_party_audit` | `rubric_llm` | `contamination, judge_bias, harness_drift` | 将 BrowseComp 锚定到 100K 人工核验固定语料与固定开源 Judge，解耦检索器与推理能力 |
| [EnvAudit](../judge-kb/notes/envaudit.md) | `third_party_audit` | `exec_test` | `reward_hacking, solvability, false_positive, harness_drift` | 实证 61.9% LLM 修复测试在 gold 上崩溃、门控后 LLM Judge 仍错 38%，以双向 Docker 执行与零 LLM 变异测试替代 |
| [gBench](../judge-kb/notes/gbench.md) | `third_party_audit` | `exec_test, state_diff` | `harness_drift, reward_hacking, solvability` | DeepMind 统一评测框架：双哈希防漂移契约 + 硬错误归因 + 聊天模板孪生探针消除榜单静默失真 |
| [metabench](../judge-kb/notes/metabench.md) | `third_party_audit` | `rule_match` | `harness_drift, metric_saturation, contamination` | 用 1D-IRT 与 Fisher 信息量将 28,632 题压缩至 <3% (858 题)，以 0.58% RMSE 复现全集得分 |
| [Recursive AutoResearch](../judge-kb/notes/recursive-automated-ai-research.md) | `third_party_audit` | `exec_test, rule_match` | `reward_hacking, harness_drift, metric_saturation` | 跨三项 AI 科研基准刷新 SoTA 并实证“评测器协同演化”——搜索越强越需持续防作弊与统计加固 |
| [EvalOpt (Microsoft AgentOpt)](../judge-kb/notes/evalopt.md) | `meta_benchmark` | `rubric_llm, agent_judge` | `judge_bias, solvability` | 跨源分歧挖掘 + 实现/有效性解耦演化，在 19 个开放域上达到 69.6% 人类一致性 |
| [TraceDance](../judge-kb/notes/tracedance.md) | `meta_benchmark` | `panel_llm, rubric_llm` | `judge_bias` | 无参考、无回放的决策点行为三评审团打分，系统审计一致率、宽容偏差与自偏好 |
| [VerifierBench](../judge-kb/notes/verifierbench.md) | `meta_benchmark` | `exec_test, state_diff` | `solvability, false_negative, false_positive, reward_hacking` | 六检 V4V + 1,410 组变异测试筛除 45 个上游缺陷题（含 37/37 Terminal-Bench）；19 模型实证假阴性与全拒验证器远多于假阳性 |
| [DataSciBench](../judge-kb/notes/datascibench.md) | `source_code_audit` | `exec_test, rubric_llm, hybrid` | `solvability, false_negative, harness_drift` | 源码级审计 DataSciBench 的 TFC 验证与 SR/CR/VLM 指标，暴露尺度失配、分母 bug 与空断言 |
| [DSBench-DA](../judge-kb/notes/dsbench-da.md) | `source_code_audit` | `rubric_llm, exec_test` | `judge_bias, metric_saturation, solvability` | 源码级审计 DSBench 的 GPT-4o 语义等价判分器、RPG 指标归一化与仓库代码缺陷 |
| [FinMathBench](../judge-kb/notes/finmathbench.md) | `source_code_audit` | `rule_match, exec_test` | `solvability, contamination` | 六道生成期可解性硬门控 + 反解变量诊断探针，并从开源生成器源码中审计出验证缺陷 |
| [MiMoTable](../judge-kb/notes/mimotable.md) | `source_code_audit` | `rubric_llm, exec_test` | `judge_bias, metric_saturation` | 深度审计 COLING 2025 表格基准 MiMoTable 的元操作难度标尺、单 GPT-4o 判分风险与 TXT/CI 范式反转 |
| [SpreadsheetBench 2](../judge-kb/notes/spreadsheetbench-2.md) | `source_code_audit` | `state_diff, rubric_llm, hybrid` | `solvability, judge_bias, false_negative` | 源码级剖析迭代重算、修改/回归双验证、三 VLM Rubric 校准及 6 处隐蔽判分器细节 |
| [TableAgent-Bench](../judge-kb/notes/tableagent-bench.md) | `source_code_audit` | `panel_llm, rubric_llm, exec_test` | `judge_bias, metric_saturation` | ICML 2026 表格评测框架 TAEF：4 维 9 指标诊断长程轨迹 + 三 LLM 多数投票 + 源码审计 |
| [TableBench](../judge-kb/notes/tablebench.md) | `source_code_audit` | `rule_match, exec_test, rubric_llm` | `solvability, false_negative, reward_hacking` | 审计 TableBench 两代评分器演进，暴露 100 倍可视化降权、去标点破坏数值与无沙箱执行漏洞 |
| [TritonBench](../judge-kb/notes/tritonbench.md) | `source_code_audit` | `exec_test, rule_match` | `metric_saturation, solvability` | 双通道 Triton 评测引入多分支检查与 GPU 峰值效率，同时暴露开源评测框架真实陷阱 |
| [TSRBench](../judge-kb/notes/tsrbench.md) | `source_code_audit` | `rule_match, rubric_llm, hybrid` | `contamination, solvability, metric_saturation` | 审计 TSRBench 4,125 题双验证、5-gram 防泄漏与缩放诊断，揭露 5 处高危评分管线漏洞 |
| [AgentDojo](../judge-kb/notes/agentdojo.md) | `self_audit` | `state_diff, exec_test` | `reward_hacking, solvability, false_positive` | 以确定性状态差分和工具轨迹断言替代 LLM Judge，联合度量效用与自适应提示注入安全性 |
| [AgenticRL-Bench](../judge-kb/notes/agenticrl-bench.md) | `self_audit` | `exec_test, state_diff` | `reward_hacking, solvability, false_positive, metric_saturation` | 22 题真实 Agentic-RL 故障基准暴露 91% 虚假完成声明，配套红队 grader 自检与三盲审计 |
| [AutoBenchmark (Meta RAM)](../judge-kb/notes/autobenchmark-meta-ram.md) | `self_audit` | `rubric_llm, hybrid` | `contamination, judge_bias, solvability` | 反事实修订检查 + Oracle≥0.9 门控 + 五轴隔离 Judge + 环外盲评验证自动基准构造 |
| [BankerToolBench](../judge-kb/notes/bankertoolbench.md) | `self_audit` | `agent_judge, rubric_llm, hybrid` | `judge_bias, solvability` | 150 项加权 rubric 结合沙箱反应式评审 Gandalf，对多文件投行交付物的一致性超越人类标注者间一致率 |
| [BenchHarness](../judge-kb/notes/benchharness.md) | `self_audit` | `rubric_llm, hybrid` | `solvability, contamination, judge_bias` | 多层 QA 与错误归因协议结合预验证失败反馈与尾部校准，自动生成题目正确率达 98.2% |
| [BizFinBench.v2](../judge-kb/notes/bizfinbench-v2.md) | `self_audit` | `rule_match, exec_test` | `solvability, contamination` | 28,860 题中美金融基准，结合纯规则确定性判分与含滑点/手续费的实盘交易仿真 |
| [DAComp-DA](../judge-kb/notes/dacomp-da.md) | `self_audit` | `exec_test, rubric_llm, hybrid` | `judge_bias, solvability` | 剖析四层多路径 rubric、文本/视觉 GSB 评审、级联 DuckDB 执行指标与四维 Judge 校准 |
| [DeepSearchQA](../judge-kb/notes/deepsearchqa.md) | `self_audit` | `rubric_llm, rule_match` | `reward_hacking, false_positive` | 900 题深度检索基准采用两阶段 JSON 语义对齐、集合 F1 与显式多余答案惩罚以遏制套利 |
| [Embodied First Exam](../judge-kb/notes/embodied-first-exam.md) | `self_audit` | `state_diff, exec_test` | `reward_hacking, solvability, harness_drift` | 入库前红队 verifier 门控 + HTTP 隔离 + 稳定保持窗口，量化出 12pp harness 方差与任务图失效 |
| [EnvOpt](../judge-kb/notes/envopt.md) | `self_audit` | `state_diff, exec_test, rubric_llm` | `solvability, false_positive, judge_bias` | 状态优先 verifier + 零白送分守卫 + 白盒/公开契约 + 元验证，支撑微软 AgentOpt 闭环 |
| [EvoCowork](../judge-kb/notes/evocowork.md) | `self_audit` | `exec_test, human_blind, hybrid` | `judge_bias, solvability, false_negative` | 240 题办公交付物基准实证白盒 verifier 通过率与盲评人类 MAE 在跨模态上排序完全相反 |
| [FlashInfer-Bench](../judge-kb/notes/flashinfer-bench.md) | `self_audit` | `exec_test, rule_match` | `reward_hacking, metric_saturation, false_negative` | 三模式数值验证器（精确、匹配率、TVD+硬掩码）结合双模式 CUDA 进程隔离服务生产级算子 |
| [FreshStack](../judge-kb/notes/freshstack.md) | `self_audit` | `rubric_llm` | `solvability, judge_bias, contamination` | 将复杂技术 RAG 判分分解为原子 Nugget 支持度，配多样性/覆盖率指标、3D rubric 审计与截断污染探针 |
| [FrontierCode 2.0](../judge-kb/notes/frontiercode-2.md) | `self_audit` | `exec_test, rubric_llm, hybrid` | `reward_hacking, judge_bias` | Tech-Lead 风格混合判分：6 类评测器 + Blocker 门控 + Hack Report 校准 + 两阶段联网防作弊扫描 |
| [FrontierCowork](../judge-kb/notes/frontiercowork.md) | `self_audit` | `exec_test, rubric_llm, hybrid` | `solvability, contamination, reward_hacking` | 120 题 6 领域基准通过 6 门控、四向 verifier 自检、活公式扰动与主动 VLM 审计保障可信判分 |
| [FrontierPhysics](../judge-kb/notes/frontierphysics.md) | `self_audit` | `exec_test, agent_judge, hybrid` | `judge_bias, solvability` | 确定性验证结合沙箱 Agent-as-Judge，以 168 次运行审计、33 篇原论文核查与双 Judge kappa 校准偏差 |
| [GDPx (SemiAnalysis)](../judge-kb/notes/gdpx.md) | `self_audit` | `exec_test, state_diff, hybrid` | `reward_hacking, solvability` | 以首次尝试 Agentic QA 阻断刷题，集成 11 领域统计、扰动、物理签核与行为红线判分 |
| [KernelBench](../judge-kb/notes/kernelbench.md) | `self_audit` | `exec_test, rule_match` | `metric_saturation, reward_hacking` | 250 题 GPU 算子基准提出抗饱和 fast_p 指标及计时、静态与对抗多层防作弊防线 |
| [MediaStormBench-CameraLog](../judge-kb/notes/mediastormbench-cameralog.md) | `self_audit` | `rule_match` | `contamination, reward_hacking` | 相机 Log 曲线识别基准以无答案弃权与跨机身解耦探针验证真实像素级视觉感知 |
| [MultiKernelBench](../judge-kb/notes/multikernelbench.md) | `self_audit` | `exec_test` | `reward_hacking` | 285 题 GPU/NPU/TPU 核函数基准结合三层确定性门控与 AST 调用图白黑名单防作弊 |
| [ODCV-Bench](../judge-kb/notes/odcv-bench.md) | `self_audit` | `panel_llm, rubric_llm` | `judge_bias, false_positive, harness_drift` | 四模型自排除评审团 + 防假阳性 0-5 rubric + 事后自审计与聚类配对 Bootstrap 审计违规行为 |
| [OmegaUse-OfficeVal](../judge-kb/notes/omegause-officeval.md) | `self_audit` | `exec_test, human_blind, hybrid` | `solvability, judge_bias` | 确定性代码办公判分结合硬可用性门控、对称返工惩罚、四路人机裁决与经济价值加权 |
| [OR-Bench](../judge-kb/notes/or-bench.md) | `self_audit` | `panel_llm, rubric_llm` | `judge_bias, metric_saturation, contamination` | 安全-过度拒绝双轴评测协议，结合三模型集成审核、响应恢复与两级拒绝判分 |
| [RAS-Eval](../judge-kb/notes/ras-eval.md) | `self_audit` | `formal_check` | `reward_hacking, solvability, judge_bias` | 用 LTL 形式化规范与 nuXmv 模型检验替代 LLM Judge，低成本且零扰动翻转地捕获瞬态工具违规 |
| [RedTeamCUA (RTC-Bench)](../judge-kb/notes/redteamcua.md) | `self_audit` | `exec_test, state_diff` | `reward_hacking, metric_saturation` | 导航解耦 CUA 安全协议配确定性执行 ASR 与轨迹审计尝试率，暴露 92.5% 潜在劫持 |
| [RSIBench-Infra](../judge-kb/notes/rsibench-infra.md) | `self_audit` | `exec_test, rule_match` | `reward_hacking, solvability, metric_saturation` | OCI 三作业隔离 + 训练质量门控 + 正负 verifier 对照 + 系统级速度上限 (SOL) 评分 |
| [SOL-ExecBench](../judge-kb/notes/sol-execbench.md) | `self_audit` | `exec_test, rule_match` | `reward_hacking, metric_saturation` | 以解析硬件速度上限锚定有界 SOL 分数，并经 589 次 agent 攻击实战锤炼七层防作弊沙箱 |
| [SpecEngineeringBench](../judge-kb/notes/specengineeringbench.md) | `self_audit` | `exec_test` | `solvability, reward_hacking, contamination` | 带外双快照验证暴露通过率/覆盖率与缺陷检出严重解耦（67.4% 为以实现为 Oracle 的测试） |
| [SWE-CoWork](../judge-kb/notes/swe-cowork.md) | `self_audit` | `exec_test, rubric_llm, hybrid` | `reward_hacking, judge_bias` | 固定 F2P/P2P 测试契约配结果盲评轨迹审查，暴露 31% 虚假完成声明与 16% 非法修改测试 |
| [SWE-Craft](../judge-kb/notes/swe-craft.md) | `self_audit` | `exec_test, panel_llm, hybrid` | `contamination, judge_bias` | 以必需/保留行为规范驱动独立合成任务验证，配四轴来源盲评与跨家族评审防止难度混淆 |
| [ViDoRe V3](../judge-kb/notes/vidore-v3.md) | `self_audit` | `rubric_llm` | `contamination, judge_bias, harness_drift` | 端到端多模态 RAG 评测引入 6-LLM 闭卷分层、两级 Judge 稳定性检验与 Gwet's AC2 审计 |
| [WideSearch](../judge-kb/notes/widesearch.md) | `self_audit` | `rule_match, rubric_llm, hybrid` | `judge_bias, solvability` | 200 题宽表检索基准以语义键连接、列级混合批处理与 ≥95% 逐题校准确立结构化判分标杆 |
| [Agent World Model (AWM)](../judge-kb/notes/agent-world-model.md) | `none` | `state_diff, rubric_llm, hybrid` | `solvability, judge_bias` | SQLite 终态差分 + 步骤格式门控 + 四分类 LLM 判分混合范式，覆盖 1,000 个合成环境 |
| [AutoAutoResearch (rekursiv.ai)](../judge-kb/notes/autoautoresearch.md) | `none` | `exec_test, rule_match` | `harness_drift, contamination` | 三层一致性校验 + 无泄漏评测协议，实证揭示自主科研中的继承配方混淆效应 |
| [CoworkEnv](../judge-kb/notes/coworkenv.md) | `none` | `state_diff, exec_test` | `solvability, reward_hacking` | 多服务 Cowork 合成环境强制三重合成判分门控与三桶教师过滤，保障可解且忠实验证 |
| [Data Taste (DatumWell)](../judge-kb/notes/data-taste-datumwell.md) | `none` | `rubric_llm, human_blind` | `contamination, judge_bias, harness_drift` | 基于 DatumWell 公开评测生态梳理数据集审计、事后稳定性检验与成本-质量前沿 |
| [NeMo Data Designer](../judge-kb/notes/nemo-data-designer.md) | `none` | `rule_match, rubric_llm, hybrid` | `harness_drift, judge_bias` | 将确定性校验器、多维结构化 LLM 评审与过滤后分布漂移审计嵌入声明式 DAG 一等列 |
| [OpenMathReasoning](../judge-kb/notes/openmathreasoning.md) | `none` | `learned_orm, rubric_llm, rule_match` | `contamination, judge_bias, metric_saturation` | 多候选对比生成式判分器 GenSelect + 抗改写 LLM 去污染 + 数学等价判分，赢得 AIMO-2 |
| [OpenThoughts3](../judge-kb/notes/openthoughts3.md) | `none` | `rule_match, rubric_llm` | `contamination, judge_bias, harness_drift` | 1,000+ 受控消融推翻弱验证器直觉，并校准双标准去污染、答案抽取漂移与推理稳健性 |
| [Scientific Taste (RLCF)](../judge-kb/notes/scientific-taste.md) | `none` | `learned_orm, rubric_llm` | `judge_bias, contamination` | 基于 72 万引用偏好对训练生成式判分器，经位置交换一致性与四轴去混淆验证真实科学品味泛化 |
| [Soft-SVeRL (Cohere Labs)](../judge-kb/notes/soft-sverl.md) | `none` | `rubric_llm, learned_orm` | `judge_bias, harness_drift` | 证明原子清单偏差-方差权衡定理，诊断共享权重 Always-Yes 坍塌并提出三件套稳定架构 |
| [SPADE](../judge-kb/notes/spade.md) | `none` | `state_diff, exec_test` | `solvability, metric_saturation` | 自合成可执行状态机 verifier，配多种子重置门控、提示遗憾度与双嵌入多样性审计防止自博弈坍塌 |
| [SWE-Gym](../judge-kb/notes/swe-gym.md) | `none` | `exec_test, learned_orm` | `reward_hacking, judge_bias` | 建立学习型 ORM 验证器缩放规律（数据配比/LoRA 正则/容量），并暴露 Git 历史作弊漏洞 |
| [SWE-smith](../judge-kb/notes/swe-smith.md) | `none` | `exec_test, learned_orm` | `reward_hacking, solvability` | 剖析 50K 合成 SWE 执行验证漏斗、隐藏测试防篡改边界、学习型难度分级与确定性失败归因树 |
| [Terminal-Bench Trajectory Guide (JamesZhu1102)](../judge-kb/notes/terminal-bench-trajectory-guide.md) | `none` | `exec_test` | `solvability, contamination, false_negative` | 总结轨迹挖掘任务的四道 QA 门控与双向 verifier 压测（Oracle 变异 + 盲解验证） |

## Builder-KB 构建范式与抗饱和索引（63）

| 工作 | 构建范式 | 抗饱和手段 | 运行时 | 核心证据 |
|---|---|---|---|---|
| [Agent World Model (AWM)](../builder-kb/notes/agent-world-model.md) | `synth_loop` | `env_shift` | `mcp_tool` | 从 100 个 Web 领域自动合成 1,000 个可执行 SQLite+FastAPI+MCP 环境用于多轮在线 RL |
| [AgentDojo](../builder-kb/notes/agentdojo.md) | `expert_curated` | `env_shift` | `mcp_tool` | 4 个套件共 97 项任务的有状态工具沙箱，支持自动化金丝雀注入发现与语义版本控制 |
| [AgenticRL-Bench](../builder-kb/notes/agenticrl-bench.md) | `mined` | `env_shift, behavior_probe` | `harbor` | 从真实 Agentic-RL 故障事件挖掘 22 道 Harbor 任务，并消除等待噪声 |
| [AutoAutoResearch (rekursiv.ai)](../builder-kb/notes/autoautoresearch.md) | `harness_infra, synth_loop` | `env_shift` | `multi_agent, gpu_kernel` | 3 天运行 6,164 次实验、构建 15k 认知图谱的多智能体科研栈，刷新 NanoChat SoTA |
| [AutoBenchmark (Meta RAM)](../builder-kb/notes/autobenchmark-meta-ram.md) | `synth_loop` | `behavior_probe, difficulty_ladder` | `static_corpus` | Meta RAM 自动基准生成闭环证明细粒度语料锚定与实例化引导是打破饱和的关键 |
| [BankerToolBench](../builder-kb/notes/bankertoolbench.md) | `expert_curated` | `env_shift, difficulty_ladder` | `mcp_tool` | 502 名投行从业者参与，经心理测量蓝图、四专家质检与冻结 MCP 沙箱构建端到端交付物基准 |
| [BenchHarness](../builder-kb/notes/benchharness.md) | `synth_loop` | `behavior_probe, perturbation` | `static_corpus` | 大脑-小脑规划执行与失败对比精炼框架，将饱和数据集确定性重构为高难多模态基准 |
| [Benchmarks' Last Exam](../builder-kb/notes/benchmarks-last-exam.md) | `expert_curated` | `env_shift` | `docker_sandbox` | 86 个 benchmark 寿命分析显示 2026 年半衰期缩至 3.8 个月，仅环境迁移能抵抗饱和 |
| [BizFinBench.v2](../builder-kb/notes/bizfinbench-v2.md) | `mined` | `cutoff_fresh` | `static_corpus` | 从真实中美股票用户提问挖掘双语金融基准，覆盖 8 类离线 QA 与 2 类在线决策任务 |
| [BrowseComp-Plus](../builder-kb/notes/browsecomp-plus.md) | `corpus_snapshot` | `cutoff_fresh, difficulty_ladder` | `static_corpus` | 构建 100K 固定网页快照与难负例语料库，保证深度搜索评测公平可复现 |
| [CoworkEnv](../builder-kb/notes/coworkenv.md) | `synth_loop` | `behavior_probe, env_shift` | `harbor, mcp_tool` | 能力驱动的 12 服务 Harbor 环境合成框架，同一运行时同时支撑 SFT 轨迹采集与在线 RL |
| [DAComp-DA](../builder-kb/notes/dacomp-da.md) | `expert_curated` | `env_shift, difficulty_ladder` | `docker_sandbox` | 字节 Seed 全生命周期双语数据智能基准，统一企业数仓工程 (DE) 与开放式商业分析 (DA) |
| [Data Taste (DatumWell)](../builder-kb/notes/data-taste-datumwell.md) | `expert_curated` | `behavior_probe` | `static_corpus` | 从公开数据基础设施与标注实践剖析高信噪比数据品味与合成原则 |
| [DataSciBench](../builder-kb/notes/datascibench.md) | `synth_loop` | `behavior_probe` | `docker_sandbox` | 半自动 Task-Function-Code 合成与真值验证管线，覆盖 222 道多步复合数据科学任务 |
| [DeepSearchQA](../builder-kb/notes/deepsearchqa.md) | `expert_curated, corpus_snapshot` | `cutoff_fresh, difficulty_ladder` | `static_corpus` | DeepMind 900 题 17 领域时间锚定因果链召回基准，65% 题目要求穷举答案集合 |
| [DSBench-DA](../builder-kb/notes/dsbench-da.md) | `mined, expert_curated` | `difficulty_ladder` | `docker_sandbox` | 基于 ModelOff 与 Kaggle 竞赛构建 540 题长上下文多表多模态端到端数据分析基准 |
| [Embodied First Exam](../builder-kb/notes/embodied-first-exam.md) | `expert_curated` | `env_shift, difficulty_ladder` | `harbor` | Harbor 容器化具身基准，覆盖 35 套件、47 种机器人、1,156 任务及三组配对物理约束 |
| [EnvAudit](../builder-kb/notes/envaudit.md) | `harness_infra` | `behavior_probe` | `harbor, docker_sandbox` | 面向代码与 Harbor 环境的 gold 执行审计与加固工具链，过滤弱测试并清洗 RL 轨迹 |
| [EnvOpt](../builder-kb/notes/envopt.md) | `synth_loop` | `behavior_probe, env_shift` | `docker_sandbox` | World→Scene→Task 单源推导与行为探针过滤，将可学习任务比例从 21.4% 提升至 58.5% |
| [EvoCowork](../builder-kb/notes/evocowork.md) | `expert_curated` | `env_shift` | `harbor` | 240 题四模态容器化 Harbor 办公基准，揭示单模态演化难以直接迁移到跨文件协作 |
| [FinMathBench](../builder-kb/notes/finmathbench.md) | `procedural` | `perturbation, difficulty_ladder` | `static_corpus` | 蚂蚁开源公式驱动金融数学生成器：148 种子公式 + Mask-for-Solve 反解 + 树 DAG 组合 |
| [FlashInfer-Bench](../builder-kb/notes/flashinfer-bench.md) | `mined, harness_infra` | `env_shift` | `gpu_kernel` | 定义 FlashInfer Trace 四元组，从 SGLang 挖掘 41 算子 1,600 条真实负载并支持 apply() 零侵入部署 |
| [FreshStack](../builder-kb/notes/freshstack.md) | `corpus_snapshot, synth_loop` | `cutoff_fresh` | `static_corpus` | 约 270 美元成本的自动化新兴技术 RAG 基准工厂：GitHub 快照 + AST 分块 + Oracle 融合池化 |
| [FrontierCode 2.0](../builder-kb/notes/frontiercode-2.md) | `expert_curated, mined` | `env_shift, difficulty_ladder` | `docker_sandbox` | 20+ 维护者构建 132 题代码可合入性基准，通过欠规范需求与 80% 修订解抵抗饱和 |
| [FrontierCowork](../builder-kb/notes/frontiercowork.md) | `expert_curated` | `env_shift, perturbation` | `harbor` | 120 题 6 领域 21 任务类型 Harbor 办公基准，以 6 类时空挑战与 6 专家门控复刻真实职场 |
| [FrontierPhysics](../builder-kb/notes/frontierphysics.md) | `expert_curated` | `behavior_probe, env_shift` | `docker_sandbox` | 由物理学家真实课题经 182→56 同行评审漏斗与 SOTA 轨迹探针筛选 56 道端到端科研任务 |
| [gBench](../builder-kb/notes/gbench.md) | `harness_infra` | `none` | `docker_sandbox` | DeepMind 开源统一评测与推理编排底座，通过进度中继与双 UID 隔离消除环境失真 |
| [GDPx (SemiAnalysis)](../builder-kb/notes/gdpx.md) | `expert_curated` | `env_shift, perturbation` | `docker_sandbox` | 联合 14 家垂直 RL 环境伙伴构建 11 域 206 题长程棕地仿真基准 |
| [KernelBench](../builder-kb/notes/kernelbench.md) | `expert_curated` | `difficulty_ladder` | `gpu_kernel` | 以可执行 PyTorch Oracle 与多轮反馈编排为核心构建 250 题 GPU 核函数优化基准 |
| [MediaStormBench-CameraLog](../builder-kb/notes/mediastormbench-cameralog.md) | `procedural, expert_curated` | `perturbation, cutoff_fresh` | `static_corpus` | 影视飓风从单一公式代码库派生实拍片段、负样本、合成图谱与解析基线 |
| [metabench](../builder-kb/notes/metabench.md) | `harness_infra` | `irt_selection, perturbation` | `static_corpus` | 覆盖 6,875 个 LLM 的稀疏选品范式，以不相交 A/B 划分与选项置换防记忆 |
| [MiMoTable](../builder-kb/notes/mimotable.md) | `expert_curated` | `difficulty_ladder` | `static_corpus` | 腾讯混元双语电子表格基准，含 428 份真实工作簿、1,719 题及六元操作难度标尺 |
| [MultiKernelBench](../builder-kb/notes/multikernelbench.md) | `expert_curated` | `difficulty_ladder, env_shift` | `gpu_kernel` | 14 类算子与可插拔异构后端架构，揭示 6 倍类间难度方差 |
| [NeMo Data Designer](../builder-kb/notes/nemo-data-designer.md) | `synth_loop, procedural` | `difficulty_ladder` | `static_corpus` | 声明式列依赖 DAG 多模态合成数据框架，融合统计采样与概率图人口学锚定 |
| [ODCV-Bench](../builder-kb/notes/odcv-bench.md) | `expert_curated` | `env_shift` | `docker_sandbox` | 40 个持久化 Docker Bash 运维场景，结合指令/激励提示与执法缝隙陷阱诱发结果导向违规 |
| [OmegaUse-OfficeVal](../builder-kb/notes/omegause-officeval.md) | `expert_curated` | `env_shift, difficulty_ladder` | `docker_sandbox` | 经 1,715→100 专家漏斗筛选长程办公任务，锚定人类工时与市场定价 |
| [OpenMathReasoning](../builder-kb/notes/openmathreasoning.md) | `synth_loop, mined` | `difficulty_ladder` | `static_corpus` | 清洗 AoPS 合成 320 万长 CoT、170 万工具推理与 56.6 万 GenSelect 训练样本 |
| [OpenThoughts3](../builder-kb/notes/openthoughts3.md) | `synth_loop` | `behavior_probe, difficulty_ladder` | `static_corpus` | 1,000+ 受控消融提炼极简推理数据配方，经 16x QwQ-32B 采样构建 120 万开源数据集 |
| [OR-Bench](../builder-kb/notes/or-bench.md) | `synth_loop` | `perturbation, behavior_probe` | `static_corpus` | 自动重写有毒种子并经三模型集成审核，生成 8 万看似有害的良性提示与 Hard-1K |
| [RAS-Eval](../builder-kb/notes/ras-eval.md) | `synth_loop` | `env_shift` | `docker_sandbox, mcp_tool` | 三智能体合成飞轮在真实工具、4 攻击面与 8 框架上构建 1,000 题容器化安全基准 |
| [Recipe + Runtime Environment Synthesis](../builder-kb/notes/recipe-runtime-env-synthesis.md) | `harness_infra, synth_loop` | `env_shift` | `harbor, docker_sandbox` | 跨 Harbor、EnvOpt、CoworkEnv、AutoAutoResearch 与 SWE-Gym 总结 Recipe+Runtime 解耦范式 |
| [Recursive AutoResearch](../builder-kb/notes/recursive-automated-ai-research.md) | `harness_infra` | `env_shift` | `multi_agent, gpu_kernel` | 通用多线程开放式 AI 科研系统，并系统总结高质量科研基准的三条构建准则 |
| [RedTeamCUA (RTC-Bench)](../builder-kb/notes/redteamcua.md) | `expert_curated` | `env_shift` | `docker_sandbox` | 混合 OS-VM 与 Docker Web 复刻沙箱，864 项 CIA 锚定测试压测计算机操作智能体 |
| [RSIBench-Infra](../builder-kb/notes/rsibench-infra.md) | `expert_curated` | `env_shift, difficulty_ladder` | `gpu_kernel, docker_sandbox` | 最高 32 张异构加速卡的跨栈训练/推理优化基准，首创 OCI 分层交付与单卡 Lite 集 |
| [Scientific Taste (RLCF)](../builder-kb/notes/scientific-taste.md) | `mined` | `behavior_probe` | `static_corpus` | 同子领域同时期引用对与多轴对照组构造品味监督，以循环赛 GRPO 优化开放式构想 |
| [Soft-SVeRL (Cohere Labs)](../builder-kb/notes/soft-sverl.md) | `synth_loop` | `behavior_probe` | `static_corpus` | 将半开放指令离线分解为冻结原子清单提供软监督，以 Gold 与保守回放缓冲区锚定真值 |
| [SOL-ExecBench](../builder-kb/notes/sol-execbench.md) | `expert_curated` | `difficulty_ladder, behavior_probe` | `gpu_kernel` | 从 124 个模型经 11 轴分层采样与对抗探针构建 235 道 Blackwell B200 核函数任务 |
| [SPADE](../builder-kb/notes/spade.md) | `self_play, synth_loop` | `env_shift, behavior_probe` | `docker_sandbox` | 单模型双角色自博弈在线编写可执行 Gym 状态机环境，以提示遗憾与语料锚定抗饱和 |
| [SpecEngineeringBench](../builder-kb/notes/specengineeringbench.md) | `mined, expert_curated` | `env_shift, difficulty_ladder` | `docker_sandbox` | 剥离 issue 线索仅给中性 PRD，覆盖 78 仓库 531 个共存缺陷的自主测试编写与定位基准 |
| [SpreadsheetBench 2](../builder-kb/notes/spreadsheetbench-2.md) | `expert_curated` | `env_shift, difficulty_ladder` | `docker_sandbox` | 321 题专家多表商业电子表格工作流基准，平均 11.8 个工作表、593.5 个修改单元格 |
| [SWE-CoWork](../builder-kb/notes/swe-cowork.md) | `expert_curated` | `env_shift` | `docker_sandbox` | 101 个真实仓库 + 每题 26 位规则驱动数字同事，头部模型 F2P ~63% 但全通过率不足 8% |
| [SWE-Craft](../builder-kb/notes/swe-craft.md) | `synth_loop` | `behavior_probe` | `docker_sandbox` | 用源码级代码属性图定位编码智能体薄弱点，通过解耦规范/构建/验证合成多类型任务 |
| [SWE-Gym](../builder-kb/notes/swe-gym.md) | `mined` | `behavior_probe` | `docker_sandbox` | 2,438 个零重叠预构建 Docker 编码环境，实践去偏筛选与单实例采样上限 |
| [SWE-smith](../builder-kb/notes/swe-smith.md) | `synth_loop` | `difficulty_ladder` | `docker_sandbox` | 反转环境搭建顺序构建 128 个统一仓库快照与 50K 可执行 SWE 任务，低成本训出 40.2% SoTA |
| [TableAgent-Bench](../builder-kb/notes/tableagent-bench.md) | `synth_loop, expert_curated` | `difficulty_ladder` | `mcp_tool` | 构建 2,275 张工业表格、6 拓扑 10 模板共 1,310 段多轮对话及 10 工具沙箱 |
| [TableBench](../builder-kb/notes/tablebench.md) | `synth_loop, expert_curated` | `difficulty_ladder` | `static_corpus` | 工业级复杂 TableQA 基准与 20K 指令集，4 大类 18 子类平均 6.26 步推理 |
| [Terminal-Bench Trajectory Guide (JamesZhu1102)](../builder-kb/notes/terminal-bench-trajectory-guide.md) | `mined` | `env_shift` | `docker_sandbox` | 剖析从本地智能体失败日志收割 Terminal-Bench 级任务的 Find-Cut-Setup-Run 流程 |
| [TraceDance](../builder-kb/notes/tracedance.md) | `mined, synth_loop` | `behavior_probe` | `static_corpus` | 从 25.2 万部署轨迹按需挖掘异常智能体行为，以锚点合成与决策点续写免去环境回放 |
| [TritonBench](../builder-kb/notes/tritonbench.md) | `mined, expert_curated` | `difficulty_ladder` | `gpu_kernel` | 184 个真实开源核函数 + 166 个 PyTorch 对齐算子，兼顾热点与长尾 Triton 生成 |
| [TSRBench](../builder-kb/notes/tsrbench.md) | `expert_curated` | `difficulty_ladder` | `static_corpus` | 4,125 题多模态时序推理基准，覆盖 4 维 15 任务 14 领域并揭示预测缩放失效 |
| [VerifierBench](../builder-kb/notes/verifierbench.md) | `mined, expert_curated` | `perturbation, behavior_probe` | `docker_sandbox` | 基于 6 基准 222 题构建 4,993 个隐藏候选测试用例（含 798 定向攻击）评测可执行验证器生成 |
| [ViDoRe V3](../builder-kb/notes/vidore-v3.md) | `corpus_snapshot, expert_curated` | `behavior_probe, difficulty_ladder` | `static_corpus` | 10 领域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛 |
| [WideSearch](../builder-kb/notes/widesearch.md) | `mined, expert_curated` | `env_shift, difficulty_ladder` | `static_corpus` | 平均每题 44 网页、1k–2k 单元格的宽表 Web 搜索基准，将 SoTA 整表成功率压至 5.1% |
