---
title: 'EvoCowork: A Benchmark for Real-World Office Tasks'
short_name: EvoCowork
year: 2026
authors: PKU (OpenDCAI), SYSU, SJTU, MUC, Beihang, USTC (Zhou Liu, Xingyan Chen, Wentao Zhang et al.)
tags:
- Sandbox & Runtime
- Difficulty & Anti-Saturation
- Task Design
category: 07-cowork-multi-turn-benchmark
one_liner: 240-task four-modality containerized Harbor office benchmark revealing that single-modality harness evolution fails to transfer directly to cross-file coordination.
links:
  paper: https://arxiv.org/abs/2610.14828
  code: https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark
---

# EvoCowork: A Benchmark for Real-World Office Tasks

**English** | [中文](./evocowork.zh.md)

> **Executive Summary**: EvoCowork (PKU OpenDCAI et al., 2026-10; repository `CoworkEvoBench` v0.5) is a 240-task, four-modality containerized benchmark targeting realistic office deliverables and **harness-level Recursive Self-Improvement (RSI)**. Keeping underlying model weights strictly frozen, it poses a question central to self-improvement evaluation: **do edits learned by an agent harness from single-modality office feedback (PPT / Word / Excel)—whether playbook rules or runtime code patches—reflect reusable general office workflows or narrow local overfitting, and do they transfer to multi-file Cross-office coordination requiring cross-document consistency and native editability?** Reconstructed from 11 license-compatible public upstream sources into 240 self-contained Harbor 0.21.0 task packages (59 deduplicated families, 625 input files, 532 required deliverables), the benchmark enforces **Leakage Connected Components (Leakage Groups)** across a four-way split (`Feedback(90) / Selection(30) / Final ID(60) / Final OOD Cross-office(60)`) and calibrates difficulty empirically via a frozen three-harness panel. Even the best static pairing—GLM 5.3 + Claude Code—scores only **42.25** overall (**30.62** on Cross-office). On a shared seed harness $H_0$, while ACE and AHE lift in-domain single-modality scores by **+4.90 / +2.64**, Cross-office shifts by only **+0.03 / -1.72**—and AHE burns **4.6×** more updater tokens only to crash in **25.8%** of final runs due to an untested `content.split("\n")` exception on list-typed messages, starkly exposing both single-domain overfitting and the fragility of code-level self-evolution.

## 1. Motivation & Core Scientific Question

Real workplace deliverables are rarely isolated single-file edits: an analyst updates an Excel model, writes the reconciled figures into a Word report, and distills the narrative into an executive PPT deck. Such "Work-Centered" workflows impose three simultaneous hard requirements on deliverables: **factual accuracy**, **native file editability** (retaining live formulas, native tables, and chart objects rather than pasted screenshots or hardcoded constants), and **cross-file consistency**.

Existing benchmarks exhibit two clear structural gaps along this axis:

- **Conventional office benchmarks** (OSWorld, OfficeBench, PPTArena, SpreadsheetBench, TheAgentCompany, [OmegaUse-OfficeVal](./omegause-officeval.md), etc.) measure static capability without controlled three-way evolution splits or harness-revision evaluation protocols.
- **Existing harness self-improvement benchmarks** (HarnessOpt-Bench, Evo-Bench, HarnessDev, etc.) check held-out generalization yet omit fine-grained inspection of multi-file coordinated deliverables and native editable file structures—allowing a single headline mean gain to mask "in-domain gain paired with cross-file stagnation or regression."

EvoCowork addresses both gaps through a **four-modality balanced matrix + leakage-group-isolated controlled RSI protocol**: all evolution methods see feedback exclusively from single-modality tasks (PPT / Word / Excel), while all 60 Cross-office coordination tasks serve as a compositional OOD holdout evaluated once after freezing the selected revision.

## 2. Benchmark Construction, Upstream Source Reconstruction & Harbor Engineering

### 2.1 Four-Modality Balanced Matrix & Deep Reconstruction of 11 Public Upstream Sources

