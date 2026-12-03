---
title: "What Is Good Data Taste? (Allen @ DatumWell)"
short_name: "Data Taste (DatumWell)"
year: 2026
authors: "Allen (@allen_datumwell, DatumWell Founder)"
tags:
  - Task Authenticity & Anti-Leakage
  - Rubric Design
  - Judge Calibration & Alignment
category: 21-data-synthesis
one_liner: "Examines dataset auditing, post-hoc stability checks, and cost-quality frontiers via DatumWell's public eval ecosystem (original X post restricted)."
links:
  blog: https://datumwell.io/zh/blog
  site: https://datumwell.io/zh
  social: https://x.com/allen_datumwell/status/2123813175644782633
---

# What Is Good Data Taste? (Allen @ DatumWell)

**English** | [中文](./data-taste-datumwell.zh.md)

> **Executive Summary**: **[Restricted Access | Evidence Boundary Preserved]** This entry originates from a long-form X Article (original Chinese title: *什么是好的数据 Taste?*) published on November 20, 2026 by Allen (`@allen_datumwell`), founder of the AI training and evaluation data infrastructure platform [DatumWell](https://datumwell.io/zh), discussing what constitutes "good Data Taste" in AI training and evaluation. Verification via X's official oEmbed API and HTTP redirect probing confirms that tweet `status/2123813175644782633` links exclusively to X Article `https://x.com/i/article/2123811368885473280`, whose full body sits behind X's login wall and is not indexed by public search engines. Enforcing a strict evidence-honesty red line, this note **fabricates zero unseen arguments or numbers from the X Article**. Instead, it sharply separates the access gap of the original post from the contemporaneous public practices documented on `datumwell.io`—benchmark integration on EgoHome / Perceptron (PSJ scoring and official leaderboard), `Foam Tower`'s 2-second post-release physical stability verification, `Medical Reasoning`'s weighted rubrics and source-family anti-leakage discipline, and QA workflows combining confidence-routed triage with the cost–quality Pareto frontier—analyzing their implications from an evaluation and auditing (**Judge**) perspective.

## 1. Evidence Boundaries and Core Question: Evaluating Benchmark and Judge Quality Through the Lens of "Data Taste"

### 1.1 Verification Boundary Statement

| Evidence Layer | Source & Verification Method | Verification Status | Attribution Constraint |
| :--- | :--- | :---: | :--- |
| **Original Post Metadata** | X official `publish.x.com/oembed` + HTTP 301 redirect probe on `t.co/DOMeARqsbC` | **Verified** | Confirms author Allen (`@allen_datumwell`), publication date 2026-11-20, and target X Article ID `2123811368885473280` |
| **Original X Article Body** | Full narrative, case studies, and criteria checklist in `https://x.com/i/article/2123811368885473280` | **Unavailable (Login Wall)** | **Never fabricated or extrapolated**; pending revision once manually exported |
| **Author Organization's Public Evaluation & QA Practices** | Public blog posts on `datumwell.io/zh` (2026-11-14 / 11-19 / 11-22 / 11-27), 4 dataset detail cards, pricing page, and `AGENTS.md` | **Fully Verified** | Used as **first-party public background evidence** on the team's data QA and evaluation engineering, explicitly attributed to `datumwell.io` |

### 1.2 Why Must Judge Systems Care About Upstream "Data Taste"?

Under traditional evaluation divisions of labor, data builders author problems and labels while judges simply score model outputs. In long-horizon multimodal and open-ended agent regimes, however, **upstream choices around annotation granularity, physical/logical fidelity, data splitting, and scoring protocols directly bound the credibility ceiling of any downstream Judge**:

- If annotation granularity is too coarse (e.g., collapsing 5.6 seconds of bimanual coordination into a single summary sentence), even a 100%-accurate Judge cannot distinguish a policy capable of fine-grained control from one merely "going through the motions."
- If ground-truth verification inspects only instantaneous goal completion without delayed stability checks, even deterministic verifiers systematically admit brittle false-positive solutions.
- If synthetically rewritten tasks are not isolated by origin family, high leaderboard scores may reflect near-neighbor template leakage rather than genuine reasoning generalization.

The analysis below draws exclusively on publicly verifiable first-party engineering documentation from `datumwell.io` across four core evaluation and quality-assurance dimensions.

## 2. Four Evaluation and QA Mechanisms in DatumWell's Public Ecosystem (Background Evidence, Not Quoted from the X Article)

```text
+-----------------------------------------------------------------------------+
|       Four Evaluation & QA Defenses Mirrored in DatumWell Public Docs       |
+-----------------------------------------------------------------------------+
|  [Defense 1] Spatiotemporal-Semantic Joint Grading (EgoHome PSJ Integration)|
|              - 137 human-reviewed videos / 100ms min segment / 4 sync types |
|              - PSJ tolerates reasonable split granularity while jointly     |
|                penalizing temporal-coverage drift + semantic mismatches     |
+-----------------------------------------------------------------------------+
|  [Defense 2] Post-Hoc Delayed Physical/State Checks (Foam Tower Sim Eval)   |
|              - Verifies 2s stability after arm release + archives 699,853   |
|                state rows & random seeds for full replay                    |
|              - Candidly discloses rigid-body limits & unverified sim2real   |
+-----------------------------------------------------------------------------+
|  [Defense 3] Weighted Rubrics + Evidence Grounding + Family Anti-Leakage    |
|              - 29 ZH synthetic clinical cases: 536 weighted rubrics + 125   |
|                evidence citations (Medical Reasoning)                       |
|              - Separates references from inputs + splits by 10 origin groups|
+-----------------------------------------------------------------------------+
|  [Defense 4] Confidence Triage + Trajectory Stabilization + Pareto Frontier |
|              - Lowest-score-first review queue + track_id anti-flip filter  |
|              - Dual-axis "Quality x Cost/Video-Hr" evaluation on log scale  |
+-----------------------------------------------------------------------------+
```

### 2.1 Spatiotemporal–Semantic Joint Scoring: EgoHome's PSJ (Permissible Subsegment Jaccard)

In its November 14, 2026 blog post, DatumWell dissects the **EgoHome** evaluation protocol published by physical AI team Perceptron (137 first-person household videos fully reviewed by researchers, with open annotations, scoring scripts, and baselines)—a highly informative reference for process-level Judge design:

1. **Four synchronized evaluation axes**: Each video is checked simultaneously across `Subtask` (macro operation segments), `Hand Action` (per-hand action category), `Hand Caption` (detailed description of what each hand is doing—e.g., *"left hand resting on the edge of the open dishwasher door to stabilize posture"* vs. *"right hand placing tableware into the dishwasher rack"*), and `Hand Box` (spatial bounding box), with action segments down to **100 ms**.
2. **Tolerance for valid granularity plus joint penalization**: In continuous video segmentation, different human annotators or models may legitimately choose slightly coarser or finer boundaries (e.g., splitting a continuous 2-second action into one segment or two). **PSJ (Permissible Subsegment Jaccard, scored 0–1)** aligns predicted segments with human reference segments along the timeline and invokes the official semantic judge (**Gemini 3.5 Flash**) to determine whether overlapping captions match semantically—**permitting reasonable granularity differences** (avoiding rigid exact-match false rejections) while **jointly penalizing both semantic action errors and temporal coverage discrepancies**.
3. **Guardrail against metric misinterpretation**: The blog explicitly warns that a PSJ score such as `0.708` reflects the joint interaction of semantic matching and temporal overlap and **cannot be translated directly into "70.8% of actions were labeled completely right."**

### 2.2 Post-Hoc Delayed Physical/State Verification and Fidelity Boundary Declarations

Across its three public robotics simulation datasets, DatumWell demonstrates dual rigor combining **post-hoc steady-state acceptance** with **transparent disclosure of observation artifacts**:

- **Delayed stability verification (`Foam Tower`)**: Across 200 MuJoCo stacking episodes (30 scene configurations, 699,853 rows of state/control logs, 600 synchronized videos, complete scene parameters and random seeds), verification checks not just completion of stacking, but explicitly whether **the tower stays physically stable for 2 seconds after the robotic arm releases it**. At the same time, the dataset card plainly bounds validity: blocks are modeled as rigid bodies, stability holds only under the recorded simulation settings, and neither foam deformation nor real-robot transfer has been verified.
- **Sensor sampling-rate and downsampling disclosures (`Handwriting` & `g1-Loco-Manipulation Kitchen`)**: `Handwriting` (200 episodes, 30 phrases, 50 Hz robot states) explicitly alerts users that native camera observations run at roughly **3 Hz** (videos repeat the nearest captured frame) and that actual joint accelerations exceed configured thresholds in parts of the data; `g1-Kitchen` (23 trajectories, 98 videos, 4–5 synchronized camera views) explicitly notes that telemetry was **downsampled from 50 Hz simulation to 10 Hz**. From a Judge-auditing perspective, hiding such metadata risks misattributing sensor frame-duplication or downsampling artifacts to model sluggishness.

### 2.3 Weighted Rubrics, Evidence Grounding, and Source-Family Anti-Leakage

In language and domain-reasoning evaluation, DatumWell's public **Medical Reasoning** synthetic evaluation set (`datumwell.io/zh/datasets/medical-reasoning`), though comprising only 29 Chinese cases, illustrates disciplined structured-rubric design:

- **High-density weighted rubrics with evidence citations**: The 29 cases are adapted from **10 source case groups** in OpenAI HealthBench Professional, all paired with reference answers, totaling **536 weighted rubric items (~18.5 per case)** and **125 evidence citations (~4.3 per case)**, delivered in both structured JSONL and HealthBench dialogue formats.
- **Two hard anti-leakage constraints**: Under "Notes Before Use," the dataset card mandates two evaluation safeguards: (1) **physically separate reference answers from model inputs** at evaluation time; and (2) **split train and evaluation sets by source family** rather than randomly across the 29 items, preventing closely related paraphrases from leaking across splits and inflating scores.

### 2.4 Pipeline Self-Check Signals, Trajectory-Level Stabilization, and Bilingual Completeness Gating

Public engineering documentation from the 2026-11-19 Release Note and 2026-11-27 3D Hand Pose API post highlights internal quality controls for automated annotation and extraction pipelines:

1. **Confidence-driven review triage**: The 3D Hand Pose API returns a per-hand `detection score` (e.g., `score = 0.9424` for the left hand in the ceiling-fan wiping sample), explicitly recommending that users **sort outputs ascending by score to prioritize human review queues**.
2. **Trajectory-level stabilization over frame-isolated guesses**: Handedness (`is_right`) is stabilized across the full trajectory via `track_id`, suppressing transient left/right flips and duplicate ghost skeletons; during brief occlusions, `track_id` persists while frames honestly emit no fabricated coordinates.
3. **Delivery completeness gating**: The Annotation API enforces bilingual parity between English `action` and Chinese `action_zh`, automatically retrying missing translations and withholding delivery until complete; it also adapts to `29.97 fps` and VFR videos so timestamps map accurately back to the source footage.

## 3. Public Evaluation Evidence and Cross-Basis Accounting Drift (Background Reference)

> **Source Attribution**: Because the original X Article sits behind a login wall and contains no directly verifiable experimental tables, all figures below are verified directly from DatumWell's public blog posts (the 2026-11-14 self-evaluation post and the 2026-11-22 post on Perceptron's official EgoIndex leaderboard).

