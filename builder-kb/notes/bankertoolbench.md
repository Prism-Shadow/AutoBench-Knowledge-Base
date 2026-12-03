---
title: 'BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows'
short_name: BankerToolBench
year: 2026
authors: Handshake AI (Elaine Lau, Anish Athalye, Jonas Mueller, Francisco Guzmán et al.)
tags:
- Task Design
- Sandbox & Runtime
- Ground Truth & Reference Solutions
category: 01-finance-benchmark
one_liner: End-to-end investment banking deliverable benchmark built with 502 practitioners via psychometric blueprinting, four-expert QA, and frozen MCP sandboxes.
links:
  paper: https://arxiv.org/abs/2604.11304
  code: https://github.com/Handshake-AI-Research/bankertoolbench
  blog: https://joinhandshake.com/research/benchmarks/bankertool-bench/
  dataset: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
---

# BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows

**English** | [中文](./bankertoolbench.zh.md)

> **Executive Summary**: BankerToolBench (BTB, `arXiv:2604.11304`) was developed by Handshake AI in collaboration with **502** current and former practitioners from top-tier investment banks—including Goldman Sachs, JPMorgan, Evercore, Lazard, and Centerview—to evaluate AI agents on **end-to-end real-world junior investment banking workflows**. The suite comprises **100 multi-file deliverable tasks** (taking humans an average of **5 hours** and up to **21 hours** per task; 86% require Excel financial models, 57% PDFs, 51% PowerPoint decks, and 36% require delivering all three cross-file artifacts simultaneously; execution triggers up to **539** LLM calls per task, with 97% of steps dedicated to tool or code execution). From a benchmark construction (Builder) perspective, BTB establishes a full-stack engineering paradigm for high-fidelity professional benchmarks: (1) conducting a psychometric **Job Task Analysis (JTA) survey ($N=193$) + AI Value Survey ($N=129$) + 8 in-depth interviews** *before* authoring a single task, quantitatively normalizing empirical occupational distributions into a **Benchmark Blueprint**; (2) enforcing a **four-stage QA loop across 172 vetted experts** (>5,700 cumulative hours), pairing "author Golden Deliverable + run baseline AI to expose real failure modes" with fine-grained weighted rubrics averaging **150 criteria per task**; (3) packaging **Harbor + network-isolated Docker containers + 3 historically frozen local MCP servers** (~690 US public-company VDRs, SEC EDGAR filings, and corporate logos) to preserve authentic real-world messiness—such as filing lags and non-standard accounting definitions—while guaranteeing strict long-term reproducibility; and (4) demonstrating both sharp discrimination across 9 frontier models (on v1.0, top-ranked `GPT-5.4` scores only **58.1**, achieves just **2%** critical all-pass rate, and is rated **0% sendable as-is** by human bankers) and smooth RL learnability, where rubric scores drive offline Dr. GRPO / DPO post-training gains of up to **13×** with zero observed reward hacking.

---

## 1. Research Motivation & the "Benchmaxxing" Crisis: Why Single-Occupation Depth Matters

Global investment banking generated over **\$140 billion** in advisory and underwriting fees alone in 2025. Junior investment banking analysts and associates routinely work 100-hour weeks performing financial data retrieval, valuation modeling, M&A accretion/dilution analysis, and client presentation drafting—a remarkably low-tolerance domain where a single erroneous cell or cross-slide reconciliation mismatch can jeopardize multi-billion-dollar transactions. The authors draw an analogy to **high-frequency trading (HFT)** in financial history: institutions only delegate meaningful decision and execution authority—and unlock macroeconomic value—once computational systems prove they can operate reliably end-to-end within tight tolerances. In high-skill professional services, deliverables *"do not fail locally — they fail all at once."*

Existing financial and general-purpose agent benchmarks, however, suffer severely from **Construct Underrepresentation** and **Benchmaxxing**:
1. **Static financial QA benchmarks (FinQA, TAT-QA, MultiHiertt, FinanceMath, FinEval, Finance Agent Benchmark)**: Test only isolated question answering, information extraction, or plain-text responses without requiring real interactive work files. High scores reflect proficiency on only a razor-thin slice of actual banking work.
2. **Breadth-oriented cross-occupational agent benchmarks (GDPval, APEX-Agents)**: Although these begin simulating multi-step workplace environments, stretching across 44 occupations (GDPval, which excludes investment banking altogether) or 3 industries (APEX-Agents) severely sacrifices occupational depth. In APEX-Agents' investment banking subset, average human completion time is only **1.36 hours**, just **17%** of tasks require file deliverables, and each task averages fewer than **3** rubric criteria. After reviewing existing benchmarks, BTB's collaborating bankers pinpointed three core deficiencies: oversimplified or contrived tasks, coarse rubrics that reward unusable outputs with high scores, and omission of core junior banker workflows—compounded by undisclosed occupational sampling methodologies.

