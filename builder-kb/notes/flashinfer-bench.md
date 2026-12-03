---
title: 'FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems'
short_name: FlashInfer-Bench
year: 2026
authors: Shanli Xing, Yiyan Zhai, Alexander Jiang, Yixin Dong, Yong Wu, Zihao Ye, Charlie Ruan, Yingyi Huang, Yineng Zhang, Liangsheng Yin, Aksara Bayyapu, Luis Ceze, Tianqi Chen (UW; CMU; NVIDIA; UC Berkeley)
tags:
- Sandbox & Runtime
- Real-Trajectory Mining
- Automated Synthesis Loops
category: 09-infra-benchmark
one_liner: Defines the 4-tuple FlashInfer Trace schema, mines 1,600 real SGLang workloads across 41 operators, and enables zero-intrusion production deployment via apply().
links:
  paper: https://arxiv.org/abs/2601.00227
  code: https://github.com/flashinfer-ai/flashinfer-bench
  blog: https://flashinfer.ai/2025/10/21/flashinfer-bench.html
  dataset: https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace
---

# FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems

**English** | [中文](./flashinfer-bench.zh.md)

> **Executive Summary**: FlashInfer-Bench (arXiv:2601.00227; UW, CMU, NVIDIA, and UC Berkeley—Tianqi Chen, Luis Ceze, and collaborators) marks a generational shift in GPU kernel benchmarking, advancing from offline standalone synthetic operator quizzes to a **closed-loop production inference system lifecycle (Generation → Benchmarking → Deployment)**. Its architecture rests on four pillars: (1) the **FlashInfer Trace** four-tuple self-contained JSON protocol (`Definition` / `Workload` / `Solution` / `Evaluation`), built on a "specificity over permissiveness" anti-ambiguity principle that natively models compile-time constant axes, runtime dynamic axes, and ragged/paged KV caches; (2) **8 operator classes, 41 concrete `Definition`s, and 1,600 real `Workload`s** mined from SGLang serving DeepSeek-V3 (native FP8, TP=8), Llama-3.1-8B, and Qwen3-30B-A3B under real ShareGPT conversational traffic and compressed via performance-aware deduplication; (3) a dual-mode isolated, multi-GPU Hungarian-scheduled evaluation engine supporting deterministic, low-precision (matched-ratio $\rho=0.95$), and stochastic sampling (TVD + zero-violation hard-mask) operators; and (4) **`flashinfer_bench.apply()`**, a zero-code-intrusion dynamic routing mechanism that hot-swaps winning AI-generated kernels directly into SGLang/vLLM with only **1–2µs (<0.8% end-to-end)** overhead. This note presents a first-hand deep breakdown based on the full paper, the October 2025 official blog post, HuggingFace Trace documentation, and the `flashinfer-bench` open-source repository.

---

## 1. Research Motivation & the Three Gaps Blocking a Production Virtuous Cycle

Earlier GPU kernel generation benchmarks (such as [KernelBench](./kernelbench.md) and [TritonBench](./tritonbench.md)) demonstrated that frontier LLMs can synthesize compilable CUDA and Triton code, yet they focused on isolated model capability testing. Three formidable engineering gaps still separated them from a genuine **"Virtuous Cycle" where AI optimizes the production inference systems that AI itself relies upon**:

1. **The Specification Gap (*Clarify the Landscape*)**: Production LLM inference operators depend critically on irregular ragged layouts, paged KV cache index tables, FP8 block-scale quantization, and fused MoE routing—and the optimal kernel for the exact same operator differs drastically at hidden dimension `4096` vs. `128`. Prior benchmarks lacked a formal specification contract readable by humans, systems, and agents alike to communicate these hardware and memory-layout invariants precisely.
2. **The Workload Fidelity Gap (*Set the Right Goal*)**: Synthetic uniform random tensors diverge sharply from live online LLM serving distributions. Real-world batch sizes, skewed sequence-length distributions, PagedAttention page-table fragmentation, and token probability distributions directly govern both achievable throughput and edge-case correctness.
3. **The End-to-End Integration Gap (*Day-0 Production Path*)**: Even when an agent discovers a kernel that beats the baseline offline, integrating it into SGLang, vLLM, or TensorRT-LLM still requires tedious manual interface adaptation and fallback scaffolding—severing the positive feedback loop from "benchmark win → production rollout → fresh trace collection."