### 3.1 Official EgoHome Full Leaderboard and Pareto Cost Frontier

On November 20, 2026, Perceptron EgoIndex audited and published official scores for DatumWell Annotation (production API, 4 fps semantic sampling, 3D Pose disabled, evaluated across all 137 videos). The table below compiles the full November 22 official leaderboard alongside the team's November 14 self-evaluation run:

| System | Subtask PSJ ↑ | Hand Action PSJ ↑ | Hand Caption PSJ ↑ | Hand Box CHF ↑ | Cost / Video-Hour | Evaluation Basis |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Perceptron Egocentric, 8 fps (option) | **0.798** | 0.421 | 0.626 | 0.973 | ≈ \$15 | Official Leaderboard |
| GPT-6 Astra, 4 fps frames | 0.797 | **0.498** | **0.749** | **0.979** | ≈ \$76 | Official Leaderboard |
| Perceptron Egocentric, 4 fps (default) | 0.787 | 0.421 | 0.613 | 0.942 | \$9 | Official Leaderboard |
| *DatumWell Annotation (11-14 Blog Self-Eval)* | *0.782* | — | *0.708* | — | *≈ \$4.50* | *Internal eval cost basis* |
| GPT-6 Astra, 1 fps frames | 0.775 | 0.479 | 0.724 | 0.865 | ≈ \$20 | Official Leaderboard |
| **DatumWell Annotation (11-22 Official Leaderboard)** | **0.763** | — | **0.672** | — | **\$6** | **Production API public price (Pareto frontier on both)** |
| FLORA (NVIDIA) | 0.747 | — | — | — | \$35.39 | Official Leaderboard |
| Glimpse (Elorian), 4 fps video | 0.689 | 0.390 | 0.560 | 0.489 | ≈ \$2.8 | Official Leaderboard |
| Gemini 3.8 Flash, 4 fps video | 0.663 | 0.405 | 0.558 | 0.454 | ≈ \$1.3 | Official Leaderboard |
| Gemini 3.8 Flash, 1 fps video | 0.639 | 0.390 | 0.557 | 0.574 | Not reported | Official Leaderboard |
| Glimpse (Elorian), 1 fps video | 0.590 | 0.353 | 0.560 | 0.247 | Not reported | Official Leaderboard |
| Argus (Pantheon), GPT-6 Astra | 0.367 | 0.336 | 0.593 | — | \$24.17 | Official Leaderboard |
| Argus (Pantheon), GPT-6.1 Sol | 0.315 | 0.327 | 0.590 | — | \$7.76 | Official Leaderboard |

