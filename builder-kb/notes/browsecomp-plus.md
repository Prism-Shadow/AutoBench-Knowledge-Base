---
title: 'BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents'
short_name: BrowseComp-Plus
year: 2026
authors: Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)
tags:
- Retrieval Corpus Construction
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 12-knowledge-retrieval-benchmark
one_liner: Fixed 100K-document web snapshot and hard-negative corpus construction paradigm ensuring fair, reproducible deep search evaluation.
links:
  paper: https://aclanthology.org/2026.acl-long.1023/
  code: https://github.com/texttron/BrowseComp-Plus
  blog: https://texttron.github.io/BrowseComp-Plus/
  dataset: https://huggingface.co/datasets/Tevatron/browsecomp-plus
---

# BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents

**English** | [中文](./browsecomp-plus.zh.md)

> **Executive Summary**: ACL 2026 Long Paper (University of Waterloo, CSIRO, UQ, CMU; Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al.). Addressing four structural pain points of deep search agent benchmarks reliant on live black-box commercial web search APIs—"web drift + search-time contamination + entangled retriever contribution + prohibitive reproduction cost"—BrowseComp-Plus brings the classic Information Retrieval **Cranfield paradigm** into multi-turn Agentic Deep Search. Starting from OpenAI's BrowseComp (1,266 questions), the authors execute a three-stage construction pipeline ("OpenAI o3 answer-conditioned reverse evidence mining -> >400 hours of mandatory text-span annotation and manual supplemental search by 14 IR graduate/PhD annotators -> GPT-4o de-pronominalized sub-query decomposition x SerpAPI hard-negative crawling"), yielding **830 self-contained, verified multi-hop deep search queries** paired with a **fixed offline corpus of 100,195 documents** (with dual-layer relevance labels: `evidence_docs` + `gold_docs`). Corpus completeness and scale fidelity are doubly validated via non-reasoning `GPT-4.1` Oracle testing (**93.49%**, with 100% manual audit of the remaining 6.51%) and a **100x scale-up stress test to 9.77M documents via FineWeb-edu**. Experiments decisively prove that strong retrievers remain far from obsolete in the frontier-agent era: swapping BM25 for Qwen3-Embedding-8B not only lifts `GPT-5` accuracy from 55.90% to **70.12%** (and more than doubles `Sonnet 4` and `Opus 4`), it simultaneously reduces search turns and lowers commercial API dollar spend across every evaluated proprietary model; adding a Reranker and the full-text `get-document` tool pushes the ceiling even higher.

## 1. Research Motivation & Core Problem: Why Black-Box Live-Web Evaluation Is Breaking Down

OpenAI's BrowseComp (1,266 items) and its variants (BrowseComp-ZH, MedBrowseComp) catalyzed rapid progress on interleaved multi-turn reasoning-and-retrieval Deep Search Agents. However, wiring benchmarks directly to live black-box commercial Web Search APIs exposes three structural deadlocks for research and engineering evaluation:

1. **Loss of Fairness and Reproducibility**:
   - **Dynamic Corpus Drift & Search-Time Data Contamination**: Open web pages constantly appear, mutate, and vanish, causing benchmark difficulty to drift over time. Worse still, ground-truth answers to hard items frequently leak into public repositories indexed by search engines—citing Han et al. (2025), the paper highlights that 3% of answers to Humanity's Last Exam suffer search-time leakage via HuggingFace alone.
   - **Opaque Ranking Algorithms**: Commercial search APIs differ markedly in ranking behavior and evolve silently without versioning, fusing "underlying LLM planning and reasoning quality" inextricably with "opaque backend search engine quality."
2. **Inability to Disentangle Retriever vs. Agent Contributions**: From Gao et al. (2022) through the SIGIR 2025 IR-RAG workshop, the IR community has debated whether stronger retrievers yield diminishing returns as LLMs grow more capable. Under black-box live search, researchers can neither fix the retriever to compare agents fairly nor fix the agent to measure retriever and reranker gains under controlled conditions.
3. **Prohibitive API Cost & Accessibility Barriers**: Live commercial search APIs combined with dozens of multi-turn tool calls push single full-benchmark runs to hundreds or over two thousand US dollars, pricing academic labs and open-source teams out of systematic ablations and joint RL optimization.

