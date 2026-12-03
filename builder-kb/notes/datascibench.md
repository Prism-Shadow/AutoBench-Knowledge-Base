---
title: 'DataSciBench: An LLM Agent Benchmark for Data Science'
short_name: DataSciBench
year: 2025
authors: Dan Zhang, Sining Zhoubian, Min Cai, Fengzu Li, Lekang Yang, Wei Wang, Tianjiao Dong, Ziniu Hu, Jie Tang, Yisong Yue (Tsinghua University, Zhipu AI, UC Berkeley, Caltech)
tags:
- Automated Synthesis Loops
- Ground Truth & Reference Solutions
- Behavioral Probing & Filtering
category: 04-data-analysis-benchmark
one_liner: A semi-automated Task-Function-Code synthesis and ground-truth verification pipeline evaluating 23 models across 222 multi-step composite data science tasks.
links:
  paper: https://arxiv.org/abs/2502.13897
  site: https://datascibench.github.io/
  dataset: https://huggingface.co/datasets/zd21/DataSciBench
  code: https://github.com/THUDM/DataSciBench
---

# DataSciBench: An LLM Agent Benchmark for Data Science

**English** | [中文](./datascibench.zh.md)

> **Executive Summary**: **DataSciBench** (Tsinghua University, Zhipu AI, UC Berkeley, and Caltech; arXiv February 2025) addresses three core limitations of prior data science benchmarks—isolated atomic tasks, pre-existing trivial ground truth, and single-metric evaluation (accuracy only)—by building a scalable **semi-automated prompt normalization, ground-truth (GT) generation, and metric verification pipeline** for real-world scenarios where **multiple subtasks are chained together and neither ground truth nor evaluation metrics are known upfront**. Its centerpiece is the **Task–Function–Code (TFC) framework**: `GPT-4o-mini` first identifies each prompt's key subtasks across six data science categories along with aggregate evaluation functions and executable verification code; MetaGPT's **Data Interpreter** then decomposes the prompt into a hierarchical Directed Acyclic Graph (DAG), combining **LLM Self-Consistency sampling with manual verification by 6 authors (3-author cross-review on uncertain cases)** to lock down reliable ground truth. The resulting benchmark comprises **222 natural complex prompts** (167 adapted from BigCodeBench plus 55 newly curated from CodeGeeX logs, expert authoring, and LLM synthesis), **519 ground-truth TFC test cases**, and **25 standardized cross-task aggregate functions**. Evaluating **23 models** (6 proprietary APIs, 8 open general models, and 9 open coding models) places `GPT-4o` first (`66.31% SR / 68.44% CR / 64.51` total score) and `DeepSeek-Coder-33B-Instruct` (`56.76`) ahead of open peers and several closed APIs. Yet disaggregating by source reveals a steep cliff: on the 55 newly curated multi-step prompts, even `GPT-4o`'s success rate plunges to **19.82%**, while strong reasoning model `o1-mini` (`29.77%`) and legacy coding giant `CodeLlama-34B` (`0.90%`) suffer severe instruction- and format-following breakdowns.

## 1. Research Context & Core Construction Challenge: Benchmarking Composite Tasks Without Pre-Existing Ground Truth

In Sections 1–2 and Table 1, the authors review existing code and analytics benchmarks (DS-1000, MLAgentBench, LiveCodeBench, NaturalCodeBench, BigCodeBench, Text2Analysis, and InfiAgent-DABench) and diagnose a common limitation: they either isolate single-function completion or test single-step tabular queries where ground truth is uniquely determined upfront and evaluation collapses to simple accuracy. Authentic data science projects instead chain **data cleaning $\to$ exploratory statistics $\to$ visualization $\to$ predictive modeling $\to$ pattern mining $\to$ interpretability reporting** into multi-step workflows where neither reference outputs nor step-level verification functions exist beforehand.

Accordingly, DataSciBench pursues three benchmark-construction objectives: (1) curating more natural, challenging composite data science prompts; (2) explicitly covering and chaining **6 canonical data science task categories** to escalate complexity; and (3) semi-automatically synthesizing programmatic ground truth, multi-artifact file deliverables, and deterministic check rules for every subtask.