### 3.2 Three Empirical Lessons for Judge Evaluation Methodology

1. **Visible accounting drift between self-evaluation and third-party audit**: Between the November 14 self-evaluation (Subtask PSJ `0.782`, Hand Caption PSJ `0.708`, estimated cost `$4.50`/h) and the November 22 production API submission verified by Perceptron EgoIndex (`0.763`, `0.672`, public price `$6`/h), quality scores diverge by **0.019–0.036** and unit cost diverges by **33%** (internal compute estimate vs. public API price). Self-reported vendor blog scores routinely overstate cost-efficiency; **only scores produced under locked production configurations, uniform pricing rules, and third-party verification scripts should anchor decisions**.
2. **Single-axis absolute scores hide cost efficiency; a 2D Pareto Frontier matches real deployment decisions**: Ranked purely by Subtask PSJ, GPT-6 Astra 4 fps (`0.797`) leads narrowly—yet costs `≈$76` per video-hour. Plotted on a log-cost axis, DatumWell (`$6`/h) sits on the Pareto frontier for both Subtask PSJ (between Glimpse 4 fps and Perceptron 4 fps) and Hand Caption PSJ (between Glimpse 4 fps and GPT-6 Astra 1 fps), outperforming higher-priced Perceptron 4 fps (`$9`/h) and 8 fps (`≈$15`/h) on Hand Caption PSJ.
3. **Missing sub-metrics must remain transparently blank**: On EgoHome, DatumWell currently reports only 2 of the 4 leaderboard metrics (Subtask PSJ and Hand Caption PSJ), leaving `Hand Action PSJ` and `Hand Box CHF` as `—`. Responsible leaderboard reporting preserves these gaps openly rather than extrapolating partial strengths into full-spectrum superiority.