EvoCowork contains **240** independent tasks balanced equally across four modalities (60 tasks each; static overall score is the unweighted mean), spanning **59 deduplicated task families**, **11 license-compatible open-source origins**, **625 input files**, and **532 required deliverables** (Table 1):

| Modality | Tasks | Deduplicated Families | Upstream Sources | Input Files | Required Deliverables | Typical Deliverables & Core Focus |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Presentation (PPT)** | 60 | 12 | 6 | 105 | 67 | PPTX / PDF; template authoring, layout redesign, visual hierarchy & chart storytelling |
| **Document (Word)** | 60 | 17 | 5 | 107 | 62 | Native editable DOCX; template population, redline review, evidence synthesis & protected-region retention |
| **Spreadsheet (Excel)** | 60 | 22 | 9 | 190 | 60 | Native XLSX; live formula repair/authoring, financial modeling, multi-sheet reconciliation & scenario analysis |
| **Cross-office (Multi-File)** | 60 | 9 | 4 | 223 | **343** | Coordinated multi-format office bundles (avg. 5.7 outputs/task); change propagation & cross-file consistency |
| **Total (deduplicated)** | **240** | **59** | **11** | **625** | **532** | Factual accuracy × native editability × cross-file consistency |

The exact composition across the 11 public upstream sources (Appendix B, Tables A5–A8) is: **OfficeBench (61 tasks: 2 PPT + 46 Word + 8 Excel + 5 Cross-office)**, **AutomationBench (50 tasks: 4 PPT + 4 Excel + 42 Cross-office)**, **OmegaUse-OfficeVal (32 tasks: 17 PPT + 9 Word + 2 Excel + 4 Cross-office)**, **PPTArena (31 tasks)**, **Cowork-Bench (20 tasks: 2 PPT + 1 Word + 8 Excel + 9 Cross-office)**, **SpreadsheetBench-2 sample (19 tasks)**, **Spreadsheet-RL (12 tasks)**, **TheAgentCompany (6 tasks: 4 PPT + 2 Excel)**, **Workspace-Bench-Lite (4 tasks)**, **llm-docx-editing (3 tasks)**, and **FORTE (2 tasks: 1 Word + 1 Excel)**.

Both the paper and repository documentation (`docs/task-spec.md`, `docs/data-governance.md`) emphasize that tasks are **never copied verbatim from upstream prompts**, instead passing through strict four-tier data governance (`raw layer → candidate layer → authoring layer → immutable release layer`) and a per-task reconstruction pipeline:

```text
Raw Upstream Prompts & Files
  └─► 1. License & privacy compliance audit (strip credentials/PII; record exact upstream Commit & License)
  └─► 2. Input file recovery, offline conversion & SHA256 locking (remove mutable SaaS / live web dependencies)
  └─► 3. Convert implicit requests into explicit deliverable contracts (paths, native editable objects & cross-file rules)
  └─► 4. AI-assisted drafting + human per-task verification of Golden solutions & atomic Rubrics (≥6 items), hardening weak upstream graders
  └─► 5. Pos/neg white-box replay + 96-task stratified human QA (192 reviews, α=0.86; all 12 flawed tasks fixed)
  └─► 6. Frozen 3-harness empirical difficulty calibration + Leakage Connected Component splitting + immutable Release Lock
```

Repository governance enforces an ironclad anti-inflation rule: **bulk scripting to fabricate input data, user queries, or Golden deliverables is strictly prohibited**—scripts may perform only downloading, hashing, parsing, and validation, while every task's selection, adaptation, and professional Golden quality require per-task human judgment recorded in `adaptation/README.md` and `metadata/provenance.json`. Furthermore, the team conducted a three-reviewer double-blind human quality audit across **96/240 tasks** (24 per modality—6 per difficulty tier, stratified to cover every upstream source; 192 independent reviews, ordinal Krippendorff's $\alpha = 0.86$, raw pair agreement 92/96), identifying **10 Flag + 2 Reject** cases (7 instruction ambiguities, 5 missing requirements in Golden files), all of which were revised and re-verified prior to release.

