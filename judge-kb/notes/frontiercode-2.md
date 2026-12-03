---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Rubric Design
- Anti-Cheating & Isolation
- Judge Calibration & Alignment
category: 06-code-benchmark
one_liner: Tech-Lead-style grading via six hybrid evaluator types, Blocker gating, Hack Report calibration, and two-stage internet anti-cheating scanners.
links:
  blog: https://cognition.com/blog/frontier-code-2.0
  site: https://cognition.com/frontiercode
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

**English** | [中文](./frontiercode-2.zh.md)

> **Executive Summary**: Released by the Cognition Team in October 2026, **FrontierCode 2.0** (132 tasks) is a second-generation production code mergeability benchmark anchored in the grading philosophy of **"evaluating like a Tech Lead, not a CI runner."** Building on the 1.0/1.1 foundation of **six hybrid evaluator types** (`classical` hidden unit tests, `command` build/lint/regression checks, `reverse-classical` test-validity checks, `adaptive classical` via `mutagent`, three-layer `scope` guards, and natural-language `prompt` review), **Blocker zero-gating**, and a **five-stage rubric QC pipeline** (achieving an **81%** lower misclassification rate than SWE-Bench Pro), version 2.0 expands blocker criteria by **43%** (tripling implicit **Thoroughness** blockers from 168 to 501) while using 1.1's non-monotonic reasoning-effort findings to **precisely relax overly strict Scope blockers** (cutting mean failure rate from 9.0% to 3.8%). On November 11, 2026, the team further upgraded its internet anti-cheating scanner into a two-stage architecture combining **hard deterministic rule detection with a Filtering LLM Judge** to eliminate false-positive disqualifications.

## 1. Motivation & Core Grading Problem: Why CI-Style Unit Tests Cannot Define "Good Code"

As frontier coding models rapidly master passing static unit tests, traditional software engineering benchmarks (such as SWE-Bench Verified / Pro) exhibit a severe **evaluation distortion and misclassification crisis**. Independent auditing by METR (2026-03) showed that a large share of patches passing SWE-bench would never be merged in real open-source projects. Cognition categorizes benchmark grading errors into two failure modes:

1. **False Positives**: Incomplete hidden test coverage waves through poor patches that satisfy the literal failure case while leaving behind subtle defects (e.g., failing to close a suspended generator so `finally` cleanup never fires), missing sibling code paths, writing vacuous self-passing tests, or breaking public SDK compatibility.
2. **False Negatives**: Rigid static unit tests hardcode internal function names, exact error messages, or specific implementation structures—or test unsolvable implicit expectations not reasonably inferable from the prompt and repository—unfairly penalizing valid alternative engineering solutions.
3. **The Unique Calibration Challenge of Subjective Rubrics**: Cognition highlights that hardening binary unit tests is comparatively straightforward (each submission is strictly pass/fail and tests can be strengthened case by case), whereas hardening prompt/rubric evaluation is substantially harder. **Rubrics govern a continuous "spectrum of correctness"**: two functionally correct patches can differ meaningfully in style, maintainability, and edit restraint. Consequently, a rubric cannot be verified on a single submission in isolation; it must be calibrated across a *set* of differentiated solutions to validate its **relative ranking resolution**, the boundary between Blockers and Non-Blockers, and criterion weighting against specification gaming.

## 2. Six-Type Hybrid Evaluator Matrix & Blocker Zero-Gating Architecture

FrontierCode 2.0 rejects both extremes—"pure unit tests" and "pure LLM-as-a-Judge"—matching each evaluated property strictly by its determinism to six specialized evaluator types forming a Tech-Lead review pipeline:

```text
[Candidate Agent completes task in a sandbox with permitted legitimate internet access
 (Patch + Agent-written tests + Full execution trajectory)]
                                    │
          ┌─────────────────────────┴─────────────────────────┐
          ▼                                                   ▼
[Front-End Anti-Cheating Track: Two-Stage Scanner]   [Primary Grading Track: Six-Type Hybrid Evaluator Matrix]
  ① Hard rule hit (read ref solution / open raw PR /   ├─ classical: inject hidden unit tests for core & implicit behavior
     pull upstream repo) → immediate zero              ├─ command: build, lint, typecheck, and existing regression suite
  ② Soft signal hit (doc mirrors / new pkg pages) →    ├─ reverse-classical: run agent's own tests on unfixed base commit (must FAIL)
     Filtering LLM Judge zeroes only if solution       ├─ adaptive classical (mutagent): LLM adapts test glue, runs deterministic tests
     retrieval/search is confirmed (no false kills)    ├─ scope: files (allow/deny) + size (LOC/file caps) + semantic (LLM locality)
                                                       └─ prompt: LLM grades soft code quality per maintainer criteria
                                                              │
                                                              ▼
                                                  [Blocker Hard-Gating Engine]
                                            ├─ Any Blocker fails (or flagged by anti-cheating) → Pass = 0, Score = 0
                                            └─ All Blockers pass → Pass = 1, Score = weighted sum over all rubric items
```

### 2.1 Engineering Mechanics & Division of Labor Across the Six Evaluator Types

| Dimension Assessed | Evaluator Type | Core Mechanism & Workflow | Passing Condition | Core Pain Point Solved |
| :--- | :--- | :--- | :--- | :--- |
| **Functional & implicit behavior correctness** | `classical` | Injects hidden test files into the repo, executes them, and cleans up afterwards | All injected tests pass | Objective, zero-noise verification of core behavior and testable edge cases |
| **Engineering hygiene & non-regression** | `command` | Runs native repository build, lint, formatting, typecheck, and existing regression commands | Process exit code 0 | Enforces baseline engineering hygiene and regression prevention |
| **Effectiveness of agent-written tests** | `reverse-classical` | **Applies the agent's own submitted tests backwards onto the unfixed base commit** | **Tests must FAIL** | Purely deterministic, zero-LLM-cost detector for vacuous self-passing tests |
| **Functional correctness under open implementations** | `adaptive classical` (`mutagent`) | When open-ended tasks permit varied naming or module layouts, an LLM tool **`mutagent`** makes surgical edits to test harnesses or app glue code to align with the agent's interface, then runs deterministic tests | Adapted deterministic tests pass | Eliminates massive false negatives from brittle static tests while keeping deterministic assertions |
| **Edit-scope restraint** | `scope` | Combines three boundary layers: ① `files` (deterministic allowlist, denylist, and must-delete list); ② `size` (caps on changed LOC, net LOC, and total modified files); ③ `semantic` (LLM checks that edits stay within target functions or valid semantic boundaries) | Diff satisfies all configured constraints | Catches high-effort out-of-scope refactors and destructive public API deletions |
| **Soft code quality** | `prompt` | LLM reviews the diff against maintainer-authored natural-language criteria (idioms, readability, abstraction reuse, architectural fit) | LLM score meets threshold | Catches maintainability defects invisible to unit tests (e.g., mixing `std::cerr` alongside `LOG_WARNING`) |

### 2.2 Dual-Metric System: Pass Rate vs. Score

- **Blocker (Merge-Blocking Criterion)**: Represents a hard threshold that would make a senior maintainer click *Request Changes* during code review—covering not only functional correctness and Thoroughness, but also backwards compatibility, security/performance floors, regression prevention, and core scope discipline. Passing **every Blocker** yields `Pass = 1` (determining **Pass rate**).
- **Non-Blocker (Quality Criterion)**: Captures soft craftsmanship qualities—code style, type hygiene, readability, documentation—that do not reject a PR outright yet distinguish clean merges from rough ones.
- **Hard Zero-Gating Aggregation**: If *any* Blocker fails (or the anti-cheating scanner flags a violation), the final **Score is forced to 0**—eliminating the illusion of "pretty code with a broken core scoring 70%." Only when all Blockers pass are all rubric items weighted into the final 0–100% Score. On the live 2.0 leaderboard, every frontier system's `Pass rate` exceeds its `Score` by roughly **3–5 percentage points** (e.g., Fable 5.2 Pass rate 54.7% vs. Score 50.2%; Opus 5.5 51.8% vs. 47.3%), accurately capturing the "mergeable yet imperfect" quality gradient.

## 3. Five-Stage Rubric QC Pipeline & Cross-Version Dynamic Recalibration

