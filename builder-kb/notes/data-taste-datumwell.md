---
title: "What Is Good Data Taste? (Allen @ DatumWell)"
short_name: "Data Taste (DatumWell)"
year: 2026
authors: "Allen (@allen_datumwell, DatumWell Founder)"
tags:
  - Task Design
  - Ground Truth & Reference Solutions
category: 21-data-synthesis
one_liner: "Analyzes data taste and high-SNR synthesis via DatumWell's public data infrastructure and annotation practices (original X post restricted)."
links:
  blog: https://datumwell.io/zh/blog
  site: https://datumwell.io/zh
  social: https://x.com/allen_datumwell/status/2123813175644782633
---

# What Is Good Data Taste? (Allen @ DatumWell)

**English** | [中文](./data-taste-datumwell.zh.md)

> **Executive Summary**: **[Restricted Access | Evidence Boundary Preserved]** This entry originates from a long-form X Article (original Chinese title: *什么是好的数据 Taste?*) published on November 20, 2026 by Allen (`@allen_datumwell`), founder of the AI training and evaluation data infrastructure platform [DatumWell](https://datumwell.io/zh), examining the craft standards required as AI post-training, embodied intelligence, and agent development shift from brute-force **Data Scale** toward high signal-to-noise **Data Taste**. Direct verification via X's official oEmbed API and redirect-chain probing confirms that tweet `status/2123813175644782633` points via a shortened URL to X Article `https://x.com/i/article/2123811368885473280`, which is gated behind X's login wall and has not been indexed in full by public search engines. This note strictly enforces an evidence-honesty red line: **no unseen claims or numbers from the X Article are fabricated**. Instead, it cleanly separates verified post metadata from the author organization's contemporaneous public engineering output on `datumwell.io`—four public datasets, the EgoHome fine-grained video annotation and 3D Hand Pose pipelines, and cost–quality Pareto frontier evaluation practices—to distill actionable principles for high-fidelity data synthesis and task construction from a **Builder** perspective.

## 1. Evidence Boundaries and Core Question: Why Data Synthesis Is Shifting from a "Scale Race" to a "Taste Race"

### 1.1 Source Access Verification and Honest Boundary Statement

To avoid conflating public material from the author's organization with verbatim content from the inaccessible X Article, the table below strictly defines the verification scope of this note:

| Evidence Layer | Source & Verification Method | Verification Status | Usage Policy in This Note |
| :--- | :--- | :---: | :--- |
| **Original Post Metadata** | X official `publish.x.com/oembed` + HTTP 301 redirect probe on `t.co/DOMeARqsbC` | **Verified** | Confirms author Allen (`@allen_datumwell`), publication date 2026-11-20, and target X Article `2123811368885473280` |
| **Original Article Body** | Verbatim framework, positive/negative case catalog, and design principles in X Article `https://x.com/i/article/2123811368885473280` | **Unavailable (Login Wall)** | **Zero speculation or completion**; left blank pending manual full-text export |
| **Author Organization's First-Party Public Engineering Practices** | `datumwell.io/zh` homepage, 4 dataset detail pages, November 2026 public blog posts (EgoHome self-evaluation & official leaderboard, 3D Hand Pose API, Release Note, Custom Datasets), pricing page, and `AGENTS.md` | **Fully Verified** | Used strictly as a **public engineering mirror and background reference** for the team's contemporaneous "data taste," explicitly attributed to `datumwell.io` rather than the X Article |

### 1.2 Problem Context: Data Construction Pain Points Under "Data Shapes Intelligence"

Both the archived title (*What Is Good Data Taste?*) and DatumWell's core positioning statement—"**Data Shapes Intelligence**"—reflect an unmistakable center-of-gravity shift in 2025–2026 AI data engineering:

- **Diminishing returns from coarse-grained scale**: Once models move into long-horizon tool use, dexterous manipulation, and multi-step reasoning, simply expanding the volume of coarsely labeled static corpora no longer yields breakthroughs in real control fidelity, and quickly collapses into distributional homogeneity and overfitting.
- **Where Data Taste actually lives**: Whereas [`Scientific Taste (RLCF)`](./scientific-taste.md) models "research problem-selection taste" through community-level citation preferences and [`EnvOpt`](./envopt.md) quantifies "learnable environments" algorithmically via behavioral probes and GRPO intra-group reward variance, **Data Taste** on the data-infrastructure side targets upstream engineering judgment—**which tasks and scenarios to select, at what spatiotemporal granularity to decompose supervisory signals, what post-hoc ground-truth verifiers to enforce, which fidelity distortions to disclose transparently, and how to push toward the cost–quality Pareto frontier under a fixed budget**.

## 2. Dissecting the Author Organization's (DatumWell) Public Data Construction Stack (Background Evidence, Not Quoted from the X Article)

Systematically reviewing the public pages and documentation on `datumwell.io` reveals a three-layer data and evaluation infrastructure architecture built by the team as of November 2026:

```text
+-----------------------------------------------------------------------------+
|            DatumWell Public Data & Annotation Infrastructure (Verified)     |
+-----------------------------------------------------------------------------+
|  [1] Vertical Datasets & Synthetic Eval Suites (datumwell.io/zh/datasets)   |
|      - Foam Tower (MuJoCo 200 trajectories / 30 scenes / 2s post-release)   |
|      - g1-Loco-Manipulation Kitchen (Unitree G1 / 3 kitchens / 5 synced cam)|
|      - Handwriting (UJI stroke combos / 200 trajectories / 3 views + 50Hz)  |
|      - Medical Reasoning Eval (29 ZH cases / 536 weighted rubrics / 125 ref)|
+-----------------------------------------------------------------------------+
|  [2] Fine-Grained Video Action Annotation & 3D Pose API                     |
|      - Segments + independent left/right sub-second timelines + bilingual   |
|      - 21-pt 2D/3D hand keypoints + stable track_id + confidence score QA   |
|      - 29.97 fps / VFR timestamp alignment + parallel pipeline (-49% time)  |
+-----------------------------------------------------------------------------+
|  [3] Unified Execution & Machine-Readable Consumption Layer                 |
|      - RoboRouter + AGENTS.md + OpenAPI 3.1; single Bearer Token drives     |
|        inference (billed per action token) and annotation                   |
|      - Explicit reserve/settle/50%-on-failure billing for agent self-serve  |
+-----------------------------------------------------------------------------+
```

### 2.1 Construction Mechanisms of Four Public Datasets and the "Honest Defect Disclosure" Paradigm

DatumWell's public catalog lists only four datasets—deliberately compact in size, yet tightly engineered around a distinctive authoring style of **explicit verification contracts + transparent distortion disclosure + component-level license attribution** (all details verified directly from `datumwell.io/zh/datasets/*`):

| Dataset | Domain & Format | Scale & Construction Method | Core Ground Truth / Verification & Anti-Leakage Design | Team-Disclosed Limitations (Honest Defect Card) |
| :--- | :--- | :--- | :--- | :--- |
| **Foam Tower** | Embodied grasping & stacking / LeRobot v3 | Independent MuJoCo simulation inspired by AA-Robotics; **200** tower-stacking trajectories across **30** scene combinations, containing **699,853 rows** of states/control commands and **600** synchronized videos | Records complete **scene parameters and random seeds**; explicitly embeds a physical post-hoc check verifying the **tower remains stable for 2 seconds after gripper release** | Blocks use rigid-body physics; stability checks hold only under the recorded simulation conditions—**neither foam deformation nor real-robot transfer is validated**; redistribution rights for underlying Hiwonder/NexArm kinematics remain unspecified |
| **g1-Loco-Manipulation Kitchen** | Mobile manipulation / VideoFolder | Unitree G1 performing **7 manipulation categories** across **3 simulated kitchens** in MolmoSpaces; **23 trajectories, 98 videos**, covering 3 dexterous hands (including Dex5-S) | Strictly synchronizes **external, head, left-wrist, and right-wrist** camera views by `episode_id` (6 Dex5-S episodes add a 5th **right-palm** camera), paired with per-trajectory telemetry JSON | Raw MP4s are `320×240` at 10 fps; telemetry is **downsampled from 50 Hz simulation to 10 Hz**, omitting full-rate action and state arrays |
| **Handwriting** | Trajectory tracking / LeRobot v3 | Composes single-character strokes from **UJI Pen Characters v2 (CC BY 4.0)** into **30 phrases**, plans trajectories, and executes **200** writing episodes in MuJoCo | Timestamp-aligns three camera views, **50 Hz robot states**, planned joint targets, and original image timestamps | **Native camera observation rate is ~3 Hz, with videos repeating the nearest frame**; action fields store planned targets, and **some actual joint accelerations exceed configured thresholds** |
| **Medical Reasoning** | Clinical synthetic eval / Dual JSONL | Rewrites **10 source case groups from OpenAI HealthBench Professional** into **29 Chinese synthetic clinical cases**, packaged in both structured JSONL and dialogue formats | Every case includes a reference answer, totaling **536 weighted rubric items** (~18.5/case) and **125 evidence citations**; explicitly requires **separating reference answers from model inputs** and **splitting train/eval by source family** to prevent cross-split leakage | Strictly for model research and evaluation—prohibited for clinical diagnosis/treatment decisions; must retain upstream HealthBench attribution and modification notices |

From a Builder perspective, two design choices across these four compact datasets stand out:
1. **Each dataset goes deep on a single high-value "hard-to-verify" axis**: `Foam Tower` targets *delayed post-release physical stability*; `g1-Kitchen` targets *multi-camera + palm-view synchronization*; `Handwriting` targets *cross-frequency sensor timestamp alignment*; and `Medical Reasoning` targets *weighted rubrics + evidence grounding + source-family leakage prevention*.
2. **Unusually candid defect disclosure**: Whereas many commercial and open-source datasets gloss over downsampling, frame duplication, or rigid-body approximations, DatumWell explicitly documents under "Notes Before Use" and "License & Attribution" details such as "3 Hz repeating nearest frames," "some joint accelerations exceed thresholds," and "component-wise separation of MIT / CC BY 4.0 vs. assets with unclear redistribution rights." Stating fidelity boundaries upfront is itself a hallmark of mature data-engineering taste.

### 2.2 Why Coarse Supervision Only Trains "Performative" Models: Fine-Grained EgoHome Annotation

In its November 14, 2026 blog post, DatumWell uses **EgoHome**—released by physical AI team Perceptron (137 first-person household videos manually reviewed segment-by-segment by researchers, with action segments as short as **100 ms** and 4 synchronized annotation types per video)—to illustrate vividly how annotation granularity bounds downstream model capability:

- **Failure of coarse labels**: In a `29.50 s` kitchen dish-loading video (`4d2367b5c760_005`), the opening `0.00–5.60 s` (`Segment 01`) summarizes the interval as: *"The person picks up several pieces of tableware from the sink, places them into the lower dishwasher rack, and pushes the rack all the way back into the machine."* Training video–language alignment purely on coarse captions like "put dishes into the dishwasher" collapses grasping, transport, door-stabilizing support, placement, withdrawal, and rack-pushing into one undifferentiated span—which *"might train a robot that looks the part, but cannot achieve fine-grained control or bimanual coordination."*
- **Dual independent sub-second timelines**: DatumWell Annotation decomposes that exact `0.00–5.60 s` window into **3 left-hand events + 5 right-hand events** on independent sub-second tracks:
  - **Left hand (support & coordination track)**: `0.00–0.60 s` empty hand resting on the sink rim → `0.60–1.20 s` moving toward the open dishwasher → `1.20–5.60 s` **hand resting on the edge of the open dishwasher door to stabilize posture**;
  - **Right hand (primary manipulation track)**: `0.00–0.60 s` picking up a bundle of tableware from the sink → `0.60–1.20 s` carrying it toward the dishwasher → `1.20–2.60 s` placing it into the rack → `2.60–3.60 s` withdrawing empty-handed → `3.60–5.60 s` pushing the rack inward.
- **Bimanual handover precision**: In the first `3.00 s` of another `17.20 s` sink-rinsing and stowage example (`36ec34a731cc_010`), the left hand (4 segments) and right hand (3 segments) capture exact asynchronous coordination: *"left hand grasps the bottle and transfers it to the right hand (`0.00–0.80 s`) → right hand receives it and moves it to the drying rack (`0.00–1.80 s`) → left hand reaches back toward the drying rack to assist placement (`1.60–2.60 s`)."*

### 2.3 From Semantic Annotation to Geometric Ground Truth and Pipeline Throughput Optimization

Public release notes on November 19 and November 27, 2026 further disclose the pipeline engineering that makes fine-grained annotation scalable in production:

1. **Unified-timeline 2D/3D hand geometric ground truth**: For every detected hand, the API outputs **21 `[x, y]` pixel coordinates**, **21 aligned `[x, y, z]` metric 3D keypoints** (with `z` estimated via default camera intrinsics—e.g., left wrist depth `~1.15 m` at second 1 of a ceiling-fan wiping video), a pixel bounding box `bbox`, a per-hand detection confidence `score` (e.g., `0.9424`, explicitly designed to **sort samples lowest-first into a human review queue**), handedness `is_right`, and cross-frame tracking ID `track_id`.
2. **Whole-trajectory stabilization against identity flips**: Handedness is stabilized over the entire trajectory rather than guessed frame-by-frame, suppressing transient left/right swaps and spurious ghost skeletons. During brief occlusions, `track_id` is preserved while unobserved frames remain honestly empty (never fabricating interpolated coordinates); after prolonged loss and re-acquisition, a fresh ID is assigned.
3. **Real-world input robustness and completeness contracts**:
   - Automatically handles `29.97 fps` and variable frame rate (VFR) videos so output timestamps map strictly back to original video seconds;
   - Delivers English `action` and Chinese `action_zh` simultaneously, automatically retrying missing translations and **shipping results only once both languages are complete**;
   - Through stage decoupling and parallel lookahead preparation of subsequent segments, sequential acceptance-footage benchmarks cut scheduling latency from **~144.7 s down to 74.5 s (~49% reduction, 2× speedup)**. In an end-to-end API test on a `62 s` acceptance video, total client wall-clock time was `131.7 s` (`125.1 s` submit-to-result), yielding **23 segments and 83 independent bilingual left/right-hand actions**.

## 3. Author Organization's Public Evaluation Results and Cost–Quality Pareto Frontier (Background Reference)

> **Source Attribution**: Because the original X Article body is inaccessible, this section contains **no empirical results from the X Article itself**. Every figure below is verified directly from DatumWell's public blog posts (the 2026-11-14 self-evaluation post and the 2026-11-22 post covering inclusion on Perceptron's official EgoIndex leaderboard), illustrating the team's quantitative standards for data cost-efficiency and frontier trade-offs.

