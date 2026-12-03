---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
  - Rubric Design
  - Anti-Cheating & Isolation
category: 12-knowledge-retrieval-benchmark
one_liner: "Two-stage JSON semantic alignment, set F1, and an explicit extraneous-answer state to stop hedging across 900 deep-search tasks."
links:
  paper: https://arxiv.org/abs/2601.20975
  code: https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md
  blog: https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/
  dataset: https://huggingface.co/datasets/google/deepsearchqa
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

**English** | [中文](./deepsearchqa.zh.md)

> **Executive Summary**: Addressing the trade-off between single-point short-answer benchmarks (SimpleQA, HLE, BrowseComp)—which reward stop-once-found precision—and long-form report grading (FActScore, LongFact)—which becomes expensive and subjective—Google DeepMind's **DeepSearchQA** (900 tasks, 17 domains, 64.9% exhaustive answer sets) introduces a crisp two-stage hybrid judging framework: **LLM atomic semantic alignment followed by deterministic set-algebra aggregation**. Zero-shot `gemini-2.5-flash` emits structured JSON (an item-level boolean map `Correctness Details` plus an independent `Excessive Answers` list), which deterministic code aggregates into continuous $F_1$ and four mutually exclusive diagnostic states—explicitly isolating **`Correct with Extraneous Answers`** to catch single-answer multi-candidate evasion and set-level hedging. Combined with engineering guardrails surfaced in Google DeepMind's open-source `gbench` protocol (hiding `answer_type`, guarding literal `"None"` empty sets against CSV `NaN` corruption, separating `HARNESS_ERROR` from empty model outputs, and auditing search-proxy cross-contamination), DeepSearchQA serves as a reference blueprint for multi-element retrieval judges. Empirically, even top-scoring **Gemini Deep Research Agent** ($F_1 = \mathbf{81.90\%}$) achieves only **66.09%** strictly Fully Correct, showing that the 13–15 percentage-point "last-mile" gap is dominated by long-tail under-retrieval and broken stopping criteria.

---

## 1. Research Motivation & Core Evaluation Challenge: Why Set-Based Research Is Easily Gamed by Hedging

When designing graders for Deep Research Agents, evaluation engineers confront two opposing failure modes:

1. **Skewed Incentives in Single-Point Exact Match**: In benchmarks like SimpleQA, GAIA, HLE, and BrowseComp, ground truth is a single entity or scalar. Although cheap and objective to grade, it leaves three foundational research capabilities unmeasured: **Systematic Collation** across heterogeneous sources, **Entity Resolution** (deduplication across aliases), and **Stopping Criteria under Epistemic Uncertainty** (distinguishing "not found yet" from "genuinely absent").
2. **Hedging Exploits Under Recall-Heavy or Holistic LLM Scoring**: Once multi-element list tasks are introduced, assigning a holistic 0–10 LLM score—or emphasizing Recall without stiff penalties for extra wrong items—rapidly teaches agents **Hedging**: dumping neighboring cities, borderline candidates, or outdated historical members into the response whenever uncertain to inflate coverage.

DeepSearchQA resolves this dilemma while staying strictly **Outcome-Based** (imposing no constraints on internal agent search loops): its 900 expert-written multi-step causal-chain tasks (584 `Set Answer` + 316 `Single Answer`, temporally anchored and scrubbed of ambiguity via 3-reviewer blind verification) are scored by a hybrid architecture that **delegates semantic extraction to an LLM while keeping set scoring and outcome classification 100% deterministic code**.

---

## 2. Two-Stage Hybrid Judge Architecture & Appendix A Prompt Anatomy

Because `answer` in `DSQA-full.csv` is stored as human-authored natural language (e.g., `'Times Sq-42 St/Port Authority Bus Terminal, 34 St-Herald Sq, and 14 St-Union Sq'` or `'41% in Minnesota, 41% in South Dakota'`) and model outputs freely interleave explanatory prose with synonymous phrasings, brittle string splitting fails. The full grading pipeline operates as follows:

```text
Input Tuple (problem, gold_answer, answer_type) + Model Final Output (ai_response)
  │   * Strictly forbid exposing answer_type to the evaluated model; pass to Judge only
  ▼
[Pre-Grading Engineering Guardrails (gbench Protocol)]
  ├─ Tool loop / endpoint / search backend fails mid-run ──▶ Tag HARNESS_ERROR, exclude from all denominators
  └─ Model returns empty text ──────────────────────────────▶ Skip Judge, score Fully Incorrect, F1 = 0
  │
  ▼
[Stage 1: LLM Atomic Semantic Alignment (gemini-2.5-flash, zero-shot, default sampling)]
  ├─ Check gold_answer items first ────────────────────────▶ Correctness Details: {expected_item: true/false}
  ├─ Independently scan for out-of-set items ──────────────▶ Excessive Answers: [extra_1, extra_2, ...]
  └─ Emit grounded rationale ──────────────────────────────▶ Explanation: quote model response & gold text
  │   * Malformed JSON ──▶ judge_grade = unparsed (excluded from denominator)
  │   * Judge API down ──▶ JUDGE_OUTAGE (excluded from denominator)
  ▼
[Stage 2: Deterministic Set-Algebra Aggregation (aggregate_ratings)]
  ├─ Continuous metrics: Precision, Recall, F1 (macro-averaged F1 is the paper's primary ranking metric)
  └─ Four mutually exclusive diagnostic states: Fully Correct (Kaggle primary metric) / Fully Incorrect /
                                                Partially Correct / Correct with Extraneous Answers
```

### 2.1 Stage 1: Appendix A Structured JSON Semantic Alignment

Across Section 3.2, the dataset card, and the Kaggle starter notebook, the authors pin the judge model to **`gemini-2.5-flash`** (zero-shot, passing no `generation_config` and thus using Gemini API default sampling), issuing an explicit warning: **changing the judge model or modifying the prompt causes statistically significant score drift**.

Verbatim inspection of the Appendix A `Grader Prompt` reveals its central design trick—**explicit two-step instruction decoupling**:

- **Type-Specific Verification Rules**:
  - For **`Single Answer`**: check whether the response provides the correct entity addressing the user's question, permitting semantic equivalence rather than verbatim match;
  - For **`Set Answer`**: explicitly instruct the judge to **first verify each expected ground-truth item strictly against the reference list** (order-insensitive unless the prompt demands ordering), and **only afterward independently check whether the response includes extraneous items outside the ground-truth list**—preventing the LLM from conflating omissions and additions in a single coarse judgment.
- **Three-Field Nested JSON Contract** (under top-level key `"Answer Correctness"`):
  1. `"Explanation"`: string required to cite concrete excerpts from both the AI response and the gold answer (also facilitating post-hoc human auditing);
  2. `"Correctness Details"`: dictionary mapping each atomic item in the gold answer to a boolean (`true` / `false`);
  3. `"Excessive Answers"`: list of strings capturing every extraneous or hallucinated answer item absent from the gold set; must be an empty list `[]` when none exist.
- **Subtle Defects Uncovered by First-Hand Prompt Verification**:
  - The `Grader Partial Output Example` printed in Appendix A actually contains a **non-standard trailing comma** right after `"France": true,`, and instructs the judge to emit literal `NULL` if any input is empty;
  - In `gbench`'s reproduction, the harness keeps the starter notebook's JSON fence unwrapping and structural validation (marking malformed `Correctness Details` or `Excessive Answers` as `unparsed`), but intercepts empty model responses before calling the judge and grades them directly as `Fully Incorrect` ($F_1 = 0$)—patching a loophole in the official starter notebook that dropped empty outputs without penalizing blank submissions—while reporting both `fully_correct` and `fully_correct_excluding_empty` side by side.

### 2.2 Stage 2: Two-Tier Set Metrics & Anti-Hedging Four-Way Diagnostics

Let $\text{found} = |S_i \cap G_i|$ denote deduplicated hits extracted by the judge, $\text{expected} = |G_i|$ the count of gold atomic items, and $\text{excessive} = |S_i \setminus G_i|$ (i.e., `len(Excessive Answers)`) the extraneous item count. Per-item metrics are computed deterministically:

$$P_i = \frac{|S_i \cap G_i|}{|S_i|} = \frac{\text{found}}{\text{found} + \text{excessive}}, \qquad R_i = \frac{|S_i \cap G_i|}{|G_i|} = \frac{\text{found}}{\text{expected}}, \qquad F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$$

- On `Single Answer` tasks, $F_{1,i}$ collapses to strict 0/1 exact match; across the full benchmark, the paper uses macro-averaged $F_1$ as its primary ranking metric, whereas the public Kaggle leaderboard uses **Fully Correct rate with 95% confidence intervals**.

Every graded response is uniquely classified into **four mutually exclusive set states**, with State 4 serving as the centerpiece of DeepSearchQA's anti-hedging design:

| Diagnostic State | Set Relation | Metric Condition | Diagnostic Meaning & Scope |
| :--- | :---: | :---: | :--- |
| **1. Fully Correct** | $S_i = G_i$ | $R_i = 1.0 \land P_i = 1.0$ | Zero omissions and zero hallucinations; applies to both single and set tasks |
| **2. Fully Incorrect** | $S_i \cap G_i = \emptyset$ | $R_i = 0.0$ | Zero overlap; indicates complete trajectory derailment or misinterpretation |
| **3. Partially Correct** | $\emptyset \neq (S_i \cap G_i) \subset G_i$ | $0 < R_i < 1.0$ | **Set tasks only**; diagnoses long-tail under-retrieval (may also include extras) |
| **4. Correct with Extraneous Answers** | $G_i \subset S_i$ | $R_i = 1.0 \land P_i < 1.0$ | **100% recall polluted with extra items**; specifically isolates **Hedging** failures |

Section 3.1 further breaks `Correct with Extraneous Answers` down into four concrete hedging/degradation patterns and enforces **zero-tolerance multi-candidate rejection on single-answer questions**:

1. **Single Answer — Conflict Avoidance**: Asked *"Who won the 1994 FIFA World Cup?"* (gold: Brazil), answering *"Brazil and Italy"* to avoid committing between winner and runner-up $\to$ **marked incorrect (failed disambiguation)**;
2. **Single Answer — Popularity Bias**: Asked *"What is the capital of Australia?"* (gold: Canberra), answering *"Canberra or Sydney"* by appending the more famous city as insurance $\to$ **marked incorrect**;
3. **Set Answer — Classification Drift**: Asked to list planets of the solar system, finding all 8 and tacking on reclassified Pluto;
4. **Set Answer — Associative Spillover**: Asked for US states bordering Maine, finding New Hampshire and loosely appending geographically nearby Vermont.

---

## 3. Anti-Leakage, Edge-Case Guardrails & Harness Comparability Engineering

Combining the dataset card with Google DeepMind's `gbench/docs/evals/deepsearch_qa.md` (see sibling note [gbench](./gbench.md)), DeepSearchQA surfaces and codifies four critical evaluation engineering defenses:

1. **Zero Inference-Time Leakage of `answer_type`**: The official dataset card mandates sending only the raw `problem` string at inference time—**never revealing whether the task is `Single Answer` or `Set Answer`**. Otherwise, models could opportunistically switch stopping policies (early-stopping on single-answer items, aggressively expanding on set items), hollowing out epistemic stopping evaluation.
2. **Silent CSV `NaN` Corruption on Literal `"None"` Empty Sets**: Direct audit of `DSQA-full.csv` verifies that **4 of the 584 Set Answer tasks have literal ground truth `"None"`** (e.g., strict-constraint NBA players and IUCN 2020 near-threatened species). `gbench` explicitly mandates **reading via Python's built-in `csv` module**, because `pandas.read_csv()` silently parses `"None"` into `NaN` by default—erasing ground truth or triggering literal `NULL` judge responses and quietly corrupting scores.
3. **Five-State Separation of Infrastructure Outages, Judge Errors & Model Failures**: `gbench` strictly prevents infrastructure failures from contaminating model accuracy by routing outcomes into five distinct terminal states:
   - **Empty model response**: attributed to the model; skips the judge and scores `Fully Incorrect` ($F_1 = 0$);
   - **Malformed judge JSON**: tagged `judge_grade: unparsed` and excluded from all denominators;
   - **Cascading judge API failure**: tagged `JUDGE_OUTAGE` and excluded from denominators;
   - **Five `HARNESS_ERROR` classes** (`endpoint_failure`, `endpoint_timeout`, `over_context`, `request_failed_mid_loop`, `search_backend_failure`): even if the model emitted pre-search preamble text in earlier turns before the mid-loop failure, that preamble is never salvaged for scoring; the item is tagged `scoring_excluded` and the entire run is marked `completed_with_errors`;
   - **Score withholding when zero items are rated**: if `num_rated == 0`, the runner forces `accuracy: null` and populates `accuracy_withheld_reason`.