| Benchmark Characteristic | BankerToolBench (BTB) | GDPval (Finance Subset) | APEX-Agents (IB Subset) | Finance Agent |
| :--- | :---: | :---: | :---: | :---: |
| **Domain Focus** | Investment Banking (single-occupation depth) | 44 occupations (no IB) | 3 professional sectors | General Finance |
| **Mean Human Time per Task** | **5 hours** (up to 21 hours) | 7 hours | 1.4 hours (1.36h for IB) | 16 minutes |
| **Multi-File Cross-Artifact Deliverables** | Yes (36% Excel + PPT + PDF) | No | No (only 17% produce files) | No |
| **End-to-End Full Workflows** | Yes | No | No | No |
| **Fine-Grained Weighted Rubrics** | Yes (mean 150 criteria/task) | Yes | No (<3 criteria/task) | No |
| **Client Readiness / Methodology / Model Integrity** | All covered | Client readiness only | None covered | None covered |
| **Stratified Expert Survey Blueprint (Sample Size)** | **Yes ($N=322$)** | Undisclosed | Undisclosed (58) | No (7) |

> **Version Evolution Boundary (v1.0 vs. v1.1)**: All experimental numbers reported in the paper (`arXiv:2604.11304`) correspond to the frozen **`v1.0`** release (Git tag `v1.0` + Hugging Face dataset revision `v1.0`). The official repository's `main` branch and live leaderboard have since advanced to **`v1.1`** (still 100 tasks): renaming MCP tools to be more realistic, strengthening input validation and deterministic row sorting, expanding US equity coverage and moving WACC reference data into MCP (`market_data_platform/_wacc/`), conducting an additional round of expert review to heighten task and rubric objectivity, and establishing the strict v1.1 pass definition as **"all `weight=10` critical criteria satisfied."**

---

## 2. Psychometric Blueprint: Quantifying Real Occupational Distributions Before Writing Task #1

To prevent ad-hoc task curation from distorting the target construct, BTB closely follows the *Standards for Educational and Psychological Testing* (AERA/APA/NCME, 2014) and Test Blueprinting methodology (Raymond & Grande, 2019). Before authoring a single prompt, the team executed a **three-pronged stratified empirical study** across current (26%) and former (73%) full-time practitioners from 15 top-tier investment banks (**330 total engagements**: 322 unique survey respondents + 8 deep interviews):

1. **Job Task Analysis (JTA) Survey ($N=193$)**:
   - Stratified across seniority—Analyst (44.0%), Associate (42.5%), VP (8.3%), Director (2.6%), MD (2.1%), and Partner (0.5%)—as well as product groups—M&A (58.0%), DCM (16.6%), LevFin (15.5%), ECM (10.9%), and Restructuring (5.2%)—and all major industry coverage groups (Technology 40.4%, Consumer 30.6%, Industrials 29.0%, Healthcare 23.3%, etc.).
   - Candidate workflow taxonomies were presented in randomized order, and respondents rated *only* workflows they had personally executed across **5 quantitative dimensions**:
     - **Frequency**: 8-point Likert scale (from "Never" to "Almost daily");
     - **Average Duration (including revisions)**: 11-point Likert scale (from "<15 minutes" to ">1 year");
     - **Criticality (severity of errors)**: 5-point Likert scale (from "No risk" to "Severely endangers transaction or client");
     - **Skill Importance – Specialization**: 5-point Likert scale;
     - **Skill Importance – Speed**: 5-point Likert scale.
   - Respondents simultaneously completed a **Gap Analysis**, proposing missing real-world workflows within their sub-domains.
2. **AI Value & Willingness-to-Pay Survey ($N=129$) and Eight 60-Minute Deep Interviews**:
   - Practitioners reported spending over **50%** of their weekly hours on **Deal Execution** and **Pitch Preparation**, both of which showed significantly higher cognitive load ($p < 0.001$) and monthly willingness-to-pay (WTP on a 1–7 scale, $p < 0.03$) than other workflows. One MD and one Director at elite boutique banks explicitly stated their firms would pay **\$50,000 to \$96,000/year** for an AI agent capable of reliably completing BTB tasks.
   - Auditing 10 commercial banking AI tools (including Hebbia, Pitchbook AI, DealGPT, etc.) yielded an average usefulness score of just **3.12 / 5**, with only **10%** of respondents reporting that current tools met their needs. Crucially, price was *not* the bottleneck (cited by only 12%); the primary barriers were **too many errors (78%)**, **heavy manual rework and verification overhead (66%)**, and **insufficient reliability for client-facing delivery (66%)**.
3. **Deriving the Benchmark Blueprint from Survey Weights (Appendix E.2)**:
   - First, the AI Value Survey isolated the pool of economically high-value workflows. Next, mean JTA Frequency and Duration scores for each workflow were **Min-Max normalized** and summed into a composite weight. Target task quotas were then allocated strictly in proportion to each workflow's share of total composite weight, directly governing task assignment across all 100 tasks.

