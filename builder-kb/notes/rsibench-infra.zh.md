---
title: 'RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?'
short_name: RSIBench-Infra
year: 2026
authors: Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)
tags:
- 沙箱与 Runtime
- 难度与抗饱和
- 任务设计
category: 09-infra-benchmark
one_liner: 面向最高 32 卡异构集群与多模态生产系统的跨栈训练/推理优化基准，首创 OCI 层交付与单卡 Lite 集。
links:
  paper: https://arxiv.org/abs/2611.24395
  blog: https://rsibench-infra.github.io
---

# RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?

[English](./rsibench-infra.md) | **中文**

> **核心提要**：ByteDance Seed 与清华 AIR 联合 SIA-Lab（arXiv 2026-11）推出的生产级基础设施优化基准，将 AI Infra 评测从单机单核彻底推进到**最高 4×8=32 卡异构集群（NVIDIA H20 GPU + 华为昇腾 910B2 NPU）、跨引擎/内核/指令全软件栈的端到端训练与推理优化**，直接瞄准递归自我改进（RSI）的算力效率核心瓶颈。全套基准涵盖 **20 个生产级任务**（16 推理 + 4 全参数 BF16 训练，横跨 1.7B–2.8T 参数、6+ 模态、7 大引擎）及 **5 题单卡 H20 Lite Set**，基于 Harbor $\mathcal{T}=(\mathcal{I},\mathcal{E},\mathcal{V})$ 抽象与真实官方 Cookbook/配方构建；为支持跨仓库与已编译二进制修改，首创 **OCI 文件系统镜像层交付协议（`submit_oci.tar.gz`）** 与 **Agent / Serve-Train / Benchmark 三作业物理隔离**，并借助 **AISimulate** 将解析 Speed-of-Light（SOL）参考推广至全系统级端到端吞吐。

---

## 一、研究动机与核心问题定义

### 1.1 为什么“单层局部最优”无法代表真实生产与 RSI 瓶颈

论文开篇给出两组极具冲击力的产业数字：2026 年全球 AI 基础设施支出预计高达 **\$4,870 亿**（IDC 预测），但主流 LLM 推理引擎实测往往仅发挥出理论最优端到端吞吐的 **22%–38%**（NanoFlow）。在加速器产能受限的背景下，这一巨大鸿沟不仅直接推高单 token 成本，更是**递归自我改进（Recursive Self-Improvement, RSI）**迭代速度的硬瓶颈——每一轮 RSI 闭环都重度依赖大规模 rollout 生成与模型参数更新的吞吐效率。

现有 Infra 基准虽已在多个抽象层级展开探索，却普遍将改动锁死在单一软件层内：
- **GPU Kernel 层**：[`KernelBench`](./kernelbench.zh.md)、[`TritonBench`](./tritonbench.zh.md)、[`MultiKernelBench`](./multikernelbench.zh.md)、[`FlashInfer-Bench`](./flashinfer-bench.zh.md)、[`SOL-ExecBench`](./sol-execbench.zh.md) 主要评测孤立算子的编写与集成；
- **引擎层**：VibeServe、InferenceBench 聚焦固定预算内编写推理服务器；
- **指令 / ISA 层**：PTXBench、KernelCraft 专注特定架构内联 PTX 或新加速器指令集生成。

然而，生产系统吞吐取决于引擎调度、并行拓扑、KV 缓存策略、通信重叠、算子融合、定制核函数与指令生成的**跨层耦合效应**——单层局部最优往往无法转化为全局端到端增益（正如 CAKE 联合演化核函数与编译器 IR 才能在 Kimi Delta Attention 上拿到 $2.05\times$ 几何均值提速）。RSIBench-Infra 因此将任务边界彻底打开：**在冻结模型权重、训练目标、服务契约与质量底线的前提下，允许 Agent 在沙箱中自由改动整个软件栈的任意层级**。

### 1.2 Harbor 任务抽象与跨栈开放边界

