---
title: 'TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators'
short_name: TritonBench
year: 2025
authors: Jianling Li, Shangzhan Li, Zhenye Gao, Qi Shi, Yuxuan Li, Zefan Wang, Jiacheng Huang, Haojie Wang, Jianrong Wang, Xu Han, Zhiyuan Liu, Maosong Sun (Tsinghua University; Tianjin University; Harbin Institute of Technology; HKUST (Guangzhou))
tags:
- Performance & Anti-Saturation Metrics
- Deterministic Verification
- Solvability & Grader Self-Checks
category: 09-infra-benchmark
one_liner: Dual-channel Triton evaluation introducing multi-branch checks and GPU peak efficiency while exposing real-world eval-harness pitfalls.
links:
  paper: https://arxiv.org/abs/2502.14752
  code: https://github.com/thunlp/TritonBench
  dataset: https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a
---

# TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators

**English** | [中文](./tritonbench.zh.md)

> **Executive Summary**: **TritonBench** (ACL 2025 Findings, jointly proposed by Tsinghua University, Tianjin University, Harbin Institute of Technology, and HKUST (Guangzhou)) is the first performance-aware evaluation benchmark for **Triton DSL GPU operator generation**, comprising the real-world open-source channel **TritonBench-G** (184 tasks) and the PyTorch v2.6.0-aligned channel **TritonBench-T** (166 tasks). From an evaluation and verification (Judge) perspective, its three most forward-looking contributions are: (1) separating functional verification into **Call Accuracy** and **multi-branch tensor Execution Accuracy** (averaging 3.6 branches/task on Channel G) paired with a 16-subtype → 4-category compiler/runtime error taxonomy; (2) introducing HPC-expert-annotated Bytes/FLOPs **GPU Efficiency** (peak hardware utilization) and a multi-scale `triton.testing.do_bench` adaptive steady-state timing protocol, breaking blind reliance on human reference runtimes; and (3) conducting a **reverse quality audit** on its own 184 human reference operators, revealing that 19.6% achieve under 10% hardware utilization. At the same time, deep auditing of the paper's aggregation rules and official `EVAL/` source code exposes three major grading traps: **selection bias (averaging SpeedUp only over each model's passing subset lets a 7B SFT model at 1.56× outrank GPT-o1 at 1.14×)**, **an open-source `1_exe_acc.py` bug that compares empty `stdout` strings on unseeded random tensors**, and the lack of isolated sandboxing, clock locking, L2 flushing, anti-PyTorch-fallback checks, plus 24 memory-safety bugs in reference kernels—making TritonBench an invaluable positive and negative textbook for designing next-generation GPU graders.

---

## 1. Background & Evaluation Paradigm Shift

### 1.1 Why Conventional Code Grading Fails on GPU Operators

Traditional code benchmarks exemplified by HumanEval and MBPP revolve around a single `Pass@k` metric, verifying CPU functions by passing a handful of scalar inputs and checking return values. For **Triton GPU operators** (comprising a `@triton.jit` GPU kernel and a Python wrapper)—heavily relied upon by production inference stacks like vLLM, LightLLM, Liger-Kernel, and Unsloth—conventional grading fails along three axes:

1. **Correctness Does Not Imply Usability**: A Triton kernel that is syntactically valid and numerically accurate yet suffers from uncoalesced global memory accesses or poor block tiling can run an order of magnitude slower than native PyTorch, rendering it unusable in production.
2. **Blind Spots of Scalar and Single-Path Unit Tests**: Triton operators generally accept multi-dimensional GPU tensors (varying in shape, stride, dtype, alignment boundaries, and optional hyperparameters) and contain multiple control-flow branches (e.g., causal masking toggles, optional bias, in-place updates). Happy-path single-branch testing routinely misses branch logic errors and boundary-masking out-of-bounds faults.
3. **Relative Speedup Is Hostage to Reference Quality**: Computing $\text{SpeedUp} = t_{ref}/t_{gen}$ directly against GitHub human implementations means a poorly written reference awards inflated speedups to mediocre generated code, whereas a hand-tuned reference depresses scores for strong generations.

### 1.2 Dual-Channel Benchmark Overview & Core Empirical Landscape

