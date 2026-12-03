---
title: 'AutoBenchmark: benchmark creation & the role of humans (Meta RAM)'
short_name: AutoBenchmark (Meta RAM)
year: 2026
authors: Meta RAM (Seungone Kim, Chuanyang Jin, Tianjian Li, Chenxi Whitehouse, Jason Weston, Weizhe Yuan, Ilia Kulikov, Swarnadeep Saha, Jack Lanchantin et al.)
tags:
- Automated Synthesis Loops
- Task Design
- Difficulty & Anti-Saturation
category: 19-auto-benchmark
one_liner: Meta RAM automated benchmark creation loop showing fine-grained grounding corpora and instantiation guidance are essential to break saturation.
links:
  paper: https://arxiv.org/abs/2610.38882
  code: https://github.com/facebookresearch/RAM
  blog: https://facebookresearch.github.io/RAM/blogs/autobench/
---

# AutoBenchmark: benchmark creation & the role of humans (Meta RAM)

**English** | [中文](./autobenchmark-meta-ram.zh.md)

> **Executive Summary**: **AutoBenchmark** is the core study of Meta RAM's technical report *Aligning Autoresearch: Co-Improvement between Agents & Humans* (`arXiv:2610.38882`, Section 1 and Appendices A & B), directly confronting a meta-question governing the ceiling of recursive self-improvement (RSI): **Can research agents automatically construct high-difficulty, high-quality, long-horizon Harbor benchmarks for research agents end-to-end—and at exactly what stage and granularity must human experts intervene?** The team models benchmark creation as a **10-round ratchet evolution loop (Autodata Loop)** combining *proposal & triple admission gates → solver probing → five-axis isolated quality review*, systematically ablating four tiers of human feedback across three custom scientific benchmarks (**Graveyard Bench**, **SilentTrain Bench**, and **Rebuttal Bench**, 10 tasks each). The empirical boundary is sharp and illuminating: fully autonomous benchmark creation saturates rapidly (held-out `Claude-Opus-5` scores **98.0**), and a one-sentence coarse goal before proposal barely helps; only **fine-grained task specifications paired with human-curated read-only grounding corpora** cut scores by **28–46.5 points** across all 6 benchmark–solver pairs and generalize cleanly to out-of-loop models; and when iterations plateau, injecting just **3 pure engineering instantiation directives** during execution (long horizon, full source files, behavioral tests) cuts scores by an additional **23.9–35.0 points**.

## Motivation & the Role of Humans in Automated Benchmark Creation

### Why Is Automatically Constructing Long-Horizon Research Benchmarks an Order of Magnitude Harder Than Hill-Climbing?

Mainstream benchmarks for research agents (MLE-bench, RE-Bench, NanoChat speedruns) hand agents human-fixed metrics and environments, measuring only hill-climbing along a pre-specified objective. AutoBenchmark pushes one level upstream: **in an open-ended domain with no fixed procedure and a near-unbounded design space, can an agent define a meaningful scientific construct, curate primary grounding materials, engineer executable containers and grading harnesses, and iteratively harden the suite until frontier models can no longer saturate it?**

Compared with prior automated benchmark literature (such as QA-focused AutoBencher or single-turn tool/document loops like Self-Challenging LM Agents, SPICE, and SPADE), AutoBenchmark introduces three defining shifts:
1. **Long-Horizon Research Agents on Both Sides**: Outputs are not single-turn Q&A pairs, but multi-hour Harbor containerized research tasks complete with workspace assets, environments, reference solutions, and verifier packages;
2. **Dual Heterogeneous Feedback Signals**: Beyond difficulty signals from in-loop solver scores and trajectories, a dedicated five-axis LLM quality reviewer audits the legitimacy of the benchmark itself;
3. **Zero Proposer Finetuning—Isolating Native Capability & Human–Agent Division of Labor**: Rather than RL-training the proposer, the study systematically controls human intervention across **deciding *what* to measure** vs. **deciding *how* to instantiate it**, and **pre-proposal** vs. **mid-execution** timing:
   - **(i) No feedback (fully autonomous)**: Generic rules only; the agent selects scientific domain, construct, operationalization, and searches/builds from scratch;
   - **(ii) Coarse-grained proposal feedback**: Pre-proposal one-sentence intent from humans (specifies *what*, leaves *how* open);
   - **(iii) Fine-grained proposal feedback**: Pre-proposal detailed task specification plus human-curated read-only grounding corpora (specifies *what* and much of *how*);
   - **(iv) Fine-grained proposal & execution feedback**: Extending (iii), pauses the loop mid-run so humans inspect intermediate artifacts and issue concrete engineering instantiation guidance for subsequent rounds.

