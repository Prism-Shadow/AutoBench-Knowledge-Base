---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (Nanjing University; Zhejiang University)
tags:
- Difficulty & Anti-Saturation
- Sandbox & Runtime
category: 09-infra-benchmark
one_liner: Heterogeneous kernel benchmark with 14 operator categories and a pluggable backend architecture exposing 6x inter-category difficulty variance.
links:
  paper: https://arxiv.org/abs/2507.17773
  code: https://github.com/wzzll123/MultiKernelBench
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

**English** | [中文](./multikernelbench.zh.md)

> **Executive Summary**: `MultiKernelBench` (arXiv:2507.17773, Nanjing University & Zhejiang University) directly addresses three major flaws of earlier kernel-generation benchmarks (such as [KernelBench](./kernelbench.md) and [TritonBench](./tritonbench.md)): deep lock-in to the NVIDIA GPU ecosystem, overly coarse difficulty bucketing, and an imbalanced operator taxonomy. Systematically auditing PyTorch's native ATen operator library, the authors restructure and expand 250 base tasks into **285 tasks spanning 14 fine-grained functional categories**, evaluating **NVIDIA GPU (CUDA)**, **Huawei Ascend NPU (AscendC)**, and **Google TPU (Pallas)** in a unified framework (855 platform × task points in the paper). A minimalist **pluggable backend abstraction (`@register_backend`)** has since allowed the open-source repository to expand smoothly to 10 backends (adding Triton, Intel SYCL, Moore Threads MUSA, TileLang-Ascend, AscendC direct-launch `<<<>>>`, Triton-Ascend, and Catlass), alongside 15 Attention (MQA/GQA) tasks and AST-based anti-cheating detection. Empirical evaluation across 7 mainstream LLMs (32B–685B) reveals **over 6× difficulty variance across operator categories within the same coarse tier** (Activation 88.9% vs. Convolution 13.7% on CUDA), near-total collapse on low-resource heterogeneous accelerators (AscendC / Pallas) under a generic `add` example, **+100% to +380% relative Pass@1 surges** under **Category-Aware One-Shot** prompting, and a clear finding that higher-abstraction compiler-driven DSLs (Pallas) are markedly easier for LLMs to leverage than explicit low-level scheduling languages (AscendC).

## 1. Motivation & Critique of Prior Benchmarks: From NVIDIA Lock-In to Heterogeneous Hardware Reality

Modern deep-learning infrastructure has long entered the multi-accelerator heterogeneous era, where hardware microarchitectures and programming paradigms diverge sharply:
- **NVIDIA GPU (CUDA)**: Thousands of parallel ALUs paired with dedicated Tensor Cores; developers explicitly manage the Grid/Block thread hierarchy and global/shared/local three-level memory.
- **Huawei Ascend NPU (AscendC)**: The DaVinci heterogeneous architecture integrates three distinct compute units—**Scalar (control logic), Vector (element-wise operations), and Cube (matrix multiplication)**—requiring explicit APIs for SIMD tiling, memory-transfer queues, and cross-unit synchronization.
- **Google TPU (Pallas)**: A physical **Systolic Array** directly interconnects multiply-accumulate units to cut intermediate memory traffic, but is ill-suited for branching and scalar operations; built on JAX, Pallas exposes Python-level kernel syntax (`pallas_call`) and offloads low-level scheduling to the compiler.

Against this backdrop, the authors level three sharp diagnostic critiques against prior kernel benchmarks:
1. **Single-vendor hardcoded lock-in**: [KernelBench](./kernelbench.md) and [TritonBench](./tritonbench.md) hardcode compilation, device orchestration, execution, and timing into NVIDIA CUDA, unable to measure true cross-accelerator generalization on Ascend NPUs or Google TPUs without costly rewrites.
2. **Coarse-grained bucketing masks extreme capability variance**: KernelBench partitions tasks into only 3 coarse difficulty tiers, creating severe blind spots—DeepSeek-V3 scores **0%** CUDA correctness on Level 1 `Convolution` yet exceeds **80%** on Level 1 `Activation`, meaning aggregate Level 1 scores completely bury operator-level failures.
3. **Incomplete & skewed operator taxonomy**: Existing suites omit critical production operator families including Optimizer, Broadcast, and Resize, and include only 2 Index tasks.

## 2. Four-Step Systematic Task Construction & the 14-Category, 285-Task Taxonomy

