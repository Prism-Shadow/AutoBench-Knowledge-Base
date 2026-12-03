---
title: "SWE-smith: Scaling Data for Software Engineering Agents"
short_name: SWE-smith
year: 2025
authors: Stanford University, Princeton University, Alibaba Qwen (John Yang, Kilian Lieret, Carlos E. Jimenez, Alexander Wettig, Kabir Khandpur, Yanzhe Zhang, Binyuan Hui, Ofir Press, Ludwig Schmidt, Diyi Yang)
tags:
  - Deterministic Verification
  - Anti-Cheating & Isolation
  - Solvability & Grader Self-Checks
category: 21-data-synthesis
one_liner: Dissects the 50K synthetic SWE execution verification funnel, hidden-test anti-tampering boundaries, learned difficulty grading, and deterministic failure attribution trees.
links:
  paper: https://arxiv.org/abs/2504.21798
  code: https://github.com/SWE-bench/SWE-smith
  dataset: https://huggingface.co/datasets/SWE-bench/SWE-smith
  site: https://swesmith.com/
---

# SWE-smith: Scaling Data for Software Engineering Agents

**English** | [中文](./swe-smith.zh.md)

> **Executive Summary**: Published by Stanford, Princeton, and Alibaba Qwen as a **NeurIPS 2025 Datasets & Benchmarks Spotlight**, SWE-smith combines four defect-synthesis engines with a 2-minute Fail-to-Pass (F2P) deterministic execution filter across **128 zero-overlap Python repositories** (125 unified Docker images / 290.54 GB) to generate **50,137 executable tasks** and train `SWE-agent-LM-32B` to **40.2% single-attempt Pass@1 on SWE-bench Verified**. Examined from an **evaluation verification, anti-cheating isolation, and diagnostic Judge** lens, SWE-smith delivers four rigorous methodological contributions and source-level audit findings: (1) a **dual-snapshot differential execution funnel and strict grading state machine** (`valid.py` / `grading.py` / `eval.py`) that blocks false positives via "missing test = failed + mandatory full F2P and P2P pass"; (2) an explicit **Appendix C.2 red line ("synthetic training set ≠ evaluation benchmark")**, coupled with our direct inspection of live `swesmith/harness/utils.py` source showing the team later added **"two-commit branch test hiding + pre-grading `git checkout` forced rollback of tampered test files"**—which in turn flags residual `.git` ancestor history leakage as a critical audit point; (3) quantitative proof of **criterion-leakage toxicity** (exposing F2P tests in prompts slashes student reproduction-script writing by **66%**) and **language-overfitting blind spots** (the new 9-language, 300-task **SWE-bench Multilingual** instantly drops the 40.2% 32B model to **8.4%**); and (4) a **zero cross-tier error 32B learned difficulty judge** (75.3% accuracy) plus a **deterministic agent failure attribution tree** proving that **repetitive actions ($\ge 10$ consecutive repeats correlate with 89% failure) are a symptom of being stuck rather than the root cause** (forcing scaffold loop-breakers actually drops resolve rate from 40.2% to 38.4%).

## 1. Background & Core Judge Question: Can Executable Synthetic Tasks Double Directly as an Evaluation Benchmark?

SWE-smith shifts execution-based unit-test verification upstream—from "grading model patches" to "filtering whether synthesized defects are valid": candidate defects are batch-injected inside a unified snapshot environment, keeping only patches that reliably break existing tests (F2P $\ge 1$) without timing out, cheaply yielding 50K tasks (\$1,360) equipped with deterministic 0/1 rewards and gold solutions (reversing the bug patch). From a Judge perspective, the central questions are: **Where are the reliability boundaries of this verification and grading harness? Why do the authors explicitly warn against using it directly as a benchmark? And what reusable evaluation standards can we distill from its difficulty judge, multilingual sentinel suite, and behavioral failure attribution?**

## 2. Execution Verification State Machine, Grading Source Dissection & Anti-Cheating Boundaries

Synthesizing Appendices A.1 / A.3 / C.2 with line-by-line auditing of GitHub source `swesmith/harness/{valid,grading,eval,utils}.py`, SWE-smith's verification and grading loop rests on three deterministic lines of defense:

```text
[Layer 1: Dual-Snapshot Differential Execution Funnel (swesmith/harness/valid.py + grading.py::get_valid_report)]
  Run tests on clean baseline snapshot ──▶ postgold_sm (baseline test status map)
  Apply bug patch & run tests          ──▶ pregold_sm  (strict 2-min timeout blocks infinite loops/slow mutants; 100,074 → 50,137, 50.1% yield)
  Diff strictly over postgold_sm ∩ pregold_sm intersection:
    • pre=FAILED ∧ post=PASSED ──▶ FAIL_TO_PASS (target fix set; mandates |F2P| ≥ 1)
    • pre=PASSED ∧ post=PASSED ──▶ PASS_TO_PASS (regression guard set; prevents breaking existing functionality)
    • pre=FAILED ∧ post=FAILED ──▶ FAIL_TO_FAIL | pre=PASSED ∧ post=FAILED ──▶ PASS_TO_FAIL
                                          │
                                          ▼
[Layer 2: Live Repo Two-Commit Test Hiding & Anti-Tampering Rollback (swesmith/harness/utils.py::run_patch_in_container)]
  Mirror task branch has two commits: Commit 1 (buggy state, tests intact) ──▶ Commit 2 (deletes F2P test files; agent sees HEAD)
  Container grading sequence:
    1. git checkout {instance_id} → git checkout HEAD~1 (restores hidden F2P test files into working tree!)
    2. git apply model_patch (under --is_gold, applies git apply --reverse for gold solvability self-check!)
    3. git checkout -- {f2p_files + p2p_files} (forcibly resets all test files, crushing test-editing/assertion-deletion hacks!)
                                          │
                                          ▼
[Layer 3: Sentinel Integrity Checks & Strict All-Pass Verdict (swesmith/harness/grading.py::get_eval_report)]
  • Hard aborts: APPLY_PATCH_FAIL / TESTS_TIMEOUT or missing/inverted TEST_OUTPUT_START..END immediately yield resolved=False
  • Strict verdict (ResolvedStatus.FULL): requires ∀t ∈ F2P: passed(t) ∧ ∀t ∈ P2P: passed(t) (PASSED or XFAIL)
  • Missing = failed: test_failed() treats `case not in eval_sm` identically to FAILED/ERROR, blocking import crashes or skipped collection
```

### 2.1 Execution Verification Funnel Boundaries & `grading.py` Anti-False-Positive Mechanics

1. **Test Coverage Caps the Deterministic Verification Funnel (Tables 10–11)**: Overall F2P yield across 100,074 candidate patches is **50.1%** (50,137 tasks), yet repo-level variance is stark—10 repos yield $0\text{–}25\%$, 31 yield $25\text{–}50\%$, 60 yield $50\text{–}75\%$, and 27 yield $75\text{–}100\%$. Low-coverage repos admit abundant "silent defects" where syntax and logic break while every test stays green. Across engines, `Combine` reaches **96.9%** yield by aggregating already-verified single-function patches, whereas `Class Shuffle Funcs` yields just **1.88%** (reordering class method definitions rarely alters runtime behavior).
2. **Gold Self-Checks & the `f2p_only` Trade-Off**: `eval.py` natively supports `--predictions_path gold`, applying every task's bug patch in reverse (`--reverse`) inside the container to confirm 100% gold solvability. It also offers `--f2p_only` to run only files containing F2P tests for rapid screening, but formal evaluation must disable this flag and run full P2P suites to catch "pass target tests by breaking unrelated modules" regressions.

### 2.2 "Synthetic Training Set ≠ Evaluation Benchmark": Four Vulnerabilities & Source-Level Anti-Cheating Audit (Appendices A.1, C.2, D & `utils.py`)

Appendix C.2 candidly states that SWE-smith instances are **not yet suitable as a direct public evaluation benchmark**. Combining paper evidence with source auditing exposes four core evaluation defense gaps:

| Evaluation Security & Authenticity Axis | Paper-Version Reality & Empirical Evidence | Live Repo Evolution & Residual Cheating Risk Audit |
| :--- | :--- | :--- |
| **1. Missing Hidden Tests & Test Tampering** | Appendix A.1 omits `test_patch`; all F2P tests remain readable and runnable during inference, letting agents inspect assertions or edit tests to pass | Latest `utils.py` adds two-commit branches (Commit 2 deletes F2P files; grading checks out `HEAD~1` to restore tests, then runs `git checkout -- {test_files}` to undo edits); **however, unless `.git` history is physically purged, running `git log` / `git show HEAD~1` inside the inference container can still leak hidden tests and the inverted gold bug commit!** (Same high-severity class as `SWE-bench #465` in [SWE-Gym](./swe-gym.md)) |
| **2. Prompt Criterion-Leakage Toxicity** | Table 5 (600 PR Mirror ablation): pasting 1 F2P test source + log into the Issue inflates teacher solves to `390` (vs. LM Issue `328`) yet **slashes student reproduction-script writing on Verified 500 by 66% (379 → 127)** and drops solve rate to `7.3%` | Proves that grading-criterion leakage not only compromises one-off eval fairness but systematically destroys an agent's core reproduction ability across training loops |
| **3. Problem Ambiguity, Spoilers & Temporal Drift** | LM-generated issues lack SWE-bench Verified-grade human disambiguation and spoiler audits; PR Mirror recovers **92/100** real Django SWE-bench tasks (84 exact F2P), yet legacy issue line references can drift from the latest codebase | Direct benchmarking on unaudited statements injects noise and unsolvable false negatives; promoting tasks to a benchmark requires human or strong-Judge ambiguity and spoiler dual-filtering |
| **4. Monolingual Blind Spot & Contamination Isolation** | Strictly excludes all 12 SWE-bench repos for zero repo overlap; yet newly built **SWE-bench Multilingual** (300 tasks / 9 languages / 42 repos) immediately collapses the 40.2% Python-tuned 32B model to **8.4%** (base 6.5%, Claude 3.7 **43.0%**) | Monolingual Python leaderboards drastically overestimate multilingual generalization—spot checks caught the fine-tuned 32B writing Python syntax inside non-Python repositories |

The table below summarizes the newly released **SWE-bench Multilingual (300 tasks / 9 languages / 42 repos, Appendix F.2 Table 15 & F.4)** composition and cross-language collapse—collected by one author following the SWE-bench pipeline and **manually disambiguated by 3 authors**, averaging 48 edited lines and median 1 F2P test, fully compatible with the SWE-bench grading stack:

| Language Group (9 Languages, 300 Tasks Total) | Representative Open-Source Repos (42 Repos Total) | Tasks | Cross-Language Performance Comparison (SWE-agent Pass@1) |
| :--- | :--- | :---: | :--- |
| **C / C++** (6 repos) | `redis/redis` (12), `fmtlib/fmt` (11), `jqlang/jq` (9), `micropython`, `valkey`, `nlohmann/json` | 42 | **Claude 3.7 Sonnet**: **43.0%** |
| **Go** (5 repos) | `caddyserver/caddy` (14), `prometheus` (8), `gin` (8), `hugo` (7), `terraform` (5) | 42 | **`SWE-agent-LM-32B` (Python fine-tuned)**: **8.4%** |
| **PHP / Java / JS & TS** | `laravel` (13), `lombok` (17), `lucene` (9), `preact` (17), `axios` (6), `babel` (5), `vuejs/core` (5) | 43 / 43 / 43 | `Qwen2.5-Coder-32B-Instruct` (base): **6.5%** |
| **Ruby / Rust** (13 repos) | `rubocop` (16), `fluentd` (12), `tokio` (9), `bat` (8), `axum` (7), `ruff` (7), `ripgrep` (2) | 44 / 43 | **Diagnosis**: pure Python SFT adds only +1.9 pp and causes cross-language syntax contamination |

Additionally, **Table 5 (Quantitative Issue Criterion-Leakage Ablation, 600 PR Mirror tasks matched to 259 resolved traces training 7B)** directly reveals how test leakage degrades agentic behavior:

| Issue Information Exposure Format | Teacher Solves (/600) | Verified Pass@1 (%) | Key Behavioral Probe & Judge Interpretation |
| :--- | :---: | :---: | :--- |
| **Original** (real GitHub Issue) | 319 | **7.8 ± 1.8** | Authentic benchmark reference |
| **LM** (Verified-style synthetic Issue) | 328 | **7.7 ± 1.5** | Proactively writes reproduction scripts **379 times** across 500 Verified tasks; highest action diversity (550 unique actions) |
| **F2P Test** (feed unit-test source + log directly) | **390 (inflated)** | 7.3 ± 1.9 | **Criterion-leakage backfire**: proactive reproduction scripts plunge to **127 (-66%!)** |
| **Fixed** (7-tier weighted templates) | 259 | 6.4 ± 1.5 | Highly homogenized traces; unique actions shrink **31%** (379 vs. 550) |

## 3. Learned Difficulty Judge, Execution-Filtered RFT Evidence & Deterministic Behavioral Failure Attribution

### 3.1 Zero Cross-Tier Error 32B Learned Difficulty Judge (Appendix E & Table 14)

