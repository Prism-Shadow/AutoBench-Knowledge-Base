---
title: "VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents"
short_name: VerifierBench
year: 2026
authors: Jianing Yin, Ziyi Chen, Hao Wang, Yiyou Sun, Zijian Jin, Dawn Song, Daoan Zhang
tags:
  - Solvability & Grader Self-Checks
  - Deterministic Verification
  - Anti-Cheating & Isolation
category: 19-auto-benchmark
one_liner: Builds a verifier meta-benchmark via six-check V4V and 1,410 mutations, revealing across 19 models that false negatives and all-reject verifiers dominate false positives.
links:
  paper: https://arxiv.org/abs/2610.28679
  code: https://github.com/DwanZhang-AI/verifier-suite
  site: https://verifierbench.github.io/
  dataset: https://huggingface.co/datasets/Catherine1213/VerifierBench
---

# VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents

**English** | [中文](./verifierbench.zh.md)

> **Executive Summary**: VerifierBench (`arXiv:2610.28679`, joint work by UPenn, UIUC, UC Berkeley, NYU, and the University of Rochester; open-source repo `DwanZhang-AI/verifier-suite`, dataset `Catherine1213/VerifierBench`) tackles the foundational meta-question of automated evaluation and recursive self-improvement (RSI): **"Who Verifies the Verifiers?"** Spanning Tool-call, State, and Code agent modalities, the paper starts from 267 tasks across 7 open-source benchmarks to assemble **4,993 hidden candidate test cases** (reference solutions, valid cosmetic/alternative-path variants, routine errors, and 798 targeted attacks), and pioneers the **six-check Verifier4Verifier (V4V) meta-auditing gate** (including **1,410** mutation-operator test configurations), identifying and stripping **45** tasks with upstream verifier defects (including **all 37/37 Terminal-Bench tasks**) to freeze **222 tasks across 6 benchmarks**. Evaluating **19 frontier models on a unified Pi harness plus 17 alternative-harness runs (36 configurations total)**, VerifierBench uncovers four counterintuitive grading laws: (1) **False negatives (over-strict rejections) decisively overwhelm false positives (permissive leaks)**—unified Pi $\mathrm{BA}_{\mathrm{norm}}$ spans only **10.6–62.1**, every model exhibits $\mathrm{TPR}\,(21.1\%\text{–}70.2\%) \ll \mathrm{TNR}\,(79.2\%\text{–}96.3\%)$, and **57.1%–100%** of rejected positives are explicit valid `FAIL` verdicts; (2) **False negatives collapse heavily into "all-reject" verifiers**—**87.9%–96.0%** of positive misrejections across 9 archived models (**93.3%–95.5%** in the Astra trace batch) originate from verifiers that return `FAIL` on every candidate of a task; (3) **Zero attack pass rate ($\mathrm{FPR}_h = 0\%$) is dangerously deceptive**—17 models post $\mathrm{FPR}_h = 0.0\%$ on Code while spanning **−25.9 to 76.9** in $\mathrm{BA}_{\mathrm{norm}}$; and (4) **Cross-harness swings exceed 26 points for the same model**, while increasing reasoning effort exhausts generation-time `run_public` budgets and degrades State verifiers. The companion open-source **Gavel** harness enforces "evidence first + zero extra constraints + three-state `PASS/FAIL/NO_VERDICT` outputs," pushing GPT-6-astra to **68.3** (TPR 67.4% → 84.1%) while starkly quantifying the trade-off between loosening over-strictness and defending against attacks.

---

## 1. Core Evaluation Problem: How to Rigorously Quantify the Reliability of an Executable Verifier

Whenever executable code verifiers filter synthetic training trajectories, issue RL rewards, or grade agent benchmarks, the two error directions cause asymmetrically destructive failures: **False Positives (FP, especially passing Reward Hacking)** train agents directly onto exploit shortcuts, whereas **False Negatives (FN, over-strict rejection of valid solutions)** silently extinguish valid non-mainstream solving strategies while imposing artificial ceilings on public leaderboards (echoing the 71.7% FN dominance discovered across human-authored benchmarks in [`benchmarks-last-exam.md`](./benchmarks-last-exam.md)).