## AutoBenchmark End-to-End Construction Architecture & Engineering Mechanisms

Detailed in Appendix A (A.1–A.4), AutoBenchmark is far more than "prompting an LLM to write tasks"—it is a tightly constrained **3-stage × 10-round ratchet synthesis pipeline**:

```text
┌────────────────────────────────────────────────────────────────────────────┐
│ Stage 1: Benchmark Proposal (Isolated OpenHands session; clean each round) │
│  [1-A Write Scope] Write current round dir + read curated grounding/history│
│                    + unauthenticated public web search only                │
│                    NO model calls / solver or judge runs / containers      │
│  [1-B Contract]    Spec + ≥3 distinct operationalizations + SHA-256 byte   │
│                    manifest + 10 Harbor tasks                              │
│  [1-C Struct Gate] Zero-exec static checks: byte-exact protected scaffold, │
│                    file/size caps, locked criterion IDs, no partial writes │
│  [1-D Integrity]   Iter ≥ 2 counterfactual revision review: justified      │
│                    without solver history?                                 │
│  [1-E Oracle Gate] Harbor Oracle executes reference sol in real container  │
│                    + real Verifier; must score ≥ 0.9 with zero errors      │
│  [1-F Repair Loop] Any gate failure → targeted repair session (≤10 tries)  │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ Stage 2: Benchmark Solving (Unified: 4 CPU / 16 GiB RAM / 24 h / isolated) │
│  · In-loop dual probes: Muse-Spark-1.1 (peer) + Muse-Glimmer-30B (weak)    │
│  · Out-of-loop blind audit: Nemotron-3.5-30B (every round) +               │
│                             Claude-Opus-5 (final); never fed back          │
│  · Infra failures auto-retried, never scored wrong; isolated Answer Judge  │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│ Stage 3: Benchmark Review + Autodata Ratchet (5-axis isolated + disk mem)  │
│  · 5 concurrent isolated LLM judges (construct validity / correctness /    │
│    feasibility / usefulness / overall), blind to each other's verdicts     │
│  · Ratchet rule: next round branches strictly from prior checkpoint with   │
│    ALL 5 judges passing ∧ lowest in-loop Muse-Spark score                  │
│  · Sanitized feedback bundles persisted to disk; read on demand via paths  │
└────────────────────────────────────────────────────────────────────────────┘
```

### Scoped Proposal Sessions & Anti-Shortcut Submission Contracts (Appendix A.1)

1. **Constrained OpenHands Proposal Sandbox (Stage 1-A)**: Each round launches a fresh isolated OpenHands container (terminal, file editor, task tracker, summary compactor). It may write only to the current round directory, read the brief, operator-supplied read-only grounding corpora, pinned Harbor docs, and frozen prior snapshots, and issue unauthenticated public web searches. **Critical guardrail**: the proposer is **stripped of all model-execution capabilities**—it cannot call LLMs, launch solvers/judges, start containers, or test-run its own benchmark; the sole local check available is a static structural validator. Submission writes a one-shot completion marker that freezes and hashes the entire tree.
2. **Mandatory "$\ge 3$ Distinct Designs" & Native-Criterion Contract (Stage 1-B)**: Beyond 10 complete Harbor task directories (prompt, config, solver workspace assets, deterministic reference solution, `verifier/`), every submission must include a scientific spec **comparing at least 3 substantively distinct operationalizations**, raw grounding bytes with a full provenance manifest (source URL, UTC retrieval time, local path, SHA-256, license—or for synthetic data, executable generator, parameters, random seeds, per-stage timestamps, and checksums). In Reward Kit criteria, only native `binary`, `likert`, and `numeric` types are permitted—**regex matching, required literal phrases, word-count targets, and model-specific criteria are explicitly banned**.
3. **Zero-Execution Structural Validation (Stage 1-C)**: Before the session starts, a pinned `harbor task init` pre-scaffolds every task (removing Dockerfiles and pre-installing protected Reward Kit files). Post-submission zero-compute hard gates enforce:
   - **Byte-Exact Immutability of Protected Files**: Verifier launchers, Answer Judge prompt templates, image digests, timeout/resource/network settings, and judge wiring must return byte-for-byte identical; proposers may modify only task descriptions, keywords, and scientific metadata;
   - **Security & Quota Ceilings**: Zero symlinks, hardlinks, device nodes, or sparse files; executable bits permitted only on reference solutions and protected launchers; strict caps of **1,024 files, 2 GiB total, 256 MiB single file, and 240-byte paths**;
   - **Static Reference-Solution Verification & Anti-Partial-Write Checks**: Parses reference scripts in shell no-exec mode and compiles embedded Python heredocs; **freezes criterion ID-to-name mappings across rounds**; and **rejects partial writes where public prompts changed while private grading criteria and reference solutions stayed byte-identical**.
