---
title: 'EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)'
short_name: EvalOpt (Microsoft AgentOpt)
year: 2026
authors: Microsoft, Fudan, USC, XJTU, SJTU, Yale (Muzhao Tian, Anzhe Cheng, Zezi Zeng, Yifan Yang, Yan Li, Xin Gao, Zisu Huang, Jingwen Xu, Mingxi Cheng, Bei Liu, Kai Qiu, Qi Dai, Dong Chen, Yue Dong, Xiaoqing Zheng, Chong Luo)
tags:
- Judge Calibration & Alignment
- Rubric Design
- Open-Ended & Deliverable Grading
category: 19-auto-benchmark
one_liner: Cross-source disagreement mining and decoupled implementation/effectiveness evolution with retained failure diagnostics, reaching 69.6% human agreement across 19 open-ended domains.
links:
  paper: https://arxiv.org/abs/2612.02431
  code: https://github.com/microsoft/EvalOpt
  blog: https://microsoft.github.io/EvalOpt/
---

# EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt)

**English** | [中文](./evalopt.zh.md)

> **Executive Summary**: EvalOpt (`arXiv:2612.02431`, the open-ended evaluation pillar of Microsoft Research's **AgentOpt** series and sister work to [EnvOpt](./envopt.md)) directly confronts two foundational bottlenecks in open-ended judge calibration: **humans can easily judge "A is better than B" in pairwise comparisons yet struggle to author executable scoring programs directly; meanwhile, under tight annotation and search budgets, uniform random sampling wastes vast human effort on indecisive ties, while breadth-first prompt trial-and-error prematurely discards valid ideas simply because an edit was not yet properly wired into execution.** Keeping base model weights **completely frozen**, EvalOpt converts sparse human preferences into deployable pointwise white-box evaluator programs through two pillars: (1) **within-dimension cross-source disagreement preference mining** (augmented with a 20% random anchor to catch shared blind spots, lifting decisive human label yield by **+37.3%** on real slide annotation while cutting the tie rate from **36.0% to 13.0%**); and (2) **depth-first diagnostic evaluator evolution** (strictly decoupling *direction continuation* from *candidate adoption* and *global validation retention*—auditing execution traces first to confirm implementation before testing pairwise agreement and contrast protection, maintaining a `W / R / B` state machine where **rollbacks discard code while permanently preserving diagnostics and structured Lessons**, and sealing the validation set from the evolution agent). Across **19 open-ended domains** spanning 4 task families, EvalOpt lifts held-out decisive pairwise agreement from 61.5% (Seed) to **69.6% (+8.0 pp)**, outperforming the strongest program-optimization baseline GEPA by **+5.5 pp**, with independent downstream validation in Critique revision (60.8% human win rate), frozen-reward RL training of Qwen3.5-9B (59.1% win rate), and out-of-loop objective external metrics.

## 1. Motivation & Core Problem: Why Is Open-Ended Judge Calibration Both Labor-Intensive and Prone to Premature Abandonment?

In open-ended domains such as presentation slides, web page generation, image and 3D synthesis, long-form summarization, translation/dialogue, and automated research, no deterministic unit-test ground truth exists: for a quarterly review slide meant to anchor live discussion, humans often prefer a crisp version A with a **clear main takeaway**, whereas an initial judge favors a denser, more elaborate version B (Fig. 1). When attempting to evolve an executable evaluator program from sparse human preference feedback (without fine-tuning judge weights), existing approaches stall at two structural bottlenecks:

1. **Scarce human labeling budgets are squandered on ties and redundant pairs**: Hand-crafted adversarial pairs cover only failure modes researchers already anticipate; uniform random sampling over candidate pools produces high tie rates and abundant redundant pairs that existing judges already get right. Meanwhile, naively summing votes across closely related models or correlated metrics amplifies correlated errors into spurious disagreement.
2. **Unimplemented fixes are misclassified as invalid ideas**: A human preference label ($y^+ \succ y^-$) states *who won*, not *which evidence the evaluator missed or misweighted*. Encoding a rule such as "penalize information overload that obscures the core takeaway" often takes multiple repair passes—in pass 1 the tool call may never trigger, and in pass 2 the extracted feature may never reach the final scoring formula. Traditional breadth-first or history-based search methods (e.g., GEPA, SkillOpt, Meta-Harness) immediately pivot away to unrelated edits like color or layout as soon as candidate accuracy fails to rise, leaving genuinely valuable fixes permanently stranded in half-implemented states.

### 1.1 Problem Formulation & Pointwise Deployment Contract

Given a fixed backbone model $M$ and an initial domain seed evaluator $E_0$, EvalOpt optimizes the evaluator's editable program configuration $\theta$ (covering prompts, tool calls, component wiring, and scoring rules). A **critical architectural constraint is strict pointwise evaluation at deployment**: given a task $x$ and a single candidate output $y$ (text, image, or multimodal), $E_\theta$ scores $y$ independently and emits an intermediate observation trace, **never seeing a competing output, human labels, generator identities, or split metadata**. The deployment score $\bar{s}_\theta(x, y)$ takes the **median** across $K \ge 3$ independent executions, optimizing strict pairwise agreement on an unseen test distribution $\mathcal{P}_D$ (where predicted ties count as errors):

$$\max_{\theta}\; J_D(\theta) = \Pr_{(x, y^+, y^-) \sim \mathcal{P}_D,\; \xi}\!\left[\bar{s}_\theta(x, y^+) > \bar{s}_\theta(x, y^-)\right]$$

Validation and test aggregation along with missing-evaluation bounds are formally defined as (Eqs. 3–4):

$$\bar{s}_\theta(x, y) = \operatorname{median}_{r=1,\dots,K} s_\theta^{(r)}(x, y), \qquad \widehat{J}(\theta) = \frac{1}{|\mathcal{G}|}\sum_{g \in \mathcal{G}}\frac{1}{|P_g|}\sum_{j \in P_g} \mathbb{I}\!\left[\bar{s}_\theta(x_g, y_{gj}^+) > \bar{s}_\theta(x_g, y_{gj}^-)\right]$$

For samples left incomplete due to infrastructure faults (defining weight $w_{gj} = \frac{1}{|\mathcal{G}||P_g|}$, completion indicator $c_{gj}$, coverage $M_{\mathrm{cov}} = \sum w_{gj}c_{gj}$, and known correct weight $K_{\mathrm{corr}} = \sum w_{gj}c_{gj}v_{gj}$), the paper forbids substituting zeros for missing items or selectively re-running failures, mandating joint reporting of conditional accuracy $K_{\mathrm{corr}}/M_{\mathrm{cov}}$ and full-cohort worst/best missingness bounds $[K_{\mathrm{corr}},\; K_{\mathrm{corr}} + 1 - M_{\mathrm{cov}}]$.

## 2. EvalOpt Architecture & Core Mechanisms

```text
          Candidate Pool r = (x, y_a, y_b) [Pre-split into Train / Val / Test by Source Group]
                                               │
                 ┌─────────────────────────────┴─────────────────────────────┐
                 ▼                                                           ▼
  [Pillar 1: Within-Dim Cross-Source Mining]                    [20% Random Anchor]
   • Group same-backbone/same-metric signals                    • Hashed by source ID before
     (≤1 vote/group/dim; internal conflict → abstain)             ranking
   • Count only within-dimension cross-source                   • Exposes shared blind spots
     conflicts: P(r) = Σ_q I_{within,q}(r)                        across all proxy signals
                 └─────────────────────────────┬─────────────────────────────┘
                                               ▼
            Reuse Same-Protocol Labels / Double-Blind Human Annotation + 3rd Adjudicator
                                               │
                                               ▼
┌────────────────────────────────────────────────────────────────────────────────────────────┐
│ [Pillar 2: Depth-First Diagnostic Evaluator Evolution]                                     │
│                                                                                            │
│  Direction d = (target error mode + proposed fix)      Initialize new direction: W = R = B │
│       │                                                                                    │
│       ▼                                                                                    │
│  1. Edit W within trust-region Scope (Level 1–3) ─► Candidate C (declare targets,          │
│     contrast cases & machine-checkable mechanism predictions upfront)                      │
│  2. Execute under matched conditions; log full intermediate Traces & paired gain g_C ± SE  │
│  3. Decoupled Two-Stage Verification:                                                      │
│     ├─ [Implementation Check] Audit Traces (+ open-source Blind 2nd Reader for saturation) │
│     │     └─ Failed ─► Stay in same direction to repair wiring; NEVER kill idea by score!  │
│     └─ [Effectiveness Check] Test Train/CHECK gain & zero regression on contrast cases     │
│           ├─ Passed ──► Confirm (R←C, W←C) or Stage (W←C, keep R)                          │
│           └─ Failed ──► Properly implemented yet ineffective ─► Roll back (W←R) & END d    │
│  4. Permanent Evidence: Even on Roll back, Traces, diffs & structured Lessons persist in H │
│  5. Periodic Sealed Val / CONFIRM check (returns ONLY promoted flag + best score, 0 cases) │
│        └─ Clears promotion gate (τ_Val / Bonferroni spending z_k) ─► Update global best B  │
└──────────────────────────────────────────────┬─────────────────────────────────────────────┘
                                               ▼
                 Freeze Final Best Evaluator B ─► Sealed Test / C2 Critique / C3 RL
```

### 2.1 Three-Layer White-Box Pointwise Specification (Open-Source Reference `microsoft/EvalOpt`)

To achieve both **fast pointwise evaluation at deployment** and **item-by-item implementation auditing during evolution**, EvalOpt's open-source reference implementation explicitly decomposes an evaluator program into three editable JSON layers (supporting text, image, and multimodal inputs, with automatic disk caching shared across `Task Sheet` and `Observations`):

| Architectural Layer | Core Responsibility & Execution Mode | Concrete Example (from `configs/t2i_seed.json`) |
| :--- | :--- | :--- |
| **1. Task Sheet** | Generated once solely from task input $x$ and shared across all candidate outputs for that task; extracts category, intended style, and required elements while never inspecting candidate outputs. | Extracts `category: landscape_nature`, target style, and required visual element checklist. |
| **2. Observations** | Records objective properties of a single output $y$ onto explicitly defined discrete ordinal levels, supporting both full-resolution inspection and "at a glance" inspection. | `missing_major_elements: 0 / 1 / 2 / 3+`, `sharpness_detail: 0..4`, `saturation: 0..4`. |
| **3. Preference Program** | Maps discrete observation levels to utility points, supporting both global rules and **Task-Conditioned Rules**. | Global `sharpness_detail: 0→-2 ... 4→+2`; conditioned `saturation when category in [landscape_nature]: 0→-1 ... 4→+1`. |

### 2.2 Pillar 1: Within-Dimension Cross-Source Disagreement Preference Mining

1. **Leak-proof upfront group splitting**: Before computing any signal or mining pairs, partition `Train / Val / Test` cleanly by **source input ID and dependency group** (bundling derivatives of the same source document, similar web templates, near-duplicate images, and shared research topics) to prevent cross-split leakage across candidates of the same task.
2. **Source grouping to prevent correlated-proxy collusion**: Each frozen signal $j$ casts a four-valued vote $u_j(r) \in \{-1, 0, +1, \bot\}$ on pair $r=(x, y_a, y_b)$ (prefers $y_b$, tie, prefers $y_a$, missing; the paper uses the 3-repeat median difference with a 2-point tie margin). Signals sharing a base model or underlying metric are collapsed into a single source group (the paper uses four judge source groups—**GPT-5.5, GPT-5.6 Sol, GPT-6 Astra, and Claude Sonnet 4.6**—plus domain-appropriate programmatic metrics). Each source group casts **at most 1 vote** per quality dimension $q$, and **abstains** whenever signals inside the group contradict one another, preventing prompt variants of the same model from masquerading as independent disagreement.
3. **Within-dimension conflict ranking (Eq. 2)**: Count only the number of quality dimensions $q$ on which **distinct source groups** cast opposite non-tie votes (one $+1$, one $-1$):
   $$P(r) = \sum_q I_{\mathrm{within}, q}(r)$$
   Cross-dimension trade-offs (e.g., clarity vs. completeness) are never miscounted as conflicts, nor are ties or missing votes.
4. **20% random anchor for shared blind spots**: Prior to truncating by descending $P(r)$, reserve **20%** of the budget upfront via deterministic hashing on source input IDs as random anchor pairs. In a four-domain anchor audit, the authors empirically find that even when two distinct judges reach unanimous non-tie agreement, humans still prefer the opposite output **7%–10%** of the time (SV3 4/55, IG1 5/59, TG1 5/51, AR1 4/47)—confirming that random anchors are an essential safety valve against correlated blind spots across all existing judges.
5. **Strict human-machine boundary & four-level feedback schema**: Automated signals **decide only which pairs to ask humans about—never who wins**. Human feedback follows a four-level structured schema: $H_0$ (overall preference), $H_1$ (per-dimension preference), $H_2$ (error type / severity / localization), and $H_3$ (optional free-text rationale); missing levels remain strictly blank rather than being imputed from automated scores.

### 2.3 Pillar 2: Depth-First Diagnostic Evaluator Evolution

EvalOpt's core algorithmic breakthrough is **cleanly decoupling direction continuation (`Continue / End`) from candidate adoption (`Confirm / Stage / Roll back`) and global retention (Val promotion)**.

#### (1) Decoupled Two-Stage Verification: Implementation Check vs. Effectiveness Check

Before launching any optimization direction $d$ (explicitly bound to a target error mode and proposed edit), the agent must declare upfront its **Contrast Cases** and **machine-checkable Mechanism Checks** (structured field predicates—never reason-text-only assertions or final-score proxies—and locked against post-run modification):

- **Implementation Check**: Audits execution traces rather than code diffs alone—did the evaluator reliably record the expected distinguishing observation across every repeat of the target error cases, and did the scoring program consume that observation as intended?
  - *Open-source enhancement—Blind Second Reader for Scale Saturation*: `evalopt/evolve.py` introduces a blind second reader that views both outputs simultaneously (randomized A/B order, blind to the human winner) and labels cited error pairs using the exact same field definitions. When the blind reader separates the two outputs into distinct levels yet the pointwise evaluator assigns both to the exact same level every time (e.g., collapsing onto `lvl`), the system accurately diagnoses **Scale Saturation**, instructing the agent to split that level's granularity instead of prematurely concluding the dimension is useless.
- **Effectiveness Check**: Only *after* the Implementation Check passes does pairwise agreement adjudicate whether the fix genuinely works:
  - *Paper control rules (Eqs. 5–6)*: At each step on a default **28-item local evaluation set** (up to 4 target error cases + 8 sampled contrast cases + a fixed direction panel $\mathcal{D}_d \le 8$ items, 2 repeats/item), compute the paired mean gain $\widehat{g}_{\mathcal{C}}(E, F) = \frac{1}{|\mathcal{C}|}\sum_{i \in \mathcal{C}}[\widehat{p}_i(E) - \widehat{p}_i(F)]$ (total gain $G_{\mathcal{C}} = |\mathcal{C}|\widehat{g}_{\mathcal{C}}$) alongside an empirical repeat-variance buffer:
    $$\operatorname{SE}_{\mathcal{C}}(E, F) = \left[\frac{1}{m}\sum_{i \in \mathcal{C}}\bigl(s_i^2(E) + s_i^2(F)\bigr)\right]^{1/2}$$
    (paired by item rather than arbitrary repeat slot, making it invariant to repeat permutations). If a candidate achieves a positive but inconclusive gain over $R$ ($0 < G \le \operatorname{SE}$) with zero contrast regressions and passing mechanism checks, it may trigger one pre-specified **Fresh Confirmation** pass (where only the fresh run decides).
  - *Open-source statistical upgrade (`evalopt/directions.py`)*: Splits task-disjoint data into `FIT / CHECK / CONFIRM` (default 1,500 / 1,000 / 1,500 pairs, scalable down for smaller datasets). On `FIT`, residual analysis (breaking down errors and ties by score-margin bands and task conditions) selects directions and runs coordinate-ascent joint reweighting (`joint_fit`). Then `CHECK` applies two formal hypothesis tests: (1) a **One-Sided Sign Test** comparing newly fixed vs. newly broken pairs and checking regressions beyond targeted errors; and (2) a **Cochran-Mantel-Haenszel (CMH) test stratified by existing score margin** (binning current $|\mathrm{margin}|$ at `(0.0, 1.0, 2.5, 5.0)` into $2\times 2$ contingency tables to test the new field's common odds ratio and signed $z$-score), rigorously verifying whether a new observation delivers genuine incremental predictive power **above and beyond the current evaluator's existing margin**.

| Implementation Check | Effectiveness Check | Direction Control & State-Machine Action |
| :---: | :---: | :--- |
| **Failed** | — (never veto an idea on score) | **Stay in the same direction to repair implementation** (fix untriggered tool, wire unconsumed feature, refine saturated scale); log score without ending direction |
| **Passed** | **Passed** | Direction works; update working/reference states via `Confirm` or `Stage` |
| **Passed** | **Failed** | Correctly implemented yet ineffective → **decisively terminate direction**, archive falsification evidence, and start a fresh direction from global best `B` |

#### (2) Three-State Version Machine (`W / R / B`), Scaffolding & Trust-Region Scope Adaptation

The controller maintains three explicit evaluator states under strict priority ordering (completeness checks → effective-change check → rejection rules strictly precede confirmation and staging):

- **`W` (Working)**: Active version under edit, permitted to form a temporary `Stage` chain of at most **2 steps** (sharing a stop-loss budget relative to `R` that never resets across consecutive stages); even allows explicitly declared **Scaffolding steps** that do not yet touch final scoring, which can be staged once independent pre-checks pass and remain unconfirmed until wired into scoring.
- **`R` (Reference)**: Local confirmation and rollback anchor within the active direction; `Confirm` ($R \leftarrow C, W \leftarrow C$) requires $G_{\mathcal{D}_d}(C, R) > \operatorname{SE}$, non-negative gain over parent, zero regression on every declared contrast case, and all mechanism checks passing. Any **harmful regression** ($G < -\operatorname{SE}$ or stop-loss $G + \operatorname{SE} \le -2$ pairs), mechanism check failure, or exhausted staging triggers `Roll back` ($W \leftarrow R$).
- **`B` (Best)**: Global optimum selected exclusively on the **full sealed Val set**. Starting any new direction enforces $W = R = B$, ensuring only independently validated net improvements carry across directions.
- **Three-level trust-region Scope Adaptation**: Restricts single-step edit radius across Level 1 (single component), Level 2 (multiple components within one functional group, initial default), and Level 3 (cross-group coordinated edits); 2 consecutive confirmed updates expand scope by 1 level, while any harmful rollback contracts it by 1 level (backed by a 24,000-character hard diff guardrail).
- **Direction circuit breakers**: A direction terminates upon agent-initiated diagnostic stop, **3 consecutive** charged rejections, **18 charged steps** within a single direction, or total budget exhaustion (100 units / 60 charged candidates).

#### (3) "Evidence Outlives Candidates" & Ladder-Style Sealed Validation

- **Rollbacks discard code but preserve diagnostics & Lessons permanently**: Even when candidate $C$ is rolled back and discarded, its execution traces, pair-flip logs, CMH statistics, and distilled structured **Lessons** (fixed fields: supporting error cases, applicability context, exception boundaries, and preserved correct cases) are permanently appended to history $H$. **If the agent later re-proposes an already falsified scoring rule verbatim, the controller rejects it outright before execution.**
- **Ladder-style sealed validation & monotonically stricter spending thresholds**: In the paper, sealed Val evaluation runs on a fixed cadence (every 3 charged steps + direction exit + termination, reserving 20 of the 100 budget units), promoting via Eq. (7):
  $$B \leftarrow \begin{cases} W, & \widehat{J}_{\mathrm{Val}}(W) - \widehat{J}_{\mathrm{Val}}(B) \ge \tau_{\mathrm{Val}}, \\ B, & \text{otherwise} \end{cases}$$
  The evolution agent **never inspects a single Val case or trace**, receiving only a binary promotion flag and the current best score. To further counter adaptive overfitting from repeated queries to `CONFIRM`, the open-source implementation (`evalopt/evolve.py`) adds input-clustered bootstrap testing and Bonferroni-style **alpha-spending thresholds**: promotion on the $k$-th validation check must clear $z_k = \Phi^{-1}\!\left(1 - \frac{1 - \Phi(z_{\text{confirm}})}{k}\right)$, growing monotonically stricter with each check.

## 3. Experimental Setup & Comprehensive Results

### 3.1 19-Domain Panoramic Evaluation (C1, Table 1 & Tables A6–A7)

Experiments span **19 equally weighted open-ended domains** across 4 task families (one evaluator independently evolved per domain). Every method starts from the identical domain Seed, uses the exact same revealed human preferences, the same frozen backbone (GPT-5.6 Sol: low effort for evaluator execution, medium effort for evolution), and the exact same **100-unit search budget** (100 units = cost of 10,000 single-pass Seed pairwise evaluations calibrated on Tune, billing every proposal, reflection, diagnostic, rejected candidate, and Val check), averaged over **5 independent search seeds** (11 / 22 / 33 / 44 / 55), with Val/Test scored by 3-run medians:

| Optimization Method (Same Seed, Same Feedback, 100-Unit Budget) | SV (5) | IG (6) | TG (5) | AR (3) | **19-Domain Mean ± SD (%)** | EvalOpt Advantage |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Seed Evaluator (initial domain baseline) | 61.7 | 58.6 | 67.6 | 57.0 | 61.5 ± 1.8 | **+8.0 pp** |
| Learned Signal Fusion (logistic reweighting of fixed signals) | 63.7 | 60.2 | 69.0 | 57.5 | 63.0 ± 1.7 | **+6.5 pp** |
| Meta-Harness (filesystem-level harness code optimization) | 64.2 | 60.9 | 69.9 | 57.8 | 63.7 ± 2.0 | **+5.9 pp** |
| SkillOpt (bounded skill-text optimization) | 64.8 | 60.7 | 70.3 | 58.3 | 63.9 ± 1.1 | **+5.7 pp** |
| GEPA (reflective full-program evolution, strongest baseline) | 64.7 | 61.6 | 69.4 | 59.3 | 64.1 ± 1.5 | **+5.5 pp** |
| **EvalOpt** | **70.6** | **67.2** | **74.6** | **64.2** | **69.6 ± 0.9** | — |

*(Note: Headline delta is computed from unrounded means, $69.55765 - 61.51504 = 8.04261$, reported as 8.0 pp; EvalOpt also achieves the lowest cross-block SD of **0.9**, making it the most stable method tested.)*

- **Universal 19/19 positive gains (Table A6)**: EvalOpt decisively beats both the Seed and all four baselines in every single domain, with per-domain gains over Seed ranging from **+3.6 to +11.3 pp**:
  - **Structured Visual SV (5 domains)**: SV1 Single Slide 57.0→64.7 (+7.7), SV2 Design2Code 68.0→74.8 (+6.8), SV3 WebDev Arena 64.5→74.7 (**+10.2**), SV4 PresentBench Full Deck 54.9→66.2 (**+11.3**), SV5 Slides-Align 63.9→72.5 (+8.6);
  - **Image & 3D IG (6 domains)**: IG1 CapArena 65.0→72.5 (+7.5), IG2 HPDv2 Text-to-Image 64.0→74.5 (**+10.5**), IG3 MagicBrush Image Editing 59.1→70.0 (**+10.9**), IG4 RefSR Super-Resolution 54.0→58.0 (+4.0), IG5 MATE-3D 55.2→64.0 (+8.8), IG6 3D Arena 54.4→64.4 (**+10.0**);
  - **Text Generation TG (5 domains)**: TG1 TL;DR Summarization 69.0→74.0 (+5.0), TG2 LFQA-E Long-Form QA 60.0→69.8 (**+9.8**), TG3 WMT MQM Translation 70.0→77.2 (+7.2), TG4 IF-RewardBench Instruction Following 68.0→77.3 (**+9.3**), TG5 HelpSteer2 Dialogue 71.0→74.6 (+3.6);
  - **Automated Research AR (3 domains)**: AR1 Ideation Arena 63.5→67.2 (+3.7), AR2 AbGen Ablation Design 53.3→60.0 (+6.7), AR3 AAAR Peer-Review Critique 54.1→65.3 (**+11.2**).
- **Reweighting fixed signals is nowhere near enough**: `Learned Signal Fusion` gains only +1.5 pp over Seed, proving that linear reweighting cannot substitute for structurally improving **how evidence is gathered, observation granularity, and task-conditioned scoring logic**.

### 3.2 Search-Strategy Ablations & Controlled Diagnostic Decision Experiments (Tables A8 & A9)

Comprehensive single-component ablations and controlled fault-decision tests across 4 representative diagnostic domains (SV3 WebDev, IG1 CapArena, TG1 TL;DR, AR1 Ideation Arena; 100 revealed groups, 100 search units, 5 seeds) pinpoint exact sources of gain:

| Search Strategy / Single-Component Ablation (Table A8) | 4-Domain Test Agreement (%) | Delta vs. Full | Mean Edits / Direction |
| :--- | :---: | :---: | :---: |
| **Full EvalOpt (diagnostic depth-first continuation)** | **72.1** | — | **3.8** |
| Fixed Scope (disable 3-level scope adaptation) | 68.7 | -3.4 pp | 3.8 |
| Fixed Patience (fixed step patience $k \in \{2,4,6\}$) | 68.2 | -3.9 pp | 3.6 |
| No Staging (disable `Stage`, require immediate confirmation) | 68.1 | -4.0 pp | 3.4 |
| Reduced Feedback (drop case-level traces, scores/checks only) | 68.0 | -4.1 pp | 3.5 |
| Text-Only EvalOpt (restricted to SkillOpt text fields only) | 67.9 | -4.2 pp | 3.0 |
| No Retained History (discard failure history on rollback) | 67.6 | -4.5 pp | 3.1 |
| History-Based Search (keep history, free to switch every step) | 67.4 | -4.7 pp | 1.6 |
| Immediate Branching (abandon direction on first unconfirmed edit) | 67.1 | **-5.0 pp** | 1.0 |

Even more illuminating is the **controlled diagnostic decision experiment (Table A9)** (20 Train-derived fault instances per failure class × 4 domains × 5 seeds), directly measuring decision accuracy when confronting "useful evidence needing integration (`Integrate`)," "untriggered tool needing repair (`Repair`)," and "implemented yet harmful edit needing termination (`End`)":

| Control Strategy | Integrate Pending Evidence ($\uparrow$) | Repair Untriggered Tool ($\uparrow$) | Terminate Harmful Edit ($\uparrow$) | Core Interpretation |
| :--- | :---: | :---: | :---: | :--- |
| History-Based Search | 36% | 47% | 66% | Switches directions prematurely, abandoning over half of salvageable fixes |
| Fixed Patience | 63% | 59% | **43%** | Blind persistence hurts stop-loss, clinging even to genuinely harmful directions |
| **EvalOpt (diagnostic continuation)** | **71%** | **74%** | **76%** | **Simultaneously persists through wiring repairs and cuts losses promptly** |

This head-to-head explains why EvalOpt and `Fixed Patience` average almost identical edits per direction (3.8 vs. 3.6) yet diverge by **+3.9 pp** in test accuracy: **the win comes not from trying more steps, but from trace-grounded discrimination between "not wired properly yet" and "genuinely unhelpful."**

### 3.3 Preference-Mining Yield & End-to-End Cost Analysis (Tables A10 & A11)

1. **SV1 live blind human annotation experiment (Table A11)**: Random sampling and disagreement mining share identical budgets—**100 slide pairs, 400 questions (100 overall + 300 per-dimension), and 900 single-rater annotations** (800 initial double-blind ratings + 100 reserved for third-rater adjudication):
   - **Decisive label yield**: Mined **324 (81.0%)** vs. Random **236 (59.0%)**, a net **+37.3%** increase (overall preference 78 vs. 54; per-dimension preference 246 vs. 182);
   - **Sharp tie-rate collapse**: Mined **52 (13.0%)** vs. Random **144 (36.0%)**, cutting wasted tie annotations by nearly two-thirds (unresolved cases only 24 vs. 20);
   - **Cost efficiency**: **36.0 vs. 26.2** decisive labels per 100 single-rater annotations (898 vs. 884 actual ratings consumed).
2. **4-domain 2×2 replay interaction & total compute cost (Table A10, 100 revealed groups)**:
   - Under EvalOpt search, disagreement mining boosts test accuracy from **70.3%** to **72.1% (+1.8 pp)** while raising total model + tool cost only from **102 to 106 units** (mining accounts for just 6 units; moreover, because EvalOpt avoids `Fixed Patience`'s 12-unit amortized patience-tuning cost, it outperforms `Random + Fixed Patience` [67.0%, 114 units] while costing *less*).

### 3.4 Independent Downstream Validation: C2 Critique Revision & C3 Reward Training (Tables A14–A16)

To prove that offline pairwise-agreement gains reflect genuine quality rather than test-set overfitting or fragile proxies, the authors conduct two **completely independent downstream blind evaluations** on fresh disjoint data across 4 domains (3 blind human raters per pair, ties = 0.5 wins, jointly tracking major regression rates and **out-of-loop objective external metrics**):

| Downstream Experiment & Arm (4-Domain Equal Mean, Table A16) | Human Win Rate (%) | Major Regression Rate ($\downarrow$) | Invalid Output Rate ($\downarrow$) |
| :--- | :---: | :---: | :---: |
| **C2 Critique Revision** (GPT-5.6 Sol generator, 2 rounds, 512 tok/round critique): Seed vs. $y_0$ | 57.5 | 10.0% | 1.0% |
| **C2**: **EvalOpt vs. $y_0$** | **63.6** | **7.5%** | **0.8%** |
| **C2**: **EvalOpt vs. Seed** / **EvalOpt vs. No-Critic** | **60.8** / **58.9** | — | — |
| **C3 Frozen-Reward RL** (Qwen3.5-9B LoRA r=16 + GRPO, 128 updates = 4,096 sequences): Seed vs. Base | 57.5 | 12.5% | 1.3% |
| **C3**: **EvalOpt vs. Base** | **62.1** | **10.0%** | **0.9%** |
| **C3**: **EvalOpt vs. Seed** | **59.1** | — | — |

| Out-of-Loop External Objective Metrics (Tables A14–A15, 3 paired blocks × 200 items) | C2 (Seed → EvalOpt, paired $\Delta$) | C3 (Seed → EvalOpt, paired $\Delta$) |
| :--- | :---: | :---: |
| **SV3 Web Render Success Rate (%)** | 98.2 → 98.2 (0.0 ± 0.5 pp) | 96.5 → 97.3 (+0.8 ± 0.8 pp) |
| **SV3 Held-Out Browser Functional Test Pass Rate (%)** | 79.1 → **84.5** (**+5.4 ± 1.7 pp**) | 68.4 → **74.3** (**+5.9 ± 2.5 pp**) |
| **IG1 Captioning VQAScore (0–100, clip-flant5-xxl)** | 76.4 → **79.5** (**+3.1 ± 0.3**) | 70.5 → **75.5** (**+5.0 ± 1.1**) |
| **TG1 Summarization Faithfulness AlignScore-large (0–100)** | 82.5 → **85.1** (**+2.6 ± 1.6**) | 75.5 → **79.1** (**+3.6 ± 1.7**) |

*(Note on evaluation hygiene: the authors strictly isolated VQAScore, AlignScore, and held-out browser assertions outside mining, tools, critique, rewards, and model selection—and explicitly excluded SummaC from independent downstream endpoints because SummaC had participated in preference mining. C3 also models clean reward hygiene: mean and SD are fixed on 256 Base outputs, frozen rewards are standardized and clipped to $[-3, 3]$, invalid outputs receive $-3$, and zero auxiliary length bonuses are added.)*

## 4. Limitations, Risks & Applicability Boundaries

1. **Heavy dependence on auditable intermediate execution traces**: Ablations show that removing case-level trace feedback (`Reduced Feedback`) immediately drops accuracy by **-4.1 pp**; if a target judge is an opaque black-box reward model or single-step holistic prompt emitting no structured observations, EvalOpt's Implementation Check has no foothold.
2. **LLM diagnostic attribution remains fallible**: Both `continue / end` decisions and error attribution rely on LLM reasoning rather than formal proofs (even in controlled tests, EvalOpt terminates genuinely harmful edits 76% of the time, leaving a 24% miss rate), making hard rejection circuit breakers, step ceilings, and independent trace spot-checks mandatory.
3. **Cross-domain transfer remains untested**: All 19 domains evolve one domain-specific evaluator independently; the paper explicitly does not test transferring an evaluator evolved on domain A to domain B, where divergent human preference norms could introduce domain bias.
4. **Residual Val adaptive overfitting & downstream Reward Hacking risk**: Even with Ladder-style sealed Val cases, repeated selection on a fixed Val split retains theoretical adaptive-overfitting risk (mitigated in the open-source codebase via alpha-spending thresholds); likewise, higher offline agreement never automatically immunizes downstream RL against reward hacking, preserving the need for out-of-loop external objective probes.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Maximize Scarce Human Calibration Budgets via Within-Dimension Cross-Source Disagreement + 20% Random Anchors

- **Anchored mechanism**: EvalOpt collapses same-backbone and same-metric signals into single source groups ($\le 1$ vote/dim, abstaining on internal conflict), ranks strictly by within-dimension cross-source conflict $P(r)$, and carves out a 20% source-hashed random anchor before ranking—boosting SV1 decisive human label yield from 59.0% to 81.0% (+37.3%) while slashing ties from 36.0% to 13.0%.
- **Implementation**: When running human calibration for a new open-ended benchmark (e.g., aligning rubric weights or auditing judge-human agreement) under a few-hundred-pair budget, avoid pure uniform random sampling and never treat three prompt variants of the same model family as independent votes. Instead: (1) assemble 3–4 heterogeneous source groups (cross-family LLMs/VLMs + deterministic code checks); (2) reserve a 15%–20% source-hashed random anchor first, then route pairs with **opposing cross-source judgments on the same rubric dimension** to double-blind experts with third-rater adjudication; (3) keep a strict firewall—signals only pick pairs, humans determine ground truth, preserving explicit `tie` and `unable_to_judge` labels without forcing spurious preferences.
- **Boundaries & pitfalls**: If the goal is estimating an **unbiased population accuracy / MAE** for a benchmark judge (as in [EvoCowork](./evocowork.md)'s human audit), the held-out audit sample **must use stratified random sampling rather than disagreement sampling**—disagreement mining belongs strictly in the **training/repair split (`Train`)**, never contaminating the held-out audit distribution.

### 2. Replace Holistic Black-Box Grading Prompts with Three-Layer White-Box Specs & Conditional Preference Programs

- **Anchored mechanism**: Open-source EvalOpt decouples pointwise judges into `Task Sheet` (task-only priors) → `Observations` (explicit discrete ordinal levels of single-output objective facts) → `Preference Program` (global and task-conditioned utility scoring), retaining $O(N)$ pointwise deployment while making every observation cacheable, trace-auditable, and statistically testable.
- **Implementation**: When designing judges for open-ended deliverables—long-form writing, code architecture, slides, web apps, or research reports—physically isolate task-requirement parsing from output-feature observation: run `Task Sheet` once per task (shared cached across all models for zero leakage and lower cost), require the judge to score discrete ordinal observations anchored to explicit criteria, and compute the final score via a transparent **conditional scoring table** rather than LLM mental arithmetic (e.g., penalizing verbosity much harder under a "concise brief" task condition than under a "comprehensive survey" condition).
- **Boundaries & pitfalls**: Finer ordinal scales are not automatically better—too many levels inflate LLM rating jitter relative to crisp 3–5 point scales; conversely, overly coarse scales trigger scale saturation, which should be refined selectively using the blind second-reader check below.

### 3. Iterate Judges with "Implementation Check First, Effectiveness Check Second" & Blind Second-Reader Scale-Saturation Detection

- **Anchored mechanism**: EvalOpt strictly separates checking whether an edit actually executed (`Implementation Check`) from checking whether agreement rose (`Effectiveness Check`)—abandoning directions on the first unconfirmed edit costs **-5.0 pp**—while the open-source codebase adds a **pairwise blind second reader** to diagnose **Scale Saturation** and a margin-stratified **CMH test** to verify incremental predictive power beyond existing score margins.
- **Implementation**: Whenever a prompt or rubric edit fails to improve dev-set agreement, **never immediately discard the idea and pivot**. Run a two-step diagnostic: (1) inspect intermediate traces on targeted errors to confirm whether the judge captured the defect and the scoring rule consumed it; if a pointwise judge maps clearly distinct outputs into the same bucket (while a blind pairwise second reader cleanly separates them), diagnose **Scale Saturation** and refine bucket definitions rather than dropping the criterion; (2) only after traces confirm faithful wiring—yet CMH incremental testing on `CHECK` fails or contrast cases regress—falsify and close the direction.
- **Boundaries & pitfalls**: Implementation checks must operate on machine-checkable structured field predicates; never let an LLM read free-form rationale text and self-certify that an edit landed (EvalOpt explicitly treats `reason-text-only` checks as unresolved).

### 4. Prevent Judge Overfitting via Task-Disjoint Three-Way Splits, Sealed Validation & Alpha-Spending Thresholds

- **Anchored mechanism**: EvalOpt splits `Train (FIT/CHECK) / Val (CONFIRM) / Test` strictly by source input and dependency groups (same document, template, image, or topic), **seals all Val cases and traces** from the editing agent (Ladder-style, returning only promotion status and best score), and in the open-source release tightens the $k$-th validation gate via $z_k = \Phi^{-1}(1 - \alpha_c / k)$.
- **Implementation**: Any automated or semi-automated prompt/rubric-tuning pipeline must defend against "judge overfitting to calibration data" just as rigorously as model training defends against test leakage: (1) split `FIT / CHECK / CONFIRM / TEST` strictly by task/source cluster so two outputs from the same prompt never straddle Train and Test; (2) restrict any rubric-editing agent exclusively to `FIT/CHECK` traces while sealing `CONFIRM/TEST`; (3) once selection queries a fixed validation set more than 3–5 times, enforce monotonically tighter significance thresholds (or rotate validation subsets) and report input-clustered bootstrap intervals plus missingness bounds.
- **Boundaries & pitfalls**: In tiny domains (like AR2 with only 50 Train / 20 Val / 30 Test), overly strict Bonferroni thresholds can block genuine improvements—balance this by reducing Val query cadence and tuning $\tau_{\mathrm{Val}}$ judiciously, never by breaking the seal on Val cases.

### 5. Enforce "Retained Failure Diagnostics + Banned Re-Proposals" & Out-of-Loop External Objective Probes

- **Anchored mechanism**: Ablations prove that dropping failure history on rollback costs **-4.5 pp** and dropping case-level traces costs **-4.1 pp**. EvalOpt archives traces, counterexamples, and structured Lessons from every rolled-back candidate and blocks verbatim re-proposals of falsified rules, while C2/C3 cross-validate offline gains using strictly isolated **out-of-loop external probes** (VQAScore, AlignScore, held-out browser assertions) alongside human blind evaluation.
- **Implementation**: (1) Maintain a structured `judge_lessons.json` for every benchmark judge (recording attempted rules, triggering counterexample IDs, whether an attempt failed implementation or was genuinely falsified, and non-regression contrast cases), requiring both humans and agents to consult it before editing to avoid circular regressions; (2) never treat rising offline pairwise human agreement as the sole release gate—before shipping a judge, run a lightweight downstream stress test (e.g., Best-of-N selection or 2-round Critique revision) monitored by **completely out-of-loop objective metrics** and major-regression audits to expose latent reward-hacking loopholes early.
- **Boundaries & pitfalls**: Any external metric that previously participated in preference mining or judge tooling (like SummaC in the paper) has already lost statistical independence and **must be excluded from external validation endpoints** to prevent circular self-confirmation.

## References & Provenance

- **Primary Paper**: [arXiv:2612.02431 — EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback](https://arxiv.org/abs/2612.02431) (2026-12)
- **Open-Source Repository**: [microsoft/EvalOpt](https://github.com/microsoft/EvalOpt) (MIT License) · [Project Page](https://microsoft.github.io/EvalOpt/)
- **Series**: Microsoft Research **AgentOpt** Series (same-KB sister note: [EnvOpt](./envopt.md); series also includes [SkillLens](https://arxiv.org/abs/2605.23899), [SkillOpt](https://arxiv.org/abs/2605.23904), [Resource2Skill](https://arxiv.org/abs/2606.29538), and [Freehand](https://arxiv.org/abs/2612.02442))
- **Knowledge Base Index Backlink**: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- **Verification Scope**: Directly inspected the full HTML text of `arXiv:2612.02431` (§1–§6, Table 1, Figs. 1–4, and Appendices A–D, Tables A1–A16) and verified official documentation and core source files in `microsoft/EvalOpt` (`README.md`, `docs/overview.md`, `evalopt/mining.py`, `evalopt/directions.py`, `evalopt/evolve.py`, `evalopt/program.py`), explicitly distinguishing the main paper protocol from statistical and saturation-detection enhancements in the open-source codebase.
