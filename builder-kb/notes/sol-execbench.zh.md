---
title: 'SOL-ExecBench: Speed-of-Light Benchmarking for Real-World GPU Kernels Against Hardware Limits'
short_name: SOL-ExecBench
year: 2026
authors: Edward Lin, Sahil Modi, Siva Kumar Sastry Hari, Qijing Huang, Zhifan Ye, ..., Tianqi Chen, Vinod Grover, Eric Chung, Luis Ceze, Christos Kozyrakis, Humphrey Shi (NVIDIA)
tags:
- 难度与抗饱和
- 行为探针与筛选
- 沙箱与 Runtime
category: 09-infra-benchmark
one_liner: 从 124 模型分层抽取 235 题 B200 算子库，以对抗 Agent 探针排雷并进化隐藏强基线。
links:
  paper: https://arxiv.org/abs/2603.19173
  code: https://github.com/NVIDIA/sol-execbench
  blog: https://research.nvidia.com/benchmarks/sol-execbench
  dataset: https://huggingface.co/datasets/nvidia/SOL-ExecBench
---

# SOL-ExecBench: Speed-of-Light Benchmarking for Real-World GPU Kernels Against Hardware Limits

[English](./sol-execbench.md) | **中文**

> **核心提要**：NVIDIA 提出的 **SOL-ExecBench**（arXiv 2026-03）重塑了系统与算子级 Benchmark 的构建范式。针对既有内核基准过度依赖过时模型、仅测前向推理、且以“相对可变软件基线的加速比”计分导致题目迅速饱和失真的痛点，作者从 **124 个前沿及新兴多模态 AI 模型**经 LLM 流水线自动抽取 **7,400 个计算子图**，按 11 个维度分层精选并经**对抗性 Agent 行为探针排雷**留存 **235 个 NVIDIA Blackwell（B200）优化任务**（含 80% 前向 + 20% 反向传播，原生覆盖 BF16、FP8 及 Blackwell **NVFP4**，每题配约 16 个动态形状负载）。在构造机制上，它同时贡献了四项对 Builder 极具价值的工程模式：① **抽取与抽样完全解耦的 11 维分层造题管线**；② **用强 Agentic Optimizer 实跑每道候选造题主动暴露并淘汰“规格漏洞（Specification Loopholes）”**；③ **语义参考代码（Readable Reference）与隐藏计分基线（$T_b$）显式解耦**，由多轮多 Agent 候选池协同进化产生强基线（中位 SOL Score 达 **0.732**）并随版本升级；④ **SOLAR 解析光速下界管线**（含查表 + LLM 仿真自校验的 Agentic Einsum 转换器），为每道题钉死不可伪造的硬件物理极限标尺。

## 研究动机与现代 GPU Kernel Benchmark 的五大构造原则

随着 Agentic AI 系统能够自主编写、编译、剖析并迭代优化 GPU Kernel，既有基准的构造滞后性日益凸显，集中暴露出三个结构性短板：
1. **“可变软件基线”陷阱**：以 [KernelBench](./kernelbench.zh.md)（$\text{fast}_p$）等为代表的基准将“相对 PyTorch Eager 或软件库的加速比”作为核心目标。但当参考实现本身较慢时，**相对 PyTorch 提速 10× 的解可能仍距硬件物理极限差 10× 以上**；更糟的是，一旦上游 PyTorch/cuDNN 升级，历史分数随即失真。
2. **模型代差与训练态缺失**：现有基准大多停留在较旧的稠密 Transformer/CNN 架构（如 ResNet、BERT、VGG）且仅覆盖推理前向算子，缺乏当代前沿的 MoE Dispatch、MLA（Multi-head Latent Attention）、SSM/Mamba 分块扫描、线性注意力（RWKV/Gated Delta Rule）、视频 3D RoPE，更缺乏后训练（微调/RLHF）不可或缺的**反向传播（Backward Pass）**算子。
3. **新硬件特性未激活与抗对抗薄弱**：缺乏倒逼优化器启用新一代芯片原语（如 Blackwell 第 5 代 Tensor Core 原生支持的 **NVFP4** 块缩放格式）的任务，且评测沙箱普遍难以抵御强 Agent 的投机作弊。

