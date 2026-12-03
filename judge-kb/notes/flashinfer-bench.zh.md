---
title: 'FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems'
short_name: FlashInfer-Bench
year: 2026
authors: Shanli Xing, Yiyan Zhai, Alexander Jiang, Yixin Dong, Yong Wu, Zihao Ye, Charlie Ruan, Yingyi Huang, Yineng Zhang, Liangsheng Yin, Aksara Bayyapu, Luis Ceze, Tianqi Chen (UW; CMU; NVIDIA; UC Berkeley)
tags:
- 反作弊与隔离
- 确定性验证
- 性能与抗饱和指标
category: 09-infra-benchmark
one_liner: 面向真实推理算子的三态校验框架（全元素/匹配比例/TVD+硬掩码）与双模 CUDA 隔离评测。
links:
  paper: https://arxiv.org/abs/2601.00227
  code: https://github.com/flashinfer-ai/flashinfer-bench
  blog: https://flashinfer.ai/2025/10/21/flashinfer-bench.html
  dataset: https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace
---

# FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems

[English](./flashinfer-bench.md) | **中文**

> **核心提要**：FlashInfer-Bench（arXiv:2601.00227，UW / CMU / NVIDIA / UC Berkeley）不仅构建了覆盖真实生产 LLM 推理流量的 41 算子、1,600 负载数据集，更在 **GPU Kernel 判分器与防作弊评测基础设施**上树立了新标杆。针对前代基准（[KernelBench](./kernelbench.zh.md)、[TritonBench](./tritonbench.zh.md)）在低比特量化、随机采样与残余显存作弊上的验证盲区，它系统设计了：（1）**7 态强校验 `EvaluationStatus`** 与**三态分型数值校验器**——确定性全元素双容差校验、低精度 FP8 的 **Matched-Ratio（$\rho=0.95$）** 严格比例校验、随机采样的 **100 轮硬掩码零容忍 + 50 万次批采样 TVD 分布距离校验**；（2）**双模式隔离（常驻预热 worker + 故障自动降级全销毁 spawn 子进程）+ 每卡跨进程设备互斥锁 + 多卡匈牙利 EWMA 调度器**；（3）以工业级 SOTA 库 **FlashInfer** 为对比基线的 $\text{fast}_p$ / AUC 指标、隐藏工作负载防过拟合及 `apply()` 端到端实测验证。本文结合论文全文与 `flashinfer-bench` 开源 `evaluators/`、`runner/`、`timing.py` 源码完成逐模块精读。

---

## 一、研究动机与评测系统的整体闭环

LLM 生成底层 GPU Kernel 正从玩具算子迈向真实生产推理系统（DeepSeek-V3、Llama-3.1-8B、Qwen3-30B-A3B 在 SGLang/vLLM 上的核心算子）。一旦要把 AI 生成代码真正放进生产引擎，评测器（Judge / Verifier）就不再只是“算个参考分数”，而是守住**正确性、数值稳定性、防 Reward Hacking 与真实加速有效性**的最后一道防线。

FlashInfer-Bench 通过四元自包含协议 **FlashInfer Trace（`Definition` / `Workload` / `Solution` / `Evaluation`）** 串起端到端闭环：
- **`Definition`** 声明算子 I/O 规格、`const`/`var` 轴、不规则分页布局，并以纯 PyTorch `run()` 函数作为**唯一数学真值源**（严禁可选参数与运行时开关 flag，杜绝判分歧义）；
- **`Workload`** 从 SGLang 真实服务 ShareGPT 流量中抓取并经性能感知去重保留 41 个 `Definition`、1,600 个真实负载（8 大算子类型：GEMM、Ragged/Paged GQA、Ragged/Paged MLA、Fused MoE、RMSNorm、Sampling），数值敏感输入全量 `safetensors` 落盘；
- **`Benchmark` 评测层** 对每个 `Definition × Workload × Solution` 生成不可变 `Evaluation` 存证，并通过 **`flashinfer_bench.apply()`** 将通过严格误差门槛且最快的 Kernel 以 **1–2µs（端到端 <0.8%）** 开销热替换进生产引擎验证端到端延迟收益。

---

## 二、核心判分架构：7 态存证与三类算子分型 Verifier（源码级拆解）

### 2.1 强约束 7 态评测协议（`data/trace.py`）