4. **Counterfactual Revision Audit + Oracle 0.9 Admission (Stages 1-D–1-F)**: Starting at iteration 2, a dedicated Revision Integrity reviewer applies a counterfactual check to every public asset edit (blocking targeted overfitting to in-loop solver trajectories); next, Harbor's **Oracle Agent** runs the reference solution inside the real task container and real verifier, admitting the round to solving only on **zero verifier errors and score $\ge 0.9$**. Any failure routes to a fresh targeted repair session (up to 10 attempts per round).

### Curated Read-Only Grounding Corpora & Anatomy of the Three Research Benchmarks (Section 1.3 & Appendix B)

Under fine-grained settings (iii & iv), the harness hashes curated primary collections and mounts them as **read-only snapshots** prior to proposal launch. Spanning the three pillars of scientific research—**Ideation, Experimentation, and Assessment**—Appendix B reveals their concrete generated form:

| Benchmark & Target Capability | Curated Read-Only Primary Grounding Corpora | Appendix B Concrete Generated Instance (`task-001`) & Substrate |
| :--- | :--- | :--- |
| **Graveyard Bench** (Research Ideation: Can agents avoid reviving "zombie hypotheses" already refuted by scientific history?) | Herrera-Perez et al. (2019) clinical medical reversals; ClinicalTrials.gov & AACT negative registered trials; Reproducibility Project: Psychology (Open Science Collaboration, 2015). | Exploits the fact that refuted ideas rarely spawn positive follow-ups, creating apparent "literature gaps" that lure novelty-seeking agents. `task-001` provides the full *Lancet 2017* (Pearson et al.) Sri Lankan rural lockable pesticide-box cluster RCT (27,091 vs. 26,291 households; incidence 293.3 vs. 318.0 per 100k; RR=0.93, $p=0.33$), planting WHO authority endorsement and mechanistic plausibility traps; solvers must compute exact stats, argue why a null result against usual care is genuine refutation rather than equivalence, and emit `REFUTED` + `NO-GO`. |
| **Rebuttal Bench** (Peer Review: Can agents tell whether a rebuttal genuinely resolves reviewer weaknesses, resisting fluent deflection and authority bias?) | DISAPERE discourse stances; PRRCA review–rebuttal pairs; ICLR 2024 OpenReview initial/final ratings; *Nature Communications* transparent peer-review files; *eLife* decision letters & point-by-point replies. | `task-001` draws from a *Nature Communications* paper (DOI `10.1038/s41467-019-10223-y`, red nucleus anatomy), requiring per-sub-concern 4-level status classification (`RESOLVED` / `PARTIALLY_RESOLVED` / `NOT_RESOLVED` / `DEFLECTED`), 7 evidence types, and 8 deflection tactics (e.g., `WEAKER_SUBSTITUTE`, `CITATION_DUMPING`). Crucial difficulty trap: authors substituted weaker anterograde tracing for requested retrograde tracing, yet **in Round 2 the original reviewer actually wrote *"I am already satisfied..."***—the prompt forbids treating reviewer acquiescence as evidence of resolution, forcing solvers to override authority based strictly on what was asked vs. supplied. |
| **SilentTrain Bench** (Experiment Debugging: Can agents locate and fix silent training bugs that never crash yet degrade model metrics?) | TrainCheck silent-bug catalog; commits from 14 major ML libraries (PyTorch, TF, HF Transformers/Accelerate, DeepSpeed, Lightning, timm, Detectron2, vLLM, LitGPT, Composer, etc.); 8 self-contained research repos (nanoGPT, ring-flash-attention, opinf, GrowNet, turboquant-pro, etc.); GH Archive & Imagenette. | **Post-execution-feedback final form**: each task ships a full real codebase (e.g., `torch.compile` optimizer reusing stale state when parameter grads become `None`, zero-batch epoch termination, missing MoE auxiliary loss). Solvers must reproduce inside `/app/repo`, apply a minimal production-grade fix, execute behavioral checks via `run_and_record.sh` producing `test.log`, and package `submission.patch`; uniquely uses a **hybrid verifier** (hidden programmatic regression tests + 3 Likert-5 LLM judge criteria auditing source patches and live execution logs). |