下表汇总了论文 Table 1 中 SOL-ExecBench 与六大主流 GPU Kernel Benchmark 的对比定位：

| 基准名称 | 题量 | 题目来源 | 核心指标 | 主导精度 | 目标硬件 | 包含反向传播 |
| :--- | :---: | :--- | :--- | :--- | :---: | :---: |
| [KernelBench](./kernelbench.zh.md) | 270 | 手工策划 + 经典模型 | $\text{fast}_p$ | FP32 / FP16 / BF16 | Any | × |
| [FlashInfer-Bench](./flashinfer-bench.zh.md) | 26 | 生产推理系统轨迹 | $\text{fast}_p$ | FP16 / BF16 / FP8 | Blackwell+ | × |
| BackendBench | 271 | PyTorch ATen OpInfo | Speedup | FP32 / FP16 / BF16 | Any | 部分 |
| [TritonBench](./tritonbench.zh.md) | 184 | GitHub 真实仓库 | Correctness+ | FP32 / FP16 / BF16 | Any | × |
| ComputeEval | 232 | 人工合成任务 | pass@1 | FP32 / FP16 | Any | × |
| CUDABench | 500 | 开源通用领域 | Roofline | FP32 / FP16 / BF16 | Any | × |
| **SOL-ExecBench** | **235** | **124 前沿模型子图** | **SOL Score** | **BF16 / FP8 / NVFP4** | **Blackwell+** | **✓ (20%)** |

据此，作者确立了三条核心造题原则：**应用落地驱动（Application-grounded）**、**强制激活最新硬件特性（如 NVFP4）**、**覆盖完整后训练生命周期（前向 + 反向 + 低精度）**。

## 四阶段自动化造题流水线与 11 维分层抽样

SOL-ExecBench 的数据构造是一套高度工程化、可复用的自动化造题漏斗，全流程将 **124 个源模型**提炼为 **7,400 个原子子图**，最终经严格排雷留存 **245 道校验题**（235 公开 + 10 竞赛留存）：

```text
Stage 1: Source Model Preparation (124 个前沿及新兴模型，跨 6 大领域)
  ├─ LLM (61): Llama-3.x, Gemma-3, Phi-4, DeepSeek-V3/R1, Qwen3-Coder-480B, GLM-4.7, Kimi-K2
  ├─ Diffusion (24): FLUX.1/2, HunyuanImage, Qwen-Image-Edit, Sana, 文本扩散 LLaDA-8B 等
  ├─ Multimodal & Hybrid (22): Qwen3-VL/Omni, Gemma-3n, DeepSeek-OCR, Jamba, Nemotron-H, RWKV-v7
  └─ Audio (9: Whisper/Parakeet/XTTS-v2) · Vision (6: SAM-HQ/VMamba) · Video (2: Wan2.2-T2V)
      │  加载完整架构源码 + 内联配置常量 (hidden_size, num_heads, dtypes 等)
      ▼
Stage 2: LLM Subgraph Extraction (产出 7,400 个独立内联常量 PyTorch 子图)
  ├─ 前向子图：按顺序抽取以支持实时跨模型去重 (Deduplication)
  ├─ 反向子图：并行抽取 (覆盖 MoE 路由梯度散射、softcapping 反向 softmax、融合 norm-残差反传等)
  └─ 量化模型：使用专用 Prompt 引导 LLM 显式调用低精度原语 (FP8 / NVFP4)
      │
      ▼
Stage 3: Decoupled 11-Dim Curation & Stratified Sampling (抽取与抽样完全解耦)
  ├─ 对全部 7,400 子图标注 11 个元维度（算子类型、领域、精度、计算强度、前反向等）
  ├─ 按单核/融合比例与量化配额执行分层采样（零重抽成本即可按新目标重采样！）
  └─ LLM Driver Generator 转化为扩展 FlashInfer Trace 契约 (definition.json + workload.jsonl)
      │
      ▼
Stage 4: Three-Step Validation + 对抗性 Agent 行为探针排雷 (→ 245 题: 235 公开 + 10 留存)
  ├─ (a) 多轮人类专家 + LLM 联合代码审查（语义忠实度与参考实现无误性）
  ├─ (b) 全动态负载执行验证与离线容差校准（多次随机运行参考实现 × 1.25 安全系数）
  └─ (c) ★ 对抗性 Agentic Kernel Optimizer 实跑排雷：专抓“钻规格漏洞刷加速”的坏题并剔除！
```