### 3.1 Public Cross-System Comparison on EgoHome (137 Human-Reviewed Egocentric Videos)

EgoHome evaluates temporal alignment and semantic agreement against human reference annotations using **PSJ (Permissible Subsegment Jaccard, 0–1, higher is better)**, with **Gemini 3.5 Flash** serving as the official semantic-matching judge. PSJ tolerates reasonable differences in segmentation granularity while penalizing both action-content errors and temporal coverage errors. Accordingly, DatumWell's blog explicitly cautions that a score such as `0.708` is a joint temporal–semantic metric and **must not be misread as "70.8% of actions were labeled completely right."**

| System & Configuration | Subtask PSJ ↑ | Hand Action PSJ ↑ | Hand Caption PSJ ↑ | Hand Box CHF ↑ | Cost / Video-Hour | Accounting Basis |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Perceptron Egocentric, 8 fps (optional) | **0.798** | 0.421 | 0.626 | 0.973 | ≈ \$15 | Official EgoHome Leaderboard |
| GPT-6 Astra, 4 fps frames | 0.797 | **0.498** | **0.749** | **0.979** | ≈ \$76 | Official EgoHome Leaderboard |
| Perceptron Egocentric, 4 fps (default) | 0.787 | 0.421 | 0.613 | 0.942 | \$9 | Official EgoHome Leaderboard |
| **DatumWell Annotation (11-14 Blog Self-Eval)** | **0.782** | — | **0.708** | — | **≈ \$4.50** | Internal evaluation cost basis |
| GPT-6 Astra, 1 fps frames | 0.775 | 0.479 | 0.724 | 0.865 | ≈ \$20 | Official EgoHome Leaderboard |
| **DatumWell Annotation (11-22 Official Leaderboard)** | **0.763** | — | **0.672** | — | **\$6** | **Production API (4 fps, 3D Pose off) public price; verified by Perceptron EgoIndex; on Pareto Cost Frontier for both metrics** |
| FLORA (NVIDIA) | 0.747 | — | — | — | \$35.39 | Official EgoHome Leaderboard |
| Glimpse (Elorian), 4 fps video | 0.689 | 0.390 | 0.560 | 0.489 | ≈ \$2.8 | Official EgoHome Leaderboard |
| Gemini 3.8 Flash, 4 fps video | 0.663 | 0.405 | 0.558 | 0.454 | ≈ \$1.3 | Official EgoHome Leaderboard |
| Argus (Pantheon), GPT-6 Astra | 0.367 | 0.336 | 0.593 | — | \$24.17 | Official EgoHome Leaderboard |
| Argus (Pantheon), GPT-6.1 Sol | 0.315 | 0.327 | 0.590 | — | \$7.76 | Official EgoHome Leaderboard |

