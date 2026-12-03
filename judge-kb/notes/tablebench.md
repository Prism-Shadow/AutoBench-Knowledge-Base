---
title: 'TableBench: A Comprehensive and Complex Benchmark for Table Question Answering'
short_name: TableBench
year: 2025
authors: Beihang University / M-A-P / Fudan University / BISTU — Xianjie Wu, Jian Yang, Linzheng Chai, Ge Zhang, Jiaheng Liu, Xeron Du, Di Liang, Daixin Shu, Xianfu Cheng, Tianzhen Sun, Tongliang Li, Zhoujun Li, Guanglin Niu
tags:
- Deterministic Verification
- Solvability & Grader Self-Checks
- Judge Calibration & Alignment
category: 05-table-qa-benchmark
one_liner: Audits TableBench's two-generation scorer evolution, exposing 100x visualization down-weighting, punctuation stripping breaking numbers, and unsandboxed execution.
links:
  paper: https://arxiv.org/abs/2408.09174
  site: https://tablebench.github.io/
  dataset: https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench
  code: https://github.com/TableBench/TableBench
---

# TableBench: A Comprehensive and Complex Benchmark for Table Question Answering

**English** | [中文](./tablebench.zh.md)

> **Executive Summary**: Published at AAAI 2025 (arXiv:2408.09174) by Beihang University, M-A-P, Fudan University, and collaborators, TableBench is a complex table QA benchmark comprising **886 test questions (4 major categories, 18 subcategories, avg. 6.26 reasoning steps)** and 19,661 training instructions. From a **Judge and evaluation-engineering audit perspective**, TableBench serves as a living textbook on scorer evolution: the original AAAI 2025 paper evaluated text QA uniformly via **ROUGE-L** (calibrated against GPT-4 and human ratings at PCC = 0.981 / 0.995) and graded charts via **Pass@1** extracting y-axis arrays from Matplotlib `plt` objects, paired with **Parse@1** and **ECR@1** to diagnose instruction-following and single-shot code-execution bottlenecks. On **April 18, 2025**, responding to community feedback, the team cleaned the test set and upgraded scoring to task-specific **Mix_Metric (EM / ±10% tolerance EM / ROUGE-L / Pass@1)**. However, our line-by-line source audit of `eval_tablebench_script.py`, `parse_tablebench_instruction_response_script.py`, and `metrics/*.py`—verified by exact numerical back-calculation against repository examples and the 2026 leaderboard—uncovers **4 high-risk engineering bugs**: **`Overall` shrinks Visualization weight by 100× (directly distorting the 2026 official leaderboard!)**, **`normalize_answer` prematurely strips decimal points, minus signs, percent signs, and commas—breaking numerical tolerance and percentage branches**, and the **Matplotlib sorted-list comparator ignores x-axis alignment while executing untrusted code via unsandboxed `exec()`**.

---

## 1. TableBench Evaluation Protocol & Two-Generation Scorer Evolution

TableBench spans 4 capability domains and 18 subcategories totaling **886 items** (HF audit: Fact Checking 96, Numerical Reasoning 397, Data Analysis 343, Visualization 50), comparing four reasoning paradigms under unified prompt templates: **DP (Direct Prompting)**, **TCoT (Textual CoT)**, **SCoT (Python Symbolic Simulation CoT)**, and **PoT (Executable Python Code, strictly single-shot with no self-debugging retries)**.

Its scoring architecture underwent a clear two-generation transition between the AAAI 2025 paper and the April 18, 2025 GitHub release:

| Category / Subtask Group | Gen-1 (Original AAAI 2025 Paper) | Gen-2 (2025-04-18 Open-Source `Mix_Metric` Update) | Companion Diagnostic Metrics |
| :--- | :--- | :--- | :--- |
| **Fact Checking** (96 items) | ROUGE-L (concise format constraint) | **Exact Match (EM)** | `Parse@1` (+ PoT `ECR@1`) |
| **Numerical Reasoning** (397 items) | ROUGE-L | **Exact Match (EM)** (dynamically rounded to reference decimals) | `Parse@1` (+ PoT `ECR@1`) |
| **Data Analysis — Impact Analysis** (50 items) | ROUGE-L | **Exact Match (EM)** | `Parse@1` (+ PoT `ECR@1`) |
| **Data Analysis — Correlation / Trend / Statistical** (150 items) | ROUGE-L | **EM_with_error_10** (allows $\pm 10\%$ relative numerical tolerance) | `Parse@1` (+ PoT `ECR@1`) |
| **Data Analysis — Descriptive / Anomaly / Causal** (143 items) | ROUGE-L | **ROUGE-L** (for open-ended analytical prose) | `Parse@1` (+ PoT `ECR@1`) |
| **Visualization — Chart Generation** (50 items) | **Pass@1** (runs code & extracts `plt` y-values) | **Pass@1** (8 chart-type extractors, rounded to 2 decimals) | `Parse@1` + `ECR@1` |

**Two methodological highlights worth noting**:

1. **Three-track metric alignment calibration (Original Paper Table 4)**: To address skepticism over grading numerical/analytical QA with ROUGE-L, the authors ran automatic ROUGE-L, **GPT-4 Eval**, and **Human Eval** side-by-side across 8 closed frontier models (under TCoT) and measured system-level Pearson correlation (PCC):

| Model (TCoT) | Auto Metric (ROUGE-L) | GPT-4 Eval | Human Eval |
| :--- | :---: | :---: | :---: |
| GPT-3.5-Turbo | 30.87 | 32.84 | 34.12 |
| Qwen-Max | 34.29 | 36.12 | 37.12 |
| Yi-Large | 38.56 | 43.12 | 41.23 |
| GLM-4 | 34.82 | 38.60 | 39.21 |
| DeepSeek-Coder-V2 | 44.92 | 44.92 | 46.13 |
| DeepSeek-Chat-V2 | 47.24 | 48.31 | 50.12 |
| GPT-4o | 50.53 | **54.18** | 53.19 |
| GPT-4-Turbo | **51.30** | 52.82 | **54.02** |
| **PCC with Auto Metric** | **1.000** | **0.981** | **0.995** |

   Under strict concise-format constraints, system-level ranking agreement reaches 0.995—yet note that absolute ROUGE-L systematically underestimates human scores by 2–4 points, and high system-level PCC does not guarantee **instance-level grading accuracy** (precisely why community feedback triggered the April 2025 `Mix_Metric` overhaul).

2. **Three-stage diagnostic funnel decoupling format following, code execution, and final accuracy**:
   - `Parse@1`: whether a valid prediction can be extracted on the first try via `Final Answer: (.+)` or ```` ```python ... ``` ````;
   - `ECR@1` (Execution Correctness Rate @1): whether PoT or chart code runs cleanly on a single shot (even GPT-4-Turbo reaches only **78.67%**);
   - `EM / Mix_Metric / Pass@1`: final answer accuracy.
   Using `Parse@1` vs. Overall quadratic curves (Figure 5), the authors sharply diagnosed why smaller models score better under DP (easy formatting, low ceiling) than PoT/SCoT (high format bar, high ceiling), and why specialized fine-tunes like StructLM lose points from prompt-template mismatch.

---

## 2. Source-Level Deep Audit of Open-Source Scoring & Parsing Pipelines (4 Fatal & High-Risk Bugs)

A line-by-line audit of the `TableBench/TableBench` evaluation repository maps out its two-stage execution chain:

```text
[Stage 1: parse_tablebench_instruction_response_script.py]
   ├─ Text (DP/TCoT/SCoT): re.search(r"Final Answer: (.+)", pred)
   ├─ Code (PoT): extract last ```python ... ``` block -> pre_save_table_to_csv('table.csv')
   │              -> in-process @timeout(15) exec(c) capturing stdout -> extract Final Answer
   └─ Charts (Vis): (1) exec(python_code) to check ecr_1 (never closes plt!)
                    (2) append chart_eval_code & re-exec() extracting y-values from plt.gca() -> sorted compare
                                │
                                ▼
[Stage 2: eval_tablebench_script.py + metrics/qa_metrics.py + metrics/custom_em_metric.py]
   ├─ QAMetric.prepsocess(): runs normalize_answer() on ALL references & predictions [strips ALL punctuation!]
   ├─ Calls compute_em / compute_em_with_tolerance(2/5/10%) / ROUGE-L (returns 0–100 scale)
   └─ Weighted aggregation into DataAnalysis.Mix_Metric & Overall.Mix_Metric [VIZ NOT multiplied by 100!]
```

Line-by-line inspection reveals **4 severe, reproducible Judge code defects**:

### Bug 1 (Fatal; Empirically Affects the Official Leaderboard): `Overall.Mix_Metric` Down-Weights Visualization by 100×
- **Source location**: `eval_tablebench_script.py:362–389` and `metrics/qa_metrics.py:87–93`.
- **Exact mechanism**: `metric_eval_engine.compute()` returns `EM`, `EM_with_error_10`, and `ROUGE-L` already scaled by 100 (**0–100 scale**). Yet on lines 385–386, global visualization accuracy is computed as `overall_pass_1_score = overall_pass_1_predictions.count(True) / overall_pass_1_total` (**0–1 scale—missing `* 100`!**) and then weighted directly alongside the other three 0–100 metrics:
  $$\text{Overall} = \frac{S_{\text{EM}}\cdot N_{\text{EM}} + S_{\text{EM10}}\cdot N_{\text{EM10}} + S_{\text{ROUGE}}\cdot N_{\text{ROUGE}} + \mathbf{(S_{\text{Pass@1}}/100)}\cdot N_{\text{VIZ}}}{N_{\text{total}}}$$
- **Exact back-calculation verification**: Recomputing scores against repository `eval_examples` (FC 6 / NR 24 / DA 21 / VIZ 3 = 54 items) and the top systems on the 2026 official leaderboard (`TableBench.jsonl`: FC 96 / NR 397 / DA 343 / VIZ 50 = 886 items):

| Verification Source & System | FC | NR | DA | VIZ (Pass@1) | **Buggy Formula (VIZ ÷ 100)** | **Published Official Overall** | **Corrected True Overall** | Error |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Repo example `o3-mini/DP` (54 items) | 83.33 | 87.50 | 26.17 | 33.33 | **58.34** | **58.34** | **60.18** | $-1.84$ |
| 2026 Leaderboard **AskRUI** (886 items) | 98.96 | 97.98 | 77.35 | 94.00 | **84.62** | **84.62** | **89.87** | **$-5.25$** |
| 2026 Leaderboard **WPS AI** (886 items) | 93.75 | 94.96 | 78.12 | 80.00 | **83.00** | **83.00** | **87.47** | **$-4.47$** |
| 2026 Leaderboard **JT-DA-Agent** (886 items) | 95.83 | 96.22 | 74.32 | 86.00 | **82.32** | **82.32** | **87.12** | **$-4.80$** |

  Every single row matches the published official figure to two decimal places! Consequently, the entire 2025–2026 official leaderboard has silently compressed all 50 visualization items by 100× (reducing their effective weight to 0.056%), and top 2026 Agents have in fact already surpassed human performance (85.91) on true weighted Overall!

### Bug 2 (Fatal): `normalize_answer` Pre-Strips Punctuation, Systematically Destroying Numerical EM, Signs, Percentages & Multi-Value Splits
- **Source location**: `metrics/qa_metrics.py:25–41, 59–73` vs. `metrics/custom_em_metric.py:8, 21, 37, 46, 58`.
- **Exact mechanism**: Before calling `compute_em` or `compute_em_with_tolerance`, `QAMetric.compute()` runs `prepsocess()` → `normalize_answer()` over every reference and prediction, where `remove_punc` blindly deletes all characters in `string.punctuation` (including `.`, `-`, `%`, and `,`)! Adversarial test traces expose the damage:

| Raw Reference (`ref`) | Raw Model Output (`pred`) | Ground-Truth Validity | After `normalize_answer()` Corruption | Observed `compute_em` / `EM_10` Verdict |
| :--- | :--- | :---: | :--- | :--- |
| `"3.14"` | `"3.140"` | **Correct** | `"314"` vs. `"3140"` | **False Negative** (10× apart; fails even ±10% tolerance!) |
| `"-5.2"` | `"5.2"` | **Wrong (flipped sign)** | `"52"` vs. `"52"` | **False Positive** (minus sign deleted; sign error undetected) |
| `"12.5%"` | `"0.125"` | **Correct** | `"125"` vs. `"0125"` | **Dead Code Branch** (`%` already deleted; `r.endswith('%')` never fires) |
| `"Alice, Bob"` | `"Alice, Charlie"` | **Half-right (0.5)** | `"alice bob"` vs. `"alice charlie"` | **Scored 0.0** (`,` deleted; `split(',')` never splits) |

### Bug 3 (High-Risk): Visualization Verifier Ignores x-Axis Semantics, Leaks Global `plt` State Across Dual Runs & Breaks on Extra `stdout`
- **Source location**: `parse_tablebench_instruction_response_script.py:67–181` & `metrics/chart_metric_utils.py:4–138`.
- **Exact mechanism**:
  1. **Sorted y-only comparison (Reward Hacking loophole)**: `compare(list1, list2)` flattens and sorts y-values (`list1.sort(); list2.sort()`), ignoring x-axis category ordering, scatter-plot x-coordinates, legend correspondence, titles, and axis labels—swapping January and December bars or collapsing all scatter x-values to 0 still scores `Pass@1 = True`.
  2. **Global `plt` pollution across double execution**: `parse_chart_code_then_exec` runs `execute(python_code)` on line 152 to measure `ecr_1`, **never calls `plt.close('all')`**, and then executes `chart_eval_code` on line 165 (which runs `python_code` a second time!). Unless the generated script explicitly creates a fresh `plt.figure()`, both plots overlay on the same `plt.gca()`, doubling `y_predictions` length and falsely failing valid code.
  3. **Brittle stdout boolean parsing**: Line 177 checks whether the entire `output_value.strip()` equals `'True'`; any benign debug print like `print(df.head())` produces multi-line stdout and is silently wiped to empty string (`Parse@1 = False`, `Pass@1 = False`).

### Bug 4 (Security Hazard): Unsandboxed Host-Process `exec()` with Shared `table.csv`
- **Source location**: `parse_tablebench_instruction_response_script.py:12–15`.
- **Exact mechanism**: Wraps bare in-process `exec(c)` in a 15-second `wrapt_timeout_decorator` while writing temporary tables to a fixed filename `table.csv` in the current working directory. This blocks parallel evaluation (race conditions on `table.csv`) and exposes the host machine and evaluation scripts to arbitrary destructive commands generated by LLMs.

---

## 3. 2024→2026 Saturation & Capability Diagnostic Implications