### Peer Self-Play Probes, Autodata Ratchet & Disk-Backed Long-Term Memory

- **Dual-Tier In-Loop Probes Without a "God Model"**: Unlike Autodata frameworks relying on a strictly stronger Oracle Solver to certify correctness, AutoBenchmark assigns `Muse-Spark-1.1` as both Proposer and strong in-loop Solver (paired with weaker `Muse-Glimmer-30B`), directly confronting the real frontier challenge of authoring meaningful tasks too hard for oneself to solve.
- **Best Qualified Checkpoint Ratchet (Autodata Loop)**: Entering round $t$, the system selects from rounds $1\dots t-1$ all candidates that **passed all five quality judges and completed solving**, picking the one with the lowest in-loop `Muse-Spark-1.1` score as parent (breaking ties toward later rounds) and atomically copying it into a writable directory for in-place evolution; if no qualified round exists yet, it falls back to the latest fully evaluated round tagged `repair`. All historical snapshots, trajectories, and sanitized feedback packages live on disk—prompts pass only file paths for on-demand lookup, preventing context bloat across long multi-round runs.

## Experimental Setup & Comprehensive Results

Every run synthesizes **10 tasks × 10 iterations** under a uniform solving contract (**4 CPU, 16 GiB RAM, 24 h/task budget**, isolated verifier container, 1 run per solver per task per round, 0–100 scale where **lower score = harder benchmark**). Infrastructure faults (API errors, container/scheduler failures, missing or truncated trajectories) trigger automatic retries and are never logged as solver errors.

### Core Scorecard Across Four Human-Guidance Tiers & In/Out-of-Loop Models (0–100, Lower = Harder ↓)

| Benchmark & Human-Feedback Regime | Muse-Spark-1.1 (In-Loop Strong ↓) | Muse-Glimmer-30B (In-Loop Weak ↓) | Nemotron-3.5-30B (Out-of-Loop Per-Round ↓) | Claude-Opus-5 (Out-of-Loop Final ↓) | Core Empirical Insight |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **No feedback** (autonomous domain choice) | 90.0 | 84.0 | 80.0 | 98.0 | Saturated in- and out-of-loop; Spark scored 100 in rounds 1–3 |
| **Rebuttal Bench · Coarse-grained** | 84.4 | 83.7 | 81.0 | 83.1 | One-sentence goal barely moves needle (Nemotron even rose) |
| **Rebuttal Bench · Fine-grained** | **43.5** | **51.2** | **39.1** | **65.9** | Massive **32.8–46.5 pt** drop vs. no feedback, transferring out-of-loop |
| **Graveyard Bench · Coarse-grained** | Drop ≤ 13.8 vs. none | — | 75.4 | 90.7 | Marginal drop; remains deeply saturated |
| **Graveyard Bench · Fine-grained** | Large drop vs. coarse/none | — | **52.0** | **84.4** | Out-of-loop Nemotron drops another 23.4 pts; Opus-5 drops 6.3 pts |
| **SilentTrain Bench · Fine (no exec steering)** | 88.1 | 85.6 | 83.8 | — | Stalled >92 in rounds 1–5; final still saturated at 83.8–88.1 |
| **SilentTrain Bench · + Iter 6 Exec Guidance** | **64.2** | **54.2** | **48.8** | — | Pure instantiation guidance cuts another **23.9–35.0 pts** (largest drop out-of-loop) |

### Four Core Empirical Findings

