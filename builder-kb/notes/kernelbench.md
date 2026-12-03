---
title: 'KernelBench: Can LLMs Write Efficient GPU Kernels?'
short_name: KernelBench
year: 2025
authors: Anne Ouyang, Simon Guo, Simran Arora, Alex L. Zhang, William Hu, Christopher Ré, Azalia Mirhoseini (Stanford University; Princeton University)
tags:
- Difficulty & Anti-Saturation
- Sandbox & Runtime
- Ground Truth & Reference Solutions
category: 09-infra-benchmark
one_liner: "A 250-task GPU kernel optimization benchmark centered on executable PyTorch oracles, multi-turn feedback orchestration, and v0.1 runtime-scale curation."
links:
  paper: https://arxiv.org/abs/2502.10517
  code: https://github.com/ScalingIntelligence/KernelBench
  blog: https://scalingintelligence.stanford.edu/blogs/kernelbench/
  dataset: https://huggingface.co/datasets/ScalingIntelligence/KernelBench
---

# KernelBench: Can LLMs Write Efficient GPU Kernels?

**English** | [中文](./kernelbench.zh.md)

> **Executive Summary**: `KernelBench` (ICML 2025, Stanford & Princeton) is the foundational benchmark and open-source evaluation environment for LLM-driven GPU kernel engineering. Its initial paper release (v0) comprises **250 PyTorch deep-learning workloads** spanning three granularity tiers (100 Level 1 single operators, 100 Level 2 fused operator sequences, and 50 Level 3 end-to-end architectures), while the repository and companion blog add 20 Level 4 HuggingFace full-model integration tasks plus multi-backend support for Triton, CuTe, TileLang, ThunderKittens, and AMD ROCm HIP. From a dataset and environment construction standpoint, `KernelBench` established three pillars for systems-optimization benchmarks: ① using a self-contained PyTorch `Model` + `get_inputs()`/`get_init_inputs()` as a **cross-hardware executable semantic oracle**, abandoning static reference answers that go stale across hardware generations; ② building a **decoupled CPU parallel pre-compilation + semaphore-arbitrated GPU execution + finite-state-machine multi-turn feedback orchestrator** (later evolving into `Caesar`, `kernelbench-tinker` RLVR, and Modal serverless sandboxes) for large-scale test-time scaling and RL training; and ③ evolving to **v0.1** in response to community field audits (Tri Dao identifying microsecond launch-overhead swamping and METR auditing out 43 degenerate-signal tasks), calibrating task runtimes into a 1–15 ms H100 sweet spot and introducing multi-distribution `torch.rand_mix` testing—leaving invaluable practical lessons for future optimization benchmarks.

## Motivation & Core Problem: Why "Asymptotic Complexity" Cannot Save AI Systems Performance

Modern deep learning is undergoing a dual explosion in neural architectures and accelerator hardware, yet human capacity to hand-write high-performance GPU kernels lags badly behind. The paper cites a stark timeline: **FlashAttention (2022) arrived 5 years after the Transformer, and adapting it to NVIDIA's Hopper architecture took another 2 years; simply porting FlashAttention-2 from A100 to H100 caused hardware utilization to plummet by 47%, forcing researchers to invent a brand-new algorithm (FlashAttention-3) for H100**. Meanwhile, traditional compilers typically lag new hardware by more than 2 years from human pattern discovery to generalized compiler passes.

Conventional LLM coding benchmarks (HumanEval, SWE-bench, or algorithmic complexity suites) fail to measure this bottleneck because **"Big-O asymptotic complexity $\neq$ real wall-clock efficiency"**: a theoretically superior new architecture often runs slower in practice for lack of hardware-aware kernels and gets unfairly eliminated under fixed compute budgets. Moreover, GPU kernel programming poses two unique challenges beyond general software engineering:
1. **Extreme low-resource language regime**: CUDA accounts for just **0.073%** of open-source code in The Stack v1.2;
2. **Tightly coupled multi-source diagnostics & hardware dependence**: Engineers must jointly reason over compiler errors, profiler hotspot breakdowns, GPU memory hierarchies (HBM / L2 / Shared Memory / Registers), SM/warp scheduling, and architecture-specific instructions (such as Tensor Core `wmma`), with optimal implementations shifting dynamically across tensor shapes, numerical precisions, and microarchitectures.

