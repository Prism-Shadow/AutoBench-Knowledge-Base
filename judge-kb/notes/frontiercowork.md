---
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
tags:
- Solvability & Grader Self-Checks
- Open-Ended & Deliverable Grading
- Task Authenticity & Anti-Leakage
category: 07-cowork-multi-turn-benchmark
one_liner: 120-task 6-domain benchmark ensuring trustworthy verification via 6 gates, four-way verifier self-checks, live-formula perturbation, and active VLM auditing.
links:
  paper: https://arxiv.org/abs/2611.41685
  code: https://github.com/nf202/FrontierCowork
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

**English** | [中文](./frontiercowork.zh.md)

> **Executive Summary**: Released by Tsinghua University (November 30, 2026), **FrontierCowork** (`arXiv:2611.41685`) is a 120-task professional collaborative work benchmark spanning six domains (Office, Communication, Research, Engineering, Business, and Media) and 21 task types, averaging 3.9 spatiotemporal cowork challenges per task. From an evaluation and verification engineering standpoint, its centerpiece contribution is a paradigmatic **"deliverable-native domain verification + six release gates"** architecture: five of six domains rely entirely on **hidden programmatic verifiers** inside physically isolated containers—Office perturbs inputs **in place inside LibreOffice and recalculates live formulas** to defeat hardcoded numbers; Engineering replays deliverables through native toolchains while enforcing **checkpoint hash receipts** against baseline tampering; Communication applies normalized row matching with **blank-for-unknown anti-hallucination** and an **unmatched-row denominator penalty**; Business evaluates stages independently without early termination—reserving blind VLM review solely for Media's unscriptable visual/design dimensions (where the judge must **actively render verification frames and open-edit-save-reopen native project files**). Crucially, every single one of the 120 tasks must pass **six expert construction gates** before release, highlighted by the **Completeness Gate** banning hidden unwritten rules and the four-way **Verifier Validity Gate** (reference = 100%, null submission = 0%, permitted equivalents pass, deliberately corrupted variants fail).

## 1. Motivation & Core Grading Pain Point: Trustworthy Verification of Open Professional Deliverables

Existing professional and office agent benchmarks (e.g., GDPval, APEX-Agents, Claw-Eval, CLE) have long been trapped between two flawed grading extremes:
- **Uncalibrated subjective scoring**: Passing open-ended spreadsheets, reports, slide decks, or coordination logs to ad-hoc human preference or black-box LLM-as-a-Judge is non-reproducible and easily fooled by visually polished deliverables that quietly hardcode static numbers or miss hidden constraints.
- **Unchecked brittle scripts**: Even benchmarks writing programmatic verification scripts rarely audit whether those scripts unfairly reject valid equivalent outputs (false negatives), accept cleverly corrupted shortcuts (false positives), or covertly grade unwritten obligations never stated in the visible task materials (echoing the rigorous agent-benchmark checklist of Zhu et al. 2025 cited by the authors).

FrontierCowork answers this systematically: **every task pairs its brief with an explicit Acceptance Contract and declared Permitted Equivalent Outputs during authoring**; runtime execution physically isolates the agent from the verifier inside Harbor containers ($\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$, $r = V(s_T, h_T) \in [0, 1]$); six tailored domain verification protocols match each deliverable's physical and logical structure; and six expert gates audit every task, reference solution, and verifier prior to publication.

## 2. Six Expert Construction Gates: Pre-Release Quality Checkpoints for Grader Credibility

A defining Judge-engineering strength of FrontierCowork is translating its four benchmark principles (Realism, Reproducibility, Verifiability, and Fairness across systems) into **six veto-powered expert construction gates** that every one of the 120 tasks must satisfy before admission (Section 2.3):

