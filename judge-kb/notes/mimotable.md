---
title: 'MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning'
short_name: MiMoTable
year: 2025
authors: Zheng Li, Yang Du, Mao Zheng, Mingyang Song (Tencent Hunyuan)
tags:
- Performance & Anti-Saturation Metrics
- Judge Calibration & Alignment
- Open-Ended & Deliverable Grading
category: 05-table-qa-benchmark
one_liner: Auditing COLING 2025 spreadsheet benchmark MiMoTable across its meta-operation difficulty scale, GPT-4o single-judge risks, and TXT-vs-CI paradigm reversal.
links:
  paper: https://arxiv.org/abs/2412.11711
  code: https://github.com/jasonNLP/MiMoTable
---

# MiMoTable: A Multi-scale Spreadsheet Benchmark with Meta Operations for Table Reasoning

**English** | [中文](./mimotable.zh.md)

> **Executive Summary**: As tabular reasoning evaluation transitions from "single-table short-answer Exact Match" to "free-form responses and file deliverables over multi-scale real Excel workbooks," Tencent Hunyuan's **COLING 2025** paper **MiMoTable** (428 bilingual real workbooks, 1,719 items, 7 domains) introduces two highly instructive evaluation designs: first, a task-agnostic, cross-benchmark **six-meta-operation difficulty scale ($qs_i \in [1,4]$ and dataset difficulty $ds$)** that quantitatively explains why the same models decay monotonically from WikiSQL ($ds=1.5$) to WikiTableQuestions ($ds=2.0$) and MiMoTable-Simple ($ds=2.2$); second, a **GPT-4o hybrid LLM-as-a-Judge protocol** attempting to grade both closed-ended and open-ended responses inside a single prompt. Yet a line-by-line audit of the arXiv LaTeX source, Table 5's raw matrix, `src/*.py`, and all 1,636 released items uncovers **five cautionary Judge engineering flaws**: (1) in Table 5, `[1,2)` equals `Lookup` and `[3,4]` equals `Reasoning` verbatim across every row due to dropping `Edit`/`Visualize`; (2) GPT-4o simultaneously acts as question generator, initial answer generator, meta-operation classifier, and sole judge—introducing severe self-enhancement bias with zero reported judge-human agreement; (3) one prompt juggles 3-class discrete verdicts and `[0,1]` continuous scores without specifying `"Uncertain"` aggregation or numeric tolerances; (4) `Edit`/`Visualize` file deliverables (`.xlsx`/`.jpg`) are skipped wholesale in main experiments; and (5) `128000 / sheet_num` equal-split Markdown truncation confounds parser degradation with model reasoning capability.

---

## 1. Core Evaluation Problem: Quantifying Cross-Benchmark Difficulty & Judging Free-Form Multi-Scale Spreadsheet Responses

As LLMs expand into real office spreadsheet workflows, rule-based TableQA evaluators (string Exact Match, SQL execution equivalence, or exact cell comparison) run into two simultaneous bottlenecks:

1. **No Cross-Benchmark Difficulty Yardstick**: Legacy evaluations bucket benchmarks into four coarse tracks—TableQA, Table2Text, Table Manipulation, and Advanced Data Analysis—without explaining why, within simple-header TableQA alone, Llama-3-70B scores 82.0% on WikiSQL yet drops to 66.7% on WikiTableQuestions. Without an objective difficulty scale, evaluators can neither diagnose benchmark saturation nor fairly measure cross-benchmark generalization decay.
2. **Highly Heterogeneous Output Modalities**: Real spreadsheet reasoning spans exact figures, free-form analytical explanations (e.g., discussing relationships between loan term and monthly interest), edited `.xlsx` workbooks, and `.jpg` statistical charts. Beyond early table-specialized models like TableLlama that emit terse short spans, mainstream general LLMs (Claude-3.5-Sonnet, GPT-4o, Gemini-1.5-Pro, Llama-3.1, Qwen2) produce free-form verbose outputs, forcing evaluators toward LLM-as-a-Judge.

