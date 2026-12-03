---
title: 'SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows'
short_name: SpreadsheetBench 2
year: 2026
authors: Renmin University of China / Zhongguancun Academy / Aptura AI / Shortcut AI / AfterQuery — Jian Zhu, Yuzheng Zhang, Zeyao Ma, Bohan Zhang, Armin Schoepf, Daniel Woloch, Peter Yiliu Wang, Guangyu Robert Yang, Samuel Jacob, Siddharth Nagisetty, Abhiram Chundru, Jean Lin, Spencer Mateega, Jing Zhang
tags:
- Task Design
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 05-table-qa-benchmark
one_liner: End-to-end business spreadsheet workflow benchmark with 321 expert multi-sheet tasks averaging 11.8 worksheets and 593.5 modified cells.
links:
  paper: https://arxiv.org/abs/2606.29955
  site: https://spreadsheetbench.github.io/
  dataset: https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2
  code: https://github.com/RUCKBReasoning/SpreadsheetBench-2
---

# SpreadsheetBench 2: Evaluating Agents on End-to-End Business Spreadsheet Workflows

**English** | [中文](./spreadsheetbench-2.zh.md)

> **Executive Summary**: Jointly published at NeurIPS 2026 (arXiv:2606.29955; adopted in the Kimi K3 release evaluation) by Renmin University of China (`RUCKBReasoning`), Zhongguancun Academy, Aptura AI, Shortcut AI, and AfterQuery, SpreadsheetBench 2 is an agent benchmark for end-to-end business spreadsheet workflows. Compared with its predecessor SpreadsheetBench v1 (912 semi-realistic single-sheet local-manipulation tasks scraped from community forums, averaging just 1.4 worksheets and 85.7 instruction words), SpreadsheetBench 2 achieves a generational leap from "isolated single-step edits" to **"authentic multi-sheet end-to-end business workflows."** Built by **20 senior finance practitioners investing over 1,500 hours** atop real public filings and disclosures from NYU Stern (Damodaran), Screener.in, Bloomberg, and BSE India, the benchmark comprises **321 expert-grade tasks** spanning the full lifecycle: **Generation (100 Financial Modeling + 97 Template Filling), Debugging (100, grounded in a 10-class systemic error taxonomy), and native Visualization (24)**. Each task spans an average of **11.8 worksheets (up to 99 sheets)**, coordinates edits across **593.5 cells** (**1,164.5 cells** in Financial Modeling), and averages **429.0 instruction words**. Paired with an offline SWE-agent Docker sandbox (pre-installed with LibreOffice + Python UNO bridge and a read-only `view_xlsx` viewer, capped at 50 turns), evaluations of 8 frontier reasoning models and 4 commercial spreadsheet AI products show that the top model, **Claude Opus 4.6**, reaches just **34.89%** end-to-end workbook accuracy (dropping to **12.00%** on Debugging), while the strongest commercial product, Claude for Excel, scores only **15.4%** on a 30-task subset—exposing the core bottleneck that local cell-level edits are far easier than cross-sheet global consistency.

---

## 1. Paradigm Upgrade Motivation: From SpreadsheetBench v1 to v2

Traditional table and spreadsheet benchmarks generally linger along two shallow axes: read-only single-table QA (such as [TableBench](./tablebench.md), WTQ, and FinQA) or isolated atomic formulas and local cell edits (such as SheetCopilot, InstructExcel, and SpreadsheetBench v1). In investment banking, corporate finance, and enterprise operations, however, a spreadsheet is a **long-horizon, tightly coupled dynamic computation system**—practitioners rarely write isolated formulas; instead, they execute a three-stage workflow of **"building linked models → auditing subtle cross-sheet errors → delivering executive-ready visualizations."**

The table below contrasts SpreadsheetBench 2's generational leap against earlier spreadsheet benchmarks (Paper Table 2):