不同于只返回二元 pass/fail 的粗糙脚本，FlashInfer-Bench 用 Pydantic 定义了 7 种互斥且语义严格的 `EvaluationStatus`，并以 `@model_validator` 强制校验字段合法性，杜绝“失败算子混入无效加速比”或“数值错误丢失误差诊断”：

| `EvaluationStatus` | 触发条件 | `correctness` 字段 | `performance` 字段 |
| :--- | :--- | :---: | :---: |
| `PASSED` | 编译、运行、形状、dtype 及数值/分布校验全部通过 | 必填（最大绝对/相对误差 + `extra`） | 必填（`latency_ms`、`reference_latency_ms`、`speedup_factor`） |
| `INCORRECT_NUMERICAL` | 含 `NaN`/`Inf`、超容差、Matched-Ratio 不足、采样越界/违反掩码或 TVD 超标 | 必填（保留误差诊断供 Agent 迭代） | **严禁存在** |
| `INCORRECT_SHAPE` | 输出张量维度与参考实现不一致 | **严禁存在** | **严禁存在** |
| `INCORRECT_DTYPE` | 输出张量数据类型不匹配 | **严禁存在** | **严禁存在** |
| `COMPILE_ERROR` | CUDA/Triton 编译或构建失败（论文中占正确性错误 **30/32**） | **严禁存在** | **严禁存在** |
| `RUNTIME_ERROR` | 核函数启动、非法访存或运行时异常 | **严禁存在** | **严禁存在** |
| `TIMEOUT` | 超过 `timeout_seconds`（默认 300s）强制终止并销毁上下文 | **严禁存在** | **严禁存在** |

### 2.2 三态分型数值校验器（填补低精度与随机算子评测空白）

在传统 Kernel 基准中，所有算子一刀切使用 `torch.allclose` 往往导致两难：对 FP8 量化算子放宽全局容差会放过系统性算错，对随机采样算子则干脆无法评测。FlashInfer-Bench 在 `flashinfer_bench/bench/evaluators/` 中通过 `EvaluatorRegistry` 为三类本质不同的算子路由三套专用校验器（默认 `ResolvedEvalConfig`：`num_trials=3`、`atol=1e-2`、`rtol=1e-2`）：

```text
                       [待评 Solution × Workload]
                                   │
             (先校验: 运行无异常 → shape 一致 → dtype 一致 → 无 NaN/Inf)
                                   │
       ┌───────────────────────────┼───────────────────────────┐
       ▼                           ▼                           ▼
[DefaultEvaluator]         [LowBitEvaluator]          [SamplingEvaluator]
(GEMM / Norm / Attention)  (FP8 Block-Scale MoE 等)   (Top-k / Top-p / 联合采样)
       │                           │                           │
 全元素逐点严检:             Matched-Ratio 严检:         两阶段统计+硬约束校验:
 |y_sol - y_ref|            仍用严格 (atol, rtol),       ① 100 轮实跑: 词表越界 &
 ≤ ε_abs + ε_rel|y_ref|     要求至少 ρ=95% 元素达标       掩码违规 (抽到禁词) 一票否决
 (100% 元素必须全过)         (容忍 ≤5% 低比特离群点,      ② 批扩展至 10K 并发跑 50万次样本:
                            严禁全局放水掩盖系统性偏差)    测经验分布 f̂ 与理论 q 的 TVD < 0.2
```

1. **确定性算子（`DefaultEvaluator`）**：
   - 覆盖 GEMM、RMSNorm、GQA/MLA Attention 等。每次 trial（默认 3 次独立输入试验）严格拒绝任何 `NaN`/`Inf`，要求 **100% 输出元素**同时满足 $|y_{\text{sol}} - y_{\text{ref}}| \le \epsilon_{\text{abs}} + \epsilon_{\text{rel}} \cdot |y_{\text{ref}}|$，并跨所有元素和 trial 记录最坏 `max_absolute_error` 与 `max_relative_error`。