MiMoTable tackles these twin bottlenecks with a "meta-operation difficulty scale + GPT-4o hybrid judge" architecture, evaluated across 16 models (including both pure-text and Code Interpreter tracks for GPT-4o).

---

## 2. Mathematical Properties of the Meta-Operation Difficulty Scale & Table 5 Metric Audit

### 2.1 Six Meta Operations & Difficulty Formula

MiMoTable defines 6 mutually exclusive Meta Operations weighted across 3 grades: **Grade 1** (`Lookup`, `Edit`), **Grade 2** (`Calculate`, `Compare`, `Visualize`), and **Grade 3** (`Reasoning`—implicit inference). For each question $q_i$, a 1-shot GPT-4o classifier (`src/meta_operation_classification.py`) extracts its deduplicated operation set $OP_{q_i}$; letting $ms_{q_i} = \max(S_{q_i})$, item difficulty $qs_i \in [1, 4]$ and dataset difficulty $ds$ are computed as:

$$qs_i = ms_{q_i} + \frac{\sum_{k=1}^{K_i} s_k - ms_{q_i}}{M_{ms_{q_i}}}, \qquad M_{ms_{q_i}} = \begin{cases} 1, & ms_{q_i} = 1 \\ 6, & ms_{q_i} = 2 \\ 8, & ms_{q_i} = 3 \end{cases}, \qquad ds = \frac{1}{N} \sum_{i=1}^{N} qs_i$$

Applying this scale externally to simple-header benchmarks (Figure `ExpMetaOp`) orders them as **WikiSQL ($ds = 1.5$) < WikiTableQuestions ($ds = 2.0$) < MiMoTable-Simple ($ds = 2.2$)**. Across all five tested models spanning performance tiers (Claude-3.5-Sonnet: ~93% $\to$ ~85% $\to$ ~80%; GPT-4o-CI: ~94% $\to$ ~83% $\to$ ~81%; Gemini-1.5-Pro: ~85% $\to$ ~72% $\to$ ~63%; Llama-3-70B: 82.0% $\to$ 66.7% $\to$ ~52%; TableLlama: ~50% $\to$ ~35% $\to$ ~23%), accuracy traces a **strictly monotonic decline**, validating $ds$ as an effective explainer of historical performance gaps.

### 2.2 First-Hand Mathematical Audit: Two Strictly Collinear Metric Pairs in Table 5 & Formula Boundary Flaws

Cross-checking all 17 model rows of Table 5 against the meta-operation combinations across all 1,636 records in the public `problems.json` uncovers three quantitative anomalies easily missed on a surface read:

1. **In Table 5, `[1, 2)` equals `Lookup` and `[3, 4]` equals `Reasoning` to the exact tenth of a percentage point across all 17 rows**: for example, Claude-3.5-Sonnet posts **89.0%** in both `[1, 2)` and `Lookup`, and **63.3%** in both `[3, 4]` and `Reasoning`; GPT-4o-CI posts **81.0%** / **45.8%**; TableLlama posts **45.4%** / **9.9%**. The underlying algebra explains why:
   - To keep comparisons fair for models unable to output files, the main experiment **excluded all `Edit` and `Visualize` items** (leaving 1,521 of the 1,636 open-source items: 880 ZH + 641 EN);
   - Removing `Edit` leaves `Lookup` as the sole Grade-1 operation, so every item with $qs_i \in [1, 2)$ must be a **pure single-operation `Lookup` item** ($qs_i = 1.0$; 175 ZH + 128 EN = 303 open-source items); correspondingly, Table 5's `Lookup` column actually reports only the **pure-Lookup subset**, not all items containing `Lookup` (93.6% of the benchmark);
   - Removing both `Edit` and `Visualize` caps the numerator for any $ms = 2$ item at one remaining Grade-2 operation plus `Lookup` ($2 + 1 = 3 < 6$), forcing $qs_i \le 2.5 < 3$—which makes the $qs_i \in [3, 4]$ bucket set-identical to the subset containing `Reasoning`. **Consequently, two pairs of columns across Table 5's difficulty buckets and meta-operation slices are strictly redundant.**
