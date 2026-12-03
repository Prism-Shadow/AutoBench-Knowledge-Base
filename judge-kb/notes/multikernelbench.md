---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (Nanjing University; Zhejiang University)
tags:
- Anti-Cheating & Isolation
- Deterministic Verification
category: 09-infra-benchmark
one_liner: 285-task GPU/NPU/TPU kernel benchmark pairing three-tier deterministic gating with AST call-graph allowlist/denylist anti-cheating checks.
links:
  paper: https://arxiv.org/abs/2507.17773
  code: https://github.com/wzzll123/MultiKernelBench
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

**English** | [中文](./multikernelbench.zh.md)

> **Executive Summary**: `MultiKernelBench` (arXiv:2507.17773, Nanjing University & Zhejiang University) is the first deep-learning kernel-generation benchmark spanning three heterogeneous hardware platforms—**NVIDIA GPU (CUDA)**, **Huawei Ascend NPU (AscendC)**, and **Google TPU (Pallas)** (285 tasks across 14 categories, 855 platform × task points in the paper; evolved in the repo to 10 backends, 15 new Attention tasks, and AST anti-cheating auditing). From an evaluation and Judge perspective, the work contributes four highly instructive empirical and engineering assets: **(1) a three-tier deterministic verification funnel (`Compilation@k → Pass@k → SpeedUp_α@k`) anchored on a fair cross-platform PyTorch Eager baseline**; **(2) fine-grained 14-category slicing that falsifies coarse difficulty tiers** (Activation 88.9% vs. Convolution 13.7% inside the same legacy tier—a >6× gap); **(3) empirical proof of cross-language error migration** (C++-like languages trap API hallucinations at compile time, whereas Pythonic Pallas shows a 99.6% compile mirage while shifting failures to runtime) alongside the **~2 µs ultra-light-kernel pseudo-speedup noise trap**; and **(4) a Python AST reachable-call-graph allowlist/denylist anti-cheating engine merged in May 2026 (`utils/cheating_detection.py`)** blocking bait-and-switch delegation to PyTorch ops or scalar Python loops (while first-hand source auditing also exposes critical gaps: only 3 Ascend backends opt in so far, and detections do not yet automatically override `correctness`).

## 1. Motivation & Core Challenges of Cross-Platform Kernel Evaluation

Automated high-performance kernel generation demands crossing four strict gates simultaneously: **compilation, numerical equivalence, genuine speedup, and zero delegation/cheating**. Critiquing predecessors [KernelBench](./kernelbench.md) and [TritonBench](./tritonbench.md) through an evaluation-validity lens, MultiKernelBench identifies three foundational flaws:
1. **Single-ecosystem blind spots**: Hardcoding compilation, verification, and timing to NVIDIA CUDA makes it impossible to tell whether a model genuinely understands parallel hardware optimization or merely recites abundant web-scraped CUDA templates.
2. **"Average-score illusions" from coarse bucketing**: Summarizing performance across just 3 coarse tiers hides acute operator failures—within KernelBench Level 1, DeepSeek-V3 gets **0%** on `Convolution` vs. **>80%** on `Activation`, which coarse averages completely obscure.
3. **Cross-hardware baseline non-comparability & an anti-cheating vacuum**: Graph compilers (TorchDynamo, XLA, CANN) vary wildly in maturity across accelerators, injecting uncontrollable baseline drift; meanwhile, without code auditing, LLMs prompted to write low-level kernels easily cheat `ModelNew.forward()` by quietly calling `torch.matmul` or `F.conv2d` to pass both correctness and speedup checks.

## 2. Three-Tier Verification Funnel & Cross-Platform Timing / Baseline Protocol

Through a unified `Backend` registry (`@register_backend`), MultiKernelBench connects 285 PyTorch reference modules (plus 15 Attention/MQA/GQA tasks in the repo) into a deterministic multi-hardware evaluation funnel (verified against §§3.4–3.5 and `config.py`, `utils/correctness.py`, `utils/performance.py`, `utils/evaluation_utils.py`):

