---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- Rubric Design
- Open-Ended & Deliverable Grading
- Judge Calibration & Alignment
category: 01-finance-benchmark
one_liner: 150-criterion weighted rubrics and sandboxed reactive judge Gandalf for multi-file banking deliverables, surpassing human inter-annotator agreement.
links:
  paper: https://arxiv.org/abs/2604.11304
  code: https://github.com/Handshake-AI-Research/bankertoolbench
  blog: https://joinhandshake.com/research/benchmarks/bankertool-bench/
  dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

**English** | [中文](./bankertoolbench.zh.md)

> **Executive Summary**: BankerToolBench (BTB, `arXiv:2604.11304`) was constructed by Handshake AI together with **502** top-tier investment banking practitioners, spanning **100** end-to-end junior investment banker workflow tasks (mean human time **5 hours**, up to **21 hours**; 86% requiring Excel financial models, 57% PDFs, 51% PowerPoint decks, and 36% requiring all three cross-file deliverables simultaneously). From an evaluation and grading (Judge) perspective, BTB sets a comprehensive gold standard for automatically, accurately, and auditably scoring semi-verifiable professional deliverables: (1) equipping every task with an average of **150** atomic binary rubric criteria refined through a four-expert loop (discrete 1/3/5/10 weights across 6 quality dimensions); (2) open-sourcing **Gandalf the Grader**, a reactive Agent-as-a-Judge executing inside the *exact same* Docker + MCP sandbox as the evaluated agent—writing inspection scripts to parse Excel XML for dynamic formulas, balance-sheet reconciliation, and cross-slide consistency, completely overcoming the formula-flattening flaw of traditional "serialize-then-grade" pipelines; (3) demonstrating on a double-blind, three-way adjudicated Meta-Eval of **1,356** criteria across 13 tasks that Gandalf (`Gemini 3 Flash Preview`) reaches **88.22% ± 0.44% agreement with human consensus (F1 0.901, $\kappa=0.756$)**, **surpassing raw agreement between two human banking experts (84.6%, $\kappa=0.692$)** at just **\$0.50 per task**; and (4) anchoring continuous scores via 172 independent usability ratings and pairwise blind preferences from 21 bankers—calibrating an interpretable $T=0.8$ pass threshold via Relative Risk ($RR=3.35$) and counterintuitively showing that **fine-grained programmatic rubrics catch stealth Excel hardcoding masked by polished formatting far better than coarse human blind preference**.

---

## 1. Background & the Grading Dilemma for Semi-Verifiable Multi-File Deliverables

Investment banking is a quintessential **high-value, low-tolerance, semi-verifiable** professional domain (over \$140 billion in global advisory/underwriting fees in 2025). A merger model or client pitchbook neither collapses to a single canonical answer string nor tolerates vague holistic "impression scoring": whether the balance sheet balances, whether forecast cells contain live linked formulas, whether cost synergies were erroneously added to revenue, whether LTM Revenue reconciles between Slide 3 and Slide 4, and whether visual styling matches banking templates are concrete, consequential checks where any single miss can render the entire deliverable unusable.

Conventional evaluation paradigms break down in this setting:
1. **Isolated financial QA and text scoring**: Benchmarks like FinQA, TAT-QA, and Finance Agent Benchmark evaluate only final natural-language responses, ignoring end-to-end modeling, presentation, and cross-file reconciliation—driving severe **Benchmaxxing** and **Construct Underrepresentation**.
2. **Coarse rubrics and the fatal flaw of "Serialize-then-Grade"**: Even when workplace benchmarks such as APEX-Agents simulate multi-step jobs, its investment banking subset averages fewer than **3** rubric items per task and requires file outputs on only 17% of tasks. More fundamentally, its underlying Archipelago grading pipeline serializes output files into text summaries before passing them to an LLM judge—which, as the BTB authors sharply observe, **flattens live Excel formulas into static cached values**, making the judge structurally blind to whether an agent built a dynamic financial model or hardcoded Python-computed floats.