To build an operator suite with crisp functional semantics, broad coverage, and minimal bias, the authors execute a disciplined **four-step classification and gap-filling pipeline** (Section 3.3):
1. **Semantic reclassification of existing tasks**: Strip coarse difficulty tags from KernelBench's 250 tasks and reclassify them by computational pattern (e.g., reduction, matrix multiplication) and functional role in deep-learning pipelines (e.g., activation, normalization).
2. **Gap audit against the authoritative native library**: Systematically inspect **PyTorch's native ATen CUDA kernel codebase** (`aten/src/ATen/native/cuda`), collecting operators unmapped to existing categories as new-category candidates.
3. **Expert-consensus boundary refinement**: **Three engineers, each with 3 years of kernel development experience**, iteratively refine category definitions for mutual exclusivity and completeness.
4. **Low-value / sparse category pruning**: By consensus of all three engineers, overly trivial categories with negligible performance-benchmarking value (e.g., pure Comparison operators) are pruned. All newly added reference implementations are sourced from the native library and verified via manual review, compilation, and execution.

The paper edition converges to **14 functional categories and 285 distinct operator tasks** (adding **10 Broadcast, 10 Resize, and 5 Optimizer tasks**, and expanding **Index from 2 to 12 tasks** relative to KernelBench):

| Category | Representative Operator | Tasks | Provenance | Category | Representative Operator | Tasks | Provenance |
|---|---|---:|---|---|---|---:|---|
| **Fusion** | `fused_matmul_bias` | 100 | Reclassified | **Broadcast** | `bias_add` | 10 | **New Category** |
| **Full Architecture** | `resnet18` | 50 | Reclassified | **Resize** | `bilinear_resize` | 10 | **New Category** |
| **Convolution** | `conv2d` | 34 | Reclassified | **Normalization** | `batchnorm`, `layernorm` | 8 | Reclassified |
| **Matrix Multiply** | `sgemm`, `bmm` | 17 | Reclassified | **Loss** | `cross_entropy`, `mse` | 7 | Reclassified |
| **Activation** | `relu`, `gelu` | 15 | Reclassified | **Math** | `multiply` | 6 | Reclassified |
| **Index** | `gather`, `scatter_update` | 12 | **Expanded 2 → 12** | **Pooling** | `maxpool2d`, `avgpool2d` | 6 | Reclassified |
| **Optimizer** | `adam_update`, `sgd_momentum` | 5 | **New Category** | **Reduce** | `reduce_sum`, `reduce_max` | 5 | Reclassified |

> **Ongoing Repository Evolution (Verified from GitHub Source)**: Beyond the paper's 285 tasks and 3 platforms, the official repo evolved actively throughout 2025–2026: (1) added a 15th category of **15 Attention tasks (including MQA and GQA)** in Oct 2025; (2) expanded `backends/` to **10 backend implementations** (CUDA, Triton, Moore Threads MUSA GPU, AscendC, AscendC direct-launch `<<<>>>`, TileLang-Ascend, Triton-Ascend, Catlass, Pallas TPU, and Intel SYCL); and (3) merged a Python AST anti-cheating module `utils/cheating_detection.py` and single-task runner `eval_single_runner.py` in May 2026.

## 3. Pluggable Backend Abstraction & Multi-Language Compilation/Execution Contracts

### 3.1 Unified Registry & Six-Method Backend Interface (`backends/backend_registry.py`)

MultiKernelBench's highest-leverage engineering asset is cleanly decoupling hardware devices, compilers, correctness verification, and timing from the core orchestrator via a unified `Backend` base class and decorator registry (`@register_backend(<name>)`):

```text
  [dataset.py: 285+ Reference PyTorch Modules + Input Tensor Generators]
                         │
                         ▼  prompt_generators/ (@register_prompt)
  [Unified Cross-Platform Prompt: Platform Role + One-Shot (add / category) + Target Module]
                         │
                         ▼  generate_and_write.py (LLM Generation)
  [Multi-Language Output Contract Adaptation]
   ├─ CUDA / Triton / MUSA / SYCL / Pallas: Self-contained Python script (cpp_extension / pallas_call)
   └─ AscendC: Multi-component structured output (host + tiling + device + PyTorch wrapper)
                         │
                         ▼  evaluation.py / eval_single_runner.py (Dynamic Backend Dispatch)
  ┌────────────────────────────────────────────────────────────────────────────┐
  │ Backend Plugin Interface (@register_backend) — Triton added in <20 LOC     │
  │  1. get_device() / get_hardware_name()   Device init & hardware metadata   │
  │  2. compile(generated_code, op)          Dynamic exec or glue-project build│
  │  3. correctness_execution(ref_src)       5 random input sets (1e-2 tol)    │
  │  4. time_execution(eval_target)          HW sync events / profiler (100x)  │
  │  5. detect_cheating(generated_code)      Optional AST anti-cheat hook      │
  │  6. cleanup()                            Device memory & temp-build purge  │
  └────────────────────────────────────────────────────────────────────────────┘
```