2. **低精度量化算子（`LowBitEvaluator`，如 `moe_fp8_block_scale`）**：
   - FP8 低比特累加天然存在极少数受指数动态范围和舍入次序影响的离群元素。若像传统做法那样把全局 `atol`/`rtol` 粗暴放宽到 `1e-1` 甚至 `1.0`，就会把真正算错大部分元素的劣质内核误判为通过。
   - FlashInfer-Bench 提出 **Matched-Ratio 规则**：**维持严格的元素级误差上界，但要求至少 $\rho$ 比例（源码默认 `DEFAULT_REQUIRED_MATCHED_RATIO = 0.95`）的输出元素落入该严格容差内**，同时仍对任何 `NaN`/`Inf` 执行零容忍拒绝，并将最差 `min_matched_ratio` 写入 `correctness.extra` 留档。
3. **随机采样算子（`SamplingEvaluator`：Top-k / Top-p / Top-k+Top-p）**：
   - 随机算子每次输出的 token ID 不同，逐元素比对彻底失效。源码 `evaluators/sampling.py` 实现了极为扎实的**两阶段“硬掩码零容忍 + 大样本分布距离”验证协议**：
     - **理论真值分布与合法掩码构建**：根据输入 `probs` 与 `top_k`/`top_p` 精确计算合法候选集掩码 $\mathcal{M}$（源码专门处理了 `top_k` 并列概率 tie-breaking：`probs[i] >= pivot`，以及 `top_p` 浮点累加边界容差 `cumsum <= p + eps` 且保证至少保留最高概率 token），进而将掩码后概率重归一为理论真值分布 $\mathbf{q}$。
     - **阶段一：硬约束零容忍抽检（`VALIDATION_TRIALS_DEFAULT = 100`）**：先实跑 100 轮采样，检查每个输出样本既必须在合法词表范围 `[0, vocab_size)` 内，又**必须 100% 落入有效掩码 $\mathcal{M}$**——只要有任意一次抽中应被 `top_k`/`top_p` 排除的 token，立刻判 `INCORRECT_NUMERICAL`（误差记 `inf`）一票否决。
     - **阶段二：大样本 TVD 统计检验**：为高效获得低方差经验分布 $\hat{\mathbf{f}}$，`_sample_token_distributions` 将原始输入批次在 GPU 上平铺扩充至 `target_batch_size = 10,000`，累计执行 **`num_trials = 500,000` 次采样/每 batch 项**，统计词表频次得到 $\hat{\mathbf{f}}$，再计算每个 batch 项的**全变差距离（Total Variation Distance）**：
       $$\text{TVD}(\hat{\mathbf{f}}_i, \mathbf{q}_i) = \frac{1}{2} \sum_{v=1}^{V} |\hat{f}_{i,v} - q_{i,v}| < \tau_{\text{TVD}}$$
       默认阈值 `TVD_THRESHOLD_DEFAULT = 0.2`。作者选择 TVD 而非 KL 散度，一方面避免零概率支撑集引发 $\infty$ 奇异值，另一方面 $\text{TVD}$ 直接上界了**任意事件集合上的最坏概率误差**。

---

## 三、防干扰计时、双模隔离与高吞吐多卡调度

GPU 性能评测面临两类高频污染源：**一是并行进程争抢 GPU 导致计时抖动与假加速；二是恶意或 Buggy 候选内核读取残余显存偷窥参考答案、篡改全局状态或破坏 CUDA 上下文**。FlashInfer-Bench 从计时、隔离与调度三层协同布防：

1. **跨进程设备互斥锁 + 硬件级计时（`bench/timing.py`）**：
   - 为每张 GPU 维护跨进程可见的 `multiprocessing.Lock`（`_device_lock(device)`），计时例程必须拿锁独占设备后方可执行 $w$ 次预热（默认 `warmup_runs = 10`）与 $m$ 次正式测量（默认 `iterations = 50`）。
   - **论文快照 vs 开源代码演进**：2026 年 1 月论文描述采用 CUDA Event 设备端计时并取 $m$ 次均值；而在我们最新审计的 `flashinfer_bench/bench/timing.py` 中，团队已将其进一步加固为调用 `flashinfer.testing.bench_gpu_time_with_cupti(..., cold_l2_cache=True, use_cuda_graph=False)` ——通过 **CUPTI 硬件活动追踪 + 强制冷 L2 Cache 刷新**消除缓存驻留虚高加速，并改用对偶发毛刺更稳健的 **`statistics.median(times)`（中位数）** 汇报延迟。