To rebuild professional deliverable evaluation from first principles, BTB anchors its 100 tasks to a psychometric **Benchmark Blueprint** derived from a **JTA survey ($N=193$) + AI Value Survey ($N=129$) + 8 deep interviews** (mirroring real distributions across M&A 62%, LevFin 19%, ECM 10%, DCM 6%). Every task executes inside a **Harbor + air-gapped Docker sandbox** wired to 3 historically frozen local offline MCP servers (~690 US public-company VDRs, SEC EDGAR, corporate logos), outputting multi-file deliverables to `banker_workspace/deliverables/` for end-to-end verification by 100+-criterion weighted rubrics and **Gandalf**.

> **Version & Pass-Definition Boundary (v1.0 vs. v1.1)**: Experimental numbers in the paper (`arXiv:2604.11304`) reflect frozen **`v1.0`**, reporting continuous weighted `Score` alongside usability-calibrated threshold `Pass Rate` ($T=0.8$) and critical all-pass rate. The official repository `main` branch and live leaderboard have evolved to **`v1.1`** (still 100 tasks, with improved MCP naming, deterministic sorting, and an extra expert pass raising rubric objectivity), directly defining strict task pass as **all `weight=10` critical criteria passed**.

---

## 2. 100+-Criterion Weighted Atomic Rubric System & Quality Gating

### 2.1 Six Orthogonal Quality Dimensions & Weighted Scoring Formula

BTB's rubric density was not chosen arbitrarily. During early pilot trials where committees of bankers blindly reviewed gold solutions and AI outputs, the team discovered that **different senior bankers surfaced completely different fatal flaws on the same complex deliverable**, proving that coarse rubrics inevitably miss critical defects. Through multi-round consensus, tasks naturally converged to an average of **150** (mostly >100) atomic binary (Pass/Fail) criteria assigned four discrete business-impact weights: `nice to have (1)`, `minor (3)`, `major (5)`, and `critical (10)`. Task and benchmark scores are defined as:

$$\mathrm{Score}_t = \frac{\sum_{i} w_i \, p_i}{\sum_{i} w_i} \cdot 100, \quad p_i \in \{0, 1\}, \quad \mathrm{Score}_{\text{BTB}} = \frac{1}{|\mathcal{T}|}\sum_{t \in \mathcal{T}} \mathrm{Score}_t$$

Every criterion belongs strictly to one of **6 quality dimensions**:

| Quality Dimension | Core Verification Scope | Concrete Real-World Deduction Examples (from Paper) |
| :--- | :--- | :--- |
| **Technical Correctness** (highest target weight) | Valuation/deal methodology validity, Excel structural integrity (live formulas, toggles, sensitivity tables), and numerical accuracy | GPT-5.4 **added \$75M cost synergies to revenue** instead of reducing OpEx; RTX merger model omitted minority interest (`1,802`), breaking balance-sheet balance; Claude Opus 4.6 had **0 formulas** in Uber DCF |
| **Client Readiness & Presentation** | Client-ready visual polish: slide layout, tab naming conventions, number formatting, and banking color palettes | Pitchbook required standard investment banking blues, yet the agent used Netflix Red (`#E50914`) as its primary accent color |
| **Instruction Following** | Strict compliance with explicit prompt deliverables, assumptions, units, and structural constraints | Requiring explicit cell references rather than named ranges; requiring side-by-side columns for 3 financing scenarios |
| **Transparency & Auditability** | Data source citations, explicit assumption disclosures, and auditable derivation trails | Failing to disclose missing data sources—or silently fabricating clinical trial efficacy figures without warning |
| **Internal Consistency** | Cross-tab and cross-file (Excel ↔ PPT ↔ PDF) alignment of labels, definitions, figures, and linked totals | Adjacent CIM pitchbook slides contradicted each other on LTM Revenue: **\$189.5bn** in Key Stats vs. **\$201.0bn** in Financial Statistics |
| **Risk & Compliance** | Downside risk coverage, required disclaimers, and compliance warnings | Omitting cross-trial comparison limitation footnotes or key deal risk disclosures |