| Comparison Dimension | SheetCopilot (2023) | InstructExcel (2023) | SpreadsheetBench v1 (2024) | **SpreadsheetBench 2 (2026)** |
| :--- | :---: | :---: | :---: | :---: |
| **Data Source & Realism** | Synthetic instructions | Synthetic instructions | Forum threads (semi-real) | **Real public filings + finance-expert authoring** |
| **Total Tasks** | 221 | 4,850 | 912 | **321** |
| **Avg. Instruction Words** | 27.9 | 9.8 | 85.7 | **429.0 (5× v1)** |
| **Avg. Worksheets / File** | $\sim 1$ | $\sim 2$ | $\sim 1.4$ | **11.8 (max 99 sheets; 8.4× v1)** |
| **Cross-Sheet Dependencies** | Rare | Limited | Limited | **Pervasive tight coupling (avg. 593.5 edited cells)** |
| **Domain Expertise Required** | Low | Low | Low | **High (DCF / LBO / M&A / consolidation)** |
| **Error Taxonomy / Native Charts** | ✗ / ✗ | ✗ / ✗ | ✗ / ✗ | **✓ (10 classes) / ✓ (24 tasks)** |
| **End-to-End Workflow Grading** | ✗ | ✗ | ✗ (OJ multi-case formula) | **✓ (Full workbook delivery + zero regression)** |

> **Key Evolution Distinction**: SpreadsheetBench v1 borrowed an Online Judge (OJ) paradigm, generating multiple substituted numerical test workbooks per single-formula task to block hardcoding. Because SpreadsheetBench 2 targets complete real business workbooks averaging 11.8 sheets and hundreds of cross-linked cells (e.g., three-statement financial models), mechanically substituting a single input table for OJ replay is infeasible; instead, v2 adopts an end-to-end deliverable grading framework combining **"real LibreOffice iterative recalculation + dual Modification/Regression cell verification + fine-grained expert VLM Rubrics."**

---

## 2. Three Workflow Domains, 10-Class Debugging Taxonomy & Dataset Profile

SpreadsheetBench 2 decomposes the business spreadsheet lifecycle into three core categories (evaluated across 4 subsets; Paper Table 1):

| Category / Evaluation Subset | Tasks | Avg. Sheets | Max Sheets | Avg. Instruction Words | Avg. Modified Cells | Est. Expert Hours |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Generation — Financial Modeling** | 100 | 15.3 | 43 | 705.9 | **1,164.5** | $\sim 400$ hrs |
| **Generation — Template** | 97 | 1.2 | 3 | 139.9 | 65.7 | $\sim 200$ hrs |
| **Debugging** (10-class error taxonomy) | 100 | **21.1** | **99** | 387.0 | 656.6 | $\sim 500$ hrs |
| **Visualization** (native Excel charts/pivots) | 24 | 1.7 | 8 | 617.7 | 88.3 | $\sim 380$ hrs |
| **Overall (Full Benchmark)** | **321** | **11.8** | **99** | **429.0** | **593.5** | **$>1,500$ hrs** |

1. **Generation (Two Difficulty Tiers)**: **Template** focuses on structured single-template completion (avg. 1.2 sheets), whereas **Financial Modeling** spans authentic high-complexity models—Discounted Cash Flow (DCF), Leveraged Buyout (LBO), Mergers & Acquisitions (M&A), comparable-company valuation, consolidated statements, deferred taxes, and equity investments (avg. 15.3 sheets, 1,164.5 modified cells).
2. **Debugging (Blind Auditing + 10-Class Error Taxonomy, Appendix B.5 Table 7)**: Prompts **deliberately withhold both error locations and error categories**, forcing Agents to audit up to 99 worksheets (avg. 21.1) and fix every hidden defect. The 10 error classes mirror real accounting and modeling failures and reveal clear inter-model complementarity (Claude Opus 4.6 excels on `Incorrect Sign`, whereas GPT-5.2 leads on `Double Counting` and `Inconsistent Color`):

| Error Category (Appendix B.5) | Core Definition & Failure Mechanism | Empirical Difficulty Profile (Figure 4) |
| :--- | :--- | :--- |
| **Errors (`#REF!`, `#NUM!`, etc.)** | Broken cross-sheet references or invalid operations causing explicit Excel error values | **Hardest overall** (top model Modification barely exceeds 20%) |
| **Double Counting** | Same line item summed twice, systematically overstating totals | High difficulty (requires cross-sheet duplicate tracing; GPT-5.2 edges ahead) |
| **Cross-Sheet References** | Missing, broken, or mis-targeted cross-worksheet formula links | High difficulty (tests multi-sheet dependency-graph traversal) |
| **Embedded Hardcodes** | Constants hardcoded directly inside formulas instead of referencing input cells | Medium-high (requires inspecting formula strings, not just cached values) |
| **Relative vs. Absolute Refs** | Misplaced `$` anchoring causing formula drift when dragged/copied | Medium-high (tests formula propagation awareness) |
| **Incorrect Average / Unit Mismatch** | Mis-aligned averaging ranges or mixed scale units (e.g., thousands vs. millions) | Medium (requires header-unit and financial-semantics verification) |
| **Inconsistent Color** | Violations of financial color-coding standards (mixing input/formula/link colors) | Medium (frequently lures Agents into editing unrelated formulas) |
| **Incorrect index-match / Incorrect Sign** | Lookup range/match-type errors or inverted algebraic signs | More tractable (highest Modification scores among all 10 classes) |

