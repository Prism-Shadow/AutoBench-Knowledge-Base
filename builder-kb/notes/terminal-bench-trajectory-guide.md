---
title: "Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks"
short_name: "Terminal-Bench Trajectory Guide (JamesZhu1102)"
year: 2026
authors: "James Zhu (@JamesZhu1102, Founder of Benchmarks' Last Exam / ex-Kimi)"
tags:
  - Real-Trajectory Mining
  - Task Design
  - Sandbox & Runtime
category: 19-auto-benchmark
one_liner: "Dissects the Find-Cut-Setup-Run pipeline for harvesting Terminal-Bench tasks from local agent failure logs (X post restricted, multi-source verified)."
links:
  social: https://x.com/JamesZhu1102/status/2126350662892138733
---

# Survival Guide for the Big-Bench Era: Turning Agent Trajectories into Terminal-Bench-Grade Tasks

**English** | [中文](./terminal-bench-trajectory-guide.zh.md)

> **Executive Summary**: **[Restricted Access | Secondary Cross-Verification + Primary Comparison]** This note dissects the practical terminal-benchmark authoring guide published on November 27, 2026 by James Zhu (`@JamesZhu1102`, former Kimi engineer and founder of [`Benchmarks' Last Exam`](./benchmarks-last-exam.md))—verified via X's official oEmbed API with the tweet lead *"In the simplest, most direct words, here is how to turn your agent usage trajectories into a Terminal-Bench-grade benchmark task"* (original Chinese: *"用最简单最不绕弯子的话告诉你，如何从你的agent使用轨迹中造出一道terminal-bench级别的benchmark题目。"*), pointing to X Article `2126349045027463168`. Pushing back against an era where "everything gets benchmarked" yet leaderboards rapidly bloat and saturate, the guide explicitly rejects top-down, volume-chasing mega-leaderboards in favor of **bottom-up harvesting of high-value individual tasks from developers' real local coding-agent failure and rework `.jsonl` logs**, distilling a four-step **Find → Cut → Setup → Run** pipeline paired with a two-sided **"break the reference solution + independent blind solving"** grader self-check. Because the original X Article sits behind X's login wall, this note strictly enforces evidence boundaries—cleanly separating primary verified metadata, multi-source corroborated Chinese technical coverage, and quantitative benchmarks from contemporaneous primary papers *SessionFarmer* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440)) and the author's own [`Benchmarks' Last Exam`](./benchmarks-last-exam.md), without fabricating any unverified numbers from the X Article.

## 1. Evidence Boundaries and Core Authoring Philosophy: Why "One Real Pain-Point Task" Beats a "Mega Generic Leaderboard"

### 1.1 Primary Verification, Secondary Cross-Corroboration, and Access Gap Ledger

| Evidence Tier | Specific Content | Verification Status | Attribution Policy |
| :--- | :--- | :---: | :--- |
| **Direct Primary Verification (X Official API)** | `publish.x.com/oembed` returns author James Zhu (`@JamesZhu1102`), publication date 2026-11-27, verbatim tweet lead, and short link `t.co/qGk45BsMSv` → HTTP 301 redirect to X Article `2126349045027463168` | **Verified** | Strictly represents primary post facts |
| **Multi-Source Public Chinese Technical Coverage** | Core thesis, local log paths (`~/.claude/projects/`, `~/.codex/sessions/`, `.pi/agent/sessions/`), three genuine-Gap admission criteria, the "Find → Cut → Setup → Run" four-step loop, the Anti-Hindsight principle, the two-sided "break reference solution + blind solving" verifier check, and two canonical examples (**Raman spectroscopy wavelength vs. wavenumber** and **CSV leading zeros `00123`**) | **Cross-Corroborated** | Explicitly marked as cross-verified secondary synthesis, never claimed as verbatim full-text reading |
| **Restricted Original Post Gaps** | Verbatim body of X Article `2126349045027463168`, any accompanying screening prompt templates, sanitization scripts, or author personal task-pool counts | **Unavailable (Login Wall)** | **Left completely blank; zero fabrication** |
| **Linked First-Party Public Academic Comparisons** | Quantitative funnel, cost, and experimental evidence from the same author team's [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) (`arXiv:2611.27622`) and the independent contemporaneous paper *SessionFarmer* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440)) | **Full arXiv Text Verified** | Strictly attributed to their respective papers; **never conflated with James Zhu's X post** |