| Gate | Target Property | Concrete Procedure & Hard Passing Bar | Classic Benchmark Pathology Blocked |
| :--- | :--- | :--- | :--- |
| **1. Authenticity Gate** | Transparent provenance & synthetic event tagging | Log complete provenance for all real public source materials; explicitly mark any injected approval, budget cut, or correction event as `constructed` | Prevents synthetic fabrications from masquerading as ground-truth data; guarantees auditable provenance |
| **2. Challenge Presence Gate** | Non-inflated challenge labels | For every tagged spatiotemporal challenge, build a simplified counterfactual variant (blank start, single merged file, upfront full prompt, text replacing images) and confirm removing it clearly simplifies the task | Eliminates fake "long-horizon" or "multimodal" labels |
| **3. Completeness Gate** | **Zero hidden unwritten obligations** | Audit **every single hidden verifier check** and **permitted equivalent** to prove it is derivable from the brief, contract, or stage-visible materials (rules may be scattered across files for the agent to discover, but verifiers may never smuggle extra unstated duties) | **Directly kills the #1 source of false negatives in public benchmarks—secret author pet peeves** |
| **4. Solvability Gate** | Feasible task & realistic budget | Verify the reference solution runs to completion and produces passing deliverables within the assigned time/stage budget using **only agent-visible inputs and tools** | Eliminates unsolvable tasks caused by missing permissions, broken dependencies, or impossible budgets |
| **5. Verifier Validity Gate** | **Bidirectional grader self-check (4-way)** | Enforce four mandatory tests: ① reference solution scores 100%; ② untouched null submission scores 0%; ③ **permitted equivalent outputs must pass**; ④ **deliberately corrupted negative variants must fail**; multi-stage verifiers must pass **per-stage independently** | Simultaneously suppresses grader **false negatives (killing equivalents)** and **false positives (waving bad hacks through)** |
| **6. Reproducibility Gate** | Deterministic init & physical isolation | Pin container images by content digest and guarantee byte-identical initial state across runs; physically isolate `tests/`, `solution/`, and `private/` from the agent container and execute verification in a separate container | Blocks environment drift and agent cheating via test/oracle snooping |

## 3. Deliverable-Native Domain Verification Architecture (5 Programmatic Domains + 1 Active Forensic VLM Domain)

FrontierCowork rejects both blanket Pass/Fail scripts and blanket LLM judging across six vastly different artifact families, designing verification protocols tightly matched to each domain's deliverable semantics (Section 2.5 & Appendix B.3):

```text
                       [Agent terminates; collect final state s_T and history h_T]
                                                 │
                   [Switch to a completely separate hidden Verifier container (physical isolation)]
                                                 │
   ┌─────────────┬──────────────┬────────┴────────┬──────────────┬─────────────┐
   ▼             ▼              ▼                 ▼              ▼             ▼
[Office 22]  [Eng. 16]     [Research 16]    [Comm. 26]     [Business 20]  [Media 20]
Native app   Native tool    Mostly all-or-   Per-round snap Independent    Blind VLM review
open + in-   replay (sim /  nothing binary;  normalized row checks across  (GPT-6.1 Sol)
place input  CAD / build)   some pass-ratio  matching +     3–16 stages    + active frame
perturbation + checkpoint   (undecidable     blank-only-    (failed stage  rendering
& live rec.  hash lock /    dropped from     matches-blank  never halts    + open/edit/save/
(Binary 0/1) frozen end     denom); final-   + extra rows   later stages)  reopen editability
             (Binary 0/1)   stage score      in denom       (Stage mean)   test (Continuous)
                            (0/1 or cont.)   (Round mean)
```

### 3.1 Anti-Cheating & Anti-False-Negative Mechanics Across the Five Programmatic Domains

1. **Office (22 tasks, single-stage, binary Pass/Fail) — In-Place Input Perturbation Destroys Hardcoding**:
   - Inspecting static cached cell values cannot distinguish a true dynamic spreadsheet model from dead numbers computed in Python and pasted in. Office verifiers open the submitted workbook inside native software (such as LibreOffice), **perturb input cells in place and trigger live formula recalculation** to verify that outputs respond according to contract logic, while also checking numerical tolerances, structure, formatting, and protected regions (preventing damage to inherited work). Passing all contract checks scores 1; otherwise 0.
2. **Engineering (16 tasks, single-stage + Operator events, binary Pass/Fail) — Native Toolchain Replay + Hash Receipts**:
   - Replays submitted engineering artifacts inside native toolchains (layout flows, EnergyPlus simulators, CAD kernels, build systems). Crucially, it enforces **checkpoint file-hash receipts** and **final-state immutability**: if a frozen checkpoint draft is overwritten later, or the workspace mutates after final replay, the task immediately scores 0.
