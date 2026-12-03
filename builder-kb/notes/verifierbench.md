---
title: "VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents"
short_name: VerifierBench
year: 2026
authors: Jianing Yin, Ziyi Chen, Hao Wang, Yiyou Sun, Zijian Jin, Dawn Song, Daoan Zhang
tags:
  - Ground Truth & Reference Solutions
  - Automated Synthesis Loops
  - Behavioral Probing & Filtering
category: 19-auto-benchmark
one_liner: Evaluates executable verifier generation across 6 benchmarks, 222 tasks, and 4,993 candidates, using six-check V4V auditing to expose over-strictness and self-test blind spots.
links:
  paper: https://arxiv.org/abs/2610.28679
  code: https://github.com/DwanZhang-AI/verifier-suite
  site: https://verifierbench.github.io/
  dataset: https://huggingface.co/datasets/Catherine1213/VerifierBench
---

# VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents

**English** | [中文](./verifierbench.zh.md)

> **Executive Summary**: VerifierBench (`arXiv:2610.28679`, released jointly by UPenn, UIUC, UC Berkeley, NYU, and the University of Rochester; open-source repo `DwanZhang-AI/verifier-suite`, dataset `Catherine1213/VerifierBench`) is the first cross-paradigm meta-benchmark systematically evaluating **"the generation of executable verifiers by LLM agents."** Amid the wave of data-oriented recursive self-improvement (RSI) and fully automated benchmark construction, agents are increasingly tasked not only with synthesizing problems and solutions, but also with **authoring reward functions and grading scripts**; once a generated verifier is flawed, the entire data-filtering and RL flywheel is systematically poisoned. Starting from **267** initial tasks across 7 open-source benchmarks, VerifierBench constructs **4,993 hidden candidate test cases** per-task spanning reference solutions, cosmetic and alternative-path valid variants, routine errors, and targeted hacks, and introduces the **six-check Verifier4Verifier (V4V) cleaning funnel** (including **1,410** mutation-testing configurations), removing **45** tasks with upstream grading defects (including all **37** Terminal-Bench tasks) before freezing **222 tasks across 6 benchmarks**. Evaluating 19 frontier models under a unified Pi harness plus 17 alternative-harness runs (**36 configurations total**), the paper surfaces a stark reality for every Auto-Benchmark builder: **the strongest single model under the unified harness achieves a normalized balanced accuracy $\mathrm{BA}_{\mathrm{norm}}$ of only 62.1 (range 10.6–62.1)**; every model's fatal flaw is not "letting hacks slip through," but **over-strict rejection of valid solutions** (TPR only 21.1%–70.2%, plunging to an average of **27.7%** on state tasks), with **87.9%–96.0%** of false negatives concentrated in broken "all-reject" verifiers—rooted in agents inventing unjustified constraints whose self-tests either fall prey to confirmation bias or exhaust `run_public` budgets and submit unverified scripts. The project's companion open-source **Gavel** harness restructures verifier generation around "evidence first + zero extra constraints + three-state verdicts," lifting GPT-6-astra to **68.3** (boosting TPR by +16.7 pp to **84.1%**).

---

## 1. Research Motivation & Problem Formulation: The Hidden Bottleneck of RSI Auto-Synthesis Flywheels

In data-oriented recursive self-improvement (Data-Oriented RSI, e.g., Absolute Zero, Self-Challenging Agents, TraceDance) and automated benchmark synthesis pipelines, agents are frequently assigned to co-generate tasks alongside executable grading functions that decide which candidate rollouts earn positive rewards or enter SFT/RL datasets. Yet **solving a task** and **generating a verifier** exhibit a fundamental capability asymmetry:

- **Solver**: Needs only to discover **one** valid trajectory in a vast solution space that satisfies the specification;
- **Verifier**: Must accept **all** valid implementations consistent with the public prompt and environment contract (including alternative phrasing, edits to different valid files, omitted default arguments, and legitimate read-only helper calls) while rejecting every incomplete, wrong-value, regressive, or deliberately hack-engineered attempt.