2. **Multiplicity Blindness to Multi-Hop Depth**: Because the formula deduplicates operations per question, "look up a unit price and sum two values" receives the exact same `[Lookup, Calculate]` score ($qs_i = 2.17$) as "aggregate across 5 sheets, compute YoY growth, derive weighted gross margin, and rank entities," masking multi-hop compositional depth.
3. **Discontinuous Boundary Jumps & Minor Prompt Hygiene Defect**: When `Edit` is included, `[Lookup, Edit]` yields $1 + 1/1 = 2.0$, jumping across the boundary into `[2, 3)` at exact parity with pure `Calculate` ($2.0$). Additionally, in `src/meta_operation_classification.py` (L12), the definitions for `Visualize:` and `Reasoning:` are concatenated onto the same line without a newline separator.

---

## 3. GPT-4o Hybrid Judge Pipeline & Five Judge-Side Risk Audits

Synthesizing Section 4.1, Appendix Table 9, and `src/model_inference.py` / `src/performance_evaluation.py`, MiMoTable's end-to-end inference and judging flow runs as follows:

```text
Native .xlsx Workbooks (Single / Multi-Sheet / Multi-File / Multiple Tables per Sheet)
    │
    ├──▶ [Track A: Pure Text Reading (16 General LLMs, src/model_inference.py)]
    │      • pd.read_excel(path, sheet_name=None) ─▶ sheet.to_markdown()[:int(128000/sheet_num)]
    │      • Wrap with <Table>/<Sheet> XML tags ─▶ Single-turn free-form generation (official default decoding)
    │
    └──▶ [Track B: Code Sandbox (GPT-4o-CI)]
           • Upload native .xlsx directly ─▶ ReAct writes Python in Code Interpreter sandbox ─▶ Synthesize answer
                                    │
                                    ▼
[Single GPT-4o Judge (src/performance_evaluation.py)]
  Input: <Question> + <Correct Answer> (dual-expert verified, κ=0.83) + <Candidate answer>
  Single-Prompt Hybrid Verdict:
    ├─ Closed-ended items ──▶ Output "Correct" / "Incorrect" / "Uncertain"
    └─ If judge self-classifies as open-ended ──▶ Output continuous score in [0, 1] ("Do not output any other content")
                                    │
                                    ▼
                        Aggregate Accuracy (%) (excludes Edit / Visualize file deliverables)
```

Line-by-line auditing of the paper and codebase isolates **5 structural evaluation risks** that Judge architects must carefully avoid:

| Risk Category | Paper / Code Anchor | Detailed Technical Critique |
| :--- | :--- | :--- |
| **1. End-to-End Same-Model Self-Judging Bias** | §2.3 & §4.1 (GPT-4o in four roles) | GPT-4o simultaneously serves as **question generator, Code Interpreter initial-answer generator, external meta-operation classifier, and sole final Judge**. Although ground-truth answers underwent dual-expert verification ($\kappa=0.83$), the paper **never reports human agreement for the GPT-4o judge itself**, leaving stylistic and reasoning self-enhancement bias unmeasured. |
| **2. On-the-Fly Closed/Open Routing & `"Uncertain"` Black Box** | `src/performance_evaluation.py` L4 / Table 9 | `problems.json` contains **no `is_open_ended` label**; GPT-4o decides on the fly during grading whether to emit `"Correct"/"Incorrect"/"Uncertain"` or a `0–1` float. Neither the paper nor the code specifies whether `"Uncertain"` is scored 0, 0.5, or dropped from the denominator, nor defines numeric rounding or percentage equivalence tolerances (e.g., `3.13%` vs. `0.03125`). |
| **3. Missing Multimodal & File-Deliverable Evaluation** | §4.2 & `data/chinese/output_file/` | The benchmark explicitly built **182** `Edit`/`Visualize` tasks (115 in open-source Chinese, with 53 `.xlsx` and 65 `.jpg` reference deliverables and no text `answer` key), yet main experiments drop them entirely and the repository ships zero cell-state diffing or chart-evaluation scripts—creating a disconnect from the claimed four-task unification. |
| **4. Input Parsing Degradation Confounded with Reasoning** | `src/model_inference.py` L30–34 & Figure `markdown.pdf` | The text track runs `pandas.read_excel().to_markdown()` truncated equally at `128000 / sheet_num`—yet our XML scan shows **62.1% of workbooks contain merged cells (7,801 ranges)** and Chinese sheets scale up to **30,556 rows / 15 sheets**. Text models thus receive header-collapsed, tail-amputated fragments while `GPT-4o-CI` receives intact `.xlsx` binaries, making cross-track inputs fundamentally asymmetric. |
| **5. Specialized Format Isolation & Unlocked Decoding Parameters** | §4.1 & §6 Limitations | TableLlama uses its proprietary input format while the other 15 models share a single prompt under their **official default decoding parameters** (no unified `temperature=0` or multi-run averaging), amplifying variance across free-form responses graded by a single LLM pass. |

