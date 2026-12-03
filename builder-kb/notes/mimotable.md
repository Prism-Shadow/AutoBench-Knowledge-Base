---
title: 'MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning'
short_name: MiMoTable
year: 2025
authors: Zheng Li, Yang Du, Mao Zheng, Mingyang Song (Tencent Hunyuan)
tags:
- Task Design
- Difficulty & Anti-Saturation
- Ground Truth & Reference Solutions
category: 05-table-qa-benchmark
one_liner: Tencent Hunyuan COLING 2025 bilingual spreadsheet benchmark featuring 428 real workbooks, 1,719 items, and a six-meta-operation difficulty scale.
links:
  paper: https://arxiv.org/abs/2412.11711
  code: https://github.com/jasonNLP/MiMoTable
---

# MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning

**English** | [中文](./mimotable.zh.md)

> **Executive Summary**: Most existing table reasoning benchmarks rely on Wikipedia-sourced "single-file, single-sheet, single-row simple header" tables and silo evaluation across four separate task tracks—TableQA, Table2Text, Table Manipulation, and Advanced Data Analysis—failing both to capture the multi-scale complexity of real enterprise Excel workbooks and to quantify difficulty gaps across datasets sharing the same nominal task label. Published at **COLING 2025** by Tencent Hunyuan, **MiMoTable** breaks both bottlenecks along two orthogonal axes—multi-scale real spreadsheets and a meta-operation difficulty yardstick: it curates **428 bilingual Chinese/English real-world Excel workbooks** across **7 industry domains** (spanning complex hierarchical headers, multi-sheet workbooks, multi-file bundles, and multiple tables per sheet, evenly balanced across Simple / Medium / Hard tiers) and formalizes **6 orthogonal Meta Operations** (Lookup, Edit, Calculate, Compare, Visualize, Reasoning) paired with a continuous $[1, 4]$ difficulty formula. Using GPT-4o with Code Interpreter generation, multi-run majority voting, and double-blind verification by 10 bilingual experts (Cohen's $\kappa = 0.83$), it produces **1,719 (workbook, question, answer/file deliverable) triplets** (whose public table corpus was later reused by [TableAgent-Bench](./tableagent-bench.md)). Across 16 mainstream LLMs, top-ranked **Claude-3.5-Sonnet** achieves only **77.4%** accuracy, and experiments uncover a striking **"Text-Reading (TXT) vs. Code Interpreter (CI) Performance Reversal"** across table complexity—GPT-4o-CI reaches 81.7% on Simple tables but plunges to 50.8% on Hard tables, trailing pure text reading (62.1%) by 11.3 percentage points.

---

## 1. Research Motivation: "Multi-Scale Distortion" & "Task-Label Blindness" in Real-World Spreadsheets

Although LLMs have steadily climbed leaderboards on WikiTableQuestions (WTQ), WikiSQL, FeTaQA, ToTTo, HiTab, DAEval, WikiTableEdit, and Text2Analysis, the authors' systematic survey (Table 3) highlights two foundational blind spots in existing benchmark construction:

1. **Severely Idealized Table Structures**: Aside from HiTab and AIT-QA partially addressing hierarchical headers, nearly all legacy benchmarks restrict themselves to flat 2D matrices ("single file + single sheet + single table + single-row simple header"), sidestepping structures ubiquitous in real office Excel files: **multi-level merged-cell headers, linked multi-sheet reports, multi-file periodic summaries, and multiple sub-tables arranged side-by-side or stacked inside a single worksheet**. Moreover, individual benchmarks typically test only one or two of the four canonical task types, lacking unified evaluation on a shared corpus.
2. **Coarse Task Labels Hide Intra-Task Difficulty Gaps**: Both WikiSQL and WikiTableQuestions fall under simple-header TableQA, yet Llama-3-70B's accuracy differs by more than 15 percentage points between them (82.0% vs. 66.7%)—because WikiSQL covers only SQL-expressible queries whereas WTQ demands harder cross-row calculations and comparisons. Grouping benchmarks purely by coarse task names neither explains intra-task performance spreads nor enables cross-task difficulty calibration.

---

## 2. Multi-Scale Spreadsheet Taxonomy & Six-Meta-Operation Difficulty Modeling

### 2.1 Four-Dimensional Multi-Scale Spreadsheet Taxonomy & Balanced Three-Tier Distribution

MiMoTable classifies real-world spreadsheets into 7 structural configurations along four axes—**header type (simple vs. complex hierarchical)**, **sheet count (single vs. multiple)**, **file count (single vs. multiple, where multi-file groups bundle 2–5 related `.xlsx` files)**, and **tables per sheet (single vs. multiple)**—mapping them into three balanced structural difficulty tiers (Table 1 & Table 4):

| Table Difficulty Tier | Share | Structural Configuration | # Workbooks / Bundles | Core Structural Challenge |
| :--- | :---: | :--- | :---: | :--- |
| **Simple** | **33.6%** | Single file + Single sheet + Simple header | 144 | Standard single-row / single-column 2D matrix |
| **Medium** | **32.5%** | Single file + Single sheet + Complex header | 72 | Row/column merged cells and multi-level hierarchical headers |
| | | Multiple files (2–5) + Simple header | 37 | Cross-file entity alignment and multi-source aggregation |
| | | Single file + Multiple sheets + Simple header | 30 | Cross-sheet lookup, joins, and disambiguating similar sheets |
| **Hard** | **33.9%** | Single file + Multiple sheets + Complex header | 63 | Cross-sheet linkage compounded by hierarchical header parsing |
| | | Multiple tables on a single sheet (simple or complex header) | 50 | Irregular spatial block boundary segmentation; steepest bottleneck for all models |
| | | Multiple files + Complex header | 32 | Compound challenge of cross-file linkage + hierarchical headers |

The complete corpus of **428 workbooks / table bundles** (246 Chinese, 182 English) spans 7 real business domains (Figure `DomainDistribution`): **Construction Engineering (23%)**, **Education (16%)**, **Manufacturing (16%)**, **General Office (15%)**, **E-Commerce (11%)**, **Finance (10%)**, and **Accounting (9%)**.

### 2.2 Six Meta Operations & the $[1, 4]$ Continuous Difficulty Formula

To unify the four legacy task tracks (TableQA, Table2Text, Table Manipulation, Advanced Data Analysis) and quantify difficulty across benchmarks, MiMoTable decomposes every table query into 6 non-overlapping atomic Meta Operations grouped into 3 cognitive grades (Table 2 & Figure `OperationDistribution`):

```text
  [Grade 1: Basic Grounding & Editing]   [Grade 2: Logical Ops & Presentation]   [Grade 3: Implicit Reasoning]
  ├─ Lookup (1,609 items, 93.6%)         ├─ Calculate (926 items, 53.9%)         └─ Reasoning (258 items, 15.0%)
  └─ Edit   (   78 items,  4.5%)         ├─ Compare   (613 items, 35.7%)            (inferring causal/trend/pattern
                                         └─ Visualize (104 items,  6.1%)             conclusions not explicitly stated)
         │                                           │                                        │
         ▼ Arbitrary compositions map seamlessly to all four legacy tasks:
  • TableQA ◄── Lookup + Compare + Calculate         • Table Manipulation ◄── Lookup + Edit
  • Table2Text ◄── Lookup + Reasoning                • Advanced Data Analysis ◄── Any combination of all 6 ops
```

Let question $i$ involve a **deduplicated** sequence of $K_i$ meta operations $OP_{q_i} = [op_1, \dots, op_{K_i}]$ with corresponding grade levels $S_{q_i} = [s_1, \dots, s_{K_i}]$ ($s_k \in \{1, 2, 3\}$) and maximum grade $ms_{q_i} = \max(S_{q_i})$. Item difficulty $qs_i \in [1, 4]$ and dataset-level difficulty $ds$ are defined as (Eq. 3–6):

$$qs_i = ms_{q_i} + \frac{\sum_{k=1}^{K_i} s_k - ms_{q_i}}{M_{ms_{q_i}}}, \qquad M_{ms_{q_i}} = \begin{cases} 1, & ms_{q_i} = 1 \\ 6, & ms_{q_i} = 2 \\ 8, & ms_{q_i} = 3 \end{cases}, \qquad ds = \frac{1}{N} \sum_{i=1}^{N} qs_i$$

Here, denominator $M_{ms_{q_i}}$ is the theoretical maximum sum of grades of all remaining unique meta operations given max grade $ms_{q_i}$ (e.g., when $ms=3$, the remaining 5 operations sum to $2+2+2+1+1=8$; when $ms=2$, the remaining two Grade-2 and two Grade-1 operations sum to $2+2+1+1=6$). This guarantees that **the highest-order operation governs the integer digit while auxiliary composite operations control the fractional part**. Across all 1,719 items, difficulty falls into $[1, 2)$ for **18.1% (311 items)**, $[2, 3)$ for **66.9% (1,150 items)**, and $[3, 4]$ for **15.0% (258 items)**, yielding an identical average difficulty of **$ds = 2.2$** across Chinese, English, and the combined dataset.

### 2.3 Dissecting Real Triplets & Multimodal Deliverables

Figure 1 of the paper (`Inbound and Outbound Management Details Form`—a single-file, multi-sheet **Hard Table** featuring two-level merged headers `Inbound Details` / `Outbound Details`) demonstrates how one complex workbook spawns cross-task, cross-modality triplets via distinct meta-operation combinations:

| Task Modality | Sample User Question | Meta-Operation Set | Difficulty $qs_i$ | Ground-Truth Deliverable |
| :--- | :--- | :--- | :---: | :--- |
| **TableQA (Single Lookup)** | *What is the product code of product 1?* | `[Lookup]` | $1.00$ | Plain text (`CP-001`) |
| **Table Manipulation** | *Highlight the "Product Name" column in red.* | `[Lookup, Edit]` | $2.00$ | Edited & styled `.xlsx` file |
| **Visualization** | *Draw a line chart to visualize inbound quantity of different products.* | `[Lookup, Visualize]` | $2.17$ | Generated line chart `.jpg` image |
| **Complex Calc + Compare (Open-Source ZH Example)** | *Which sub-item has the highest comprehensive unit price?* (`生产制造 表格 (594).xlsx`, Manufacturing Table 594, complex header) | `[Lookup, Calculate, Compare]` | $2.50$ | Text conclusion + figure (`现浇砼构件钢筋中12m内` [cast-in-place concrete rebar within 12m], `5090元` [5,090 CNY]) |

This "one-workbook, multi-operation derivation" paradigm sharply amplifies reuse value from costly real-world Excel collection while aligning read/write, statistical, reasoning, and visualization evaluation on a common data substrate.

---

## 3. Data Construction Pipeline, Long-Table Representation & First-Hand Audit of the Open-Source Corpus

### 3.1 End-to-End Data Production & Double-Blind Verification Loop

```text
[1. Real Excel Collection & Compliance De-Identification]
  ├─ Chinese workbooks from Baidu Wenku, English from Google Search (all native .xlsx);
  │  randomly sample single tables to assemble 2–5 file bundles
  └─ Manual removal of garbled/noisy/non-tabular files ─▶ GPT randomly replaces PII (names/phones/addresses)
     while preserving headers ─▶ Legal compliance review
                                    │
                                    ▼
[2. Meta-Operation-Guided Question Generation & Two-Round QC]
  ├─ Serialize table contents into XML + Markdown ─▶ Prompt GPT-4o to batch-generate questions across diverse
  │  meta-operation combinations (enforcing cross-sheet / cross-file reasoning for multi-sheet / multi-file items)
  ├─ Pilot-generate 50 items, manually diagnose flaws & refine prompt ─▶ Full generation followed by GPT-4o
  │  self-check on relevance/meta-ops + manual pruning of poor items
  └─ Output: 1,719 questions (1,048 ZH + 671 EN)
                                    │
                                    ▼
[3. Code Interpreter Ground-Truth Synthesis + Majority Voting + Dual-Expert Annotation]
  ├─ Feed native .xlsx directly to GPT-4o with Code Interpreter plugin; execute Python to produce text answers /
  │  edited Excel files / chart images
  ├─ Three-tier quality gate: (1) reject immediately on code execution error; (2) take majority vote across multiple
  │                           runs and discard items with complete disagreement;
  └─                          (3) 10 data analysis experts (5 native ZH + 5 native EN) double-blind verify and correct
                                  every item, achieving Cohen's κ = 0.83
```

### 3.2 Long-Table Serialization & First-Hand Empirical Audit of `jasonNLP/MiMoTable`

**Long-Table Serialization & Truncation Mechanism**: Inspecting `src/model_inference.py` and Figure `markdown.pdf` shows that for pure-text LLMs (non-Code-Interpreter track), MiMoTable introduces no dedicated structural table compressor; instead, it reads each sheet via `pandas.read_excel(file_path, sheet_name=None)` into Markdown, wraps it in `<Table><Table Name>...</Table Name><Table Content><Sheet><Sheet Name>...</Sheet Name><Sheet Content>...</Sheet Content></Sheet></Table Content></Table>` XML tags, and applies an **equal-split hard character truncation of `per_sheet_len = int(128000 / sheet_num)`**. Figure `markdown.pdf` vividly illustrates the structural devastation of this flattening—in a Product Sales Analysis workbook where `Product 1 / 2 / 3` span 4 columns and vertical categories `Necklace Set / Pendant` span 4–5 rows, Markdown conversion fills cells with `||||` blanks that even humans struggle to realign, directly causing downstream row/column misalignment in LLMs.

**Full-Corpus Audit of the Open-Source `data/` Directory**: Parsing every entry in `problems.json` and inspecting the raw XML of all **501 `.xlsx` files on disk** (zero parse errors) reveals several first-hand structural characteristics not detailed in the paper:

| Audit Dimension | Chinese Subset (`data/chinese`) | English Subset (`data/english`) | Builder-Side Structural Insight |
| :--- | :---: | :---: | :--- |
| **Public Question Count (Paper Claim)** | **995** (1,048) | **641** (671) | Open release contains 1,636 items (83 fewer than paper); recomputing Eq. 3–5 difficulty across all 1,636 items shows **0 discrepancies** |
| **Disk `.xlsx` Files / Unique Table Bundles** | 295 files / 242 bundles | 206 files / 174 bundles | 501 files total (since multi-file bundles hold 2–5 files each, mapping to 416 logical table bundles) |
| **Workbooks with Merged Cells** | **63.1%** (186/295; 5,060 merged ranges) | **60.7%** (125/206; 2,741 merged ranges) | Over 60% of real workbooks contain merged cells (7,801 ranges total), validating high-density hierarchical header realism |
| **Multi-Sheet Share / Max Sheets** | 24.1% (71/295) / max **15** sheets | 20.9% (43/206) / max **5** sheets | Chinese workbooks exhibit substantially deeper cross-sheet structure than English ones |
| **Row Scale (Median / P90 / Max)** | 26 / 142 / **30,556 rows** (up to 256 cols) | 22 / 66 / **176 rows** (up to 57 cols) | Marked bilingual scale asymmetry: ultra-long/wide tables sit almost exclusively in Chinese, whereas English sheets are compact |
| **`Edit` / `Visualize` Items & Deliverables** | **115 items** (54 Edit + 71 Vis; 53 `.xlsx` + 65 `.jpg`) | **0 items** (no `output_file` directory) | File-deliverable items exist solely in Chinese, and use JSON key `output_file_list` (no text `answer` key), conflicting with `output_files` documented in README |

---

## 4. 16-Model Experimental Results, TXT-vs-CI Reversal & Difficulty-Scale Validation

The main experiment (Table 5) evaluates 16 proprietary, open-source, and table-specialized models (because most general LLMs cannot directly output modified Excel workbooks or plots, `Edit` and `Visualize` items are excluded from the main benchmark run, and GPT-4o serves as the judge):

| Model | Overall | EN / ZH | Simple / Medium / Hard | `[1,2)` / `[2,3)` / `[3,4]` | Lookup / Compare / Calculate / Reasoning |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude-3.5-Sonnet** | **77.4%** | **79.0%** / **76.2%** | 81.3% / **75.5%** / **72.1%** | **89.0%** / **77.1%** / **63.3%** | **89.0%** / **79.7%** / **76.1%** / **63.3%** |
| **GPT-4o-CI** *(Code Interpreter)* | 69.2% | 70.8% / 68.1% | **81.7%** / 67.1% / **50.8%** | 81.0% / 71.1% / 45.8% | 81.0% / 73.1% / 70.6% / 45.8% |
| **GPT-4o-TXT** *(Markdown Reading)* | 69.0% | 69.3% / 68.8% | 73.8% / 66.2% / **62.1%** | 85.1% / 67.6% / 53.9% | 85.1% / 73.1% / 64.5% / 53.9% |
| **Gemini-1.5-Pro** | 60.2% | 61.6% / 59.1% | 64.9% / 57.4% / 55.3% | 86.1% / 55.0% / 47.6% | 86.1% / 60.3% / 50.2% / 47.6% |
| **Llama-3.1-70B-Instruct** | 57.0% | 56.6% / 57.3% | 64.0% / 51.6% / 51.3% | 82.0% / 52.1% / 45.1% | 82.0% / 57.7% / 48.8% / 45.1% |
| **Qwen2-72B-Instruct** | 55.7% | 51.5% / 58.8% | 61.4% / 52.6% / 49.2% | 80.4% / 50.1% / 46.9% | 80.4% / 56.3% / 45.5% / 46.9% |
| **Llama-3-70B-Instruct** | 53.7% | 52.3% / 54.8% | 60.1% / 48.6% / 48.5% | 78.9% / 47.8% / 46.1% | 78.9% / 51.5% / 44.4% / 46.1% |
| **Llama-3.1-8B / Qwen2-7B** | 44.1% / 41.6% | 44.0 / 40.5 vs 44.2 / 42.4 | 49.0 / 45.6 $\to$ 36.4 / 35.5 | 70.0 / 70.9 $\to$ 34.9 / 35.1 | 70.0 / 70.9 $\to$ 34.9 / 35.1 |
| **TableLlama** *(Table-Specialized)* | 21.1% | 23.9% / 19.1% | 25.4% / 20.0% / 14.9% | 45.4% / 16.3% / 9.9% | 45.4% / 15.5% / 14.4% / 9.9% |

1. **TXT-vs-CI Performance Reversal (Figure `exp_two_approach`)**: Although GPT-4o-CI (69.2%) and GPT-4o-TXT (69.0%) tie overall, bucketed slices reveal a sharp crossover—on **Simple Tables**, CI dominates TXT through exact execution on Calculate (~86.2% vs. ~66.8%) and Compare (~86.5% vs. ~77.5%); on **Hard Tables**, however, **TXT beats CI across all four operations (Lookup, Compare, Calculate, and Reasoning)**, winning 62.1% vs. 50.8% overall (+11.3 pp). Faced with multi-level merged headers, multi-sheet workbooks, and multiple tables per sheet, code-generation models fail to write valid row/column indexing and slicing logic, whereas direct text reading leverages global semantic context to interpret visual layout whenever tables fit within context;
2. **Structural Bottleneck Radar (Figure `Radar`)**: Across all 7 structural types, **multiple tables on a single sheet (`multiple tables`)** forms the deepest uniform failure sink across models, followed by "multi-sheet + complex header" and "multi-file + complex header." The table-specialized TableLlama, tightly coupled to canonical header schemas, collapses to 21.1% overall (9.9% on Reasoning), while legacy neuro-symbolic pipelines such as Binder cannot even ingest these workbooks;
3. **Cross-Benchmark Meta-Operation Scale Validation (Figure `ExpMetaOp`)**: Scoring three simple-header datasets with GPT-4o yields **WikiSQL ($ds = 1.5$) < WikiTableQuestions ($ds = 2.0$) < MiMoTable-Simple ($ds = 2.2$)**; all 5 representative models (Claude-3.5-Sonnet, GPT-4o-CI, Gemini-1.5-Pro, Llama-3-70B, TableLlama) exhibit strictly monotonic accuracy decay as $ds$ increases (e.g., Llama-3-70B: 82.0% $\to$ 66.7% $\to$ ~52%), validating meta operations as an objective cross-benchmark difficulty yardstick.

**Limitations & Scope Boundaries**: The authors note they have not yet run SFT ablations to verify transfer gains across meta operations, did not tune prompts/hyperparameters per model, left specialized long-table compression methods out of evaluation, and omitted the newly built `Edit`/`Visualize` subsets from empirical scoring.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Plan Dataset Construction Along Two Orthogonal Axes ("Table Structural Complexity $\times$ Meta-Operation Composition") Instead of Coarse Task Labels
- **Paper / First-Hand Anchor**: MiMoTable balances real spreadsheets across Simple/Medium/Hard tiers (33.6% / 32.5% / 33.9%) along four structural axes while decomposing queries into 6 graded meta operations (Eq. 3–6), cleanly quantifying the true difficulty progression across WikiSQL (1.5), WTQ (2.0), and MiMoTable-Simple (2.2).
- **Actionable Practice**: When scoping tabular, document, SQL, or multimodal data benchmarks, establish a 2D sampling matrix of **"Data-Medium Complexity $\times$ Cognitive Meta-Operations"** from day one: enforce quotas for merged headers, multi-sheet joins, cross-file bundles, and multi-table sheets on the medium axis, while explicitly allocating high-order composite targets (Grade 2–3 Calculate + Compare + Reasoning combinations) in synthesis prompts so LLM generators do not cluster on trivial one-hop Lookup queries.
- **Boundaries & Pitfalls**: MiMoTable's deduplicated formula counts each operation at most once (5-step chained computation and 1-step summation both score one `Calculate`); for deep-reasoning benchmarks, pair the meta-operation axis with a secondary depth factor tracking **reasoning hops / intermediate derived metrics**.

### 2. Leverage "Multiple Tables per Sheet + Merged-Cell Hierarchical Headers" as a Low-Cost Anti-Saturation Weapon
- **Paper / First-Hand Anchor**: First-hand XML inspection confirms 62.1% of real workbooks contain merged cells (7,801 merged ranges), and both the Radar plot and TXT-vs-CI reversal prove that `multiple tables` and `complex header` layouts shatter code-sandbox pipelines (dropping GPT-4o-CI by 30.9 pp down to 50.8% on Hard tables).
- **Actionable Practice**: When curating industrial spreadsheet corpora, never filter ingestion by "cleanly readable via a single `pandas.read_excel()` call"—that throws away the highest-signal real-world tables. Instead, retain native `.xlsx` binaries with merged cells, multi-region sub-tables, preamble title banners, and footer summaries, carving out a dedicated "messy layout / multi-sub-table" stress tier that simultaneously tests both code-driven and text-reading agents.
- **Boundaries & Pitfalls**: Real web-crawled Excel files frequently contain print-layout blank rows, embedded screenshots, or stale cached formula values (where `openpyxl(..., data_only=True)` returns `None`); enforce a pre-ingestion gate of **headless LibreOffice formula recalculation + non-empty valid-cell density checks** so broken sheets never corrupt ground truth.

### 3. Reuse the Semi-Automated Ground-Truth Funnel: "Code Interpreter Multi-Sampling + Majority Voting + Dual-Expert Blind Audit"
- **Paper / First-Hand Anchor**: For tasks involving numerical computation, file editing, and plotting, MiMoTable builds a four-stage funnel—GPT-4o Code Interpreter execution $\to$ immediate rejection on runtime error $\to$ multi-run majority vote (discarding full-disagreement items) $\to$ double-blind verification by 10 bilingual experts ($\kappa = 0.83$)—drastically cutting the cost of writing verification scripts from scratch.
- **Actionable Practice**: When constructing benchmarks with quantitative answers or file artifacts, front-load **sandbox executability** and **multi-sample self-consistency voting** as cheap automated filters, passing surviving candidates together with their executable code to domain experts for audit. Equally valuable is the paper's cold-start discipline—**pilot-generating 50 items, manually auditing failure patterns, and iterating synthesis prompts before scaling up**—which eliminates ~80% of systematic synthesis bias at minimal cost.
- **Boundaries & Pitfalls**: Repeatedly sampling Code Interpreter with the *same* model (GPT-4o) suffers from **systematic correlated errors** on complex headers (selecting the same wrong column every time while agreeing with itself). A safer upgrade is **heterogeneous dual-model cross-solving** (e.g., Claude + GPT independently writing code, or cross-checking text-reading vs. code execution) and flagging all cross-paradigm disagreements for human arbitration.

### 4. Replace Equal-Split Character Truncation with Structure-Aware Compression for Text-Track Long Tables
- **Paper / First-Hand Anchor**: `src/model_inference.py` brutally slices tables with `pd.read_excel().to_markdown()[:int(128000/sheet_num)]`, amputating trailing rows of 30,556-row Chinese sheets and 15-sheet workbooks while collapsing merged headers into ambiguous `||||` strings (Figure `markdown.pdf`).
- **Actionable Practice**: For benchmarks targeting both tool-free text LLMs and code agents, ship a **structure-preserving table serializer** in the reference toolkit: (1) parse native `.xlsx` `merged_cells` ranges and preserve parent-child hierarchy via parent-path forward-filling, HTML `rowspan`/`colspan`, or coordinate anchors (`A1:D1`); (2) when exceeding context budgets, allocate space proportionally by non-empty cell count per sheet (preserving headers + head/tail slices or `SheetCompressor`-style anchor compression) rather than dividing characters equally by sheet count.
- **Boundaries & Pitfalls**: Serialization must never overwrite or replace source files; always keep **unmodified native `.xlsx` binaries** as the canonical ground-truth corpus and decouple Markdown/HTML conversion as a swappable baseline preprocessor.

### 5. Institutionalize Bilingual Symmetry Audits & Pre-Release Schema Consistency Checks
- **Paper / First-Hand Anchor**: First-hand repository auditing exposed pronounced hidden bilingual asymmetry—Chinese tables reach 30,556 rows / 15 sheets and hold all 115 `Edit`/`Visualize` items, whereas English tables cap at 176 rows / 5 sheets with zero edit/chart tasks—alongside a field-name mismatch (`output_file_list` in JSON vs. `output_files` in README) and an undocumented 83-item drop from the paper's 1,719 items to 1,636 released items.
- **Actionable Practice**: For bilingual or multilingual benchmarks, maintain a **cross-lingual structural alignment checklist** tracking row-count quantiles, sheet counts, merged-cell prevalence, and meta-operation coverage separately per language, and run automated pre-release validators verifying README schema documentation, 100% file-reference integrity (`spreadsheet_list` and `output_file_list` open cleanly), and an explicit changelog reconciling paper counts against public releases.
- **Boundaries & Pitfalls**: Never chase bilingual symmetry by machine-translating real Chinese reports into English—translation introduces unnatural terminology and currency/accounting mismatches (subtle traces of translated Chinese contexts such as `TaobaoAffiliate` and `YoungPioneers` already surface in the English directory). True bilingual benchmarks require independent native sourcing and matched-scale stratified sampling in each language.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 4, MiMoTable)
- Official paper (arXiv 2412.11711 / COLING 2025 Main Conference `2025.coling-main.173`): <https://arxiv.org/abs/2412.11711> · <https://aclanthology.org/2025.coling-main.173/>
- Official open-source code & full dataset: <https://github.com/jasonNLP/MiMoTable>
- Verification scope: Line-by-line verification of the arXiv LaTeX source `coling_latex.tex` (main text + Tables 1–9 + Eq. 1–6 + exact values across all rendered figures), plus direct clone and source audit of `jasonNLP/MiMoTable` (`src/*.py`) and full structural XML statistics across all 1,636 `problems.json` entries and 501 `.xlsx` workbooks in `data/chinese` and `data/english`.
