---
title: 'DataSciBench: An LLM Agent Benchmark for Data Science'
short_name: DataSciBench
year: 2025
authors: Dan Zhang, Sining Zhoubian, Min Cai, Fengzu Li, Lekang Yang, Wei Wang, Tianjiao Dong, Ziniu Hu, Jie Tang, Yisong Yue (Tsinghua University, Zhipu AI, UC Berkeley, Caltech)
tags:
- Deterministic Verification
- Solvability & Grader Self-Checks
- Statistical Robustness & Anti-Drift
category: 04-data-analysis-benchmark
one_liner: Auditing DataSciBench's TFC verification, SR/CR/VLM metrics, and repository code to uncover scale mismatches, denominator bugs, and vacuous assertions.
links:
  paper: https://arxiv.org/abs/2502.13897
  site: https://datascibench.github.io/
  dataset: https://huggingface.co/datasets/zd21/DataSciBench
  code: https://github.com/THUDM/DataSciBench
---

# DataSciBench: An LLM Agent Benchmark for Data Science

**English** | [中文](./datascibench.zh.md)

> **Executive Summary**: **DataSciBench** (Tsinghua University, Zhipu AI, UC Berkeley, and Caltech; arXiv February 2025) replaces pure black-box LLM-as-a-Judge grading on multi-step data science pipelines with a hybrid **Task–Function–Code (TFC) programmatic verification framework**: decomposing 222 tasks into **519 ground-truth TFC checkpoints** and **25 standardized aggregate functions**, combining coarse-grained **SR (unbiased `Pass@1` over 10 runs)** and **CR (0/1/2 step-level completion rate)** (*note: first-hand verification of both paper and source confirms the metrics are SR and CR, with no CVR abbreviation*) with **5 representative aggregate functions (`F1`–`F5`)** and **VLM-as-a-judge (`gpt-4o-mini` 0–5 visual comparison)** across **23 evaluated models**. Alongside detailing its multi-granularity judging architecture and empirical results, this note conducts a line-by-line audit of `THUDM/DataSciBench`'s official grading scripts (`calculate_final_metric.py`, `cr_evaluator.py`, `vlm_utils.py`, and `metric.yaml`), uncovering **five cautionary grader-engineering bugs**: a 20$\times$ scale mismatch mixing 0–5 `S_VLM` directly into a 0–100 sum, a script denominator error on the 55 self-curated tasks causing mathematically impossible `CR < SR` inversions in Table 5, a `temperature=1.0` VLM judge that penalizes helpful data labels on superior charts, a tautologically true Matplotlib `get_title() is not None` check, and 65%-weighted `CR` partial credit inflating scores for non-crashing wrong outputs.

## 1. Overview of the TFC Multi-Granularity Hybrid Judging Architecture

Seeking a middle ground between drifting black-box LLM judges and brittle terminal exact-match checks inadequate for multi-step pipelines, DataSciBench builds a three-layer evaluation stack anchored on **executable programmatic rules**, augmented by **VLM visual comparison** and **human cross-verified ground truth**:

```text
+-----------------------------------------------------------------------------------------+
|             DataSciBench TFC Multi-Granularity Judging Pipeline (Audited)               |
+-----------------------------------------------------------------------------------------+
|  Evaluated Model (23 LLMs) -> MetaGPT Data Interpreter (n=10 independent runs / prompt) |
|        |                                                                                |
|        v  Outputs hierarchical DAG plan (JSON) + step code + files (.csv/.png/.pdf/.h5) |
|  +-----------------------------------------------------------------------------------+  |
|  | [Judge Layer 1: TFC Deterministic Rules (519 test cases, 25 aggregate functions)] |  |
|  |   - BCB-167 tasks: Native unittest suite + TMC-list Python assertion functions    |  |
|  |   - Self-55 tasks: Compare deliverables vs. human-verified GT (Table 4 -> 0/1)    |  |
|  |   - Step 3-tier score (CR): Missing/crash=0 | Runs but fails GT=1 | Passes GT=2   |  |
|  +-----------------------------------------------------------------------------------+  |
|  | [Judge Layer 2: VLM-as-a-Judge Chart Comparison (src/vlm_utils.py)]               |  |
|  |   - Model: gpt-4o-mini (temperature=1.0, up to 5 retries -> "### Total Score:x/5")|  |
|  |   - 5 binary items (+1 each): Data / Axes & Scales / Elements / Legend / Layout   |  |
|  +-----------------------------------------------------------------------------------+  |
|        |                                                                                |
|        v  Metric Aggregation Layer (Eq. 2-4 & calculate_final_metric.py)                |
|   Coarse: CR = sum(s_t) / (2T),   SR = E[1 - C(n-c,1)/C(n,1)] = E[c / 10]               |
|   Fine:   F1(Data Qual), F2(Plot Valid), F3(Data Acc), F4(Vis Comp), F5(Model Acc), VLM |
|   Total:  Score = 0.05 * sum(F_1..F_5) + 0.05 * S_VLM + 0.05 * SR + 0.65 * CR           |
+-----------------------------------------------------------------------------------------+
```

## 2. Metric Formulation, Programmatic Rules & VLM-as-a-Judge Protocol

### 2.1 Mathematical Definitions of Coarse (SR & CR) and Fine-Grained Metrics

1. **Completion Rate (CR, Eq. 2)**: Extending Data Interpreter's step-level scoring, each of the $T$ TFC checkpoints in $\mathbf{R}$ receives a three-tier score $s_t \in \{0, 1, 2\}$—`missing` (0), `fail` (0), `success-non-compliant` (executes without error yet fails GT check, **1 point**), or `success-compliant` (executes and passes GT check, **2 points**)—normalized as:

   $$\mathrm{CR} = \frac{\sum_{t=1}^{T} s_t}{2 T}$$

2. **Success Rate (SR, Eq. 3)**: Following Codex's unbiased `Pass@k` estimator over $n=10$ independent runs with $k=1$, where $c$ counts runs passing **all** TFC checks in $\mathbf{R}$:

   $$\mathrm{SR} = \mathbb{E}_{\text{Prompts}}\!\left[1 - \frac{\binom{n - c}{k}}{\binom{n}{k}}\right] = \mathbb{E}_{\text{Prompts}}\!\left[\frac{c}{10}\right]$$

3. **Programmatic Verification Rulebook (Appendix A.4 Table 4)**: Outputs from the 25 aggregate functions are deterministically mapped to boolean `0/1` verdicts; the table below summarizes all 12 canonical rules disclosed in Table 4:

| Aggregate Function | Subtask Verified | Output Type | Verification Rule (Comparison) | Requires GT | Hard Threshold |
| :--- | :--- | :---: | :--- | :---: | :---: |
| Mean Squared Error / Data Quality (Loss) | Compute MSE / Loss | Decimal | $\le \text{GT} \Rightarrow 1$; $> \text{GT} \Rightarrow 0$ | Yes | — |
| Data Cleaning Completeness | Post-clean row/col count | Integer | $== \text{GT} \Rightarrow 1$; $\neq \text{GT} \Rightarrow 0$ | Yes | — |
| Data Cleaning Completeness | Remaining null count | Integer | $== 0 \Rightarrow 1$; $> 0 \Rightarrow 0$ | Yes | — |
| Data Quality Score / Data Completeness | Outlier count / null ratio | Int / Dec | $== \text{GT} \Rightarrow 1$; $\neq \text{GT} \Rightarrow 0$ | Yes | — |
| Silhouette Score | Clustering Silhouette | Decimal | $\ge \text{GT} \Rightarrow 1$; $< \text{GT} \Rightarrow 0$ | Yes | `0.5` |
| Model Accuracy / $R^2$ / Association Conf. | F1 / Acc / $R^2$ / Confidence | Decimal | $\ge \text{GT}$ or threshold check $\Rightarrow 1$ | Yes | `0.9` |
| Data Accuracy | Statistical accuracy MSE | Decimal | Threshold check $\Rightarrow 1/0$ | Yes | `0.05` |