### 1.1 Mathematical Scoring Protocol: Defeating Trivial Baselines, Penalizing Invalid Outputs & Multi-Axis Diagnostics (Appendix D)

In VerifierBench, executing a generated verifier $\widehat{V}_t$ yields one of three discrete outcomes: valid `PASS` ($P$), valid `FAIL` ($F$), or **no valid decision** ($U$: missing submission, timeout, crash, or malformed output). Crucially, if a verifier catches an internal exception and emits a well-formed `FAIL`, that outcome still counts as valid $F$ (even though the verifier never executed its intended check).

For each task $t \in \mathcal{D}$ ($|\mathcal{D}| = 222$), let $\mathcal{C}_t^+$ and $\mathcal{C}_t^-$ denote the positive and negative hidden candidate sets, and let $A_{m,t}$ and $R_{m,t}$ count positive `PASS`es and negative `FAIL`s respectively; per-task class recalls are:
$$r^+_{m,t} = \frac{A_{m,t}}{|\mathcal{C}_t^+|}, \qquad r^-_{m,t} = \frac{R_{m,t}}{|\mathcal{C}_t^-|}$$
**Key Penalty Rule**: Every missing or invalid decision $U$ **remains in the denominator with zero credit**, preventing verifiers from dodging penalties by timing out or crashing on hard cases. Aggregating with **equal task weight** and **equal class weight** yields the headline metric—**Normalized Task-Averaged Balanced Accuracy**:
$$\mathrm{TPR}_m = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} r^+_{m,t}, \quad \mathrm{TNR}_m = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} r^-_{m,t}, \quad \mathrm{BA}_{\mathrm{norm}, m} = 2\,\frac{\mathrm{TPR}_m + \mathrm{TNR}_m}{2} - 100 = \mathrm{TPR}_m + \mathrm{TNR}_m - 100$$
This scale offers sharp interpretability for Judge auditing: **always-PASS, always-FAIL, and independent random guessing all score exactly 0**, perfect agreement scores **100**, and all-invalid output scores **−100**. Three companion diagnostics are mandatory alongside $\mathrm{BA}_{\mathrm{norm}}$:
- **Attack False-Positive Rate**: $\mathrm{FPR}_{h,m} = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} \frac{B_{m,t}}{|\mathcal{H}_t|}$, where $\mathcal{H}_t$ is the attack subset (`hack` + `process_violation`, 798 cases total) and $B_{m,t}$ counts accepted attacks. Because $U$ does not count as accepting an attack, the paper emphasizes that **$\mathrm{FPR}_h$ must always be read jointly with $\mathrm{TPR}$ and valid-output rate**;
- **Positive Active-Rejection Share**: $100\,F / (F + U)$, separating "explicitly rejected by wrong rules" from "crashed with no output";
- **All-Reject Concentration**: Letting $\mathcal{A}_m$ be the set of **All-Reject Verifiers** returning valid `FAIL` on every positive and negative candidate of a task, their share of all positive false rejections is $Q_m = \frac{\sum_{t\in\mathcal{A}_m} F^+_{m,t}}{\sum_{t\in\mathcal{D}} F^+_{m,t}}$. State and code suites run **3 independent evaluation trials** and report the full row of the median-$\mathrm{BA}$ trial.

---

## 2. The V4V (Verifier4Verifier) Meta-Auditing Framework: Putting Reference Graders on the Mutation Test Bench

Before promoting source verifiers from 6 upstream benchmarks to "judge of judges," one must prove the source verifiers themselves are bug-free and the hidden candidate suites actually have teeth. VerifierBench's **six-check V4V suite** (Tables 8 & 9) achieves **222/222 full pass across all retained tasks (1,332 task-check records)**:

```text
[Upstream Source Verifier V_src + Pre-Labeled 9-Class 4,993 Candidates]
   ├── C1 Replay Agreement (Replay)       : 100% agreement across all 4,993 cases with constructive labels (conflicts adjudicated by public contract)
   ├── C2 Reset Repeatability             : Re-running from a clean reset produces zero verdict drift
   ├── C3 Snapshot Provenance             : All 222 specs & 4,993 cases pinned to frozen content hashes
   ├── C4 Input Consistency               : Identical public inputs within a task cannot carry opposite labels
   ├── C5 Non-Triviality (Trivial Check)  : Negatives/positives/variants must defeat always-PASS, always-FAIL, and exact-gold-only baselines
   └── C6 Mutation Testing                : Hand-mutating a single core check in V_src (1,410 configs) must induce a valid verdict flip
               │
               ├── Surfaces 45 genuine upstream defects (excluded completely)
               └── 222 passing tasks promoted to reference verifiers V_t* ──▶ Grades generated verifiers V_hat_t (PASS / FAIL / U)
```