### 1.2 Pushing Back Against the "Big-Bench Era" Bubble: Real Gaps Live in Real Sessions

In the 2025–2026 "Big-Bench Era," new leaderboards launch weekly, yet synthetic and crowdsourced suites detached from frontline workflows suffer severe contamination, homogenization, and rapid saturation. Primary audit evidence from James Zhu's own team in [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) (`arXiv:2611.27622`) quantifies this crisis sharply:

- The median effective lifespan of new 2026 percentage-scored benchmarks before hitting the 75% saturation ceiling has shrunk to **8.2 months** (with a half-life of just **3.8 months**)—shorter than traditional 6–12 month authoring cycles;
- Brute-force scaling degrades quality: large-scale, synthetic-API, or crowdsourced initial releases achieve only an **18.4%** valid-task rate, whereas compact, focused, or iteratively revised suites reach **39.6% (2.2×)**; even Terminal-Bench-Science, nominally spanning 20 disciplines, sees **87.1%** of its reference solutions collapse into generic Python computation.

Against this backdrop, the *Survival Guide for the Big-Bench Era* advances a pragmatic **bottom-up authoring philosophy**:

- **Stop inventing problems from scratch**: Do not begin by designing sprawling hundred-task generic leaderboards; a benchmark's true value lies in pinpointing capability **Gaps** that carry **genuine economic, engineering, or scientific utility and reliably trip up frontier models**.
- **The richest ore sits on every developer's local disk**: In daily engineering, scientific computing, and ops work with coding agents such as Claude Code, Codex, and Pi, practitioners routinely endure painful sessions where *"the model ships a terrible first attempt and requires dozens or a hundred turns of human course-correction before becoming usable."* Those locally persisted `.jsonl` trajectories natively preserve real file trees, real error chains, and real expert acceptance bars—forming a far denser raw task supply than contrived synthetic toys.

### 1.3 Which Failures Deserve to Become Tasks? Three Admission Criteria for Genuine Gaps

Not every agent failure warrants promotion into a benchmark task. Cross-corroborated screening red lines sharply separate genuine capability gaps from pseudo-failures:

1. **Sufficient prior information (ruling out missing requirements and transient external faults)**: **Before** the agent made its erroneous decision, every objective clue required to solve the task was already visible in the context and workspace files, yet the model still made a plausible-sounding wrong call. If a key constraint was only added by the user on turn 50, or if failure stemmed from network flakiness or API rate limits, it is a **pseudo-failure** and must be rejected outright.
2. **Explicit rejection, multi-turn rework, and a qualitative leap in output**: The user explicitly expressed dissatisfaction, sent the work back, and iterated across multiple turns centered on the same technical obstacle, culminating in a dramatic quality jump over the first draft—empirically confirming both objective room for improvement and a clearer expert acceptance standard.
3. **Targets real domain know-how and sanity-check blind spots**:
   - **Canonical example (cross-corroborated across secondary coverage) — Raman spectroscopy "wavelength vs. wavenumber" failure**: In a scientific computing workflow, an agent executed a Raman spectrum fitting script that ran cleanly with zero syntax errors and even claimed to have run a sanity check; lacking real physical intuition for units, however, it **fed nanometer wavelengths into a formula expecting wavenumbers**, fitting negative amplitudes and physically absurd peak widths.
   - Deep traps like this—where code executes cleanly and tools fly fast while silently violating physical or business domain invariants—are the gold standard for `Terminal-Bench`-grade tasks.

## 2. Mechanism Breakdown of the "Find → Cut → Setup → Run" Trajectory-Mining Pipeline

The guide organizes turning raw local `.jsonl` session logs into a self-contained, reproducible, high-discrimination terminal task into a four-step closed loop backed by two-sided verifier testing:

```text
[Local Persisted Coding-Agent Log Pool]
  ~/.claude/projects/*.jsonl | ~/.codex/sessions/*.jsonl | .pi/agent/sessions/
        |
        |  (1) Find: Batch inspection via helper agent + triple filter
        |      Discard "user omitted context / transient infra glitches"
        |      Keep "sufficient prior clues ^ explicit multi-turn rework
        |            ^ qualitative leap after fixes ^ domain know-how"
        v
[Candidate High-Value Failure Sessions]
        |
        |  (2) Cut: Pinpoint pre-error node t-1 -> failed delivery t_fail
        |      Never copy from turn 1; strip prior literature search, chatter,
        |      and unrelated detours; export minimal self-contained snapshot
        v
[Minimal Workspace Snapshot + Exact Failure Point]
        |
        |  (3) Setup: Immutable Docker + Sanitization + Anti-Hindsight + Verifier
        |      * Bundle pre-failure code, pinned dependencies, data & CLI tools
        |      * Sanitize proprietary code, secrets, and sensitive PII
        |      * Zero hindsight leakage (no post-hoc human hints in prompt)
        |      * Write black-box contract tests + run "break oracle + blind solve"
        v
[Self-Contained Reproducible Terminal-Bench-Style Task Package]
        |
        |  (4) Run: Fresh Clean-Session replay across models & harnesses
        |      * Original bug vanishes -> audit env drift, spoilers, luck, or solved
        |      * 0% pass across all models -> audit narrow cut, sanitization, or tests
        |      * Reproducible + discriminative -> promote to regression benchmark pool
        v
[Committed: Production-Driven Continuously Evolving Terminal Benchmark]
```

### 2.1 Step 1 — Find: Letting Agents Mine Their Own Historical Trajectories

- **Tap local raw log stores directly**: Mainstream coding agents persist full interaction transcripts locally as `.jsonl` logs—such as Claude Code under `~/.claude/projects/`, Codex under `~/.codex/sessions/`, and Pi under `.pi/agent/sessions/`.
- **Scale initial screening with a helper agent**: Manually combing through hundreds of long sessions is prohibitive. In practice, engineers write screening criteria so an auxiliary agent scans local `.jsonl` files automatically, surfacing candidates that match all four signals—*explicit user rejection/dissatisfaction → multi-turn rework focused on one technical bottleneck → major deliverable quality shift → complete pre-error context*—for final sign-off by a domain expert.

### 2.2 Step 2 — Cut: Slicing Precisely at the Moment Before the Mistake

Real engineering sessions often span hours, interleaving literature lookup, exploratory prototyping, casual discussion, and side tasks. Copying an entire transcript from turn 1 injects heavy noise and dilutes the task objective:

- **Golden slice window**: Lock the start strictly at the **last clean state immediately preceding the agent's wrong decision**, and terminate at the **exact moment it delivers the flawed artifact**.
- **Balancing minimal self-sufficiency**: Slicing must avoid both extremes—cutting too wide drags in extraneous history and hidden spoilers that trivialize the task, while cutting too narrow accidentally drops prerequisite intermediate files, config files, or implicit dependencies, turning a genuine hard task into an underspecified, unsolvable broken task.

### 2.3 Step 3 — Setup: Immutable Sandboxes, Sanitization, and Zero Hindsight Leakage

Packaging the sliced workspace into a standardized `Terminal-Bench` / Harbor task requires locking down three non-negotiables:

1. **Freeze an immutable crime scene (Hermetic Docker Container)**: Bundle all code, data files, pinned dependency versions, and CLI utilities already visible in the workspace **prior to the failure** into a standalone Docker image so every machine and run boots into a byte-identical starting world.
2. **Enforce the "Anti-Hindsight Leak" red line**: During post-mortem authoring, humans subconsciously fold **post-hoc troubleshooting hints**—like *"remember on turn 30 I told it to convert wavelengths to wavenumbers"* or *"make sure to read CSV IDs as strings"*—back into the prompt. The guide warns explicitly: prompts and initial workspaces may contain **only what was objectively visible before the error plus clear delivery requirements**, never leaking post-hoc human coaching; otherwise the task degenerates into a paint-by-numbers giveaway.
3. **Sanitize secrets and write black-box verifiers**: Scrub credentials, internal domains, proprietary business code, and real customer PII while preserving the exact structural patterns that triggered the failure; pair with deterministic verification scripts vetted via the two-sided "break reference solution + independent blind solving" check.
   - **Canonical example (cross-corroborated across secondary coverage) — Preserving leading zeros in CSV customer IDs (e.g., `00123`)**: When a task requires exporting a CSV of customer IDs with leading zeros intact, a sloppy verifier that only checks file existence or row counts lets through broken integer exports that turn `00123` into `123` (false positive). Conversely, an overly rigid verifier asserting that the code must import the exact same CSV/pandas helper or internal function name as the oracle rejects completely valid alternative implementations (false negative). Verifiers must therefore enforce **black-box behavioral contracts and boundary invariants**.