### 3.2 Key Quantitative Observations (Builder Perspective)

1. **12×–17× cost compression approaching top-tier quality**: At its public API pricing (**\$6 / video-hour** without 3D Pose, **\$9 / video-hour** with 3D Pose, **\$3 / video-hour** for standalone 3D Hand Pose), DatumWell runs at under one-tenth the cost of GPT-6 Astra 4 fps (**≈ \$76 / video-hour**) while landing on the **Pareto Cost Frontier** for both Subtask PSJ and Hand Caption PSJ. Notably, its Hand Caption PSJ (`0.672–0.708`) surpasses the more expensive Perceptron Egocentric default 4 fps (`0.613`, \$9/h) and 8 fps (`0.626`, ≈ \$15/h) baselines.
2. **Real gap between internal R&D evaluation and third-party production audits**: Comparing the November 14 internal evaluation (`0.782` / `0.708`, estimated cost `$4.50`/h) against the November 22 production API verification (`0.763` / `0.672`, public price `$6`/h) reveals genuine shifts of **−0.019** and **−0.036** once configurations are locked for production and independently audited; moreover, `Hand Action PSJ` and `Hand Box CHF` remain unreported.

## 4. Limitations, Evidence Gaps, and Cross-Work Positioning

1. **Original article body gap (primary limitation)**: Allen's original X Article (`2123811368885473280`) sits behind a login wall, preventing verification of whether it lays out an explicit taxonomy of "good Data Taste," a catalog of anti-patterns, or a unified cross-modal framework. This note should be updated once the primary text is manually archived.
2. **Modest public dataset scale and sim-to-real gap**: DatumWell's public catalog currently comprises only four small-scale datasets (e.g., 23 trajectories in `g1-Kitchen`, 29 synthetic cases in `Medical Reasoning`), and its simulation datasets explicitly carry rigid-body simplifications, 3 Hz native camera rates, or downsampled telemetry—still far from large-scale real-robot generalization.
3. **Cross-work positioning**:
   - **Complements [`Scientific Taste (RLCF)`](./scientific-taste.md)**: RLCF distills "scientific problem-selection taste" from 720K citation-preference pairs into a generative judge driving Comparison-Based GRPO; DatumWell focuses on upstream data-production and annotation infrastructure—granularity, physical fidelity, candid defect disclosure, and the cost–quality frontier.
   - **Complements [`EnvOpt`](./envopt.md)**: EnvOpt filters high-value training environments inside an algorithmic closed loop using 8-rollout behavioral probes and GRPO intra-group reward variance; DatumWell addresses structured processing and annotation QA of upstream sensory and simulated data.
   - **Echoes [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)**: BLE proves empirically that compact, focused benchmark suites achieve a **39.6%** valid-task rate—**2.2×** that of large-scale initial releases (**18.4%**)—corroborating from the outcome side that high Data Taste outperforms blind scaling.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