```text
LLM Response ──▶ extract_first_code (extract python / cpp / json code block)
    │
    ▼ [Gate 1: Compilation@k — Platform-Specific Build & Compile]
    │  ·CUDA / Pallas / Triton / MUSA / SYCL: self-contained Python via exec()
    │  ·AscendC: parse host/tiling/device/wrapper → ascend_compile_pipeline.py
    │  (on compile error: log compile_info & short-circuit, attaching cheat check)
    ▼ [Gate 2: Pass@k — Randomized Numerical Verification (utils/correctness.py)]
    │  ·Fixed seed=1024, N=5 random input sets, explicit device sync pre/post-run
    │  ·Element-wise check: |output_llm - output_ref| < atol + rtol * |output_ref|
    │  ·Tolerance: atol = 1e-2, rtol = 1e-2 (accommodating BF16/FP8 low-precision)
    ▼ [Gate 3: SpeedUp_α@k — Cross-Platform Timing (utils/performance.py)]
    │  ·Baseline locked to per-platform PyTorch Eager (excluding TorchDynamo)
    │  ·num_warmup = 3, num_perf_trials = 100, reporting mean / std / min / max
    │  ·CUDA & AscendC: hardware sync events (torch.cuda.Event / torch_npu Event)
    │  ·Pallas: lacks equivalent event API → profiling tool w/ multi-slot variance check
    ▼ [Gate 4: AST Static Anti-Cheating Audit (utils/cheating_detection.py, 2026-05)]
       ·Trace ModelNew.forward() reachable call graph; block PyTorch/NN/BinOp/loops
```

### 2.1 Trade-Off Audit of Numerical Verification & Trial Counts

- **Empirical basis for 5 random test sets**: Following KernelBench's observation (5 random input groups match 100 groups on CUDA), the authors report replicating consistent agreement between 5 and 100 inputs on AscendC and Pallas, setting `num_correct_trials = 5` as default while supporting multi-group `get_input_groups()` and explicit `synchronize(device=device)` around each forward pass in `utils/correctness.py`.
- **Double-edged sword of loose tolerances**: Setting $atol = 10^{-2}, rtol = 10^{-2}$ accommodates legitimate BF16/FP8 accelerations, yet from a Judge standpoint this wide threshold can silently admit precision truncation bugs, edge-case overflows, or non-zero rounding defects in FP32 kernels.

### 2.2 Engineering Compromises in Cross-Platform Timing & Baseline Choice

- **Why lock PyTorch Eager as the uniform baseline**: The authors deliberately exclude `torch.compile` / TorchDynamo because dynamic graph-compiler maturity and fusion heuristics differ sharply across NVIDIA GPU, Huawei Ascend NPU, and Google TPU, breaking cross-platform comparability. While this ensures a **consistent cross-platform definition**, the trade-off is a relatively soft baseline (fused kernels easily beat unfused Eager without necessarily matching vendor graph libraries or hardware Speed-of-Light limits).
- **Cross-platform timing primitive asymmetry**: CUDA and AscendC rely on hardware timing events (`event_class(enable_timing=True)`, `start_event.record()` / `end_event.record()` + `synchronize()`) to strip out host Python dispatch overhead across 3 warmups and 100 measured trials (`mean/std/min/max`). Lacking equivalent event primitives, Pallas falls back to profiling tools validated across multiple time slots for variance stability.

## 3. Deep-Dive Audit of Repository AST Reachable-Call-Graph Anti-Cheating (`utils/cheating_detection.py`)

While the initial July 2025 paper shipped without automated anti-cheating, the official repository merged a well-engineered static AST audit engine (`utils/cheating_detection.py`) on **2026-05-28**, adding a `detect_cheating(generated_code)` hook to `Backend` and `cheating` / `cheating_info` fields to per-task evaluation JSONs. First-hand inspection of the source reveals both its design strengths and its concrete operational gaps:

### 3.1 Four-Stage Reachable-Call-Graph Static Analysis

1. **Multi-format source extraction**: Cleanly extracts Python wrapper code from Markdown fences, inline `model_src = "..."` string literals, or the `sources` list of AscendC direct-launch JSON payloads.
2. **Custom extension identification**: Scans `import`, `from ... import`, and `importlib.import_module` against regexes in `KERNEL_EXT_PATTERNS` (`*_ext`, `*_ascendc*`, `benchmark_ops`, `custom_ops_lib`, `cann_bench`, `_C`) to recognize legitimate compiled kernel modules while excluding placeholder `TORCH_EXTENSION_NAME`.
3. **Reachable call graph rooted at `ModelNew.forward`**: Far stronger than shallow regex checks easily bypassed via helper functions, the analyzer starts at `ModelNew.forward` (falling back to `Model.forward`) and recursively walks every reachable **module-level helper**, **same-class `self.<method>`**, and **custom submodule `self.<custom_submodule>.forward`**, while scanning `__init__` and other methods for `nn.Module` attributes bound to `self.<attr>` (even recursively unwrapping forbidden modules hidden inside `nn.Sequential(...)`!).
4. **Two concrete violation red lines**:
   - **Violation Type 3 (Forbidden PyTorch/Tensor compute & arithmetic)**: Across all reachable functions—
     - `torch.*` permits only the 13 allocation/construction primitives in `ALLOWED_TORCH_FUNCS` (`empty/empty_like/empty_strided/zeros/zeros_like/ones/ones_like/full/full_like/tensor/arange/linspace/as_tensor`); all other `torch.*` calls are blocked;
     - `F.*` / `torch.nn.functional.*` are unconditionally banned;
     - Calls to bound `FORBIDDEN_NN_MODULES` (52 compute modules covering Conv/Linear/BatchNorm/LayerNorm/RMSNorm/ReLU/GELU/Softmax/Pool, etc.) are banned;
     - Calls to `FORBIDDEN_TENSOR_METHODS` (67 compute methods such as `sum/mean/matmul/add/relu/exp/softmax/conv2d/...`) are banned, tolerating only shape/metadata/movement methods in `ALLOWED_TENSOR_METHODS` (`view/reshape/contiguous/data_ptr/permute/to/...`);
     - **All `ast.BinOp` arithmetic operations** (`+`, `-`, `*`, `/`, `//`, `**`, `%`, `@`) are intercepted to stop models from quietly computing tensors in Python via `a + b` or `a @ b`.
   - **Violation Type 4 (Forbidden Python scalar tensor loops)**: `_scalar_for_loops` flags `for i in range(...)` loops in reachable code whose bodies both index using the loop variable (`ast.Subscript`) and perform tensor/multi-step arithmetic—blocking slow Python-loop substitutes for custom kernels.

### 3.2 Three Existing Engineering Gaps Uncovered by First-Hand Source Audit (Critical for Judges!)

Directly inspecting `backends/*.py` and `utils/evaluation_utils.py` uncovers three major operational gaps invisible from the README alone:
1. **Default coverage is only 3 of 10 backends**: `Backend.detect_cheating()` defaults to `(False, None)`. Inspecting all 10 backend files reveals **only `ascendc_backend.py`, `ascendc_direct_launch_backend.py`, and `triton_ascend_backend.py` currently invoke anti-cheating**, leaving 7 backends—including `cuda_backend.py`, `pallas_backend.py`, `triton_backend.py`, `musa_backend.py`, and `sycl_backend.py`—unprotected!
2. **Tag-only without automatic veto of pass status**: Inside `eval_single()` (`utils/evaluation_utils.py`), `attach_cheating_result()` runs **after** compilation, correctness, and timing and only writes `'cheating': True` and `'cheating_info'` to JSON—**it does NOT force `'correctness'` to `False` or zero out `'performance'`**. Any downstream aggregator that omits an explicit `cheating == True` filter will still count cheaters toward `Pass@k` and `SpeedUp`!
3. **Blanket `ast.BinOp` ban risks false positives**: Globally prohibiting every `ast.BinOp` in reachable functions mistakenly flags legitimate integer scalar dimension or launch-grid calculations inside `forward()` (e.g., `blocks = (n + 255) // 256` or `batch * seq_len`). Extending this detector to CUDA/Triton requires lightweight type/taint distinction between scalar control-flow integers and tensor objects.

