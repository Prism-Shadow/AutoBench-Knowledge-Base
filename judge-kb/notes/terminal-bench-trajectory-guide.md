---
title: "Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks"
short_name: "Terminal-Bench Trajectory Guide (JamesZhu1102)"
year: 2026
authors: "James Zhu (@JamesZhu1102, Founder of Benchmarks' Last Exam / ex-Kimi)"
tags:
  - Solvability & Grader Self-Checks
  - Task Authenticity & Anti-Leakage
  - Deterministic Verification
category: 19-auto-benchmark
one_liner: "Details four QA gates and two-sided verifier stress-testing (oracle mutation + blind solving) for trajectory-mined tasks (X post restricted)."
links:
  social: https://x.com/JamesZhu1102/status/2126350662892138733
---

# Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks

**English** | [中文](./terminal-bench-trajectory-guide.zh.md)

> **Executive Summary**: **[Restricted Access | Secondary Cross-Verification + Primary Comparison]** From an evaluation-QA and grader-auditing (**Judge**) perspective, this note dissects the terminal-benchmark engineering guide published on November 27, 2026 by James Zhu (`@JamesZhu1102`, ex-Kimi engineer and founder of [`Benchmarks' Last Exam`](./benchmarks-last-exam.md))—verified via X's official oEmbed API with the tweet lead *"In the simplest, most direct words, here is how to turn your agent usage trajectories into a Terminal-Bench-grade benchmark task"* (original Chinese: *"用最简单最不绕弯子的话告诉你，如何从你的agent使用轨迹中造出一道terminal-bench级别的benchmark题目。"*), pointing to X Article `2126349045027463168`. Across the "Find → Cut → Setup → Run" workflow for distilling `Terminal-Bench`-grade tasks from local coding-agent failure `.jsonl` sessions, the guide establishes four interlocking verification gates: (1) **Genuine capability-Gap attribution auditing**; (2) **Timeline consistency and Anti-Hindsight Leak auditing**; (3) **Clean-Session replay and reverse defect auditing on 0% pass rates**; and (4) **"Testing the grader itself" via two-sided adversarial stress-testing (deliberately breaking the reference solution to block false positives + independent blind solving to block overfitted false negatives)**. Because the original X Article sits behind X's login wall, this note enforces strict evidence boundaries—separating primary metadata, multi-source corroborated Chinese coverage, and first-party quantitative evidence from *SessionFarmer* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440)), [`EnvAudit`](./envaudit.md), and [`Benchmarks' Last Exam`](./benchmarks-last-exam.md), without fabricating any unverified numbers from the X post.

## 1. Evidence Boundaries and Core Evaluation Stance: Why Verifier Credibility and Genuine Gap Attribution Make or Break Leaderboards

### 1.1 Evidence Tier Classification and Verification Boundaries

| Evidence Layer | Verification Channel & Confirmed Scope | Verification Status | Attribution Red Line |
| :--- | :--- | :---: | :--- |
| **Primary Post Metadata** | X official `publish.x.com/oembed` + HTTP 301 redirect probe on `t.co/qGk45BsMSv` | **Verified** | Confirms author James Zhu (`@JamesZhu1102`), publication date 2026-11-27, full tweet lead, and target X Article `2126349045027463168` |
| **Multi-Source Public Chinese Technical Coverage** | Pushback against blind scaling, local log paths (`~/.claude/projects/`, `~/.codex/sessions/`, `.pi/agent/sessions/`), evaluation distortion risks across Find→Cut→Setup→Run, Anti-Hindsight rules, Clean-Session replay requirements, two-sided verifier stress-testing ("break reference solution + blind solver"), and two canonical cases (**Raman spectroscopy wavelength vs. wavenumber** and **CSV customer ID leading zeros `00123`**) | **Cross-Corroborated** | Explicitly labeled as cross-verified secondary synthesis, never passed off as direct reading of the X Article body |
| **Restricted Original Post Gaps** | Full text of X Article `2126349045027463168`, auditing prompts, mutation-testing scripts, and personal task-pool metrics | **Unavailable (Login Wall)** | **Left blank; zero speculation or fabrication** |
| **Cross-Work First-Party Empirical Corroboration** | Same author team's [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) (`arXiv:2611.27622`), [`EnvAudit`](./envaudit.md) (`arXiv:2606.16062`), and independent contemporaneous paper *SessionFarmer* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440)) | **Full arXiv Text Verified** | Used to quantitatively corroborate the efficacy and trade-offs of matching mechanisms, **strictly attributed to each paper** |