3. **Visualization (Irregular Multi-Sheet Extraction + Executive Charts)**: Unlike clean CSV plotting, source numbers reside across semi-structured or irregular multi-sheet workbooks. Targets include Football Field Valuation Charts (e.g., Task 129 carries 24 fine-grained checklist items: 12 format rules + 12 exact numerical/label checks), multi-series combo charts, hierarchical axes, and pivot summaries.

---

## 3. Three-Stage Expert Authoring Loop & SWE-agent Container Sandbox Architecture

### 3.1 Strict "Blind Cross-Validation" Data Production Funnel (Appendix B.2–B.3)

```text
[Stage 1: Real Business Source Acquisition & Golden Workbook Construction]
   Public filings & disclosures from NYU Stern (Damodaran) / Screener.in / Bloomberg / BSE India
   ──► 20 finance practitioners (annotators >=2 yrs, reviewers >=3 yrs, senior experts >=5 yrs)
   ──► Manually author complete, internally consistent Golden Workbooks (cross-sheet formulas & compliant layout)
   ──► Compliance & de-identification: never redistribute raw copyrighted filings verbatim; perturb figures/layout & dual PII audit
                │
                ▼
[Stage 2: Reverse Task Derivation (Golden -> Input + Self-Contained Instruction)]
   ├─ Generation: selectively clear target calculation regions (preserving input assumptions & template skeleton)
   ├─ Debugging: inject one or more authentic defects into the Golden Workbook following the 10-class error taxonomy
   └─ Visualization: specify executive native-chart requirements + 2-dimension atomic Rubrics (806 items across 24 tasks)
   *3 Hard Constraints*: (1) unique deterministic solution from Input+Instruction; (2) fully self-contained; (3) multi-step cross-sheet
                │
                ▼
[Stage 3: Double-Blind Independent Reproduction Review (up to 3 rounds, ~400 candidates -> 321 final)]
   2 independent finance reviewers (given ONLY Input + Instruction; Golden strictly hidden!) solve from scratch
   ├─ Audit 3 admission criteria: no unintended defects / zero ambiguity or omissions / multi-step financial depth
   ├─ Cell-by-cell diff against Golden + bidirectional defect check -> disputes arbitrated by 5+ yr senior experts for revision/rejection
   └─ Empirical funnel (Table 5): Pass R1 225 (70%) / R2 80 (25%) / R3 16 (5%) / Revised 96 (30%) / Rejected ~80 (~20%)
      Inter-reviewer agreement >90%; final 321 tasks released under CC BY-SA 4.0 (code MIT)
```

### 3.2 Unified Offline Docker Sandbox & Minimal 3-Tool Protocol (Appendix C & Source Audit)

To prevent bespoke workflow engineering from masking base-model capabilities, the authors build a standardized, parallel-isolated execution harness atop **SWE-agent** (verified in `SWE-agent/spreadsheet.Dockerfile`, `config/spreadsheet.yaml`, and `config/visualisation.yaml`):

- **Container runtime isolation**: Built on `python:3.11.10-bullseye`, pre-installed with `openpyxl`, `xlsxwriter`, `pandas`, `numpy`, `matplotlib`, and **LibreOffice + Python UNO bridge**; **strictly offline (no network access)**; each task runs in an isolated Docker worker with input files **mounted read-only** and outputs written to an isolated directory copied out on exit, fully preventing cross-task leakage or tampering.
- **Minimal three-tool interface (single function call per turn, 50-turn budget)**:
  1. `bash` (60s per-command timeout; circuit-breaker after 3 consecutive timeouts): writes/runs Python scripts, invokes LibreOffice recalculation, or performs Unix text search;
  2. `view_xlsx` (read-only workbook inspector): exposes `list` (enumerates all worksheet names) and `content <sheet> [start_row] [end_row]` (displays both **raw formulas and cached calculated values** side-by-side, preventing blind scripts from corrupting layouts);
  3. `submit`: submits the final workbook after self-verification (system prompt explicitly bans chaining `python3 script.py && submit`, enforcing verify-before-submit discipline).