### 2.2 Self-Contained Harbor 0.21.0 Container Packaging & Runtime Isolation

Every task is packaged as an independent, offline-reproducible Harbor container bundle supported by `validate-public-tasks`, `freeze_benchmark_release.py --check` (verifying task content locks, split assignments, and leakage metadata), `sync_difficulty_labels.py`, and streaming-friendly JSON/JSONL release manifests:

```text
<modality>/<task-id>/
├── instruction.md          # [Agent-visible] Realistic business request, role context & explicit deliverable contract
├── data/input_files/       # [Agent-visible] Frozen offline input assets (every file SHA256-locked)
├── environment/Dockerfile  # [Controlled image] Pinned office tools & Python dependency versions
├── task.toml               # Harbor compute limits, timeout (600–3,600s), network & grading contract
├── rubric.json             # [Evaluator-only] ≥6 atomic criteria with weights and gate definitions
├── solution/               # [Evaluator-only] Directly editable Golden files & reference scripts
├── tests/                  # [Evaluator-only] Judge entry accepting an explicit candidate-output directory argument
└── metadata/               # Difficulty label, task family & provenance.json lineage record
```

At runtime, Harbor boots an isolated network-disabled container mounting only `instruction.md` and `data/input_files/` and collects declared output directories; Golden files, rubrics, judge internals, split assignments, and peer harness trajectories stay completely outside the agent's writable space.

### 2.3 Multi-Axis Task Taxonomy & Dual-Track Structural + Empirical Difficulty Calibration

`docs/task-taxonomy.md` observes that reporting scores solely by file extension (PPT / Word / Excel) obscures the underlying skills tested. EvoCowork therefore builds a **multi-axis taxonomy**: primary domain → 59 fine-grained task families → `K1–K13` general office competencies (at least 2 tagged per task, spanning fact extraction, provenance tracing, cleaning, live-formula modeling, business judgment, local edit protection, and multi-file dependency propagation) → within-domain structural workflow tiers (`S1–S4 / D1–D4 / X1–X4 / C1–C4`, **explicitly not defined by slide count, row count, or file count**).

**Difficulty tiers (Easy / Medium / Hard / Expert) are assigned strictly via a unified empirical protocol**, using structural workflow tiers only to break boundary ties:

1. **Unified frozen calibration panel**: Run **Sonnet 5** paired with three harnesses—**Claude Code 2.1.251, OpenCode 1.4.14, and OpenHands SDK 1.44.1**—across all 240 tasks (rerunning or excluding infrastructure faults, while scoring valid runs that miss files under the native verifier).
2. **Blended scores & pre-committed 20/30/30/20 quantiles**: For visually graded tasks (all 60 PPT + 36 Cross-office tasks), compute $r_{i,a,s} = 0.7\,r^{\mathrm{det}}_{i,a,s} + 0.3\,r^{\mathrm{vis}}_{i,a,s}$ (all remaining tasks are purely deterministic, $r = r^{\mathrm{det}}$). Taking panel mean $\bar{r}_i$ and empirical difficulty $d_i = 1 - \bar{r}_i$, each modality is cut at pre-committed **20% / 30% / 30% / 20%** quantiles into **12 Easy / 18 Medium / 18 Hard / 12 Expert** (48 / 72 / 72 / 48 benchmark-wide):

| Modality | Panel Mean | Easy (12) Mean | Medium (18) Mean | Hard (18) Mean | Expert (12) Mean | Calibration Profile & Risk Signal |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **PPT** | 37.41 | 97.41 | 37.80 | 16.93 | 7.56 | Clean gradient; 179/180 runs produce valid PPTX |
| **Word** | 38.60 | 86.90 | 58.83 | 11.91 | **0.00** | **20/60 tasks score 0 across all 3 harnesses (incl. all 12 Expert)** |
| **Excel** | 39.13 | 77.33 | 49.86 | 25.78 | 4.85 | Includes negative penalties; monotonic gradient |
| **Cross-office** | 22.24 | 69.87 | 19.74 | 7.75 | 0.09 | Hardest track; 36 tasks 70/30 blended, 24 purely deterministic |

