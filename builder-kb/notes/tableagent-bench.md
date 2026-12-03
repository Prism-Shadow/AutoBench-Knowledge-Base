---
title: 'How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild'
short_name: TableAgent-Bench
year: 2026
authors: Jingwang Huang, Jie Zhang, Haoyang Zeng, Changzai Pan, Xianjie Wu, Guanting Dong, Jiaheng Liu, Wei Zhang, Mingyu Zheng, Chunxiao Liu, Kaiwen Wei, Jiang Zhong, Jian Yang (Chongqing University, China Telecom AI, Beihang University, Renmin University of China, Nanjing University, IIE CAS)
tags:
- Task Design
- Automated Synthesis Loops
- Sandbox & Runtime
category: 05-table-qa-benchmark
one_liner: ICML 2026 multi-turn TableQA benchmark constructing 2,275 industrial tables, 1,310 dialogues across 6 topologies and 10 templates, and a 10-tool sandbox.
links:
  paper: https://proceedings.mlr.press/v306/huang26cf.html
  code: https://github.com/201983290498/TableAgentBench
  site: https://201983290498.github.io/TableAgentBench/
---

# How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild

**English** | [中文](./tableagent-bench.zh.md)

> **Executive Summary**: Most existing Table Question Answering (TableQA) benchmarks abstract the task into a "single-turn, passive, pre-localized target table" natural language understanding problem, failing to evaluate the end-to-end closed-loop capabilities demanded by real enterprise analytics: **autonomous table discovery, structural parsing, code-based computation, and multi-turn intent evolution**. Published at **ICML 2026 (PMLR Vol. 306)**, **TableAgent-Bench** reformulates TableQA as an active multi-turn agent interaction benchmark inside an open filesystem: anchored on **2,275 real-world industrial tables** (1,549 Chinese and 726 English across 6 major domains and 28 subdomains, organized into scenario-level directories averaging 4.15 tables per directory), it employs a topology-aware synthesis pipeline combining **10 analytical task templates $\times$ 6 directed dependency topologies**, followed by three-stage LLM skeleton generation, three sets of colloquial/coreference-ellipsis utterance rewrites, and two-stage quality control (automated pre-filtering + manual verification and scoring-point annotation by 25 bilingual experts, achieving Cohen's $\kappa=0.873$), yielding **1,310 multi-turn dialogues and 5,617 sub-questions** (4.29 turns on average). Alongside the dataset, the authors open-source **TAEF (Table-centric Agent Evaluation Framework)**, a sandbox environment equipped with **10 dedicated tools** (retrieval / processing / code execution). In unified evaluation across 25 frontier models, even the top-ranked **Gemini-3-Pro-Preview** reaches only **53.40%** Information Coverage (IC) and a dismal **5.00%** strict end-to-end trajectory accuracy (Avg@3), exposing a massive gap in structural comprehension, intent coverage, and cross-turn state maintenance for long-horizon multi-table agents.

---

## 1. Research Motivation & Paradigm Shift: From Passive Single-Turn TableQA to Active Multi-Turn Agentic Interaction

From early datasets like WikiTableQuestions and TabFact, to vertical-domain benchmarks such as TAT-QA, FinQA, and AIT-QA, and more recent benchmarks emphasizing complex hierarchies or multi-table joins like HiTab, TableBench, [MiMoTable](./mimotable.md), RealHiTBench, MMTU, and T2R-Bench, tabular understanding benchmarks have steadily moved closer to industrial realism—yet all remain locked inside a **Single-Turn Passive NLU** paradigm. Table 1 of the paper systematically compares 12 representative benchmarks containing industrial tables and pinpoints two unresolved construction bottlenecks:

1. **Benchmarking Challenge**: Real-world BI and enterprise data analysis is rarely an isolated one-shot query; instead, it unfolds as **multi-turn intent evolution** driven by an overarching analytical objective—subsequent follow-ups routinely depend on entities filtered in prior turns, branch out for parallel comparisons, jump across branches, or revise earlier hypotheses. At the same time, analysts confront raw directories containing dozens or hundreds of heterogeneous files rather than a single pre-selected clean table handed over by benchmark curators.
2. **Infrastructure Challenge**: Existing spreadsheet agents (e.g., SheetCopilot, SheetAgent, SheetBrain) generally lack **filesystem-level autonomous table retrieval** and struggle to stably handle non-standard merged cells, multi-sheet Excel workbooks, and interleaved sub-tables across long trajectories spanning 32K+ context windows and dozens of tool calls. The authors explicitly note that because specialized table agents cannot autonomously locate tables from directory trees or sustain long multi-turn tool chains, they had to be excluded from the baseline suite in favor of building TAEF on top of general-purpose Function Calling.

---

## 2. Three-Stage Data & Topology-Aware Multi-Turn Dialogue Construction Pipeline

The core construction principle of TableAgent-Bench is to decompose "multi-table organization," "global analytical objectives," "cross-turn logical dependencies," and "ground-truth scoring points" into a scalable, auditable three-stage closed loop:

```text
[Stage 1: Industrial Multi-Table Collection & Scenario Directory Curation]
  ├─ Sources: Public data portals (World Bank / National Bureau of Statistics / Kaggle /
  │           Beijing & Shanghai Open Data / data.gov / CSRC / CAAM)
  │           + Public table corpora (MiMoTable, WikiTQ) + Commercial industry reports + De-identified enterprise tables
  ├─ Organization: "Scenario-level folders" preserving natural physical/semantic boundaries
  │                (avg 4.15 tables/directory, avoiding arbitrary stitching of unrelated tables)
  └─ Cleaning: Manual coverage pre-screening + automated filtering of sparse/weak-structure/noisy tables
               + compliance & PII de-identification
               ──▶ 2,275 Industrial Tables (1,549 ZH + 726 EN | 6 Major Domains / 28 Subdomains)
                                        │
                                        ▼
[Stage 2: Topology-Aware Dialogue Synthesis (Task × Topology)]
  ├─ Step A: Random sampling from 10 analytical task templates
  │          (Comparison / Trend / Distribution / Attribution / Diagnosis / Ranking / Aggregation / Correlation / Forecasting / Comprehensive Report)
  ├─ Step B: Matching with 6 directed dependency topologies (Chain / Tree / Fork-Join / Star / Loop-back / Mesh)
  ├─ Step C: Three-stage multi-model skeleton generation (DeepSeek-V3.2 / GPT-5.2 / Gemini-3-Pro, 2–6 turns/dialogue)
  │           Stage 1: Plan global task + checkout_list + Mermaid topology graph
  │           Stage 2: Compress to 2–6 turns, escalate to composite metrics & cross-table reasoning
  │           Stage 3: Verify answers, bind per-turn related_table, complete global conclusion
  └─ Step D: Three utterance-augmentation prompts
             (V1: prune redundant intermediate metrics / V2: deliberately omit key constraints / V3: terse persona + ellipsis/coreference)
                                        │
                                        ▼
[Stage 3: Two-Stage Quality Control & Scoring-Point Annotation]
  ├─ Auto-Eval (DeepSeek-V3.2):
  │    • Sub-question level: table_dependency plausibility + type_difficulty (levels 0–3) + answer correctness
  │    • Global task level: total_difficulty (ratio of multi-table turns) + task_coverage (alignment with global goal)
  └─ Human Review (25 bilingual data analysts, 8h/day, $40/day, trained & screened via practical exam):
       • 4-dimensional manual audit & revision + structured "Scoring Points" annotation for key numbers/logic/trends (human-auto κ = 0.873)
           ──▶ 1,310 Multi-Turn Dialogues / 5,617 Sub-Questions (avg 4.29 turns)
```

### 2.1 Scenario-Level Multi-Table Directories & Domain Distribution

Unlike approaches that randomly bundle unrelated tables into "pseudo multi-table" sets, TableAgent-Bench strictly constructs folders along the natural semantic boundaries of source datasets (e.g., multi-sheet financial statements of a single company, multi-year statistical reports under the same bureau topic, or cohesive industry reports). At runtime, folders give the agent only a **weak structural prior** without revealing which specific tables are actually needed; the ground-truth `related_tables` used for localization evaluation are individually verified by human annotators for every turn.

The full corpus of **2,275 tables** (spanning `.xlsx`, `.xls`, and `.csv`) covers 6 major domains and 28 subdomains (Figure 3b & Table 8): **Engineering Science (31.9%)**, **Social Policy & Public Management (23.1%)**, **Business Operations (18.6%)**, **Financial Services (11.0%)**, **Consumer Lifestyle (8.1%)**, and **Macroeconomic Statistics (7.3%)**, effectively mitigating the single-domain skew toward finance or Wikipedia found in prior benchmarks. Notably, Table 7 indicates that the corpus reuses [MiMoTable](./mimotable.md) and WikiTQ as public table sources, elevating them into a more complex multi-table directory and multi-turn dialogue framework.

### 2.2 Tight Coupling of 10 Task Templates $\times$ 6 Directed Dependency Topologies

To prevent multi-turn dialogues from degenerating into "unrelated single-turn questions glued together," the authors anchor each dialogue on a global `Task` objective and formalize 6 directed dependency graph topologies governing inter-turn information flow (Appendix C.4):

| Topology Type | Dataset Share | Dependency Structure & Canonical Flow | Strongly Coupled Task Types ($\text{Lift} > 1.2$) |
| :--- | :---: | :--- | :--- |
| **Tree** | **32.88%** | Root node inspects the macro overview, then drills down along multiple independent sub-chains ($A \to B, A \to C, B \to D, C \to F$) | Most versatile; spans diverse composite analyses |
| **Fork-Join** | **27.63%** | Parallel independent data retrieval across multiple dimensions, converging at the end into a synthesized decision conclusion ($A \to D, B \to D, C \to D$) | Comprehensive reports, multi-entity comparative decisions |
| **Chain** | **24.58%** | Strictly linear progression where each turn's filtered output feeds the next turn's input ($A \to B \to C \to D$) | Trend analysis, causal attribution, correlation analysis |
| **Mesh** | **~7.0%** | Multi-branch expansion with free cross-path back-references to earlier sibling branches ($E \dashrightarrow C$) | Comparative analysis ($\text{Lift} = 1.51$) |
| **Star** | **~5.8%** | Parallel querying of multiple orthogonal attributes around a single central entity without further drill-down ($A \to B, C, D$) | Distribution analysis ($\text{Lift} = 3.47$) |
| **Loop-back** | **<1%** | Mid-chain backtracking to revise initial assumptions or parameters before resuming forward progression ($D \dashrightarrow A \to E$) | Almost exclusive to comparative analysis ($\text{Lift} = 2.22$) |
| **Hybrid / Mixed** | **1.86%** | Composite combinations of multiple local topology motifs | Distribution analysis ($\text{Lift} = 3.58$) |

Rather than taking a uniform Cartesian product of the 10 task templates and 6 topologies, the authors quantify their natural semantic affinity via the **Lift** metric (Appendix C.6):

$$\text{Lift}(T, \tau) = \frac{P(\tau \mid T)}{P(\tau)} = \frac{N_{T,\tau} / N_T}{N_\tau / N}$$

where $N = 1{,}310$, and only strongly coupled pairs with $\text{Lift} > 1.2$ are retained for visualization and structural analysis. Among the 10 task templates, **Comparative Analysis (266 instances)**, **Comprehensive Report (114 instances)**, and **Trend Analysis (83 instances)** rank in the top three. Furthermore, three heterogeneous generator models—**DeepSeek-V3.2, GPT-5.2, and Gemini-3-Pro**—are dispatched in parallel over the same table directories with varied task templates and topologies to build a redundant candidate pool for downstream selection.

### 2.3 Three Utterance-Augmentation Prompts & Two-Stage Quality Control (with Open-Source Sample Audit)

To mirror natural human follow-up behavior, the tail end of Stage 2 introduces three standalone utterance-augmentation prompts (Appendix C.8):
- **V1 (Metric Pruning & Composition)**: Removes redundant intermediate metrics that can be implicitly derived (e.g., asking directly for "export share" without prompting the agent to first compute total output and export volume) and merges scattered atomic metrics into equivalent composite indicators;
- **V2 (Deliberate Constraint Omission)**: Randomly selects 1–2 sub-questions and deliberately strips key qualifiers such as year, region, or product model (e.g., rewriting "Q1 2023 profit margin" as "What is the profit margin?") while keeping the ground-truth answer anchored to the full specification, aiming to test whether agents proactively ask users for clarification;
- **V3 (Terse Persona + Coreference Ellipsis)**: Adopts a concise analyst persona heavily injecting pronouns ("it," "the former") and omitted subjects, forcing agents to disambiguate references from conversation history.

In Stage 3, DeepSeek-V3.2 first scores every sub-question on a 4-tier difficulty scale (0 = simple lookup; 1 = filtering/sorting/aggregation or routine multi-table; 2 = derived metrics/computational reasoning; 3 = cross-table composite-metric reasoning) to prune trivial items or flawed table dependencies. Next, **25 bilingual data analysts with $\ge 1$ year of analytics experience** (bachelor's degree or above, IELTS 6.0 / CET-6, paid \$40/day, onboarded after training and practical exams, with final sign-off by senior reviewers) audit and revise items across four dimensions—table-path accuracy, task alignment, topology clarity, and factual correctness—while extracting structured **Scoring Points**, achieving **Cohen's $\kappa = 0.873$** agreement with automated screening.

**First-hand empirical audit of the open-source repository (`dataset/samples.json` & `dataset/tables/`)**: The public repository currently releases a partial subset containing **379 dialogues / 1,595 sub-questions** (356 Chinese, 23 English; averaging 4.21 turns, range 2–6 turns) paired with **251 directories and 814 table files** (383 `.csv` + 243 `.xlsx` + 188 `.xls`). Each record contains `file_path`, `task`, `design` (with `type` and `checkout_list`), `express_type` (`enhance`: 147 / `normal`: 142 / `augment`: 90), and `difficulty` (`hard`: 202 / `easy`: 177). Each sub-question carries an average of **3.69 scoring points** (ranging from 0 to 18), and the released JSON almost completely drops free-text `answer` fields (retained in only 1 item), using the `score_points` array directly as ground truth. Notably, empirical inspection reveals **35 unnormalized mixed Chinese/English string variants** in `design.type`—such as `'Tree'`, `'树形展开（Tree）'` ("Tree Expansion" with full-width parentheses), `'树形展开 (Tree)'` (spaced ASCII parentheses), `'树形展开(Tree)'` (unspaced ASCII parentheses), `'unknown'`, and `'螺旋深入式'` ("Spiral Deep-Dive")—exposing a classic data-hygiene gap from omitting strict enum schema validation during LLM synthesis.

---

## 3. TAEF Sandbox Environment & Ten-Tool Ecosystem Design

TAEF (Table-centric Agent Evaluation Framework) abstracts the runtime into a triangular **User (multi-turn questioner) — Table Agent (evaluated model) — Sandbox Environment (table file repository + ToolSet)** architecture. At task initialization, the agent receives **only the current question, conversation history, and the root directory path of the table repository**—with zero pre-filtered table lists or table summaries—and must autonomously explore, parse, and compute end to end.

### 3.1 Environment Isolation, Context Window & "Domain-Rule-Free" System Prompt

Inspecting the open-source implementation (`evaluate.py`, `env_manager.py`, `context_manager.py`, and `user_agent.py`) uncovers four core runtime mechanisms inside TAEF:
1. **Symlinked Temporary Workspace + Snapshot Rollback**: Each task worker spawns a `tempfile.TemporaryDirectory` under `/tmp/data/task_*` and uses `link_files_recursively()` to recursively symlink source table files, avoiding full file-copy overhead. Upon turn 1 startup, `EnvManager.snapshot()` records the baseline file set; after the session completes, `restore()` deletes intermediate CSVs and empty directories generated mid-run, keeping tasks free of residual file clutter;
2. **Main-Process Shared Embedding Service**: During multi-process parallel evaluation, the main process exclusively loads `Qwen3-Embedding-0.6B`, while worker subprocesses invoke embedding inference remotely over `multiprocessing` request/response queues, preventing GPU VRAM OOM caused by per-worker model duplication;
3. **32K Sliding Window + 70-Step Hard Cap**: Main experiments fix temperature $T=0$, $\text{top-p}=0.95$, random seed 42, and average over 3 runs. Context length is capped at **32K tokens** (dropping the earliest messages upon overflow while explicitly stripping orphaned `role="tool"` messages to prevent API schema errors), with `Current Question` and `Conversation History` pinned directly inside the System Prompt so the original user intent is never truncated away. Total tool calls per dialogue are hard-capped at $S_{\max}=70$;
4. **"Domain-Rule-Free" Minimal System Prompt & Stateless Code Executor**: The System Prompt (Appendix D.2) deliberately strips away the sprawling domain rule trees common in legacy spreadsheet agents, stating only the agent role, that the **code executor is stateless (no variable persistence across calls)**, that the agent should think before invoking tools in parallel, that operations must remain within absolute paths under the working directory, and that the terminal output must follow `{"answer": "...", "data_source": [...]}`. First-hand code audit of `user_agent.py` further reveals that although the repository contains `USER_Agent_PROMPT` for LLM-driven interactive follow-ups, the LLM call is commented out in actual execution (L70–83) and replaced with **direct sequential replay of `checkout_list[idx]['info_item']`**—a pragmatic trade-off that guarantees high cross-model reproducibility, yet prevents V2 "deliberate constraint omission" items from triggering real multi-turn clarification loops under the released script.

### 3.2 Ten-Tool Taxonomy Across Three Categories & Runtime Statistics

Mirroring the three-stage workflow of human analysts ("locate tables $\to$ preprocess/reshape tables $\to$ write analytical code"), TAEF integrates 10 standardized tools (Table 3 & Table 6):

| Tool Category | Tool Name | Core Functionality & Implementation Details | Call Share | Avg Calls / Trace | Error Rate |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Code Execution (CE)** | `python_executor` | Stateless Python `exec` runner pre-loaded with `pandas/numpy/math/re/datetime` | **58.00%** | 17.93 | **27.60%** |
| | `cmd_executor` | Shell command executor guarded by a high-risk regex blacklist (`rm -rf /`, `sudo`, etc.) | 6.57% | 2.48 | 1.06% |
| **Table Retrieval (EM/SR)** | `table_selector` | Vector table retrieval encoding table name + first 10 header rows + last 10 footer rows via `Qwen3-Embedding-0.6B` | 6.59% | 2.49 | 0.00% |
| | `semantic_row_retriever` | Vectorizes rows concatenated with column names for fuzzy recall of derived metrics / abstract concepts | 5.55% | 2.10 | 0.00% |
| | `grep_search` | Regex-based exact keyword and metric search across files (EM) | 5.31% | 2.01 | 0.87% |
| | `semantic_column_retriever` | Vector retrieval over table + column names for locating loosely phrased fields | 2.04% | 0.77 | 0.00% |
| **Table Processing (TP)** | `table_reader` | Quick preview of the first $N$ rows of a target table | 11.60% | 4.39 | 2.60% |
| | `xlsx_to_csv_converter` | Splits multi-sheet workbooks into `{name}_{sheet}.csv` and automatically fills merged cells | 4.08% | 1.54 | 0.57% |
| | `header_merger` | Forward/left-fills blank cells across specified `header_rows` and joins multi-level headers with `-` | 2.55% | 0.96 | 0.00% |
| | `table_decomposer` | Embedded LLM (`complex_table_parser_v2.py`) classifies Type A (merged hierarchy in data rows) vs. Type B (multi-row headers) and rewrites into normalized 2D tables | 2.34% | 0.89 | 0.00% |

Table 6 uncovers an illuminating runtime signature: **retrieval and processing tools are typically called only 1–2 times across an entire multi-turn conversation** (thanks to cross-turn context reuse), whereas **the Python executor accounts for 58.00% of all tool calls with a 27.60% error rate**. Most failures stem not from malformed tool arguments, but from writing broken column-name indexing or type-casting scripts over messy table layouts, forcing agents into iterative debugging loops (averaging 17.93 calls per trajectory) to converge on working analytical code.

---

## 4. Main Experimental Results, Ablations & Failure Modes

The paper evaluates 25 proprietary/open-source and thinking/non-thinking models under identical settings (representative results selected from Table 4; IC = Information Coverage, CQ = Content Quality out of 10, Avg@3 = strict trajectory-level all-turn pass rate, CR = completion rate within 70 steps, TRR/TRP = Table Retrieval Recall/Precision, $R_{\text{success}}$ = tool execution success rate):

| Model (Mode) | IC (%) $\uparrow$ | $\text{Avg@3}_{\text{sub}}$ (%) $\uparrow$ | CQ $\uparrow$ | Avg@3 (%) $\uparrow$ | CR (%) $\uparrow$ | $T_{\text{total}}$ $\downarrow$ | TRR (%) $\uparrow$ | TRP (%) $\uparrow$ | $R_{\text{success}}$ (%) $\uparrow$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini-3-Pro-Preview** *(Thinking)* | **53.40** | **28.25** | **6.79** | **5.00** | 100.00 | 16.37 | **85.30** | **89.10** | **94.57** |
| **Claude-Haiku-4-5** *(Thinking)* | 51.10 | 24.38 | 5.57 | 0.00 | 97.50 | 36.62 | 76.50 | 74.50 | 94.24 |
| **GPT-5** *(Thinking)* | 50.20 | 24.29 | 6.23 | **5.00** | 100.00 | **16.23** | 83.80 | 82.10 | 90.77 |
| **GLM-4.7** *(Thinking)* | 47.40 | 26.11 | 5.75 | 4.68 | 98.12 | 28.68 | 81.80 | 83.50 | 83.60 |
| **DeepSeek-V3.2-Thinking** *(Thinking)* | 46.80 | 27.12 | 6.42 | 0.00 | 100.00 | 35.25 | 74.80 | 74.60 | 89.86 |
| **Kimi-K2-Thinking** *(Thinking)* | 45.50 | 25.42 | 5.91 | **5.00** | 100.00 | 22.15 | 82.90 | 79.80 | 88.86 |
| **Qwen3-235B-A22B-Thinking** *(Thinking)* | 36.50 | 17.80 | 6.12 | 1.25 | 100.00 | 18.05 | 68.85 | 75.90 | 82.56 |
| **Tongyi-DeepResearch-30B-A3B** *(Thinking)* | 15.50 | 13.03 | 2.75 | 0.00 | 45.66 | 61.13 | 36.50 | 20.30 | 88.20 |
| **Claude-Haiku-4-5** *(Non-Thinking)* | 41.00 | 22.60 | 5.31 | 0.00 | 80.00 | 40.20 | 72.20 | 73.00 | 43.72 |
| **Qwen3-Coder-Plus** *(Non-Thinking)* | 39.70 | 18.00 | 5.56 | 2.84 | 98.30 | 31.32 | 76.90 | 79.80 | 86.85 |
| **DeepSeek-V3.2** *(Non-Thinking)* | 27.50 | 18.64 | 6.50 | 0.00 | 100.00 | 22.29 | 34.40 | 32.30 | 91.54 |
| **Qwen3-32B / 14B / 8B** *(Thinking)* | 5.30 / 5.15 / 2.75 | 1.79 / 1.61 / 1.31 | 1.47–1.71 | 0.00 | 43–84 | 35–63 | 48–55 | 55–61 | 22–67 |

### 4.1 Key Experimental Findings & Tool/Context Ablations

1. **End-to-End Reliability Cliff**: Top models routinely achieve 95%–100% CR, yet not a single model breaks **5.00% Avg@3** (sub-question exact pass rate $\text{Avg@3}_{\text{sub}} \le 28.25\%$). Across an average of 4.29 turns, even one missed table, arithmetic error, or lost state invalidates the entire trajectory. Models at 32B parameters and below collapse across the board (all below 16% IC; even the specialized deep-research model Tongyi-DeepResearch-30B scores only 15.50%).
2. **Tool-Composition Ablation & "Strong-Model Backfire" (Table 5)**: Incrementally stacking `CE -> +EM -> +SR -> +TP` on DeepSeek-V3.2, Mimo-V2-Flash, and Claude-Haiku-4-5 reveals:
   - Adding retrieval tools (EM+SR) delivers the largest accuracy and efficiency jump—for example, Mimo-V2-Flash's TRR surges from 67.30% to 79.40%, IC rises from 37.50% to 45.00%, and total steps drop from 38.31 to 29.90;
   - **Adding table-processing tools (TP), however, splits models**: it yields gains for DeepSeek-V3.2 (IC $44.90\% \to 46.80\%$) and Mimo-V2-Flash ($45.00\% \to 45.60\%$), yet **hurts Claude-Haiku-4-5** (IC $53.40\% \to 51.10\%$, $\text{Avg@3}_{\text{sub}}$ $28.25\% \to 24.38\%$, steps $32.80 \to 36.62$, TRR $80.6\% \to 76.5\%$). The authors attribute this to **functional redundancy and intermediate-file pollution**—strong coding models can already inspect and clean tables directly in Python, whereas invoking TP generates numerous intermediate CSV files that amplify candidate filename ambiguity.
3. **Interaction Budget & Context Window Trade-Offs (Figure 5)**: Fixing context at 128K and scaling the step budget from 40 $\to$ 70 $\to$ 100 lifts CR from **81.0% $\to$ 96.4% $\to$ 98.8%** and IC from **44.0% $\to$ 49.4% $\to$ 50.3%**, with sharp diminishing returns past 70 steps. Conversely, fixing the step cap at 70 and expanding context from 32K to 64K / 128K raises IC from **45.6% $\to$ 47.5% $\to$ 49.4%** while *reducing* total tool calls $T_{\text{total}}$ from **~32.9 down to ~28.0 / ~27.6**—longer windows prevent sliding-window eviction of already-read table schemas and eliminate wasteful re-reads.
4. **Four Root Failure Categories (Manual Audit of 100 Trajectories, Figure 6 & Figures 8–9)**: **Table Understanding Errors (38%)** (complex layouts triggering repeated coding errors, e.g., referencing undefined variable `all_data` across stateless Python calls and looping on `NameError`), **Question Understanding Deviations (36%)** (omitting multi-facet requirements or misinterpreting domain metrics, e.g., answering "course count statistics" when asked for "average training duration and distribution per product"), **Table Localization Errors (21%)** (deep directories or ambiguous filenames leading to wrong table selection or erroneously concatenating two toll-station tables with incompatible definitions), and **Multi-Turn Error Accumulation (5%)** (an early-turn cost-to-income ratio miscalculation carried forward as ground truth into the final optimization proposal).

**Limitations & Scope Boundaries**: Tasks currently focus on text-centric structured reading, preprocessing, and code-based analysis, excluding multimodal visual spreadsheets (screenshots, embedded charts, conditional formatting) and write operations (data entry, validation, formula writing, layout styling). In addition, GitHub currently releases only 379 of the 1,310 dialogues, with the full set pending further release.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Isolated Single-Table QA with "Scenario-Level Natural Directories + Directed Dependency Topologies" to Engineer Anti-Saturation Difficulty
- **Paper / First-Hand Anchor**: By combining natural semantic-boundary folders (averaging 4.15 tables/directory) with 6 dependency topologies (Tree 32.88%, Fork-Join 27.63%, Chain 24.58%, etc.) and Lift-coupled task templates across 1,310 dialogues, TableAgent-Bench holds top frontier models (Gemini-3-Pro, GPT-5) to **5.00% Avg@3**, decisively breaking the 80%+ saturation ceiling of legacy single-turn TableQA benchmarks.
- **Actionable Practice**: When designing enterprise analytics, deep-research retrieval, or office agent benchmarks, never stitch standalone single-table questions into pseudo-multi-turn compilations. Curate multi-file scenario directories first (retaining distractor tables and redundant versions), then generate cross-turn dependencies from explicit DAG topologies—prioritizing `Fork-Join` (cross-turn aggregation), `Tree` (hierarchical drill-down), and `Mesh` (cross-branch back-references)—and enforce a Stage 2 escalation pass injecting "composite derived metrics + cross-table joins."
- **Boundaries & Pitfalls**: Cap topological depth at **3–6 turns**; pushing past 7 turns causes minor early metric ambiguities to compound exponentially downstream. Moreover, `Loop-back` and `Mesh` graphs are prone to self-contradictory premises during LLM synthesis and demand strict human review.

### 2. Align Interactive Utterance Augmentation (V2 Constraint Omission) with the Runtime User Simulator
- **Paper / First-Hand Anchor**: Appendix C.8's `DATA AUGMENTATION PROMPT V2` specifically strips key constraints (year, region, model) to force agents to ask clarifying questions; yet first-hand inspection of `src/agents/user_agent.py` reveals that the LLM-driven UserAgent is commented out during evaluation and replaced by fixed sequential replay of `info_item`.
- **Actionable Practice**: Whenever introducing underspecified or clarification-seeking tasks in a synthesis pipeline, co-design the evaluation runtime at scoping time. If the harness uses **static deterministic replay**, disable V2 constraint omission and keep only V1 (redundancy pruning) and V3 (coreference/subject ellipsis where answers remain uniquely determined from prior turns). If evaluating clarification capability, upgrade the User Simulator into a controlled dual-role protocol holding a hidden slot ground-truth dictionary so agents asking valid clarifications receive informative replies instead of unfair penalties.
- **Boundaries & Pitfalls**: Dynamic LLM User Simulators add evaluation variance and extra API cost; best practice is splitting "well-specified multi-turn reasoning (deterministic replay)" and "ambiguity clarification (controlled slot simulator)" into two distinct benchmark subsets.

### 3. Layer Agent Toolsets Carefully and Guard Against "Intermediate-File Pollution" from Specialized Preprocessing Tools on Strong Coding Models
- **Paper / First-Hand Anchor**: Table 5 ablations show that adding regex/semantic retrieval tools (EM+SR) consistently improves table recall and step efficiency across all models, whereas adding table-processing tools (TP) causes strong coder Claude-Haiku-4-5 to drop 2.3 pp in IC (53.40% $\to$ 51.10%) and 4.1 pp in TRR because intermediate CSVs generated by TP pollute the workspace and trigger redundant calls.
- **Actionable Practice**: In data/table agent sandboxes, treat the **retrieval layer (EM regex + SR vector index) and code execution layer (Python/Shell)** as the mandatory foundation. For complex-table preprocessing helpers (`xlsx_to_csv`, `header_merger`, `table_decomposer`), enforce two engineering rules: (1) write all derived intermediate files into an isolated hidden scratch directory (e.g., `.scratch/`) physically separated from the read-only raw table directory so they never pollute `grep`/`table_selector` indices; (2) report side-by-side ablations of `CE+EM+SR` vs. the full toolset to expose heterogeneous scaffolding effects across model tiers.
- **Boundaries & Pitfalls**: When `table_decomposer` nests calls to a secondary LLM (such as the auxiliary model configured via `unimodel`), failing to pin or isolate that auxiliary model mixes the helper parser's capability directly into the evaluated agent's score.

### 4. Build High-Concurrency, Low-Overhead Sandboxes Using "Symlinked Temp Workspaces + Snapshot Rollback + Shared Embedding Service"
- **Paper / First-Hand Anchor**: `evaluate.py` and `env_manager.py` mount table corpora with zero-copy overhead via `tempfile.TemporaryDirectory` + `os.symlink`, host a single `Qwen3-Embedding-0.6B` instance in the main process serving multi-process workers over queues, and scrub derived artifacts via `EnvManager.restore()` after each session.
- **Actionable Practice**: Multi-file agent evaluation clusters can directly adopt this lightweight pattern for read-only corpus mounting and GPU VRAM sharing to slash multi-worker concurrency costs—while strictly setting source files behind `os.symlink` to read-only (`chmod a-w` or read-only bind mounts) so an evaluated agent cannot follow symlinks to mutate host source tables.
- **Boundaries & Pitfalls**: Once a benchmark permits write tasks (editing Excel workbooks, persisting local scripts), symlink mounting becomes unsafe and must be replaced with OverlayFS / Copy-on-Write container volumes to prevent cross-worker data corruption.

### 5. Enforce Schema Validation Gates & Stratified Release Governance Informed by the `samples.json` Audit
- **Paper / First-Hand Anchor**: Auditing the public `dataset/samples.json` (379 dialogues) exposed 35 unnormalized string values in `design.type` (e.g., `'Tree'`, `'树形展开（Tree）'`, `'树形展开 (Tree)'`, `'unknown'`), severe language skew in the public subset (356 ZH vs. 23 EN, far from the full corpus's 1,549:726 table ratio), and occasional sub-questions with empty `score_points` lists (minimum length 0).
- **Actionable Practice**: Place strict **Pydantic / JSON Schema gates** ahead of dataset ingestion: (1) lock topology types, task templates, difficulty tiers, and language tags to strict enums, rejecting free-text strings; (2) assert `len(score_points) >= 1` and `len(related_tables) >= 1` (or an explicit no-table-dependency flag) on every sub-question; (3) apply stratified sampling over language, domain, and topology whenever publishing partial sample subsets so public distributions track the full corpus.
- **Boundaries & Pitfalls**: Splitting `score_points` too finely (up to 18 points on a single turn) severely skews micro-weighting across questions; annotation guidelines should bound each turn to 2–6 independently verifiable atomic propositions.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 3, TableAgent-Bench)
- Official paper (ICML 2026, PMLR Vol. 306, pp. 48385–48418): <https://proceedings.mlr.press/v306/huang26cf.html> (PDF: <https://raw.githubusercontent.com/mlresearch/v306/main/assets/huang26cf/huang26cf.pdf>)
- Official open-source code & public sample dataset: <https://github.com/201983290498/TableAgentBench>
- Official project page: <https://201983290498.github.io/TableAgentBench/>
- Verification scope: Page-by-page verification of the full 34-page PMLR PDF (main text + Tables 1–8 + Figures 1–10 + all prompt templates in Appendices A–D), plus direct clone and source audit of the `TableAgentBench` repository (`evaluate.py`, `src/agents/*`, `src/tools/*`, `src/prompts/*`, `src/evaluation/*`) and empirical statistics across the released `dataset/samples.json` (379 dialogues) and `dataset/tables/` (814 table files).