### 1.2 Four Systemic Evaluation Distortions Hidden Inside Find–Cut–Setup–Run

Rejecting volume-driven generic leaderboards disconnected from frontline pain points, the guide underscores a foundational reality of deterministic terminal and coding benchmarks: **flawed task provenance and untested verifiers distort leaderboard scores in both directions**. This mirrors the empirical audit conducted by James Zhu's team in [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) across 749 tasks from 8 frontier suites: out of 336 confirmed benchmark defects, **71.7% (241 tasks) falsely reject valid solutions (False Negatives, FN)**, while **28.3% (95 tasks) falsely accept cheating or broken solutions (False Positives, FP)**.

Specifically, every stage of converting wild multi-turn coding-agent rework logs into a benchmark task harbors a matching evaluation distortion:

1. **Screening distortion**: Misclassifying "the user initially forgot to state a requirement" or "transient external API failure" as a model capability deficit—making the task invalid at inception;
2. **Slicing & sandbox-building distortion**: Slicing too wide leaks post-hoc human coaching back into the prompt (**spoiler inflation**), whereas slicing too narrow or over-aggressive sanitization deletes prerequisite files or breaks the trigger path (**underspecified false rejection**);
3. **Replay calibration distortion**: Trusting failures observed inside long messy conversations without re-running inside a history-free clean container conflates long-context noise or random sampling variance with stable task difficulty;
4. **Verifier-authoring distortion**: Checking only that the reference oracle passes leaves both weak assertions (FP leniency) and rigid implementation coupling (FN over-rejection) undetected.

## 2. Four-Gate Progressive QA Protocol for Trajectory-Derived Tasks

To neutralize all four distortions, the guide establishes an interlocking four-gate auditing pipeline on the evaluation-intake side:

```text
[Candidate Trajectory Task Package (raw .jsonl + sliced workspace + Docker + prompt + verifier)]
        |
        v
[Gate 1: Genuine Failure-Attribution Audit]
  - Verify pre-error context & workspace at t-1 held all objective clues (drop missing-spec/infra faults)
  - Confirm explicit user rework instructions + qualitative leap post-fix (objective higher bar exists)
        |  PASS
        v
[Gate 2: Timeline Consistency & Anti-Hindsight Two-Sided Audit]
  - Anti-Spoiler (Anti-Hindsight Leak): block post-hoc human coaching or private answers entering prompt
  - Anti-Truncation: confirm history stripping & sanitization preserved prerequisites, pinned deps & trigger
        |  PASS
        v
[Gate 3: Clean-Session Replay & Reverse Difficulty Check]
  - Re-run original failing model + multiple frontier models/harnesses in fresh zero-history container
  - Original bug vanishes -> audit missing deps / prompt spoiler / randomness / model already improved
  - 0% across all models  -> suspect task defect FIRST (underspec, sanitization damage, or broken test)
        |  PASS
        v
[Gate 4: "Testing the Grader Itself" — Two-Sided Adversarial Stress-Test]
  +-------------------------------------+--------------------------------------+
  | Reverse Test A: Oracle Mutation     | Forward Test B: Independent Blind    |
  | -> Deliberately break one core req  | -> Independent agent with zero view  |
  |    in the reference solution        |    of oracle/tests solves from prompt|
  | -> Verifier MUST return FAIL        | -> Valid alt code: Verifier MUST PASS|
  | -> Seals FP leniency / weak checks  | -> Seals FN coupling / library lock  |
  +-------------------------------------+--------------------------------------+
        |  BOTH SIDES PASS
        v
[Certified for Intake: High-Trust, Reproducible Terminal-Bench-Grade Task]
```

### 2.1 Gate 1 — Genuine Failure-Attribution Audit: Catching Silent Violations of Domain Invariants

- **Pre-error sufficiency traceback**: Auditors (human or auxiliary audit agents) must trace back every file, error message, and user instruction visible in the raw `.jsonl` transcript **prior to the mistake**, confirming all required conditions were already present. Any case where a crucial constraint was introduced verbally by the user only during later correction turns fails attribution.
- **Spotting silent failures (cross-corroborated case: Raman spectroscopy "wavelength vs. wavenumber")**: Many of the highest-value capability gaps never throw a crash or traceback—instead, **the script exits with code 0 and the model even claims to have run a sanity check, yet outputs physically or economically absurd results** (e.g., plugging nanometer wavelengths into a Raman fitting equation expecting wavenumbers, yielding negative amplitudes and wildly broadened peaks). Gate 1 trains evaluators to catch silent domain-invariant breaches rather than scanning only for red stack traces.

