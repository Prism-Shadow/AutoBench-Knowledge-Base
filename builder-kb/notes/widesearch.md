---
title: 'WideSearch: Benchmarking Agentic Broad Info-Seeking'
short_name: WideSearch
year: 2025
authors: Ryan Wong, Jiawei Wang, Junjie Zhao, Li Chen, Yan Gao, Long Zhang, Xuan Zhou, Zuo Wang, Kai Xiang, Ge Zhang, Wenhao Huang, Yang Wang, Ke Wang (ByteDance Seed)
tags:
- Retrieval Corpus Construction
- Real-Trajectory Mining
- Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: Broad tabular web-search benchmark averaging 44 pages and ~1k–2k cells per task, pressing SOTA whole-table success to 5.1%.
links:
  paper: https://arxiv.org/abs/2508.07999
  code: https://github.com/ByteDance-Seed/WideSearch
  blog: https://widesearch-seed.github.io/
  dataset: https://huggingface.co/datasets/ByteDance-Seed/WideSearch
---

# WideSearch: Benchmarking Agentic Broad Info-Seeking

**English** | [中文](./widesearch.zh.md)

> **Executive Summary**: **WideSearch** (ByteDance Seed, arXiv 2025) moves beyond the two dominant search-agent paradigms—"deep vertical mining for single hidden facts (DeepSearch)" and "open-ended subjective long-form synthesis (DeepResearch)"—to precisely define and formalize a third high-frequency real-world productivity pain point: **WideSearch (Broad Info-Seeking)**, i.e., large-scale, tedious structured information collection requiring complete, zero-omission, zero-error coverage. On the dataset-construction (Builder) side, the paper establishes six design principles and a stringent **five-stage funnel construction and validation pipeline** (real user query collection and restructuring → exhaustive expert annotation with process-proxy telemetry → closed-book tool-free frontier LLM elimination of memorizable tasks → hard pruning of tasks taking <10 human minutes or <10 unique web pages → per-task judge–human closed-loop calibration to ≥95% agreement), yielding **200 high-quality bilingual tasks** (100 Chinese + 100 English across 18 industry domains). A 30-annotator double-blind human study confirms that each task averages **2.33 hours** and **44.10 unique web pages**, with Chinese tasks averaging **2,001.2** atomic fact cells and English tasks **938.6** cells (9 tasks exceed 5,000 cells). Empirically, this task structure exhibits exceptional **anti-saturation resistance**: even the strongest multi-agent framework (OpenAI o3) achieves only **5.1%** whole-table error-free Success Rate (Avg@4 SR)—while a single-player human baseline reaches only **20.0%**, requiring multi-human cross-verification to approach 100%. Scaling test-time single-agent sampling up to $N=128$ lifts cell-level Item F1 near 80%, yet whole-table Pass@128 remains under 20%, exposing a deep structural barrier where single-fact lookup is easy but large-scale exhaustive recall with zero errors remains formidable.

---

## 1. Motivation & Formalization of Broad Info-Seeking ("WideSearch")

### 1.1 Three-Quadrant Positioning of Search-Agent Evaluation (Figure 2)

As search agents such as OpenAI DeepResearch, Gemini Deep Research, and Manus enter the practical deployment phase, evaluation focus has shifted from "can it call a search tool?" to "can it deliver dependable real-world productivity?" Analyzing extensive real user queries across the two dimensions of **Information Scope (Narrow vs. Broad) × Answer Nature (Objective Facts vs. Subjective Insights)**, the authors delineate three distinct paradigms:

| Evaluation Paradigm | Representative Benchmarks | Scope × Answer Nature | Core Human Pain Point Addressed | Typical Scenarios & Grading Challenges |
| :--- | :--- | :--- | :--- | :--- |
| **DeepSearch** | BrowseComp (en/zh), GAIA, xbench | Narrow × Objective Facts | *"I can't find it"* | Deep multi-hop treasure hunting and heavily obfuscated reasoning; answers are typically a single entity or short phrase |
| **DeepResearch** | DeepResearch Bench | Broad × Subjective Insights | *"I can't write it well"* | PhD-level literature reviews and long analytical reports; evaluation relies heavily on subjective rubrics |
| **WideSearch (This Work)** | **WideSearch** | **Broad × Objective Facts** | ***"I could do it, but the sheer volume is overwhelming"*** | Financial analysts gathering filings metrics across every compliant sector peer, job seekers compiling all matching roles, students collecting GPA and deadline rules across all target universities; **every atomic fact is objectively verifiable, yet scale spans hundreds to thousands of cells** |