## 4. Limitations, Evidence Gaps, and Cross-Work Comparisons

1. **Restricted primary article gap**: Because X Article `2123811368885473280` cannot be read without login, Allen's explicit "Data Taste" checklist awaits manual full-text archiving; until then, this entry serves as a **background engineering reference** rather than high-weight primary theory.
2. **Single-family semantic judge risk in EgoHome**: The public blog notes that EgoHome uses **Gemini 3.5 Flash** as its sole semantic-matching judge. Cross-referencing [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)'s FrontierPhysics study—which exposed single-family LLM self-preference bias (Opus 5.5 admitting +7 extra passes when grading itself)—video annotation benchmarks should likewise guard against single-judge stylistic or intra-family preference bias.
3. **Small rubric set size and undisclosed clinical calibration**: DatumWell's Chinese `Medical Reasoning` synthetic suite comprises just 29 cases; although accompanied by 536 weighted rubrics and 125 evidence citations, public pages report neither physician blind-agreement rates nor rubric ambiguity audits. Before serving as a formal grading benchmark, it requires independent clinical blind solving and calibration (cf. disagreement sampling in [`EvalOpt`](./evalopt.md) and `C1/C2` auditing in [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)).

## 5. Takeaways for Evaluation & Auditing (Judge)

Synthesizing DatumWell's public evaluation practices, dataset cards, and cross-work evidence yields five actionable principles for our dataset-auditing and Judge engineering stack:

### 5.1 Grade Continuous Trajectories with Spatiotemporal/Semantic-Tolerant Joint Metrics (PSJ Pattern) Backed by Cross-Family Judges

