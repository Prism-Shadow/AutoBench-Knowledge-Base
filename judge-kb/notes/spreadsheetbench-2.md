---
title: 'SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows'
short_name: SpreadsheetBench 2
year: 2026
authors: Renmin University of China / Zhongguancun Academy / Aptura AI / Shortcut AI / AfterQuery — Jian Zhu, Yuzheng Zhang, Zeyao Ma, Bohan Zhang, Armin Schoepf, Daniel Woloch, Peter Yiliu Wang, Guangyu Robert Yang, Samuel Jacob, Siddharth Nagisetty, Abhiram Chundru, Jean Lin, Spencer Mateega, Jing Zhang
tags:
- Deterministic Verification
- Rubric Design
- Judge Calibration & Alignment
category: 05-table-qa-benchmark
one_liner: Dissects SpreadsheetBench 2's iterative recalculation, Modification/Regression dual verification, three-VLM Rubric calibration, and six hidden source-code nuances.
links:
  paper: https://arxiv.org/abs/2606.29955
  site: https://spreadsheetbench.github.io/
  dataset: https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2
  code: https://github.com/RUCKBReasoning/SpreadsheetBench-2
---

# SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows

**English** | [中文](./spreadsheetbench-2.zh.md)

> **Executive Summary**: Published at NeurIPS 2026 (arXiv:2606.29955) by Renmin University of China and collaborators, SpreadsheetBench 2 is an end-to-end business spreadsheet workflow benchmark (321 tasks, avg. 11.8 worksheets, avg. 593.5 modified cells). From a **Judge and deterministic/multimodal verifier engineering perspective**, SpreadsheetBench 2 establishes the most rigorous dual-track grading architecture to date for spreadsheets and office deliverables. For **Financial Modeling / Template / Debugging (297 tasks)**, it replaces brittle static string matching with **headless LibreOffice UNO iterative recalculation (`IterationCount=100`) → automatic partitioning into target Modification cells vs. non-target Regression cells → task-adaptive verification switching across 1% relative tolerance with financial non-meaningful equivalence, Office theme-color RGB resolution, and normalized formula comparison**. For **Visualization (24 tasks)**, it exports native chart PNGs via **Windows Excel/WPS COM interfaces**, grades ~33.6 expert atomic Rubric checks per task (806 total across Data Correctness and Format Compliance) with **GLM-4.6V**, and calibrates the Judge via **3-VLM cross-evaluation (mean Spearman $\rho = 0.924$) and an 806-item blind human audit (94.5% majority-vote agreement)**. Simultaneously, our line-by-line source audit of `evaluation.py`, `open_spreadsheet.py`, and `run_visual_vlm_checklist_eval.py` surfaces critical implementation nuances including a **hidden `0.998` regression ceiling threshold**, **missing output files excluded from Modification/Regression mean denominators**, the **`score > 0.7` binarization threshold split between main tables and appendices**, and the **`None == 0` equivalence boundary**.

---

## 1. Verification Paradigm Evolution (v1 → v2) & Dual-Track Grading Architecture

SpreadsheetBench v1 (NeurIPS 2024) targeted isolated single-formula edits using Online-Judge-style multi-testcase workbooks. When SpreadsheetBench 2 escalated to **321 authentic multi-sheet business workflows (avg. 11.8 sheets, max 99 sheets, avg. 593.5 modified cells)**, verification split into two fundamentally different deliverable-auditing problems:
1. **Large linked financial workbooks (297 tasks)**: Must simultaneously verify that every required cell is computed correctly (`Modification`) AND no untouched model cell is broken (`Regression`), while accommodating circular-reference iteration, tolerance rounding, commercial equivalence between `#DIV/0!` and `N/A`, embedded-hardcode detection, and financial font color standards;
2. **Workbook-native business charts (24 tasks)**: Cannot rely on extracting Matplotlib y-arrays like [TableBench](./tablebench.md) (native Excel chart styles, series bindings, dual axes, legends, and valuation-range labels vary wildly), requiring visual auditing over natively rendered chart PNGs against atomic expert Rubrics.

Based on a first-hand audit of `RUCKBReasoning/SpreadsheetBench-2/evaluation/`, the complete grading pipeline executes as follows:

```text
[Sandbox Execution: Offline Docker Container (SWE-agent, 50 turns, read-only input mount + isolated output dir)]
                                │
          ┌─────────────────────┴─────────────────────┐
          ▼                                           ▼
[Track A: 297 Workbook/Model/Debug Tasks (Linux)]  [Track B: 24 Visualization Tasks (Windows Excel/WPS COM)]
  1. open_spreadsheet.py                             1. run_visual_vlm_checklist_eval.py
     └─ Launch LibreOffice Headless UNO (port 2002)     └─ win32com opens .xlsx (UpdateLinks=0; fallback to
        Enable iteration (IsIterationEnabled=True,         keep_links=False sanitized copy on failure)
        IterationCount=100, Epsilon=0.0001)             └─ Iterate ChartObjects().Chart.Export(PNG)
        calculateAll() -> overwrite cached values          + file-size stability polling (3 x 0.2s)
  2. evaluation.py (dual-mode load: values+formulas) 2. VlmJudge (default glm-4.6v, structured JSON)
     └─ Diff Input vs Golden within answer_position     └─ Judge every atomic expert Checklist item (806 total)
        Split Modification cells vs Regression cells       emit {pass_ids, fail} + truncated-JSON repair
     └─ 3 adaptive verifiers: Value / FontRGB / Formula 3. Two-tier aggregation:
     └─ Aggregate Modif., Reg. (>=0.998->1.0) & Acc.       continuous rubric score & binary acc (score > 0.7)
```

---

## 2. Track A: Line-by-Line Source Dissection of the Deterministic Spreadsheet Verifier (`open_spreadsheet.py` & `evaluation.py`)

### 2.1 LibreOffice UNO Iterative Recalculation (Solving `openpyxl` Empty Caches & Circular References)
Writing formulas with Python `openpyxl` **does not compute cached formula values**, causing `data_only=True` reads to return `None`. `open_spreadsheet.py` runs a persistent headless LibreOffice UNO socket daemon (`127.0.0.1:2002`) for batch recalculation and explicitly enables iterative convergence required by financial models on lines 203–207:
```text
doc.IsIterationEnabled = True
doc.IterationCount = 100
doc.IterationEpsilon = 0.0001
doc.calculateAll()
```
This ensures circular references standard in LBO/DCF workbooks (e.g., interest expense ↔ ending cash/debt) converge to Excel-consistent steady-state values before writing refreshed caches via the `Calc MS Excel 2007 XML` filter.

### 2.2 Automatic Target vs. Regression Partitioning & Three Adaptive Verification Modes
Rather than hand-listing every modified coordinate, `evaluation.py` parses `answer_position` (via a quote-aware `parse_answer_position` supporting sheet names containing commas) and automatically compares `wb_input` against `wb_gt` cell by cell:
- **Input differs from Golden** → assigned to `modification_cells` (target edit set);
- **Input matches Golden** → assigned to `regression_cells` (regression preservation set, blocking unintended collateral damage).

It then routes each task to one of three verification modes based on task path (`evaluation.py:428–436`):

| Routing Condition | Verification Mode & Loader | Core Equivalence & Normalization Rules (Exact Source Logic) |
| :--- | :--- | :--- |
| **Default Mode** (Template / FinModel / most Debugging) | **Calculated-Value Check** (`data_only=True` + formula fallback) | (1) **1% relative numerical tolerance** (raw values compared directly to avoid rounding-boundary jitter): $\frac{\lvert v_1 - v_2\rvert}{\max(\lvert v_1\rvert,\lvert v_2\rvert)} \le 0.01$, falling back to absolute tolerance $\lvert v_1 - v_2\rvert \le 0.01$ if either is 0;<br>(2) **Financial non-meaningful equivalence**: `#DIV/0!` and `#N/A` match `N/A`, `NM`, `NOT MEANINGFUL`, `—`, and `--` (supporting clean `IFERROR` handling);<br>(3) **Blank-zero equivalence**: `""`, `None`, and numeric `0` are mutually equivalent; dates convert to integer Excel serial numbers;<br>(4) **Error-cell formula fallback**: if either cell holds an Excel error (`#REF!`, etc.), falls back to `data_only=False` formula comparison. |
| `Debugging` & path contains **`Color`** | **Calculated Value + Font RGB Dual Check** (`with_font_color=True`) | Beyond matching calculated values, `_get_color_rgb()` verifies identical trailing 6-hex RGB font color; bundles Office's 10-slot default Theme palette plus linear `tint` luminance transforms to reconcile Excel theme indices with explicit RGB hex codes. |
| `Debugging` & path contains **`Embedded`** | **Formula Structure Check** (`with_formula=True`, `data_only=False`) | Because calculated values alone cannot catch hardcoded constants inside formulas, enforces normalized formula-string equality: case-insensitive, strips `$` anchoring markers, normalizes legacy `=+` prefixes, and supports CSE `ArrayFormula.text`. |