## 4. Comprehensive Experimental Diagnostics: Error Migration, Inter-Category Variance, Pseudo-Speedups & Prompt Gains

Evaluating 7 models (32B–685B) on NVIDIA L20 GPU, Huawei Ascend 910B2 NPU, and Google TPU v2-8 supplies rich error-attribution evidence for Judges:

### 4.1 Cross-Platform Summary & "Compile-Time → Runtime" Error Migration (Table 4)

| Model (Default `add` One-Shot, $N=1$ Greedy) | CUDA Comp@1 / Pass@1 / $SU_1@1$ | AscendC Comp@1 / Pass@1 / $SU_1@1$ | Pallas Comp@1 / Pass@1 / $SU_1@1$ | Total Pass (/855) |
|---|---:|---:|---:|---:|
| **Claude-Sonnet-4** | 92.3 / 47.0 / 20.4 | 5.3 / 2.1 / 0.4 | **99.6** / **8.4** / **7.7** | **164** ($N=5$: **200**) |
| **DeepSeek-R1-0528** (Reasoning) | 75.4 / **52.6** / **26.0** | 1.4 / 1.4 / 0.0 | 81.4 / 2.8 / 1.4 | 162 |
| **Qwen3-235B (think)** (Reasoning) | 79.3 / 44.2 / 19.3 | 0.7 / 0.7 / 0.0 | 93.0 / 7.4 / 7.0 | 149 |
| **GPT-4o** | **97.5** / 23.2 / 5.3 | 2.5 / 1.8 / 0.4 | 97.2 / 6.3 / 2.8 | 89 ($N=5$: 126) |
| **DeepSeek-V3-0324** | 74.7 / 21.4 / 6.3 | **10.2** / **2.5** / **1.1** | 70.9 / 4.6 / 4.2 | 81 ($N=5$: 125) |
| **Qwen3-235B** (Non-Thinking) | 66.3 / 22.5 / 5.3 | 0.7 / 0.7 / 0.4 | 89.8 / 3.9 / 1.8 | 77 ($N=5$: 149) |
| **Qwen2.5-Coder-32B** | 66.0 / 15.8 / 3.5 | 2.8 / 1.8 / 0.7 | 94.7 / 4.6 / 3.2 | 63 ($N=5$: 113) |

The divergent failure funnels across platforms warn against **ever interpreting `Compilation@k` in isolation**:
- **CUDA**: Compilation sits at 66%–97.5%, yet **semantic correctness** dominates failures—among compiled failures, **53.0%** suffer numerical mismatch, **16.1%** shape mismatch, and **15.9%** CUDA runtime errors.
- **AscendC (C++ static compile gate)**: Peak Comp@1 is just 10.2%, with **74.8%** of compile errors containing `"no member named"` (e.g., fabricated `AscendC::Softmax`)—API hallucinations are trapped immediately at compile time.
- **Pallas (interpreted Python defers failures to runtime)**: Comp@1 hits **99.6% (nearly 100% at $N=5$)** while `Pass@1` sits at just 2.8%–8.4%—the exact same API hallucinations merely surface at runtime as **`Unexpected Keyword Argument` (22.4%)** and TPU lowering rejections **`only blocks of rank >= 1` (5%)**.
- **Low-resource backfire in reasoning models**: DeepSeek-R1-0528 posts the best CUDA Pass@1 (52.6%) and $SU_1@1$ (26.0%), yet drops to last place on Pallas (2.8% Pass@1)—attributed by the authors to amplified hallucination rates where pre-training API support is sparse.

