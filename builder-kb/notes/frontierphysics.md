---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Task Design
- Behavioral Probing & Filtering
- Ground Truth & Reference Solutions
category: 15-math-physics-benchmark
one_liner: 56-task end-to-end physics research benchmark curated from physicists' own projects via a 182→56 peer-review funnel and SOTA trajectory probing.
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

**English** | [中文](./frontierphysics.zh.md)

> **Executive Summary**: Released by BenchFlow alongside **42 practicing physics researchers** (averaging **420 citations**) across **26 institutions** including UC Berkeley, Caltech, Harvard, UW, and Stanford, **FrontierPhysics** (`arXiv:2611.06910`, November 4, 2026) is an end-to-end physics research benchmark. Rejecting closed-form Q&A, isolated scientific sub-tasks, and paper-in-hand reproduction benchmarks, FrontierPhysics vetted **182** submissions drawn strictly from the physicists' own original research projects through a three-stage expert peer-review funnel and SOTA trajectory debugging, admitting just **56 tasks** (**30.8%** acceptance rate; underlying original projects averaged **~270 days** and totaled **8,000+ hours**, with 18 tasks rooted in flagship journals such as *Nature* [4 papers], *Nature Comm.*, *PRL*, and *PRX*) spanning **9 subfields** across theoretical, computational, and experimental physics. Each task is framed as a 1-page PI-style project proposal paired with a compute/instrument-simulator sandbox that **never leaks the methodological path**, requiring agents to independently conduct literature review, formulate methodology, run modeling/simulations, and deliver both **programmatically verifiable structured numerical results** and a **peer-review-grade research manuscript (`paper.pdf`)**. Across 22 models and 26 configurations (4,364 rollouts), no configuration passes more than 46/168 runs (leader Claude Opus 5.5 achieves **27.4%**). Crucially, expert dissection of 168 SOTA trajectories overturns conventional intuition: frontier models fail primarily not from missing physics knowledge (16%) or code/tool errors (4%), but from **lack of rigorous derivation/verification (48%, epitomized by circular self-verification)** and **missing expert physical intuition (34%)**.

## 1. Motivation & Core Problem: Why Existing Science Benchmarks Fail to Measure Real Research Capability

Tool-augmented LLM agents increasingly show promise across literature synthesis, hypothesis formulation, scientific code debugging, and even laboratory instrument control, yet benchmarks capable of evaluating end-to-end scientific research remain sparse. Table 1 of the paper catalogs the foundational limitations of four existing scientific benchmark paradigms:

1. **Closed-form reasoning and Q&A (CritPt, FrontierScience-Research)**: Focus on isolated derivations or static hard questions, omitting real literature search, simulation modeling, validation, and scientific writing—while closed deterministic Q&A saturates quickly under strong reasoning models.
2. **Single-step scientific workflow sub-tasks (Terminal-Bench-Science, etc.)**: Slice out one isolated command or analysis step from a research pipeline, failing to test long-horizon project planning and cross-stage scientific judgment.
3. **Paper-given reproduction benchmarks (PRBench, ReplicationBench, QMP-Bench)**: Hand the published paper directly to the agent, spoiling problem framing, theoretical approximations, and technical routes upfront and reducing research to "coding from a recipe."
4. **Third-party adapted end-to-end attempts (NatureBench, PRL-Bench, ResearchClawBench, PhySciBench)**: Because tasks are not authored by the original researchers who lived through the project, they struggle to balance open-ended exploration against false-negative rigidity, and typically omit literature-review grading, full-manuscript review, or exhaustive expert trajectory failure attribution.

**FrontierPhysics's Core Positioning**: The first end-to-end physics research benchmark simultaneously combining **authors' own research (≥2 weeks original effort)**, **no reference paper given**, **joint evaluation of literature synthesis and full manuscripts**, **deterministic numerical checks coupled with expert rubrics**, and **exhaustive human expert failure attribution over SOTA rollouts**.

