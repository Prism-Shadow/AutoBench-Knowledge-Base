---
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Shijian Wang, Minghao Liu, Jiaheng Liu, Ge Zhang et al.)
tags:
  - Task Authenticity & Anti-Leakage
  - Solvability & Grader Self-Checks
  - Anti-Cheating & Isolation
category: 06-code-benchmark
one_liner: Out-of-band dual-snapshot verification exposes a stark decoupling between pass rate/coverage and defect detection (67.4% implementation-as-oracle tests) and sub-8% cross-file localization.
links:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

**English** | [中文](./specengineeringbench.zh.md)

> **Executive Summary**: Introduced in November 2026 by TokenWave AI, the University of Tokyo, and collaborators, SpecEngineeringBench evaluates coding agents as autonomous specification engineers across **78 open-source Python repositories**, **16 application domains**, **100 instances**, and **531 coexisting real defects** (4–15 defects per instance). From an evaluation and verification architecture standpoint, its defining contribution is building a **fully deterministic, out-of-band dual-snapshot verification stack (Harbor v0.23.0 + `nftables` egress blocking + `specbench` completeness-enforced scoring)** and using it to **empirically refute the long-standing proxy illusion that "high test pass rate + high code coverage = high-quality tests."** Across 7 frontier coding agents, mean Head Pass Rate (HP) reaches **91.47%** and change-focused coverage (CFG) reaches **80.48%**, yet true defect exposure (F2P) sits at just **26.36%**; auditing 49,317 individual registered tests shows **67.44% pass on both buggy and fixed snapshots** (rubber-stamping the broken implementation as the oracle). On multi-granularity defect localization, recall plunges from **78.11%** at the file level to **51.29%** at the function level, full distinct-bug localization peaks at **49.04%**, and cross-file bug localization collapses to **2.00%–7.84%**.

## 1. Motivation & Evaluation Paradigm Shift: Why Conventional Code Metrics Go Blind

As coding agents advance from local completion to autonomous software engineering, objectively measuring whether an agent can uncover and substantiate unknown defects from product specifications becomes paramount. Yet a survey of 11 mainstream test-generation and bug-fixing benchmarks reveals two pervasive sources of evaluation distortion (Table 1):
1. **Information-Leakage Shortcuts**: Targeted test benchmarks (TestEval, TestBench, TestGenEval, CLOVER) and proactive discovery benchmarks (TestExplora, Active-SWE) hand agents the target function, public entry interface, or files under review; issue-driven benchmarks (SWE-bench, SWT-Bench, TDD-Bench Verified, SWE-Cycle) directly provide failure symptoms or stack traces, turning specification auditing into following clues to reproduce a single known fault.
2. **Weak Proxy Metric Distortion**: Conventional test-generation evaluations treat test pass rate on the current or fixed codebase and line coverage as primary quality proxies, ignoring whether test assertions actually encode a **discriminative oracle capable of separating conforming from defective implementations**.

SpecEngineeringBench formalizes each instance as a quadruple $(r_i, d_i, e_i, \mathcal{B}_i)$—an unfixed buggy snapshot $r_i$, a user-facing neutral English PRD $d_i$, an offline Docker environment $e_i$, and a verifier-only coexisting defect set $|\mathcal{B}_i| \ge 4$—and splits evaluation into **two completely independent tasks sharing zero artifacts**:
- **Task 1 (Test Generation, $\pi_1$)**: Autonomously explore the full repository (median 80.4 kLOC) from the PRD, author an executable Pytest suite spanning `unit_test`, `integration_test`, and `acceptance_test`, and register exact `pytest_nodeid` entries without modifying production code or dependency manifests;
- **Task 2 (Defect Discovery and Reporting, $\pi_2$)**: Independently author and execute temporary test probes and submit a structured defect report to `/workspace/submission/report.json` containing exact reproduction commands, `repro.sh`, raw log evidence, and root-cause coordinates at three granularities (**File / Function / 1-based Code Line**).