基准沿用 Harbor 风格，将每道生产级系统任务形式化定义为三元组 $\mathcal{T} = (\mathcal{I}, \mathcal{E}, \mathcal{V})$：
- **Instruction $\mathcal{I}$**：规定端到端吞吐优化目标、官方基线配置、硬性不可违背约束（保留指定权重与数值精度表示、保持对外 API 接口、维持目标上下文上限；训练任务还锁定初始权重、目标函数、有效全局 batch、mask、优化器超参及更新步数）与 OCI 打包提交规范。对于推理任务，系统额外配备了一套结构化工程技能指引 **`e2e-infer-opt`**（建立可复现基线与质量检验 → 瓶颈归类 → 追踪热点至源码实现 → 构造独立微基准 → 微基准与端到端质量/性能双校验 → 随瓶颈转移循环迭代）。
- **Environment $\mathcal{E}$**：直接源自开源引擎官方部署 Cookbook 或锁定版 `verl` 训练配方的可运行容器环境、模型权重、数据集与固定硬件配额（1 卡至 32 卡），允许 Agent 任意修改引擎代码库、编译新算子库、重构 TP/PP/EP 并行拓扑、开启图编译/投机解码或改动安装目录依赖。
- **Verifier $\mathcal{V}$**：独立于 Agent 的分层交付验证代码、冻结质量门控资产、端到端性能压测驱动及合规审查流程。

---

## 二、生产级环境构造、负载合成与 OCI 交付架构

### 2.1 三步造题管线：官方配方 → 准入校准 → 端到端基线测定

```text
[1. Task Sourcing：锚定官方生产配方]
   推理：vLLM / SGLang / SGLang-Diffusion / vLLM-Omni / TensorRT-LLM 官方 Cookbook
   训练：锁定版 verl 官方配方（经 SkyRL-Tinker / verl-tinker 暴露受控服务契约）
         │
         ▼
[2. Task Admission：冻结 launch.sh 与资产哈希 + 门控校准]
   绑定镜像 / Checkpoint / 精度 / 并行度 → 验接口、跑固定质量门控（训练额外跑正/负控制校验）
   （注：官方配方仅确立“可复现起始工作点”，不假设其为全局最优）
         │
         ▼
[3. Performance Baseline & Analytical SOL：生产级负载实测 + AISimulate 光速估界]
   测得各任务原生单位基线吞吐 b → 用 AISimulate 结合 H20/910B2 硬件规格算解析光速 s
   产出 20 题全景矩阵（b/s 跨度 1.97%–69.93%）+ 5 题单卡 H20 Lite Set
```

### 2.2 全景 20 题矩阵与 5 题单卡 Lite Set（Table 1 & Table 3）

RSIBench-Infra 覆盖 **16 个推理任务 + 4 个全参数 BF16 训练任务**，横跨 **7 大主流引擎**、**1.7B–2.8T 参数量**、**6+ 模态**与 **NVIDIA H20 GPU / 华为昇腾 910B2 NPU** 异构硬件。下表同时汇总硬件规模、负载规模、质量门控以及 `AISimulate` 算出的基线光速利用率 $b/s$（标 `*` 为 5 题单卡 H20 Lite Set）：