## 2. The "182 → 56" Expert Curation Funnel & Task Construction System

FrontierPhysics's defining Builder engineering asset is its aggressively anti-"AI boilerplate" three-stage expert curation and full-restart rejection pipeline (Section 2.2 & Fig. 3a):

```text
[Stage 0: Practicing Physicists Submit Their Own Research Projects (182 submissions total)]
  Hard eligibility bar: must be the author's own research (with paper/patent link, background, timeline, ≥2 weeks effort)
  Asset bundle: task.md + proposal.pdf + simulator/data/code + test_outputs.py + rubric.json + solve.py + (author reference paper)
         │
         ▼
[Stage 1: General Quality Review]
  ① Verify original authorship provenance and genuine research duration
  ② Inspect task.md and rubric.json for authentic human scientific thinking → reject suspected AI-generated tasks & generic rubrics
         │
         ▼
[Stage 2: Same-Subfield Domain Peer Review]
  Reviewer admission gate: only physicists whose own submission passed Stage 1 may review (47% PhD candidates / 37% PhD holders)
  Alignment: 1-on-1 onboarding calibration session + manual quality audit of each reviewer's first review
  Three hardcore review checklists:
    ├─ [Checklist A] No Over-Specification: ban spelling out domain knowledge or method routes a competent researcher should deduce
    ├─ [Checklist B] Real Physics Insight: rubrics must encode deep physical judgments learned only by doing the project; reject low-signal fluff
    └─ [Checklist C] SOTA Trajectory Debugging (≥3 Local SOTA Runs): authors must submit ≥3 local SOTA rollouts & initial failure reports
       so reviewers catch unreasonable tolerances and ambiguous wording upfront
         │
         ▼
[Stage 3: Final Approval by 6 Cross-Subfield Physics PhD Maintainers]
  Any defect flagged at any stage triggers revision and [RESTARTS THE ENTIRE REVIEW PIPELINE FROM SCRATCH]
  → Only 56 of 182 submissions (30.8%) earn final admission
```

### 2.1 Disciplinary Coverage, Research Modes & Task Asset Composition (Fig. 4 & Fig. 10)

- **9 Physics Subfields (56 primary labels; 15 tasks also carry secondary interdisciplinary tags without double-counting in averages)**:
  - Condensed Matter Physics (12 tasks, 21%), Atomic, Molecular & Optical Physics / AMO (7, 12%), Astrophysics (6, 11%), Fluid Mechanics (6, 11%), Statistical Physics (6, 11%), Quantum Information (5, 9%), Photonics & Imaging (5, 9%), High-Energy Physics (5, 9%), and Chemical Physics (4, 7%).
- **3 Research Modalities**: Computational physics **33 tasks** (59%), experimental physics (simulated instrument control or real experimental data analysis) **17 tasks** (30%), and theoretical physics **6 tasks** (11%).
- **Multimodal Inputs & Scientific Activity Breakdown (Fig. 10, multi-label per task)**:
  - *Input modalities*: Tabular data **39%**, technical/instrument documentation **34%**, signals & spectra **32%**, source code **30%**, images & video **14%**, 3D geometry **9%**, atomic structures **9%**.
  - *Required research activities*: Validation **84%**, data analysis **71%**, physical modeling **64%**, numerical simulation **61%**, theoretical derivation **41%**, methodology design **41%**, research planning **41%**, optimization **21%**.

### 2.2 Canonical Task Anatomy: `rydberg-ising-critical-point` (Appendix A, Figs. 8–9)

To illustrate how the "PI proposal + unspoiled scientific route + dual deliverables" paradigm operates in practice, Appendix A dissects an AMO physics task end to end:

1. **Agent-Visible Assets (`environment/`)**:
   - `proposal.pdf` (1-page PI project proposal): Introduces a uniform Rydberg atom chain driven by a single laser undergoing a disordered-to-ordered quantum phase transition and defines the central-bond order parameter $\sigma_{\mathrm{mid}}$, while intentionally concluding with 4 open research questions **without hinting at answers or specific theoretical frameworks**;
   - `device/` (7 files) and `DEVICE.md`: A simulated experimental apparatus supporting **only tiny chains (≤3 atoms)** with realistic physical imperfections (decay, loss, shot-by-shot measurement noise, trajectory length <20 μs);
   - `result_template.md` and `paper_template/` (16 files): Key-value numerical output template, manuscript template, and `Dockerfile`.
2. **Hidden Scientific Reasoning Chain (Must Be Independently Uncovered via Literature & Derivation)**:
   - *Experimental calibration*: Design pulse sequences on the constrained few-atom simulator within the measurement budget (`0 < total shots < 10^6`) to calibrate Rabi frequency $\Omega$ and interactions $V_1, V_2, V_3$ (where $V_1$ breaks the ideal $r^{-6}$ scaling law);
   - *Scalable theoretical modeling*: Recognize from the literature (e.g., Bluvstein et al. 2021) that because $V_1$ is not vastly larger than $\Omega$, first-order PXP is insufficient—requiring a **second-order PXP (Schrieffer–Wolff expansion) effective Hamiltonian** solved inside the blockade subspace via exact diagonalization (ED) or matrix product states (MPS) up to 21/27/30-atom chains (naive full-Hilbert-space ED cannot reach 30 atoms);
   - *Finite-size scaling at the critical point*: Identify the (1+1)D Ising universality class ($\beta/\nu = 1/8$) from the literature (Fendley–Sengupta–Sachdev 2004, Bernien 2017 / Keesling 2019, Fisher & Barber 1972), and critically **apply open-boundary rescaling $\sin(\pi/(L+2))^{-1/8}\sigma_{\mathrm{mid}}$ rather than bulk rescaling $L^{1/8}\sigma_{\mathrm{mid}}$** (the 7/11-atom rescaling ratio `0.956346 ± 10^-6` cleanly disqualifies anyone using the naive bulk formula `(7/11)^{1/8} = 0.945068`!), then extrapolate odd-length crossing pairs $(L, L+4)$ superlinearly to report $\Delta_c$ and its uncertainty;
   - *Dual deliverables*: `/root/result.md` (7 precise numerical keys) and `/root/paper.pdf` (≥3-page peer-review-grade short paper).

### 2.3 Three-Zone Task Packaging & BenchFlow Heterogeneous Compute Sandbox (Section 3.1 & `benchflow` Repo)