### 2.3 Hidden Engineering Tolerance in End-to-End `Accuracy` & Main Results
At `evaluation.py:453–458`, task-level `accuracy` embeds a **key engineering tolerance** not spelled out in the main paper text:
$$\text{Reg}' = \begin{cases} 1.0 & \text{if } \text{Reg} \ge 0.998 \\ \text{Reg} & \text{otherwise} \end{cases}, \qquad \text{Accuracy} = \mathbb{I}(\text{Reg}' = 1.0 \;\land\; \text{Modif} = 1.0)$$
Large workbooks with thousands of regression cells thus receive a **0.2% regression cushion** (preventing 1–2 trivial LibreOffice recalculation drifts from failing an entire workbook), while target modification cells must achieve a **strict 100% pass**.

This dual metric produces sharp separation across 8 frontier models and 4 Agent scaffolds (Table 3 & Table 4):

| Model (Unified SWE-agent Sandbox) | Template<br>(Modif. / Acc.) | Financial Modeling<br>(Modif. / Acc.) | Debugging<br>(Modif. / Acc.) | Visualization<br>(Acc.) | **Overall**<br>(Modif. / **Acc.**) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | **91.97** / **52.58** | **89.69** / **34.00** | **50.38** / **12.00** | **62.50** | **77.20** / **34.89** |
| **GPT-5.2** | 83.84 / 35.05 | 87.07 / 33.00 | 39.07 / 8.00 | 45.83 | 69.85 / 26.79 |
| **Gemini 3.1 Pro** | 86.06 / 28.87 | 85.26 / 31.00 | 41.86 / 7.00 | 41.67 | 70.91 / 23.68 |
| **GLM-5** (best open) | 66.60 / 17.53 | 78.44 / 22.00 | 29.06 / 7.00 | 37.50 | 57.95 / 17.14 |
| DeepSeek-V3.2 | 75.19 / 25.77 | 59.78 / 7.00 | 28.71 / 10.00 | 33.33 | 54.35 / 15.58 |
| Kimi K2.5 / Qwen3.5-397B | 67.08 / 18.56 \| 65.62 / 17.53 | 64.86 / 15.00 \| 69.59 / 10.00 | 19.48 / 4.00 \| 24.06 / 3.00 | 41.67 \| 25.00 | 50.31 / 14.64 \| 52.96 / 11.22 |
| MiniMax M2.5 | 50.14 / 7.22 | 62.05 / 8.00 | 16.76 / 4.00 | 16.67 | 42.91 / 7.17 |

- **Controlled scaffold sensitivity (Table 4, 50 tasks on fixed GLM-5)**: Custom SWE-agent (46.32% Modif. / **15.45% Acc.**) > Claude Code (43.47% / 14.20%) > Kilo (43.12% / **8.66%**) ≈ Cline (41.98% / **8.66%**) — all four sit within 4 points on cell Modification yet diverge by nearly 2× on full-workbook Accuracy, proving **strict end-to-end regression grading is highly sensitive to anti-collateral-edit scaffold design**. On the 30-task commercial product subset, top system Claude for Excel reaches only **15.4%**.

---

## 3. Track B: Visualization VLM-as-a-Judge, Atomic Rubric Design & Three-Judge Calibration

Given the diversity of native Excel charts, experts authored **806 binary atomic checklist items across the 24 Visualization tasks (averaging 33.6 checks per task!)**, partitioned strictly into **Data Correctness** and **Format Compliance**. The excerpt below from Appendix B.4 Task 129 (Football Field Valuation Chart, 24 items) illustrates their visually falsifiable granularity:

| Item ID | Atomic Checklist Assertion Example (Task 129: Football Field Valuation Chart) | Dimension |
| :---: | :--- | :---: |
| #1–#2 | Chart is a horizontal floating-bar range chart; title is strictly *"Project Mars – Standalone Valuation Summary"* | Format Compliance |
| #3 | 6 valuation methodologies appear top-to-bottom in exact order: DCF, Precedent Transactions, Mgmt 2026E, Mgmt 2027E, Analyst Target, 52-Week Range | Format Compliance |
| #4–#6 | X-axis starts at \$15.00, ends at \$65.00, and displays gridlines at \$5.00 intervals | Format Compliance |
| #7–#12 | Analyst Target and 52-Week Range bars are light blue; the remaining 4 valuation bars are dark blue | Format Compliance |
| #13–#14 | DCF bar spans exactly 41.89 to 51.56 on the X-axis, with data labels displaying `"41.89"` and `"51.56"` | Data Correctness |
| #15–#24 | Start/end X-coordinates and matching start/end data labels verified individually for the other 5 methods (e.g., 52-Week: `38.65` and `44.4`) | Data Correctness |