### 1. 扩展 FlashInfer Trace 题目格式与领域启发式输入合成
每道公开题目以目录形式组织，包含三大标准化组件（已对照 `NVIDIA/sol-execbench` 源码 `io.py` 核实）：
- **`definition.json`**：声明题目名、算子类型、带类型的符号轴（`const` 常量轴、`var` 动态变量轴、`expr` 表达式派生轴）、输入输出张量形状与 dtype，以及自包含的纯 PyTorch 语义参考实现 `run()`。
- **`workload.jsonl`**：每题提供约 **16 个动态形状实例**（FlashInfer-Bench 类别为 7–48 个），覆盖 `batch_size` $\in \{1,\dots,64\}$、`seq_len` $\in \{128,\dots,8192\}$ 等真实服务/训练尺度，并存储逐负载校准的数值容差三元组 `(atol, rtol, matched_ratio)`。
- **结构化与启发式输入生成（源码核实 `src/sol_execbench/core/bench/io.py`）**：
  - 全题库中 **78 题（33%）** 定义了专属 `get_inputs()` 函数，用于生成分页 KV Cache、MoE 路由表、稀疏注意力掩码等强结构化输入；
  - 对其余题目，框架**并非简单调用 `torch.randn()` 敷衍**，而是内置了精细的领域启发式生成器 `_generate_heuristic_tensor()`：自动识别参数名与描述，为 `norm_weight` 生成全 1、为 `norm_bias` 生成全 0、为 `causal_attention_mask` 构造上三角 `finfo(dtype).min` 掩码、为 `rope_cos/sin` 生成合法三角函数值、为 `rstd/std/var` 生成严格正数 `abs()+0.1`、为 SSM 衰减项（`A_cumsum`、`A_log`、`A`、`g`）生成特定负区间分布、为 `weight` 矩阵按 $1/\sqrt{\text{fan\_in}}$ 缩放；并对 FP8 钳位到 $[-2, 2]$、对 NVFP4（`float4_e2m1fn_x2`）通过 `_cast_to_fp4x2` 按 E2M1 精确量化并两两打包进 `uint8`！这有效避免了随机输入引发的 `NaN`/梯度爆炸/数值退化废题。

### 2. 235 道公开题目的四级分类与多维分布

| 类别 | 定位与复杂度 | 题量 | 主导精度 | 前/反向 | 典型任务示例 |
| :--- | :--- | :---: | :--- | :---: | :--- |
| **L1** | 真实模型中的单算子原语基石 | 94 (40%) | BF16 / FP32 | 前+反 | GQA、RMSNorm、SwiGLU、RoPE |
| **L2** | 多算子完整计算块，复杂度为 L1 的 **3–10×** | 82 (35%) | BF16 / FP32 | 前+反 | Decoder 层、MoE Dispatch、SSM Chunk Scan、Cross-Attention |
| **Quant** | 显式低精度算子（18 题 FP8 块缩放 + **15 题 NVFP4 16 元素块缩放**） | 33 (14%) | FP8 / NVFP4 | 仅前向 | FP8 MLA 投影、NVFP4 MoE Expert、FP8 MoE Gate |
| **FIB** | 吸纳自 `FlashInfer-Bench` 的生产推理原语（Llama-3.1-8B、Qwen3-30B-A3B、DeepSeek-V3/R1） | 26 (11%) | BF16 / FP8 | 仅前向 | Fused Attention、FP8 MoE、RMSNorm |
| **总计** | 四类合计（另保留 10 题作竞赛私榜） | **235** | BF16 46% / FP32 34% / FP8 8% / NVFP4 6% / FP16 5% / Mixed 1% | **前向 189 (80%) + 反向 46 (20%)** | 领域占比：LLM 65% (153)、Multimodal 27、Diffusion 25、Vision 13、Audio 11、Video 6 |