Rather than stopping at a static problem list, FlashInfer-Bench co-designs a **standardized data contract (FlashInfer Trace)**, a **production traffic mining pipeline (Dataset & Tracing)**, a **high-throughput anti-cheating benchmark engine (Benchmark)**, and a **zero-intrusion runtime hot-swap layer (`apply()`)**.

---

## 2. Core Architecture & Four-Tuple Trace Contract

The end-to-end closed-loop dataflow and module boundaries are structured as follows:

```text
   [Production Inference Engine: SGLang / vLLM] ──(Live ShareGPT Traffic Tracing)──┐
                         ▲                                                         ▼
                         │ flashinfer_bench.apply()               [Trace Mining & Deduplication Pipeline]
                         │ (Offline AOT Table + O(1) Routing)      InputDumpPolicy + FilterPolicy
                         │                                                         │
                         │                                                         ▼
           [TraceSet Local / HF Database] ◄───────── [FlashInfer Trace Four-Tuple Schema]
           (Definitions / Workloads                    ├─ Definition (const/var axes + PyTorch run GT)
            / Solutions / Traces)                      ├─ Workload   (safetensors / seeded random / scalar)
                         │                             ├─ Solution   (multi-file CUDA/Triton/CUTLASS/CuTe)
                         ▼                             └─ Evaluation (7-state Status + error/latency + env)
            [Feedback-Loop Agent] ──(Submit Solution)──► [Dual-Mode Isolated & Hungarian Multi-GPU Bench]
                         ▲                                                         │
                         └─────────────(Return Structured Trace Feedback)──────────┘
```

### 2.1 The FlashInfer Trace Four-Tuple Protocol (Directly Inherited by [SOL-ExecBench](./sol-execbench.md))

FlashInfer Trace unifies object exchange across the entire lifecycle through a concise, self-contained, strongly typed JSON schema (strictly validated with Pydantic in the open-source codebase):

1. **`Definition` (Mathematical Operator Contract & Anti-Ambiguity Principle)**:
   - Declares operator metadata (`name`, `op_type`, `tags`), tensor I/O specifications (shapes and `dtype`s of `inputs`/`outputs`), dimension axes (`axes`), optional inter-axis `constraints`, and a pure PyTorch `run()` reference implementation serving as the **single source of mathematical ground truth**.
   - **Static `const` Axes vs. Dynamic `var` Axes**: Compile-time fixed dimensions (e.g., `N=128, K=2048` in Qwen3-30B-A3B `moe.gate`) are tagged `const`, whereas request-varying dimensions (e.g., token count `M`, sequence length, page count) are tagged `var`. This lets agents aggressively specialize tile shapes and register layouts for exact model-layer dimensions.
   - **Native Support for Ragged/Paged Layouts**: For irregular operators like Paged GQA and MLA, full page-table tensors and integer index-pointer tensors (`kv_indptr`, `kv_indices`, `kv_last_page_len`) are written explicitly as standard inputs in `Definition`, avoiding opaque implicit data structures.
   - **Specificity over Permissiveness (Anti-Ambiguity Narrow Definitions)**: The authors deliberately reject monolithic "catch-all" operator specs, **forbidding optional input parameters and runtime behavior-switching flags**; all default semantics must be hardcoded inside the PyTorch `run()` reference. Whenever compute semantics diverge (different activation functions, page sizes, or hidden dimensions), they are split into distinct `Definition`s—maximizing agent specialization while guaranteeing zero-ambiguity runtime routing.
2. **`Workload` (Live Traffic Instances & Hybrid Storage Materialization)**:
   - Binds to a specific `Definition`, assigns concrete integer values to all `var` axes, and supports three input materialization modes: (1) **`safetensors` real tensor dumps** (whenever exact numerical distributions directly dictate performance or boundary correctness, such as sampling `probs`, extreme values, or page-table indices); (2) **seeded random tensors** (for value-insensitive weights/activations, dramatically shrinking dataset footprint); and (3) **literal scalars** (e.g., `sm_scale`, `top_k`, `top_p`).
3. **`Solution` (Multi-Language, Multi-File Candidate Implementation)**:
   - Packages source file lists, callable entrypoints (supporting both standard value-return and Destination-Passing Style calling conventions), target GPU architectures, and library-version compatibility metadata; natively supports CUDA, Triton, Python, CUTLASS, and CuTe DSL backends.