3. **Research (16 tasks, 1–2 stages, programmatic) — Undecidable-Item Exclusion + Final-Stage Override**:
   - Most tasks use all-or-nothing binary pass/fail; select multi-check tasks compute the fraction of passing checks, excluding any check explicitly marked undecidable from submitted evidence out of the denominator. For two-stage research tasks (e.g., revising a paper after peer-review metric replacement), the verifier **scores only the final stage rather than averaging both stages**, because the final deliverable must completely supersede and qualify prior claims.
4. **Communication (26 tasks, 5–9 rounds, continuous row-level matching averaged over rounds) — Rewarding Honest Blanks & Penalizing Extra Rows**:
   - **Hard round gate**: Each round must save structured ledger snapshots *and* a handoff brief of **at least 200 characters**; missing either yields 0 for that round.
   - **Anti-FN type-aware normalization**: Primary keys are matched after normalizing case, whitespace, and declared aliases. Fields compare via typed comparators: enums ignore case and declared synonyms; numbers compare numerically; timestamps normalize to UTC instants; names/text normalize via alias tables; commit hashes match by prefix.
   - **Tiered credit & anti-hallucination**: Exact match across all fields earns **1.0**; matching all *critical fields* while differing on non-critical fields earns **0.5**; missing or duplicate rows earn 0. Crucially, unknown fields are represented as blank, and **blank matches only a blank reference value**—explicitly rewarding honest abstention over fabricated guesses.
   - **Anti-recall-spamming denominator penalty**: Every submitted row failing to match any reference row increments the denominator by 1:
     $$\text{Score}_{\text{round}} = \frac{\text{Credit Earned}}{N_{\text{ref}} + N_{\text{unmatched}}}$$
     The task score is the arithmetic mean across all rounds.
5. **Business (20 tasks, 3–16 stages, per-stage Pass/Fail mean) — Non-Early-Stopping Continuation**:
   - Each stage runs an independent verifier over analysis workbooks, handoffs, and persistent ERP records (1 if all checks pass, else 0). To prevent a single early mistake at stage 2 of a 16-stage workflow from wiping out evaluation signal across the remaining 14 stages, **a failed stage does not terminate execution**; the agent proceeds through subsequent stages and can still earn credit, with the final score equal to the mean across stages.

### 3.2 Minimalist Blind VLM Auditing with "Active Forensics" in Media (20 Tasks)

The paper applies a strict **minimalist model-judging discipline**: restricting model evaluation solely to unscriptable visual/narrative craftsmanship in Media while refusing to turn it into superficial "glance-at-a-screenshot" grading:
- **Anchored 5-Dimension Rubric**: Each task defines 5 dimensions scored 0–3 (normalized out of 15, anchored at `1 = usable`, `2 = solid professional quality`, `3 = concrete added value beyond a strong result`). **Strictly 1 of the 5 dimensions must grade fidelity to the brief and source facts (`factual fidelity`)**, with the remaining dimensions assessing visual polish/completeness, native project editability, and audience/narrative communication.
- **Full Blindness & Context Isolation**: All Media tasks are graded by **GPT-6.1 Sol (high reasoning effort)** in a fresh isolated session per submission, hiding system identity and all other scores. The judge receives the brief, rubric, general art-quality guidelines, evaluation contract, agent-visible source materials, and read-only copies of deliverables.
- **Active Forensic Tool Use (Not Static Image Prompting)**: Rather than passively reading exported files, the judge **actively renders inspection frames from deliverable copies (e.g., extracting timestamped video frames)** and **personally executes an "open native project copy → edit → save → reopen" smoke test** to verify true editability. Missing, blank, or unopenable outputs (including rendering timeouts) automatically score 0. Interrupted judge sessions allow at most one retry.

### 3.3 Fair Execution, Infrastructure Error Exclusion & Six-Domain Equal Weighting