4. **Six Representative Fine-Grained Metrics & Composite Score (Eq. 4)**: Five cross-task aggregate functions—`F1` (Data Quality Score), `F2` (Plot Validity), `F3` (Data Accuracy), `F4` (Visualization Completeness, checking image file existence only), and `F5` (Model Accuracy)—are combined with `S_VLM` (0–5 scale) into a single weighted composite score:

   $$\mathrm{Score} = 0.05 \sum_{i=1}^{5} \mathrm{F}_i + 0.05\,\mathrm{S}_{\mathrm{VLM}} + 0.05\,\mathrm{SR} + 0.65\,\mathrm{CR}$$

### 2.2 Human Ground-Truth Auditing & VLM-as-a-Judge Visual Protocol

- **Dual-Track Human GT Verification (Section 3.3)**: For the 167 BCB-sourced tasks, native `unittest` suites are executed and human-verified to freeze GT; for the 55 self-curated tasks lacking pre-existing unit tests, strong-LLM multi-run self-consistency outputs are inspected item by item by **6 paper authors** (task type, evaluation function, check code, and output), with ambiguous cases routed to **3-author cross-verification**.
- **VLM-as-a-Judge Visual Protocol (Appendix A.10 & `src/vlm_utils.py`)**: Base64-encoded **GT Reference Image A** and **Candidate Image B** are jointly passed to `gpt-4o-mini`, instructed to award 0 or 1 across five criteria and emit `### Explanation:` plus `### Total Score: x/5`:

| VLM Visual Criterion (+1 each) | Explicit Prompt Requirement (`src/vlm_utils.py`) | Empirical False-Negative / True-Catch Behavior (Appendix A.10) |
| :--- | :--- | :--- |
| **1. Data Representation Consistency** | Underlying data point values and data range match exactly | **Accurate Catch** (Ex. 3): `o1-mini` plots only a narrow forecast slice without actual ground-truth curve $\to$ 0 |
| **2. Axis Labels and Scales** | X/Y axis labels, units, and scale (linear/log) match | **Accurate Catch** (Ex. 3): Mismatched date range and tick spacing $\to$ 0 |
| **3. Graphical Elements** | Lines, bars, markers, line widths, and color palette match | **Over-Strict Risk**: Legitimate styling choices (e.g., solid blue vs. dashed red) incur deductions |
| **4. Legend and Annotations** | Legend, title, and text/value annotations match reference | **Empirical False Negative** (Ex. 1): `Claude-3.5-Sonnet` adds clear dollar value labels atop bars and gets penalized to 0 because GT omitted labels |
| **5. Chart Dimensions and Layout** | Canvas width/height, aspect ratio, and overall layout match | **Empirical Over-Strictness** (Ex. 2): `CodeLlama-13B` matches values/labels/legend perfectly yet loses a point (4/5) solely for aspect ratio |

## 3. Line-by-Line Open-Source Grader Audit: Five Engineering Hazards

Auditing Tables 2 and 5 directly against `THUDM/DataSciBench`'s official evaluation scripts reveals five high-value cautionary implementation defects:

| Audit ID & Defect Class | Exact Source / Paper Location | Verified Evidence & Quantified Impact |
| :--- | :--- | :--- |
| **#1 20$\times$ Scale Mismatch in Composite Score** | Paper Eq. (4) & Table 2 | `F1–F5`, `SR`, and `CR` lie on a **0–100 percentage scale**, whereas `S_VLM` lies on a **0–5 scale**, yet Eq. (4) adds all terms with identical weight `0.05`! Checking Table 2 `GPT-4o`: $0.05 \times (75.93+56.14+69.33+71.35+57.67) + 0.05 \times 3.91 + 0.05 \times 66.31 + 0.65 \times 68.44 = 64.518 \approx 64.51$, **matching the published number exactly**. A perfect VLM score contributes just `0.25` points (0.25%) rather than the nominal 5%. |
| **#2 Denominator Bug Causing Impossible `CR < SR`** | `evaluation_results/calculate_final_metric.py` L157 & L145; Table 5 | By mathematical definition, any run passing all checks (counted in `SR`) has `CR = 1`, so **$\mathrm{CR} \ge \mathrm{SR}$ must hold identically**. Yet Table 5 reports **`CR = 17.89% < SR = 19.82%`** for `GPT-4o` (and four other models including GLM-4-Flash, Llama-3.1-8B, and Qwen2.5-7B)! Line 157 reveals the root cause: `avg_cr = total_cr / (TOTAL_NUM_FUNC * 10) * 100` divides summed prompt-level CR across 55 prompts by total function count `167 * 10` instead of `55 * 10` (depressing self-curated CR by ~3$\times$); line 145 also compares integer counter `success_dict[key] == "Success"`, pinning `dl_pass` permanently to 0. |
| **#3 High-Temperature VLM Judge & Pixel-Identity Bias** | `src/vlm_utils.py` L40 & L53; Appendix A.10 Ex. #1 | Calls `gpt-4o-mini` at **`temperature = 1.0`** (high stochastic variance) with a leftover system prompt `"Help me with my math homework!"`. Worse, Appendix A.10 Ex. 1 penalizes `Claude-3.5-Sonnet` to **0** on Legend & Annotations for helpfully annotating bar heights with exact dollar values absent from GT—demonstrating systematic false negatives from single-reference pixel-identity grading. |
| **#4 Vacuously True Matplotlib Assertion Trap** | `metric/bcb1011/metric.yaml` L9–11 | `bar_plot_visibility` checks `ax_output.get_title() is not None and ax_output.get_xlabel() is not None and ax_output.get_ylabel() is not None`—yet Matplotlib returns empty string `""`, never `None`, when titles or axis labels are missing, making the check **return `True` even on completely unlabeled blank axes**! |
| **#5 65%-Weighted `CR` Inflates Non-Crashing Errors & Sparse `F2`** | Eq. (4); `src/evaluator/cr_evaluator.py`; `calculate_final_metric.py` L61 | `CR` grants 50% credit to steps that run without throwing exceptions even when GT checks fail, and commands **65%** of total `Score` (`SR` gets only 5%), inflating models that pass boilerplate cleaning yet fail core conclusions; meanwhile `F2_NUM_FUNC = 1` on the 55 self-curated tasks leaves 21/23 models at `0.00%` in Table 5. |

## 4. 23-Model Results & Error-Attribution Analysis

### 4.1 Model Groups, Fine-Grained Breakdowns & Source-Split Comparison (Tables 2, 5, and 6)