This abstraction solves two cross-platform engineering challenges at once:
- **Multi-language build contract adaptation**: CUDA and Pallas emit self-contained Python scripts (invoking `nvcc` via PyTorch `cpp_extension` or JAX `pallas_call`), compiled and loaded dynamically via Python `exec` after code-block extraction (with CUDA enabling device-side assertions for diagnostics). Traditional AscendC lacks native Python JIT binding, so the framework defines a multi-component structured output contract (host, tiling, device, PyTorch wrapper), automatically assembled into `ascend_op_projects` and compiled by glue script `utils/ascend_compile_pipeline.py` (later joined by `ascendc_direct_launch` supporting `<<<>>>` direct kernel launches).
- **Near-zero onboarding cost**: Adding a new accelerator or kernel DSL requires zero edits to the core harness—the authors demonstrate integrating Triton in **under 20 lines of code**, and external contributors independently added Intel SYCL via the same interface.

### 3.2 Category-Aware One-Shot Prompting Strategy

To counter extreme pre-training data scarcity on low-resource platforms (AscendC / Pallas), the default prompt supplies a generic vector `add` one-shot example—sufficient to convey output formatting, yet incapable of illustrating category-specific hardware paradigms (e.g., on Huawei Ascend NPUs, element-wise ops run on the Vector unit whereas matrix multiplication must invoke the Cube unit with an entirely different tiling structure). The authors therefore introduce **Category-Aware One-Shot (`selected_shot`)**: curating one concise, authoritative same-category example from official platform docs and open repositories for each of **5 categories—Activation, Loss, Matrix Multiply, Normalization, and Reduce**—replacing `add` to inject domain compute patterns at zero training cost.

## 4. Comprehensive Experimental Results, Three-Platform Error Dissection & Category-Aware Prompting

### 4.1 Hardware & Model Evaluation Matrix

The paper benchmarks **7 representative LLMs (32B–685B, spanning reasoning and non-reasoning models)** across three real heterogeneous accelerators:
- **Hardware matrix**: NVIDIA L20 GPU (Ada Lovelace, 59.35 FP16 TFLOPS, 48 GB HBM), Huawei Ascend 910B2 NPU (DaVinci architecture, 400 FP16 TFLOPS, 64 GB HBM), and Google TPU v2-8 (180 FP16 TFLOPS, 64 GB HBM).
- **Evaluation protocol**: Three tiered metrics—`Compilation@k`, `Pass@k` (5 random input groups, $atol = rtol = 10^{-2}$), and `SpeedUp_1@k` ($\ge 1\times$ speedup over per-platform **PyTorch Eager**, excluding TorchDynamo due to cross-platform inconsistency; code defaults to `num_warmup=3, num_perf_trials=100`). Evaluated under greedy decoding ($k=1, T=0$) and stochastic sampling ($k=5, T=0.2, p=0.95$; reasoning models tested only at $k=1$ due to inference cost).

### 4.2 RQ1 Cross-Platform Main Results & Three-Platform Error Taxonomy (Table 4)