### 3.1 Dissecting Judge Prompt Behavior Across Three Real Sample Types

Testing the verbatim instructions in `src/performance_evaluation.py` (`If it is correct, output "Correct"; if it is incorrect, output "Incorrect"; if it is uncertain..., output "Uncertain". ... If the question is open-ended, give a score between 0-1...`) against three canonical sample types from `problems.json` pinpoints the fragile failure boundaries of a single hybrid prompt:

1. **Closed-Ended Exact Numerical Item** (`生产制造 表格 (594).xlsx` [Manufacturing Table 594]: *"Which sub-item has the highest comprehensive unit price?"*; ground truth: `现浇砼构件钢筋中12m内` [cast-in-place concrete component rebar within 12m], comprehensive unit price `5090元` [5,090 CNY]): if a model answers "cast-in-place concrete rebar within 12m, approx. 5,090.00 CNY" or writes "0.509 ten-thousand CNY," the judge's implicit semantic tolerance likely passes it—yet whether `5090` vs. `5088` merits `Correct` or `Incorrect` has zero explicit tolerance anchor and drifts with GPT-4o's per-call decoding mood;
2. **Open-Ended Relational Reasoning Item** (Table 2 `Reasoning` example: *"Analyze the relationship between the loan term, monthly interest, and interest."*): lacking both an explicit open-ended tag and a structured rubric, the judge must spontaneously switch to a continuous `[0, 1]` score; varied response lengths and depth invite length bias and score clustering around 0.5 / 0.7 / 0.8, undermining reproducible ranking resolution;
3. **File / Chart Deliverable Item** (115 Chinese `problems.json` items carrying `output_file_list`, e.g., *"Plot a scatter chart showing the relationship between comprehensive unit price and total cost across sub-items"*): these records carry no text `answer` field at all—only reference `.jpg`/`.xlsx` paths under `data/chinese/output_file/`—making them wholly inaccessible to the text-only judge.

---

## 4. 16-Model Evaluation Results & Deep Diagnosis of the Paradigm Reversal

Table 5 aggregates full-spectrum accuracy across 16 representative models (including both text and code tracks for GPT-4o, excluding `Edit`/`Visualize`; note the two parenthesized pairs that are identically equal across all 17 rows):