- **Empirical anchor**: EgoHome's PSJ metric tolerates reasonable segmentation granularity while jointly penalizing temporal and semantic errors—resolving the dilemma between rigid exact boundary matching (false rejections) and coarse summaries (false passes)—yet relies on a single semantic judge (Gemini 3.5 Flash) and cannot be read literally as "action accuracy."
- **Concrete implementation**: When designing process-level judges for multi-step agent trajectories, video understanding, or long-horizon workflows:
  1. Replace brittle step-by-step exact matching with a joint **interval-overlap alignment + semantic-equivalence check** metric that permits equivalent step orderings or reasonable sub-step splitting/merging while penalizing missed semantics and temporal overruns;
  2. Pair every semantic judge with **cross-model-family cross-auditing** and [`Scientific Taste`](./scientific-taste.md)-style **bidirectional swap consistency checks**, explicitly stating the metric's mathematical definition in reports so joint Jaccard/rubric scores are never misrepresented as "pass-rate percentages."
- **Applicability & pitfalls**: Never apply order-tolerant scoring to safety-critical or transactional causal dependencies (e.g., "must obtain secondary confirmation before executing wire transfer"). Extract hard ordering constraints into standalone deterministic assertions and restrict interval/semantic tolerance to commutative sub-steps.

### 5.2 Mandate "Post-Hoc Steady-State Verification" in Deterministic Judges to Catch Transient False Positives