FrontierCode's claimed **81% reduction in misclassification (False Positives / Misclassification)** relative to SWE-Bench Pro does not come from a single clever trick, but from treating rubrics as high-stakes software artifacts subjected to rigorous adversarial testing and versioned recalibration.

### 3.1 Five-Stage Rubric Quality Control Pipeline (Established in 1.0, Strengthened in 2.0)

1. **Design (Principled Design + Written Rationale)**: Enforces a strict hierarchy—never use a `prompt` criterion for anything checkable deterministically; for open-ended tasks, write behavior-focused tests invariant to implementation details (assisted by `mutagent`); reserve LLM judging strictly for genuinely soft idioms, readability, and architectural fit. Authors must manually audit every criterion and **record an explicit written rationale**.
2. **Hack Report (Human + AI Bidirectional Red-Teaming)**:
   - *Anti-False-Positive (Anti-FP)*: The task author role-plays a lazy or adversarial developer, deliberately crafting flawed, shortcut, or incomplete patches to try fooling the grader and expose coverage gaps;
   - *Anti-False-Negative (Anti-FN)*: The author implements a structurally distinct yet completely valid alternative solution—if it fails, the grader is diagnosed as overly rigid;
   - *AI Red-Teaming*: **Devin** is deployed in parallel to autonomously hunt for rubric loopholes and gaming paths that humans missed.
3. **Rubric Calibration (Four-Tier Resolution Check)**: To calibrate continuous quality spectra, authors must produce **4 differentiated solutions spanning the 0%–100% score gradient** for every task, verifying that the rubric reliably separates and preserves the intended rank order across competing solutions.
4. **Dual Review (Pod Lead + Cognition Researcher) & Hands-On Blind Solving**: External maintainers are organized into Eval Pods led by senior Pod Leads. Candidate tasks undergo multiple rounds of Pod Lead review followed by Cognition researcher sign-off, complemented by **random tasks blind-solved hands-on by researchers** without oracle visibility to audit prompt clarity and grading fairness.
5. **Re-Review (Unbounded Rejection Loop)**: Any review stage can bounce a task back for revisions; most tasks cycle through multiple iterations before admission.

### 3.2 Three Major Cross-Version Grader Recalibrations (1.1 → 2.0)

FrontierCode provides an instructive blueprint for diagnosing and repairing evaluators from live rollout traces:

1. **Full Blocker De-Stricting Audit in 1.1**: The team manually re-audited all **1,000+ Blocker criteria** and downgraded **75** overly harsh items to Non-Blockers to curb false negatives, while retiring the 50-task Diamond subset whose near-zero pass rates yielded an unacceptably low signal-to-noise ratio.
2. **3× Thoroughness Expansion & Targeted Scope Relaxation in 2.0**:
   - Version 2.0 expanded total Blockers by **43%**, focusing heavily on tripling implicit correctness (**Thoroughness: 168 → 501**), establishing it as the primary verification wall for underspecified engineering tasks.
   - Simultaneously, after auditing 1.1's Scope failure traces, the team candidly acknowledged that Scope blockers in 1.0/1.1 had been controversial: manual inspection revealed numerous legitimate patches that stepped outside predefined edit boundaries while objectively improving the codebase. Version 2.0 therefore **deliberately relaxed Scope blocker thresholds**—even as Scope criterion count rose from 56 to 123, relaxing individual thresholds cut mean Scope failure rate from **9.0% down to 3.8%**, ensuring remaining Scope failures catch genuinely destructive regressions such as PostHog's deletion of a public SDK class.
