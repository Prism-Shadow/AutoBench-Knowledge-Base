---
title: "SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents"
short_name: SWE-Craft
year: 2026
authors: Anonymous (ICLR 2027 Submission 21480)
tags:
  - Task Authenticity & Anti-Leakage
  - Judge Calibration & Alignment
  - Deterministic Verification
category: 19-auto-benchmark
one_liner: Drives independent synthetic-task verification with required/preserved behavior specs, paired with four-axis source-blinded and cross-family judge audits against difficulty confounding and bias.
links:
  paper: https://openreview.net/forum?id=JtQbtZVoHo
---

# SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents

**English** | [中文](./swe-craft.zh.md)

> **Executive Summary**: Although SWE-Craft (ICLR 2027 submission under review, OpenReview Submission 21480, average rating 3.00) ostensibly centers on target-conditioned task synthesis for coding agents, from an **evaluation and Judge perspective** it builds a multi-layer quality verification and attribution auditing framework for automated synthetic SWE tasks and supervision trajectories—pinpointing the classic synthetic-eval pitfall where "unit tests pass, yet the task is unrealistic, tests drift from the prompt, or hints leak." Its architecture establishes four lines of defense: (1) **Dual-behavior explicit specifications (Required + Preserved Behaviors)** grounded in a Source-Linked Code Property Graph (Source-Linked CPG) lock down acceptance contracts upfront and physically decouple task design, construction, and unit-test validation across `bug-fixing`, `feature-addition`, and `feature-enhancement`; (2) **Source-Blinded LLM Quality Auditing** strips method-of-origin labels and scores synthesis quality across four engineering axes (Coherence, Plausibility, Test Alignment, Leakage Avoidance) plus five-axis profile alignment (Coherent Goal, Behavioral Scope, Causal Coupling, Repair Depth, Predecessor Plausibility), where SWE-Craft reaches **93.16/100** (vs. SWE-smith **53.36** and BugPilot **42.67**); (3) **Anti-confounding and cross-family judge verification**: addressing reviewer concerns over same-family judge bias (`GLM-5.2` used for both synthesis and blinded audit) and difficulty confounding, the authors introduce independent judge **`Kimi-K3`** to re-verify alignment and pair a **difficulty-matched untargeted baseline (44.92% vs. 46.88%)** with targeted **CFG (387 tasks) / RES (341 tasks)** slices to refute "gain purely from harder tasks"; and (4) **Teacher trajectory quality screening** filters out passing-but-low-quality rollouts so downstream benchmark gains (SWE-bench Pro **46.88%**, Multilingual **68.00%**) stem from genuine engineering skill transfer.

---

## 1. Evaluation & Grading Challenges in Synthetic Tasks: Why "Passing Unit Tests" Is Nowhere Near Enough

In the era of automated task synthesis and data-driven post-training, conventional SWE synthesis pipelines (such as mutation-based `SWE-smith` and trial-error byproduct `BugPilot`) rely on one deceptively simple validity gate: **if a patch and unit-test suite exist that fail before the patch and pass after it, the task is accepted**. From a Judge and benchmark-QA perspective, however, this execution-only baseline admits at least four classes of severely reliability-corrupting defects:

1. **Implausible Predecessor**: Faults injected by random code perturbation rarely occur in authentic engineering workflows, or backward-stripped features leave contradictory comments, dead code, and half-broken interfaces—turning evaluation into guessing what the mutator mangled rather than diagnosing real software defects.
2. **Test Misalignment**: Problem descriptions are vague or diverge from what unit tests actually assert—either tests omit core requirements stated in the prompt (permissive false positives), or tests assert unstated private implementation details (over-strict false negatives).
3. **Hint / Solution Leakage**: Error logs, leftover diff traces, test names, or repository comments inadvertently disclose fault locations or exact fixes during synthesis, allowing evaluated models to pass by reading leaks rather than performing cross-module reasoning.
4. **Profile Drift & Difficulty Confounding**: Synthetic tasks appear "hard" (low pass rate), yet are difficult due to irrelevant boilerplate or random noise rather than genuinely exercising target weak spots (such as configuration consistency `CFG` or cross-layer error propagation `RES`).