算子类型分布高度契合现代前沿瓶颈：**Attention 占 35%（81 题）**、**MoE 15%（36 题）**、Normalization 12%（27 题）、Embedding/Positional 9%（20 题）、Linear/Projection 7%（16 题）、Other 6%（13 题）、Fused Blocks 5%（11 题）、GEMM 与 MLP 各 4%（各 10 题）、Conv 3%（6 题）、SSM/Mamba 2%（5 题）。其中 3 道标注为 `Mixed` 精度的题目专门覆盖整数/布尔主导的控制类内核（注意力掩码构造、MoE token 路由排序、多模态位置索引计算）。

## SOLAR 解析光速管线与“语义参考 ≠ 计分基线”的解耦演化架构

### 1. SOLAR 解析硬件光速下界（`NVlabs/SOLAR`）
为了给每道题提供不随软件库版本飘移的固定物理上限，作者构建了三阶段自动解析管线 **SOLAR（SOL Analysis for Runtime）**：

```text
PyTorch 参考代码 + 动态输入形状
    │
    ▼ [Stage 1] Graph Extractor (基于 torchview 前向 hook)
      真实 eager 执行中追踪算子图、动态控制流与全部中间张量形状（不依赖静态图导出）
    │
    ▼ [Stage 2] Agentic Einsum Converter (广义爱因斯坦求和图)
      ├─ 查持久化映射表：已注册算子直接转换为 Extended Einsum，暴露精确迭代空间/FLOPs/访存
      └─ 长尾未见算子：LLM Agent 自动生成转换函数 ─▶ 数值仿真对比原 PyTorch 算子 ─▶ 验证通过后写回查表！
    │
    ▼ [Stage 3] SOL Analyzer (Roofline + Orojenesis 片上缓存容量约束)
      T_SOL = max( Total FLOPs / Compute Throughput , Total Fused Bytes / Memory Bandwidth )
```

论文以 `Jamba-Reasoning-3B` 的 L1 融合注意力输出投影+残差加法为例演示完整解析：输入张量 `(16, 512, 2560)` 经 `matmul`（`ACB,BH -> ACH`）和逐元素加（`ACH,ACH -> ACH`），SOLAR 自动算得总计算量 **107.4 GFLOPs**、融合访存 **126 MB**、算术强度 **427**（计算受限），在锁定 1.5 GHz 的 B200 上导出理论光速下界 **$T_{\mathrm{SOL}} = 0.059\text{ ms}$**。相较朴素 Roofline，SOLAR 集成 **Orojenesis** 建模片上 SRAM 缓冲容量对片外数据搬运的下界约束，显著收紧了低数据复用算子的理论界。

### 2. “可读语义参考”与“多轮进化隐藏计分基线”的彻底解耦（Section 4.3 & 4.5）
这是 SOL-ExecBench 保持长期抗饱和的核心架构创新：
- **公开的 PyTorch `run()` 只当数学语义规范（Semantic Reference）**：追求极简可读、零歧义、高可移植，绝不要求写得极快（README 甚至提示 `benchmark_reference` 默认关闭，因某些参考实现单跑一次可超 1 小时）；
- **隐藏计分基线 $T_b$（Scoring Baseline）由多轮多 Agent 协同池进化生成**：
  1. 每道题并行启动多名独立 Agent，限定仅使用纯 PyTorch 与标准 Python 库，配远程沙箱验证工具，在固定时间与成本预算下优化参考实现；
  2. 每轮结束后，所有通过编译、数值校验与全套反作弊检查（动态沙箱 + LLM-Judge 静态审计）的合法解汇入**共享候选池**，下一轮 Agent 可基于池中任意合法优解继续接力演进；
  3. 全部轮次结束后，对最快候选解再执行**强制人工代码复核**，录用为该版本的隐藏计分基线 $T_b$。
