---
title: 'DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle'
short_name: DAComp-DA
year: 2025
authors: Fangyu Lei, Jinxiang Meng, Yiming Huang, Junjie Zhao, Yitong Zhang, Jianwen Luo, Xin Zou, Ruiyi Yang, Wenbo Shi, Yan Gao, Shizhu He, Zuo Wang, Qian Liu, Yang Wang, Ke Wang, Jun Zhao, Kang Liu (CASIA, UCAS, ByteDance Seed, TikTok, UC San Diego, NUS)
tags:
- Rubric Design
- Open-Ended & Deliverable Grading
- Judge Calibration & Alignment
category: 04-data-analysis-benchmark
one_liner: Dissecting DAComp's four-level multi-path rubrics, text/vision GSB judging, cascading DuckDB execution metrics, and four-dimensional judge calibration.
links:
  paper: https://arxiv.org/abs/2512.04324
  site: https://da-comp.github.io/
  dataset: https://huggingface.co/datasets/DAComp/dacomp-da
  code: https://github.com/ByteDance-Seed/DAComp
---

# DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle

**English** | [中文](./dacomp-da.zh.md)

> **Executive Summary**: **DAComp** (CASIA, ByteDance Seed, TikTok, and collaborators; December 2025) sets a high-water mark in evaluation methodology for hybrid benchmarks spanning **deterministic repository-scale engineering and open-ended business analytics with visualizations**. Across **210 bilingual tasks** (110 DE + 100 DA, English and Chinese isomorphic), the team builds two tightly integrated judging suites: (1) on **DAComp-DE**, a DuckDB deterministic execution ladder progressing from **CS (isolated node scoring) $\to$ CFS (DAG cascading zero-out) $\to$ SR (strict full-repo pass)** cleanly separates per-file SQL coding accuracy from cross-layer dependency orchestration; (2) on **DAComp-DA**, a six-dimensional hybrid judge fuses a **four-level multi-path hierarchical rubric (60% weight, jointly auditing final reports and execution traces)** with **5-baseline Good–Same–Bad (GSB) pairwise comparison (40% weight, split 20% text and 20% visual charts)**, backed by a gold human audit of **300 outputs from 8 models, 7,000+ rubric items, and 600 GSB pairs** across four calibration dimensions (human agreement, cross-family judge consistency, weight sensitivity, and 8-run random variance `<0.35`). Combining the paper with a first-hand audit of `ByteDance-Seed/DAComp`'s open-source judge code (`rubric_scoring.py`, `pipeline.py`, `tasks.py`), this note unpacks its grading mechanics, weight allocation, and remaining blind spots.

## 1. Dual-Modality Hybrid Judging Architecture (Paper + Code Audit)

DAComp aligns distinct grading mechanisms to each track's degree of determinism, realized in code across three dedicated evaluation pipelines:

```text
+-----------------------------------------------------------------------------------------+
|              DAComp Judging & Metric Aggregation Architecture (Code-Audited)            |
+-----------------------------------------------------------------------------------------+
| [Track A: DE-Impl (30) & DE-Evol (50) -- DuckDB Deterministic Suite (dacomp-de)]        |
|   Input: Candidate run.py -> DuckDB database  vs.  Gold DuckDB + evaluation_config.yaml |
|   Tolerance: Core business columns only | Ignore timestamps | Round numerics to 2 dec.  |
|   3-Tier Execution Ladder:                                                              |
|     (1) CS  : Inject Gold upstream tables per node; layer-weighted (isolated SQL skill) |
|     (2) CFS : Run predicted DAG end-to-end; any failed ancestor zeroes all descendants  |
|     (3) SR  : All nodes pass (relaxed to practical threshold CFS_d >= 80 on DE-Evol)    |
+-----------------------------------------------------------------------------------------+
| [Track B: DA (100 EN/ZH Tasks) -- 6-Dim Hybrid LLM/VLM Judge (dacomp-da)]               |
|   Deliverables: <id>.md (report) + <id>-traj.txt (trace) + linked .png visualizations   |
|   |-- Channel 1 (--rubrics-model): 4-level multi-path rubric (0.60; report + trace)     |
|   |     Sub-dims: Completeness (14%) + Accuracy (66%) + Insightfulness/Concl. (20%)     |
|   |     Routing:  Select optimal matching Path per Standard; aggregate leaves bottom-up |
|   |-- Channel 2 (--gsb-model-text): Text GSB vs. 5 baselines (Read. 0.10 + Depth 0.10)  |
|   |-- Channel 3 (--gsb-model-vis):  Vision GSB vs. 5 baseline charts (Vis 0.20)         |
|   |     Dead-zone: raw > +3.0 -> G(+1), [-3, +3] -> S(0), < -3.0 -> B(-1); no img -> 0  |
|   `-- Total: Score_DA = 0.60*Rubric + 0.10*GSB_Read + 0.10*GSB_Depth + 0.20*GSB_Vis     |
+-----------------------------------------------------------------------------------------+
| [Track C: DE-Arch (30) -- Flat Evidence-First Rubric Judge (evaluation_suite_arch)]     |
|   3 Dims: Business alignment / Technical feasibility & completeness / Design quality    |
|           (No GSB; strictly enforces "No Evidence, No Credit" policy)                   |
+-----------------------------------------------------------------------------------------+
```

## 2. Deep Dissection of Core Grading Mechanics

### 2.1 DAComp-DA Four-Level Multi-Path Rubric & Three-Tier Accuracy Verification

Flat checklists grading open-ended business reports routinely suffer a false dichotomy: overly rigid rubrics penalize valid alternative methods (false negatives), while vague checklists reward eloquent reports with fabricated numbers (false positives). DAComp-DA addresses both via a four-level tree and three-tier Accuracy anchoring:

1. **Four-Level Hierarchy & Optimal Path Routing (Max-Path Selection)**:
   - Decomposes each business prompt into **`Requirement` $\to$ `Standard` (sub-requirement) $\to$ `Path` (mutually exclusive methodology) $\to$ `Sub-standard` (leaf item)** (averaging 3.1 / 5.7 / 12.7 / 22.4 across the suite; see Table 11's regional penetration and profitability example).
   - Every leaf item enforces **Dimensional Separation**: isolating what steps were executed (**Completeness, 14%**), whether numbers/logic are right (**Accuracy, 66%**), and whether business takeaways are substantive (**Insightfulness, 20%**)—preventing a single calculation error from zeroing out step coverage or strategic synthesis, while stopping flawless prose with wrong numbers from scoring high.
   - At grading time, the LLM judge **identifies and binds the best-matching Path** per Standard, evaluates only that Path's leaves, and aggregates bottom-up:

   $$\mathrm{Score}_{\text{rubric}}(\mathcal{O}, \mathcal{R}) = \frac{\sum_{k=1}^{N} s_k}{\sum_{k=1}^{N} w_k}, \qquad s_k = \Lambda(c_k, \mathcal{O}) \in [0, w_k]$$

2. **Trajectory-Aware Rubric Judging**: Auditing `dacomp-da/evaluation_suite/core/pipeline.py` confirms that the rubric judge ingests both the final Markdown report and the full execution log `<instance_id>-traj.txt`. This enables direct verification that cited numbers genuinely originated from executed sandbox code and valid formulas (e.g., catching Table 21's bug where an agent computed a simple mean instead of weighted unit price), curbing unsupported numerical hallucination.
3. **Three-Tier Progressively Relaxed Accuracy Anchoring (Appendix 11.1)**:
   - **Tier-1 Numeric Anchors**: Exhaustible deterministic metrics embed exact pre-computed ground-truth values (e.g., `West-Consumer avg ≈ 29.72%`, `Central-Corporate ≈ 20.22%`);
   - **Tier-2 Pseudo-Code Anchors**: When computation rules are well-defined yet downstream weighting varies, canonical pseudo-code locks down inputs, sorting, aggregation, and null boundaries for process-level verification;
   - **Tier-3 Principle-Based Soft Layer**: For genuinely novel valid strategies not enumerated upfront (e.g., gradient boosting + SHAP attribution instead of linear regression coefficients), credit is granted under three principles—**methodological appropriateness, implementation rigor, and sound inference boundaries**—curbing systematic false negatives.

### 2.2 Dual-Channel Text & Vision GSB Pairwise Judging (Source-Level Details)

Because absolute rubrics struggle to calibrate report readability, analytical depth, and chart aesthetics/clarity, DAComp adopts industrial search evaluation's **Good–Same–Bad (GSB) pairwise relative judge**, evaluating only final deliverables (without traces) against **5 fixed cross-model reference reports (`gsb_ref_0`–`gsb_ref_4`)**:

$$\mathrm{Score}_{\text{gsb}}(\mathcal{O}, \mathcal{O}_{\text{base}}) = \frac{\max(0,\, |G| - |B|)}{|G| + |S| + |B|}$$

Auditing `core/rubric_scoring.py`, `core/pipeline.py`, and `core/tasks.py` surfaces **four concrete implementation details** not spelled out in the main paper prose:
- **Explicit Sub-Dimension Weights (`WEIGHTED_COMPONENTS`)**: While the paper writes $\mathrm{Score}_{\text{da}} = \alpha \cdot \mathrm{Score}_{\text{rubric}} + (1 - \alpha) \cdot \mathrm{Score}_{\text{gsb}}$ ($\alpha = 0.6$), the source code splits the `0.4` GSB share into **Readability `0.10` + Analytical Depth/Professionalism `0.10` + Visualization `0.20`**—meaning **visualization alone drives 20% of the final score**, acting as a decisive separator between frontier generalists and code-centric models.
- **Symmetric Dead-Zone Threshold (`POS_THRESHOLD = 3.0`)**: Each pairwise call emits a continuous preference score `raw`, mapped in `trans_gsb_score` via `raw > 3.0 -> +1 (Good)`, `[-3.0, 3.0] -> 0 (Same)`, and `raw < -3.0 -> -1 (Bad)`, averaged over the 5 baselines and floored at `max(0, avg)`—using the `[-3, +3]` dead zone to damp minor judge jitter.
- **Zero-Image Short-Circuit & Modality Separation**: `pipeline.py` immediately returns `_NO_IMAGE_VIS_RESPONSE` (0 visualization points) whenever no output charts are detected, saving wasted VLM calls; GSB cleanly splits `--gsb-model-text` and `--gsb-model-vis` (restricting chart grading to `VISION_CAPABLE_MODEL_CONFIGS`).
- **Single-Order Pairwise Comparison Headroom**: Inspecting the `eval_gsb` loop in `tasks.py` shows each reference baseline is compared in a single prompt order (with JSON schema checks and retries) without A/B position-swap dual grading. While averaging over 5 baselines plus the `[-3, +3]` dead zone substantially dilutes order noise, adding position swaps remains a worthwhile upgrade for high-stakes leaderboards.

### 2.3 DAComp-DE Deterministic Three-Tier Execution Ladder: Why CS / CFS / SR Separation Matters

For multi-stage SQL pipelines (Staging / Intermediate / Marts), DAComp-DE's DuckDB verifier defines three monotonically stricter metrics (Appendix 6.1):

$$\mathrm{CS}_d = 100 \cdot \sum_{\ell \in \mathcal{L}} \alpha_\ell \frac{\sum_{t \in \mathcal{T}_{d,\ell}} w_{d,t} m_{d,t}^{\text{gold-up}}}{\sum_{t \in \mathcal{T}_{d,\ell}} w_{d,t}}, \quad s_{d,j}^{\mathrm{CFS}} = m_{d,j} \prod_{k \in \mathrm{Anc}_d(j)} s_{d,k}^{\mathrm{CFS}}, \quad \mathrm{SR}_d = \prod_{j \in V_d} m_{d,j}$$

Here `CS` feeds **Gold upstream tables** into each node independently (isolating local SQL generation skill at higher RAM cost—the official README recommends $\ge$16 GB RAM); `CFS` executes the predicted DAG end to end, recursively zeroing all downstream descendants if any ancestor fails; `SR` demands full-repository perfection (relaxed on DE-Evol to $\mathrm{CFS}_d \ge 80$). Three anti-false-negative tolerances accompany table diffs: **verify core business columns only, exclude timestamp columns, and round numeric values to 2 decimal places**. This ladder quantitatively exposes how "local SQL competence collapses under full-pipeline orchestration" (verified against Appendix 9.2 Tables 16–19):

| Model (DE-Impl Diagnostic Slice) | CS $\uparrow$ | CFS $\uparrow$ | Data Type Err (%) | Missing Col (%) | SQL Omission (%) | Dep. Error (%) | Upstream Prop. / Own Logic Err (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-5** | **61.98** | **30.79** | 2.22 | **0.29** | **5.18** | 66.01 | **30.41 / 10.05** (~3.0$\times$) |
| **Gemini-2.5-Pro** | 55.32 | 27.66 | 4.25 | 5.74 | 15.17 | 67.31 | **26.62 / 10.96** (~2.4$\times$) |
| **Qwen3-Coder** | 54.21 | 23.64 | 5.54 | 1.38 | 22.88 | 66.13 | 26.03 / 10.88 |
| **DeepSeek-V3.1** | 50.04 | 22.33 | 6.88 | 3.00 | 28.58 | 65.68 | 25.77 / 11.68 |
| **Qwen3-235B-A22B** | 20.15 | 2.43 | 5.74 | 34.73 | 89.79 | 73.94 | 10.82 / 31.24 |
| **Qwen3-8B** | 15.33 | 1.31 | 4.57 | 16.82 | 95.74 | 70.55 | 5.77 / 28.85 |

Every model—including GPT-5—suffers **>65% dependency errors** (roughly split between missing and extra dependencies on DE-Impl, while weaker models skew strongly toward missing dependencies on DE-Evol). Worse, in downstream Marts computed by frontier models, **upstream-propagated errors outnumber local logic errors by 2.4–3.0$\times$** (as in Appendix Fig. 15, where a single duplicate `is_most_recent = true` row in Staging doubles intermediate billing and inflates executive summary tables)—proving that isolated single-SQL grading misses the dominant mode of enterprise failure.

## 3. Four-Dimensional Judge Calibration & Key Empirical Findings

DAComp provides one of the most rigorous statistical audits of LLM-as-a-Judge in data science benchmarking (Section 3.6 & Appendix 7.4), anchored on double-blind human annotations across **300 outputs from 8 models, 7,000+ rubric items, and 600 GSB pairs**:

### 3.1 Dimension 1: Multi-Granularity Human–Judge Agreement (Table 7)

| Judge / Rater | Rubric Item ($\kappa_w$/$\alpha$) $\uparrow$ | Rubric Case ($\mathrm{ICC}(A,1)$) $\uparrow$ | Model Rank ($\tau_b$) $\uparrow$ | GSB Read. ($\kappa_w$) $\uparrow$ | GSB Prof. ($\kappa_w$) $\uparrow$ | GSB Vis. ($\kappa_w$) $\uparrow$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human Inter-rater** | **0.906** | **0.925** | **1.000** | **0.601** | **0.751** | **0.753** |
| **Gemini-2.5-Flash (Default)** | **0.834** | **0.890** | **1.000** | 0.604 | 0.759 | 0.735 |
| o4-mini | 0.827 | 0.881 | 1.000 | **0.609** | 0.758 | 0.742 |
| Gemini-2.5-Pro | 0.808 | 0.878 | 1.000 | 0.602 | 0.765 | **0.751** |
| GPT-4.1 | 0.797 | 0.848 | 1.000 | 0.596 | **0.786** | 0.748 |
| Kimi-K2-Thinking (Text-only) | 0.808 | 0.872 | 1.000 | 0.575 | 0.732 | — |
| DeepSeek-V3.1 (Text-only) | 0.782 | 0.870 | 1.000 | 0.588 | 0.725 | — |
| Qwen3(-VL)-235B | 0.737 | 0.758 | 1.000 | 0.531 | 0.713 | 0.682 |
| Qwen3(-VL)-30B | 0.680 | 0.775 | 1.000 | 0.507 | 0.691 | 0.656 |

> **Psychometric Note**: The authors deliberately select **$\mathrm{ICC}(A,1)$ (two-way random-effects, single-measure absolute-agreement intraclass correlation)** rather than Pearson $r$ for case-level alignment—because Pearson $r$ rewards purely linear covariance even if a judge systematically inflates every score by +15 points, whereas $\mathrm{ICC}(A,1)$ penalizes absolute scale shifts. Remarkably, low-cost **Gemini-2.5-Flash** achieves the highest Rubric Item (**0.834**) and Case ICC (**0.890**) among all candidates while virtually matching human inter-rater agreement across all three GSB channels (`0.604 vs. 0.601`, `0.759 vs. 0.751`, `0.735 vs. 0.753`).

### 3.2 Dimensions 2–4: Cross-Family Bias, Weight Sensitivity & Stochastic Variance (Tables 8–10)

1. **Cross-Judge Absolute Score Drift vs. Zero Rank Drift (Table 8, 50-Task Validation Subset)**: Scoring 7 agents across 5 judge families yields **Kendall $\tau_b = 1.00$ across Gemini-2.5-Flash, Gemini-2.5-Pro, GPT-4.1, and Qwen-235B** (only smaller Qwen-30B dips to `0.90`), and grading Gemini-2.5-Pro with GPT-4.1 leaves rankings untouched—refuting dominant self-family bias. Crucially for practitioners, however, **absolute harshness varies by 15+ points across judges** (GPT-5 scores **56.14** under Flash, **59.52** under Pro, **63.37** under GPT-4.1, and surges to **71.57** under Qwen-235B!), proving that **cross-paper absolute score comparisons are invalid unless the exact judge model and snapshot are pinned**.
2. **Perfect Rank Invariance Over Weight Hyperparameter $\alpha$ (Table 9)**: Sweeping the rubric weight $\alpha \in \{0.5, 0.6, 0.8, 0.9\}$ keeps full model ranking strictly invariant at **$\tau_b = 1.00$**.
3. **Minimal Grading Stochasticity (Table 10)**: Repeating evaluation **8 independent times** on fixed agent outputs yields standard deviations **`< 0.35`** across all models on both DE-Arch and DA (e.g., GPT-5 DA `56.1 ± 0.16`, DE-Arch `61.3 ± 0.18`), confirming production-grade grading reproducibility.

### 3.3 Six-Dimensional Diagnostics Uncovering Capability Mismatches (Tables 5 & 6, Appendix 9.4)

Decomposing DA scores into six diagnostic channels uncovers sharp behavioral profiles hidden by scalar totals:
- **Calculator-Style Reasoning (`o3`)**: Respectable mid-tier Accuracy (29.54) and Completeness (40.73), paired with a collapse in Insightfulness (23.95), Analytical Depth (23.81), and Visualization (7.32)—exemplified by Table 22, where the model accurately computes student stress/suicidality statistics yet merely recites numbers without synthesizing high-risk profiles or adding safety disclaimers;
- **Code-Specialized Imbalance (`Qwen3-Coder`)**: Matches Gemini-2.5-Pro on DE engineering yet nears zero on Chinese DA Readability (4.07), Analytical Depth (1.55), and Visualization (1.75);
- **Three-Stage Attribution (Planning–Execution–Interpretation)**: Cross-model error audits allocate **Execution 59.05%, Planning 20.65%, and Interpretation 20.30%**, confirming that numerical computation accounts for barely over half of open-ended analytical competence.

## 4. Limitations & Judge-Side Risks

1. **Static 5-Baseline GSB Ceiling & Single-Order Comparisons**: Anchoring GSB against 5 fixed historical reference reports invites premature saturation once next-generation models sweep all 5 baselines (approaching 1.0), necessitating periodic rolling upgrades of the reference pool; meanwhile, `eval_gsb` currently performs single-order comparison without A/B position-swap verification.
2. **Inherent Subjectivity in Aesthetics & Cross-Lingual Scale Asymmetry**: While Visualization reaches 0.753 human agreement, Readability sits at **$\kappa_w = 0.601$** even between human experts; steep drops across multiple models on Chinese GSB scores further warn that unequal baseline-report strength across languages can skew bilingual score comparability.
3. **Minor Summary-Text vs. Full-Table Accounting Divergence**: Section 3.2 cites `56.14%` as the top DA score (which reflects Table 8's 50-task validation subset), whereas full 100-task Tables 5 and 6 record `50.84` (EN) and `49.49` (ZH) for GPT-5 DA-Agent—requiring careful distinction between full-set and validation-subset numbers when quoting results.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Standardize a Dual-Engine Open-Ended Judge: Trace-Aware Multi-Path Rubrics for Facts + Multimodal GSB for Presentation

- **Paper / First-Hand Anchor**: DAComp-DA pairs a 60% hierarchical multi-path rubric (inspecting report + trace; separated into Accuracy 66% / Insightfulness 20% / Completeness 14%) with a 40% dual-channel text/vision GSB judge (Readability 10% + Depth 10% + Visualization 20%, with a `[-3, +3]` dead zone), achieving Case $\mathrm{ICC} = 0.890$ and Model $\tau_b = 1.000$.
- **Actionable Practice**: Whenever grading agents delivering long reports, charts, or executive artifacts, never merge factual correctness and presentation into one coarse 1–10 rubric. Split grading into **two physically decoupled engines**: (1) a **Fact & Logic Judge** (multi-path tree rubric + pre-computed numeric/pseudo-code anchors + mandatory trace auditing to catch fabricated figures); and (2) a **Deliverable Presentation Judge** (multimodal pairwise comparison over terminal artifacts with a dedicated vision channel and zero-image short-circuiting).
- **Boundaries & Pitfalls**: Pairwise GSB reference pools must be versioned and refreshed as frontier models advance (e.g., annual rolling replacement with contemporary upper-mid baselines) to avoid ceiling saturation, and should include **A/B position-swapped dual passes** to neutralize order bias.

### 2. Defeat Open-Ended False Negatives with Three-Tier Accuracy Anchoring (Numeric $\to$ Pseudo-Code $\to$ Methodology Principles)

- **Paper / First-Hand Anchor**: Appendix 11.1 separates exhaustible results (Tier-1 numeric anchors), multi-variant derivations (Tier-2 pseudo-code anchors), and open novel approaches (Tier-3 three-principle layer), validated upfront via 5-LLM path discovery.
- **Actionable Practice**: Tag every factual rubric item explicitly with **`tier: numeric | pseudocode | principle`**: never downgrade code-computable exact figures into loose prose; encode verification pseudo-code and statistical-assumption checks wherever multiple valid estimators exist; and maintain a bounded **principle-based safety net** requiring the judge to verify methodological fit, bug-free execution, and non-overreaching inference before granting credit—blocking permissiveness without penalizing valid innovation.
- **Boundaries & Pitfalls**: Strictly cap Tier-3 principle-layer weight (e.g., <15%–20% of task total), as weaker judge models are easily swayed by fluent domain jargon into approving flawed analyses.

### 3. Pair Isolated Node Scoring (CS) with Cascading DAG Scoring (CFS) and Strict Pass Rates (SR) to Pinpoint Systemic Bottlenecks

- **Paper / First-Hand Anchor**: Contrasting `CS` (Gold upstream injection) against `CFS` (cascading DAG zero-out) immediately exposes that GPT-5 does not fail at isolated SQL syntax (`CS = 61.98`), but breaks on cross-table dependencies and error propagation (`CFS = 30.79`, with upstream-propagated Mart errors 3$\times$ higher than local logic bugs).
- **Actionable Practice**: For any DAG-structured or multi-stage stateful benchmark (ETL pipelines, multi-file refactoring, multi-agent workflows), build a **dual-mode deterministic verifier**: (1) **End-to-End Cascading Mode** powering the primary leaderboard (enforcing uncompromised delivery reliability); and (2) **Gold-Prefix Isolated Diagnostic Mode** pinpointing exact error-injection layers and amplification ratios, paired with anti-false-negative diff tolerances (core business columns only, timestamp exclusion, fixed decimal rounding).
- **Boundaries & Pitfalls**: Gold upstream injection incurs heavier RAM and snapshot-switching overhead ($\ge$16 GB RAM in DAComp-DE); run `CFS/SR` as the default daily CI leaderboard mode and trigger `CS` on demand for deep diagnostics or weekly regression audits.

### 4. Make a Four-Dimensional Statistical Audit Card (Absolute ICC + Cross-Family $\tau_b$ + Weight Sensitivity + Multi-Run Variance) a Hard Judge Admission Gate

- **Paper / First-Hand Anchor**: Auditing 300 samples and 7,000+ items across Item ($\kappa_w$/$\alpha$), Case (absolute $\mathrm{ICC}(A,1)$), and Model ($\tau_b$), Table 8 uncovers a vital warning: **cross-family judge rankings match perfectly ($\tau_b = 1.00$), yet absolute scores swing by 15+ points across judges (GPT-5 moving from 56.14 to 71.57)**.
- **Actionable Practice**: Require a **Four-Dimensional Judge Audit Card** before adopting any LLM-as-a-Judge:
  1. **Three-Granularity Human Calibration**: Item-level $\kappa_w$/Krippendorff's $\alpha$, strict absolute-agreement Case **$\mathrm{ICC}(A,1)$** (rejecting linear-only Pearson $r$), and leaderboard Kendall $\tau_b$;
  2. **Cross-Family Bias & Scale Calibration**: Audit across $\ge$3 distinct model families confirming rank $\tau_b \ge 0.90$ and recording absolute offsets—**strictly banning direct comparison of absolute scores produced by different judge models or versions**;
  3. **Hyperparameter & Stochastic Stability**: Confirm rank preservation under weight sweeps and grading SD `< 0.5` across $k \ge 5$ repeated evaluations on fixed outputs.
- **Boundaries & Pitfalls**: When top models sit within 0.5 points of each other, even a tiny 0.25 grading SD can flip single-run ranks; for tight leaderboard races, always co-report **model generation sampling variance** (note Table 5's GPT-5 generation SD `±3.12` dwarfs its judge SD `±0.16`!) alongside judge variance.

### 5. Enforce Evidence-First JSON Grading & Planning/Execution/Interpretation Attribution for Auditable Open-Ended Judges

- **Paper / First-Hand Anchor**: Both DE-Arch and DA rubric judges enforce a **"No Evidence, No Credit" structured JSON policy**, requiring verbatim report/trace quotes before awarding points, while DA diagnostics partition failures into **Planning (20.65%) / Execution (59.05%) / Interpretation (20.30%)** (Tables 20–22)—immediately exposing `o3`'s calculator blind spot.
- **Actionable Practice**: Require open-ended deliverable judges to return structured per-item tuples `{"item_id", "selected_path", "evidence_quote", "stage_tag", "score", "max_score"}` rather than naked scalar totals, aggregating outputs into a four-quadrant radar card (**scoping & planning, code & calculation precision, insight synthesis & safety boundaries, visual presentation**) to accelerate human spot-checking and feed targeted error signals directly back to post-training and prompt engineering.
- **Boundaries & Pitfalls**: Evidence quoting and multi-path routing substantially increase judge output length (note DAComp sets `max_tokens: 16384` for `gemini-2.5-flash`); stingy output limits trigger tail JSON truncation and retry storms, so budget generous `max_tokens` paired with automated JSON repair/retry queues.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 2)
- **Paper & Official Site**: [arXiv:2512.04324](https://arxiv.org/abs/2512.04324) · [Project Site](https://da-comp.github.io/)
- **Open-Source Code & Dataset**: [GitHub: `ByteDance-Seed/DAComp`](https://github.com/ByteDance-Seed/DAComp) · [Hugging Face: `DAComp/dacomp-da`](https://huggingface.co/datasets/DAComp/dacomp-da)
- **Related Notes in This KB**: [`DSBench-DA`](./dsbench-da.md) · [`DataSciBench`](./datascibench.md) · [`WideSearch`](./widesearch.md) · [`EvalOpt`](./evalopt.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2512.04324` (Sections 2–3 and Appendices 6–11 covering all metric formulas, calibration studies, rubric specimens, and error dissections) plus direct code audit of official GitHub evaluation scripts (`dacomp-da/evaluation_suite/core/rubric_scoring.py`, `pipeline.py`, `tasks.py`, `config.py`, `get_score.py`, and `dacomp-de/evaluation_suite/README.md`). All formulas, weight breakdowns (`0.60/0.10/0.10/0.20`), dead-zone thresholds (`POS_THRESHOLD=3.0`), and calibration numbers were directly verified from first-hand sources.
