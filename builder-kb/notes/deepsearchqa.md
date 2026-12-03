---
title: 'DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents'
short_name: DeepSearchQA
year: 2026
authors: Nikita Gupta, Riju Chatterjee, Lukas Haas, Connie Tao, Dipanjan Das et al. (Google DeepMind, Google Search, Kaggle, Google Research)
tags:
  - Retrieval Corpus Construction
  - Ground Truth & Reference Solutions
  - Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: "Google DeepMind's 900-task, 17-domain time-anchored causal-chain recall benchmark where 65% of items require exhaustive answer sets."
links:
  paper: https://arxiv.org/abs/2601.20975
  code: https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md
  blog: https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/
  dataset: https://huggingface.co/datasets/google/deepsearchqa
---

# DeepSearchQA: Bridging the Comprehensiveness Gap for Deep Research Agents

**English** | [中文](./deepsearchqa.zh.md)

> **Executive Summary**: Existing deep-search and factuality benchmarks (SimpleQA, HLE, GAIA, BrowseComp) overwhelmingly rely on single-point, needle-in-a-haystack short answers to achieve cheap, objective grading, but leave a severe **Comprehensiveness Gap**—they reward precision-first, stop-once-found trajectories rather than the systematic recall demanded by real research. Built jointly by Google DeepMind, Google Search, Kaggle, and Google Research, **DeepSearchQA** comprises **900 expert-authored multi-step causal-chain retrieval tasks spanning 17 domains** (`DSQA-full.csv`, Apache-2.0), of which **584 items (64.9%) require outputting an exhaustive, deduplicated set of answers (`Set Answer`)** and **316 items (35.1%) are obscure or web-evidence-conflicting single-answer questions (`Single Answer`)**, with strict prohibition against leaking question type at inference time. Every task defends against live-web drift through explicit temporal anchoring and named authoritative sources, and passes a three-phase blind independent cross-verification protocol that eliminates ambiguous items. In Kaggle's independent 10-model evaluation, even top-ranked **Gemini Deep Research Agent** (set $F_1 = 81.90\%$) and **GPT-5 Pro High Reasoning** ($F_1 = 78.98\%$) reach only **66.09%** and **65.18%** strictly Fully Correct—exposing a 13–15 percentage-point "last-mile" gap and substantial test-time compute headroom (scaling sampling from $n=1\to 8$ on a 200-task subset lifts Fully Correct from **67.18%** to **85.71%**).

---

## 1. Research Motivation & Core Problem: Why Single-Point Factuality Benchmarks Miss "Deep Research"

Traditional factual retrieval and deep-search evaluation has long been trapped in a **polarized paradigm imbalance**:

- **Precision-First Needle-in-a-Haystack Short Answers**: From early TruthfulQA, HaluEval, Natural Questions, TriviaQA, and HotpotQA, to high-precision factuality benchmarks like SimpleQA and dynamic real-time QA like FreshLLMs / RealTime QA, through ultra-hard benchmarks such as GAIA, Humanity's Last Exam (HLE), and BrowseComp, the answer format remains anchored to a **single entity or scalar value** even as reasoning difficulty climbs. While this makes grading objective, cheap, and scalable, it sends a one-sided optimization signal to agents: follow one viable lead until you locate "that needle," then stop immediately—with zero requirement to cover the full information space.
- **Long-Form Report Synthesis**: FActScore, LongFact, VERISCORE, FactAlign, as well as TRUE, MiniCheck, and CoverBench focus on claim attribution or verification over long-form prose. Although closer to real research reports, they incur steep human verification costs or rely on subjective LLM judges, making them noisy as clean, reproducible hill-climbing metrics.

DeepSearchQA's central insight is to carve out a third middle ground: **objectively verifiable Exhaustive Answer Sets**. High-value real-world research queries (for example, *"List all countries in 2023 with population between 1 and 2 million, life expectancy $\ge 75$ years, and measles immunization rate $\ge 85\%$."*) are almost never answered on a single web page. Instead, they force an agent to exercise three higher-order capabilities systematically neglected by single-point benchmarks:

1. **Systematic Cross-Source Collation**: Visiting dozens—or even hundreds—of heterogeneous web pages when no single source contains the complete roster, assembling a master list bottom-up.
2. **Entity Resolution & De-duplication**: Recognizing the same entity appearing under different aliases, abbreviations, or reporting conventions across pages so duplicates do not erode precision.
3. **Stopping Criteria under Epistemic Uncertainty**: Determining in an open-web search space with no explicit termination signal whether exploration is truly exhaustive—fundamentally distinguishing **"absence of evidence" (not yet found)** from **"evidence of absence" (genuinely nonexistent)**.

At the same time, DeepSearchQA preserves the strict **Outcome-Based** evaluation principle of SimpleQA and BrowseComp: it grades only the Precision and Recall of the final submitted answer set, imposing zero architectural constraints on internal search planning, memory layout, or browsing trajectories, thereby leaving maximum headroom for agent system innovation.

---

## 2. Dataset Construction, Causal-Chain Task Design & Quality Verification

DeepSearchQA's construction rests on three pillars—**multi-step causal dependencies**, **resistance to web drift**, and **ground-truth uniqueness**. Its end-to-end data production and environment wrapping pipeline is structured as follows:

```text
[Real-World Research Needs Across 17 Domains]
        │  Experts hand-author prompts & initial ground truth using
        │  "3-Axis Cognitive Complexity + Causal Dependency Chains"
        ▼
[Temporal Anchoring + Authoritative Static Source Locking]
        │  ──▶ Fix reporting year (e.g., 2020 Census / 2023 World Bank / 2022 Eurostat)
        │      Explicitly specify single authoritative source (CDC / NHTSA / ONS / Statistics Canada)
        ▼
[Three-Phase Blind Independent Verification Protocol]
  ├─ Phase 1: Independent Research ── 3 reviewers independently search & solve blind to original GT
  ├─ Phase 2: Verification         ── Cross-compare the 3 independent solutions against author GT
  └─ Phase 3: Conflict Resolution  ── Arbitrate any disagreement: update GT / correct reviewer /
                                      directly discard any item with prompt ambiguity
        │
        ▼
[DSQA-full.csv (900 tasks, Apache-2.0)]
  ├─ Set Answer:    584 tasks (64.9%, covering Enumeration, Composite sub-questions & 4 literal "None" empty sets)
  └─ Single Answer: 316 tasks (35.1%, obscure long-tail facts or conflicting web evidence)
        │  Never expose answer_type at inference time; pass raw problem string only
        ▼
[Open Live-Web Evaluation Environment] ──▶ Native Google Search (official Kaggle) / Gemini Grounded Proxy (gbench)
```

### 2.1 Three-Axis Task Complexity Taxonomy

Table 2 of the paper formalizes a three-dimensional cognitive complexity taxonomy used to systematically elevate task difficulty and separate DeepSearchQA from shallow QA:

| Cognitive Axis | Core Subtypes | Simple Traditional Benchmark Example | DeepSearchQA High-Difficulty Example |
| :--- | :--- | :--- | :--- |
| **Structured Retrieval ("The Search")** | Multi-step retrieval strategy, obscure long-tail information | Linear single-hop lookup (high redundancy): *"What is the capital of France?"* | Dependency-graph retrieval: *"Which cities in the state where LaMotte built his fort have Amtrak train stations?"* |
| **Context Management ("The Assembly")** | Full-page / multi-document synthesis and state tracking | Short-context extraction: *"Summarize the first paragraph of this news article."* | Massive-context needle assembly: *"Across these 50 PDF case filings, list every instance where the judge cites 'Section 404' regarding liability caps."* |
| **Logical Reasoning ("The Thinker")** | Analytical inference, cross-source conflict resolution, constraint satisfaction | Simple aggregation: *"List the 5 largest companies by market cap."* | Reasoning & exclusionary constraint solving: *"Find the US state with the highest number of Fortune 500 headquarters per capita that does not levy a zero corporate income tax."* |

### 2.2 Causal Dependency Chains & Representative Task Templates

DeepSearchQA's most transferable task-authoring pattern is orchestrating a single prompt into a **multi-stage causal pipeline (Filter / Rank / Intersect / Exclude)**—where each stage's search target set strictly depends on the filtered output of the previous stage, forcing the agent to maintain global intermediate state across turns. Tables 1 and 3 showcase seven archetypal user personas and task structures:

1. **Four-Stage Cascading Funnel (Relocation Planner)**: Filter UK cities with average house prices under £200k using the 2023 Hometrack 65-city index $\to$ take the **Top 5** English cities by green-space share via Ordnance Survey 2023 Open Greenspace Data $\to$ take the **Top 3** by employment rate from the ONS 2022 population survey $\to$ exclude cities that introduced a Clean Air Zone before January 2024. Dropping even one candidate or misordering a single intermediate ranking causes every downstream stage to collapse.
2. **Multi-Attribute Intersection Enumeration (Vaccination Study)**: Using 2023 World Bank data, identify **all countries** simultaneously satisfying `population 1M–2M` $\cap$ `life expectancy >= 75` $\cap$ `measles immunization >= 85%` without missing immunization data for that year, formatted as a comma-separated list.
3. **Cross-Site Multi-Table Numerical Computation & Intersection (Financial Trend Hunter)**: Extract NVIDIA's 2020–2023 annual stock returns from `macrotrends.net` and US GDP growth rates for the same years from `worldometers.info`, returning the set of years satisfying both `Stock > 125%` and `GDP > 2.5%`.
4. **Nested Entity Family Aggregation + Financial Filing Verification (The Video Gamer)**: Given 8 classic game consoles, consolidate lifetime sales across all hardware variants in each console family via official company pages/press releases to filter units $>100\text{M}$ $\to$ exclude handhelds and retain 32-bit CPU machines $\to$ verify against official financial reports which parent companies held total assets exceeding 1.76 trillion yen as of March 31, 2010.
5. **Cross-Year Continuity & Implicit Metric Lookup (Epidemiologist / Safety Auditor / Demographer)**: Examples include identifying the leading US cause of death in CDC 2019–2020 data and listing all states whose mortality rate for that cause fell within $[229.8, 268.1)$; finding states with NHTSA fatality rates below 1 per 100M vehicle miles for two or more consecutive years across 2000–2005; or finding Canadian provinces/territories in Statistics Canada 2016 data simultaneously having $>30$ small population centers, positive GDP growth, and an Indigenous population $>50,000$.

### 2.3 Dataset Scale, Empirical Domain Distribution & Schema Audit

Direct inspection of the public Hugging Face release `google/deepsearchqa` (`DSQA-full.csv`, pinned revision `b2623f8653065c2672de6d941fc5434cd652376c`) confirms four columns—`problem`, `problem_category`, `answer`, `answer_type`—across **900 items**. Full-file statistics uncover several fine-grained structural facts omitted from the paper's prose:

- **Question-Type Mix & Empty-Set Traps**: `Set Answer` accounts for **584 items (64.9%)** (spanning Enumeration and multi-subquestion Composite items), while `Single Answer` accounts for **316 items (35.1%)**. Notably, **4 Set Answer tasks have the literal ground truth `"None"`** (e.g., Mediterranean and Black Sea near-threatened species meeting specified criteria on the 2020 IUCN Red List; NBA players starting $\ge 80$ games in both 2021–22 and 2022–23 while averaging under 17 points per game under additional constraints), specifically testing whether an agent dares to conclude "genuinely nonexistent" rather than hallucinating filler entities.
- **Actual 17-Domain Distribution (Skewed Rather Than Uniform)**: While Figure 1 emphasizes 17-domain breadth to prevent domain overfitting, the raw CSV exhibits strong head concentration plus a thin tail:
  - **Top 6 core domains represent 651 items (72.3%)**: `Politics & Government` (148, 16.4%), `Finance & Economics` (132, 14.7%), `Geography` (95, 10.6%), `Education` (94, 10.4%), `Health` (92, 10.2%), `Science` (90, 10.0%);
  - **Mid-tier 7 domains represent 242 items (26.9%)**: `Other` (65, 7.2%), `History` (44, 4.9%), `Travel` (36, 4.0%), `Media & Entertainment` (29, 3.2%), `Arts` (26, 2.9%), `Technology` (22, 2.4%), `Sports` (20, 2.2%);
  - **Ultra-long tail & minor label drift (7 items, 0.8%)**: `Current Events` (3), `Biology` (2), `Linguistics` (1), and `Arts & Entertainment` (1—an unnormalized taxonomy clash alongside `Arts` and `Media & Entertainment`).