### 1.2 Formal Task Contract $(Q, S)$

Each WideSearch task is formalized as a tuple $(Q, S)$:

- **Natural-Language Broad-Search Query $Q$**: Implicitly specifies the filtering predicate defining the target entity set and the required attributes (e.g., the paper's flagship example: *"For a prospective full-time master's applicant in Civil Engineering entering in 2026, find the minimum admission GPA requirement across every U.S. Ivy League university and Australian Group of Eight university"*, or `ws_en_006`: *"List chronologically every concert of Taylor Swift's official tours from January 1, 2010 to May 1, 2025, including date, English tour name, country, city, and venue"*);
- **Predefined Table Column Schema $S = \{C_1, C_2, \dots, C_m\}$**: Enforces a single Markdown table format with a one-shot example, strict column headers, unique primary-key columns (`unique_columns`, either single or composite such as `["subject", "university"]`), and missing-value conventions (e.g., filling `"NA"` when no official figure exists).

Operating in a live web environment, the agent must solve two orthogonal challenges to produce an $n \times m$ table $T_{\text{agent}}$:
1. **Exhaustive Entity Set Identification**: Find all target entities $E = \{e_1, \dots, e_n\}$ satisfying $Q$ without duplicates, omissions, or false additions (e.g., all 8 Ivy League + 8 Go8 universities, or every tour date across 2010–2025);
2. **Cell-by-Cell Multi-Attribute Filling**: Retrieve and accurately populate every objective attribute in $\{C_1, \dots, C_m\}$ for every entity $e_i \in E$.

---

## 2. Six Design Principles & Five-Stage Funnel Data Pipeline (Builder Core Breakdown)

WideSearch achieves strong discrimination and near-zero grading noise with just 200 tasks thanks to its highly engineered **six design principles** and **five-stage closed-loop funnel (Figure 3)**.

### 2.1 Six Task Design Principles (§3.2)

1. **High Search Volume & Breadth**: Must demand aggregating large sets of discrete facts across numerous entities, forcing long-horizon parallel search trajectories rather than single-path vertical digging;
2. **Temporal & Contextual Invariance**: Strictly anchored to static, freezeable historical or annual benchmark facts immune to regional, ideological, or temporal answer drift;
3. **Objective Verifiability**: Every cell corresponds to a deterministic objective fact, enabling reproducible, low-ambiguity atomic verification;
4. **Public Accessibility**: Every fact is retrievable through standard public search engines without paywalls or proprietary private databases;
5. **Reliance on External Tools**: Scale and long-tail specificity lie strictly beyond LLM parametric memory boundaries, making closed-book solving impossible;
6. **Scenario Diversity**: Balanced across 18 real-world industry themes to test general planning and synthesis rather than narrow domain memorization.

### 2.2 Five-Stage Data Construction & Validation Funnel (§3.3)

```text
[Stage 1 · Real User Demand Collection & Structural Restructuring]
  Large pool of real user queries (finance / education / healthcare / entertainment / government / transport, etc.)
    │  Human selection of queries with "broad search" potential → disambiguate, lock temporal & scope boundaries
    │  → Design strict Markdown table schema S, unique primary keys (unique_columns), and missing-value rules
    ▼
[Stage 2 · Exhaustive Expert Annotation & Process-Complexity Telemetry]
  Domain experts exhaustively search live web to build gold tables (finalized via multi-annotator multi-round independent search & cross-checks)
    │  Log 4 process-proxy telemetry metrics simultaneously:
    │  ① Total completion time  ② Unique search query count  ③ Search keywords per turn  ④ Total unique web pages inspected
    ▼
[Stage 3 · Closed-Book Parametric Knowledge Filtering]
  Feed candidate queries directly to a panel of frontier LLMs [with NO search tools]
    │  ❌ Hard Gate: If [ANY SINGLE] closed-book model answers completely → IMMEDIATELY discard task!
    ▼
[Stage 4 · Quantitative Difficulty Pruning Based on Human Process Telemetry]
  Enforce quantitative floor using Stage 2 empirical human search effort
    │  ❌ Hard Gate: Human time < 10 minutes [OR] unique web pages inspected < 10 → PRUNE!
    ▼
[Stage 5 · Two-Way Judge–Human Iterative Calibration Loop]
  Collect real candidate answers from commercial search agents on provisional task bank
    │  Run in parallel: Automated Table Evaluation Pipeline (Mapping + Join + Column Hybrid Verifiers) vs. Human Expert Cell-by-Cell Grading
    │  ❌ Hard Gate: If per-task cell agreement between auto-eval and human experts < 95%
    │     ──▶ Return to revise prompt ambiguity / fix gold-table omissions / refine column Criterion ──▶ Re-verify!
    ▼
[Final Release: 200 High-Quality Broad-Search Tasks (100 ZH + 100 EN, 18 Domains, 97.8%–98.3% Human–Judge Agreement)]
```

**Stage 5 upends conventional benchmark workflows**: most benchmarks freeze all 200 prompts and gold answers first, computing a retrospective judge correlation only on a post-hoc sample before release. WideSearch instead places **"live commercial-agent test runs + per-task auto-eval vs. human agreement $\ge 95\%$ verification"** directly as the **admission gate for every single task**—automatically surfacing ambiguous prompts, incomplete reference tables, or underspecified column rules and forcing the Builder to refine both task and ground truth before acceptance!

### 2.3 Dataset Scale & 30-Annotator Double-Blind Complexity Study (§3.4 & Table 1)

The finalized **200 tasks** (100 EN + 100 ZH) span **18 thematic domains** evenly (arts & culture, business & finance, education, academia, government, healthcare, law, sociology, sports, technology, automotive, transportation, etc.). To substantiate task difficulty quantitatively, the authors recruit **30 annotators** for a **double-blind dual-annotator study** across 100 representative tasks (50 EN + 50 ZH): two annotators independently complete each task with no time limit, and telemetry from the higher-accuracy annotator is recorded:

| Complexity Dimension | Chinese Subset (WideSearch-zh) | English Subset (WideSearch-en) | Full Dataset (Overall) |
| :--- | :---: | :---: | :---: |
| **Task Count** | 100 tasks | 100 tasks | **200 tasks** (18 domains) |
| **Mean Human Time per Task** | 2.37 hours | 2.29 hours | **2.33 hours / task** |
| **Mean Unique Web Pages Inspected** | 48.74 pages | 39.46 pages | **44.10 pages / task** |
| **Mean Answer Scale (Rows × Columns)** | **2,001.2 cells** | **938.6 cells** | 100–1,000 cells represent 68% (136 tasks) |
| **Extreme-Scale Tasks (>3,000 / >5,000 cells)** | 15 / **6 tasks** | 3 / **3 tasks** | **9 tasks exceed 5,000 atomic cells** |

Chinese tasks are substantially heavier than English tasks in both mean cell count (2,001.2 vs. 938.6) and unique web pages consulted (48.74 vs. 39.46)—directly explaining why virtually every model scores noticeably lower on WideSearch-zh than WideSearch-en in subsequent experiments (Table 5).

### 2.4 Overview of Automated Evaluation Contracts Coupled to Task Metadata

In the official HuggingFace release (e.g., `ws_en_001`), every task bundles a structured `evaluation` JSON alongside `query`, tightly coupling the Builder's schema definition to downstream automated verification:
- `unique_columns`: Primary-key columns uniquely identifying each row (single or composite, e.g., `["subject", "university"]`);
- `required`: Mandatory column header list;
- `eval_pipeline`: Per-column preprocessors (`norm_str`, `extract_number`, `norm_date`) and verifiers (`exact_match`, `number_near`, `date_near`, `url_match`, `in_match`, or `llm_judge` equipped with column-specific natural-language `criterion`).
The pipeline produces three nested metrics—**Whole-Table Success Rate (SR)**, **Row-Level Exact Match F1 (Row F1)**, and **Atomic Cell-Level F1 (Item F1)**—aggregated across $N$ independent runs via `Avg@N`, `Pass@N`, and `Max@N`.

---

## 3. Comprehensive Experimental Design & Key Empirical Findings

### 3.1 Four Evaluation Paradigm Configurations (§4.1)

Under a deliberately minimalist, uniform baseline setup (explicitly avoiding heavy hand-crafted reflection prompts or hardcoded decomposition routines so native agent capabilities are measured), the authors compare four system classes:
1. **Naive Single Agent**: One LLM equipped solely with two standard tools—Bing Search API and a plain-text Web Browser—across 7 backbone configurations: `Claude Sonnet 4 (Thinking)`, `Gemini 2.5 Pro`, `OpenAI o3`, `Kimi K2`, `DeepSeek-R1-0528`, and `Doubao-Seed-1.6 (Thinking / Non-Thinking)`;
2. **Naive Multi-Agent Framework**: Identical 7 backbones given exactly one additional tool—`create_sub_agents`—allowing the main agent to decompose subtasks and launch parallel sub-agents via `ThreadPoolExecutor(max_workers=4)` (each wielding the same search/browse tools), before aggregating results into a single final table;
3. **Commercial End-to-End Web Browsing Modes**: Web-interface evaluations of Gemini 2.5 Pro, Claude Sonnet 4 (Thinking), and OpenAI o3 (the paper explicitly notes attempts to evaluate dedicated commercial DeepResearch products, which systematically **ignored single-table instructions** in favor of long multi-table prose reports and could not be automatically parsed);
4. **Single-Player Human Baseline**: On 20 randomly sampled tasks (10 ZH + 10 EN), 10 annotators each solve 2 tasks independently with **no time limit and unrestricted access to any search engine or AI assistant** until they judge their table flawless.

### 3.2 Main Results & EN vs. ZH Divergence (Tables 2 & 5)

| Architecture & Model | SR Avg@4 (%) | SR Pass@4 (%) | Row F1 Avg@4 / Max@4 (%) | Item F1 Avg@4 / Max@4 (%) | Mean Search / Browse Calls | EN vs. ZH Item F1 (Avg@4) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| *Single Agent* | | | | | | |
| OpenAI o3 | **4.5** | **9.0** | **34.0** / **44.1** | 52.6 / 62.3 | 13.26 / 5.75 | 60.03 vs. 45.19 |
| Claude Sonnet 4 (Thinking) | 2.3 | 5.0 | 31.7 / 41.9 | **57.9** / **66.7** | 8.20 / 3.42 | 62.02 vs. 53.76 |
| Doubao-Seed-1.6 (Thinking) | 2.6 | 5.0 | 30.0 / **44.1** | 48.3 / 63.9 | 22.08 / 1.14 | 52.82 vs. 43.72 |
| Gemini 2.5 Pro | 1.5 | 5.0 | 30.0 / 41.4 | 51.0 / 63.6 | 7.48 / 1.58 | 56.38 vs. 45.57 |
| Kimi K2 | 1.1 | 3.5 | 29.7 / 41.4 | 54.4 / 65.1 | 10.78 / 2.22 | 59.91 vs. 48.81 |
| DeepSeek-R1 | 0.4 | 1.5 | 20.7 / 31.7 | 41.3 / 55.1 | 2.91 / 1.40 | 48.58 vs. 33.95 |
| *Multi-Agent Framework* | | | | | | |
| **OpenAI o3** | **5.1** | **9.5** | 37.8 / 50.5 | 57.3 / 68.9 | 26.72 / 16.29 | 64.27 vs. 50.35 |
| **Claude Sonnet 4 (Thinking)** | 3.6 | 6.5 | **38.5** / **52.2** | **62.2** / **73.1** | 27.64 / 11.60 | 67.21 vs. 57.13 |
| Kimi K2 | 3.0 | 6.5 | 36.2 / 49.6 | 61.2 / 70.7 | 28.79 / 8.85 | 65.44 vs. 56.86 |
| Doubao-Seed-1.6 (Thinking) | 2.5 | 5.5 | 34.0 / 48.9 | 54.6 / 69.7 | 52.34 / 6.44 | 60.39 vs. 48.79 |
| Gemini 2.5 Pro | 2.0 | 6.5 | 33.5 / 44.6 | 57.4 / 66.3 | 20.73 / 4.72 | 63.06 vs. 51.79 |
| DeepSeek-R1 | 0.8 | 3.0 | 22.9 / 36.6 | 44.3 / 60.3 | 11.81 / 7.02 | 50.91 vs. 37.66 |
| *Commercial End-to-End Web Mode* | | | | | | |
| Gemini 2.5 Pro (Web) | **4.3** | **8.0** | **36.6** / **45.4** | **59.1** / **67.2** | - | 65.18 vs. 52.92 |
| OpenAI o3 (Web) | 3.0 | 5.5 | 23.9 / 36.0 | 45.5 / 56.5 | - | 45.02 vs. 46.03 |
| Claude Sonnet 4 (Web) | 2.5 | 5.0 | 24.1 / 33.5 | 48.4 / 58.5 | - | 53.29 vs. 43.51 |
| **Single-Player Human Baseline (20 tasks)** | **20.0** | — | **69.2** | **82.4** | Unlimited time/tools | — |

### 3.3 Test-Time Scaling ($N=1 \to 128$) & Four Deep Structural Findings (§5 & §6)

1. **Multi-Agent Divide-and-Conquer Wins Across the Board While Scaling Tool Throughput 2–4×**: Across virtually all 7 backbones and all 18 industry domains (Figure 13.1 heatmap), even a naive main-to-sub parallel divide-and-conquer wrapper consistently boosts Row F1 (+2.2 to +6.8pp) and Item F1 (+3.0 to +6.8pp), lifting mean search calls from 8–22 to 21–52 and deep page reads from 1–6 to 5–16—confirming that parallel delegation naturally fits the horizontal throughput demands of broad search.
2. **Even Single-Player Humans Score Only 20.0% Whole-Table SR**: Despite unlimited time and free use of AI assistants, a solo human expert achieves only **20.0%** whole-table zero-error SR across thousand-cell tables (Item F1 82.4%, Row F1 69.2%). Only **multi-annotator independent search + differential cross-verification**—as used to construct WideSearch's gold tables—pushes whole-table fidelity near 100%.
3. **Brute-Force Test-Time Scaling (Kimi K2, $N=1 \to 128$, Figure 7) Pinpoints the Core Bottleneck**: Scaling single-agent retries to 128 lifts Item F1 (`Max@128`) close to **80%**—proving finding any individual fact is not hard—yet whole-table SR (`Pass@128`) stays pinned **below 20%**. In a 5,000-cell table, getting 4,999 cells right while missing, fabricating, or erring on 1 cell fails the table; brute-force single-agent retries cannot clear systemic completeness thresholds.
4. **Precision Universally Outstrips Recall (Table 5)**: Without a single exception across all systems and EN/ZH splits, `Precision >> Recall` holds across the board (e.g., Multi-Agent OpenAI o3 full-set Item Precision 67.22% vs. Item Recall 54.51%; Single-Agent DeepSeek-R1 57.31% vs. 37.22%), isolating **Inadequate Recall** as the #1 deficiency of modern search agents.

---

## 4. Eight Failure Archetypes & Benchmark Boundaries

Manual trajectory autopsy of `Gemini 2.5 Pro` single-agent runs (§5 & §12) categorizes **4 high-level cognitive deficits** and **4 foundational execution errors**:

| Failure Class | Specific Pattern | Real Trajectory Case Study from Paper (Section 12) |
| :--- | :--- | :--- |
| **High-Level Cognitive Deficits** | 1. **Incomplete Query Decomposition** | `ws_en_001` (QS 2025 top-5 universities across 5 subjects with URLs, deadlines, and fees): retrieves top-5 university lists per subject, yet never issues follow-up searches for application deadlines or fees |
| **High-Level Cognitive Deficits** | 2. **Lack of Reflection & Query Rewriting** | 2022–2024 World Bank GDP growth across Sub-Saharan African nations: after a broad query returns only the regional aggregate, fails to rewrite into country-by-country queries or query the World Bank data portal, giving up prematurely |
| **High-Level Cognitive Deficits** | 3. **Source Misattribution** | Harvard Civil Engineering master's minimum GPA: retrieves a snippet reading `3.0/4.0` without verifying that domain `cive.uh.edu` actually belongs to the **University of Houston**, erroneously attributing it to Harvard |
| **High-Level Cognitive Deficits** | 4. **Parametric Hallucination After Search Failure** | June 2025 U.S. National Park entry fees: when search legitimately returns empty results, ignores the `"NA"` instruction and fabricates a `$15` Everglades entry fee from internal priors |
| **Basic Execution Errors** | 5–8. Tool-arg errors / Table format violation / Context overflow / Refusal | Omitting required tool arguments, emitting malformed Markdown tables, looping into context-window overflow, or outright refusing / asking the user to narrow scope due to sheer scale |

**Objective Boundaries & Limitations**: (1) **Live external search engine dependence (Bing API)** without an offline frozen corpus snapshot (contrast sibling note [BrowseComp-Plus](./browsecomp-plus.md)), exposing longitudinal reproducibility to link rot and search-ranking drift; (2) **rigid single-table primary-key schema**, bound to predefined `unique_columns` and single-table output rather than relational multi-table or unstructured deliverables; (3) despite per-task calibration reaching 97.8%–98.3% human agreement, primary-key entity mapping and high-variance column checks still require external Judge API calls.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Open an Anti-Saturation Axis via "Breadth × Objective Atomicity" Instead of Competing Solely on Deep-Reasoning Complexity

- **Paper Anchor**: As vertical multi-hop reasoning tasks (DeepSearch) are rapidly climbed by reasoning models (o3, R1) while open-ended reports (DeepResearch) sink into subjective rubric ambiguity, WideSearch widens single tasks to **1,000–2,000+ objectively verifiable atomic cells** (peaking >5,000), compressing top Multi-Agent whole-table success to **≤ 5.1%** with only 200 tasks while retaining smooth progress gradients in Row F1 (38%) and Item F1 (62%).
- **Actionable Practice**: When building anti-saturation benchmarks for enterprise search, full-repo code auditing, database/BI reporting, bibliometrics, or financial compliance, apply the **"Wide-Schema Task Formula"**:
  1. Choose real entity sets requiring exhaustive multi-source discovery ($n \in [15, 500]$) paired with orthogonal attributes ($m \in [4, 10]$);
  2. Specify unambiguous scope boundaries (temporal cutoffs, inclusion predicates, `"NA"` missing-value rules) and primary-key examples right in the prompt;
  3. Co-author structured `evaluation` manifests (`unique_columns` + per-column preprocessing and verification rules) so every task is born with an automated objective acceptance contract.
- **Scope & Pitfalls**: More cells is not always better—Table 1 shows ultra-wide tables (>5,000 cells) trigger output-token truncation or outright refusals, and zero-tolerance scoring magnifies tiny live-web noise. Keep the core benchmark sweet spot at **100–2,000 cells** (83% of WideSearch) and isolate >5,000-cell items as a dedicated stress-test tier.

### 5.2 Replicate the Four-Layer Anti-Padding Funnel: "Any-1-Pass Closed-Book Kill + Human Time/Page Dual Floors"

- **Paper Anchor**: WideSearch enforces unforgiving quantitative admission gates during construction: Stage 3 immediately discards any task solved completely by **any single tool-free closed-book frontier LLM**; Stage 4 instruments annotator runtime and unique page views, pruning any task under **<10 minutes or <10 unique pages**—driving real benchmark effort to an average of 2.33 hours and 44.10 pages.
- **Actionable Practice**: For any benchmark targeting external retrieval, tool use, or long-horizon planning, embed **process-effort telemetry directly into the annotation UI** (never estimate difficulty retrospectively by intuition) and enforce three hard admission gates:
  1. **Tool-Free Closed-Book Probe (Any-1-Pass Kill)**: Test candidates blindly across 3–5 cross-family frontier LLMs; discard on any complete pass;
  2. **Minimum Source-Breadth Gate**: Log distinct URLs / documents / code files inspected and active work minutes, pruning pseudo-broad items below domain floors (e.g., $\ge 10$ distinct sources);
  3. **Temporal-Invariance Pinning**: Lock exact historical windows in every query involving annual metrics, prices, or deadlines (e.g., "QS 2025," "tours 2010–2025/05/01") rather than using "current/latest," which decays within months.
- **Scope & Pitfalls**: Even historically pinned live-web tasks suffer from site redesigns or 404 removals (e.g., universities taking down 2025 fee pages). Budget and copyright permitting, **archive HTML/PDF snapshots of the ~44 consulted source pages during Stage 2 expert annotation** (mirroring [BrowseComp-Plus](./browsecomp-plus.md)'s fixed-corpus philosophy) to ship dual "live web + offline reproducible mirror" editions!

### 5.3 Promote "Stage 5 Per-Task Judge–Human ≥95% Agreement" Into an Upstream Task-Finalization Quality Valve

- **Paper Anchor**: Rather than patching grading scripts after dataset release, WideSearch runs live commercial agents during Stage 5 and checks auto-eval vs. human cell agreement **on every individual task**, kicking any item scoring **<95%** back to revise prompt wording, reference tables, or column criteria.
- **Actionable Practice**: Formalize **"Build–Eval Co-Refinement"** inside automated benchmark construction pipelines: run 1–2 strong real models on every newly drafted task to generate messy realistic outputs (aliases, formatting quirks, edge values), score them with the automated judge, and audit against human checks. High disagreement immediately signals whether the **prompt omitted unit/currency/date conventions, gold tables missed valid aliases, or primary keys were non-unique**, eliminating grading ambiguity before database admission.
- **Scope & Pitfalls**: Stage 5 dry runs must draw diverse outputs across strong and mid-tier models—never calibrate exclusively on empty outputs from a single weak model (all-zero matches fabricate 100% illusory agreement).

### 5.4 Ban Single-Annotator Authoring for High-Recall Gold Tables; Mandate "Multi-Human Independent Search + Outer-Join Diff Arbitration"

- **Paper Anchor**: WideSearch's 20-task solo-human study sounds a stark warning: even with unlimited time and AI assistance, a single human expert reaches only **20.0%** whole-table SR (82.4% Item F1). The paper explicitly credits **multiple annotators conducting multi-round independent searches and cross-verification** for achieving near-100% gold-table completeness.
- **Actionable Practice**: When producing exhaustive enumeration ground truth (full entity tables, repository-wide bug inventories, complete literature evidence matrices), reject the budget shortcut of "1 annotator writes + 1 reviewer skims" (skimming almost never catches missing entities!). Enforce **double-blind independent collection → automated primary-key Outer Join diff alignment → human arbitration of unique rows and conflicting cells**, optionally injecting high-recall candidates from a strong Multi-Agent run as a "third eye" to catch omissions (always verifying against authoritative source URLs).
- **Scope & Pitfalls**: Never merge unverified agent outputs directly into gold tables; require clickable source-page excerpts for every added row so agent misattributions (e.g., putting University of Houston's GPA into Harvard's row) never contaminate ground truth.

### 5.5 Architectural Roadmap for Broad-Search Multi-Agent & Auto-Research Systems

- **Paper Anchor**: Brute-force sampling $N=128$ runs of a single Kimi K2 agent still falls short of 20% whole-table SR, whereas adding a minimal 4-thread `create_sub_agents` tool improves performance across every model; error autopsies pinpoint four root defects (missing decomposition, no failure reflection, source misattribution, empty-search hallucination).
- **Actionable Practice**: When building large-scale data-collection agents for Auto-Research or automated dataset synthesis, do not rely on a single long-trajectory agent—architect a **three-role closed loop**: (1) **Planner + Coverage Tracker** (enumerating the full entity set first and tracking an entity × attribute completion checklist so no column is forgotten); (2) **Parallel Worker Sub-Agents** (equipped with automatic empty-result query rewriting and hard "no evidence → output `NA`" constraints); and (3) **Independent Verifier Agent** (verifying every cell's value against the actual domain/entity identity of its cited source page to catch mismatches like `cive.uh.edu` attributed to Harvard).
- **Scope & Pitfalls**: Parallel sub-agents multiply search/browse calls by 2–4× (e.g., Doubao-1.6-Thinking averages 52.34 searches/task); pair delegation with URL deduplication caches and concurrency budgets to prevent runaway live search API costs and latency.

---

## References & Provenance

- Source collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 3, WideSearch)
- Full paper (arXiv 2025): [WideSearch: Benchmarking Agentic Broad Info-Seeking (arXiv:2508.07999)](https://arxiv.org/abs/2508.07999)
- Project page & official dataset: [WideSearch Project Page](https://widesearch-seed.github.io/) · [HuggingFace ByteDance-Seed/WideSearch](https://huggingface.co/datasets/ByteDance-Seed/WideSearch)
- Official codebase & evaluation repo: [ByteDance-Seed/WideSearch](https://github.com/ByteDance-Seed/WideSearch) (including `src/agent/multi_agent_tools.py`, `src/evaluation/evaluation.py`, `src/evaluation/metric_utils.py`)
- Verification scope: Complete verification of the arXiv HTML full text (§1–§7, Tables 1–5, and Sections 8–13 covering all disaggregated experimental tables and 4 failure case studies), official repository source code (multi-agent and core evaluation scripts), and live HuggingFace dataset entries (`ws_en_001` and `ws_en_006` schemas and evaluation configs).
