---
title: 'DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?'
short_name: DSBench-DA
year: 2025
authors: Liqiang Jing, Zhehui Huang, Xiaoyang Wang, Wenlin Yao, Wenhao Yu, Kaixin Ma, Hongming Zhang, Xinya Du, Dong Yu (UT Dallas, USC, Tencent AI Lab Seattle)
tags:
- Performance & Anti-Saturation Metrics
- Judge Calibration & Alignment
- Deterministic Verification
category: 04-data-analysis-benchmark
one_liner: Auditing DSBench's GPT-4o semantic equivalence judge, RPG metric normalization, and repository code bugs to codify data science grader design.
links:
  paper: https://arxiv.org/abs/2409.07703
  site: https://liqiangjing.github.io/dsbench.github.io/
  dataset: https://huggingface.co/datasets/liqiang888/DSBench
  code: https://github.com/LiqiangJing/DSBench
---

# DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?

**English** | [中文](./dsbench-da.zh.md)

> **Executive Summary**: **DSBench** (Tencent AI Lab Seattle, UT Dallas, and USC; accepted at ICLR 2025 and adopted in OpenAI's ChatGPT agent evaluation) spans **466 end-to-end data analysis tasks (DA, 38 ModelOff cases)** and **74 data modeling tasks (DM, Kaggle competitions)**. From an evaluation and auditing (Judge) perspective, DSBench implements a **hybrid dual-track grading architecture**: on DA, because free-form multiple-choice and numeric fill-in answers resist brittle regex extraction, the authors deploy a zero-temperature **`gpt-4o-2024-05-13` semantic equivalence judge** reporting both micro-averaged (task-level) and macro-averaged (competition-level) accuracy; on DM, to aggregate **18 non-commensurable competition metrics** (ROC, RMSLE, RMSE, QWK, LogLoss, etc.), they introduce **RPG (Relative Performance Gap)**—linearly rescaling performance between a baseline and theoretical ceiling—paired with deterministic **Task Success Rate** checks for error-free CSV generation. Beyond summarizing the paper's judging design and empirical results, this note directly audits the open-source evaluation scripts (`compute_answer.py`, `show_result.py`, and evaluation notebooks), exposing critical grading-engineering hazards including **same-family self-judging bias, a narrow 100-item GPT-3.5 calibration set, fragile `"true"` substring parsing, missing upper-bound clipping in RPG, and unsandboxed host execution**, together with concrete engineering remedies.

## 1. Evaluation Problem Formulation & Dual-Track Grader Architecture

DSBench poses two distinct evaluation challenges: DA inputs pack long business rules (averaging 815.44 words), messy multi-sheet Excel workbooks, and occasional images, with model predictions buried inside lengthy reasoning chains or multi-agent summaries; DM requires agents inside local or cloud code interpreters to preprocess, train, and export schema-aligned prediction CSVs evaluated across heterogeneous metrics differing in both scale and direction (higher-is-better vs. lower-is-better). DSBench addresses both through a dual-track judging pipeline:

```text
+-----------------------------------------------------------------------------------------+
|               DSBench Dual-Track Grading & Aggregation Pipeline (Audited)               |
+-----------------------------------------------------------------------------------------+
| [Track A: DA Semantic Equivalence Judge (data_analysis/compute_answer.py)]              |
|   Model output: pre['response'] (Model-only) or pre['summary'] (AutoGen reflection)     |
|        |                                                                                |
|        v  Inputs: (question, ground_truth_answer, prediction)                           |
|   LLM Judge: gpt-4o-2024-05-13 (temp=0, top_p=1, max_tokens=256)                        |
|   Rule: Must state an explicit final answer (process/steps alone fail); emit True/False |
|        |                                                                                |
|        v  Post-processing: "true" in result.lower()  (API errors silently -> "False")   |
|   Aggregation: (1) Task-level Acc (466-task micro)  (2) Competition-level Acc (38 macro)|
+-----------------------------------------------------------------------------------------+
| [Track B: DM Deterministic Scripts + RPG (score4each_com.py & show_result.py)]          |
|   Agent prediction file: ./output_model/{model}/{comp_name}.csv                         |
|        |                                                                                |
|        v  Execute per-competition Python verifier {comp_name}_eval.py (18 metrics m0-17)|
|   Check 1: File exists and yields non-NaN metric -> counted in Task Success Rate        |
|   Check 2: Load same-competition sample_submission baseline b_i & GT ceiling g_i        |
|        |                                                                                |
|        v  Normalized score: sc_i = max(0, (p_i - b_i) / (g_i - b_i)) (missing/NaN -> 0) |
|   Aggregation: RPG = (1 / 74) * sum(sc_i), plus total API cost & mean per-task latency  |
+-----------------------------------------------------------------------------------------+
```

## 2. Core Grading Mechanics, Metric Definitions & Source-Level Audit

### 2.1 DA Track: LLM-as-a-Judge Semantic Equivalence and Micro/Macro Dual Accuracy

Across the 466 ModelOff DA problems (mixing 9-option MCQs A–I with exact numeric fill-ins such as `1661626`), DSBench replaces rigid regex extractors with a semantic equivalence function $S(A, \hat{A}) \in \{0, 1\}$ and reports two complementary accuracy granularities:
- **Task-level Accuracy**: Micro-average across all 466 questions, capturing aggregate correctness over total question volume;
- **Competition-level Accuracy**: Accuracy computed per competition first, then macro-averaged across all 38 competitions. Because question counts vary sharply across competitions (from 3 to 50 questions), macro-averaging stops a few large, easier cases from dominating the leaderboard (empirically, every model scores markedly lower on competition-level than task-level accuracy—e.g., **26.72% vs. 34.12%** for AutoGen + GPT-4o—showing stronger performance on a handful of high-volume routine cases and steeper failures across long-tail hard competitions).

A first-hand audit of Appendices C and F alongside `data_analysis/compute_answer.py` uncovers **five concrete implementation details and grading risks** on the DA judge:

| Audit Dimension | Actual Implementation in Paper & Source (`compute_answer.py`) | Practical Impact on Evaluation Credibility (Judge Diagnosis) |
| :--- | :--- | :--- |
| **Judge Prompt & Typo Defect** | Demands an explicit final answer rather than intermediate steps and restricts output to `True` or `False`; both the paper and code line 19 retain the typo `"Otherwise output Flase."` | Rarely breaks frontier instruction following, but exposes the lack of automated prompt CI unit testing |
| **Fragile Substring Parsing** | Line 103 grades positive via `if "true" in result.lower():`, marking everything else incorrect | Any explanatory refusal containing the word (e.g., `"Not true, the answer is False"`) triggers a direct **false positive** |
| **Same-Family Judging & Silent Failure Zeroing** | Hardcodes **`gpt-4o-2024-05-13`** to grade all systems including GPT-4o itself; lines 80–82 catch any API exception and silently assign `ans = "False"` | (1) Risks **same-family stylistic bias**; (2) network hiccups or rate limits are silently scored as model errors instead of retried or logged as `EVAL_ERROR` |
| **Secondary Loss in AutoGen Summaries** | Lines 76–79 pass `pre['response']` for Model-only runs, but pass `reflection_with_llm`-compressed `pre['summary']` for AutoGen | If the summary LLM omits or alters a correct number computed earlier by Python code, the judge wrongly penalizes a solved trajectory |
| **Narrow Calibration Sample (Appendix F)** | Human verification checks only **100 randomly sampled GPT-3.5 predictions**, reporting 100% agreement | GPT-3.5 achieves just 20.39% accuracy (~80% obviously wrong, terse outputs), **omitting frontier models, long AutoGen summaries, unit/rounding edge cases, and numeric tolerance boundaries**—introducing severe coverage bias in the 100% claim |

### 2.2 DM Track: Deterministic Verification Across 18 Metrics and RPG Normalization

DSBench-DM ships an independent executable Python grader (`{comp_name}_eval.py`) for each of the 74 Kaggle competitions, spanning **18 official metrics (`m0`–`m17`)**: Accuracy (`m0`), ROC (`m1`), Normalized Gini (`m2`), RMSLE (`m3`), RMSE (`m4`), $R^2$ (`m5`), MCRMSE (`m6`), Macro F1 (`m7`), Micro F1 (`m8`), MAE (`m9`), Word-level Jaccard (`m10`), Quadratic Weighted Kappa (`m11`), Pearson (`m12`), Median AE (`m13`), SMAPE (`m14`), Mean Column-wise Spearman (`m15`), MAP@3 (`m16`), and LogLoss (`m17`), with ROC, RMSLE, and RMSE occurring most frequently.

To aggregate non-commensurable metrics, the paper defines **Relative Performance Gap (RPG)**:

$$\mathrm{RPG} = \frac{1}{N}\sum_{i=1}^{N}\max\!\left(\frac{p_i - b_i}{g_i - b_i},\, 0\right)$$

Inspecting `data_modeling/show_result.py` reveals both the elegance and the edge-case blind spots of this formulation:
1. **Automatic Direction Handling (Higher-is-Better & Lower-is-Better)**: In code, `gt` ($g_i$) is obtained by scoring `test_answer.csv` directly to get the theoretical perfect score (e.g., 1.0 for Accuracy, 0.0 for RMSE), while `bl` ($b_i$) scores the native `sample_submission.csv`. For higher-is-better metrics, $g_i > b_i$; for lower-is-better errors (such as RMSE where $g_i = 0 < b_i$), both numerator $p_i - b_i < 0$ and denominator $g_i - b_i < 0$ share a negative sign, naturally mapping improvements to positive proportional gains.
2. **Decoupled Penalty for Failure and Sub-Baseline Quality**: When an agent fails to produce a valid CSV or outputs `NaN`, it fails Task Success and also logs `0` into the RPG mean—jointly penalizing broken pipelines and runnable models that perform worse than the trivial sample submission.
3. **Two RPG Boundary Blind Spots Identified by Code Audit**: (1) `show_result.py` clips only the lower bound via `max(0, ...)` **without upper-bound clipping `min(1, ...)`** (normally $p_i$ cannot beat perfect ground truth $g_i$, yet numeric precision quirks or custom baselines warrant explicit clamping); (2) anchoring $b_i$ on `sample_submission` (often all-zero or constant placeholders) means that on unbounded losses like RMSE or LogLoss, a trivial mean predictor can capture an inflated proportional score, making "1 RPG percentage point" unequal in difficulty across metric families (contributing to the human baseline averaging **65.02%** RPG across 22 competitions rather than approaching 100%).

### 2.3 Hidden Leaderboard Effects of Harness Engineering (Source Audit)

Reading `eval_Claude.ipynb`, `eval_GPT.ipynb`, and `eva_autogen_gpt.ipynb` exposes two harness-level confounders easily missed by readers of the paper alone:
- **Table Flattening Distortion & Rate-Limit Artifacts on Model-only Runs**: Model-only evaluation converts all worksheets into text via `df.to_string(index=False)`, destroying Excel formula semantics and causing extreme token inflation/truncation. In the main table, `Claude-3.5-Sonnet` Model-only records an anomalous **6.01%** accuracy (**0.96%** on the 10-competition subset) paired with an extreme **668.1 s** mean latency (in source code, `call_anthropic_v2` catches exceptions, executes `time.sleep(5)`, and returns `None`), strongly signaling harness/API handling failure rather than pure reasoning collapse.
- **Absence of Sandbox Isolation**: AutoGen invokes `LocalCommandLineCodeExecutor` directly on the host filesystem, relying merely on excluding filenames containing `"answer"`. Although no cheating incidents were reported in the original experiments, running autonomous coding agents without container isolation poses severe risks of unauthorized file traversal and environment contamination.

## 3. Core Empirical Findings & Error-Mode Dissection

### 3.1 Cross-Track Empirical Overview (Including Latency & Efficiency)

| Framework | Model Snapshot | DA Task Acc (%) | DA Comp Acc (%) | DA Mean Time (s) | DM Task Success (%) | DM RPG (%) | DM Mean Time (s) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Model-only | GPT-3.5-turbo-0125 | 20.39 | 11.85 | 3.6 | — | — | — |
| Model-only | GPT-4-turbo-2024-04-09 | 25.97 | 17.21 | 20.9 | — | — | — |
| Model-only | GPT-4o-2024-05-13 | 28.11 | 19.26 | 14.9 | — | — | — |
| Model-only | Gemini-1.5-Pro-exp-0801 | **31.55** | **24.81** | 686.5 | — | — | — |
| Model-only | Claude-3.5-Sonnet-20240620 | 6.01 | 3.83 | 668.1 | — | — | — |
| AutoGen | GPT-4o-mini | 28.11 | 21.01 | 48.9 | 22.97 | 11.24 | 26.7 |
| AutoGen | GPT-4-turbo-2024-04-09 | 30.69 | 22.68 | 68.2 | **87.84** | **45.52** | 77.4 |
| AutoGen | **GPT-4o-2024-05-13** | **34.12** | **26.72** | 36.8 | 71.62 | 34.74 | 104.1 |
| Code Interpreter | GPT-4-turbo-2024-04-09 | 26.39 | 21.82 | 43.1 | 54.05 | 26.14 | 237.6 |
| Code Interpreter | GPT-4o-2024-05-13 | 23.82 | 22.65 | 30.4 | 44.59 | 19.87 | 268.6 |
| **Human\*** | DA 10 comps / DM 22 comps | **64.06** | **67.33** | 1,107.7 | **100.00** | **65.02** | — |

### 3.2 Temporal Degradation, Human Sample Validation & Four Quantitative Diagnostics

To verify anti-saturation headroom and the representativeness of sampled human calibration, the paper reports **year-stratified DA accuracy for AutoGen + GPT-4o (Table 5)** alongside a **complete human-vs-agent benchmark on 10 randomly sampled competitions (Table 8)**:

| Diagnostic Slice | Bucket / Comparison | Representative Score (Task Acc / Comp Acc) | Key Judge-Side Interpretation |
| :--- | :--- | :---: | :--- |
| **DA by Year (Table 5)** | 2012 / 2013 (108 / 71 tasks) | **66.67% / 61.97%** | Earlier foundational spreadsheet tasks show weakening headroom and higher historical exposure risk |
| **DA by Year (Table 5)** | 2014 / 2015 / 2016 / 2017 | **17.78% / 17.86% / 14.29% / 13.01%** | Sharp surge in multi-sheet coupling and messy formats post-2014 sustains strong anti-saturation headroom |
| **DM by Year (Table 7)** | `<2019` / `2019–21` / `2021–23` / `>=2023` | 50.00% / 53.33% / 25.00% / 51.61% (Success) | No monotonic temporal decay; Kaggle pipeline completion depends mainly on feature/schema clarity |
| **10-Comp Human Study (Table 8)** | Human vs. Best Agent (Code Interpreter + GPT-4o) | **64.06% / 67.33%** vs. **33.65% / 33.04%** | Ranking aligns with full-set results (AutoGen+GPT-4o `31.73%` vs. full `34.12%`); **30.41 pp** human-agent gap |

Synthesizing the main tables and diagnostic slices yields four actionable evaluation insights:

1. **Runnable Does Not Equal High Quality (Task Success vs. RPG Decoupling)**: On DM, Code Interpreter + GPT-3.5 doubles AutoGen + GPT-3.5's Task Success Rate (**16.22% vs. 8.11%**), yet their RPG scores are virtually identical (**6.52% vs. 6.02%**) because Code Interpreter emits valid CSVs more often while fitting substantially cruder models—validating the necessity of decoupling execution completion from relative quality gain.
2. **Agent Tool Frameworks Do Not Uniformly Help Every Model**: For GPT-4 family models on DA, AutoGen yields clear accuracy gains (GPT-4o rises from 28.11% to 34.12%, GPT-4 from 25.97% to 30.69%) at roughly double the API spend (GPT-4o rises from \$67.56 to \$114.05). Conversely, AutoGen lowers Llama3-8B/70B accuracy, and Code Interpreter + GPT-4o (23.82%) trails Model-only GPT-4o (28.11%) on full DA, revealing interaction-strategy and single-summary losses.
3. **Solved Task Sets Are Strongly Non-Nested Across Models**: Llama3-8B (61 solved) and GPT-3.5 (79 solved) post similar totals, yet GPT-3.5 recovers only **64.21%** of the questions solved by Llama3-8B. Meanwhile, relative baseline ordering on the 10-competition human subset (Table 8) tracks the full benchmark closely, validating small-sample human calibration for directional anchoring.
4. **"Self-Verification Hallucination" Is the Most Insidious DA Failure Mode (Appendix I Table 14)**: In the smart-meter case, AutoGen + GPT-4o's overly strict regex kept only 34 rows out of 672 February hours, yielding `0.855 kWh`—matching none of the four MCQ options (`0.760–0.833 kWh`). Even after running multi-turn self-checks, printing those 34 rows convinced the agent that parsing was complete and the benchmark options must be wrong, confidently emitting an incorrect answer. Silent row drops paired with pseudo-self-checks pass exit-code-0 checks undetected.

## 4. Limitations & Judge-Side Risks

1. **Single-Run Sampling ($k=1$) Without Uncertainty Intervals**: Due to API budget limits, both DA and DM execute once per task, and DA relies on a single GPT-4o judge without reporting multi-run confidence intervals or cross-family judge agreement (in contrast to [`DAComp-DA`](./dacomp-da.md), which validates 8 repeated grading rounds across 5 heterogeneous judge families).
2. **Public Source Contamination and Interpretation of Temporal Slices**: While the sharp drop between 2012–2013 DA accuracy (62%–67%) and 2014–2017 (13%–18%) primarily reflects escalating task complexity, the absence of a contamination baseline (such as closed-book data-ablated guessing rates) prevents cleanly separating genuine difficulty from pretraining recall on older cases.
3. **Final-Answer-Only Verification Without Process Attribution**: DA assigns binary 0/1 correctness solely on final answers, unable to distinguish a 1-cent terminal rounding error on a sound financial model from pure guessing; DM's RPG similarly cannot differentiate weak feature engineering from data leakage or overfitting.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Use Dual-Anchor Normalization (RPG Paradigm) for Heterogeneous Metrics, Reinforced by Stronger Anchors and Two-Sided Clamping

- **Paper / First-Hand Anchor**: DSBench-DM maps 18 scale- and direction-divergent metrics (ROC, RMSLE, RMSE, QWK, LogLoss, etc.) onto a unified scale via $\mathrm{RPG}_i = \max((p_i - b_i)/(g_i - b_i), 0)$ while keeping Task Success Rate separate—cleanly catching GPT-3.5's "2$\times$ completion rate with zero RPG gain" mirage.
- **Actionable Practice**: When designing composite scorecards spanning multi-task, multi-metric domains (regression error, classification F1, ranking NDCG, Sharpe ratio):
  1. Mandate **parallel dual reporting**: split `Execution/Format Validity Rate` from `Normalized Quality Score`;
  2. Upgrade the lower anchor $b_i$ from trivial all-zero `sample_submission` placeholders to a **simple deterministic baseline** (median/majority predictor or default LightGBM), set the upper anchor $g_i$ to a **reproducible expert reference or theoretical optimum**, explicitly clamp scores to `[0, 1]` in code (or separately flag super-expert gains), and apply log or quantile transforms to unbounded losses (RMSE/LogLoss) before linear scaling so cross-task weights stay equitable.
- **Boundaries & Pitfalls**: Anchoring $g_i$ at a theoretical perfect score (e.g., zero error) systematically depresses noisy real-world tasks relative to low-noise tasks in macro averages; for cross-domain aggregation, anchoring between a standard strong baseline and a human gold-medal quantile—while disclosing per-metric-family breakdowns—is substantially fairer.

### 2. Patch the Five Engineering Holes in LLM-as-a-Judge Semantic Equivalence: Strict Schemas, Error Isolation, and Stratified Cross-Family Calibration

- **Paper / First-Hand Anchor**: Auditing `data_analysis/compute_answer.py` uncovers five recurring real-world judge bugs: a prompt typo (`"Flase"`), loose `"true" in result.lower()` substring matching, silent `False` fallback on API exceptions, self-judging with `gpt-4o-2024-05-13`, and claiming 100% human agreement from just 100 low-accuracy GPT-3.5 outputs.
- **Actionable Practice**: Enforce four hard engineering gates on any semantic equivalence judge handling numeric or option outputs:
  1. **Deterministic-First with Semantic Fallback**: Resolve structured options and numbers via deterministic parsers, SymPy, and tolerance engines (e.g., relative error $\le 10^{-3}$ plus unit conversion tables), routing only unparseable free text to an LLM judge;
  2. **Strict JSON Schema & Status Separation**: Require structured JSON output (`{"verdict": "PASS"|"FAIL", "extracted_value": ..., "reason": ...}`), ban substring matching, and route API timeouts or rate limits into a distinct `INFRA_ERROR` bucket with exponential backoff rather than silently scoring them as model failures;
  3. **Stratified Broad-Coverage Calibration Sets**: Human audits must span strong, medium, and weak models with balanced positives/negatives—including rounding, unit conversion, and truncated summary edge cases—reporting weighted $\kappa$ or precision/recall rather than raw agreement alone;
  4. **Cross-Family Audit Panels**: Never rely on a single evaluated flagship family as sole judge; dual-grade at least a 10%–20% sample with a distinct model family to track self-preference drift.
- **Boundaries & Pitfalls**: Wider numeric tolerances are not universally safer—in ModelOff's biomass plant case, nine options differ by just \$0.01 (\$81.94–\$82.02), where a blanket `1%` relative tolerance would trivially pass wrong answers. Bind tolerance dynamically to option spacing or domain precision requirements.

### 3. Co-Report Micro + Macro Averages and Stratified Slices to Prevent Easy Bulk Cases from Masking Long-Tail Collapse

- **Paper / First-Hand Anchor**: Because DSBench-DA's 38 competitions span 3 to 50 questions each, co-reporting **Task-level Accuracy (micro)** alongside **Competition-level Accuracy (macro)** exposes a consistent **5–8 pp** macro drop across every model; layering year (2012–2017) and context-length slices further pinpoints where real anti-saturation headroom resides (13%–18% post-2014).
- **Actionable Practice**: For any grouped or one-case-multi-question benchmark (per database, financial filing, or repository), standardize **Micro + Macro co-reporting** paired with diagnostic tables sliced by **difficulty tier, release year/source, and input length**, stopping high scores on bulk easy subsets from masking long-horizon degradation.
- **Boundaries & Pitfalls**: Tiny groups (1–3 tasks) severely inflate macro-average variance; impose minimum group-size floors or attach bootstrap confidence intervals when macro-averaging skewed groupings.

### 4. Gate Leaderboard Admission on Harness Fidelity & Infrastructure-Failure Circuit Breakers

- **Paper / First-Hand Anchor**: Source inspection shows `Claude-3.5-Sonnet` Model-only posting an anomalous **6.01%** accuracy alongside **668.1 s** mean latency (with `sleep(5)` returning `None` on exceptions), while AutoGen passes only `reflection_with_llm`-compressed summaries to the judge and withholds raw images from vision encoding—demonstrating that harness implementation choices can fabricate double-digit pseudo-gaps.
- **Actionable Practice**: Institute a **Judge-of-Harness admission gate**: (1) log and publish **`API_ERROR_RATE`, `EMPTY_OUTPUT_RATE`, `CONTEXT_TRUNCATION_RATE`, and `TIMEOUT_RATE`** for every run, blocking leaderboard admission whenever infrastructure faults exceed a strict ceiling (e.g., >2%); (2) audit agent summarization layers to confirm raw code outputs are not lost (grade raw terminal outputs or structured deliverable slots rather than lossy rewrites); and (3) ban unsandboxed host execution, confining all code agents to network-disabled containers with read-only data mounts and physically excluded ground-truth files.
- **Boundaries & Pitfalls**: Native context windows and thinking speeds differ markedly across models; uniform hard timeouts (e.g., 60 s) can unfairly penalize slow-thinking models or legitimate large-table training scripts. Separate "model inference timeout" from "code execution timeout" and disclose truncation rates transparently.

### 5. Counter Both "Closed-Book Guessing" and "Silent Row Drops" with Data-Ablated Probes and Process Invariants

- **Paper / First-Hand Anchor**: DSBench-DA draws from publicly archived 2012–2017 competitions carrying potential contamination exposure, while its smart-meter case reveals code exiting cleanly (`Exit code 0`) after silently discarding 95% of records and fooling the agent's own self-check.
- **Actionable Practice**: When auditing data analysis benchmarks and judges: (1) run a mandatory **data-ablated closed-book probe** (prompt without attached data files) to flag and down-weight or drop MCQs solvable via text cues or parametric recall; and (2) augment final-answer grading on multi-step cleaning/aggregation tasks with lightweight **intermediate data-invariant checks** (e.g., post-cleaning row completeness and time-span coverage, drawing on [`DAComp-DA`](./dacomp-da.md)'s trajectory-aware judging and [`DataSciBench`](./datascibench.md)'s TFC milestone assertions) so graders catch silent data loss directly.
- **Boundaries & Pitfalls**: Process checks must verify **data invariants (row counts, primary-key uniqueness, metric definitions)** rather than prescribing code structure—otherwise they break DSBench's tool-irrelevant, multi-path philosophy and induce false negatives.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 1)
- **Paper & Official Site**: [arXiv:2409.07703 (v3, ICLR 2025)](https://arxiv.org/abs/2409.07703) · [Project Site](https://liqiangjing.github.io/dsbench.github.io/) · [OpenAI ChatGPT Agent Release Blog](https://openai.com/index/introducing-chatgpt-agent/)
- **Open-Source Code & Dataset**: [GitHub: `LiqiangJing/DSBench`](https://github.com/LiqiangJing/DSBench) · [Hugging Face: `liqiang888/DSBench`](https://huggingface.co/datasets/liqiang888/DSBench)
- **Related Notes in This KB**: [`DAComp-DA`](./dacomp-da.md) · [`DataSciBench`](./datascibench.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2409.07703` (main text, experimental tables, and Appendices A–I) plus direct audit of official GitHub evaluation scripts (`data_analysis/compute_answer.py`, `data_analysis/show_result.py`, `eval_Claude.ipynb`, `eva_autogen_gpt.ipynb`, `data_modeling/score4each_com.py`, and `data_modeling/show_result.py`). All judge prompts, post-processing branches, RPG formulas, and code-level defects were directly verified from first-hand sources.