| Model | Overall | EN / ZH | Simple / Medium / Hard | `[1,2)` (= Lookup) | `[2,3)` | `[3,4]` (= Reasoning) | Compare / Calculate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude-3.5-Sonnet** | **77.4%** | **79.0%** / **76.2%** | 81.3% / **75.5%** / **72.1%** | **89.0%** | **77.1%** | **63.3%** | **79.7%** / **76.1%** |
| **GPT-4o-CI** *(Code Sandbox)* | 69.2% | 70.8% / 68.1% | **81.7%** / 67.1% / **50.8%** | 81.0% | 71.1% | 45.8% | 73.1% / 70.6% |
| **GPT-4o-TXT** *(Text Reading)* | 69.0% | 69.3% / 68.8% | 73.8% / 66.2% / **62.1%** | 85.1% | 67.6% | 53.9% | 73.1% / 64.5% |
| **Gemini-1.5-Pro** | 60.2% | 61.6% / 59.1% | 64.9% / 57.4% / 55.3% | 86.1% | 55.0% | 47.6% | 60.3% / 50.2% |
| **Llama-3.1-70B-Instruct** | 57.0% | 56.6% / 57.3% | 64.0% / 51.6% / 51.3% | 82.0% | 52.1% | 45.1% | 57.7% / 48.8% |
| **Qwen2-72B-Instruct** | 55.7% | 51.5% / 58.8% | 61.4% / 52.6% / 49.2% | 80.4% | 50.1% | 46.9% | 56.3% / 45.5% |
| **Llama-3-70B-Instruct** | 53.7% | 52.3% / 54.8% | 60.1% / 48.6% / 48.5% | 78.9% | 47.8% | 46.1% | 51.5% / 44.4% |
| **Llama-3.1-8B-Instruct** | 44.1% | 44.0% / 44.2% | 49.0% / 43.3% / 36.4% | 70.0% | 38.3% | 34.9% | 41.0% / 35.6% |
| **TableLlama** *(Table-Specialized)* | 21.1% | 23.9% / 19.1% | 25.4% / 20.0% / 14.9% | 45.4% | 16.3% | 9.9% | 15.5% / 14.4% |

Cross-slicing GPT-4o's two paradigms along "Table Difficulty $\times$ Meta Operation" (Table 5 & Figure `exp_two_approach`) vividly exposes how an overall headline tie conceals a dramatic structural inversion:

| Evaluation Slice | GPT-4o-TXT (Pure Text) | GPT-4o-CI (Code Sandbox) | Delta (CI $-$ TXT) | Diagnostic Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| **Overall** | **69.0%** | **69.2%** | $+0.2\text{ pp}$ | Headline scores nearly tie, **masking stark underlying capability divergence** |
| **Simple Table** | 73.8% | **81.7%** | **$+7.9\text{ pp}$** | On clean layouts, code execution crushes text reading on Calculate (~86.2% vs. ~66.8%) and Compare |
| **Medium Table** | 66.2% | **67.1%** | $+0.9\text{ pp}$ | Complex headers / multi-sheet layouts erode CI's grounding edge; TXT already overtakes CI on Lookup (~79.9% vs. ~70.3%) |
| **Hard Table** | **62.1%** | 50.8% | **$-11.3\text{ pp}$** | **Sharp Reversal**: Multi-sheet complex headers and multi-table sheets break code indexing; TXT beats CI across all 4 operations |
| **Calculate** | 64.5% | **70.6%** | $+6.1\text{ pp}$ | Symbolic execution inherently avoids LLM mental-arithmetic errors |
| **Reasoning** | **53.9%** | 45.8% | **$-8.1\text{ pp}$** | Global semantic reasoning needs whole-table context, whereas localized code slices lose macro perspective |