- **Natural-Language Answer Strings Rather Than JSON Arrays**: The `answer` column in `DSQA-full.csv` stores human-authored free-form text (e.g., `'Austria, Switzerland, Singapore'`, `'Times Sq-42 St/Port Authority Bus Terminal, 34 St-Herald Sq, and 14 St-Union Sq'`, `'41% in Minnesota, 41% in South Dakota'`) rather than structured JSON lists. This storage design directly forces downstream evaluation to rely on an LLM judge for atomic item extraction and semantic alignment.

### 2.4 Temporal Anchoring & Three-Phase Independent Blind Verification

The two arch-enemies of open live-web benchmarks are **source-definition conflicts** and **temporal drift**. DeepSearchQA curbs both through two upfront mechanisms:

1. **Mandatory Temporal Anchoring & Authoritative Source Declaration**: Nearly every prompt explicitly pins a historical reporting window and a single canonical institution (e.g., 2020 Census, 2023 World Bank, Eurostat 2022, CDC 2019–2020, official filings as of March 31, 2010, Statistics Canada 2016), reducing live-web retrieval as closely as possible to "locating a static historical snapshot inside a dynamic web."
2. **Three-Phase Blind Verification & Ambiguity Rejection (Quality Verification Protocol)**:
   - **Phase 1 — Independent Research**: Three independent reviewers search the web and solve each task **blind to the original reference answer**;
   - **Phase 2 — Verification & Comparison**: The three independent solutions are cross-checked against the author-submitted ground truth;
   - **Phase 3 — Conflict Resolution**: Any discrepancy triggers arbitration to diagnose whether the ground truth needs updating, a reviewer erred, or the prompt itself is ambiguous—**every task whose disagreement stems from prompt ambiguity is immediately discarded**.

### 2.5 Evaluation Protocol & Search Backend Implementation Differences

- **Official Kaggle Protocol**: Passes the raw `problem` string as the sole input message (no system prompt, no wrapper preamble, and strict prohibition on leaking `answer_type`) over the live open internet. In Kaggle's official starter notebook, tested models invoke native `Tool(google_search=GoogleSearch())` with **no cap on search rounds, no cap on tool calls, and no `max_output_tokens` truncation**; the search loop terminates only when the model stops voluntarily or hits its context window limit.
- **Backend Confounders Exposed by `gbench` Open-Source Reproduction** (see sibling note [gbench](./gbench.md)): Google DeepMind's open-source `gbench` harness explicitly warns that when non-native Gemini API models rely on a proxied search tool (`gbench` wraps Gemini Grounded Search as `web_search(query)`, returning Gemini-rewritten grounded snippets rather than raw web pages), the evaluated model can effectively outsource the entire question to the backing Gemini model, contaminating scores with the helper model's research skill (hence `gbench` flags all such runs `leaderboard_comparable: false`). Unlike [BrowseComp-Plus](./browsecomp-plus.md), which isolates retrievers from agents via a frozen offline corpus, DeepSearchQA embraces the live web to maximize realism—at the cost of sacrificing strict cross-time and cross-search-backend reproducibility.

---

## 3. Evaluation Framework Overview & Comprehensive Experimental Results

### 3.1 Metric Suite Summary

DeepSearchQA uses a two-stage **"LLM semantic atom alignment + deterministic set algebra"** grader: zero-shot `gemini-2.5-flash` aligns the model response against ground-truth set $G_i$, outputting an item-wise boolean dictionary `Correctness Details` and a list of extraneous/hallucinated items `Excessive Answers`. Deterministic code then computes per-item Precision $P_i = |S_i \cap G_i| / |S_i|$, Recall $R_i = |S_i \cap G_i| / |G_i|$, and the paper's primary ranking metric $F_{1,i} = \frac{2 P_i R_i}{P_i + R_i}$ (degenerating to 0/1 exact match on single-answer tasks), while partitioning every task into four mutually exclusive outcomes: **Fully Correct** ($S_i = G_i$, Kaggle leaderboard primary metric), **Fully Incorrect** ($S_i \cap G_i = \emptyset$), **Partially Correct** ($\emptyset \neq (S_i \cap G_i) \subset G_i$), and **Correct with Extraneous Answers** ($G_i \subset S_i$, specifically catching full-recall hedging with extra items).

