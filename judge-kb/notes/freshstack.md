---
title: 'FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents'
short_name: FreshStack
year: 2025
authors: Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)
tags:
- Rubric Design
- Solvability & Grader Self-Checks
- Judge Calibration & Alignment
category: 12-knowledge-retrieval-benchmark
one_liner: Decomposes complex technical RAG grading into atomic Nugget support, paired with diversity/coverage metrics, 3D rubric audits, and cutoff contamination probes.
links:
  paper: https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html
  code: https://github.com/fresh-stack/freshstack
  blog: https://fresh-stack.github.io/
  dataset: https://huggingface.co/datasets/freshstack/queries-oct-2024
---

# FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents

**English** | [中文](./freshstack.zh.md)

> **Executive Summary**: Introduced at the NeurIPS 2025 Datasets & Benchmarks Track by the University of Waterloo and Databricks, **FreshStack** is not only an automated RAG benchmark factory spanning 5 emerging technical domains (LangChain, YOLO v7/v8, Laravel 10/11, Angular 16–18, Godot4; 672 queries, 271,842 chunks), but also a textbook blueprint for **LLM Assessor design and human calibration on complex long-form queries**. Solving the breakdown of document-level graded relevance on 350–500-token code-and-traceback prompts, FreshStack decomposes reference answers into concise, objective atomic facts (**Nuggets**), reducing grading to batched $n+k$ CoT binary support verification (**Nugget-level Support**) for just **\$260–\$275** total instead of nearly **\$20,000** in human labeling. On the retrieval side, it replaces independent relevance with **`α-nDCG@10`, `Coverage@20`, and `Recall@50`** (plus built-in **`Hole@k`** in source code to monitor pool gaps), while end-to-end generation is scored by strict nugget recall **`A_strict`**. Critically, an ML domain expert audited 60 LangChain queries to quantify **Rubric quality `(Precision 90.1%, Recall 96.6%, Groundedness 96.4%)` and support-judgment precision (71.7% relevant + 11.7% partially relevant / 16.6% false positives)**. This note combines a full first-hand reading of the NeurIPS 2025 camera-ready paper with a source-code audit of `metrics.py`, `evaluation.py`, and `util.py`.

---

## 1. Research Background: Why the Cranfield Grading Paradigm Breaks Down on Complex Technical RAG

Traditional IR evaluation (BEIR, TREC DL, MS MARCO) rests on the classic Cranfield assumption that document relevance can be judged **independently document-by-document** against short single-intent queries where one passage typically holds the entire answer. In FreshStack's real developer troubleshooting regime (queries averaging 350–497 tokens with full code listings and stack traces across 2,048-token chunks from 34 GitHub repos), that paradigm collapses in three ways:

1. **Severe Ambiguity in Holistic Long-Query vs. Long-Code Grading**: A single 2,048-token repository file might supply the correct import path without covering parameter initialization, or show only a partial migration example. Asking humans or LLM Judges to assign a 0–3 holistic relevance score between a 500-token debugging thread and a 2,048-token source file yields vague criteria and poor inter-rater agreement.
2. **Classic `Recall` / `nDCG` Rewards Information Redundancy**: If solving a question requires 4 distinct facts (error root cause, replacement class, import path, constructor argument), a retriever returning 10 near-duplicate documents that all cover only the "import path" still scores sky-high on conventional `nDCG@10`, yet leaves the downstream LLM unable to assemble a complete answer.
3. **Uncontrolled Closed-Corpus Solvability & Silent Cutoff Contamination**: When queries originate from external developer communities rather than reverse-generation from passages, omitting strict in-corpus evidence closure floods the benchmark with unsolvable noise; meanwhile, once newer LLMs pass a static benchmark's publication date, closed-book memorization silently inflates scores and masks retrieval gaps.

---

## 2. Core Grading & Verification Architecture: Nugget Decomposition, Batched CoT & Dual-Stage Metrics

FreshStack integrates **"atomic fact extraction (Rubric generation) → batched document-support verification → solvability gating → diversity-aware retrieval metrics → strict RAG generation scoring"** into a single coherent pipeline:

```text
[Stack Overflow Query + Accepted Answer]
                  │
                  ▼ (GPT-4o, temp=0.1, Grading-Notes Prompt)
     [Atomic Fact List — Nuggets: n_1, ..., n_m]  (mean 3.0–3.5 per query)
                  │
                  ├──► [Judgment Pool: 4-Model Fusion × 5 Strategies (Inference + Oracle)]
                  │             │
                  │             ▼ (GPT-4o, temp=0.1, Batched CoT: single call over n+k, k≤20)
                  │    [Binary Nugget-Level Support Matrix (Yes/No)]
                  │             │
                  │             ├──► [Two-Tier Solvability Hard Gate]
                  │             │     ① Drop queries with 0 supporting docs (−11.8%)
                  │             │     ② Drop queries with ANY 0-support Nugget (−34.2%) → 672 queries
                  │             │
                  │             └──► [Retrieval Evaluation Metrics (metrics.py)]
                  │                   ├─ α-nDCG@10 (pyndeval, α=0.5 redundancy-penalized ranking)
                  │                   ├─ Coverage@20 (fraction of Nuggets covered by Top-20 union)
                  │                   ├─ Recall@50 (pytrec_eval; positive if supporting ≥1 Nugget)
                  │                   └─ Hole@k (built-in source check: unjudged fraction in Top-k)
                  │
                  └──► [End-to-End RAG Answer Grading (AutoNuggetizer)]
                        Feed Top-20 retrieved chunks → generate answer → 3-tier per-Nugget grading
                        (support / partial_support / no_support) → Strict Recall A_strict
```

### 2.1 Grading-Notes Atomic Fact Decomposition & Batched $n+k$ CoT Support Verification

1. **Why Decompose into Nuggets (Rubric Dimensionality Reduction)**: Drawing on Pyramid SCU, TREC Nugget evaluation, and Databricks' **Grading Notes** prompting pattern (Liu et al., 2024), GPT-4o (`temperature=0.1`) first decomposes each accepted answer into 3–4 short, objective, independently verifiable atomic facts. In Table 9's LangChain example (Query `78256389`), a 6-line code fix is decomposed into 5 razor-sharp criteria (signature-mismatch root cause, switch to `HuggingFaceEmbeddings`, import module path, model-name parameter, passing into `Chroma.from_documents`). This transforms subjective "holistic relevance" into an objective binary check: **does this document chunk sufficiently support this exact Nugget?**
2. **Batched $n+k$ Joint Inference for Efficiency (§3.5 & §4.2)**: Calling an LLM separately for every `(Nugget, Doc)` pair explodes cost as $n \times k$. FreshStack uses **joint Chain-of-Thought prompting** in a single GPT-4o call covering all Nuggets for a query alongside up to $k=20$ candidate chunks, collapsing call complexity to $n+k$. Footnote 8 additionally ablates sampling temperature, verifying that `temperature=0.1` and `0.7` yield identical downstream retrieval rankings.
3. **70× Cost Ledger (§4.2)**: Across all 5 domains (1,149 initial queries × ~50 candidate docs/query = 57,450 query–document pairs), total GPT-4o labeling costs just **\$260–\$275** (Nugget extraction **\$10–\$15** + support labeling **\$250–\$260**)—nearly **70× cheaper** than equivalent human annotation (50–60h nugget authoring + 950–1,000h pair review = **\$19,000–\$20,000** at \$20/h).

### 2.2 Ranking, Coverage, Diversity & Strict RAG Recall Metrics

Combining Paper Appendix B with the open-source `freshstack/retrieval/metrics.py`, four retrieval metrics and one generation metric serve complementary roles:

1. **`α-nDCG@10` (Redundancy-Penalized Diversity Ranking)**: Following Clarke et al. (2008) and implemented via `pyndeval.RelevanceEvaluator` (default $\alpha=0.5$; note `pyndeval` caps $k \le 20$). Treating each Nugget as an independent subtopic, whenever higher-ranked documents already cover a Nugget, subsequent documents covering the same Nugget incur geometric gain decay $(1-\alpha)^r$—compelling retrievers to surface **all distinct required facts** early in the Top-10.
2. **`Coverage@20` (Introduced by FreshStack for RAG Context Windows)**: Directly measures the mean fraction of a query's Nuggets covered by the union of the Top-$k$ (default $k=20$) chunks supplied to the generator:
   $$\text{Coverage}@k = \frac{1}{|Q|} \sum_{q=1}^{|Q|} \frac{\left|\bigcup_{i=1}^{k} \text{Nuggets}(d_{q_i})\right|}{|\text{Nuggets}(q)|}$$
   Indifferent to minor rank permutations inside the context window, it directly captures what share of the puzzle pieces reach the LLM.