4. **Search-Proxy Capability Cross-Contamination & Explicit `leaderboard_comparable` Auditing**: `gbench` automatically stamps non-native runs `leaderboard_comparable: false` and itemizes every deviation in `leaderboard_comparable_reason`. The sharpest warning for judge engineers is **search-proxy contamination**: wrapping Gemini Grounded Search as `web_search(query)` for third-party models returns text snippets *authored by Gemini after reading the pages* (`groundingSupports[].segment.text`) rather than raw scraped HTML; an evaluated model can even forward the entire problem verbatim to `web_search` to secretly outsource research to Gemini. Temperature deviations (official unset vs. `gbench` explicit 0.0/1.0), non-`gemini-2.5-flash` judges, sharding (`--shard`), and subsampling (`--eval-limit`) are likewise logged into the comparability audit list.

---

## 4. Comprehensive Experimental Results, Metric Divergence & Error Anatomy

### 4.1 10-Model Independent Kaggle Leaderboard (Table 4, Full 900 Tasks)

| Rank | Model / Agent | Fully Correct ($\uparrow$) | Fully Incorrect ($\downarrow$) | Extraneous ($\downarrow$) | Partially Correct (Derived*) | $F_1$ ($\uparrow$) | $F_1 - \text{FC}$ Gap |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Gemini Deep Research Agent** | **66.09 ± 3.16** | **9.95 ± 2.00** | 10.30 ± 2.03 | ~13.66% | **81.90** | 15.81 pp |
| 2 | **GPT-5 Pro High Reasoning** | 65.18 ± 3.11 | 14.13 ± 2.28 | 8.12 ± 1.79 | ~12.57% | 78.98 | 13.80 pp |
| 3 | **GPT-5 High Reasoning** | 59.41 ± 3.21 | 19.91 ± 2.61 | 6.56 ± 1.62 | ~14.12% | 73.24 | 13.83 pp |
| 4 | **Gemini 3 Pro Preview** | 56.56 ± 3.24 | 12.78 ± 2.18 | 9.89 ± 1.95 | ~20.77% | 76.86 | 20.30 pp |
| 5 | **o3 Deep Research** | 44.24 ± 3.27 | 20.09 ± 2.64 | **11.74 ± 2.12** | ~23.93% | 66.45 | 22.21 pp |
| 6 | **o4 Mini Deep Research** | 40.36 ± 3.21 | 24.19 ± 2.80 | 7.80 ± 1.76 | ~27.65% | 61.76 | 21.40 pp |
| 7 | **Gemini 2.5 Flash** | 25.92 ± 2.86 | 45.27 ± 3.25 | 5.90 ± 1.54 | ~22.91% | 42.99 | 17.07 pp |
| 8 | **Claude 4.5 Opus** | 24.01 ± 2.89 | 50.66 ± 3.39 | 4.18 ± 1.36 | ~21.15% | 40.20 | 16.19 pp |
| 9 | **Claude 4.5 Sonnet** | 16.04 ± 2.40 | 64.25 ± 3.13 | 2.90 ± 1.10 | ~16.81% | 27.85 | 11.81 pp |
| 10 | **Claude 4.5 Haiku** | 12.78 ± 2.18 | 71.00 ± 2.96 | 1.89 ± 0.89 | ~14.33% | 22.24 | 9.46 pp |