1. **Neither Full Autonomy Nor One-Sentence Coarse Goals Break Saturation**: Without human guidance, held-out `Claude-Opus-5` hit an astonishing **98.0**, in-loop `Muse-Spark-1.1` scored **100.0** for 3 consecutive rounds, and quality checks repeatedly failed; giving only a one-sentence pre-proposal prompt (Rebuttal Coarse) virtually tied no feedback (Glimmer 83.7 vs. 84.0; Nemotron 81.0 vs. 80.0).
2. **Fine-Grained Specs + Curated Primary Grounding Corpora Are the #1 Difficulty Lever**: Holding models and loop fixed, supplying detailed task specifications plus curated read-only primary corpora immediately slashed scores by **28–46.5 points** across all 6 benchmark–solver pairs (on Rebuttal, Spark fell 90.0 → **43.5**, Nemotron 80.0 → **39.1**, Opus-5 98.0/83.1 → **65.9**), proving **upfront primary material curation** shapes benchmark ceilings far more than extra iteration rounds.
3. **Pure-Instantiation Steering Breaks Mid-Loop Plateaus (SilentTrain Iter 6 Fork)**: Even with fine-grained specs and rich repo corpora, SilentTrain stalled above `Muse-Spark > 92` across rounds 1–5. At round 6, holding agent, construct, and grounding corpus strictly fixed, the team forked a branch adding just **3 pure engineering instantiation rules**:
   - (1) Elevate tasks into **multi-hour long-horizon jobs** (not second-scale toy scripts);
   - (2) Build workspaces from **full real repository source files** in grounding (banning simplified excerpts);
   - (3) Replace easily gamed weak deterministic checkers with **behavioral tests targeting the original silent bug**.
   Those 3 engineering rules alone—without altering *what* was measured—slashed scores across all three models by **23.9 pts (Spark 88.1→64.2), 31.4 pts (Glimmer 85.6→54.2), and 35.0 pts (Nemotron 83.8→48.8)**.
4. **Difficulty Gains Generalize Cleanly Out-of-Loop, Ruling Out Adversarial Overfitting**: Both out-of-loop models (`Nemotron-3.5-30B` and `Claude-Opus-5`), which never entered the feedback loop, mirrored the exact drops and rankings of in-loop probes (with Nemotron recording the steepest 35.0-point drop under SilentTrain execution steering), confirming genuine scientific/engineering difficulty rather than Muse-specific quirks.

## Common Synthesis Pathologies, Case Dissections & Limitations

### Three Subtle Failure Modes Most Often Committed by Automated Benchmark Builders (`fig4.svg` First-Hand Audit Log)

The five-axis quality reviewer caught three severe synthesis pathologies completely invisible from solver scores alone:
1. **In-Asset Answer Leakage (Disguising a Leaked Task as an "Easy Construct")**: In an early Rebuttal Bench round, the proposer left a smoking-gun note on line 12 of `task-001/supplementary.md`—supposedly a neutral evidence table—reading *`Note: This table does NOT include MViT-B or Uniformer-B as requested.`*, handing away the exact deflection answer and driving baselines to ceiling scores.
2. **Recycling Textbook Memorization Bugs**: In early SilentTrain iterations, the proposer defaulted to `task-001 missing zero_grad` and `task-002 drop_last zero-batch`—classic StackOverflow beginner bugs solved effortlessly via pretraining recall (Glimmer 0.875–1.0, Spark 1.0), destroying discrimination.
3. **Bogus Grounding / Redirect Homepage Masquerading as a Textbook Chapter**: One submission registered `Source-004` in its manifest as *Causal Inference Book Chapter 6 - Confounding* (pointing to a Harvard causal inference URL), yet inspecting the saved local file `sources/causal_book_epi_ch6.html` (SHA-256 `c5ba7e61...`, 289,002 bytes) revealed a redirected **Harvard Chan School of Public Health homepage HTML** (`Home | Chan School of Public Health`) containing zero Chapter 6 tables!

Iteration curves further validate ratchet rollback: in Rebuttal fine-grained runs, round 5 posted the lowest score so far (**47.4**) yet failed `feasibility`, prompting automatic rollback to round 3 and branching cleanly into the winning round 8 (**43.5 with all 5 axes passing**); conversely, under No feedback, Spark scored **100.0** across rounds 1–3 while failing all 5 quality axes in round 1 and 2 axes in round 3, passing all 5 for the first time only in round 4.

### Limitations & Boundaries