TritonBench constructs two complementary channels: **TritonBench-G** (**184 real-world operators** refined from 95 GitHub repositories with >100 Stars via LLM filtering, manual refactoring/wrapper completion, and CodeBertScore deduplication; 81.0% fall in high-difficulty `d3`–`d4` tiers, concentrated in Attention 20.0%, MatMul 10.9%, LayerNorm 6.5%, and SoftMax 3.8%) and **TritonBench-T** (**166 PyTorch v2.6.0-aligned operators** built by stratified-sampling 40 high-frequency and 40 low-frequency GPU operators at The Stack v2's 45% threshold and composing valid fusion chains, yielding a smooth difficulty distribution). It also includes an 8k training/RAG corpus (4,024 CodeBertScore-deduplicated GitHub samples + 4,133 Ninetoothed compiler-synthesized samples).

Evaluated on a single NVIDIA A100 (`triton=3.1.0`, `torch>=2.5.1`) across 9 model configurations (untuned and 8k-SFT 7B/6.7B code models plus GPT-4o, Claude-3.5-Sonnet, Qwen2.5-72B, DeepSeek-R1, and GPT-o1) under zero-shot and BM25 one-shot regimes, results reveal wide capability gaps:

- **TritonBench-G**: Untuned small code models score **0.00%** across the board; frontier reasoning models reach only **14.23% / 23.91%** Exec Acc for **GPT-o1** (zero-/one-shot), **13.05% / 22.83%** for **DeepSeek-R1**, and **9.79% / 19.57%** for **Claude-3.5-Sonnet**.
- **TritonBench-T**: **DeepSeek-R1** peaks at **53.01%** zero-shot, drops to **45.78%** one-shot yet attains the highest relative speedup of **1.91×** via operator fusion; **GPT-o1** achieves **32.53% / 43.37%**.

---

## 2. Tiered Sequential Grading Pipeline & Performance Measurement Protocol (Judge Core Breakdown)

TritonBench structures its grading pipeline as a strict **four-stage funnel (static similarity → compile/call → multi-branch execution → hardware performance profiling)** so samples eliminated early never incur costly GPU benchmarking. The end-to-end grading dataflow and source-code mechanics are shown below:

```text
LLM Generated Code (.jsonl)
  │
  ├─▶ [Step 0 · Static Similarity (Channel G only, EVAL/evaluate_similarity.py)]
  │     CodeBLEU = 0.25·N-gram + 0.25·Weighted-N-gram + 0.25·AST-Syntax + 0.25·Dataflow
  │
  ├─▶ [Step 1 · Call Accuracy (0_call_acc.py, multi-GPU ProcessPoolExecutor)]
  │     1) AST-extract all imports and FunctionDefs (process_code)
  │     2) Concatenate generated code + "#"*146 delimiter + gold test function test_*()
  │     3) Run in subprocess pinned via CUDA_VISIBLE_DEVICES; returncode == 0 counts as Call Pass
  │     4) Delete failing scripts and log 16 compiler/runtime exception types for error attribution
  │
  ├─▶ [Step 2 · Execution Accuracy (1_exe_acc.py, Call Pass survivors only)]
  │     Intended semantics: Exercise all control-flow branches with random PyTorch GPU tensors (≤4 branches, mean 3.6/task),
  │                         store outputs in {"test_case_n": ...} dict, and compare entry-by-entry against reference
  │     ⚠️ Source-Audit Vulnerability: Open-source compare_python_files only checks stdout string equality between subprocesses!
  │
  └─▶ [Step 3 · Performance & Peak Hardware Efficiency (perf_{G,T} + 2_efficiency.py, Exec Pass subset only)]
        1) Run per-operator *_perf.py: sweep exponentially growing tensor scales (e.g., 2^12 .. 2^27)
        2) Measure median latency in ms via triton.testing.do_bench (quantiles=[0.5,0.8,0.2])
        3) Compute measured GB/s and TFLOPS per scale via HPC-expert formulas (Channel G only)
        4) Aggregate SpeedUp = sum(ms_ref) / sum(ms_gen)
        5) Aggregate GPU Efficiency = max(max(GB/s)/2039, max(TFLOPS)/312) × 100%
        6) Anomaly guardrails: Channel G drops eff ≥ 100% or SpeedUp ≥ 10×; Channel T drops ≥ 10× or ≤ 0.1×
```

### 2.1 Exact Definitions & Code-Level Mechanics of the Four Grading Tiers

1. **CodeBLEU Static Similarity (Channel G Only)**: Equally weights (`0.25` each) N-gram match, weighted N-gram match, AST syntax match, and dataflow match. Positioned strictly as a supplementary signal: while Table 3 shows general positive trend correlation with execution accuracy, SFT models exhibit severe overestimation (`Qwen2.5-Coder-sft` reaches 29.98 zero-shot CodeBLEU, far above GPT-o1's 16.58, yet scores only 4.89% Exec Acc vs. GPT-o1's 14.23%), proving static textual similarity can never substitute for execution verification.
2. **Call Accuracy (`0_call_acc.py`)**:
   - Uses Python `ast.parse` to extract all `Import`/`ImportFrom` and `FunctionDef` nodes and reconstructs them via `ast.unparse` (falling back to raw text if AST parsing fails), stripping natural-language explanations and special tokens (`<|im_end|>`, `<|EOT|>`);
   - Concatenates the reconstructed code with the `test_*()` block following the `#*146` delimiter in the gold file, writes a temporary `.py` script, assigns GPUs round-robin via `CUDA_VISIBLE_DEVICES`, and executes via `subprocess.run`, counting `returncode == 0` as successful Triton JIT compilation and kernel launch.
3. **Multi-Branch Tensor Execution Accuracy (`1_exe_acc.py`)**:
   - At test-generation time (Appendix D `Test Code Prompt`), the paper enforces three high-value testing contracts: (a) tensors must reside on GPU; (b) **all operator control-flow branches must be covered** while capping branches at $\le 4$ to bound runtime (averaging **3.6 branches/operator** on Channel G); and (c) trailing parameters with default values (especially `out` buffers) must not be arbitrarily overridden, with every branch's output packed into `{"test_case_1": ..., "test_case_n": ...}` for systematic checking.
4. **Relative Speedup (`SpeedUp`) & Peak Hardware Utilization (`GPU Efficiency`, `2_efficiency.py` + `performance_utils.py`)**:
   - **Multi-Scale Input Sweep**: As exemplified by `adam_update_triton_perf.py`, each operator's benchmark script sweeps an exponentially growing sequence of tensor sizes (e.g., $2^{12}$ to $2^{27}$) so tiny tensors dominated by kernel launch overhead do not distort the true hardware performance profile.
   - **Adaptive Steady-State Timing Protocol (`Performance_Metrics.get_do_bench_config`)**: When producing gold reference timings, the harness iterates $t = 1, \dots, 10$ on the largest input size, progressively increasing `triton.testing.do_bench`'s `warmup = 100 * t` ms and `rep = 1000 * t` ms (`return_mode="median"`, `quantiles=[0.5, 0.8, 0.2]`), checking whether consecutive relative drift $\frac{|ms_t - ms_{t-1}|}{|ms_{t-1}|} < 10^{-4}$ holds for 3 consecutive rounds (`max_stable_count = 3`). Many operators consequently execute hundreds of thousands of repetitions to suppress timing jitter. Notably, when `write_file.py` benchmarks *generated* kernels, it automatically overrides this loop with fixed `warmup=100, rep=1000` to cap total evaluation time.
   - **Dual Metric Formulas & Anomaly Circuit Breakers**:
     - Cross-scale relative speedup is not a simple average of per-scale ratios, but a **total-latency ratio**:
       $$\text{SpeedUp}(gen) = \frac{\sum_{s \in \mathcal{S}} t_{ref}(s)}{\sum_{s \in \mathcal{S}} t_{gen}(s)}$$
       This aggregation naturally weights larger tensor sizes more heavily, aligning closer to true hardware bottlenecks.
     - **GPU Efficiency (Early Roofline Hardware-Utilization Anchor)**: HPC experts author per-operator theoretical memory-traffic (`get_gbps`) and FLOP (`get_tflops`) analytical formulas for all 184 Channel G tasks, normalize against NVIDIA A100 SXM4 80GB theoretical peaks (**2039 GB/s** memory bandwidth, **312 TFLOPS** dense FP16/BF16 Tensor Core throughput), and take the **peak utilization** across all swept scales and both bandwidth/compute dimensions:
       $$\text{GPU Efficiency} = \max\left(\frac{\max_{s} \text{GB/s}(s)}{2039},\ \frac{\max_{s} \text{TFLOPS}(s)}{312}\right) \times 100\%$$
     - **Outlier Circuit Breakers (`2_efficiency.py`)**: Channel G asserts failure and discards samples with `efficiency >= 100%` (physically impossible, typically signaling a no-op kernel or mismatched analytical formula) or `SpeedUp >= 10×`; Channel T discards extreme outliers with `SpeedUp >= 10×` or `<= 0.1×`.

### 2.2 Benchmark Self-Audit of Its Own Reference Solutions

Before grading any LLM, TritonBench performs an exemplary **reference ground-truth audit (§3.3)**, scoring all **184 human reference operators** in TritonBench-G using its own GPU Efficiency metric. The findings are sobering:

- Mean GPU Efficiency across all 184 human reference operators is only **43.0%**;
- Fully **19.6%** of reference operators written by professional Triton developers in >100-Star GitHub repositories achieve **below 10%** peak hardware utilization on an A100!

This empirical audit proves that in system-performance benchmarks, human reference implementations are neither theoretically optimal nor internally consistent in quality. Reporting only relative `SpeedUp` against references severely contaminates evaluation signals with reference-efficiency variance; only anchoring to physical hardware limits (via GPU Efficiency or the Speed-of-Light roofline later formalized in [SOL-ExecBench](./sol-execbench.md)) yields an objective, stable yardstick.

### 2.3 16-Type Fine-Grained Error Attribution Taxonomy (Appendix C)

To diagnose whether models stumble on DSL syntax or GPU parallel logic, the authors capture all compiler and runtime exceptions raised across Call and Execution stages and aggregate **16 atomic error types → 4 macro categories**:

| Top-Level Category | Included Atomic Error Types (16 Total) | Diagnostic Signal |
| :--- | :--- | :--- |
| **Syntax** | `SyntaxError`, `IndentationError` | Basic formatting errors, truncation, or interference from pasted retrieval snippets |
| **Attr&Type** | `AttributeError`, `TypeError`, `NotImplementedError` | Triton API version mismatch (e.g., hallucinated `tl.*` methods) and tensor/scalar type mismatches |
| **Name&Ref** | `NameError`, `KeyError`, `IndexError`, `ModuleNotFoundError`, `ImportError` | Undefined symbol references, hallucinated external/private imports, grid/dimension indexing out-of-bounds |
| **Run&Logc** | `ValueError`, `ZeroDivisionError`, `RuntimeError`, `RecursionError`, `AssertionError`, `CompilationError`, `ResultsError` | Triton JIT compile-time semantic faults, CUDA runtime crashes, and numerical divergence from reference (`ResultsError`) |

---

## 3. Main Results & Deep Evaluation Insights from the Error Spectrum

### 3.1 Core Comparison Table (TritonBench-G vs. TritonBench-T, Zero-shot / One-shot)

| Model | G: CodeBLEU | G: Call / Exec Acc (%) | G: SpeedUp / GPU Eff | T: Call / Exec Acc (%) | T: SpeedUp (×) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Qwen2.5-Coder (7B) | 9.19 / 14.54 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00 / 0.00 |
| DeepSeek-Coder (6.7B) | 9.38 / 14.52 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 1.81, 1.81 | 0.00 / 0.94 |
| Qwen2.5-Coder-sft (7B) | **29.98** / 25.96 | 4.89, 4.89 / 10.87, 10.87 | **1.56**, **51.71%** / **1.22**, **46.70%** | 17.47, 17.47 / 16.27, 15.67 | **0.98** / 0.92 |
| DeepSeek-Coder-sft (6.7B) | 25.52 / **30.34** | 9.78, 9.87\* / 11.96, 11.96 | 1.03, 47.68% / 1.11, 42.26% | 19.28, 19.28 / 18.67, 16.26 | 0.91 / 0.85 |
| GPT-4o | 9.87 / 20.67 | 10.87, 10.33 / 17.93, 16.84 | 0.97, 48.80% / 1.19, **53.33%** | 36.75, 36.75 / 32.53, 32.53 | 0.98 / 0.94 |
| Claude-3.5-Sonnet | 12.46 / 22.48 | 10.33, 9.79 / 20.11, 19.57 | 0.90, **59.31%** / **1.54**, 49.32% | 29.52, 29.52 / 37.95, 33.70 | 0.93 / 0.89 |
| Qwen2.5-72B | 14.86 / 26.25 | 11.41, 10.87 / 16.85, 16.31 | 0.96, 23.28% / 1.19, 49.40% | 30.12, 30.12 / 22.89, 16.30 | 1.07 / 0.92 |
| DeepSeek-R1 (685B) | **19.96** / 22.64 | 13.59, 13.05 / 22.83, 22.83 | **1.11**, 44.83% / 1.22, 46.70% | **53.01**, **53.01** / **45.78**, **45.78** | 1.03 / **1.91** |
| GPT-o1 | 16.58 / **29.70** | **15.22**, **14.23** / **23.91**, **23.91** | 0.92, 54.25% / 1.14, 46.37% | 32.53, 32.53 / 43.37, 43.37 | **1.21** / 1.10 |

> \*Note: Original Table 3 prints zero-shot `DeepSeek-Coder-sft` Call Acc as `9.78` and Exec Acc as `9.87` (likely a typo; faithfully preserved and annotated).

### 3.2 Four Core Evaluation Insights

1. **Selection Bias in Conditional Performance Metrics Completely Distorts Cross-Model Rankings**: The most glaring anomaly in Table 3 is that zero-shot `Qwen2.5-Coder-sft` (passing only **4.89%**, roughly 9 trivial operators) tops the entire leaderboard in **SpeedUp (1.56×)** and reaches **51.71% GPU Eff**, outranking `GPT-o1` (0.92× SpeedUp at nearly 3× the pass rate, 14.23%). Likewise, zero-shot `Claude-3.5-Sonnet` posts 59.31% GPU Eff, which drops to 49.32% once one-shot doubles its pass rate to 19.57%. As the authors candidly note in §5.2, averaging performance solely over each model's own passing subset systematically rewards weak models that pass only easy tasks.
2. **Dual Interpretation of Near-Identical Call Acc and Exec Acc**: For almost every model across both channels, the gap between Call Acc and Exec Acc is under 1 percentage point (they are identical for one-shot GPT-o1 at 23.91% and DeepSeek-R1 at 22.83% on Channel G, and identical across all models under zero-shot on Channel T). While the paper interprets this as showing that once Triton compilation and launch succeed, numerical discrepancies are rare, our source-code audit below underscores why assertion strictness must also be scrutinized closely.
3. **Structural Error-Spectrum Shift Induced by One-Shot Retrieval (Tables 5 & 6)**:
   - On Channel G, moving from zero-shot to one-shot cuts `Run&Logc` from **39.34% down to 21.85%** for DeepSeek-R1 (and from **23.03% down to 11.81%** for GPT-o1), yet simultaneously drives `Name&Ref` up to **35.76%** and **43.06%** and multiplies `Syntax` errors to **9.27%** and **20.83%**.
   - On Channel T, cross-source retrieval (GitHub corpus applied to PyTorch tasks) similarly reduces `Run&Logc` (DeepSeek-R1: 53.61% → 42.45%; GPT-o1: 42.11% → 27.27%) while pushing up `Name&Ref` (14.43% → 20.75%; 7.52% → 22.22%), pulling down overall accuracy for DeepSeek-R1 (-7.23%), Qwen2.5-72B (-13.82%), and most other models.
4. **Genuine Speedup Dividends from Operator Fusion**: On Channel T, one-shot DeepSeek-R1 achieves a **1.91×** mean speedup primarily by fusing sequential PyTorch operations into a single Triton kernel, eliminating intermediate HBM read/write round trips.

---

## 4. Deep Grader Audit: Open-Source Script Bugs, Safety Vulnerabilities & Evaluation Blind Spots

First-hand auditing of the official `thunlp/TritonBench` codebase and community Issues reveals five hard engineering flaws in this pioneering benchmark's **grader rigor and anti-cheating defenses**:

1. **Empty-`stdout` False-Pass Bug in Open-Source `1_exe_acc.py` (Cross-Verified via Source Code & Issue #7)**:
   - The core verification function `compare_python_files(file1, file2)` in both `EVAL/eval_G/1_exe_acc.py` and `eval_T/1_exe_acc.py` executes the generated and reference scripts in separate subprocesses and simply returns `output1 == output2` (comparing their captured `stdout` strings).
   - Inspecting the test tails of `data/TritonBench_G_v1/adam_update_triton.py`, `add_example.py`, and `data/TritonBench_T_v1/add.py` shows that the tests only assign `result_gold = test_*()`, **never calling `print()`, and never seeding `torch.randn(...)`!** Running the open-source `1_exe_acc.py` verbatim therefore evaluates `"" == ""` as `True` for any two silent scripts (on top of residual bugs such as a hardcoded `py_folder = "data/TritonBench_G_v1/"` on line 9 of `eval_T/0_call_acc.py` and `if py_files == 0:` comparing a list to an integer on lines 93/100 of `1_exe_acc.py`). This is a stark warning that drift can exist between a paper's internal experimental harness and its cleaned public release: **never trust an open-source eval harness without running meta-tests.**
2. **24 Out-of-Bounds Memory Bugs & Data Races in Reference Kernels and Test Fixtures (Verified via Issues #10–#15)**:
   - External researchers scanning `data/TritonBench_G_v1` under NVIDIA Compute Sanitizer and Triton-Sanitizer confirmed **24 gold reference operators with genuine illegal GPU memory accesses** (e.g., `token_attn_mistral.py`, `chunk_gla_fwd.py`, `layer_norm_triton.py`, `matmul_triton2.py`), plus several attention/KV-cache test fixtures where multiple batch items share identical `b_start_loc` / `DestLoc` offsets, triggering parallel GPU write races. Without sanitizers enabled, out-of-bounds accesses often fail to crash while silently corrupting memory, directly undermining grading determinism.
3. **Missing Anti-Cheating & Anti-PyTorch-Fallback Checks**:
   - The harness performs neither static AST checks nor runtime CUDA kernel tracing (e.g., CUPTI/Nsight/PyTorch Profiler) to confirm that the submitted function actually launches a compiled `@triton.jit` kernel rather than bypassing Triton inside the wrapper via `torch.nn.functional.*` or `torch.matmul`. Likewise, `0_call_acc.py` simply concatenates and runs untrusted code without process sandboxing or test-context tamper protection (cf. the strict isolation and anti-cheating layers in [KernelBench](./kernelbench.md) and [SOL-ExecBench](./sol-execbench.md)).
4. **Asymmetric Timing Configuration & Hardware-Environment Drift**:
   - `perf_G/performance_utils.py` runs an adaptive convergence loop for reference kernels (`warmup` up to 1000 ms, `rep` up to 10000 ms until relative change $<10^{-4}$ for 3 consecutive iterations), whereas `write_file.py` hardcodes fixed `warmup=100, rep=1000` when benchmarking generated code—creating an asymmetric timing protocol between reference and candidate implementations. Furthermore, GPU clocks are unlocked, L2 cache is not flushed between timed iterations, and `2_efficiency.py` hardcodes A100 80GB SXM peaks (`2039 GB/s`, `312 TFLOPS`), preventing portable migration to H100/B200 or A100 PCIe GPUs.
5. **Conditional Metric Aggregation Lacking a Common Full-Set Denominator**:
   - SpeedUp and GPU Efficiency are averaged strictly over each model's own passing subset, and `2_efficiency.py` simply executes `continue` to silently drop tasks hitting `eff >= 100` or `SpeedUp >= 10` rather than recording them as anomalous failures, stripping cross-model performance comparisons of a shared denominator.

---

## Takeaways for Evaluation & Auditing (Judge)

### 5.1 Eradicate Performance Selection Bias via Full-Set Joint Metrics (`fast_p` / Zero-Imputed Aggregation)

- **Paper Anchor**: In TritonBench Table 3, `Qwen2.5-Coder-sft` (passing only 4.89% of easy tasks) achieves a higher conditional mean SpeedUp (1.56×) and competitive GPU Efficiency (51.71%) over `GPT-o1` (0.92× / 54.25% at nearly 3× the pass rate)—a classic easy-subset survivorship bias acknowledged by the authors themselves.
- **Actionable Practice**: When auditing or designing any joint "correctness + performance" benchmark, **strictly prohibit reporting conditional mean performance over each model's private passing subset as a headline leaderboard metric.** Enforce one or a combination of the following:
  1. **Zero-Imputed Full-Set Aggregation**: Assign 0 performance to tasks that fail functional checks or trigger anomaly circuit breakers (e.g., expected full-set efficiency $\frac{1}{N}\sum_{i=1}^N \mathbb{I}[\text{pass}_i]\cdot \text{Eff}_i$), or adopt [KernelBench](./kernelbench.md)'s `fast_p` (fraction of all tasks both correct and achieving speedup $\ge p$) and [SOL-ExecBench](./sol-execbench.md)'s SOL Score;
  2. **Matched-Subset Pairwise Comparison**: When comparing the pure optimization prowess of Models A and B, compute geometric-mean speedup strictly over their **shared passing intersection** and explicitly report intersection cardinality $|S_A \cap S_B|$;
  3. **Difficulty-Stratified Reporting**: Decouple pass rate and efficiency across `d1`–`d5` buckets so weak models cannot inflate apparent efficiency via `d1`/`d2` tasks.
- **Scope & Pitfalls**: When overall pass rates are very low (<5%), zero-imputed full-set metrics are dominated by correctness and mask optimization differences. Best practice is **full-set joint metrics on the primary leaderboard (preventing selection bias) paired with matched-subset geometric means in diagnostic tables (isolating optimization skill).**

### 5.2 Establish a Dual Yardstick: "Physical Hardware-Limit Anchoring + Reverse Reference Auditing"

- **Paper Anchor**: Using HPC-expert Bytes/FLOPs formulas to compute A100 peak hardware utilization (GPU Efficiency), TritonBench audited its own 184 human reference operators and uncovered a mean utilization of only 43.0%, with **19.6% of human references sitting below 10%**.
- **Actionable Practice**: When vetting any performance-optimization benchmark (GPU kernels, SQL query optimization, compiler passes, distributed collectives), require a mandatory **"Reference Ground-Truth Health Audit"**:
  1. Score every built-in reference implementation against physical hardware rooflines (peak HBM bandwidth and peak compute) or best-in-class vendor libraries (cuBLAS/cuDNN/FlashAttention) to expose the fraction of weak references;
  2. Upgrade the primary efficiency yardstick from "speedup over uneven human code" to **"attainment ratio relative to physical hardware limits (SOL / GPU Efficiency)"**;
  3. Query hardware peak parameters dynamically at runtime (via `torch.cuda.get_device_properties` plus calibration microbenchmarks) instead of hardcoding single-SKU constants (like `2039` / `312`) into grading scripts.
- **Scope & Pitfalls**: Hand-authoring analytical Bytes/FLOPs formulas per operator is labor-intensive and error-prone on dynamically sparse or branch-heavy kernels (e.g., `FLOPS = 2 * p.numel()` in `adam_update_triton_perf.py` is only a rough approximation). For complex kernels, cross-check analytical formulas with hardware performance counters (NCU / Roofline Profiler) or automated memory-traffic lower-bound analyzers.

### 5.3 Mandate Grader Meta-Testing (Mutation Testing) to Prevent Silent Harness False Passes

- **Paper Anchor**: Source auditing of `EVAL/eval_{G,T}/1_exe_acc.py` exposed `stdout == stdout` empty-string false passes, unprinted test outputs with unseeded random tensors, and channel-path copy-paste bugs, while community sanitizer runs revealed 24 reference memory-corruption bugs and data races.
- **Actionable Practice**: Before any Judge pipeline is released or deployed for automated scoring, it must pass **four mandatory Harness Self-Checks (Mutation Tests)**:
  1. **Gold-vs.-Gold Determinism Check**: Run the gold reference twice under a fixed RNG seed and assert non-empty outputs that reproduce 100% within strict tolerances;
  2. **Adversarial Sabotage / Negative Mutation Suite**: Feed five deliberately broken candidates into the grader—(a) empty/no-op `pass` body, (b) all-zero / all-NaN / wrong-shape tensor returns, (c) passing the first two branches while returning corrupted values on branch 3, (d) sneaking calls to native PyTorch operators instead of a custom kernel, and (e) kernels with deliberate out-of-bounds memory accesses—and **assert a strict 0% pass rate across all five classes.** Any empty-`stdout` loophole fails check (a) immediately;
  3. **Multi-Branch Dictionary Numerical Verification**: Execute reference and candidate in isolated processes against identical pre-materialized or deterministically seeded input tensors, checking dtype, shape, absence of NaN/Inf, and `torch.allclose(rtol, atol)` across every key `test_case_1..k`;
  4. **Sanitizer Screening**: Run `compute-sanitizer` on functionally passing GPU kernels to intercept illegal memory accesses and data races that cause silent corruption.
- **Scope & Pitfalls**: Because `compute-sanitizer` inflates GPU execution time heavily (often 5–20×), enable it **exclusively during correctness verification on small/medium shapes** and never during `do_bench` performance timing.

### 5.4 Enforce Hard-Isolated GPU Sandboxes Combining Anti-Cheating with Hardware-Deterministic Timing

- **Paper Anchor**: TritonBench exhibits classic early-benchmark timing flaws—asymmetric `warmup/rep` schedules between references (adaptive) and candidates (hardcoded `100/1000`), no L2 flushing, unlocked GPU clocks, and no anti-PyTorch-fallback checks—yet also pioneers valuable design genes: multi-scale tensor sweeps, `<1e-4` 3-round convergence checks, and physical-limit circuit breakers (`eff >= 100%` rejection).
- **Actionable Practice**: Combine TritonBench's positive mechanisms with hard lessons from its gaps into four iron rules for next-generation GPU graders:
  1. **Symmetric Steady-State Timing**: Run reference and candidate kernels with identical `do_bench` parameters and input tensor sequences, performing an explicit **L2 cache flush** before each timed iteration (e.g., `zero_()` on a buffer exceeding L2 capacity so small tensors cannot sit warm in L2 and report inflated bandwidth);
  2. **Clock Locking & Hardware Isolation**: Lock GPU SM and memory clocks to eliminate boost/thermal throttling drift, and forbid concurrent multi-job timing on a shared GPU;
  3. **Authentic Kernel-Launch Verification**: Combine static AST bans with runtime Profiler / CUDA launch hooks to verify that the submitted wrapper genuinely executes a compiled target-DSL kernel rather than delegating core compute to `torch.*`;
  4. **Treat Physical-Limit Violations as Audit Alarms, Not Silent Skips**: Whenever measured utilization exceeds 100% or speedup spikes implausibly (>10×), raise a high-priority **cheating/timing-bug alert** for manual inspection and score as failed—never silently `continue` past it in averages.
- **Scope & Pitfalls**: For fused operators legitimately involving lightweight host tensor utilities, anti-PyTorch-fallback rules should permit benign metadata/allocation calls (`empty`, `contiguous`, shape views) while blocking host-library substitution of core numerical compute, avoiding false rejections of compliant solutions.

### 5.5 Leverage Stratified Error-Spectrum Attribution for Fine-Grained RAG & Agent Diagnostics

- **Paper Anchor**: By collapsing 16 compiler/runtime exception types into 4 macro tiers, TritonBench pinpointed why one-shot retrieval simultaneously lowers `Run&Logc` while driving up `Name&Ref` and `Syntax` errors—directly explaining why cross-source RAG cost DeepSeek-R1 7.23 points on Channel T.
- **Actionable Practice**: Rather than emitting opaque binary `0/1` scores, every Judge run should produce a **structured Error Taxonomy Profile** attributing failures sequentially across "Parsing/Syntax → API/Type Contract → Symbol/Dependency Reference → Compile/Runtime/Numerical Logic → Memory Safety / Performance Target." When iterating on prompts, RAG pipelines, or agentic self-reflection loops, tracking error-mass migration across tiers immediately flags regressions that "fix logic bugs at the cost of symbol contamination."
- **Scope & Pitfalls**: Logging only the first raised exception lets upstream syntax errors mask downstream logical defects (e.g., GPT-o1's 24% syntax error rate artificially depresses its conditional `Run&Logc` share). For cross-model error-spectrum comparisons, report **absolute failure rates using the full task set as denominator**, not just conditional percentages among failed tasks.

---

## References & Provenance

- Source collection entry: [09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md) (Item 2)
- Full paper (ACL 2025 Findings): [TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators (arXiv:2502.14752)](https://arxiv.org/abs/2502.14752)
- Official codebase & evaluation scripts: [thunlp/TritonBench](https://github.com/thunlp/TritonBench) (audited scripts: `EVAL/eval_{G,T}/{0_call_acc,1_exe_acc,2_efficiency}.py`, `performance_metrics/perf_G/performance_utils.py`, `perf_G/run_bench/write_file.py`)
- Official dataset collection: [HuggingFace TritonBench Collection](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)
- Verification scope: Full verification of the arXiv HTML text (§1–§7, Tables 1–6, and all prompts and error taxonomies in Appendices A–D), all core evaluation and timing scripts in the official repository, and public GitHub audit Issues (#7 empty-`stdout` bug in `1_exe_acc.py` and #10–#15 out-of-bounds memory/data-race verification reports).
