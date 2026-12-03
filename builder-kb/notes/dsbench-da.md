---
title: 'DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?'
short_name: DSBench-DA
year: 2025
authors: Liqiang Jing, Zhehui Huang, Xiaoyang Wang, Wenlin Yao, Wenhao Yu, Kaixin Ma, Hongming Zhang, Xinya Du, Dong Yu (UT Dallas, USC, Tencent AI Lab Seattle)
tags:
- Task Design
- Difficulty & Anti-Saturation
- Ground Truth & Reference Solutions
category: 04-data-analysis-benchmark
one_liner: A 540-task benchmark built from ModelOff and Kaggle competitions using long contexts, multi-table multimodal inputs, and end-to-end workflows to sharpen difficulty gradients.
links:
  paper: https://arxiv.org/abs/2409.07703
  site: https://liqiangjing.github.io/dsbench.github.io/
  dataset: https://huggingface.co/datasets/liqiang888/DSBench
  code: https://github.com/LiqiangJing/DSBench
---

# DSBench: How Far Are Data Science Agents from Becoming Data Science Experts?

**English** | [中文](./dsbench-da.zh.md)

> **Executive Summary**: **DSBench** (Tencent AI Lab Seattle, UT Dallas, and USC; accepted at ICLR 2025 and adopted in OpenAI's ChatGPT agent release evaluation) directly targets four structural distortions of legacy data science benchmarks—overly short instructions, text-only inputs, code-completion-only tasks, and rigid tool-stack lock-in—by curating an end-to-end benchmark from two real competitive arenas: the **ModelOff Financial Modeling World Championships** (archived via Eloquens) and **Kaggle machine learning competitions**. It comprises **466 data analysis (DA) tasks** (38 competition cases spanning 2012–2017) and **74 data modeling (DM) tasks**. Its core construction paradigm combines **high-complexity real-world business/scientific sources, tool-irrelevant end-to-end delivery, and automatically verifiable ground truth**: the DA subset blends long backgrounds averaging **815.44 words**, 31 heterogeneous multi-sheet Excel workbooks (69 sheets, 49 embedded tables, up to 2.76 MB), and 5 prompt images, requiring agents to execute multi-table cleaning and financial reasoning without prescribing tools; the DM subset automatically splits original Kaggle training sets **8:2** to bypass hidden test labels and online submission dependencies, normalizing 18 heterogeneous competition metrics via **RPG (Relative Performance Gap)**. Full-scale evaluation shows that the strongest agent (AutoGen + GPT-4o) achieves only **34.12%** task-level accuracy on DA (versus a **64.06%** human baseline on a 10-competition sample averaging **18.5 minutes** per task), exhibiting strong anti-saturation gradients across both competition release years (66.67% in 2012 $\to$ 13.01% in 2017) and increasing context length.

## 1. Research Motivation: Why Existing Data Science Benchmarks Fall Short of Expert Workflows

In Table 1, the paper systematically compares 13 representative code, web, and data science agent benchmarks (including Spider, MLAgentBench, SWE-Bench, OSWorld, DS-1000, Arcade, Spider2-V, and DSEval), distilling four structural disconnects between traditional benchmarks and authentic data science practice:

1. **Short Instructions and Text-Only Illusion**: Benchmarks such as Arcade average only **18.4 words** per prompt, DS-1000 averages **140.0 words**, and SWE-Bench averages **195.1 words**, while almost all remain strictly text-only. Real business analysts instead confront hundreds to thousands of words of domain rules interleaved with embedded tables, chart images, and multi-sheet raw workbooks (DSBench averages **797.9 words** overall, and **815.44 words** on DA).
2. **Localized Code Completion Standing In for End-to-End Loops**: Tasks in DS-1000 and DSEval test a few lines of function completion or single-step reasoning (code-only), skipping the full workflow of data discovery, messy format cleaning, modeling strategy, iterative debugging, and deliverable verification.
3. **Evaluation Bias from Hard-Bound Tools and Environments**: Most benchmarks lock execution to specific Python libraries or a fixed software environment (`Env. Fix`), violating the **tool-irrelevant and data-centric** nature of real data science—for the same corporate tax or discounted cash flow problem, an expert may legitimately solve it with Excel formulas, Python, or MATLAB.
4. **Construction Tension Between High Complexity and Easy Ground-Truth Verification**: Authentic open-ended analysis rarely yields objective reference answers; DSBench resolves this tension by leveraging two mature competition ecosystems—ModelOff and Kaggle—retaining high-difficulty realistic contexts while naturally pinning down verifiable ground truth (objective multiple-choice/fill-in answers or standardized submission CSVs).

## 2. DSBench Dual-Track Task Taxonomy & Construction Pipeline

DSBench's end-to-end construction and evaluation architecture is organized into two complementary tracks—**Data Analysis (DA)** and **Data Modeling (DM)**—spanning the two core pillars of data science: business-insight computation and predictive model engineering:

```text
+-----------------------------------------------------------------------------------------+
|                      DSBench Dual-Track Task Construction Pipeline                      |
+-----------------------------------------------------------------------------------------+
| [Track A: Data Analysis (DA) - ModelOff / Eloquens]  [Track B: Data Modeling - Kaggle]  |
|  43 raw ModelOff financial modeling competitions      648 crawled Kaggle competitions   |
|        |                                                     |                          |
|        v (remove 5 cases lacking prompts/questions)          v (keep competitions with  |
|  38 retained competitions -> 466 questions (2012-17)            train/test/sample_sub)  |
|        |                                                     |                          |
|        v (strip official answer workbooks; extract           v (script splits original  |
|           intro.txt + multi-sheet Excel + images)               train.csv 8:2 locally)  |
|  Input:  (I intro, D data files, Q question)          Input:  (E description, A train,  |
|  Format: MCQ (often 9 options A-I) / Fill-in                   S test, M sample sub)    |
|  Output: Explicit final answer \hat{A}                Output: Aligned CSV \hat{F}.csv   |
|  Verify: GPT-4o semantic equivalence S(A, \hat{A})    Verify: 18 metric scripts + RPG   |
+-----------------------------------------------------------------------------------------+
```

### 2.1 Data Analysis Subset (DSBench-DA): Deep Reuse of Real ModelOff Business Competitions

The authors selected **ModelOff** (the Financial Modeling World Championships, archived on **Eloquens**—which also explains the typo "Eloquence" in early arXiv abstracts) for its authentic commercial analytics profile: **one case with many linked questions, multi-sheet cross-referencing, frequent messy data, and tool neutrality**. Cross-checking `data_analysis/data.json` against Table 2 of the paper yields the following structural statistics for the DA subset:

| Data Dimension (DA Subset) | Mean | Min | Max | Total | Key Builder-Side Structural Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| Competition cases (`#Challenges`) | — | — | — | **38** | Filtered down from 43 raw cases by removing promptless/questionless items |
| Total questions (`#Questions`) | 12.3 | 3 | 50 | **466** | Spans 2012 (108), 2013 (71), 2014 (45), 2015 (56), 2016 (63), 2017 (123) |
| Introduction word count (`Len_Intro`) | 749.58 | 0 | 28,487* | 28,484 | *Note: Paper Table 2's Max column appears to report ~Total ($749.58 \times 38 \approx 28,484$) |
| Question word count (`Len_Que`) | 65.9 | 6 | 406 | 30,691 | Combined with introduction, average context reaches **815.44 words** |
| Attached Excel files (`#Excel`) | 0.8 | 0 | 2 | **31** | Supports `.xlsx`/`.xlsb`/`.xlsm`; excludes official files containing `answer` in filename |
| Excel file size (KB) | 236.6 | 0.2 | 2,755.9 | 7,333.4 | Single files reach **2.76 MB**—unsolvable by eye or raw LLM text inspection |
| Worksheet count (`#Sheets`) | 2.3 | 1 | 4 | **69** | Cross-sheet references with inconsistent orientation (attributes in first row or column) |
| Embedded prompt tables (`#Table`) | 1.3 | 0 | 12 | **49** | Rate schedules, outage windows, and district-code maps embedded inside text rules |
| Prompt images (`#Image`) | 0.1 | 0 | 1 | **5** | Provides multimodal background context (requiring vision beyond pure text LLMs/agents) |

Formally defined as $\hat{A} = \mathcal{G}(I, D, Q)$, DSBench-DA exhibits four high-discrimination task characteristics:
- **Multimodal Heterogeneous Backgrounds**: A single competition case combines long textual business rules, Markdown/inline tables, images, and external multi-sheet workbooks;
- **Non-Standard Complex Spreadsheets**: Beyond large row counts (intractable without programmatic tools), sheets feature cross-sheet lookups, transposed row/column axes, and heavily corrupted unstructured string fields;
- **Shared Long Context with Tight Constraints Across One-Case Multi-Question Sets**: For example, Appendix I Table 10's **20% Biomass Power Plant Equity Cash-Flow Valuation Case** (`2016-round-1-section-2-chip-off-the-old-block`) packs a 9 MW nameplate capacity, 95% load factor, 6 multi-year outage windows, price caps/floors (Cap \$70/MWh escalating at 2%/yr, Floor \$45/MWh escalating at 1%/yr), dual woodchip suppliers dispatched by lowest unit generation cost subject to quota caps, monthly fixed-cost inflation, actual/365 discounting, and scenario toggles—followed by 13 questions (including 9-way precision decimal MCQs spanning \$81.94–\$82.02 and two million-scale numeric fill-in questions `1661626` and `323272`);
- **High-Noise Dirty Data Cleaning Pressure**: For instance, Table 14's **Smart Meter Tariff Optimization Case** (`MO14-Round-1-Dealing-With-Data-Workbook.xlsx`) puts all readings into a single unsorted column of malformed raw strings inside the `Usage` sheet (e.g., `3 PM Mon 24th-Mar-2014___0.384 kwh`, `__8PM Thu 20-Mar-2014 ____1.523 kwh`, `_1AM Friday 19th-Dec-2014 ___0.209 kwh`), mixing missing weekday prefixes, ordinal suffixes, extraneous underscores, and irregular whitespace—causing naive regular expressions to silently drop vast fractions of records.

### 2.2 Data Modeling Subset (DSBench-DM) Comparison: Equally Real, Radically Different Difficulty Mechanics

To complement analytical reasoning with predictive modeling, DSBench filtered **648 Kaggle competitions** down to **74 competitions** that cleanly supply the `train`, `test`, and `sample_submission` trio, automatically splitting the labeled original training set **8:2** into local training/test partitions (`train.csv` / `test.csv` plus hidden ground truth `test_answer.csv`), formalized as $\hat{F} = \mathcal{G}(E, A, S, M)$. Comparing the statistics and task dynamics of DA versus DM highlights stark contrasts:

| Comparison Dimension | Data Analysis Subset (DSBench-DA) | Data Modeling Subset (DSBench-DM) |
| :--- | :--- | :--- |
| Source & scale | ModelOff (Eloquens), **38 competitions / 466 tasks** | Kaggle, **74 competitions** (auto-filtered from 648) |
| Data scale profile | 31 Excel files, mean **236.6 KB** (7.33 MB total) | Mean train set **287k samples / 61 GB** (max 487 GB, **4,519 GB** total) |
| Context profile | Mean 749.6-word intro + 65.9-word prompt, with images & inline tables | Mean **688-word** task/eval/data description (mean 79,187 total text+data length) |
| Core deliverable | Exact multiple-choice option or numeric/text answer $\hat{A}$ | Schema-aligned prediction submission file $\hat{F}$ (`.csv`) |
| Metrics & normalization | Task-level Acc + Competition-level macro Acc (GPT-4o semantic equivalence) | **Task Success Rate** (error-free CSV output) + **RPG** (across **18** metrics) |
| Primary difficulty drivers | **Strongly driven by context length and source year** (longer/newer = harder) | **Weakly correlated with input length/year**; driven by column semantics & engineering stability |

DM's **Relative Performance Gap (RPG)** metric is defined as:

$$\mathrm{RPG} = \frac{1}{N}\sum_{i=1}^{N}\max\!\left(\frac{p_i - b_i}{g_i - b_i},\, 0\right)$$

where $p_i = f_i(F_i, \hat{F}_i)$ is the agent submission's score on the competition's native metric (18 metrics `m0–m17`, with ROC, RMSLE, and RMSE most frequent), $b_i$ is the baseline score of the original `sample_submission` file, and $g_i$ is the metric's theoretical optimal ground-truth ceiling (`GT` perfect score in `show_result.py`); missing submissions or `NaN` scores receive 0 for that competition.

## 3. Experimental Design, Core Results & Difficulty Dynamics

### 3.1 Evaluated Systems and Interaction Environment Differences

The paper evaluates both **Model-only** baselines and **Agent systems (LLM + tool environments)** under greedy decoding and single-run `Pass@1`:
- **Model-only**: LLaVA-1.5-13B, Llama3-8B/70B, GPT-3.5-turbo-0125, GPT-4-turbo-2024-04-09, GPT-4o-2024-05-13, GPT-4o-mini, Claude-3.5-Sonnet-20240620, and Gemini-1.5-Pro-exp-0801. Inspection of the open-source code shows that Model-only DA evaluation flattens all Excel sheets into plain text via Pandas `df.to_string(index=False)` and concatenates them into the prompt (frequently triggering severe context truncation and discarding Excel formulas).
- **Agent Systems**: The open-source multi-agent framework **AutoGen** (configured with host `LocalCommandLineCodeExecutor` executing Python, `max_consecutive_auto_reply=10`, and `reflection_with_llm` producing the final summary) and the proprietary **OpenAI Code Interpreter** (Assistant API with uploaded data files).

### 3.2 Core DA & DM Experimental Results (Tables 4, 6, and 8)

| Framework | Backbone Model | DA Task Acc (%) | DA Comp Acc (%) | DA Total Cost (\$) | DM Task Success (%) | DM RPG (%) | DM Total Cost (\$) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Model-only** | LLaVA-1.5-13B | 11.59 | 7.01 | — | — | — | — |
| Model-only | Llama3-70B | 23.39 | 14.95 | — | — | — | — |
| Model-only | GPT-4-Turbo | 25.97 | 17.21 | 117.90 | — | — | — |
| Model-only | GPT-4o | 28.11 | 19.26 | 67.56 | — | — | — |
| Model-only | Claude-3.5-Sonnet | 6.01 | 3.83 | 64.98 | — | — | — |
| Model-only | **Gemini-1.5-Pro** | **31.55** | **24.81** | 18.26 | — | — | — |
| **AutoGen** | Llama3-70B | 21.89 | 13.64 | — | 16.22 | 7.79 | — |
| AutoGen | GPT-4o-mini | 28.11 | 21.01 | 2.95 | 22.97 | 11.24 | 0.10 |
| AutoGen | GPT-4-Turbo | 30.69 | 22.68 | 105.89 | **87.84** | **45.52** | 19.34 |
| AutoGen | **GPT-4o** | **34.12** | **26.72** | 114.05 | 71.62 | 34.74 | 12.27 |
| **Code Interpreter** | GPT-4-Turbo | 26.39 | 21.82 | 128.85 | 54.05 | 26.14 | 38.81 |
| Code Interpreter | GPT-4o | 23.82 | 22.65 | 87.04 | 44.59 | 19.87 | 19.26 |
| **Human\*** | Human Baseline | **64.06** | **67.33** | — | **100.00** | **65.02** | — |

> **Accounting Note**: Human baselines are evaluated on sampled subsets—DA uses **10 randomly sampled competitions** (averaging **1,107.7 s $\approx$ 18.5 minutes** per question; on this 10-competition subset, the best agent is Code Interpreter + GPT-4o at **33.65%**, trailing humans by **30.41 percentage points**); DM reproduces **22 runnable** Kaggle human competitor scripts. Additionally, the paper's abstract cites `34.74%` as the best DM RPG (AutoGen + GPT-4o), whereas Table 6 actually records `45.52%` RPG and `87.84%` completion for AutoGen + GPT-4-Turbo.

### 3.3 Four High-Value Difficulty Laws and Failure Patterns for Builders

1. **Positive Correlation Between Source Year and Authentic Complexity (Table 5)**: On DA, AutoGen + GPT-4o's accuracy drops off a cliff from **66.67% (2012) and 61.97% (2013)** down to **17.78% (2014), 17.86% (2015), 14.29% (2016), and 13.01% (2017)**. The authors note that as analytical tools evolved, later competitions dramatically escalated multi-table coupling and financial modeling complexity; in contrast, Kaggle DM completion rates stay roughly flat around ~50% across eras (dipping to 25.00% in 2021–2023 due to task-type variance).
2. **Divergent Context-Length Effects Between DA and DM (Figures 5 & 6)**: DA accuracy declines monotonically as total context length grows (requiring pinpoint extraction of binding clauses across verbose rules and large workbooks), whereas DM completion rate shows no clear trend with context length (identifying train/test files and the target column suffices to build a runnable pipeline).
3. **Solution Complementarity and Negative Scaffolding Returns on Weak Models**: Llama3-8B and GPT-3.5 score similarly overall (solving 61 vs. 79 tasks), yet GPT-3.5 covers only **64.21%** of the tasks solved by Llama3-8B. Moreover, wrapping weaker models (Llama3-8B/70B) in AutoGen slightly *reduces* accuracy below Model-only (e.g., Llama3-70B drops from 23.39% to 21.89%), showing that multi-turn tool orchestration demands a minimum threshold of instruction-following fidelity.
4. **Three Canonical Failure Attributions and Case Dissections (Appendices H & I)**: The paper categorizes three primary failure modes backed by full dialogue transcripts in the appendix:

| Failure Mode | Real Paper Case (Appendix I) | Recorded Model / Agent Behavior | Builder Takeaway for Difficulty Design |
| :--- | :--- | :--- | :--- |
| **Data Semantics Misunderstanding** | Excelstan District Voting Case (Table 9: 1,000 voters, 9 district code ranges `105–194`) | `GPT-4o` misreads 10 codes per district as "10 voters per district," completely ignoring the 1,000-row table and missing the answer `I. 121` | Embedding code-mapping tables inside long prose separated from raw detail sheets exposes "header-only shortcut reasoning" |
| **Data Localization & Dirty Cleaning Failure** | Smart Meter Renewal Optimization (Table 14, `MO14-Round-1-Dealing-With-Data`) | Single `Usage` column mixes irregular underscores, ordinal dates, and missing weekdays; `AutoGen + GPT-4o`'s regex silently drops 95% of rows (only 34 kept in Feb), computes `0.855 kWh`, and blames the benchmark options | Authentic non-standard dirty strings force agents to verify full-row coverage rather than stopping once code exits with status 0 |
| **Modeling Strategy Deficit & Compute Downgrade** | Automated Essay Scoring DM Case (Table 14, `automated-essay-scoring-2`, 24k essays) | `AutoGen + GPT-4` starts with TF-IDF(5000) + RandomForest, hits timeout (`Exit code 124`), and falls back to 1,000-feature linear regression just to emit a CSV | End-to-end modeling tests not only algorithmic intuition but engineering trade-offs under real time and compute budgets |

Appendix Table 14 also showcases a **Modified Three-Dice Monte Carlo Simulation** task solved cleanly by `AutoGen + GPT-4o` (5,000 trials, up to 50 rerolls yielding win probability `73.36% -> d) >70%`), illustrating that when tasks emphasize programmatic stochastic simulation rather than heavy dirty-table cleaning, Python-equipped agents reliably realize their tool advantage.

## 4. Limitations & Boundary Assessment

1. **Narrow DA Domain Scope and Temporal Aging**: All 466 DA questions originate from 2012–2017 ModelOff financial Excel competitions centered on DCF, tax, and operational calculations, omitting exploratory open-ended reporting, causal root-cause diagnosis, and modern SQL/warehouse engineering (gaps subsequently addressed by [`DAComp-DA`](./dacomp-da.md)). Because every source case is publicly archived on Eloquens and Kaggle, pretraining contamination risk cannot be dismissed—even though 2014–2017 low scores confirm models cannot trivially solve them by recall alone.
2. **Asymmetric Model vs. Agent Interfaces and Sparse Visual Coverage**: The entire DA set includes only **5 images** (mean 0.1 per competition), and in `eva_autogen_gpt.ipynb` image file paths are passed to AutoGen purely as text rather than routed through a native vision encoder. Meanwhile, flattening large workbooks via `to_string` for Model-only baselines introduces severe formatting distortion and truncation artifacts.
3. **Single-Run Variance and Heavy DM Storage Footprint**: Driven by API cost constraints, every experiment runs only once (single-sample estimate with no variance bounds). On the DM track, the 74 competitions consume **4,519 GB** in total (up to 487 GB for one competition), raising a steep storage and compute barrier for full local reproduction or large-scale RL/agent iteration.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Reuse High-Complexity Professional Competitions to Achieve a Pareto Balance Between Realism and Verifiability

- **Paper / First-Hand Anchor**: Rather than synthesizing "toy CSV + one-sentence prompt" problems with LLMs, DSBench builds on **ModelOff financial modeling championships** and **Kaggle competitions**, preserving 815-word business specifications, messy multi-sheet workbooks, and 18 predictive metrics while securing objective verifiable ground truth (MCQs, exact fill-ins, standard CSVs) that still take human experts **18.5 minutes** per task.
- **Actionable Practice**: When constructing domain analytics or business decision benchmarks, prioritize real competition archives or operational workbooks exhibiting **"long authentic rules + messy raw attachments + exact auditable outcomes"** (e.g., FMWC/ModelOff, actuarial/audit casebooks, Kaggle/Tianchi, real BI/ops tickets). Pair them with automated structural filters—like DSBench's 43$\to$38 ModelOff and 648$\to$74 Kaggle funnels—to harvest tasks that support batch local splitting and offline verification without manual rewriting.
- **Boundaries & Pitfalls**: Scraping public historical competitions brings two immediate hazards: (1) **licensing and redistribution compliance** (DSBench restricts usage to non-commercial research and requires respecting upstream copyrights); and (2) **pretraining data leakage** (especially for 2012–2017 problems). For long-horizon anti-saturation benchmarks targeting frontier models, apply **numeric parameter perturbation, schema restructuring, entity anonymization, or temporal window recomputation** instead of republishing raw originals verbatim.

### 2. Engineer High-SNR Difficulty Gradients via Messy Multi-Sheet Layouts, Buried Clauses, and One-Case Multi-Question Coupling

- **Paper / First-Hand Anchor**: DSBench-DA's year-stratified breakdown (Table 5) uncovers an instructive difficulty law—2012–2013 straightforward table tasks sit near 62%–67%, whereas 2014–2017 tasks featuring dirty-string cleaning and coupled financial models plunge to **13%–18%**. Appendix I's smart-meter case proves that a single uncleaned column mixing ordinal dates, irregular underscores, and erratic whitespace causes GPT-4o to silently drop 95% of rows even across multi-turn self-debugging.
- **Actionable Practice**: Elevate DA difficulty through four realistic friction factors rather than obscure jargon: (1) **non-standard table layouts** (row-oriented headers, cross-sheet lookups, merged cells, mixed text fields); (2) **dispersed long-context constraints** (scattering inflation start dates, outage windows, supplier caps, and rounding bans across 700+ words); (3) **stateful one-case multi-question progressions** (moving from foundational calculations to scenario toggles and tight valuation MCQs with 9 closely spaced distractors like `$81.94–$82.02` demanding two-decimal precision); and (4) **mixed response formats** (interleaving MCQs with free-form numeric fill-ins to block guessing shortcuts).
- **Boundaries & Pitfalls**: Whenever injecting messy formats or intricate rules, co-author **executable end-to-end reference scripts** at construction time to verify that every question uniquely reproduces its exact ground truth under one unambiguous interpretation, eliminating unsolvable dead tasks caused by vague prose or unspecified outlier conventions.

### 3. Deliver Tool-Irrelevant Raw Files to Avoid Locking the Benchmark to a Single Tech Stack

- **Paper / First-Hand Anchor**: DSBench explicitly frames real data science as **tool-irrelevant and data-centric**—shipping raw Excel/CSV/image artifacts alongside unambiguous targets so evaluated systems may freely choose direct reasoning, Python, Excel formulas, or diverse agent harnesses rather than memorizing a single Pandas API signature as in DS-1000. Empirically, swapping the interaction framework on the identical backbone (Model-only vs. AutoGen vs. Code Interpreter) swings scores by **10+ percentage points**.
- **Actionable Practice**: Package **raw business files (`.xlsx`/`.csv`/`.sqlite`/`.png`) decoupled from task prompts**, constraining only the final deliverable contract (exact answer, schema-compliant CSV, or structured report) without restricting intermediate tools or library versions. Simultaneously ship a clean, reproducible official Reference Harness (such as a containerized Python/SQL runtime) to prevent distorted comparisons against pure text models.
- **Boundaries & Pitfalls**: Tool-irrelevance must never mean an uncontrolled runtime. Auditing DSBench's repo reveals AutoGen running `LocalCommandLineCodeExecutor(work_dir="coding")` directly on the host while excluding answer sheets solely by checking whether `"answer"` appears in the filename—our own benchmarks must enforce **container-level sandbox isolation** and **physical removal of ground-truth files from mounted volumes** to block accidental disk leakage or host tampering.

### 4. Pair Automated Train/Test Splitting with Tiered Data-Size Budgets for Reproducible Large-Scale Modeling Benchmarks

- **Paper / First-Hand Anchor**: DSBench-DM's automated 8:2 split of Kaggle training sets neatly sidesteps hidden competition test labels to enable fully offline automated evaluation across 74 real ML competitions—yet its **4,519 GB** aggregate footprint (487 GB peak) creates steep engineering friction for reproduction, CI runs, and RL rollouts.
- **Actionable Practice**: Beyond shipping reproducible offline split scripts and local verifiers, apply **tiered data-scale budgeting** during benchmark design: keep the majority of core tasks under ~100 MB to support fast parallel container execution, reserve a clearly tagged stress-test tier for multi-GB tables/corpora, and explicitly declare memory, disk, and per-task timeout budgets so compute timeouts (as in the essay-scoring case) do not silently masquerade as modeling failures.
- **Boundaries & Pitfalls**: For time-series forecasting or grouped-entity tasks (e.g., epidemic forecasting or customer retention), **never apply naive random 8:2 splitting**, which introduces severe temporal look-ahead leakage or cross-split entity leakage and inflates scores; enforce temporal or group-aware splits and disclose the exact splitting protocol in the dataset card.

### 5. Build Dual-Granularity Sampled Human Baselines and Blind-Modality Audits to Validate Ceilings and Modality Utility

- **Paper / First-Hand Anchor**: DSBench benchmarks human performance on 10 sampled DA competitions (64.06% task-level, 67.33% competition-level, 18.5 min/task) and 22 runnable Kaggle scripts (65.02% RPG), cleanly anchoring the human-agent gap. Yet DA includes only 5 images overall, and the AutoGen baseline never feeds those images into a vision encoder.
- **Actionable Practice**: Before freezing any benchmark release, measure **human expert accuracy and completion time on a stratified 10%–20% sample**, auditing human errors to separate genuine difficulty from prompt ambiguity. Whenever a benchmark claims multimodal evaluation (images/charts/screenshots), run a **blind-modality ablation probe** (stripping images and re-running a strong text-only model) to confirm multimodal tasks are numerous enough and truly require visual information unavailable in text.
- **Boundaries & Pitfalls**: Re-running historical public human code (as in DSBench-DM, where only 22 of 74 Kaggle scripts still executed due to bit-rot dependencies) introduces survivorship bias; record and freeze runnable Docker images alongside expert reference solutions at curation time.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 1)
- **Paper & Official Site**: [arXiv:2409.07703 (v3, ICLR 2025)](https://arxiv.org/abs/2409.07703) · [Project Site](https://liqiangjing.github.io/dsbench.github.io/) · [OpenAI ChatGPT Agent Release Blog](https://openai.com/index/introducing-chatgpt-agent/)
- **Open-Source Code & Dataset**: [GitHub: `LiqiangJing/DSBench`](https://github.com/LiqiangJing/DSBench) · [Hugging Face: `liqiang888/DSBench`](https://huggingface.co/datasets/liqiang888/DSBench)
- **Related Notes in This KB**: [`DAComp-DA`](./dacomp-da.md) · [`DataSciBench`](./datascibench.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2409.07703` (main text plus all cases and tables in Appendices A–I), official project site, Hugging Face dataset metadata, and GitHub source files (`data_analysis/data.json`, `compute_answer.py`, `show_result.py`, `eva_autogen_gpt.ipynb`, `eval_Claude.ipynb`, `data_modeling/score4each_com.py`, and `data_modeling/show_result.py`). All figures, formulas, year breakdowns, and implementation details were verified item by item against first-hand sources.