| Model (Default `add` One-Shot) | CUDA Comp@1 / Pass@1 / $SU_1@1$ | AscendC Comp@1 / Pass@1 / $SU_1@1$ | Pallas Comp@1 / Pass@1 / $SU_1@1$ | Greedy Total Pass (/855) | Sampling $N=5$ Total Pass (/855) |
|---|---:|---:|---:|---:|---:|
| **Claude-Sonnet-4** | 92.3 / 47.0 / 20.4 | 5.3 / 2.1 / 0.4 | **99.6** / **8.4** / **7.7** | **164** | **200** (CUDA 55.8 / Asc 3.9 / Pal 10.5) |
| **DeepSeek-R1-0528** (Reasoning) | 75.4 / **52.6** / **26.0** | 1.4 / 1.4 / 0.0 | 81.4 / 2.8 / 1.4 | 162 | – |
| **Qwen3-235B (think)** (Reasoning) | 79.3 / 44.2 / 19.3 | 0.7 / 0.7 / 0.0 | 93.0 / 7.4 / 7.0 | 149 | – |
| **GPT-4o** | **97.5** / 23.2 / 5.3 | 2.5 / 1.8 / 0.4 | 97.2 / 6.3 / 2.8 | 89 | 126 (CUDA 32.3 / Asc 2.1 / Pal 9.8) |
| **DeepSeek-V3-0324** | 74.7 / 21.4 / 6.3 | **10.2** / **2.5** / **1.1** | 70.9 / 4.6 / 4.2 | 81 | 125 (CUDA 35.1 / Asc 2.8 / Pal 6.0) |
| **Qwen3-235B** (Non-Thinking) | 66.3 / 22.5 / 5.3 | 0.7 / 0.7 / 0.4 | 89.8 / 3.9 / 1.8 | 77 | 149 (CUDA 43.9 / Asc 2.1 / Pal 6.3) |
| **Qwen2.5-Coder-32B** | 66.0 / 15.8 / 3.5 | 2.8 / 1.8 / 0.7 | 94.7 / 4.6 / 3.2 | 63 | 113 (CUDA 31.9 / Asc 2.5 / Pal 5.3) |

Key empirical findings:
1. **High anti-saturation headroom & acute platform dependence**: Even the strongest model, `Claude-Sonnet-4`, passes only **164 / 855 (19.2%)** greedily and **200 / 855 (23.4%)** at $N=5$. All models struggle severely on low-resource AscendC (top Pass@1 just 2.5%) and Pallas (top Pass@1 just 8.4%), directly mirroring pre-training corpus coverage gaps.
2. **Reasoning models exhibit stark "high-resource lead, low-resource collapse"**: `DeepSeek-R1-0528` achieves the highest CUDA Pass@1 (**52.6%**) and $SU_1@1$ (**26.0%**), yet collapses on AscendC (1.4% / 0.0%) and finishes dead last on Pallas (2.8% / 1.4%)—which the authors attribute to higher hallucination tendencies amplified when low-resource API knowledge is absent. At matched parameter scale, `Qwen3-235B (think)` (149 passes) strongly outperforms non-thinking mode (77 passes), confirming positive scaling from both test-time reasoning and model size (vs. 32B trailing at 63).
3. **Distinct error profiles across the three platforms**:
   - **CUDA (syntax mastered, semantics bottlenecked)**: Compilation rates are high (GPT-4o 97.5%), yet among compiled failures **53.0%** are output numerical mismatches, **16.1%** shape mismatches, and **15.9%** CUDA runtime errors.
   - **AscendC (compile-time avalanche)**: Peak Comp@1 is just 10.2% (DeepSeek-V3), and **74.8%** of compilation failures contain `"no member named"` (e.g., hallucinating a non-existent `AscendC::Softmax`), revealing blindness to SIMD, memory-queue, and tiling APIs.
   - **Pallas (high-compile mirage shifting failures to runtime)**: Because Pallas uses Python syntax, Comp@1 reaches **99.6% (100% under sampling)**, yet runtime frequently explodes with **`Unexpected Keyword Argument` (22.4%, API argument hallucinations)** and **TPU lowering scalar rejections (`"only blocks of rank >= 1"`, 5%)**.

### 4.3 RQ2 6× Inter-Category Difficulty Variance & Three Speedup Mechanisms (Tables 5–7)

- **Extreme variance hidden inside old coarse tiers**: Top-3 CUDA mean Pass@1 soars on **Activation (88.9%)**, **Reduce (86.7%)**, and **Broadcast (83.3%)**, yet drops to **13.7% on Convolution** (Claude-Sonnet-4 compiles 100% of Convolution tasks yet scores **0.0%** Pass@1!), **21.3% on Full Architecture**, and **38.9% on Pooling**. On AscendC and Pallas, beyond Activation (35.6% / 62.2%) and Broadcast (6.7% / 36.7%), categories strong on CUDA such as **Reduce and Matrix Multiply hit 0.0% across every model**.
- **Three sources of observed speedup**: (1) **Ultra-light activation kernels (~2 µs)**: potentially attributable to timing noise or trimming framework dispatch overhead; (2) **Exploiting data-structure sparsity**: e.g., skipping zero elements automatically in Diagonal MatMul; (3) **Implicit multi-operator fusion**: e.g., LLM-generated Pallas kernels automatically fusing the trailing 4 stages of `gemm + max + minus + mean + gelu`, cutting memory bandwidth and kernel launch overhead.