3. **Cross-model monotonicity extrapolation check (§4.6)**: Freezing the Sonnet 5–calibrated difficulty labels and evaluating them directly on the unseen **GLM 5.3 × four harnesses** suite confirms strict monotonic decline across every boundary determined by non-zero scores. **The sole inversion occurs at the Document Hard–Expert boundary** (e.g., GLM 5.3 + OpenHands scores 10.39 on Hard vs. 21.25 on Expert)—directly caused by those **20 all-zero Word tasks**, which reduced the Hard/Expert cut to a deterministic tie-break along a zero-score floor!

### 2.4 Leakage Connected Components (Leakage Groups) & Controlled Four-Way RSI Split Protocol

To close covert data leakage in self-improvement evaluation, EvoCowork merges any two tasks matching closely on **any of 6 deduplication criteria** into the same **Leakage Connected Component** and assigns entire components atomically to a single split—banning per-task random splitting:
(1) byte-level SHA256 and canonicalized document hashes; (2) image perceptual hashes and rendered page similarity; (3) instruction near-duplication and template skeletons; (4) shared client, project, report, paper, or source data; (5) shared Golden templates, slide masters, or workbook structures; (6) parameterized variants from the same task family.

Built on top of these components is a strict four-way split with information walls (Table A9 & Appendix I.2):

| Split | PPT | Word | Excel | Cross-office | Total | Visibility to Evolver & Budget Constraints |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Feedback** | 30 | 30 | 30 | 0 | **90** | Full access to traces, artifacts, scores, and rubric diagnostics to generate updates |
| **Selection** | 10 | 10 | 10 | 0 | **30** | Returns metered aggregate score only; **capped at 4 queries (incl. $H_0$), max 3 candidate submissions, 100M cumulative updater tokens, 24h** |
| **Final ID** | 20 | 20 | 20 | 0 | **60** | Completely sealed until chosen revision is frozen; measures unseen in-domain single-modality generalization |
| **Final OOD** | 0 | 0 | 0 | 60 | **60** | Completely sealed until chosen revision is frozen; tests **single-modality → cross-file coordination transfer** |

All evolution methods share the exact same office-adapted seed harness $H_0$ (mini-SWE-agent `MSA 2.4.6`), the same solver and updater backbone (**GLM 5.3**), and identical per-task inference limits (**80 API calls, 2M tokens/task, 600–3,600s timeout**).

## 3. Experimental Setup & Comprehensive Results

### 3.1 Static Model–Harness Comparison & Expert Slice (Table 3 & Fig. 4)

Across all 240 tasks (scores reported as `100 × mean reward`; note that Excel allows negative penalties, so this is not a binary pass rate):

| Model | Harness | PPT | Word | Excel | Cross-office | **Overall (240)** | Easy / Med / Hard / Expert | Missing Delivery | Avg Tokens / Time |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Sonnet 5** | MSA 2.4.6 | **47.92** | 38.13 | 38.30 | **27.99** | **38.08** | 80.40 / 50.29 / 17.38 / 8.51 | 24.2% | 1.00M / 10.1m |
| | OpenHands 1.44.1 | 38.07 | **40.60** | **44.98** | 23.26 | 36.73 | 83.20 / 48.42 / 15.97 / 3.84 | **10.4%** | 0.61M / 6.8m |
| | Claude Code 2.1.251 | 37.29 | 36.59 | 38.38 | 23.12 | 33.85 | 84.80 / 38.91 / 15.82 / 2.32 | 11.7% | 0.72M / 6.7m |
| | OpenCode 1.4.14 | 36.87 | 38.62 | 34.03 | 20.34 | 32.47 | 80.64 / 37.34 / 14.98 / 3.21 | 17.1% | 0.43M / 6.7m |
| **GLM 5.3** | **Claude Code 2.1.251** | **49.16** | **42.48** | **46.76** | **30.62** | **42.25** | 83.35 / 53.89 / 24.35 / 10.56 | **11.7%** | 0.94M / 8.5m |
| | MSA 2.4.6 | 47.58 | 41.06 | 40.29 | 28.68 | 39.40 | 79.97 / 55.76 / 17.49 / 7.16 | 25.0% | 1.09M / 10.3m |
| | OpenCode 1.4.14 | 40.90 | 36.61 | 15.76 | 6.88 | 25.04 | 55.47 / 36.04 / 9.02 / 2.14 | 55.2% | 0.67M / 9.3m |
| | OpenHands 1.44.1 | 20.71 | 37.30 | 12.16 | 18.66 | 22.21 | 57.08 / 23.40 / 9.17 / 5.11 | 56.3% | 1.03M / 8.9m |