SWE-Craft's core Judge insight is that **executable unit tests are necessary but never sufficient**. Evaluation quality requires anchoring a dual-behavior contract ("what must change + what must remain preserved") to verified source-linked structural evidence around a four-dimensional capability target (broad type `bug-fixing / feature-addition / feature-enhancement`, finer subtype such as configuration or input-validation bugs, behavioral focus such as error recovery, and structural reasoning scope such as cross-execution-path / cross-module coordination), then layering source-blinded semantic auditing, anti-leakage checks, cross-family judge re-verification, and controlled attribution baselines before trusting synthetic tasks or downstream rankings.

### 1.1 The Four-Dimensional Capability Profile as an Auditable Acceptance Anchor

Prior synthesis pipelines typically lack a unified reference coordinate once tasks are generated, reducing quality review to subjective impression scoring. SWE-Craft distills an explicit four-dimensional capability profile from base-model failure trajectories and supplies the exact same shared profile during source-blinded auditing so competing synthesis methods (SWE-Craft, SWE-smith, BugPilot) are inspected against **one identical alignment ruler**:
- **Coherent Goal & Behavioral Scope checks**: Verify whether task requirements match the intended finer subtype and cross-module reasoning span, preventing localized single-function tweaks from masquerading as cross-file architectural tasks;
- **Causal Coupling & Repair Depth checks**: Inspect whether root causes or feature requirements genuinely couple cross-function calls and shared state rather than stitching unrelated assertions together;
- **Predecessor Plausibility check**: Audit whether the initial repository snapshot reflects a realistic development history, rejecting contrived "broken-test shells."

---

## 2. Multi-Layer Verification & Quality Gate Architecture: Decoupled Testing, Four-Axis Blinded Audit & Trajectory Screening

SWE-Craft decomposes the question "does a synthesized task deserve admission into a benchmark or training pool?" into a four-tier gate moving from static structural contracts through dynamic execution to blinded semantic auditing:

```text
[Layer 1: Structural Evidence & Dual-Behavior Contract]
  Source-Linked CPG (Nodes=program constructs; Typed edges=calls / control flow / data flow / state access; Source-anchored)
        │
        ▼ (Emitted by Task Design Agent after inspecting backing source code)
  Task Specification ──┬──▶ Required Behaviors (Defines core behavioral acceptance targets)
                       └──▶ Preserved Behaviors (Defines cross-module regression invariants)
                                         │
[Layer 2: Decoupled Construction & Validation]
                                         ▼ (Construction and Validation strictly separated)
  Three-Track Independent Validation: Bug-Fixing | Feature-Addition | Feature-Enhancement
        │  └── Verifies patch & unit tests strictly satisfy Required and preserve Preserved behaviors
        ▼
[Layer 3: Source-Blinded Quality & Alignment Audit (Source-Blinded LLM Audit)]
  Method-of-Origin Labels Stripped ──▶ Primary Judge GLM-5.2 + Independent Cross-Family Judge Kimi-K3
        ├── 4 Quality Axes (Figure 3): Coherence | Plausibility | Test Alignment | Leakage Avoidance
        └── 5 Profile-Alignment Axes (0–100): Coherent Goal | Behavioral Scope | Causal Coupling | Repair Depth | Predecessor Plausibility
        │
[Layer 4: Teacher Execution Probe & Quality Screening]
  GLM-5.2 + OpenHands SDK (v1.22.1) End-to-End Sandbox Rollout ──▶ Solve-Rate/Step Probe (Table 1) + Quality Screening ──▶ SFT Pool
```

### 2.1 How Dual-Behavior Specs & Construction/Validation Decoupling Prevent Circular Self-Validation