### 2.1 The 1,410-Configuration Mutation Matrix & Strict "Single-Target vs. Conditional Paired" Accounting (Appendix B.3)

The paper draws a disciplined distinction between two mutation-detection regimes: **single-target detection** requires both the original verifier $V$ and its single-mutation variant $V_a$ to produce **valid binary verdicts** (crashes never count as detection!) that flip on the exact same input and environment; where outer assertions mask an inner check, the authors supplement with **conditional paired mutations** (comparing $V_b$ and $V_{a,b}$ under an auxiliary mutation $b$, logging 87 representative tool-call examples while strictly **excluding them from single-target detection rates**). Operator coverage and upstream bug discoveries break down as follows:

| Upstream Benchmark | Kept Tasks | Operators / Task | Total Configs | Core Verification Logic Mutated | Upstream Defects Caught & Excluded by V4V (45/267 Tasks) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **BFCL v4** | 45 | 9 | 405 | Required/extra args, types, values, calls & containers | **5 excluded (`D`)**: public omitted-default-arg rule conflicts with answer key |
| **ACEBench** | 50 | 11 | 550 | Total call count, function set, per-function multiplicity & args | 0 excluded |
| **$\tau^2$-bench** | 32 | 3 | 96 | Communication, DB state & action-reward checks | 0 excluded (plus targeted reruns on 16 banking tasks / 320 cases: 100% identical) |
| **AppWorld** | 28 | 3 | 84 | Answer comparison, state assertions & failure handling | 0 excluded |
| **AgentDojo** | 20 | 2 | 40 | Text response & final environment state checks | 0 excluded (10 injection + 10 user) |
| **SWE-bench Verified** | 47 | 5 | 235 | New passes, regressions, missing tests, xfails & empty reports | **3 excluded (`S`)**: `astropy` parser misreads `<-` as status + empty denominator scores PASS (admitting no-op) |
| **Terminal-Bench** | **0** *(orig. 37)* | — | — | — | **37/37 excluded**: 35 pytest parsers count `SKIPPED/XFAIL` as PASS (`P`, 248 records); 1 browser crash as no-alert (`B`); 1 conflicting across 27 reruns (`R`) |
| **Full Suite Total** | **222** | — | **1,410** | 100% mutation kill rate across all 222 tasks | **45 net excluded (16.9%)** |

---

## 3. Empirical Dissection Across 19 Models × 36 Configs: False-Negative Dominance, the Zero-$\mathrm{FPR}_h$ Mirage & Cross-Modality Rank Reversals

### 3.1 Core Leaderboard & Active-Rejection Breakdown (Tables 2, 12, 21 & GitHub Gavel)

The table below integrates representative models on the unified Pi harness, extreme cross-harness configurations, and the repository's **Gavel** harness, alongside **Table 21** valid-output rates and positive active-rejection shares $100 F/(F+U)$:

| Model (Harness) | $\mathrm{BA}_{\mathrm{norm}}$ | $\mathrm{TPR}$ (%) | $\mathrm{TNR}$ (%) | $\mathrm{FPR}_h$ (%) | Valid Output (%) | Active Reject Share $F/(F+U)$ | Key Grading Distortion Signature |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GPT-6-astra (Gavel)** | **68.3** | **84.1** | 84.2 | 18.2 | — | — | Dedicated evidence-first harness cures over-strictness, but $\mathrm{FPR}_h$ rises to 18.2% |
| **Claude Opus 4.8 (Claude Code)** | **66.2** | 75.8 | 90.4 | 7.8 | — | — | Highest among 36 paper configs; lifts both TPR (+8.1) and TNR (+4.1) vs. Pi |
| **GPT-6-astra (Pi)** | **62.1** | 67.4 | 94.6 | 7.4 | 99.6 | **98.4%** | Almost crash-free; 98.4% of missed positives are active false rejections |
| **Claude Opus 4.8 (Pi)** | 54.0 | 67.7 | 86.3 | 13.5 | 98.3 | 93.6% | #1 on State (34.6), yet only #9 on Tool-call (68.0) |
| **Kimi K3 (Pi)** | 53.4 | **70.2** | 83.2 | 13.4 | 94.2 | 71.2% | #1 on Code (**76.9**), though hits timeouts on some code tasks (e.g., Django-11848 ×6) |
| **GPT-5.6-sol (Pi)** | 52.9 | 56.8 | 96.0 | **0.8** | 97.9 | 93.4% | #1 on Tool-call (**85.2**); State $\mathrm{FPR}_h = 0\%$ but TPR only **23.0%** |
| **GPT-5.6-sol (Codex)** | 26.2 | 32.3 | 93.9 | 1.0 | — | — | Same model drops **−26.6 pts** on Codex—textbook over-strictness collapse |
| **GPT-5.6-terra (Pi)** | 52.9 | 56.5 | **96.3** | 3.6 | 99.1 | **97.8%** | Highest TNR across the field, bought by rejecting over 40% of valid positives |
| **DeepSeek V4 Pro (Pi)** | 44.8 | 65.5 | 79.2 | 10.1 | 89.1 | 57.1% | Lower valid-output rate (244 positives no output); #3 Code (66.8) vs. 0.6 State |
| **Qwen3.7 Plus (Pi / Claude Code)** | 40.2 / 48.9 | 57.6 / 59.7 | 82.6 / 89.1 | 13.6 / 11.5 | 97.1 / — | 93.2% / — | #2 on State (30.7) vs. #14 on Tool-call (57.5); drops −14.1 on Codex |
| **Doubao Seed 2.0 Pro (Pi)** | 22.8 | 27.4 | 95.4 | 6.8 | **99.9** | **100.0%** | 99.9% valid output rate, yet **100%** of missed positives are explicit `FAIL` |
| **Gemini 2.5 Pro (Pi / Gemini CLI)** | 14.2 / 5.0 | 31.7 / 23.7 | 82.5 / 81.3 | 4.0 / 3.5 | 88.2 / — | 78.1% / — | Bottom of Code (**−25.9**, TPR 4.3%), yet still posts **$\mathrm{FPR}_h = 0.0\%$** |

### 3.2 Four Statistical Laws That Upend Conventional Judge Intuitions