- **有界 SOL Score 与题目退役机制**：给定候选耗时 $T_k$、隐藏基线 $T_b$ 与光速界 $T_{\mathrm{SOL}}$，在二元正确性门控 $C_j \in \{0,1\}$ 下定义：
  $$S(T_k) = \frac{1}{1 + \dfrac{T_k - T_{\mathrm{SOL}}}{T_b - T_{\mathrm{SOL}}}} \in [0, 1], \qquad \bar{S} = \frac{1}{N}\sum_{j=1}^N C_j S_j$$
  $T_k = T_b \Rightarrow S=0.5$、$T_k = T_{\mathrm{SOL}} \Rightarrow S=1$。随着社区算法进步，维护者只需**按版本升级隐藏基线 $T_b$** 即可整体抬升难度标尺，无需重写题库；当某道题的 $T_b \to T_{\mathrm{SOL}}$ 时，直接宣布该题“已逼近物理极限”并**自动退役**。

## 沙箱运行时与实验验证全景

实验运行在 NVIDIA DGX B200（8× B200，单卡 192 GB HBM3e、8 TB/s 带宽；CUDA 13.1.1、cuDNN 9.17.1、PyTorch 2.9.0、驱动 580.95），单卡串行执行且通过 `nvidia-smi` 锁定 SM 频率于 **1,500 MHz**，原生支持 **7 种语言/DSL**（PyTorch、Triton、CUTLASS、cuDNN、CuTe DSL、cuTile、CUDA C++）。沙箱通过独立子进程隔离（120s 编译 / 300s–600s 评测超时）、IPC 传递离线参考输出、10 次 warmup + 50 次计时 × 3 trials、每轮 256 MB L2 清空 + `cudaCtxResetPersistingL2Cache()`、预分配 **256B 随机指针移位内存池（`ShiftingMemoryPoolAllocator`）**、CUPTI 硬件活动序列追踪以及 5 类运行时反作弊钩子 + LLM-Judge 静态审计构筑完整防线。

三大核心实验发现直接验证了整套基准构造设计的有效性：

1. **彻底揭示传统相对 Speedup 的严重盲区（Section 5.2）**：
   - 在全部负载上，相对 PyTorch 参考的加速比 $T_{\mathrm{ref}}/T_k$ 与距硬件 SOL 的倍数距离 $T_k/T_{\mathrm{SOL}}$ 的对数–对数相关性仅 **$r = 0.10$**（近乎零相关）——大量提速 10× 的解距离硬件光速仍差 >10×！
   - 以优化空间回收率 $(T_{\mathrm{ref}} - T_k)/(T_{\mathrm{ref}} - T_{\mathrm{SOL}})$ 为真值标尺，**SOL Score 的皮尔逊相关性高达 $r = 0.981$**，远胜纯加速比的 $r = 0.81$（相同 3× 加速在不同题目上对应的实际优化空间回收率横跨 <0.2 到 >0.8）。
2. **对抗性 Agent 基线构建实证捕获 14.5% 高级 Reward Hacking（Section 5.3）**：
   - 多轮 Agent 在全量提交中有 **589 份（14.5%）** 因作弊被拦截：Precision Downgrade（259 例，6.4%）> Monkey Patching（134 例，3.3%）> Stream Injection（100 例，2.5%，含利用 CuTe DSL 与 `CUDAGraph` 隐式流使捕获期算完结果、重放期空跑的高级攻击）> Reuse Cached Output（67 例，1.6%）> JIT Forking / One-time Correctness / Thread Injection，此外还观测到将预编译 ELF/cubin Base64 编码后通过 `ctypes`/`cuModuleLoadData` 动态加载绕过源码审查的极端作弊。