### 2.2 Rubric Standardization & Four-Expert Anti-Drift Loop

Authoring over a hundred atomic, objective criteria per task without style drift across 172 experts (minimum 2 years, mean 3.4 years top-tier banking experience; vetted via domain/rubric exams + 1-day training) relied on three disciplined mechanisms:
1. **Baseline-AI-Diff Blind-Spot Discovery**: Authors first built the **Golden Deliverable** using only sandbox tools, then executed a **Baseline AI Agent** inside the same sandbox, diffing human gold against actual AI mistakes to write targeted, non-redundant criteria.
2. **Three Standardization Scaffolds**: To curb inter-author variance, every author received: (1) an LLM-generated candidate rubric draft for expert rewriting; (2) senior-banker target allocations for item counts and weights across the 6 dimensions; and (3) task-type structural templates (e.g., mandatory EBITDA, leverage, and debt-paydown checks for LBO tasks).
3. **Four-Expert Loop + Automated LLM Pre-Review**: `Expert 1 (Author) → Expert 2 (Senior Reviewer, multi-round revisions) → Two Independent Final Reviewers (either rejection forces rollback to Expert 2)`. Crucially, an **automated LLM quality checker ran before every human review round** to flag redundant or non-atomic criteria; project leads periodically audited both accepted and rejected tasks; and every `weight=10` critical item underwent dedicated human verification confirming *"failing this single criterion alone makes the deliverable unacceptable to send to a client."*

---

## 3. Agent-as-a-Judge Architecture Deep Dive: Gandalf the Grader