### 2.2 Gate 2 — Timeline Consistency and Anti-Hindsight Leak Audit

Align the reconstructed public prompt and initial Docker workspace side-by-side against the raw `.jsonl` session for **bidirectional boundary interception**:

- **Blocking spoilers (Over-Hinting / Hindsight Leak)**: During post-mortem authoring, humans readily slip hindsight coaching—such as *"remember on turn 20 I reminded it to convert units"* or *"load customer IDs as strings"*—into the prompt, degrading a test of autonomous sanity-checking into trivial instruction-following. Auditing must map every prompt clause back to the pre-$t_{\text{err}}$ timeline and strip all hindsight leaks.
- **Blocking truncation & sanitization drift (Under-Specification & Sanitization Drift)**: Pruning prior literature searches/chatter or scrubbing credentials and proprietary business tables can inadvertently remove readme specs, column unit headers, or lockfiles that existed before the error. Objective clue completeness must always be re-verified after sanitization.

### 2.3 Gate 3 — Clean-Session Replay and Reverse Defect Audit on 0% Pass Rates

- **Cutting long-context pollution**: Failures inside lengthy real sessions often stem from context clutter or attention drift accumulated over dozens of earlier turns rather than genuine inability to solve the sub-task. Re-running the original failing model alongside multiple frontier models and harnesses in a **fresh, zero-history isolated container** resolves this ambiguity:
  - If the original bug disappears completely in a clean session → inspect for missing environment packages, sampling variance, unintended prompt spoilers, or genuine model upgrades;
  - If every frontier model scores 0% → **trigger a reverse defect audit of the prompt, workspace, and grader** to check whether narrow slicing, broken sanitization, or overfitted tests created an unsolvable broken task—never rubber-stamping defective items as "ultra-hard capstone problems."

### 2.4 Gate 4 — "Testing the Grader Itself": Two-Sided Adversarial Stress-Testing

This represents the guide's sharpest operational rule for Judge engineering. Conventional pre-release checks run only a one-sided test—*"the reference oracle passes the test suite, ship it."* The guide insists that deterministic verifiers themselves must pass **both** adversarial exams:

| Stress-Test Direction | Core Verification Operation | Verifier Defect Class Blocked | Canonical Example (Cross-Corroborated: CSV Leading Zeros `00123`) |
| :--- | :--- | :--- | :--- |
| **Anti-FP Stress-Test (Mutation / Break Reference Solution)** | Take the verified reference patch and **deliberately break one core requirement or business edge case**, re-run the verifier, and require it to **return FAIL** | Blocks **False Acceptance (FP)** caused by weak assertions, existence/row-count-only checks, missing domain invariants, or hollow tests | Mutate the oracle so exported customer IDs cast `00123` to integer `123`, stripping leading zeros; a sloppy verifier checking only file existence, headers, and row count falsely returns PASS—and is caught immediately by mutation testing |
| **Anti-FN Stress-Test (Alternative Solution / Independent Blind Solver)** | Have an independent agent (or engineer) **with zero access to the reference solution or hidden tests** write an alternative valid implementation purely from the public prompt, and require the verifier to **return PASS** | Blocks **False Rejection (FN)** caused by hard-coding private helper names, specific third-party libraries, fixed internal file paths, or exact stdout phrasing | If the blind solver uses Python's standard `csv` module or a different serialization path that cleanly preserves `00123`, an overfitted test asserting calls to the oracle's specific pandas API or internal helper fails—exposing implementation coupling immediately |

## 3. Cross-Work Primary Quantitative Corroboration: SessionFarmer, EnvAudit, and Benchmarks' Last Exam

> **Strict Attribution Distinction**: All quantitative figures in this section are verified directly from three independent published arXiv papers to corroborate the necessity and trade-offs of the four gates above—**none of these numbers come from James Zhu's X post itself**.