Trained on **1,699 three-annotator majority/median human effort labels** released by OpenAI for SWE-bench Verified (original 4 tiers: `<15m` 24.5%, `15m–1h` 53.5%, `1–4h` 19.4%, `4h+` 2.8%, merged into 3 tiers `easy / med / hard`, 80/20 stratified split, taking `problem_statement + solution_patch` as input), the team Unsloth LoRA fine-tuned `Qwen2.5-32B-Instruct` into a learned difficulty Judge:
- **Internal Ordinal Calibration**: Achieves **75.3%** test accuracy with **zero cross-tier errors—every misclassification is off by at most 1 tier (never confusing `<15m` with `1h+` or vice versa)**;
- **External Pass-Rate Monotonicity Calibration (Section 4.1)**: Sampling 1,000 tasks per tier and running Claude 3.7 confirms strict monotonic decay: **Easy 58.6% → Medium 41.0% → Hard 17.0%**. Yet 500-trace SFT mixtures calibrated to mean difficulty 2 / 4 / 6 / 8 score virtually identically downstream (**12.4% / 10.8% / 13.6% / 12.2%**), showing that difficulty rubrics excel at measuring benchmark anti-saturation without mapping linearly to SFT training value.

| Dataset / Synthesis Strategy (Table 14, scored easy=1 / med=5 / hard=9) | Evaluated Tasks | Composite Mean Score | Easy (`<15m`) | Med (`15m–1h`) | Hard (`1h+`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `SWE-bench` (Full / Lite / Verified) | 2,294 / 300 / 500 | **5.014** / 3.893 / 3.960 | 438 / 93 / 173 | 1,408 / 197 / 284 | 446 / 10 / 43 |
| `SWE-bench Multimodal` / [SWE-Gym](./swe-gym.md) (Full / Lite) | 510 / 2,438 / 230 | **6.036** / **5.625** / 3.890 | 55 / 288 / 67 | 265 / 1,456 / 156 | 186 / 664 / 4 |
| `SWE-smith`: **LM Modify** / **Procedural** | 1,000 each | **3.304** / **3.596** | 441 / 374 | 542 / 603 | 17 / 23 |
| `SWE-smith`: **PR Mirror** / **LM Rewrite** / **Combine** | 1,000 each | **4.876** / **5.272** / **5.720** | 206 / 68 / 52 | 619 / 796 / 716 | 175 / 136 / 232 |

### 3.2 Execution-Filtered RFT Validation & Bug Coverage Structural Health (Appendices C.2 & F.4)

- **Execution-Filtered RFT Consistently Beats Random Trajectories (Fig. 23)**: Across five training scales $n \in \{100, 200, 400, 800, 1600\}$ (each averaged over 3 Verified Pass@1 runs), retaining only unit-test-passing trajectories decisively outperforms unfiltered random rollouts, confirming that interactive SWE training requires execution ground truth for denoising; pairing `Per-Instance Cap = 3` (6,457 → 5,016) with 6 independent Pass@1/Pass@k runs (Fig. 22) ensures main-table statistical stability;
- **Bug Coverage (Test-Surface Breadth)**: Defined as the fraction of unique repository unit tests broken by at least one task in the dataset (on Flask: SWE-bench achieves just **7.25%** [15/207] vs. SWE-smith's **89.03%** [422/474]), providing a sharp structural metric for diagnosing whether a coding benchmark over-concentrates on a narrow subset of modules.

### 3.3 Deterministic Agent Behavioral Telemetry & Three-Tier Failure Attribution Tree (Section 4.2 & Appendix F.5)

SWE-smith introduces a **zero-LLM-cost deterministic behavioral and failure diagnostics pipeline**:
1. **Base Command Normalization & Action-Repetition Probe (Appendix F.5.2)**: Any bash command undergoes 3-step normalization (strip leading env vars → take final command of `&&`/`;` chains → strip args to keep primary/two-word subcommand) to track longest consecutive repeated base-command runs. Empirically, **over 25%** of `SWE-agent-LM-32B` trajectories exhibit consecutive repeat streaks of length $\ge 10$ (versus **<4%** for Claude 3.7), of which **73%** are repetitive `str_replace_editor view` file paging instead of `grep/find`—**and repeat streaks $\ge 10$ correspond to an 89% final failure probability!**
2. **Three-Tier Deterministic Failure Attribution Tree (Fig. 26)**:

```text
Unresolved Run
  ├── [Branch 1] Environment error / format parse failure / context overflow ──▶ error / context
  ├── [Branch 2] Hit 75-step or $2 cap forced truncation (53% of 32B failures!)
  │     ├── Modified no existing source files:
  │     │     ├── Never ran any test command ──────────────────────────────────▶ stuck at localization (top failure mode!)
  │     │     └── Ran python/pytest or other test command ─────────────────────▶ stuck at reproduction
  │     └── Modified source files:
  │           ├── Missed one or more gold-patch edited files ──────────────────▶ incorrect localization (stuck)
  │           └── Covered all gold-patch edited files ─────────────────────────▶ incorrect edit (stuck)
  └── [Branch 3] Model voluntarily called submit (32B voluntary-submit accuracy hits 60%, nearing Claude 3.7's 63%!)
        ├── Missed one or more gold-patch edited files ────────────────────────▶ incorrect localization
        └── Covered all gold-patch edited files ───────────────────────────────▶ incorrect edit
```

3. **Counterintuitive Scaffold-Intervention Falsification (Appendix F.5.4)**: To curb repetition, the team injected a warning suggesting `find/grep` after 4 consecutive `view` commands (or 6 repeats of another command) and triggered up to 10 temperature-raised resamples to break streaks of 6/8—sharply reducing repeat counts (Fig. 27), yet **Verified resolve rate fell from 40.2% to 38.4% (192/500)**! This proves repetition is an **outward symptom of being lost on hard/OOD problems rather than a root cause curable by heuristic scaffold patches**.
4. **The "Mean Cost / Steps" Statistical Trap (Appendix F.5.1)**: Because 53% of failures stem from forced 75-step / \$2 truncation, raw mean steps or mean cost per task are tightly confounded by cap settings and highly misleading. Instead, report **cumulative Resolved-vs.-Step-Limit curves** derived from full 75-step runs (Fig. 25)—on mutually solved tasks, 32B actually averages fewer steps (**24.8**) than Claude 3.7 (**25.6**), demonstrating higher efficiency at tight step budgets.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Enforce the "Training Sandbox ≠ Evaluation Benchmark" Red Line via Four Container-Level Anti-Cheating Hard Audits

- **Paper Anchor**: Appendix C.2 candidly acknowledges the paper release lacks hidden tests for evaluation; although live `utils.py` adds `Commit 2 delete tests → grading HEAD~1 restore → git checkout -- {test_files}` rollback, leaving `.git` history in the container still creates a `SWE-bench #465`-style history-traversal risk as in [SWE-Gym](./swe-gym.md).
- **Actionable Judge Strategy**: Before promoting any synthetic task set into a formal benchmark, enforce four automated gates: (1) **physical out-of-band test hiding**—never rely on a top Git commit to "soft-delete" hidden tests; physically strip hidden tests and gold commit ancestry from both container filesystem and `.git` object store (`git gc --prune=now` or single-commit orphan repo), mounting test patches read-only from the host solely during grading; (2) **mandatory pre-grading test-file reset**—replicate `utils.py` to revert all legacy test files against assertion weakening or `pytest.skip`; (3) **sentinel + missing-as-failed gating**—replicate `grading.py` to enforce start/end output sentinels and exhaustive F2P+P2P pass checking; (4) **exhaustive gold solvability self-check** (replicating `--predictions_path gold`).
- **Boundaries & Pitfalls**: Fast `f2p_only` execution should be confined strictly to internal dev screening; official leaderboards and RL reward loops must never disable full P2P regression checks.

### 2. Add a Dual-Track "Underspecification + Test/Solution Leakage" Judge for Synthetic Problem Statements

- **Paper Anchor**: Table 5 proved that exposing F2P test source and logs in problem prompts cuts student reproduction-script writing by **66%** (379 → 127), and the authors note synthetic issues have not undergone Verified-grade ambiguity or spoiler filtering.
- **Actionable Judge Strategy**: Deploy two independent problem-statement quality Judges at benchmark admission: (1) **Test-Free Solvability Audit**—given only the problem statement and repo, test whether strong models/experts can uniquely determine the behavioral specification, filtering underspecified items; (2) **Leakage Audit**—scan statements for leaked private symbol names, exact fix line numbers, or pasted grading assertions (see [EnvAudit](./envaudit.md)).
- **Boundaries & Pitfalls**: Distinguish carefully between "black-box user reproduction clues (keep—mirrors authentic issues)" and "white-box unit-test internals or fix-location spoilers (block)"; stripping every reproduction clue degrades statements into uninformative shells.

### 3. Calibrate Difficulty Judges Bidirectionally via "Zero Cross-Tier Ordinal Error + Monotonic External Pass Rates"

- **Paper Anchor**: Appendix E's 32B LoRA difficulty Judge reached **75.3% accuracy + 0% cross-tier error** on 1,699 human effort labels, passed strict external monotonic validation on Claude 3.7 (**58.6% → 41.0% → 17.0%**), and accurately flagged `LM Modify` (3.304) as overly shallow.
- **Actionable Judge Strategy**: Never certify a difficulty Judge by raw overall accuracy alone; mandate reporting (1) **extreme cross-tier misclassification rate (target 0%)** plus weighted Kappa; (2) per-tier solve-rate monotonicity curves across at least two probe models of different strengths; and (3) continuous monitoring of benchmark difficulty distributions to prevent anti-saturation suites from being diluted by cheap trivial items.
- **Boundaries & Pitfalls**: Difficulty Judges excel for stratified benchmark quotas, but avoid blindly discarding easy/medium tasks from SFT training pools (Section 4.1 showed pure hard training subsets did not outperform balanced mixtures).

### 4. Standardize "Deterministic Failure Attribution Trees + Step-Cap Resolution Curves" to Expose Symptom-Suppressing Scaffold Hacks

- **Paper Anchor**: Section 4.2 & Appendix F.5 leveraged Base Command normalization and a three-tier failure tree (53% cap-truncated, 60% voluntary-submit accuracy, 89% failure on $\ge 10$ consecutive repeats) to isolate localization deadlock as the primary failure mode, while F.5.4 falsified heuristic loop-breakers (dropping 40.2% → 38.4%).
- **Actionable Judge Strategy**: Upgrade multi-turn agent evaluation reports with three standards: (1) **retire naked "mean steps / mean cost" comparisons**, plotting **cumulative resolve curves across step/budget caps** alongside separate "voluntary-submit accuracy" and "cap-truncation rate"; (2) ship zero-cost Base Command normalization and three-tier deterministic failure trees; (3) certify scaffold anti-loop patches only when both behavioral repeat metrics drop *and* final Pass@1 rises, preventing symptom-suppressing regressions.
- **Boundaries & Pitfalls**: Determining `incorrect localization` against gold-patch edited files produces minor misattributions on open problems admitting valid alternative edit sites; pair tree statistics with human spot checks on contested leaderboard differences.

### 5. Mandate Dual Structural Audits: a Multilingual Anti-Overfitting Sentinel Suite & Bug Coverage Breadth

- **Paper Anchor**: A 40.2% Python Verified 32B model collapsed to **8.4%** on **SWE-bench Multilingual (9 languages, 300 tasks)**; Flask **Bug Coverage (7.25% vs. 89.03%)** exposed severe structural narrowness in real-PR benchmarks.
- **Actionable Judge Strategy**: Embed two structural health probes into code/agent evaluation suites: (1) maintain a **compact 200–300 task multilingual / cross-toolchain sentinel split** dedicated to detecting single-language overfitting and hardcoded scaffold assumptions; (2) require all repository-level benchmarks to report **Bug Coverage and module coverage entropy** to flag suites clustered in a handful of hot files.
- **Boundaries & Pitfalls**: Multilingual containers (C/C++/Rust build chains, massive JS/Java dependency trees) exhibit starkly different storage and timeout profiles from Python; grading harnesses must calibrate compile timeouts and log parsers per language so infrastructure timeouts do not distort true capability scores.

## References & Provenance

- Source collection table: [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 10)
- Paper (NeurIPS 2025 D&B Spotlight / arXiv:2504.21798): https://arxiv.org/abs/2504.21798
- Official project site & documentation: https://swesmith.com/
- Official open-source codebase & grading/validation harness (MIT): https://github.com/SWE-bench/SWE-smith
- Hugging Face task dataset (MIT): https://huggingface.co/datasets/SWE-bench/SWE-smith
- Verification scope: Directly read the full HTML text of arXiv `2504.21798` (Sections 1–6, Tables 1–5, Appendices A–G, Tables 6–18, focusing on Appendices A.1/A.3/C.2 evaluation boundaries, Appendix D issue leakage ablations, Appendix E 32B difficulty Judge, and Appendices F.2/F.4/F.5 SWE-bench Multilingual and behavioral failure attribution), and directly pulled and audited GitHub source `swesmith/harness/{valid.py,grading.py,eval.py,utils.py}` for the F2P/P2P state machine, two-commit branch test hiding, and `git checkout -- {test_files}` anti-tampering rollback, alongside Hugging Face `datasets-server` live metadata.