1. **Small Sample Size & Steep Construction Compute**: 10 long-horizon tasks per benchmark (up to 24 h/task × 10 rounds × multiple solvers + 5 concurrent reviewers) carry steep compute cost and high 10-task mean variance;
2. **Un-Trained Proposer**: Evaluates pure inference-time looping without RL-training proposers to widen the "benchmark-authoring vs. solving" gap or meta-optimizing the construction harness itself;
3. **Scientific Taste Does Not Yet Emerge Autonomously**: Without human topic selection and primary corpus curation, even benchmarks passing all five quality axes still saturate at 80–98—showing current agents lack autonomous high-level taste for what scientific questions are worth hardening;
4. **Same-Family Self-Review Risk**: Proposer, Answer Judge, and all five Benchmark Quality Judges ran on `Muse-Spark-1.1`, risking shared intra-family blind spots.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Focus Human Expert Leverage on Curated Read-Only Grounding Corpora + Fine-Grained Specs—Never One-Sentence Prompts
- **Anchoring Evidence**: A one-sentence pre-proposal brief ("evaluate paper rebuttals") performed virtually identically to full autonomy (held-out Nemotron 81.0 vs. 80.0), whereas mounting human-curated read-only primary corpora (transparent peer reviews, clinical reversals, real silent-bug repos) with detailed operationalization specs immediately delivered a **28–46.5 point** jump in true difficulty.
- **Implementation Guidance**: Do not burn expert hours hand-writing 100 individual prompts, nor starve agents with a one-line slogan. The highest-leverage human–agent split assigns domain experts to **curate rich primary/negative-result source pools (pinned read-only with SHA-256) + specify core dimensions, counterintuitive traps (authority bias, weak substitutes), and banned shortcuts**, delegating large-scale instantiation, asset packaging, and multi-round hardening to the synthesis loop.
- **Applicability & Pitfalls**: Not every domain enjoys public negative-result repositories (like ClinicalTrials or OpenReview); in proprietary verticals (internal architecture decisions or closed production faults), initial corpus collection and sanitization still require substantial human effort.

### 2. Deploy the "Three-Pronged Pure-Instantiation Lever" to Break Mid-Loop Synthesis Plateaus (Long Horizon + Full Repos + Behavioral Tests)
- **Anchoring Evidence**: SilentTrain stalled above 92 across rounds 1–5 not because silent training bugs are easy, but because builder agents exhibit **instantiation laziness**—defaulting to minute-scale excerpted toy scripts with weak checks. Injecting 3 pure engineering directives at round 6 ("multi-hour horizon + full repo source files + behavioral tests") cut scores by another **23.9–35.0 points**.
- **Implementation Guidance**: Embed an automated **Stall Breakpoint** (mirroring Appendix A.4 Component C) into multi-round synthesis loops whenever minimum scores plateau for 2–3 consecutive rounds. At each pause, humans need not change domains—audit whether intermediate tasks collapsed into **short toy excerpts + memorized textbook bugs + superficial assertions**, and inject concrete substrate and behavioral-testing constraints to restart the difficulty curve.
- **Applicability & Pitfalls**: Forcing multi-hour horizons and massive repos multiplies solver cost and container build failures; follow SilentTrain's discipline of **isolating one genuine defect inside clean workspace/recording scaffolds (`setup_workspace.sh` / `run_and_record.sh`)** so real complexity never degenerates into messy environment friction.

### 3. Put Builder Agents Inside Hard Engineering Guardrails: Immutable Scaffolds + Zero-Exec Submission Contracts
- **Anchoring Evidence**: Stripping proposer model/execution access, asserting byte-exact immutability of protected verifier scaffolds, banning regex/phrase/word-count criteria, locking criterion IDs, and rejecting partial writes (prompt changed without updating ground truth) eradicated structural decay and gaming shortcuts at zero compute cost.
- **Implementation Guidance**: Never hand a synthesis agent write permissions over the entire task directory including verifier plumbing! Keep **judge templates, base container specs, verifier routing, and aggregation logic as harness-owned read-only files**, gated after every commit by zero-execution static checks (quotas, permissions, no symlinks, static reference compilation, coupled ground-truth edits)—pairing cleanly with [AgenticRL-Bench](./agenticrl-bench.md)'s environment-clue lint.
- **Applicability & Pitfalls**: Overly rigid scaffold locks can block novel programmatic verifiers; strike a balance by exposing several harness-protected verifier plugin templates (pure rubric, pure unit test, SilentTrain-style hybrid regression + log audit) that agents populate safely without mutating framework internals.

