---
title: 'ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios'
short_name: ViDoRe V3
year: 2026
authors: António Loison, Quentin Macé, Antoine Edy, Victor Xing, Tom Balough, Gabriel Moreira, Bo Liu, Manuel Faysse, Céline Hudelot, Gautier Viaud (Illuin Technology, NVIDIA, CentraleSupélec Paris-Saclay)
tags:
- Retrieval Corpus Construction
- Difficulty & Anti-Saturation
- Ground Truth & Reference Solutions
category: 12-knowledge-retrieval-benchmark
one_liner: 10-domain, 26k-page, 6-language multimodal RAG benchmark pioneering blind-context summary query authoring and high-recall VLM pre-filtering.
links:
  paper: https://aclanthology.org/2026.acl-long.755/
  code: https://github.com/illuin-tech/vidore-benchmark
  blog: https://huggingface.co/blog/QuentinJG/introducing-vidore-v3
  dataset: https://huggingface.co/collections/vidore/vidore-benchmark-v3
---

# ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios

**English** | [中文](./vidore-v3.zh.md)

> **Executive Summary**: **ViDoRe V3** (ACL 2026 Long Papers, Illuin Technology × NVIDIA × CentraleSupélec) is an end-to-end multimodal RAG benchmark for enterprise visually rich documents, built with **12,000 human annotation hours** (76 native-speaking domain annotators + 13 senior quality-control reviewers) and **3,000 NVIDIA H100 GPU hours**. It spans **10 professional document corpora (8 public + 2 private anti-contamination hold-out sets)**, **26,000 pages in three synchronized formats (PDF, page images, and Markdown text)**, and **3,099 human-verified queries (all translated into 6 Western European languages: EN/FR/ES/DE/IT/PT)**. From a dataset-construction (Builder) standpoint, its four landmark engineering innovations are: (1) **"Blind-Context Summary Query Authoring" to eliminate extractive bias**—combining Docling parsing, `Qwen3-235B` section summarization, and `UMAP/HDBSCAN` clustering to synthesize single- and cross-section summaries so both human and synthetic pipelines write queries orthogonally sampled across **7 query types × 3 query formats** without seeing source pages, empirically bringing inflated single-page direct-view NDCG@10 (0.726) back to realistic retrieval difficulty (human blind 0.565, synthetic blind 0.521); (2) **a "Recall-First VLM Pre-Filter + Distribution-Drift Audit + Tiered Multi-Human Review" funnel**—deliberately choosing `Qwen2.5-VL-32B` (98% Recall / 32% Precision) over `Gemini-2.5-Flash` (78% Recall) and verifying zero systematic distortion across query type, format, and modality distributions; (3) **evidence-grounded VLM synthesis of multi-annotator reference answers** (86.3% exact informational equivalence to at least one expert under GPT-5.2 auditing); and (4) **an 80/20 public + private hold-out split** under commercial-friendly licensing. Evaluation reveals that visual multi-vector retrievers outperform comparable text retrievers (ColEmbed-3B-v2 59.8 vs. Qwen3-8B 51.0), yet text rerankers overtake the entire leaderboard (+13.2 → 63.6 vs. visual reranker +0.2), multi-page dispersion and mixed-modality pages remain persistent bottlenecks, and end-to-end bounding-box grounding shows a stark chasm (models 0.065–0.089 vs. human ceiling 0.602).

---

## 1. Motivation & Three Structural Fragmentations in Existing RAG Benchmarks

Production enterprise Retrieval-Augmented Generation (RAG) does not operate on clean Wikipedia plain-text passages; it confronts **Visually Rich Documents (VRDs)** intertwining three layers of real-world complexity:

1. **Coupling of Visual Layout and Non-Textual Facts**: Engineering schematics in U.S. Air Force maintenance manuals, nested financial statements in major U.S. bank 10-K filings, and clinical curves in FDA regulatory decks routinely lose visual topology and text-figure alignment when passed through conventional OCR/Markdown chunking pipelines.
2. **Multi-Page, Non-Extractive Information Needs**: Real user queries go far beyond single-fact questions with question marks—encompassing keyword fragments, analytical instructions, and tasks demanding cross-section or cross-document open-ended synthesis, entity comparison, multi-hop reasoning, derived numerical calculation, and exhaustive enumeration.
3. **Auditable Intra-Page Visual Grounding**: In high-stakes domains like finance, pharmaceuticals, and aviation maintenance, citing a coarse "see page 14" is insufficient; systems must anchor factual claims to pixel-level page regions (Bounding Boxes) for human verification and hallucination auditing.