## 2. Semi-Automated Prompt Curation, Normalization & TFC Ground-Truth Pipeline

DataSciBench constructs its suite via a closed-loop four-stage pipeline—"four-source prompt collection & three-stage expert normalization $\to$ TFC evaluation tuple & DAG generation $\to$ self-consistency & human GT verification $\to$ Top-$K$ function convergence & rule hardening":

```text
+-----------------------------------------------------------------------------------------+
|          DataSciBench Semi-Automated Prompt, TFC & Ground-Truth Pipeline                |
+-----------------------------------------------------------------------------------------+
| [Stage 1: Four-Source Prompt Collection & Three-Stage Expert Normalization]             |
|   Sources: (1) Real CodeGeeX user prompts   (2) 167 adapted BigCodeBench problems       |
|            (3) Expert-authored (inspired by UC Berkeley Data 100)  (4) Few-shot LLM     |
|   Filter:  Keep ML/DL/preprocessing/vis keywords; drop rewrites, bug-fixes, pure QA     |
|   3-Stage Review: [S1] Verify solvability/gradability -> [S2] Normalize Input/Subtask/  |
|                   Output File contracts -> [S3] Pair public or synthetic datasets       |
|                   ==> 222 finalized composite data science prompts                      |
+-----------------------------------------------------------------------------------------+
| [Stage 2: Task-Function-Code (TFC) Evaluation Tuples & DAG Construction]                |
|   GPT-4o-mini extracts N key subtasks per prompt: R = { (T_i, F_i, C_i) | i = 1..N }    |
|   MetaGPT Data Interpreter expands composite prompts into hierarchical execution DAGs   |
+-----------------------------------------------------------------------------------------+
| [Stage 3: Dual-Track Semi-Automated Ground-Truth Production & Human Verification]       |
|   |-- BCB Source (167 tasks): Multi-sample code -> pass all native BCB unit tests ->    |
|   |                           human verification locks down GT                          |
|   `-- Self-Curated (55 tasks: 25 Human + 20 CSV + 10 DL):                               |
|         Multi-run LLM Self-Consistency execution -> 6 authors verify (T, F, C, output)  |
|         -> 3-author cross-check on ambiguous cases ==> 519 ground-truth TFC test cases  |
+-----------------------------------------------------------------------------------------+
| [Stage 4: Top-K Aggregate Function Convergence & Programmatic Rule Hardening]           |
|   Cluster divergent generated metrics into Top-K (K=5) per category ==> 25 functions    |
|   Combine Table 4 deterministic thresholds/rules + VLM-as-a-judge (charts) for grading  |
+-----------------------------------------------------------------------------------------+
```

### 2.1 Six Task Categories & "Explicit I/O File Contract" Prompt Normalization (Appendices A.1, A.11–A.13)

Appendix A.1 codifies 6 core data science task families, deliberately selecting composite prompts that chain multiple families together:
1. **Data Cleaning & Preprocessing** (missing values, outliers, deduplication, datetime standardization);
2. **Data Exploration & Statistical Understanding** (mean/median/SD, histograms/boxplots, correlation matrices);
3. **Data Visualization** (diverse statistical plots and exploratory visual charts);
4. **Predictive Modeling** (feature engineering, train/test splitting, ML/DL training, metric evaluation);
5. **Data Mining & Pattern Recognition** (association rules, frequent itemsets, text mining, clustering, time-series detection);
6. **Interpretability & Report Generation** (feature importance, model parameter interpretation, structured executive summaries).

To convert natural but underspecified requests into automatically verifiable engineering problems, experts in **Stage 2** perform a decisive **"explicit intermediate file contract rewrite"** (Appendices A.11 & A.12):
- **Open-Ended Prose $\to$ Staged File Pipeline**: In Appendix A.11's **Global Terrorism Database (GTD)** case, a broad single-paragraph request is rewritten into 6 chained milestones bound to exact filenames: `gtd.csv` $\to$ `loaded_data.csv` $\to$ `cleaned_data.csv` $\to$ `eda_summary_statistics.csv` + `visualizations.pdf` + `patterns_analysis.csv` + `clustering_results.csv`;
- **Single-Function BCB Task $\to$ File-Persisted Workflow**: Adapting BigCodeBench problems (Appendix A.12) preserves original function signatures and in-memory return types (e.g., `matplotlib.axes.Axes`) while explicitly specifying input directories, filename regex patterns, and persisted PNG naming rules (e.g., `sales_plot_<filename>.png`);
- **High-Difficulty Deep Workflow (Appendix A.13 Hard Prompt)**: An attention-based **Graph Recurrent Neural Network (GRNN) aerial-formation intent recognition** task requires loading multi-sheet trajectories (`data_1.xlsx`–`data_5.xlsx`) and sequentially outputting **7 heterogeneous artifacts** (`graph_structure.json`, `combined_data.csv`, `segmented_data.csv`, `train_data.csv`/`test_data.csv`, `trained_model.h5`, `training_metrics.csv`, `classification_report.txt`, and `confusion_matrix.png`).

Comparing four representative source cases before and after Stage 2 contract rewriting (Appendices A.11–A.13) clarifies how DataSciBench renders open requests deterministically gradable:

| Source & Difficulty Example | Original Prompt Pain Point | Stage 2 Contract-Rewrite Constraints | Verifiable Deliverables & TFC Checkpoints |
| :--- | :--- | :--- | :--- |
| **36-Person Missing Imputation** (A.11 Ex. 1) | Verbally asks to "compute missing ratio and impute weight," omitting filenames and output schemas | Specifies input `data.csv`; requires persisting `missing_values_proportion.csv` and `updated_data.csv` across two steps | Data quality score, zero remaining nulls, exact row/col counts |
| **Global Terrorism DB (GTD)** (A.11 Ex. 2) | Single paragraph blends cleaning, EDA, plotting, trend analysis, and K-means clustering without separable stages | Decomposed into 6 ordered steps explicitly binding inputs/outputs (incl. `visualizations.pdf`, `clustering_results.csv`) | Cleaning completeness, statistical accuracy, chart coverage, Silhouette score |
| **BigCodeBench Sales Plotting** (A.12 Ex. 1) | Returns in-memory `Axes` list only; lacks directory paths, regex patterns, and saved image filenames | Adds directory `data`, regex `csv_\d+\.csv`, and PNG naming rule `sales_plot_<filename>.png` | Native `unittest` + image existence + VLM visual score |
| **5-Step E-Commerce Preprocessing** (A.13 Medium) | Stateful dependency chain (median impute $\to$ 1%/99% clipping $\to$ Z-score $\to$ date formatting $\to$ encoding) | Requires exporting 5 checkpoint files `step1`–`step4` plus `final_cleaned_data.csv` | Localizes exact first failing stage rather than black-box zeroing |

### 2.2 Source Stratification & Bimodal Difficulty Composition (Verified Against `calculate_final_metric.py`)

Cross-referencing Section 5.2, Appendix A.8 (Tables 5 & 6), and constants inside `evaluation_results/calculate_final_metric.py` reveals a sharply bimodal structure across the 222 tasks:

| Source & Difficulty Tier | Tasks | Share | TFC Cases | Data & Task Profile (First-Hand Code & Appendix Audit) |
| :--- | :---: | :---: | :---: | :--- |
| **BigCodeBench Adapted (Easy core)** | **167** | **75.2%** | **352** | Carries native `unittest` tests & starter signatures (`def task_func(...)`); mostly 1–2 step table ops & plots |
| **Self-Curated CSV/Excel (`csv_*`)** | **20** | 9.0% | 58 | Chained multi-step cleaning, imputation, outlier clipping, normalization, and plotting |
| **Self-Curated Human/Real (`human_*`)** | **25** | 11.3% | 82 | Inspired by Data 100 and real CodeGeeX logs; tightly coupled multi-subtask workflows |
| **Self-Curated Deep Learning (`dl_*`)** | **10** | 4.5% | 27 | End-to-end training, epoch logging, and evaluation plots (Note: Sec 5.2 bins difficulty as Easy 167 / Medium 30 / Hard 25) |
| **Full Benchmark Total** | **222** | **100%** | **519** | Averages **2.34** TFC nodes/prompt (**3.04** on self-curated 55 vs. **2.11** on BCB-167) |

### 2.3 TFC Tuple Synthesis & Semi-Automated Ground-Truth Construction Without Prior GT

Writing bespoke reference code and unit tests by hand for 55 ungrounded composite data science problems is prohibitively expensive. DataSciBench tackles this via three steps:
1. **Low-Cost Verification Scaffolding**: `GPT-4o-mini` synthesizes per-prompt tuple lists $\mathbf{R} = \{(\text{T}_i, \text{F}_i, \text{C}_i)_{i=1}^{N}\}$ (named `TMC-list` in repository YAMLs, recording `task_name`, `function`, `metric`, and executable Python check code `code`);
2. **Top-$K$ Metric Vocabulary Convergence**: Because free-form LLM metric names fragment wildly, functions are clustered within each of the 6 categories and pruned to Top-$K$ ($K=5$), yielding **25 reusable standardized aggregate functions** (e.g., under Data Cleaning: `Data Cleaning Completeness`, `DataFrame Shape Validation`, `Data Completeness`, `Normalization Range Check`, and `Data Quality Score`), enabling cross-task aggregation;
3. **Dual-Track GT Locking & Empirical Synthesis Pitfalls (Appendix A.5)**: Self-curated tasks undergo multi-sample strong-LLM Self-Consistency execution followed by manual verification from 6 authors (3-author cross-checks on uncertain cases). Candidly, **Appendix A.5** documents **three high-risk synthesis pitfalls** encountered during LLM-assisted curation:
   - **Canonical Dataset Memory Hallucination**: When customizing well-known public datasets (e.g., Penguins) by deleting selected columns, even `GPT-4o` hardcodes the deleted column names from pretraining memory;
   - **Multi-Table Join-Key Hallucination**: When asked to merge two CSVs, models fabricate plausible join keys instead of inspecting both headers first;
   - **Multilingual Encoding Blindness**: On Chinese CSV files—even when explicitly warned the file is in Chinese—models repeatedly default to `latin` instead of `gbk`, triggering decoding crashes.

## 3. Experimental Suite, Full Results & Source-Split Bimodality

### 3.1 Evaluation Metrics & 23-Model Main Leaderboard (Tables 2, 5, and 6)

> **Terminology Verification Note**: First-hand verification of `arXiv:2502.13897`, the project site, and open-source code confirms there is **no `CVR` abbreviation** in DataSciBench. Its coarse-grained pair is **SR (Success Rate, unbiased `Pass@1` across 10 independent runs)** and **CR (Completion Rate, step-level `0/1/2` scoring)**, paired with fine-grained **VLM-as-a-judge (0–5 scale)** and 5 representative aggregate functions (`F1` Data Quality, `F2` Plot Validity, `F3` Data Accuracy, `F4` Visualization Completeness, `F5` Model Accuracy), combined via Eq. (4): $\mathrm{Score} = 0.05\sum_{i=1}^{5}\mathrm{F}_i + 0.05\,\mathrm{S}_{\text{VLM}} + 0.05\,\mathrm{SR} + 0.65\,\mathrm{CR}$.

All 23 models run under the unified MetaGPT **Data Interpreter** harness (**10 independent trials** per prompt to estimate SR and mean CR). The table below contrasts representative systems across the **full 222 prompts (Table 2)**, **BCB-167 (Table 6)**, and the **55 self-curated composite tasks (Table 5)**:

| Model (Family / Size) | Full SR (%) | Full CR (%) | VLM (0–5) | **Full Score** | **BCB-167 SR / Score** | **Self-Curated-55 SR / CR / Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o-2024-05-13** (API) | **66.31** | **68.44** | **3.91** | **64.51** | **81.62 / 81.81** | **19.82 / 17.89 / 24.32** |
| **DeepSeek-Coder-33B** (Open Code) | 55.86 | 61.23 | 2.29 | **56.76** | 70.12 / 73.11 | 12.55 / 13.53 / 18.49 |
| **GPT-4-Turbo** (API) | 51.93 | 58.87 | 3.09 | 54.65 | 63.35 / 68.14 | 17.27 / 17.36 / 24.24 |
| **GPT-4o-mini** (API) | 50.63 | 57.78 | 3.05 | 54.18 | 63.11 / 67.49 | 12.73 / 17.35 / 24.13 |
| **Claude-3.5-Sonnet** (API) | 47.48 | 58.11 | 2.14 | 52.29 | 60.48 / 68.08 | 8.00 / 11.12 / 15.19 |
| **Qwen2.5-Coder-7B** (Open Code) | 45.18 | 53.11 | 1.48 | 47.67 | 58.02 / 63.15 | 6.18 / 7.87 / 10.79 |
| **Qwen2.5-7B-Instruct** (Open Gen) | 43.83 | 50.74 | 1.43 | 45.99 | 54.43 / 59.52 | 11.64 / 10.11 / 14.40 |
| **o1-mini** (API Reasoning) | 29.77 | 45.26 | 2.87 | 38.78 | 35.15 / 47.77 | 13.45 / 15.43 / 19.41 |
| **DeepSeek-Coder-6.7B** (Open Code) | 37.03 | 41.62 | 1.93 | 38.45 | 45.09 / 47.50 | 12.55 / 13.56 / 18.39 |
| **Meta-Llama-3.1-8B** (Open Gen) | 24.73 | 33.89 | 1.29 | 29.69 | 29.58 / 38.16 | 10.00 / 7.72 / 10.24 |
| **CodeLlama-13B-Instruct** (Open Code) | 10.49 | 14.64 | 0.04 | 12.64 | 13.71 / 17.52 | 0.73 / 0.50 / 0.77 |
| **StarCoder2-15B** (Open Code) | 2.07 | 2.61 | 0.07 | 2.33 | 2.69 / 3.21 | 0.18 / 0.20 / 0.20 |
| **CodeLlama-34B-Instruct** (Open Code) | 0.90 | 1.47 | 0.00 | 1.33 | 1.20 / 1.85 | 0.00 / 0.03 / 0.02 |

### 3.2 Four Counter-Intuitive Experimental & Cross-Benchmark Findings

1. **Source Bimodality: 75% Adapted Legacy Tasks Inflate Headline Scores While 25% Newly Curated Tasks Hold the True Frontier**: On the full 222-prompt Table 2, `GPT-4o` appears comfortably strong at `66.31%` SR—yet splitting Tables 5 and 6 exposes `81.62%` SR on BCB-167 (nearing saturation) versus a dramatic cliff to **`19.82%`** on the 55 self-curated multi-step tasks (`Claude-3.5-Sonnet` drops to `8.00%`). True long-term anti-saturation value resides almost entirely in those 55 chained multi-file workflows.
2. **Strong Reasoning $\neq$ Strong Data Science Agent (`o1-mini` Failure Dissection)**: Despite strong math/coding benchmarks, `o1-mini` achieves just `29.77%` SR, trailing `GPT-4o-mini` (`50.63%`) by over 20 points. Four Appendix B.2 failure cases diagnose **fine-grained contract amnesia**: after finishing cleaning, `o1-mini` immediately calls `return df_clean`, omitting required downstream plotting/KMeans clustering or tuple returns, forgetting `import` statements, or hallucinating a nonexistent `'target'` column triggering `KeyError`.
3. **Inverse Scaling on Legacy Code Models via Harness Format Coupling**: `CodeLlama-34B-Instruct` (`1.33`) collapses far below its 13B (`12.64`) and 7B (`3.31`) siblings, while `StarCoder2-15B` scores `2.33`. Appendix B.2 shows neither model forgot Python—rather, rigid pretraining format priors prevented them from emitting MetaGPT Data Interpreter's required JSON planning wrapper (emitting `[PYTHON]...[/PYTHON]` or prose bullets instead), failing at the harness parser before execution even starts.
4. **High Correlation Yet Distinct Signal Relative to General Code Benchmarks (Table 3 & Figure 6)**: DataSciBench correlates strongly with LiveCodeBench (Pearson $r=0.853$, Spearman $\rho=0.673$) and BigCodeBench ($r=0.823$, $\rho=0.808$), while most models sit above the diagonal on HumanEval scatterplots—confirming multi-step data science workflows remain substantially harder than isolated algorithmic coding.

## 4. Limitations & Boundary Assessment

1. **Over-Weighting of BCB-167 Skews Headline Saturation**: Drawing 167/222 (75.2%) prompts from public BigCodeBench unit-test problems inflates headline optimism, raises pretraining contamination exposure, and biases the suite toward single-function completion, leaving only 55 truly native multi-step tasks (including just 10 DL tasks and only 1 Plot Validity check in the self-curated split).
2. **Tight Coupling to a Single Agent Framework (Data Interpreter)**: Wrapping all 23 models inside MetaGPT Data Interpreter's strict JSON planning protocol wipes out format-sensitive models (`StarCoder2-15B`, `CodeLlama-34B`) at the orchestration layer, confounding harness compatibility with core data science ability.
3. **Coarse Visual Evaluation Criteria**: Section 7 candidly acknowledges that current VLM-as-a-judge chart verification remains imperfect and overly rigid in demanding stylistic identity with a single reference image (colors, line widths, aspect ratio), risking false penalties against cleaner, richer visualizations.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Convert Ambiguous Multi-Step Workflows into Verifiable Pipelines via Explicit Staged I/O File Contracts

- **Paper / First-Hand Anchor**: DataSciBench's Stage 2 expert rewrite transforms open-ended prompts (e.g., GTD terrorism analysis, GRNN intent recognition) into chained specifications binding **each step's exact input file, operation, and persisted deliverable filename** (`.csv` / `.json` / `.h5` / `.pdf` / `.png`), allowing TFC verifiers to assert every intermediate artifact automatically.
- **Actionable Practice**: For multi-step analytics, scientific experimentation, or ETL benchmarks, replace terminal single-answer grading with a structured **Artifact Manifest** declaring milestone file paths and core schema contracts across cleaning, feature engineering, statistical summaries, charts, and model evaluation—jointly achieving end-to-end horizon difficulty and stage-level deterministic diagnosability.
- **Boundaries & Pitfalls**: File contracts must reflect business milestones rather than micromanaging internal implementation (require cleaned DataFrames and summary CSVs, not internal variable names). Always specify unambiguous relative workspace paths (avoiding typos like Appendix A.13's Hard Prompt mixing `.data/` and `..data/` in the same prompt).

### 2. Build a Semi-Automated Ground-Truth Factory: LLM TFC Proposal $\to$ Top-$K$ Function Convergence $\to$ Self-Consistency + Selective Expert Review

- **Paper / First-Hand Anchor**: Without pre-existing ground truth or metrics on 55 composite prompts, DataSciBench uses economical `GPT-4o-mini` to draft `(Task, Function, Code)` prototypes, collapses metric sprawl via Top-$K$ clustering into **25 reusable cross-task functions**, and combines strong-LLM multi-run self-consistency with 6-author review (3-author cross-checks on uncertain cases) to produce 519 executable test cases.
- **Actionable Practice**: Replicate this **three-stage semi-automated GT factory** in open/semi-open AutoBench Builder workflows: (1) draft candidate assertions with a lightweight model and map them onto a **controlled primitive verifier library** (analogous to the 25 aggregate functions, banning one-off uncomparable scripts); (2) run cross-family multi-sample self-consistency across 2–3 frontier models; and (3) **fast-track unanimous consensus items with spot checks while routing divergent cases to 3-expert blind adjudication**, concentrating scarce human effort on genuine edge cases.
- **Boundaries & Pitfalls**: Self-consistency filters random noise but **cannot catch shared systematic hallucinations** across frontier models (e.g., misapplying the same domain formula or recalling stale public schemas); always audit at least 10%–15% of unanimous consensus items manually or via independent data invariants (row conservation, zero-null checks).

### 3. Enforce Strict Ratios Between Adapted Legacy Tasks and Native Frontier Tasks to Prevent Anti-Saturation Dilution

- **Paper / First-Hand Anchor**: Because 75.2% (167/222) of DataSciBench derives from BigCodeBench, `GPT-4o` posts a comfortable `66.31%` headline SR that hides its collapse to `19.82%` on the 55 native multi-step tasks—while sparse categories inside those 55 tasks leave metrics like `F2` with only a single test case.
- **Actionable Practice**: Enforce two portfolio-sizing rules when blending adapted legacy tasks with newly authored frontier problems: (1) **cap legacy-task share** (or quarantine adapted items into a separate `Lite/Sanity` calibration track reported beside the native frontier leaderboard) so saturated subsets never dilute headline difficulty gradients; and (2) enforce **minimum cell quotas** across every task/metric slice (e.g., $\ge$15–20 independent items per reported sub-metric) so no column suffers single-sample collapse.
- **Boundaries & Pitfalls**: Avoid inflating difficulty solely via compute-heavy multi-hour loops (such as 60-epoch DL training) without standardized GPU/timeout budgets; split CPU-second tabular/statistical tracks cleanly from GPU-minute deep learning tracks.

### 4. Mandate De-Memorized Schemas and Encoding Diversity in Corpus Curation (Lessons from Appendix A.5)

- **Paper / First-Hand Anchor**: Appendix A.5 documents three revealing curation failures: `GPT-4o` hardcoding dropped columns from memorized classic datasets (Penguins), fabricating join keys instead of inspecting CSV headers, and repeatedly guessing `latin` instead of `gbk` on explicitly labeled Chinese CSV files.
- **Actionable Practice**: Codify three anti-contamination and realism rules into data-corpus synthesis: (1) **ban unmodified classic teaching datasets** (Titanic, Iris, Penguins, Boston Housing), or fully migrate their table names, column names, category enums, and numeric distributions into novel domains; (2) purposefully build **heterogeneous-key multi-table join tasks** (e.g., `user_id` vs. `uid`) and **non-UTF-8 / multilingual encoding tasks** (GBK, Shift-JIS, UTF-8 with BOM) to convert everyday production pain points into high-signal behavioral probes.
- **Boundaries & Pitfalls**: Non-UTF-8 encodings must remain uniquely discoverable via standard inspection tools (`chardet` or byte-header probing) or prompt cues, avoiding genuinely corrupted unreadable byte streams.

### 5. Decouple Task Data Contracts from Framework-Specific Action Formats for Fair Cross-Model Reuse

- **Paper / First-Hand Anchor**: Running all 23 models strictly inside MetaGPT `Data Interpreter` drove `CodeLlama-34B-Instruct` (`1.33`) and `StarCoder2-15B` (`2.33`) near zero purely due to JSON planning wrapper failures (Appendix B.2) before any analytical coding occurred.
- **Actionable Practice**: Architect benchmarks with strict **task-harness separation**: the benchmark package defines only input files, natural-language task instructions, and terminal deliverable contracts, while execution harnesses live as pluggable adapters supporting native Tool Calling, minimal Bash/Python loops (like [`DAComp-DA`](./dacomp-da.md)'s 4-action DA-Agent), and custom multi-agent frameworks—preventing one framework's prompt grammar from acting as a hidden leaderboard gatekeeper.
- **Boundaries & Pitfalls**: Multi-adapter flexibility should still pair with one minimal, low-boilerplate official Reference Harness (standard Bash + Python execution) frozen as the apples-to-apples baseline across models.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 3)
- **Paper & Official Site**: [arXiv:2502.13897](https://arxiv.org/abs/2502.13897) · [Project Site](https://datascibench.github.io/)
- **Open-Source Code & Dataset**: [GitHub: `THUDM/DataSciBench`](https://github.com/THUDM/DataSciBench) · [Hugging Face: `zd21/DataSciBench`](https://huggingface.co/datasets/zd21/DataSciBench)
- **Related Notes in This KB**: [`DSBench-DA`](./dsbench-da.md) · [`DAComp-DA`](./dacomp-da.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2502.13897` (main text, Tables 1–6, and Appendices A.1–A.13, B.1–B.2), official project site, Hugging Face dataset structure, and GitHub repository sources (`README.md`, `metric/bcb1011/metric.yaml`, `src/evaluator/cr_evaluator.py`, `src/vlm_utils.py`, and `evaluation_results/calculate_final_metric.py`), confirming first-hand that the paper defines `SR / CR` metrics (and contains no `CVR` abbreviation).