### 3.2 Main Results (Table 4, Independent Kaggle Evaluation, Full 900 Tasks)

| Rank | Model / Agent | Fully Correct ($\uparrow$) | Fully Incorrect ($\downarrow$) | Correct with Extraneous ($\downarrow$) | Set $F_1$ ($\uparrow$) | $F_1 - \text{FC}$ Gap |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | **Gemini Deep Research Agent** | **66.09 ± 3.16** | **9.95 ± 2.00** | 10.30 ± 2.03 | **81.90** | 15.81 pp |
| 2 | **GPT-5 Pro High Reasoning** | 65.18 ± 3.11 | 14.13 ± 2.28 | 8.12 ± 1.79 | 78.98 | 13.80 pp |
| 3 | **GPT-5 High Reasoning** | 59.41 ± 3.21 | 19.91 ± 2.61 | 6.56 ± 1.62 | 73.24 | 13.83 pp |
| 4 | **Gemini 3 Pro Preview** | 56.56 ± 3.24 | 12.78 ± 2.18 | 9.89 ± 1.95 | 76.86 | 20.30 pp |
| 5 | **o3 Deep Research** | 44.24 ± 3.27 | 20.09 ± 2.64 | 11.74 ± 2.12 | 66.45 | 22.21 pp |
| 6 | **o4 Mini Deep Research** | 40.36 ± 3.21 | 24.19 ± 2.80 | 7.80 ± 1.76 | 61.76 | 21.40 pp |
| 7 | **Gemini 2.5 Flash** | 25.92 ± 2.86 | 45.27 ± 3.25 | 5.90 ± 1.54 | 42.99 | 17.07 pp |
| 8 | **Claude 4.5 Opus** | 24.01 ± 2.89 | 50.66 ± 3.39 | 4.18 ± 1.36 | 40.20 | 16.19 pp |
| 9 | **Claude 4.5 Sonnet** | 16.04 ± 2.40 | 64.25 ± 3.13 | 2.90 ± 1.10 | 27.85 | 11.81 pp |
| 10 | **Claude 4.5 Haiku** | 12.78 ± 2.18 | 71.00 ± 2.96 | 1.89 ± 0.89 | 22.24 | 9.46 pp |

*(Note: Values after $\pm$ denote 95% confidence interval half-widths; the rightmost column computes $F_1$ minus Fully Correct directly from Table 4 to highlight the "last-mile" gap.)*

### 3.3 Four Key Empirical Findings

1. **Iterative Deep-Research Agents Outperform Monolithic Reasoning Models with Sharply Lower Catastrophic Failure**: Gemini Deep Research Agent (powered by Gemini 3 Pro + multi-step search reinforcement learning) decisively outperforms monolithic Gemini 3 Pro Preview on Fully Correct (**66.09% vs. 56.56%**, +9.53 pp). Although its Fully Correct score is statistically close to GPT-5 Pro High Reasoning (66.09% vs. 65.18%), Gemini Deep Research holds a marked advantage in avoiding total derailment—its Fully Incorrect rate is just **9.95%** versus **14.13%** for GPT-5 Pro, at lower inference cost.
2. **A Steep "Step-Function Drop" Reasoning Threshold**: Stepping down from flagship reasoning agents to lightweight models does not degrade gracefully—it **collapses discontinuously**. Gemini 2.5 Flash's $F_1$ plunges nearly in half to 42.99%, while its Fully Incorrect rate jumps almost $5\times$ to **45.27%**; Claude 4.5 Opus / Sonnet / Haiku deteriorate progressively to 50.66% / 64.25% / 71.00% Fully Incorrect. The authors observe that below a certain capability/reasoning threshold, multi-step causal chains suffer early **Trajectory Divergence**, wandering off-track to zero overlap.
3. **A 13–22 Percentage-Point "Last-Mile" Gap**: Even when leading models achieve 77%–82% $F_1$, their strict Fully Correct accuracy trails by 13–20+ percentage points (e.g., Gemini 3 Pro Preview hits 76.86% $F_1$ yet only 56.56% Fully Correct; o3 Deep Research hits 66.45% $F_1$ yet only 44.24% Fully Correct, with an 11.74% Extraneous rate). In multi-element retrieval, **recovering the final 1–2 obscure long-tail entities** (fighting under-retrieval) and **cleanly pruning 1–2 plausible near-miss candidates** (fighting over-retrieval/hedging) prove far harder than retrieving the bulk of the list.
4. **Strong Monotonic Gains from Test-Time Parallel Sampling (Pass@$n$)**: Per Section 4 and the official launch blog, scaling test-time sampling $n$ for Gemini Deep Research Agent on a **200-task subset** yields steep monotonic improvements in strict Fully Correct accuracy: **$n=1$: 67.18% $\to$ $n=2$: 74.51% $\to$ $n=4$: 81.72% $\to$ $n=8$: 85.71%** (doubling samples alone adds +7.33 pp). Single trajectories frequently drop specific branches by path stochasticity, leaving substantial upside for multi-path exploration and cross-verification.