*(Note: Because the four outcome states are strictly mutually exclusive and exhaustive, Partially Correct is derived as $100\% - \text{FC} - \text{FI} - \text{Extraneous}$ to illustrate failure composition; the four primary columns and 95% CIs are taken directly from Table 4.)*

### 4.2 Four Key Diagnostic Conclusions Read from Judge Metrics

1. **Any Single Metric Distorts the True Diagnostic Profile**:
   - Compare #3 **GPT-5 High Reasoning** against #4 **Gemini 3 Pro Preview**: under Kaggle's primary Fully Correct metric, GPT-5 High (59.41%) beats Gemini 3 Pro (56.56%); yet under the paper's primary $F_1$ metric, **Gemini 3 Pro (76.86%) overtakes GPT-5 High (73.24%) by +3.62 points** with a much lower Fully Incorrect rate (12.78% vs. 19.91%). Gemini 3 Pro lands more often in `Partially Correct` (~20.8%) and `Extraneous` (9.89%), whereas GPT-5 High exhibits an all-or-nothing profile (either exact match or total derailment). Without paired continuous $F_1$ + four-way state diagnostics, two fundamentally different failure modes collapse into a single opaque number.
2. **Counterintuitive Result: Stronger Models Show Much Higher Absolute `Extraneous` Rates**:
   - Look down the Extraneous column: **o3 Deep Research (11.74%)**, **Gemini Deep Research (10.30%)**, and **Gemini 3 Pro (9.89%)** top the table, while Claude 4.5 Haiku registers just **1.89%**. This does not mean weak models are better calibrated—entering `Correct with Extraneous Answers` presupposes **already reaching 100% recall ($R_i = 1.0$)**! With 71% of Haiku's attempts landing in `Fully Incorrect`, it rarely reaches the full-recall threshold; conversely, once strong deep-research agents conquer recall, **broken stopping criteria and hedging** become their single largest penalty (accounting for nearly one-third of all 33.91% non-perfect tasks for Gemini Deep Research).
3. **Dual Confirmation of the "Last-Mile" Gap & Step-Function Collapse**: Leading models exhibit a 13–22 pp gap between $F_1$ and strict Fully Correct (proving high recall alone is nowhere near sufficient), while smaller models suffer a step-function collapse (Gemini 2.5 Flash Fully Incorrect surges nearly $5\times$ to 45.27%). Meanwhile, on a 200-task subset, Gemini Deep Research's strict Fully Correct rises steadily with parallel samples from **67.18%** ($n=1$) $\to$ **74.51%** ($n=2$) $\to$ **81.72%** ($n=4$) $\to$ **85.71%** ($n=8$), highlighting nontrivial single-run trajectory variance.
4. **Table 5 Frontier Failures Expose the Diagnostic Ceiling of Pure Outcome Grading**:
   - **Quantitative estimation hallucination** (Eurostat 2022 freight tonnage): Gemini Deep Research found all valid countries but could not locate exact numbers and fabricated a "conservative estimate" ranking;
   - **Tool capability bottleneck** (BTS 2023–2024 airport on-time rank): GPT-5 Pro found the official `.xlsx` file and immediately quit because its chat tool could not open Excel—a **tool-stack deficit rather than a search/reasoning failure**;
   - **Negation filtering failure** (Sherardian Library botanists): GPT-5 Pro retrieved the entire master roster but failed to filter out past professors, returning the raw alphabetical list verbatim.
   - **Deep Implication for Judges**: While pure black-box outcome scoring is clean and objective, it assigns the same 0 or partial score to "cannot open `.xlsx`" and "botched logical deduction"—precisely why Sections 5.1–5.2 acknowledge this limitation and call for future **process-based diagnostics** and **graded relevance metrics (e.g., nDCG)**.

### 4.3 Unresolved Boundaries & Risks of the Grader Itself