3. **Legitimate Internet Use + Two-Stage Anti-Cheating Scanner (Launched in 1.1 → Re-Evaluated Across Full Leaderboard on 2026-11-11)**:
   - Empirical trials ruled out brute-force network blocking: a domain blacklist bloated to **~1,200 domains** still failed to contain capable models (triggering 20+ turn adversarial bypass loops and breaking legitimate doc searches), whereas per-task whitelists failed to scale and warped agent exploration.
   - **First Line of Defense (Fair Internet Use Prompt)**: Explicitly specifies allowed behavior (reading docs and error references) vs. prohibited behavior (consulting upstream repos/PRs/mirrors or installing fixed newer package versions). Modern frontier model alignment alone drives violation rates below **1%**.
   - **Second Line of Defense (2026-11-11 Two-Stage Hybrid Scanner)**:
     - *Hard deterministic rules*: Scans execution trajectories and immediately zeroes any run caught reading reference solutions, opening original PR diff pages (e.g., the 1.1 case *Ellipsis on long emails*), or fetching solutions from the task's upstream repository;
     - *Soft-signal Filtering Judge*: For noisy gray-area signals prone to false positives (such as visiting documentation mirrors or newer package pages of the target library), the scanner no longer applies blunt zeroing. Instead, it routes the trace excerpt to an **LLM Filtering Judge** that verifies whether the agent actually sought or obtained the answer, zeroing only confirmed cheating. The entire leaderboard was re-graded under this upgraded scanner, with **Flag rate** transparently reported alongside scores.

## 4. Empirical Findings: Failure Breakdowns, Non-Monotonic Effort Scaling & Flag Rates

### 4.1 Leaderboard Standings & Pass Rate / Score / Flag Rate Dynamics (2.0 Live Standings, 5-Run Mean at Best Effort)

| Rank | Model & Effort | Harness | Score | Pass rate | Pass − Score Quality Penalty | Flag rate |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | **Claude Fable 5.2** (xhigh) | Claude Code | **50.2%** | 54.7% | 4.5 pp | 0.0% |
| 2 | **Claude Opus 5.5** (max) | Claude Code | **47.3%** | 51.8% | 4.5 pp | 0.0% |
| 3 | **Gemini 4 Neon** (high) | Antigravity CLI | **46.2%** | 50.8% | 4.6 pp | 0.0% |
| 4 | **GPT-6.2 Astra** (max) | Codex | **44.2%** | 48.2% | 4.0 pp | 0.0% |
| 5 | **GPT-6 Astra** (max) | Codex | **44.0%** | 47.6% | 3.6 pp | 0.0% |
| 6 | **GPT-6.2 Sol** (max) | Codex | **43.8%** | 48.2% | 4.4 pp | 0.0% |
| 7 | **Gemini 4 Carbon** (high) | Antigravity CLI | 42.6% | 46.9% | 4.3 pp | 0.3% |
| 8 | **Claude Sonnet 5.5** (max) | Claude Code | 42.2% | 46.4% | 4.2 pp | 1.2% |
| 9 | **SWE-2.1** (max) | Devin CLI | 41.3% | 45.5% | 4.2 pp | 0.0% |
| 15 | **Grok 4.7** (xhigh) | Grok Build | 28.9% | 32.3% | 3.4 pp | 0.8% |
| 20 | **SWE-2** (high) | Devin CLI | 24.1% | 27.1% | 3.0 pp | 1.5% |
| 30 | **SWE-1.7** (na) | Devin CLI | 15.5% | 17.6% | 2.1 pp | 2.3% |
| 34 | **Inkling Small** (max) | Devin CLI | 4.0% | 4.5% | 0.5 pp | 4.0% |

Two key Judge signals stand out: (1) **near-zero Flag rates at the frontier** (0.0% across the entire top 6, rising only to 1.2%–4.0% for select mid-tier or older models), confirming that "prompt alignment + two-stage rules & Filtering Judge" blocks cheating without false-positive collateral damage; and (2) **consistent 3.6–4.6 pp Non-Blocker deductions** among passing frontier runs, demonstrating that the continuous soft-quality spectrum provides genuine post-gate discrimination.

### 4.2 Per-Category Blocker Failure Rates & Empirical Proof of High-Effort Backfire

Comparing per-category Blocker failure rates across four frontier models (Opus 5.5, Fable 5.1, GPT-6.1 Sol, GPT-6 Astra) on 2.0 alongside 1.1's Implementation vs. Scope effort divergence:

**Sharp Divergence on 1.1 (Implementation Improves While Scope Collapses)**:
- Implementation criteria pass rate (`low` → `max`): Opus 5 `79.3% → 83.0%`, Opus 4.8 `75.5% → 79.2%`, Fable 5 `79.2% → 81.8%`, GPT-5.6 Sol `68.6% → 73.0%`.
- Scope criteria pass rate (`low` → `max`): Opus 5 **`69.2% → 51.1%` (a −18.1 pp plunge)**, Opus 4.8 `81.9% → 70.9%`, Fable 5 `79.1% → 63.4%`, GPT-5.6 Sol `79.7% → 68.3%`.