---

## 4. Failure Case Studies & Methodological Limitations

### 4.1 Anatomy of Three Real Frontier Failure Modes (Table 5)

Table 5 curates verbatim failure cases from the top two systems (Gemini Deep Research Agent and GPT-5 Pro High Reasoning), revealing practical bottlenecks easily overlooked during benchmark and tool-stack design:

| Failure Mode | Core Task Requirement | Actual Breakdown Mechanism & Excerpt |
| :--- | :--- | :--- |
| **Quantitative Estimation Error** | Using Eurostat 2022 data, identify the EU country **not bordering the Mediterranean** with **non-zero freight volume across all five modes (air/sea/inland waterway/rail/road)** that had the lowest total annual freight tonnage (thousand tonnes). | **Gemini Deep Research** accurately isolated the valid candidate countries, failed to retrieve the exact tonnage table, and resorted to a "conservative estimate" to rank them (*"Even a conservative estimate places this in the tens of millions ... Total Estimated Tonnage"*), producing the wrong final ranking. |
| **Tool Call Limitation Triggering Premature Stop** | Using US Bureau of Transportation Statistics (BTS) data, return IATA codes of major airports whose on-time arrival rank improved by $\ge 1$ place from 2023 $\to$ 2024 and whose 2024 on-time rate lay within 77.0%–81.5%. | **GPT-5 Pro** located the official Excel file holding the exact figures, then immediately abandoned search because its chat tool could not parse `.xlsx` files (*"only as an Excel download, and I can't open Excel files directly in this chat."*). Facing the same obstacle, Gemini Deep Research searched for alternative web tables and achieved partial correctness. |
| **Negation Filtering & Stopping Criterion Failure** | List full names (in catalog order) of all botanists in the Sherardian Library (`MSS. Sherard 26-448`) "Personal papers of botanists" section who **never held the title of Sherardian Professor of Botany**. | **GPT-5 Pro** accurately retrieved the complete master list of botanists in that archival section, yet failed to verify the negative constraint ("never held the position") person by person—submitting the raw alphabetical roster verbatim and exposing a late-stage verification breakdown. |

### 4.2 Inherent Benchmark Limitations & Applicability Boundaries

1. **Attribution Blindness of Pure Black-Box Outcome Evaluation**: Because intermediate trajectories (query sequences, visited URLs, per-stage candidate sets) are neither logged nor graded, the benchmark cannot distinguish rigorous multi-step reasoning from brute-force guessing or parametric memorization, nor quantitatively separate retrieval errors, file-parsing failures, and logical intersection bugs.
2. **Fragility of Static Assumptions on the Live Web**: Even with strict year and agency anchoring, government/institutional site redesigns, link rot, and retroactive statistical revisions gradually erode ground truth, requiring periodic human maintenance. This design also inherently excludes genuinely live-state list tasks (such as *"list all current members of committee X"*).
3. **Equal-Weight Set Scoring Assumption**: Treating every element of $G_i$ identically cannot distinguish critical core entities from borderline edge items; the authors note in Future Work that graded relevance and rank-aware metrics such as nDCG are promising extensions.
4. **Cross-Harness Comparability Risks on the Open Web**: Without a frozen offline corpus, silent search-engine ranking updates and asymmetric tool stacks across models (e.g., PDF/Excel attachment parsing support, or secondary LLM summarization in search wrappers) directly confound benchmark scores.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Break Single-Point Benchmark Saturation with "Causal Dependency Chains + Multi-Source Set Intersection"