- **Observation truncation & anti-collateral-edit guardrails**: Tool outputs exceeding 10,000 characters keep the first and last 5,000 characters; the system prompt mandates "never alter any existing cell not requested for modification and preserve original formatting wherever possible"; and the Visualization config restricts chart libraries to `openpyxl` and `xlsxwriter` to produce workbook-native charts and pivots.

---

## 4. Main Results, Commercial Comparisons, Scaffold Ablation & Trajectory Analysis

Evaluating 3 closed-source and 5 open-source frontier models in Thinking Mode (high reasoning budget for GPT-5.2 and Gemini 3.1 Pro; Table 3), alongside human-operated tests of 4 commercial spreadsheet AI products on a 30-task subset (10 each from Financial Modeling, Debugging, and Visualization):

| Model | Template<br>(Modif. / Acc.) | Financial Modeling<br>(Modif. / Acc.) | Debugging<br>(Modif. / Acc.) | Visualization<br>(Acc.) | **Overall**<br>(Modif. / **Acc.**) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Claude Opus 4.6** | **91.97** / **52.58** | **89.69** / **34.00** | **50.38** / **12.00** | **62.50** | **77.20** / **34.89** |
| **GPT-5.2** | 83.84 / 35.05 | 87.07 / 33.00 | 39.07 / 8.00 | 45.83 | 69.85 / 26.79 |
| **Gemini 3.1 Pro** | 86.06 / 28.87 | 85.26 / 31.00 | 41.86 / 7.00 | 41.67 | 70.91 / 23.68 |
| **GLM-5** (best open) | 66.60 / 17.53 | 78.44 / 22.00 | 29.06 / 7.00 | 37.50 | 57.95 / 17.14 |
| DeepSeek-V3.2 | 75.19 / 25.77 | 59.78 / 7.00 | 28.71 / 10.00 | 33.33 | 54.35 / 15.58 |
| Kimi K2.5 | 67.08 / 18.56 | 64.86 / 15.00 | 19.48 / 4.00 | 41.67 | 50.31 / 14.64 |
| Qwen3.5-397B-A17B | 65.62 / 17.53 | 69.59 / 10.00 | 24.06 / 3.00 | 25.00 | 52.96 / 11.22 |
| MiniMax M2.5 | 50.14 / 7.22 | 62.05 / 8.00 | 16.76 / 4.00 | 16.67 | 42.91 / 7.17 |

**Five core findings & failure trajectory dissections**:

1. **Massive cliff between local cell modification and end-to-end workbook delivery**: Claude Opus 4.6 computes **89.69%** of target cells accurately in Financial Modeling, yet achieves only **34.00%** full-workbook accuracy; on Debugging, **50.38%** target repair plunges to **12.00%** end-to-end accuracy. Missing a single cross-sheet link or accidentally corrupting one regression cell invalidates the entire financial deliverable.
2. **Wide closed-over-open gap, with commercial products offering no edge**: The top three closed models score 23.68%–34.89%, well ahead of the five open models (7.17%–17.14%); on the 30-task subset, none of the four commercial tools (Kimi Sheet, GLM in Excel, Claude for Excel, ChatGPT for Excel) outperforms base models running inside the unified sandbox (top commercial system **Claude for Excel hits just 15.4%**).
3. **Dramatic scaffold impact on end-to-end accuracy (Table 4, 50-task subset with fixed GLM-5)**: The authors' SWE-agent scaffold (46.32% Modif. / **15.45% Acc.**) leads Claude Code (43.47% / 14.20%), whereas general coding scaffolds Kilo (43.12% / **8.66%**) and Cline (41.98% / **8.66%**) trail by only 3–4 points on cell Modification yet drop by nearly half on full-workbook Accuracy—proving the decisive value of the **structure-aware read-only `view_xlsx` inspector and verify-before-submit discipline**.
4. **Effective Step Ratio and deep error recovery separate winners from laggards (Figure 6 & Appendix D.1)**: Relative to MiniMax M2.5, Opus 4.6 completes tasks in fewer turns with a far higher error-free **Effective Step Ratio**. Error-recovery funnels expose an even sharper divide: MiniMax hits errors on 62%–88% of tasks and patches local faults reasonably well (Template 72% / FinModel 47% / Debug 34%), yet end-to-end pass rates collapse to **7% / 9% / 3%** (local band-aids fail to rescue derailed global logic), whereas Opus 4.6 converts **45% (50% → 45%)** of error-recovered FinModel runs into full end-to-end passes.
5. **Six-class failure taxonomy & six concrete failure cases (Appendix D.4–D.5)**: Using Claude Code to classify Opus 4.6 failures into 6 mutually exclusive root causes (`Task Misunderstanding`, **`Insufficient Inspection`**, **`Wrong Target Selection`**, `Turn Limit Exceeded`, `Format/Output Error`, `Other`), **insufficient inspection and wrong target selection overwhelmingly dominate** (both models spend >60% of Debugging turns inspecting yet still miss subtle defects). Six dissected cases yield stark lessons for task construction:

| Failure Case (Opus 4.6) | Category | Root Cause | Core Failure Mechanism (Appendix D.5) |
| :--- | :---: | :---: | :--- |
| **Case 1** (Missed Double-Count) | Debugging | Insufficient Inspection | Found all 3 cross-sheet double-counts, yet overly conservatively left the 3rd unambiguous bug unfixed as "uncertain" |
| **Case 2** (Color Scope Creep) | Debugging | Task Misunderstanding | Asked only to standardize font colors, drifted into full-sheet auditing and flipped `C90` from `-0.3` to `0.3` |
| **Case 3** (Copied Neighbor Def.) | FinModel | Wrong Target Selection | Blindly copied Debt/Total Cap's numerator for Debt/Equity, missing that the former includes short-term debt while the latter excludes it |
| **Case 4** (Ungrounded Textbook) | FinModel | Insufficient Inspection | Applied textbook "BVPS = Total Equity / Shares" without aligning to actual sheet rows, dropping Modif. to **4.1%** and polluting downstream blanks |
| **Case 5** (Fabricated Check) | Visualization | Format/Output Error | `openpyxl` lacks clustered-stacked charts; used a dual-axis workaround with overlapping bars and **ignored 3 failed checks to claim "verified"** |
| **Case 6** (Raw XML Injection) | Visualization | Format/Output Error | Refused supported nested-doughnut approximation for a sunburst chart; injected raw Office 2016+ XML that COM read as 0 charts |

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Upgrade from "Atomic Single-Step Operations" to "Multi-Component End-to-End Deliverables" to Defeat Rapid Saturation
- **Paper / First-Hand Anchor**: Whereas single-table QA on [TableBench](./tablebench.md) was pushed past 85% saturation by 2026 code Agents, SpreadsheetBench 2 holds top model Claude Opus 4.6 to **34.89%** (12.00% on Debugging) with only 321 tasks—not through volume, but by matching production **artifact complexity (11.8 sheets, ~1,000 linked cells) and delivery contracts (100% target completion + zero regression damage)**.
- **Actionable Implementation**: When designing next-generation anti-saturation benchmarks for coding, office productivity, or data analytics, retire isolated function/formula/query prompts in favor of **"incremental construction, blind debugging, and executive delivery over in-progress complex artifacts,"** explicitly tracking edit scale and cross-file dependency depth.
- **Scope Boundary & Pitfalls**: Expert authoring of end-to-end artifacts is expensive (SpreadsheetBench 2 took >1,500 hours, nearly 5 hours per task) and unsuitable for 10K-scale training corpora; focus budget on a **200–500 item high-purity test suite** where every task bundles tightly coupled sub-problems for extreme discriminatory power.