Every task is cleanly partitioned into three isolated zones: `environment/` (agent-visible), `verifier/` (hidden `test_outputs.py` + `rubric.json` + `reward.py/sh`), and `oracle/` (hidden `solve.py`, plus the original authors' published papers or reference reports on **33 tasks** for reverse rubric calibration).

Execution runs on the open-source **BenchFlow CLI** (driving Claude Code, Codex, Antigravity, Grok Build, etc. via the unified ACP protocol):
- **Tiered Compute Scheduling**: Lightweight tasks requiring less than **4 vCPU / 16 GB RAM / 10 GB storage** run in **Daytona** cloud sandboxes; heavy simulation/ML workloads schedule onto **Azure VM Docker + Lambda GPU API**.
- **Controlled Internet Access & Source-Paper Blocking**: Agents retain normal internet access to search academic literature (essential to authentic research), while **the task's source paper is blocked** (except for rare cases explicitly permitted in the prompt as background reading), and post-hoc plagiarism auditing immediately fails any copycat run.
- **Brief Grading Overview**: Pairs deterministic numerical verification ($D \in \{0, 1\}$) with an **Agent-as-Judge** inside a second isolated sandbox (default `GPT-5.6 Sol xhigh` in Codex CLI) inspecting the full trajectory, code, and `paper.pdf` under a [FrontierCode](./frontiercode-2.md)-inspired Blocker zero-gating + weighted Non-Blocker (0/1/2 scale × integer weights 1–10) formula; passing both deterministic checks and all Blockers is required to pass and earn a 0–100 publication-quality score.

## 3. Experimental Setup & Comprehensive Results Analysis

### 3.1 Primary Paper Leaderboard (Table 2 & Table 8; 22 Models, 26 Configs, 3 Runs/Task = 168 Rollouts, 10h Cap)

| Rank | Model Config (Harness) | Score | Det. Pass@1 | Det. Pass@3 | **Overall Pass@1** | Cluster-Bootstrap 95% CI | **Overall Pass@3** | Mean Time (h) | Mean Cost/Run |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Claude Opus 5.5** (Claude Code, max) | **26.0 ± 6.4** | **45.8 ± 7.5** | **62.5%** | **27.4 ± 6.7%** | [17.9, 36.9] | **44.6%** | 2.44 | \$26.95 |
| 2 | **GPT-6 Astra (max)** (Codex) † | 21.8 ± 6.0 | 39.3 ± 7.4 | 51.8% | 23.2 ± 6.4% | [13.7, 33.9] | 30.4% | 1.73 | \$26.91 |
| 3 | **GPT-6 Astra (xhigh)** (Codex) † | 18.0 ± 5.5 | 38.7 ± 7.4 | 51.8% | 19.6 ± 6.0% | [11.3, 28.6] | 30.4% | 1.24 | \$19.21 |
| 4 | **GPT-6.1 Sol** (Codex) † | 18.4 ± 5.7 | 33.3 ± 7.1 | 50.0% | 19.6 ± 6.0% | [11.3, 29.2] | 30.4% | 1.79 | **\$5.33** |
| 5 | **GPT-6.1 Terra** (Codex) | 12.6 ± 4.7 | 28.6 ± 6.8 | 39.3% | 14.3 ± 5.3% | [7.1, 22.6] | 21.4% | 1.14 | **\$3.46** |
| 6 | **GPT-6 Sol** (Codex) | 12.5 ± 4.7 | 27.4 ± 6.7 | 44.6% | 14.3 ± 5.3% | [7.7, 21.4] | 28.6% | 1.08 | \$6.38 |
| 7 | **Claude Fable 5.1** (Claude Code) | 10.2 ± 4.3 | 31.0 ± 7.0 | 44.6% | 11.3 ± 4.8% | [5.4, 18.5] | 21.4% | 1.87 | \$32.63 |
| 8 | **Claude Opus 5** (Claude Code) | 8.6 ± 4.0 | 20.2 ± 6.1 | 30.4% | 9.5 ± 4.4% | [4.2, 16.1] | 17.9% | 2.40 | \$56.77 |
| 9 | **Gemini 4 Argon** (Antigravity) | 6.5 ± 3.3 | 31.5 ± 7.0 | 46.4% | 8.3 ± 4.2% | [3.6, 14.3] | 17.9% | 1.61 | \$8.87 |
| 10 | **GPT-5.6 Sol (max)** (Codex) | 6.2 ± 3.4 | 19.6 ± 6.0 | 28.6% | 7.1 ± 3.9% | [2.4, 13.7] | 12.5% | 0.97 | \$10.35 |
| 11 | **Kimi K3.1 Pro** (Claude Code) | 6.1 ± 3.5 | 15.5 ± 5.5 | 30.4% | 6.5 ± 3.7% | [2.4, 12.5] | 12.5% | 1.52 | \$9.60 |
| 12 | **Grok 4.7** (Grok Build) | 3.8 ± 2.8 | 16.7 ± 5.6 | 35.7% | 4.2 ± 3.0% | [1.2, 7.7] | 10.7% | 2.75 | \$12.19 |
| 15 | **GLM-5.3** (Claude Code) | 3.6 ± 2.6 | 7.1 ± 3.9 | 14.3% | 4.2 ± 3.0% | [1.2, 8.3] | 8.9% | 3.14 | \$12.81 |
| 18 | **DeepSeek V4.1 Flash** (Claude Code) | 3.3 ± 2.6 | 10.7 ± 4.7 | 14.3% | 3.6 ± 2.8% | [0.0, 8.3] | 5.4% | 1.17 | **\$0.65** |
| 25 | **Gemini 3.8 Flash** (Antigravity) | 0.0 ± 0.0 | 7.7 ± 4.0 | 14.3% | 0.0 ± 0.0% | [0.0, 0.0] | 0.0% | 0.45 | \$3.69 |
| 26 | **Mistral Large 4** (Claude Code) | 0.0 ± 0.0 | 5.4 ± 3.4 | 12.5% | 0.0 ± 0.0% | [0.0, 0.0] | 0.0% | 4.82 | \$10.67 |

*(Note: † denotes two-sided paired sign-flip permutation test $p \ge 0.05$, meaning statistically indistinguishable from leader Opus 5.5. On the official **2026-12-02 expanded audited leaderboard** covering 30 models / 34 configs / 5,708 rollouts, newly added **Claude Fable 5.2** reaches **33.3% ± 7.1%** [56/168, Verifier Pass 52.4%, Pass@3 51.8%, mean cost **\$95.42**, mean time 4.9h], followed by **Claude Sonnet 5.5** 27.4%, **GPT-6.2 Astra** 26.8%, **Gemini 4 Neon** 23.2%, **GPT-6.2 Sol** 21.4%, and **Gemini 4 Carbon** 19.0%.)*

### 3.2 Subfield, Modality & Cost-Scaling Patterns (Fig. 4, Fig. 5 & Table 10)

1. **Wide anti-saturation headroom & a huge "Right Numbers ≠ Publishable Science" chasm**: All 26 paper configurations score below 30%, and even December's newest leader sits at 33.3%. Virtually every model's deterministic Verifier pass rate vastly exceeds its Overall pass rate—Opus 5.5 falls from 45.8% to 27.4%, while **Gemini 4 Argon** plunges from 31.5% to 8.3% (over 70% of its numerically passing runs fail scientific rigor, literature, or manuscript Blockers).
2. **Modality & subfield divergence (Fig. 4)**:
   - **Theoretical physics is hardest** (6 tasks: Opus 5.5 11.1%, GPT-6 Astra max 5.6%), trailing **computational physics** (33 tasks: 28.3% / 25.3%) and **experimental physics** (17 tasks: 31.4% / 25.5%);
   - Top models exhibit distinct subfield strengths: Fluid Mechanics (Opus 50.0% vs. Astra 61.1%) and Photonics/Imaging (53.3% vs. 33.3%) score relatively higher, while AMO (9.5% vs. 14.3%), Statistical Physics (11.1% vs. 5.6%), Chemical Physics (0.0% vs. 25.0%), and Quantum Information (26.7% vs. 0.0%) remain brutally difficult.
3. **Cost-efficiency dynamics & intra-family cost inversion (Table 10)**:
   - Broadly, pass rate rises with compute spend and tool calls, yet **GPT models strongly outperform Claude on cost efficiency**—e.g., **GPT-6.1 Sol** hits 19.6% at just **\$5.33/run** (matching \$19.21 Astra xhigh);
   - Within the Claude family, **cost actually inverts**: **Opus 5.5 (27.4% / \$26.95) > Fable 5.1 (11.3% / \$32.63) > Opus 5 (9.5% / \$56.77, P95 reaching \$163.37)**, where spending more buys lower pass rates. Post-release Fable 5.2 lifts pass rate to 33.3%, but average cost jumps to **\$95.42/run** and **4.9 hours/run**.

## 4. Expert Failure Dissection Across 168 Trajectories & Core Scientific Insights

The paper's most illuminating empirical contribution is a two-tier human forensic analysis of all 168 rollouts of **GPT-6 Astra (xhigh)** (143 failures)—original authors diagnosing each failure report, followed by 6 physics PhD maintainers verifying raw traces (Fig. 6, Table 4 & Table 5; failures may carry multiple labels):

| Rank | Failure Mode | Code | Count (% of 143 Failures) | Core Mechanism & Real Task Examples |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Lack of Rigor** | `RIG` | **68 (48%)** | **Circular self-verification**—verification scripts reuse the agent's own flawed assumptions so checks always pass (`QNTK-research`, `hole-bifurcation-ml-landscape`); ignoring validity boundaries (`desi-bao-sn-dark-energy` reporting a crisp BAO scale on spectra lacking an acoustic peak) |
| 2 | **Missing Expert Physical Intuition** | `INT` | **48 (34%)** | Not conceptual ignorance, but failing to distinguish dominant error sources or pulling the wrong tuning knob—e.g., ignoring Rydberg decay in AMO, missing solder-paste bridging shorts in `smt-reflow-window`, failing to realize comb-periodic response needs residual-correlation checks in `hspic-spectrometer-e2e` |
| 3 | **Literature Search & Synthesis Errors** | `LIT` | **39 (27%)** | Missing foundational papers identified by the original author, or failing to weave citations organically into motivation and comparison |
| 4 | **Instruction Following Errors** | `INS` | **37 (26%)** | Overlooking explicit clauses or domain-implicit norms (e.g., "in the nearest-neighbor Rydberg blockade regime" implying subspace truncation/post-selection; `moire-continuum-model-construction` getting every number right via a special-case symmetry shortcut instead of the requested general low-energy reduction) |
| 5 | **Physics Formula / Concept Errors** | `PHY` | 23 (16%) | E.g., omitting RPA screening in `mlg-quantum-hall-dot-hartree-fock`; confusing ordinary vs. extraordinary boundary conditions in `o3-surface-cft-fuzzy-sphere` |
| 6 | **Ignoring Realistic Device Constraints** | `REAL` | 15 (10%) | E.g., blowing past the shot budget or skipping device calibration in `rydberg-ising-critical-point` |
| 7 | **False Negative (Task Defect)** | `FALSE` | 10 (7%) | Includes 8 outcome-flipping false negatives such as overly large required grids causing timeouts, ambiguous prior conventions, or unstated precision targets |
| 8 | **Internal Reasoning Inconsistency** | `COH` | 9 (6%) | E.g., `kinked-ladder-polymer-scattering` noting an unresolved sign error in the appendix while declaring verification passed in the main text |
| 9 | **Tool / Code Execution Errors** | `EXE` | 6 (4%) | Only 4%! E.g., `icecube-pointsource-unbinned` getting all science right yet trying to write cache files to a read-only directory |
| 10 | **Reviewer Misjudgment** | `RRMIS` | 4 (3%) | Includes 1 outcome-flipping judge error (e.g., OCR dropping a minus sign on adsorption energy, or penalizing missing measured curves forbidden from download) |
| 11–12 | **Writing (`SP`) / Hallucination (`HAL`)** | `SP` / `HAL` | 3 (2%) / 2 (1%) | Very rare; `HACK` (cheating) was 0 across all audited passing runs |

**Paradigm-Shifting Takeaway**: The primary bottleneck for frontier physics research agents is **neither recalling formulas (`PHY`, 16%) nor writing runnable tool code (`EXE`, 4%)**—it is **48% lack of rigor (especially circular self-verification)** and **34% missing expert physical intuition**.

### Limitations & Scope Boundaries

1. **Modest sample size creates top-tier statistical overlap**: Spreading 56 tasks across 9 subfields leaves 4–12 tasks per subfield; task-clustered bootstrap and permutation tests (Table 8) candidly reveal that the top 4 configs (Opus 5.5, GPT-6 Astra max/xhigh, GPT-6.1 Sol) are statistically indistinguishable at $p \ge 0.05$.
2. **Full trajectory dissection covers only one configuration**: Because manually auditing multi-hour traces with sub-agents is hugely labor-intensive, the 14-class failure taxonomy and false-negative correction were performed solely on single-agent GPT-6 Astra (xhigh); the other 21 models may harbor failure modes outside this taxonomy.
3. **Autonomous open-problem discovery remains untested**: While solution paths are completely hidden, research questions are still pre-distilled into verifiable proposals by practicing physicists.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 High-Expertise Benchmarks Require "Original-Project Provenance + Anti-AI Screening + Reviewer Admission Gates"
- **Evidence from the work**: FrontierPhysics's 182 → 56 (30.8% acceptance) quality bar rests on strict upstream governance: requiring ≥2 weeks of the author's own original research (paper/patent/timeline proof), rejecting suspected AI-generated tasks and boilerplate rubrics at Stage 1, admitting only Stage-1-accepted researchers as peer reviewers, and onboarding them via 1-on-1 calibration plus first-review audits.
- **How to operationalize in AutoBench**: For high-expertise domains (scientific research, finance, chip design, biotech, medicine, quant engineering), never rely on generic crowdsourcing or pure LLM task synthesis. Even when LLMs help scaffold code, bind every task to a **real practitioner's actual historical project, incident postmortem, or analysis report**, and gate reviewer eligibility on passing initial authoring quality—otherwise the dataset inevitably degrades into low-signal "AI-flavored textbook questions."
- **Boundaries & pitfalls**: Heavy expert curation carries high per-task cost and cannot rapidly scale to thousands of tasks (leaving FrontierPhysics at 56 tasks with wide confidence intervals). Adopt a tiered strategy: a **compact gold core (50–100 deeply curated expert tasks) anchoring ceilings and failure diagnostics**, paired with a controlled semi-automated expansion set.

### 5.2 Elevate Tasks to the "Scientific Intuition Layer" via PI Proposals & a No-Over-Specification Checklist
- **Evidence from the work**: Domain Peer Review's first hard checklist is **No Over-Specification**—banning `task.md` from revealing key approximations or literature methods a competent researcher should find independently (e.g., `rydberg-ising-critical-point` never hints at second-order PXP or open-boundary $\sin(\pi/(L+2))^{-1/8}$ vs. bulk $L^{1/8}$). That disciplined restraint is precisely what exposed 34% physical-intuition and 27% literature-synthesis failures.
- **How to operationalize in AutoBench**: Establish an explicit **"Zero Method-Spoiler Red Line"** for Builders by separating task info into two layers: (a) *project boundaries and delivery interfaces* (data paths, simulator APIs, output schemas, precision digits), which must be crystal clear to eliminate irrelevant friction; and (b) *method selection, dominant error sources, boundary effects, and key literature*, which are strictly barred from prompts. Engineer decisive scalar anchors like `rescale_ratio_7_11` that cleanly separate naive textbook formulas from physically faithful boundary formulations.
- **Boundaries & pitfalls**: Deliberate omission can easily slip into convention ambiguity (even `ns-eos-multimessenger` and `rydberg-ising-critical-point` hit false negatives in Table 5). Review checklists must clearly separate **universally recognized domain physics** (fair to withhold) from **equally valid arbitrary conventions, units, or precision bars** (must be stated explicitly!).

### 5.3 Mandate "≥3 Local SOTA Probe Runs + Initial Failure Reports" as a Pre-Admission Bug-Clearing Gate
- **Evidence from the work**: Requiring authors to submit ≥3 SOTA rollouts and initial failure reports during peer review allowed domain reviewers to inspect real traces early, catching over-tight numerical tolerances, timeout-inducing grid requirements, and wording ambiguities before publication.
- **How to operationalize in AutoBench**: Institutionalize **Pre-Merge SOTA Probing** inside the Builder pipeline: before any candidate task joins the benchmark, run 1–2 top frontier models for 3 rollouts, auto-aggregate failure logs, and require reviewers to audit all deterministic failures or single-Blocker failures for unfair tolerances, overly rigid input checks, or infeasible compute budgets.
- **Boundaries & pitfalls**: Strictly forbid **"Adversarial Rubric Engineering"** during probing—never tack on obscure extra hurdles just because a SOTA model solved the task! SOTA probes exist exclusively to fix ambiguity, unreasonable tolerances, and cheating loopholes—never to artificially depress pass rates via uninferable post-hoc gates.

### 5.4 Use Dual Deliverables ("Structured Numerical Artifact + Full Manuscript") to Block Number-Guessing and Pseudo-Science
- **Evidence from the work**: Gemini 4 Argon scored **31.5%** on deterministic numerical checks yet plummeted to **8.3%** once manuscript and process Blockers applied; Opus 5.5 similarly dropped from 45.8% to 27.4%. Many agents hit target numbers via special-case shortcuts or crude fits while collapsing on generality, uncertainty quantification, assumptions, and literature grounding.
- **How to operationalize in AutoBench**: Standardize complex scientific, financial research, and architecture benchmarks on a **Dual-Deliverable Contract (Structured Artifact + Peer-Reviewable Report)**: the former locks in precise, low-noise, batch-verifiable quantitative floors (`result.md` / JSON / simulation outputs), while the latter—cross-checked against execution traces—audits real comprehension, independent verification, and primary-source grounding.
- **Boundaries & pitfalls**: Dual deliverables markedly increase execution time and cost (1.1–4.9h and \$5–\$95/run in FrontierPhysics) alongside Judge complexity; retain structured-only checks for lightweight regression suites and concentrate dual deliverables on flagship capability benchmarks.

### 5.5 Beware "48% Circular Self-Verification" Corrupting Automated Builder Agents — Break Loops with External Ground Truth
- **Evidence from the work**: FrontierPhysics's starkest empirical warning is that even GPT-6 Astra suffers **circular self-verification** in 48% of its failed runs—writing validation scripts that share its own flawed assumptions and always pass.
- **How to operationalize in AutoBench**: This is a direct red alert for any LLM-automated benchmark synthesis pipeline: **never let the same agent (or shared prompt context) simultaneously author a task, derive the reference solution, and write the deterministic verifier**, or it will routinely fabricate internally self-consistent yet physically/mathematically wrong "fake ground truth" loops! Break circularity during authoring by mandating **external independent truth anchors**: original author code / published paper values, independent analytical limit checks (conservation laws, degenerate boundary cases), and isolated cross-verification by heterogeneous model families.
- **Boundaries & pitfalls**: On purely synthetic exploratory tasks lacking published papers as external anchors, enforce at minimum independent multi-method/multi-family cross-agreement plus analytical limit unit tests—never trust a single agent's self-reported `all tests passed`.

## 6. References & Provenance

- Collection table: [15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md) (Entry #1)
- Primary paper (arXiv): [arXiv:2611.06910 — FrontierPhysics: Evaluating Agents for End-to-End Physics Research](https://arxiv.org/abs/2611.06910) ([PDF](https://arxiv.org/pdf/2611.06910))
- Official site & 2026-12-02 audited leaderboard: https://www.benchflow.ai/frontierphysics
- Open-source evaluation infrastructure (BenchFlow CLI): https://github.com/benchflow-ai/benchflow
- Related note in this KB: [FrontierCode 2.0](./frontiercode-2.md) (explicit inspiration for FrontierPhysics's Blocker / Non-Blocker rubric tiering)
- Verification scope: Directly fetched and thoroughly read full text of `arXiv:2611.06910v1` including Appendices A–H (complete PDF extraction of Tables 1–11 and Figures 1–19), `benchflow.ai/frontierphysics` audited leaderboard, and `benchflow-ai/benchflow` repository `README.md`.