BrowseComp-Plus's core idea is clean and profound: **replace the live internet with a fixed, human-verified, evidence-complete offline corpus of 100K documents packed with high-distraction hard negatives**, exposed through standardized local reproducible tool contracts (`search` + optional full-text `get_document`), cleanly disentangling end-to-end agent evaluation from standalone TREC/Cranfield retriever evaluation.

## 2. Four-Stage Corpus Construction & Environment Design Pipeline

Retrofitting an offline controlled corpus onto existing hard queries must simultaneously satisfy three mutually competing constraints: (1) **Comprehensive Coverage** across every reasoning hop—one missing link renders an item unsolvable; (2) **Retrieval Difficulty**—the corpus must be challenging enough that retrievers cannot trivially surface answers; and (3) **Practical Size**—realistic enough to mirror open-web difficulty without indexing hundreds of millions of pages that cripple academic reproducibility.

BrowseComp-Plus resolves this trilemma via a four-stage funnel ("Reverse-Engineering Evidence Gathering -> Mandatory Span Human Verification -> Sub-Query Hard-Negative Mining -> Dual Oracle & 100x Scale Validation"):

```text
Original OpenAI BrowseComp: 1,266 QA pairs (questions + concise answers only; no evidence URLs)
   │
   ▼ [Stage 1: Answer-Conditioned Reverse-Engineering Evidence Gathering]
   │  · Input: (Question + Ground-Truth Answer) -> OpenAI o3 (with live web search)
   │  · Enforced 3-column output: (Clue | URL | Evidence verbatim passage)
   │  · Filtered out 124 items: o3 formatting failures or low-confidence abstentions
   │  · Remaining 1,142 items crawled via Selenium + parsed via Trafilatura
   │  · Filtered out 137 items: any hallucinated URL or unfetchable page (preventing broken chains)
   │
   ▼ 1,005 items enter human verification
   │
   ▼ [Stage 2: Mandatory Text-Span Annotation & Manual Supplemental Search]
   │  · 14 IR research-group university students (including 6 current/graduated IR PhDs), > 400 hours total
   │  · Training: 1-hour internal dev-set pilot + 40-min edge-case tutorial video + group sync on hard cases
   │  · Two strict requirements:
   │      (1) Explicitly highlight exact text spans in parsed document text supporting every Clue
   │      (2) Verify whether combined Clues + docs allow a human to derive the answer with zero external reliance, and label semantic gold_docs
   │  · Remediation threshold: if o3 evidence is incomplete, annotators must refine clues & manually search the web for >= 20 min before discarding
   │  · Audit QC: 10 random items per annotator cross-reviewed in group (> 80% mean agreement); systematic errors trigger full rework
   │  · Filtered out 175 items (factual errors / homonym confusion, 42 Google Maps distance items, 13 ambiguous/multi-answer items)
   │
   ▼ 830 verified items (each with complete evidence_docs and semantic gold_docs)
   │
   ▼ [Stage 3: Sub-Query Decomposition Hard-Negative Mining]
   │  · GPT-4o decomposes each complex multi-hop question into ~7 independent, self-contained, pronoun-free sub-queries
   │  · Each sub-query queries SerpAPI (Google Search) for up to Top-100 results
   │  · Crawled & parsed identically via Selenium + Trafilatura; URL-deduplicated & merged with positive docs
   │
   ▼ [Final Offline Corpus + Local Retrieval Sandbox Environment]
      · Corpus scale: 100,195 docs x 830 queries (avg. 5,179.2 words / 32,296.2 chars per doc)
      · Per-query labels: 6.1 evidence docs | 2.9 gold docs | 76.28 hard negatives
      · Runtime interfaces: Pyserini (BM25) / Tevatron (Dense) / PyLate (ColBERT) + unified Tool/MCP interface
      · Default truncation: top_k=5 x first 512 tokens/doc (audited: 86.5% of queries still contain answer in truncated window)
```

### 2.1 Dual-Layer Relevance Ground Truth & Rejecting Mechanical Substring Labeling