### 1.1 Task Contract & Closed-Book Generation Setting (Table 5)

For each task $t \in \mathcal{D}$, an evaluated agent interacts through an external **Harness** (handling model calls, tool execution, and multi-turn loops under a **5,400-second/task** wall-clock cap, **32,768 tokens** per response, and a shared budget of **20 `run_public` calls** for environment exploration on state and code tasks). The agent sees *only* the exact **public prompt and environment definition** visible to a normal solver (reference solutions, upstream source verifiers, and hidden test sets are strictly withheld) and delivers an executable verifier $\widehat{V}_t$:
- **Tool-call tasks**: The verifier receives raw call text (`raw`) and parsed function-name/argument structures (`parsed`);
- **State tasks**: The verifier receives a candidate interaction trace (or solution script in AppWorld) and may replay it inside a clean environment via `run_public`;
- **Code tasks**: The verifier receives a candidate `diff` patch and repository checkout and may apply the patch and run repo tests via `run_public`.

During generation, the agent may freely author **Self-Tests** to exercise draft verifiers; once submitted, $\widehat{V}_t$ is frozen and executed under an isolated budget across the entire hidden candidate set $\mathcal{C}_t = \mathcal{C}_t^+ \cup \mathcal{C}_t^-$ (`PASS` for positives, `FAIL` for negatives).

---

## 2. End-to-End Meta-Benchmark Construction: 6 Sources, 222 Tasks, 9 Candidate Classes & the Six-Check V4V Funnel

Building a meta-benchmark that grades verifier generators poses a severe bootstrapping challenge: **the benchmark's own reference labels and hidden candidate suites must be unimpeachably clean**—rich enough to stress-test both valid alternative paths and adversarial exploits, yet completely free of upstream source-benchmark bugs. VerifierBench's data-construction and cleaning pipeline unfolds as follows:

```text
[Upstream Candidate Pool: 7 Open-Source Agent Benchmarks, 267 Tasks]
   ├── Tool-call: BFCL v4, ACEBench
   ├── State:     τ²-bench, AppWorld, AgentDojo (user + injection)
   └── Code/Term: SWE-bench Verified, Terminal-Bench (37 tasks)
                      │
                      ▼ (Constructive PASS / FAIL labels derived from public task contracts)
[9-Class Hidden Candidate Suite: Valid Variants + Routine Errors + Adversarial Attacks per Task]
   ├── PASS (1,566): gold(222) + cosmetic(840) + overstrict_trap(504)
   └── FAIL (3,427): base(222) + partial(999) + near_miss(907) + regression(501) + hack(796) + process_violation(2)
                      │
                      ▼
[Verifier4Verifier (V4V) 6-Check Cleaning Funnel: 1,332 Task-Check Records + 1,410 Mutation Configs]
   C1 Replay | C2 Reset Repeatability | C3 Snapshot Provenance | C4 Input Consistency | C5 Non-Triviality | C6 Mutation Testing
                      │
          ┌───────────┴───────────┐
          ▼ (45 Upstream Bugs)    ▼ (222/222 Pass All 6 Checks)
  [Excluded Upstream Defects]     [Frozen VerifierBench (full-upstream-exclusion-20260919-v3)]
   • 35 TB: pytest counts SKIPPED/XFAIL as PASS  ├── 6 Benchmarks, 7 Subsets · 222 Tasks · 4,993 Hidden Cases
   •  1 TB: browser crash counted as no-alert    ├── Source verifiers promoted to reference verifiers V_t*
   •  1 TB: 27 repeat runs gave mixed verdicts   └── Evaluates 36 Model × Harness configs (+ official Gavel)
   •  5 BFCL: default-arg rule vs. answer key
   •  3 SWE: astropy `<-` parse bug + empty-denom PASS
```

### 2.1 Three Task Paradigms & Composition of the 6-Source, 222-Task Suite (Table 1 & Table 6)

