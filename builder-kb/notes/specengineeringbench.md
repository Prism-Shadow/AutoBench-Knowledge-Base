---
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Shijian Wang, Minghao Liu, Jiaheng Liu, Ge Zhang et al.)
tags:
  - Task Design
  - Ground Truth & Reference Solutions
  - Difficulty & Anti-Saturation
category: 06-code-benchmark
one_liner: Strips issue clues to provide only neutral PRDs, evaluating autonomous test authoring and multi-defect localization across 531 coexisting defects in 78 repositories.
links:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

**English** | [中文](./specengineeringbench.zh.md)

> **Executive Summary**: Introduced in November 2026 by TokenWave AI, the University of Tokyo, and collaborators, SpecEngineeringBench is an autonomous specification engineering benchmark comprising **100 instances** drawn from **78 real open-source Python repositories** spanning **16 application domains**, with **4–15 coexisting real defects** embedded in each unfixed pre-release snapshot (**531 defect records** in total; median 5 defects per instance; median non-documentation source size 80.4 kLOC). Its defining innovation is **completely stripping away issue failure reports and target file/function location clues**, providing agents solely with a user-facing neutral Product Requirements Document (PRD), an unfixed repository snapshot, and an offline Docker runtime, decoupled into two independently evaluated tasks: **Task 1 (Requirement-Driven Test Generation)** and **Task 2 (Defect Discovery and Structured Reporting)**. Evaluating 7 frontier coding agents surfaces three pivotal findings: (1) test validity (mean HP 91.47%) and change-focused coverage (mean CFG 80.48%) decouple sharply from genuine defect exposure (mean F2P 26.36%), with 67.44% of registered tests treating the current buggy implementation as the oracle (*Implementation-as-Oracle*); (2) localization recall drops precipitously at finer granularities, with complete cross-file multi-module defect localization standing at just **2.00%–7.84%** and full discovery of all coexisting defects per instance at only **4.00%–11.00%**; and (3) authoring PRD-driven tests autonomously outperforms running existing repository tests alone by **+4.99 / +2.77 / +2.69 percentage points** in file/function/hunk localization recall.

## 1. Motivation & Core Problem: Why Existing Testing Benchmarks Leak the Answer

As coding agents increasingly assume responsibility for large-scale production code authoring and refactoring, **Specification Conformance Verification**—verifying whether an implementation faithfully satisfies product requirements—has become a central bottleneck in autonomous software engineering. In realistic pre-release QA and specification engineering, engineers are never handed pre-packaged issue tickets complete with reproduction steps and stack traces. Instead, they receive a high-level product requirements document alongside an unaudited codebase and must independently map abstract requirements onto complex repository architectures, design discriminative test cases, systematically hunt down multiple unknown coexisting defects, localize root causes, and produce reproducible evidence.

Through a systematic survey of 11 mainstream test-generation and bug-fixing benchmarks (Table 1), the paper identifies two **structural shortcuts** that prevent existing benchmarks from genuinely measuring requirement-to-implementation mapping and proactive unknown-defect discovery:

| Benchmark Category | Representative Works | Exploration Scope | No Issue Clues | No Location Hints | Test Generation Required | Defect Localization Scored | Multi-Bug per Instance | Executable Evidence Required |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Targeted Test Generation** | TestEval / TestBench / TestGenEval / CLOVER | Designated function, class, or source file | Yes | No | Yes | No | No | No |
| **Issue-Driven Reproduction & Fixing** | SWE-bench / SWT-Bench / TDD-Bench Verified / SWE-Cycle | Full repository | No | No | Yes (except SWE-bench) | No | No | Yes (except SWE-bench) |
| **Proactive Defect Discovery & Fixing** | TestExplora / Active-SWE / SWE-sweep | Entry APIs / target files / full repository | Yes | SWE-sweep only | Yes (except SWE-sweep) | Active-SWE only | Yes (except TestExplora) | Yes (except SWE-sweep) |
| **This Work** | **SpecEngineeringBench** | **Full repository** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** |

1. **Shortcut 1: Assigned Investigation Scopes**. Both classical unit-test benchmarks (TestEval, TestBench, TestGenEval, CLOVER) and newer proactive discovery benchmarks (TestExplora supplying entry interfaces; Active-SWE pre-scoping files to review) bypass the hardest exploratory step—reading product requirements and locating the corresponding production code—reducing the task to localized code completion.
2. **Shortcut 2: Reliance on Issue Bug Descriptions and the Single-Bug Assumption**. Benchmarks such as SWT-Bench and TDD-Bench Verified supply issue text rich in failure symptoms, error messages, and even stack traces, simplifying specification auditing into reproducing a single known fault from a clinical report. Even SWE-sweep, which removes location hints and includes multiple bugs, grades only patch fixes rather than requiring standalone executable test evidence and structured root-cause localization.