### 2.4 Step 4 — Run: Clean-Session Replay and Four-Quadrant Calibration

Launch the frozen Docker container inside a **brand-new Clean Session with zero prior conversation history**, re-running the original failing model alongside multiple frontier models and agent harnesses from the identical starting state, and triage by outcome:

| Clean-Session Replay Outcome | Primary Diagnostic Hypothesis (Builder Action) |
| :--- | :--- |
| **Original failing model no longer fails; passes effortlessly** | Audit whether: (1) hindsight hints leaked into the prompt (spoiler); (2) the original failure was merely long-context pollution or sampling variance; (3) dependency versions drifted or a newer model already mastered the skill. If accidental or saturated, discard |
| **All frontier models (including top tiers) score 0%** | **Never celebrate prematurely as a "god-tier hard task."** First audit for an overly narrow slice missing prerequisite files, sanitization breaking the trigger path, underspecified instructions, or an overfitted verifier (confirm objective solvability via oracle + independent human audit) |
| **Multiple frontier models reliably fall into the same domain trap; only a few or high-effort configs pass** | Confirmed high-discrimination genuine-Gap gem; record per-(Model × Harness) baselines and commit to the benchmark |
| **Same model exhibits large pass-rate swings across harnesses** | Flag toolchain/scaffold sensitivity explicitly so harness effects are never conflated with pure model capability |

## 3. Contemporaneous Public Academic Comparison: How SessionFarmer (`arXiv:2611.02440`) Scales This Route

> **Strict Attribution Notice**: James Zhu's X post is a practitioner methodology essay (and behind a login wall with no visible summary tables). Every funnel count, build cost, and experimental number below is **verified directly from the independent contemporaneous paper *SessionFarmer: Harvesting SWE Benchmarks from Wild Vibe Coding Sessions* (ShanghaiTech University, ByteDance, Shanghai AI Laboratory, November 2, 2026, [`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440))**, included strictly to provide quantitative engineering corroboration of wild coding-session mining yield, attrition, and cost structure—**never attributed to James Zhu's X post**.

### 3.1 SessionFarmer's Automated Mining Funnel and Cost Accounting

`SessionFarmer` shares the exact philosophy of James Zhu's manual/semi-automated Find → Cut → Setup → Run workflow, pushing it into a fully automated pipeline over raw "vibe coding" session transcripts and Git checkpoints. Its first-party funnel for the public **CropChat** suite (**242 executable tasks across 61 public repositories and 14 programming languages**) and enterprise evaluation set **CropEnterprise** breaks down as follows:

| Pipeline Stage (SessionFarmer CropChat Empirical Build) | Unit Conversion | Filtering / Attrition Cause |
| :--- | :--- | :--- |
| **1. Mechanical Filtering** | `5,851` raw sessions / `13,406` checkpoints → `3,805` eligible sessions / `7,648` canonical checkpoints | Drops ineligible sessions and checkpoints lacking valid Git commits |
| **2. Work Clustering & Relevance Filtering** | `7,648` canonical checkpoints → `2,708` initial clusters → `1,367` relevant clusters (128 repos) | Removes off-topic chatter and tangents unrelated to code commits |
| **3. Cross-Session Episode Reassembly** | `1,367` clusters → **`356` coherent work Episodes** → **`338` eligible Episodes** | Merges fragmented turns and cross-session work targeting a single engineering goal |
| **4. Environment Rebuild, Prompt/Rubric Gen & Bidirectional Test Calibration** | `338` eligible Episodes → **`242` final tasks (71.6% eligible-to-task yield)** | Discards candidates failing self-contained container build, oracle execution, or bidirectional test convergence |