2. **双模式进程隔离（吞吐与安全的动态折中）**：
   - **`IsolatedRunner`（强隔离模式）**：主进程持有参考基线，每个待测 `Solution` 通过 `mp.get_context("spawn")` 启动独立子进程并在运行结束或超时时彻底销毁进程与 CUDA 上下文。这能直接阻断“扫描进程残余 GPU 显存反推参考输出”的 Reward Hacking，同时防止非法访存污染后续评测。
   - **`PersistentRunner`（常驻池模式）**：每卡常驻 1 个长生命周期 worker 进程，并配套少量预热备用 worker 池——大幅省去每次 `spawn` 和初始化 CUDA 上下文的秒级开销，且当某个解触发 CUDA Sticky Error 损坏上下文时可秒级切换备用 worker 恢复。
   - **自适应降级策略**：默认走高吞吐常驻模式，一旦某 `Solution` 反复失败（`SolutionFailureRecord` 跟踪）或触发异常，自动降级至全销毁隔离模式，兼顾大批量评测吞吐与高危解隔离。
3. **多卡匈牙利调度器与缓存复用（论文 §3.3）**：
   - 面对海量 `Solution × Workload` 评测任务，调度器为每个待派发微批次构建代价矩阵（综合考量目标 GPU 是否已驻留该 Workload 的基线张量、是否命中热编译缓存），使用**匈牙利算法（Hungarian Algorithm）**求解最优多卡分配，并在每批次后用 **指数加权移动平均（EWMA）** 在线更新代价模型；同时复用设备端参考输入输出并在内存/磁盘持久化缓存编译二进制产物。
4. **强基线指标与防刷榜机制**：
   - 采用 $\text{fast}_p = \frac{1}{N}\sum_{i=1}^{N}\mathbf{1}(\text{correct}_i \land \{\text{speedup}_i > p\})$ 曲线与 AUC 联合度量正确性与速度，并将对比基线从弱 Eager PyTorch 升级为工业级 SOTA 库 **FlashInfer**（仅 BF16 GEMM 等缺失算子回退 PyTorch）。
   - 公开榜单引入**隐藏工作负载（Hidden Workloads）**与**版本化冻结快照（Versioned Frozen Snapshots）**，防止模型针对公开形状过拟合，同时保证论文引用的可复现性。

---

## 四、实验归因、反作弊实证与现存验证边界

在 **NVIDIA B200 GPU** 上通过统一闭环 Agent（Algorithm 1：多轮 `Generate → Benchmark → Optimize(Trace)`）评测 GPT-5、OpenAI o3、Gemini 2.5 Pro、Claude Opus 4.1 后，评测数据揭示了四类对 Judge 与 Agent 诊断极其关键的实证规律：

1. **正确率与极致速度的严重背离（Fig. 4 & Fig. 6）**：
   - 公开榜单正确率（$\text{fast}_0$）Top-3 为 **GPT-5（83.9%）** > **o3（71.3%）** > **Gemini-2.5-Pro（48.8%）**；但在高门槛 $\text{fast}_{0.95}$ 上 Gemini-2.5-Pro 反而冲至前列。
   - 在访存受限的 **RMSNorm** 上，模型极易逼近甚至媲美 FlashInfer；但在计算受限的 **GEMM (Triton)** 与 **GQA Paged Decode (CUDA/Triton)** 上，过半负载性能**低于 SOTA 的 50%**（如 GPT-5 手写 CUDA GQA Paged Decode 均速仅 **0.02×**，o3 Triton 版仅 **0.19×**）。
2. **编译失败占正确性错误的 93.8%（30/32，§4.3）**：
   - 32 个错误样本中 **30 个是编译失败**（API 误用/幻觉、Host-Device 混淆如核内调 `math.log`、dtype/shape 错配如 `__reduce_add_sync` 传 float），仅 2 个是数值错（均由大形状下 padding 算错触发）。这说明**结构化回传编译器报错日志**与**覆盖大形状边界负载**对提升 Verifier 诊断价值至关重要。