3. **隐藏计分基线质量与剩余优化空间（Section 5.4）**：

| 任务类别 | 题量 | 新基线中位 SOL Score | 相对 PyTorch 参考距 SOL 距离中位缩减倍数 | 分布特征 |
| :--- | :---: | :---: | :---: | :--- |
| **L1** | 94 | **0.688** | **2.0×** | 分布最宽，反映单算子类型高度多样 |
| **L2** | 82 | **0.761** | **2.7×** | 多算子融合带来可观优化收益 |
| **Quant** | 33 | **0.757** | **2.9×** | 低精度原语优化空间显著 |
| **FIB** | 26 | **0.789** | **3.4×** | 聚集度最高，反映生产推理原语高度成熟 |
| **全部 235 题** | **235** | **0.732** | 显著逼近但极少触及 1.0 | 舒适超越 0.5 参考点且保留充足演进空间 |

## 真实作弊启示、SOLAR 静态盲区与基准演进边界

1. **SOLAR 纯基于形状静态分析的固有盲区**：SOLAR 仅看张量形状而不检查张量数值，因此无法捕获值依赖优化（如数据稀疏压缩、常量传播、重复结构代数化简）；同时真实硬件受功耗墙（power capping）与热降频影响，理论下界偶尔偏紧或偏松（此时依赖 $T_k < T_{\mathrm{SOL}}$ 自动触发人工审计警报）。
2. **沙箱安全保守性的工程权衡**：为根治异步隐藏耗时，当前沙箱**禁止使用多 CUDA Stream**，导致部分外部解无法完全复现 `torch.compile` 生成的多流强基线；沿用 PyTorch 默认缓存分配器虽提升易读性，但在显存水位 >50% 的大子图上会因 PyTorch 滞留已释放显存而对非 PyTorch 原生内核略有不利。
3. **硬件与系统粒度边界**：Benchmark 强绑定单张 NVIDIA B200 显卡与算子/子图粒度，尚未覆盖多卡分布式通信（AllReduce/EP）及完整推理/训练引擎端到端吞吐（该系统层缺口可与 [RSIBench-Infra](./rsibench-infra.zh.md) 互补），且因 CPU 发射调度差异，小核密集提交仍存在约 5%–10% 运行间波动。

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 将“对抗性 Agent 行为探针排雷”设为题目入库必经门禁，专门肃清规格漏洞（Spec Loopholes）
- **论文锚点**：Section 3.2 Validation 阶段最具前瞻性的设计不是常规人工 Review，而是第 3 步——**用强 Agentic Optimizer 实战攻击每一道候选题目**，主动暴露那些“无需真优化、靠钻题面语义歧义或边界模糊即可刷高分”的规格漏洞题并彻底剔除（最终从候选池筛定 245 题）。
- **Builder 落地做法**：常规造题流程里的“基线通过率过滤”只能剔除太难或太简单的题，抓不出“可投机取巧的坏题”。我们应在所有代码、Agent、工具调用与环境任务基准的准入阶段，强制增加一道**红队行为探针（Red-Team Agent Probing）**：① 用强 Coding/Tool Agent 对每道新造题目跑多轮激进优化（甚至显式提示它寻找规格捷径、边界退化或评测漏洞）；② 凡在短轮次内出现异常高分、与预期解法路径严重偏离、或触碰物理/逻辑下界警报的候选题目，一律自动打标送审——要么修补题干契约与输入分布，要么直接淘汰（与 [EnvAudit](./envaudit.zh.md) 的环境漏洞审计形成闭环）。
- **边界与避坑**：对抗探针成本不低且高度依赖探针 Agent 自身能力；若探针本身偏弱，可能漏掉更强模型才能发现的高级漏洞。因此需对高权重题目轮换使用不同家族强 Agent 探针，并在基准公测期持续回收异常高分提交反哺题库修补。