- **Paper Anchor**: DeepSearchQA upgrades tasks from single-point needle finding into a three-axis stress test (cross-source collation, entity de-duplication, and epistemic stopping) via cascading `Filter A -> Rank Top-k B -> Filter C -> Exclude D` pipelines and cross-site $A \cap B \cap C$ intersections—preserving a 13–20 pp gap between $F_1$ and Fully Correct even for frontier agents while inducing a step-function collapse on weaker models.
- **Actionable Implementation**: When building retrieval, deep-research, or data-synthesis benchmarks (e.g., combining [WideSearch](./widesearch.md)'s wide-table collection with DeepSearchQA's deep-chain filtering), standardize a **four-operator authoring template library**: (1) threshold filtering (`Filter`), (2) relative top-$k$ ranking truncation (`Top-k Rank`), (3) cross-source set intersection (`Cross-Source Intersection`), and (4) exclusionary/negation constraints (`Exclusion / Negation`). Explicitly inject **negation filters** like the Sherardian Library example—they reliably shatter "find the master list and stop" pseudo-deep-research shortcuts.
- **Boundaries & Pitfalls**: Avoid stacking causal chains blindly past 4–5 hops—subtle statistical-definition ambiguities in hops 1–2 (e.g., whether overseas territories are included, or rounding conventions) compound exponentially across downstream ranking and intersection steps, destroying ground-truth uniqueness.

### 2. Live Web vs. Frozen Offline Corpus: If Live Web Is Unavoidable, Lock "Time + Institution + File Format"

- **Paper Anchor**: DeepSearchQA chooses the live open web and mitigates drift by explicitly pinning historical periods (2020 Census, Eurostat 2022) and single authoritative institutions (CDC, NHTSA, Statistics Canada), yet the BTS airport case reveals how hosting decisive tables solely as `.xlsx` attachments creates severe tool asymmetry.
- **Actionable Implementation**:
  - When the primary goal is **reproducible comparison of agent planning and retrieval algorithms**, default to a **frozen offline corpus** like [BrowseComp-Plus](./browsecomp-plus.md) to eliminate search-engine drift and broken links completely;
  - When product requirements mandate **live-web** task authoring, enforce three hard authoring rules: (1) explicitly anchor every task to a static historical period; (2) declare one canonical institutional source to prevent cross-site metric conflicts; and (3) **audit source file formats proactively** (HTML tables vs. PDF vs. Excel/CSV) and decide upfront whether attachment parsing is in scope—if not, reject tasks whose exact values live exclusively inside downloadable `.xlsx` files during review.
- **Boundaries & Pitfalls**: Even historically anchored government URLs migrate or publish errata over time; store **evidence URL snapshots alongside Wayback/local archive hashes** at dataset creation time and run automated dead-link and ground-truth liveness sweeps periodically.

### 3. Enforce "Three-Phase Blind Verification + Valid Empty-Set (`"None"`) Tasks" to Harden Ground Truth & Stopping Criteria

- **Paper Anchor**: DeepSearchQA's three-phase verification requires 3 independent reviewers to solve each task **blind to the author's reference answer**, immediately discarding any item whose disagreement stems from prompt ambiguity; the full set also retains 4 tasks whose valid ground truth is `"None"`, directly probing whether agents distinguish "not found yet" from "genuinely empty."
- **Actionable Implementation**:
  1. **Ban confirmation-bias QA ("reviewer reads reference answer and clicks approve")** in dataset acceptance pipelines—require at least 2–3 independent annotators (or heterogeneous frontier agents plus human arbitration) to solve blind, using blind disagreement rate as a hard gate to eject ambiguous prompts;
  2. Systematically inject **3%–5% valid empty-set (`None`) negative tasks** into every set/retrieval benchmark, verified exhaustively over a specified authoritative universe so models cannot game the benchmark with a prior of "always guess a few entities rather than answer empty."