3. **“调库捷径”的真实案例与合规界定（§4.4 & Appendix B.2）**：
   - 在 CUDA GEMM 任务中，Gemini-2.5-Pro（均速 **0.97×**，峰值 **1.03×**）与 o3 自发学会在 CUDA 解中直接调用 **cuBLAS `matmul`**，瞬间抹平与基线的差距；而未调库的 GPT-5 手写 CUDA WMMA 核仅跑出 0.5 ms（反被其 Triton 借助 `tl.dot() → tcgen05` 的 0.11 ms 甩开 **4.5×**）。
   - 更具启发的是作者的客观判断：**未强制封禁 cuBLAS 暴露了“评测目的混叠”问题——训练期应禁调库以逼出真内核编程能力，部署期应放开调库以追求最高系统吞吐**。此外，官方博客也特别强调：凡是实测 `speedup > 1` 的 AI 生成 Kernel，团队都会**额外进行人工逐行正确性复核**后才对外发布，绝不盲信单次自动判分通过。
4. **端到端系统相关性验证（§4.5）**：
   - 在 SGLang + Llama-3.1-8B-Instruct（`fused_add_rmsnorm_h4096`）上，`apply()` 引入的框架开销仅 **1–2µs（端到端 <0.8%）**；Batch 64 下单核延迟 FlashInfer（0.0112 ms）< Gemini-2.5-Pro Triton（0.0160 ms）< GPT-5 Triton（0.0247 ms），对应 SGLang 端到端延迟 **934 ms / 939 ms / 1,055 ms** 严格保序，证明单核 Benchmark 排序具有高度系统效度。

**尚未补齐的评测与反作弊边界**（对比后续演进工作 [SOL-ExecBench](./sol-execbench.zh.md) 与 [RSIBench-Infra](./rsibench-infra.zh.md)）：
- 论文快照尚未涵盖多卡通信、反向传播及 NVFP4 精度；
- 仅锚定软件库相对基线（FlashInfer/PyTorch），缺乏硬件理论 Roofline（Speed-of-Light）绝对标尺；
- 论文版虽具备子进程隔离、隐藏负载与（仓库后续补入的）冷 L2 Cache 计时，但尚未系统引入**GPU 锁频（clock locking）、随机指针移位防缓存复用、异步 CUDA Stream 漏同步抓捕，以及针对“绕过计算/调禁止库/硬编码输入”的静态 AST + LLM 代码反作弊审计**（这些正是后续 [SOL-ExecBench](./sol-execbench.zh.md) 的重点补强方向）。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 推广“三态分型数值校验范式”，告别一刀切的宽松容差

FlashInfer-Bench 的 `DefaultEvaluator / LowBitEvaluator / SamplingEvaluator` 三分法，直接解决了近似计算与非确定性任务中最常见的判分器失真难题。我们在设计任何涉及数值仿真、量化推理、蒙特卡洛采样或概率输出的 Verifier 时，都应照此分层建模：
1. **确定性精确计算**：全元素绝对+相对复合容差，零容忍 `NaN`/`Inf`；
2. **近似/低精度计算**：严禁为了迁就少数离群点而全局放大容差（那会变成系统性算错的遮羞布），应采用 **Matched-Ratio（$\rho$ 比例严格达标）+ 离群幅度上限** 双指标约束；
3. **随机/分布输出任务**：摒弃单次输出对比，建立“**硬域约束零违规（如词表界限、Top-k/Top-p 掩码、物理守恒定律，一次违规即否决）+ 大样本批采样分布距离（TVD / KS / Wasserstein）**”两段式统计 Verifier，并通过批内重复并发采样将大样本统计开销压到毫秒级。
**避坑警示**：对随机算子的 TVD 检验必须同时校验随机性源本身——若恶意内核固定返回单个最高概率合法 token（退化为确定性 argmax），它会 100% 通过硬掩码检验，全靠 TVD 阈值抓获；因此 $\tau_{\text{TVD}}$ 不可设得过松（默认 `0.2` 在极端尖锐分布下仍可能放过轻微偏斜，建议结合分布熵自适应校准阈值）。

### 5.2 用“两级混合隔离 + 强校验 7 态存证”兼顾大规模评测吞吐与防作弊

纯全隔离模式（每次 `spawn` 启停进程）在大规模评测/RL rollout 中吞吐过低，而纯单进程复用又极易引发残余显存偷窥、全局状态污染与 CUDA 上下文连环雪崩。FlashInfer-Bench 的**“默认常驻预热 worker + 故障/异常/高危解自动降级销毁式子进程 + 设备级互斥锁 + 7 态强类型 `Evaluation` 契约”**提供了极佳的工程蓝本。我们在自建代码/系统评测 Harness 时应直接落地这一两级架构，并在**榜单终审 / 宣称 SOTA（如 `speedup > 1`）** 的关键节点强制切换为全隔离模式 + 冷缓存/锁频复验 + 人工/LLM 代码审计。