BrowseComp-Plus produces two strictly distinct TREC relevance judgment files (`qrel_evidence.txt` and `qrel_golds.txt`), supporting both reasoning-process auditing and terminal-answer retrieval:

- **Evidence Documents (Reasoning-Chain Support, avg. 6.1/query)**: All web pages required to verify the constraints needed to deduce the answer. For example, Figure 2 illustrates a canonical multi-hop query—finding a research paper published before June 2023 discussing cultural traditions, scientific processes, and culinary innovation, where one of three co-authors served as an Assistant Professor in West Bengal and another holds a PhD (answer: *The Fundamentals of Bread Making: The Science of Bread*)—requiring cross-page synthesis across a ResearchGate abstract (Doc 1), a Haldia Institute of Technology faculty page (Doc 2), and an Irish Teagasc personal bio (Doc 3).
- **Gold Documents (Semantic Answer Documents, avg. 2.9/query)**: Pages that are both necessary to solve the query and **semantically contain the final answer**. The authors emphasize **rejecting exact substring matching to define Gold docs**: if a query asks how many papers an author published (answer `"7"`) and the author's homepage lists all 7 publications without ever printing the numeral `"7"`, that page still qualifies semantically as a Gold document; similarly, date-format variations and paraphrases are labeled Gold by semantic containment.

### 2.2 Three Classes of Defective Original BrowseComp Items Caught by Human Verification (Appendix A)

Of 1,005 candidate items entering human audit, only 830 survived (82.6% pass rate). Beyond items where o3 plus 20 minutes of manual searching could not close the evidence chain, mandatory span annotation exposed three classes of intrinsic defects in original BrowseComp:
1. **Factual Errors / Homonym Entity Confusion**: E.g., an item asked for a book written by an author who later returned to acting; tracing the ground-truth answer revealed that the book author and the actor who returned to acting were **two entirely different individuals sharing the same name**.
2. **Hidden Dependence on Dynamic External Tools (42 items)**: 42 original items explicitly required repeated Google Maps queries to measure distances between arbitrary locations. Static HTML snapshots cannot validly stand in for live geospatial computation APIs, so these items were excluded to preserve a clean static document-retrieval boundary.
3. **Non-Unique Answers or Format Ambiguity (13 items)**: E.g., an item asked for the author username of an online forum story, while the ground truth recorded only one of three co-credited author usernames.

### 2.3 De-Pronominalized Sub-Query Decomposition for Hard-Negative Mining (Section 3.3 & Figure 6)

Pooling only positive documents into a few-thousand-page corpus would let retrievers surface answers effortlessly, whereas mixing in random Wikipedia pages yields weak, trivially separable distractors. BrowseComp-Plus prompts GPT-4o under 5 strict rules (Figure 6) to decompose each multi-hop question into roughly **7 independent, self-contained sub-queries**—with the key constraint of **eliminating all pronouns and cross-clause coreferences** (banning `"this person"`, `"the author"`, `"these conditions"`, `"the movie"`) while preserving domain constraints (e.g., splitting a multi-constraint fictional-character query into standalone searches like "Which fictional characters occasionally break the fourth wall?" and "Which TV shows aired between the 1960s and 1980s with fewer than 50 episodes?"). Querying SerpAPI for Top-100 Google pages per sub-query harvests pages that closely match the topic, keywords, and individual clauses without satisfying all multi-hop constraints jointly—creating potent **partial-constraint hard negatives (avg. 76.28/query)**.

### 2.4 Environment Parameter Auditing, Anti-Contamination Obfuscation & Open Execution Traces