Even without direct access to the X Article body, DatumWell's public data infrastructure, dataset cards, and EgoHome annotation workflow yield five concrete engineering principles ready for direct adoption into our benchmark-authoring specifications:

### 5.1 Align Supervision Granularity with the Target Control Layer: Split Coarse Episodes into Role-Separated Atomic Timelines

- **Empirical anchor**: DatumWell's EgoHome kitchen teardown shows that summarizing a 5.6-second interaction as "put dishes into the dishwasher" conflates grasping, transport, door stabilization, placement, and rack pushing into noise that trains only "performative" behavior; splitting into **independent left/right-hand timelines + sub-second boundaries + unified-clock 21-point 3D Pose** makes bimanual coordination learnable.
- **Concrete implementation**: When building multi-step agent, multimodal GUI/robotics, or long-horizon workflow benchmarks, never log only binary terminal pass/fail or a single coarse summary. Decompose executions into timestamped atomic event streams **by actor/tool channel** (e.g., filesystem track, browser/API state track, human collaborator track, or left-hand/right-hand/base tracks in robotics), binding state observations, tool arguments/receipts, and semantic captions onto one shared clock to support process supervision, intermediate checks, and root-cause attribution.
- **Applicability & pitfalls**: Finer granularity is not unconditionally better. Where tasks admit equivalent action orderings (e.g., refactoring file A before file B), hard-coding step-level order as mandatory supervision breeds overfitting and false negatives. Follow the rule: **archive fine-grained execution traces, but anchor verification on states and essential milestones**.

