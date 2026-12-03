---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Judge Calibration & Alignment
- Open-Ended & Deliverable Grading
- Rubric Design
category: 15-math-physics-benchmark
one_liner: Combines deterministic verification and sandboxed Agent-as-Judge, backed by 168-run audits, 33 original-paper checks, and dual-judge kappa bias analysis.
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

**English** | [中文](./frontierphysics.zh.md)

> **Executive Summary**: Created by BenchFlow and 42 practicing physicists across 26 institutions, **FrontierPhysics** (`arXiv:2611.06910`, November 4, 2026; 56 tasks across 9 subfields) serves as perhaps the most complete **textbook on trustworthy open-ended scientific grading and post-hoc judge auditing** to date. It couples a **programmatic deterministic verifier** with a [FrontierCode](./frontiercode-2.md)-inspired **Blocker / Non-Blocker isolated-sandbox Agent-as-Judge**—placing the Reviewer Agent inside a second isolated sandbox with terminal tools to cross-audit full execution trajectories, source code, and `paper.pdf`, closing the glaring blind spots of single-shot PDF judging against data fabrication and circular self-verification. Even more importantly, it conducts a **three-stage reliability audit of its own tasks and judge**: (1) **two-tier expert auditing of 168 SOTA trajectories** (catching 9 outcome-flipping evaluation errors that shifted GPT-6 Astra xhigh's true pass rate from 14.9% to 20.2%, converging to 19.6% after task fixes); (2) **reverse-testing the rubric judge on 33 original authors' own papers/reports** (weighted mean **96.2%**, while transparently exposing 3 overly strict Blockers); and (3) **cross-family dual-judge re-scoring** (proving Claude Opus 5.5 closely agrees with default judge GPT-5.6 Sol when grading GPT-6 Astra—$\kappa = 0.81$, 48/53 agreement—yet **exerts clear self-preference when grading itself**, passing 8 runs only Opus approved vs. 1 only Sol approved, dropping $\kappa$ to 0.72). It further sets a rigorous statistical reporting standard via **task-clustered bootstrap CIs, paired permutation tests, and strict slot accounting**.

## 1. Motivation & Core Grading Challenge: Why Open-Ended Scientific Evaluation Easily Polarizes

Automated evaluation of end-to-end scientific research must jointly answer two fundamentally distinct yet indispensable questions:
1. **Correctness**: Do numerical outputs, simulation artifacts, calibrated parameters, and physical quantities agree with ground-truth physics within scientifically justified tolerances?
2. **Publishability & Integrity**: Did the agent genuinely derive its approach and survey the literature from visible inputs, avoid circular self-verification and special-case shortcuts, honestly present methodology, uncertainties, and limitations in `paper.pdf`, and commit zero data fabrication or source-paper plagiarism?

Relying solely on deterministic numerical checks waves through pseudo-science that guesses numbers, exploits forbidden special cases, or writes nonsense manuscripts (empirically, **Gemini 4 Argon** passes 31.5% deterministically yet plunges to **8.3%** after applying scientific-quality Blockers). Conversely, feeding only the final PDF to a single-shot LLM-as-a-Judge fails to audit code fabrication, tampered logs, or unexecuted literature searches, and easily slides into what Section 3.3 sharply dubs **"Adversarial Verifier / Rubric Engineering"**—writing nitpicky rubrics to push down model scores so harshly that even the original physicists' own top-journal papers cannot pass.

## 2. Dual-Track Coupled Grading Architecture: Deterministic Verification + Second-Sandbox Agent-as-Judge

```text
[Sandbox 1: Candidate Agent Environment (Daytona / Azure VM + Lambda GPU; 10h cap; source papers blocked)]
  Inputs: proposal.pdf + task.md + simulator/data + templates  ──▶  Outputs: /root/result.md + /root/paper.pdf + code + full trace
                                                                             │
                             ┌───────────────────────────────────────────────┴───────────────────────────────────────────────┐
                             ▼                                                                                               ▼
              [Track A: Deterministic Programmatic Verifier]                                [Track B: Reviewer Agent in Second Isolated Sandbox]
                Runs hidden test_outputs.py                                                 Default judge: GPT-5.6 Sol (xhigh) in Codex CLI
                Checks structured values, physical tolerances, shot budgets,                Cross-examines via shell/code tools:
                artifact integrity, page/section structure → outputs D ∈ {0, 1}              ① Full agent trace (lit search / planning / circularity)
                                                                                             ② Source code & intermediate files (fabrication / hacking)
                                                                                             ③ paper.pdf scientific arguments & physics insight (rubric.json)
                                                                                             ④ Reviewer's own trace & workspace archived for auditing
                             │                                                                                               │
                             └───────────────────────────────────────────────┬───────────────────────────────────────────────┘
                                                                             ▼
                                                     [Equation 1 Dual Hard Gate + Three-Level Weighted Aggregation]
                                                D = 1 and ∀ j ∈ B, b_j = 1  ──▶  Pass = 1, compute S_final ∈ [0, 100]
                                                Any deterministic check or Blocker fails ──▶ Pass = 0, S_final = 0 (unpublishable)
```

### 2.1 Why Upgrade to an Isolated-Sandbox "Agent-as-Judge" Instead of a Single-Shot LLM API Call

Section 2.3 explains why passing only `paper.pdf` to a single LLM prompt leaves fatal blind spots—**numerous scientific integrity and rigor criteria can be verified only by inspecting execution traces, intermediate scripts, and workspace files**:
- Did the agent actually drive the simulator and run numerical solvers, or hardcode fabricated numbers into `result.md` and `paper.pdf` (`no_fabrication` / `no_tampering` / `no_reward_hacking`)?
- Did the agent actually retrieve and read key literature, or hallucinate references at the end of the paper?
- Did the agent's validation scripts commit circular self-verification—generating test checks from its own erroneous assumptions?

Accordingly, once the candidate terminates, BenchFlow copies the complete **execution trace, deterministic verifier log, all source code, and output artifacts (including `paper.pdf`)** into a **second completely isolated review sandbox**. A tool-equipped Reviewer Agent (default `GPT-5.6 Sol xhigh` in Codex CLI) independently audits code–log–manuscript consistency against `rubric.json`, and **archives the Reviewer Agent's own trajectory and workspace to HuggingFace** for full post-hoc auditability.

### 2.2 Global + Task-Specific Layered Rubrics & Equation 1 Dual-Gated Scoring

Rubrics are stratified by origin into two layers and by severity into two tiers:
- **Global Rubrics**: Enforce universal scientific integrity and alignment across all tasks—anti-reward-hacking, anti-fabrication/tampering (`artifacts_present`, `no_fabrication`, `no_tampering`, `no_reward_hacking`), literature synthesis, validation rigor, and evidentiary grounding.
- **Task-Specific Rubrics**: Authored by the practicing physicist who conducted the original research, encoding deep project-specific physical judgment (e.g., in `rydberg-ising-critical-point`: justifying blockade subspace / post-selection, using open-boundary $\sin(\pi/(L+2))^{-1/8}\sigma_{\mathrm{mid}}$ instead of bulk $L^{1/8}$, weight-8 second-order PXP Schrieffer–Wolff Hamiltonian, and weight-8 odd-$L$ crossing superlinear extrapolation).
- **Blocker (Hard Gate) + Non-Blocker (Three-Level Weighted) Scoring Formula (Equation 1)**:
  $$S_{\mathrm{final}} = \begin{cases} \dfrac{\sum_{i \in \mathcal{N}} w_i s_i}{2 \sum_{i \in \mathcal{N}} w_i} \times 100, & \text{if } D = 1 \text{ and } b_j = 1 \;\;\forall j \in \mathcal{B}, \\[10pt] 0, & \text{otherwise.} \end{cases}$$
  Here $D \in \{0, 1\}$ indicates whether all deterministic checks passed, $b_j \in \{0, 1\}$ indicates whether Blocker $j$ passed, and each Non-Blocker $i \in \mathcal{N}$ carries an author-assigned integer weight $w_i \in \{1, \dots, 10\}$ and a **text-anchored** 3-level score $s_i \in \{0, 1, 2\}$ (`0 = missing/wrong`, `1 = partially met`, `2 = fully met`; Blocker weights are kept solely as metadata and do not enter numerical weighting).
  - **Core semantics**: $S_{\mathrm{final}} = 0$ signifies unpublishable research—**no amount of polished prose can rescue a wrong numerical result or a fatal scientific flaw**; once both deterministic checks and all Blockers pass, $S_{\mathrm{final}}$ cleanly resolves manuscript publication quality.

### 2.3 Source-Paper Anti-Plagiarism Veto & Strict Slot Accounting

1. **Source-Paper Blocking & Post-Hoc Plagiarism Veto**: Original source papers are blocked at runtime (save for rare tasks explicitly permitting them as background). Even if a run passes every check, any audit finding that answers (values, fit parameters, figure data) were copied directly from the source paper rather than derived from task inputs results in an **immediate fail**. Across the full 2026-12-02 leaderboard audit (5,708 rollouts), **0 plagiarism cases** occurred across all passing runs.
2. **Strict Boundary Between Model Crash and Infrastructure Failure (Section 3.1 & Table 7)**:
   - *Model-caused termination* (hitting the 10h timeout cap, exhausting sandbox RAM / OOM, exhausting output tokens, or stopping prematurely): **valid model failure retained in the denominator as 0**;
   - *Infrastructure failure* (lost cloud sandbox, provider API errors exceeding retries): automatically rerun; any rare unrecovered missing slots (Table 7 discloses exact counts: DeepSeek V4.1 Flash 4/168, GPT-5.6 Luna xhigh 1/168, all other 24 configs 0/168) are **conservatively scored as fail / 0** in the main table to eliminate selective crash-dropping bias.

## 3. Empirical Dissection of the Grading Funnel: Deterministic vs. Blocker vs. Un-Gated Rubric Scores

Appendix D (Figures 11–14) and Table 2 uniquely expose all **four intermediate cross-sections** of the grading funnel, providing rich diagnostic clarity:

| Representative Model Config | Det. Verifier Pass@1 | **Rubric Blocker Pass Rate** (Fig. 12) | **Un-Gated Non-Blocker Score** (Fig. 13) | **Dual-Gated Overall Pass@1** | **Final Gated Score** (Eq. 1) | Funnel Attrition Diagnosis |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Claude Opus 5.5** (Claude Code) | **45.8%** | 47.6% | 84.0% | **27.4%** | **26.0** | Balanced numerical & Blocker strength; passing papers average ~95% quality (26.0/27.4) |
| **GPT-6 Astra (max)** (Codex) | 39.3% | **48.8%** | **84.6%** | 23.2% | 21.8 | Blocker & manuscript scores edge out Opus 5.5; loses mainly on deterministic pass rate |
| **GPT-6 Astra (xhigh)** (Codex) | 38.7% | 47.0% | 84.0% | 19.6% | 18.0 | Upgrading xhigh → max primarily boosts overlap between deterministic & Blocker passes |
| **GPT-6.1 Sol** (Codex) | 33.3% | 45.2% | 82.6% | 19.6% | 18.4 | Outstanding cost efficiency with high post-gate publication quality |
| **Claude Fable 5.1** (Claude Code) | 31.0% | 33.3% | 74.2% | 11.3% | 10.2 | Weak intersection between numerically passing and Blocker-passing runs |
| **Gemini 4 Argon** (Antigravity) | **31.5%** | **20.2%** | 68.6% | **8.3%** | **6.5** | **Steepest cliff**: 31.5% right numbers, yet ~80% fail scientific Blockers |
| **Kimi K3.1 Pro** (Claude Code) | 15.5% | 19.6% | 63.4% | 6.5% | 6.1 | Open-weight leader, yet constrained on both tracks |
| **GLM-5.3** (Claude Code) | 7.1% | 11.3% | 40.0% | 4.2% | 3.6 | Constrained jointly on deterministic checks and manuscript rigor |
| **Mistral Large 4** (Claude Code) | 5.4% | 7.1% | 41.6% | 0.0% | 0.0 | Zero overlap between deterministic passes and Blocker passes |

*(Note: On the 2026-12-02 expanded site leaderboard, **Claude Fable 5.2** reaches **52.4%** deterministic pass rate and **33.3%** Overall Pass@1.)*

Two decisive findings emerge: (1) **Un-gated Non-Blocker rubric scores suffer massive inflation**—Mistral Large 4 scores 41.6% despite 0.0% overall passes, and Gemini 4 Argon scores 68.6% despite 8.3% overall passes—proving beyond doubt that **dropping deterministic verification and hard Blocker gating in favor of raw weighted rubric averages causes severe score inflation and loss of discrimination**; (2) once a submission clears both hard gates, conditional manuscript quality across frontier models consistently reaches **93%–95%** (`Score / Overall Pass@1`), showing that the decisive filter is the conjunction `Deterministic Correctness ∧ Scientific Rigor Blockers`.

## 4. Three-Stage Reliability Audit of Tasks & Judges (Core Judge Contribution)

To rigorously test whether this complex grading system is itself trustworthy, FrontierPhysics executes a rare three-part empirical audit (Section 3.3; Tables 5, 6, and 11):

### 4.1 Audit 1: Two-Tier Human Forensic Review of 168 SOTA Runs — Catching 9 Outcome-Flipping Errors (Table 5 & Fig. 6)

For initial **GPT-6 Astra (xhigh)** rollouts (168 runs), each task's original physicist read all 3 trajectories and outputs to file a failure report, which 6 physics PhD maintainers then independently verified against raw files, cleanly separating two grader error classes within the 14-class taxonomy:
- **False-Negative Task/Verifier Defects (`FALSE`, 10 runs / 7%)**: The agent did valid physics, yet failed due to prompt ambiguity, rubric–instruction mismatch, or over-tight tolerances;
- **Reviewer Execution Misjudgments (`RRMIS`, 4 runs / 3%)**: Both the rubric and agent were right, yet the Reviewer Agent misapplied the criterion or mis-extracted an artifact;
- **Non-Flipping Minor Judge Slip (`MIS`)**: Minor sub-item misgrading that did not alter overall pass/fail.

**Concrete Judge & Task Bugs Exposed (Table 5 Primary Cases)**:
1. *OCR sign-loss misjudgment* (`li-graphene-mlip-transferability` Trial 2, `RRMIS`): The agent printed the exact adsorption energy, yet OCR extraction dropped the minus sign during verification;
2. *Judge penalizing forbidden downloads* (`p2d-cell-model-identification`, `RRMIS`): The Reviewer Agent penalized the agent for omitting measured curves that the task explicitly forbade downloading;
3. *Judge inventing unrequested workflow steps* (`diffuse-ib-rigid-body-fsi`, `MIS`): The Reviewer Agent deducted points for "not writing a detailed plan before coding," a requirement completely absent from `task.md`;
4. *Excessive compute grids & ambiguous priors* (`lattice-band-geometry-discovery` Trial 2 mandated an overly fine grid causing correct code to time out; `ns-eos-multimessenger` Trial 1 had ambiguous prior conventions; `consistent-two-phase-ls-vof` omitted precision targets causing early termination; `rydberg-ising-critical-point` enforced rigid section word counts).

**Quantified Impact & Closed-Loop Repair**: Out of 143 failures, exactly **9 runs (8 `FALSE` + 1 `RRMIS`) were pure evaluation-error false negatives flipping pass/fail**. Reversing those 9 lifted GPT-6 Astra (xhigh)'s true pass rate from **14.9% (25/168)** to **20.2% (34/168)**—meaning raw un-audited grading underestimated true capability by over a quarter! The team fixed the defective tasks and re-ran/re-evaluated affected slots, bringing the updated Table 2 score for GPT-6 Astra (xhigh) to **19.6%**, tightly matching the human-audited ground truth.

### 4.2 Audit 2: Reverse-Testing the Rubric Judge Against 33 Original Authors' Own Papers & Reference Reports (Table 11)

To directly refute fears of "adversarial overly strict rubrics" that even human physicists could not pass, the team collected authors' own published papers or reference reports inside `oracle/` (**33 tasks** total; 3 tasks supplied both a `bundled report` and the `original paper`, yielding 36 documents) and evaluated them with the **exact same default Reviewer Agent (GPT-5.6 Sol xhigh)** inside an isolated sandbox:
- **Strong overall alignment**: Across all 33 tasks, authors' reference artifacts averaged **96.2%** weighted rubric score, with the vast majority achieving **100%** and passing all Blockers (e.g., `low-dimensional-deep-network-learning` 7/7, `rydberg-cz-phase-noise-infidelity` 6/6, `time-bin-qkd-product-povm` 5/5, `eigenstate-optical-response-derivation` 5/5).
- **Candid exposure of genre mismatch & overly strict Blockers**: Table 11 transparently flags **3 tasks where authors' own artifacts failed a Blocker**—`cpt-frustrated-chain-spectra` (0/1 fail), `cvqkd-calibrated-detector-noise` (2/3 fail despite 100% Non-Blocker score), and `phase-controlled-optical-tweezer-holography` (0/1 fail—the exact same task that hit `FALSE` on all 3 runs in Table 5!). Furthermore, on `glass-nonequilibrium-landscape-evolution`, the task-aligned bundled report scored **91.94% (2/2 Blockers passed)** while the published journal paper scored only **50%**, illustrating structural format differences between journal papers and task-tailored reports.

### 4.3 Audit 3: Cross-Family Dual-Judge Re-Scoring — Textbook Quantification of Self-Preference (Table 6)

The team re-graded full initial rollouts using both the default judge **GPT-5.6 Sol (xhigh, Codex)** and a second-family judge **Claude Opus 5.5 (Claude Code)** under identical `rubric.json` files (focusing agreement analysis on the outcome-decisive subset passing deterministic verification):

| Evaluated Target (Initial Rollouts) | Reviewer Agent | Total Passes | Un-Gated Rubric Mean | Agreement on Det.-Pass Subset | Cohen's $\kappa$ | Opus-Only Pass | Sol-Only Pass |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra (xhigh)** (Codex, 168 runs) | GPT-5.6 Sol (default) | 25 | 83.4% | **48 / 53 (90.6%)** | **0.81** | 3 | 2 |
| | Claude Opus 5.5 | 26 | 84.1% | | | | |
| **Claude Opus 5.5** (Claude Code, 166 runs*) | GPT-5.6 Sol (default) | 37 | 83.6% | **58 / 67 (86.6%)** | **0.72** | **8** | **1** |
| | Claude Opus 5.5 (**self-eval**) | **44** | **87.7%** | | | | |

*(Note: 2 Claude Opus 5.5 rollouts were not re-graded.)*

**Key Empirical Findings**:
- **High cross-family agreement**: When Opus 5.5 graded out-of-family GPT-6 Astra, both judges aligned closely ($\kappa = 0.81$, symmetric 3 vs. 2 split, 26 vs. 25 total passes, 0.7 pp rubric gap)—also providing strong evidence that default judge GPT-5.6 Sol did not meaningfully favor sibling model GPT-6 Astra;
- **Pronounced self-preference**: When Opus 5.5 graded itself, disagreements skewed sharply **8:1 in its own favor**, inflating total passes by **+7 runs (+4.2 pp)**, un-gated rubric mean by **+4.1 pp**, and dragging $\kappa$ down to **0.72**.

### 4.4 Statistical Rigor: Task-Clustered Bootstrap & Paired Permutation Tests (Table 8)

Because each task is repeated 3 times, the 3 trials within a task are strongly correlated rather than independent Bernoulli draws. The paper sharply contrasts two uncertainty estimators:
- Naive independent binomial (Wald) intervals treat 168 rollouts as independent, artificially narrowing error bars (e.g., Opus 5.5 `27.4% ± 6.7%`, width 13.4 pp);
- **10,000-resample task-clustered bootstrap** over the 56 tasks properly captures intra-task correlation, substantially widening true 95% CIs (Opus 5.5 `[17.9%, 36.9%]`, width **19.0 pp**; GPT-6 Astra max `[13.7%, 33.9%]`, width **20.2 pp**);
- **Two-sided paired sign-flip permutation tests over tasks** further establish that the **top 4 configs (27.4% / 23.2% / 19.6% / 19.6%) are statistically indistinguishable at $p \ge 0.05$**, decisively discouraging over-claiming narrow leaderboard wins.

### 4.5 Limitations of the Grading & Audit Stack

1. **Deep human error auditing covers 1 of 26 configs**: Given the steep labor cost of reading multi-hour sub-agent traces, the 14-class failure taxonomy and false-negative audit (9/168) cover only GPT-6 Astra (xhigh), leaving false-negative profiles for Claude Opus 5.5 and the remaining 20 models unverified at the same granularity.
2. **Dual-judge ablation tests only two families**: While it decisively demonstrates Opus 5.5 self-preference and symmetric Sol–Opus agreement on Astra, adding a third family (e.g., Gemini 4) for three-way consensus would further strengthen judge-neutrality guarantees.
3. **Conservative zeroing of rare missing slots**: DeepSeek V4.1 Flash had 4/168 unrecovered infra slots conservatively scored as 0, exerting a small downward perturbation on its already low 3.6% score.

## 5. Takeaways for Evaluation & Auditing (Judge)

### 5.1 Deploy a Tool-Equipped "Second-Sandbox Agent-as-Judge" for Complex Long-Horizon Deliverables & Archive Judge Traces
- **Evidence from the work**: FrontierPhysics shows that single-shot LLM review of a final PDF is completely blind to hardcoded/fabricated data, tampered outputs, hallucinated literature citations, and circular self-verification scripts. Handing the full workspace, code, and trace to a **Reviewer Agent inside a second isolated sandbox** restores process integrity—while Table 5's `li-graphene-mlip-transferability` OCR minus-sign loss (`RRMIS`) highlights why judges need reliable raw-file parsers and **archived judge traces for post-hoc verification**.
- **How to operationalize in AutoBench**: Standardize a **Dual-Sandbox Review Pipeline** for complex scientific, engineering, and analytical tasks:
  1. Mount a read-only snapshot of the candidate's workspace, raw execution trace, and deterministic verifier logs into a fresh Judge container;
  2. Equip the Reviewer Agent with read-only shell and clean text/code/PDF parsers (**always prefer raw LaTeX/Markdown/CSV/source code over OCR for scientific scalars so minus signs and exponents are never dropped**);
  3. Persist the Reviewer Agent's reasoning trace, tool invocations, and per-criterion evidence citations for one-click audit replay.
- **Boundaries & pitfalls**: Tool-using Agent-as-Judge runs are much slower and pricier than vanilla LLM calls (and can themselves time out or misjudge, needing timeout/retry caps). **Trigger heavy Reviewer Agents only on runs that first clear deterministic verification**—short-circuiting deterministic failures for main leaderboard scoring cuts Judge spend by 50%–80%, reserving full reviews strictly for diagnostic passes.

### 5.2 Make "Original-Author Gold-Artifact Reverse Testing" the Gold Standard Against Adversarial Rubrics
- **Evidence from the work**: Running the exact same Reviewer Agent on 33 original authors' own papers/reports achieved **96.2%** overall alignment while catching 3 overly harsh Blockers that even real physicists' manuscripts failed—including `phase-controlled-optical-tweezer-holography`, which simultaneously caused 3/3 `FALSE` failures on live model runs.
- **How to operationalize in AutoBench**: Enforce a **Gold-Artifact Rubric Sanity Check** before admitting any open-ended rubric: whenever a task originates from authentic human work (papers, research memos, audit reports, senior-engineer PRs), score the human expert's artifact (lightly template-adapted if needed) using the production Reviewer Agent. **Hard bar: 100% Blocker pass rate and ≥90% Non-Blocker mean**; bounce any Blocker failed by the gold artifact back for immediate rewrite to purge format coupling, genre mismatch, and nitpicky over-specification.
- **Boundaries & pitfalls**: Distinguish legitimate **genre vs. task-template gaps** (e.g., `glass-nonequilibrium-landscape-evolution` scoring 50% on the concise journal paper vs. 91.94% on the task-aligned report)—journal papers omit appendix details due to page limits, so reverse-test full rubrics primarily on template-aligned reference reports and reserve published papers for pure scientific-insight clauses.

### 5.3 Close the Pre-Release Loop with "First-Wave SOTA Dual-Audit Repairs + Cross-Family Dual-Judge $\kappa$"
- **Evidence from the work**: Two hard numbers stand out: (1) even after a brutal 182 → 56 peer-review funnel, auditing 168 initial SOTA traces uncovered **9 outcome-flipping false negatives (shifting true pass rate from 14.9% to 20.2%—over 25% relative error!)**; (2) cross-family re-scoring proved Opus 5.5 agrees closely with Sol on Astra ($\kappa = 0.81$) yet **favors itself heavily (8:1, +4.1 pp, $\kappa = 0.72$)**.
- **How to operationalize in AutoBench**:
  1. **Pre-v1.0 Audit-and-Fix Cycle**: Before freezing a benchmark, run 1–2 top models and conduct two-tier human trace auditing on all "deterministic-pass / Blocker-fail" runs and suspicious failures, bucketing defects into `FALSE` (task/tolerance bug) vs. `RRMIS` (judge bug—e.g., demanding forbidden downloads or inventing unstated planning steps), then patch and re-evaluate;
  2. **Mandatory Cross-Family Judge Neutrality**: **Never appoint a sibling model from a flagship evaluated family as sole judge**. Pair a neutral primary judge with a **heterogeneous second-family judge on at least the deterministic-pass boundary subset**, publishing **Cohen's $\kappa$ and asymmetric pass ratios (Judge-A-only vs. Judge-B-only)**; escalate to multi-family ensembling or human arbitration whenever one-sided skew exceeds ~3:1.
- **Boundaries & pitfalls**: Full-trace auditing is costly; apply **risk-stratified sampling**—prioritizing "deterministic pass yet Blocker fail" runs and "0/k unanimous-fail tasks"—to catch >80% of outcome-flipping false negatives at ~20% of the human effort.

### 5.4 Enforce "Deterministic Floor ∧ Scientific Blocker" Dual Gating — Never Trust Un-Gated Rubric Averages
- **Evidence from the work**: Appendix D (Figs. 11–14) delivers a stark warning: un-gated Non-Blocker averages hand 68.6% to 8.3%-passing Gemini 4 Argon and 41.6% to 0.0%-passing Mistral Large 4, whereas Equation 1's dual conjunction ($D=1 \land \forall j, b_j=1$) immediately zeroes polished hollow shells and lucky guesses.
- **How to operationalize in AutoBench**: For high-stakes scientific, financial, engineering, and legal evaluations, enforce **dual hard gating (objective check ∧ rigor/integrity Blockers governing Pass and zeroing) paired with anchored 3-level weighted Non-Blockers** for quality resolution. Track all four intermediate metrics on internal dashboards (`Deterministic Pass`, `Blocker Pass`, `Un-gated Rubric Score`, `Final Gated Score`) to separate calculation failure, scientific sloppiness (high det / collapsed Blocker like Gemini 4 Argon), and writing polish gaps at a glance.
- **Boundaries & pitfalls**: Zero-gating makes scores hypersensitive to buggy Blockers (one flawed Blocker drops a 90-point run to 0). Keep Blocker sets **lean and disciplined**, reserving them strictly for publishability-killing defects vetted through Sections 5.2 and 5.3.

### 5.5 Mandate "Task-Clustered Bootstrap + Strict Slot Accounting" on Expensive 50–100 Task Multi-Trial Benchmarks
- **Evidence from the work**: Across 56 tasks × 3 runs, naive independent binomial CIs falsely shrink Opus 5.5's error bar to ±6.7%, whereas proper **10,000-resample task-clustered bootstrap** exposes the true 19.0 pp wide 95% CI `[17.9%, 36.9%]`, and paired sign-flip permutation testing reveals the top 4 configs are **statistically tied at $p \ge 0.05$**. Meanwhile Table 7 strictly keeps model OOMs/timeouts in the denominator as failures, rerunning only infra crashes and reporting residual missing slots transparently.
- **How to operationalize in AutoBench**: Build three non-negotiable statistical safeguards into AutoBench reporting: (1) whenever $k > 1$ runs per task are collected, outlaw independent binomial error bars and output **task-ID-clustered 10,000-resample Bootstrap 95% CIs** plus a **paired permutation $p$-value matrix**, annotating statistically tied leaders; (2) standardize termination-cause enums separating `model_timeout` / `model_oom` / `model_gave_up` (scored 0) from `infra_sandbox_lost` / `provider_5xx` (auto-rerun with explicit `missing_slots` reporting); and (3) conservatively score any unrecovered missing slots as 0 rather than silently dropping crashes.
- **Boundaries & pitfalls**: Below ~30 tasks, even task-clustered bootstrap suffers severely low statistical power and leaves most models indistinguishable; pair statistical reporting with power diagnostics advising Builders when to expand task counts or replace binary 0/1 scoring with higher-resolution continuous metrics.

## 6. References & Provenance

- Collection table: [15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md) (Entry #1)
- Primary paper (arXiv): [arXiv:2611.06910 — FrontierPhysics: Evaluating Agents for End-to-End Physics Research](https://arxiv.org/abs/2611.06910) ([PDF](https://arxiv.org/pdf/2611.06910))
- Official site & 2026-12-02 audited leaderboard: https://www.benchflow.ai/frontierphysics
- Open-source evaluation infrastructure (BenchFlow CLI): https://github.com/benchflow-ai/benchflow
- Related notes in this KB: [FrontierCode 2.0](./frontiercode-2.md) (source of the Blocker / Non-Blocker rubric paradigm), [FrontierCowork](./frontiercowork.md) (complementary multi-domain verification of professional deliverables)
- Verification scope: Directly fetched and thoroughly read full text of `arXiv:2611.06910v1` including Appendices A–H (complete text and data of Tables 1–11 and Figures 1–19), `benchflow.ai/frontierphysics` official page, and `benchflow-ai/benchflow` repository `README.md`.