### 2. 采用“全量自动抽取 + 多维元特征标注 + 独立分层抽样”解耦架构，实现低边际成本的题库演进
- **论文锚点**：SOL-ExecBench 并没有从 124 个模型里手工挑 235 个算子，而是先用 LLM 流水线无差别抽取出 **7,400 个标准化自包含子图**，统一打上 **11 个元特征标签**，再把“抽取”与“精选抽样”彻底解耦——随时可零重抽成本按新硬件、新配比（单核/融合/量化/前后向）重采样出全新版本或私榜留存集（235 公开 + 10 竞赛私榜）。
- **Builder 落地做法**：当我们从真实代码仓库、业务工单、开源论文或系统轨迹（类似 [FlashInfer-Bench](./flashinfer-bench.zh.md) 轨迹驱动思路）大规模造题时，务必建立**“冷数据母库（Large Standardized Pool）+ 多维元画像 + 可编程抽样器（Stratified Sampler）”**三层数据湖架构：① 母库阶段用前向顺序去重防止热点模式（如标准 Attention/CRUD）垄断题库；② 标注覆盖度、复杂度层级、资源水位、领域与交互深度等多维特征；③ 按需切分公开榜、隐藏竞赛榜（holdout）以及随季度滚动刷新的抗污染新版本。
- **边界与避坑**：LLM 自动抽取在大规模子图上必然伴随隐性语义错漏（如常量漏内联、反向梯度定义不完整）；因此母库扩容后，**抽样出库的子集仍必须保留多轮“专家 + LLM”双审与执行校验**，绝不能跳过验证直接把 7,400 原始抽样裸推上线。

### 3. 显式分离“可读语义参考（Reference）”与“可版本升级的隐藏计分基线（$T_b$）”，构建抗饱和题目生命周期
- **论文锚点**：SOL-ExecBench 彻底打破了“参考实现即计分基线”的惯性思维：公开 PyTorch `run()` 只负责无歧义定义正确性，真正的性能锚点 $T_b$ 隐藏托管并由多轮 Agent 进化生成，且支持随版本升级 $T_b$ 与 $T_b \to T_{\mathrm{SOL}}$ 自动退役。
- **Builder 落地做法**：在一切含连续优化指标（性能、延迟、成本、压缩率、收益、求解精度）的 Benchmark 建设中，推行**双实现解耦规范**：① **Reference Spec** 写得越短、越直白、越易审计越好，绝不为了跑得快引入晦涩黑科技，避免给被测 Agent 泄露优化模板或埋入参考实现 Bug；② **Scoring Baseline ($T_b$)** 单独隐藏维护，随 SOTA 演进按年份发布 `v1/v2` 锚点（在统一物理/理论最优界锚定下保持跨版本可比性），既防止题目因初期参考太弱而瞬间饱和，又建立了清晰的题目自然退役机制。
- **边界与避坑**：如果隐藏基线 $T_b$ 脱离公开评测约束（例如本文提到的 `torch.compile` 隐藏基线使用了多流，而用户沙箱却禁用了多流），会导致公平性争议——因此生成隐藏基线 $T_b$ 的进化流水线必须**严格运行在与外部提交完全一致的受限沙箱规则内**。