### 4.4 RQ3 Category-Aware One-Shot Gains & DSL-Level Leverage (Tables 8–9)

Replacing `add` with same-category official examples across 5 representative categories:
- **AscendC (Table 8)**: **GPT-4o** jumps **+380.0%** relative in compilation, **+160.0%** in Pass@1, and **+200.0%** in $SU_1@1$; **Claude-Sonnet-4** rises **+133.3%** in Pass@1 and **+300.0%** in $SU_1@1$; **Matrix Multiply** climbs from 0% across all models to **23.5%–35.3%** (though still 0% speedup). Yet **Normalization and Reduce stay at 0% for every model**—root-cause analysis pinpoints a **shape-generalization bottleneck**: the Reduce example operates on **2D tensors**, whereas test items contain **3D tensors**, and models blindly copy 2D indexing logic.
- **Pallas (Table 9)**: **All 5 categories surge across the board**, with Top-3 models jumping **+133.3% to +155.6%** relative in Pass@1 (`Qwen3-235B think` leaps **+80.0% absolute** on Reduce, +41.2% on MatMul, and +42.9% on Loss). Because Pallas is syntactically concise and delegates low-level hardware scheduling to the compiler, a single category exemplar unlocks broad cross-category generalization.

### 4.5 Limitations & Scope Boundaries

1. **Loose tolerances & pseudo-speedup risk on ultra-light ops**: $atol = rtol = 10^{-2}$ accommodates BF16/FP8 but is loose for catching subtle FP32 accuracy bugs; on ~2 µs activation kernels, the authors candidly flag measurement-noise pseudo-speedups.
2. **Static single-turn generation & Eager baseline ceiling**: The paper evaluates only $k=1/5$ single-shot generation without multi-turn compiler/runtime debugging feedback, and anchors speedup solely to PyTorch Eager rather than vendor graph compilers (CANN/XLA, `torch.compile`) or hardware Speed-of-Light bounds (SOL; cf. sibling note [SOL-ExecBench](./sol-execbench.md)).
3. **Manually curated, shape-unaware exemplars**: Category-aware prompting was validated on only 5 well-documented categories and does not yet retrieve exemplars automatically by operator plus tensor rank.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Four-Step Authoritative Task Construction: Reclassify → Native-Library Gap Audit → Expert Consensus → Low-Value Pruning
- **Anchored Mechanism**: Rather than inventing ad-hoc tasks or cloning KernelBench wholesale, MultiKernelBench audited PyTorch's native ATen CUDA library to fill missing categories (Broadcast, Resize, Optimizer), expand Index from 2 to 12, and prune trivial Comparison ops via three 3-year kernel engineers.
- **Engineering Practice**: When building any systems or infrastructure benchmark in AutoBench (database engines, compiler passes, collective communication primitives, robotics controllers), anchor on the domain's **authoritative production library or specification** (analogous to ATen), map existing tasks onto it as a coverage heatmap to spot missing high-frequency primitives and skewed tail classes, and prune low-signal trivialities.
- **Boundaries & Pitfalls**: Mechanical extraction from native libraries risks flooding the benchmark with near-duplicate variants or micro-ops—always apply Step 4 (impact pruning) and track input shapes, compute workloads, and execution times to avoid ~2 µs kernels dominated by framework overhead.

### 5.2 Pluggable Execution Sandboxes (`@register_backend`) as Cross-Environment Runtime Foundations
- **Anchored Mechanism**: Via a minimalist 6-method `Backend` base class and dynamic registry, MultiKernelBench decouples hardware initialization, compilation, verification, timing, anti-cheating, and cleanup from core orchestration—onboarding Triton in under 20 lines and enabling community expansion to 10 heterogeneous backends.
- **Engineering Practice**: In AutoBench's sandbox and runtime architecture, strictly separate **platform-agnostic task specs and semantic ground truth** from **target backend adapters**, designing upfront for both build paradigms: **self-contained single-file scripts** (CUDA/Python/Pallas) and **multi-file project-assembly pipelines** (AscendC host/tiling/device/wrapper glue).
- **Boundaries & Pitfalls**: Pluggable abstractions risk **uneven security, timing, and anti-cheating enforcement across backends** (source audit shows only 3 of 10 backends currently enable `detect_cheating`, and Pallas lacks hardware-event timers). Require backends to declare security/timing capabilities explicitly or enforce mandatory base-class contracts rather than silently defaulting hooks to `return False`.