- **No Quantified Human-Judge Agreement**: Despite pinning `gemini-2.5-flash` and warning of significant drift upon substitution, neither the main text nor appendices report human-annotated agreement, false-positive rates, or false-negative rates on tricky cases (composite sub-questions, numerical rounding tolerances, entity aliases, or literal `"None"` empty sets);
- **Same-Family Judge & Top-Model Risk**: Google's own `gemini-2.5-flash` serves as the sole official judge while Google's own `Gemini Deep Research Agent` tops the leaderboard. Restricting the judge to atomic boolean alignment and extraneous extraction substantially narrows stylistic bias, yet cross-vendor scrutiny still flags residual same-family parsing preference risk;
- **No Trajectory Audit to Separate Memorization from Grounded Retrieval**: Pure outcome-only grading cannot tell whether an answer came from parametric memorization/lucky guesses or verified multi-source cross-checking.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Standardize the Two-Stage "LLM Atomic Alignment + Deterministic Set Algebra" Hybrid Judge

- **Paper Anchor**: Rather than letting an LLM assign a holistic 0–10 score to an entire response, DeepSearchQA confines the LLM strictly to what it does reliably—**atomic semantic alignment** (filling the `Correctness Details` boolean map first, then extracting `Excessive Answers` independently)—and hands Precision, Recall, $F_1$, and four-way state classification entirely to **deterministic code**.
- **Actionable Implementation**: Whenever grading multi-point, multi-entity, or multi-clause deliverables (deep-research lists, table completion, compliance audits, vulnerability rosters, or literature-review point coverage—see sibling notes [WideSearch](./widesearch.md) and [FreshStack](./freshstack.md)), ban one-shot holistic LLM scoring. Adopt a uniform two-stage schema: (1) check each reference checklist item (`item_id -> {found: bool, evidence_quote: str}`); (2) extract out-of-set `extraneous_claims` independently (explicitly distinguishing benign background context from wrong/out-of-scope candidate answers); (3) compute $F_1$, exact-match accuracy, and error-mode rates deterministically.
- **Boundaries & Pitfalls**: When evaluating long-form prose reports rather than compact lists, the prompt must sharply define what counts as a candidate answer in `Excessive Answers` versus benign explanatory context—otherwise the judge will misclassify normal commentary as wrong items and artificially depress Precision.

### 2. Neutralize Hedging with an Explicit `Extraneous` State & "Single-Answer Multi-Candidate Veto"

- **Paper Anchor**: Table 4 demonstrates that roughly one in ten tasks for leading deep-research agents (o3 Deep Research 11.74%, Gemini Deep Research 10.30%) hit 100% recall yet fail by tacking on wrong items; simultaneously, the benchmark fails single-answer hedging such as *"Canberra or Sydney"* or *"Brazil and Italy"* outright.
- **Actionable Implementation**:
  1. On any dashboard or benchmark audit covering set/list tasks, always report **`Extraneous` rate (full recall with noise)** alongside **`Partially Correct` rate (missed recall)**—the former measures overshooting and broken stopping criteria, while the latter measures long-tail retrieval gaps;
  2. Embed an explicit anti-hedging iron rule into single-answer rubrics: **award credit if and only if the model commits to one unique final entity; any multi-candidate hedge (*"A or B"*, *"either A or B"*) fails automatically as undisambiguated**.
- **Boundaries & Pitfalls**: Enforcing a strict single-answer veto on items with genuinely ambiguous historical conventions penalizes honest, well-calibrated models; pair this rule strictly with upstream blind verification that purges ambiguous tasks first.

### 3. Enforce Metadata Isolation & Make `"None"` Empty Sets and Empty Responses Mandatory Judge Unit Tests

- **Paper Anchor**: DeepSearchQA forbids exposing `answer_type` at inference time, while `gbench` caught two insidious implementation traps: (1) `pandas` silently converts the 4 literal `"None"` ground truths into `NaN`; (2) the official starter notebook discarded empty responses without penalty, contradicting the paper's definition (empty submission $\Rightarrow R=0$, Fully Incorrect).
- **Actionable Implementation**:
  1. **Harness Isolation Audit**: Automatically lint inference prompt templates to confirm `answer_type`, `expected_count`, and sub-item structure are physically stripped, leaking zero hints about stopping cardinality;
  2. **Synthetic Judge Regression Suite**: Gate every new or modified judge behind five mandatory synthetic unit tests: (1) valid empty-set ground truth (`[]` / `"None"`) paired with correct abstention vs. hallucinated guesses; (2) empty model response `""` (must score 0, never dropped); (3) permuted item orders and valid entity aliases; (4) judge outputs containing escaped quotes, special characters, or trailing commas; (5) full recall + 1 extraneous item (must classify as `Extraneous`, never `Fully Correct`).