### 5.2 Embed a "Post-Hoc Delayed Stability Window" in Ground-Truth Checks to Block Transient Coincidences

- **Empirical anchor**: Rather than declaring success the instant the final block reaches target height, `Foam Tower` explicitly checks that **the stacked tower remains physically stable for 2 seconds after the arm releases**.
- **Concrete implementation**: Translating this principle to software engineering, ops terminal, and multi-step business agent tasks, every task with persistent side effects should specify a **steady-state acceptance window**: (1) after patching a backend bug, verify not just a single `curl 200`, but survival under concurrent/repeated requests or service restarts without crashes or file-descriptor leaks; (2) for data pipelines and database writes, verify idempotent re-runs or integrity after transaction rollback rather than instantaneous file creation; (3) for GUI/workflow tasks, perform delayed checks verifying that asynchronous background jobs actually committed to persistent state.
- **Applicability & pitfalls**: Stability windows must bind deterministically to simulation steps or isolated container clocks (with fixed seeds and zero external network jitter) and enforce tight upper time bounds; otherwise they throttle large-scale rollout/RL throughput and misattribute transient infrastructure timeouts to model failure.

### 5.3 Enforce "Honest Defect Cards + Component-Level License Lineage + Source-Family Anti-Leakage Splits" at Ingestion