- **Truncation Coverage Audit (Figure 3(b))**: Default tool output returns `top_k=5` documents truncated to their first **512 tokens** to manage multi-turn context budgets. Rather than picking 512 arbitrarily, the authors plotted the minimum prefix token length required to cover the answer across Gold documents for all 830 items, verifying that 512 tokens retain the full answer in at least one Gold doc for **86.5%** of queries—while also offering an optional `get_document` full-text tool (Table 3) and community browsing interfaces supporting scrolling and grep.
- **Field Obfuscation Against Scraper Contamination (`scripts_build_index/decrypt_dataset.py`)**: The public HuggingFace release `Tevatron/browsecomp-plus` (queries, answers, and relevance labels) is stored using **SHA-256 (key derived from the BrowseComp Canary string) + XOR + Base64** obfuscation, locally restorable to JSONL and `queries.tsv` via `decrypt_dataset.py`; the 100K public web corpus `Tevatron/browsecomp-plus-corpus` derives from the open web and requires no encryption.
- **Open Release of Expensive Proprietary Traces**: Because running 830 items on `o3` or `Opus 4` costs \$740–\$2,044 per run, the repository releases complete raw execution trajectories of expensive baselines via `download_run_files.sh`, lowering the barrier for offline error analysis, judge calibration, and distillation research.

## 3. Corpus Completeness Validation & Comprehensive Experimental Analysis

### 3.1 Dual Hard Validation of Corpus Quality: Oracle Upper Bound + 100x FineWeb Scale-Up

1. **Oracle Retrieval Closed-Loop Solvability Check (Section 5.3)**: Feeding all human-annotated positive documents directly to the **non-reasoning model** `GPT-4.1` surges accuracy to **93.49%** (compared to 14.58% with BM25 and 35.42% with Qwen3-Embed-8B). Manual full audit of the remaining **6.51%** errors confirmed that every single item is 100% solvable from its positive documents without external dependencies—all misses stemmed purely from `GPT-4.1`'s own reasoning errors. Under the same Oracle setup, open-weight `Qwen3-32B` reaches **83.25%** (vs. 10.36% end-to-end, with 50 of its misses / 6% caused merely by positive docs overflowing its context window), proving that **the primary gap between smaller open models and proprietary frontiers is not reading comprehension over evidence, but interleaved multi-turn reasoning and search orchestration**.
2. **100x Corpus Scale-Up Robustness Test (Appendix D, Tables 7–8)**: To test whether 100K documents distort rankings relative to web-scale indexes, the authors merged the 100,195 documents with URL-deduplicated `FineWeb-edu (10BT)`, expanding corpus size nearly 100x to **9,771,311 documents**:
   - **BM25** slightly improved on both standalone retrieval and end-to-end scores thanks to sharper inverse document frequency (IDF) estimates over the larger background (Evidence R@5 1.2% -> 2.2%; SearchR1-32B 3.86% -> 4.72%; Qwen3-32B 3.49% -> 5.42%);
   - **Dense Retrievers** (Qwen3-Embed-8B, ReasonIR-8B) saw moderate drops in TREC recall and end-to-end accuracy as unjudged FineWeb documents entered top ranks (Qwen3-Embed-8B R@5 14.5% -> 11.6%; Qwen3-32B 10.36% -> 7.11%);
   - **Core Conclusions Stayed Invariant**: Relative rankings across all retrievers and agents remained completely intact, confirming that **a hard-negative-curated 100K corpus faithfully reproduces ten-million-scale discriminative rankings at 1% of the indexing cost**.

### 3.2 End-to-End Agent x Retriever Main Results & API Cost-Efficiency (Table 1 & Table 9)

The table below integrates ACL 2026 Table 1 and real measured commercial API dollar costs (Table 9):