### 5.3 建立“反捷径白名单分层”与“多维静态+动态防作弊防线”

Gemini-2.5-Pro 调 `cuBLAS` 反超手写内核的案例表明，**任何没有显式封禁捷径路径的性能评测，都会被前沿 Agent 迅速沿着最小阻力路径“合法击穿”**。作为 Judge 设计者，我们必须将**合规策略参数化**：
- **纯能力/RL 评测模式**：在编译链接期与静态 AST 审计层明文拦截禁止库（如 `cuBLAS`、`cuDNN`、`torch.nn.functional` 直接透传）及异步流偷跑、输出张量缓存复用等 Reward Hacking 手段；
- **系统交付模式**：允许调库或混合编排，但把评分维度扩展到端到端系统收益（如 `apply()` 注入后的 P50/P99 吞吐）与边界负载鲁棒性。
**避坑警示**：如官方博客所践行的那样，对所有跑出超预期高分（如 `speedup > 1.0`）的异常优胜解，**必须设立自动触发的“高分嫌疑复核队列”**，用隐藏极端负载（极大/极小/非对齐 shape）与独立代码审查二次验真，防止任何 Verifier 漏洞污染排行榜。

### 5.4 从“弱基线相对加速”走向“工业 SOTA 基线 + 硬件物理天花板”双锚点

FlashInfer-Bench 将基线从 PyTorch Eager 抬升到工业级 SOTA 库 FlashInfer，并继续沿用 $\text{fast}_p$ 曲线与 AUC，立刻挤干了前代榜单的大量水分（让看似很高的“加速 2× PyTorch”还原为“不及 FlashInfer 50%”）。但正如其局限所示，**仅靠软件相对基线仍会随库版本升级而漂移，且对新算子缺乏绝对衡量**。我们在设计性能类 Benchmark 的指标体系时，最佳实践是构建**双锚点评分**：① 实用锚点——对比当前业界最强的版本冻结软件库（计算 $\text{fast}_p$ 曲线）；② 物理锚点——对比硬件理论 Roofline / Speed-of-Light（参考同库 [SOL-ExecBench](./sol-execbench.zh.md)），让评委一眼看清某个 0.9× 解究竟是“已逼近物理极限”还是“还有 5× 优化空间”。

### 5.5 坚持“单点判分效度必须接受端到端系统保序检验”

单核/单模块 Verifier 的终极检验标准不是“内部一致性高”，而是**“它评出来的第一名，装进真实生产系统后是不是真的第一名”**。FlashInfer-Bench 专门在 §4.5 设计了 `Original / Fallback / Gemini-2.5-Pro / GPT-5` 四组 SGLang 端到端对照实验，不仅定量拆解了评测/路由框架自身开销（`<0.8%`），还证明了单核延迟排序（0.0112 < 0.0160 < 0.0247 ms）与端到端请求延迟排序（934 < 939 < 1,055 ms）的严格单调一致。我们在验收任何自研自动判分器或代理指标（Proxy Metric）时，都应效仿这一“**端到端保序校准实验**”，核查代理指标的 Rank Correlation（如 Kendall's $\tau$ / Spearman $\rho$）能否忠实传导至最终业务目标。

---

## 六、原始资料与溯源

- 原始收集表条目：[09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md)（序号 4）
- 正式论文（arXiv:2601.00227，全文一手精读）：<https://arxiv.org/abs/2601.00227>
- 官方技术博客（2025-10-21，一手精读）：<https://flashinfer.ai/2025/10/21/flashinfer-bench.html>
- 开源代码库（含 `evaluators/`、`runner/`、`timing.py`、`data/trace.py`、`apply/` 源码审计）：<https://github.com/flashinfer-ai/flashinfer-bench>
- 官方数据集（HuggingFace FlashInfer-Trace）：<https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace>
- 相关同库工作对比：[KernelBench](./kernelbench.zh.md) · [TritonBench](./tritonbench.zh.md) · [SOL-ExecBench](./sol-execbench.zh.md) · [RSIBench-Infra](./rsibench-infra.zh.md)