When a single agent writes the problem statement, reference patch, and unit tests in one coupled pass, **circular self-validation bias** quickly emerges—tests end up verifying only the narrow path the reference patch happened to take while ignoring regressions across adjacent modules. SWE-Craft severs this failure mode via two structural constraints:
- **Explicit dual-behavior contract**: After traversing the Source-Linked CPG (following `calls` and `shared-state` edges to uncover cross-file modules and verifying every backing source span), the Task Design Agent must partition the specification into a **Required Behaviors set** $S_{\mathrm{req}}$ (core target capability change) and a **Preserved Behaviors set** $S_{\mathrm{pres}}$ (regression invariants across related modules and shared paths). Any admissible patch $p$ must jointly satisfy:
  $$\mathcal{V}(p;\, S_{\mathrm{req}}, S_{\mathrm{pres}}) = \mathbb{I}\!\left[T_{\mathrm{req}}(p)=\text{PASS}\;\wedge\;T_{\mathrm{pres}}(p)=\text{PASS}\;\wedge\;T_{\mathrm{req}}(\varnothing)=\text{FAIL}\;\wedge\;T_{\mathrm{pres}}(\varnothing)=\text{PASS}\right]$$
  where $\varnothing$ denotes the initial predecessor repository state. This two-sided criterion strictly separates pre-existing invariants that already pass from newly required or repaired target semantics.
- **Separate Construction & Validation across three task families**: Once emitted, the specification drives physically separated construction and validation stages across `bug-fixing`, `feature-addition`, and `feature-enhancement`—the constructor builds a plausible initial repository state and problem statement, while an independent validator verifies patches and executable tests against the contract. This prevents the validator from becoming a rubber stamp for the constructor and lifts feature-addition / feature-enhancement validation beyond the ceiling of "breaking an existing unit test."

### 2.2 Multi-Axis Source-Blinded Rubric: Quantifying Realism, Alignment & Anti-Leakage

To catch semantic flaws and leakage invisible to unit-test execution, SWE-Craft builds a **Source-Blinded LLM Audit** protocol: judges receive origin-stripped task bundles (problem statement, repository state, patch, and tests) and evaluate them along two structured rubrics anchored to the shared capability profile:

| Audit Axis Group | Specific Metric | Grading Focus & Synthetic Defect Targeted | SWE-Craft Relative Performance |
| :--- | :--- | :--- | :--- |
| **4 Engineering Quality Axes (Figure 3)** | **Coherence** | Whether prompt, repository context, and instructions are logically consistent without contradiction | Significantly higher than SWE-smith and BugPilot |
| | **Plausibility** | Whether the bug or feature matches real developer workflows and exhibits a natural predecessor state | Significantly higher than SWE-smith and BugPilot |
| | **Test Alignment** | Whether unit tests faithfully check specified behaviors without extraneous assertions or missed clauses | Significantly higher than SWE-smith and BugPilot |
| | **Leakage Avoidance** | Whether repository context or test artifacts inadvertently expose solution hints or fixes | On par with BugPilot; outperforms SWE-smith |
| **Task-Profile Alignment (0–100 Composite)** | Coherent Goal, Behavioral Scope, Causal Coupling, Repair Depth, Predecessor Plausibility | Whether the synthesized task actually hits the target profile in scope, causal coupling, and repair depth | **93.16** (**+39.79** over SWE-smith; **+50.49** over BugPilot) |

### 2.3 Teacher Trajectory Execution Probes & Quality Screening

Beyond static blinded auditing, SWE-Craft runs a teacher agent (`GLM-5.2` + `OpenHands SDK v1.22.1`) end-to-end inside live containers (reading code, editing files, running tests, and logging complete responses, tool calls, and execution outputs) as a third dynamic Judge probe:
- **Dynamic behavioral verification of difficulty and structural breadth (Table 1 probe)**: Measuring teacher solve rate, patch scope, and action counts corroborates dynamically that SWE-Craft tasks demand broader edits and deeper repair effort rather than single-line local patches;
- **Solution verification + Trajectory Quality Screening**: A raw `PASS` does not automatically admit a trajectory—after verifying task success, the pipeline filters teacher rollouts for structural and functional quality, rejecting traces that passed accidentally amid redundant dirty edits, chaotic thrashing, or disconnected reasoning, retaining only clean traces for `assistant-only loss` SFT;
- **Closed-loop solvability certification**: End-to-end teacher solvability plus quality-screened survival simultaneously certifies that synthesized tasks and paired unit tests are realistically solvable inside real containers, filtering out tasks that appear consistent statically but fail at runtime due to hidden environment conflicts.