Three additional leaderboard signals merit attention: (1) **A >20-point frontier-to-open-70B gap**: Claude-3.5-Sonnet (77.4%) beats Llama-3.1-70B (57.0%) by 20.4 pp and Qwen2-72B (55.7%) by 21.7 pp; (2) **Pretraining language bias confounded by table-size asymmetry**: Claude-3.5-Sonnet favors English over Chinese (79.0% vs. 76.2%, +2.8 pp) while Qwen2-72B strongly favors Chinese over English (58.8% vs. 51.5%, +7.3 pp)—yet our corpus audit shows Chinese sheets are drastically larger (up to 30,556 rows vs. 176 rows), entangling language capability with **table-scale difficulty asymmetry**; (3) **Uniform structural failure sink**: across all 7 layouts in the Radar chart, virtually every model bottoms out on **multiple tables per sheet (`multiple tables`)**, and TableLlama's collapse to 21.1% warns that high SFT scores on clean Wikipedia single tables evaporate on real multi-scale enterprise workbooks.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Adopt the Meta-Operation Difficulty Scale ($ds$) for Cross-Benchmark Health Checks—After Fixing Collinearity & Multiplicity Blindness
- **Paper / First-Hand Anchor**: MiMoTable's $ds$ quantitatively separates WikiSQL (1.5) < WTQ (2.0) < MiMoTable-Simple (2.2) with monotonic model decay; yet our audit revealed that dropping `Edit`/`Visualize` creates two duplicate column pairs (`[1,2) == Lookup` and `[3,4] == Reasoning`) in Table 5, and deduplication hides multi-hop repetition.
- **Actionable Practice**: When auditing or accepting any tabular/data benchmark, deploy a meta-operation classifier to inspect its empirical difficulty distribution and catch "nominally hard benchmarks dominated by 1-hop Lookup." Upgrade the formula to a **weighted multiset + structural complexity composite** (counting operation multiplicity, cross-sheet/cross-table hops, and intermediate derived steps), and enforce explicit non-overlapping definitions between difficulty bins and capability slices (e.g., clearly labeling `Lookup-Only` vs. `Contains-Lookup`).
- **Boundaries & Pitfalls**: Whenever an LLM auto-tags external benchmarks for meta operations, first report classifier macro-F1 on a 100-item human-annotated audit split so classifier drift does not skew cross-benchmark $ds$ comparisons.