- **Timeout vs. Infra-Failure Boundary**: Exhausting the task budget without submitting or delivering corrupted files counts as 0; node crashes, container launch errors, and other **infrastructure failures are excluded from scoring and rerun until a valid trial completes**, guaranteeing complete valid scores for all 10 systems across 120 tasks.
- **Equal-Weighted Aggregation**: Domain scores $\bar{S}_d = \frac{1}{|\mathcal{T}_d|}\sum_{t\in\mathcal{T}_d} S_t$ are averaged equally across all 6 domains so 26-task Communication never masks 16-task Research or Engineering. Simultaneously, Section 3.2 transparently cautions readers that raw cross-domain magnitudes reflect differing scoring granularity (strict binary Pass/Fail vs. continuous row matching vs. 15-point rubrics) and must be interpreted accordingly.

## 4. Empirical Performance: How Each Verifier Surfaces Concrete Model Weaknesses

### 4.1 Per-Domain Scores & Spread Across 10 Frontier Systems (Table 2)

| System (Harness) | Overall | Office (Binary) | Comm. (Row Match) | Research (Mostly Bin.) | Eng. (Bin.+Replay) | Business (Stage Mean) | Media (Blind VLM) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6.2 Astra** (Codex) | **58.2** | **59.1** | **44.4** | **73.3** | **62.5** | **57.0** | **53.0** |
| **Claude Opus 5.5** (Claude Code) | 49.5 | 54.5 | 33.0 | 67.0 | **62.5** | 49.4 | 30.3 |
| **Claude Fable 5.1** (Claude Code) | 44.9 | 36.4 | 28.8 | 62.0 | 50.0 | 46.9 | 45.3 |
| **Claude Sonnet 5.5** (Claude Code) | 41.8 | 36.4 | 31.6 | 61.8 | **62.5** | 33.9 | 24.3 |
| **DeepSeek V4.1 Flash** (Claude Code) | 39.7 | 31.8 | 24.0 | 56.2 | 56.2 | 30.4 | 39.3 |
| **Tencent Hy4** (Claude Code) | 30.5 | 22.7 | 10.0 | 49.0 | 50.0 | 30.9 | 20.0 |
| **Kimi K3.1 Pro** (Claude Code) | 30.2 | 18.2 | 27.3 | 55.2 | 37.5 | 25.1 | 17.7 |
| **GLM-5.3 Flash** (Claude Code) | 27.6 | 18.2 | 21.4 | 47.4 | 25.0 | 30.9 | 22.7 |
| **Doubao Seed Evolving** (Claude Code) | 25.4 | 18.2 | 13.8 | 19.9 | 50.0 | 30.9 | 19.3 |
| **Qwen3.8 Max** (Claude Code) | 18.1 | 9.1 | 10.6 | 25.0 | 25.0 | 23.7 | 15.3 |
| *10-System Mean / Range* | *36.6 / 40.1* | *28.6 / 50.0* | *24.5 / 34.4* | *51.7 / 53.5* | *48.1 / 37.5* | *36.0 / 33.3* | *28.7 / 37.7* |

### 4.2 Fine-Grained Subdomain & Deliverable-Integrity Insights (Appendix C.2 & Table 5)

- **Summary of Six-Domain Verification Paradigms (Table 5)**:

| Domain (Tasks) | Core Deliverables | Workflow Structure | Grading Paradigm & Aggregation Rule |
| :--- | :--- | :--- | :--- |
| **Office** (22) | Spreadsheets, docs, slide decks | Single-stage | Native app in-place input perturbation & live formula recalculation; all-or-nothing binary Pass/Fail |
| **Communication** (26) | 5 structured ledgers, ≥200-char handoff brief | 5–9 rounds | Normalized row matching + blank-only-matches-blank + unmatched rows in denominator; round mean |
| **Research** (16) | Tables, reports, plots, migrated pipelines | 1–2 stages | Mostly binary, some check pass-ratio (undecidable excluded from denominator); multi-stage takes final stage |
| **Engineering** (16) | Repaired artifacts, release/hold decisions | Single-stage + Operator events | Native toolchain replay + checkpoint hash locks + post-replay immutability; all-or-nothing binary |
| **Business** (20) | Analysis workbooks, handoffs, ERP records | 3–16 stages | Per-stage independent Pass/Fail without early stopping; stage mean |
| **Media** (20) | Editable native project, rendered export media | Single-stage | GPT-6.1 Sol (high) blind review (5 dims × 0–3 + active frame rendering & edit-save-reopen test); continuous |