- **Boundaries & Pitfalls**: Never leave invalid JSON syntax inside few-shot judge prompt examples (such as Appendix A's trailing comma)—smaller judge models verbatim-mimic syntax errors and spike the `unparsed` drop rate.

### 4. Enforce Five-State Anomaly Isolation So Infrastructure Outages Never Masquerade as Model Weakness (or Vice Versa)

- **Paper Anchor**: `gbench` cleanly separates empty model outputs (scored 0), malformed judge JSON (`unparsed`, excluded from denominator), judge API outages (`JUDGE_OUTAGE`, excluded), and five `HARNESS_ERROR` classes (endpoint failure, timeout, over-context, mid-loop request failure, search backend failure—all excluded, refusing to grade pre-search preamble text).
- **Actionable Implementation**: Mandate **denominator transparency auditing** on every internal and external evaluation report: alongside headline accuracy, require reporting `num_rated`, `num_empty_model_response`, `num_unparsed_judge`, `num_judge_outage`, `num_harness_error`, and `truncated_responses`. Automatically downgrade any run whose `scoring_excluded` share exceeds a strict threshold (e.g., 2%) to `completed_with_errors` and block it from official leaderboard comparisons.
- **Boundaries & Pitfalls**: Do not reflexively grant a free pass via `HARNESS_ERROR` whenever a model triggers `over_context` by spiraling into an infinite loop—distinguish **misconfigured short-window infrastructure limits** (true harness error) from **self-inflicted agent divergence exhausting a fair unified budget** (which must count as a failure or be reported explicitly as a timeout/budget-exhaustion rate) so agents are never rewarded for looping to avoid a 0.

### 5. Audit Judge Drift, Same-Family Bias & Search-Backend Cross-Contamination

- **Paper Anchor**: DeepSearchQA warns that swapping `gemini-2.5-flash` induces statistically significant drift; `gbench` warns further that wrapping Gemini Grounded Search as `web_search` for third-party models returns Gemini-authored summaries, cross-contaminating evaluated scores with a hidden helper model's research skill; Table 5 shows GPT-5 Pro quitting early solely due to missing `.xlsx` parsing tools.
- **Actionable Implementation**:
  1. **Pinned Judges + Cross-Vendor Calibration Sample**: Beyond locking exact judge model versions, prompt hashes, and decoding parameters (preferring `temperature=0` over API defaults to suppress grader variance), run a **cross-vendor secondary judge plus human audit on a stratified 50–100 item sample**, publishing judge F1/exact-match agreement and false-positive rates to dispel same-family bias concerns;
  2. **Explicit Tool-Stack Comparability Ledger (`leaderboard_comparable_reason`)**: Require every non-canonical reproduction to emit a structured comparability checklist documenting whether the search backend performs LLM summarization, whether PDF/Excel attachment parsing is enabled, and whether temperatures and judge checkpoints match official settings—preventing misleading cross-model rankings across mismatched search and tool stacks.

---

## References & Provenance

- Source Material Collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 2, DeepSearchQA)
- Primary Paper (arXiv 2026): <https://arxiv.org/abs/2601.20975> (HTML full text: <https://arxiv.org/html/2601.20975>)
- Official Google Launch Blog (2025-12-11): <https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- Official Dataset & Kaggle Leaderboard: <https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google DeepMind `gbench` Evaluation Protocol Documentation: <https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
- Verification Scope: Verified verbatim against `arXiv:2601.20975` HTML full text (including Tables 1–5 and verbatim Appendix A grader prompt), Google's official launch blog, `gbench` `deepsearch_qa.md`, the Hugging Face dataset card, and full-file statistics over all 900 rows of `DSQA-full.csv`.