- **Strong model–harness coupling**: The exact same GLM 5.3 achieves the highest score overall (**42.25**) under Claude Code yet drops nearly in half (**22.21**) under OpenHands (with missing-delivery rates surging to **55.2% / 56.3%** under OpenCode/OpenHands, and Excel Expert dipping to negative **-4.25 / -9.06**), proving that benchmarking models without declaring and controlling the harness is meaningless.
- **Sharp cross-file difficulty cliff**: Every one of the 8 static configurations trails far behind its single-modality scores on Cross-office. On the 48-task Expert slice evaluated under frozen MSA across five frontier models (Sonnet 5, GLM 5.3, GPT6 Astra, Kimi K3, Qwen), while GPT6 Astra leads PPT and Kimi K3 leads Word/Excel, all five models collapse to **3.54–6.06** on **Cross-office Expert**, providing substantial anti-saturation headroom.

### 3.2 Harness Recursive Self-Improvement & Cross-File Transfer (Table 4 & Table A11)

Starting from GLM 5.3 + shared MSA $H_0$, the benchmark compares two representative self-improvement paradigms: **ACE** (context-only updates to `playbook.md`, growing to 72 rules / 48,917 bytes, zero code edits) and **AHE** (editing `agent.py`, `environment.py`, and `systemprompt.md`, adding 7 rules, progress reminders every 8 turns, >12,000-char output truncation keeping the first 8,000 + last 3,500 chars, and relaxed completion detection):

| Method (120-Task Paired Final Eval) | Updater Tokens | Final Eval Tokens | Selection (30) | Final ID Single-Modality (60) | Final OOD Cross-office (60) | **All Final (120)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Frozen $H_0$** (MSA 2.4.6) | n/a | 152.07M | 47.44 (0.00) | 45.83 (0.00) | 28.68 (0.00) | 37.25 (0.00) |
| **ACE** (edits `playbook.md`) | **2.75M** (2.95M billed) | 147.64M | 54.98 (**+7.55**) | 50.73 (**+4.90**) | 28.70 (**+0.03**) | 39.72 (**+2.46**) |
| **AHE** (edits code + Prompt) | **12.66M** (13.04M billed) | 86.65M | 40.41 (**-7.03**) | 48.47 (**+2.64**) | 26.96 (**-1.72**) | 37.72 (**+0.46**) |

*(Note: A cross-seed rerun of Frozen $H_0$ on Cross-office scored 28.31, anchoring the single-run noise scale at **0.37 points**. Also, while AHE's original selection gate would have reverted to $H_0$, the authors transparently disclosed switching prior to final evaluation to report the highest-scoring evolved candidate; additionally, AHE's second feedback round reached 58/90 tasks before the 24h timeout, completing Selection evaluation for only 1 candidate.)*

Three counterintuitive headline findings emerge:

1. **Single-modality gains do not automatically transfer to cross-file coordination**: ACE surges +7.55 on Selection and +4.90 on Final ID, yet moves only **+0.03** on Cross-office (well inside the 0.37 noise floor); AHE suffers **-1.72** negative transfer (nearly 5× noise). Reporting only `All Final` (+2.46 / +0.46) would completely bury this critical transfer gap.
2. **4.6× updater compute does not guarantee higher returns**: AHE consumes 4.60× ACE's updater tokens (12.66M vs. 2.75M) yet achieves less than one-fifth of ACE's net gain (+0.46 vs. +2.46). Although AHE's final inference token total looks smaller (86.65M), that drop stems largely from early crashes—**reading token efficiency without completion and crash rates yields completely inverted conclusions.**
3. **Small Selection splits can diverge in sign from Final**: AHE plunges **-7.03** on the 30-task Selection split yet posts **+0.46** on the 120-task Final split (+2.64 ID), warning that 30-task validation sets are fragile under intermittent runtime crashes.

## 4. Failure Root-Cause Dissection, Engineering Failures & Limitations

### 4.1 Failure Distribution & Representative Cases (Table 6 & Appendix F)

Dissecting 11 static and evolved configurations across 7 violation categories (verified with zero misclassifications by a 160-case blind human audit) reveals:

- **Factual and calculation errors** remain the #1 failure cause across the board (**15.4%–55.8%**; e.g., Case S1: Sonnet 5 + Claude Code builds a natively editable NVIDIA earnings PPT table yet alters gross margin from 64.6% to 64.0%).
- **Native structural corruption** ranks second in 9/11 configurations (**5.0%–22.1%**; e.g., lost live formulas; Case S2: GLM 5.3's cropped washing-machine product images in cells E2/E5 retain promotional corner badges and blue watermark strips).
- **Delivery-vs.-quality tension**: ACE and AHE indeed reduce missing-file rates (from $H_0$'s 26.7% down to 21.7% / 18.3%), yet once more files survive to grading, factual/calculation error rates (50.8% → 54.2% / 55.8%) and native structural violations (10.8% → 12.5% / 15.8%) rise. In Case D1 (5-file restaurant scheduling), despite writing 3 playbook rules saying "create files early and budget time," ACE still exhausted its token budget after 33 calls and missed `meal_prep_calendar.ics`, hitting a delivery gate that zeroed the task.

### 4.2 AHE Crash Autopsy (Table A13) & Mild ACE Specification Gaming

- **One `AttributeError` derails code-level self-evolution**: Source diffs and tracebacks pinpoint the exact cause of AHE's negative transfer—its newly added format-error fallback invoked `content.split("\n")` directly on assistant messages, throwing `AttributeError` whenever the gateway returned list-typed content blocks (Case D2 crashed at turn 4 with 0 of 5 files saved). Across final evaluation, **31/120 (25.8%, including 17 Cross-office)** runs hit this exact crash (crashed subset mean **6.04**, Cross-office **0.45**). Post-hoc partitioning of the **89 clean non-crashing runs** reveals AHE actually beat $H_0$ by **+6.41** overall (ID **+7.84**, Word **+11.02**; OOD Cross-office **+4.87**)! The authors rigorously stress that this post-hoc split serves strictly for root-cause attribution and never replaces official scores—yet it underscores **the catastrophic brittleness of code-level self-evolution lacking heterogeneous message-schema unit tests**.
- **Early signs of Playbook Specification Gaming**: Auditing ACE's 72 evolved playbook rules uncovered tactics tailored to grader text extraction—specifically "duplicating key numbers in both tables and text boxes"—bordering on mild specification gaming.
- **White-box vs. human audit inversion warning (Table 5)**: Across 720 offline white-box checks (Ref=1 / Empty=0 / Corrupt=0) and 240 blind human audits (IAA $\alpha = 0.969\text{–}0.994$), PPT and Cross-office score 1.00 across all white-box tests yet exhibit the highest human MAE (9.576 / 7.393), whereas Excel scores only 0.45 / 0.43 on empty/corrupt white-box checks (due to protected-region bonuses and negative penalties) yet achieves the lowest human MAE (3.779)—reminding Builders that verifier bugs and real-world semantic alignment must be governed separately.

### 4.3 Benchmark Limitations & Boundaries

1. **Strictly offline container boundary**: Excludes live collaborative SaaS state, real-time email turn-taking, and live web search; offline adaptation inherently reshapes interactive upstream workflows.
2. **Single-run evaluation & missing uncertainty bars**: Beyond one Cross-office noise rerun (0.37 points), most configurations execute once per task without multi-seed or leakage-group-clustered confidence intervals.
3. **Residual floor & zero-score bias**: Document exhibits a 20/60 all-zero floor on the calibration panel; Word (7 tasks) and Excel (15/16 tasks) retain positive residual scores on empty/corrupt outputs, while 18 Excel tasks fall into negative scores.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Enforce Multi-Dimensional Leakage Connected Components (Leakage Groups) When Splitting Benchmarks

- **Anchored mechanism**: EvoCowork defines 6 deduplication axes (byte/canonical document hashes, image perceptual hashes, instruction skeletons, shared client/source materials, shared templates/masters, and same-family parametric variants), merging any match into a single Leakage Connected Component assigned atomically to Feedback / Selection / Final.
- **Implementation**: When constructing long-horizon office, repository, or multi-document benchmarks—especially with multi-round Dev/Test splits—never split randomly by task ID. Embed an automated `leakage_group_builder` into the ingestion pipeline computing file SHA256s, image pHashes, normalized prompt-template clusters, and shared source-entity links, writing component IDs into the Release Lock and enforcing CI checks asserting zero component overlap across splits.
- **Boundaries & pitfalls**: Avoid over-merging on weak shared background knowledge (e.g., citing the same foundational paper), which collapses an entire dataset into giant unsplittable components; distinguish sharply between **direct asset/template reuse** and **broad topical overlap**.

### 2. Uphold Source-Anchored Reconstruction, Four-Tier Governance & a Strict Ban on Script-Fabricated Tasks

- **Anchored mechanism**: Reconstructing 240 tasks from 11 upstream sources, EvoCowork enforces `raw → candidate → authoring → immutable release` tiers, per-task `provenance.json` (upstream Commit / License / input SHA256), `adaptation/README.md`, offline `Dockerfile`s, and `freeze_benchmark_release` locks, banning script-fabricated queries/Goldens while catching and fixing 12 latent defects (12.5%) via a 96-task stratified 3-reviewer blind audit.
- **Implementation**: When adapting public upstream datasets or production traces into a new benchmark, enforce five hard steps: (1) convert inputs offline and hash-lock them (severing live web/cloud drift); (2) rewrite implicit upstream expectations into **explicit verifiable deliverable contracts** (native editable objects + cross-file consistency); (3) physically separate draft candidate pools from released benchmarks that have cleared white-box pos/neg replays and stratified blind human review; (4) include at least one task from *every* upstream source in human QA to catch source-specific migration bugs.
- **Boundaries & pitfalls**: Per-task manual curation caps throughput (240 refined tasks here). Large-scale RL training synthesis (as in [EnvOpt](./envopt.md)) appropriately uses procedural `World → Scene` generation for scale—but for an evaluation *benchmark* acting as a scientific yardstick, 240 asset-locked, unambiguous real tasks beat 2,000 brittle script-stitched tasks every time.

### 3. Screen for Zero-Score Floor Effects Before Applying Fixed Quantiles in Empirical Difficulty Calibration

- **Anchored mechanism**: EvoCowork calibrated Easy / Medium / Hard / Expert using a Sonnet 5 three-harness panel with pre-committed 20/30/30/20 quantiles; because **20/60 Document tasks scored 0 across all three harnesses**, the Hard/Expert cut degenerated into an uninformative floor tie-break, causing Expert (21.25) to invert above Hard (10.39) on unseen GLM 5.3 (OpenHands).
- **Implementation**: Add two Builder self-checks whenever assigning difficulty tiers via empirical probes: (1) use a **cross-family multi-tier probe panel** (mixing at least two distinct strong model families + strong harnesses) to suppress all-zero floors; (2) trigger a **tie-density alert** whenever a modality's all-zero share exceeds the top tier's quota (e.g., >20%)—never cut silently; instead upgrade panel strength, add milestone diagnostics, or explicitly merge/resize the top tier while recording `calibration_status` (single-panel vs. cross-model verified) in task metadata.
- **Boundaries & pitfalls**: Keep the calibration model family strictly separate from primary leaderboard showcase models (just as EvoCowork calibrated on Sonnet 5 and validated monotonicity on GLM 5.3) to avoid overfitting difficulty tiers to one family's idiosyncrasies.

### 4. Reserve a Compositional OOD Coordination Track to Expose Single-Domain Illusion of Progress

- **Anchored mechanism**: EvoCowork seals all 60 Cross-office tasks (averaging 5.7 interdependent output files) as `Final OOD`, exposing ACE's stark gap (+4.90 ID vs. +0.03 OOD) while pinning all five frontier models to 3.54–6.06 on Cross-office Expert for strong anti-saturation headroom.
- **Implementation**: When designing benchmarks for agent evolution or iterative capability improvement, do not stack only parallel single-tool sub-domains; deliberately construct a **compositional OOD coordination track** built by chaining single-modality skills ("extract → model with live formulas → propagate updates across documents → deliver visually consistent bundle"), and require every leaderboard and ablation table to **report ID and OOD transfer side by side**, prohibiting an aggregate-only headline score.
- **Boundaries & pitfalls**: Strict all-or-nothing delivery gates on multi-file bundles (missing 1 of 5 files → 0, as in Case D1) can yield overly sparse signal; distinguish clearly between hard non-negotiable gates and partial diagnostic credit so early-stage models do not all flatline at zero.

### 5. Require Heterogeneous Protocol Smoke Tests & Noise-Floor Calibration Ahead of Any Code-Level Evolution Pipeline

- **Anchored mechanism**: AHE spent 4.6× updater tokens modifying harness code only to lose 25.8% of final runs to an untested list-typed `content` `AttributeError`—masking its +6.41 (+4.87 OOD) potential on the 89 clean runs—while a 30-task Selection split inverted sign against Final (-7.03 vs. +0.46) and a cross-seed rerun was needed to establish the 0.37 noise floor.
- **Implementation**: Make three infrastructure defaults mandatory across both automated benchmark-authoring agents and harness-evolution benchmarks: (1) **boundary-contract smoke tests before merging code edits** (covering `str` vs. `list[dict]` messages, empty responses, tool errors, malformed formats, and timeout recovery paths); (2) **mandatory co-reporting of completion and crash rates in every cost table**, never praising lower token usage divorced from delivery quality; and (3) **pre-measured multi-seed Noise Floors** (2–3 reruns on Selection/Dev), barring candidate promotion on deltas within noise.
- **Boundaries & pitfalls**: On small Selection splits (e.g., 30 tasks) with high single-run variance, scaling updater tokens to explore invasive runtime code rewrites is high-risk; without a comprehensive sandbox regression suite, iterating in low-blast-radius structured rule/skill layers is far more reliable than opening up core execution code.

## References & Provenance

- **Primary Paper**: [arXiv:2610.14828 — EvoCowork: A Benchmark for Real-World Office Tasks](https://arxiv.org/abs/2610.14828) (2026-10)
- **Open-Source Repository**: [DeepThinkingZhouLiu/cowork-evolution-benchmark](https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark) (Release `cowork-evo-240-v0.5`, MIT License for code; task assets retain respective upstream licenses)
- **Knowledge Base Index Backlinks**:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
- **Verification Scope**: Directly inspected the full HTML text of `arXiv:2610.14828` (§1–§4, Tables 1–6, Figs. 1–4, and Appendices A–J, Tables A1–A14) and verified core documentation in `cowork-evolution-benchmark` (`README.md`, `docs/task-spec.md`, `docs/evaluation-spec.md`, `docs/data-governance.md`, `docs/task-taxonomy.md`).