| LLM Agent | Retriever Setup | Accuracy | Evidence Recall | # Search Calls | Citation Recall | Cited Ratio | Calibration Error | Measured API Cost |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **GPT-5** (high) | None (Closed-Book) | 26.18% | — | — | — | — | 24.57% | — |
| | BM25 | 55.90% | 61.70% | 23.23 | 48.75% | 79.01% | 13.50% | \$400.36 |
| | **Qwen3-Embed-8B** | **70.12%** | **78.98%** | **21.74** | **61.05%** | 77.30% | **9.11%** | **\$360.71** |
| **o3** (high) | None (Closed-Book) | 19.52% | — | — | — | — | 14.07% | — |
| | BM25 | 49.28% | 56.64% | 25.93 | 32.37% | 57.15% | 12.58% | \$836.35 |
| | **Qwen3-Embed-8B** | **63.49%** | **73.24%** | **23.97** | **43.83%** | 59.84% | 16.77% | **\$740.79** |
| **GPT-4.1** | None / BM25 / Qwen3-8B | 3.86% / 14.58% / **35.42%** | — / 16.42% / 36.89% | — / 10.35 / **8.67** | — / 9.16% / 22.35% | — / 55.79% / 60.59% | 73.83% / 68.96% / 54.67% | — / \$106.96 / **\$89.81** |
| **Sonnet 4** | None / BM25 / Qwen3-8B | 1.69% / 14.34% / **36.75%** | — / 21.31% / 47.33% | — / 9.95 / **9.03** | — / 16.25% / 36.22% | — / 76.26% / 76.53% | 40.92% / 29.79% / 24.51% | — / \$352.04 / **\$325.75** |
| **Opus 4** | None / BM25 / Qwen3-8B | 2.42% / 15.54% / **36.14%** | — / 22.96% / 50.84% | — / 11.22 / **10.24** | — / 16.68% / 36.67% | — / 72.65% / 72.13% | 11.95% / 22.00% / 12.79% | — / \$2,043.95 / **\$1,842.48** |
| **Gemini 2.5 Flash** | None / BM25 / Qwen3-8B | 3.13% / 15.54% / **33.01%** | — / 21.45% / 40.19% | — / 10.56 / **9.77** | — / 16.12% / 31.29% | — / 75.15% / 77.86% | 79.01% / 29.28% / 21.63% | — / \$47.32 / **\$41.29** |
| **Gemini 2.5 Pro** | None / BM25 / Qwen3-8B | 7.47% / 19.04% / **28.67%** | — / 22.81% / 35.31% | — / 7.44 / **6.04** | — / 16.93% / 24.64% | — / 74.22% / 69.78% | 76.72% / 51.58% / 44.08% | — / \$138.64 / **\$99.92** |
| **gpt-oss-120B-high** | None / BM25 / Qwen3-8B | 3.13% / 28.67% / **42.89%** | — / 35.50% / 52.63% | — / 19.45 / **18.35** | — / 19.69% / 29.33% | — / 55.46% / 55.73% | 48.89% / 46.48% / 40.34% | Open Local |
| **Qwen3-32B** | None / BM25 / Qwen3-8B | 0.96% / 3.49% / **10.36%** | — / 3.12% / 7.80% | — / 0.92 / 0.94 | — / 2.23% / 5.47% | — / 71.47% / 70.13% | 67.98% / 57.41% / 59.84% | Open Local |
| **SearchR1-32B** | None / BM25 / Qwen3-8B | 0.48% / 3.86% / **10.36%** | — / 2.61% / 10.17% | — / 1.78 / 1.69 | — | — | — | Open Local |

*(Live-web reference: Figure 1 reports `GPT-5` paired with live Google Search API at **59.9%**, below the 70.12% it achieves on this fixed 100K corpus with Qwen3-Embed-8B.)*

### 3.3 Four Key Ablations: Standalone Retrieval, Reranking, Reasoning Effort & Full-Document Tools