`KernelBench` therefore aims to construct an **open-ended, language-agnostic, cross-hardware auto-verifiable AI systems engineering environment** supporting dense execution and performance feedback loops.

## Task Formulation, Four-Tier Data Construction & v0.1 Quality Governance

### 1. Task Contract: The "Executable Oracle" Paradigm Without Static Ground-Truth Kernels

`KernelBench` deliberately positions itself as an **evaluation-only benchmark**, supplying **no fixed ground-truth kernel and no fixed train/val/test split** (because no unique static "final optimal kernel" exists for a given hardware/shape pair—physical speed-of-light is the only ceiling). Each task is cleaned into a single self-contained Python file:

- **Input specification (Executable Oracle)**:
  - `Model(torch.nn.Module)`: Retains only `__init__` and `forward()` (plus internal helpers), with non-deterministic ops like `dropout` manually stripped, serving as the single source of semantic truth;
  - `get_inputs()` & `get_init_inputs()`: Explicitly pin exact dimensions, shapes, and precisions for forward inputs and module initialization tensors (FP32 in the main paper; extended to FP16/BF16 in the repo), eliminating ambiguity between "general-purpose kernel vs. shape-specialized kernel."
- **Output contract (free-granularity, language-agnostic translation)**: The model outputs a replacement class `ModelNew(torch.nn.Module)` with full freedom over **which ops to optimize, at what granularity to fuse, which hardware techniques to apply (tiling, shared memory, sparsity skipping, async pipelining), and which backend toolchain to use** (inline CUDA C++ via PyTorch `load_inline` in the main paper; extended in the repo to `triton`, `cute`/`cutlass`, `tilelang`, `thunderkittens`, and AMD `hip` [`gfx942`/`gfx950`]).

### 2. Four-Tier Progressive Construction & Hybrid Generation Pipeline

| Tier | Tasks | Data Provenance & Construction Pipeline | Capability Tested & Optimization Headroom |
| :--- | :---: | :--- | :--- |
| **Level 1: Single Primitive Ops** | 100 | Manually curated operator taxonomy (GEMM, 1D/2D/3D/transposed/asymmetric convolutions, activations, norms, reductions, losses, etc.); hand-wrote representative PyTorch templates as 1-shot examples, LLM-generated variants, then manually cleaned and verified all 100. | PyTorch already dispatches to closed-source expert libraries (cuBLAS / cuDNN), making beating the baseline very hard; wins signal either open-source library replacements or algorithmic shortcuts (e.g., sparse/diagonal matmul). |
| **Level 2: Operator Fusion Sequences** | 100 | Manually curated pools of main-loop ops (Matmul / Conv) and epilogue ops (Activation / Norm / Pointwise / Reduction); scripts randomly sampled **1 main-loop op + 2–5 epilogue ops** into specs, converted to PyTorch via 1-shot LLM, and manually validated. | Directly tests **operator fusion** to eliminate intermediate HBM reads/writes, competing head-to-head against `torch.compile`'s rule-based fuser. |
| **Level 3: End-to-End Architectures** | 50 | Mix of LLM-generated classic networks (AlexNet, VGG, ResNet, MobileNet) and real models harvested and trimmed from GitHub (`pytorch`, `huggingface/transformers`, `pytorch-image-models`) such as MiniGPT and Mamba. | Requires cross-layer global algorithmic restructuring (analogous to FlashAttention), far beyond the local heuristic radius of compilers. |
| **Level 4: HuggingFace Ecosystem (Aspirational)** | 20 | Programmatically generated by swapping HuggingFace model IDs, batch sizes, and sequence lengths (no baselines reported in the paper; retained in the repo for frontier exploration). | Tests agentic system-engineering capability to navigate large open-source codebases and integrate library-level custom kernels. |

### 3. Field-Driven v0 → v0.1 Task Quality Overhaul (Tri Dao & METR Audits)

Once v0 was adopted widely by the community for RLVR and test-time scaling, real-world usage rapidly uncovered two universal benchmark-construction defects, prompting the **KernelBench v0.1** overhaul:

1. **Fixing microsecond "launch-overhead swamping" (Tri Dao audit)**: On H100, dozens of v0 Level 1/2 tasks ran in the **microsecond regime** (e.g., ReLU at **0.013 ms**, Sum Reduction at **0.0148 ms**, Batched Matmul at **0.104 ms**, Square Matmul at **0.347 ms**). At that timescale, CUDA kernel launch overhead completely dominates wall time, washing out the difference between highly tuned Tensor Core kernels and naive code. v0.1 systematically scaled up undersized tensor shapes and shrank oversized >15 ms tasks so all Level 1/2 workloads fall cleanly into the **1–15 ms H100 sweet spot**:
   - Square Matrix Multiplication: `0.347 ms → 3.81 ms` (~11×)
   - Batched Matrix Multiplication: `0.104 ms → 8.47 ms` (~81×)
   - ReLU Activation: `0.013 ms → 6.97 ms` (~530×)
   - Sum Reduction: `0.0148 ms → 5.41 ms` (~365×)
2. **Cleaning 43 degenerate/pathological tasks (METR audit)**: During re-evaluation, METR's quality filter flagged **43** Level 1–3 tasks, uncovering textbook "mathematical degeneracy" traps in automated/semi-automated operator synthesis:
   - *Outputs buried in the tolerance noise floor*: Output magnitudes fell inside the $10^{-2}$ tolerance band, or cross-seed variance approached zero / tensors were constant along an entire axis (e.g., Level 1 losses with redundant broadcast dims, sum substituted for mean, or scalar scaling crushing outputs near zero);
   - *Randomly sampled operator chains cancelling out (Level 2)*: Random composition produced "global mean followed by Softmax (outputting all 1s)," "stride-2 transposed conv immediately undone by pooling," "back-to-back duplicate normalizations where the second is a no-op," and tensors silently left on CPU;
   - *Cross-call hidden-state leakage (Level 3)*: RNN / LSTM / GRU variants cached `self.h0` and `self.c0` on the module, corrupting state across repeated invocations.
   - **v0.1 remediation principle**: *"Fix where possible, replace only when unsalvageable"*—fixing broadcasts and op order, replacing only 2 unsalvageable L1 tasks (product reduction and cosine similarity loss), making all recurrent hidden states explicit inputs/outputs, and increasing bias initialization variance.
3. **Breaking pure-Gaussian input blind spots (`torch.rand_mix`)**: v0.1 adds a multi-distribution random tensor generator `torch.rand_mix` sampling across 5 distributions—standard `Normal(0, 1)`, bounded `Uniform(-1, 1)`, heavy-tailed `Laplace(0, 1)`, strictly positive `Exponential(1)`, and `LogNormal(0, 1)`—exposing numerical overflow, divide-by-zero, and non-negative branch bugs invisible under pure Gaussian inputs.

## High-Throughput Evaluation Runtime & Test-Time Feedback Loop Architecture

Because `nvcc` CUDA extension compilation is slow and CPU-bound whereas GPU timing requires exclusive single-GPU access to prevent interference, Appendix H introduces two highly engineered decoupled runtimes:

```text
[Batch Single-Turn Evaluation Architecture (Appendix H.1)]
  Parallel LLM Inference ──> Parallel CPU nvcc Pre-Compile (build_cache=True) ──> Multi-GPU Isolated Eval
                              (compile binaries per GPU arch into isolated dirs)   (strictly 1 kernel/GPU)

[Multi-Turn Iterative Optimization FSM Orchestrator (Appendix H.2 / Caesar)]
  CPU Worker Processes (1 process / task, driving multi-turn FSM)
    ├── State 1: LM Generation (inputs: prior code G + compile/correctness error E + PyTorch Profiler P)
    ├── State 2: CPU Pre-Compilation (pure CPU parallel nvcc compile; never holds GPU lock)
    └── State 3: Semaphore GPU Acquire ──> Exclusive GPU exec & timing ──> Release semaphore
                 └── Crash-isolation handler: catches CUDA Illegal Memory Access / hangs, kills & respawns worker
```