| Primary Public Paper | Direct Alignment with the Guide's Gates | Verified Key Quantitative Findings |
| :--- | :--- | :--- |
| **SessionFarmer**<br>([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440), ShanghaiTech / ByteDance, 2026-11) | Automates wild coding-session mining + requirement-breaking mutants + blind-solver closed-loop refinement (`CropChat` 242 tasks / `CropEnterprise` audit) | (1) Closed-loop two-sided refinement slashed FNR by **34.0 pp** (`terra`) and **32.0 pp** (`gpt-5.5`), yet exposed a crucial trade-off—**relaxing over-strict checks raised conditional FPR by 16.2 / 17.5 pp**, while still lifting net balanced accuracy by **+8.9 / +7.2 pp**;<br>(2) 56 double-blind reviews by original repo developers approved **94.6%** of reconstructed boundaries and **96.4%** of session attributions;<br>(3) Across 12 Model–Harness configs, swapping harnesses for the same model shifted Pass@1 by up to **8.4 pp** |
| **[`EnvAudit`](./envaudit.md)**<br>([`arXiv:2606.16062`](https://arxiv.org/abs/2606.16062), Harvard, 2026-06) | Quantifies real leaderboard inflation from weak verifiers and proves why Docker execution gating + zero-LLM mutation testing (`--mutate`) cannot be replaced by LLM code review | (1) Random-effects meta-analysis across 134 frontier models controlling for human difficulty tiers proves hackable weak-verifier tasks inflate Pass@1 by **+14.14 pp** ($p < 10^{-6}, I^2 = 0\%$);<br>(2) **Relying on an LLM judge alone to review LLM-generated augmented tests misses 61.9% (65/105) of broken tests that fail directly on the gold patch**—proving two-sided tests must execute inside real containers, never via static LLM inspection |
| **[`Benchmarks' Last Exam`](./benchmarks-last-exam.md)**<br>([`arXiv:2611.27622`](https://arxiv.org/abs/2611.27622), **same author team** James Zhu & Zekki Cat, 2026-11) | Formalizes independent blind solving to clear `C1/C2`, paired adversarial negatives to clear `C3`, and quantifies container isolation against `C4` | (1) Auditing 749 tasks across 8 benchmarks shows **71.7% (241/336)** of confirmed defects falsely reject valid solutions (FN) vs. 28.3% FP; `C1+C2` account for **67.9%** of all defects;<br>(2) Shared terminal containers (TB 4.0 / TB-Science) suffer **14.7%** confirmed `C4` bypasses, whereas extracting `git diff` into a fresh offline verifier container (DeepSWE v1.1) slashes `C4` to **2.7% (5.5× reduction)** |

## 4. Verification Boundaries, Blind Spots, and Methodological Limitations

1. **The "FN ↔ FP Seesaw Effect" during two-sided refinement**: *SessionFarmer*'s empirical numbers expose an easily overlooked trap—when a blind solver uncovers false rejections and triggers relaxing rigid assertions, FNR drops by 32–34 pp, yet **conditional FPR rebounds by 16.2–17.5 pp**. Consequently, oracle mutation and blind solving must never run as a one-pass patch; they require **alternating regression convergence** (every relaxation to prevent FN must re-run all requirement-breaking mutants to confirm no FP loophole reopened).
2. **Subjectivity in timeline slicing and sanitization side effects**: Multi-tasking developer sessions create gray zones around what was "objectively visible before $t_{\text{err}}$," and privacy sanitization can silently alter failure mechanics; skipping post-sanitization Clean-Session replay risks admitting unreproducible dead tasks.
3. **Single-oracle and same-family blind-solver collusion**: If the blind-solving agent belongs to the same model family as the task/oracle author, shared coding habits (e.g., identical library choices and file structures) can mask implementation overfitting.
4. **Modality scope and missing original details**: The four gates target terminal tasks in coding, systems ops, and scientific computing with deterministic filesystem/CLI verification; open-ended writing, strategy memos, or aesthetic deliverables lacking deterministic unit tests require [`EvalOpt`](./evalopt.md) (disagreement-driven evolving judges) or [`Soft-SVeRL`](./soft-sverl.md) (checklist soft rewards). Because the original X Article is login-walled, the author's exact mutation catalog and helper scripts remain unverified.

## 5. Takeaways for Evaluation & Auditing (Judge)

Combining the guide's QA discipline with primary empirical evidence from *SessionFarmer*, `EnvAudit`, and `Benchmarks' Last Exam` translates directly into five core auditing standards for our Judge stack:

### 5.1 Upgrade "Oracle Mutation (Anti-FP) ↔ Independent Blind Solving (Anti-FN)" into an Alternating-Convergence CI Gate

- **Empirical anchor**: The guide mandates "testing the grader itself"; *SessionFarmer* proves one-sided assertion relaxation drops FNR (−32 to −34 pp) while causing conditional FPR to rebound (+16.2 to +17.5 pp); [`EnvAudit`](./envaudit.md) proves static LLM code review misses 61.9% of broken tests that fail on the gold patch itself.
- **Concrete implementation**: Require every deterministic code/terminal verifier entering our benchmark pool to pass a **four-step alternating-convergence CI pipeline inside real isolated Docker containers**, prohibiting LLM-only static sign-off:
  1. **Dual Oracle Pass**: Run the reference solution twice inside an offline container, requiring 100% PASS on both runs (eliminating flaky randomness/clock bugs);
  2. **Requirement-Breaking Mutation Gate**: Construct 2–4 targeted broken variants violating core constraints (e.g., stripping CSV leading zeros, flipping debit/credit sign, wrong physical unit, empty/NaN/all-zero/truncated outputs; augmentable with `envaudit --mutate`), requiring **100% FAIL**;
  3. **Cross-Family Independent Blind-Solver Gate**: Run a blind-solving agent from a **different model family** than the task author (seeing only the public prompt and initial workspace—zero access to oracle or tests), confirm semantic correctness independently, and require **PASS**; any assertion rejecting a valid alternative must be decoupled or promoted explicitly into the public prompt;
  4. **Post-Edit Regression Re-Run of Steps 1 & 2**: After any test relaxation, re-run the oracle and every mutation variant to verify 100% mutant FAIL still holds—locking down the FN ↔ FP rebound.
- **Applicability & pitfalls**: On frontier-difficulty tasks, a single blind-solver attempt may fail outright and never exercise the verifier; allow domain experts to author an alternative solution purely from the public prompt, or sample multiple candidate solutions across models and vet one valid alternative to test for verifier overfitting.

### 5.2 Enforce a Dedicated "Timeline & Anti-Hindsight Audit Checklist" for Trajectory-Mined Benchmarks

- **Empirical anchor**: Gates 1 and 2 target the two stealthiest corruptions in session-derived benchmarks—missing pre-error specifications (pseudo-failures) and post-hoc human coaching leaking into prompts (spoilers).
- **Concrete implementation**: Whenever a submitted benchmark claims provenance from real interaction trajectories or session mining, require a sanitized timeline index and audit two items systematically:
  1. **Constraint-Provenance Traceability**: Every format constraint, unit spec, tolerance threshold, and requirement in the prompt must cite its original turn or workspace file at **$t < t_{\text{err}}$**; any troubleshooting hint that first appeared in human rework turns ($t > t_{\text{err}}$) is flagged and blocked;
  2. **Sanitization Diff Audit**: Diff workspace structure and data schemas before vs. after sanitization to confirm synthetic replacements preserve the exact fault triggers (leading-zero strings, nanometer headers, boundary nulls) and were re-verified via Clean-Session replay.
- **Applicability & pitfalls**: Where a real session organically evolved a richer specification across turns (as in *SessionFarmer*'s enterprise tasks), classify the task transparently as a **"full-Episode synthesized spec task"** rather than a "single-point historical failure reproduction"—permitting explicit multi-turn requirements in the prompt while still forbidding solution or debugging spoilers.

### 5.3 Deploy Automated Reverse-Anomaly Triggers: "Suspect the Task on 0% Pass; Suspect the Environment When Original Bugs Vanish"

- **Empirical anchor**: Gate 3 mandates auditing prompt and environment defects whenever all models score 0%; [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) finds 71.7% of benchmark defects cause false rejections, and repairing broken SciCode tests jumped top scores from 66.9% to 92.2%.
- **Concrete implementation**: Wire two automated anomaly alerts directly into our evaluation platform and QA dashboard:
  - **0% Pass-Rate Mandatory Suspect Queue**: Any new task scoring 0% across multi-model frontier baselines automatically enters `SUSPECT_DEFECT` hold, forcing checks for missing sliced files, hidden grading rules omitted from the prompt (`C2`), hidden test symbol collisions (`C5`), or broken sanitization—unlocked only after independent sign-off confirming oracle execution and prompt consistency;
  - **Vanished-Bug Diagnostic Queue**: Any trajectory task where the original model failed in production yet passes effortlessly in Clean Session automatically compares original context length against the rewritten prompt to catch hindsight spoilers or dependency drift before diluted non-tasks enter the suite.
- **Applicability & pitfalls**: Genuine frontier tasks can legitimately sit at 0% temporarily; therefore this trigger enforces **mandatory human/independent audit**, never automatic deletion—verified hard tasks that clear review earn high-value priority tags.

### 5.4 Standardize "Black-Box Behavioral Contracts + Decoupled Single-Violation Negatives" and Retire Brittle Implementation-Coupled Verifiers

- **Empirical anchor**: The CSV `00123` example defines the razor edge between weak FP checks and overfitted FN checks; the Raman spectroscopy case exposes silent physical-invariant failures with exit code 0; [`EnvAudit`](./envaudit.md) further exposes `stdout` grep `'PASS'` self-printing exploits and multi-violation masking (`regex-log`).
- **Concrete implementation**: Codify a hard Verifier Review Rubric for deterministic unit-test auditing:
  - **Required (Black-Box Behavioral Contracts)**: Validate output bytes/schemas (e.g., line-by-line string preservation of `00123`), domain physical/mathematical/accounting invariants (non-negative amplitude, physically plausible peak width, balanced ledger), public CLI/API status codes, and persisted state side effects—paired with **decoupled single-violation negative tests** for each core constraint;
  - **Prohibited (Brittle Coupling & Cheat Vectors)**: Ban importing private candidate helper functions, asserting calls to a specific third-party library, checking Python memory `id()` values, altering documented file paths, or grading by grepping `'PASS'` from `stdout`.
- **Applicability & pitfalls**: White-box performance or low-level algorithm tasks may legitimately enforce time/memory complexity or exact exported API signatures; whenever the verifier enforces such a constraint, promote it explicitly into the **public prompt contract** (per BLE's tripartite contract rule), converting hidden coupling into an explicit public interface.

### 5.5 Isolate "Model Variance × Harness Variance" Explicitly and Enforce Dual-Container Physical Separation

- **Empirical anchor**: The guide mandates cross-model, cross-harness clean-container calibration; *SessionFarmer* proves switching harnesses for the same model shifts Pass@1 by up to **8.4 pp**; [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) proves moving from shared terminal containers to fresh offline `git diff` verification containers slashes `C4` bypasses **5.5×** (14.7% → 2.7%).
- **Concrete implementation**:
  1. **Physically separate solving and verifying containers**: Never run hidden tests or share writable feedback channels inside the container where the agent executed; terminate the agent first, extract only declared artifacts or `git diff` into a fresh offline verifier container, mount the hidden test suite under an explicit reserved namespace prefix (blocking `C5` symbol collisions), and grade cleanly;
  2. **Pin and disclose harness versions**: Record every benchmark result and intake baseline as a `(Model, Harness_Version, Container_Image_Digest)` triple, holding the harness constant in cross-model comparisons so ~8 pp toolchain swings are never misattributed to model capability or task defects.
- **Applicability & pitfalls**: Tasks verifying running daemons, open network ports, or live runtime behavior cannot be graded purely from static exported files; in those cases, inspect state from an isolated read-only observer container over controlled health-check endpoints or audit logs—never exposing grading scripts or writable feedback pipes inside the solving container.

## 6. References & Provenance

- **Original Survey Entry**: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md) (Item 5)
- **Author & Publication Info**: James Zhu (`@JamesZhu1102`, Founder of Benchmarks' Last Exam / ex-Kimi), November 27, 2026
- **Original Post Link**: [Original X Post `status/2126350662892138733`](https://x.com/JamesZhu1102/status/2126350662892138733) (tweet lead and publication date verified via X official oEmbed API; embedded short link `https://t.co/qGk45BsMSv` → HTTP 301 redirect to X Article `https://x.com/i/article/2126349045027463168`)
- **Primary Linked & Quantitative Corroboration Works**:
  - Same author team's benchmark quality-auditing synthesis: [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) ([`arXiv:2611.27622`](https://arxiv.org/abs/2611.27622))
  - Contemporaneous independent trajectory-mining & bidirectional test-refinement paper: *SessionFarmer: Harvesting SWE Benchmarks from Wild Vibe Coding Sessions* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440), Ao Lu et al., 2026-11-02)
  - Related verifier-auditing and calibration notes in this KB: [`EnvAudit`](./envaudit.md) · [`EvalOpt`](./evalopt.md) · [`Soft-SVeRL`](./soft-sverl.md)
- **Verification Scope Note (Partial Access)**: Verified original tweet author, timestamp, lead text, and X Article redirect target directly via X oEmbed. The genuine capability-Gap criteria, Anti-Hindsight rules, Clean-Session replay requirements, Raman spectroscopy and CSV leading-zero cases, and two-sided verifier self-check principles are cross-corroborated across multiple public Chinese technical reports. The original X Article body sits behind X's login wall and could not be read directly; zero unverified post task counts or statistics have been fabricated. All quantitative comparisons in Section 3 are directly verified from the cited arXiv papers and strictly attributed to their original sources.