Yet existing benchmarks remain severely fragmented: early visual document understanding benchmarks (DocVQA, InfographicVQA, CharXiv) restrict evaluation to single pages and bypass large-scale corpus retrieval; recent visual retrieval benchmarks (ViDoRe V1/V2, Jina-VDR) evaluate retrieval alone without generation or grounding; several end-to-end multimodal benchmarks (M3DocRAG, ViDoSeek, REAL-MM-RAG) skew heavily toward simple extractive short answers; and contemporaneous UniDocBench relies on knowledge-graph synthesis, covers English only, and restricts bounding boxes to pre-parsed document blocks rather than free-form regions. **ViDoRe V3** therefore positions itself as a **pipeline-agnostic, commercially licensed, human-annotated multimodal RAG benchmark** covering the complete retrieval–generation–visual-grounding chain, exposing every document simultaneously as **raw PDF, page images, and text transcripts**.

---

## 2. Corpus Curation & Three-Stage Human-in-the-Loop Data Pipeline (Builder Core Breakdown)

Investing 12,000 human hours, ViDoRe V3 establishes an end-to-end auditable query synthesis and annotation engine:

```text
[Stage 1 · Curation of 10 Open-Licensed Professional Corpora (26,000 pages, PDF + Image + Text)]
  ├── 8 Public Domains (2,419 native-language queries): Finance-EN, CS, Pharma, HR, Industrial, Physics-FR, Finance-FR, Energy-FR
  └── 2 Private Hold-Out Domains (680 native-language queries): Nuclear, Telecom (hosted by MTEB team to prevent overfitting & contamination)
            │
            ▼
[Stage 2 · Heterogeneous Context Preparation + Three-Track Query Authoring (7 Query Types × 3 Query Formats)]
  Docling PDF parsing (with image captions) ──▶ Qwen3-235B section summaries ──▶ Qwen3-Emb-0.6B + UMAP + HDBSCAN clustering
       │                                                                                │
       │                                                       Sample 2–3 sections per cluster to synthesize [Cross-Section Summaries]
       │                                                       Strictly balanced: single- vs. cross-section & text/image/table modalities
       ├── Track A (SDG+Summary): NeMo Data Designer + Qwen3-235B randomly samples type/format/length/difficulty
       │                          → same-model 4-criterion self-filter → 50% paraphrased to cut lexical overlap (retrieval diff. 0.521)
       ├── Track B (Human+Summary): Human experts [summary-only, raw pages hidden] write 1 prescribed + 1 free-choice query (diff. 0.565)
       └── Track C (Human+Image): Human experts inspect raw PDF pages to write fine-grained chart/numeric queries (diff. 0.726)
            │
            ▼
[Stage 3 · High-Recall VLM Pre-Filter → Tiered Multi-Human Annotation → VLM Answer Synthesis → 6-Language Expansion]
  1) Qwen2.5-VL-32B-Instruct page-by-page pre-filter (chose 98% Recall sieve over 78% Recall Gemini-Flash)
     → Drop overly broad queries matching >30 pages → Distribution-drift audit confirms no distortion of type/modality mix
  2) 76 domain experts + 13 senior QC reviewers (hundreds of 100%-QC pilot queries per domain) tiered review:
     - Extractive queries: ≥1 annotator + 1 reviewer; Complex non-extractive queries: ≥2 annotators + 1 reviewer
     - Joint labels: 3-level page relevance (0/1/2) + free-form pixel Bounding Boxes + 7 modality tags + reference answer
     - Retention rule: Page kept iff labeled by "1 annotator + 1 reviewer" or "≥2 annotators" (Gwet's AC2 = 0.760)
  3) Qwen2.5-VL-32B grounded on relevant page images synthesizes multi-annotator answers into one gold answer (86.3% exact fidelity per GPT-5.2)
  4) Keeping EN/FR source docs intact, Qwen3-235B translates all 3,099 queries into 6 Western European languages (preserving proper acronyms)
```

### 2.1 Composition of the 10 Professional Corpora & 80/20 Public/Private Anti-Contamination Split (Table 6)

The authors manually curate 7 English and 3 French corpora sourced exclusively from government agencies, open-source textbooks, and public corporate filings—free of personal data (GDPR compliant) and released under commercial-friendly licenses:

| Corpus Name | Domain | Lang | Docs | Pages | Native Queries | Representative Sources & Core Visual Forms |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| U.S. Public Company Annual Reports | Finance-EN | en | 6 | 2,942 | 309 | FY2024 Form 10-K filings of 6 major U.S. financial institutions (complex financial tables, text) |
| Computer Science Textbooks | CS / Education | en | 2 | 1,360 | 215 | Peer-reviewed OpenStax open-source CS, Python, and data science textbooks |
| FDA Reports | Pharmaceuticals | en | 52 | 2,313 | 364 | 2016–2023 FDA regulatory slide decks and Springer specialist books |
| HR Reports from EU | HR | en | 14 | 1,110 | 318 | European Commission labor-market, social development, and employment policy reports |
| USAF Technical Orders | Industrial Maint. | en | 27 | 5,244 | 283 | 2025-revised U.S. Air Force aircraft maintenance, safety, and material-handling technical manuals |
| French Physics Lectures | Physics | fr | 42 | 1,674 | 302 | French university lecture slides on modern physics and complexity science |
| French Public Company Annual Reports | Finance-FR | fr | 5 | 2,384 | 320 | 2023–2024 annual reports of Dior, Hermès, Kering, L'Oréal, and LVMH |
| French Governmental Energy Reports | Energy | fr | 42 | 2,229 | 308 | French public-agency reports and slide decks on energy, economics, and environment |
| **Nuclear & Telecom (Private Hold-Out)** | Nuclear / Telecom | en | Private | ~6,744 | 680 | **20% of domains held back and hosted by MTEB team for blind evaluation against overfitting/contamination** |

### 2.2 Dual-Orthogonal Query Taxonomy & Blind-Context Summary Authoring (§3.2 & Table 5)

To shatter the homogeneity of traditional RAG benchmarks ("all interrogative sentences + single-point extraction"), ViDoRe V3 defines a dual-orthogonal **7 Query Types × 3 Query Formats** matrix:

- **7 Query Types**: `Open-ended` (explanatory synthesis), `Extractive` (specific factual extraction), `Compare-Contrast` (multi-entity/multi-datum comparison), `Boolean` (yes/no requiring multi-step reasoning), `Numerical` (derived quantitative computation rather than verbatim number copying), `Multi-hop` (cross-section/cross-source integrated reasoning), and `Enumerative` (exhaustive listing of items satisfying a shared property).
- **3 Query Formats**: `Question` (full interrogative sentence), `Keyword` (verbless search phrase, e.g., `"female employment rate European Union 2023"`), and `Instruction` (task directive, e.g., `"Identify the use case of a drill point gauge."`).

**The core authoring breakthrough tackles "Extractive Bias" at its root**: when human annotators stare directly at a raw PDF page to write questions, they inevitably mirror visible wording and tables to produce lexically overlapping, easy extractive queries. To counter this, the authors scale up ViDoRe V2's summary-clustering pipeline:
1. Parse PDFs with **Docling** (extracting text plus image descriptions) and generate per-section summaries via `Qwen3-235B-Instruct`;
2. Encode summaries using `Qwen3-Embedding-0.6B`, reduce dimensionality with **UMAP**, and group semantically related sections via **HDBSCAN**, sampling 2–3 sections per cluster to synthesize **cross-section summaries**;
3. Sample evenly between single-section and cross-section summary pools while enforcing balanced proportions of **text, image, and table** modalities based on Docling element tags;
4. Feed these summaries into two **Blind Contextual** authoring pipelines (complemented by a direct-view visual track):
   - **Synthetic Blind Context (`SDG+Summary`)**: Inside NVIDIA **NeMo Data Designer**, `Qwen3-235B` randomly samples `query_type / query_format / difficulty / length / reasoning_type / answerability` and is strictly forbidden from referencing "this page/table/figure" (Figure 20). The same model then self-filters across four criteria (informativeness, domain relevance, clarity, type/format adherence) and paraphrases **50%** of passing queries to further reduce lexical overlap;
   - **Human Blind Context (`Human+Summary`)**: Human annotators read only the summary while raw pages remain completely hidden (simulating real search users who do not know exact document phrasing), authoring one prescribed type/format query plus one self-chosen best-fit query;
   - **Human Direct-View Supplement (`Human+Image`)**: A third track lets annotators inspect raw PDF pages directly to anchor fine-grained chart and numerical details that summaries cannot capture.

**Empirical Validation (Table 14)**: Splitting the top retriever `ColEmbed-3B-v2`'s performance by authoring source yields striking proof:

| Query Source | Boolean | Compare-Contrast | Open-Ended | Extractive | Enumerative | Numerical | Multi-Hop | **Mean NDCG@10** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`SDG+Summary` (Synthetic Blind)** | 0.615 | 0.573 | 0.447 | 0.568 | 0.449 | 0.592 | 0.398 | **0.521** |
| **`Human+Summary` (Human Blind)** | 0.692 | 0.514 | 0.459 | 0.623 | 0.559 | 0.659 | 0.378 | **0.565** |
| **`Human+Image` (Human Direct-View)** | 0.801 | 0.743 | 0.657 | 0.743 | 0.697 | 0.732 | 0.688 | **0.726** |