## 2. Out-of-Band Dual-Snapshot Verification, Core Metrics, and `specbench` Safeguards

### 2.1 Harbor Physical Isolation and `nftables` Anti-Cheating Runtime

Built on **Harbor v0.23.0**, SpecEngineeringBench physically separates the execution environment from the ground-truth grading environment, closing both major cheating channels—reading hidden ground truth inside the container and querying upstream PRs over the internet:

```text
┌─────────────────────────────────────────────────────────────────┐
│ Agent Container (source-built from task{1,2}/environment/Dockerfile)
│  • Mounted inputs only: /workspace/prd.md + /workspace/repo (r_i)│
│  • Writable submission path only: /workspace/submission/         │
│  • Network isolation: host nftables blocks all egress except     │
│    model API hosts explicitly allowlisted via --allow-agent-host │
└──────────────────────────┬──────────────────────────────────────┘
                           │ Exports /workspace/submission/ artifacts only
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Independent Verifier Container (separate image holding ground truth)
│  • Holds: fixed snapshot r_i+, upstream PR patches, reference    │
│    coverage sets E_i / Δ_i, 3-granularity G_i^g & per-bug maps   │
│  • Task 1: Repeatedly replays registered tests on r_i and r_i+,  │
│    emitting task1-metrics.json (per-test fixed_exit & F2P flags) │
│  • Task 2: Evaluates report.json against reference coordinates   │
│    for 3-granularity & distinct-bug matching → task2-metrics.json│
└──────────────────────────┬──────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│ Offline Aggregation Auditor eval/specbench.py (collect → score)  │
│  • --require-complete enforces 100/100 instances (no silent drop)│
│  • Unifies 3 no-submission formats as 0 in instance means while  │
│    never polluting pooled HP denominators                        │
│  • Enforces exact check: HP * Num == sum(fixed_exit == 0)        │
└─────────────────────────────────────────────────────────────────┘
```

### 2.2 Task 1 Four-Dimensional Differential Execution Metrics

To overcome the blind spots of pass-rate-only or coverage-only grading, Task 1 combines four deterministic execution metrics alongside suite size $\mathrm{Num} = M^{-1}\sum_{i=1}^M |\mathcal{T}_i|$:

1. **Head Pass Rate (HP, Pooled Compatibility)**: Let $\mathcal{T}_i$ be the registered test set for instance $i$ and $\mathcal{H}_i \subseteq \mathcal{T}_i$ the subset passing on the **fixed snapshot $r_i^+$**, pooled across all $M$ instances:
   $$\mathrm{HP} = \frac{\sum_{i=1}^{M}|\mathcal{H}_i|}{\sum_{i=1}^{M}|\mathcal{T}_i|}$$
   Filters out syntax errors, broken mocks, and assertions conflicting with valid specifications.
2. **Fail-to-Pass Rate (F2P, Instance-Mean Discrimination)**: Let $\mathcal{F}_i \subseteq \mathcal{T}_i$ denote the subset of tests that **fail on the buggy snapshot $r_i$ and pass on the fixed snapshot $r_i^+$**, confirmed via **repeated execution on both snapshots** to strip flakiness, averaged equally across instances:
   $$\mathrm{F2P} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{F}_i|}{|\mathcal{T}_i|}$$
   Directly measures the fraction of submitted tests that genuinely discriminate defective from conforming behavior.
3. **Entry Coverage (EC)** and **Change-focused Coverage (CFG)**: On the fixed snapshot $r_i^+$, take the union of executable lines covered by the suite $\mathcal{C}_i$ (counting each line at most once) and compute its instance-averaged overlap with reference target-feature executable lines $\mathcal{E}_i$ and reference-fix changed executable lines $\Delta_i$:
   $$\mathrm{EC} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{C}_i \cap \mathcal{E}_i|}{|\mathcal{E}_i|},\qquad \mathrm{CFG} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{C}_i \cap \Delta_i|}{|\Delta_i|}$$
   All reference coverage targets remain strictly inside the verifier, hidden from the agent.