- **Empirical anchor**: Across its four public datasets, DatumWell candidly discloses rigid-body assumptions, 50 Hz→10 Hz downsampling, 3 Hz nearest-frame duplication, actual joint accelerations exceeding limits, and ambiguous asset redistribution rights; in `Medical Reasoning`, it mandates **separating reference answers from model inputs and splitting train/eval by source family (10 HealthBench origin cases) to curb related-case leakage**.
- **Concrete implementation**: Require every internally built or synthesized dataset release to ship with an auto-generated, machine-readable **Data Card & Lineage Manifest** containing:
  1. **Fidelity Limitations**: explicit sampling-rate mismatches, approximation assumptions, truncation rules, and known failure boundaries to prevent downstream misuse;
  2. **Origin Family ID (`source_family_id`)**: every variant rewritten or derived from the same seed problem, repository, clinical case, or workflow template must share one `source_family_id`, and all train/val/test partitions must split strictly at the family level—never by random item-level shuffling;
  3. **Component-Level Compliance Ledger**: track licenses separately across raw corpora, derived annotations, simulation assets, and loader scripts so one encumbered asset never blocks releasing the entire suite.
- **Applicability & pitfalls**: Family-level splitting reduces per-split topic diversity on small datasets; during task-planning, prioritize expanding the count of independent origin families rather than repeatedly paraphrasing a handful of seeds (avoiding sparse splits when, e.g., 29 items stem from only 10 families).

### 5.4 Introduce "Cost–Quality Pareto Frontier Calibration" and Confidence-Routed Triage into Large-Scale Synthesis Pipelines

