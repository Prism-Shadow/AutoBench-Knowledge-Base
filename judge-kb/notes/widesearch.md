---
title: 'WideSearch: Benchmarking Agentic Broad Info-Seeking'
short_name: WideSearch
year: 2025
authors: Ryan Wong, Jiawei Wang, Junjie Zhao, Li Chen, Yan Gao, Long Zhang, Xuan Zhou, Zuo Wang, Kai Xiang, Ge Zhang, Wenhao Huang, Yang Wang, Ke Wang (ByteDance Seed)
tags:
- Rubric Design
- Judge Calibration & Alignment
- Deterministic Verification
category: 12-knowledge-retrieval-benchmark
one_liner: 200-task broad-table benchmark setting a structured grading bar via semantic-key joins, column-level hybrid batching, and ≥95% per-task calibration.
links:
  paper: https://arxiv.org/abs/2508.07999
  code: https://github.com/ByteDance-Seed/WideSearch
  blog: https://widesearch-seed.github.io/
  dataset: https://huggingface.co/datasets/ByteDance-Seed/WideSearch
---

# WideSearch: Benchmarking Agentic Broad Info-Seeking

**English** | [中文](./widesearch.zh.md)

> **Executive Summary**: **WideSearch** (ByteDance Seed, arXiv 2025) targets "Broad Info-Seeking"—requiring search agents to exhaustively retrieve and populate objective Markdown tables spanning hundreds to thousands of atomic cells (200 bilingual tasks averaging 2,001.2 cells in Chinese and 938.6 cells in English). From an evaluation and judging (Judge) standpoint, WideSearch establishes an **engineering benchmark for automated grading of large-scale structured deliverables**: (1) **a three-stage hybrid table-grading pipeline**—strict syntax/column-header verification (fail-closed to 0) → LLM restricted strictly to non-positional semantic column/primary-key mapping followed by deterministic Pandas Inner/Outer Join → column-routed hybrid verification (using deterministic rules for exact strings, relative numeric tolerances, date tolerances, and URL domain sets, invoking batched per-column binary LLM judging with dedicated natural-language `criterion` only for high-variation columns); (2) **a per-task ≥95% human–judge calibration loop** achieving **97.8%–98.3%** cell-level expert agreement across 200 tasks and four distinct judge backbones (including non-thinking models); and (3) **three-granularity nested metrics (whole-table SR + Row F1 + Item F1) × three sampling aggregations (`Avg@N / Pass@N / Max@N`)**, preventing saturation via strict SR (top Multi-Agent 5.1%, single human 20.0%) while isolating inadequate recall via Precision/Recall decomposition. Simultaneously, first-hand source auditing of `src/evaluation/{evaluation,metric_utils}.py` surfaces four high-value implementation pitfalls: deduplication running before primary-key mapping, domain-only URL matching, dual-null acceptance in `date_near`, and single-call truncation risk on ultra-long batched LLM columns.

---

## 1. Background & Core Challenges of Grading Large Structured Tables

Within the search-agent evaluation landscape, WideSearch occupies the vacant quadrant between narrow vertical treasure hunting (DeepSearch) and broad subjective long-form synthesis (DeepResearch)—**Broad Scope × Objective Atomic Facts**. Given query $Q$ and target column schema $S = \{C_1, \dots, C_m\}$, an agent must exhaustively identify all qualifying entities $E = \{e_1, \dots, e_n\}$ on the live web and populate an $n \times m$ Markdown table (a 30-annotator double-blind study confirms an average of 2.33 hours and 44.10 unique web pages per task, averaging 2,001.2 cells in ZH and 938.6 in EN, with 9 tasks exceeding 5,000 cells).

Automatically grading deliverables spanning thousands of cells breaks conventional Judge architectures in three ways:

1. **Holistic LLM Table Scoring Collapses**: Feeding two 1,000–5,000-cell tables directly to an LLM judge fails catastrophically—the model loses track of missing vs. extra rows and suffers severe long-context attention decay, hallucinations, and score drift;
2. **Naive Exact String Matching Causes Massive False Negatives**: Live web extraction inevitably yields harmless lexical variants—bold Markdown headers `**University**`, entity aliases `"Harvard"` vs. `"Harvard University"`, date formats `"July 4th, 2024"` vs. `"2024-07-04"`, percentages `"5.2%"` vs. `"0.052"`, or multilingual transliterations;
3. **Single Binary Metrics Blind Partial Progress**: At thousand-cell scale, zero-error whole-table perfection is brutally unforgiving (even untimed solo humans hit only 20.0% SR and frontier agents ≤ 5.1%); binary pass/fail alone collapses nearly all models into an undifferentiated 0%–4% band.

