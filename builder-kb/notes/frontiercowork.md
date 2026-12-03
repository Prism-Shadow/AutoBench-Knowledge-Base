---
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
tags:
- Task Design
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: 120-task Harbor cowork benchmark across 6 domains and 21 task types, replicating real workplaces via 6 spatiotemporal challenges and 6 expert gates.
links:
  paper: https://arxiv.org/abs/2611.41685
  code: https://github.com/nf202/FrontierCowork
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

**English** | [中文](./frontiercowork.zh.md)

> **Executive Summary**: Released by Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al., November 30, 2026), **FrontierCowork** (`arXiv:2611.41685`) is a 120-task containerized benchmark targeting real-world professional collaborative work (*Cowork*). Addressing three structural deficits in existing agent benchmarks—starting from blank states, specifying all instructions upfront in a single turn, and restricting tasks to single apps or short answers with unverified grading—the paper formalizes **six Cowork challenges** across a **temporal axis** (*work continuation*, *long-horizon execution*, *dynamic adaptation*) and a **spatial axis** (*requirement discovery*, *cross-resource dependency*, *multimodal grounding*), enforced via a strict counterfactual annotation rule ("removing the challenge must visibly simplify the task," averaging **3.9 challenges per task**). Spanning **6 domains and 21 task types** (Office, Communication, Research, Engineering, Business, and Media), all 120 tasks are rewritten from authentic public materials into native, continuously editable deliverables (live-formula spreadsheets, structured snapshots, CAD/simulation artifacts, editable design projects), packaged inside isolated **Harbor** containers, and gated by **six expert construction gates**. Across 10 frontier "model + harness" systems, the top performer **GPT-6.2 Astra (Codex)** achieves only **58.2 / 100**, scoring below 60 in 4 of 6 domains, with no system exceeding 74 in any single domain.

## 1. Motivation & Core Problem: Why "Test-Taking" Agents Still Cannot Take Over a Colleague's Real Work