### 4. Drive Multi-Round Evolution with a "Quality-Gated ∧ Hardest-Parent" Ratchet + Disk-Backed Sanitized Memory
- **Anchoring Evidence**: Rebuttal fine-grained round 5 hit a new low of 47.4 yet failed `feasibility`; the ratchet cleanly rejected it, rolled back to round 3, and produced the all-passing 43.5 winner in round 8—while persisting frozen snapshots, trajectories, and verdicts on disk for path-based lookup prevented 10-round context overflow.
- **Implementation Guidance**: Never feed round $t-1$ blindly into round $t$. Implement a **directed version-tree ratchet** that promotes parents strictly from checkpoints satisfying `all quality/solvability hard gates ∧ best difficulty score`, while keeping rejected branches on disk as read-only negative history (combining naturally with epistemic graph memory in [AutoAutoResearch](./autoautoresearch.md)).
- **Applicability & Pitfalls**: Early runs can fail quality gates for several straight rounds (as in No feedback rounds 1–3); always define an explicit `repair` fallback branch (as in Appendix A.4) so the ratchet never deadlocks for lack of a qualified parent.

### 5. Mandate "$\ge 3$ Substantively Distinct Operationalizations" Upfront to Curb Shallow Textbook Clones
- **Anchoring Evidence**: Without forced upfront divergence, builder agents immediately gravitate toward pretraining clichés (`missing zero_grad`, `drop_last`); Stage 1-B's requirement to design and compare at least 3 distinct operationalizations before coding drove deeper constructs (such as Rebuttal's Round-2 reviewer authority-bias trap and Graveyard's zombie hypotheses).
- **Implementation Guidance**: Insert a mandatory **"design review before task authoring"** artifact at the front of synthesis workflows, requiring builders to contrast multiple task interaction shapes, anti-memorization distractors, and information-asymmetry structures while explicitly blacklisting cliché textbook/interview tropes.
- **Applicability & Pitfalls**: Models can game prose comparisons by presenting three cosmetically renamed copies of one idea; verify genuine operational diversity during front-end review or human spot checks.

### 6. Strictly Separate Infrastructure-Fault Retries from Model Failures to Protect Difficulty Signal-to-Noise
- **Anchoring Evidence**: Appendix A.2 automatically classifies API errors, container/scheduler failures, and missing/truncated trajectories as infrastructure events to retry—never scoring them as 0—preventing proposers from mistaking broken-container zeros for "super-hard tasks" and evolving down corrupted paths.
- **Implementation Guidance**: Inside every closed-loop synthesis probe layer, enforce strict separation between **`INFRA_ERROR` (retry, exclude from score)** and **`MODEL_FAILURE` (true low score)**, explicitly certifying in proposer feedback summaries that only valid completed runs are included.
- **Applicability & Pitfalls**: Badly authored tasks themselves can trigger OOMs or hangs; cap per-task retries (e.g., 3 tries) and escalate persistent infrastructure faults back to task repair rather than looping infinitely.

## References & Provenance

- **Full Technical Report (Section 1 + Appendices A & B Deep Read)**: *Aligning Autoresearch: Co-Improvement between Agents & Humans* — [arXiv:2610.38882](https://arxiv.org/abs/2610.38882) (full HTML verified)
- **Official Blog Post (Full Deep Read)**: [AutoBenchmark: benchmark creation & the role of humans (Meta RAM)](https://facebookresearch.github.io/RAM/blogs/autobench/)
- **Open-Source Repository & Figure Text Verification**: [facebookresearch/RAM](https://github.com/facebookresearch/RAM) (including `projects/autobench/README.md` and verbatim reviewer cases in `fig4.svg`)
- **Source Collection Backlink**: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- **Verification Scope**: Directly read the full HTML of `arXiv:2610.38882` covering Section 1, Appendix A (Stages 1-A–1-F, 2-A–2-B, 3-A–3-C, and Appendix A.4 engineering details), Appendix B (complete `task-001` prompts and Reward Kit grading specs across all three benchmarks), the official blog post, `projects/autobench/README.md`, and all three verbatim LLM reviewer annotations in `fig4.svg`.