Two conclusions leap off the table: (1) Direct-view authoring (`Human+Image`, 0.726) artificially inflates retrieval scores by **+16.1 to +20.5 percentage points** over blind-context authoring—even for queries explicitly labeled `Multi-Hop`, direct-view reaches 0.688 vs. 0.378–0.398 blind; (2) `SDG+Summary` (0.521) and `Human+Summary` (0.565) differ by only **0.044** on average, proving that well-engineered blind-context synthetic generation **introduces no simplification bias** and matches or slightly exceeds human expert blind authoring in retrieval challenge.

### 2.3 High-Recall VLM Pre-Filtering, Distribution-Drift Auditing & Tiered Human Annotation (§3.3 & Appendices C/G)

Across 26,000 pages and thousands of queries, exhaustive human annotation of every query–page pair (tens of millions of pairs) is computationally and economically impossible. ViDoRe V3 deploys a rigorous **"Recall-First VLM Sieve + Human Expert Final Adjudication"** collaboration funnel:

1. **Why Pick a 32%-Precision Model Over an 81%-Precision Model (Table 16)**: The authors first benchmark candidate pre-filters on 697 human-labeled ViDoRe v2 query–page pairs (103 positives / 594 negatives):
   - `Gemini-2.5-Flash`: High Precision at **81%**, but Recall only **78%** (permanently losing ~22% of true relevant pages);
   - `Qwen2.5-VL-32B-Instruct`: Precision only **32%**, yet **Recall reaches 98%**!
   Because human reviewers subsequently inspect every candidate page to discard false positives, the sole first-principles objective of pre-filtering is **never dropping true positives (High-Recall Sieve)**. The team therefore selects `Qwen2.5-VL-32B-Instruct` (Figure 21 prompt outputting `fully answerable / partially answerable / unanswerable`) and discards overly broad queries matching **>30 pages**.
2. **Pre- vs. Post-Filter Distribution-Drift Audit (Tables 17–19)**: To verify the VLM pre-filter does not quietly weed out hard visual pages or complex query types, the authors audit full distributions before and after filtering:
   - **Query Type Distribution (Table 17)**: Aside from an expected drop in `Open-Ended` from 30.33% to 24.93% ($-5.41\%$, pruning overly vague unanswerable prompts), all other six types shift by $|\Delta| \le 3\%$ (e.g., `Multi-Hop` moves 8.27% → 8.06%, virtually lossless);
   - **Query Format Distribution (Table 18)**: `Instruction` $-0.83\%$, `Keyword` $-2.49\%$, `Question` $+3.32\%$;
   - **Modality Distribution (Table 19)**: Relevant pages contain 55.52% text (corpus baseline 54.10%), 21.20% tables (baseline 15.81%), and 23.28% graphical elements (baseline 30.09%, slight dip explained by excluding decorative logos), confirming complex visual content is not systematically filtered out.
3. **Expert Qualification, Pilot Calibration & Tiered Multi-Human Annotation (Appendix C)**: All 76 annotators hold at least a bachelor's degree in the target domain, industry experience, native-level fluency, and RAG/VQA annotation experience, overseen by 13 senior QC experts. Before full-scale launch in each domain, the team runs a **100%-QC pilot of several hundred queries** to refine guidelines and calibrate inter-annotator agreement and time budgets. Production effort scales with query complexity:
   - Simple extractive queries: `≥1 annotator + 1 reviewer`;
   - Complex non-extractive queries: `≥2 annotators + 1 reviewer`;
   - A page is retained as relevant only if endorsed by "1 annotator + 1 reviewer" or "≥2 annotators" on a three-tier ordinal scale (`0=Not Relevant / 1=Critically Relevant / 2=Fully Relevant`), jointly annotated with free-form pixel bounding boxes and 7 modality tags (`Text / Table / Chart / Infographic / Image / Mixed / Other`).