1. **Standalone TREC Retrieval Reveals Vast Headroom (Table 2)**: Passing full original questions directly as single-shot queries renders classic sparse `BM25` nearly useless (Evidence R@5 just **1.2%**, nDCG@10 1.6); multi-vector late-interaction `jina-colbert-v2` reaches 5.7% R@5; the `Qwen3-Embedding` family exhibits a clean scaling law (0.6B -> 4B -> 8B: Evidence R@5 6.2% -> 9.8% -> **14.5%**, Gold R@5 8.5% -> 13.0% -> **18.5%**), with 8B outperforming reasoning-trained `ReasonIR-8B` (Evidence R@5 12.2%). Even the strongest dense encoder recovers under 15% of Evidence docs in Top-5 single-shot retrieval, confirming that reasoning-intensive complex queries remain a major open problem for IR.
2. **Strong Retrievers Deliver a Triple Win ("Higher Accuracy + Fewer Turns + Lower API Spend") and Punch Above Model Weight**: Across Tables 1 & 9, switching all 7 commercial models to Qwen3-Embed-8B drives massive accuracy surges (`Sonnet 4` 14.34% -> 36.75%, `Opus 4` 15.54% -> 36.14%) while trimming 1–3 search turns and **reducing dollar bills for every single proprietary model** (`Opus 4` saves \$201, `o3` saves \$95, `GPT-5` saves \$40). Crucially for deployment economics, `Gemini 2.5 Flash + Qwen3-Embed-8B` (33.01% at **\$41.29**) nearly matches `Opus 4 + Qwen3-Embed-8B` (36.14% at **\$1,842.48**), showing that retriever upgrades allow cheap lightweight agents to rival models orders of magnitude more expensive.
3. **Listwise Reranking Delivers Substantial Second-Stage Gains (Appendix C, Tables 5–6)**: Applying RankLLM sliding-window reranking (window 20, stride 10, 16k context + 16k thinking budget) atop Qwen3-Embed-8B boosts standalone Top-100 Evidence R@5 from 14.5% to **35.0% (+20.5 pts)** with `Qwen3-32B` and lifts Gold R@5 from 18.5% to **42.5% (+24.0 pts)** with `ReasonRank-32B`. Plugged into end-to-end agents, reranking just Top-20 (`Qwen3-8B`) raises `GPT-4.1` from 35.42% to **47.11% (+11.69 pts)** and `gpt-oss-20B-high` from 34.58% to **40.24%** (simultaneously trimming search calls from 23.87 to 21.98 and Calibration Error from 27.81% to 21.47%).
4. **Reasoning-Effort Scaling vs. Tool-Use Capability Thresholds (Table 4 & Table 3)**:
   - **Trading Reasoning Effort for Search Depth (Table 4)**: Across `low -> medium -> high` reasoning effort for `gpt-oss-20B` (with Qwen3-Embed-8B), search calls surge over 12x (`1.87 -> 13.64 -> 23.87`), accuracy climbs `13.37% -> 29.88% -> 34.58%`, and Calibration Error improves `36.34% -> 27.81%`—meaning agent-side effort buys accuracy via more search turns, whereas retriever upgrades lower search turns at fixed effort.
   - **Metacognitive Threshold for Full-Text `get-document` (Table 3)**: Exposing full document reading lifts `GPT-4.1` from 35.42% to **43.61% (+8.19 pts)** (averaging 1.85 full-doc calls/query), whereas weaker tool-planner `Qwen3-32B` nudges only from 10.36% to 11.69% (calling it just 0.27 times/query). Tool dividends depend sharply on knowing *when* to deep-read.

## 4. Limitations & Ecosystem Impact

The paper's Limitations section candidly acknowledges four boundaries:
1. **Unjudged False Negatives (FN) at Scale**: As in any large IR test collection, exhaustive human annotation across all 100,195 documents per query is impossible; unannotated documents may hold valid alternative evidence (amplified under the 9.77M FineWeb expansion).
2. **Initial URL Selection Bias (`o3` Bias)**: Because Stage 1 candidate URLs were proposed by OpenAI `o3`, mild distributional preference toward pages favored by `o3` may persist despite substantial human supplemental search and substitution.
3. **Static Text Boundary**: The corpus covers only Trafilatura-extracted static HTML prose, excluding dynamic interactive web apps, multimodal charts, unparsed PDFs, and the 42 spatial-distance items reliant on live map APIs.
4. **Short Conclusive Answer Focus**: Despite adding inline citation metrics, primary accuracy still revolves around concise conclusive answers rather than open-ended long-form research synthesis reports.

In ecosystem impact, BrowseComp-Plus has rapidly become the de facto standard testbed for joint Deep Search Agent + Retrieval research—directly adopted by NVIDIA Nemotron 3.5 release evaluations, Databricks KARL, and HarnessOpt-Bench—shifting the community from tuning opaque black-box search APIs toward joint optimization across retrievers, rerankers, context engineering, and agent RL.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Reconstruct Static Offline Sandboxes Cheaply via Answer-Conditioned Clue Mining + Mandatory Span Verification