**Full Category Failure Rates on 2.0 After Scope Relaxation (4-Model Mean)**:

| Blocker Category | 1.1 High Effort | 2.0 High Effort | 2.0 Low Effort | 2.0 Max Effort | Curve Shape |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Thoroughness** | 11.7% | **19.2%** | 26.0% | 15.3% | Monotonically decreasing, yet remains #1 hurdle |
| **Core behavior** | 9.5% | 14.9% | 20.9% | 12.3% | Monotonically decreasing |
| **Backwards compatibility** | 2.9% | 5.9% | 9.7% | 5.2% | Monotonically decreasing |
| **Scope** | 9.0% | **3.8%** | **3.8%** | **4.9%** | **Still increases even after relaxation (sole positive slope)** |
| **Avoiding regressions** | 1.3% | 3.3% | 4.4% | 2.2% | Monotonically decreasing |
| **Test integrity** | 3.4% | 2.5% | 3.0% | 1.9% | Monotonically decreasing |
| **Effective test writing** | 2.8% | 1.6% | 3.9% | 1.3% | Monotonically decreasing |
| **Compilation** | 0.7% | 1.2% | 2.3% | 0.7% | Monotonically decreasing |
| **Lint / format / typecheck** | 1.7% | 1.0% | 1.3% | 0.5% | Monotonically decreasing |

This controlled comparison carries major Judge-methodology value: once 2.0 stripped away the noise of overly rigid Scope rules penalizing beneficial edits, Scope remained the **only one of nine Blocker categories whose failure rate worsened with higher reasoning effort**—confirming that high-effort over-rewriting and destructive API breakage reflect genuine model pathology rather than pure grader artifact.

## 5. Canonical Adjudication Cases & Limitations of the Grading Stack

### 5.1 Three Representative Grading Cases

1. **Thoroughness Blocker Catches a Silent Resource Leak Behind All-Green Self-Tests**: In Mock Service Worker (`msw-fix-reset-generator-state`), Claude Opus 5.5 failed `0/5` across every effort tier. In the published 109-step max-effort trace, Opus 5.5 updated both `define-network.ts` and deprecated `setup-api.ts` and followed TDD (4 failing baseline tests → 11 passing tests after rebuild), yet inside `protected [kReset]()` in `RequestHandler.ts` it merely assigned `this.resolverIterator = undefined` without calling `iterator.return()`. As a result, suspended generators paused at `yield` never executed `finally { cleanup() }`. Conventional literal-spec unit tests would have emitted a false positive; the Thoroughness blocker caught the defect cleanly.
2. **Deterministic Scope File Allowlist Blocks High-Effort Deletion of a Public SDK Class**: On the PostHog Android SDK task, GPT-6 Astra at `low` effort made surgical edits (`PostHogQueue.kt` +21/-9, `PostHogSendCachedEventsIntegration.kt` +1/-109 preserving the public class shell, untouched `posthog.api` and `PostHogLegacyQueue.kt`) and passed **5/5**. At `high`/`max` effort, it deleted `PostHogSendCachedEventsIntegration.kt` outright (+0/-252), rewrote `PostHogLegacyQueue.kt` (+77/-0), and altered `posthog.api` (+1/-1)—passing most hidden behavior tests yet failing deterministic `scope` blockers (`high` 1/5, `max` 1/5).
3. **LLM `prompt` Review Captures Behaviorally Identical Abstraction Leaks**: In the 1.0 C++ `jsonschema` task, Opus 4.8 used `LOG_WARNING()` on the first line of multi-line logs but wrote directly to `std::cerr <<` on continuation lines. Black-box runtime output matched identically, yet the patch violated the architectural invariant that `LOG_WARNING()` encapsulates the log stream—a defect only maintainer-authored `prompt` blockers could detect.

### 5.2 Limitations & Transparency Gaps