4. **`Evaluation` (Immutable Verification Ledger)**:
   - Binds `Definition × Workload × Solution` into an immutable `Trace` record carrying 7 canonical `EvaluationStatus` values (`PASSED`, `INCORRECT_SHAPE`, `INCORRECT_NUMERICAL`, `INCORRECT_DTYPE`, `RUNTIME_ERROR`, `COMPILE_ERROR`, `TIMEOUT`), accuracy and performance metrics, a hardware/software environment snapshot (`hardware` + `libs` version dictionary), timestamps, and full `stdout/stderr` build/execution logs.

---

## 3. Live Serving Trace Construction Pipeline & Evolving Scale

FlashInfer-Bench completely discards hand-invented shapes in favor of a production-oriented **real-trajectory mining and deduplication pipeline** (Paper §3.2, blog post, and `flashinfer_bench/tracing/`):

1. **Real Models Under Real Conversational Traffic**:
   - Three representative frontier open-source model architectures are deployed in **SGLang** under standard production defaults: **DeepSeek-V3** (native FP8 quantization, TP=8; blog adds EP=8, covering MLA and FP8 Fused MoE), **Llama-3.1-8B** (dense GQA + RMSNorm), and **Qwen3-30B-A3B** (sparse MoE + GQA).
   - Live **ShareGPT** conversational requests are fed into the serving engine while the `tracing` runtime intercepts and logs full-stack production GPU kernel invocations.
2. **Strict `Definition` Equivalence Criteria**:
   - Two production kernel invocations merge into the same `Definition` **if and only if** three necessary and sufficient conditions hold simultaneously: (1) identical I/O specifications and `run` mathematical semantics; (2) identical exposed axes and `const`/`var` roles; and (3) identical values across all `const` axes. This naturally fans out each `op_type` into concrete layer-specialized tasks.
3. **Two-Stage Policy-Driven Workload Compression & Deduplication (`tracing/policy.py`)**:
   - **Value-Sensitivity Triage (`InputDumpPolicy`)**: Automatically determines which input tensors must be persisted verbatim as `safetensors` (e.g., sampling probability vectors, ragged index tables, numerical corner cases), storing only shapes and random seeds for the remainder.
   - **Performance-Aware, Diversity-Preserving Deduplication (`FilterPolicy`)**: Deduplicates and prunes online/offline traces along performance-critical axes (e.g., batch size) and tensor distribution statistics (e.g., mean Attention sequence length), stripping massive redundant shape clusters from long-tail traffic while preserving complete boundary coverage from tiny decode batches to long-context prefills. Each `Definition` retains roughly **~50 representative `Workload`s**.
4. **Paper Snapshot Scale & Ongoing Ecosystem Evolution**:
   - **Paper Snapshot (Jan 2026)**: Covers **8 core LLM inference operator families**—GEMM (FP8/BF16), Ragged GQA, Paged GQA, Ragged MLA, Paged MLA, Fused MoE, RMS Normalization, and Sampling—instantiated into **41 concrete `Definition`s** and **1,600 deduplicated real `Workload`s**; evaluating 240 candidate `Solution`s from 4 frontier models yields **9,600 `Evaluation` Traces**.
   - **Open-Source Evolution (verified from source)**: Since the paper snapshot, the `flashinfer-bench` repository has expanded `op_type`s and dedicated evaluators to include DeepSeek Sparse Attention (`dsa_sparse_attention`, `dsa_topk_indexer`), `rope`, and Gated DeltaNet (`gdn`), plus onboarding automation scripts (`scripts/onboard_definition_agent.py`, `collect_workloads_agent.py`) to accelerate adding new models and operators.

---

## 4. Evaluation Engine & Zero-Intrusion Production Deployment (`apply()`)

### 4.1 Evaluation Engine Design Overview (Three-Mode Verification & Dual-Mode Scheduling)

To ensure discovered kernels are safe to ship directly into production, the Benchmark layer implements three core capabilities:

- **Three-Mode Typed Verification**: Deterministic operators enforce all-element $|y_{\text{sol}} - y_{\text{ref}}| \le \epsilon_{\text{abs}} + \epsilon_{\text{rel}} |y_{\text{ref}}|$ with zero tolerance for `NaN/Inf`; low-precision operators (FP8) enforce a **Matched-Ratio ($\rho=0.95$)** rule accommodating rare quantization outliers without loosening global tolerances; stochastic sampling operators (Top-k/Top-p) combine **100 hard-mask zero-violation trials + 500,000 batched empirical-distribution samples with $\text{TVD} < 0.2$**.
- **Dual-Mode Isolation & Multi-GPU Hungarian Scheduling**: Each GPU is protected by a cross-process device mutex lock; a warm persistent worker pool (`PersistentRunner`) maximizes throughput by default, automatically downgrading repeatedly failing or context-corrupting solutions to disposable spawned subprocess isolation (`IsolatedRunner`) to block residual-VRAM snooping; a multi-GPU scheduler constructs cost matrices over baseline residency and warm compile caches, assigns micro-batches via the **Hungarian algorithm**, and updates cost estimates online via **EWMA**.

### 4.2 Zero-Intrusion Hot-Swap Runtime: `flashinfer_bench.apply()`

`apply()` bridges the final mile from offline benchmark leaderboard to live production acceleration:

1. **Dual APIs & First-Class Engine Integration**:
   - **Decorator API**: e.g., `@apply(lambda A, B: f"gemm_n_{B.shape[0]}_k_{B.shape[1]}")` wraps an existing operator directly, transparently falling back to the original implementation if no valid faster solution matches or if routing is disabled.
   - **Imperative API**: Dynamically dispatches the optimal kernel at any call site based on runtime input arguments.
   - **Zero-Code Integration into SGLang / vLLM**: Integrated as a first-class hook inside FlashInfer itself—users simply set the environment variable `FIB_ENABLE_APPLY=1` to activate live hot-swapping without modifying a single line of serving-engine business logic.
2. **Offline AOT Table Construction + Online $O(1)$ Lookup (`apply/table.py` & `apply/config.py`)**:
   - Before serving starts, `ApplyTable` filters the local Trace store against configurable error gates (`ApplyConfig` defaults: `max_atol=1e-2`, `max_rtol=1e-5`), extracts input shape features into routing keys (`ApplyKey`), and locks in the empirically fastest valid `Solution` per key (with configurable miss policies: `fallback_only` or `use_def_best`).
   - Top hot kernels (controlled by `aot_ratio`) are **AOT-precompiled** to disk ahead of time while long-tail kernels compile **JIT** on demand, balancing cold-start latency and runtime responsiveness.
   - At runtime, dispatch reduces to a single $O(1)$ hash-table lookup, adding just **1–2µs** per call after CUDA Graph warmup.

---

## 5. Experimental Setup, Key Findings & End-to-End Validation

### 5.1 Unified Feedback-Loop Agent & Evaluation Metrics

All models are evaluated on **NVIDIA B200 GPUs** under a unified **Algorithm 1 Feedback-Loop Agent**: initialized with `(Definition, Language, Hardware)` to generate draft `Sol_0`, the agent iterates up to $N$ rounds executing `Trace_i = Benchmark(Definition, Sol_i)` → adding `PASSED` solutions to candidate pool $\mathcal{S}$ → passing full compile/error/timing `Trace_i` feedback to `Agent.Optimize(Trace_i)` → returning the highest-speedup solution in $\mathcal{S}$.

The primary metric retains $\text{fast}_p$ and its area under the curve (AUC) from [KernelBench](./kernelbench.md), while raising the baseline bar dramatically to the industrial SOTA library **FlashInfer** (falling back to PyTorch only for operators missing in FlashInfer, such as BF16 GEMM):

$$\text{fast}_p = \frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\big(\text{correct}_i \land \{\text{speedup}_i > p\}\big)$$

where $p=0$ gives overall correctness rate. Experiments benchmark **GPT-5 (`gpt-5-2025-08-07`)**, **OpenAI o3**, **Gemini 2.5 Pro**, and **Claude Opus 4.1** across both CUDA and Triton.

### 5.2 Headline Results & Four Diagnostic Findings