- **Sub-Domain Difficulty Inside Communication Exposes "Granular Continuous Revision" Bottlenecks**: Within Communication, **Deal coordination (C1)**—tracking a single intricate transaction across a long email archive—is the hardest subtype with a 10-system mean of just **21.3** (Astra: 41), substantially tougher than cross-project **Commitment tracking (C3, 27.1)** and open-source **Release coordination (C2, 29.9**; Astra: 48). C1 forces agents to decompose each email into fine-grained ledger records and continuously overwrite earlier states in later rounds, maximizing exposure of stale structured fields.
- **Intact Openable Delivery in Media Acts as a High-Signal Hard Gate**: Because Media automatically zeroes missing, empty, or unopenable outputs (including rendering timeouts), non-completion separates systems sharply—Fable, DeepSeek, GLM, and Opus fail to deliver usable outputs on at most **≤2 of 20 tasks**, whereas Sonnet, Astra, Doubao, Kimi, Hy4, and Qwen fail on **4–7 tasks** (usually running out of time during rendering). In the largest subtype, video/motion production (M1, 13 tasks), Astra and Fable reach 47–48 and Opus/DeepSeek reach 40–41, while Doubao, Hy4, Qwen, and Kimi stall at 11–22—proving that judging intermediate project scaffolding without mandating rendered, openable final media would conceal massive end-to-end execution gaps.

### 4.3 Four Subtle Failure Modes Caught by the Verifiers (Empirical Case Proof)

1. **Communication Field-Level Matching Catches "Updated Text Note, Stale Structured Field"** (`cd036`): In Round 9, Opus and Sonnet recorded a newly reopened legal issue inside free-text notes while leaving structured status fields frozen at Round 5 values (leaving 5 and 9 stale records across 37 updates, respectively). A coarse LLM judge reading summary text would easily issue a false pass, whereas exact field-level row matching caught the downstream machine-filtering failure cleanly.
2. **Media's Mandatory Factual-Fidelity Dimension + Page-by-Page Source Comparison Punctures "Openable & Self-Checked `0 missing`" Illusions** (`streets_team_reading_edition`): Every analyzed system exported an openable PDF passing native edit-save-reopen tests, and Kimi's own script reported `0 missing`. Yet page-by-page comparison against the source PDF caught Opus scrambling a 3-column layout (score 20), Sonnet slicing off parking dimension bars (score 53), Kimi swapping photos and captions on 6 pages (score 20), and DeepSeek dropping final rule lines (score 20)—resulting in **8 of 10 systems scoring 0 on factual fidelity**.
3. **Engineering Checkpoint Hash Receipts Catch "Last-Second Over-Eager Rerun Corrupting Frozen Baseline"** (`engineering 33`): GLM calculated the exact revised cost (\$8.306) and confirmed all 28 file hashes matched at minute 8.1, yet 18 seconds later reran the draft build, overwriting 15/28 frozen files while repeating its stale earlier log. Any grader checking only final cost would wrongly award 100; checkpoint hash verification caught it instantly (`Committed draft/request changed`, score 0).
4. **Office Native LibreOffice Perturbation + Cross-Document Consistency Catches "Rationalized Deletion & Verification Typos"** (`CB4-MM-012`): All 8 submitting systems read `0.23` off the EIA flow diagram, yet DeepSeek consciously deleted the outflow item to prevent a "too trivial" zero residual, and Qwen wrote `+BALANCE` in code despite planning a subtraction while its own script falsely self-verified—flipping decision `G06` and contaminating the Word memo, all caught deterministically.

### 4.4 Limitations & Audit Gaps in the Grading Stack