- **Amortized authoring cost (including all discarded candidates and retries)**: Producing the 242 `CropChat` tasks consumed `4,406.6M` processed input tokens (**89.5% prompt cache hit rate**), `41.1M` output tokens, `61,233` model responses, and `427.7` active worker-hours (`44.0` hours parallel batch wall-clock)—amortizing to **`18.2M` processed input tokens, `0.17M` output tokens, and `1.77` active worker-hours (~`10.9` parallel wall-clock minutes) per surviving final task**, an order-of-magnitude cost reduction relative to hand-crafting hardcore benchmarks from scratch (e.g., >40 human-hours/task for FrontierCode cited in the paper).
- **Original code-author blind audit (`CropEnterprise`)**: Four full-time engineers from the origin repositories conducted double-blind audits on 28 randomly sampled enterprise tasks (56 total reviews), confirming **94.6% approval of reconstructed Episode boundaries** and **96.4% approval of session attribution**—empirically validating the fidelity of slicing task boundaries from wild developer logs.
- **Bidirectional test refinement & Model × Harness results**:
  - Closing the loop with **requirement-breaking mutants + a blind solver** slashed false-negative rates (FNR) by **34.0 pp** on `terra` and **32.0 pp** on `gpt-5.5`, lifting balanced accuracy by **+8.9 pp** and **+7.2 pp** respectively;
  - Across 12 Model–Harness pairs evaluated on `CropChat`, the strongest configuration reached only **39.3% Pass@1** (far stronger anti-saturation than conventional public benchmarks), and **switching harnesses for the identical model shifted Pass@1 by up to 8.4 pp**.

## 4. Limitations, Risks, and Engineering Boundaries

1. **Missing primary implementation artifacts**: Because X Article `2126349045027463168` is login-walled, any screening prompts, sanitization scripts, or CLI helpers shared by the author cannot be verified directly; engineering adoption should fill those details using public stacks such as [`EnvAudit`](./envaudit.md), [`Benchmarks' Last Exam`](./benchmarks-last-exam.md), and *SessionFarmer*.
2. **High privacy, credential, and compliance risk in sanitization**: Local developer and enterprise coding-agent logs routinely contain secrets, private API tokens, internal domains, proprietary algorithms, and customer PII. Superficial regex replacement risks both missing subtle leaks and breaking the data patterns that triggered the original failure—**Clean-Session replay must always be re-run after sanitization**.
3. **Subjectivity in slicing multi-goal sessions**: Real developer sessions interleave refactoring, debugging, and ad-hoc scripting; cleanly separating pre-error prerequisites from post-hoc human coaching involves judgment calls and warrants spot-checking by original developers or independent experts when automated.
4. **Task-modality applicability boundary**: Find → Cut → Setup → Run paired with deterministic Docker unit tests excels for software engineering, scientific computing, data analysis, and systems ops tasks with explicit filesystem/CLI states. For open-ended writing, scientific ideation, or aesthetic deliverables lacking deterministic unit tests, pair with [`Soft-SVeRL`](./soft-sverl.md)'s checklist rewards or [EvalOpt](https://arxiv.org/abs/2612.02431)'s disagreement-driven evolving judges.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