---

## 3. Empirical Scrutiny & Peer-Review Challenges: Controlling Judge Bias & Disentangling Difficulty Confounding

The anonymous ICLR 2027 reviews (OpenReview Submission 21480, average rating **3.00**) zeroed in on critical methodological pillars of evaluation and attribution—despite split overall recommendations, **all three reviewers scored Soundness at 2 (minor or fixable concerns)**, probing same-family judge bias, difficulty confounding, graph-free tool baselines, and generalization boundaries:

| Reviewer | Overall Rating | Presentation / Informativeness / Soundness | Key Endorsements & Methodological Challenges | Author Rebuttal Empirical Response |
| :--- | :---: | :---: | :--- | :--- |
| **Reviewer Fq8k** *(Conf 4)* | **4** (Clear Accept) | 3 / 3 / 2 | Praises moving beyond random mutation via target-conditioned synthesis and explicit CPG evidence; asks for independent judge consistency and scale generalization | Adds independent **`Kimi-K3`** judge re-verification of profile alignment + **4,500-trajectory** scaling check |
| **Reviewer 3Na4** | **3** (Weak Accept) | 3 / 2 / 2 | Questions whether gains stem from harder tasks rather than weak-spot targeting; requests a difficulty-matched baseline and case analysis | Adds **Difficulty-Matched** baseline (44.92% vs. 46.88%) and fine-grained **CFG / RES** slices (+3.01 / +1.86 pp net gain) |
| **Reviewer 2zeZ** | **2** (Weak Reject) | 2 / 2 / 2 | Notes high exposition density across graph extraction and spec stages; probes graph-free retrieval ablation and cross-model transfer | Reports `No-Graph` toolchain ablation (+1.33 / +1.89 pp) and **`Qwen3-14B`** cross-architecture generalization |

### 3.1 Debate 1: Does Same-Family Generation and Auditing Introduce Judge Bias?
- **Reviewer critique (Reviewers Fq8k & 2zeZ)**: The main paper uses **`GLM-5.2`** both as the synthesis backbone and as the source-blinded audit judge. Even with method-of-origin labels hidden, a same-family judge may systematically favor its own phrasing or code style, inflating the **93.16 vs. 53.36 / 42.67** alignment margin.
- **Independent cross-family re-verification**: In the rebuttal, the authors bring in an independent third-party model, **`Kimi-K3`**, completely disjoint from the synthesis stack to re-run task-alignment evaluation, confirming that SWE-Craft's alignment lead over baselines holds robustly and ruling out pure self-family stylistic preference.

### 3.2 Debate 2: Do Downstream Gains Come from "Targeting Weak Spots" or Merely "Harder Tasks"? (Disentangling Difficulty Confounding)
- **Reviewer critique (Reviewers 3Na4 & 2zeZ)**: Because SWE-Craft tasks show broader patch spans and higher repair effort in Table 1, higher SWE-bench Pro / Multilingual scores could simply reflect training on harder problems rather than specifically repairing diagnosed weak spots.
- **Controlled attribution experiments (Table 2 + Rebuttal difficulty-matched & weak-spot slices)**: The authors build a **Difficulty-Comparable Untargeted Baseline** and perform fine-grained attribution across the two pre-diagnosed weak-spot slices—**Configuration Consistency (CFG, 387 tasks)** and **Result/Error Propagation (RES, 341 tasks)**:

| Evaluation Slice / Benchmark (`Ling-3.0-flash-base` SFT, 1,500 trajectories) | Base Model | SWE-smith | BugPilot | Difficulty-Matched | No-Graph (Search Tools) | **SWE-Craft (Full)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **SWE-bench Pro Full Pass@1 (%)** | $39.08 \pm 0.62$ | $44.14 \pm 0.83$ | $44.83 \pm 0.21$ | 44.92 | 45.55 | **46.88** |
| **SWE-bench Multilingual Full Pass@1 (%)** | $56.67 \pm 1.73$ | $64.45 \pm 0.69$ | $65.00 \pm 0.33$ | — | 66.11 | **68.00** |
| **Pro · CFG Configuration Consistency Slice (387 tasks)** | 34.45% | 38.07% | — | 38.76% | — | **41.77%** |
| **Pro · RES Result/Error Propagation Slice (341 tasks)** | 34.02% | 39.20% | — | 39.88% | — | **41.74%** |
| **Source-Blinded Shared Profile Alignment (0–100)** | — | 53.36 | 42.67 | — | — | **93.16** |

The data cleanly refutes the "pure difficulty dividend" hypothesis: equalizing untargeted task difficulty lifts SWE-bench Pro only modestly from 44.14% (SWE-smith) to **44.92%**, still trailing SWE-Craft (**46.88%**) by 1.96 pp; on the targeted slices, Difficulty-Matched gains only +0.69 pp on CFG (38.07% → 38.76%), whereas SWE-Craft jumps to **41.77%** (**+3.01 pp** net over Difficulty-Matched) and similarly leads RES by **+1.86 pp** (39.88% → 41.74%).

### 3.3 Debate 3: Independent Graph Signal, Positioning in the Verification Spectrum & Residual Audit Risks
- **Graph-free search ablation**: Removing only the Source-Linked CPG while keeping a complete modern retrieval toolchain (`Read`, `Grep`, `Glob`, `LSP`, `Bash`) and every downstream stage identical drops SWE-bench Pro by **1.33 pp** (46.88% → 45.55%) and Multilingual by **1.89 pp** (68.00% → 66.11%), isolating the causal value of explicit graph guidance.
- **Scale and cross-architecture robustness**: Rebuttal experiments confirm SWE-Craft maintains its lead when scaling to **4,500 trajectories** and switching the student backbone to dense **`Qwen3-14B`**.
- **Positioning SWE-Craft in the synthetic SWE task auditing spectrum and residual boundaries**: Relative to earlier execution-only gates and contemporaneous meta-auditing frameworks, SWE-Craft fills a crucial layer while leaving clear interfaces for further hardening:

| Synthetic Task Verification Tier | Representative Work | Core Admission Gate | Defects Intercepted | Residual Judge Blind Spots |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Execution-only test-break gate** | `SWE-smith` | Mutate code to fail existing tests; revert to pass | Syntax errors, no-op mutations | Implausible predecessors, single-function bias, prompt–test drift |
| **Tier 2: Trial-byproduct test gate** | `BugPilot` | Feature attempt accidentally breaks existing tests | Obvious artificial mutation artifacts, partial context leaks | Uncontrollable capability profile, accidental cross-module coupling |
| **Tier 3: Dual-behavior spec + source-blinded + cross-family audit** | **SWE-Craft** | CPG dual-behavior spec + decoupled validation + 4-axis blinded audit (`GLM-5.2` + `Kimi-K3`) + teacher trace screening | Profile drift, implausible predecessors, prompt–test misalignment, context leakage, single-family judge bias | Relies on static LLM review for test alignment; lacks mutation testing or alternative-valid-solution stress tests on unit tests themselves |
| **Tier 4: Verifier meta-audit (complementary hardening)** | [`verifierbench.md`](./verifierbench.md) (V4V) | Replay/repeatability/consistency/trivial-baseline checks + mutation testing + valid alternatives (`overstrict_trap`) | Over-strict false negatives (FN), shallow-assertion false positives (FP), parser bugs | Requires authoring multi-path valid variants and mutation operators; higher per-task audit cost |