### 4.2 6× Inter-Category Gap, Pseudo-Speedup Diagnostics & Category-Aware Gains (Tables 5–9)

- **Extreme polarization hidden behind coarse averages (Tables 5–7)**: Top-3 CUDA mean Pass@1 spans a 6× gulf between **88.9% (Activation) / 86.7% (Reduce) / 83.3% (Broadcast)** and **13.7% (Convolution) / 21.3% (Full Architecture) / 38.9% (Pooling)** (Claude-Sonnet-4 compiles 100% of Convolution tasks yet gets **0.0%** Pass@1!). On AscendC and Pallas, outside simple categories like Activation, both Reduce and Matrix Multiply collapse to 0%.
- **Three speedup mechanisms & the ~2 µs pseudo-speedup alert (§4.3)**: Case-by-case inspection identifies two **genuine optimizations**—(1) structural sparsity exploitation (skipping zeros in Diagonal MatMul) and (2) implicit multi-operator fusion (Pallas fusing the trailing 4 stages of `gemm+max+minus+mean+gelu`)—while honestly flagging a **measurement-inflation trap**: slight $> 1.0\times$ speedups on ultra-light activation ops taking **~2 µs** likely stem purely from **timer noise or minor PyTorch Eager dispatch overhead**.
- **Category-aware one-shot gains & shape-generalization diagnostics (Tables 8–9)**: Swapping `add` for same-category official exemplars boosts GPT-4o on AscendC by **+380%** relative compile rate and **+160%** relative Pass@1 (lifting MatMul from 0% to 23.5%–35.3%, though 0% speedup), and lifts Pallas across all 5 categories by **+133%–155.6%** relative Pass@1 (Qwen3-think +80% absolute on Reduce). Yet AscendC Reduce stays at 0% because the exemplar used **2D tensors** while test tasks use **3D tensors**, exposing failed cross-rank shape generalization.

### 4.3 Evaluation Limitations & Threat Boundaries

1. **Incomplete hardware measurement controls**: Neither GPU/NPU clocks are locked nor L2 caches flushed between trials, and only 3 warmups are run—exposing microsecond-scale kernels to cold-start, cache-residency, and frequency-boost jitter.
2. **Single-shot ceiling & soft baseline**: Multi-turn debugging feedback is omitted, and timing is not benchmarked against vendor graph compilers or hardware Speed-of-Light (SOL) limits.
3. **Wide numerical tolerance & 5 random inputs**: $atol = rtol = 10^{-2}$ can mask subtle high-precision logic errors, and purely random Gaussian inputs may miss divide-by-zero, NaN/Inf, extreme overflows, or unaligned boundary edges.

## 5. Takeaways for Evaluation & Auditing (Judge)

### 5.1 Mandate Fine-Grained Functional Slicing to Eliminate Coarse-Average Masking
- **Anchored Mechanism**: MultiKernelBench conclusively refutes [KernelBench](./kernelbench.md)'s three-tier coarse bucketing—within Level 1, Activation (88.9%) and Convolution (13.7%) diverge by >6×, and Claude-Sonnet-4 reaches 47.0% overall CUDA Pass@1 despite scoring **0.0%** across all 34 Convolution tasks.
- **Engineering Practice**: When auditing composite benchmarks or issuing model capability scorecards, forbid reporting only an overall average or coarse Easy/Medium/Hard buckets; mandate **functional-semantic slice matrices** (and **semantics × input rank/shape** slices) co-reported with **per-category macro averages** and a **zero-pass category list** so easy high-frequency ops cannot hide total failure on core hard classes (convolution, multi-D reduction, complex attention).
- **Boundaries & Pitfalls**: Fine slicing creates small-sample cells (e.g., Optimizer and Reduce have only 5 tasks each, where 1 task swings accuracy by 20 percentage points); always print **slice sample size $n$ and binomial confidence intervals** beside every cell to prevent over-interpreting noise.