- **Paper Anchor**: Original BrowseComp shipped only QA pairs with no document pool, and crawling the entire internet was infeasible. BrowseComp-Plus uses a search-enabled strong model (`o3`) **conditioned on ground-truth answers to reverse-mine `(Clue, URL, Evidence)` triples**, requires humans to **explicitly highlight text spans** inside offline parsed text to confirm self-contained solvability, and signs off with a non-reasoning `GPT-4.1` Oracle test (93.49% + 100% human audit of the remaining 6.51%).
- **Actionable Practice**: Whenever converting open-web or live-environment problems (deep research, API debugging, compliance retrieval, financial filing provenance) into **locally reproducible, drift-free offline sandboxes**, standardize this four-step recipe:
  1. Use search-capable frontier models conditioned on ground truth to decompose atomic clues and snapshot original source artifacts;
  2. Enforce a strict completeness rule: **discard the entire item if even one required URL is dead or unfetchable** (never ship broken chains);
  3. Require annotators to highlight exact supporting spans inside parsed text rather than clicking "approve," backed by a fixed supplemental-search floor (e.g., 20 min) before dropping an item;
  4. **Make non-reasoning Oracle accuracy ($\ge 90\%$ + 100% manual audit of Oracle failures) a mandatory release gate before freezing the corpus**.
- **Boundaries & Pitfalls**: Guard against **acquisition-model selection bias**—if a single model (`o3`) proposes every seed URL, corpus distribution can skew toward that model's preferred sites or phrasing. In practice, cross-sample seed URLs across **multiple heterogeneous search models/engines plus manual search** to dilute single-model bias.

### 2. Synthesize Potent Hard Negatives via De-Pronominalized Sub-Query Decomposition to Capture Web-Scale Discrimination at 100K Size

- **Paper Anchor**: Random background documents are too easily filtered by dense retrievers, while indexing tens of millions of pages breaks academic budgets. BrowseComp-Plus prompts GPT-4o under strict pronoun-removal rules to split multi-hop questions into ~7 standalone sub-queries, pulls Top-100 Google pages via SerpAPI as hard negatives (avg. 76.28/query), and proves via a 100x FineWeb-edu scale-up (9.77M docs) that its hard-negative 100K pool preserves exact relative rankings.
- **Actionable Practice**: Whenever building retrieval, RAG, or tool-library sandboxes (doc search, codebase retrieval, API tool registries, memory retrieval), manufacture **"partial-constraint-matching" hard negatives**:
  - Decompose complex requests into pronoun-free atomic sub-queries, recall top candidates from a large background pool, strip labeled positives, and inject the remainder into the sandbox;
  - Before release, run at least a **10x–100x background dilution stress test** on a representative subset to confirm retriever and agent rankings do not invert at scale.
- **Boundaries & Pitfalls**: Top-100 pages pulled by strong sub-queries can easily contain **unlabeled true positives (false negatives)**! If left unchecked, an agent retrieving an unlabeled valid source gets the right answer while suffering artificially depressed Evidence Recall. Scan high-risk negative candidates via strong LLM or entity-intersection filters before freezing to either promote them to positives or quarantine them.

### 3. Build Dual-Layer Semantic Ground Truth (`evidence_docs` vs. `gold_docs`) and Reject Substring Auto-Labeling

- **Paper Anchor**: BrowseComp-Plus decouples reasoning-chain `evidence_docs` from answer-bearing `gold_docs` and strictly forbids labeling Gold docs via raw string matching (e.g., a homepage listing 7 papers without printing `"7"`, or date/alias variants). One unified corpus thus supports both end-to-end agent attribution metrics and standalone TREC `qrels` retriever evaluation.
- **Actionable Practice**: For multi-step search or tool-use benchmarks, never store only a final short string `answer`; maintain layered schemas separating **process-support artifacts** (minimal sufficient evidence/tool-call IDs per sub-constraint) from **terminal-conclusion artifacts**, simultaneously enabling:
  - Module-level unit benchmarks (standalone Retriever Recall@k / nDCG@k, Reranker lift);
  - End-to-end system benchmarks (accuracy, search steps, evidence recall, citation precision/recall).
- **Boundaries & Pitfalls**: When multiple independent authoritative paths prove the same fact (e.g., Wikipedia and an official SEC filing), labeling only one path depresses process recall; instruct annotators to fold common authoritative mirror sources into the positive pool and document remaining FN bounds transparently.