- **Empirical anchor**: DatumWell approaches the quality of a `$76 / video-hour` frontier model (GPT-6 Astra 4 fps) at `$4.50–$6 / video-hour` on the EgoHome Pareto Cost Frontier, while returning per-hand detection `score` values (e.g., `0.9424`) explicitly meant to prioritize lowest-confidence outputs for human review.
- **Concrete implementation**: For thousand-task AutoBench pipelines, avoid defaulting every stage to the most expensive frontier model. Deploy a **tiered routing + low-confidence review** architecture:
  1. Calibrate the unit-cost vs. quality Pareto curve across candidate generation/annotation pipelines on a small human-audited golden subset (analogous to EgoHome's 137 videos or 50–100 benchmark tasks);
  2. Route routine initial labeling, schema alignment, and bilingual completion through cost-efficient pipelines with built-in auto-retry for missing fields (delivering only complete records);
  3. Escalate only low-confidence, high-disagreement, or critical boundary cases to frontier models or expert human reviewers—concentrating budget on the highest-discrimination 10%–20% of items.
- **Applicability & pitfalls**: Cost comparisons require uniform accounting—explicitly separating marginal GPU/token costs, failed-attempt amortization, and public API list prices (just as DatumWell distinguishes its `$4.50` self-eval cost from its `$6` public price and transparently notes 50% billing when a job fails after entering model inference). Omitting discarded candidates' amortized costs systematically distorts budget planning.

### 5.5 Ship a "Machine-Readable Contract" and Reproducible Metadata for Downstream Agents and Automated Evaluators

- **Empirical anchor**: DatumWell exposes `https://datumwell.io/AGENTS.md` and an OpenAPI 3.1 schema directly from its homepage for autonomous agent onboarding; `Foam Tower` archives full scene parameters and random seeds per episode; 3D Pose and semantic actions share original video timestamps with paginated retrieval.
- **Concrete implementation**: Alongside a human-readable `README.md`, every AutoBench Builder data package should include a standardized machine-readable contract (`MANIFEST.json` / `AGENTS.md`) specifying directory layout, schema version, initialization seeds, environment parameters, cost estimates, and idempotent retry semantics—upgrading datasets from static archives into programmable, traceable, self-verifying data assets.
- **Applicability & pitfalls**: Validate machine-readable contracts continuously in CI against actual artifacts to prevent schema drift, and enforce strict credential hygiene (mirroring DatumWell's `AGENTS.md` rule that tokens are displayed once and must never enter chat transcripts, source code, or logs).

## 6. References & Provenance

- **Original Survey Entry**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md) (Item 2)
- **Author & Organization**: Allen (`@allen_datumwell`, Founder of [DatumWell](https://datumwell.io/zh))
- **Original Post & Verified Public Background Links**:
  - [Original X Post `status/2123813175644782633`](https://x.com/allen_datumwell/status/2123813175644782633) (2026-11-20; embedded short link `https://t.co/DOMeARqsbC` → HTTP 301 redirect to X Article `https://x.com/i/article/2123811368885473280`)
  - [DatumWell Chinese Homepage](https://datumwell.io/zh) · [DatumWell Chinese Blog](https://datumwell.io/zh/blog) · [Dataset Catalog](https://datumwell.io/zh/datasets) · [`AGENTS.md`](https://datumwell.io/AGENTS.md)
  - Key Public Blog & Dataset Pages: [EgoHome Self-Eval Analysis (2026-11-14)](https://datumwell.io/zh/blog/datumwell-egohome) · [Perceptron Public Leaderboard Listing (2026-11-22)](https://datumwell.io/zh/blog/datumwell-egohome-leaderboard) · [Release Note 2026.11.19](https://datumwell.io/zh/blog/release-note-2026-11-19) · [3D Hand Pose API (2026-11-27)](https://datumwell.io/zh/blog/3d-hand-pose-api) · [Foam Tower](https://datumwell.io/zh/datasets/foam-tower) · [Medical Reasoning](https://datumwell.io/zh/datasets/medical-reasoning)
- **Related Notes in This KB**: [`Scientific Taste (RLCF)`](./scientific-taste.md) · [`EnvOpt`](./envopt.md) · [`Benchmarks' Last Exam`](./benchmarks-last-exam.md)
- **Verification Scope Note (Partial Access)**: Verified tweet authorship, publication date, and redirect target via X's official oEmbed API, and fully retrieved and verified `datumwell.io`'s homepage, blog posts, four dataset detail pages, pricing page, and `AGENTS.md`. The body of X Article `2123811368885473280` remains inaccessible behind X's login wall; all concrete engineering practices and quantitative metrics in this note are strictly attributed to DatumWell's public website materials.