- **Grading lessons for CFG and RES weak-spot domains**: In configuration-consistency (CFG) and result/error-propagation (RES) tasks, superficial unit tests frequently check only entry-point return values while ignoring cross-module config synchronization or downstream exception context, creating false positives or misleading supervision. By pulling linked state-read/write nodes and error-propagation chains into $S_{\mathrm{req}} \cup S_{\mathrm{pres}}$ via CPG `calls` and `state access` edges at specification time, SWE-Craft aligns validators with genuine cross-layer invariants upfront; nevertheless, before promoting such synthesized tasks into public leaderboards, layering Tier-4 alternative-solution and mutation stress tests closes both over-strictness and permissiveness risks.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Close the Semantic Blind Spots of Execution-Only Gates with "Dual-Behavior Specs + Four-Axis Source-Blinded Audits"
- **Paper Anchor**: SWE-Craft demonstrates that "passing unit tests" is far from sufficient for task validity—alongside independent execution verification, its four-axis source-blinded audit (**Coherence / Plausibility / Test Alignment / Leakage Avoidance**) plus five-axis profile alignment (93.16 vs. 53.36 / 42.67) cleanly exposes local perturbations and implausible predecessors.
- **Concrete Implementation**: Build a dual-gate admission CI combining dynamic execution with static source-blinded auditing: first verify containerized `FAIL_TO_PASS` (Required Behaviors) and `PASS_TO_PASS` (Preserved Behaviors), then send an origin-stripped bundle `(prompt, initial repo state, reference patch, test script)` to a source-blinded judge scoring **predecessor plausibility**, **prompt–test alignment**, and **leakage avoidance**, bouncing any task that falls below threshold on any critical axis.
- **Boundaries & Pitfalls**: Static blinded review cannot replace live execution and easily misses runtime environment noise or over-strict assertions on edge cases; high-stakes benchmarks should pair source-blinded review with blind-solve probes and adversarial negative samples (see [`benchmarks-last-exam.md`](./benchmarks-last-exam.md)).