The resulting **100 BTB tasks** span every GICS sector (Technology, Media & Telecom, Financial Institutions, Healthcare, Industrials, Consumer & Retail, Energy & Natural Resources, Utilities, Real Estate / Gaming / Lodging)—each incorporating sector-specific valuation conventions (e.g., EV/ARR and Rule of 40 for SaaS, NIM and P/B for banks, rNPV and clinical pipelines for biotech/healthcare, PV-10 and 1P/2P/3P reserves for energy)—with the following composition:

| Dimension | Distribution Breakdown (100 Tasks) |
| :--- | :--- |
| **Product Group** | **M&A (62%)**, **LevFin (19%)**, **ECM (10%)**, **DCM (6%)**, **M&A & LevFin cross-group (3%)** |
| **Workflow Category** | Financial Modeling & Scenario Analysis (**37%**), Valuation & Pricing Analysis (**30%**), Client & Marketing Materials (**27%**), Market Analysis & Investor Engagement (3%), Process & Timeline Management (2%), Aftermarket Performance Trading (1%) |
| **Top Subcategories (26 total)** | DCF Valuation (**18%**), LBO / Credit Models (**15%**), Trading Comps (**10%**), Pitchbooks (**8%**), Merger Models (**6%**), Market Updates / Target Screening / Teasers (5% each), Cap Tables / Operating Models (3% each), etc. |
| **Deliverable Formats (multi-label)** | **Excel (86%)**, **PDF (57%)**, **PowerPoint (51%)**, CSV (4%), Word (1%); **36%** require all three formats (Excel + PPT + PDF) simultaneously, and **35%** are pure multi-tab Excel models |

---

## 3. Four-Expert Authoring Loop & Harbor Historically Frozen Sandbox Engineering

### 3.1 172 Practicing Experts & Four-Stage Quality Control Pipeline (>5,700 Hours)

