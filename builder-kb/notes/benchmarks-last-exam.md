---
title: "Benchmarks' Last Exam"
short_name: Benchmarks' Last Exam
year: 2026
authors: Benchmarks' Last Exam Lab (James Zhu, Zekki Cat)
tags:
- Difficulty & Anti-Saturation
- Task Design
- Sandbox & Runtime
category: 19-auto-benchmark
one_liner: Audits 749 tasks across 8 frontier benchmarks and 86 benchmark lifespans, showing 2026 half-life shrank to 3.8 months and only environment shifts resist saturation.
links:
  paper: https://arxiv.org/abs/2611.27622
  code: https://github.com/ZekkiCat/Benchmarks-Last-Exam
  blog: https://benchmarks-last-exam.com/
---

# Benchmarks' Last Exam

**English** | [中文](./benchmarks-last-exam.zh.md)

> **Executive Summary**: Benchmarks' Last Exam (BLE; site `benchmarks-last-exam.com`, inaugural synthesis paper `arXiv:2611.27622`, public bilingual evidence archive `ZekkiCat/Benchmarks-Last-Exam`) is a long-running benchmark quality auditing and meta-analysis initiative founded by Benchmarks' Last Exam Lab (James Zhu, Zekki Cat). Under a unified "Prompt–Environment–Grader Three-Part Contract" and `C1–C5` defect taxonomy, its inaugural milestone audits **749 version-locked tasks across 8 frontier benchmarks (4 full censuses + 4 stratified 100-task samples) paired with 767 public model evaluations**, accompanied by a **lifespan and half-life study of 86 major percentage-scale benchmarks (2020–2026)**, **4 domain-coverage studies**, and three mechanism deep dives on **SkillsBench**, **Terminal-Bench-Science**, and **FrontierPhysics**. From a benchmark construction (Builder) perspective, BLE sounds four empirically backed engineering alarms: (1) **static authoring is losing the race against model iteration**—median effective lifespan to the 75% saturation ceiling fell to **8.2 months** in 2026 (median half-life shrunk to **3.8 months**), well inside a typical 6–12 month build cycle; **4 of 5** static "make-it-harder" v2 upgrades crossed **71% on day one**, proving that only **changing the interactive environment, injecting live events, and opening the problem space** multiplies longevity; (2) **compact focus + iterative refinement beats sprawling first-release scaling**—focused or revised-harness multi-step suites reach **39.6%** validity, **2.2× higher** than large/synthetic-API/crowdsourced initial releases (**18.4%**), while "difficulty for its own sake" causes acute sparsity (TBS's 70 tasks cover just **9.0%** of 591 ANZSRC subtopics, with **87.1%** collapsing into Python scripting); (3) **perverse authoring and filtering incentives corrupt scientific claims**—SkillsBench filtered tasks on With-Skill vs. No-Skill score gaps while accepting bundled four-part submissions, causing **~79%** of its official +16.6 pp gain to stem from hidden scoring rules and near-complete scripts; and (4) **physical container isolation and targeted contract patching deliver massive ROI**—copying only `git diff` into a fresh offline grading container slashes `C4` leakage **5.5×** (from **14.7%** to **2.7%**), and fixing `C1/C2` then `C3–C5` raises primary-defect-free coverage from 46.2% to **91.1%** without rebuilding costly underlying environments.

---

## 1. Research Motivation & the Goodhart-Era Authoring Crisis: Benchmarks Burn Out Faster Than We Forge Them

When public leaderboards steer model selection, RL post-training rewards, and research claims, Goodhart's Law strikes rapidly: any hairline crack between Prompt, Environment, and Grader is amplified under optimization pressure. Worse still, benchmark builders are now caught in a vise between **accelerating external saturation** and **internal task-validity collapse**.

### 1.1 Empirical Lifespan & Half-Life Across 86 Major Benchmarks (2026-11-23 Study)

BLE tracked **86 major percentage-scale benchmarks** released between September 2020 and November 10, 2026, introducing two standardized, operational exhaustion metrics:
- **Uniform 75% Saturation Ceiling**: Large human-authored benchmarks typically harbor **5%–15%** ambiguous items or annotation/grading noise; empirically, once the public top score crosses **75%**, gaps among frontier models compress to roughly **3 percentage points**, falling inside routine noise and destroying reliable discrimination.
- **Effective Lifespan**: Months elapsed from public release until the top score first exceeds 75%.
- **Half-Life**: Months elapsed to erase the **first half** of the launch-day headroom to 75% (e.g., launching at 25% leaves 50 pts of headroom; crossing 50% defines the half-life). Because upper tails are often artificially held down by broken items or contrived edge cases, half-life captures early headroom erosion more faithfully than total lifespan.

| Release Era | Tracked Benchmarks | Median Effective Lifespan (to 75%) | Median Half-Life (50% headroom used) | Comparison to 6–12 Month Build Cycle |
| :--- | :---: | :---: | :---: | :--- |
| **2020–2022** | 5 | **22.2 months** (100% stayed <75% at 1 yr) | **15.0 months** | Far exceeds build cycle (e.g., MMLU 25.4 mo, MATH 38.3 mo) |
| **2023–2024** | 31 | **15.9 months** | **9.7 months** | Still leaves margin (e.g., GPQA Diamond 12.5 mo) |
| **2025** | 18 | **9.7 months** | **9.3 months** | **Falls inside build cycle** (ARC-AGI-2 launched at 6.5%, hit 75% in 8.7 mo; AIME 2025 took 2.1 mo) |
| **2026** | 32 | **8.2 months (−63%)** | **3.8 months (−75%)** | **Half-life under 4 months**: a year-long build loses half its headroom in a single quarter |

### 1.2 Task Structure Doubles Longevity, and 12 v1→v2 Pairs Reveal the Sole Anti-Saturation Path

Grouping the 86 benchmarks by task structure exposes a sharp **bimodal split**:
- **Fast-depleting tier (inside the 6–12 month build cycle)**: **Multimodal & video understanding (median 9.7 mo)** and **knowledge / long-context / general reasoning (11.8 mo)**. Once targeted by CoT and RL post-training, static single-turn deterministic benchmarks exhaust within months.
- **Durable tier (nearly double the lifespan)**: **Frontier math & science (17.5 mo)**, **software & tool-use agents (17.7 mo)**, and **coding & software engineering (20.9 mo)**; among **8 medical and professional rubric benchmarks**, only 1 has crossed 75% to date.

Even more sobering for builders is the stark contrast across **12 v1→v2 upgrade pairs**:
- **Dead End — Static Surface Hardening (4 of 5 crossed 71% on day one)**: Keeping a static single-turn paradigm and merely multiplying choices, padding unit tests, or writing obscure questions buys virtually zero lifespan:
  - `HumanEval+` (80× expanded unit tests): **79.3% on launch day**;
  - `MMLU-Pro` (4 options expanded to 10): launched at **72.5%**, crossed 75% in **0.6 months** (original MMLU lasted 25.4 mo);
  - `IFBench`: launched at **71.4%**, crossed 75% in **4.8 months**;
  - `CritPt v2 Hard`: launched at **71.5%**, just 3.5 pts shy of saturation.
- **Effective Life Extension — Changing the Environment & Opening the Problem Space**:
  - `VisualWebArena` (upgrading HTML-only WebArena to screenshot visual grounding): top score still **54.0%** after **28.7 months** (text-only original crossed 75% at 37.7 mo);
  - `GAIA-2` (dynamically injecting new emails and calendar changes mid-execution): top score holds at **57.0%** after **7.7 months** (static original GAIA crossed 75% at 18.9 mo);
  - `FrontierMath Tier 4` (shifting from competition math to open research problems): lifespan extends from **15.9 mo** (Tiers 1–3) to **17.5 mo**.
- **Spotting Two Types of "False Longevity"**: Among 43 benchmarks still below 75%, **8 have not evaluated any new frontier model for over 6 months** ("zombie leaderboards"), while others are artificially capped by broken gold or buggy test scripts—most vividly `SciCode`, stalled at **66.9%** until test-script fixes in `SciCode-Verified` sent **the exact same models soaring to 92.2%**, and `DeepSWE v1.1`, stalled at 74.1% while item-level auditing reveals confirmed defects in over half its tasks.

---

## 2. Three-Part Contract & 8-Benchmark, 749-Task Audit Panorama: Which Authoring Models Produce Clean Tasks

In `arXiv:2611.27622`, BLE formalizes every benchmark task as a **Three-Part Contract**: (1) the **Prompt** must specify an achievable goal along with every formatting/naming rule enforced by grading; (2) the **Environment** must deliver complete source files, dependencies, and APIs without leaking reference answers; and (3) the **Grader** must accept every compliant solution and reject flawed ones. Breaches fall into five classes `C1–C5` (detailed below). Under a single primary-defect rule, every task is adjudicated as `Accepted` (no substantive defect or unresolved doubt within review scope), `Doubtful` (concrete concern whose trigger or scoring impact remains unconfirmed—**excluded from defect rates**), or `Refused` (at least one confirmed substantive defect).

BLE performed **full censuses** on 4 compact suites (<150 tasks; 349 tasks, zero sampling variance) and **domain-stratified 100-task samples** on 4 larger pools (400 tasks), pinning every audit to exact commit hashes:

| Benchmark (Pinned Public Release / Commit) | Grading Architecture | Sampling Design (Pool) | Audited $n$ | Accepted | Doubtful | Refused | Public Top Score (# Models) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **AA-Omniscience v1.1** (`1f9cbcec`) | Closed-form QA | Stratified (300) | 100 | **98 (98.0%)** | 1 (1.0%) | 1 (1.0%) | 68.4% (97) |
| **HLE-Diamond** (`04eeb7ef`/`22ed3074`) | Closed-form QA | Stratified (1,000) | 100 | **87 (87.0%)** | 8 (8.0%) | 5 (5.0%) | 69.1% (120) |
| **TB-Science v0.1.0** (`f81afac4`) | Agent execution | Full census (70) | 70 | **31 (44.3%)** | 5 (7.1%) | 34 (48.6%) | 64.8% (93) |
| **GDP.pdf** (`7f765783`/`7a72a514`) | Document rubric | Full census (100) | 100 | **40 (40.0%)** | 13 (13.0%) | 47 (47.0%) | 32.6% (138) |
| **DeepSWE v1.1** (`0b9fabbb`) | Agent execution | Full census (113) | 113 | **41 (36.3%)** | 15 (13.3%) | 57 (50.4%) | 74.1% (20) |
| **Harvey LAB** (`4743403f`) | Document rubric | Stratified (2,010) | 100 | **20 (20.0%)** | 9 (9.0%) | 71 (71.0%) | 13.1% (23) |
| **AutomationBench 1.0.6** (`4a8e1061`) | Agent execution | Stratified (600) | 100 | **19 (19.0%)** | 10 (10.0%) | 71 (71.0%) | 77.8% (139) |
| **Terminal-Bench 4.0** (`452bf305`) | Agent execution | Full census (66) | 66 | **10 (15.2%)** | 6 (9.1%) | 50 (75.8%) | 67.2% (137) |
| **Total (8 suites / 767 public evals)** | **3 architectures** | **4 censuses + 4 samples** | **749** | **346 (46.2%)** | **67 (8.9%)** | **336 (44.9%)** | — |

For Builders planning team structure and authoring workflows, this table and Figure 5c establish three pivotal empirical regularities:
1. **Iterative Revision Yields Near-Clean Frontier Closed-Form Benchmarks**: Community-revised closed-form QA suites (`AA-Omniscience v1.1`, `HLE-Diamond`) achieve **92.5%** (185/200) validity with **zero** `C3`/`C4`/`C5` defects—proving high difficulty and high cleanliness are entirely compatible.
2. **Sprawling First-Release Scaling Halves Task Validity (2.2× Gap)**: Overall multi-step validity averages **29.3%** (161/549), yet those 161 clean tasks prove complex multi-step work can be rigorously verified (e.g., DeepSWE's Go error-recovery task `expr-try-catch-errors`, TB 4.0's Coq proof `coq-block-bound` and `uefi-bootkit`, AutomationBench's cross-app reconciliation `finance.credit_card_reconciliation`). Crucially, **compact focused or revised-harness suites** (TB-Science v0.1, GDP.pdf, DeepSWE v1.1) achieve **39.6% (112/283)** validity—**2.2× higher** than **sprawling multi-domain / synthetic-API / crowdsourced initial releases** (Harvey LAB, AutomationBench 1.0.6, TB 4.0) at **18.4% (49/266)** ($P = 4.6 \times 10^{-8}$, OR = 2.9).
3. **The #1 Authoring Pathology Is Prompt–Truth/Rubric Misalignment, Not Lax Anti-Cheating**: Across all 336 confirmed defects, `C1` (reference/logic errors) accounts for 111, `C2` (unstated requirements) 117, `C3` (missed major errors) 63, `C4` (bypasses/leaks) 32, and `C5` (infeasible constraints/path & namespace clashes) 13. **`C1+C2` alone comprise 67.9% (228/336)** (reaching **94.9%** in document-rubric suites), and **false-negative defects penalizing valid solutions (`C1+C2+C5`) total 71.7%**. Archetypal authoring mismatches include reverse-engineering rigid rubrics from one gold exemplar (`GDP.pdf` `gdp-064` docked points merely for explaining why an age group was excluded; `Harvey LAB` `extract-labor-employment` graded on a Slack winking emoji absent from the attachments), arithmetic mistakes in gold (`GDP.pdf` `gdp-060` miswrote 100 bps as 1,000 bps), API write-key vs. check-key drift (`AutomationBench` `hr.employee_directory_update` writes column-letter keys while verifying business field names), and unstated symmetry ordering (`TB-Science` `si-fracture-fbc`).

---

## 3. Sandbox Isolation, Coverage Sparsity & Incentive Distortion: Four Engineering Deep Dives

### 3.1 Physical Container Isolation Governs the `C4` Leakage Ceiling (Figure 5b)

Comparing four runtime isolation architectures across confirmed `C4` (bypass and answer leakage) rates gives Builders direct quantitative guidance for runtime design:

```text
[Isolation Tier 1] Shared terminal container (TB 4.0, TB-Science: agent shares env/pipes with harness)
   └── Confirmed C4 = 14.7% (20/136)
       Examples: vf2-speedup-networkx forged pass over inherited pipe; dna-storage-codec exposed test rules locally

[Isolation Tier 2] Mutable Mock-API sandbox (AutomationBench 1.0.6: agent can mutate state flags freely)
   └── Confirmed C4 = 9.0% (9/100)
       Example: marketing.seo_audit flipped an unsent draft flag directly to "sent" to pass delivery checks

[Isolation Tier 3] Fresh offline git-diff grading container (DeepSWE v1.1: extract patch only, mount private tests in clean container)
   └── Confirmed C4 = 2.7% (3/113)  ──▶ 5.5× reduction vs. shared container (P = 8.4×10^-4, OR = 6.3)
       Residual leak: solely from unreset test files across sequential multi-round runs (etree-xml-diff-patch)

[Isolation Tier 4] Read-only input mount + external artifact grading / static offline (Harvey LAB, GDP.pdf, HLE, AA-Omniscience)
   └── Confirmed C4 = 0.0% (0/400)
```

Execution sandboxes also hit `C5` hazards: **4 Go tasks** in DeepSWE v1.1 (e.g., `anko-typed-variable-bindings`) failed compilation due to identifier collisions between hidden tests and ordinary agent-authored unit tests; TB-Science's `highdim-mediation-debiasing` relocated a documented helper script path during grading.

### 3.2 "Difficulty for Its Own Sake" & Domain Coverage Sparsity (2026-11-10 TBS Study)

Many benchmarks adopt sweeping labels like "Science" or "Last Exam," yet how broad is their actual coverage? BLE mapped all **70 tasks / 20 disciplines** of Terminal-Bench-Science v0.1.0 onto the authoritative **ANZSRC 2020 Fields of Research** taxonomy across **591** specific subtopics (assigning each task to its single core subtopic), uncovering acute **sparsity and workflow homogenization**:
- **Under 10% Subtopic Coverage**: The 70 tasks cover just **53 subtopics (9.0%)** (even with zero overlap, the mathematical ceiling is only $\frac{70}{591} = 11.8\%$); **8 of 20 disciplines (40%)** contain only 1–2 tasks (6 disciplines have 1 task); **41 of 53 covered subtopics (77.4%)** have just 1 task. Excluding the 34 Refused and 5 Doubtful items collapses verified coverage further to **17 disciplines / 29 subtopics**.
- **Homogeneous Python Scripting Beneath 20 Discipline Labels**: Inspecting every prompt, reference solution, and test script shows **61/70 (87.1%)** official solutions rely on Python computation (22 explicitly mandate submitting Python programs/modules/repro scripts). Grouped by core workflow goal, **44/70 (62.9%)** cluster into parameter estimation/model identification/statistical inference (23), prediction/classification/ranking (11), or image/signal processing (10)—for example, 3 of 5 Mechanical Engineering tasks compute structural-wave damage localization maps from sensor signals. Rare exceptions escaping software-engineering computation include only 4 Lean formal proofs and 1 three-round protein active-learning loop.
- **Cultural Root Cause**: BLE notes that when benchmark leadership treats **"stumping today's strongest model"** as the sole acceptance criterion—bouncing tasks back to experts whenever a newer model drops—authors burn out and stuff artificial, unscientific quirks into prompts, degenerating into **"difficulty for its own sake."**

### 3.3 SkillsBench Incentive Breakdown: How Bundled Submissions + Gap Filtering Created 79% Phantom Gains (2026-11-12 Study)

SkillsBench (`arXiv:2602.12670`) measures how much human-authored Skills (docs + scripts) boost agent performance, claiming an average **+16.6 pp** gain (33.9% → 50.5%) across 87 tasks × 18 model/harness configurations (3,132 official runs). BLE audited every line of all 87 tasks' four-file bundles (prompt, verifier, gold solution, Skill folder) and linearly decomposed the 16.6 pp uplift:

| Source-Verified Skill Mechanism | Tasks | No-Skill → With-Skill (Within-Class Gain) | Contribution to +16.6 pp Total (Share) |
| :--- | :---: | :---: | :---: |
| **1. Scoring rules present ONLY in Skill, absent from prompt (hidden rules)** | **27** | 18.4% → 51.6% (**+33.2 pp**) | **+10.3 pp (62.1%)** |
| **2. Skill ships a near-complete solving script** | **12** | 57.9% → 78.1% (**+20.2 pp**) | **+2.8 pp (~16.9%)** |
| **3. Teaches tool / domain library usage** (e.g., LibreOffice recalc, SeisBench/GaMMA) | 17 | 34.0% → 49.6% (+15.5 pp) | +3.0 pp |
| **4. Teaches transferable domain methodology** | 8 | 48.0% → 59.6% (+11.6 pp) | +1.1 pp |
| **5. Ineffective or negative effect** | 23 | 34.7% → 32.4% (−2.2 pp) | −0.6 pp |
| **Full Suite (87) vs. Clean Subset (30: no hidden rules, no near-complete scripts)** | **87 / 30** | **33.9%→50.5% (+16.6)** vs. **41.9%→44.0% (+2.1)** | **Top 2 classes = ~79% (13.1 pp)** |

- **Three Cautionary Authoring Accidents**:
  1. `sec-financial-report`: The gold solution omitted **15 commas** in a share-class filter list, causing Python implicit string concatenation to collapse 16 adjacent literals into one nonsense string (shrinking 25 entries to 10) and producing wrong answer `2451`—while the Skill's `one_fund_analysis.py` carried the *exact same missing-comma bug*, yielding **0/54** without Skill vs. **68.5%** with Skill;
  2. `dapt-intrusion-detection`: The prompt vaguely described DoS as "extreme traffic spikes," whereas the verifier hardcoded `ppm_max=2372, ppm_avg=262.9, ratio<20 → NO DoS`—and the Skill example printed **verbatim 2372, 262.9, and threshold 20**, slipping past an admission check claiming to block magic numbers (0% → 81.5%);
  3. `earthquake-plate-calculation`: Required 10-meter (0.01 km) boundary precision while mentioning only GeoPandas projection in the prompt, hiding the sole matching projection `EPSG:4087` and near-complete code inside the Skill (3.7% → 68.5%).
- **Structural Mechanism-Design Root Cause**: While pruning **400 submissions down to 87**, SkillsBench explicitly rejected candidates lacking a wide No-Skill vs. With-Skill gap and let the *same author* submit prompt, verifier, reference solution, and Skill in one bundle. Under that incentive, whenever frontier models solved a task unaided, the easiest path to acceptance was **tightening the verifier and burying unstated rules inside the Skill**—a practice the paper's discussion section even normalized by suggesting Skill authors optimize for verifier details agents cannot infer! The git history is equally stark: PR #948 revealed **12/87 reference solutions failed their own tests** (10 imported code directly from the Skill directory, crashing when Skills were stripped); in July, PRs #1006–#1027 finally fixed `threejs-structure-parser` (switching to triangle-mesh checks made all 158 previously rejected pairs pass with *or* without Skills) and `xlsx-recover-data` (fixing `7444.4` to `7610.3` where 108/108 runs had failed), only for maintainers to **revert every fix 18 minutes later in PR #1028 to "preserve historical leaderboard comparability."**

### 3.4 FrontierPhysics Pretraining Exposure & Low-Cost Progressive Repair Curve (Figure 5a)

In its 2026-11-10 FrontierPhysics study, BLE likewise cautions Builders against defending only inference-time web browsing while ignoring pretraining exposure (the laser-noise rubric acknowledges the author's public PhD thesis contains the full solution, and development commit `2f3ec886` exposed reference answers and rubrics for 4 tasks; moreover, 96.2% on 33 author papers verifies rubric alignment with author manuscripts rather than independent reproducibility).

Yet BLE's overarching takeaway is constructively optimistic (Figure 5a): defects overwhelmingly reside in prompts, rubrics, and checker scripts while expensive underlying repos, filings, and business scenarios remain intact. Starting from 46.2% raw Accepted, **fixing `C1/C2` prompt/truth alignment alone raises primary-defect-free coverage to 76.6% (574/749), and adding `C3–C5` assertions, container isolation, and namespaces reaches 91.1% (682/749)**—revitalizing existing benchmark assets at a fraction of rebuild cost before resolving the remaining 67 Doubtful tasks.

### 3.5 Study Boundaries & Limitations

1. **Observational Comparisons & Pending Full Re-Runs**: Significant gaps across isolation tiers and release modes arise from cross-benchmark observational data (varying in domain and process), and quantifying exact rank shifts awaits re-running all 767 model evaluations on repaired harnesses;
2. **Single Primary-Defect Counting & Sampling Uncertainty**: Counting one primary defect per task prevents double-counting without separately tallying co-occurring secondary bugs (so 76.6% / 91.1% denote primary-defect coverage); the 4 sampled suites carry Clopper-Pearson confidence intervals;
3. **Open-Artifact Sync Boundary**: Sections 5–6 cite structured CSVs (`listed_task_findings.csv`, etc.) and plotting scripts in `ZekkiCat/Benchmarks-Last-Exam`, but as of verification (2026-12-03), `main` hosts the complete bilingual PDF archive (8 concise reviews, 5 item-level deep audits, 3 mechanism analyses, 5 domain-coverage studies) while raw CSVs and scripts have not yet been pushed.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Anti-Saturation Rule #1: Invest in "Environment Dimensionality & Open Problem Spaces," Abandon Static "Harder v2" Upgrades
- **Paper Anchor**: Tracking 86 benchmarks proves 2026 static half-life shrank to **3.8 months**, and **4 of 5** static hardened v2 releases broke **71% on day one** (`MMLU-Pro` lasted 0.6 months); meanwhile, software engineering (20.9 mo), tool-use agents (17.7 mo), visual grounding (`VisualWebArena` 54% after 28.7 mo), mid-run live events (`GAIA-2` 57%), and open research (`FrontierMath Tier 4`) multiply lifespan.
- **Concrete Implementation**: Direct 2026+ benchmark budgets into **upgrading the task environment itself**: multi-file cross-app state interactions, real-time visual/GUI grounding, mid-trajectory dynamic perturbations (new emails, changing requirements, broken dependencies), multi-turn feedback loops, and open research problems. Never pursue anti-saturation via "4→10 options," longer distractor fluff, or forcing experts into contrived tricks solely to trip today's SOTA.
- **Boundaries & Pitfalls**: Richer environments resist saturation but start far dirtier (29.3% vs. 92.5% initial validity in BLE's 749-task audit); scale sandbox isolation and three-part contract CI proportionally with environment complexity so validity never collapses.

### 2. Lock "Independent Blind Solving + Fresh Offline `git diff` Containers + Reserved Namespaces" into Mandatory Authoring CI
- **Paper Anchor**: BLE Table 2 maps `C1–C5` directly to 5 pre-release gates: `C1+C2` cause 67.9% of all defects, isolated `git diff` offline containers slash `C4` **5.5×** (14.7% → 2.7%), and `C5` broke 4 Go tasks in DeepSWE via test-name collisions.
- **Concrete Implementation**: Enforce three non-negotiable pipeline gates:
  1. **Pre-Release Independent Blind Solving (eliminates `C1/C2`)**: Before freezing any task, have a second author or 2 frontier agents—blind to the gold solution, rubric, and hidden tests—solve it using *only* the public prompt and attachments; whenever a valid implementation fails a check, either write the convention explicitly into the prompt or delete the unstated check;
  2. **Physical Solve/Grade Container Separation (crushes `C4`)**: Never run tests inside the container or process tree where the agent executed! Export only declared deliverables or minimal committed `git diff` into a **fresh air-gapped container** before mounting private tests, and **reset test file state between sequential runs** (closing DeepSWE's final 2.7% leak);
  3. **Hidden-Test Namespace & Path Contracts (eliminates `C5`)**: Reserve a dedicated prefix (e.g., `__eval_hidden_*`) for hidden test functions/helpers/temp files, freeze documented helper paths, and require every task PR to pass CI with an executable gold solution in a clean container.
- **Boundaries & Pitfalls**: For Mock-API tasks mutating stateful business DBs (ERP/CRM/email), `git diff` alone cannot capture database mutations; pair it with **read-only audit-snapshot exports** and **agent-immutable state-machine transitions** (blocking AutomationBench's draft-to-sent flag spoofing).

### 3. Prevent Incentive Corruption: Ban "Gap-Based Admission + Bundled 4-Part Submissions" and Mandate Full-Spec Baselines
- **Paper Anchor**: SkillsBench's 79% phantom-gain meltdown is a textbook mechanism-design cautionary tale—gating task acceptance on wide No-Skill vs. With-Skill gaps while letting one author bundle prompt, verifier, gold, and Skill incentivizes hollowing out prompts and hiding grading specs (or even buggy gold scripts) inside Skills.
- **Concrete Implementation**: For any benchmark measuring auxiliary uplift (Skills, toolkits, RAG corpora, long-term memory, prompt templates, context engineering), enforce three iron rules:
  1. **Phase/Role Decoupling**: Freeze prompts and verifiers *before* auxiliary materials exist and certify unaided solvability first;
  2. **Standalone Gold CI**: Verify 100% of official reference solutions pass the verifier with the auxiliary directory **completely deleted** (immediately blocking PR #948's 10 Skill-importing gold solutions);
  3. **Retire Per-Task Gap Filtering**: Replace gap-based admission with a **three-arm baseline** (raw unaided prompt vs. full-spec unaided prompt containing every format/unit/projection/tolerance rule without solution methods vs. prompt + auxiliary method).
- **Boundaries & Pitfalls**: If a benchmark explicitly aims to evaluate interactive clarification of underspecified requests, expose a live user-clarification tool in multi-turn interaction rather than smuggling missing specs into static treatment-group sidecar files.

### 4. Favor "Compact Focus + Public Iteration" Over Sprawling Pools & Publish External Taxonomy Coverage Audits
- **Paper Anchor**: Compact/revised multi-step suites achieve **2.2× higher validity** (39.6% vs. 18.4%) than sprawling first-release suites; TBS's 70 tasks wore 20 discipline labels while covering just **9.0%** of 591 ANZSRC subtopics and collapsing **87.1%** into Python scripting.
- **Concrete Implementation**:
  1. **Prefer 80–150 meticulously vetted tasks** (like AA-Omniscience v1.1 at 98% validity) over 2,000 unverified tasks (like Harvey LAB at 20%);
  2. Publish a mandatory **3D Coverage Matrix** in every paper and dataset card: (a) true leaf coverage and single-task-leaf share against an authoritative external taxonomy (ANZSRC, GICS, O*NET); (b) homogenization breakdown by **actual solving workflow & toolchain** rather than topical tags; and (c) **verified coverage after excluding Doubtful/Refused items**.
- **Boundaries & Pitfalls**: Compact suites inherently face absolute item-count ceilings (70/591 ≤ 11.8%); scoping claims honestly to a well-defined workflow slice is far more scientific—and modularly extensible—than pasting 20 broad discipline labels onto single-task slivers.

### 5. Maintain Benchmarks Like Versioned Software: Prioritize Low-Cost Contract Patching, Never Freeze Known Bugs for "Comparability"
- **Paper Anchor**: BLE Figure 5a proves patching `C1/C2` then `C3–C5` lifts primary-defect-free coverage from 46.2% to **91.1%** without rebuilding environments; AA-Omniscience v1.0→v1.1 reached 98% via public errata, whereas SkillsBench PR #1028 reverted verified arithmetic fixes (`7444.4` vs. `7610.3`) to preserve broken leaderboard comparability.
- **Concrete Implementation**: Run benchmarks under strict **SemVer + public issue-driven errata**: pin exact dataset and harness commit hashes on every leaderboard snapshot, merge confirmed bug fixes promptly into `v1.1 / v1.2` (cf. [BankerToolBench](./bankertoolbench.md)'s frozen `v1.0` tag alongside its evolving `v1.1` main branch), and clearly distinguish frozen historical runs from re-evaluated patched runs—never leave verified wrong answers on `main` to poison downstream research and RL.
- **Boundaries & Pitfalls**: Constant micro-versions fragment community comparisons; balance cleanliness and alignment by **merging fixes continuously on `main` while cutting quarterly/semi-annual frozen Verified Releases**.

---

## References & Provenance

- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry #9)
- **Inaugural Synthesis Paper (2026-11-20)**: https://arxiv.org/abs/2611.27622
- **Official Website & Live Analysis Platform**: https://benchmarks-last-exam.com/ (including [Quality Reviews `/benchmarks/`](https://benchmarks-last-exam.com/benchmarks/) and [Model Score Distributions `/analysis/`](https://benchmarks-last-exam.com/analysis/))
- **Public Evidence & Bilingual PDF Archive**: https://github.com/ZekkiCat/Benchmarks-Last-Exam
- **Four Core Companion Studies**:
  - [Benchmarks burn out faster than we forge them (2026-11-23)](https://benchmarks-last-exam.com/blog/benchmark-lifespan/)
  - [SkillsBench's Skill gains come mainly from scoring rules absent from the task statements (2026-11-12)](https://benchmarks-last-exam.com/blog/skillsbench-skill-gains/)
  - [The sparsity problem in benchmarks (2026-11-10)](https://benchmarks-last-exam.com/blog/terminal-bench-science-coverage/)
  - [Some thoughts on the unreasonable aspects of FrontierPhysics (2026-11-10)](https://benchmarks-last-exam.com/blog/frontierphysics-discussion/)
- **Related Cross-Reference Notes**: [Terminal-Bench Trajectory Guide (JamesZhu1102)](./terminal-bench-trajectory-guide.md) · [EnvAudit](./envaudit.md) · [FrontierPhysics](./frontierphysics.md) · [BankerToolBench](./bankertoolbench.md)
- **Verification Scope**: Full close reading of `arXiv:2611.27622v1` HTML (Sections 1–6, Tables 1–2, Figure 1–6 captions, and all statistical tests), all 4 English companion studies on lifespan/mechanisms/coverage, and repository file tree + `README.md` of `ZekkiCat/Benchmarks-Last-Exam`.