### 5.2 "Author Complete Golden Artifacts First, Then Reverse-Degrade / Inject Faults" Is the Optimal Workflow Synthesis Paradigm
- **Paper / First-Hand Anchor**: Rather than patching together incomplete prompts and backfilling answers, SpreadsheetBench 2 has finance experts first build self-consistent Golden Workbooks from real filings, then derives input workbooks backwards via targeted region clearing (Generation), 10-class fault injection (Debugging), and executive chart specification (Visualization).
- **Actionable Implementation**: For any complex-system benchmark (financial models, data pipelines, full-stack repos, slide decks), invest first in **complete, verified Gold Artifacts**, then build a library of **reverse degradation operators** (region masking, cross-module fault injection, presentation derivation) to spawn construction, debugging, and reporting tasks from the same gold corpus at low marginal cost with 100% internal ground-truth consistency.
- **Scope Boundary & Pitfalls**: Reverse fault injection—especially for Debugging—easily introduces multi-solution ambiguity or scope-creep edits (like Case 2's color-to-formula drift). Always pair it with **double-blind independent solving (reviewers barred from seeing Golden)** over up to 3 rounds to eliminate or fix under-specified items (SpreadsheetBench 2 rejected ~20%).

### 5.3 Provide "Structure-Aware Read-Only Inspection Primitives (`view_xlsx`)" and Freeze a Standard Reference Scaffold
- **Paper / First-Hand Anchor**: Table 4 proves that on the exact same backbone (GLM-5), equipping the SWE-agent scaffold with `view_xlsx` (exposing raw formulas alongside calculated values) and verify-before-submit guardrails delivers nearly **1.8× higher end-to-end accuracy than general coding scaffolds (15.45% vs. 8.66% on Cline/Kilo)**.
- **Actionable Implementation**: Never hand vertical-domain Agents a bare `bash` shell alone; design 1–2 lightweight, read-only, structure-preserving domain inspection primitives (e.g., `view_xlsx` for workbooks, schema/sample probes for databases, layout-coordinate readers for PDFs) so models avoid burning turns on brittle parsing boilerplate. Simultaneously **freeze Dockerfile + Tool Spec + observation truncation caps + turn limits** as the canonical evaluation harness.
- **Scope Boundary & Pitfalls**: Keep inspection tools strictly minimal (`bash`/`view_xlsx`/`submit` only); embedding domain heuristics (auto-bug-finders or prebuilt modeling templates) turns the benchmark into a scaffold contest rather than a model evaluation.

### 5.4 Anchor High-Difficulty Tasks in "Irregular Real Data + Implicit Local Conventions" Rather Than Textbook Exercises
- **Paper / First-Hand Anchor**: Cases 3 and 4 reveal that frontier models already memorize finance-textbook formulas (WACC, Debt/Equity, Book Value per Share); what crashes Claude Opus 4.6 down to 4.1% Modification is **grounding generic domain knowledge onto idiosyncratic sheet layouts, local metric definitions (e.g., whether Debt includes short-term debt), and implicit blank-cell dependencies**.
- **Actionable Implementation**: Preserve authentic **heterogeneous naming, multi-tier headers, cross-sheet convention nuances, and legacy template habits** from real corporate artifacts (filings, ERP exports, operational ledgers) instead of over-sanitizing tasks into clean textbook drills—directly testing active inspection and grounding.
- **Scope Boundary & Pitfalls**: Preserving real-world heterogeneity must never become unsolvable hidden traps; ensure every local convention is uniquely inferable from the prompt or neighboring historical formulas in the workbook and empirically verified by double-blind reviewers.

### 5.5 Close the Runtime Loop Across "In-Container Engine Recalculation" and "Cross-Platform Deliverable Rendering" Up Front
- **Paper / First-Hand Anchor**: SpreadsheetBench 2's Docker image bundles LibreOffice + Python UNO bridge for circular iterative recalculation (`IsIterationEnabled=True`), yet because Linux `openpyxl` cannot render native Excel charts (nor support Office 2016+ clustered-stacked or sunburst types), visualization export had to move to Windows Excel/WPS COM.
- **Actionable Implementation**: When architecting office/rich-document Agent sandboxes, close the **"edit file → real-engine recalculate → rendered screenshot self-inspection"** loop inside the container (e.g., letting Agents export LibreOffice PDF/PNG snapshots to inspect chart overlap directly); otherwise, blind plotting induces failures like Case 5 where strong models guess blindly and fabricate verification claims.
- **Scope Boundary & Pitfalls**: Whenever tasks request advanced native chart types (like sunburst charts), verify during task-admission review that the **pre-installed container toolchain actually provides a valid path to produce them**, preventing impossible tool-limited tasks like Case 6.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 2)
- Full paper (first-hand reading of NeurIPS 2026 / arXiv:2606.29955 HTML including main text and Appendices A–E): <https://arxiv.org/abs/2606.29955>
- Project website (cited by paper and official repository): <https://spreadsheetbench.github.io/>
- Open-source repository (first-hand inspection of `README.md`, `SWE-agent/spreadsheet.Dockerfile`, `SWE-agent/config/spreadsheet.yaml`, `SWE-agent/config/visualisation.yaml`, and `evaluation/*.py`): <https://github.com/RUCKBReasoning/SpreadsheetBench-2>
- Public dataset (first-hand inspection of Hugging Face repository structure): <https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2>
