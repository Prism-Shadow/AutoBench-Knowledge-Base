---
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors: António Loison, Quentin Macé, Antoine Edy, Victor Xing, Tom Balough, Gabriel Moreira, Bo Liu, Manuel Faysse, Céline Hudelot, Gautier Viaud (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
tags:
- Task Authenticity & Anti-Leakage
- Judge Calibration & Alignment
- Statistical Robustness & Anti-Drift
category: 12-knowledge-retrieval-benchmark
one_liner: End-to-end multimodal RAG evaluation introducing 6-LLM closed-book stratification, two-tier judge stability tests, and Gwet's AC2 auditing.
links:
  paper: https://aclanthology.org/2026.acl-long.755/
  code: https://github.com/illuin-tech/vidore-benchmark
  blog: https://huggingface.co/blog/QuentinJG/introducing-vidore-v3
  dataset: https://huggingface.co/collections/vidore/vidore-benchmark-v3
---

# ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios

**English** | [中文](./vidore-v3.zh.md)

> **Executive Summary**: **ViDoRe V3** (ACL 2026 Long Papers, Illuin Technology × NVIDIA × CentraleSupélec) is an end-to-end multimodal RAG benchmark over visually rich enterprise documents (10 domains, 26,000 pages, 3,099 human-annotated queries across 6 languages; 8 public + 2 private hold-out domains). From an evaluation and judging (Judge) standpoint, it serves as a textbook blueprint for modern multimodal RAG methodology, systematically solving five long-neglected grading and statistical traps: (1) **blocking parametric-memory ranking distortion** via a cross-family **6-LLM closed-book no-context panel** partitioning the dataset into `Easy` (48.6%, solved by any closed-book model) and `Hard` (51.4%, missed by all six), empirically proving that without stratification `GPT-5.2` leverages memorization to overtake `Gemini 3 Pro` globally despite trailing on true Hard RAG items; (2) **two-tier LLM-as-a-Judge stability stress testing**—5 repeated judge passes on fixed outputs ($\sigma = 0.22\%$, Krippendorff's $\alpha = 0.91$) plus 5 full end-to-end generation+judging runs on the two hardest EN/FR domains ($\sigma = 0.94\%$, $\alpha = 0.80$), rigorously quantifying signal-to-noise ratio; (3) **defeating the agreement paradox on skewed pre-filtered pools**—confronting prevalence skew caused by high-recall VLM pre-filtering, diagnosing Krippendorff's $\alpha$'s paradoxical collapse (0.469), and co-reporting prevalence-robust **Gwet's AC2 (0.760)**; (4) **four-pillar validation for subjective visual grounding** ("zone merging + multi-annotator Best-Match F1 + human ceiling + high-agreement subset cross-check"), isolating the real chasm between frontier VLMs (0.065–0.089) and human performance (0.602) from annotation noise; and (5) **a pipeline-agnostic DAG harness** plus de-confounded regression diagnostics (additive residual tests and stratified OLS cross-page decay slopes).

---

## 1. Positioning & Three-Plane Decoupled Multimodal RAG Evaluation Framework

Existing visual document and multimodal RAG benchmarks commonly fragment the stack: single-page VQA (DocVQA, InfographicVQA) skips retrieval; retrieval-only suites (ViDoRe V1/V2, Jina-VDR) omit downstream generation and grounding; and many end-to-end RAG leaderboards collapse final accuracy into one aggregate number—failing to strip out pretraining memorization ("blind guessing") or quantify fine-grained intra-page evidence attribution.

Across **10 enterprise corpora (26,000 pages in PDF/Image/Markdown) × 3,099 queries (7 types × 3 formats, 6 Western European languages)**, ViDoRe V3 strictly decouples end-to-end RAG into three independent yet interconnected evaluation planes—**Retrieval**, **Final Answer Generation**, and **Visual Bounding-Box Grounding**—standardized across the dual `vidore-benchmark` + MTEB ecosystem:

```text
                       ┌──────────────────────────────────────────────────────────┐
                       │  ViDoRe V3: 8 Public Domains (2,419q) + 2 Private (680q) │
                       │  3 Modalities (PDF / Page Image / Text) × 6 Query Langs  │
                       └────────────────────────────┬─────────────────────────────┘
                                                    │
          ┌─────────────────────────────────────────┼─────────────────────────────────────────┐
          ▼                                         ▼                                         ▼
[Plane 1: Multi-Stage / Hybrid Retrieval] [Plane 2: End-to-End Answer Gen.]    [Plane 3: Intra-Page Visual Grounding]
 • Metric: NDCG@10 (3-tier rel. 0/1/2)    • 6-LLM closed-book no-context split: • Inline XML <bboxes image="N">
   + F1@10 for unordered hybrid unions      Easy (48.6%) vs. Hard (51.4%)         (≤5 boxes/page, merge adjacent units)
 • Dual submission: MTEB single-model +   • Judge: GPT-5.2 (medium reasoning)   • Metric: Zone-based Best-Match F1
   vidore-benchmark complex pipeline DAG    3-tier verdict → binary pass@1        (pixel zone union, best across 1–3 humans)
   (description.json + latency/cost)      • Two-tier 5× stability stress test:  • Dual-anchor validation: Human pairwise
 • Fine-grained attribution: additive       Fixed-output judge σ=0.22% (α=0.91)   ceiling (F1=0.602, IoU=0.497) +
   residuals + stratified OLS page decay    End-to-end rerun σ=0.94% (α=0.80)     high-agreement subset check (IoU ≥ 0.7)
```

---

## 2. Core Grading & Calibration Mechanisms Across the Three Planes (Judge Core Breakdown)

### 2.1 Plane 1: Graded-Relevance Retrieval, Unordered Hybrid Unions & Complex Pipeline DAGs

1. **Three-Level Ordinal Relevance & Macro-Averaging (Table 23)**: Every candidate page is human-annotated by multiple annotators plus reviewers on a three-tier ordinal scale: `2 = Fully Relevant` (page alone suffices to answer completely), `1 = Critically Relevant` (contains essential facts that must be combined with other pages), and `0 = Not Relevant`. Following MTEB conventions, **10-domain macro-averaged NDCG@10** serves as the primary ranking metric, reported alongside cross-lingual full scores (Table 1), EN monolingual (Table 9), and FR monolingual (Table 10).
2. **Metric Adaptation for Unordered Hybrid Unions (Table 11)**: When evaluating the deduplicated union of visual top-5 $\cup$ text top-5 (averaging 7.35 unique pages), no single unified ranking score orders the cross-modal union—forcing NDCG would introduce arbitrary tie-breaking bias. The authors astutely switch to the **set-based unordered metric F1@10** (via `pytrec_eval`), fairly measuring net recall/precision gains of hybrid fusion over pure visual and pure text retrieval.
3. **Complex Pipeline DAGs & Resource/Latency Metadata (`vidore-benchmark`)**: Complementing MTEB's single-model leaderboard, the official repository supports arbitrary multi-stage systems (OCR → chunking → multi-stage retrieval+reranking → hybrid fusion → MCP/agentic retrieval). Pipelines subclass `BasePipeline` implementing `index()` and `search()`, submit a `description.json` DAG specifying module nodes and edges, and optionally return `_infos` (`estimated_cost_usd`, `num_gpus`, `total_time_ms`, indexing/search latencies)—formally bringing the **accuracy–latency–cost Pareto frontier** into evaluation.

### 2.2 Plane 2: Anti-Memorization 6-LLM Closed-Book Stratification + Two-Tier GPT-5.2 Judge Stability Tests (§4.2 & Appendix I)

The most insidious "cheat" in end-to-end RAG benchmarks is not peeking at labels, but **LLMs answering general-knowledge items purely from pretraining parametric memory with zero retrieval**. ViDoRe V3 builds a tight de-confounding and stability-verification protocol:

1. **Cross-Family 6-LLM Closed-Book Stratification Probe (Table 22)**: Prior to RAG evaluation, all public queries are sent with **no document context** to a **6-model closed-book panel** spanning 3 model families and multiple size tiers (Figure 23 prompt instructs models to reply `'I don't know'` if uncertain) and graded by the same judge. **If any 1 of the 6 models answers correctly closed-book, the query is tagged `Easy`; only queries missed by all 6 models are tagged `Hard`**:

| Closed-Book Probe Model | C.S. | Fin-EN | Phar. | H.R. | Ind. | Phys-FR | Ener-FR | Fin-FR | **Total (%)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GPT-5-nano | 74.4 | 7.4 | 30.5 | 12.9 | 15.6 | 74.2 | 14.0 | 9.1 | 29.8 |
| GPT-5-mini | 79.1 | 13.3 | 37.4 | 17.6 | 20.5 | 80.1 | 13.6 | 13.1 | 34.3 |
| GPT-5 | 76.3 | 25.2 | 50.8 | 29.9 | 32.2 | 80.5 | 26.0 | 22.2 | 42.9 |
| Qwen3-VL-30B-A3B | 60.9 | 3.9 | 19.2 | 6.3 | 9.9 | 60.9 | 6.8 | 4.4 | 21.5 |
| Gemini 2.5 Flash | 66.1 | 8.7 | 30.8 | 13.5 | 15.9 | 63.6 | 14.9 | 13.1 | 28.3 |
| Gemini 2.5 Pro | 70.2 | 16.8 | 29.4 | 15.4 | 23.7 | 63.9 | 20.5 | 20.0 | 32.9 |
| **Easy Share (Any Model Correct)** | **86.5** | **31.7** | **57.1** | **36.5** | **38.9** | **86.4** | **32.5** | **30.0** | **48.6** |

The table lays bare how dangerous unstratified RAG scoring is: nearly half the benchmark (48.6%) is solvable closed-book by at least one model, and textbook/lecture domains (C.S. 86.5%, Physics 86.4%) approach 90% parametric solvability!

2. **Three-Tier Verdict Rubric & Binary Pass@1 Aggregation (Figure 24)**: **GPT-5.2 (medium reasoning effort)** compares each prediction against the gold answer and outputs structured JSON (`explanation` + `judgment`) across three tiers:
   - `Correct`: Covers all essential information from the gold answer (permitting omission of minor non-essential details or inclusion of small amounts of non-contradictory extra info);
   - `Partially Correct`: Captures some key points but has significant omissions or excessive unsolicited noise;
   - `Incorrect`: Fundamentally wrong, contradicts ground truth, or completely misses core information.
   Headline scores report strict binary Pass@1 (crediting `Correct` only).
3. **Two-Tier Independent 5-Run Variance Stress Tests (Appendix I)**: Rejecting single-run LLM-as-a-Judge complacency, the paper executes two levels of 5× independent repeats:
   - **Tier 1 (Judge-Only Consistency)**: Holding Gemini 3 Pro's generated outputs fixed and running GPT-5.2 judge 5 times yields mean **72.09%**, standard deviation **$\sigma = 0.22\%$**, and internal agreement **Krippendorff's $\alpha = 0.91$**, proving minimal judge jitter;
   - **Tier 2 (End-to-End Generation + Judging Stability)**: Selecting the two hardest EN/FR domains (`Industrial Maintenance` and `Finance-FR`) and rerunning the entire "generation + judging" pipeline 5 times yields mean **65.74%**, total **$\sigma = 0.94\%$**, and **Krippendorff's $\alpha = 0.80$**, confirming strong signal-to-noise ratio even with generation stochasticity folded in.

### 2.3 Plane 3: Intra-Page Visual Bounding-Box Grounding & Four-Pillar Subjective Validation (§4.3 & Appendices H/J)

1. **Inline XML Coordinate Contract (Figure 27)**: Given the same candidate page images as human annotators, models insert `<bboxes image="N">[[x_min, y_min, x_max, y_max], ...]</bboxes>` (0-indexed page IDs) immediately after each claim, capped at 5 boxes per page with adjacent logical units merged into contiguous boxes.
2. **Zone Merging + Multi-Annotator Best-Match F1**: Because human experts naturally differ in box granularity (tightly framing a single table cell/line vs. framing an entire paragraph/table), the authors reject brittle one-to-one Hungarian box matching. Instead, all boxes drawn by an annotator on a page are unioned into a single pixel **zone**, pixel-level **Dice F1 and IoU** are computed between the predicted zone and each annotator's zone (1–3 annotators), and the **maximum F1 (Best-Match)** is taken so valid granularity choices matching any expert are never falsely penalized.
3. **Human Ceiling Anchor + High-Agreement Subset Cross-Check (Tables 20–21)**:
   - Computing pairwise inter-annotator agreement across multi-annotated items establishes a human ceiling of **IoU = 0.497, F1 = 0.602** across all 10 domains (ranging from Physics 0.540 to Pharma 0.720);
   - To preempt claims that low model scores stem merely from noisy human boxes, models are re-evaluated strictly on the **high-agreement subset (mean pairwise human IoU $\ge 0.7$)**, cleanly separating true grounding deficits from label subjectivity.

### 2.4 Statistical Rigor in Quality Control & Ground-Truth Auditing (Appendix D & §3.3)

1. **Defeating the Prevalence-Skew Paradox with Gwet's AC2 (Table 7)**: Because candidate pages pass through a high-recall VLM pre-filter (`Qwen2.5-VL-32B`, 98% Recall) prior to human review, positives are heavily concentrated in the human review queue. Under severe prevalence skew, chance-corrected **Krippendorff's $\alpha$ (ordinal)** suffers the classic "high raw agreement, paradoxically low Kappa/Alpha" collapse (**$\alpha = 0.469$** overall). The authors therefore co-report prevalence-robust **Gwet's AC2 = 0.760** and publish per-domain breakdowns across all 10 corpora—immediately showing 9 domains sit solidly at **0.714–0.809** (e.g., C.S. 0.809, Finance-EN 0.798, Nuclear 0.794), while isolating **Physics-FR as a clear low-agreement outlier (AC2 = 0.334, $\alpha$ = 0.213)** for full user transparency.
2. **Independent Faithfulness Audit of the VLM Answer Aggregator (§3.3)**: After using `Qwen2.5-VL-32B` to synthesize multi-annotator answers, the authors verify faithfulness via cross-family judge `GPT-5.2`, confirming **86.3%** exact informational equivalence to at least one human annotator and manually auditing the remaining 13.7% divergent items (finding most divergences legitimately fuse complementary facts or correct a verifiable human typo).

---

## 3. Comprehensive Experimental Results & Judge Diagnostic Findings

### 3.1 Retrieval & Reranking Leaderboard Summary (Tables 1–2 & 11)

| Pipeline Class | Model / Configuration | 10-Domain Macro NDCG@10 | Key Domain Highlights & Diagnostic Takeaways |
| :--- | :--- | :---: | :--- |
| Text Single-Stage | BM25S | 20.3 | Severe cross-lingual lexical collapse (EN monolingual 53.0 → cross-lingual 20.3) |
| Text Single-Stage | Qwen3-Embedding-8B (single-vector 8B) | 51.0 | Strongest pure-text single-stage, yet outperformed by 1B visual multi-vector |
| Text Single-Stage | Jina-v4 (textual, 3B) | 50.4 | Visual counterpart of same model (57.6) leads by +7.2 |
| Visual Single-Stage | **ColEmbed-3B-v2 (multi-vector 3B)** | **59.8** | Top single-stage overall (CS 77.1, Telecom 69.7, Fin-EN 64.2) |
| Visual Single-Stage | Jina-v4 (visual, 3B) / ColNomic-7B | 57.6 / 57.4 | Multi-vector far ahead of single-vector visual Nomic-7B (49.0) |
| **Text + Rerank** | **Jina-v4 (textual) + `zerank-2`** | **63.6 (+13.2)** | **Overtakes entire leaderboard** (Fin-EN 48.4→69.2, CS 64.3→82.1) |
| Visual + Rerank | Jina-v4 (visual) + `jina-reranker-m0` | 57.8 (+0.2) | Regresses on 4 domains (Fin-FR -6.3, HR -3.5, Ener -2.3, Fin-EN -0.1) |
| Hybrid Union (F1@10) | Jina-v4 Top-5 visual $\cup$ Top-5 text | **30.2 (F1@10)** | Mean 7.35 unique pages; beats pure visual (27.8) & pure text (25.0) across nearly all domains |

### 3.2 End-to-End Answer Generation & Empirical Easy/Hard Ranking Reversal (Table 3)

| Retrieval Pipeline | Context Modality | Generator | Avg. **Hard** (%) | Avg. **Easy** (%) | Avg. **Global** (%) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| Oracle (Gold Pages) | Text | Gemini 3 Pro | 62.3 | 79.3 | 70.6 |
| Oracle (Gold Pages) | **Image** | Gemini 3 Pro | **64.7** | **79.7** | **72.6** |
| Oracle (Gold Pages) | Hybrid | Gemini 3 Pro | 63.4 | 77.5 | 70.7 |
| Jina-v4 text + `zerank-2` | Text | Gemini 3 Pro | 52.1 | 75.5 | 64.9 |
| **Hybrid (Text Top-5 + Visual Top-5)** | **Hybrid** | Gemini 3 Pro | **54.7** | 76.6 | 65.7 |
| ColEmbed-3B-v2 | Text | Gemini 3 Pro | 51.7 | 73.0 | 62.7 |
| ColEmbed-3B-v2 | Text | Kimi K2 | 44.6 | 74.3 | 60.7 |
| ColEmbed-3B-v2 | Image | **Gemini 3 Pro** | **54.5** | 74.1 | 64.5 |
| ColEmbed-3B-v2 | Image | Gemini 3 Flash | 50.3 | 74.4 | 63.3 |
| ColEmbed-3B-v2 | Image | **GPT-5.2** | **54.1** | **78.1** | **66.7** |
| ColEmbed-3B-v2 | Image | Qwen3-VL-235B | 51.0 | 74.1 | 63.0 |

**Table 3 uncovers three sharp evaluation findings**:
1. **Unstratified Aggregation Causes Leaderboard Reversal**: Under identical `ColEmbed-3B-v2` image retrieval, looking only at `Avg. Global` suggests **GPT-5.2 (66.7%) beats Gemini 3 Pro (64.5%) by +2.2pp**. Slicing by closed-book difficulty immediately exposes the illusion: GPT-5.2's entire edge comes from closed-book-solvable `Easy` queries (78.1% vs. 74.1%, +4.0pp), whereas on the **`Hard` subset genuinely testing external document reading and synthesis, Gemini 3 Pro (54.5%) actually edges ahead of GPT-5.2 (54.1%)!** Similarly, text-only Kimi K2 edges out Gemini 3 Pro on Easy (74.3% vs. 73.0%) yet drops sharply to 44.6% on Hard (-7.1pp).
2. **Net Gains from Image & Hybrid Contexts**: Holding Gemini 3 Pro constant, image context beats text by +2.4pp (Oracle: 64.7% vs. 62.3%) to +2.8pp (ColEmbed: 54.5% vs. 51.7%) on Hard; hybrid retrieval posts the best non-Oracle Hard score at 54.7%, yet still sits **10.0 percentage points** shy of the image Oracle (64.7%).
3. **Even with Perfect Oracle Pages, Hard Trails Easy by 15pp (64.7% vs. 79.7%)**, highlighting that frontier VLMs remain brittle at multi-page cross-evidence reasoning.

### 3.3 De-Confounded Diagnostics & Visual Grounding Failure Modes (Tables 4, 13, 15, 20–21, Appendix J)

1. **Certifying Independent Bottlenecks After Removing Confounders**:
   - **Modality vs. Query-Type Additive Residuals (Figures 13–14)**: Even though tables co-occur heavily with numerical queries and images with open-ended queries, fitting an interaction-free additive model yields residuals mostly $< 5\text{pp}$, verifying that mixed-modality page difficulty (Mixed 45.1 vs. Text 59.3) is an independent bottleneck rather than a byproduct of open-ended query difficulty;
   - **Stratified OLS Cross-Page Decay (Table 13)**: Controlling for query type, each additional relevant page erodes NDCG@10 uniformly at **$a \approx -0.024/\text{page}$** across 5 of 7 types (only Open-ended -0.0129 and Enumerative -0.0172 have flatter slopes coupled with much lower intercepts), driving overall scores from **76.4** (1 page) down to **39.0** (20+ pages).
2. **Visual Grounding Chasm & Failure Mechanics (Tables 4 & 21, Appendix J)**:

| Metric / Page-Alignment Dimension | Human Ceiling | Qwen3-VL-30B-A3B | Gemini 3 Pro | Primary Failure Diagnosis |
| :--- | :---: | :---: | :---: | :--- |
| Full-Set Zone Best-Match **F1** | **0.602** (IoU 0.497) | **0.089** | **0.065** | 7–9× performance chasm vs. human ceiling |
| High-Agreement Subset (Human IoU $\ge 0.7$) **F1 / IoU** | $\ge 0.7$ IoU | **0.311 / 0.262** | **0.208 / 0.155** | Massive gap persists even after removing label subjectivity |
| Page Alignment: Both Annotated / Neither Annotated | — | 17% / 46% | 16% / 49% | Less than 1/5 of pages achieve matched grounding hits |
| Page Disagreement: Model-Only / **Human-Only (Missed)** | — | 10% / **26%** | 7% / **27%** | **Page-level recall miss is the #1 fatal bottleneck** |

Qualitative case studies in Appendix J (Figures 16–17) expose contrasting failure signatures across the two frontier VLMs:
- **Gemini 3 Pro's "Off-by-One Page Index + Overly Tight Micro-Boxes"**: Frequently emits **off-by-one page IDs**—its pixel coordinates align accurately with target evidence on an adjacent page, yet its `image="N"` tag points to the wrong page! It also draws ultra-narrow boxes hugging single cells or text lines, yielding poor zone overlap against human paragraph/table annotations;
- **Qwen3-VL-30B-A3B's "Coarse Paragraph Boxes + Missed Charts/Wrong Tables"**: Draws broader paragraph-level regions closer to human granularity (explaining its slightly higher Zone F1), yet still routinely misses key charts or selects wrong tables on dense multi-element pages.

---

## 4. Objective Limitations & Evaluation Boundaries

1. **Information Loss Collapsing Three-Tier Verdicts to Binary Pass@1**: Although the GPT-5.2 Judge outputs `Correct / Partially Correct / Incorrect` (Figure 24), Table 3 reports strict binary `Correct` only, discarding partial-credit diagnostic granularity on complex open-ended and enumerative tasks.
2. **Same-Family Judge / Generator Self-Preference Risk**: GPT-5.2 (medium reasoning) serves both as the evaluation judge and as one of the evaluated generators in Table 3 (`ColEmbed-3B-v2 + Image + GPT-5.2`). While the paper performs 5× repeat stability stress tests and focuses cross-pipeline comparisons on Gemini 3 Pro, it omits a cross-family judge ablation (e.g., Claude or human spot-check) testing whether GPT-5.2 exhibits self-preference bias when judging itself.
3. **Physics Corpus Annotation-Agreement Weakness**: Table 7 flags `Gwet's AC2 = 0.334` ($\alpha = 0.213$) on French Physics Lectures—far below the 0.714–0.809 range of the other 9 domains—and Table 22 shows 86.4% of Physics queries are closed-book Easy. Strict RAG ablations on ViDoRe V3 should treat Physics and CS results cautiously and emphasize the Hard split.

---

## Takeaways for Evaluation & Auditing (Judge)

### 5.1 Mandate "Cross-Family Multi-Model Closed-Book Stratification" to Block Parametric-Memory Ranking Distortion

- **Paper Anchor**: ViDoRe V3 probes the entire benchmark with 6 cross-family closed-book models (no context), splitting 48.6% `Easy` vs. 51.4% `Hard` and exposing a textbook **leaderboard reversal**—GPT-5.2 beats Gemini 3 Pro by +2.2pp globally purely via Easy items (78.1% vs. 74.1%) while trailing on true RAG Hard items (54.1% vs. 54.5%).
- **Actionable Practice**: Whenever auditing or certifying a knowledge-retrieval, web-search (cf. sibling notes [WideSearch](./widesearch.md) Stage 3 closed-book filtering and [BrowseComp-Plus](./browsecomp-plus.md)), or tool-use benchmark, enforce **Closed-Book Memorization Auditing** as a mandatory step:
  1. Assemble 3–6 closed-book probes spanning distinct model families (OpenAI, Gemini, Claude, frontier open weights) and parameter scales;
  2. On static public benchmarks, **do not crudely delete Easy items** (preserving full-set comparability), but require leaderboards to co-report `Avg. Hard` (all closed-book models fail) alongside `Avg. Easy`, designating **`Hard` as the primary headline metric for net RAG/tool value**;
  3. Publish per-domain Easy shares (mirroring Table 22's exposure of 86% Easy textbooks vs. 30% Easy financial filings) as a dataset anti-memorization health score.
- **Scope & Pitfalls**: Closed-book stratification drifts as newer foundation models ingest more recent documents (2024 filings that are Hard today may become Easy next year). Judges must version-pin and disclose exact closed-book panel model IDs and evaluation dates, re-running stratification across major model generations.

### 5.2 Certify LLM-as-a-Judge Reliability via "Two-Tier Repeat-Variance Stress Testing (Fixed Output + Hardest End-to-End Subset)"

- **Paper Anchor**: Appendix I refuses to take GPT-5.2's reliability on faith, running two levels of 5× repeats: (1) judge-only repeats on fixed outputs yield $\sigma = 0.22\%$, $\alpha = 0.91$; (2) full end-to-end generation+judging repeats on the two hardest EN/FR domains yield $\sigma = 0.94\%$, $\alpha = 0.80$.
- **Actionable Practice**: Before deploying any LLM-as-a-Judge pipeline, mandate a **Two-Tier Variance & Signal-to-Noise (SNR) Certification Report**:
  1. **Level-1 (Judge-Only Stability)**: Re-judge a fixed set of candidate outputs independently $K \ge 5$ times, requiring cross-run $\sigma_{\text{judge}} < 0.5\%$ and item-level $\alpha \ge 0.85$;
  2. **Level-2 (End-to-End Stress Stability)**: Select the hardest 10%–20% slice of the benchmark and rerun "model inference + judging" end-to-end $K \ge 5$ times to quantify total $\sigma_{\text{e2e}}$;
  3. **Minimum Detectable Effect (MDE) Gate**: Derive confidence bands from $\sigma_{\text{e2e}}$ and prohibit claiming statistically significant wins whenever model margins fall below $2\sigma_{\text{e2e}}$ (e.g., ViDoRe V3's $\sigma_{\text{e2e}} \approx 0.94\%$ reminds readers that 54.5% vs. 54.1% on Hard lies well inside noise).
- **Scope & Pitfalls**: High repeat stability (low variance) certifies **consistency**, not **unbiasedness**! Always combine repeat-variance tests with **cross-family judge agreement checks** (mitigating GPT-5.2-judging-GPT-5.2 self-preference) and human expert calibration to control both variance and bias.

### 5.3 On Pre-Filtered Skewed Quality-Control Pools, Never Report Krippendorff's $\alpha$ / Cohen's $\kappa$ Alone—Always Co-Report Gwet's AC2

- **Paper Anchor**: Appendix D and Table 7 showcase a classic statistical trap: after high-recall VLM pre-filtering concentrates positives in the human review queue, Krippendorff's $\alpha$ collapses paradoxically to 0.469, while prevalence-robust **Gwet's AC2** reads 0.760—and per-domain decomposition immediately isolates 9 healthy domains (0.71–0.81) from one troubled domain (Physics 0.334).
- **Actionable Practice**: Whenever human annotation or LLM–human auditing operates on pre-filtered/high-recall candidate queues (top-K retrieval pooling, safety false-positive review, hard-failure audits), mandate two rules in Judge protocols:
  1. **Ban using Cohen's $\kappa$ or Krippendorff's $\alpha$ as the sole agreement gate**; always report **Gwet's AC1/AC2** (AC2 for ordinal scales, AC1 for binary/nominal) alongside raw observed agreement;
  2. **Require per-domain / per-type agreement breakdowns** so healthy global averages (0.760) cannot mask single high-noise slices (like Physics at 0.334).
- **Scope & Pitfalls**: If even Gwet's AC2 drops below 0.40 on a subdomain (like Physics 0.334), never hide behind "the prevalence paradox"—flag it explicitly as a **high-ambiguity risk slice**, either escalating to multi-annotator arbitration or attaching a confidence warning / down-weighting on primary leaderboards.

### 5.4 Evaluate Subjective Evidence Grounding with the Four-Piece Kit: "Zone Union + Multi-Annotator Best-Match + Human Ceiling + High-Agreement Cross-Check"

- **Paper Anchor**: Faced with inherent box-granularity variance (human pairwise IoU = 0.497, F1 = 0.602), ViDoRe V3 converts a fuzzy task into ironclad measurement via four components: (1) merging same-page boxes into pixel zones to eliminate box-count sensitivity; (2) Best-Match F1 against 1–3 annotators; (3) publishing human agreement as ceiling; and (4) cross-checking on the human pairwise IoU $\ge 0.7$ subset (where models still languish at 0.208–0.311).
- **Actionable Practice**: Apply this exact four-piece specification to any **multi-granularity evidence grounding task** (image bounding boxes, long-document evidence highlighting, defective code line ranges, video temporal segments):
  1. **Union regions/spans before overlap scoring (Zone/Span-Union Dice F1)** so merging two adjacent sentences vs. emitting two contiguous highlights incurs zero artificial penalty;
  2. **Multi-Reference Best-Match**: Preserve independent expert annotations and score $\max_{r \in \mathcal{R}} \text{F1}(\hat{Z}, Z_r)$;
  3. **Anchor to Human Pairwise Ceilings** alongside a **High-Agreement Subset ($\text{IoU}_{\text{human}} \ge 0.7$) score** and a **page/document alignment confusion matrix (Both / Neither / Model-Only / Human-Only)**—instantly exposing whether errors stem from coordinate/index drift (e.g., Gemini off-by-one page tags) or wholesale recall misses (27% of human-annotated pages untouched).
- **Scope & Pitfalls**: Best-Match protocols must cap predicted box count/area per page (e.g., $\le 5$ boxes/page) and monitor degenerate "draw full-page giant box to hack recall" exploits; while Dice F1 naturally penalizes false-positive area via precision, also log predicted-area-to-page-area ratios as an anti-gaming health metric.

### 5.5 Decouple Correlated Complexity Factors via "Additive Residual Checks + Stratified Regression" in Diagnostic Reporting

- **Paper Anchor**: Facing tight confounders (tables co-occurring with numerical queries, images with open-ended queries, complex tasks spanning more pages), the authors avoid misleading univariate bar charts and instead apply: (1) **additive main-effects residual heatmaps (Figure 14)** proving modality and query-type difficulties add independently; and (2) **query-type-stratified OLS regressions (Table 13)** proving cross-page decay holds uniformly at $-0.024/\text{page}$.
- **Actionable Practice**: Equip Judge diagnostic pipelines with two standard statistical scripts whenever tasks carry multi-dimensional correlated metadata (difficulty × type × modality × context length × language):
  1. Fit an interaction-free additive main-effects model and inspect the residual matrix to determine whether performance drops represent **independent additive penalties** or **specific interaction collapses**;
  2. Run **category-stratified slope/intercept regressions** over continuous scale variables (evidence pages, tool-call depth, table cells)—separating the intercept (intrinsic baseline reasoning barrier at minimal scale) from the slope (systemic scaling decay rate), giving R&D teams an exact diagnosis of whether to upgrade core reasoning or long-context aggregation.
- **Scope & Pitfalls**: In Table 13, per-type OLS $R^2$ ranges only from 0.057 to 0.117, meaning linear page count explains roughly 6%–12% of single-query variance while page layout and semantic difficulty drive the rest. Use regression slopes for **population-level bottleneck attribution**, never as single-item score predictors.

---

## References & Provenance

- Source collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 5, ViDoRe V3)
- Published paper (ACL 2026 Long Papers): [ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios](https://aclanthology.org/2026.acl-long.755/) (preprint: `arXiv:2601.08620`)
- Official blog & MTEB leaderboard: [Introducing ViDoRe V3 (HuggingFace Blog)](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [ViDoRe (v3) MTEB Leaderboard](https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29)
- Official datasets & pipeline repo: [HuggingFace ViDoRe V3 Collection](https://huggingface.co/collections/vidore/vidore-benchmark-v3) · [illuin-tech/vidore-benchmark](https://github.com/illuin-tech/vidore-benchmark)
- Verification scope: Cross-verified ACL 2026 camera-ready PDF (`2026.acl-long.755.pdf`), arXiv HTML full text (§1–§5, Tables 1–23, Appendices C–L covering all quality-control stats, regression parameters, stability stress tests, and judge/grounding prompts), and `illuin-tech/vidore-benchmark` pipeline evaluation interfaces.
