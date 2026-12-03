# Builder KB · 文献笔记索引

[English](./README.md) | **中文**

共 41 篇笔记。跳转至 [按标签索引](#按标签索引) · [按调研方向索引](#按调研方向索引) | 返回 [Builder KB](../README.zh.md) · [引用排行](../ranking/README.zh.md)。

## 按标签索引

**标签导航**：[难度与抗饱和](#难度与抗饱和) (24) · [沙箱与 Runtime](#沙箱与-runtime) (21) · [任务设计](#任务设计) (20) · [真值与参考解](#真值与参考解) (17) · [行为探针与筛选](#行为探针与筛选) (11) · [自动造题闭环](#自动造题闭环) (10) · [真实轨迹挖矿](#真实轨迹挖矿) (6) · [检索语料构建](#检索语料构建) (5) · [多智能体与实验编排](#多智能体与实验编排) (3)

### 难度与抗饱和

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料与实例化指导才能打破自主造题饱和。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 仿脑–小脑规划-执行与错题对照精炼自动造题框架，低成本将饱和老数据重铸为高难多模态基准。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域 900 题时间锚定因果链查全基准，65% 为集合答案。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身框架，以三档物理约束测编码智能体控制边界。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁开源公式驱动金融数学造题引擎，用 148 条公式、反向遮蔽与树状 DAG 合成零误差难题。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 20+ 维护者共建 132 题代码可合并性基准，以欠规格指令、3× 彻底性与 80% 改写解防饱和。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 覆盖 6 域 21 种形态的 120 题 Harbor 协同基准，以时空六维挑战与六道专家门禁还原真实职场。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 棕地仿真替代单轮问答。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 优化基准，以可执行 Oracle、多轮反馈编排与 v0.1 尺寸治理为核心。
- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视飓风实战基准，由单一厂商公式代码库同步派生正负样本、合成色卡与解析基线。
- **[metabench](../notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 基于 6,875 个模型作答构建的稀疏评测选点方法，配互斥 A/B 双集与选项置换防记忆。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗与质量门控工时/估价双经济锚点构建的长程真实办公交付基准。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 通用多线程开放式自动化研究系统横跨训练/加速/算子三栈创 SoTA，并沉淀自动化研究基准三判准。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡异构集群与多模态生产系统的跨栈训练/推理优化基准，首创 OCI 层交付与单卡 Lite 集。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 模型分层抽取 235 题 B200 算子库，以对抗 Agent 探针排雷并进化隐藏强基线。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与多缺陷定位。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的协同编程基准，头部模型 F2P ~63% 而整题通过不足 8%。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛闭环。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题均值 44 网页、上千单元格的宽搜索表格基准，五阶段漏斗质控将 SOTA 整表成功率压至 5.1%。

### 沙箱与 Runtime

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 事故的 22 题 Harbor 基准，含信息差校准与去等待噪声工程。
- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者以心理测量学蓝图、四专家闭环与冻结 MCP 沙箱构建的端到端交付基准。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身框架，以三档物理约束测编码智能体控制边界。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 以金标准执行为核心的代码/Harbor 环境审计与加固工具链，低成本筛修坏测并去污 RL 训练轨迹。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 真值源与行为探针闭环造境，有效任务率从 21.4% 提至 58.5%。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，采集 41 算子真实负载并用 apply() 零侵入部署。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 覆盖 6 域 21 种形态的 120 题 Harbor 协同基准，以时空六维挑战与六道专家门禁还原真实职场。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 开放模型统一评测与压测基座，以进度中继、双 UID 无密沙箱与并行编排消除隐性失真。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 棕地仿真替代单轮问答。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 优化基准，以可执行 Oracle、多轮反馈编排与 v0.1 尺寸治理为核心。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
- **[Recipe + Runtime 环境合成](../notes/recipe-runtime-env-synthesis.zh.md)**（[原帖](https://xhslink.cn/o/1NiK7fJbNnM)） — 对照 Harbor、EnvOpt 等拆解 Recipe+Runtime 解耦范式（原帖受限）。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡异构集群与多模态生产系统的跨栈训练/推理优化基准，首创 OCI 层交付与单卡 Lite 集。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 模型分层抽取 235 题 B200 算子库，以对抗 Agent 探针排雷并进化隐藏强基线。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的协同编程基准，头部模型 F2P ~63% 而整题通过不足 8%。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码环境，实证抗偏置建环、实例上限截断与计算扩展规律。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 拆解从本地 Agent 翻车轨迹按“找-切-造-跑”提炼终端考题的实战流水线（原 X 帖受限，多源交叉核验）。

### 任务设计

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料与实例化指导才能打破自主造题饱和。
- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者以心理测量学蓝图、四专家闭环与冻结 MCP 沙箱构建的端到端交付基准。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 仿脑–小脑规划-执行与错题对照精炼自动造题框架，低成本将饱和老数据重铸为高难多模态基准。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身框架，以三档物理约束测编码智能体控制边界。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 20+ 维护者共建 132 题代码可合并性基准，以欠规格指令、3× 彻底性与 80% 改写解防饱和。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 覆盖 6 域 21 种形态的 120 题 Harbor 协同基准，以时空六维挑战与六道专家门禁还原真实职场。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理学家基于本人原研构建的 56 题端到端科研基准，经 182→56 专家双审与 SOTA 试跑排雷。
- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 棕地仿真替代单轮问答。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗与质量门控工时/估价双经济锚点构建的长程真实办公交付基准。
- **[Recipe + Runtime 环境合成](../notes/recipe-runtime-env-synthesis.zh.md)**（[原帖](https://xhslink.cn/o/1NiK7fJbNnM)） — 对照 Harbor、EnvOpt 等拆解 Recipe+Runtime 解耦范式（原帖受限）。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 通用多线程开放式自动化研究系统横跨训练/加速/算子三栈创 SoTA，并沉淀自动化研究基准三判准。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡异构集群与多模态生产系统的跨栈训练/推理优化基准，首创 OCI 层交付与单卡 Lite 集。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 将半开放指令离线拆解为冻结原子清单构建软监督，并用 Gold 与保守 Replay 守住数据真值。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与多缺陷定位。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的协同编程基准，头部模型 F2P ~63% 而整题通过不足 8%。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 拆解从本地 Agent 翻车轨迹按“找-切-造-跑”提炼终端考题的实战流水线（原 X 帖受限，多源交叉核验）。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开数据基建与标注实践，拆解数据品味与高信噪比造数原则（原 X 长文受限）。

### 真值与参考解

- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者以心理测量学蓝图、四专家闭环与冻结 MCP 沙箱构建的端到端交付基准。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域 900 题时间锚定因果链查全基准，65% 为集合答案。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁开源公式驱动金融数学造题引擎，用 148 条公式、反向遮蔽与树状 DAG 合成零误差难题。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题框架，用 GitHub 快照、AST 切片与融合池化压至约 270 美元。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理学家基于本人原研构建的 56 题端到端科研基准，经 182→56 专家双审与 SOTA 试跑排雷。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 优化基准，以可执行 Oracle、多轮反馈编排与 v0.1 尺寸治理为核心。
- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视飓风实战基准，由单一厂商公式代码库同步派生正负样本、合成色卡与解析基线。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗与质量门控工时/估价双经济锚点构建的长程真实办公交付基准。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 借大规模同域同期引用偏序与多维控制集构造品味监督，并用循环赛 GRPO 优化开放立意生成。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 将半开放指令离线拆解为冻结原子清单构建软监督，并用 Gold 与保守 Replay 守住数据真值。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与多缺陷定位。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码环境，实证抗偏置建环、实例上限截断与计算扩展规律。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛闭环。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开数据基建与标注实践，拆解数据品味与高信噪比造数原则（原 X 长文受限）。

### 行为探针与筛选

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 事故的 22 题 Harbor 基准，含信息差校准与去等待噪声工程。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 以金标准执行为核心的代码/Harbor 环境审计与加固工具链，低成本筛修坏测并去污 RL 训练轨迹。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 真值源与行为探针闭环造境，有效任务率从 21.4% 提至 58.5%。
- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理学家基于本人原研构建的 56 题端到端科研基准，经 182→56 专家双审与 SOTA 试跑排雷。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 开放模型统一评测与压测基座，以进度中继、双 UID 无密沙箱与并行编排消除隐性失真。
- **[metabench](../notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 基于 6,875 个模型作答构建的稀疏评测选点方法，配互斥 A/B 双集与选项置换防记忆。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 借大规模同域同期引用偏序与多维控制集构造品味监督，并用循环赛 GRPO 优化开放立意生成。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 将半开放指令离线拆解为冻结原子清单构建软监督，并用 Gold 与保守 Replay 守住数据真值。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 模型分层抽取 235 题 B200 算子库，以对抗 Agent 探针排雷并进化隐藏强基线。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码环境，实证抗偏置建环、实例上限截断与计算扩展规律。

### 自动造题闭环

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 开源多智能体波次科研栈，3 天跑 6,164 场实验并沉淀 15k 认识论图谱刷新 NanoChat。
- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料与实例化指导才能打破自主造题饱和。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 仿脑–小脑规划-执行与错题对照精炼自动造题框架，低成本将饱和老数据重铸为高难多模态基准。
- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 以金标准执行为核心的代码/Harbor 环境审计与加固工具链，低成本筛修坏测并去污 RL 训练轨迹。
- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 真值源与行为探针闭环造境，有效任务率从 21.4% 提至 58.5%。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁开源公式驱动金融数学造题引擎，用 148 条公式、反向遮蔽与树状 DAG 合成零误差难题。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，采集 41 算子真实负载并用 apply() 零侵入部署。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题框架，用 GitHub 快照、AST 切片与融合池化压至约 270 美元。
- **[Recipe + Runtime 环境合成](../notes/recipe-runtime-env-synthesis.zh.md)**（[原帖](https://xhslink.cn/o/1NiK7fJbNnM)） — 对照 Harbor、EnvOpt 等拆解 Recipe+Runtime 解耦范式（原帖受限）。

### 真实轨迹挖矿

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 事故的 22 题 Harbor 基准，含信息差校准与去等待噪声工程。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，采集 41 算子真实负载并用 apply() 零侵入部署。
- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 20+ 维护者共建 132 题代码可合并性基准，以欠规格指令、3× 彻底性与 80% 改写解防饱和。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题均值 44 网页、上千单元格的宽搜索表格基准，五阶段漏斗质控将 SOTA 整表成功率压至 5.1%。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 拆解从本地 Agent 翻车轨迹按“找-切-造-跑”提炼终端考题的实战流水线（原 X 帖受限，多源交叉核验）。

### 检索语料构建

- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域 900 题时间锚定因果链查全基准，65% 为集合答案。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题框架，用 GitHub 快照、AST 切片与融合池化压至约 270 美元。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛闭环。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题均值 44 网页、上千单元格的宽搜索表格基准，五阶段漏斗质控将 SOTA 整表成功率压至 5.1%。

### 多智能体与实验编排

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 开源多智能体波次科研栈，3 天跑 6,164 场实验并沉淀 15k 认识论图谱刷新 NanoChat。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 通用多线程开放式自动化研究系统横跨训练/加速/算子三栈创 SoTA，并沉淀自动化研究基准三判准。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 借大规模同域同期引用偏序与多维控制集构造品味监督，并用循环赛 GRPO 优化开放立意生成。

---

## 按调研方向索引

### [01. 财务 Benchmark](../../Material-Collection/01-finance-benchmark.md)

- **[BankerToolBench](../notes/bankertoolbench.zh.md)**（[论文](https://arxiv.org/abs/2604.11304) · [代码](https://github.com/Handshake-AI-Research/bankertoolbench) · [博客](https://joinhandshake.com/research/benchmarks/bankertool-bench/) · [数据](https://huggingface.co/datasets/handshake-ai-research/bankertoolbench)） — 联合 502 名投行从业者以心理测量学蓝图、四专家闭环与冻结 MCP 沙箱构建的端到端交付基准。
- **[BizFinBench.v2](../notes/bizfinbench-v2.zh.md)**（[论文](https://arxiv.org/abs/2601.06401) · [代码](https://github.com/HiThink-Research/BizFinBench.v2) · [博客](https://hithink-research.github.io/BizFinBench.v2/) · [数据](https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2)） — 源自真实中美股市查询的双语金融评测集，覆盖 8 类离线问答与 2 类在线决策任务。
- **[FinMathBench](../notes/finmathbench.zh.md)**（[论文](https://doi.org/10.1609/aaai.v40i37.40358) · [代码](https://github.com/ant-research/FinMathBench)） — 蚂蚁开源公式驱动金融数学造题引擎，用 148 条公式、反向遮蔽与树状 DAG 合成零误差难题。

### [06. Code Benchmark](../../Material-Collection/06-code-benchmark.md)

- **[FrontierCode 2.0](../notes/frontiercode-2.zh.md)**（[博客](https://cognition.com/blog/frontier-code-2.0) · [官网](https://cognition.com/frontiercode)） — 20+ 维护者共建 132 题代码可合并性基准，以欠规格指令、3× 彻底性与 80% 改写解防饱和。
- **[SpecEngineeringBench](../notes/specengineeringbench.zh.md)**（[论文](https://arxiv.org/abs/2611.32973) · [代码](https://github.com/TokenWave-AI/SpecEngineeringBench) · [博客](https://tokenwave-ai.github.io/SpecEngineeringBench-Page/) · [数据](https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench)） — 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与多缺陷定位。
- **[SWE-Gym](../notes/swe-gym.zh.md)**（[论文](https://arxiv.org/abs/2412.21139) · [代码](https://github.com/SWE-Gym/SWE-Gym) · [数据](https://huggingface.co/SWE-Gym)） — 2,438 个零重叠预构建 Docker 代码环境，实证抗偏置建环、实例上限截断与计算扩展规律。

### [07. Cowork 和多轮交互 Benchmark](../../Material-Collection/07-cowork-multi-turn-benchmark.md)

- **[CoworkEnv](../notes/coworkenv.zh.md)**（[论文](https://arxiv.org/abs/2610.24960) · [代码](https://github.com/HKUST-KnowComp/CoworkEnv) · [博客](https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1)） — 能力驱动的 12 服务 Harbor 环境合成框架，同一套环境同时支撑 SFT 与在线 RL 训练。
- **[EvoCowork](../notes/evocowork.zh.md)**（[论文](https://arxiv.org/abs/2610.14828) · [代码](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark)） — 240 题四模态 Harbor 办公基准，揭示单模态进化增益难以直接迁移到跨文件协同任务。
- **[FrontierCowork](../notes/frontiercowork.zh.md)**（[论文](https://arxiv.org/abs/2611.41685) · [代码](https://github.com/nf202/FrontierCowork)） — 覆盖 6 域 21 种形态的 120 题 Harbor 协同基准，以时空六维挑战与六道专家门禁还原真实职场。
- **[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)**（[论文](https://arxiv.org/abs/2607.27155) · [代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) · [博客](https://omegause-officeval.github.io/) · [数据](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)） — 经 1,715→100 专家漏斗与质量门控工时/估价双经济锚点构建的长程真实办公交付基准。
- **[SWE-CoWork](../notes/swe-cowork.zh.md)**（[论文](https://arxiv.org/abs/2611.20218) · [代码](https://github.com/TokenWave-AI/swe-cowork-bench) · [博客](https://tokenwave-ai.github.io/swe-cowork-page) · [数据](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)） — 101 真实仓库配 26 名规则受控数字同事的协同编程基准，头部模型 F2P ~63% 而整题通过不足 8%。

### [08. Long Horizon Benchmark](../../Material-Collection/08-long-horizon-benchmark.md)

- **[GDPx (SemiAnalysis)](../notes/gdpx.zh.md)**（[博客](https://newsletter.semianalysis.com/p/gdpx-measuring-frontier-model-capabilities) · [官网](https://gdpx.semianalysis.com/)） — 联合 14 家垂直环境厂商构建的 11 域 206 题长程基准，以高 ROI 棕地仿真替代单轮问答。

### [09. Infra Benchmark](../../Material-Collection/09-infra-benchmark.md)

- **[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)**（[论文](https://arxiv.org/abs/2601.00227) · [代码](https://github.com/flashinfer-ai/flashinfer-bench) · [博客](https://flashinfer.ai/2025/10/21/flashinfer-bench.html) · [数据](https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace)） — 定义 FlashInfer Trace 四元组协议，采集 41 算子真实负载并用 apply() 零侵入部署。
- **[KernelBench](../notes/kernelbench.zh.md)**（[论文](https://arxiv.org/abs/2502.10517) · [代码](https://github.com/ScalingIntelligence/KernelBench) · [博客](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [数据](https://huggingface.co/datasets/ScalingIntelligence/KernelBench)） — 250 题 GPU Kernel 优化基准，以可执行 Oracle、多轮反馈编排与 v0.1 尺寸治理为核心。
- **[MultiKernelBench](../notes/multikernelbench.zh.md)**（[论文](https://arxiv.org/abs/2507.17773) · [代码](https://github.com/wzzll123/MultiKernelBench)） — 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
- **[RSIBench-Infra](../notes/rsibench-infra.zh.md)**（[论文](https://arxiv.org/abs/2611.24395) · [博客](https://rsibench-infra.github.io)） — 面向最高 32 卡异构集群与多模态生产系统的跨栈训练/推理优化基准，首创 OCI 层交付与单卡 Lite 集。
- **[SOL-ExecBench](../notes/sol-execbench.zh.md)**（[论文](https://arxiv.org/abs/2603.19173) · [代码](https://github.com/NVIDIA/sol-execbench) · [博客](https://research.nvidia.com/benchmarks/sol-execbench) · [数据](https://huggingface.co/datasets/nvidia/SOL-ExecBench)） — 从 124 模型分层抽取 235 题 B200 算子库，以对抗 Agent 探针排雷并进化隐藏强基线。
- **[TritonBench](../notes/tritonbench.zh.md)**（[论文](https://arxiv.org/abs/2502.14752) · [代码](https://github.com/thunlp/TritonBench) · [数据](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)） — 以 184 个真实开源算子与 166 个 PyTorch 对齐算子互补覆盖高频与长尾算子生成场景。

### [12. 知识检索 Benchmark](../../Material-Collection/12-knowledge-retrieval-benchmark.md)

- **[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.1023/) · [代码](https://github.com/texttron/BrowseComp-Plus) · [博客](https://texttron.github.io/BrowseComp-Plus/) · [数据](https://huggingface.co/datasets/Tevatron/browsecomp-plus)） — 10 万篇固定网页快照 + 困难负例语料构造范式，保障深度搜索基准长期可复现。
- **[DeepSearchQA](../notes/deepsearchqa.zh.md)**（[论文](https://arxiv.org/abs/2601.20975) · [代码](https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md) · [博客](https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/) · [数据](https://huggingface.co/datasets/google/deepsearchqa)） — Google DeepMind 构造的 17 域 900 题时间锚定因果链查全基准，65% 为集合答案。
- **[FreshStack](../notes/freshstack.zh.md)**（[论文](https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html) · [代码](https://github.com/fresh-stack/freshstack) · [博客](https://fresh-stack.github.io/) · [数据](https://huggingface.co/datasets/freshstack/queries-oct-2024)） — 面向新兴技术域的自动 RAG 造题框架，用 GitHub 快照、AST 切片与融合池化压至约 270 美元。
- **[ViDoRe V3](../notes/vidore-v3.zh.md)**（[论文](https://aclanthology.org/2026.acl-long.755/) · [代码](https://github.com/illuin-tech/vidore-benchmark) · [博客](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [数据](https://huggingface.co/collections/vidore/vidore-benchmark-v3)） — 10 域 2.6 万页 6 语种多模态 RAG 基准，首创盲上下文摘要出题与高召回 VLM 预筛闭环。
- **[WideSearch](../notes/widesearch.zh.md)**（[论文](https://arxiv.org/abs/2508.07999) · [代码](https://github.com/ByteDance-Seed/WideSearch) · [博客](https://widesearch-seed.github.io/) · [数据](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)） — 单题均值 44 网页、上千单元格的宽搜索表格基准，五阶段漏斗质控将 SOTA 整表成功率压至 5.1%。

### [15. Math / Physics Benchmark](../../Material-Collection/15-math-physics-benchmark.md)

- **[FrontierPhysics](../notes/frontierphysics.zh.md)**（[论文](https://arxiv.org/abs/2611.06910) · [代码](https://github.com/benchflow-ai/benchflow) · [博客](https://www.benchflow.ai/frontierphysics)） — 42 位物理学家基于本人原研构建的 56 题端到端科研基准，经 182→56 专家双审与 SOTA 试跑排雷。

### [17. Auto Research Benchmark](../../Material-Collection/17-auto-research-benchmark.md)

- **[AgenticRL-Bench](../notes/agenticrl-bench.zh.md)**（[代码](https://github.com/eigent-ai/agenticrl-bench) · [博客](https://agenticrl-bench.env-lab.ai/blog/agentic-rl-bench) · [数据](https://huggingface.co/datasets/EigentAI/agenticrl-bench)） — 基于真实 Agentic-RL 事故的 22 题 Harbor 基准，含信息差校准与去等待噪声工程。

### [19. Auto Benchmark 相关工作](../../Material-Collection/19-auto-benchmark.md)

- **[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md)**（[论文](https://arxiv.org/abs/2610.38882) · [代码](https://github.com/facebookresearch/RAM) · [博客](https://facebookresearch.github.io/RAM/blogs/autobench/)） — Meta RAM 自动造题框架，证明必须挂载细粒度 Grounding 语料与实例化指导才能打破自主造题饱和。
- **[BenchHarness](../notes/benchharness.zh.md)**（[论文](https://arxiv.org/abs/2606.06462) · [代码](https://github.com/Shiyun-x/Benchmark-Agent) · [博客](https://benchmarkagent.github.io/)） — 仿脑–小脑规划-执行与错题对照精炼自动造题框架，低成本将饱和老数据重铸为高难多模态基准。
- **[Benchmarks' Last Exam](../notes/benchmarks-last-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.27622) · [代码](https://github.com/ZekkiCat/Benchmarks-Last-Exam) · [博客](https://benchmarks-last-exam.com/)） — 审计 8 基准 749 题与 86 基准寿命，揭示 2026 半衰期缩至 3.8 月，唯改环境与契约能抗饱和。
- **[EnvAudit](../notes/envaudit.zh.md)**（[论文](https://arxiv.org/abs/2606.16062) · [博客](https://envaudit.shreshthrajan.com) · [原帖](https://x.com/shreshthrajan/status/2125319665081532500)） — 以金标准执行为核心的代码/Harbor 环境审计与加固工具链，低成本筛修坏测并去污 RL 训练轨迹。
- **[gBench](../notes/gbench.zh.md)**（[代码](https://github.com/google-deepmind/gbench)） — DeepMind 开放模型统一评测与压测基座，以进度中继、双 UID 无密沙箱与并行编排消除隐性失真。
- **[metabench](../notes/metabench.zh.md)**（[论文](https://arxiv.org/abs/2407.12844) · [代码](https://github.com/adkipnis/metabench) · [数据](https://huggingface.co/datasets/HCAI/metabench)） — 基于 6,875 个模型作答构建的稀疏评测选点方法，配互斥 A/B 双集与选项置换防记忆。
- **[Soft-SVeRL (Cohere Labs)](../notes/soft-sverl.zh.md)**（[论文](https://arxiv.org/abs/2605.28561) · [博客](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27) · [原帖](https://x.com/Cohere_Labs/status/2125269188172464243)） — 将半开放指令离线拆解为冻结原子清单构建软监督，并用 Gold 与保守 Replay 守住数据真值。
- **[大bench时代生存指南 (JamesZhu1102)](../notes/terminal-bench-trajectory-guide.zh.md)**（[原帖](https://x.com/JamesZhu1102/status/2126350662892138733)） — 拆解从本地 Agent 翻车轨迹按“找-切-造-跑”提炼终端考题的实战流水线（原 X 帖受限，多源交叉核验）。

### [20. AutoResearch 相关工作](../../Material-Collection/20-auto-research.md)

- **[AutoAutoResearch (rekursiv.ai)](../notes/autoautoresearch.zh.md)**（[代码](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat) · [博客](https://rekursiv.ai/blog/autoautoresearch/)） — 开源多智能体波次科研栈，3 天跑 6,164 场实验并沉淀 15k 认识论图谱刷新 NanoChat。
- **[Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md)**（[代码](https://github.com/recursive-org/first-steps-toward-automated-ai-research) · [博客](https://recursive.com/updates/first-steps-toward-automated-ai-research)） — 通用多线程开放式自动化研究系统横跨训练/加速/算子三栈创 SoTA，并沉淀自动化研究基准三判准。
- **[Scientific Taste (RLCF)](../notes/scientific-taste.zh.md)**（[论文](https://arxiv.org/abs/2603.14473) · [代码](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) · [博客](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [数据](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)） — 借大规模同域同期引用偏序与多维控制集构造品味监督，并用循环赛 GRPO 优化开放立意生成。

### [21. 数据合成相关工作](../../Material-Collection/21-data-synthesis.md)

- **[EnvOpt](../notes/envopt.zh.md)**（[论文](https://arxiv.org/abs/2611.41901) · [代码](https://github.com/microsoft/EnvOpt) · [博客](https://microsoft.github.io/EnvOpt/) · [原帖](https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40)） — 用 World→Scene→Task 真值源与行为探针闭环造境，有效任务率从 21.4% 提至 58.5%。
- **[Recipe + Runtime 环境合成](../notes/recipe-runtime-env-synthesis.zh.md)**（[原帖](https://xhslink.cn/o/1NiK7fJbNnM)） — 对照 Harbor、EnvOpt 等拆解 Recipe+Runtime 解耦范式（原帖受限）。
- **[数据 Taste (DatumWell)](../notes/data-taste-datumwell.zh.md)**（[博客](https://datumwell.io/zh/blog) · [官网](https://datumwell.io/zh) · [原帖](https://x.com/allen_datumwell/status/2123813175644782633)） — 借 DatumWell 公开数据基建与标注实践，拆解数据品味与高信噪比造数原则（原 X 长文受限）。

### [22. 多模态与影视媒体 Benchmark](../../Material-Collection/22-multimodal-media-benchmark.md)

- **[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md)**（[论文](https://arxiv.org/abs/2611.32172) · [代码](https://github.com/MediaStorm-Tech/MediaStormBench) · [博客](https://tech.ysjf.com/mediastormbench) · [数据](https://huggingface.co/datasets/mediatech-tech/MediaStormBench) · [原帖](https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw)） — 影视飓风实战基准，由单一厂商公式代码库同步派生正负样本、合成色卡与解析基线。

### [23. 具身智能与机器人 Benchmark](../../Material-Collection/23-embodied-robotics-benchmark.md)

- **[Embodied First Exam](../notes/embodied-first-exam.zh.md)**（[论文](https://arxiv.org/abs/2611.12177) · [代码](https://github.com/mll-lab-nu/embodied-first-exam) · [博客](https://www.embodied-first-exam.ai/) · [数据](https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public)） — 覆盖 35 套件 47 机器人 1,156 题的 Harbor 具身框架，以三档物理约束测编码智能体控制边界。