### 4. Quantitatively Audit Tool Truncation Coverage and Design Tiered Tool Ladders

- **Paper Anchor**: Before setting default snippet truncation to `top_k=5 x 512 tokens`, the authors plotted answer-coverage prefix distributions across all 830 Gold docs (Figure 3(b)), proving **86.5%** coverage at 512 tokens—and then added a `get-document` ablation (Table 3) revealing the capability gulf between strong planners (`GPT-4.1` +8.19 pts) and weak planners (`Qwen3-32B` +1.33 pts).
- **Actionable Practice**: Whenever specifying sandbox tool schemas (snippet length, page size, context budget, pagination/full-doc/grep support), ship an **Environment Information Accessibility Audit**:
  1. Quantify theoretical information coverage under default truncation (e.g., $\ge 85\%$);
  2. Pair shallow snippet search with deep-reading tools (`get_document` / `search_in_doc`) as a tiered ablation ladder separating quick lookup from long-doc comprehension;
  3. Expose standardized tool contracts (Function Calling + MCP Server) so one frozen sandbox serves proprietary APIs, open agents, and RL frameworks identically.
- **Boundaries & Pitfalls**: Open models fine-tuned on bespoke schemas (such as Search-R1) bind tightly to custom tool-call tags. Keep a single canonical evaluation schema as primary and flag any model-specific format adapters explicitly so schema mismatch never masquerades as capability loss.

### 5. Ship Canary-Obfuscated Releases Alongside Shared Expensive Baseline Traces

- **Paper Anchor**: Facing automated scraping into pretraining corpora (3% HLE leakage, plus `GPT-5` 26.18% and `o3` 19.52% closed-book scores here), BrowseComp-Plus ships queries, answers, and qrels obfuscated via Canary-derived SHA-256 + XOR + Base64 with a one-command decryption script, and shares full raw traces of expensive commercial runs (\$400–\$2,044 each).
- **Actionable Practice**: Adopt a three-piece release standard for all public benchmarks: (1) obfuscate questions, answers, and grading metadata by default (never expose plaintext JSON/CSV in public web views or HF Dataset Viewer) with a unique Canary GUID and CLI decryptor; (2) host fixed corpora and pre-built BM25/Dense indexes cleanly to cut setup friction; and (3) release raw traces of expensive frontier baselines so downstream researchers can run error analyses, judge calibration, and harness studies without repeating thousand-dollar API bills.
- **Boundaries & Pitfalls**: XOR obfuscation stops casual crawlers and accidental pretraining ingestion, not adversarial human decryption. Pair it with **periodic closed-book contamination audits** and a **private holdout split** for true long-term integrity.

## References & Provenance

- **Source Collection Entry**: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 1)
- **Published Paper (ACL 2026 Long Papers, pp. 22349–22370)**: <https://aclanthology.org/2026.acl-long.1023/> (full review of official ACL 2026 PDF, Tables 1–10, Figures 1–11, and Appendices A–I; earlier preprint `arXiv:2508.06600`)
- **Official Code & Specification Repository**: <https://github.com/texttron/BrowseComp-Plus> (verified `README.md`, `docs/llm_as_judge.md`, `scripts_build_index/decrypt_dataset.py`, `scripts_evaluation/evaluate_run.py`, and `search_agent/prompts.py`)
- **Project Page & Leaderboard**: <https://texttron.github.io/BrowseComp-Plus/>
- **Hugging Face Datasets**: <https://huggingface.co/datasets/Tevatron/browsecomp-plus> (obfuscated QA & labels) and `Tevatron/browsecomp-plus-corpus` (100,195 fixed web documents)
- **Verification Notes**: Relative to the earlier `arXiv:2508.06600` preprint, the published ACL 2026 paper adds the `None` parametric closed-book baseline, `jina-colbert-v2`, inline `Citation Recall / Cited Ratio`, Appendix C Reranking ablations, Appendix F pairwise McNemar significance tests, and Tables 9–10 cost and Judge comparisons; all figures in this note strictly match the official ACL 2026 publication.