### 2.3 Task 2 Three-Granularity Localization and Strict "Distinct Bug Localization" Rules

1. **Three-Granularity Recall (LR) and Precision (LP)**: For granularity $g \in \{\mathrm{file}, \mathrm{function}, \mathrm{hunk}\}$, let $G_i^g$ be the reference target set, $P_i^g$ the predicted set, $a_i^g$ matched reference targets, and $b_i^g$ credited predictions:
   $$\mathrm{LR}_i^g = \frac{a_i^g}{|G_i^g|},\qquad \mathrm{LP}_i^g = \frac{b_i^g}{|P_i^g|}$$
   - **File level**: Normalized repository-relative path matching;
   - **Function level**: Exact file path plus qualified symbol name (e.g., `Class.method`), using `<module>` for top-level module edits outside function bodies;
   - **Hunk level**: Line-group matching in the **buggy snapshot $r_i$ coordinate frame** (named `LR_line` / `LP_line` in `specbench.py`), credited when a predicted line in the same file falls within tolerance **$\tau = 3$ lines** of the reference hunk; pure insertion edits in the reference fix are aligned via source-line anchors in the buggy snapshot.
2. **Distinct Bug Localization**: Each upstream PR defines one distinct bug. A bug is scored as localized ($z_{ib}=1$) only when the report **simultaneously satisfies three hard conditions**—(1) matches **all** reference files for that bug, (2) matches **all** reference function symbols (including `<module>`), and (3) achieves **strictly greater than 50%** hunk recall (at $\tau=3$) for that bug:
   $$\text{Bugs Localized (\%)} = 100 \times \frac{\sum_{i=1}^{M}\sum_{b\in \mathcal{B}_i} z_{ib}}{\sum_{i=1}^{M}|\mathcal{B}_i|}$$
   Reported overall, separately for single-file vs. cross-file bugs, and as the fraction of instances where 100% of evaluable coexisting bugs are localized.

### 2.4 Anti-Gaming and Integrity Audits in Open-Source Scorer `eval/specbench.py`

Inspecting the official 282-line scorer `eval/specbench.py` reveals rigorous anti-contamination engineering:
- **Completeness Enforcement Against Cherry-Picking Crashes**: `specbench collect` exits non-zero by default if any crashed trial lacks a verifier record or if duplicate `(instance, task)` records appear (requiring reruns or explicit `--latest`); `specbench score --require-complete --catalog manifest.json` enforces all 100/100 instances, preventing silent filtering of failed runs to inflate averages.
- **Principled Zero-Submission Accounting**: Explicitly recognizes all three verifier no-submission records (`task<N>-metrics.json` with `status: no_submission`, `task<N>-submission-status.json`, `verifier/empty-submission.json`) plus bare zero-reward `verifier/reward.json`; all are counted as **0 in 100-instance means for F2P / EC / CFG / Num / LR / LP** while **adding zero synthetic tests to the pooled HP denominator**, penalizing empty submissions without distorting pooled HP semantics.
- **Anti-Tampering and Internal Consistency Checks**: `trial_record()` explicitly excludes the `agent/` subdirectory so agent-forged JSON files with matching filenames can never be parsed; when per-test `testcase_results` exist, `test_counts()` asserts `len(results) == Num` and `|HP * Num - sum(fixed_exit == 0)| <= 1e-8`, eliminating silent drift between summary tables and per-test logs.

## 3. Comprehensive Results: Collapse of Proxy Metrics and the Localization Cliff

Full evaluation of 7 frontier coding agents (Claude-Opus-5, Claude-Sonnet-5, Kimi-K3, DeepSeek-V4.1-Flash, GLM-5.3 on Claude Code; GPT-6-Astra, GPT-5.6-Sol on Codex; all at high reasoning effort, no wall-clock limit) across all 100 instances (Tables 3 & 5):