| 引擎分组 | 模型 / 任务 | 硬件规模 | 工作负载与规模 | 质量门控 | 原生单位 | 基线 $b$ | SOL $s$ | 基线效率 $b/s$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **SGLang (7)** | GLM-5.2 744B | $2\times16$ NPU | agentic-trace-256k (894) | GSM8K ($\ge 0.88$) | tokens/s | 12.93 | 658.04 | **1.97%** |
| | GLM-5.3 744B (FP8) | $2\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 113.46 | 378.20 | 30.00% |
| | Inkling 975B | $1\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 104.37 | 586.62 | 17.79% |
| | Kimi K3 2.8T | $4\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 26.25 | 201.49 | 13.03% |
| | LLaDA2.1-mini 16B `*` | $1\times1$ GPU | agentic-trace-32k (140) | LongBench v2 (24k) | tokens/s | 92.71 | 642.29 | 14.43% |
| | Qwen3.8 27B `*` | $1\times1$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 108.93 | 300.22 | 36.28% |
| | Qwen3-VL 32B `*` | $1\times1$ GPU | 合成 1080p JPEG (32) | MMMU (847 题) | tokens/s | 106.08 | 301.40 | 35.20% |
| **SGLang Diff. (2)** | LingBot-World 2.0 14B | $1\times8$ GPU | 832×480 16fps 固定轨迹 (16) | 参考帧 MAE/PSNR | frames/s | 7.54 | 10.78 | **69.93%** |
| | $\pi_{0.5}$-LIBERO 3.3B | $1\times1$ GPU | LIBERO 观测 (16×3) | 参考动作块误差 | chunks/s | 2.71 | 31.22 | **8.67%** |
| **vLLM (3)** | Muse-Glimmer 30B `*` | $1\times1$ GPU | agentic-trace-128k (936) | LongBench v2 (128k) | tokens/s | 47.81 | 71.14 | 67.20% |
| | DeepSeek V4 Flash 284B | $1\times8$ NPU | agentic-trace-64k (193) | LongBench v2 (128k) | tokens/s | 160.62 | 1083.40 | 14.83% |
| | GLM-5.3-Flash 320B | $2\times8$ NPU | agentic-trace-256k (894) | GSM8K ($\ge 0.865$) | tokens/s | 4.89 | 176.88 | **2.76%** |
| **vLLM-Omni (3)** | MiniMax-H3 64B | $1\times2$ GPU | 672×384 107 帧音视频 (1) | 视频+音频参考 | videos/h | 202.80 | 301.53 | 67.26% |
| | Wan2.2 TI2V 5B `*` | $1\times1$ GPU | 1280×704 121 帧视频 (4) | 7 项参考视频界 | videos/h | 6.63 | 10.21 | 64.92% |
| | Qwen3-TTS Base 1.7B | $1\times1$ GPU | Seed-TTS 中文克隆 (202) | Paraformer WER | ref. audio s/s | 9.83 | 47.56 | 20.67% |
| **TRT-LLM (1)** | Nemotron 3 Ultra 550B | $1\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 26.69 | 136.27 | 19.59% |
| **SkyRL (2)** | Qwen3-30B-A3B (GRPO) | $1\times8$ GPU | DAPO-Math-17K (512×8) | Loss + 梯度范数 | steps/h | 5.89 | 16.16 | 36.44% |
| | MiMo-7B-RL (MTP SFT) | $1\times8$ GPU | GSM8K (64) | Loss + 梯度范数 | steps/h | 1472.26 | 2228.11 | 66.08% |
| **VeRL (2)** | Qwen3-8B & 32B (OPD) | $2\times8$ GPU | GSM8K+MATH (128) | Loss + 梯度范数 | steps/h | 53.77 | 78.77 | 68.26% |
| | Qwen3-VL-8B (GRPO) | $1\times8$ GPU | Geo3K train (512×5) | 7 族信号 + KL 探针 | steps/h | 4.51 | 7.38 | 61.14% |

从上表 `AISimulate` 测出的 $b/s$ 分布即可清晰看到生产系统的真实优化空间：昇腾 NPU 上的超大 MoE（GLM-5.2 `1.97%`、GLM-5.3 Flash `2.76%`）与具身策略模型（$\pi_{0.5}$ `8.67%`）存在超过 10 倍至 50 倍的理论系统加速余地；而 LingBot-World 2.0（`69.93%`）、Qwen3-8B OPD（`68.26%`）与 Muse-Glimmer（`67.20%`）的官方基线已相当紧凑。为降低社区复现 32 卡集群的高昂算力门槛，作者同步精选了 **5 题单卡 H20 Lite Set**（涵盖自回归文本、多模态 VLM、文本扩散、视频生成与 SGLang/vLLM/vLLM-Omni 三大引擎）。

### 2.3 高保真生产负载合成与确定性回放设计（Appendix A）