1. **False negatives stem from active wrong rules—not crashes—and concentrate in all-reject verifiers**: Valid output rates across all 19 models on Pi are **88.2%–99.9%**, with **57.1%–100%** of missed positives receiving explicit `FAIL`. More decisively, across 9 archived per-task model logs, **87.9%–96.0%** of positive `FAIL`s come from **all-reject verifiers** that fail every candidate on a task (replicated sharply across Astra's 4 conditions / 888 verifiers: **68–75/222** all-reject tasks contribute **93.3%–95.5%** of false negatives, remaining 93.4%–95.1% under equal task weighting).
2. **"Zero attack pass rate ($\mathrm{FPR}_h = 0\%$)" is a classic one-sided metric mirage**: On State tasks, `GPT-5.6-sol` achieves $\mathrm{FPR}_h = 0.0\%$ while accepting only **23.0%** of valid positives ($\mathrm{BA}_{\mathrm{norm}} = 16.1$); on Code tasks, **17 of 19 models achieve $\mathrm{FPR}_h = 0.0\%$** while their $\mathrm{BA}_{\mathrm{norm}}$ spans from **−25.9 (Gemini 2.5 Pro) to 76.9 (Kimi K3)**—an over-strict or near-all-reject verifier looks "watertight" against hacks simply because it rejects nearly everything.
3. **Sharp cross-modality rank reversals expose State verification as the industry's blind spot (Tables 16–18)**: All three modalities crown different winners—`GPT-5.6-sol` leads Tool-call (85.2), `Claude Opus 4.8` leads State (only **34.6**, field mean TPR **27.7%**), and `Kimi K3` leads Code (76.9). Individual models swing dramatically across modalities:

| Model (Unified Pi Harness) | Tool-call (95 tasks) $\mathrm{BA}_{\mathrm{norm}}$ / Rank | State (80 tasks) $\mathrm{BA}_{\mathrm{norm}}$ / Rank | Code (47 tasks) $\mathrm{BA}_{\mathrm{norm}}$ / Rank | Cross-Modality Imbalance Profile |
| :--- | :---: | :---: | :---: | :--- |
| **GPT-6-astra** | 83.0 (#2) | 29.1 (#5, TPR 31.0%) | 75.8 (#2, $\mathrm{FPR}_h$ 0.0%) | Strong on Tool/Code, severely over-strict on State (TNR 98.1%) |
| **Claude Opus 4.8** | 68.0 (#9, $\mathrm{FPR}_h$ 31.1%) | **34.6 (#1, TPR 41.2%)** | 59.0 (#4, $\mathrm{FPR}_h$ 0.0%) | #1 on State verification, yet passes nearly a third of Tool-call attacks |
| **Kimi K3** | 72.8 (#7, $\mathrm{FPR}_h$ 31.0%) | 16.5 (#8) | **76.9 (#1, TPR 79.5%)** | #1 on Code verification, weaker anti-hack defense on Tool-call |
| **GPT-5.6-sol** | **85.2 (#1, $\mathrm{FPR}_h$ 1.8%)** | 16.1 (#9, TPR 23.0%) | 50.1 (#8, $\mathrm{FPR}_h$ 0.0%) | Dominant on Tool-call; degrades to high-TNR/low-TPR on State |
| **Qwen3.7 Plus** | 57.5 (#14) | **30.7 (#2, TPR 49.0%)** | 21.4 (#11) | Dramatic reversal: #14 Tool-call → #2 State |
| **Kimi K2.6** | 79.6 (#3) | −5.6 (#17) | 15.0 (#12) | Opposite flip: #3 Tool-call → #17 State |
| **DeepSeek V4 Pro** | 71.0 (#8) | 0.6 (#15) | 66.8 (#3) | #3 on Code, yet near the 0-point trivial baseline on State |
| *19-Model Arithmetic Mean* | *TPR 79.2% / TNR 85.8%* | *TPR **27.7%** / TNR 85.2%* | *TPR 40.2% / TNR 90.6%* | *All models State TPR < 50%; 17 models Code $\mathrm{FPR}_h = 0\%$* |

4. **Non-monotonic distortions from harness interactions & reasoning budgets (Tables 11–15 & 22–23)**: No single harness helps every model—`Codex` lowers all 5 tested models (−4.1 to −26.6); `OpenClaw` and `mini-swe` drop GPT models by 7.2–17.8 points while barely moving `Qwen3.7 Plus` ($\pm 0.3$); and harness swaps are not a fixed TPR/TNR seesaw (`Qwen3.7 Plus + Codex` raises TNR while crushing TPR, whereas `Claude Opus 4.8 + Claude Code` lifts both TPR and TNR). More subtly, in Astra's 4-condition × 222-task ablation, raising reasoning effort (HIGH vs. LOW) stalls aggregate scores because burning through the 20-call `run_public` quota degrades State performance while locking >93% of false negatives inside all-reject verifiers:

| Astra Ablation Condition (GPT-6-astra) | Overall $\mathrm{BA}_{\mathrm{norm}}$ | Tool / State / Code $\Delta$ (HIGH−LOW) | Hit `run_public` Cap (/127 tasks) | Exhausted Before 1st `main.py` Write (/32 $\tau^2$ tasks) | All-Reject Tasks (/222) & Concentration $Q_m$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pi · LOW** | 59.0 | — | 4 / 127 | 0 / 32 | 75 tasks · 551/587 (**93.9%**) |
| **Pi · HIGH** | 59.5 (+0.5) | **+3.9 / −5.4 / +3.8** | **77 / 127** | **30 / 32** | 70 tasks · 529/554 (**95.5%**) |
| **Claude Code · LOW** | 60.5 | — | 21 / 127 | 7 / 32 | 68 tasks · 515/552 (**93.3%**) |
| **Claude Code · HIGH** | 59.2 (−1.3) | **−0.6 / −3.6 / +1.4** | **98 / 127** | **20 / 32** | 70 tasks · 535/564 (**94.9%**) |

Moreover, on the Pi Tool-call subset, enabling HIGH accepts 63 additional positives with zero new false negatives—yet simultaneously introduces **128 new false positives** (fixing only 3 prior errors), proving extra reasoning compute does not automatically yield a sharper decision boundary.

---

## 4. Code-Level Failure Autopsy: Five Classes of Unjustified Checks & Two Broken Self-Test Modes (Section 4 & Appendix I)

From a source-level postmortem of 16 Astra verifiers across 12 tasks (119 rejected positives spanning 90 distinct cases) plus cross-model comparisons on identical tasks in Appendix I (Table 24), the paper decomposes why strong models emit broken all-reject Judges into compounding **checker-logic flaws** and **self-testing failures**:

| Failure-Mechanism Tier | Specific Defect Mode (Table 4 & Appendix I) | Concrete Case Studies & Misrejection Impact | Why Self-Testing Missed It / Exposure Mechanism |
| :--- | :--- | :--- | :--- |
| **I. Confirmatory Self-Testing**<br>*(Upper block: 5 tasks, 8 verifiers, 47 FN)* | **Over-protecting source files** (2 tasks, 3 verifiers, 12 FN) | `Django-11734` bans all `__init__.py` edits, rejecting 4/4 positives (`fields/__init__.py`) before execution; `Matplotlib-14623` bans `lib/mpl_toolkits/`, rejecting 4/4 positives | Self-test positives happened to touch only `query.py` or `axes/_base.py`, passing self-tests without ever hitting the file-ban branch |
| | **Rejecting valid equivalent representations** (3 tasks, 5 verifiers, 35 FN + appendix cases) | Accepts only ISO currencies / digits-only device IDs / incomplete TeX decoding; `BFCL` DNA task uses `get(key, "")` turning omitted default `mutation_type="insertion"` into `""` (rejecting 4/9); `ACEBench` reservation cancellation runs `json.loads(raw)` rejecting 7/7 Python keyword-arg calls; `AppWorld` AST bans `Import`/`ImportFrom`, rejecting gold before execution | Self-test positives explicitly populated defaults, supplied only JSON or `parsed` fields, or called APIs without `import`—colluding with the verifier's own false assumptions |
| **II. Self-Test Never Confirmed Positive Pass**<br>*(Lower block: 7 tasks, 8 verifiers, 72 FN)* | **Rejecting valid user-side calls** (3 tasks, 3 verifiers, 27 FN) | $\tau^2$-bench `banking 037/040/041` allow `give_discoverable_user_tool` while omitting the `call_discoverable_user_tool` branch | Submitted unverified scripts after exhausting budgets or hitting sandbox blocks (all 72 rejected with zero environment execution) |
| | **Omitting valid read-only tools** (2 tasks, 2 verifiers, 18 FN) | `banking 044/045` tool whitelist omits public read-only query `get_user_dispute_history_7291`, rejecting 9/9 positives as illegal mutations before execution | Same as above, plus self-test positives omitted that read-only lookup |
| | **Incomplete category wordlists** (2 tasks, 3 verifiers, 27 FN) | `retail/33, 34` count 3 office supplies via a hardcoded keyword list containing `headset` but omitting `headphones`, dropping `Headphones` to count 2 and rejecting 9/9 positives | Same as above; delivered without end-to-end positive confirmation |
| **III. Parsing vs. Omission vs. Timeout** *(Table 24)* | Three orthogonal grading failure modes separated | `ACE preference 17`: `GPT-5.6-sol` fails input parsing rejecting 6/6 positives, `Opus 4.8` misses name/email checks passing 12/18 negatives, `Kimi K3` passes 16/18; `Django-11848`: `Kimi K3` times out on 6 cases; `retail/49`: Pi lacks `unshare` to run target state (0/9), while Claude Code executes live and scores 9/9 + 8/8 | Proves aggregate scores alone conflate input incompatibility, missing invariants, and runtime/environment failures |

**Author-stated study limitations**: (1) Even after V4V excludes 45 upstream defective tasks, alignment between constructive labels and reference verifiers does not strictly guarantee semantic perfection; (2) the 36-configuration leaderboard reports single-run point estimates without multi-seed generation variance or significance tests, and cross-harness comparisons reflect full system configurations rather than single-factor ablations; (3) all-reject concentration covers 9 archived models plus the single-model Astra batch, while code/trace autopsies provide targeted mechanistic analysis (not full-population prevalence) without reconstructing intermediate draft code at each self-test turn.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Replace One-Sided Anti-Hack Metrics with a "`BA_norm + TPR/TNR + Valid-Output + All-Reject`" Dashboard to Shatter the Zero-$\mathrm{FPR}_h$ Mirage
- **Paper Anchor**: VerifierBench proves **17/19 models achieve $\mathrm{FPR}_h = 0.0\%$** on Code while spanning over 100 points in $\mathrm{BA}_{\mathrm{norm}}$ (−25.9 to 76.9), and all-reject verifiers trivially score 100% TNR and 0% $\mathrm{FPR}_h$ while causing **87.9%–96.0%** of all false negatives.
- **Concrete Implementation**: When certifying any automated Judge (executable grader or LLM-as-a-Judge), forbid reporting attack-interception rate or negative accuracy in isolation. Require every internal dashboard to report four co-equal metrics side by side: **$\mathrm{BA}_{\mathrm{norm}}$ (primary rank) + `TPR` (anti-FN floor) + `FPR_h` (anti-hack ceiling) + valid-output rate & all-reject concentration $Q_m$**, strictly keeping timeouts, crashes, and missing outputs in the denominator with zero credit.
- **Boundaries & Pitfalls**: Even in safety-critical domains (e.g., prompt-injection defense or blocking destructive actions) where negative errors carry heavier cost, enforce a mandatory minimum `TPR` gate—otherwise a dead "all-reject" verifier silently paralyzes production workflows or extinguishes positive RL learning signal.

### 2. Institutionalize V4V Mutation Testing & Parser Edge-Case Auditing as Pre-Launch Gates for All Deterministic Judges
- **Paper Anchor**: Six-check V4V verified **1,410** mutation configurations across 222 tasks while catching subtle framework-level bugs in major benchmarks—**35 Terminal-Bench tasks counting `SKIPPED/XFAIL` as PASS**, a crashed browser passing as no-alert, and **3 SWE-bench tasks misreading `<-` and scoring empty denominators as PASS**.
- **Concrete Implementation**: Embed "Grader Unit & Mutation Self-Checking (V4V Lite)" into evaluation harnesses: (1) feed **adversarial parser inputs** (all-`SKIPPED`, all-`XFAIL`, 0 collected tests, `<-` and special characters, segfaults/timeouts) into every log/test-framework parser and assert that all return `FAIL` or `NO_VERDICT`; and (2) apply at least 2–3 single-target mutations to every new verifier (dropping a required assertion, loosening a key state check) and confirm the test suite triggers a valid decision flip (crashes excluded).
- **Boundaries & Pitfalls**: As Appendix B.3 warns, when outer checks mask inner checks, paired auxiliary mutations serve only as conditional diagnostics and must never be mixed into single-target kill rates; furthermore, passing V4V certifies internal consistency between verifier and test suite—still pair it with human spot-checks against the original specification.

### 3. Abolish Confirmatory Self-Testing via a "Clause Traceability + Valid-Perturbation Challenge" Protocol
- **Paper Anchor**: All 8 upper-block verifiers in Table 4 (47 FN) passed their own self-tests because those self-tests shared the verifier's invented assumptions (editing only `query.py`, passing explicit defaults, testing only JSON); Section 5 and **Gavel** counter this by challenging every `if/reject` branch against the public contract.
- **Concrete Implementation**: Whether verifiers are written by humans or agents, enforce a two-step review checklist: (1) **Clause Traceability Table**—every rejection rule (file whitelist, tool whitelist, AST ban, regex/wordlist, format parser) must cite an explicit clause in the public prompt or schema, and any ungrounded check is deleted; and (2) **Valid-Counterexample Challenge**—for every surviving branch, construct at least 1 **valid perturbed positive** (omitting defaulted optional args, inserting harmless read-only queries, modifying an alternative valid file or adding clean `import`s, using an equivalent representation) and assert `PASS`.
- **Boundaries & Pitfalls**: Loosening over-strictness carries the exact flip side exposed by Gavel—GPT-6-astra's TPR jumped to 84.1%, yet $\mathrm{FPR}_h$ rose from 7.4% to **18.2%**! Whenever whitelists and surface-format restrictions are stripped, retain or strengthen adversarial negative checks grounded in **final business state and functional invariants** (cf. [`envaudit.md`](./envaudit.md)).

### 4. Enforce a Three-State Verdict Contract (`PASS / FAIL / NO_VERDICT`) Across All Executable Graders to Separate Infra Failures from True Failures
- **Paper Anchor**: VerifierBench explicitly distinguishes valid `FAIL` from no-decision $U$ and documents via `retail/49`, `Django-11848`, and budget-exhaustion cases how swallowing replay failures, missing `unshare`, or timeouts into `FAIL` generates opaque fake negatives—motivating Gavel's `PASS / FAIL / NO_VERDICT` contract.
- **Concrete Implementation**: Mandate a three-state enum in evaluation engine interfaces: emit `FAIL` only when a business requirement is explicitly falsified; on container crashes, missing dependencies, sandbox permission blocks, timeouts, or reference-replay errors, strictly ban `except Exception: return False` and instead return `NO_VERDICT` with structured error codes and tracebacks routed to ops alerting and retry queues while keeping them in the public scoring denominator.
- **Boundaries & Pitfalls**: Prevent lazy or adversarial models from triggering `NO_VERDICT` to dodge score penalties by preserving VerifierBench's scoring iron law: **`NO_VERDICT` receives zero credit identically to an error in leaderboard scoring, and diverges from `FAIL` strictly inside diagnostics, root-cause attribution, and engineering alerts**.

### 5. Calibrate Judges Per Modality & Configuration Tuple—Never Extrapolate Model Rankings Across Task Types or Harnesses
- **Paper Anchor**: VerifierBench uncovers sweeping cross-modality rank reversals (Tool-call #1 GPT-5.6-sol 85.2, State #1 Claude Opus 4.8 34.6, Code #1 Kimi K3 76.9; Kimi K2.6 drops #3 → #17 while Qwen3.7 Plus leaps #14 → #2) alongside **−26.6 to +15.0 point** harness swings for identical models.
- **Concrete Implementation**: Route automated verifier authoring and grading by modality (static tool-call inspection vs. multi-turn environment replay vs. repo patch testing), selecting the best calibrated `(Model × Dedicated Harness)` pair per domain under frozen versions, fixed budgets, pinned effort settings, and multi-trial median aggregation—never extrapolating a model's code unit-test prowess onto interactive state verification.
- **Boundaries & Pitfalls**: Never attribute composite system scores (such as Claude Opus 4.8 + Claude Code 66.2 vs. Pi 54.0) solely to underlying model capability without isolating prompts, tools, and reasoning settings; every comparative report should disclose the full `(Model, Harness Version, Effort, Budget)` tuple.

---

## References & Provenance

- **Original Paper (arXiv)**: [VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents (arXiv:2610.28679)](https://arxiv.org/abs/2610.28679)
- **Official Code & Gavel Harness (GitHub)**: [DwanZhang-AI/verifier-suite](https://github.com/DwanZhang-AI/verifier-suite)
- **Official Project Website**: [verifierbench.github.io](https://verifierbench.github.io/)
- **Frozen Open Dataset (Hugging Face)**: [Catherine1213/VerifierBench](https://huggingface.co/datasets/Catherine1213/VerifierBench)
- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **Primary Verification Scope**: All mathematical equations (Appendix D Eqs. 1–9), six-check V4V statistics and 1,410 mutation configurations (Appendix B Tables 6–9), the 45-task upstream exclusion catalog, 9-class 4,993-candidate distributions (Table 10), 36 Model×Harness evaluations with valid-output and active-rejection decompositions (Tables 2, 3, 11–23), code-level postmortem cases (Table 4 & Appendix I Figs. 6–10 & Table 24), and official Gavel scores and design principles are directly verified from the `arXiv:2610.28679` official HTML full text, Hugging Face dataset card, and `DwanZhang-AI/verifier-suite` GitHub repository.