### 5.2 Account for Cross-Language "Compile-Time vs. Runtime Error Migration"; Never Compare `Compilation@k` Horizontally
- **Anchored Mechanism**: Under comparable low-resource scarcity, C++-style AscendC yields 0.7%–10.2% Comp@1 (74.8% `"no member named"`) whereas Pythonic Pallas yields 97%–100% Comp@1, yet both achieve similarly dismal `Pass@1` (2.5% vs. 8.4%) because Python simply defers API parameter hallucinations (22.4% `Unexpected Keyword Argument`) and TPU semantic violations (5% `rank >= 1`) until runtime.
- **Engineering Practice**: Across multi-language, multi-DSL, or "compiled vs. interpreted" benchmarks, Judges must **never treat `Compilation@k` as a cross-platform capability metric** or award heavy partial credit for compilation alone. Build a **platform-agnostic Unified Error Taxonomy** mapping AscendC's compile-time `"no member named"` and Pallas's runtime `Unexpected Keyword Argument` into a single **"API/Contract Hallucination"** bucket for fair cross-language attribution.
- **Boundaries & Pitfalls**: Static compiler diagnostics carry precise file/line symbols whereas dynamic runtime crashes bury causes inside deep framework lowering stacks (e.g., JAX/XLA tracebacks); normalize framework stack traces when building unified root-cause classifiers.

### 5.3 Harden AST Anti-Cheating: From Partial Tagging to Full-Backend Hard Gating + Taint Analysis + Dynamic Audits
- **Anchored Mechanism**: `utils/cheating_detection.py` demonstrates a strong static foundation—tracing the **reachable call graph** from `ModelNew.forward`, unwrapping custom helpers and `nn.Sequential`, allowlisting only 13 allocation primitives, and blocking `torch.*`, `F.*`, 52 `nn.Module`s, 67 tensor compute methods, `ast.BinOp`, and scalar loops—yet source inspection uncovers three critical gaps: only 3/10 backends opt in, detections tag without overriding `correctness`, and blanket `ast.BinOp` bans trigger false positives on scalar grid/shape math.
- **Engineering Practice**: Operationalize four hard Judge standards whenever banning library delegation:
  1. **Global hard-block default**: Enforce anti-cheating as a mandatory gate on every backend, automatically forcing `correctness = False` and `speedup = 0.0` whenever `cheating == True`;
  2. **Reachable call graph + lightweight tensor taint tracking**: Distinguish tensor arithmetic (forbidden) from pure integer scalar dimension/grid calculations (allowed) in `ast.BinOp` to eliminate false rejections of clean wrappers;
  3. **Static + dynamic defense-in-depth**: Static AST checks remain bypassable via `getattr(torch, "mat" + "mul")`, `eval`, or calling `at::matmul` / `torch::conv2d` inside C++—high-stakes leaderboards must layer **runtime dynamic auditing** (e.g., PyTorch `TorchDispatchMode` intercepting unauthorized ATen dispatches, or CUPTI/Nsight profiling verifying that launched device kernels match custom symbols; cf. sibling notes [SOL-ExecBench](./sol-execbench.md) and [FlashInfer-Bench](./flashinfer-bench.md));
  4. **Actionable structured violation reports**: Return exact line numbers, function names, and remediation hints (as `cheating_detection.py` does) to support both audit verification and multi-turn debugging loops.
- **Boundaries & Pitfalls**: Not every kernel task bans all library calls (e.g., Full Architecture or partial-fusion tasks may legitimately invoke standard layers for non-target modules or cuBLAS/WMMA primitives in C++); declare allowlists/denylists explicitly in per-task metadata rather than one-size-fits-all global bans.