### 2. Mandate "Cross-Family Independent Judge Re-Verification" to Eliminate Self-Generation / Self-Evaluation Bias
- **Paper Anchor**: Using `GLM-5.2` as both synthesis backbone and blinded audit judge immediately drew same-family bias challenges from ICLR reviewers (Fq8k, 2zeZ), requiring independent cross-family re-verification with **`Kimi-K3`** to settle the concern.
- **Concrete Implementation**: Institute a hard rule in internal Judge pipelines—whenever model family $A$ synthesizes tasks, rewrites prompts, or generates reference solutions, blinded quality audits and automated scoring must include at least one independent judge from **heterogeneous family $B$**, reporting cross-family agreement (e.g., Cohen's $\kappa$ or rank correlation); discrepancies exceeding a preset margin automatically trigger human arbitration.
- **Boundaries & Pitfalls**: Even heterogeneous frontier families share stylistic biases (such as preferring verbose defensive code); ground every rubric criterion in traceable source evidence (explicit file line numbers and assertion clauses) to shrink room for subjective impression scores.

### 3. Always Pair Synthetic-Data Benchmarks with a "Difficulty-Matched Untargeted Baseline" & "Capability-Slice Controls" Against Difficulty Confounding
- **Paper Anchor**: SWE-Craft's sharpest methodological challenge was "did scores rise because tasks were harder rather than better targeted?"—resolved only by introducing **Difficulty-Matched Untargeted** (44.92% vs. 46.88%) and breaking down **CFG (387 tasks, 38.76% → 41.77%)** and **RES (341 tasks, 39.88% → 41.74%)**.
- **Concrete Implementation**: Whenever reporting internally or externally that a new synthesis pipeline or benchmark is superior, never cite headline Pass@1 deltas alone—construct a difficulty-matched control holding **trajectory budget, patch-span distribution, and teacher solve-rate band** constant, and report both "targeted capability slices" and "non-targeted control slices" to prove gains arise from targeted skill transfer rather than difficulty inflation or extra data volume.
- **Boundaries & Pitfalls**: Tiny capability slices suffer heavy Pass@1 variance; ensure slice sizes reach hundreds of tasks (like SWE-Craft's 341–387 tasks) or run repeated rollouts reporting standard deviations (as in Table 2's $\pm$ intervals).

### 4. Promote "Leakage Avoidance" to a First-Class Audit Axis to Catch Residual Clues in Synthesized Predecessors
- **Paper Anchor**: SWE-Craft elevates **Leakage Avoidance** alongside coherence, plausibility, and test alignment as a core evaluation axis in Figure 3, explicitly checking whether synthesized repo contexts, history artifacts, or test files leak solution clues.
- **Concrete Implementation**: Embed two-layer anti-leakage auditing into synthetic benchmark checkers: (1) a **rule-based scanner** hunting leftover `TODO/FIXME` notes mentioning the target fix, Git commit history, orphaned test names, or stale docstrings in the degraded repo; and (2) a **blind-inference attack probe** giving a weaker model only the prompt and static repo read access (no execution)—if it identifies the exact target function and fix with high confidence without reasoning, flag leakage and trigger sanitization.
- **Boundaries & Pitfalls**: Anti-leakage must not swing to the opposite extreme of starving the prompt—while stripping implementation hints, strictly preserve interface contracts, parameter defaults, and required output schemas so "anti-leakage" does not turn into unstated-rule false negatives.

### 5. Turn "Teacher Trajectory Execution Telemetry + Quality Screening" into Solvability & Grader Self-Check Signals
- **Paper Anchor**: SWE-Craft uses `GLM-5.2 + OpenHands SDK` rollouts both to profile solve rate, patch scope, and action counts (Table 1) and to filter out low-quality traces via quality screening.
- **Concrete Implementation**: Feed multi-model / teacher trial telemetry back into Judge QA for two-sided anomaly detection—automatically flag tasks with **0% pass across all models repeatedly failing the exact same assertion** as suspected over-strict graders or unsolvable tasks, and flag **anomalously low-step passes, empty patches, or edits touching test directories** as suspected shallow-assertion false positives or container isolation holes (analogous to reward-hacking probes in [`envaudit.md`](./envaudit.md)), forming an ongoing "trajectory-to-grader" patrol loop.
- **Boundaries & Pitfalls**: Calibrating solvability or difficulty with a single strong teacher model carries single-family bias—its idiosyncratic habits can hide valid alternative solutions rejected by over-strict tests; verify tolerance boundaries on critical benchmark items using heterogeneous multi-model blind solving.

---

## References & Provenance

- **Paper Page (OpenReview)**: [SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents (ICLR 2027 Submission 21480)](https://openreview.net/forum?id=JtQbtZVoHo)
- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **Primary Verification Scope & Evidence Boundary**: As of 2026-12-03, direct command-line access to `https://openreview.net/pdf?id=JtQbtZVoHo` and `https://api2.openreview.net/notes?forum=JtQbtZVoHo` returns HTTP 403 `ChallengeRequiredError` (anti-bot challenge gate, strictly not bypassed). All core architectural details (Source-Linked CPG, Required/Preserved dual-behavior specification, decoupled three-track construction and validation, GLM-5.2 + OpenHands SDK v1.22.1 stack), quantitative audit numbers (93.16 vs. 53.36 vs. 42.67, Figure 3 four-axis quality conclusions, Table 1 metric dimensions), downstream empirical and ablation results (Table 2 with standard deviations, `No-Graph` 45.55% / 66.11%, Difficulty-Matched 44.92%, CFG 387-task and RES 341-task breakdowns), three anonymous review scores (`Fq8k`=4, `3Na4`=3, `2zeZ`=2, all Soundness=2), and author rebuttal evidence (`Kimi-K3` independent alignment re-check, `Qwen3-14B`, and 4,500-trajectory scaling) are verified from publicly indexed OpenReview official pages and PDF text records; unretrieved full appendix blinded-audit prompts and row-level Table 1 statistics have not been inferred or filled in.