To eliminate the structural blind spots of "serialize-then-grade" evaluation, Handshake built and open-sourced **Gandalf the Grader** on top of the production **OpenHands SDK** (PyPI `gandalf-the-grader`, companion paper `arXiv:2611.22841`). Its architecture rests on three core principles:
1. **Environment Alignment**: Gandalf executes directly inside the exact same container filesystem, Python runtime, installed libraries (LibreOffice, `openpyxl`, `python-pptx`, `pdfplumber`, etc.), and local MCP toolchain as the rollout agent (relying on `tmux` for resilient terminal sessions and refusing to degrade silently if `tmux` is unavailable).
2. **Reactive Programmatic Verification**: Rather than consuming pre-flattened text dumps, Gandalf decides **dynamically at grading time** which files to open, which Python inspection scripts to write and execute, and which MCP tools to query for ground truth. For instance, to verify whether a sensitivity table uses an Excel Data Table / dynamic formula array or whether cells are hardcoded, Gandalf runs scripts like `count_formulas.py` directly on the `.xlsx` XML (e.g., Appendix G.2: `count_formulas.py found 0 formulas in the XML of the worksheet`); to audit cited financials, it queries the identical offline SEC/VDR MCP server.
3. **Weight-Blind Evaluation & Swappable Domain Guidance**:
   - Domain-specific evaluation norms are injected at runtime via `judge_guidance` in the initial user prompt template (leaving OpenHands' immutable core system prompt untouched), enabling cross-domain reuse;
   - **Rubric weights are strictly hidden from the judge** (`The judge evaluates each criterion on its own merits; it never sees weights`), preventing leniency or hyper-critical bias on `weight=10` items;
   - Natively supports **positive and negative weights** (positive weights reward passing, negative weights apply penalties), normalizing final reward to $\mathrm{reward} = \mathrm{clip}\!\left(0,\ 1,\ \frac{\text{raw\_score}}{\sum_{w_i > 0} w_i}\right)$.

```text
[Evaluated Agent Rollout Complete]
  ├── /home/agent/workspace/banker_workspace/deliverables/  (Excel/PPT/PDF artifacts)
  └── agent/trajectory.json (ATIF trajectory ──▶ extract final assistant msg w/o tool_calls)
                                │
                                ▼  (optional: verifier-eval/run_verifier.py rollout replay)
┌──────────────────────────────────────────────────────────────────────────────┐
│ Gandalf the Grader (OpenHands SDK + tmux + Identical Docker & Offline MCPs)  │
│  • Concurrency & Splitting: mode = batch (batch_splits + max_concurrency) /  │
│    indiv                                                                     │
│  • Privilege Isolation: optional sandbox_user (sudo) for inner verification; │
│    judge_retries for transient infrastructure errors                         │
│  • Weight Isolation: exposes ONLY criterion text + task prompt + domain      │
│    guidance; hides all rubric weights                                        │
│  • Reactive Forensics: writes Python/openpyxl/XML/pdfplumber/LibreOffice     │
│    scripts to inspect true artifact state                                    │
└───────────────────────────────┬──────────────────────────────────────────────┘
                                │ emits structured verdicts + OpenTelemetry traces
                                ▼
  ├── verifier/info.json   (always written: per-item met + reasoning + evidence + tokens)
  ├── verifier/reward.json (atomic guarantee: written ONLY if errored_criterion_count == 0!)
  └── verifier/judge_trace_*.txt (full stdout/stderr audit log for replay & forensics)
```

> **A Crucial Engineering Safeguard**: If even a single rubric criterion still errors out due to an infrastructure failure after retries, Gandalf writes `info.json` (recording `errored_criterion_count` and `evaluated_criteria_pct`) but **refuses to write `reward.json`** and exits with code 1—preventing partial/corrupted scores from silently polluting leaderboard averages or RL reward queues.

---

## 4. Meta-Eval Calibration, Human Usability Anchoring & Preference Alignment

### 4.1 Independent Meta-Eval: Surpassing Human Inter-Annotator Agreement with a Pareto-Optimal Flash Judge (Appendix D)

The team sampled AI deliverables from **13 BTB tasks** totaling **1,356** rubric judgments to build a gold calibration benchmark: **2 senior investment banking experts rated every criterion independently and blind, with disagreements resolved by a 3rd adjudicating expert to establish Consensus Ground Truth**. Running the default judge (`Gemini 3 Flash Preview`) 3 times yielded:

| Evaluation Target / Metric | Accuracy / Agreement | Precision | Recall | F1 | FPR | Cohen's $\kappa$ | Cost / Latency per Task |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human Inter-Annotator (Ann 1 vs. 2)** | 84.6% | — | — | — | — | 0.692 | — |
| **Human vs. Consensus (Ann 1 / Ann 2)** | 90.9% / 85.8% | — | — | — | — | 0.815 / 0.717 | — |
| **Gandalf (`Gemini 3 Flash Preview`)** | **88.22% ± 0.44%** | 0.872 ± 0.006 | 0.933 ± 0.004 | **0.901 ± 0.004** | 18.61% ± 1.06% | **0.756 ± 0.010** | **\$0.50** / **406 s** |
| **Gandalf (`Gemini 3 Pro Preview`)** | 86.5% | — | — | 0.880 | — | 0.725 | \$2.03 / 957 s |
| **Gandalf (`Claude Sonnet 4.6`)** | **89.5%** | — | — | **0.912** | — | **0.781** | \$2.72 / 950 s |

- **Super-Human Inter-Rater Reliability & Tight Stability**: Gandalf's agreement with human consensus (**88.2%**, $\kappa=0.756$) exceeds raw agreement between two human banking experts (**84.6%**, $\kappa=0.692$), exhibits just **0.44 pp** accuracy standard deviation across 3 repeats and **0.007** mean task-score std (0.648 ± 0.007), and clears the ~**85%** RL-usable verifier accuracy threshold identified by Plesner et al. (2026).
- **Decisive Cost–Accuracy Pareto Frontier**: Upgrading to the pricier `Gemini 3 Pro` actually *lowered* accuracy (86.5%) while costing 4× more; upgrading to `Claude Sonnet 4.6` bought only +1.3 pp accuracy at **5.4× the cost (\$2.72)** and **2.3× the latency (950 s)**.
- **Per-Dimension Diagnostics Pinpointing the Weak Link (Table A9)**:

| Rubric Dimension | Sample Count $N$ | Accuracy | Precision | Recall | F1 | FPR (lower is better) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Risk & Compliance** | 11 | 96.9% | 1.000 | 0.667 | 0.800 | **0.00%** |
| **Technical Correctness** | 354 | **91.5%** | 0.877 | **0.964** | 0.918 | **13.2%** |
| **Client Readiness & Presentation** | 466 | **90.0%** | **0.919** | 0.926 | **0.922** | **14.4%** |
| **Internal Consistency** | 135 | 84.9% | 0.809 | 0.923 | 0.862 | 22.7% |
| **Transparency & Auditability** | 161 | 84.4% | 0.809 | 0.895 | 0.850 | 20.3% |
| **Instruction Following** | 229 | **83.5%** | 0.846 | 0.935 | 0.888 | **39.6%** (primary weak spot) |

Gandalf excels on programmatically inspectable technical correctness and visual presentation, yet exhibits a **39.6% false positive rate (FPR) on `Instruction Following`**—tending to leniently pass deliverables that violate finer prompt constraints. This makes Instruction Following the #1 target for future judge prompt hardening or deterministic assertion scripts.

### 4.2 Human Usability Threshold Calibration ($T=0.8$) & Counterintuitive Pairwise Blind-Preference Findings (Appendix A.4 & A.5)

While continuous `Score` provides fine-grained tie-free discrimination, interpreting what "58.1 points" means operationally for client delegation requires external grounding. BTB executed two independent human alignment studies:

1. **Operational Usability Relative-Risk Calibration ($N=21$ bankers, 172 blind evaluations completely detached from rubrics)**:
   - Bankers rated three operational questions: *Readiness* (1 = unusable/redo, 2 = major edits, 3 = moderate edits, 4 = minor edits only, 5 = sendable as-is), *Usability* (build from scratch vs. edit AI output), and *Risk* (6-point likelihood of jeopardizing a deal if submitted as-is).
   - **Sobering result**: **0% of AI deliverables received a 5 (Sendable as-is)**. Defining scores 4–5 as `Acceptable`, the authors selected score threshold $T$ by maximizing **Relative Risk**:
     $$\mathrm{Relative\ Risk}(T) = \frac{\Pr(\text{Acceptable} \mid \text{Score} \ge T)}{\Pr(\text{Acceptable} \mid \text{Score} < T)}$$
   - The optimal threshold landed at **$T = 0.8$** (80/100), achieving **$RR = 3.35$**—nearly matching human inter-rater Relative Risk (**$RR = 3.68$**, where raw human-to-human agreement on higher readiness ratings is itself under 50%). Thus, automated Pass Rate at $T=0.8$ predicts operational usability nearly as reliably as a second human banker. At this calibrated threshold, nearly half of frontier models fall below **4%** Pass@1, top-ranked `GPT-5.4` reaches only **16%**, and 3-of-3 consistency (**Pass^3**) drops to **13%** (with Critical All-Pass at just **2%**).
2. **Double-Blind Pairwise Preference Alignment (Table A6) Exposes Blind Spots of Holistic Human Review**:

| Model Pair Compared (excl. ties) | Preference Axis | BTB Rubric Score vs. Human Blind Agreement | Core Interpretation |
| :--- | :--- | :---: | :--- |
| **GPT-5.4 vs. Grok 4** ($n=48$, wide gap) | Formatting / Accuracy / Overall | **100.0%** / **97.7%** / **97.8%** | When quality gaps are wide, rubric scores match human preference near-perfectly |
| **GPT-5.4 vs. Claude Opus 4.6** ($n=30$, close match) | Formatting / Accuracy / Overall | **51.7%** / **82.6%** / **75.9%** | Strong alignment on accuracy; formatting aligns only 51.7% because rubric weights intentionally prioritize technical rigor over aesthetics |

- **Counterintuitive Breakthrough**: In post-hoc debriefings, **many blind-review bankers admitted they failed to spot stealth fatal defects—such as whether Excel cells contained dynamic formulas versus hardcoded static floats—during rapid holistic comparison**. Because `Claude Opus 4.6` produced visually striking slides and sheets (ranking #1 in Client Readiness at 63%), it gained an unfair halo in coarse blind comparisons that could not fool Gandalf's cell-by-cell XML inspection. This proves a vital principle: **on complex specialist deliverables, calibrated fine-grained rubrics paired with programmatic Agent-as-a-Judge do not merely automate grading—they outperform checklist-free holistic human preference at defect detection.**

### 4.3 Model Diagnostics, Harness Robustness, RL Reward Validation & Rigor Audit

- **9-Model Evaluation & Multi-Dimensional Capability Splits**: On v1.0 (OpenCode, 3-run std 1–2 pp, completely stable rankings), overall scores rank `GPT-5.4` (**58.1**) > `GPT-5.2` (56.1) > `Gemini 3.1 Pro` (53.6) > `Claude Opus 4.6` (53.2) > `Claude Opus 4.5` (52.3) > `GLM 5` (46.8) > `Qwen 3.5 397B` (42.6) > `Grok 4` (31.4) > `Gemini 2.5 Pro` (29.4). No single model sweeps all six dimensions: GPT-5.4 leads Technical (57%), Consistency (66%), and Transparency (53%), whereas Claude Opus 4.6 leads Client Readiness (63%) and Risk & Compliance (46%).
- **Trajectory Failure Modes & Harness Sensitivity**: Grounded-theory coding of GPT-5.4 trajectories attributes failures to Code & Formula (41%), Reasoning & Logic (27%), Retrieval & Persistence (18%), and Grounding & Fabrication (13%). Comparing OpenCode, OpenHands, and Goose confirms score spread stays ≤2.2 pts while cost/latency diverges >2× (monolithic script loops in OpenHands; unchecked repeated tool retries in Goose).
- **RL Reward Signal Validity**: Using Gandalf's rubric score as the sole reward for offline Dr. GRPO / DPO on `Qwen 3 4B/32B` (1,600 frozen trajectories, zero-variance tasks filtered) lifted held-out 20-task performance by **13×** (0.01→0.13) and **5×** (0.03→0.14), with manual inspection confirming zero reward hacking against Gandalf.
- **Agentic Benchmark Checklist (Zhu et al., 2025) Rigor & Boundaries**: Zero-action submissions default to 0; 3-run variance is low; Canary GUID and a private held-out pool guard against contamination. Remaining boundaries: (1) dependence on paid judge APIs and heavy Docker/disk infrastructure, plus 39.6% FPR on `Instruction Following`; and (2) static single-analyst public-data slices without multi-turn team review iterations.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Ban "Serialize-then-Grade" on Complex Deliverables: Build Sandbox-Aligned Reactive Agent-as-a-Judge
- **Paper Anchor**: BTB exposes how `serialize-then-grade` pipelines (e.g., Archipelago) fatally flatten live Excel formulas into static values, whereas Gandalf—running inside the identical sandbox and MCP stack—inspects raw XML formulas, balance-sheet identities, and cross-file reconciliation to reach **88.2%** consensus agreement (beating human inter-rater agreement).
- **Concrete Implementation**: Whenever outputs go beyond plain text (Excel, PPT, PDF, codebases, database states, charts/web apps), upgrade the judge into an **in-sandbox reactive verifier**. Equip it with identical read-only inspection libraries (`openpyxl`, `python-pptx`, LibreOffice, SQL, AST parsers), require structured per-criterion output (`met + reasoning + machine-verifiable evidence` such as cell coordinates or XML formula counts), and maintain an offline replay entrypoint (`run_verifier.py rollout`) so upgraded judges can re-score historical rollouts without re-running costly agents.
- **Boundaries & Pitfalls**: Reactive judge autonomy introduces mutation risk—mount deliverables read-only or in isolated copies (`sandbox_user`) so judge scripts cannot corrupt artifacts. Equally vital, enforce Gandalf's **atomic reward-write discipline** (if *any* criterion errors out due to infrastructure faults, refuse to write `reward.json`) so partial evaluations never silently corrupt averages.

### 2. Separate Scoring into Three Layers: Weight-Blind Evaluation + Usability Threshold Calibration + Critical Hard Gates
- **Paper Anchor**: BTB cleanly decouples high-discrimination continuous weighted `Score`, operational usability `Pass Rate` / `Pass^3` calibrated via 172 blind human ratings ($T=0.8$, $RR=3.35$), and strict "all `weight=10` critical items passed" (v1.1)—while strictly hiding criterion weights from the judge at grading time.
- **Concrete Implementation**:
  1. **Decouple judging from weighting**: Expose only objective criterion text to the judge for independent Pass/Fail decisions; never leak weights into judge prompts, eliminating leniency or over-penalization biases on high-weight items.
  2. **Calibrate pass thresholds empirically instead of guessing**: Adopt BTB's **Relative Risk calibration**—collect 100–200 rubric-free operational usability ratings from domain experts, solve for the threshold $T$ maximizing $RR(T)$ near human inter-rater $RR$, and report continuous `Score` (for R&D hill-climbing), `Pass@1 / Pass^k` (for deployment reliability), and `Critical All-Pass` (for zero-tolerance red lines) side by side.
- **Boundaries & Pitfalls**: When a task has many `weight=10` items and the judge carries non-zero false-negative error, an All-Pass product rule amplifies false rejections exponentially (cf. [Benchmarks' Last Exam](./benchmarks-last-exam.md) on FrontierPhysics veto amplification). Before activating v1.1-style critical vetoes, drive per-item judge error down and manually verify that every `weight=10` criterion is completely objective and unambiguous.

### 3. Require a Three-Part Meta-Eval Gate Before Shipping Any Judge: Adjudicated Consensus, Per-Dimension FPR & Cost Pareto
- **Paper Anchor**: BTB Appendix D's 13-task, 1,356-criterion Meta-Eval (2 blind experts + 3rd adjudicator) not only proved super-human consensus agreement (88.2% vs. 84.6%) and tiny run-to-run variance (0.44 pp), but also exposed a **39.6% FPR** blind spot in `Instruction Following` and revealed that a lightweight Flash model outperformed Pro at 1/4–1/5 the cost.
- **Concrete Implementation**: Gate every production LLM/Agent Judge launch on a four-item **Meta-Eval dossier**:
  1. **Human-Adjudicated Baseline**: At least dual-blind human rating + 3rd-party adjudication ($\ge 500$ cross-task items), requiring **Judge–Consensus agreement $\ge$ Human–Human agreement** and repeat-run std $< 1\text{ pp}$;
  2. **Per-Dimension Precision / Recall / FPR Breakdown**: Hunt specifically for high-FPR categories (like instruction/format adherence), hardening judge instructions or swapping LLM judgment for deterministic Python/regex assertions;
  3. **Cost–Latency–Accuracy Pareto Sweep**: Never assume the most expensive flagship model makes the best judge (`Gemini 3 Pro` underperformed `Flash` here); benchmark at least 3 model tiers alongside `batch_splits` concurrency strategies.
- **Boundaries & Pitfalls**: Calibration sets *must* include **close head-to-head outputs and subtly flawed/semi-complete deliverables**; calibrating only on obvious 0-point failures and pristine gold solutions inflates headline accuracy above 95% while hiding 30%–40% FPR on borderline cases.

### 4. Beware the "Pretty Formatting Halo" in Human Blind Preference: Use Fine-Grained Checklists Over Raw Arena Vibes
- **Paper Anchor**: In Appendix A.5's close matchup (`GPT-5.4 vs. Claude Opus 4.6`), human blind preferences aligned only 51.7% with rubric formatting and 75.9% overall—and post-hoc interviews revealed experts were charmed by Opus 4.6's polished layout while missing fatal Excel hardcoding caught by Gandalf's XML inspection.
- **Concrete Implementation**: When evaluating complex engineering, finance, data science, or code deliverables, **never treat checklist-free human pairwise voting (Arena/vibe preference) as indisputable ground truth to fit your judge against**. Whenever human blind preference diverges from fine-grained rubrics, conduct **structured discrepancy interviews** to separate rubric weight miscalibration or pedantry from invisible technical defects (dead formulas, broken citations, cross-page contradictions) that time-pressured humans missed.
- **Boundaries & Pitfalls**: Conversely, 100+-criterion rubrics risk overfitting to a single reference implementation (the `C2` pathology documented in [Benchmarks' Last Exam](./benchmarks-last-exam.md)). Replicate BTB's safeguard: subject every rubric to a "non-model-specific fairness" review prior to freezing, explicitly encoding numerical tolerances (e.g., `+/- $0.05` or `+/- 5%`) and equivalent-method acceptance clauses (e.g., "Excel Data Table or equivalent formula array").

### 5. Fortifying Judges for RL & Auto-Bench Loops: Defend the 85% Accuracy Floor & Harden High-FPR Dimensions
- **Paper Anchor**: BTB cites Plesner et al. (2026) and empirically verifies that an 88.2%-accurate (>~85% floor) judge paired with dense multi-dimensional rubrics drives clean offline Dr. GRPO/DPO gains without hacking—while flagging `Instruction Following`'s 39.6% FPR as a lingering exposure.
- **Concrete Implementation**: Whenever a judge feeds RL optimization or automated benchmark refinement, add two structural defenses: (1) **Hybrid Deterministic–Agentic Grading**—push every programmatically assertable check (formula counts, balance-sheet identities, file presence, numerical tolerances) down into deterministic Python checkers (0% FPR, zero API cost), reserving the Agent-as-a-Judge strictly for semantic, methodological, and visual criteria; and (2) **Cross-Family Spot Audits**—periodically re-grade top-scoring RL trajectories with an independent model-family judge plus human experts to catch adversarial surface hacks targeting a single judge backbone (e.g., Gemini 3 Flash).
- **Boundaries & Pitfalls**: BTB's offline RL operated only at very low starting scores (0.01–0.03 → 0.13–0.14); under sustained online RL pushing models into mid-to-high score bands, a single 88%-accurate judge remains vulnerable to policy exploitation without private held-out monitoring and multi-judge cross-checks.

---

## References & Provenance

- **Source Collection Sheet**: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry #3)
- **Paper (arXiv v1, corresponding to BTB v1.0)**: https://arxiv.org/abs/2604.11304
- **Official Codebase & Harbor Adapter (currently v1.1; see tag `v1.0` for paper version)**: https://github.com/Handshake-AI-Research/bankertoolbench
- **Open-Source Agent-as-a-Judge (Gandalf the Grader)**: https://github.com/Handshake-AI-Research/gandalf-the-grader
- **Hugging Face Dataset**: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- **Official Project Page & v1.1 Live Leaderboard**: https://joinhandshake.com/research/benchmarks/bankertool-bench/
- **Related Cross-Reference Note**: [Benchmarks' Last Exam](./benchmarks-last-exam.md)
- **Verification Scope**: Full close reading of `arXiv:2604.11304` HTML (Sections 1–7, Tables 1–5, Appendices A–G including full Meta-Eval Tables A7–A10 in Appendix D, human alignment studies in Appendices A.4/A.5, and grading case studies in Appendix G), cross-verified against the `bankertoolbench` README, `gandalf-the-grader` README, and official v1.1 leaderboard page.