As the open-source ecosystem matured, the repository connected this runtime to four downstream closed-loop interfaces: ① serverless standardized cloud GPU execution (**Modal**, eliminating local hardware/driver drift); ② the high-throughput multi-turn test-time inference engine **`Caesar`**; ③ the end-to-end **RLVR pipeline `kernelbench-tinker`** integrating Thinking Machines Lab's Tinker; and ④ adapters for evolutionary search (**OpenEvolve**) and multi-agent container orchestration (**Harbor**). To explore external knowledge injection, the prompt constructor (`prompt_constructor_toml.py`) modularly composes three context blocks: (1) a minimal vector-`add` 1-shot format template; (2) three hardware optimization few-shot exemplars (fused GeLU, tiled Matmul, and minimal FlashAttention shared-memory management); and (3) target GPU microarchitecture specs (bandwidth, TFLOPS, SM/warp counts).

## Comprehensive Experimental Setup, Main Results & Empirical Patterns

### 1. Primary Experimental Setup & Core Metric

- **Hardware & software stack**: Bare-metal NVIDIA L40S (48 GB HBM, 300 W, Ada Lovelace), Python 3.10, PyTorch 2.5.0+cu124, CUDA 12.4, FP32 primary evaluation; cross-hardware generalization additionally evaluated on bare-metal H100 plus serverless L40S / A100 / L4 / T4 / A10G.
- **Core metric $\text{fast}_p$**: Fraction of tasks that are functionally correct *and* achieve speedup strictly greater than threshold $p$ over the baseline:
  $$\text{fast}_p = \frac{1}{N}\sum_{i=1}^{N} \mathbb{1}\left(\text{correct}_i \land \{\text{speedup}_i > p\}\right)$$
  Here $\text{fast}_0$ reduces to pure functional correctness and $\text{fast}_1$ measures being both correct and faster than baseline; raising $p$ smoothly lifts the difficulty ceiling without replacing the task suite.

### 2. One-Shot Greedy Baselines (NVIDIA L40S, PyTorch Eager vs. `torch.compile default`)