### 5.3 Elevate Input Tensor Rank & Shape to an Explicit Task and Difficulty Axis
- **Anchored Mechanism**: RQ3 exposes a high-signal construction insight—in AscendC Reduce, merely supplying a **2D tensor** exemplar when test inputs contain **3D tensors** drove all three top models to 0% Pass@1. In tensor and systems programming, **dimensionality, boundary alignment, and irregular shapes** constitute a difficulty dimension independent of operator name.
- **Engineering Practice**: Build kernel, numerical, and data-structure benchmarks over a 2D generation matrix of **functional semantics × input dimensionality/scale/boundary morphology (non-powers-of-two, higher ranks, long-tail batches, sparse layouts)**—especially on emerging accelerators or low-resource DSLs—so models cannot pass by templating fixed 2D indexing.
- **Boundaries & Pitfalls**: Extreme tensor ranks or sizes can overflow on-chip SRAM/UB buffers (requiring completely different multi-level tiling) or violate hardware constraints (e.g., TPU Pallas forbids 0-D scalars `rank < 1`); always verify reference implementations compile and run cleanly across every target backend before admitting a shape configuration.

### 5.4 Mid-to-High-Level Compiler-Driven DSLs Amplify Agent & Closed-Loop Optimization Leverage
- **Anchored Mechanism**: Under identical category-aware one-shot guidance, low-level explicit-scheduling AscendC still left two categories at 0%, whereas compiler-backed Pallas surged across all 5 categories (+133% to +156%, +80% absolute on Reduce) and naturally unlocked multi-op fusion speedups.
- **Engineering Practice**: When designing action spaces and target interfaces for Auto-Research or AI-Infra self-evolving agent loops, avoid exposing raw low-level memory queues and manual synchronization first; prioritize **constrained, semantically compact mid-to-high-level DSLs or structured IRs (Pallas, Triton, TileLang)** so LLMs focus on algorithmic tiling, fusion, and sparsity while deterministic compilers handle low-level instruction emission.
- **Boundaries & Pitfalls**: Higher-level DSLs sharply raise the `Pass@k` floor yet may hit compiler expressiveness ceilings near hardware Speed-of-Light (SOL); frontier systems benchmarks should therefore preserve parallel tracks for both **low-level primitives (CUDA/AscendC)** and **high-level DSLs (Triton/Pallas/TileLang)** to map the full systems-programming spectrum.

### 5.5 Evolve from "Single-Shot Static Generation" to "Multi-Turn Diagnostic Feedback + Production Baselines"
- **Anchored Mechanism**: RQ1's error dissection reveals platform-specific diagnostic signals (CUDA numerical/shape deltas, AscendC compile-time API errors, Pallas runtime argument/rank failures), while the current paper stops at single-shot generation and PyTorch Eager baselines.
- **Engineering Practice**: Next-generation systems benchmarks should natively integrate: (1) **bounded multi-turn feedback loops** (capped at $T$ compiler/test/profiler turns, separating one-shot API memorization from autonomous error-driven debugging); and (2) **multi-tier performance anchors** (simultaneously logging PyTorch Eager, compiled/fused graphs like `torch.compile`/XLA/CANN, and hardware SOL limits to sustain an anti-saturation ladder).
- **Boundaries & Pitfalls**: Multi-turn runtime execution must isolate each candidate inside a fresh subprocess/container sandbox so illegal memory accesses (e.g., CUDA illegal memory access) or malicious code cannot poison the host harness or corrupt timing baselines.

## 6. References & Provenance

- Original Collection Entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Entry 3)
- Paper (arXiv:2507.17773; verified full text, Tables 1–9, and all error/speedup analyses): <https://arxiv.org/abs/2507.17773>
- Official Open-Source Repository (verified README, `config.py`, `backends/backend_registry.py`, all 10 `backends/*.py`, `utils/correctness.py`, `utils/performance.py`, `utils/evaluation_utils.py`, `utils/cheating_detection.py`, and `eval_single_runner.py`): <https://github.com/wzzll123/MultiKernelBench>
- Related Sibling Notes: [KernelBench](./kernelbench.md) · [TritonBench](./tritonbench.md) · [FlashInfer-Bench](./flashinfer-bench.md) · [SOL-ExecBench](./sol-execbench.md)