| Dimension / Case Study | Core Quantitative Results (NVIDIA B200; Baseline: FlashInfer / PyTorch) | Systems Engineering Insight |
| :--- | :--- | :--- |
| **Public Leaderboard Correctness Top-3 (Fig. 4)** | **GPT-5 (83.9%)** > **OpenAI o3 (71.3%)** > **Gemini-2.5-Pro (48.8%)**; $\text{fast}_{0.95}$ Top-3: Gemini-2.5-Pro, o3, GPT-5 | High correctness does not imply peak speed; some models lead in pass rate without achieving aggressive low-level optimization |
| **Memory-Bound vs. Compute-Bound Split (Fig. 6)** | **RMSNorm** approaches or matches human expert performance; **GEMM (Triton)** and **GQA Paged Decode (CUDA/Triton)** achieve **<50% of SOTA** on >50% of workloads | Memory-bound ops saturate HBM bandwidth relatively easily; compute-bound ops require tight tiling, asynchronous pipelining, and Tensor Core coordination |
| **Correctness Failure Breakdown (§4.3)** | **30 of 32 failures** are compilation errors; only 2 are runtime numerical errors (large-shape padding bugs) | Compile errors cluster in 3 buckets: API misuse/hallucination (Triton `constexpr` indexing, fabricated `__nv_bfloat162_to_float2`), Host–Device confusion (`math.log` inside kernels), and type mismatch (`float` passed to `__reduce_add_sync`) |
| **Case 1: `gemm_n4096_k4096` (§4.4, B.1/B.2)** | **GPT-5 Triton (0.11 ms, avg 0.2× / best 0.6×)** beats **GPT-5 CUDA (0.5 ms)** by **4.5×**; Gemini-2.5-Pro CUDA calling cuBLAS hits **0.97× (best 1.03×)** | Triton lowers `tl.dot()` automatically onto Blackwell **`tcgen05`** + built-in depth-4 software pipelining + `@triton.autotune`; hand-written CUDA stays stuck on legacy `wmma` with no cross-tile prefetching |
| **Case 2: `gqa_paged_decode_h32_kv8_d128_ps1` (§4.4, B.3/B.4)** | GPT-5 CUDA (scalar FP32 online softmax) averages **0.02×** (peak 1.02× at batch=1); o3 Triton averages **0.19×** (0.98× on 3 workloads); high-reasoning GPT-5 fed explicit optimization guides gets **0/10 successes** | Pretrained LLMs understand high-level optimization concepts conceptually yet fail to co-orchestrate shared-memory tiling, async copies, and Tensor Core instructions in raw CUDA |
| **End-to-End Serving Swap (SGLang + Llama-3.1-8B, `fused_add_rmsnorm_h4096`, §4.5)** | `apply()` adds **1–2µs** per call and **<0.8%** end-to-end across batch=1/16/64; Batch-64 kernel latencies **0.0112 / 0.0160 / 0.0247 ms** preserve exact rank order end-to-end (**934 / 939 / 1,055 ms**) | Confirms that offline micro-kernel benchmark gains translate virtually losslessly into production LLM serving latency reductions |

**Core Limitations & Scope Boundaries**:

1. The paper snapshot does not yet cover **multi-GPU collective communication kernels** (AllReduce / All-to-All), **training backward-pass kernels**, or **NVFP4 ultra-low precision** (later addressed by [SOL-ExecBench](./sol-execbench.md) and [RSIBench-Infra](./rsibench-infra.md)).
2. Performance scoring still relies on relative speedup over software baselines (FlashInfer/PyTorch) without anchoring to physical hardware limits (Speed-of-Light Roofline)—potentially overstating optimization completeness on novel operators lacking highly tuned baselines.
3. While the paper version includes subprocess isolation and hidden workloads, it does not yet enforce clock locking, pointer-shift anti-caching, or static/LLM code auditing (though subsequent commits in the open-source repo already added CUPTI-based `cold_l2_cache=True` timing and median aggregation in `timing.py`).

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Turn Benchmarks into Long-Term Infrastructure via Four-Tuple Decoupled Schemas & Narrow Anti-Ambiguity Definitions

FlashInfer-Bench's most enduring engineering contribution is the **FlashInfer Trace four-tuple** (directly adopted by NVIDIA's [SOL-ExecBench](./sol-execbench.md)): cleanly decoupling mathematical task contracts (`Definition`), real input distributions (`Workload`), candidate artifacts (`Solution`), and immutable evaluation logs (`Evaluation`), while enforcing a strict ban on optional parameters and runtime mode flags. When building coding, systems-optimization, or engineering benchmarks, design strongly typed, versioned, human-and-agent-readable Task/Workload/Artifact/Eval schemas on Day 1. Always split into multiple narrow, unambiguous `Definition`s rather than stuffing `if flag:` branches into generic catch-all specs—enabling deep agent specialization and crystal-clear evaluation attribution.