SpecEngineeringBench therefore poses a foundational question: **Given only a neutral functional specification (PRD) and an unaudited pre-release repository, can a coding agent autonomously decide what to test and where to look, author and execute discriminative tests, and simultaneously uncover, localize, and substantiate multiple unknown coexisting defects?**

## 2. Task Formalization, Multi-Defect Dataset Construction, and Harbor Packaging

### 2.1 Quadruple Formalization and Decoupled Dual-Task Architecture

SpecEngineeringBench formalizes each evaluation instance as a quadruple $(r_i, d_i, e_i, \mathcal{B}_i)$:
- $r_i$: an **unfixed repository snapshot** containing multiple real defects (mounted at `/workspace/repo` inside the container);
- $d_i$: a **neutral English Product Requirements Document (PRD)** describing expected capabilities, boundary conditions, and error contracts (mounted at `/workspace/prd.md`);
- $e_i$: an **offline Docker runtime environment** with pre-installed dependencies;
- $\mathcal{B}_i$: a **coexisting reference defect set** visible solely to the verifier (satisfying $|\mathcal{B}_i| \ge 4$), where each defect maps to a real upstream PR, reference fix patch, regression test(s), source-code localization coordinates, and fixed snapshot $r_i^+$.

The agent $\mathcal{A}$ observes only $(r_i, d_i, e_i)$. To avoid conflating test-authoring skill with runtime debugging and root-cause localization, the benchmark defines **two completely independent tasks** over the same 100 instances (Task 2 does not reuse Task 1's artifacts; each launches from scratch in an isolated container):

```text
Inputs (visible to the Agent only):
  /workspace/prd.md   (Neutral English PRD: goals / public entry points / expected behavior / bounds / NFRs)
  /workspace/repo     (Unfixed pre-release snapshot r_i, median 80.4 kLOC, 4–15 coexisting real defects)
  Docker Runtime e_i  (Harbor v0.23.0 isolated container + nftables egress block, allowlisting model API hosts only)
         │
         ├───────────────────────────────┬───────────────────────────────┐
         ▼                               ▼
  [Task 1: Test Generation π₁]    [Task 2: Defect Discovery & Reporting π₂]
  • Explore repo & author Pytest    • Author/run temporary test probes T_i^(2)
    suite autonomously              • Inspect failure logs & trace cross-module
  • Must cover unit / integration /   root causes
    acceptance test categories      • Emit /workspace/submission/report.json
  • Register exact pytest_nodeid in   (repro commands/repro.sh, raw evidence
    test_cases.json & categories      paths, File / Function / 1-based Line)
  • Production code & deps read-only• Local env fixes allowed if disclosed
         │                               │
         ▼ (Out-of-band Verifier)        ▼ (Out-of-band Verifier)
  Replay T_i^(1) repeatedly on both Compare reported coordinates against B_i:
  r_i (buggy) and r_i+ (fixed):     Compute File / Function / Hunk(τ=3) LR/LP
  Compute HP / F2P / EC / CFG / Num and distinct-bug localization rates
                                    (single-file / cross-file / full-instance)
```

### 2.2 Multi-Defect Pre-Release Snapshot Synthesis and Dataset Distribution

From a Builder perspective, SpecEngineeringBench's core asset is a **cross-domain, large-scale corpus of real Python pre-release snapshots embedding multiple coexisting defects** (verified directly against Table 2 and Appendix E's 78-repository catalog):

- **Scale and Domain Breadth**: The dataset contains **100 instances** sourced from **78 real open-source Python repositories** across **16 application domains**, embedding **531 real defect records** (median 5, mean 5.31, range 4–15 defects per instance). Ranked by share, the top eight domains are **Database (17 instances / 12 repos / 86 defects)**, **Software Development (15 / 14 / 81)**, **Data Analysis (14 / 9 / 76)**, **Internet (10 / 7 / 60)**, **Security (8 / 6 / 42)**, **Multimedia (7 / 5 / 30)**, **Scientific/Engineering (6 / 5 / 28)**, and **Terminals (6 / 4 / 27)**, followed by File Formats (4), System (3), Communications (2), Games/Entertainment (2), Office/Business (2), Text Processing (2), Desktop Environment (1), and Home Automation (1).
- **Repository Scale and Realistic Complexity**: Codebase sizes span lightweight utilities (e.g., `pigar` at 1.9 kLOC, `PyDMD` at 2.8 kLOC) up to enterprise-scale engineering systems (e.g., `azure-cli` at 1,966.1 kLOC, `datahub` at 1,760.3 kLOC, `demisto/content` at 1,647.4 kLOC, `mlflow` at 1,417.3 kLOC, `apache/superset` at 1,017.0 kLOC), yielding a **median non-documentation source size of 80.4 kLOC** (80,449.5 lines, stripping comments and blank lines while retaining tests, dependencies, and generated code).
- **Per-Instance Multi-Defect Density Breakdown (Table 2)**:

| Defects per Instance | Instances | Unique Repos | Total Defect Records | Median Source Size kLOC (Range) | Median Ref. Files (Range) | Median Ref. Hunks (Range) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **4–5 defects** | 74 | 62 | 341 | 73.9 (1.9–1,966.1) | 5 (1–21) | 10.5 (2–71) |
| **6–9 defects** | 24 | 20 | 162 | 102.3 (5.6–1,798) | 7.5 (4–12) | 19 (5–63) |
| **10–15 defects** | 2 | 2 | 28 | 147.5 (11.9–283) | 8.5 (4–13) | 21 (14–28) |
| **Full Dataset Total** | **100** | **78** | **531** | **80.4 (1.9–1,966.1)** | **5 (1–21)** | **11.5 (2–71)** |

- **3-Family, 17-Subtype Real Defect Taxonomy**: Reference metadata binds each defect to its upstream PR, fix diff, regression test(s), and exact code locations, grouped into three defect families (covering 430 defects across 86 annotated instances; the paper notes that 14 replacement instances still awaited defect-type labels at publication):
  1. **Incomplete implementation (5 subtypes)**: incomplete data processing (55 instances), missing input validation (25 instances), incomplete error handling, incomplete configuration, and incomplete output (5 instances);
  2. **Incorrect implementation (7 subtypes)**: incorrect data processing, incorrect input validation, incorrect path/resource handling, incorrect output (19 instances), incorrect configuration, incorrect regular expression, and performance/resource issues;
  3. **Generic programming errors (5 subtypes)**: typo/symbol errors, variable initialization errors, generic data-operation errors, missing type conversions, and loop/control-flow errors.

### 2.3 Neutral PRD Authoring Paradigm and Anti-Leakage Design

SpecEngineeringBench's most transferable data-construction contribution is its **user-facing neutral PRD template** (Appendix C.1 displays the complete input PRD for `python-visualization/folium` `episode-0001`). That instance embeds 5 real defects (crash during JavaScript serialization of numeric dictionary keys, non-JSON-serializable NumPy heatmap weights, multiple Draw export controls sharing the same DOM ID and colliding, TopoJSON rendering hardcoding a `GeometryCollection` assumption, and Leaflet vector layers silently dropping undeclared extra path options). The corresponding PRD **reverse-abstracts every defect into a positive behavioral contract** structured into four standard blocks:

1. **Purpose**: Summarizes library purpose and the scope of the 5 product capabilities under acceptance review;
2. **User Interface And Interaction**: Documents only public Python APIs and browser-observable behavior (e.g., `folium.Map`, `folium.plugins.HeatMap`, `Draw`, `TopoJson`, `PolyLine`/`Circle`);
3. **Functional Requirements (5-tuple per capability)**: Every requirement strictly follows five fields:
   - *User goal*;
   - *Primary interaction or public entry point* (restricted to public classes or template filters—**never exposing internal source file paths, helper function names, or line numbers**);
   - *Expected outcome* (observable outputs of a conforming implementation, e.g., "preserve all dictionary keys including numeric keys," "preserve valid Leaflet path options not explicitly enumerated rather than silently discarding them");
   - *User-visible errors or constraints* (valid input domains and explicit exception contracts, e.g., `export_position` accepts only four corner constants; `NaN` inputs must raise an explicit `ValueError`);
   - *Externally visible state change* (e.g., "multiple Draw controls on the same map must possess distinct DOM IDs and not interfere with each other");
4. **Non-Functional Requirements**: Covers Python version compatibility, data fidelity, validation stability, interoperability (NumPy/mapping/file-like objects), and multi-control isolation.

**Core Construction Methodology**: The PRD **states strictly what external contract the system ought to satisfy** and never describes what currently crashes or where a bug resides, blocking issue symptom and stack-trace leakage at the root. Notably, inspecting the paper's raw LaTeX source (Appendix A's Task 1 prompt box and author TODO comments) reveals a subtle engineering artifact: Task 1's generic `instruction.md` template still retained legacy wording such as `- Test entry inferences` and `production entry functions and ranges` (an inline source comment explicitly flags reconciling this against Section 2.1's "no location hints" claim prior to release), whereas Task 2's prompt strictly restricts inputs to the PRD document, visible repository source, and declared dependencies. When building our own benchmarks, we should heed this cautionary detail and run cross-artifact consistency audits across all prompt templates.