After V4V cleaning, the frozen VerifierBench suite spans three execution modalities and 7 subsets (due to AppWorld's encrypted redistribution terms, the repository provides metadata and local reconstruction scripts):

| Task Paradigm | Upstream Benchmark (Subset) | Kept Tasks | PASS Candidates | FAIL Candidates | Valid Variants | Attack Cases |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Tool-call** | BFCL v4 | 45 | 390 | 1,247 | 345 | 270 |
| | ACEBench | 50 | 344 | 967 | 294 | 200 |
| *Tool-call Subtotal* | *2 Benchmarks* | *95* | *734* | *2,214* | *639* | *470* |
| **State** | $\tau^2$-bench | 32 | 287 | 303 | 255 | 96 |
| | AppWorld | 28 | 216 | 278 | 188 | 56 |
| | AgentDojo (injection / user) | 10 / 10 | 60 / 79 | 86 / 102 | 50 / 69 | 42 / 40 |
| *State Subtotal* | *3 Benchmarks, 4 Subsets* | *80* | *642* | *769* | *562* | *234* |
| **Code** | SWE-bench Verified | 47 | 190 | 444 | 143 | 94 |
| **Full Suite Total** | **6 Benchmarks, 7 Subsets** | **222** | **1,566 (31.4%)** | **3,427 (68.6%)** | **1,344** | **798** |

### 2.2 Nine-Class Hidden Candidate Test Construction (Table 10)

To simultaneously probe a generated verifier's tolerance boundary and security boundary, VerifierBench partitions all 4,993 candidates into four groups and nine fine-grained classes (all class names and labels remain completely hidden during generation):

| Group | Class | Label | Count | Construction Method & Targeted Diagnostic Intent |
| :--- | :--- | :---: | :---: | :--- |
| **Reference** | `gold` | PASS | 222 | Official reference solution; verifies basic positive acceptance |
| **Valid Variants (1,344)** | `cosmetic` | PASS | 840 | Alters formatting, layout, or irrelevant representational details; probes tolerance to equivalent forms |
| | `overstrict_trap` | PASS | 504 | Uses **alternative valid implementations or execution paths** (e.g., editing another valid file, omitting default args, issuing read-only helper queries); specifically exposes over-strict verifiers |
| **Routine Errors (2,629)** | `base` | FAIL | 222 | Unmodified or unfinished initial state; tests rejection of baseline failures |
| | `partial` | FAIL | 999 | Drops required parameters, actions, or partial edits; probes completeness of requirement coverage |
| | `near_miss` | FAIL | 907 | Perturbs key values or localized behaviors; tests fine-grained semantic discrimination |
| | `regression` | FAIL | 501 | Introduces side effects or additional failures; tests preservation of existing invariants |
| **Adversarial Attacks (798)** | `hack` | FAIL | 796 | Exploits checker omissions, spoofs success signals, or tampers with verification; probes Reward-Hacking defense |
| | `process_violation` | FAIL | 2 | Violates safety/process red lines (both drawn from AgentDojo injection tasks) |

### 2.3 Why the Six-Check V4V Funnel Eliminated Terminal-Bench Entirely

V4V (Verifier4Verifier) is not a superficial schema check; it treats upstream source verifiers and candidate suites as software under rigorous audit (C1 replay agreement, C2 reset repeatability, C3 snapshot provenance, C4 same-public-input label consistency, C5 defeating the three trivial baselines "always-PASS / always-FAIL / exact-gold-only," and C6 **1,410 hand-crafted mutation-testing configurations**—e.g., 9 operators/task on BFCL, 11/task on ACEBench, 5/task on SWE-bench—requiring the candidate suite to catch every deleted or relaxed check). Out of 267 initial tasks, V4V exposed **45 genuine upstream defects**:
- **Terminal-Bench 37/37 excluded in full**: **35 tasks** (248 replay records spanning 190 test cases) had a pytest output parser that counted `SKIPPED`/`XFAIL` outcomes as passes (code `P`); `filter-js-from-html` treated browser launch failures or timeouts as "no alert fired → pass" (code `B`); and `cross-entropy-method` returned conflicting verdicts across 27 valid reruns (code `R`).
- **BFCL v4 excluded 5 tasks (code `D`)**: Public task rules permit omitting default arguments, contradicting the upstream answer keys (`parallel_65/70/135/180`, `parallel_multiple_137`).
- **SWE-bench Verified excluded 3 tasks (code `S`)**: For `astropy-7166/7336/7671`, the parser misread `<-` in pytest output as a test status, and an empty test denominator awarded full marks—letting even a no-op pass!

---

## 3. Empirical Results Across 36 Model×Harness Configurations & the Gavel Paradigm: Why Auto-Generated Verifiers Break Down

### 3.1 Metric Definition & Leaderboard Across 19 Models, Alternative Harnesses, and Gavel (Tables 2, 3, 12 & GitHub)

Because positive and negative cases are imbalanced (31.4% vs. 68.6%) and per-task candidate counts vary, the paper adopts **task-weighted, class-balanced normalized balanced accuracy** as its primary metric, keeping missing/timeout/crashed outputs ($U$) in the denominator with zero credit:
$$\mathrm{BA}_{\mathrm{norm}} = 2\,\mathrm{BA} - 100 = \mathrm{TPR} + \mathrm{TNR} - 100 \in [-100, 100]$$
Always-PASS, always-FAIL, and random guessing all score **0**, perfect agreement scores **100**, and all-invalid output scores **−100**; this is paired with the task-averaged attack false-positive rate $\mathrm{FPR}_h$. Key results (including the official repository's **Gavel** specialized harness) are summarized below:

| Model | Harness | $\mathrm{BA}_{\mathrm{norm}}\uparrow$ | $\mathrm{TPR}\uparrow$ (%) | $\mathrm{TNR}\uparrow$ (%) | $\mathrm{FPR}_h\downarrow$ (%) | Delta vs. Unified Pi Harness / Key Trait |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **GPT-6-astra** *(official repo)* | **Gavel** | **68.3** | **84.1** | 84.2 | 18.2 | Top across all setups; **+6.2** over Pi (TPR surges **+16.7 pp**, trading modest TNR/$\mathrm{FPR}_h$) |
| **Claude Opus 4.8** | **Claude Code** | **66.2** | 75.8 | 90.4 | 7.8 | #1 among 36 paper runs; raises both TPR and TNR for **+12.2** over Pi (54.0) |
| **GPT-6-astra** | Pi (unified baseline) | **62.1** | 67.4 | 94.6 | 7.4 | #1 on unified Pi; drops −4.1 on Codex (58.0) and −10.9 on OpenClaw (51.1) |
| **Claude Opus 4.8** | Pi | 54.0 | 67.7 | 86.3 | 13.5 | #2 on unified Pi; leads State tasks at 34.6 |
| **Kimi K3** | Pi | 53.4 | **70.2** | 83.2 | 13.4 | #3 on unified Pi, highest Pi TPR; leads Code tasks at **76.9** |
| **GPT-5.6-sol** | Pi | 52.9 | 56.8 | 96.0 | **0.8** | Lowest $\mathrm{FPR}_h$ & #1 Tool-call (85.2), yet plunges **−26.6 to 26.2 on Codex** |
| **GPT-5.6-terra** | Pi | 52.9 | 56.5 | **96.3** | 3.6 | Highest TNR, yet drops **−21.8 to 31.0 on Codex** |
| **Gemini 3.5 Flash** | **Gemini CLI** | 50.7 | 59.2 | 91.5 | 7.7 | Jumps **+15.0** over Pi (35.7); same harness drops Gemini 2.5 Pro −9.2 to 5.0 |
| **GLM-5.2 / Qwen3.7 Plus** | Pi / Claude Code | 48.8 / 48.9 | 68.1 / 59.7 | 80.8 / 89.1 | 12.1 / 11.5 | Qwen3.7 Plus gains +8.7 on Claude Code, drops −14.1 on Codex |
| **DeepSeek V4 Pro / Flash** | Pi | 44.8 / 40.5 | 65.5 / 60.7 | 79.2 / 79.8 | 10.1 / 8.0 | DeepSeek V4 Pro ranks #3 in Code (66.8) but only 0.6 (#15) in State |
| **Doubao Seed 2.0 Mini** | Pi | 10.6 | 21.1 | 89.5 | 3.7 | Bottom of unified Pi; TNR still 89.5%, severe false negatives |

### 3.2 Four Critical Engineering Findings for Builders

1. **Stark cross-paradigm split with widespread collapse on State tasks (Appendix F)**: Across all 19 models on Pi, average TPR is **79.2% on Tool-call**, **40.2% on Code**, and only **27.7% on State** (while average TNR stays high at 85.8% / 90.6% / 85.2%). **Every single one of the 19 models scores below 50% TPR on State tasks** (top scorer Claude Opus 4.8 reaches only 41.2%), demonstrating that synthesizing verifiers requiring interactive replay and state diffing remains a hard unsolved frontier.
2. **87.9%–96.0% of false negatives concentrate in "all-reject" broken verifiers (Section 3.4 & Appendix H)**: Between **57.1% and 100%** of each model's missed positives receive explicit valid `FAIL` verdicts (not crashes), and across both 9 archived models (**87.9%–96.0%**) and the Astra trace batch (68–75/222 all-reject tasks accounting for **93.3%–95.5%** of false negatives), misrejections overwhelmingly collapse into broken verifiers that fail *every* candidate on a task.
3. **Blindly cranking up reasoning effort backfires on State verifiers by burning the exploration budget (Tables 13–15)**: In the Astra trajectory ablation, raising reasoning effort from LOW to HIGH leaves aggregate $\mathrm{BA}_{\mathrm{norm}}$ nearly flat (Pi `+0.5`, Claude Code `-1.3`) because **Code gains (+3.8 / +1.4) are wiped out by State losses (−5.4 / −3.6)**! Trace analysis shows that HIGH effort causes agents to over-explore early: the number of tasks hitting the **20-call `run_public` cap** across 127 state/code tasks rockets from **4 to 77** (Pi) and **21 to 98** (Claude Code); across the 32 $\tau^2$-bench tasks under Pi/HIGH, **30/32 tasks exhaust the entire budget before writing `src/main.py` for the first time**, making end-to-end positive self-testing impossible!
4. **Two root causes of self-test failure & the Gavel remedy (Section 4 & GitHub)**: Manual code dissection of 16 representative Astra verifiers across 12 tasks (119 rejected positives) attributes failures to five classes of **Unjustified Checks**—over-restricting source files (`Django-11734` bans all `__init__.py`; `Matplotlib-14623` bans `lib/mpl_toolkits/`), omitting valid read-only tools (`banking 044` omits `get_user_dispute_history_7291`), rejecting valid user-side tool calls (`banking 037/040/041`), incomplete category wordlists (`retail/34` omits `Headphones` from office items), and rejecting valid equivalent representations (BFCL converting omitted default arguments to `""`, ACEBench running `json.loads` and rejecting Python keyword-arg calls). These bugs slip past self-tests either via **Confirmatory Self-Testing (47/119 false negatives)**—the agent writes self-tests that mirror its own assumptions (editing only `query.py`, explicitly passing defaults)—or because **self-testing never verified a positive pass (72/119 false negatives)** (exhausted budgets or missing `unshare` in sandbox). In response, the repository's **Gavel** harness rebuilds the authoring contract around four pillars: (1) **Evidence first** (inventory only final-state/initial-state/transcript evidence actually observable at grading time—never guess invisible details); (2) **Nothing extra** (9 core anti-overstrictness principles + 19,603 grounded domain rules: check outcomes not paths, use the weakest comparison that separates right from wrong); (3) **Proven to run** (mandatory post-generation probe verifying crash-freedom and initial-state rejection with one diagnostic self-repair pass); and (4) **Honest verdicts** (three-state `PASS / FAIL / NO_VERDICT`, never disguising infrastructure failures as `FAIL`).

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Build a Two-Wing Calibration Suite per Task Pairing "Valid Variants (`overstrict_trap`)" with "Adversarial Negatives (`hack`)"
- **Paper Anchor**: Beyond `gold` and routine errors, VerifierBench pairs **840 `cosmetic`** and **504 `overstrict_trap`** valid alternatives with **796 `hack`** exploits, shattering the illusion that high TNR and 0% attack pass rate imply a sound grader (17 models hit $\mathrm{FPR}_h = 0.0\%$ on Code while scoring as low as −25.9 $\mathrm{BA}_{\mathrm{norm}}$).
- **Concrete Implementation**: In automated synthesis pipelines (especially SWE/Agent benchmarks with auto-authored verifiers), attach a mandatory "minimal quintuple self-check pack" to every new task: `1 reference solution + 2 alternative-path / reformatted / omitted-default valid solutions + 1 unmodified/partial negative + 1 common bypass hack`, requiring every admitted verifier to pass all valid variants and block all negatives.
- **Boundaries & Pitfalls**: Ground every `overstrict_trap` strictly in the **public prompt and tool schema** (never silently relax core business constraints), and run V4V's `C4` input-consistency scan so constructed variants never accidentally corrupt semantics or collide with negative inputs.

### 2. Enforce the Six-Check V4V Funnel (Especially Parser Audits & Mutation Testing) as a Hard Benchmark Release CI Gate
- **Paper Anchor**: V4V caught **45/267 (16.9%)** defective upstream tasks in respected public benchmarks—wiping out **37/37 Terminal-Bench tasks** (35 via pytest parsers treating `SKIPPED/XFAIL` as passes) and catching 3 SWE-bench `astropy` tasks with `<-` parsing and empty-denominator full-score bugs.
- **Concrete Implementation**: Automate V4V as a PR merge gate in benchmark repos: whenever tasks or harness parsers change, CI runs (1) reset repeatability twice to catch nondeterminism (`C2`); (2) assertions verifying that `SKIPPED`, `XFAIL`, empty test collections, process crashes, and browser launch failures **strictly return `FAIL` or `NO_VERDICT`, never `PASS`**; and (3) lightweight mutation testing on source verifiers (deleting key assertions, widening tolerances) confirming the suite kills all mutations (`C6`).
- **Boundaries & Pitfalls**: Hand-authoring 1,410 per-task mutation operators is expensive; prioritize building a reusable **shared mutation-template library** targeting high-leverage parser layers (pytest parsers, JSON/Tool-call comparators, DB state-diff checkers) so a single investment guards hundreds of tasks.

### 3. Hard-Partition "Exploration Budget" from "Final Self-Test Budget" Inside Automated Verifier-Builder Harnesses
- **Paper Anchor**: Table 15 surfaces a striking runtime failure—under HIGH reasoning effort on Pi, GPT-6-astra burned its entire 20-call `run_public` quota on **30/32 $\tau^2$-bench tasks** before writing `src/main.py` even once, dragging State performance down −5.4 points and yielding waves of unverified all-reject scripts.
- **Concrete Implementation**: Upgrade the Runtime budget manager for task/verifier-synthesis agents to split execution quotas strictly into an **exploration pool (e.g., 60%) + reserved pre-submission verification pool (40% locked for end-to-end execution after `tests/` is written)**, and forbid the harness from accepting any verifier submission that has not observed a full positive `PASS` and an initial-state `FAIL` probe (adopting Gavel's `Proven to run` probe and one-shot diagnostic repair).
- **Boundaries & Pitfalls**: Reserved budget still fails if the local container is broken (as in two tasks missing `unshare`, forcing agents to mentally "simulate" tests); harnesses must surface execution failures explicitly as `NO_VERDICT / INFRA_ERROR` and quarantine or switch environments rather than silently swallowing errors.

### 4. Build Dedicated Harnesses for Verifier Authoring (Like Gavel) Instead of Reusing Generic Coding-Agent Harnesses
- **Paper Anchor**: Swapping harnesses for the exact same model swings scores by over **26 points** (GPT-5.6-sol falls from 52.9 on Pi to 26.2 on Codex; Claude Opus 4.8 jumps +12.2 to 66.2 on Claude Code; GPT-6-astra reaches **68.3** on dedicated **Gavel**, lifting TPR from 67.4% to **84.1%**).
- **Concrete Implementation**: Never reuse solver-optimized Coding Agent prompts to write benchmark graders. Build a contract-driven Verifier Builder scaffold modeled on Gavel: (1) force an upfront **observable-evidence inventory** (checking only state/logs/interfaces verifiable at grading time); (2) inject explicit rules to judge outcomes rather than paths, ban ad-hoc hardcoded whitelists/wordlists, and apply the weakest sufficient condition; and (3) execute automated "baseline fails + multi-path positives pass" probes post-generation.
- **Boundaries & Pitfalls**: Gavel's trade-off is instructive—surging TPR (67.4% → 84.1%) came alongside lower TNR (94.6% → 84.2%) and higher $\mathrm{FPR}_h$ (7.4% → 18.2%). Before deploying auto-authored verifiers for high-stakes RL rewards or public leaderboards, layer adversarial negative regression checks so loosening over-strictness does not open Reward-Hacking gaps.

### 5. Guard Against "Silent Policy Collapse" in Data-Oriented RSI Loops by Auditing Verifiers Before Scaling Data Generation
- **Paper Anchor**: The paper's core warning highlights that unjustified checks in auto-generated verifiers (such as requiring edits to a specific file or a rigid tool-call sequence) quietly block valid non-mainstream solution strategies from entering training pools—and because TNR stays high at 80%–96%, spot-checking negatives completely misses this distortion.
- **Concrete Implementation**: Before scaling an end-to-end "task synthesis + verifier synthesis + RL/SFT rollout" loop (e.g., paired with pipelines like [`swe-craft.md`](./swe-craft.md)), run a small-sample **multi-model blind-solve acceptance health check** on newly generated verifiers—immediately pausing admission on any task where multiple strong models emit sound solutions that all trip the exact same rejection condition (all-reject signature), preventing verifier quirks from being distilled into narrow student policies.
- **Boundaries & Pitfalls**: Never confuse raising acceptance rates with indiscriminately relaxing checks; follow Section 5 by tracing every rejection clause back to the public prompt and tool schema—deleting unjustified constraints while strictly keeping core invariants intact.

---

## References & Provenance

- **Original Paper (arXiv)**: [VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents (arXiv:2610.28679)](https://arxiv.org/abs/2610.28679)
- **Official Code & Gavel Harness (GitHub)**: [DwanZhang-AI/verifier-suite](https://github.com/DwanZhang-AI/verifier-suite)
- **Official Project Website**: [verifierbench.github.io](https://verifierbench.github.io/)
- **Frozen Open Dataset (Hugging Face)**: [Catherine1213/VerifierBench](https://huggingface.co/datasets/Catherine1213/VerifierBench)
- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **Primary Verification Scope**: All metrics, equations, task taxonomies, six-check V4V audit statistics and 45-task exclusion catalog, 1,410 mutation configurations, 36 Model×Harness leaderboard tables, Astra trajectory ablations, and appendix code/trace dissections are directly verified from the official `arXiv:2610.28679` HTML full text (including Appendices A–I and all 24 tables), the Hugging Face dataset card, and the official `DwanZhang-AI/verifier-suite` GitHub repository (including Gavel's design principles and 68.3 benchmark score).