- **Boundaries & Pitfalls**: Empty-set tasks without a strictly bounded authoritative universe (e.g., open-ended *"list all X on the internet"* with no finite parent roster) devolve into philosophically unfalsifiable bad tasks; valid empty-set questions must operate over a **finite closed parent set** (such as all NBA players in a given season or an annual IUCN Red List).

### 4. Schema & Metadata Hygiene Lessons from Auditing `DSQA-full.csv`

- **Paper Anchor**: Direct empirical audit of `DSQA-full.csv` surfaces three subtle yet recurring Builder engineering pitfalls: (1) taxonomy drift and heavy skew across the 17 `problem_category` labels (`Arts`, `Media & Entertainment`, and a 1-item `Arts & Entertainment`; top 6 domains hold 72.3% while the bottom 4 hold just 7 tasks); (2) storing `answer` as free-form comma-delimited text forces LLM-based atomic splitting; and (3) 4 literal `"None"` answers get silently swallowed into `NaN` by default `pandas.read_csv()`.
- **Actionable Implementation**:
  1. **Strict Schema Enforcement**: For multi-element ground truth, alongside any human-readable summary, store answers as a **structured JSON array** (with `canonical` entity names plus accepted `aliases`), validate domain labels against a strict Enum, and merge fragmented categories below 15 items;
  2. **Explicit Empty-Set Encoding**: Never represent an empty answer set as literal `"None"` or `"null"` strings—encode it uniformly as an empty JSON array `[]` paired with an explicit boolean `is_empty_set: true` to eliminate `pandas`/JSON parser traps at the source;
  3. **Physical Isolation of Question-Type Metadata**: Follow DeepSearchQA's practice of retaining `answer_type` for grading and stratified diagnostics while **forcibly stripping that column at the inference interface**, preventing scaffolds or models from leaking single-vs.-set stopping hints into the prompt.

### 5. Dual Implications of Test-Time Compute (Pass@$n$) for Automated Difficulty Filtering & Tool Budgets

- **Paper Anchor**: On a 200-task subset, scaling Gemini Deep Research from $n=1$ to $n=8$ boosts Fully Correct accuracy from **67.18% to 85.71%**; meanwhile `gbench` warns that DeepSearchQA's uncapped loop protocol can burn huge search-call and token budgets if an agent loops uncontrollably.
- **Actionable Implementation**: When using frontier models for automated difficulty screening (filtering overly easy tasks) or reference-solution synthesis, never declare a task unsolvable from a single $n=1$ failure—run $n=4\text{–}8$ parallel samples to separate **solvable hard tasks missed via stochastic path selection** from **truly broken/unsolvable items**. Conversely, published evaluation protocols must log tool-call counts, search backend types, and context-truncation status as first-class metadata (mirroring `gbench`'s `tool_rounds`, `search_backend_calls`, and `tool_loop_end`), enabling cost control and auditing whether gains stem from smarter search algorithms or simply spending $10\times$ more queries.

---

## References & Provenance

- Source Material Collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 2, DeepSearchQA)
- Primary Paper (arXiv 2026): <https://arxiv.org/abs/2601.20975> (HTML full text: <https://arxiv.org/html/2601.20975>)
- Official Google Launch Blog (2025-12-11): <https://blog.google/innovation-and-ai/technology/developers-tools/deep-research-agent-gemini-api/>
- Official Dataset & Kaggle Leaderboard: <https://huggingface.co/datasets/google/deepsearchqa> · <https://www.kaggle.com/benchmarks/google/dsqa/leaderboard>
- Google DeepMind `gbench` Evaluation Protocol Documentation: <https://github.com/google-deepmind/gbench/blob/main/docs/evals/deepsearch_qa.md>
- Verification Scope: Verified verbatim against `arXiv:2601.20975` HTML full text (including Tables 1–5 and Appendix A grader prompt), Google's official launch blog, `gbench` `deepsearch_qa.md`, the Hugging Face dataset card, and full-file statistics over all 900 rows of `DSQA-full.csv`.