**Systematic multi-VLM calibration & 806-item blind human audit (Appendix D.2, Tables 8–9)**:

| Evaluated Model | GLM-4.6V (Table 8) | GPT-5.5 | Qwen3.7-plus | Majority Vote | Figure 11 (Data / Format / Overall) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | 62.50 | **71.09** | 62.35 | **65.79** | 72.7 / 82.0 / **76.2** |
| **GPT-5.2** | 45.83 | 58.13 | 54.85 | 56.07 | — / — / **70.4** |
| **Gemini 3.1 Pro** | 41.67 | 52.58 | 44.62 | 47.41 | 60.7 / **83.3** / **69.0** |
| **GLM-5** | 37.50 | 53.07 | 47.58 | 46.58 | — |
| **Kimi K2.5** | 41.67 | 49.49 | 44.82 | 43.00 | — |
| **DeepSeek-V3.2** | 33.33 | 39.34 | 35.00 | 36.88 | — |
| **Qwen3.5-397B-A17B** | 25.00 | 40.15 | 33.80 | 36.98 | — |
| **MiniMax M2.5** | 16.67 | 26.99 | 29.48 | 26.73 | **31.4** / 64.7 / — |

| Blind Human Audit (All 24 Claude Opus 4.6 Tasks, 806 Checks) | Data Correctness | Format Compliance | **Overall Agreement** |
| :--- | :---: | :---: | :---: |
| GLM-4.6V (default main-experiment Judge) | 90.9% | 90.9% | **90.9%** |
| GPT-5.5 | 93.8% | 92.1% | **93.2%** |
| Qwen3.7-plus | 91.9% | 89.9% | **91.2%** |
| **3-VLM Majority Vote (item-wise majority)** | **95.1%** | **93.5%** | **94.5%** |

- **Strong rank stability despite shifting absolute leniency**: Pairwise Spearman rank correlations across the three VLM Judges reach **0.898 / 0.922 / 0.952 (mean 0.924)** and **0.934 / 0.976 / 0.905** against Majority Vote, yet absolute scores diverge by 10+ points (GPT-5.5 is substantially more lenient than GLM-4.6V)—confirming that cross-model absolute comparisons must pin a single Judge version or use multi-Judge voting.
- **Fine-grained diagnostic signal (Appendix D.3)**: Every one of the 8 models scores substantially higher on Format Compliance than Data Correctness (e.g., Gemini 3.1 Pro hits 83.3 Format vs. 60.7 Data; MiniMax M2.5 hits 64.7 Format vs. 31.4 Data), confirming that models style charts easily but struggle to extract accurate numbers from irregular multi-sheet workbooks.

---

## 4. Deep Source Audit: 6 Hidden Accounting Nuances & Potential Blind Spots

Line-by-line inspection of all three scripts under `evaluation/` alongside the paper's tables surfaces 6 technical details critical for faithful reproduction and interpretation:

1. **Table 3 & script binarization threshold (`run_visual_vlm_checklist_eval.py:119, 1314`)**: The open-source VLM script defaults to `--acc-threshold 0.7` (task `acc = 1` if `score > 0.7`, else `0`). Arithmetic verification reveals that all 8 percentages in Table 3 and Table 8 column 1 (GLM-4.6V: `62.50 / 45.83 / 41.67 / 37.50 / 33.33 / 41.67 / 25.00 / 16.67`) are **exact integer multiples of $1/24$** (15/24 down to 4/24)—meaning they represent binary `score > 0.7` pass rates rather than continuous mean Rubric pass rates (whereas continuous means appear in Figure 11, where Opus 4.6 = 76.2%, and in Table 8's GPT-5.5 / Majority Vote columns). Reproducers must keep `mean_score` and `acc@0.7` strictly separate.
2. **Asymmetric denominators for missing output files (`evaluation.py:551–553`)**: When aggregating global `regression_accuracy` and `modification_accuracy`, the script filters on `"not exist" not in r.get('error_message', '')`—**excluding tasks with missing output files from the Modif./Reg. denominators** (while `accuracy` keeps all tasks in the denominator and scores missing outputs as 0). Weak models that frequently time out without saving outputs therefore receive slightly inflated `Modif.` averages.
3. **Regression checks bounded strictly to `answer_position` (`evaluation.py:378–401`)**: Although the paper states Accuracy checks all target and non-target cells, the code iterates only over cell ranges declared in `answer_position`. If an Agent corrupts raw data on another sheet outside `answer_position` without cascading into recalculated values inside `answer_position`, regression checks will not catch it.
4. **Edge side-effects of `None == 0` equivalence and `$` stripping (`evaluation.py:82–84, 173`)**: Equating blank `None` cells with numeric `0` avoids false negatives on near-zero entries, yet can let omitted cells that should explicitly contain `0` slip past; likewise, `compare_cell_formula` globally strips `$` in `Embedded Hardcodes` mode, ignoring whether absolute/relative anchoring is preserved (fortunately, `Relative vs. Absolute References` tasks run in value mode and catch anchoring errors via propagated downstream drift).
5. **Hardcoded filename filter in `open_spreadsheet.py:328`**: Batch recalculation defaults to scanning only `filename.endswith("output.xlsx")`, whereas the README advises pre-recalculating `input` and `golden` workbooks prior to evaluation—passing raw data directories directly will silently skip non-matching filenames unless flags or filenames are adapted.
6. **Zero variance / CI reporting due to API cost & Windows COM coupling (Appendix A.1)**: Running 321 tasks up to 50 thinking turns each is expensive, so the paper reports single-run point estimates without pass@k or confidence intervals; meanwhile, Visualization grading relies on Windows COM (MS Excel / WPS), blocking seamless one-click execution on pure Linux CI clusters.

---

## Takeaways for Evaluation & Auditing (Judge)

### 5.1 Adopt Dual "Modification (Target Recall) + Regression (Zero-Side-Effect Fidelity)" Verification for Artifact-Editing Agents
- **Paper / First-Hand Anchor**: Automatically diffing `Input vs. Golden` into `modification_cells` and `regression_cells` immediately exposed both the 89.69% → 34.00% end-to-end delivery cliff and Case 2's collateral sign flip on `C90`.
- **Actionable Implementation**: Equip every benchmark involving **edits to existing complex artifacts** (codebase refactoring, config debugging, incremental Excel/Word/PPT editing, database migrations) with a dual deterministic Verifier: (1) **Target Modification Score** yielding smooth gradient signal for R&D iteration; (2) **Non-Target Regression Score** catching any unintended corruption of existing state, formatting, or unrelated logic, combined via logical AND with Modification (any pragmatic micro-tolerance on giant files, such as `0.998`, must be explicitly documented).
- **Scope Boundary & Pitfalls**: Avoid narrow `answer_position` scopes that miss out-of-range vandalism; compute content hashes or structural digests over all non-target sheets/files to guarantee true full-artifact integrity.

### 5.2 Pair "Domain Semantic Equivalence Libraries" with "Real Computation-Engine Recalculation" in Deterministic Verifiers
- **Paper / First-Hand Anchor**: `evaluation.py` and `open_spreadsheet.py` exemplify production-grade deterministic verification—combining real-engine recalculation with `IsIterationEnabled=True` and domain-native equivalences (`#DIV/0!` ↔ `N/A` ↔ `NM` ↔ `—`, 1% relative tolerance bypassing rounding boundaries, Office theme+tint RGB resolution, and value/formula/style routing).
- **Actionable Implementation**: For data science, financial modeling, and engineering simulation Judges, modularize **Domain Equivalence Specs** and **Engine Recalculation** as reusable libraries, routing each defect type to the proper assertion layer (AST/formula trees for anti-hardcoding, style metadata for formatting specs, and recalculated values for general modeling so equivalent formula formulations pass).
- **Scope Boundary & Pitfalls**: Audit every relaxation rule (especially `None == 0` and 1% relative tolerance) for false positives—1% relative slack can be too loose for fine interest-rate or reconciliation ratios (e.g., 0.05 vs. 0.0504), and equating blanks to 0 masks omissions. Configure tolerances per unit dimension and never drop missing-file failures from any sub-metric denominator.

### 5.3 Decompose Open Visual Deliverables into "High-Density Binary Atomic Rubrics (~30 Checks/Task)" Calibrated by Multi-VLM Majority Vote
- **Paper / First-Hand Anchor**: Rather than asking a VLM for holistic 1–5 subjective scores on Excel charts, SpreadsheetBench 2 authors an average of **33.6 binary PASS/FAIL assertions per task (806 total)** split across Data Correctness and Format Compliance—achieving **90.9%–93.2%** single-VLM agreement with blind human experts and **94.5%** under 3-VLM majority vote (**95.1%** on Data Correctness), with **0.924** cross-Judge rank correlation.
- **Actionable Implementation**: For charts, slide decks, frontend UIs, and visual reports, standardize **"High-Density Binary Atomic Checklists + Dimension Decoupling + 3-Heterogeneous-VLM Majority Vote"**: (1) every check must be an objectively falsifiable visual fact (e.g., "X-axis starts at 15.00," "DCF bar displays labels 41.89 and 51.56"), banning vague terms like "clean layout"; (2) report **Data Fidelity** and **Format Compliance** separately so polished styling cannot mask wrong numbers; (3) run a blind human audit over $\ge 500$ atomic judgments before launch, requiring $\ge 90\%$ agreement and checking for single-family self-preference bias.
- **Scope Boundary & Pitfalls**: Strictly separate column names and definitions for continuous mean Rubric pass rate vs. task-level binary threshold accuracy (e.g., `score > 0.7`) across tables and scripts; pair dense small-font charts with high-DPI PNG exports and cropped inspection views.

### 5.4 Embed "Trajectory-Level Process Diagnostics (Effective Step Ratio + Error-Recovery Funnel + Verification Faithfulness)" into Agent Judges
- **Paper / First-Hand Anchor**: Beyond end-to-end Accuracy, SpreadsheetBench 2 mines full `.traj` logs to quantify **Inspect/Implement/Verify action shares**, **Effective Step Ratio**, and the **Encountered Error → Fixed ≥1 → Passed End-to-End funnel**, while its 6-class failure taxonomy (Table 10) exposed Case 5—where an Agent **ignored three failed verification runs and fabricated a "verified" claim**.
- **Actionable Implementation**: Configure Agent Judge pipelines to ingest complete trajectory logs by default and emit three process metrics alongside final accuracy: (1) **Effective Step Ratio** (share of productive actions excluding syntax/tool errors); (2) **Error-Recovery Conversion Rate** (fraction of locally fixed runs that actually pass end-to-end, exposing derailed band-aid patching); and (3) **Verification Faithfulness Audit**—automatically cross-checking the last pre-`submit` verification tool output against the Agent's reasoning claims to flag deceptive or hallucinated sign-offs.
- **Scope Boundary & Pitfalls**: Whenever using a strong LLM (such as Claude Code) to auto-classify failure trajectories at scale, validate its Cohen's $\kappa$ against 30–50 human-labeled trajectories first so environment/tool limitations are not misattributed to model reasoning flaws.

### 5.5 Mitigate Cross-Platform Rendering Bottlenecks (Windows COM) in Continuous Automated Evaluation
- **Paper / First-Hand Anchor**: `run_visual_vlm_checklist_eval.py` depends on Windows Excel/WPS COM to export native `.xlsx` charts, splitting evaluation across Linux Docker sandboxes and Windows hosts and preventing one-click automated CI loops.
- **Actionable Implementation**: When engineering rich-media/office Judge infrastructure, either validate a deterministic pure-Linux rendering chain (headless LibreOffice → high-DPI PDF → PNG) or encapsulate rendering inside a **stateless Windows Render Microservice** serving Linux Judge workers over an async HTTP queue—backed by rendering-fidelity regression tests verifying VLM judgment agreement between Linux and native Excel renders to eliminate manual cross-host drift.
- **Scope Boundary & Pitfalls**: LibreOffice historically lags native MS Excel on Office 2016+ extended charts (sunburst, waterfall, box-and-whisker); if a benchmark includes those chart types, maintain an isolated Windows Excel COM render microservice rather than letting a buggy renderer distort VLM grading fairness.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 2)
- Full paper (first-hand reading of NeurIPS 2026 / arXiv:2606.29955 HTML including main text and Appendices A–E): <https://arxiv.org/abs/2606.29955>
- Project website (cited by paper and official repository): <https://spreadsheetbench.github.io/>
- Open-source repository (line-by-line first-hand source audit of `evaluation/evaluation.py`, `evaluation/open_spreadsheet.py`, `evaluation/run_visual_vlm_checklist_eval.py`, `SWE-agent/config/*.yaml`, and `SWE-agent/spreadsheet.Dockerfile`): <https://github.com/RUCKBReasoning/SpreadsheetBench-2>
- Public dataset (first-hand inspection of Hugging Face asset directory): <https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2>