- **Empirical anchor**: `Foam Tower` eliminates deceptive "still standing at release, collapses one second later" passes via its 2-second post-release stability check; alongside [`EnvAudit`](./envaudit.md)'s findings on deterministic verifier leniency, transient-state checks represent a major false-positive sink in complex execution environments.
- **Concrete implementation**: When auditing any stateful benchmark (embodied robotics, systems ops, code deployment, multi-service orchestration), add a mandatory **"Steady-State Persistence Audit"** to the Judge intake checklist:
  1. Verify whether the verifier inspects only the instantaneous output upon action termination while neglecting post-action stability (e.g., physical settling windows, sustained service health probes, asynchronous queue persistence, or post-cache-eviction read consistency);
  2. Verify that the environment archives sufficient raw state logs and random seeds (like `Foam Tower`'s 699,853 state rows and seeds) to deterministically replay any disputed grade.
- **Applicability & pitfalls**: Delayed checks must never depend on uncontrolled external timing jitter; execute steady-state validation against deterministic simulation ticks or isolated sandbox clocks rather than external network round-trips, avoiding false attribution of infrastructure flakiness to model errors.

### 5.3 Institute "Source-Family Anti-Leakage Auditing" and "Input / Ground-Truth Physical Isolation Gates"

- **Empirical anchor**: DatumWell's `Medical Reasoning` card enforces two red lines: separating reference answers from model inputs at evaluation time and splitting train/eval by origin family (the 10 HealthBench source cases) rather than per-case shuffling.
- **Concrete implementation**: Upgrade our Judge intake and decontamination pipeline with two mandatory gates:
  1. **Lineage-graph deduplication over raw text matching**: String and N-gram overlap misses translated rewrites (e.g., English HealthBench adapted into Chinese) and reskinned templates; mandate `source_family_id` / provenance metadata and run cross-lingual semantic embedding similarity checks (mirroring [`Scientific Taste`](./scientific-taste.md)'s embedding control over near-duplicate pairs) to catch cross-split kin cases;
  2. **Physical ground-truth isolation audit**: Drawing on [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)'s `C4` isolation taxonomy, verify that reference answers, weighted rubrics, evidence citations, and hidden tests are completely unreachable from the model's inference-time paths.
- **Applicability & pitfalls**: When synthetic suites derive from public canonical benchmarks (HealthBench, SWE-bench, GSM8K) via translation or rewriting, even strict family-level splitting cannot eliminate upstream pretraining memorization; always disclose **upstream origin exposure risk** explicitly rather than claiming zero contamination.

### 5.4 Govern Judge Accuracy and Cost via "Confidence-Routed Triage + 2D Pareto Cost Frontiers"

- **Empirical anchor**: DatumWell returns per-hand detection confidence `score` values to drive lowest-first human review queues and plots EgoHome performance as a log-cost Pareto frontier contrasting `$6`/h vs. `$76`/h pipelines—while the gap between its 11-14 self-eval and 11-22 official audit highlights cross-basis drift.
- **Concrete implementation**: Operationalize two mechanisms in our Judge evaluation and production stack:
  1. **Confidence-Routed Judging Cascade**: Run a calibrated, cost-efficient first-tier model or deterministic rule set at scale, emitting structured confidence/disagreement scores; escalate only low-confidence, borderline, or cross-judge disagreement items to frontier models or expert humans to maximize overall Judge F1 under fixed budget;
  2. **Dual-Axis Transparent Cost Disclosure**: Every Judge comparison or leaderboard release must report both quality metrics (human agreement / F1 / PSJ) and **uniformly accounted unit grading cost** (distinguishing internal compute estimates, retry amortization, and public API prices), anchored by locked production configurations audited by an independent runner.
- **Applicability & pitfalls**: Confidence-routed triage relies on a **well-calibrated** tier-1 judge; if tier-1 exhibits high-confidence systematic bias ("confidently wrong"), lowest-score triage misses it. Always superimpose a 5%–10% random blind audit across high-confidence samples.

### 5.5 Make "Known Fidelity Boundary Auditing" a Mandatory Intake Gate for Benchmark Metadata

- **Empirical anchor**: DatumWell candidly documents rigid-body assumptions, 50 Hz→10 Hz downsampling, 3 Hz nearest-frame repetition, and joint-acceleration excursions in its dataset cards—engineering artifacts left silently hidden in most sloppy benchmarks.
- **Concrete implementation**: Add a **"Measurement-Infrastructure Fidelity Audit"** to Judge dataset intake to screen for capture or simulation artifacts that systematically distort model scores: high frame-duplication ratios or VFR timestamp drift in video tasks, truncation windows clipping key clues in text/code tasks, or incomplete rubric weights/citations (emulating DatumWell's bilingual retry-until-complete delivery contract). Record every verified limitation in the benchmark's metadata card to bound permissible claims.
- **Applicability & pitfalls**: Fidelity auditing does not demand impossible "zero-defect simulation"—its goal is ensuring **data limitations remain orthogonal to the capability being tested** (e.g., 3 Hz frame-repeated video can legitimately grade high-level semantic step recognition, but must never be used to score high-frequency dexterous control).

## 6. References & Provenance

- **Original Survey Entry**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md) (Item 2)
- **Author & Organization**: Allen (`@allen_datumwell`, Founder of [DatumWell](https://datumwell.io/zh))
- **Original Post & Verified Public Background Links**:
  - [Original X Post `status/2123813175644782633`](https://x.com/allen_datumwell/status/2123813175644782633) (2026-11-20; embedded short link `https://t.co/DOMeARqsbC` → HTTP 301 redirect to X Article `https://x.com/i/article/2123811368885473280`)
  - [DatumWell Chinese Homepage](https://datumwell.io/zh) · [DatumWell Chinese Blog](https://datumwell.io/zh/blog) · [Dataset Catalog](https://datumwell.io/zh/datasets) · [Pricing Page](https://datumwell.io/zh/pricing) · [`AGENTS.md`](https://datumwell.io/AGENTS.md)
  - Key Public Evaluation & Dataset Pages: [EgoHome Self-Eval Analysis (2026-11-14)](https://datumwell.io/zh/blog/datumwell-egohome) · [Perceptron Public Leaderboard (2026-11-22)](https://datumwell.io/zh/blog/datumwell-egohome-leaderboard) · [Release Note 2026.11.19](https://datumwell.io/zh/blog/release-note-2026-11-19) · [3D Hand Pose API (2026-11-27)](https://datumwell.io/zh/blog/3d-hand-pose-api) · [Foam Tower](https://datumwell.io/zh/datasets/foam-tower) · [Medical Reasoning](https://datumwell.io/zh/datasets/medical-reasoning)
- **Related Notes in This KB**: [`Scientific Taste (RLCF)`](./scientific-taste.md) · [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) · [`EnvAudit`](./envaudit.md) · [`EvalOpt`](./evalopt.md)
- **Verification Scope Note (Partial Access)**: Verified tweet author, publication date, and target X Article redirect via X's official oEmbed API, and fully verified `datumwell.io`'s public homepage, blog posts, four dataset detail pages, pricing page, and `AGENTS.md`. The full body of X Article `2123811368885473280` remains unavailable behind X's login wall; every quantitative figure and engineering mechanism in this note is strictly attributed to verified public sources.
