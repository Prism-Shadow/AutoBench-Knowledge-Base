# Judge KB · 文献笔记索引

[English](./README.md) | **中文**

共 41 篇笔记。跳转至 [按标签索引](#按标签索引) · [按调研方向索引](#按调研方向索引) | 返回 [Judge KB](../README.zh.md) · [引用排行](../ranking/README.zh.md)。

## 按标签索引

**标签导航**：[反作弊与隔离](#反作弊与隔离) (19) · [可解性与判分器自检](#可解性与判分器自检) (18) · [Judge 校准与对齐](#judge-校准与对齐) (17) · [确定性验证](#确定性验证) (17) · [题目真实性与去泄漏](#题目真实性与去泄漏) (12) · [Rubric 设计](#rubric-设计) (11) · [统计稳健性与防漂移](#统计稳健性与防漂移) (8) · [开放域与交付物评审](#开放域与交付物评审) (7) · [性能与抗饱和指标](#性能与抗饱和指标) (7)

### 反作弊与隔离

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附红队自攻与三盲审计判分体系。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将绕过率压低 5.5 倍。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — 900 题多步查全基准，用两段式 JSON 语义对齐、集合 F1 与独立“多余答案”状态专治撒大网对冲。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 隔离与稳定窗口防误判，量化 Harness 12pp 偏差与阶段归因。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭穿 LLM 审单测 61.9% 金标准失效率与 38% 门控后误判，用双边执行与零 LLM 变异验判分器。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 面向真实推理算子的三态校验框架（全元素/匹配比例/TVD+硬掩码）与双模 CUDA 隔离评测。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 以六类混合裁判、Blocker 门控、Hack Report 校准与双级扫描实现 Tech-Lead 判分。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，以双哈希防漂移、Hard-Error 归因与模板孪生探针保障榜单可信。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 以首轮一次性 Agentic QA 遏制刷检，集成 11 域统计/扰动/物理签核与行为红线判分。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，首创抗饱和指标 fast_p 并沉淀多层次计时、静态与对抗反作弊防线。
- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视 Log 曲线识别基准，用缺选项拒答与跨机身解耦探针检验模型是否真看懂画面。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 并证实评测器协同演化律：搜索越强，反作弊审计与统计门控越需同步升级。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 以 OCI 三作业隔离、多模态/训练质量门控、正负控制自检与系统级 SOL 评分评测跨栈 Infra。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 以解析硬件光速界构建有界 SOL Score，并借 589 例真实作弊打造软硬协同纵深防作弊沙箱。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 带外双快照验证揭示高通过率/覆盖率与缺陷检出严重脱钩（67.4% 测试把错代码当真值），跨文件定位不足 8%。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 固定 F2P/P2P 契约配盲审轨迹评审与需求溯源，揭示 31% 自报完工失败及 16% 越界篡改旧测。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，系统揭示学习型 ORM 验证器的数据分布/正则/尺寸法则与 Git 历史作弊风险。

### 可解性与判分器自检

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附红队自攻与三盲审计判分体系。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 面向自动造题的多级质检与误差归因体系，靠前置错题验真、正交归因与尾部校准实现 98.2% 正确率。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将绕过率压低 5.5 倍。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 隔离与稳定窗口防误判，量化 Harness 12pp 偏差与阶段归因。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭穿 LLM 审单测 61.9% 金标准失效率与 38% 门控后误判，用双边执行与零 LLM 变异验判分器。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与二次复核体系。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，实证揭示白盒代码检查与盲审人工 MAE 在四模态上排序完全相反。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 公式驱动金融数学造题引擎的 6 道生成期可解性硬门禁、反向变量诊断维度及源码审计揭示的校验漏洞。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用原子要点降维替代粗粒度相关性判分，结合多样性覆盖指标、三维校准与截止日污染探针评测 RAG。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业基准，以六道门禁、四联自检、Excel 原地改数重算与主动取证盲审构建可信验证。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，以双哈希防漂移、Hard-Error 归因与模板孪生探针保障榜单可信。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 以首轮一次性 Agentic QA 遏制刷检，集成 11 域统计/扰动/物理签核与行为红线判分。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 以 OCI 三作业隔离、多模态/训练质量门控、正负控制自检与系统级 SOL 评分评测跨栈 Infra。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 带外双快照验证揭示高通过率/覆盖率与缺陷检出严重脱钩（67.4% 测试把错代码当真值），跨文件定位不足 8%。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道评测基准，提出多分支校验与 GPU 峰值效率，并揭示开源判分脚本教训。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 聚焦轨迹派生题的四道质检门禁与“破坏参考解 + 盲解”判分器双向体检（原帖受限，多源核验）。

### Judge 校准与对齐

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题验证体系，含反事实修订审查、Oracle ≥ 0.9 准入、五维隔离审与环外盲测。
- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 面向多文件投行交付物的百条级加权 Rubric 与沙箱裁判 Gandalf，人机一致率超人类专家互评。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 面向自动造题的多级质检与误差归因体系，靠前置错题验真、正交归因与尾部校准实现 98.2% 正确率。
- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与二次复核体系。
- **[EvalOpt (Microsoft AgentOpt)](../notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，实证揭示白盒代码检查与盲审人工 MAE 在四模态上排序完全相反。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用原子要点降维替代粗粒度相关性判分，结合多样性覆盖指标、三维校准与截止日污染探针评测 RAG。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 以六类混合裁判、Blocker 门控、Hack Report 校准与双级扫描实现 Tech-Lead 判分。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与沙箱 Agent 裁判，以 168 次审计、33 篇原稿校准与双裁判 κ 量化自偏好。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以 72 万引用偏序训练生成式裁判，靠双序一致率与四维反混杂矩阵严苛验真品味泛化。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 推导原子 Checklist 偏差-方差权衡定理，揭示同源自裁判 Always-Yes 坍塌与稳定方案。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 固定 F2P/P2P 契约配盲审轨迹评审与需求溯源，揭示 31% 自报完工失败及 16% 越界篡改旧测。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，系统揭示学习型 ORM 验证器的数据分布/正则/尺寸法则与 Git 历史作弊风险。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态 RAG 全链路评测基准，以 6-LLM 闭卷分层、两级压测与 Gwet's AC2 校准裁判。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，以主键语义 Join、列级混合批处理判分与逐题 ≥95% 人机校准打造结构化评测标杆。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开评测与标注体系，剖析数据质量审查、后验稳定性与成本前沿（原帖受限）。

### 确定性验证

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 多智能体自主研究系统，含三层对齐核验与防泄漏评测，警示继承配方混淆真实增益。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 隔离与稳定窗口防误判，量化 Harness 12pp 偏差与阶段归因。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与二次复核体系。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 公式驱动金融数学造题引擎的 6 道生成期可解性硬门禁、反向变量诊断维度及源码审计揭示的校验漏洞。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 面向真实推理算子的三态校验框架（全元素/匹配比例/TVD+硬掩码）与双模 CUDA 隔离评测。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 以首轮一次性 Agentic QA 遏制刷检，集成 11 域统计/扰动/物理签核与行为红线判分。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，首创抗饱和指标 fast_p 并沉淀多层次计时、静态与对抗反作弊防线。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 以可用性硬熔断、对称返工负权、四分流人机消解与经济加权构建长程办公纯代码判分体系。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 以解析硬件光速界构建有界 SOL Score，并借 589 例真实作弊打造软硬协同纵深防作弊沙箱。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 固定 F2P/P2P 契约配盲审轨迹评审与需求溯源，揭示 31% 自报完工失败及 16% 越界篡改旧测。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，系统揭示学习型 ORM 验证器的数据分布/正则/尺寸法则与 Git 历史作弊风险。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道评测基准，提出多分支校验与 GPU 峰值效率，并揭示开源判分脚本教训。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，以主键语义 Join、列级混合批处理判分与逐题 ≥95% 人机校准打造结构化评测标杆。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 聚焦轨迹派生题的四道质检门禁与“破坏参考解 + 盲解”判分器双向体检（原帖受限，多源核验）。

### 题目真实性与去泄漏

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题验证体系，含反事实修订审查、Oracle ≥ 0.9 准入、五维隔离审与环外盲测。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 面向自动造题的多级质检与误差归因体系，靠前置错题验真、正交归因与尾部校准实现 98.2% 正确率。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 公式驱动金融数学造题引擎的 6 道生成期可解性硬门禁、反向变量诊断维度及源码审计揭示的校验漏洞。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业基准，以六道门禁、四联自检、Excel 原地改数重算与主动取证盲审构建可信验证。
- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视 Log 曲线识别基准，用缺选项拒答与跨机身解耦探针检验模型是否真看懂画面。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以 72 万引用偏序训练生成式裁判，靠双序一致率与四维反混杂矩阵严苛验真品味泛化。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 带外双快照验证揭示高通过率/覆盖率与缺陷检出严重脱钩（67.4% 测试把错代码当真值），跨文件定位不足 8%。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态 RAG 全链路评测基准，以 6-LLM 闭卷分层、两级压测与 Gwet's AC2 校准裁判。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 聚焦轨迹派生题的四道质检门禁与“破坏参考解 + 盲解”判分器双向体检（原帖受限，多源核验）。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开评测与标注体系，剖析数据质量审查、后验稳定性与成本前沿（原帖受限）。

### Rubric 设计

- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 面向多文件投行交付物的百条级加权 Rubric 与沙箱裁判 Gandalf，人机一致率超人类专家互评。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将绕过率压低 5.5 倍。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — 900 题多步查全基准，用两段式 JSON 语义对齐、集合 F1 与独立“多余答案”状态专治撒大网对冲。
- **[EvalOpt (Microsoft AgentOpt)](../notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用原子要点降维替代粗粒度相关性判分，结合多样性覆盖指标、三维校准与截止日污染探针评测 RAG。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 以六类混合裁判、Blocker 门控、Hack Report 校准与双级扫描实现 Tech-Lead 判分。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与沙箱 Agent 裁判，以 168 次审计、33 篇原稿校准与双裁判 κ 量化自偏好。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 以可用性硬熔断、对称返工负权、四分流人机消解与经济加权构建长程办公纯代码判分体系。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 推导原子 Checklist 偏差-方差权衡定理，揭示同源自裁判 Always-Yes 坍塌与稳定方案。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，以主键语义 Join、列级混合批处理判分与逐题 ≥95% 人机校准打造结构化评测标杆。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开评测与标注体系，剖析数据质量审查、后验稳定性与成本前沿（原帖受限）。

### 统计稳健性与防漂移

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 多智能体自主研究系统，含三层对齐核验与防泄漏评测，警示继承配方混淆真实增益。
- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭穿 LLM 审单测 61.9% 金标准失效率与 38% 门控后误判，用双边执行与零 LLM 变异验判分器。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，以双哈希防漂移、Hard-Error 归因与模板孪生探针保障榜单可信。
- **[metabench](../notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 用 1D-IRT 与 Fisher 信息把 2.8 万题压至 <3%（858 题），以 0.58% RMSE 高保真还原总榜。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 并证实评测器协同演化律：搜索越强，反作弊审计与统计门控越需同步升级。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 推导原子 Checklist 偏差-方差权衡定理，揭示同源自裁判 Always-Yes 坍塌与稳定方案。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态 RAG 全链路评测基准，以 6-LLM 闭卷分层、两级压测与 Gwet's AC2 校准裁判。

### 开放域与交付物评审

- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 面向多文件投行交付物的百条级加权 Rubric 与沙箱裁判 Gandalf，人机一致率超人类专家互评。
- **[EvalOpt (Microsoft AgentOpt)](../notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，实证揭示白盒代码检查与盲审人工 MAE 在四模态上排序完全相反。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业基准，以六道门禁、四联自检、Excel 原地改数重算与主动取证盲审构建可信验证。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与沙箱 Agent 裁判，以 168 次审计、33 篇原稿校准与双裁判 κ 量化自偏好。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 以可用性硬熔断、对称返工负权、四分流人机消解与经济加权构建长程办公纯代码判分体系。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以 72 万引用偏序训练生成式裁判，靠双序一致率与四维反混杂矩阵严苛验真品味泛化。

### 性能与抗饱和指标

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附红队自攻与三盲审计判分体系。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 面向真实推理算子的三态校验框架（全元素/匹配比例/TVD+硬掩码）与双模 CUDA 隔离评测。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，首创抗饱和指标 fast_p 并沉淀多层次计时、静态与对抗反作弊防线。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 并证实评测器协同演化律：搜索越强，反作弊审计与统计门控越需同步升级。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 以 OCI 三作业隔离、多模态/训练质量门控、正负控制自检与系统级 SOL 评分评测跨栈 Infra。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 以解析硬件光速界构建有界 SOL Score，并借 589 例真实作弊打造软硬协同纵深防作弊沙箱。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道评测基准，提出多分支校验与 GPU 峰值效率，并揭示开源判分脚本教训。

---

## 按调研方向索引

### [01. 财务 Benchmark](../../Material-Collection/01-finance-benchmark.md)

- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 面向多文件投行交付物的百条级加权 Rubric 与沙箱裁判 Gandalf，人机一致率超人类专家互评。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 28,860 题中美金融基准，采用全规则判分与含滑点手续费的实时模拟盘评估。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 公式驱动金融数学造题引擎的 6 道生成期可解性硬门禁、反向变量诊断维度及源码审计揭示的校验漏洞。

### [06. Code Benchmark](../../Material-Collection/06-code-benchmark.md)

- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 以六类混合裁判、Blocker 门控、Hack Report 校准与双级扫描实现 Tech-Lead 判分。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 带外双快照验证揭示高通过率/覆盖率与缺陷检出严重脱钩（67.4% 测试把错代码当真值），跨文件定位不足 8%。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 真实仓库级 SWE 环境，系统揭示学习型 ORM 验证器的数据分布/正则/尺寸法则与 Git 历史作弊风险。

### [07. Cowork 和多轮交互 Benchmark](../../Material-Collection/07-cowork-multi-turn-benchmark.md)

- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 多服务 Cowork 合成环境，用三联判分门控与教师三桶过滤保证任务可解与判准一致。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题 Office 交付物基准，实证揭示白盒代码检查与盲审人工 MAE 在四模态上排序完全相反。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 120 题 6 域专业基准，以六道门禁、四联自检、Excel 原地改数重算与主动取证盲审构建可信验证。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 以可用性硬熔断、对称返工负权、四分流人机消解与经济加权构建长程办公纯代码判分体系。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 固定 F2P/P2P 契约配盲审轨迹评审与需求溯源，揭示 31% 自报完工失败及 16% 越界篡改旧测。

### [08. Long Horizon Benchmark](../../Material-Collection/08-long-horizon-benchmark.md)

- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 以首轮一次性 Agentic QA 遏制刷检，集成 11 域统计/扰动/物理签核与行为红线判分。

### [09. Infra Benchmark](../../Material-Collection/09-infra-benchmark.md)

- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 面向真实推理算子的三态校验框架（全元素/匹配比例/TVD+硬掩码）与双模 CUDA 隔离评测。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 基准，首创抗饱和指标 fast_p 并沉淀多层次计时、静态与对抗反作弊防线。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 以 OCI 三作业隔离、多模态/训练质量门控、正负控制自检与系统级 SOL 评分评测跨栈 Infra。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 以解析硬件光速界构建有界 SOL Score，并借 589 例真实作弊打造软硬协同纵深防作弊沙箱。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — Triton 算子双通道评测基准，提出多分支校验与 GPU 峰值效率，并揭示开源判分脚本教训。

### [12. 知识检索 Benchmark](../../Material-Collection/12-knowledge-retrieval-benchmark.md)

- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — 900 题多步查全基准，用两段式 JSON 语义对齐、集合 F1 与独立“多余答案”状态专治撒大网对冲。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 用原子要点降维替代粗粒度相关性判分，结合多样性覆盖指标、三维校准与截止日污染探针评测 RAG。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 多模态 RAG 全链路评测基准，以 6-LLM 闭卷分层、两级压测与 Gwet's AC2 校准裁判。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 200 题宽表查全基准，以主键语义 Join、列级混合批处理判分与逐题 ≥95% 人机校准打造结构化评测标杆。

### [15. Math / Physics Benchmark](../../Material-Collection/15-math-physics-benchmark.md)

- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 结合确定性检验与沙箱 Agent 裁判，以 168 次审计、33 篇原稿校准与双裁判 κ 量化自偏好。

### [17. Auto Research Benchmark](../../Material-Collection/17-auto-research-benchmark.md)

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 22 题 Agentic-RL 基准，揭示 91% 失败尝试自称完成，附红队自攻与三盲审计判分体系。

### [19. Auto Benchmark 相关工作](../../Material-Collection/19-auto-benchmark.md)

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题验证体系，含反事实修订审查、Oracle ≥ 0.9 准入、五维隔离审与环外盲测。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 面向自动造题的多级质检与误差归因体系，靠前置错题验真、正交归因与尾部校准实现 98.2% 正确率。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 跨 8 基准 749 题任务级审计，揭示 71.7% 缺陷误杀有效解，独立容器验补丁将绕过率压低 5.5 倍。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 揭穿 LLM 审单测 61.9% 金标准失效率与 38% 门控后误判，用双边执行与零 LLM 变异验判分器。
- **[EvalOpt (Microsoft AgentOpt)](../notes/evalopt.zh.md)**（[论文](https://arxiv.org/abs/2612.02431) · [代码](https://github.com/microsoft/EvalOpt) · [博客](https://microsoft.github.io/EvalOpt/)） — 用跨源分歧采样与实现/效果双分离检验演化开放域评估器，回滚时保留诊断，19 域一致率达 69.6%。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 统一评测基座，以双哈希防漂移、Hard-Error 归因与模板孪生探针保障榜单可信。
- **[metabench](../notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 用 1D-IRT 与 Fisher 信息把 2.8 万题压至 <3%（858 题），以 0.58% RMSE 高保真还原总榜。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 推导原子 Checklist 偏差-方差权衡定理，揭示同源自裁判 Always-Yes 坍塌与稳定方案。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 聚焦轨迹派生题的四道质检门禁与“破坏参考解 + 盲解”判分器双向体检（原帖受限，多源核验）。

### [20. AutoResearch 相关工作](../../Material-Collection/20-auto-research.md)

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 多智能体自主研究系统，含三层对齐核验与防泄漏评测，警示继承配方混淆真实增益。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 在三项 AI 研究基准创 SoTA 并证实评测器协同演化律：搜索越强，反作弊审计与统计门控越需同步升级。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 以 72 万引用偏序训练生成式裁判，靠双序一致率与四维反混杂矩阵严苛验真品味泛化。

### [21. 数据合成相关工作](../../Material-Collection/21-data-synthesis.md)

- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 微软 AgentOpt 环境闭环中的状态优先 Checker、零免费分 Guard 与二次复核体系。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开评测与标注体系，剖析数据质量审查、后验稳定性与成本前沿（原帖受限）。

### [22. 多模态与影视媒体 Benchmark](../../Material-Collection/22-multimodal-media-benchmark.md)

- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视 Log 曲线识别基准，用缺选项拒答与跨机身解耦探针检验模型是否真看懂画面。

### [23. 具身智能与机器人 Benchmark](../../Material-Collection/23-embodied-robotics-benchmark.md)

- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 入库前红队攻防验判分器、HTTP 隔离与稳定窗口防误判，量化 Harness 12pp 偏差与阶段归因。