### 2. Strictly Ban Same-Family Self-Judging and Route Closed vs. Open Questions Through Explicit Schema-Driven Graders
- **Paper / First-Hand Anchor**: MiMoTable places GPT-4o in four roles (question writer, CI initial solver, meta-op tagger, and sole judge) while cramming closed 3-way verdicts (`Correct`/`Incorrect`/`Uncertain`) and continuous `[0, 1]` open-ended scores into one prompt (`src/performance_evaluation.py`) with no `is_open_ended` label, no numeric tolerance spec, and no judge-human calibration report.
- **Actionable Practice**:
  1. **Enforce strict separation between generation and judging**: if synthesis relies on model family A (e.g., GPT), grade with a cross-family judge B—or a cross-vendor majority-voting panel (see [TableAgent-Bench](./tableagent-bench.md)'s 3-model voting practice in this KB)—and publish judge-vs-dual-expert Cohen's $\kappa$ alongside FP/FN rates on 100–200 stratified items;
  2. **Physically route grading by explicit `eval_type` schema** (`numeric_exact` / `entity_set` / `open_rubric` / `file_artifact`): send numeric queries to deterministic extraction + relative tolerance checkers (handling raw decimals vs. percentages), and open reasoning queries to structured point-wise rubric judges. If retaining an `"Uncertain"` bucket, codify its fallback path (human review or stronger-model arbitration) rather than silently blending it into headline accuracy.
- **Boundaries & Pitfalls**: Continuous `0–1` scoring without anchored level descriptors (defining exact coverage thresholds for `0 / 0.25 / 0.5 / 0.75 / 1.0`) triggers modal clustering on favorite numbers like `0.5` or `0.8`, eroding discriminative power.

### 3. Replace Single Overall Accuracy with "Table Difficulty $\times$ Meta Operation" Cross-Sliced Heatmaps to Catch Paradigm Reversals
- **Paper / First-Hand Anchor**: GPT-4o-TXT (69.0%) and GPT-4o-CI (69.2%) differ by only 0.2 pp overall, yet slicing by "Table Difficulty $\times$ Meta Operation" exposes a massive crossover: CI leads by +7.9 pp on Simple tables while TXT dominates by +11.3 pp on Hard tables and +8.1 pp on Reasoning.
- **Actionable Practice**: Whenever benchmarking competing agent paradigms—such as long-context text reading vs. RAG vs. Python code execution vs. multimodal visual table reading—make a **2D capability heatmap (medium structural complexity $\times$ cognitive operation)** the default reporting artifact. It directly informs production routing policies (send clean tables to code execution; parse multi-sub-table sheets visually/semantically before writing code) and prevents headline ties from misallocating tooling investment.
- **Boundaries & Pitfalls**: Fine-grained 2D slicing shrinks per-cell sample sizes (e.g., only a few dozen Hard + Reasoning items); always annotate every cell with its sample count $n$ and 95% bootstrap confidence intervals to prevent over-interpreting small-sample noise.

### 4. Build Deterministic-First Automated Verifiers for `Edit` and `Visualize` Deliverables to Close the "Built-but-Untested" Gap
- **Paper / First-Hand Anchor**: MiMoTable invested substantial annotation effort into 182 `Edit` (modified `.xlsx`) and `Visualize` (`.jpg` chart) items, yet skipped all of them in main experiments for lack of automated file/visual graders—and omitted them entirely from the open-source English subset.
- **Actionable Practice**: Pair spreadsheet manipulation and visualization deliverables with two deterministic-first specialized verifiers:
  - **`Edit` Spreadsheet Verifier**: Execute inside a sandbox, recalculate all formulas via headless LibreOffice, then run a **deterministic Diff over values, formula semantics, and style attributes (font color, fill highlight, conditional formatting)** across target cell coordinates (supporting primary-key-aligned Diff when row insertion order is non-unique);
  - **`Visualize` Chart Verifier**: Deploy a **dual-track "code data-extraction check + VLM multi-dimensional rubric"**—deterministically verify that the plotted series and aggregated numbers match ground truth first, then invoke a calibrated VLM to audit chart type (scatter/line/bar), axis labels, legend, and visual legibility.
- **Boundaries & Pitfalls**: Never grade generated charts via pixel-level SSIM/PSNR similarity against reference `.jpg` images—changing a color palette or font size will unfairly assign 0 to a completely correct plot.

### 5. Audit Table Parsers, Truncation Protocols, and Decoding Stochasticity as First-Class Harness Fairness Dimensions
- **Paper / First-Hand Anchor**: `src/model_inference.py`'s `pd.read_excel().to_markdown()[:int(128000/sheet_num)]` discards critical structure across 62.1% merged-cell workbooks and clips 30,556-row Chinese sheets (versus 176-row max in English), while evaluation leaves each model on its own default sampling settings rather than locking temperature.
- **Actionable Practice**: Every multi-model tabular evaluation harness should enforce **input-fidelity and decoding-hygiene audits**: (1) log per-dataset **`truncation_rate`** and retained-cell fraction to separate "model saw the evidence and reasoned poorly" from "the answer rows were truncated before reaching the model"; (2) explicitly annotate input-modality differences (lossy Markdown approximation vs. raw `.xlsx` binary) when comparing text and code tracks so paradigm conclusions are not skewed by parser loss; (3) lock deterministic decoding (`temperature=0`) uniformly or report means and standard deviations over $k \ge 3$ independent runs.
- **Boundaries & Pitfalls**: Some reasoning APIs enforce fixed non-zero temperatures; rather than ranking thin score gaps off a single noisy rollout, mandate multi-run `Avg@k` evaluation and disclose run-to-run variance.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 4, MiMoTable)
- Official paper (arXiv 2412.11711 / COLING 2025 Main Conference `2025.coling-main.173`): <https://arxiv.org/abs/2412.11711> · <https://aclanthology.org/2025.coling-main.173/>
- Official open-source code & dataset repository: <https://github.com/jasonNLP/MiMoTable>
- Verification scope: Line-by-line verification of the arXiv LaTeX source `coling_latex.tex` (including Tables 1–9, Eq. 1–6, and exact values across all figures), plus line-by-line audit of `src/meta_operation_classification.py`, `src/model_inference.py`, `src/performance_evaluation.py`, all 1,636 `problems.json` entries, and raw XML structural statistics across all 501 `.xlsx` workbooks in `jasonNLP/MiMoTable`.