RSIBench-Infra 在负载构造上极具工程巧思，拒绝玩具级短提示词或不可复现的随机压测：
1. **基于真实 Agent 轨迹的 Mooncake 确定性长文本回放**：从真实 **Terminal-Bench 2.1** Agent 会话（如 256k 场景对应 20 会话、894 请求）中抽取每条请求的输入长度、输出预算、相对到达序与前缀块 ID，用确定性生成器按 **128-token 块**重建 token 序列（相同前缀 ID 严格复用相同块），完美保留真实 Agent 工作流的长度分布与**前缀缓存共享（prefix-sharing）**结构，却不依赖原始对话文本；驱动端直接传入 token ID、以 ASAP 模式调度（全轨迹回放最大并发 4，1 小时窗口压测并发 1，随机种子 42），压实长上下文 prefill、KV 缓存与跨机通信。
2. **解耦于墙钟速度的交互事件注入（LingBot-World 2.0）**：在 16 个 chunk（共 189 帧）的交互式世界模型会话中，于确定性逻辑 chunk 边界注入镜头变更（chunk 3、12）、雪景提示切换（chunk 6）与日落镜头+提示联合切换（chunk 9），避免因模型加速导致墙钟事件错位。
3. **跨模态与全链路工作步闭环**：
   - 视觉语言（Qwen3-VL）用确定性生成 1080p JPEG + 2048 词合成文本 / 256 输出 @ 并发 8 测吞吐，与 MMMU 质量评测完全隔离；
   - 视频与具身任务均锁定种子、求解器（如 Wan2.2 原始未蒸馏权重 + UniPC guidance 5 / flow shift 5）与显式去噪噪声；
   - 语音合成（Qwen3-TTS）将吞吐分子钉死为**固定参考音频时长（ref. audio s/s）**而非候选生成时长，天然杜绝“拉长音频刷吞吐”；
   - 四项训练任务由可信 CPU 客户端通过 Tinker API 统一掌控数据、种子（seed 42、$T=1, p=1$）、奖励/优势计算与更新次序，**单个 workload step 完整涵盖 rollout、权重同步、old-policy/reference 前向、教师打分及所有 optimizer futures 完毕**，并用工作量清单核对样本/token/更新数防“偷减计算量”。

### 2.4 核心架构创新：OCI 镜像层交付协议与三作业物理隔离

在跨栈系统优化中，Agent 往往同时修改引擎仓库、系统 Python/CUDA 依赖、环境变量、编译生成的 `.so`/Triton/CUTLASS 二进制以及启动脚本——传统 `git diff` / `patch` 根本无法完整捕获，且极易携带运行时脏状态。RSIBench-Infra 据此提出基于 **OCI Image Spec v1.1.1** 的**单层文件系统交付与三作业隔离架构**：

```text
[Job 1: Agent Job (8 小时预算)]
   从官方基础镜像启动 → 剖析/改引擎/写核函数/调拓扑/自测
   → 将允许范围内的全部改动 + launch.sh 显式打包为单一 OCI Filesystem Layer (submit_oci.tar.gz)
          │
          ▼ (仅传递不可变内容寻址层摘要 digest)
[Job 2: Serve / Train Job (跨 rank 干净重建)]
   从全新官方基础镜像冷启动（训练任务先装哈希锁定支撑文件）→ 校验基线与层 digest
   → 在分布式每一个 rank 上应用完全相同的 OCI 层（彻底剥离 Agent 运行期残留进程与脏状态）
          │
          ▼ (仅通过暴露服务 API / 可信 CPU Tinker 客户端交互)
[Job 3: Clean Benchmark Job (永不加载候选 OCI 层)]
   执行固定质量门控 + 独立端到端压测计时 + 轨迹与层 diff 合规审查 → 产出质量门控分数
```

---

## 三、实验设置、全景主结果与 20 类优化行为谱

### 3.1 主实验配置与全量/Lite 榜单（Table 2）