4. **Evidence-Grounded VLM Synthesis of Multi-Annotator Reference Answers (Figure 22)**: Because independent experts often emphasize complementary facets or make occasional minor omissions on complex queries, `Qwen2.5-VL-32B-Instruct` receives the verified relevant page images alongside all annotator answers and outputs strict JSON (per-annotator `answer_correctness`, `reasoning`, and `reformulated_answer`, strictly prohibiting external knowledge) to produce a single gold answer. Auditing fidelity with an independent judge (**GPT-5.2**) confirms **86.3%** of synthesized answers are informationally identical to at least one annotator's original answer (meaning the VLM largely acts as a high-fidelity "best-answer selector"); manual inspection of the remaining 13.7% divergent cases finds the merged version superior in most instances (combining complementary facts from two partial answers or fixing a verifiable single-annotator slip).
5. **Cross-Lingual Expansion**: Keeping EN/FR source documents untouched, `Qwen3-235B-Instruct` translates all 3,099 queries into English, French, Spanish, German, Italian, and Portuguese (Figure 26 prompt explicitly preserves formatting and domain acronyms), creating a rigorous cross-lingual retrieval evaluation.

---

## 3. End-to-End Experimental Results & Fine-Grained Bottleneck Analysis

### 3.1 Retrieval Plane: Visual Multi-Vector Leads First-Stage, Text Reranker Overtakes All (Tables 1–2, 9–11)

Across 10-domain macro-averaged cross-lingual retrieval (NDCG@10; text retrievers take page-level Markdown parsed by NeMo Retriever—the authors footnote that intra-page chunking or appended image captions did not improve results, so the clean page-level pipeline is reported), the core landscape is:

| Retrieval Pipeline / Model | Architecture & Modality | Params | 10-Domain Cross-Lingual Avg | EN Monolingual Avg (7 Domains) | FR Monolingual Avg (3 Domains) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **ColEmbed-3B-v2** | Visual · Late-Interaction Multi-Vector | 3B | **59.8** | **66.0** | **54.6** |
| Jina-v4 (visual) | Visual · Multi-Vector | 3B | 57.6 | 63.9 | 54.0 |
| ColNomic-7B | Visual · Multi-Vector | 7B | 57.4 | 63.0 | 54.5 |
| ColEmbed-1B | Visual · Multi-Vector | 1B | 55.6 | 64.3 | 52.4 |
| Nomic-7B (visual) | Visual · Single-Vector Dense | 7B | 49.0 | 57.3 | 49.5 |
| Qwen3-Embedding-8B | Text · Single-Vector Dense | 8B | 51.0 | 56.6 | 47.9 |
| Jina-v4 (textual) | Text · Multi-Vector | 3B | 50.4 | 56.7 | 50.7 |
| BM25S | Text · Sparse Lexical | - | 20.3 | 53.0 | 44.4 |
| **Jina-v4 (text) + `zerank-2`** | Text Retrieval + Text Reranker | 3B + Rerank | **63.6 (+13.2)** | — | — |
| Jina-v4 (visual) + `jina-reranker-m0` | Visual Retrieval + Visual Reranker | 3B + Rerank | 57.8 (+0.2) | — | — |

Four crisp engineering patterns emerge:
1. **Visual Multi-Vector Decisively Beats Text & Single-Vector Models at Matched Scale**: Even 1B `ColEmbed-1B` (55.6) handily beats the strongest 8B text single-vector model `Qwen3-Embedding-8B` (51.0); sharing the same backbone, multi-vector `ColNomic-7B` (57.4) leads single-vector `Nomic-7B` (49.0) by +8.4 points.
2. **Sharp Modality Divergence at the Reranking Stage (Table 2)**: Stacking the strong text reranker `zerank-2` atop `Jina-v4 textual` boosts the 10-domain average by **+13.2** to **63.6** (Finance-EN +20.8, CS +17.8, Telecom +15.2), overtaking every pure visual retriever. In contrast, the visual reranker `jina-reranker-m0` yields just **+0.2** overall and **regresses on 4 datasets** (Finance-FR -6.3, HR -3.5, Energy -2.3, Finance-EN -0.1), highlighting how immature multilingual visual rerankers currently are.
3. **Deduplicated Visual + Text Union Consistently Beats Either Modality Alone (Table 11)**: Taking the deduplicated union of Jina-v4 visual top-5 and text top-5 (averaging 7.35 unique pages) achieves unordered **F1@10 = 30.2**, outperforming pure visual (27.8) and pure text (25.0) across almost all 10 domains.
4. **Cross-Lingual Tax**: Across the 6 query languages, `ColEmbed-3B-v2` peaks on English (60.8) and dips lowest on German (57.9), sitting 2–3 points below monolingual scores overall (while lexical BM25S collapses from 53.0 monolingual EN to 20.3 cross-lingual).

### 3.2 Fine-Grained Failure Diagnosis: Independent Bottlenecks of Query Type, Modality & Cross-Page Dispersion (Figs 5–7, Tables 13 & 15)