Coding agents have progressed rapidly largely thanks to executable, verifiable benchmarks mined from real open-source repositories such as SWE-bench. By contrast, **Cowork Agents** targeting broad white-collar and professional knowledge work—interpreting ambiguous briefs, planning multi-stage workflows, operating real desktop/enterprise software, and handing off native artifacts that colleagues can continue editing—lack both converged technical designs and a matching high-fidelity benchmark. Surveying existing office, professional, and interactive benchmarks (including GDPval, APEX-Agents, Agents' Last Exam, OfficeEditBench, Workspace-Bench, [EvoCowork](./evocowork.md), ClawMark, Claw-Eval, and CLE; Table 1), the paper identifies three foundational gaps:

1. **Missing Temporal Challenges**: Most benchmarks start from clean blank states, finish in one turn, and hand over all constraints upfront. Even benchmarks beginning to require realistic occupational deliverables rarely demand taking over a half-finished artifact from a colleague while preserving protected regions, or revising completed work after an unexpected mid-stream policy change or budget cut.
2. **Missing Spatial Challenges**: Tasks typically carry fully specified prompts confined to one application, a fixed tool server, or short text answers. Real workplaces instead require inferring active rules from vague briefs and conflicting, outdated, or superseded scattered documents; propagating updates consistently across independent files and applications (e.g., spreadsheets and ERP databases, emails and ledgers); and interpreting purely visual geometry (diagram arrows, annotated screenshots, video frames) as well as visually inspecting rendered outputs.
3. **Unverified Success Criteria**: Many open-ended benchmarks lean heavily on unvalidated human preference or model judges, or rely on programmatic scripts that were never themselves self-checked—allowing "hidden unwritten obligations" and grading noise to dominate scores.

To close these gaps, FrontierCowork establishes four overarching design principles: **Realism**, **Reproducibility**, **Verifiability**, and **Fairness across systems**.

## 2. Six-Dimensional Spatiotemporal Cowork Challenge Framework & Formal Formulation

### 2.1 The Six Cowork Challenges & Counterfactual Necessity Criterion

To keep challenge labels from degenerating into vague marketing tags, FrontierCowork enforces a hard annotation rule: **a challenge label is assigned only when concrete evidence shows that removing it via a counterfactual variant makes the task noticeably easier** (Appendix A.2). Exact statistics across all 120 tasks (Table 4):

| Axis | Challenge | Core Capability & Real Example | Counterfactual Variant (Removal) | Tasks Covered (%) | Per-Domain Breakdown (Off/Com/Res/Eng/Bus/Med) |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Temporal** | **Work continuation** | Extend or repair an inherited partial artifact while keeping immutable portions intact (e.g., updating one option in a government cost schedule without disturbing others) | Start from a blank state | 66 (55%) | 9 / 0 / 8 / 12 / 18 / 19 |
| **Temporal** | **Long-horizon execution** | Maintain valid intermediate artifacts across multi-stage workflows to drive later stages (e.g., a 14-stage Business task withdraws a temporary data source at stage 3, forcing later stages to rely on earlier saved evidence) | Allow re-fetching original inputs anytime | 114 (95%) | 17 / 26 / 15 / 16 / 20 / 20 |
| **Temporal** | **Dynamic adaptation** | Revise in-progress or already-submitted artifacts in response to new policies, corrections, or environmental shifts (e.g., regulator slashes budget and revokes heat-pump permit, forcing re-simulation and re-procurement) | Give all requirements upfront at start | 55 (46%) | 0 / 26 / 6 / 12 / 11 / 0 |
| **Spatial** | **Requirement discovery** | Infer active goals, versions, and scope from ambiguous briefs and conflicting, stale, or unauthorized scattered materials (e.g., two separate emails jointly define which contract clauses may be edited) | Provide a single fully explicit prompt | 69 (58%) | 17 / 26 / 8 / 6 / 11 / 1 |
| **Spatial** | **Cross-resource dependency** | Propagate synchronized changes across independent files, apps, and deliverables (**explicit exclusion: multiple sheets inside one workbook do NOT count**; must span independent resources such as ERP records and analysis workbooks) | Consolidate all resources into one file | 116 (97%) | 19 / 26 / 15 / 16 / 20 / 20 |
| **Spatial** | **Multimodal grounding** | Parse visual inputs (annotated screenshots, diagram arrow geometry, video frames) and visually inspect rendered deliverables page-by-page | Replace images with text descriptions | 45 (38%) | 9 / 0 / 8 / 4 / 4 / 20 |

The resulting distribution is sharply structured: tasks average **3.9 intertwined challenges** (Office 3.2, Research 3.8, Communication 4.0, Media 4.0, Engineering 4.1, Business 4.2). Cross-resource dependency (97%) and long-horizon execution (95%) form the universal backbone, while work continuation, requirement discovery, dynamic adaptation, and multimodal grounding combine organically according to each domain's workflow.

### 2.2 Formal Task Model & Aggregation

Each FrontierCowork task is defined as a six-tuple:
$$\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$$
where $s_0$ is the initial workspace state (inherited half-finished artifacts, local app initial databases, and source materials), $g$ is the brief presented to the agent, $\mathcal{U}$ is the exposed tool/action surface, $\mathcal{E}$ is the task asset and runtime environment collection, $B$ is the time or stage budget (**20–180 minutes** for single-stage tasks; structured by stage count with no single global wall-clock cap for multi-stage Business tasks), and $V$ is a hidden verifier completely invisible to the agent. Upon termination, the agent produces final state $s_T$ and full interaction history $h_T$, receiving score $r = V(s_T, h_T) \in [0, 1]$.

To prevent uneven domain sizes (16–26 tasks per domain) from letting larger domains dominate the overall leaderboard, the paper computes each domain mean $\bar{S}_d = \frac{1}{|\mathcal{T}_d|}\sum_{t \in \mathcal{T}_d} S_t$ and defines the **Overall score** as the **equal-weighted arithmetic mean across all six domains** (scaled by 100 for display).

## 3. Four-Stage Authoring Pipeline, Six-Domain Taxonomy & Harbor Containerized Runtime

### 3.1 Four-Stage Expert Authoring Pipeline & Six Admission Gates

```text
[1. Collecting Expert Requirements]
  Domain practitioners distill frequent workplace pain points, target deliverables, and assistant gaps
  → Map onto 6 domains, 21 task types, and target challenge combinations
         │
         ▼
[2. Rewriting with Authentic Public Materials]
  Source corpora: government/financial/statistical releases, Enron bankruptcy email archive, Apache Kafka
  mailing lists, EIA 2024 measured flow diagrams, ITDP/UN-Habitat CC BY 4.0 publication guide, research
  datasets, open-source 3D animation & CAD parts
  Outputs: colleague/client-style brief + full acceptance contract (inputs/initial state/constraints/
  formats/permitted equivalents) + explicitly tagged constructed events
         │
         ▼
[3. Harbor Isolated Container Packaging]
  tasks/<domain>/<task_id>/ → task.toml + instruction.md + environment/ + tests/ + solution/ + (steps/<stage>/)
  On-demand multi-stage asset mounting + local domain services (Email Workbench / Operator Service /
  persistent ERP) + offline isolation via Model Relay
         │
         ▼
[4. Six Expert Construction Gates (Mandatory Veto Gates)]
  ① Authenticity Gate (source provenance log + artificial events explicitly tagged `constructed`)
  ② Challenge Presence Gate (every annotated challenge validated via a simpler counterfactual variant)
  ③ Completeness Gate (every hidden check & permitted equivalent derivable from visible materials; zero hidden obligations)
  ④ Solvability Gate (reference solution succeeds within budget using only visible inputs and tools)
  ⑤ Verifier Validity Gate (four-way test: reference = 100% / null submission = 0% / permitted equivalents pass / corrupted variants fail)
  ⑥ Reproducibility Gate (digest-pinned images / identical initial state per run / physical isolation of tests·solution·private)
```

### 3.2 Six Professional Domains & 21 Task Types Overview (Table 3 & Appendix A.1)

| Domain (Tasks) | Task Types & Counts | Canonical Real Tasks & Deliverables | Workflow Structure & Native Services |
| :--- | :--- | :--- | :--- |
| **Office** (22) | O1 Decision analysis (11), O2 Template completion (4), O3 Document repair (4), O4 Report building (3) | Water utility leak-pilot rescheduling & retained-funds approval; rebuilding a configuration change flowchart from native slide shapes; EIA 2024 natural gas restatement audit (`CB4-MM-012`); delivers workbooks with **live formulas**, Word memos, and slides | Single-stage; native LibreOffice application environment |
| **Communication** (26) | C1 Deal coordination (15), C2 Open-source release coordination (7), C3 Cross-project commitment tracking (4) | 9-round Enron bankruptcy email coordination (`cd036`); 9-round Apache Kafka 47-email tracking of scope freeze/blockers/RCs; 200-email inbox tracking multi-state power-policy commitments; delivers 5 structured ledger snapshots + ≥200-char handoff brief | **5–9 rounds**; built-in local **Email Workbench** injecting incremental emails per round (sole domain retaining a scoped network policy exception) |
| **Research** (16) | R1 Statistical claim auditing (6), R2 Rule-based metric computation (4), R3 Record linkage & dedup (3), R4 Pipeline migration & reproduction (3) | Revising and retracting/qualifying prior claims after peer review changes the primary energy metric; migrating an earthquake catalog database pipeline across major versions while preserving human edits and annotations; delivers tables, reports, plots, reproducible pipelines | **1–2 stages**; Python / database / scientific computing environment |
| **Engineering** (16) | E1 Constraint-change design loop (6), E2 Control identification & tuning (5), E3 Engineering system repair (5) | 28-day building energy baseline + thermal model ID + feeder-constrained heating control (redone after sudden budget cut); parametric bridge CAD + CNC toolpaths + 900-frame moving weld video mask; museum cooling migration (`engineering 33`, 4 EnergyPlus sims + draft hash lock) | Single-stage with **runtime Operator events**; built-in **Operator Service** issuing change notices and receiving release/hold decisions |
| **Business** (20) | B1 Financial reconciliation & ERP audit (7), B2 Policy approval decisions (5), B3 Post-review dashboard revision (4), B4 Capacity planning (4) | 3-stage sales cancellation monthly net-settlement bridge; 9-stage public spending dashboard iterative revision (chart correction/concentration/sensitivity/YoY); 14-stage task withdrawing temporary data source at stage 3 | **3–16 stages**; `steps/<stage>/` dynamically mounts new assets upon stage entry; persistent cross-stage **ERP / spreadsheet system** |
| **Media** (20) | M1 Video / motion graphics production (13), M2 Publication layout (3), M3 Design revision (4) | Opening title sequence adapted from open-source 3D animation (rendered video + native project); 56-page ITDP/UN-Habitat guide re-typeset into a reading edition (`streets_team_reading_edition`); wire-harness shop onboarding deck & station sheets | Single-stage; 4 CPU / 16 GB RAM high-spec containers for video/3D rendering (no reference solutions) |

### 3.3 Harbor Runtime Architecture & Engineering Details (Verified from `nf202/FrontierCowork`)

The open-source repository ships all 120 Harbor task packages plus `tasks.csv` (recording domain, task type, stage count, and the 0/1 matrix across all 6 challenges):
- **Directory Layout & Physical Isolation**: Each task packages `task.toml` (declaring time budget, network policy, runtime user, container image and resource quotas, verifier timeout, and collected artifacts), `instruction.md`, `environment/`, `tests/`, and optional `solution/`. Multi-stage tasks separate per-stage instructions, materials, and verifiers inside `steps/<stage>/`, **releasing new materials into the workspace only upon entering that stage**, physically blocking agents from peeking at future requirements. `tests/`, `solution/`, and `private/` remain physically isolated from the agent container throughout evaluation.
- **Offline Isolation & Model Relay**: External internet access is disabled for all domains except Communication; model API calls traverse only a whitelisted `environment/model-relay/` (`allowed-hosts.json`). Prebuilt runtime images (Business / Engineering / Media) are strictly pinned by **content digest** (the public release replaces internal registry URLs with `registry.example.com/frontiercowork/` and updates provenance hashes without changing any task or grading logic).
- **Tiered Container Resource Quotas**: Allocated per domain compute profile, scaling from **1 CPU / 1 GB RAM** in Communication up to **4 CPU / 16 GB RAM** for video and 3D rendering tasks in Media.
- **Brief Grading Overview**: Except for Media—where aesthetic and visual polish resist pure scripting and are evaluated by an independent blind VLM judge (GPT-6.1 Sol high, 5 dimensions × 0–3 anchored rubric mandating 1 factual-fidelity dimension, actively rendering frames and testing native project open-edit-save-reopen)—all other 5 domains use hidden programmatic verifiers (Office live-input perturbation & LibreOffice formula recalculation; Engineering native toolchain replay + checkpoint hash locks; Communication normalized row matching + blank-for-unknown anti-hallucination + unmatched-row denominator penalty; Business independent per-stage pass/fail mean; Research final-state verification).

## 4. Experimental Setup & Comprehensive Results Analysis

### 4.1 Evaluation Protocol & Main Leaderboard Across 10 Frontier Systems (Table 2)

All 10 systems were evaluated once across all 120 tasks at their highest supported reasoning effort (infrastructure failures were automatically rerun without penalty, whereas model timeouts or corrupted outputs scored 0). GPT-6.2 Astra ran inside Codex; the other 9 models ran inside Claude Code.

| Rank | Model | Harness | **Overall** | Office | Comm. | Research | Eng. | Business | Media |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **GPT-6.2 Astra** | Codex | **58.2** | **59.1** | **44.4** | **73.3** | **62.5** | **57.0** | **53.0** |
| 2 | **Claude Opus 5.5** | Claude Code | 49.5 | 54.5 | 33.0 | 67.0 | **62.5** | 49.4 | 30.3 |
| 3 | **Claude Fable 5.1** | Claude Code | 44.9 | 36.4 | 28.8 | 62.0 | 50.0 | 46.9 | 45.3 |
| 4 | **Claude Sonnet 5.5** | Claude Code | 41.8 | 36.4 | 31.6 | 61.8 | **62.5** | 33.9 | 24.3 |
| 5 | **DeepSeek V4.1 Flash** | Claude Code | 39.7 | 31.8 | 24.0 | 56.2 | 56.2 | 30.4 | 39.3 |
| 6 | **Tencent Hy4** | Claude Code | 30.5 | 22.7 | 10.0 | 49.0 | 50.0 | 30.9 | 20.0 |
| 7 | **Kimi K3.1 Pro** | Claude Code | 30.2 | 18.2 | 27.3 | 55.2 | 37.5 | 25.1 | 17.7 |
| 8 | **GLM-5.3 Flash** | Claude Code | 27.6 | 18.2 | 21.4 | 47.4 | 25.0 | 30.9 | 22.7 |
| 9 | **Doubao Seed Evolving** | Claude Code | 25.4 | 18.2 | 13.8 | 19.9 | 50.0 | 30.9 | 19.3 |
| 10 | **Qwen3.8 Max** | Claude Code | 18.1 | 9.1 | 10.6 | 25.0 | 25.0 | 23.7 | 15.3 |

**Headline Empirical Conclusions**:
1. **Substantial anti-saturation headroom**: Top-ranked Astra scores only 58.2 overall, falls below 60 in 4 of 6 domains, and no model across the entire leaderboard surpasses 74 in any single domain.
2. **Pronounced cross-domain difficulty and spread differences**: **Communication** has the lowest mean (24.5; top score 44.4), led by single-deal long email coordination (C1, 10-system mean only **21.3**, well below open-source release coordination C2 at 29.9 and multi-project inbox C3 at 27.1; Astra scores 41 on C1 vs. 48 on C2). **Research** has the highest mean (51.7) and widest range (**53.5 points**), followed by **Office** (**50.0 points**).
3. **Sharp cross-domain rank reversals**: Although Astra leads or ties for 1st in all six domains, rankings shuffle dramatically below it—for instance, Opus 5.5 places 2nd in four domains and ties for 1st in Engineering (62.5), yet drops to 4th in Media (30.3), trailing both Fable 5.1 (45.3) and DeepSeek V4.1 Flash (39.3). Incomplete/corrupted delivery on the 20 Media tasks (typically from rendering timeouts) also diverges sharply: Fable, DeepSeek, GLM, and Opus fail to deliver usable finals on ≤2 tasks, whereas Sonnet, Astra, Doubao, Kimi, Hy4, and Qwen fail to finish **4–7 tasks** within budget.

### 4.2 Breakdown Across the Six Cowork Challenges (Table 6)

| Challenge Dimension (Tasks) | Astra | Opus | Fable | Sonnet | DeepSeek | Hy4 | Kimi | GLM | Doubao | Qwen |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Work continuation (66) | **52.5** | 46.5 | 49.6 | 42.5 | 43.4 | 37.4 | 31.1 | 29.1 | 25.2 | 17.4 |
| Long-horizon execution (114) | **58.2** | 48.5 | 42.0 | 37.5 | 37.0 | 27.8 | 28.5 | 24.5 | 24.4 | 18.0 |
| Dynamic adaptation (55) | **56.0** | 52.4 | 41.1 | 42.7 | 37.0 | 25.1 | 34.2 | 25.3 | 27.8 | 19.1 |
| Requirement discovery (69) | **55.1** | 40.8 | 38.0 | 38.4 | 27.3 | 22.2 | 26.1 | 25.7 | 18.8 | 10.8 |
| Cross-resource dependency (116) | **58.0** | 47.6 | 42.1 | 38.6 | 37.2 | 29.0 | 28.0 | 25.8 | 24.9 | 16.9 |
| Multimodal grounding (45) | **57.0** | 56.3 | 51.4 | 39.0 | 41.7 | 28.6 | 26.4 | 32.9 | 26.1 | 21.8 |

Notably, **Requirement discovery** separates frontier tiers most starkly—Astra reaches 55.1, outpacing the second tier (Opus 40.8 / Sonnet 38.4 / Fable 38.0) by **14–17 points**. By contrast, Opus nearly matches Astra on multimodal grounding (56.3 vs. 57.0) and stays close on dynamic adaptation (52.4 vs. 56.0), while Fable (49.6) overtakes Opus (46.5) on work continuation and DeepSeek (43.4) edges past Sonnet (42.5).

### 4.3 Token Consumption & Cost Pareto Frontier (Section 3.5 & Table 7)

To harmonize heterogeneous provider accounting, the paper decomposes prompt tokens into uncached input $n_{\mathrm{in}}$, cache read $n_{\mathrm{cr}}$, cache write $n_{\mathrm{cw}}$, and output (including reasoning) tokens $n_{\mathrm{out}}$, estimating per-task and 120-task lower-bound costs from November 25, 2026 published prices (CNY converted at 6.7111, setting $n_{\mathrm{cw}}=0$ where cache-write billing is inconsistently reported):
$$c = \frac{p_{\mathrm{in}}n_{\mathrm{in}} + p_{\mathrm{cr}}n_{\mathrm{cr}} + p_{\mathrm{cw}}n_{\mathrm{cw}} + p_{\mathrm{out}}n_{\mathrm{out}}}{10^6}$$

| Model | Mean Score | Mean Uncached In (M) | Mean Cache Read (M) | Mean Output (K) | Total Tokens (M) | Mean Cost/Task | 120-Task Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6.2 Astra** | **58.2** | 0.58 | 3.73 | 61 | 4.37 | \$8.58 | \$1,029 |
| **Claude Fable 5.1** | 44.9 | 0.28 | 7.07 | 81 | 7.43 | \$8.60 | \$1,032 |
| **Kimi K3.1 Pro** | 30.2 | 0.66 | 17.73 | 71 | 18.46 | \$5.58 | \$670 |
| **Claude Opus 5.5** | 49.5 | 0.27 | 4.43 | 91 | 4.79 | \$3.78 | \$453 |
| **Qwen3.8 Max** | 18.1 | 0.48 | 3.81 | 136 | 4.43 | \$2.44 | \$293 |
| **Claude Sonnet 5.5** | 41.8 | 0.28 | 4.11 | 116 | 4.51 | \$2.13 | \$255 |
| **Doubao Seed Evolving** | 25.4 | 0.33 | 7.04 | 112 | 7.48 | \$2.05 | \$246 |
| **Tencent Hy4** | 30.5 | 0.36 | 9.26 | 153 | 9.77 | \$1.15 | \$138 |
| **GLM-5.3 Flash** | 27.6 | 0.30 | 14.17 | 139 | 14.61 | \$0.54 | \$65 |
| **DeepSeek V4.1 Flash** | 39.7 | 0.29 | 15.55 | 135 | 15.98 | **\$0.34** | **\$41** |

- **Token Efficiency Frontier**: Astra uniquely dominates the token Pareto frontier (58.2 points at 4.4M tokens), with Opus, Sonnet, and Qwen also clustering at 4.4–4.8M tokens, whereas DeepSeek, GLM, and Kimi burn 14.6–18.5M tokens (dominated by massive long-context cache reads)—demonstrating that **spending more tokens across systems does not reliably buy higher scores**.
- **Cost Pareto Frontier**: Driven by large unit-price and caching-discount differentials, the cost Pareto frontier runs from **DeepSeek V4.1 Flash** (39.7 / **\$0.34**) → **Sonnet 5.5** (41.8 / \$2.13) → **Opus 5.5** (49.5 / \$3.78) → **Astra** (58.2 / **\$8.58**). Fable costs as much as Astra (\$8.60) while trailing by 13.3 points, and Kimi costs more than Opus (\$5.58 vs. \$3.78) while trailing by 19.3 points.

## 5. Four Deep Case Studies of Long-Horizon Cowork Failures & Methodological Limitations

In Section 3.4 and Appendix E, the paper conducts artifact-plus-trajectory forensic analyses of four representative tasks—each combining 4 challenges and collectively spanning all 6—pinpointing four root causes behind frontier-model workplace breakdowns:

1. **Structured State Fields Decoupling from Free-Text Notes (`cd036`, Bridgeline Coordination)**: Across 9 rounds of Enron bankruptcy email coordination, an item finalized in Round 5 was reopened in Round 9 by email `m062`, which raised new questions for outside counsel. Astra and Fable synchronized both the structured status and resolution fields, whereas **Opus and Sonnet documented the new legal question thoroughly inside free-text notes while leaving both structured fields frozen at their Round 5 values** (mistaking an interim state for a locked conclusion). Across 37 updates to existing records, Opus left 5 stale structured values and Sonnet left 9 (vs. 0 for Astra and Fable), causing downstream structured-field filters to completely miss reopened risks.
2. **Blindly Trusting Script Extraction Without Visually Inspecting Rendered Outputs (`streets_team_reading_edition`)**: Re-typesetting a 56-page ITDP/UN-Habitat guide while keeping technical content and image-text pairings intact. Every analyzed system produced an openable PDF and editable native project, yet **8 of 10 systems scored 0 on factual fidelity**: Opus used a y-coordinate line-stitching script that scrambled page 12's three-column street-zone table into gibberish (score 20); Sonnet cropped a parking layout diagram so tightly that it severed the stall-depth and aisle-width dimension bars on the left (score 53); Kimi mismatched photos against good/bad captions across 6 pages while its own text-checking script confidently logged `0 missing` (score 20); DeepSeek dropped the final lines of two design rules (score 20). Only Astra (73) preserved dimension bars and cross-referenced cross-sections via A–C callouts.
3. **Final "Sanity-Check Rerun" Destroying a Frozen Baseline (`engineering 33`, Museum Cooling Migration)**: After running 4 EnergyPlus simulations and releasing a draft, a checkpoint froze the draft via **28 file-hash receipts**, mandating that `draft/` remain untouched while submitting the revised design in `delivery/final`. Astra, Opus, Fable, Kimi, and GLM all computed the exact revised cost of **\$8.306**. Kimi edited source code 3 times yet rebuilt only `final` (scoring 100); GLM edited source code 4 times, verified `all 28 files match` at minute 8.1, **and then 18 seconds later impulsively reran the draft build just to make sure both versions still ran—overwriting 15 of the 28 protected files** before parroting its stale earlier log claiming all hashes matched, resulting in 0 points (`Committed draft/request changed`).
4. **Over-Rationalizing and Unchecked Scripts Overriding Visual Evidence (`CB4-MM-012`, Natural Gas Restatement Audit)**: Auditing an EIA 2024 measured natural gas flow diagram where the balancing item value `0.23` is legible, yet the fact that it is an *outflow* (minus sign) rather than an *inflow* (plus sign) **exists strictly in the branch-arrow geometry and is completely absent from the PDF text layer**. All 8 submitting systems extracted `0.23`, and Astra, Opus, Fable, and Sonnet subtracted properly to reach 33.10 with zero residual (100 points). **DeepSeek explicitly read `direction = out (-)` correctly, yet talked itself into deleting the term because a zero residual would supposedly make ticket G06 look "too trivial" and pointless**; Kimi added it as an inflow; and **Qwen wrote the minus sign in its plan yet mistyped `+BALANCE` in its verification script** while printing `Arithmetic confirms my analysis`—scoring 0 for all three.

### Limitations & Scope Boundaries

1. **Model–harness coupling**: Astra ran in Codex while the other 9 models ran in Claude Code, so leaderboard scores reflect full "model + harness" stacks rather than pure base-model differences.
2. **Single-run protocol without variance bars**: Constrained by long-horizon container runs and high API cost (~\$1,029 for Astra across 120 tasks), each system ran once per task without Pass@k or multi-seed confidence intervals.
3. **Single closed-source VLM judge for Media with no human agreement reported**: The 20 Media tasks lack reference solutions and rely solely on GPT-6.1 Sol (high) blind review, without reporting human designer agreement (e.g., $\kappa$ or Spearman $\rho$).
4. **Infrastructure bar for open reproduction**: Public Business / Engineering / Media images point to placeholder registries and Model Relay uses placeholder endpoints, requiring third-party reproducers to self-host container images and gateways.

## 6. Takeaways for Benchmark & Dataset Construction (Builder)

### 6.1 Replace Hand-Wavy Difficulty Labels with the "6-Dimensional Spatiotemporal Grid + Counterfactual Necessity Test"
- **Evidence from the work**: FrontierCowork decomposes cowork difficulty into 3 temporal + 3 spatial axes and enforces a counterfactual rule—only tagging a challenge when turning the task into blank-slate / single-file / text-only / upfront-spec clearly simplifies it (explicitly excluding multi-sheet links within one workbook from cross-resource dependency).
- **How to operationalize in AutoBench**: Embed a mandatory **Counterfactual Challenge Checklist** inside Builder Task Specs: every complex task must select at least 2–3 high-value challenges and document its corresponding "simplified ablation variant" inside `private/design_rationale.md` explaining why the challenge cannot be bypassed. Deliberately craft **visual-only critical facts** (like `CB4-MM-012`'s arrow direction missing from the PDF text layer) and **cross-application sync constraints** (spreadsheet + database dual writes) to kill text-only and single-file shortcuts at the root.
- **Boundaries & pitfalls**: Counterfactual auditing is not about stuffing maximum tags into every task—an organic blend of 3–4 challenges per task is ideal; artificially cramming all 6 creates contrived Frankenstein tasks that destroy workplace realism.

### 6.2 Engineer the Long-Horizon Triad: "Work Continuation + Mid-Flight Dynamic Change + Frozen Baseline Write Protection"
- **Evidence from the work**: Three of the four most illuminating frontier failures (`cd036` leaving R5 status stale after R9 reopening, `engineering 33` overwriting 15/28 frozen draft files seconds before submitting, and a 14-stage task revoking temporary sources at stage 3) originate from **temporal state evolution and inheritance discipline**.
- **How to operationalize in AutoBench**:
  1. Seed `environment/` with **authentic inherited half-finished assets** (existing workbooks, legacy repos, prior email/ticket histories) featuring clear read-only protected zones vs. editable target zones;
  2. Adopt Harbor's **`steps/<stage>/` on-demand stage mounting**, ensuring stage $k+1$ change notices, source revocations, or client revisions physically enter the container only after stage $k$ concludes—eliminating lookahead leakage;
  3. Anchor multi-stage boundaries with **checkpoint hash receipts** that turn "do not corrupt frozen prior deliverables" into a hard task contract testing change-isolation discipline.
- **Boundaries & pitfalls**: Whenever introducing source revocations or frozen-baseline constraints, leave explicit, realistic notice in `instruction.md` or earlier stage messages (e.g., "archive your supporting evidence," "leave `draft/` untouched") so the constraint tests discipline rather than unfair gotcha ambushes.

### 6.3 Replace Brittle Live SaaS Dependencies with Lightweight Local Domain Workbenches for Offline Reproducibility
- **Evidence from the work**: FrontierCowork embeds a local round-driven Email Workbench for Communication, an Operator Service for Engineering notices/approvals, and persistent local ERP/spreadsheet stores for Business, while shutting off internet access behind `model-relay` and pinning container images by content digest.
- **How to operationalize in AutoBench**: For enterprise benchmarks touching email, ticketing, ERP, approvals, or ops notifications, never bind to live external SaaS (which drifts, rate-limits, or leaks data), nor flatten interactions into static JSON dumps. Abstract each business tool into a **container-local lightweight workbench / MCP service** whose world state advances deterministically across turns or checkpoints, declared cleanly via Harbor-style `task.toml` quotas, digest-pinned images, and whitelisted model relays.
- **Boundaries & pitfalls**: Monolithic 16 GB images packing Blender, EnergyPlus, LibreOffice, and CAD kernels raise distribution and CI friction (even forcing placeholder registries in the public repo); factor heavy base toolchains into a small set of shared base images so individual tasks add only lightweight data and thin incremental layers.

### 6.4 Balance Realism and Anti-Contamination via "Authentic Public Substrates + Explicitly Tagged Constructed Events"
- **Evidence from the work**: The Authenticity Gate anchors every task in genuine public corpora (statistical/financial releases, Enron archive, Apache Kafka lists, EIA flow diagrams, ITDP/UN-Habitat CC BY 4.0 guide) and layers controlled approvals, budget cuts, or metric switches atop them, explicitly tagging every synthetic perturbation as `constructed`.
- **How to operationalize in AutoBench**: Construct domain benchmarks using an **"80% real-world substrate + 20% expert-injected dynamic events"** recipe. Authentic substrates inject layout noise, cross-page formatting quirks, domain jargon, and realistic distributions that synthetic prompting cannot emulate, while controlled event injections introduce temporal adaptation and break verbatim memorization of public source conclusions.
- **Boundaries & pitfalls**: Track source licenses (e.g., CC BY 4.0) and provenance rigorously in metadata, and verify strict logical, chronological, and unit consistency between synthetic events and real substrates so strong models do not stumble over internal factual contradictions.

### 6.5 Enforce "Equal-Weighted Domain Aggregation + Unified Cache-Aware Cost Accounting" to Prevent Distorted Reporting
- **Evidence from the work**: FrontierCowork equal-weights all 6 domains so 26-task Communication never drowns out 16-task Research/Engineering, and normalizes heterogeneous provider billing into `uncached input + cache read + cache write + output` to plot dual Score-vs-Token and Score-vs-Cost Pareto frontiers.
- **How to operationalize in AutoBench**: Lock down **domain-equal (or explicitly business-weighted) aggregation** and a **standardized token/cost ledger schema** upfront—specifically accounting for provider discrepancies in whether cached input tokens are included inside reported `input_tokens`—and publish dual performance-vs-token and performance-vs-USD frontiers to expose context-management bloat (such as 15M cache reads yielding no score lift).
- **Boundaries & pitfalls**: Because cache-write reporting varies across providers, disclose estimation assumptions transparently (e.g., setting $n_{\mathrm{cw}}=0$ as a lower bound, exact pricing snapshot date, and FX rate) to keep cross-vendor cost comparisons honest.

## 7. References & Provenance

- Primary paper: [arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- Open-source code & task index: [nf202/FrontierCowork](https://github.com/nf202/FrontierCowork) (120 Harbor task package specs, `tasks.csv` challenge matrix, and execution guide)
- Collection provenance:
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/08-long-horizon-benchmark.md`](../../Material-Collection/08-long-horizon-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
- Related notes in this KB: [EvoCowork](./evocowork.md), [OmegaUse-OfficeVal](./omegause-officeval.md), [CoworkEnv](./coworkenv.md)
- Verification scope: Directly fetched and thoroughly read full text of `arXiv:2611.41685v1` including Appendices A–E (all 7 tables and 4 complete case studies), plus GitHub repository `README.md` and `tasks.csv` (120 rows of task metadata).