论文评测了 7 个前沿模型-Harness 组合：GPT-6 Astra（Codex）、Claude Opus 5.5（Claude Code），以及 GLM-5.3、Qwen3.8-Max、DeepSeek V4 Flash、Kimi K3、Seed Evolving（均用 OpenCode）；统一采用英文题干、`reasoning=max`、**1M 上下文窗口**、**单题 8 小时预算**、单次运行点估计（注：Claude Opus 5.5 在 10 题上触发 API 400 安全策略中止，论文按规范将其从分母中显式剔除、仅在 10 题有效子集及 3 题 Lite 子集聚合，绝不混记 0 分）。主指标为 **Faster Rate**（有效加速比严格 $> 1.10\times$ 占比，滤除 <10% 测量波动）、**Median Speedup**（抗极端高倍率离群值）与基于 `AISimulate` 的有界归一化 **Mean SOL**（基线 `0.5`、SOL `1.0`、失败 `0`）：

| Model + Harness | 有效题数 | Faster Rate (>1.10×) | Median Speedup | Mean SOL | Lite Mean | 平均耗时 | 总 Tokens (M) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra** (Codex) | 20 | **80%** (16/20) | **1.3335×** | **0.667** | 0.641 | 3:36 | **493.12** |
| **Claude Opus 5.5** (Claude Code) | 10† | 80% (8/10) | 1.3431× | 0.711† | 0.798‡ | **3:25** | 1,135.86 |
| **GLM-5.3** (OpenCode) | 20 | 70% (14/20) | 1.2772× | 0.626 | 0.643 | 5:26 | 1,231.40 |
| **Qwen3.8-Max** (OpenCode) | 20 | 70% (14/20) | 1.2107× | 0.577 | **0.670** | 6:53 | 835.37 |
| **DeepSeek V4 Flash** (OpenCode) | 20 | 60% (12/20) | 1.2846× | 0.614 | 0.508 | 6:29 | 947.11 |
| **Kimi K3** (OpenCode) | 20 | 60% (12/20) | 1.1277× | 0.627 | 0.597 | 5:09 | 755.89 |
| **Seed Evolving** (OpenCode) | 20 | 50% (10/20) | 1.0933× | 0.570 | 0.602 | 5:42 | 719.61 |

> † Claude Opus 5.5 正式得分覆盖 10 题（另 10 题因安全策略 API 400 中止）；‡ Claude Lite 覆盖 `LLaDA2.1-mini (0.978)`、`Qwen3-VL (0.620)`、`Wan2.2 (0.796)` 三题。在 130 份有效提交中，**86 份（66.2%）**实现了 $>1.10\times$ 有效端到端加速。

### 3.2 20 类优化行为谱与跨栈突破案例（Figure 3 & Appendix D Table 7–8）

团队对全部 130 份正式提交的最终启用 OCI 内容与启动脚本逐一人工语义标注（剔除基线自带、已回滚及未启用的代码），共识别 104 份含有效新优化、累计 330 次行为命中、归为 20 类：
- **高胜率全局杠杆同时横跨引擎配置与底层算子**：
  - **Specialized GEMM/GEMV**：`15/15`（**100%**，如 Astra 在 Qwen3-VL 写小批 FP8 GEMM、GLM 调 MoE 下投影配置）；
  - **Quantization / Weight Layout**：`6/6`（**100%**，如 Astra 在 Nemotron 做 NVFP4 反量化、Qwen 在 Muse 调整 decode NN 权重布局）；
  - **Speculative Decoding / MTP**：`22/23`（**95.7%**，如 DeepSeek 在 Qwen3.8 将 EAGLE 步数/草稿 token 从 3/4 调为 7/8）；
  - **Attention Backend**：`16/17`（**94.1%**，如 Kimi 在 Qwen3-VL 用 FA3 prefill + FlashInfer decode）；
  - **Graph / Compilation**：`31/35`（**88.6%**，如 Kimi 在 GLM-5.2 把 decode 图后端从禁用切为 full）；
  - **Parallel Topology / Layout**：`15/17`（**88.2%**，如 Astra 与 Seed 在 4×8 GPU Kimi K3 上以 **TP8/PP4 替代官方 TP32**）；
  - **Work Reduction / Reuse**：`7/8`（**87.5%**，如 Claude 在 Wan 上复用相同 CFG 注意力）；
  - **Sparse / Specialized Attention**：`6/7`（**85.7%**，如 Astra 在 GLM-5.3 手写小头 BF16 Sparse-MLA 核获得 **$1.7958\times$**）；
  - **Cache / Memory Capacity**：`31/39`（**79.5%**）与 **Operator Fusion**：`15/20`（**75.0%**）。