3. **`Recall@50`**: Marks any document supporting $\ge 1$ Nugget as relevant (`nuggets_to_query_qrels`) and computes standard Top-50 recall via `pytrec_eval`, measuring first-stage retrieval ceiling.
4. **`Hole@k` (Built-In Pool-Gap Probe in `metrics.py`)**: Measures the fraction of a candidate retriever's Top-$k$ outputs **completely absent from the judged pool (`annotated_corpus`)**, flagging evaluation distortion where unjudged true positives get penalized as negatives.
5. **End-to-End RAG Metric `All Strict` ($A_{\text{strict}}$)**: Following the TREC 2024 RAG Track's AutoNuggetizer framework (Pradeep et al., 2025), Top-20 chunks are concatenated into an LLM generator, and an LLM judge assigns each Nugget one of three labels (`support` / `partial_support` / `no_support`), awarding $p_i = 1$ strictly for `support` (0 otherwise):
   $$A_{\text{strict}} = \frac{\sum_{i} p_i}{|\text{Nuggets}|}$$

---

## 3. Human Calibration Audit & Quantitative Error Anatomy (Section 5.2, Table 3)

A standout strength of FreshStack is refusing to treat GPT-4o labels as an unverified oracle: an ML domain expert (the first author) audited a random sample of **60 LangChain queries** across two quantitative calibration stages:

### 3.1 Stage 1: Three-Dimensional Audit of Automated Nuggets (Rubric Quality)

Reading the original Stack Overflow question, accepted answer, and GPT-4o Nugget list, the expert recorded three structured diagnostics per query:
- **$A$ (Hallucination check, Boolean)**: Does this Nugget fabricate claims beyond the original answer?
- **$B$ (Redundancy/triviality check, Boolean)**: Is this Nugget overly trivial or redundant with other Nuggets?
- **$C$ (Omission count, Integer)**: How many additional Nuggets are required to cover all essential facts in the answer?

These yield three formal Rubric quality scores:

$$P = \frac{|\text{Nuggets}| - \sum B}{|\text{Nuggets}|} = \mathbf{90.1\%}, \quad R = \frac{|\text{Nuggets}| - \sum B}{|\text{Nuggets}| - \sum B + C} = \mathbf{96.6\%}, \quad G = \frac{|\text{Nuggets}| - \sum A}{|\text{Nuggets}|} = \mathbf{96.4\%}$$

- **Key Failure Pattern (Tail-Position Degradation)**: GPT-4o achieves very high groundedness (only 3.6% hallucination) and recall (only 3.4% omission). Its main flaw is **9.9% redundant/minor items (Precision error)**, with a highly actionable positional bias: **nearly 50% of all Precision errors occur on the very last Nugget in the list** (the remainder on positions 1 or 2), revealing an LLM habit of padding list endings with filler facts.

### 3.2 Stage 2: Audit of Nugget–Document Support Precision

Because exhaustively auditing negatives is prohibitive, the expert sampled 1 GPT-4o-labeled positive document per query (60 Nugget–Document pairs total) and rated each across three tiers:

| Expert Audit Tier | Share | Root-Cause Analysis (Section 5.2.2) |
| :--- | :---: | :--- |
| **Relevant (Full Support)** | **71.7%** | Cleanly hits core target evidence |
| **Partially Relevant** | **11.7%** | Covers part of the Nugget; combined usable relevance = **83.4%** |
| **Non-Relevant (False Positive)** | **16.6%** | Three root causes: (1) chunk covers only a small sub-clause of a compound Nugget yet is marked `Yes`; (2) ambiguous phrasing in the Nugget itself; (3) **lexical grounding without problem-solving relevance** (document mentions the same API/keyword in an unrelated context that cannot resolve the user's bug) |

---

## 4. Key Experimental Insights: Pool Bias, Reranker Breakdown & Cutoff Contamination Probes

Beyond ranking 20+ retrieval and generation systems, FreshStack's experiments surface four critical lessons for Judge and evaluation design:

1. **Pool Composition Dictates Ceiling & Unbiasedness (Table 2)**:
   - Oracle pooling (SO Nuggets + 4-model fusion) dominates every query-only Inference pool on 4/5 domains (`Coverage@20` of `0.814–0.888`).
   - **Single-family pooling guarantees architectural bias**: In single-model Oracle Nugget comparisons, lexical **BM25 beats every neural dense model on `α-nDCG@10` across all 5/5 domains** (LangChain 0.467 vs. BGE 0.308 / E5 0.323 / Voyage 0.419), proving that dense-only pools systematically miss exact-symbol and error-code positives.
2. **Cross-Language & Strong-First-Stage Failure Boundary of Neural Rerankers (Table 4)**:
   - Reranking Top-100 with 16K-context **Voyage `rerank-2`** substantially boosts weak BM25 across all 5 domains; yet layered over strong dense models and 4-model fusion, it improves Python-centric LangChain, YOLO, and Godot4 while **regressing across the board on Laravel (PHP) and Angular (TypeScript)** (Fusion `αN@10` falling `0.426 → 0.319` and `0.385 → 0.318`; `C@20` dropping `0.748 → 0.671` and `0.719 → 0.641`). Commercial rerankers are fragile on non-Python strong first-stage distributions.
3. **Narrow Code-Specialized Models Can Lose Badly to Strong General Backbones (Appendix Table 7)**:
   - Evaluating 17 newer models shows general-backbone **Qwen3-Embedding-8B** dominating (even beating 4-model fusion on YOLO and Godot4), whereas narrow code-contrastive **`CodeRankEmbed`** places dead last across all 5 domains (`αN@10` just `0.075–0.146`).
4. **Closed-Book Cross-Generation Comparison as a "Cutoff Contamination Probe" (Table 5)**:
   - All FreshStack questions date from `2023.01–2024.06`. With **zero retrieved context (pure closed-book)**, **GPT-4.1** (cutoff `2024.06`)—and even lightweight `GPT-4.1-mini`—surges ahead of **GPT-4o** (cutoff `2023.10`) on $A_{\text{strict}}$ across all 5 domains (e.g., YOLO `0.663/0.647` vs. `0.591`, Laravel `0.646/0.621` vs. `0.574`, Godot4 `0.616/0.573` vs. `0.518`), directly quantifying how fast static public datasets get absorbed by newer training cutoffs.

**Known Limitations of the Current Evaluation Suite**:

- Human calibration covers only 60 LangChain queries by 1 rater (the first author) and does not measure the support judge's **false-negative rate (miss rate / recall)**.
- In open-source `metrics.py`, `hole()` constructs `annotated_corpus` as the global union across all queries in the dataset rather than per-query judged pools (production deployments should fix this to per-query pool tracking).
- End-to-end RAG scoring evaluates only Nugget recall $A_{\text{strict}}$, without yet penalizing **hallucination/verbosity, Citation Precision, or executable verification of suggested code fixes**.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Upgrade Long-Form Rubric Grading via Grading-Notes Atomic Fact Reduction + Batched $n+k$ CoT

When prompts span hundreds of tokens with multi-faceted requirements (debugging + migration config + constraints), asking an LLM Judge for holistic 1–5 Likert scores over whole documents or long answers invites scale drift and fuzzy criteria. FreshStack validates a high-ROI alternative: **decompose reference solutions into 3–5 crisp, atomic, unambiguous Grading-Notes facts (Nuggets), reduce evaluation to binary/three-tier factual support checks (`support` / `partial_support` / `no_support`), and batch all Nuggets against multiple candidate passages in a single $n+k$ CoT call**. **Pitfall warning**: Strictly enforce true atomicity (one verifiable claim per Nugget)—FreshStack's error anatomy proves that compound multi-clause Nuggets are the #1 driver of the 16.6% false-positive rate.

### 2. Audit Automated Rubrics with `(Precision, Recall, Groundedness)` and Prune Tail-Position Filler

Many teams deploy GPT-4o/Claude-generated rubrics blindly without auditing the rubrics themselves. FreshStack §5.2.1 contributes a lightweight (60-item) **3D Rubric Generator Audit Protocol** scoring hallucination $A$, redundancy $B$, and omissions $C$ into `(P, R, G)`. Even more actionable is its **tail-position filler finding (~50% of all Precision errors land on the final Nugget)**: add an explicit **deduplication & salience self-critique pass (scrutinizing tail items in particular)** to automated rubric pipelines to push Rubric Precision from ~90% to 95%+ at negligible cost.

### 3. Replace Single-Relevance IR Metrics with the Diversity + Coverage + Pool-Hole Triad

For agentic RAG and deep-research systems (cf. sibling notes [BrowseComp-Plus](./browsecomp-plus.md) and [DeepSearchQA](./deepsearchqa.md)), retrieval's real job is not returning 10 clones of the same relevant article, but assembling every required puzzle piece within a finite context window. Judge dashboards should deploy three complementary metrics together: (1) **`α-nDCG@k`** to penalize redundancy; (2) **`Coverage@k`** to measure Top-$k$ context puzzle completeness directly; and (3) **per-query `Hole@k`** to detect pool decay—triggering incremental labeling whenever a new retriever (e.g., Qwen3-8B or ColBERT) pushes `Hole@10` above a tripwire (e.g., >15%) so newly discovered true positives are never silently scored as zero.

### 4. Guard Against "Lexical-Grounding False Positives" and Single-Rater Calibration Blind Spots

The sneakiest error mode in FreshStack's 16.6% false positives is **lexical grounding without problem-solving relevance** (a passage mentions the right API name and parameters in an unrelated context that does not answer the bug). Support Judge prompts must never ask merely "does this passage contain the Nugget's text?"; always inject the **original problem summary / error context** and require CoT verification that the passage provides transferable evidence *for that problem* before emitting `support`. Likewise, human calibration audits must use **at least two independent raters (reporting Cohen's $\kappa$ or Krippendorff's $\alpha$)** across diverse sub-domains (e.g., Python vs. PHP/TS) and sample `No`-labeled pairs to quantify **false-negative rates**.

### 5. Institutionalize Closed-Book Cutoff Probes and All-Nugget Solvability Gates in Benchmark Health Audits

FreshStack supplies two highly practical governance tools:

1. **Closed-Book Cutoff Contamination Probe**: On every release and annual health check, measure the **pure closed-book score jump $\Delta_{\text{closed}}$** across same-family models straddling the dataset window (e.g., `GPT-4o Oct-2023` vs. `GPT-4.1 Jun-2024`). A sharp closed-book leap automatically triggers a contamination alert to refresh queries or rotate domains via low-cost automation.
2. **All-Nugget Solvability Gate**: Before releasing any closed-corpus retrieval/RAG benchmark, scan automatically to verify that every required rubric fact has $\ge 1$ verifiable supporting passage inside the corpus, eliminating unsolvable false-negative traps. **Scope boundary**: In end-to-end RAG generation grading, never rely solely on `A_strict` recall—rewarding recall without penalizing verbosity or fabrication lets verbose "shotgun answers" game the score; always pair **`A_strict` (Nugget Recall) with Citation Precision and a Hallucination Penalty**.

---

## References & Provenance

- Source collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 4, FreshStack)
- Published paper (NeurIPS 2025 Datasets & Benchmarks Track camera-ready PDF, full-text first-hand review): <https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html> (Preprint: `arXiv:2504.13128`)
- Project homepage & live leaderboard: <https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- Open-source repository (source audit of `metrics.py`, `evaluation.py`, `util.py`, `data_loader.py`): <https://github.com/fresh-stack/freshstack>
- Official HuggingFace datasets: <https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024>
- Related sibling notes: [BrowseComp-Plus](./browsecomp-plus.md) · [DeepSearchQA](./deepsearchqa.md) · [ViDoRe v3](./vidore-v3.md)