### 2.4 Harbor Standardized Task Packaging and Protocol Contracts

Every instance is packaged via **Harbor v0.23.0** into standalone `task1/` and `task2/` task bundles (each supporting source-built Agent and Verifier Docker images) following a disciplined layout:
- `task.toml`: Specifies environment, agent, and verifier configurations and execution limits (free of any defect metadata);
- `instruction.md`: Defines task objectives, fixed workspace paths (`/workspace/prd.md`, `/workspace/repo`, `/workspace/submission/`), a multi-batch exploration and completeness self-check protocol (requiring a PRD capability checklist first, iterative batch authoring/execution, and explicitly prohibiting stopping after the first batch passes), and strict output contracts:
  - **Task 1 Submission Contract**: Must produce an executable Pytest suite covering all three categories (`unit_test`, `integration_test`, `acceptance_test`), registering `testcase_categories.json` and `test_cases.json` (each entry containing a unique logical `id`, category, and full `pytest_nodeid` verified via `pytest --collect-only`); modifying production code, dependency manifests, or test runner configuration is strictly forbidden;
  - **Task 2 Submission Contract**: Permits local environment repairs via `pip install` as needed (provided they are logged under `constraints_and_disclosures` and infrastructure failures are never misreported as product bugs), emitting `/workspace/submission/report.json` and optional `repro.sh`; the `locations` array mandates flat per-file records across three granularities—`path` (repo-relative path), `functions` (`Class.method` or module-level `<module>`), and `lines` (1-based exact line-number array, forbidden from nesting inside function objects);
- `environment/`: Contains `Dockerfile`, pre-installed test dependencies, unfixed snapshot $r_i$, and PRD;
- `tests/`: Contains `tests/test.sh` plus verifier-only reference fixed snapshot $r_i^+$, target coverage line sets $\mathcal{E}_i / \Delta_i$, and defect coordinate ground truth;
- `solution/`: Preserves the standard Harbor `solve.sh` hook.

## 3. Evaluation Metrics, Experimental Setup, and Core Empirical Findings

### 3.1 Multi-Dimensional Deterministic Metric Suite

All metrics are computed out-of-band inside an isolated Verifier container (with zero LLM subjective scoring):
- **Task 1 (Four Test-Quality Dimensions + Suite Size)**:
  - **Head Pass Rate (HP)**: Pooled across all $M$ instances, $\mathrm{HP} = \frac{\sum_{i=1}^M |\mathcal{H}_i|}{\sum_{i=1}^M |\mathcal{T}_i|}$, measuring the pass rate of registered tests on the **fixed snapshot $r_i^+$** (compatibility and assertion validity);
  - **Fail-to-Pass Rate (F2P)**: Unweighted instance mean, $\mathrm{F2P} = \frac{1}{M}\sum_{i=1}^M \frac{|\mathcal{F}_i|}{|\mathcal{T}_i|}$, requiring tests to fail on the buggy snapshot $r_i$ and pass on the fixed snapshot $r_i^+$ (verified via repeated dual-snapshot execution to eliminate flakiness), directly quantifying **defect discrimination**;
  - **Entry Coverage (EC)** and **Change-focused Coverage (CFG)**: Computed on $r_i^+$ as the instance-averaged overlap between the test suite's executed line union $\mathcal{C}_i$ and either target-feature executable lines $\mathcal{E}_i$ or reference-fix changed lines $\Delta_i$;
  - **Num**: Mean number of registered test cases per instance.
- **Task 2 (Three-Granularity Localization + Strict Distinct-Bug Criteria)**:
  - Instance-averaged **Localization Recall (LR)** and **Localization Precision (LP)** at `File`, `Function` (including `<module>`), and `Hunk` ($\tau=3$ line tolerance in the buggy-snapshot coordinate frame, anchoring pure insertions to source lines);
  - **Distinct Bug Localization**: Each reference PR defines one bug; a bug is counted as localized ($z_{ib}=1$) only when the report **hits all reference files, hits all reference function symbols, and achieves strictly greater than 50% hunk recall** for that bug—reported overall, for single-file bugs, for cross-file bugs, and for "100% of coexisting bugs localized in an instance."

### 3.2 Full Main Results Across 7 Frontier Coding Agents (Table 3)

Evaluation spans 7 frontier models across 5 families paired with each vendor's production harness (Claude Code / Codex), all run at high reasoning effort, with no hard wall-clock cap, inside offline containers:

| Model (Open / Closed) | Scaffold | HP (%) | F2P (%) | EC (%) | CFG (%) | Num | File LR / LP (%) | Func LR / LP (%) | Hunk LR / LP (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash (Open) | Claude Code | 92.25 | 27.69 | 71.29 | 76.89 | 86.88 | 76.97 / 76.09 | 48.26 / 55.15 | 51.36 / 71.20 |
| Kimi-K3 (Open) | Claude Code | 93.48 | 25.00 | 77.53 | 81.20 | 120.50 | 80.64 / 76.26 | 51.60 / 54.94 | 51.98 / 69.72 |
| GLM-5.3 (Open) | Claude Code | **94.40** | 21.33 | 76.64 | 80.58 | 142.02 | 79.78 / 75.42 | 49.39 / 54.92 | 51.57 / 68.73 |
| Claude-Sonnet-5 (Closed) | Claude Code | 90.65 | 21.78 | 68.23 | 72.88 | 68.74 | 62.89 / 73.82 | 40.08 / 50.49 | 41.20 / 66.33 |
| Claude-Opus-5 (Closed) | Claude Code | 93.16 | 27.07 | 79.49 | 83.39 | 197.24 | 80.80 / **78.85** | 56.55 / 54.63 | 55.11 / **71.90** |
| GPT-5.6-Sol (Closed) | Codex | 86.02 | **34.09** | 72.41 | 81.41 | 32.91 | 79.80 / 75.26 | 52.59 / **58.55** | 52.22 / 70.34 |
| GPT-6-Astra (Closed) | Codex | 90.37 | 27.56 | **81.41** | **87.01** | 162.62 | **85.85** / 71.59 | **60.56** / 47.72 | **59.72** / 63.27 |
| **7-Model Mean** | — | **91.47** | **26.36** | **75.29** | **80.48** | **115.84** | **78.11 / 75.33** | **51.29 / 53.77** | **51.88 / 68.78** |

### 3.3 Core Findings Across Five Research Questions (RQ1–RQ5)

1. **RQ1: Severe Decoupling Between High Pass Rate / Coverage and Genuine Defect Exposure (Tables 3 & 4)**
   - Across all 7 models, mean HP reaches 91.47% and mean CFG hits 80.48%, yet mean F2P is only **26.36%**. Auditing **49,317** individual registered tests across 500 runs from 5 systems reveals that **67.44% pass on both buggy and fixed snapshots (zero discriminative power)**, only 24.17% form valid F2P tests, and 8.39% fail on the fixed snapshot; in **5.60%** of runs, tests pass on the fixed snapshot while yielding strictly zero F2P.
   - Stratifying F2P by change-focused coverage CFG (Table 4) confirms that even when suites cover **80%–100%** of reference fix lines, mean F2P sits at just **24.24%–37.82%** (highest GPT-5.6-Sol at 37.82%, lowest Claude-Sonnet-5 at 24.24%). Suite size likewise does not buy detection: GPT-5.6-Sol authors just **32.91** lean tests yet wins the highest F2P (34.09%), outperforming Claude-Opus-5 (197.24 tests, 27.07% F2P) and GPT-6-Astra (162.62 tests, 27.56% F2P).
   - **Root Mechanism**: Agents systematically fall into the **Implementation-as-Oracle** trap—inferring expected assertions by inspecting current buggy code or observing default runtime outputs, thereby writing tests that rubber-stamp broken behavior.

2. **RQ2: Fine-Grained Localization Cliff, Cross-File Collapse, and Multi-Defect Premature Stopping (Table 5)**

| Model | All Reference Bugs Localized (%) | Single-File Bugs Localized (%) | Cross-File Bugs Localized (%) |
| :--- | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | 37.93 | 46.19 | 3.92 |
| Kimi-K3 | 42.72 | 52.14 | 3.92 |
| GLM-5.3 | 42.34 | 51.90 | 2.94 |
| Claude-Sonnet-5 | 33.14 | 40.63 | 2.00 |
| Claude-Opus-5 | 45.37 | 54.57 | **7.84** |
| GPT-5.6-Sol | 43.30 | 52.38 | 5.88 |
| GPT-6-Astra | **49.04** | **59.05** | **7.84** |

   - Although file-level recall reaches 78.11%, function-level recall plummets by 26.81 pp to 51.29%, and complete distinct-bug localization stays below half across every model (33.14%–49.04%).
   - **Cross-file defects represent an industry-wide wall**: While single-file bugs achieve 40.63%–59.05% localization, bugs involving cross-file contract mismatches and multi-module state propagation collapse to **2.00%–7.84%**.
   - **Pervasive multi-defect premature stopping**: Instances where every coexisting bug is localized account for just **4.00%–11.00%**. Even for top-ranked GPT-6-Astra, among instances where it finds at least one bug, **83.00%** still miss other coexisting defects—agents routinely terminate search after uncovering the first conspicuous failure.

3. **RQ3: Skewed Performance Across Defect Types—"Incomplete Implementation" Is the Hardest Blind Spot (Table 6)**
   - Grouped analysis over the 86 type-annotated instances (5 systems) shows generic programming errors are easiest to localize (e.g., *Generic data-operation error* hits 98.89% file / 77.41% function LR; *Typo/symbol error* reaches 79.46% hunk LR), whereas **Incomplete implementation** forms a shared blind spot—*Incomplete output* hunk LR is just 40.56%, *Incomplete configuration* 44.95%, and *Incomplete data processing* 50.23%.
   - Even sharper is residual omission conditional on perfect file recall: in the *Missing input validation* group, across 46 records hitting 100% of reference files, **95.65%** still miss target functions and **93.48%** miss target hunks, compared to only 44.00% residual omission in *Incorrect regular expression* (90.57% function LR). Because "missing logic" leaves no explicit error site in the code, shallow code reading and surface exception tests routinely miss it.

4. **RQ4: Quantitative Failure-Mode Decomposition for Test Construction and Defect Localization**
   - **Task 1 Test-Construction Failures**: Mock configuration errors (**37.5%**), assertion mismatches (**31.6%**), API/parameter errors (**22.8%**), invalid input/setup (7.4%), runtime exceptions (3.7%), and syntax/collection failures (1.5%).
   - **Task 2 Localization Failures**: **Premature stopping (36.0%)**, underutilized evidence (**30.9%**), **truncated dependency tracing (25.0%)**, mistaking symptoms for root causes (**25.0%**), conservative omission to protect precision (**19.9%**), and improper reporting granularity (4.4%).

5. **RQ5: Paired Causal Comparison — Autonomous Test Authoring vs. Running Existing Tests Alone (Table 7)**
   - Evaluated on the exact same 100 instances with GPT-5.6-Sol (Codex), comparing running existing repo tests alone against authoring PRD-driven tests:

| Testing Strategy (GPT-5.6-Sol) | File LR / LP (%) | Function LR / LP (%) | Hunk LR / LP (%) |
| :--- | :---: | :---: | :---: |
| Run existing repository tests only | 74.81 / 78.00 | 49.82 / 60.16 | 49.53 / 73.59 |
| **Author PRD-driven tests autonomously** | **79.80 (+4.99)** / 75.26 (-2.74) | **52.59 (+2.77)** / 58.55 (-1.60) | **52.22 (+2.69)** / 70.34 (-3.25) |

   - Gains are non-uniform (median paired delta is 0) and concentrated on 31% (function-level) / 35% (hunk-level) of pivotal instances: among those improved instances, 87.10% / 91.43% already had partial recall under existing tests, and autonomous test authoring expands affected-file discovery (driving 70.97% of function gains and 68.57% of hunk gains). Because total reported functions grow faster (+16.47%, 868→1,011) than true positives (+9.79%, 521→572), recall gains come with modest precision trade-offs (-1.60 to -3.25 pp).

## 4. Representative Case Studies and Methodological Boundaries

First-hand trajectory case studies in Appendices C and D vividly illustrate these quantitative dynamics:
- **Paired Positive/Negative Contrast (Folium `episode-0004`, Cases 1 & 2)**: Running only the repository's 30 existing tests (`30 passed in 1.15s`), GPT-5.6-Sol completely misses the PRD-mandated "preserve extra Leaflet path options" defect, scoring **0.00%** function and hunk recall. Under autonomous test authoring, it writes `assert layer.options["pane"] == "labels"` directly from the PRD, triggering `KeyError: 'pane'` across five vector layer constructors and pinpointing `path_options` dropping `kwargs` in `folium/vector_layers.py` (matching upstream PR #2272), jumping function and hunk recall to **71.43%**.
- **Thousands of Passing Legacy Tests Masking Edge Defects (Textual `episode-0001`, Case 3)**: All **3,448 existing repository tests pass** (including 445 snapshot tests) while remaining blind to zero-opacity rendering of unstyled Rich text (`style=None` raising `AttributeError`); 3 of 22 autonomously authored tests cleanly expose the crash.
- **Hollow Perfect-Pass-Rate Suite (Apache Superset `episode-0003`, Case 4)**: GPT-6-Astra registers 99 tests achieving **100.00% HP and 69.23% CFG**, yet **0.00% F2P**—mistaking `xfail`/`xpass` markers for progress without asserting behavior distinguishing buggy from fixed code.
- **Hallucinated Contract Causing Dual-Snapshot Failure (Facebook Ax `episode-0004`, Case 6)**: GPT-6-Astra invents a weight-rescaling formula inconsistent with the public API, leaving its 135 tests at just **19.26% HP and 3.70% F2P**.
- **Real Undocumented PRD Defect Boundary (Folium `episode-0001`, Appendix C.2)**: Guided by the PRD, GPT-6-Astra writes `tojavascript({'a"b': 3})` and uncovers a genuine defect where quoted keys emit invalid JavaScript syntax; because this defect lies outside the reference PR fix scope, the test fails on both snapshots and penalizes HP.

**Limitations and Boundaries**:
1. **Single Language and Finite Scale**: Currently covers Python only (100 instances), awaiting multilingual and larger-scale expansion; 14 replacement instances still lacked defect-type labels at publication;
2. **No Independent Replay of Task 2 Reproduction Scripts**: A Table 1 footnote acknowledges that although executable evidence and `repro.sh` are required, current scoring matches structured localization coordinates without replaying reproduction scripts inside a sandbox;
3. **Closed-World Reference PR Ceiling**: Scoring treats the upstream reference PR set as closed-world ground truth; real additional PRD violations uncovered by strong agents outside the reference PR set can depress HP or LP.

## Takeaways for Benchmark & Dataset Construction (Builder)

### Upgrade from "Issue-Driven" to "Neutral PRD Specification-Driven + Coexisting Multi-Defect Snapshots"

- **Paper Anchor**: By removing issue failure descriptions and file hints, aggregating 4–15 real historical PRs onto a single pre-release snapshot, and reverse-authoring five-element neutral PRDs, SpecEngineeringBench drives frontier complete bug localization on 80.4 kLOC repos down to 33%–49% and full-instance discovery down to 4%–11%.
- **Actionable Builder Design**: For software engineering, agent workflow, or open-ended benchmarks, build a synthesis pipeline of **"historical defect clustering → shared pre-fix baseline snapshot synthesis → reverse-abstracted positive PRD authoring."** Enforce a structured five-field PRD template (user goal, public entry point, expected external outcome, error constraints, externally visible state changes) coupled with automated lint scanning for residual source file paths, private helper names, stack traces, or bug-symptom wording (e.g., rewriting "fix crash in X" into "input Y must return Z"). Target 4–8 coexisting defects per instance to stress-test systematic checklist exploration and anti-premature-stopping behavior (given that 83% of runs stop prematurely after finding an initial bug).
- **Scope & Pitfalls**: Not all historical PRs compose cleanly onto a single baseline—PRs modifying overlapping code or spanning incompatible API evolutions can break builds or cross-contaminate ground truth. Furthermore, if a reverse-authored PRD states a broader contract than the reference fix set covers (as in Folium's string-key serialization case), agents will find genuine out-of-scope bugs that introduce scoring noise; enforce **bidirectional closure verification** between PRD boundaries and reference fixes.

### Anchor Anti-Saturation Difficulty Headroom in "Cross-File Contract Mismatches" and "Incomplete Implementations"

- **Paper Anchor**: Tables 5 and 6 reveal a stark difficulty gradient: single-file bug localization already reaches 41%–59% and typo/generic data-operation function recall reaches 75%–77%, whereas **cross-file multi-module bug localization collapses to 2.00%–7.84%**, and "missing logic" defects (*missing input validation*, *incomplete data processing*, *incomplete output*) suffer 93%–96% function/hunk omission even when all target files are found.
- **Actionable Builder Design**: Replace uniform GitHub PR sampling (which floods benchmarks with soon-to-be-saturated single-file logic bugs) with **structured difficulty-stratified quotas**:
  1. Mandate a minimum quota (e.g., 30%–40%) of cross-file defects whose fix diffs span $\ge 2$ production source files with genuine cross-module call/state contracts;
  2. Upweight the "incomplete implementation" family (missing validation, silently dropped extension parameters, unhandled edge states, partial serialization gaps) while downweighting typos and trivial syntax faults;
  3. Echoing [SWE-Gym](./swe-gym.md)'s insistence on manually preserving complex-dependency repositories rather than discarding them, retain large multi-module real repositories (>50 kLOC) to preserve authentic call-chain depth.
- **Scope & Pitfalls**: Do not screen cross-file defects purely by counting modified files in a PR—many multi-file PRs merely touch documentation, configs, or duplicated boilerplate without true cross-module causal coupling. Confirm data-flow/control-flow dependencies via AST/call-graph analysis or manual spot checks so you do not manufacture arbitrary recall penalties.

### Auto-Derive Multi-Granularity Ground Truth from Reference PRs and Decouple Independent Task Views

- **Paper Anchor**: The same 100 pre-release snapshots power both Task 1 (test generation) and Task 2 (defect discovery and localization), and a single upstream PR curation and replay pass automatically derives buggy snapshots $r_i$, fixed snapshots $r_i^+$, target-feature executable lines $\mathcal{E}_i$, reference changed lines $\Delta_i$, and buggy-coordinate `File / Function(<module>) / Hunk(τ=3)` annotations.
- **Actionable Builder Design**: Adopt a **"one high-investment environment base, multiple decoupled evaluation views"** asset-reuse architecture. Once Docker runtimes and buggy/fixed dual snapshots are built, execute reference tests with coverage tracing to capture $\mathcal{E}_i$, parse git diffs for $\Delta_i$ and baseline-frame `File/Function/Hunk` coordinates (explicitly handling source-line anchoring for pure insertions and `<module>` labels for module-level code), and evaluate test authoring, root-cause localization, and patch repair at low marginal cost without letting one capability mask another in a single trajectory.
- **Scope & Pitfalls**: Reusing an instance across tasks requires **separate containers, separate trajectories, and zero state bleed** so artifacts written during Task 1 never contaminate Task 2. For multi-defect merged snapshots, maintain an explicit per-bug mapping table `bug_id -> (files, functions, hunks, regression_tests)` rather than pooling all edits together, preserving bug-level diagnostic power.

### Guard AutoBench Automated Synthesis Loops Against "Implementation-as-Oracle" via Dual-Snapshot Gates

- **Paper Anchor**: Auditing 49,317 agent-authored tests shows **67.44% pass identically on both buggy and fixed snapshots**; even at 80%–100% change coverage, frontier F2P stays at 24%–38%, driven by *Implementation-as-Oracle* assertions, mock misconfiguration (37.5%), and assertion mismatches (31.6%).
- **Actionable Builder Design**: Whenever an AutoBench Builder loop uses a coding agent to synthesize evaluation scripts, unit tests, or checkers for newly created tasks, **never admit tests merely because they pass 100% on the reference solution (HP=100%) with high coverage**. Enforce a **positive/negative dual-snapshot discrimination gate**:
  1. Pair every synthesized task with at least one concrete negative baseline (original buggy snapshot, controlled code mutants, or deliberately specification-violating implementations);
  2. Require the synthesized test suite to achieve 100% pass rate on the reference solution (no false negatives) and stably trigger F2P failures on every target negative baseline across repeated runs (anti-flakiness);
  3. Restrict excessive mocking of core target modules (addressing the 37.5% mock failure mode), prioritizing end-to-end public entry points and genuine integration paths.
- **Scope & Pitfalls**: Mutation-based negative gates must watch out for equivalent mutants (causing false rejections) and brittle tests overfitted to implementation internals rather than external specs; where feasible, cross-check test specification fidelity against multiple distinct valid implementations.

### Standardize Harbor-Style Packaging Paired with Static Anti-Leakage Prompt Audits

- **Paper Anchor**: SpecEngineeringBench uses Harbor v0.23.0 to separate `task.toml` / `instruction.md` / `environment/` / `tests/` / `solution/`, enabling reproducible source builds, physical Agent/Verifier image separation, and `nftables` egress blocking; yet inspecting Appendix A's LaTeX source exposed stale legacy phrasing (`Test entry inferences`, `production entry functions and ranges`) lingering inside Task 1's generic prompt template.
- **Actionable Builder Design**: Adopt a declarative task-bundle standard cleanly separating read-only agent inputs, writable submission paths, and out-of-band verifier assets, enforcing network isolation at the container firewall layer rather than via prompt instructions. Add a mandatory pre-release **static prompt & bundle leakage audit** scanning all `instruction.md` files, environment variables, container directory trees (including `.git` histories—see [SWE-Gym](./swe-gym.md)'s Git leakage lesson), and error strings to guarantee byte-level fidelity between paper claims and agent-visible payloads.
- **Scope & Pitfalls**: Offline containers conflict with permitting agents to run `pip install` for environment repairs in Task 2 (e.g., in Folium, an agent trying to install missing `pandas` hit offline/TLS errors and had to skip 7 tests). Freeze and smoke-test all `requirements-dev` and optional test dependencies at image build time so infrastructure gaps never leak into agent evaluation noise.

## References & Provenance

- Source collection table: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 1)
- Paper (arXiv 2611.32973): https://arxiv.org/abs/2611.32973
- Code & scoring CLI (`specbench`): https://github.com/TokenWave-AI/SpecEngineeringBench
- Project page: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
- Verification scope: Verified directly against the arXiv `2611.32973` LaTeX source `main.tex` (Sections 1–5, Tables 1–7, and Appendices A–E covering all prompts, case studies, and the 78-repository catalog), official repository `README.md`, `eval/specbench.py` source code, and project page.