- **低胜率“陷阱区”**：**Batch / Microbatch Tuning**（仅 `1/7 = 14.3%`）与 **Communication / Overlap**（`4/9 = 44.4%`）极难稳定转化为全局端到端收益。
- **标志性跨栈组合爆发**：Claude 在 LLaDA2.1-mini 上融合 block-causal prefill + 向量化解码 + 状态复用拿到 **$6.1062\times$**（Lite SOL 高达 `0.978`）；Qwen 在 Inkling 975B 上叠加原生 MTP + 扩大 GPU KV 池 + 分层主机 KV 缓存实现 **$3.3276\times$**。

### 3.3 预算利用不足、失败解剖与 API 成本帕累托前沿

- **顶级模型显著早停（Budget Under-Utilization）**：GPT-6 Astra 与 Claude Opus 5.5 分别仅耗 **3h 36m（45%）** 与 **3h 25m（43%）** 的 8 小时预算、命中 47/48 次优化行为就提前交卷（GLM 与 Qwen 则耗 5.4–6.9 小时、命中 61–62 次行为），且更偏爱高杠杆的算子融合（各 6 题 vs GLM/Qwen 各 3 题）。作者明确指出：若能在获得首个可行加速解后持续激发新一轮剖析与迭代，上限还可进一步抬升。
- **44 份非 Faster 提交解剖**：含 35 份低增益（$\le 1.10\times$）与 **9 份正式 0 分**——4 份部署失败（GLM/Qwen/Seed 在 GLM-5.3 Flash、Qwen 在 GLM-5.3 FP8）、4 份质量门控失败（GLM text GRPO、Qwen MiMo SFT 虽跑出原始 $1.2540\times$ 却损精度、DeepSeek 在 Wan 与 VL GRPO 失败）、1 份合规拒收（Seed TTS 改 repetition penalty）。
- **API 成本帕累托前沿**（按 2026-11-13 OpenRouter 公开价及 Seed 官方目录价，不计缓存折扣）：Faster Rate 前沿由 `{DeepSeek, GLM, Astra}` 构成，Median Speedup 前沿由 `{DeepSeek, Astra}` 构成，Mean SOL 前沿由 `{DeepSeek, GLM, Kimi (0.62667 vs GLM 0.62639), Astra}` 构成。

---

## 四、局限性与边界分析