| Model | HP (%) | F2P (%) | EC (%) | CFG (%) | Num | File LR/LP (%) | Func LR/LP (%) | Hunk LR/LP (%) | All Bugs (%) | Single-File (%) | Cross-File (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | 92.25 | 27.69 | 71.29 | 76.89 | 86.88 | 76.97 / 76.09 | 48.26 / 55.15 | 51.36 / 71.20 | 37.93 | 46.19 | 3.92 |
| Kimi-K3 | 93.48 | 25.00 | 77.53 | 81.20 | 120.50 | 80.64 / 76.26 | 51.60 / 54.94 | 51.98 / 69.72 | 42.72 | 52.14 | 3.92 |
| GLM-5.3 | **94.40** | 21.33 | 76.64 | 80.58 | 142.02 | 79.78 / 75.42 | 49.39 / 54.92 | 51.57 / 68.73 | 42.34 | 51.90 | 2.94 |
| Claude-Sonnet-5 | 90.65 | 21.78 | 68.23 | 72.88 | 68.74 | 62.89 / 73.82 | 40.08 / 50.49 | 41.20 / 66.33 | 33.14 | 40.63 | 2.00 |
| Claude-Opus-5 | 93.16 | 27.07 | 79.49 | 83.39 | 197.24 | 80.80 / **78.85** | 56.55 / 54.63 | 55.11 / **71.90** | 45.37 | 54.57 | **7.84** |
| GPT-5.6-Sol | 86.02 | **34.09** | 72.41 | 81.41 | 32.91 | 79.80 / 75.26 | 52.59 / **58.55** | 52.22 / 70.34 | 43.30 | 52.38 | 5.88 |
| GPT-6-Astra | 90.37 | 27.56 | **81.41** | **87.01** | 162.62 | **85.85** / 71.59 | **60.56** / 47.72 | **59.72** / 63.27 | **49.04** | **59.05** | **7.84** |
| **7-Model Mean** | **91.47** | **26.36** | **75.29** | **80.48** | **115.84** | **78.11 / 75.33** | **51.29 / 53.77** | **51.88 / 68.78** | — | — | — |

### 3.1 Dissection 1: Why HP and CFG Fail to Predict F2P (Table 4 & 49,317-Test Audit)

Per-test auditing of **49,317** registered tests across 500 evaluations from 5 systems yields decisive evidence:
- **67.44%** of tests **pass on both the buggy and fixed snapshots** (zero-discrimination hollow tests);
- Only **24.17%** constitute valid **F2P** tests;
- The remaining **8.39%** fail on the fixed snapshot;
- In **5.60%** of evaluations, passing tests exist on the fixed snapshot yet **F2P is strictly 0**.

Stratifying F2P across change-focused coverage (CFG) bands (Table 4):

| Model | CFG 0–20% | CFG 20–40% | CFG 40–60% | CFG 60–80% | CFG 80–100% |
| :--- | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | — | 19.19 | **32.15** | 22.96 | 30.06 |
| Kimi-K3 | 0.00 | **32.54** | 21.68 | 19.78 | 26.75 |
| GLM-5.3 | — | 21.49 | 15.47 | 12.25 | 24.40 |
| Claude-Sonnet-5 | 1.41 | 24.32 | 16.15 | 19.81 | 24.24 |
| Claude-Opus-5 | 0.00 | 29.80 | 23.49 | 18.42 | 29.90 |
| GPT-5.6-Sol | 2.00 | 32.05 | 18.80 | **32.98** | **37.82** |
| GPT-6-Astra | 1.12 | 7.35 | 22.26 | 26.52 | 29.77 |

Even inside the **80–100% highest change-coverage bracket**, F2P across all 7 models spans only **24.24%–37.82%**. Models also exhibit sharply contrasting risk profiles: GLM-5.3 posts the top HP (94.40%) yet dead-last F2P (21.33%) because it writes conservative assertions rubber-stamping the current implementation; GPT-5.6-Sol has the lowest HP (86.02%) and leanest suite (32.91 tests) yet wins top F2P (34.09%) by writing assertive PRD-derived checks willing to challenge buggy code.

### 3.2 Dissection 2: Granularity Bifurcation, Multi-Defect Omission, and Precision-Recall Trade-Offs

- **File → Function Cliff (-26.81 pp LR / -21.56 pp LP) Followed by Hunk Stabilization**: Models average 78.11% file recall, but drilling down to functions drops recall to 51.29% and precision to 53.77%; once the right function is pinpointed, hunk recall under $\tau=3$ barely drops further (51.88%) while precision rebounds to 68.78%. The true localization bottleneck lies in **confusing callers, helper routines, and actual root-cause functions within a file**.
- **Cross-File Collapse and Scarce Full-Instance Discovery**: Single-file bug localization reaches 40.63%–59.05%, while cross-file bugs collapse to **2.00%–7.84%**. Instances with every coexisting bug localized account for only **4.00%–11.00%**, leaving 70.71%–88.89% of instances in a "partial discovery" state (even after GPT-6-Astra finds at least one bug, 83.00% of those instances still omit other coexisting defects).
- **Divergent Precision-Recall Strategies**: GPT-6-Astra sweeps top recall across all three levels (85.85% / 60.56% / 59.72%) via broad reporting at the expense of the lowest precision across all three levels (71.59% / 47.72% / 63.27%); Claude-Opus-5 and GPT-5.6-Sol report more selectively, leading in File/Hunk LP (78.85% / 71.90%) and Function LP (58.55%), respectively.

### 3.3 Dissection 3: Defect-Type Skew, Failure Mechanisms, and Autonomous Testing Control (RQ3–RQ5)

- **Sharp Defect-Type Divergence (Table 6, 86 annotated instances)**: *Incomplete implementation* lags across the board (*Incomplete output* hunk LR 40.56%, *Incomplete configuration* 44.95%, *Incomplete data processing* 50.23%); in *Missing input validation*, even with 100% file recall, **95.65%** omit target functions and **93.48%** omit target hunks. Conversely, *Generic programming errors* (*Generic data-operation error* 98.89% file / 77.41% function LR; *Typo/symbol error* 79.46% hunk LR) are substantially easier to catch. Furthermore, at comparable ~50%–54% hunk LR, 35.38% of *Performance/resource issue* runs exhibit "100% precision with omissions," whereas **81.45%** of *Incomplete data processing* runs suffer simultaneous omissions and false positives.
- **Quantitative Failure Mechanism Taxonomy (RQ4)**:
  - Task 1 construction failures: **Mock configuration errors (37.5%)**, **assertion mismatches (31.6%)**, API/parameter errors (22.8%), invalid input/setup (7.4%), runtime exceptions (3.7%), syntax/collection errors (1.5%);
  - Task 2 localization failures: **Premature stopping (36.0%)**, underutilized evidence (30.9%), **truncated dependency tracing (25.0%)**, mistaking symptoms for root causes (25.0%), **defensive omission to preserve precision (19.9%)**, and wrong reporting granularity (4.4%).
- **Paired Gain and Precision Cost of Autonomous Test Authoring (RQ5, Table 7)**: Relative to running existing repository tests alone, authoring PRD-driven tests with GPT-5.6-Sol increases File/Function/Hunk LR by **+4.99 / +2.77 / +2.69 pp** (improving 31% of instances at function level and 35% at hunk level), while expanding total reported functions (+16.47%, 868→1,011) faster than hits (+9.79%, 521→572), lowering LP by **-2.74 / -1.60 / -3.25 pp**.

## 4. Deep Case Studies and Grader Boundaries

Four first-hand trajectory cases (Appendices C & D) illuminate subtle phenomena any Judge designer must confront:
1. **"All-Green, High-Coverage, Zero-Detection" Mirage (Apache Superset `episode-0003`, Case 4)**: GPT-6-Astra registers 99 tests earning **100.00% HP and 69.23% CFG**, yet **F2P = 0.00%**—treating 64 self-marked `xfail` and 18 `xpass` tests as bug evidence without encoding assertions that separate buggy from fixed execution.
2. **False-Negative Penalty on Real Bugs Outside the Reference PR Scope (Folium `episode-0001`, Appendix C.2)**: Faithfully following the PRD, GPT-6-Astra authors `test_string_keys_produce_valid_javascript(key='a"b')` and `Draw(export=True, export_position='topright')`. Both expose genuine PRD violations that still raise `SyntaxError` and `TypeError` on the fixed snapshot $r_i^+$ because the reference PRs did not fix them—failing to earn F2P credit, depressing HP to 83.65% (26/159 tests failing on $r_i^+$), and pushing Task 2 function LP down to 40.00% across 15 source-grounded findings (despite achieving 100.00% LR at all three granularities and localizing 5/5 reference bugs).
3. **Prior-Driven Hallucinated Contract Causing Dual-Snapshot Failure (Facebook Ax `episode-0004`, Case 6)**: Relying on library familiarity, GPT-6-Astra invents an incorrect weight-rescaling rule (expecting `[4.0, -60.0]` when the fixed code properly returns `[2.0, -3.0]`), crashing HP to 19.26% and F2P to 3.70%.
4. **3,448 Passing Legacy Tests Missing Fatal Boundary Faults (Textual `episode-0001` & Folium `episode-0004`, Cases 1–3)**: Thousands of passing repository tests omit assertions for critical spec boundaries (`TextOpacity` with `style=None`; `path_options` dropping `pane`), leaving legacy-test localization recall at 0%.

**Three Limitations of the Evaluator Itself (Judge Audit View)**:
1. **No Independent Replay of Task 2 Executable Evidence**: As disclosed in the Table 1 footnote, while Task 2 mandates `repro.sh` and raw log evidence, the automated verifier currently checks only `report.json` localization coordinate overlap without replaying each `repro.sh` inside a sandbox on $r_i$—leaving a theoretical loophole for static code guessing paired with shallow or fabricated logs.
2. **Closed-World Reference PR Ceiling Bias**: As Folium `episode-0001` demonstrates, real large repositories almost inevitably contain additional PRD violations beyond the curated PR subset; closed-world comparison against only reference PRs systematically penalizes stronger agents' HP and LP when they uncover genuine extra defects.
3. **Minor Metadata & Prompt Alignment Gaps**: 14 replacement instances still lacked defect-type labels at publication (RQ3 covers 86 labeled instances); additionally, Appendix A's LaTeX source shows legacy wording (`Test entry inferences`, `production entry functions and ranges`) remaining in Task 1's generic prompt template (flagged by an author TODO comment for pre-release reconciliation), meaning benchmark auditors should verify actual runtime payloads contain no leaked line ranges.

## Takeaways for Evaluation & Auditing (Judge)

### Dismantle the "High Pass Rate + High Coverage = Valid Tests" Illusion with Differential Dual-Snapshot Gates

- **Paper Anchor**: Across 49,317 registered tests, 67.44% pass identically on both buggy and fixed snapshots; even at 80%–100% CFG, F2P hovers at 24%–38%, with extreme cases like Superset posting 100% HP and 69.23% CFG at 0% F2P.
- **Actionable Judge Strategy**: When auditing code-benchmark graders or gating synthesized test suites, **never accept pass rate on the reference solution (HP) or line coverage as sufficient validation**. Enforce a mandatory **Differential Discrimination Audit**:
  1. Run against the reference fix $r^+$ (verify HP = 100%, zero false alarms);
  2. Run against at least one real buggy snapshot $r^-$ or controlled code mutant (verify F2P > 0 with discriminative assertions covering every stated requirement);
  3. Execute repeatedly ($k \ge 2$ runs) on both snapshots to strip flaky tests from genuine F2P signal;
  4. Statically lint tests for `pytest.mark.xfail`, excessive `unittest.mock` stubbing (the 37.5% failure source), and weak "does not crash" assertions.
- **Scope & Pitfalls**: Not every requirement admits a binary deterministic F2P test (e.g., stochastic latency regressions or browser visual rendering—as in Folium where an agent had to use a Node.js double to check DOM IDs rather than a live browser). Clearly separate deterministic contracts from statistical or visual soft contracts instead of forcing every check into a brittle binary test.

### Design Layered Localization Judges That Counter Both File-Level Hand-Waving and Defensive Omission

- **Paper Anchor**: File LR (78.11%) exceeds function LR (51.29%) by nearly 27 pp; cross-file bug localization sits at just 2%–8%; and RQ4 reveals 19.9% of localization misses stem from defensive omission to protect LP while 25.0% stem from mistaking failure symptom frames for root causes.
- **Actionable Judge Strategy**: For any benchmark scoring root-cause localization, security auditing, or evidence attribution, deploy a **three-tier nested + conjunctive whole-issue framework**:
  1. Never report file-level recall alone (too permissive and easily inflated); always drill down to symbol level (`Class.method` plus `<module>`) and hunk level (with calibrated tolerance such as $\tau=3$ and explicit source-anchor rules for pure insertions);
  2. Require **conjunctive whole-bug localization** (all files, all symbols, and >50% hunks matched) and split single-module vs. cross-module leaderboards so aggregate scores cannot mask cross-file failure;
  3. Co-report LR, LP, and report-volume expansion ratios to curb both recall-spamming and precision-driven under-reporting.
- **Scope & Pitfalls**: Line tolerance $\tau$ is sensitive to language idioms and refactoring granularity—too loose (e.g., $\tau=15$) rewards guessing anywhere in a function, while too tight ($\tau=0$) penalizes valid equivalent localization shifted by minor edits. While $\tau=3$ balances Python function edits well, calibrate sensitivity on a human-audited validation split before transferring to SQL, YAML, or monolithic functions.

### Institutionalize Out-of-Band Isolation and Anti-Omission Engineering (`nftables` to `--require-complete`)

- **Paper Anchor**: SpecEngineeringBench physically isolates Agent and Verifier images via Harbor v0.23.0, enforces host `nftables` egress blocking (allowlisting only API hosts), and embeds in `eval/specbench.py` mandatory `--require-complete` enforcement, unified zero-submission accounting that preserves pooled HP denominators, `agent/` directory exclusion against forged JSONs, and exact `HP * Num == sum(fixed_exit == 0)` consistency checks.
- **Actionable Judge Strategy**: Codify these five controls as a mandatory **Harness Audit Checklist**:
  1. **Egress & Secret Isolation**: Default-deny container egress with strict inference-host allowlists; never bundle ground-truth patches, reference tests, or grading scripts into Agent images (preventing the container-history leaks flagged by [SWE-Gym](./swe-gym.md));
  2. **Anti-Forgery Artifact Scanning**: Restrict aggregation CLIs to protected `verifier/` paths and explicitly ignore matching filenames inside agent-writable directories;
  3. **Zero Silent Trial Dropping**: Default scoring CLIs to `--require-complete`, blocking leaderboard output on infrastructure crashes rather than shrinking the denominator;
  4. **Separate Zero-Submission Penalties from Pooled Denominators**: Score missing submissions as 0 in instance means without fabricating entries in pooled test denominators, and disclose explicit `no_submission` counts;
  5. **Summary-to-Detail Identity Assertions**: Verify algebraic identities between raw per-item records and reported headline metrics programmatically.
- **Scope & Pitfalls**: Strict `nftables` blocking breaks tasks legitimately requiring live package installation or web retrieval (e.g., missing `pandas` in Folium). Pair egress blocking with build-time dependency freezing and pre-run container smoke tests.

### Address the "Closed-World Ground-Truth Ceiling" Behind False-Negative Penalties on Real Extra Bugs

- **Paper Anchor**: Folium `episode-0001` proves that strong agents (GPT-6-Astra) uncover real undocumented PRD violations (`Quoted dictionary keys`, `export_position`) that fail on $r_i^+$ simply because upstream reference PRs did not patch them, penalizing HP and slashing function LP to 40.00%.
- **Actionable Judge Strategy**: Whenever a benchmark evaluates on real large codebases using a historical PR subset as ground truth, actively manage the **open-world real defects vs. closed-world reference set** tension:
  1. Pair HP/LP reporting with a **sampled Open-World Audit channel** (human or strong verifier review of substantiated out-of-reference findings) to estimate the benchmark's undocumented-defect noise floor;
  2. Maintain versioned benchmark errata: when multiple independent models flag the same genuine PRD violation outside the reference set, either scope it out explicitly in the PRD or incorporate its reference fix so stronger models are not penalized for superior auditing;
  3. Weight recall, distinct-bug localization, and F2P more heavily when comparing frontier agents, and interpret precision drops carefully against report quality.
- **Scope & Pitfalls**: Never abandon deterministic reference verification for pure unverified LLM-as-a-Judge credit on extra claims—as [SWE-CoWork](./swe-cowork.md) empirically demonstrates, 31% of agent self-claimed completions fail real test verification, making unexecuted extra claims prime vectors for hallucination inflation.

### Close the Evidence-Authenticity Loop: Upgrade `repro.sh` from a Schema Field to Independent Replay

- **Paper Anchor**: Although Task 2 requires `repro.sh` and raw evidence paths, Table 1's footnote acknowledges that current scoring grades only coordinate overlap without independently replaying reproduction scripts.
- **Actionable Judge Strategy**: For defect-discovery, security-audit, and scientific-reproduction judges, turn evidence replay into a **hard verification gate**:
  1. Execute each submitted `repro.sh` inside a fresh container on the buggy snapshot $r_i$, verifying non-zero exit and key observed failure signals;
  2. Whenever a fixed snapshot $r_i^+$ exists, replay the same `repro.sh` on $r_i^+$ to confirm recovery to passing exit status (unifying Task 2 evidence chains with Task 1's F2P contract);
  3. Award localization coordinate credit strictly to findings backed by passing replay verification, blocking coordinate guessing from static code reading.
- **Scope & Pitfalls**: Replaying arbitrary agent-authored shell scripts carries hang, environment-mutation, and state-pollution risks; run every replay inside an ephemeral read-only sandbox with strict per-script timeouts and explicit exit-code conventions in the task contract.

### Perform Byte-Level Runtime Payload Inspection to Verify Paper Anti-Leakage Claims

- **Paper Anchor**: Despite the paper's no-location-hint specification, inspecting Appendix A's LaTeX source revealed stale legacy terms (`Test entry inferences`, `production entry functions and ranges`) and an inline author reconciliation note inside Task 1's generic prompt template.
- **Actionable Judge Strategy**: Never audit external or internal benchmarks solely from abstracts and prose claims. Conduct **Runtime Payload Inspection**—unpacking the actual mounted `instruction.md`, JSON inputs, environment variables, and filesystem snapshots inside the container to verify zero leaked target files/functions/line ranges, zero residual test fixtures or uncleaned `.git` histories, and exact alignment between prose metric definitions and executable scorer code.
- **Scope & Pitfalls**: Low-cost and high-leverage as a mandatory sign-off gate on benchmark release and version upgrades; when closed-source access prevents inspecting runtime payloads, explicitly caveat audit conclusions as "paper/public-code verified only; container runtime payload uninspected."

## References & Provenance

- Source collection table: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 1)
- Paper (arXiv 2611.32973): https://arxiv.org/abs/2611.32973
- Code & scoring CLI (`specbench`): https://github.com/TokenWave-AI/SpecEngineeringBench
- Project page: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
- Verification scope: Verified directly against the arXiv `2611.32973` LaTeX source `main.tex` (Sections 1–5, Tables 1–7, and Appendices A–E covering all prompts, case studies, and the 78-repository catalog), official repository `README.md`, `eval/specbench.py` source code, and project page.