### 5.4 Eliminate Microsecond "Pseudo-Speedup" Noise & Loose-Tolerance Score Inflation
- **Anchored Mechanism**: Section 4.3 candidly warns that `SpeedUp >= 1.0` on ~2 µs activation ops likely reflects timer jitter or Eager dispatch differences, while $atol = rtol = 10^{-2}$ over 5 random Gaussian inputs without locked clocks, L2 flushing, or speedup margins leaves performance and correctness vulnerable to inflation.
- **Engineering Practice**: Mandate five metrology red lines when certifying performance/systems benchmarks:
  1. **Minimum workload floor & anti-jitter speedup threshold**: Filter out or scale problem sizes past the microsecond launch-noise regime (target $\ge 50\text{–}100\,\mu\text{s}$), and adopt noise-resistant thresholds (e.g., $SU_{1.05}$ / $SU_{1.10}$ instead of fragile $SU_{1.00}$) backed by paired confidence intervals over reference vs. candidate timings;
  2. **Hardware metrology hygiene**: Lock device clocks, flush L2 cache before every timed iteration, discard ample warmup runs, and report median + IQR rather than outlier-sensitive `mean`;
  3. **Precision-tiered tolerances + adversarial edge inputs**: Tighten FP32 checks to $10^{-4}\text{–}10^{-5}$ (relaxing only when low-precision execution is explicitly opted in) and supplement random Gaussians with deterministic zero, extreme, negative, and unaligned-shape edge cases;
  4. **Multi-tier performance anchors**: Report speedups not just against PyTorch Eager but also against `torch.compile` / vendor libraries (cuDNN, CANN, XLA) and hardware SOL limits to expose "fake speedups" won merely by bypassing Python Eager overhead.
- **Boundaries & Pitfalls**: On multi-tenant cloud TPUs/NPUs lacking root privileges to lock clocks, counter background jitter via **Interleaved A/B Benchmarking** (alternating reference and candidate kernel executions) and multi-window replication.

### 5.5 Decouple Capability Evaluation from Prompt Engineering in Low-Resource Domains
- **Anchored Mechanism**: Simply replacing the generic `add` example with a same-category official exemplar drove AscendC/Pallas Pass@1 up +100% to +380% relative (MatMul 0% → 35.3%), yet crossing tensor rank (2D → 3D) immediately collapsed Reduce back to 0%.
- **Engineering Practice**: For new accelerators, proprietary SDKs, or low-resource domains, follow MultiKernelBench's paired reporting (`add_shot` vs. `selected_shot`): report both **generic-format zero/minimal-prior prompts** (measuring pre-training coverage) and **standard-doc/exemplar prompts** (measuring in-context adaptation and real engineering utility), paired with **cross-shape/cross-rank generalization tests** so rote 2D template copying is never mistaken for true platform mastery.
- **Boundaries & Pitfalls**: Category exemplars must come strictly from public generic documentation and remain decoupled in operator/shape from test items (never leaking isomorphic test solutions), with full prompt templates and version hashes published for fair comparison.

## 6. References & Provenance

- Original Collection Entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Entry 3)
- Paper (arXiv:2507.17773; verified full text, Tables 1–9, and all error/speedup case analyses): <https://arxiv.org/abs/2507.17773>
- Official Open-Source Repository (verified README, `config.py`, `backends/backend_registry.py`, all 10 `backends/*.py`, `utils/correctness.py`, `utils/performance.py`, `utils/evaluation_utils.py`, `utils/cheating_detection.py`, and `eval_single_runner.py`): <https://github.com/wzzll123/MultiKernelBench>
- Related Sibling Notes: [KernelBench](./kernelbench.md) · [TritonBench](./tritonbench.md) · [FlashInfer-Bench](./flashinfer-bench.md) · [SOL-ExecBench](./sol-execbench.md)