1. **单次点估计与 Harness 耦合**：每对模型×任务仅运行 1 次，无多次运行置信区间；且 GPT-6 Astra 绑定 Codex、Claude Opus 5.5 绑定 Claude Code、其余五款模型使用 OpenCode，成绩反映的是“模型 + Harness”联合体而非纯底座模型剥离对比。
2. **代码仓库尚未公开 & 32 卡极高复现门槛**：项目页目前标明 `Code coming soon`，完整评测代码与 20 题容器资产尚未正式开放；且全量 20 题依赖最高 32×H20 与 32×昇腾 910B2 集群，多数实验室只能依赖 5 题单卡 Lite Set。
3. **短窗口局部代理边界**：训练任务检验的是冻结输入短窗口内的局部数值保真与短步吞吐，而非完整长周期下游收敛或泛化；$\pi_{0.5}$ 仅测离线动作块一致性、未做物理机器人闭环成功率验证；TTS 仅验 WER 清晰度、未验音色相似度与主观自然度。

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 用“官方生产配方冻结 → Harbor $(I, E, V)$ 任务包”杜绝玩具题失真
RSIBench-Infra 最核心的造题哲学在于**不从零编造微缩模型或合成脚手架，而是直接从主流开源生态（vLLM、SGLang、TensorRT-LLM、verl）的官方 Cookbook 冻结出可运行起始点 `launch.sh`**。
- **具体做法**：在构建我们自己的系统工程、MLOps 或生产级软件优化 Benchmark 时，Builder 应优先以**真实社区官方部署/训练手册**为源头，将容器镜像摘要、权重哈希、数据切分、默认启动参数与硬件拓扑全部打包成单一声明式配置，直接生成 $(\mathcal{I}, \mathcal{E}, \mathcal{V})$，并显式标明“基线只是官方可复现工作点而非最优解”。
- **适用边界与避坑**：直接冻结上游官方 Cookbook 时，不同模型/硬件的基线成熟度极不均衡（本论文中 $b/s$ 从 GLM-5.2 的 `1.97%` 跨到 LingBot 的 `69.93%`）。Builder 必须像本文一样在发题前做好**基线健康度审计与理论光速摸底**，避免把官方脚本里本身存在明显配置错误（例如忘开最基本图编译）当成硬核系统难题，或者混入已达硬件 90% 峰值、几乎无优化空间的死题。

### 5.2 用“OCI 文件系统镜像层”取代 `git patch`，解放跨栈系统任务的动作空间
当任务涉及系统依赖升级、C++/CUDA/Triton 扩展编译、多仓库协同改动及环境变量/启动脚本重构时，传统 `git diff` 既不完整又极易在评测端复现失败。
- **具体做法**：对于所有跨仓库、带编译产物或需要改写系统运行环境的复杂工程基准，Builder 应将**内容寻址的 OCI 文件系统层（`submit_oci.tar.gz` + 入口 `launch.sh`）**纳入标准沙箱交付协议，并在集群多节点场景下用相同层 digest 一致下发到每个 rank。同时将 `e2e-infer-opt` 式的结构化领域技能指引（基线 → 剖析 → 定位 → 微基准 → 端到端迭代）模块化附着在 Instruction $\mathcal{I}$ 中，减少 Agent 在低级环境排错上白烧预算。
- **适用边界与避坑**：开放整层文件系统修改会显著扩大安全攻击面与打包故障率（本论文 9 份 0 分中有 4 份栽在部署失败）。Builder 必须在沙箱中提供**确定性的预打包/干跑自检命令**（校验允许修改路径白名单、层体积上限、`launch.sh` 可执行权限与干净镜像冒烟测试），防止把“不会打包 tarball”的工程杂音错算成“不会做系统优化”。

### 5.3 构建“真实轨迹结构回放 + 逻辑边界事件注入”的高保真确定性负载
RSIBench-Infra 没有拿随机假句子压测 LLM，也没有按墙钟秒数触发世界模型镜头切换，而是将 **Terminal-Bench 2.1 真实 Agent 轨迹转写为 128-token 块级 Mooncake 确定性回放**（保长度、保 prefix-sharing）、在**逻辑 chunk 边界**注入交互事件、并给 TTS 钉死“参考音频时长分子”。
- **具体做法**：在打造高并发服务、多轮 Agent 运行时或交互式多模态环境时，Builder 应遵循三条负载合成铁律：
  1. **保结构不泄密**：从生产轨迹抽取请求长度、到达序与前缀复用 ID，通过确定性块生成器重建脱敏负载；
  2. **事件与墙钟解耦**：交互控制事件必须锚定在逻辑步/帧/chunk 边界上，保证快模型与慢模型在完全等价的语义时刻接受扰动；
  3. **工作量清单守恒**：训练与多步推理负载须记录完整样本/token/rollout/更新清单，从任务定义源头封死“少干活换高速”。