WideSearch resolves all three obstacles through five coordinated pillars: **deterministic structural skeletons, narrow-scope LLM disambiguation, column-wise hybrid batching, three-granularity nested aggregation, and ≥95% per-task upstream human calibration**.

---

## 2. Hybrid Automated Table-Grading Pipeline & Source-Code Breakdown (Judge Core)

Synthesizing §3.5, Appendix 11, official source files `src/evaluation/evaluation.py` and `src/evaluation/metric_utils.py`, and real HuggingFace task configs (e.g., `ws_en_001`), WideSearch's end-to-end grading flow operates as follows:

```text
Agent Output Text ──▶ extract_dataframe() parses Markdown table
  │
  ├─▶ [Stage 1 · Strict Syntax & Column-Structure Check (Fail-Closed = 0.0)]
  │     1) Fails to parse into a valid Markdown table ──▶ Score 0.0 immediately
  │     2) norm_column() normalizes headers; if header set ≠ required_columns:
  │        Invoke LLM primary_key_preprocess (Mapping Prompt) for semantic column-name remapping
  │     3) If header set still mismatches required_columns post-mapping ──▶ Score 0.0 immediately!
  │
  ├─▶ [Stage 2 · Normalization + Semantic Primary-Key Mapping + Deterministic Table Join]
  │     1) Align numeric column types (cast int/float uniformly to float then str); drop duplicates on unique_columns
  │     2) For primary-key columns (unique_columns) configured with llm_judge / exact_match:
  │        Invoke LLM primary_key_preprocess for [non-positional semantic vocabulary mapping]
  │        (map equivalent entities only; preserve *_before_map audit columns)
  │     3) Run per-column registered eval_pipeline preprocessors: extract_number / norm_str / norm_date
  │     4) Fast path: if shape matches identically and sorted DataFrames equal ──▶ whole-table score = 1.0
  │     5) Deterministic pd.merge(..., on=unique_columns):
  │        • how="inner" ──▶ matched entity rows (enter cell-by-cell grading)
  │        • how="outer" ──▶ explicitly partition & dump extra rows (FP) and missing rows (FN) to audit CSV
  │
  ├─▶ [Stage 3 · Column-Routed Hybrid Verification (Deterministic Rules + Per-Column Batched LLM Judge)]
  │     • Primary-key columns (unique_columns): inner-join hits receive 1.0 directly ("key_match")
  │     • Non-key columns: routed to the verifier declared in eval_pipeline:
  │       ├─ Deterministic rule verifiers (zero API cost): exact_match / url_match / in_match / number_near / date_near
  │       └─ Per-column batched LLM Judge (llm_judge_column, default GPT-4.1-2025-04-14):
  │          Pack all matched pairs {"idx_0": {"response": r, "target": t}, ...} + column criterion in one call;
  │          require item-by-item CoT reasoning followed by strict binary JSON {"idx_k": 0|1} (fail-closed to 0 on parse failure)
  │
  └─▶ [Stage 4 · Three-Granularity Metric Aggregation + Multi-Run Rollup]
        • Row TP = Σ_i min_j score(i, j) (row counts as 1 Row TP iff every column in the row scores 1.0)
        • Item TP = Σ_i Σ_j score(i, j) (sum of correct cells; denominators are predicted/gold total cells n×|S|)
        • SR = 1 iff Row P=R=F1=1.0 AND Item P=R=F1=1.0
        • Across N runs report: Avg@N / Pass@N (SR) / Max@N (Row & Item F1)
```

### 2.1 Full Registry of Preprocessors & Column Verifiers (Source Audit of `metric_utils.py`)

In the HuggingFace release (e.g., `ws_en_001` university rankings and admissions table), every task carries a JSON `eval_pipeline` declaring preprocessing chains and verifiers per column. The codebase registers **3 preprocessors** and **6 verifiers**:

| Component Type | Registered Name | Exact Source Implementation & Design Details |
| :--- | :--- | :--- |
| **Preprocessor** | `extract_number` | Strips thousand-separator commas and regex-extracts the first signed decimal/percentage; returns `"NULL"` if none found |
| **Preprocessor** | `norm_str` | Lowercases, strips surrounding whitespace, removes all internal spaces and Markdown bold asterisks `*` |
| **Preprocessor** | `norm_date` | Normalizes dates via `dateparser.parse(..., PREFER_DAY_OF_MONTH="first")` to `YYYY-MM-DD` |
| **Deterministic Verifier** | `exact_match` | Case-insensitive strict string equality (for normalized rankings, discrete codes, canonical keys) |
| **Deterministic Verifier** | `url_match` | Regex-extracts all `http(s)://...` URLs and compares **domain sets** `set(urlparse(url).netloc)` |
| **Deterministic Verifier** | `in_match` | Substring containment check (`response in target`) |
| **Deterministic Verifier** | `number_near` | Auto-scales `%` by dividing by `100.0`; checks relative tolerance `abs(resp - tgt) <= abs(tgt) * criterion`; when both are non-numeric, requires `resp == tgt` |
| **Deterministic Verifier** | `date_near` | Parses via `dateparser` and permits `abs((resp_date - tgt_date).days) <= 31` (tolerating month granularity or minor date offsets) |
| **Semantic Batch Verifier** | `llm_judge_column` | Reserved strictly for high-lexical-variance columns (e.g., deadline phrasing, multi-tier application fees, translated venue names); pairs each column with a dedicated `criterion` (e.g., `ws_en_001`'s `applicationfee` specifies *"if reference contains multiple fees, all must be covered"*), batching `idx_0..k` into one LLM call producing per-item reasoning plus strict `0/1` JSON |

### 2.2 Why Semantic Primary-Key Mapping (`primary_key_preprocess`) Makes or Breaks Table Grading

In broad-table grading, row ordering is arbitrary and entity aliases abound (`"MIT"` vs. `"Massachusetts Institute of Technology"`, or Markdown-bolded names). WideSearch never lets an LLM judge score a whole table directly; instead, it confines the LLM to an ultra-narrow, auditable subtask—**Non-Positional Vocabulary Alignment**:
- Inputs are strictly two lists of strings: the `response` primary-key vocabulary and the `reference` gold primary-key vocabulary;
- The prompt explicitly mandates **semantic alignment only, never positional alignment**: map a predicted entity to its gold canonical string iff semantically equivalent; leave unmatched extra entities (false positives) untouched rather than forcing bogus pairings;
- The code backs up original pre-mapping values into `<col>_before_map` columns exported to audit CSVs, then executes completely deterministic `pd.merge(..., how="inner" / "outer")` to partition matched rows, FPs, and FNs. This squeezes LLM stochasticity to a minimum while guaranteeing strict mathematical soundness for downstream Row/Item Precision and Recall.

### 2.3 Mathematical Definitions of Three-Granularity Metrics & Per-Task ≥95% Calibration Protocol (§3.5.2 & §4.3)

Let $N_{\text{gt}}$ be the gold table row count, $N_{\text{pred}}$ the deduplicated predicted table row count, $m = |S|$ the column count, $I$ the inner-join matched row set, and $s_{i,j} \in \{0, 1\}$ each cell's score (identically 1 for primary-key columns):

- **Row-Level TP / Precision / Recall / F1**:
  $$\text{TP}_{\text{row}} = \sum_{i \in I} \min_{1 \le j \le m} s_{i,j},\quad P_{\text{row}} = \frac{\text{TP}_{\text{row}}}{N_{\text{pred}}},\quad R_{\text{row}} = \frac{\text{TP}_{\text{row}}}{N_{\text{gt}}}$$
  Row F1 enforces a single-column veto within each entity record, strictly measuring **end-to-end record fidelity**.
- **Item-Level TP / Precision / Recall / F1**:
  $$\text{TP}_{\text{item}} = \sum_{i \in I} \sum_{j=1}^{m} s_{i,j},\quad P_{\text{item}} = \frac{\text{TP}_{\text{item}}}{N_{\text{pred}} \cdot m},\quad R_{\text{item}} = \frac{\text{TP}_{\text{item}}}{N_{\text{gt}} \cdot m}$$
  Smoothly tracks incremental extraction progress while naturally penalizing extra false-positive rows (inflating $N_{\text{pred}} \cdot m$ to lower $P_{\text{item}}$) and missing false-negative rows (contributing zero to $\text{TP}_{\text{item}}$, lowering $R_{\text{item}}$).
- **Table-Level Success Rate (SR)**: $\text{SR} = 1$ iff $P_{\text{item}} = R_{\text{item}} = F1_{\text{item}} = 1.0$ and $P_{\text{row}} = R_{\text{row}} = F1_{\text{row}} = 1.0$, else $0$.

**Per-Task ≥95% Upstream Calibration & Cross-Judge Backbone Verification (Table 3)**:
1. Prior to dataset admission (Stage 5), every task must pass `evaluatation_consistency()`—performing an **Outer Join** on `unique_columns` between auto-graded and human-expert-graded output tables, comparing `df[col+"_auto"] == df[col+"_human"]` across every scored column and averaging. **Any single task scoring <95% human–judge agreement is bounced back to refine prompt wording, gold tables, or column `criterion`** until all 200 tasks clear the bar!
2. Post-release, the authors randomly sample 1 commercial-agent answer for each of the 200 tasks (200 tables total), have human experts grade every cell, and swap 4 distinct judge models into the exact same pipeline, achieving remarkably tight invariance:

| Judge LLM | Reasoning Mode | Cell-Level Human–Judge Agreement (%) | Key Conclusion |
| :--- | :---: | :---: | :--- |
| **OpenAI o4-mini** (`o4-mini-2025-04-16`) | Thinking / Reasoning | **98.3%** | Highest agreement |
| **Gemini 2.5 Pro** (`gemini-2.5-pro-preview-06-05`) | Thinking / Reasoning | **98.1%** | High cross-family stability |
| **GPT-4.1** (`gpt-4.1-2025-04-14`, default) | Non-Thinking | **98.0%** | Best cost-accuracy default judge |
| **Doubao-Seed-1.6 (Non-Thinking)** | Non-Thinking | **97.8%** | **Proves pipeline barely depends on heavy reasoning judges** |

All four models spanning distinct families and thinking/non-thinking modes cluster tightly within **97.8%–98.3%** (maximum spread just 0.5pp), demonstrating that grading accuracy is structurally guaranteed by "deterministic rules + narrow semantic mapping + crisp column criteria," rather than expensive reasoning guesses.

---

## 3. Core Experimental Results & Diagnostic Power of the Metric Suite

### 3.1 How Multi-Granularity Metrics Jointly Map System Capabilities (Tables 2 & 5)

| System Class & Representative Model | SR Avg@4 / Pass@4 | Row P / R / F1 (Avg@4) | Item P / R / F1 (Avg@4) | Diagnostic Insight |
| :--- | :---: | :---: | :---: | :--- |
| *Single Agent* | | | | |
| OpenAI o3 | **4.5%** / **9.0%** | 40.07 / 32.25 / **34.00** | 62.79 / 49.76 / 52.61 | Strongest single-agent table/row fidelity, yet cell recall sits below 50% |
| Claude Sonnet 4 (Thinking) | 2.3% / 5.0% | 36.46 / 30.52 / 31.69 | **67.44** / **55.26** / **57.89** | Highest cell precision & recall, tripped up by tail-cell blemishes |
| DeepSeek-R1 | 0.4% / 1.5% | 28.09 / 18.72 / 20.66 | 57.31 / 37.22 / 41.26 | Minimal tool usage (2.91 searches/task) causes recall collapse |
| *Multi-Agent* | | | | |
| **OpenAI o3** | **5.1%** / **9.5%** | **43.70** / 36.14 / 37.80 | 67.22 / 54.51 / 57.31 | Overall highest SR (EN Pass@4 reaches 13.0%) |
| **Claude Sonnet 4 (Thinking)** | 3.6% / 6.5% | 42.31 / **37.56** / **38.49** | 68.60 / **60.48** / **62.17** | #1 in both Row & Item F1 (Max@4 hits 52.2 / 73.1) |
| Kimi K2 | 3.0% / 6.5% | 40.35 / 35.06 / 36.22 | **69.15** / 58.78 / 61.15 | Steepest Multi-Agent leap (SR 1.1% → 3.0%) |
| *Commercial End-to-End Web* | | | | |
| Gemini 2.5 Pro (Web) | **4.3%** / **8.0%** | 40.84 / 35.51 / 36.63 | 67.72 / 56.69 / 59.05 | Only commercial web mode approaching Multi-Agent performance |
| *Single-Player Human (20 tasks)* | **20.0%** / — | — / — / **69.2** | — / — / **82.4** | Solo humans are likewise constrained by thousand-cell zero-error gates |

### 3.2 Three Key Judge Insights Linking Metrics to Agent Trajectories

1. **Steep "Inverted-Pyramid Attrition Funnel" Across the Three Tiers**: Taking Multi-Agent Claude Sonnet 4 as an example: **Item F1 62.2% → Row F1 38.5% → SR 3.6%**. Test-time scaling (Single-Agent Kimi K2, $N=1 \to 128$, Figure 7) magnifies this gap dramatically: **Item F1 (`Max@128`) nears 80%, yet SR (`Pass@128`) stays below 20%**! Reporting Item F1 alone creates a false impression that agents are nearly done; reporting SR alone makes every model look stalled at 0%–5%. Only reporting all three tiers side-by-side simultaneously supplies smooth research gradients and an unforgiving production reliability floor.
2. **Precision/Recall Decomposition Pinpoints "Inadequate Recall"**: Across dozens of Table 5 rows (7 models × 2 architectures × EN/ZH splits), `Precision > Recall` holds universally (typically by 8–20 percentage points), mapping directly onto trajectory failures such as dropping required attribute columns (`ws_en_001` omitting deadlines and fees) and abandoning enumeration upon seeing regional aggregates (Sub-Saharan GDP).
3. **Structured Instruction-Following Blind Spot in Commercial DeepResearch Products**: The authors explicitly report attempting to evaluate dedicated commercial DeepResearch products, only to see them routinely ignore single-table constraints and return multi-table prose reports—scoring 0 at Stage 1 and exposing severe degradation in **strict structured instruction following** among report-oriented research agents.

---

## 4. Source-Code Grader Audit: Four Edge-Case Bugs & Practical Risks

Close inspection of `ByteDance-Seed/WideSearch`'s official grading codebase (`evaluation.py` and `metric_utils.py`) and live setup surfaces four subtle engineering flaws that Judge designers must guard against:

1. **Deduplication Running Before Semantic Primary-Key Mapping Enables Many-to-One Join Duplication (`evaluation.py` L150–171)**:
   - The code invokes `response_df.drop_duplicates(subset=unique_columns)` at L150 *before* calling `primary_key_preprocess` at L162 to canonicalize entity aliases, and then immediately runs `pd.merge(..., how="inner")` **without re-deduplicating post-mapping!** If a model mistakenly outputs two rows for the same entity under variant spellings (`"Harvard"` and `"Harvard Univ."`), both map to `"Harvard University"` and both match the gold row in the inner join—potentially granting double `tp_by_item` credit for one entity (and in extreme cases inflating Recall).
2. **Two Permissive Edge-Case Holes in Deterministic Verifiers (`metric_utils.py`)**:
   - `date_near` (L145–147): When both prediction and target **fail to parse as dates** (e.g., gold is `"NA"`, model writes gibberish `"Unknown format"`), the function returns `1.0` directly without checking `response == target` (unlike `number_near` at L115). Furthermore, the hardcoded 31-day tolerance is overly loose for exact historical event dates (specific concert dates should use `exact_match` or `norm_date + exact_match`).
   - `url_match` (L74–77): Compares only extracted URL **domain sets (`netloc`)**, ignoring path specificity, and returns `1.0` when neither cell contains a valid `http(s)://` URL (`set() == set()`).
3. **Single-Call Whole-Column LLM Batching Truncation Risk on Ultra-Long Tables (`metric_utils.py` L344–379)**:
   - `llm_judge_column` packs every matched row of a column into a **single** LLM call demanding item-by-item reasoning plus a complete `idx_k` JSON map. While cheap on small/medium tables, on 500+ row tables (e.g., all 2010–2025 tour dates), one call can easily hit max output token limits, causing `parse_markdown_json` to return `None` and fail-closed **zeroing out the entire column**! Production implementations must chunk large columns (chunk size = 20–50 rows).
4. **External Drift in Live Web Environments**: Relying on live Bing Search API and live pages without frozen snapshots introduces unavoidable cross-quarter reproducibility noise as pages update or go offline.

---

## Takeaways for Evaluation & Auditing (Judge)

### 5.1 Promote "Per-Task Judge–Human ≥95% Agreement" Into a Hard Benchmark Release Gate

- **Paper Anchor**: WideSearch's most transferable grading practice is Stage 5 and `evaluatation_consistency()`—instead of computing one post-hoc corpus correlation, it runs real agents to collect messy answers and checks cell-level auto-vs.-human agreement via primary-key Outer Join **task by task**, bouncing any task below **95%** back to tighten prompt, gold table, or column `criterion`, ultimately locking in **97.8%–98.3%** stability across 4 judge models.
- **Actionable Practice**: Standardize a **"Per-Task / Per-Subset Human–Judge Agreement Gate"** in three steps:
  1. Sample diverse outputs from strong, mid-tier, and weak real models (avoiding degenerate all-pass or all-fail distributions);
  2. Export automated item-level disagreement logs (like `evaluation.py` L409 printing exact row/column mismatches between auto and human scores);
  3. Route every task falling below threshold (<95%) through **three-way root-cause triage**: Was prompt formatting underspecified? Did gold data omit a valid alias? Or was the column rubric too vague? Fix and re-audit until the entire suite clears the gate.
- **Scope & Pitfalls**: Never overfit rubric wording solely on outputs from one model family (which breaks generalization to other model styles); always blend outputs from 2–3 distinct agent families during Stage 5 calibration.

### 5.2 Follow the "Deterministic Structural Skeleton + Narrow LLM Mapping + Column Hybrid Verification" Paradigm for Structured Deliverables

- **Paper Anchor**: Facing multi-thousand-cell deliverables, WideSearch refuses holistic LLM table scoring and enforces strict separation of duties: fail-closed header/syntax checks → LLM restricted to auditable vocabulary mapping (`*_before_map`) → deterministic Pandas Inner/Outer Join → deterministic rule verifiers first, batched per-column binary LLM judging with bespoke `criterion` only for high-variance columns. The payoff: **even non-thinking Doubao-1.6 (97.8%) nearly matches o4-mini (98.3%) in grading accuracy!**
- **Actionable Practice**: For any structured deliverable benchmark (Markdown/CSV reports, JSON API extraction, vulnerability inventories, SQL outputs, literature matrices), enforce the **"Least-LLM Principle"**:
  1. Grade every parser-, AST-, regex-, numeric-tolerance-, date-, or URL-checkable field with **100% deterministic code**;
  2. For unordered entity alignment or header aliases, restrict the LLM to emitting an auditable `origin -> canonical` map, **re-deduplicate primary keys immediately after mapping** (fixing `evaluation.py` L150's ordering bug), and execute deterministic joins;
  3. Invoke LLM judging exclusively on fields requiring natural-language semantic equivalence, always paired with a **falsifiable binary `criterion`** (e.g., *"if multiple fees exist, all must be covered"*), never vague 1–5 holistic ratings.
- **Scope & Pitfalls**: When batching per-column LLM judge calls, enforce a **hard chunk-size cap (25–50 rows/batch)** with per-chunk retries so ultra-long tables never suffer output truncation and silent column zeroing.

### 5.3 Deploy a "Three-Granularity Nested Metric Stack (Whole SR + Record F1 + Atomic F1) × Precision/Recall Split"

- **Paper Anchor**: WideSearch stacks `SR` (zero-error whole table, top 5.1%), `Row F1` (all-correct entity record, top 38.5%), and `Item F1` (atomic cell, top 62.2%) alongside `Avg@N / Pass@N / Max@N` and Precision/Recall splits—preserving >80% SR anti-saturation headroom even at $N=128$ while diagnosing universal `Precision >> Recall` recall deficits.
- **Actionable Practice**: Never summarize multi-item composite deliverables (multi-file code PRs, multi-step workflows, multi-metric filings, multi-evidence retrieval tables) with one opaque number; mandate three nested layers:
  - **Macro All-or-Nothing Layer (SR)**: Measures production-grade zero-error reliability and establishes a long-lived anti-saturation ceiling;
  - **Meso Entity/Module Layer (Row / Record / File F1)**: Awards TP only when every attribute of an entity is right, measuring complete per-record fidelity;
  - **Micro Atomic Layer (Item / Cell / Assertion P & R)**: Supplies smooth training/ablation gradients while using $P$ vs. $R$ gaps to distinguish conservative under-collection (low Recall) from unconstrained hallucination (low Precision).
- **Scope & Pitfalls**: When task sizes vary widely (50-cell vs. 5,000-cell tables), unweighted macro SR biases toward tiny tables (a model solving only 50-cell tables can register 5% SR). Always accompany headline scores with **scale-bucketed breakdowns** (e.g., `<500`, `500–2000`, `>2000` cells).

### 5.4 Run Defensive "Dual-Null & Degenerate-Edge" Unit Tests on Deterministic Rule Verifiers

- **Paper Anchor**: Source auditing of `metric_utils.py` uncovered two subtle rule-verifier traps—`date_near` returning `1.0` whenever both strings fail date parsing (`None == None`) without checking `"NA"` equality, and `url_match` comparing domains only while returning `1.0` on dual empty sets.
- **Actionable Practice**: Never assume deterministic rule code is bug-free just because it avoids LLMs! Every registered verifier (`number_near`, `date_near`, `url_match`, `exact_match`) must pass **four adversarial edge-case unit tests** before release:
  1. **Dual-Null / Unparseable Adversaries**: When gold is `"NA"` and prediction is gibberish, empty string, or fabricated text, never award `1.0` simply because both `parse() is None`; explicitly verify normalized missing-value tag equality;
  2. **Granularity / Penetration Guards**: Configure `url_match` per column as either `domain_only` (homepage) or `full_path` (specific announcement page), and parameterize `date_near` with per-column day-tolerance `criterion` (`days=0` for exact historical dates vs. `days=31` for monthly/quarterly figures);
  3. **Post-Mapping Deduplication Idempotency**: Assert that two predicted alias rows mapping to the same canonical gold primary key cannot inflate Join TP counts;
  4. **Evidence-Attribution Verification Extension**: Addressing Section 12 Case 3 (University of Houston's GPA attributed to Harvard), next-generation broad-search judges should support optional **source-URL provenance verification columns**, confirming that cited numeric cells actually originate from the entity's authoritative domain rather than coincidentally matching an unrelated site.
- **Scope & Pitfalls**: Overly brittle rules (requiring verbatim URL strings including `http/https`, trailing `/`, or UTM tracking params) create excessive false negatives; normalize URLs cleanly (stripping scheme/www/tracking params/trailing slash) before applying explicit `domain_only` vs. `full_path` modes.

### 5.5 Formalize "Structured Format-Compliance Gates" & Fair Comparisons Against Commercial End-to-End Products

- **Paper Anchor**: WideSearch revealed that dedicated commercial DeepResearch products systematically ignored single-table output constraints in favor of multi-table prose reports, receiving 0 at Stage 1, while other models refused outright due to table volume.
- **Actionable Practice**: Whenever tasks require strict structured deliverables (single Markdown table / JSON schema), separate the **Headline Format-Strict Score** from a **Diagnostic Breakdown**:
  - Keep WideSearch's **Fail-Closed Strict Gate** on the primary leaderboard (contract violations score 0, honestly reflecting production API/pipeline integration readiness);
  - Report four auxiliary failure rates on a diagnostic panel (`Parse/Format Error`, `Missing/Extra Columns`, `Tool Invocation Error`, `Refusal / Context Overflow`) so readers immediately see whether a model lacked factual knowledge or failed output formatting / balked at task scale.
- **Scope & Pitfalls**: Never bolt on an external post-processing LLM on the main leaderboard to "re-extract a clean table from a commercial product's rambling prose report"—doing so outsources the candidate's instruction-following and information-organization deficiencies to an external substitute, fatally compromising evaluation fairness.

---

## References & Provenance

- Source collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 3, WideSearch)
- Full paper (arXiv 2025): [WideSearch: Benchmarking Agentic Broad Info-Seeking (arXiv:2508.07999)](https://arxiv.org/abs/2508.07999)
- Project page & official dataset: [WideSearch Project Page](https://widesearch-seed.github.io/) · [HuggingFace ByteDance-Seed/WideSearch](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)
- Official evaluation codebase: [ByteDance-Seed/WideSearch](https://github.com/ByteDance-Seed/WideSearch) (audited core files: `src/evaluation/evaluation.py`, `src/evaluation/metric_utils.py`)
- Verification scope: Full verification of the arXiv HTML text (§1–§7, Tables 1–5, and Sections 8–13 covering disaggregated metrics, judge calibration, and failure cases), every preprocessor/mapper/rule verifier/batched column judge and human-consistency function in the official repository, and live HuggingFace `eval_pipeline` task configurations.