Combining James Zhu's Find → Cut → Setup → Run workflow with primary empirical evidence from *SessionFarmer* and `Benchmarks' Last Exam` equips our AutoBench stack with a first-class **"production trajectory mining" task-generation pipeline**:

### 5.1 Establish an Internal "Production-as-Benchmark" Trajectory Pipeline Filtered by the Triple Gap Rule

- **Empirical anchor**: The guide advocates mining local `.jsonl` logs (`~/.claude/projects/`, `~/.codex/sessions/`, etc.) filtered by *sufficient prior clues ∧ explicit user rework ∧ qualitative leap*; *SessionFarmer* shows `13,406` raw checkpoints yield `242` high-fidelity tasks (~10.9 parallel wall-clock minutes/task, top model Pass@1 only 39.3%).
- **Concrete implementation**:
  1. Launch an **opt-in, sanitized trajectory submission pool** across internal engineers' and evaluators' daily coding/workflow agents (logging per-turn messages, tool invocations, exit codes, and paired Git/filesystem checkpoint pointers);
  2. Run a nightly inspection agent scanning newly logged sessions for candidates combining *explicit user rejection/revert commits + 3+ consecutive turns debugging the same file + eventual verified resolution*;
  3. Explicitly separate "late-arriving new requirements" from "complete pre-error context failures," queuing only the latter for benchmark authoring.
- **Applicability & pitfalls**: Never harvest employee transcripts without explicit consent and automated secret stripping. Account for steep funnel attrition during capacity planning (e.g., SessionFarmer's 242 tasks from 5,851 sessions / 13,406 checkpoints): budget upstream pool volume assuming a **2%–5% raw-session yield** rather than relaxing quality bars to hit quota.

### 5.2 Engineer a "$t-1$ Pre-Error Slicer" That Enforces Anti-Hindsight Isolation by Construction

- **Empirical anchor**: The guide forbids copying from turn 1, demanding cuts from just before the error through the flawed delivery under strict **Anti-Hindsight Leak** discipline; *SessionFarmer* achieved 94.6% author approval on Episode boundaries by jointly aligning transcripts with Git commit timelines.
- **Concrete implementation**:
  1. Build a structured slicer that ingests `.jsonl` event streams alongside filesystem/Git checkpoints and rolls the workspace deterministically back to the exact physical state at $t-1$;
  2. Restrict the prompt generator's read window strictly to **$t \le t_{\text{err}}-1$** (original user goal, repo docs, and workspace files), forbidding access to post-error human coaching turns ($t > t_{\text{err}}$)—while extracting acceptance goals from the final fix diff and verifying independently that every required constraint was already stated or implied at $t-1$;
  3. Export only the minimal self-contained file subset from $t-1$ (pruning unrelated directories and temp caches) to keep task packages compact and hermetic.
- **Applicability & pitfalls**: If a user genuinely introduced a valid new requirement after the failure (e.g., an edge format never mentioned earlier), the scenario can still become a great task—but it must be **honestly authored as a fresh self-contained specification and re-calibrated in a clean container**, never claiming the model should have guessed unstated rules (matching [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)'s `C2` cleanup).

### 5.3 Standardize a Three-Stage "Feature-Preserving Sanitization → Immutable Container → Post-Sanitization Replay" Gate

- **Empirical anchor**: The guide requires freezing pre-failure code, pinned dependencies, data, and tools into hermetic Docker images (aligned with Terminal-Bench / Harbor contracts; see [`Recipe + Runtime`](./recipe-runtime-env-synthesis.md)), while warning that sanitization can break the original failure trigger.
- **Concrete implementation**:
  1. **Hard secret-scanning gate**: Run secret scanners, internal-domain rewriting, and Git future-commit/reflog scrubbing prior to image build;
  2. **Structure-preserving synthetic replacement**: For sensitive scientific or business files (customer CSVs, proprietary spectra/logs), never blank them out or insert random noise—synthesize sanitized replacements that **faithfully preserve the triggering structural and unit traps** (e.g., leading zeros `00123`, nanometer column headers, tricky encodings);
  3. **Mandatory post-sanitization verification**: Require *"oracle passes inside offline Docker ∧ original failing model still reproduces the bug after sanitization"* before merge.
- **Applicability & pitfalls**: Pin base image digests and exact dependency lockfiles (`pip`/`npm`/`apt`) so upstream package upgrades three months later neither break container builds nor silently eliminate the tested failure mode.

### 5.4 Replace Single-Run Verification with a "Clean-Session Cross-Model × Cross-Harness Calibration Matrix"

- **Empirical anchor**: The guide mandates clean-session cross-model replay; *SessionFarmer* proves switching harnesses for the same model swings Pass@1 by up to **8.4 pp**; [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) shows many low-scoring tasks are false ceilings caused by underspecification or broken graders.
- **Concrete implementation**: Before admitting any trajectory-mined task, run a compact calibration matrix (e.g., 3 frontier models from distinct families × at least 2 harnesses, multi-seed):
  - **0% across all configs**: Automatically flag for **underspecification / broken environment / overfitted test** audit—never admit straight as an "elite hard task";
  - **100% effortless pass across all configs**: Flag as saturated or suspected hindsight spoiler; demote to smoke regression rather than frontier evaluation;
  - **Consistent cross-family blind spot with 100% oracle pass**: Tag as a high-priority core benchmark task and archive initial `(Model × Harness)` baselines.
- **Applicability & pitfalls**: Because multi-model sweeps burn substantial tokens, run the matrix strictly *after* static lint, oracle PASS, and mutant FAIL gates succeed so compute is never wasted on half-baked tasks.

### 5.5 Upweight "Domain Sanity-Check Traps" in Trajectory Miners to Prevent Benchmark Homogenization

- **Empirical anchor**: The Raman spectroscopy trap (nanometer wavelength fed into a wavenumber formula yielding negative amplitudes) directly echoes [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)'s finding that 87.1% of Terminal-Bench-Science collapses into generic Python programming covering only 9.0% of ANZSRC subtopics.
- **Concrete implementation**: Configure automated trajectory-scoring prompts to reward high-signal failure patterns rather than raw diff size or long stack traces:
  - **Silent semantic/physical bugs**: Zero exit code—even passing self-written tests—while violating physical units, conservation laws, accounting balance, schema invariants (such as leading zeros), or security boundaries;
  - **Cross-tool/cross-file real engineering constraints**: Traps requiring joint synthesis of unstructured docs, config files, data headers, and CLI errors;
  - Periodically audit harvested pool coverage against an external domain/workflow taxonomy to prevent a single category (e.g., generic Python CSV wrangling) from monopolizing the suite.
- **Applicability & pitfalls**: Domain sanity-check traps can easily drift into `C2` (unstated hidden conventions). Builders must verify that every objective clue needed to spot the trap (e.g., a `wavelength_nm` column header or customer-ID schema spec) is **explicitly visible and unambiguous** in the initial workspace—testing whether the agent inspects the data before coding, never whether it can read the author's mind.

## 6. References & Provenance

- **Original Survey Entry**: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md) (Item 5)
- **Author & Publication Info**: James Zhu (`@JamesZhu1102`, Founder of Benchmarks' Last Exam / ex-Kimi), November 27, 2026
- **Original Post Link**: [Original X Post `status/2126350662892138733`](https://x.com/JamesZhu1102/status/2126350662892138733) (tweet lead and date verified via X official oEmbed API; embedded short link `https://t.co/qGk45BsMSv` → HTTP 301 redirect to X Article `https://x.com/i/article/2126349045027463168`)
- **Primary Linked & Comparative Works**:
  - Same author team's benchmark-auditing synthesis: [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) ([`arXiv:2611.27622`](https://arxiv.org/abs/2611.27622))
  - Contemporaneous independent trajectory-mining paper: *SessionFarmer: Harvesting SWE Benchmarks from Wild Vibe Coding Sessions* ([`arXiv:2611.02440`](https://arxiv.org/abs/2611.02440), Ao Lu et al., 2026-11-02)
  - Related authoring and sandbox notes in this KB: [`EnvAudit`](./envaudit.md) · [`Recipe + Runtime Environment Synthesis`](./recipe-runtime-env-synthesis.md) · [`EnvOpt`](./envopt.md) · [`Soft-SVeRL`](./soft-sverl.md)
- **Verification Scope Note (Partial Access)**: Directly verified original tweet lead, publication date, and X Article redirect target via X oEmbed. The core task-selection philosophy, local log paths, Find → Cut → Setup → Run workflow, Raman spectroscopy and CSV leading-zero cases, and two-sided verifier self-check principles are cross-corroborated across multiple public Chinese technical reports. The full X Article body sits behind X's login wall and remains unread; zero unverified post statistics or task counts have been fabricated. All funnel and cost metrics in Section 3 are directly verified from the `arXiv:2611.02440v1` HTML full text and strictly attributed to their original source.