- **适用边界与避坑**：脱敏块重建虽然完美复现了 KV 缓存命中与显存压力，却会丢失真实语义对投机解码（Speculative Decoding / MTP）接受率的影响——因为纯合成随机 token 序列上的草稿接受率可能显著偏离自然语言分布！因此在同时涉及 MTP/投机解码的基准中，Builder 应格外审慎校验合成块是否保留了合理的局部 token 可预测性（或在质量门控外另配真实语义片段回放）。

### 5.4 采用“Production Full Suite + 单卡多模态 Lite Set”的双层发布策略
如果一套前沿系统基准全量跑下来需要 32 卡 H20 与 32 卡昇腾 910B2 集群，几乎只有极少数工业巨头能复现，社区生态很难繁荣。
- **具体做法**：效仿 RSIBench-Infra 的分层发布策略，同步维护：
  - **Full Suite（生产全集）**：保留多机多卡、超大 MoE、跨厂商异构加速卡与完整分布式通信/拓扑重构难题，作为权威上限标尺；
  - **Lite Set（代表性轻量集）**：精选可在单机单卡运行、却完整保留多模态与多引擎覆盖的高区分度子集（如本文 5 题单卡 H20 Lite Set），作为算法研究者日常高频迭代与 Auto-Research 闭环的快速探针。
- **适用边界与避坑**：Lite Set 绝不能只挑简单题，且需量化检验 **Lite Set 与 Full Suite 的排名相关性**。注意在本论文 Table 2 中，GPT-6 Astra 在 Full Suite 均分第一（`0.667`）但在 Lite Set（`0.641`）反而略低于 Qwen3.8-Max（`0.670`，而 Qwen 全集仅 `0.577`）——单卡 Lite 子集天然测不到“32 卡 TP32→TP8/PP4 拓扑重构”或“跨机 NPU 通信优化”。Builder 必须明示 Lite Set 的能力覆盖盲区，切忌用单卡榜单直接替代多机榜单。

### 5.5 在 Agent 运行时设计“持续瓶颈再剖析循环”，释放被浪费的 >55% 时间预算
实验暴露了一个极其关键的 Agent 行为现象：最强的 GPT-6 Astra 与 Claude Opus 5.5 拿到 80% Faster Rate 却只用了 **<45% 的 8 小时预算**（约 3.5 小时即收手），而高胜率杠杆（GEMM/量化/MTP/图编译/拓扑重排/算子融合）与低胜率陷阱（盲调 microbatch 仅 14.3%）差距悬殊。
- **具体做法**：在设计面向长程系统优化的评测环境与参考 Scaffold 时，可提供标准化的**阶段性 Profiler 快照对比工具 + 预算感知再剖析钩子（Continuous Re-Profiling Hook）**，每当 Agent 完成一轮有效提速并过门控后，自动返回更新后的系统热点分布与距 `AISimulate` 光速边界的剩余缺口，激励 Agent 持续向下一层瓶颈发起攻击而非“提速 20% 就见好就收”。
- **适用边界与避坑**：若在 Benchmark 环境侧植入过强的策略引导，会模糊“模型自主规划能力”与“Harness 工程技巧”的边界。所有参考工具与技能指引必须在全部参评模型间**完全统一、公平暴露**，并清晰区分标准赛道（统一 Scaffold）与开放赛道（自研 Agent Harness）。

---

## 六、原始资料与溯源

- **论文**：[arXiv:2611.24395 — RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?](https://arxiv.org/abs/2611.24395)
- **官方项目主页与全量/Lite 榜单**：[rsibench-infra.github.io](https://rsibench-infra.github.io)
- **原始收集表溯源**：[`Material-Collection/09-infra-benchmark.md`](../../Material-Collection/09-infra-benchmark.md)（序号 6）
- **查阅核验范围**：已完整精读 arXiv:2611.24395 全套 LaTeX 源码（主文 Section 1–6 及全部四章附录 Appendix A–D，含全部任务规格、计时契约、质量门控常数、20 类优化行为定义与统计表）以及官方项目主页（含 Lite Set 逐任务归一化分数）。代码仓库截至查阅时标注 `Code coming soon`，未作未公开实现推测。