1. **No human alignment or cross-family verification for the Media VLM judge**: Despite careful blindness, fresh contexts, and active frame/edit testing, all 20 Media tasks rely on a single closed-source model (**GPT-6.1 Sol high**). The paper reports neither inter-rater agreement against human designers (e.g., $\kappa$ or ICC) nor a cross-family audit testing whether it favors its sibling model **GPT-6.2 Astra** (which leads Media at 53.0)—a clear gap contrasted against contemporaneous [FrontierPhysics](./frontierphysics.md)'s explicit dual-family judge re-scoring.
2. **No statistical uncertainty bounds from single runs**: Each system ran once per task across 120 tasks without multi-run variance or cluster-bootstrap confidence intervals, leaving 1–3 point margins (e.g., Tencent Hy4 30.5 vs. Kimi 30.2) statistically unquantified.
3. **Unnormalized scoring strictness across domains**: Office and Engineering enforce binary 0/1 all-or-nothing grading while Communication and Media award continuous partial credit; equal-weighting prevents task-count dominance but still penalizes minor errors far more harshly in binary domains than continuous ones.

## 5. Takeaways for Evaluation & Auditing (Judge)

### 5.1 Institutionalize "Completeness Gate + Four-Way Verifier Self-Check" as a Mandatory Dataset Release Bar
- **Evidence from the work**: FrontierCowork gates all 120 tasks through 6 checks—most notably the **Completeness Gate** (every hidden assertion and permitted equivalent must trace back to visible task materials) and the **Verifier Validity Gate** (reference = 100%, null submission = 0%, permitted equivalents pass, deliberately corrupted variants fail—checked independently at every stage).
- **How to operationalize in AutoBench**: Upgrade dataset QA beyond weak two-point smoke tests ("Oracle passes + empty fails") to **auditable four-way self-checks plus contract traceability**:
  1. Require every `verifier` assertion to tag its exact `instruction.md` / contract clause ID in metadata or comments, enabling automated detection of "untraceable secret requirements";
  2. Construct at least 1 **valid equivalent variant** (alternative formatting, synonym enum, valid alias, equivalent formula) to test Anti-FN alongside 2–3 **targeted corruption/shortcut variants** (hardcoded values, unsynced sibling files, injected spam rows) to test Anti-FP; gate release strictly on passing all four.
- **Boundaries & pitfalls**: Never let the same LLM that wrote the verifier casually fabricate "corrupted variants" (it tends to make trivially obvious value swaps); build negative test generators from domain-specific cheating catalogs (hardcoded cells, overwritten protected files, falsified logs).