| Model (Group) | Full SR / CR (%) | VLM | F1 / F2 / F3 / F4 / F5 (%) | **Full Score** | **BCB-167 SR** | **Self-55 SR / CR** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o-2024-05-13** (API) | **66.31 / 68.44** | **3.91** | 75.93 / 56.14 / 69.33 / 71.35 / 57.67 | **64.51** | **81.62** | **19.82 / 17.89*** |
| **DeepSeek-Coder-33B** (Open Code) | 55.86 / 61.23 | 2.29 | 65.66 / 47.11 / 58.17 / 61.65 / 48.60 | **56.76** | 70.12 | 12.55 / 13.53 |
| **GPT-4-Turbo** (API) | 51.93 / 58.87 | 3.09 | 62.30 / 41.62 / 57.75 / 60.25 / 50.75 | 54.65 | 63.35 | 17.27 / 17.36 |
| **GPT-4o-mini** (API) | 50.63 / 57.78 | 3.05 | 60.30 / 48.02 / 57.84 / 59.24 / 53.54 | 54.18 | 63.11 | 12.73 / 17.35 |
| **Claude-3.5-Sonnet** (API) | 47.48 / 58.11 | 2.14 | 49.07 / 36.94 / 55.84 / 52.87 / 46.04 | 52.29 | 60.48 | 8.00 / 11.12 |
| **Qwen2.5-Coder-7B** (Open Code) | 45.18 / 53.11 | 1.48 | 51.58 / 43.21 / 43.87 / 42.50 / 35.23 | 47.67 | 58.02 | 6.18 / 7.87 |
| **Qwen2.5-7B-Instruct** (Open Gen) | 43.83 / 50.74 | 1.43 | 51.18 / 36.41 / 47.25 / 45.24 / 34.77 | 45.99 | 54.43 | 11.64 / 10.11* |
| **o1-mini** (API Reasoning) | 29.77 / 45.26 | 2.87 | 44.63 / 19.27 / 36.01 / 30.94 / 23.81 | 38.78 | 35.15 | 13.45 / 15.43 |
| **CodeLlama-13B** (Open Code) | 10.49 / 14.64 | 0.04 | 11.67 / 11.34 / 9.43 / 14.43 / 5.15 | 12.64 | 13.71 | 0.73 / 0.50* |
| **CodeLlama-34B** (Open Code) | 0.90 / 1.47 | 0.00 | 1.02 / 0.84 / 1.98 / 1.54 / 1.19 | 1.33 | 1.20 | 0.00 / 0.03 |

> **Table Note**: Entries marked `*` indicate the denominator-bug `CR < SR` inversions isolated in Audit #2 above. Cross-model analysis yields four core findings: (1) **Sharp API divergence on hard tasks**—`Claude-3.5-Sonnet` drops to `8.00%` SR on Self-55 (less than half of `GPT-4o`'s `19.82%`); (2) **Classic "High CR / Low SR" mismatch on `o1-mini`** (`45.26%` CR vs. `29.77%` SR, a 15.5 pp gap), traced in Appendix B.2 to verbose preprocessing code that forgets to `return` required Matplotlib objects, omits `sklearn.cluster.KMeans`, or drops `import` lines; (3) **Strong cross-benchmark correlation with unique failure resolution (Table 3)**—high correlation with LiveCodeBench ($r=0.853, \rho=0.673$) and BigCodeBench ($r=0.823, \rho=0.808$), yet exposing abrupt drops on `Meta-Llama-3-8B` and `CodeLlama-34B` unseen in single-function coding benchmarks; and (4) **Symmetric single-reference VLM trade-offs (Appendix A.10)**—false penalty on `Claude`'s helpful bar labels (Ex. 1) alongside accurate `0/5` rejection of `o1-mini`'s missing actual-vs-forecast curve (Ex. 3).

### 4.2 Framework-Coupled Failures vs. Intrinsic Data Science Errors (Appendix B)