Using rigorous regression and residual diagnostics, the paper dissects `ColEmbed-3B-v2`'s failure modes:
- **Query Type & Format Hierarchy (Figure 5)**: `Boolean` (70.3) > `Numerical` (65.8) > `Extractive` (65.4) > `Compare-contrast` (59.9) > `Enumerative` (59.7) > `Multi-hop` (53.9) > **`Open-ended` (48.1)**; by format, `Question` (61.7) > `Keyword` (60.1) > **`Instruction` (57.1)**.
- **Modality Hierarchy & Additive Independence Test (Table 15 & Figures 13–14)**: `Text` (59.3) > `Chart` (56.3) > `Infographic` (55.2) > `Table` (53.9) > `Other` (50.8) > `Image` (49.3) > **`Mixed` multimodal pages (45.1, lowest)**. Because tables co-occur 2.15–2.2× more often with numerical queries and images with open-ended queries, the authors fit an additive main-effects model without interaction terms and find almost all residuals stay within ±5pp (Figure 14), confirming that **visual-modality difficulty and query-reasoning difficulty stack approximately independently**.
- **Stratified Linear Regression of Cross-Page Dispersion Decay (Figure 7 & Table 13)**: As relevant page count increases from 1 page to 20+ pages, NDCG@10 plunges from **76.4 to 39.0** (1p: 76.4 → 2p: 64.7 → 3p: 60.5 → 4p: 58.7 → 5–9p: 48.5 → 10–19p: 41.2 → 20+p: 39.0). Fitting separate OLS regressions $\text{NDCG@10} = a \cdot P + b + \epsilon$ per query type shows that apart from `Open-ended` (lowest intercept 0.577, slope $-0.0129$) and `Enumerative` (intercept 0.669, slope $-0.0172$), which are dominated by inherent synthesis difficulty, the remaining five query types share a remarkably uniform slope of **$a \approx -0.024/\text{page}$** (Boolean -0.0239, Numerical -0.0255, Extractive -0.0230, Compare-contrast -0.0247, Multi-hop -0.0237)—proving that **cross-page dispersed evidence aggregation is a structural bottleneck independent of query type**.

### 3.3 End-to-End Generation & Visual Grounding Results Overview (Tables 3–4, 20–22)

1. **6-Model Closed-Book Stratification & End-to-End Generation (Tables 3 & 22)**: Six closed-book LLMs answer queries without documents; any query solved by at least one model is tagged `Easy` (**48.6%** overall; CS reaches 86.5%, Physics 86.4%), while queries missed by all six are tagged `Hard` (Finance-FR 70.0%, Finance-EN 68.3%, Energy 67.5% Hard). On the Hard subset with Gemini 3 Pro fixed as generator: **image context substantially outperforms text** (Oracle image **64.7%** vs. text 62.3%; ColEmbed-3B-v2 image **54.5%** vs. text 51.7%); the **hybrid retrieval pipeline** (top-5 text + top-5 visual) achieves the highest non-Oracle score at **54.7%**, still leaving **10.0 percentage points** of retrieval headroom to the image Oracle. Meanwhile `GPT-5.2` leads on Easy (78.1% vs. Gemini 3 Pro 74.1%) but slightly trails on Hard (54.1% vs. 54.5%), vividly contrasting specialized corporate/regulatory corpora against general textbooks in memorization resistance.
2. **Visual Bounding-Box Grounding Chasm (Tables 4, 20–21)**: Models emit inline XML `<bboxes image="N">...</bboxes>` evidence coordinates evaluated via zone-merged Best-Match F1. Against an inter-human ceiling of **F1 = 0.602 (IoU = 0.497)**, frontier VLMs reach only **0.089** (`Qwen3-VL-30B-A3B`) and **0.065** (`Gemini 3 Pro`); even on the high-agreement subset (human pairwise IoU $\ge 0.7$), they score just 0.311 and 0.208. Page-level alignment (Table 4) reveals models completely miss **26%–27%** of human-annotated pages, and qualitative audits (Appendix J) uncover frequent **off-by-one page indexing errors** and overly narrow boxes in Gemini 3 Pro versus coarse full-paragraph boxes in Qwen3-VL.

---

## 4. Limitations, Boundaries & Construction-Cost Reflections