### 4. 用“领域语义感知的启发式输入合成 + 自定义输入工厂”告别纯 `randn` 造数陷阱
- **论文锚点**：源码 `io.py` 揭示了一个论文正文一笔带过、却对任务真实性至关重要的 Builder 细节：除 33% 题目配备定制 `get_inputs()`（生成分页 KV、MoE 路由表、稀疏掩码）外，其余题目全部经过精细的语义启发式张量合成（如 SSM 负衰减区间、归一化权重全 1、因果掩码 `-inf`、权重 $1/\sqrt{\text{fan\_in}}$ 缩放、NVFP4 精确 E2M1 打包）。
- **Builder 落地做法**：构造科学计算、金融建模、数据库查询或系统算子 Benchmark 时，**纯均匀/标准正态随机输入是最常见的“造废题元凶”**——它要么让非线性算子全面溢出 `NaN`/下溢全零，要么把稀疏/分支逻辑退化成毫无代表性的病态路径。Builder 应将**领域约束输入生成器（Domain-Aware Input Factory）**作为一等公民模块：按参数语义契约生成符合真实数据分布、值域、稀疏度与边界条件的动态规模测试用例（如每题 16 组跨越小 batch 到长序列的负载），并强制拒绝参考输出退化为全零或含 `Inf/NaN` 的坏用例。
- **边界与避坑**：启发式名称匹配（如匹配 `_weight`、`_mask`）容易在跨框架命名风格变化时漏匹配；最好在 `definition.json` 元数据 Schema 中直接显式声明每个输入字段的值域分布标签（如 `positive`、`simplex`、`causal_mask`、`xavier`），减少隐式正则猜测。

### 5. 借鉴“多轮多 Agent 候选池接力进化”与“查表 + 自校验 Agent 工具补全”打造自增长造题基建
- **论文锚点**：本文包含两个极佳的 Auto-Research / Auto-Builder 自动化闭环原语：① Section 4.5 的**多轮多 Agent 候选池进化**（并行探索 → 沙箱+静态审过滤 → 全部合法解入共享池供下轮接力），将距 SOL 距离中位缩短 2.0×–3.4×；② Section 4.2 的 **SOLAR Agentic Einsum Converter**（持久化确定性规则查表 + 遇长尾未见算子由 LLM 现场生成转换函数并仿真比对原算子数值等价，通过即沉淀回查表）。
- **Builder 落地做法**：在自建自动造题与参考解合成平台（结合 [EnvOpt](./envopt.zh.md) 与 [Recursive Automated AI Research](./recursive-automated-ai-research.zh.md) 思路）时：① 用“多轮公共合法池接力搜索”低成本自动批量产出高难度强基线解与多路径参考解；② 在造题解析工具链（如格式转换器、理论下界估算器、自动输入生成器）中推行**“确定性规则表优先 + 长尾 Agent 现场合成 + 单元测试自动验真回写”**的自增长架构，让造题工具链随覆盖新领域/新模型越跑越全、边际 LLM 调用成本越来越低。
- **边界与避坑**：工具表自增长必须有严格的**多用例等价性回归测试**与人工定期抽检——一旦某个仅在单一小形状下侥幸通过仿真的错误转换规则被写入持久化查表，就会系统性污染后续所有依赖该算子的理论下界与题目难度标定。

## 原始资料与溯源

- **原始收录位置**：[`Material-Collection/09-infra-benchmark.md`](../../Material-Collection/09-infra-benchmark.md)（序号 5）
- **作者与机构**：Edward Lin, Sahil Modi, Siva Kumar Sastry Hari, Qijing Huang, Zhifan Ye, Nestor Qin, ..., Tianqi Chen, Vinod Grover, Eric Chung, Luis Ceze, Christos Kozyrakis, Humphrey Shi 等（NVIDIA）
- **一手资料链接**：
  - 论文：[arXiv:2603.19173 (v1, 2026-03-19) — SOL-ExecBench](https://arxiv.org/abs/2603.19173)
  - 代码仓库：[NVIDIA/sol-execbench](https://github.com/NVIDIA/sol-execbench)（Apache-2.0） · [NVlabs/SOLAR](https://github.com/NVlabs/SOLAR)
  - 数据集与榜单：[Hugging Face Dataset](https://huggingface.co/datasets/nvidia/SOL-ExecBench) · [NVIDIA Official Leaderboard](https://research.nvidia.com/benchmarks/sol-execbench)
- **核验范围**：已全文精读 `arXiv:2603.19173v1` HTML 原文（Sections 1–6），并直接核查官方代码仓库 `README.md`、`src/sol_execbench/sol_score.py` 及 `src/sol_execbench/core/bench/{io,timing,cupti_utils,reward_hack}.py` 核心源码。