Appendix B divides failures into **coding execution errors** (dominant cause: hallucinated CSV column names causing `KeyError`, omitted target exports) and **JSON format errors** (from MetaGPT Data Interpreter's `WriteAnalysis` action wrapper). From a Judge perspective, seeing a 34B model (`CodeLlama-34B`) plunge to `0.90%` purely from outer JSON action parsing failures while its 13B sibling retains `10.49%` demonstrates severe confounding between **harness protocol compliance** and **core analytical skill**, underscoring the need to separate format-parsing error rates from task-execution error rates in every leaderboard report.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Gate Every Composite Scoring Formula on Scale-Normalization Unit Tests and Mathematical Invariant Checks ($\mathrm{CR} \ge \mathrm{SR}$)

- **Paper / First-Hand Anchor**: DataSciBench's Eq. (4) inadvertently adds a `0–5` `S_VLM` score to `0–100` `F1–F5/SR/CR` terms under equal `0.05` weights, shrinking VLM's maximum contribution to `0.25%`; simultaneously, `calculate_final_metric.py` divides prompt-level CR by total function count `167`, producing mathematically impossible `CR < SR` inversions in Table 5.
- **Actionable Practice**: Mandate a **Formal Grader Invariant CI Suite (Judge Self-Test)** ahead of publishing any composite leaderboard:
  1. **Scale-Normalization Assertions**: Normalize every component strictly onto `[0, 1]` (or `[0, 100]`) before linear combination, asserting non-empty denominators explicitly instead of silently zeroing missing metrics;
  2. **Automated Mathematical Order-Invariant Audits**: On every generated score table, assert `All-Pass SR <= Step-wise CR`, `Pass@1 <= Pass@k`, bucket weighted sums matching overall totals, and strict type safety (catching integer-vs-string checks like `== "Success"`), automatically blocking publication on any violation.
- **Boundaries & Pitfalls**: Order invariants apply strictly to monotone definitions; if a benchmark introduces non-linear penalties (e.g., negative deductions for timeouts or hallucinations), document exact theoretical bounds in the test contract so valid penalties do not trigger false CI blocks.

### 2. Upgrade TFC Scripts via Dual-Sided Mutation Testing & Semantics-Aware Visual Rubrics to Eliminate Vacuous Checks and Pixel-Identity False Negatives

- **Paper / First-Hand Anchor**: Code auditing exposes twin verifier failures: (1) **false-positive leniency**—`metric.yaml`'s `ax.get_title() is not None` always evaluates `True` because Matplotlib returns `""` on untitled charts; and (2) **false-negative rigidity**—`vlm_utils.py` runs at `temperature=1.0` enforcing pixel-level visual match against one reference chart, penalizing superior bar charts with clear value annotations.
- **Actionable Practice**:
  1. **Dual-Sided Mutation Testing on Auto-Generated Verifiers**: Subject every LLM-drafted verification snippet (like TFC code) to two automated probes before ingestion—verify it **passes on the reference solution** (blocking false negatives) AND **fails on degraded adversarial stubs** (blank files, wrong columns, unlabeled blank Matplotlib axes), immediately catching vacuous bugs like `is not None`;
  2. **De-Couple Visual Grading from Single-Image Pixel Identity**: Following [`DAComp-DA`](./dacomp-da.md)'s multimodal GSB and structured visual rubrics, pin VLM judges to **`temperature = 0`**, audit system prompts cleanly, and grade **data fidelity, chart-type suitability, axis legibility, and insight clarity** while explicitly permitting valid palettes, layouts, and helpful value annotations.
- **Boundaries & Pitfalls**: Enforce exact visual matching (color, dash style, log axis) **only** when explicitly mandated by the prompt text; aesthetic choices left unspecified by the user must never trigger deductions.

### 3. Balance Partial Completion Credit (`CR`) Against Strict End-to-End Success (`SR`) so High Partial Weights Cannot Mask True Failure

- **Paper / First-Hand Anchor**: DataSciBench's `CR` awards 50% credit for non-crashing code that fails ground-truth checks and carries **65%** of total `Score` (`SR` carries only 5%), enabling `o1-mini` to score `45.26% CR` and `38.78` total despite dropping downstream modeling steps.
- **Actionable Practice**: Anchor headline leaderboards on **strict end-to-end correctness while keeping partial credit diagnostic or lightly weighted**:
  1. Separate **syntactic runnability** (exit code 0) from **semantic correctness** (passing intermediate GT assertions), refusing to grant 50% partial credit for unverified runnable code (or adopt [`DAComp-DA`](./dacomp-da.md)'s `CS vs. CFS` dual reporting where upstream failures zero out downstream steps);
  2. Co-report `SR`, `Semantic-CR`, and source-stratified breakdowns (listing adapted BCB-167 separately from frontier Self-55) so neither easy legacy items nor generous partial credit can mask frontier failure.
- **Boundaries & Pitfalls**: Dense partial rewards remain valuable for RL training or escaping zero-reward cold starts, yet **training reward shaping must never be reused verbatim as public leaderboard weights**—benchmarks must hold the line on terminal ground-truth accuracy.

### 4. Disentangle Harness Protocol Errors from Intrinsic Task Errors and Enforce Minimum Bucket Sample Sizes

- **Paper / First-Hand Anchor**: `CodeLlama-34B` and `StarCoder2-15B` collapsed to 1%–2% largely from MetaGPT Data Interpreter JSON formatting errors rather than pure Python incompetence, while `F2` in Self-55 contained just 1 test case—rendering that column statistically meaningless.
- **Actionable Practice**: Standardize two diagnostic outputs in every evaluation dashboard: (1) a **four-tier error funnel** separating `Format/Protocol Error` (JSON/tool wrapper mismatch), `Runtime/Env Error` (missing package/timeout/encoding), `Contract Error` (missing filename/wrong return type), and `Logic/Data Error` (wrong calculation/sub-threshold model), optionally paired with lightweight parser tolerance or dual reporting; and (2) **explicit bucket sample counts $N$ and uncertainty bands** (requiring e.g. $N \ge 15$ before reporting a standalone sub-metric column, plus standard deviations across $n=10$ runs).
- **Boundaries & Pitfalls**: Adhering to tool-calling schemas is itself part of agentic instruction following, so **never silently patch broken model code to flatter weak models**; score the main leaderboard strictly under a uniform protocol while surfacing `Format-Failure Share` transparently in diagnostics.

### 5. Leverage Multi-Sample Unbiased `Pass@1` ($n=10$) to Curb Variance While Pinning Judge Determinism & Disclosing Variance

- **Paper / First-Hand Anchor**: A major statistical strength of DataSciBench is executing **$n=10$ independent runs per prompt** for unbiased `SR (Pass@1)` and mean `CR` (far stronger statistically than [`DSBench-DA`](./dsbench-da.md)'s single-run `k=1`)—yet this rigor is partially undercut by `temperature = 1.0` inside the VLM judge, omitted multi-run standard errors, and missing VLM-to-human agreement metrics.
- **Actionable Practice**: For stochastic multi-step data science workloads (model training, K-means clustering, Monte Carlo runs), enforce three statistical hygiene standards: (1) execute $n \ge 5\text{–}10$ rollouts on core sets and co-report `Avg@n` (unbiased `Pass@1`), standard error (SE), and `Pass@k`; (2) replace brittle point-equality assertions on stochastic algorithms with **confidence-interval or distributional stability tolerances**; and (3) pin all LLM/VLM judges to `temperature = 0` with frozen snapshot IDs, publishing prompt hashes and sampled human-judge agreement alongside every release.
- **Boundaries & Pitfalls**: Running $n=10$ rollouts on heavy GPU training prompts (e.g., 60-epoch neural nets) can be cost-prohibitive; apply **tiered sampling budgets**—$n=10$ on fast CPU tabular/statistical tasks and seed-fixed $n=3$ on heavy DL tasks—clearly documenting per-bucket $n$ in the leaderboard metadata.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 3)
- **Paper & Official Site**: [arXiv:2502.13897](https://arxiv.org/abs/2502.13897) · [Project Site](https://datascibench.github.io/)
- **Open-Source Code & Dataset**: [GitHub: `THUDM/DataSciBench`](https://github.com/THUDM/DataSciBench) · [Hugging Face: `zd21/DataSciBench`](https://huggingface.co/datasets/zd21/DataSciBench)
- **Related Notes in This KB**: [`DSBench-DA`](./dsbench-da.md) · [`DAComp-DA`](./dacomp-da.md) · [`EnvAudit`](./envaudit.md) · [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2502.13897` (main text, Eqs. 1–4, Tables 1–6, and Appendices A–B) paired with line-by-line audit of official GitHub evaluation scripts (`evaluation_results/calculate_final_metric.py`, `src/evaluator/cr_evaluator.py`, `src/vlm_utils.py`, and `metric/bcb1011/metric.yaml`). All score recomputations, scale mismatches, denominator bugs, VLM settings, and vacuous assertion defects were verified directly from first-hand paper and source code; confirmed that the paper defines `SR / CR` metrics and contains no `CVR` metric.