1. **Language & Script Coverage Limits**: Although queries span 6 languages, source documents cover only English (7 domains) and French (3 domains), and all 6 query languages belong to high-resource Western European Latin-script families—excluding Chinese, Japanese, Arabic, and non-Latin or multi-directional layouts.
2. **Document Format Distribution Bias**: All corpora consist of cleanly formatted, long-form public PDFs (annual filings, textbooks, government reports, technical manuals), omitting noisy enterprise short-form artifacts (email threads, support tickets, handwritten scans, low-resolution mobile captures).
3. **Resource Barrier & Inherent Annotation Subjectivity**: Consuming 12,000 human hours + 3,000 H100 hours (~200 kg $\text{CO}_2\text{e}$) makes full replication nearly prohibitive for academic labs. Moreover, open-ended multi-hop answers and free-form bounding boxes carry intrinsic subjectivity (mean human pairwise IoU is only 0.50), requiring multi-annotator best-match protocols rather than a single rigid box to absorb granularity variance.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Eradicate Extractive Bias via "Blind-Context Clustered-Summary Query Authoring"

- **Paper Anchor**: Table 14 delivers a stunning empirical finding: authoring queries while viewing raw PDF pages (`Human+Image`) inflates retrieval NDCG@10 to **0.726**; parsing, clustering, and synthesizing single-/cross-section summaries so humans (`Human+Summary`) or LLMs (`SDG+Summary`) author queries across "7 types × 3 formats" **with raw pages hidden** brings difficulty down to **0.565 / 0.521**—with synthetic blind authoring within 0.044 of human experts.
- **Actionable Practice**: When building any knowledge-retrieval, document RAG, codebase QA, or database analysis benchmark, **never hand raw source pages/files directly to annotators or query-generation LLMs.** Adopt a standardized four-step authoring recipe:
  1. Parse the corpus into structured units with summaries, then cluster semantically related cross-document units via embeddings + density clustering (UMAP + HDBSCAN);
  2. Synthesize **single-unit + cross-unit (2–3 sources) joint summaries**, strictly balancing 1:1 single- vs. multi-source tasks and content modalities;
  3. Explicitly ban deictic references in authoring prompts ("in this text/table/figure/document"), orthogonally sample "information need × surface format (question/keyword/instruction)," and paraphrase 50% of synthetic queries to suppress lexical overlap;
  4. Reserve only a small slice (e.g., 20%–30%) for `Human+Raw` authoring specifically targeting fine-grained numeric/chart details.
- **Scope & Pitfalls**: Blind-context summary authoring can spawn plausible-sounding queries that lack complete backing evidence or turn out overly vague (just as ViDoRe V3 dropped >30-page matches and -5.4% overly broad open-ended queries). It **must** be paired with downstream high-recall evidence verification and an explicit `unanswerable` rejection gate—never admit blind-authored queries directly without grounding verification.

### 5.2 Build Large-Scale Annotation Funnels Around "Recall-First Model Sieves (98% Recall) + Drift Audits + Human Adjudication"