### 5.2 Block Static-Artifact Cheating with "In-Place Input Perturbation Replay" and "Checkpoint Hash Locks"
- **Evidence from the work**: Office verifiers mutate input cells inside LibreOffice to verify live formula recalculation (killing Python-computed hardcoded constants), while Engineering verifiers lock 28 draft files with hash receipts (catching GLM's last-second baseline overwrite).
- **How to operationalize in AutoBench**:
  - For spreadsheets, reproducible scientific pipelines, or parametric config/modeling deliverables, equip Judges with a **Dynamic Perturbation Replayer** that perturbs 1–2 key input parameters/cells on a copy, reruns the native application/pipeline, and verifies expected mathematical/physical propagation;
  - For multi-stage deliverables, versioned updates, or "preserve existing baseline" workflows, compute and seal **SHA-256 hash manifests of read-only assets and frozen drafts** at every checkpoint, verifying byte-level immutability at final grading.
- **Boundaries & pitfalls**: Perturbation replay requires the visible task contract to explicitly mandate "live formulas / recalculable models"—never ambush agents with formula perturbation on tasks that only requested static summaries (which would violate the Completeness Gate).

### 5.3 Adopt "Blank-for-Unknown Anti-Hallucination + Extra-Row Denominator Penalty" for Structured Extraction & Ledger Tracking
- **Evidence from the work**: Communication's verifier pairs type-aware normalized row matching with two high-leverage mechanisms: unknown fields must be left blank (**blank matches only blank**, rewarding honest abstention over hallucination), and every unmatched extra row penalizes the denominator via $\text{credit}/(N_{\text{ref}} + N_{\text{unmatched}})$, while granting 0.5 partial credit when all critical fields match.
- **How to operationalize in AutoBench**: For structured extraction, multi-turn email/meeting tracking, audit logs, and database sync benchmarks, standardize on this **intrinsic precision-recall + honest-abstention formula** instead of coarse LLM summary scoring or recall-only checks. Pair it with explicit per-field typed comparators (UTC timestamps, synonym enums, alias dictionaries, hash prefixes, numerical tolerances) to minimize formatting false negatives without loosening factual rigor.
- **Boundaries & pitfalls**: This scoring rule is highly sensitive to **alias and synonym coverage**—an omitted legitimate alias triggers a double penalty (0 numerator credit *plus* +1 denominator penalty as an unmatched row). Always enrich alias tables from an initial frontier-model pilot sweep before freezing the benchmark.

### 5.4 For Open Visual/Creative Deliverables, Enforce "Minimalist VLM + Active Forensic Tool Use + Mandatory Factual Fidelity"
- **Evidence from the work**: FrontierCowork restricts VLM judging to 1/6 domains (Media) yet engineers it deeply: fresh-context blind review hiding system identities, a mandatory **factual fidelity** rubric dimension (catching 8/10 systems at 0 despite clean exports), and **active tool-use forensics** (rendering timestamped frames and physically executing open → edit → save → reopen on native project copies).
- **How to operationalize in AutoBench**: When grading slide decks, typeset PDFs, videos, 3D scenes, or frontend UIs, move beyond single-shot screenshot scoring toward a **tool-augmented Blind Agent-as-Judge**: (1) run deterministic pre-checks for non-empty, parseable, non-timed-out files; (2) let the Judge actively render deliverables side-by-side against source pages/frames under a heavily weighted (or Blocker-level) **factual fidelity** criterion; and (3) whenever native editability is required (`.pptx`, `.blend`, `.docx`, `.svg`), run an automated sandbox smoke test opening, lightly editing, saving, and reopening a copy.
- **Boundaries & pitfalls**: Do *not* replicate FrontierCowork's sole notable Media gap—**relying on a single same-family VLM judge**! Whenever evaluating GPT models, never use a GPT model as the sole blind VLM judge; audit at least a stratified slice with an independent heterogeneous model family (e.g., Claude / Gemini vision) to report Cohen's $\kappa$ and self-preference deltas alongside human anchor calibration.

### 5.5 Match Long-Horizon Aggregation to Workflow Semantics: Non-Early-Stopping Stage Means vs. Final-State Override
- **Evidence from the work**: FrontierCowork differentiates multi-stage aggregation by task semantics—Business (3–16 stages) continues after stage failures and averages per-stage pass rates to preserve rich signal, whereas Research (2-stage peer-review revision) takes only the final stage score so strong unrevised drafts cannot mask failed revisions.
- **How to operationalize in AutoBench**: Configure multi-stage aggregators strictly by **dependency semantics**: (1) for periodic or sequential operational checkpoints (monthly reconciliations, multi-turn ticket updates), use **non-early-stopping stage averages** so one early slip does not collapse downstream discrimination to zero; (2) for revision/superseding workflows (peer-review rebuttals, final release candidates), use **final-stage dominance or hard final-stage gating** so outdated drafts never inflate scores.
- **Boundaries & pitfalls**: Non-early-stopping graders must explicitly specify and document **state handoff after a failed stage** (whether the next stage inherits the agent's dirty state or receives a clean state patch) so downstream error propagation remains interpretable.

## 6. References & Provenance

- Primary paper: [arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- Open-source code & task packages: [nf202/FrontierCowork](https://github.com/nf202/FrontierCowork) (120 Harbor package layouts, `tasks.csv` annotations, and grading/isolation documentation)
- Collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/08-long-horizon-benchmark.md`](../../Material-Collection/08-long-horizon-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
- Related notes in this KB: [FrontierPhysics](./frontierphysics.md) (complementary cross-family dual-judge $\kappa$ and self-preference quantification), [EvoCowork](./evocowork.md), [OmegaUse-OfficeVal](./omegause-officeval.md)
- Verification scope: Directly fetched and thoroughly read full text of `arXiv:2611.41685v1` including Appendices A–E, plus `nf202/FrontierCowork` repository `README.md` and `tasks.csv`.