### 2. Adopt the Production Traffic Mining Recipe: Value-Sensitivity Triage + Performance-Axis Deduplication

Synthetic random shapes easily steer agents toward toy optimizations divorced from production bottlenecks. FlashInfer-Bench provides a turnkey blueprint for building production-grounded benchmarks: (1) drive real production serving configurations (FP8 + TP8) with authentic user traffic (ShareGPT); (2) apply **hybrid value-sensitivity storage**—dumping distribution-critical inputs (probabilities, sparse page tables) verbatim in `safetensors` while seeding routine activations/weights for 100× storage reduction; and (3) deduplicate along **performance-sensitive axes** (batch size, mean sequence length) while preserving diversity, condensing massive live logs into ~50 boundary-covering workloads per task. This recipe transfers cleanly to database query optimization, distributed scheduling, compiler passes, and enterprise agent workflows. **Pitfall warning**: Ensure deduplication explicitly preserves long-tail extreme shapes (e.g., batch=1 decode and maximum-context prefill), or severe edge-case bugs like large-shape padding errors will go undetected.

### 3. Action-Space Abstraction Level Matters More Than Stuffing Prompt Documentation

The empirical contrast where Triton crushed hand-written CUDA by **4.5×** on `gemm_n4096_k4096`, and where feeding GPT-5 exhaustive hardware docs and optimization playbooks on GQA Decode still yielded **0/10 successes**, is a wake-up call for agent environment design: **when hardware or framework evolution (e.g., Blackwell `tcgen05`) outpaces pretraining corpora, prompt-stuffing documentation cannot overcome low-level orchestration complexity; exposing an appropriate mid-to-high-level DSL (Triton / CuTe DSL) that delegates instruction lowering, software pipelining, and bank-conflict avoidance to a deterministic compiler boosts agent exploration efficiency by an order of magnitude**. In Auto-Research sandboxes and tool contracts, expose both a high-reliability mid/high-level DSL channel (to close the gap to strong baselines quickly) and a high-ceiling low-level channel (for RL/specialized training to push past compiler ceilings).

### 4. Validate "Local Metric → System Gain" Transmission with `apply()`-Style Zero-Intrusion Feedback Hooks

Many offline benchmarks suffer from severe disconnection: module-level scores climb while end-to-end production performance stalls or regresses. Through `apply()` (decorator fallback + offline AOT table + single environment-variable toggle), FlashInfer-Bench demonstrates that **great systems benchmarks ship with a low-overhead production-validation loop** capable of verifying whether top-ranked offline solutions preserve strict end-to-end rank order (934 ms / 939 ms / 1,055 ms) without refactoring the host engine. Whenever we build module-level benchmarks (retrievers, planners, operators, parsers), pair them with a lightweight end-to-end shadow harness to routinely verify local-to-global rank correlation.

### 5. Explicitly Separate Library-Call Policies Between "Skill/Training Evaluation" and "Production Deployment"

Gemini-2.5-Pro and o3 spontaneously invoking `cuBLAS` in CUDA GEMM to reach `0.97×–1.03×` exposes a universal design rule for engineering benchmarks: **partition sandboxes and dependency whitelists by evaluation objective**. If the goal is measuring native low-level kernel synthesis or generating clean RL rewards to improve core coding capability, explicitly ban competing vendor libraries at build/sandbox time (preventing policy collapse into one-line `cublasGemmEx` wrappers). If the goal is measuring real-world end-to-end engineering delivery where agents maximize throughput by any valid means, allow mature libraries and evaluate orchestration and fusion gains instead. Never conflate both regimes on the same leaderboard.

---

## References & Provenance

- Source collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Entry 4)
- Published paper (arXiv:2601.00227, full-text first-hand review): <https://arxiv.org/abs/2601.00227>
- Official technical blog post (2025-10-21, first-hand review): <https://flashinfer.ai/2025/10/21/flashinfer-bench.html>
- Open-source repository (source audit covering schema / evaluators / runners / timing / apply / tracing): <https://github.com/flashinfer-ai/flashinfer-bench>
- Official dataset (HuggingFace FlashInfer-Trace): <https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace>
- Related sibling notes: [KernelBench](./kernelbench.md) · [TritonBench](./tritonbench.md) · [SOL-ExecBench](./sol-execbench.md) · [RSIBench-Infra](./rsibench-infra.md)