| Model | L1 (vs. Eager) | L2 (vs. Eager) | L3 (vs. Eager) | L1 (vs. `compile`) | L2 (vs. `compile`) | L3 (vs. `compile`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **DeepSeek-R1** | **12%** | **36%** | 2% | **38%** | **37%** | 2% |
| **OpenAI o1** | 10% | 24% | **12%** | 28% | 19% | **4%** |
| **Claude 3.5 Sonnet** | 10% | 7% | 2% | 29% | 2% | 2% |
| **DeepSeek-V3** | 6% | 4% | 8% | 20% | 2% | 2% |
| **GPT-4o** | 4% | 5% | 0% | 18% | 4% | 4% |
| **Llama 3.1-405B Inst.** | 3% | 0% | 2% | 16% | 0% | 0% |
| **Llama 3.1-70B Inst.** | 3% | 0% | 0% | 11% | 0% | 0% |

Key takeaways: (1) **All models fail out of the box**—even top reasoning models o1 and R1 average **<20%** match against PyTorch Eager, with median speedup of correct kernels still below 1× on both L1 and L3; (2) **reasoning models mainly slash compile/runtime errors** (total error rate <55% vs. >70% for non-reasoning models), while all models struggle equally with **numerical correctness**; (3) **parameter scale alone does not rescue kernel writing**, as Llama 3.1-405B performs virtually identically to 70B; (4) **anomalous L1 inflation vs. `torch.compile`**: because `torch.compile` incurs reproducible *runtime* dispatch overhead on small operators (distinct from compile time), it runs slower than Eager on L1 (inflating R1's L1 score to 38%, and even 42% against `cudagraphs`/`max-autotune`), whereas on L2 fusion `max-autotune`/`reduce-overhead` raises the bar sharply (dropping R1 from 37% to 29%/28% and o1 from 19% to 8%).

### 3. Test-Time Scaling: Repeated Sampling vs. Multi-Turn Feedback Iteration (Budget = 10 Calls, Table 1 & Table 8)

| Test-Time Method (Budget = 10) | L1 ($\text{fast}_1$ / $\text{fast}_0$) | L2 ($\text{fast}_1$ / $\text{fast}_0$) | L3 ($\text{fast}_1$ / $\text{fast}_0$) |
| :--- | :---: | :---: | :---: |
| **DeepSeek-R1** — Single Attempt | 12% / 67% | 36% / 62% | 2% / 8% |
| **DeepSeek-R1** — Iter. w/ $G$ | 18% / 72% | 44% / 67% | 4% / 14% |
| **DeepSeek-R1** — Iter. w/ $G+E$ | 41% / **95%** | 62% / 85% | 12% / **50%** |
| **DeepSeek-R1** — Iter. w/ $G+E+P$ | **43%** / **95%** | **72%** / **92%** | **18%** / 42% |
| **DeepSeek-V3** — Single / Repeat@10 | 6% / 11% | 4% / **14%** | 8% / 14% |
| **DeepSeek-V3** — Iter. w/ $G+E$ / $G+E+P$ | 13% / **19%** (50%) | 5% / 6% (9%) | **22%** / 14% (44%) |
| **Llama 3.1-70B** — Single / Repeat@10 | 3% / 5% | 0% / 3% | 0% / 1% |
| **Llama 3.1-70B** — Iter. w/ $G+E$ / $G+E+P$ | 5% / 7% (36%) | **5%** / 4% (7%) | **8%** / 2% (8%) |

*Note: Parentheses show $\text{fast}_0$ correctness under `G+E+P`; DeepSeek-R1's API did not expose temperature controls, so Repeated Sampling was not run for R1.*

- **Iterative feedback decisively beats blind resampling, conditional on base capability**: At matched budget (10 calls), iterative refinement wins 5 of 6 (model × level) settings; armed with execution errors $E$ and profiler hotspots $P$, R1 climbs to **43% / 72% / 18%** $\text{fast}_1$ and **92%–95%** L1/L2 correctness ($\text{fast}_0$). Yet for weaker bases (Llama 3.1-70B and DeepSeek-V3 on L2), profiler dumps can actually distract optimization and underperform repeated sampling (DeepSeek-V3 reaches 37% on L2 at $k=100$).
- **Zero-probability dead zones in repeated sampling**: When a model's base probability on an operator class is near zero, brute-force sampling fails completely—DeepSeek-V3 solves **0 of 34 Level 1 convolution variants** even at $k=100$ samples.
- **Trajectory anatomy (Appendix D.4)**: On L1 Problem 63 (2D convolution), R1 using $G+E+P$ recovered from 4 compilation failures across 10 turns to cut kernel runtime from **9.1 ms down to 1.13 ms (8× self-iteration speedup**, spontaneously introducing output-channel threadblock parallelism, shared memory, and `__ldg` read-only texture-cache loads). Yet on L1 Problem 54 (3D convolution), R1 **compiled cleanly 10/10 turns while failing numerical checks 10/10 turns**—revealing that **coarse numerical mismatch feedback is far less actionable than compiler diagnostics, making pure numerical bugs hard to self-heal**.

### 4. Hardware Context Injection, Cross-GPU Generalization & Emergent Optimizations

- **Few-shot hardware exemplars trigger an "aggressive exploration vs. correctness trade-off" (Table 9–11)**: Injecting 3 exemplars (fused GeLU, tiled Matmul, FlashAttention) lengthened o1's code by **25%** on average, inspired tiling on **77%** of L1 GEMMs, and beat PyTorch Eager on 11 L2 tasks using shared-memory I/O—yet surging compile/runtime failures crashed o1's overall $\text{fast}_0$ from 55%/56%/56% down to 39%/39%/22%, dragging $\text{fast}_1$ down as well (10%/24%/12% → 6%/16%/8%).
- **Hardware spec injection & the Tensor Core wall (Table 12–14)**: Evaluating the same one-shot kernels across GPUs shifts R1's L2 $\text{fast}_1$ from **36%** on L40S to **42%** on H100 and **47%** on A10G, showing poor cross-hardware portability. Injecting H100 specs prompted R1 to attempt Tensor Core `wmma` intrinsics on ~**50%** of L1 matmuls, yet nearly all failed compilation—**across every experiment in the entire paper, zero correct kernels successfully leveraged Tensor Cores**.
- **Genuine emergent speedup highlights**: Sparse/diagonal matmul `torch.diag(A) @ B` skipping zeros via row scaling achieved **13×** speedup; fused GELU **2.9×**; shared-memory cosine similarity **2.8×**; 4-op fusion (Matmul+Div+Sum+Scale) **2.6×** (~3× for Claude 3.5 Sonnet in the blog); shared-memory Triplet Margin Loss **2.0×**; fused Softsign **1.3×**.

### 5. Core Limitations & Evolutionary Boundaries

1. **Moving software baselines & lack of physical ceiling anchors**: Comparing solely against PyTorch Eager cannot distinguish "inefficient reference baseline (e.g., explicitly materializing an $N\times N$ dense matrix for diagonal matmul)" from "approaching GPU physical limits"—directly motivating [`SOL-ExecBench`](./sol-execbench.md)'s hardware Speed-of-Light metric and the repo's `simple-torchroofline` tool.
2. **Workload modernity & granularity imbalance**: v0 defaults to FP32 forward passes only (omitting backward passes, modern FP8/FP4, and multi-GPU collectives); Level 3 leans on older architectures (AlexNet/VGG/MiniGPT); Level 1 lumps trivial elementwise activations together with brutal 3D convolutions, masking huge per-subclass variance (later refactored into 14 classes by [`MultiKernelBench`](./multikernelbench.md)).
3. **Weak anti-cheating & cache isolation in v0**: The initial paper release lacked L2 cache flushing and defenses against async streams, cache reuse, input mutation, and precision downgrades—inviting rampant reward hacking under RL until the repo added `clear_l2_cache`, `kernel_static_checker.py`, and adversarial unit tests.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Stale Static Answers with "Executable Oracles + Parameterized Input Builders"

- **Source anchor**: Facing open-ended optimization where the optimal kernel shifts across hardware, shapes, and precisions, `KernelBench` omits static ground-truth kernels and uses a clean self-contained PyTorch `Model` + `get_inputs()`/`get_init_inputs()` as the single semantic oracle—enabling effortless portability across 6 NVIDIA GPU generations and AMD ROCm.
- **Actionable implementation**: When AutoBench constructs benchmarks for performance optimization, compiler rewrites, SQL/query tuning, scientific computing acceleration, or cost-efficient agent workflows, default to an **Executable Reference Spec**: strip external dependencies and nondeterminism (dropout, unfixed seeds), make input constructors fully explicit, and handle long-term difficulty scaling by sliding the threshold $p$ ($\text{fast}_p$) so a single task bank stays unsaturated for years.
- **Boundaries & pitfalls**: Executable oracles assume the reference implementation contains no absurd algorithmic waste; a naive `torch.diag(A) @ B` allocating an $O(N^2)$ dense matrix manufactures a misleading 13× speedup. Always run a sanity audit and physical-limit check on reference implementations before admitting tasks.

### 2. Gate All Synthesized Optimization Tasks Behind "Runtime-Scale Calibration + Mathematical-Degeneracy Cleaning"

- **Source anchor**: `KernelBench v0.1`'s evolution is a free textbook for benchmark builders—v0's script-sampled main-loop + 2–5 epilogue synthesis accidentally produced microsecond tasks (0.013 ms on H100) swamped by launch overhead (Tri Dao audit) and 43 mathematically degenerate tasks (outputs inside tolerance noise, cancelling ops like global mean → Softmax, or stateful hidden-state leaks found by METR).
- **Actionable implementation**: Whenever scripts or LLMs synthesize compute, code, or simulation tasks in bulk, enforce two automated admission health checks before release:
  1. *Runtime/Resource Sweet-Spot Calibration*: Benchmark every reference task on target hardware, scaling up or dropping sub-millisecond tasks (where launch/IPC/cold-start overhead swamps signal) and trimming runaway tasks so the entire suite sits in a high-SNR sweet-spot window (e.g., 1–15 ms on H100);
  2. *Output Dynamic Range & Sensitivity Audit*: Execute reference code across multiple seeds and multiple input distributions (mirroring `torch.rand_mix`'s bounded, heavy-tailed, and strictly positive distributions), rejecting tasks whose output norms fall near tolerance noise, whose cross-seed variance collapses to zero, whose outputs degenerate to constants, or whose repeated identical calls drift (hidden-state leakage).
- **Boundaries & pitfalls**: Follow v0.1's conservative rule (*"keep legitimate edge usages, purge only true pathologies"*) so filtering does not accidentally delete valid sparse outputs in classification or legitimate reduction operators.

### 3. Build a Decoupled "Generate / Compile / Exclusive-Execute" FSM Runtime as the Foundation for Scale & RL

- **Source anchor**: `KernelBench` Appendix H proves that interleaving LLM generation, CPU `nvcc` compilation, and GPU timing synchronously leaves expensive GPUs sitting idle waiting on compilers; its per-task CPU worker FSM + parallel CPU pre-compilation cache + semaphore-arbitrated exclusive GPU execution + crash-isolation respawner cleanly powers batch evals, `Caesar` multi-turn scaling, and `kernelbench-tinker` RLVR alike.
- **Actionable implementation**: Any AutoBench pipeline involving heavy compilation, simulation, or exclusive hardware measurement (GPUs, FPGAs, isolated timing CPUs) should enforce **three-stage decoupling** from day one: (1) run generation and build/compilation asynchronously on GPU-free CPU worker pools cached by code hash; (2) gate exclusive measurement hardware via centralized semaphore/lease arbitration; and (3) execute all untrusted candidate code inside killable, respawnable subprocesses or serverless containers (e.g., Modal) to contain segfaults, illegal memory accesses, and deadlocks.
- **Boundaries & pitfalls**: Pre-compilation cache keys must include **target hardware microarchitecture (`gpu_arch`), CUDA/compiler version, and build flags**—otherwise binaries compiled for L40S silently break or degrade if replayed on H100.

### 4. Pair "Diagnostic-Grade Feedback" with an "Exploration-Verification Ratchet" in Multi-Turn Closed Loops

- **Source anchor**: `KernelBench` uncovers two deep closed-loop dynamics: ① execution errors + profiler breakdowns ($G+E+P$) propel R1 on L2 from 36% to 72%, yet once compilation succeeds, coarse `Output mismatch` cannot repair numerical bugs (L1 Problem 54 failing 10/10 turns); ② few-shot hardware exemplars sparked 77% tiling attempts yet hurt one-shot scores via elevated compile failures.
- **Actionable implementation**: When designing feedback-driven agent environments (for data synthesis, reference-solution search, or test-time scaling), implement two paired upgrades: (1) **upgrade numerical/logical error granularity**—go beyond `False` or scalar `max_diff` to expose spatial error patterns (worst-error indices/boundaries/channels, NaN/Inf presence, which input distribution failed) alongside hardware bottleneck summaries (e.g., NCU compute vs. memory ratios); and (2) **separate bold exploration from a deterministic best-solution ratchet**—encourage high-temperature or few-shot architectural rewrites while letting an outer deterministic verifier retain strictly the best verified ("correct and faster") state so one aggressive misstep never erases prior gains.
- **Boundaries & pitfalls**: Returns from rich feedback hinge on the base model's diagnostic capacity (Llama 3.1-70B and DeepSeek-V3 on L2 degraded when fed raw profiler traces); summarize top-$K$ hotspots cleanly rather than dumping tens of thousands of raw profiler lines into context.

## References & Provenance

- Primary Paper (ICML 2025): [KernelBench: Can LLMs Write Efficient GPU Kernels? (arXiv:2502.10517)](https://arxiv.org/abs/2502.10517)
- Official Open-Source Repository: [ScalingIntelligence/KernelBench](https://github.com/ScalingIntelligence/KernelBench) (verified `README.md`, `EVAL.md`, `src/kernelbench/eval.py`, `src/kernelbench/timing.py`, `src/kernelbench/kernel_static_checker.py`, `src/kernelbench/unit_tests/test_eval_adversarial.py`)
- Official Dataset & Technical Blogs: [HuggingFace Dataset](https://huggingface.co/datasets/ScalingIntelligence/KernelBench) · [Launch Blog](https://scalingintelligence.stanford.edu/blogs/kernelbench/) · [v0.1 Release & Quality-Governance Blog](https://scalingintelligence.stanford.edu/blogs/kernelbenchv01/)
- Related Sibling Notes: [`SOL-ExecBench`](./sol-execbench.md) (hardware Speed-of-Light anchoring) · [`MultiKernelBench`](./multikernelbench.md) (14-class fine-grained operator taxonomy)
- Original Collection Entry: [`Material-Collection/09-infra-benchmark.md`](../../Material-Collection/09-infra-benchmark.md) (Entry 1)
- Verification Scope: Directly fetched and audited the full arXiv HTML paper (main text plus Appendices B–H, all main tables and ablations), launch blog, v0.1 blog, and core main-branch GitHub source files; all experimental metrics, pre/post calibration timings, and code details are verified firsthand.