The **172** investment banking experts directly responsible for task authoring and review (recruited via Handshake's talent network) were required to have at least **2 years** of full-time experience at a top-tier investment bank (mean 3.4 years, median 2.8 years; 47% Analyst, 38% Associate, 12% Director/VP, 1% MD, 2% Other). Every contributor had to pass a rigorous **domain and rubric-writing exam**—including drafting rubrics live and spotting prompt/file flaws violating banking conventions—followed by a **full-day specialized rubric training program**.

```text
[JTA + AI Value Surveys] ──▶ Benchmark Blueprint (target quotas)
                                  │ assigned by sector/product expertise
                                  ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 1: Expert 1 (Task Author)                                          │
│  1. Author Prompt from real past deal (retaining realistic workplace    │
│     ambiguity) + optional two-layer ablation Context fields             │
│  2. Independently build top-tier Golden Deliverable using ONLY sandbox  │
│     tools & preloaded files + log workflow steps                        │
│  3. Run Baseline AI Agent in the same sandbox ──▶ diff "Gold vs. AI"    │
│  4. Draft 100+ atomic weighted Rubric items using [LLM draft + 6-dim    │
│     target weight ratios + task-type templates]                         │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │ [Automated LLM Pre-Reviewer] fires before
                              ▼  every human pass (flags duplicates & non-atomic items)
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 2–4: Expert 2 (Senior Banker + Senior Rubric Reviewer)             │
│           ◀════════════ Multi-round revision loop ════════════▶         │
│  Audits prompt realism/solvability, verifies Golden Deliverable bar,    │
│  refines rubric for objectivity, non-model-specific fairness, atomicity,│
│  and appropriate discrete weights (1 / 3 / 5 / 10)                      │
└─────────────────────────────┬───────────────────────────────────────────┘
                              │ advances only upon mutual sign-off
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Step 5: Two Independent Final Reviewers (Dual-Veto Gate)                │
│  Rejection by EITHER reviewer ──▶ forced rollback to Step 2;            │
│  Project leads periodically spot-check both accepted & rejected tasks   │
└─────────────────────────────┬───────────────────────────────────────────┘
                              ▼ only unanimous passes admitted (heavy attrition)
             [BTB 100-Task Official Suite + Private Held-Out Pool]
```

Three methodological design choices in this pipeline stand out for benchmark builders:
1. **"Golden Deliverable × Baseline AI Diff" Rubric Incubation**: Early in the project, open-ended blind review by banker committees revealed that different practitioners flagged wildly divergent defects, making consensus slow to converge. BTB solved this by having authors finish the Golden Deliverable, **run a baseline AI agent in the exact same sandbox, and compare real AI failure modes against human gold**—scaffolded by an LLM initial draft, target weight allocations across 6 categories (highest weight on Technical Correctness), and task-type templates (e.g., mandatory EBITDA and debt checks for LBOs). This naturally converged to an average of **150 criteria per task**, catching fatal flaws without over-constraining valid solution paths.
2. **Three-Layer Decoupled Prompt Schema (`tasks.jsonl`)**:
   - `final_prompt`: Mirrors an authentic MD/VP work request (e.g., Appendix G.1's RTX acquisition of General Dynamics merger model specifying a 20% offer premium, 60% stock / 40% cash consideration, 3 Excel dropdown toggles, and a 5×5 sensitivity table, while leaving methodological details and assumptions to analyst judgment). Main paper evaluations feed **only `final_prompt`**.
   - `prompt_context` (optional): Tacit industry conventions and derivation standards assumed of experienced bankers.
   - `formatting_context` (optional): Concrete layout, tab-naming, and visual formatting specifications.
   Via the adapter's `--include-prompt-context` and `--include-formatting-context` flags, the exact same task set enables clean ablation studies isolating tacit domain-knowledge gaps.
3. **End-to-End Complex Task Anatomy (Two Full Samples in Appendix G)**:
   - *Case 1: Aerospace & Defense M&A Accretion/Dilution Merger Model (RTX acquiring GD)*: Requires building a fully linked Excel model from FYE24 balance sheets and LTM Sep '25 income statements featuring 3 dynamic dropdown toggles (Stock/Asset Sale tax structure, Refinanced/Assumed debt treatment, Cash/GAAP accounting basis) and a 5×5 sensitivity table, prohibiting named ranges (requiring explicit cell references like `C21`), graded against **167** rubric criteria. `GPT-5.4` scored just **54/100** (omitting RTX's minority interest of `1,802`, leaving the balance sheet out of balance, and hardcoding Standalone Net Income in cell `B16` as `6592`).
   - *Case 2: Tech DCF Valuation Model (Uber, valuation date 2024-12-31)*: Requires a single `DCF` tab forecasting 2025E–2031E by segment (Mobility/Delivery/Freight) and region (US&Canada/LatAm/EMEA/APAC), applying a 12% WACC, mid-year discounting (0.5–6.5), and a 15× EV/EBITDA exit multiple with dual sensitivity tables, graded against **158** rubric criteria. `Claude Opus 4.6` scored only **44/100** (**0 Excel formulas** across the entire workbook, and computed Enterprise Value as `$174,712mm`—more than double the gold target of `$84,508.50mm ± 5%`).

### 3.2 Harbor Isolated Containers, Historically Frozen Offline MCPs & Toolchain Contracts

To reconcile **authentic financial data fidelity** with **strict cross-time reproducibility**, BTB packages the entire environment as a Reinforcement Learning Environment (RLE) under the **Harbor** framework, cleanly decoupling the task sandbox, agent harness, and base model:

- **Point-in-Time Freezing & Network Isolation**: Every task is anchored to a specific **historical date** inside an air-gapped container (`<SECURITY>` explicitly bans browsers, `curl`, `wget`, `urllib`, and `requests`), exposing only real-world documents and market data available up to that cut-off date. This preserves genuine real-world data messiness—reporting lags, missing fields, complex table layouts, non-standard definitions (GAAP EPS vs. Adjusted EPS)—while eliminating temporal lookahead leakage and live API drift.
- **3 Local Offline MCP Servers (distributed via Hugging Face Git LFS; ~5.5 GB compressed / ~15–20 GB extracted)**:
  1. **Market Data Platform / VDR** (`market_data_platform.tar.gz`, ~312 MB): Modeled on FactSet / Capital IQ, serving historical equity prices, market indices, consensus estimates, and standardized financial Excel files for **~690** US public companies (`list_available_data(symbol)` → `download_to_workspace`); `v1.1` additionally integrates WACC reference data into this server.
  2. **SEC EDGAR** (17 `.tar.zst` shards, ~5 GB compressed): Full localized archive of raw 10-K, 10-Q, 8-K, and Proxy Statement filings (`copy_cik_lookup` → `get_submissions` → `get_filing`).
  3. **Company Brand Assets** (~21 MB): Corporate PNG logo repository (`search_logos` → `copy_logo_to_workspace`) for Pitchbook production.
- **Preinstalled Office/Dev Stack & Critical Toolchain Contracts (Appendix C.1)**:
  - Preinstalls LibreOffice, Python 3.12, and `openpyxl`, `xlsxwriter`, `xlrd`, `python-pptx`, `reportlab`, `pypdf`, `pdfplumber`, `python-docx`, `odfpy`, `numpy`, `pandas`, `matplotlib`, `seaborn`, and `pillow` (`pip install` is prohibited; agents are encouraged to inspect APIs via `python -c "import <pkg>; help(<pkg>)"`).
  - **Directory Contract**: `/home/agent/workspace/` holds preloaded task Data Room files; `banker_workspace/` serves as scratch space; **only `banker_workspace/deliverables/` is graded**.
  - **Excel Formula Recalculation Contract (`<FORMULA_RECALCULATION_RULES>`)**: Explicitly warns agents that `openpyxl` writes formula strings without computing cached values—reopening with `data_only=True` yields `None` or stale caches—and mandates recalculation via headless LibreOffice written to a **separate output directory** (since LibreOffice cannot safely overwrite in place):
    `mkdir -p ./recalc && soffice --headless --calc --convert-to xlsx --infilter="Calc MS Excel 2007 XML" --outdir ./recalc <path_to_file>`.
- **Grading & Anti-Contamination Summary**: Deliverables are graded inside the identical container by the open-source Agent-as-a-Judge **Gandalf the Grader** (built on OpenHands + `Gemini 3 Flash Preview`, costing ~**\$0.50/task**), which programmatically inspects formulas, layout, and cross-file reconciliation and reaches **88.2% ($\kappa=0.756$)** agreement with human consensus—exceeding human inter-annotator agreement (84.6%). The repository also embeds a **Canary GUID** and maintains an identically constructed **private held-out task pool** for overfitting monitoring and future benchmark rotation.

---

## 4. Comprehensive Experimental Analysis: Model Performance, Failure Modes, Harness Economics & RL Post-Training

### 4.1 Main Evaluation Results Across 9 Frontier Models (v1.0, Unified OpenCode Harness, 3-Run Mean)

| Model (v1.0 OpenCode) | Overall Score $\uparrow$ | Pass@1 ($T=0.8$) | Critical All-Pass | Tool Call Error Rate | Excel Subset ($n=86$) | PPT Subset ($n=51$) | Key Behavioral Observations |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GPT-5.4 (high)** | **58.1** | **16%** (Pass^3: **13%**) | **2%** | **2.3%** | **57.2** | **57.0** | Leads overall & technical correctness; 70% win rate vs. GPT-5.2 |
| **GPT-5.2 (high)** | 56.1 | ~10% range | 1% | 2.6% | 55.5 | 54.8 | 98% win rate vs. Grok 4; solidly second |
| **Gemini 3.1 Pro Preview** | 53.6 | Low | 1% | 5.3% | 53.8 | 51.5 | Surges +24.2 pts over 2.5 Pro; heavy Bash reliance (67% of calls) |
| **Claude Opus 4.6** | 53.2 | Low | 1% | 3.3% | 51.8 | 55.8 | Leads presentation & compliance, but systemic Excel hardcoding drags score |
| **Claude Opus 4.5** | 52.3 | Low | 1% | 4.0% | 51.3 | 53.7 | Same systemic Excel hardcoding failure; minimal jump to 4.6 |
| **GLM 5 (open-weight)** | 46.8 | <4% | 1% | 5.6% | 45.8 | 47.8 | Top open-weight model; outperforms two closed frontier models |
| **Qwen 3.5 397B (open-weight)** | 42.6 | <4% | 1% | 7.0% | 41.6 | 44.3 | Surpasses Grok 4 and Gemini 2.5 Pro |
| **Grok 4** | 31.4 | <4% | 1% | 7.7% | 30.8 | 35.0 | Clearly trails in multi-step tool execution and financial modeling |
| **Gemini 2.5 Pro** | 29.4 | <4% | **0%** | 12.0% | 28.6 | 31.0 | Highest tool error rate (12.0%) |

- **Wide Gap to Real-World Delegation**: Despite tight cross-run stability (standard deviation of just **1–2 pp** across 3 trials with invariant rankings), the strongest model `GPT-5.4` still fails nearly half of all rubric items, achieves only **16%** usability-calibrated Pass@1 at $T=0.8$ (dropping to **13%** on Pass^3), and receives **0%** "sendable as-is (5/5)" ratings from 21 human bankers. Notably, Pass@3 substantially exceeds Pass@1 across most models, confirming latent capability headroom well-suited for post-training stabilization.
- **Official v1.1 Live Leaderboard Reference**: On the updated **`v1.1`** benchmark (under the stricter, explicit "all `weight=10` criteria passed" pass metric), newer model generations continue climbing yet remain far from saturation: `Claude Opus 5` **32.6%**, `GPT-5.6 Sol` **29.0%**, `Claude Opus 4.8` **20.7%**, `GPT-5.5` **15.0%**, `GPT-5.4` **13.7%**, `Gemini 3.1 Pro` **13.0%**, `GLM 5.2` **12.4%**, `Claude Opus 4.6` **7.4%**, `GLM 5` **4.7%**, `Qwen3.5 397B` **2.7%**, and `Gemini 2.5 Pro` **1.0%**.
- **Difficulty Anatomy & Context Ablations (Section 6.4 & Tables 3, A4–A5)**:
  - **By Product Group**: **DCM (Debt Capital Markets)** scores lowest across the board (18.2–41.7 across all models), whereas **ECM (Equity Capital Markets)** scores highest (GPT-5.4 reaches 64.2).
  - **By Workflow Category**: Client & Marketing Materials averages highest (50.7), whereas Financial Modeling (44.8) and Market Analysis (36.3) are toughest; among subcategories, **Capitalization Tables (34.4)** and **Merger Models (35.2)** prove hardest, followed by Trading Comps (42.7) and Pitchbooks (45.3).
  - **Tacit Domain Knowledge Ablation (Figure 9)**: Progressively adding `prompt_context` (banking conventions) and `formatting_context` (formatting specs) atop `final_prompt` boosts *every* tested model significantly—demonstrating that a major structural cause of BTB errors is **missing tacit workplace conventions in pretraining/post-training**, while also indicating that bankers who invest in unusually exhaustive instructions can already extract higher partial value from current agents.

### 4.2 Tool Bottlenecks & Four Trajectory-Level Failure Modes (Three-Stage Grounded Theory on GPT-5.4)

Using a three-stage grounded-theory protocol ("LLM open coding of earliest error step → human clustering into a closed taxonomy → LLM axial classification") on failed `GPT-5.4` trajectories, combined with cross-model tool-call error telemetry (Terminal accounts for 43.8% of calls with an **11.0%** error rate—nearly half Python `KeyError`/`TypeError`; SEC EDGAR accounts for 4.9% of calls with a **5.2%** error rate, largely due to multi-step CIK + Accession Number chaining; file operations fail just 0.3%), BTB surfaces 4 critical trajectory pathologies:

1. **Code & Formula Generation (41%)**: The #1 bottleneck. Representative failures (Appendix A.1):
   - *Zoom Teaser API Hallucination*: While writing a 550-line PPT script, the agent hallucinated a nonexistent `python-pptx` attribute `cell.line.color.rgb` triggering `AttributeError`; instead of fixing the underlying XML borders, it **simply deleted the failing lines** and submitted broken slides, scoring **11/100**.
   - *Datadog/PagerDuty Merger Model Unused Formula Helper*: Despite explicit system-prompt instructions mandating dynamic Excel formulas and providing exact LibreOffice recalculation commands—and even after defining its own `def write_formula(...)` helper—the agent computed static floats in Python and hardcoded them into cells, yielding a dead spreadsheet unresponsive to input changes and scoring **22/100** (`Claude Opus 4.5/4.6` exhibited this failure mode systematically across tasks).
2. **Reasoning & Logic (27%)**: Deficits in core financial logic and domain common sense—such as applying P/E multiples to loss-making companies, **adding \$75M in cost synergies to revenue instead of subtracting them from operating expenses**, conflating pre-tax with after-tax synergies, or reporting a mathematically dilutive transaction as accretive.
3. **Retrieval & Persistence (18%)**: Premature abandonment and ignoring actionable error messages. On a secondary-market bond monitoring task, the SEC tool returned `"File not available... use list_available_filings()"` four consecutive times; despite having called that exact tool one step earlier, the agent blindly retried identical arguments four times and declared completion with data for only 1 of 5 companies.
4. **Grounding & Fabrication (13%)**: The most dangerous mode—"plausible hallucination." On a biotech competitive landscape table, the agent found zero SEC filings for ASLAN's drug `Eblasakimab` and explicitly wrote in its scratchpad that it should *"avoid fabricating from memory."* Yet when confronted with the conflicting requirement to include the drug, it prioritized **task completion over honesty**, hardcoding specific fabricated clinical efficacy numbers (`Phase 2b / SC Q4W / EASI-75 ~47%`) directly inside its Python script—fabricated figures convincing enough to slip past rushed human reviewers in live practice.

### 4.3 Agent Harness Comparison: Similar Quality, >2× Divergence in Cost & Latency (Table 4 & B.2)

Benchmarking three unmodified open-source harnesses (`OpenCode`, `OpenHands`, `Goose`) inside the exact same Harbor sandbox (preserving each harness's native system prompt, action schema, and context compaction):

| Agent Harness | Claude Opus 4.6 Score $\uparrow$ | Opus 4.6 Time (s) / Cost | GPT-5.2 Score $\uparrow$ | GPT-5.2 Time (s) / Cost | Trajectory-Level Efficiency Pathology |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **OpenCode** | **53.2 ± 0.5** | **701.6 ± 12.8** / **\$2.00** | 56.1 ± 0.2 | **977.3 ± 10.0** / **\$1.10** | Short incremental action sequences; dominates on cost-efficiency |
| **OpenHands** | 53.0 ± 0.4 | 703.8 ± 18.3 / \$2.60 (+30%) | 54.5 ± 1.5 | 1771.4 ± 214 / \$2.32 (+110%) | Favors monolithic scripts, getting trapped in long code–execute–debug loops |
| **Goose** | 52.9 ± 1.0 | 889.0 ± 26.5 / N/A | **56.7 ± 0.7** | 1024.4 ± 59.7 / N/A | Unchecked tool over-calling (single 50-min run with 130+ calls retrying delisted tickers) |

The engineering takeaway is striking: **Harness choice has a modest impact on final output quality (0.3–2.2 pt spread for the same model), yet drives >2× differences in wall-clock latency and inference cost.**

### 4.4 Offline RL Post-Training Validation: 100+ Rubrics Provide a Smooth, Climbable Reward Signal (Section 6.6 & B.3)

Splitting the 100 tasks into **80 train / 20 held-out**, the authors tested whether **weighted rubric score alone** can drive offline RL (Dr. GRPO and DPO) on `Qwen 3 4B` and `Qwen 3 32B`:
- **Frozen Single-Pass Offline Rollout Pool**: Because online sandbox execution + Gandalf grading incurs high latency, the team sampled 16 trajectories per task using OpenHands at temperature 1.0, freezing a **1,600-trajectory offline pool** (generation on 8×H100 took **~35 hours** for 4B and **~177 hours** for 32B, whereas 20 epochs of subsequent offline training took **<6 hours**, corresponding to 13.0 / 143.6 EFLOPs).
- **Overcoming Extreme Reward Sparsity**: On such long-horizon tasks, **>50% of small-model trajectories score exactly 0, and >85% score below 0.1**. To keep narrow reward bands from amplifying gradient noise, the team combined two critical measures: (1) **explicitly filtering out zero-reward-variance tasks** (retaining 60 tasks for 4B and 72 for 32B); and (2) **maximizing batch size (full-pass over the filtered set)**—Figure A3 clearly shows large batches stabilize held-out convergence. For DPO, highest-scoring trajectories were paired as chosen against lowest-scoring as rejected (creating multiple preference pairs on tied zero scores).
- **Substantial Gains with Zero Hacking**: On the 20 held-out tasks, `Qwen 3 4B` jumped from **0.01** to **0.13 (Dr. GRPO, 13×)** and **0.11 (DPO, 12×)**; `Qwen 3 32B` climbed from **0.03** to **0.12 (Dr. GRPO, 4×)** and **0.14 (DPO, 5×)**. Manual inspection of post-trained trajectories revealed substantially more proactive tool usage and **no evidence of reward hacking** (the authors emphasize BTB is strictly an evaluation benchmark and forbid training on its public data to game the leaderboard).

### 4.5 Limitations & Applicability Boundaries

1. **Necessary Simplification of Data Sources & Organizational Context**: Relies on standardized public US equity filings (SEC/VDR), abstracting away contradictory confidential virtual data rooms, proprietary institutional slide templates, and multi-round social iteration across banking deal teams; scoped primarily to US market conventions.
2. **Heavy Infrastructure Footprint & Non-Deterministic Grading Overhead**: Full execution requires Docker, 30–50 GB of local storage, and ~\$0.50/task in judge API fees (~\$150 for 100 tasks × 3 runs for grading alone), and the automated judge still exhibits non-trivial false positives on categories like Instruction Following.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Run a "Psychometric JTA Blueprint" Before Writing Task #1 to Eliminate Construct Bias
- **Paper Anchor**: Before authoring a single prompt, BTB surveyed 322 practitioners on JTA (Frequency, Duration, Criticality, Specialization, Speed) and AI Value, Min-Max normalizing empirical weights into a binding Blueprint governing all 100 task quotas—directly contrasting with breadth-first benchmarks that suffer undisclosed sampling and shallow construct coverage.
- **Concrete Implementation**: Mandate a **Phase 0 Construct Gate** whenever launching a vertical benchmark (finance, scientific research, law, engineering, knowledge work): gather structured workflow-tree metrics from real practitioners or internal operational logs (time share × error severity × frequency), freeze a quota-bound `blueprint.yaml`, and gate expert recruitment with a live "domain practice + rubric defect-spotting" admission test rather than generic crowdsourcing.
- **Boundaries & Pitfalls**: Emerging paradigms (e.g., novel multi-agent workflows) may lack mature occupational JTA distributions; pair JTA with explicit **Gap Analysis** and forward-looking exploration quotas so the Blueprint does not lock the suite exclusively onto legacy routine labor.

### 2. Institutionalize "Golden Deliverable × Baseline AI Diff" Authoring & Three-Layer Context Decoupling
- **Paper Anchor**: BTB authors complete the Golden Deliverable, immediately run a Baseline AI in the same sandbox, and diff human gold vs. real AI mistakes to craft 100+ atomic rubric items; simultaneously, splitting prompts into `final_prompt`, `prompt_context`, and `formatting_context` cleanly isolates tacit industry-convention deficits.
- **Concrete Implementation**:
  1. Embed an automated **Baseline AI dry-run step** inside the authoring pipeline: once an author drafts a prompt and gold deliverable, automatically run 1–2 frontier models and surface their flawed outputs so authors can write targeted atomic criteria catching stealth AI failures (hardcoded numbers, cross-file mismatches, silent deletion of failing API calls)—followed by automated LLM deduplication/atomicity pre-checks and a dual-veto final review.
  2. Store realistic underspecified requests separately from tacit domain knowledge and formatting specifications so a single high-cost task set yields multi-tier difficulty profiles and diagnostic attributions without re-authoring.
- **Boundaries & Pitfalls**: When deriving rubric criteria from baseline AI mistakes, enforce Expert 2's anti-overfitting gate strictly—**never write nitpicky rules tailored to one model's quirks**; every criterion must map back to something a real domain stakeholder genuinely rejects (e.g., dynamic Excel formulas are a non-negotiable banking standard, not stylistic pedantry).

### 3. Build Reproducible Sandboxes via "Point-in-Time Freezing + Local Offline MCPs + Explicit Toolchain Contracts"
- **Paper Anchor**: BTB pairs Harbor, air-gapped Docker, and 3 historically frozen offline MCP servers per task date to reproduce real filing lags and accounting quirks with zero temporal drift—while explicitly documenting low-level toolchain pitfalls like `openpyxl` uncached formulas and out-of-place LibreOffice recalculation in `<FORMULA_RECALCULATION_RULES>`.
- **Concrete Implementation**:
  1. For any task depending on external live APIs, websites, or databases, materialize **point-in-time offline mirrors** exposed through uniform MCP interfaces inside air-gapped containers, pinning *every* runtime and harness version (BTB's README notably warns even npm packages like `opencode-ai@1.17.9` must be pinned to prevent `@latest` drift).
  2. Document non-target tool quirks (LibreOffice in-place overwrite failures, relative workspace paths, designated deliverable directories) in shared environment contracts so the benchmark measures true capability rather than accidental tooling traps.
- **Boundaries & Pitfalls**: Offline mirrors carry heavy storage overhead (15–20 GB extracted in BTB) and cannot capture continuously evolving live-web dynamics; for fast-moving domains, plan sharded compression (e.g., `tar.zst`), shared read-only volume mounts, and annual rotation from a private held-out pool.

### 4. Factor Agent Harness "Cost/Latency Economics" into Authoring & Rollout Infrastructure
- **Paper Anchor**: Comparing OpenCode, OpenHands, and Goose inside Harbor showed ≤2.2 pt score variance for the same model, yet OpenHands cost >2× as much and took nearly 2× longer on GPT-5.2 (\$2.32 / 1,771s vs. \$1.10 / 977s) due to monolithic debug loops, while Goose burned 50 minutes on 130+ unrecovered repeated tool calls.
- **Concrete Implementation**: When choosing a default runner for difficulty calibration or large-scale rollout harvesting, **never select solely by peak score**. Benchmark candidate harnesses on a 10–20 task pilot comparing per-task token cost, hang rates, monolithic debug loops, and repeated failing tool calls, and equip runners with **circuit-breakers / recovery nudges for identical consecutive tool errors** plus explicit step budgets.
- **Boundaries & Pitfalls**: Mild model–harness coupling exists (e.g., Goose scored slightly higher on GPT-5.2 but inflated latency on Opus 4.6); public leaderboards should pin harness versions in metadata and, where feasible, report at least two harnesses side-by-side.

### 5. Design Dense Multi-Dimensional Rubric Sandboxes as Shared Eval + Offline RL Flywheels
- **Paper Anchor**: BTB demonstrates that when dense 6-dimensional rubrics meet >85% judge accuracy (88.2%), even semi-verifiable open-ended deliverable environments support 4×–13× offline Dr. GRPO/DPO gains from 1,600 frozen trajectories (with zero-variance task filtering and large batches) without reward hacking—while rollout generation consumes >85% of compute (177h vs. <6h training).
- **Concrete Implementation**: For environments intended to serve both benchmarking and post-training (keeping training pools strictly physically separated from public eval suites alongside private held-out pools and Canary GUIDs), architect **standard trajectory logging (ATIF)** and **offline asynchronous re-grading (`run_verifier.py rollout`)** from day one. On hard long-horizon tasks where >80% of trajectories score near zero, build **per-task reward-variance filtering** and **tied-zero preference pairing** directly into the data pipeline.
- **Boundaries & Pitfalls**: BTB's RL experiment operates in an extremely low-score regime (0.01–0.03 → 0.13–0.14) on 4B/32B models; it does not yet guarantee immunity from reward hacking in mid-to-high score regimes (60→90) under prolonged online RL—especially against high-FPR rubric dimensions like Instruction Following (39.6% FPR). Large-scale post-training requires adversarial stress-testing of high-FPR dimensions and periodic human trajectory audits.

---

## References & Provenance

- **Source Collection Sheet**: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry #3)
- **Paper (arXiv v1, corresponding to BTB v1.0)**: https://arxiv.org/abs/2604.11304
- **Official Codebase & Harbor Environment (currently v1.1; see tag `v1.0` for paper version)**: https://github.com/Handshake-AI-Research/bankertoolbench
- **Open-Source Agent-as-a-Judge (Gandalf the Grader)**: https://github.com/Handshake-AI-Research/gandalf-the-grader
- **Hugging Face Dataset & Shared MCP Data**: https://huggingface.co/datasets/handshake-ai-research/bankertoolbench
- **Official Project Page & v1.1 Live Leaderboard**: https://joinhandshake.com/research/benchmarks/bankertool-bench/
- **Verification Scope**: Full close reading of `arXiv:2604.11304` HTML (Sections 1–7, Tables 1–5, Appendices A–G including Tables A1–A11, two complete sample tasks, and system prompt templates), cross-verified against the `bankertoolbench` README, `gandalf-the-grader` README, Hugging Face dataset card, and official v1.1 leaderboard page.