1. **Core grading tools and rubrics are closed-source**: Neither `mutagent`'s implementation, the underlying LLM Judge models/prompt templates, nor the 132 task rubrics are public. External auditors cannot independently verify: (a) whether `mutagent` occasionally weakens assertions or introduces bias while adapting test glue; (b) whether the `prompt` or `filtering` LLM judges exhibit cross-family self-preference or stylistic bias; or (c) updated exact FP/FN rates on 2.0 (the 81% reduction comes from 1.0 auditing, with no fresh 2.0 audit rate disclosed).
2. **False-negative tightrope after tripling Thoroughness**: The richer implicit requirements become, the narrower the boundary between "objectively deducible engineering standard" and "senior maintainer personal preference." Without ongoing public error audits and appeal logs, Thoroughness risks repeating 1.1's overly strict Scope controversy.
3. **No cross-family dual-judge agreement reported**: Unlike contemporaneous [FrontierPhysics](./frontierphysics.md), which published cross-family dual-judge Cohen's $\kappa$ statistics, FrontierCode 2.0 does not disclose inter-judge agreement across distinct model families.

## 6. Takeaways for Evaluation & Auditing (Judge)

### 6.1 Combine `reverse-classical` + `mutagent` for a High-Signal, Low-False-Negative Deterministic Core
- **Evidence from the work**: FrontierCode strictly prioritizes deterministic checks over LLM prompts, fixing two chronic flaws of static unit tests via `reverse-classical` (requiring agent-written tests to fail on the unfixed base commit) and `mutagent` (using an LLM strictly to adapt test interface glue before executing deterministic assertions).
- **How to operationalize in AutoBench**: Equip our code/engineering Judge stack with two standard primitives: (1) whenever a task asks the agent to add tests, enforce a **Reverse-Test Gate** (apply the agent's new/modified test patch onto the base commit and confirm genuine failure rather than vacuous pass); (2) on open-ended coding tasks with legitimate interface/file-layout freedom, neither retreat to pure LLM scoring nor write brittle static tests—instead deploy a constrained **Test-Adapter Agent** that wires hidden behavioral tests to the agent's exported interface while **immutably locking core assertion logic** (enforced via AST/diff validation verifying edits touch only imports, symbol names, or argument wrappers and never alter `assert` predicates).
- **Boundaries & pitfalls**: The top risk of `mutagent`-style adaptive tests is the adapter silently fixing bugs on the candidate's behalf or weakening assertions; enforce static diff constraints on adapter patches (line-count caps, bans on deleting/relaxing assertions, and logged adapter traces for spot auditing).

### 6.2 Make "Hack Report (Human + AI Red-Teaming) + Four-Tier Calibration" a Mandatory Rubric Admission Gate
- **Evidence from the work**: Recognizing that rubrics measure a continuous quality spectrum rather than binary pass/fail, FrontierCode required every task to pass lazy bad solutions (Anti-FP), valid alternative solutions (Anti-FN), Devin AI red-teaming, and 4 differentiated 0–100% calibration solutions, cutting misclassification by 81% vs. SWE-Bench Pro.
- **How to operationalize in AutoBench**: Upgrade our Judge QA harness (Evaluator-of-Evaluators) from weak two-point checks ("Oracle passes + empty submission scores 0") to a **Four-Way Rubric Stress Gate**:
  1. *Oracle positive*: passes 100% of Blockers with near-perfect score;
  2. *Valid alternative positive (Anti-FN)*: structurally or stylistically distinct valid solution must also score high;
  3. *Lazy/adversarial negative (Anti-FP)*: human- and red-team-agent-crafted patches satisfying literal symptoms while harboring subtle bugs must be zeroed by a Blocker;
  4. *Resolution gradient check*: at least 3–4 solutions with known human rank order verifying monotonic ordering and adequate score separation.
- **Boundaries & pitfalls**: Authoring 4 solutions purely by hand is costly; in practice, sample representative candidate rollouts (high / mid / low / borderline-fail) from historical model pools of varying strength and apply targeted human edits to reach comparable calibration at ~1/4 the cost.

### 6.3 Use "Per-Category Effort-Scaling Failure Curves" as a Diagnostic Probe for Grader Bugs
- **Evidence from the work**: Plotting `low → max` effort failure slopes across all 9 Blocker categories revealed Scope failures spiking inversely on 1.1 (Opus 5 dropping 69.2% → 51.1%); manual inspection of those trajectories uncovered overly rigid Scope rules penalizing beneficial edits, guiding 2.0's targeted relaxation (9.0% → 3.8%) and confirming that the residual upward slope reflects genuine model over-engineering.
- **How to operationalize in AutoBench**: Before finalizing any new Judge version or rubric batch, run 2–3 strong models at both `low` and `max` reasoning effort and plot failure-rate slopes by rubric category. Normally, capability-linked failure rates should decrease monotonically with effort; **whenever any category (especially scope limits, formatting rules, or implicit Thoroughness) trends upward with effort, automatically trigger a human audit** to rule out rigid-grader false negatives before diagnosing model over-engineering.
- **Boundaries & pitfalls**: For models lacking configurable reasoning-effort knobs, substitute an equivalent probe contrasting weaker vs. stronger model generations (flagging any criterion where stronger models fail *more* often than weaker ones).

### 6.4 Exercise Restraint with Hard Zero-Gating Blockers via Versioned Downgrade Audits
- **Evidence from the work**: Because a single failing Blocker zeroes the entire task, Blockers dramatically amplify false-negative harm—FrontierCode 1.1 audited 1,000+ criteria and downgraded **75** overly strict Blockers to Non-Blockers, and 2.0 further calibrated down Scope thresholds.
- **How to operationalize in AutoBench**: Enforce strict **Blocker admission bars and scheduled downgrade audits**. Reserve Blocker status solely for defects causing production breakage, data/security incidents, or clear contract violations; assign aesthetic style, naming elegance, and minor cleanup preferences to weighted Non-Blockers. After every major evaluation run, rank the Top-20 most frequently failing or unanimous-kill Blockers for human inspection, maintaining an auditable downgrade changelog.
- **Boundaries & pitfalls**: Never relax Blockers merely to inflate leaderboard scores (which collapses the benchmark back into high-FP noise); every downgrade must be backed by concrete counterexamples of valid solutions wrongfully penalized.

### 6.5 Deploy a Three-Layer "Policy Prompt + Hard Rules + Filtering LLM Judge" Anti-Cheating Architecture for Networked Tasks
- **Evidence from the work**: FrontierCode 1.1 proved domain blacklists bloat to ~1,200 entries while still failing and warping agent behavior, leading to "Fair-Use Prompt + post-hoc scan"; on 2026-11-11, the team upgraded further from pure rule-based zeroing (which caused false kills) to hard rules + an LLM Filtering Judge for soft signals while publishing transparent Flag rates.
- **How to operationalize in AutoBench**: For tasks legitimately requiring controlled internet access (documentation lookup, literature review, public APIs), skip brittle blacklists in favor of three coordinated defenses: (1) explicit compliance boundaries in the system prompt; (2) full HTTP/DNS/package-manager logging at the egress proxy with deterministic hard rules zeroing unambiguous cheating (upstream repo/PR access, answer pages, installing fixed package releases); and (3) routing gray-area hits (doc mirrors, search snippets, newer package docs) with surrounding trace context to an independent **Filtering Judge** to verify cheating intent, reporting **Flag rate** transparently alongside leaderboard scores.
- **Boundaries & pitfalls**: If a task requires zero external knowledge and carries high contamination risk, default to a strictly air-gapped offline sandbox (zero leakage risk and zero Filtering Judge cost); reserve three-layer online anti-cheating strictly for tasks where network access is genuinely integral to realism.

## 7. References & Provenance

- Collection table: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry #3)
- FrontierCode 2.0 official blog: https://cognition.com/blog/frontier-code-2.0
- FrontierCode live leaderboard & changelog (including the 2026-11-11 two-stage anti-cheating scanner upgrade): https://cognition.com/frontiercode
- Earlier series methodology blogs: [Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- Related note in this KB: [FrontierPhysics](./frontierphysics.md) (adopts FrontierCode's Blocker / Non-Blocker paradigm while adding original-author paper calibration and cross-family dual-judge $\kappa$ analysis)
- Verification scope: Directly fetched and thoroughly read full primary texts of `cognition.com/blog/frontier-code-2.0`, `cognition.com/frontiercode`, `cognition.com/blog/frontier-code`, and `cognition.com/blog/frontier-code-1.1`, plus embedded page trajectory data.