Tracing scores longitudinally from the 2024 paper through 2025 reasoning models to 2026 Agents reveals a textbook **capability-decoupling and partial-saturation curve**:
- **Single-turn LLM era (2024→2025)**: GPT-4-Turbo TCoT (51.32) → o4-mini-high DP (61.69), still ~24 points behind Human (85.91), bottlenecked by mental arithmetic errors and single-shot PoT fragility.
- **Multi-turn code Agent era (2026)**: Once Agents gain multi-turn sandboxed execution and self-debugging, **Fact Checking (94%–98.96%) and Numerical Reasoning (90%–97.98%) rapidly hit saturation**, Visualization climbs to 80%–94% (and fixing Bug 1's 100× weight error puts leader AskRUI at **89.87**, already beating human 85.91), leaving meaningful headroom only in open-ended analytical **Data Analysis (74%–78%)**.

---

## Takeaways for Evaluation & Auditing (Judge)

### 4.1 Mandate a "Scorer Canary Unit-Test Suite" Before Release to Eliminate Silent Scale & Preprocessing Conflicts
- **Paper / First-Hand Anchor**: TableBench's two most damaging bugs—the missing `* 100` in `Overall` (`eval_tablebench_script.py:385`) and `normalize_answer` stripping `.` / `-` / `%` / `,` before `custom_em_metric.py` runs—both stem from shipping a grader without self-check unit tests, allowing silent corruption to persist across an entire year of active leaderboard operations.
- **Actionable Implementation**: Enforce a mandatory CI **Scorer Canary Suite** for every internal and external Judge we adopt:
  1. **Scale-conservation assertions**: Feed synthetic all-perfect (100%) and single-category 0%/100% fixtures, asserting `Overall` strictly equals the analytical weighted sum within `[0, 100]`.
  2. **Adversarial numerical-edge unit tests**: Mandatory tests for sign flip (`-5.2` vs. `5.2` must FAIL), decimal equivalence (`3.14` vs. `3.140` must PASS), percentage equivalence (`12.5%` vs. `0.125` must PASS), multi-value comma splits (`A, B` vs. `A B`), and zero-value relative-tolerance division-by-zero guards.
  3. **Type-aware preprocessing isolation**: Ban blanket `remove_punc`; split multi-value lists and parse numbers/percentages via type-aware parsers first, applying lowercasing and article stripping strictly to pure-text entity fields.
- **Scope Boundary & Pitfalls**: Any scorer metric revision (such as ROUGE-L → Mix_Metric) must bump `scorer_version` and recompute baselines across legacy models—never mix scores from incompatible metric versions on the same leaderboard.

### 4.2 Separate "System-Level PCC Agreement" from "Instance-Level Grading Fidelity" and Avoid ROUGE-L on Analytical QA
- **Paper / First-Hand Anchor**: Original Table 4 demonstrated a 0.995 system-level PCC between ROUGE-L and human evaluation, yet real-world usage revealed ROUGE-L cannot distinguish an off-by-one arithmetic mistake from a valid paraphrase, forcing the April 2025 `Mix_Metric` rewrite (which still fell back on ROUGE-L for three open Data Analysis subcategories).
- **Actionable Implementation**: Never validate a Judge solely on 8–10 model **system-level correlations (PCC / Spearman)**; always report **instance-level agreement (Cohen's $\kappa$, F1, false-positive rate, false-negative rate)**. For open-looking analytical questions that hinge on concrete findings (Anomaly Detection, Causal Analysis), retire ROUGE-L in favor of **"structured claim extraction + deterministic numerical assertions + calibrated lightweight LLM Checklists"** (cf. [SpreadsheetBench 2](./spreadsheetbench-2.md)'s atomic Rubric calibration).
- **Scope Boundary & Pitfalls**: When gold references are single brief sentences lacking decomposed rubrics, an LLM Judge remains vulnerable to verbosity bias; specify explicit deduction boundaries in the judge prompt and calibrate with blind human spot-checks.

### 4.3 Verify "(x, y) Paired Mappings + Chart Semantics" in Deterministic Chart Verifiers, Never Flat Sorted y-Arrays
- **Paper / First-Hand Anchor**: `metrics/chart_metric_utils.py` extracts y-values across 8 Matplotlib chart types, but sorting inside `compare()` discards all x-axis bindings and visual semantics while failing to clear global `plt` state between dual runs.
- **Actionable Implementation**: When building deterministic chart-code Verifiers: (1) execute each candidate in an isolated subprocess (or enforce `plt.close('all')` + fresh namespace) and pass assertion outputs via a dedicated JSON result file rather than brittle `stdout`; (2) upgrade extracted assertions to **`(chart_type, [(x_label/x_val, y_val, series_name), ...])` key–value pairs** verifying full data-series alignment; (3) layer a VLM Checklist over rendered PNGs to verify layout, legends, and readability.
- **Scope Boundary & Pitfalls**: Matplotlib/Seaborn/Pandas wrappers (`plt.bar`, `df.plot`, `sns.barplot`, `ax.barh`) populate `patches`/`collections` differently, so brittle `plt.gca().patches` introspection risks falsely penalizing valid plotting libraries; either constrain permitted plotting libraries explicitly or combine rendered visual checks with SVG/DOM inspection.

### 4.4 Codify "Zero-Trust Execution Isolation" and the "3-Tier Process Funnel (`Parse@1 / ECR@1 / Pass@1`)" as Standard Harness Contracts
- **Paper / First-Hand Anchor**: Reporting `Parse@1`, `ECR@1`, and task score side-by-side cleanly exposed single-shot PoT fragility (GPT-4-Turbo 78.67% ECR@1), yet running bare host `exec()` over shared `table.csv` created serious security and concurrency holes.
- **Actionable Implementation**: Every code-executing harness (PoT, charts, data scripts) must enforce two non-negotiable standards: (1) **Zero-trust sandboxed execution** (network-isolated Docker container, read-only input mount, isolated temp directory, strict CPU/RAM/wall-clock caps)—never host `exec()`; (2) **Stratified error-funnel reporting** decomposing final score into `Format Parse Rate → Code Exec Rate → Conditional Accuracy (accuracy given executable code)` to separate syntax/tooling errors from analytical reasoning errors.
- **Scope Boundary & Pitfalls**: Under multi-turn agentic debugging, supplement `ECR@1` with **Effective Step Ratio** and **post-repair end-to-end pass rate** so infinite trial-and-error cannot mask abysmal single-step code quality.

### 4.5 Track Subtask Saturation Continuously and Enforce Separate "Model-Track vs. Agent-Track" Leaderboards
- **Paper / First-Hand Anchor**: The 2026 TableBench leaderboard starkly separates single-turn LLMs (top 61.69) from multi-turn tool Agents (top 84.62; 89.87 after Bug 1 fix), with FC and NR already saturated on the Agent track.
- **Actionable Implementation**: Never mix single-turn text models and multi-turn code-interpreter Agents on the same leaderboard tier; maintain explicit tracks declaring tool permissions and turn budgets. Whenever top-3 systems exceed 92%–95% on a major category, automatically flag it `Saturated` and recommend migrating to structurally richer benchmarks (such as multi-sheet end-to-end workflows).
- **Scope Boundary & Pitfalls**: Never assume a sub-100% headline number means headroom remains—as TableBench shows, when one high-weight category (DA) uses conservative ROUGE-L and another (VIZ) is silently shrunk 100× by a bug, an apparent 84.62 headline can conceal a benchmark that has already surpassed human ceilings!

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 1)
- Full paper (first-hand reading of AAAI 2025 / arXiv:2408.09174 HTML): <https://arxiv.org/abs/2408.09174>
- Project website & 2025–2026 official leaderboard (first-hand verification of AskRUI / WPS AI / o4-mini-high scores & weighted-formula back-calculation): <https://tablebench.github.io/>
- Open-source repository (line-by-line first-hand source audit of `eval_tablebench_script.py`, `parse_tablebench_instruction_response_script.py`, `metrics/qa_metrics.py`, `metrics/custom_em_metric.py`, `metrics/chart_metric_utils.py`, and `eval_examples/`): <https://github.com/TableBench/TableBench>
- Public dataset (first-hand audit of category counts and ground-truth formats across all 886 items in Hugging Face `TableBench.jsonl`): <https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench>