- **Paper Anchor**: Across 26,000 pages, ViDoRe V3 rejected `Gemini-2.5-Flash` (81% Precision, 78% Recall) in favor of `Qwen2.5-VL-32B-Instruct` (32% Precision, **98% Recall**) as its pre-filter, then published Tables 17–19 proving pre-filtering did not quietly discard complex query types or visual chart pages.
- **Actionable Practice**: Whenever candidate evidence spaces are too large for exhaustive human annotation, invert standard deployment selection rules for pre-filtering models: **optimize Recall@Threshold (target $\ge 95\%$) rather than Precision or F1**, calibrated on a small exhaustively labeled gold validation set (500–1,000 pairs) via Precision-Recall curves. Immediately after running the high-recall sieve, enforce a mandatory **pre- vs. post-filter distribution-drift audit** (query-type $\Delta$, format $\Delta$, modality/difficulty $\Delta$) to guarantee hard tasks were not silently amputated.
- **Scope & Pitfalls**: At 32% precision, roughly two-thirds of human-reviewed pages are negatives, inflating labor costs (a primary driver of ViDoRe V3's 12,000 hours). Pair high-recall sieves with a **hard per-query candidate cap** (e.g., dropping >30-page broad queries) and difficulty-tiered staffing (1 annotator + 1 reviewer for simple extractive items; 2 annotators + 1 reviewer for complex multi-hop items) to concentrate expert hours on high-value tasks.

### 5.3 Run Early "Closed-Book Memorization Probes" During Corpus Selection to Avoid Textbook Traps

- **Paper Anchor**: Table 22 reveals stark memorization disparities across domains: open textbooks and university slides (`Computer Science` 86.5% Easy, `Physics` 86.4% Easy) are overwhelmingly solvable from parametric memory without retrieval, whereas niche operational corpora (`Finance-FR` 30.0% Easy, `Finance-EN` 31.7%, `Energy` 32.5%, `HR` 36.5%) truly force reliance on external retrieval.
- **Actionable Practice**: During project scoping and corpus selection—**before** spending full annotation budgets—run a **cross-family multi-model Closed-Book Memorization Probe** on 50–100 pilot queries per candidate corpus. Channel budget toward **recently updated, institution-specific/regulatory, high-entity-density, time-sensitive numeric corpora** (corporate filings, regulatory slide decks, technical maintenance orders, freshly published technical docs; cf. sibling note [FreshStack](./freshstack.md)), and strictly cap the share of classical introductory textbooks.
- **Scope & Pitfalls**: High closed-book accuracy does not always mean the corpus was memorized verbatim during pretraining—sometimes queries are simply phrased too generically (e.g., "What is Basel III?"). Before discarding a high-Easy domain, check whether the root cause is a generic corpus or under-specified queries lacking entity and temporal anchors.

### 5.4 Synthesize Open-Ended Ground Truth via "Evidence-Grounded Multi-Annotator Merging + Independent Faithfulness Audits"

- **Paper Anchor**: On complex open-ended/enumerative/multi-hop items where experts write complementary or slightly imperfect answers, ViDoRe V3 uses `Qwen2.5-VL-32B` grounded on verified page images to emit strict structured JSON (verifying each human answer against page evidence before synthesizing without external knowledge), then audits fidelity via independent `GPT-5.2` (86.3% exact match to at least one expert) plus manual review of the 13.7% divergent items.
- **Actionable Practice**: For benchmarks beyond unique short answers (open synthesis, analytical reports, exhaustive enumerations), single-annotator ground truth drops details while naive concatenation bloats answers. Reuse ViDoRe V3's three-step protocol: (1) collect 2–3 independent expert answers; (2) run an evidence-grounded synthesis model verifying claims item-by-item into a unified gold answer; (3) run a cross-family strong model **Faithfulness Audit**, routing every item with additions or rewrites relative to human originals into a manual spot-check queue so parametric hallucinations can never sneak into gold answers.
- **Scope & Pitfalls**: Never use the same model both as an evaluated candidate and as the ground-truth synthesizer (preventing self-preference bias). Include an explicit `information_in_pages` boolean gate in the synthesis prompt so unsupported queries are rejected back to quarantine rather than filled with hallucinated ground truth.

### 5.5 Adopt an "80/20 Isomorphic Private Hold-Out + Multi-Representation Release + Pipeline-DAG Spec" for Long-Term Anti-Saturation

- **Paper Anchor**: ViDoRe V3 constructs 10 domains under one unified protocol, releases 8 commercially open-source, and holds back 2 complete domains (Nuclear, Telecom) for third-party blind evaluation by MTEB; every corpus ships in PDF/image/text formats, and `vidore-benchmark` enforces `BasePipeline` + `description.json` DAG topologies with optional latency/cost tracking.
- **Actionable Practice**: For any benchmark meant to stay viable over years, construct a **20% isomorphic private hold-out split on Day 1** using the exact same pipeline—do not wait until the public leaderboard saturates to scramble a v2. Expose raw multimodal artifacts (PDF/images/parsed text) so evaluation remains strictly **pipeline-agnostic** rather than implicitly coupled to one OCR chunker.
- **Scope & Pitfalls**: Private hold-out domains must match public domains in difficulty and linguistic distribution, and hosted blind evaluation platforms should rate-limit submissions per team and return aggregate metrics only, blocking iterative probing of private test distributions.

---

## References & Provenance

- Source collection entry: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Item 5, ViDoRe V3)
- Published paper (ACL 2026 Long Papers): [ViDoRe V3: A Comprehensive Evaluation of Retrieval Augmented Generation in Complex Real-World Scenarios](https://aclanthology.org/2026.acl-long.755/) (preprint: `arXiv:2601.08620`)
- Official blog & MTEB leaderboard: [Introducing ViDoRe V3 (HuggingFace Blog)](https://huggingface.co/blog/QuentinJG/introducing-vidore-v3) · [ViDoRe (v3) MTEB Leaderboard](https://leaderboard.mteb.org/benchmark/ViDoRe%28v3%29)
- Official datasets & pipeline repo: [HuggingFace ViDoRe V3 Collection](https://huggingface.co/collections/vidore/vidore-benchmark-v3) · [illuin-tech/vidore-benchmark](https://github.com/illuin-tech/vidore-benchmark)
- Verification scope: Cross-verified ACL 2026 camera-ready PDF (`2026.acl-long.755.pdf`), arXiv HTML full text (§1–§5, Tables 1–23, Figures 1–27 including all prompts and annotation guidelines), and `illuin-tech/vidore-benchmark` repository `README.md` and `pipeline_descriptions/` schemas, confirming full consistency across all metrics, regression slopes, and inter-annotator agreement statistics.
