---
title: 'DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle'
short_name: DAComp-DA
year: 2025
authors: Fangyu Lei, Jinxiang Meng, Yiming Huang, Junjie Zhao, Yitong Zhang, Jianwen Luo, Xin Zou, Ruiyi Yang, Wenbo Shi, Yan Gao, Shizhu He, Zuo Wang, Qian Liu, Yang Wang, Ke Wang, Jun Zhao, Kang Liu (CASIA, UCAS, ByteDance Seed, TikTok, UC San Diego, NUS)
tags:
- Task Design
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 04-data-analysis-benchmark
one_liner: ByteDance Seed's full-lifecycle bilingual data intelligence benchmark uniting enterprise warehouse engineering (DE) and open-ended business analytics (DA).
links:
  paper: https://arxiv.org/abs/2512.04324
  site: https://da-comp.github.io/
  dataset: https://huggingface.co/datasets/DAComp/dacomp-da
  code: https://github.com/ByteDance-Seed/DAComp
---

# DAComp: Benchmarking Data Agents across the Full Data Intelligence Lifecycle

**English** | [中文](./dacomp-da.zh.md)

> **Executive Summary**: **DAComp** (CASIA, ByteDance Seed, TikTok, and collaborators; released December 2025) confronts a twin distortion in existing data agent benchmarks—testing only isolated SQL queries or scripts while sidestepping repository-scale engineering complexity (the Hard axis), or collapsing open-ended business intelligence into a single deterministic number (the Soft axis)—by constructing the first **210-task English–Chinese bilingual benchmark** spanning the **full enterprise data intelligence lifecycle** (shipping a structurally isomorphic Chinese suite `DAComp-zh`). It divides into two complementary tracks: **DAComp-DE (110 tasks: Architecture 30 / Implementation 30 / Evolution 50)** standardizes **73 open-source enterprise SaaS dbt repositories** into pure SQL populated with controllable synthetic data (averaging 23.3 tables / 381.6 columns, with DE-Impl averaging 2,296 SQL LOC across 37 files), faithfully replicating Staging $\to$ Core $\to$ Mart warehouse pipelines; **DAComp-DA (100 tasks)** draws on 100 complex web databases plus DE-derived analytical layers (averaging 3.9 tables / 84.7 columns and 433 reference LOC), employing an "8-choose-2 expert voting" funnel across five open-ended analytical goals where agents iterate via SQL/Python to deliver Markdown insight reports and autonomous visualizations, graded via **"compute anchors first, then author hierarchical multi-path rubrics."** Across the full suite, even the top-performing GPT-5 reaches just **20.00%** strict success on DE-Evol (**43.45** overall DE Score) and **50.84** overall DA Score (**49.49** in Chinese), establishing a durable anti-saturation barrier where isolated code generation is tractable yet end-to-end dependency orchestration and open-ended synthesis remain formidable.

## 1. Research Positioning: The "Hard × Soft" Dual Axes and Full-Lifecycle Map

In Section 1 and Table 1, the authors observe that real enterprise data intelligence couples upstream **Data Engineering (DE: transforming raw heterogeneous tables into analysis-ready marts)** with downstream **Data Analysis (DA: exploring open business questions, modeling, visualizing, and delivering actionable strategic recommendations)**. Existing benchmarks (DS-1000, BIRD, Spider 2.0, DA-Code, [`DSBench-DA`](./dsbench-da.md), DABStep, etc.) routinely omit both axes:
- **Missing Hard Axis (Engineering Realism)**: Repository-scale multi-table DAG pipelines are reduced to a single SQL statement (averaging 23.5–104.6 LOC) or standalone script, bypassing cross-layer dependencies, schema drift, data governance rules, and brownfield repository evolution;
- **Missing Soft Axis (Analytical Open-Endedness)**: Ambiguous strategic business decisions are compressed into a single scalar value or MCQ, leaving planning, multi-path exploration, root-cause diagnosis, and visual storytelling untested.

DAComp unifies both tracks in one lifecycle formalization with isomorphic English and Chinese task suites (`DAComp` and `DAComp-zh`):

```text
+-----------------------------------------------------------------------------------------+
|                DAComp Full Data Intelligence Lifecycle (210 Tasks, EN/ZH)               |
+-----------------------------------------------------------------------------------------+
| [Upstream: DAComp-DE (110 Tasks, Hard Axis)]                                            |
|   (1) DE-Arch (30): Ambiguous business need Q_de + repo C_0 -> Blueprint S (Rubric)     |
|   (2) DE-Impl (30): Strict data_contract.yaml S + empty repo -> Build 3-layer SQL C_*   |
|   (3) DE-Evol (50): Existing production SQL C_0 + change spec S -> Evolve repo to C_*   |
|          |  (DuckDB verification: CS -> CFS -> SR; Staging -> Core -> Mart layers)      |
|          v                                                                              |
| [Downstream: DAComp-DA (100 Tasks, Soft Axis)]                                          |
|   Input:  Analysis-ready SQLite DB D (100 complex web DBs + DE marts) + open query Q_da |
|   Loop:   DA-Agent (BASH/CREATE/EDIT/TERMINATE) or OpenHands (CodeAct, up to 200 turns) |
|   Output: O = <id>.md insight report + autonomous .png charts + <id>-traj.txt trace     |
|   Verify: 4-level multi-path rubric (60%) + 5-baseline text/vision GSB (40%)            |
+-----------------------------------------------------------------------------------------+
```

## 2. Data Asset Construction, Enterprise Synthesis & Multi-Stage Task Pipeline

Built by **8 domain experts** following a four-stage workflow—"compliant open-source seeds $\to$ controllable data synthesis $\to$ strict voting filters $\to$ code-first rubric/contract freezing" (Section 2.3 & Appendix 10)—all base assets strictly adhere to permissive open-source licenses such as Apache-2.0 and MIT.

### 2.1 Enterprise DE Warehouse Synthesis & Ambiguity-Free Spec Construction

To mirror production data warehouses with zero proprietary PII leakage, the team starts from **73 open-source enterprise SaaS dbt transformation projects**:
1. **Pure SQL Standardization & Expert Audit**: All dbt macros and materialization directives are expanded and model DAG dependencies frozen; senior data engineers manually audit join semantics, analytical grain, window definitions, slowly changing dimensions (SCD), and test assumptions to establish zero-error pure-SQL reference repositories.
2. **Four-Pillar Relationally Consistent Data Synthesis Engine (Appendix 10.1)**: Using Python (`pandas`, `numpy`, `faker`, and custom generators), the engine scales up synthetic test databases from minimal business contracts under four strict invariants:
   - **Schema Fidelity**: Enforces primary/foreign key referential integrity, uniqueness, non-nullability, and domain constraints;
   - **Distributions & Conditional Dependencies**: Fits marginal distributions and explicitly models cross-column conditional mappings (e.g., `country => currency / timezone`);
   - **Temporal Consistency**: Injects seasonality, trends, and holiday effects while keeping fact and dimension tables aligned;
   - **Controllable Dirty Data & Stressors**: Deliberately injects authentic engineering failure traps—such as **multiple `is_most_recent = true` rows sharing the same `account_id`**, multi-currency conflicts, timezone mismatches, and statistical outliers—while systematically covering four Staging-layer data cleaning categories (validity constraints, logical consistency, completeness & uniqueness, and statistical anomaly detection).
3. **Dual-Convergence Spec Construction to Eliminate Ambiguity (Appendix 11.2)**:
   - **DE-Impl (Node-First Contract Convergence)**: Reverse-engineers the reference SQL warehouse into a single enterprise **`data_contract.yaml`** (averaging **30,883 tokens**), specifying per-node schemas, PK/grain, time windows, null handling, SCD behavior, and idempotency. Multiple agents run trial implementations against the frozen contract; whenever valid interpretations diverge, the contract is tightened until implementations converge.
   - **DE-Evol (Delta-First Change Convergence)**: Practicing data engineers author realistic natural-language evolution requests (metric redefinitions, window changes, schema drift, governance hardening) and map them to minimal verifiable deltas explicitly specifying impact boundaries and pre-/post-change anchors.
   - **DE-Arch (5-Choose-1 Blueprint Selection)**: Grounded in DE-Impl/Evol analytical layers, DA annotators draft 5 high-level business requests per project and data engineers select 1 challenging yet feasible goal—deliberately withholding low-level formulas to test architectural planning under underspecification.

### 2.2 DAComp-DA Sources, 8-Choose-2 Voting Funnel & Five Analytical Goal Types

For the downstream open-ended analytics track (`DAComp-DA`), the team curated **100 standalone SQLite databases** (drawn from complex web databases plus DE-derived semantic marts), averaging **3.9 tables and 84.7 columns** with reference analytical code averaging **433 LOC** (far exceeding single-script SQL benchmarks). Curation enforces a two-tier quality funnel:
- **8-Choose-2 Expert Voting Filter**: For each analysis-ready database, annotators draft **8 candidate** open business questions, which **5 annotators** independently score on "business realism" and "reasoning difficulty," retaining only the top **2** (yielding 100 finalized tasks spanning bank credit-limit and interest-rate pricing, retail category trends and inventory optimization, diamond carat pricing drivers, high-performer employee profiling, high-risk student mental-health screening, and more).
- **Five-Level Analytical Goal Taxonomy (Table 14)**: Spans the full hierarchy of analyst reasoning—**Descriptive** (what happened), **Diagnostic** (why it happened), **Strategic** (what to do next), **Pattern Recognition** (hidden associations), and **Profiling** (segment characterization).

### 2.3 "Calculate Anchors First, Then Author Four-Level Multi-Path Rubrics" for Open-Ended Ground Truth

The central builder challenge in open-ended analytics is resolving legitimate methodological pluralism without either falsely rejecting valid alternatives or slipping into permissive subjective grading. DAComp-DA codifies a reusable ground-truth protocol in Appendices 10.3 and 11.1:
1. **Four-Level Hierarchical Tree**: Each DA task decomposes into an average of **3.1 Requirements $\to$ 5.7 Standards $\to$ 12.7 Paths $\to$ 22.4 leaf scoring items** (weighted **Accuracy 66% / Insightfulness 20% / Completeness 14%**), independently annotated by at least **3 experts** followed by consensus reconciliation.
2. **Three Authoring Iron Laws**: (1) **Calculate first, then author**—annotators must execute full reference code first and embed pre-computed exact Anchor Values (e.g., `West-Consumer avg ≈ 29.72%`) directly inside the rubric; (2) **ban vague qualifiers** ("roughly," "good," "fairly thorough"); and (3) **never turn partial work into a separate Path**—distinct Paths must represent genuinely distinct, complete methodologies (e.g., chi-square significance testing vs. descriptive share comparison), never "all regions vs. subset of regions."
3. **Five-Model Trial Probing Against False Negatives**: Prior to freezing any rubric, the team inspects actual outputs from **5 heterogeneous LLMs** to check whether enumerated Paths cover all legitimate emergent approaches; for genuinely inexhaustible open tasks, Accuracy follows a three-tier escalation: **Numeric Anchors (Tier-1) $\to$ Pseudo-Code Step Anchors (Tier-2) $\to$ Methodology Principles (Tier-3)**.

Table 11 of the paper (**2015–2017 Regional Penetration & Profitability Analysis across Four Regions and Three Customer Segments**) concretely illustrates this four-level tree in practice:

| Requirement Level | Standard Level | Mutually Exclusive Method Paths | Example Leaf Scoring Items & Pre-Computed Numeric Anchors | Points |
| :--- | :--- | :--- | :--- | :---: |
| **Req.1 Penetration & Profitability** (cap 8 pts) | Std 1.1 Penetration analysis | `1.1.A` (sales-based) vs. `1.1.B` (order-count-based) | Completeness (1) + **Anchor `West-Consumer avg ≈ 29.72%`** (2) + $\ge$3 positioning insights (1) | 4 |
| **Req.1 Penetration & Profitability** | Std 1.2 Profitability analysis | `1.2.A` (basic margin) vs. `1.2.B` (risk-adjusted margin) | Completeness (1) + **Anchors `Central-Corporate ≈ 20.22%` / `Central-Home Office adj ≈ 16.37`** (1–2) + insights (1) | 3–4 |
| **Req.2 Regional Comparison** (cap 3 pts) | Std 2.1 Multi-dimensional weighted eval | `2.1.A` (weighted composite score) | Weight definition & calculation (1) + consistent ranking (1) + strategic role assignment (1) | 3 |
| **Req.3 Optimal Segment ID** (cap 2 pts) | Std 3.1 Optimal identification | `3.1.A` (composite ranking) | Identify TOP3 region-segment pairs (1) + strategic value rationale (1) | 2 |
| **Req.4 Expansion Strategy** (cap 2 pts) | Std 4.1 Actionable plan | `4.1.A` (implementation plan) | Must cover prioritization, KPI-linked actions, strategic rationale/risks, and rollout schedule | 2 |

Likewise, for Staging-layer data cleaning tasks (Appendix 8.2), the team systematizes enterprise governance into four mandatory test families: (1) **Validity constraints** (email/phone standardization); (2) **Logical consistency constraints** (contract end date after start date); (3) **Completeness & uniqueness** (non-null foreign keys, unique transaction IDs); and (4) **Anomaly detection** (flagging statistical outliers such as implausible ages). Mapping governance checklists directly into both synthetic stressors and rubric anchors gives both DE and DA high authentic fault density.

### 2.4 Core Dataset Statistics Overview (Verified Against Table 2)

| Track / Metric | DE-Arch | DE-Impl | DE-Evol | DAComp-DA |
| :--- | :---: | :---: | :---: | :---: |
| Total tasks (EN / ZH isomorphic) | **30** | **30** | **50** | **100** |
| Mean prompt tokens | 166 | **30,883** (incl. YAML contract) | 6,508 | **90** (concise & open-ended) |
| Mean database scale (tables / cols) | Inherits DE DB | **23.3 tables / 381.6 cols** | Inherits DE DB | **3.9 tables / 84.7 cols** |
| Reference code scale (mean LOC) | — (blueprint doc) | **2,296 LOC** (37.0 files) | **949.6 LOC** (11.7 files) | **433 LOC** |
| Structural complexity signature | Mean 18.5 rubric items | 16.0 Stg / 11.8 Core / 8.8 Mart | 3.76 new + 7.90 modified tables | 3.1 Req / 5.7 Std / 12.7 Path / 22.4 Item |

## 3. Sandbox Runtime, Experimental Results & Difficulty Barriers

### 3.1 Dual Sandbox Execution Frameworks (Appendix 7)

DAComp open-sources isolated sandbox runtimes alongside two baseline agent harnesses (both enforcing a **120-second** per-step timeout and automatic circuit-breaking after **3 consecutive identical actions**):
- **OpenHands (CodeAct-Agent)**: Supports up to **200 interaction turns** (`BASH` + `IPYTHON` + `TERMINATE`), extended on massive DE-Impl repositories into a **multi-agent pipeline scheduled in SQL DAG topological order** (50-step budget per SQL node agent + 100-step budget for an independent verification agent);
- **DA-Agent / DE-Agent (Custom ReAct Baselines)**: Minimalist 4-action filesystem/code loop (`BASH`, `CREATE_FILE`, `EDIT_FILE`, `TERMINATE`) requiring DA agents to export a final Markdown report linking saved PNG charts.

### 3.2 Main Experimental Leaderboard (Verified Against Tables 3, 5, and 6)

| Model | DE-Arch (EN) | DE-Impl CS / CFS | DE-Evol CFS / SR@8 | **DE Score (EN/ZH)** | DA-Agent **EN DA Score** (Acc / Depth / Vis) | DA-Agent **ZH DA Score** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-5** | **63.93** | **61.98 / 30.79** | **38.75 / 20.00%** | **43.45 / 42.88** | **50.84** (43.81 / 76.80 / 27.44) | **49.49** |
| **Kimi-K2** | — | — | — | — | **41.89** (33.56 / 63.75 / 14.40) | 31.22 |
| **Gemini-2.5-Pro** | 51.96 | 55.32 / 27.66 | 23.97 / 8.00% | 32.88 / 32.55 | 34.70 (30.30 / 35.75 / 13.40) | 33.75 |
| **DeepSeek-V3.1** | 52.66 | 50.04 / 22.33 | 24.11 / 10.00% | 31.41 / 31.87 | 34.33 (32.97 / 35.00 / 11.45) | 27.75 |
| **o3** | 48.32 | 35.55 / 15.07 | 24.42 / 6.00% | 28.39 / 28.20 | 28.20 (29.54 / 23.81 / 7.32) | 28.70 |
| **Qwen3-Coder** | 51.43 | 54.21 / 23.64 | 27.12 / 12.00% | 32.80 / 32.36 | 25.13 (20.05 / 13.42 / 5.15) | 22.64 |
| **Doubao-Seed-1.6** | — | — | — | — | 20.74 (18.45 / 9.01 / 6.80) | 17.83 |
| **Qwen3-235B-A22B** | 50.73 | 20.15 / 2.43 | 12.43 / 2.00% | 20.15 / 20.35 | 13.25 (13.11 / 1.56 / 1.87) | 12.74 |
| **Qwen3-8B** | 45.12 | 15.33 / 1.31 | 15.89 / 2.00% | 19.89 / 19.84 | 4.47 (4.12 / 0.00 / 0.15) | 6.33 |

> **Key Builder Insights**:
> 1. **Strong Orthogonality Between Engineering and Analytical Capabilities**: Code-specialized `Qwen3-Coder` matches `Gemini-2.5-Pro` on DE (32.80 vs. 32.88) yet falls to **25.13** on DA (Analytical Depth 13.42, Visualization 5.15); reasoning specialist `o3` exhibits classic **"calculator behavior"** on DA—producing respectable numeric computations while struggling to synthesize structured insights or compelling visuals;
> 2. **Three Core Anti-Saturation Mechanisms**: (1) DE suffers cascading collapse past **50 DAG nodes** and across Staging $\to$ Core $\to$ Mart layers—GPT-5 drops by half from isolated node CS **61.98** to cascading CFS **30.79**, with dependency error rates exceeding **65%** across all models; (2) in DE-Evol, **medium-scope edits** (intricate business-logic rewrites) prove harder than massive boilerplate updates, and GPT-5 omits more required SQL files in brownfield DE-Evol (11.69%) than in greenfield DE-Impl (5.18%); (3) DA accuracy plunges from Descriptive to Diagnostic and Strategic questions, with **Execution (59.05%) + Planning (20.65%) + Interpretation (20.30%)** jointly accounting for the total performance gap (e.g., Table 20 omitting an unstructured job-description column and losing 23% of valid records; Table 21 computing a simple average instead of weighted unit price; Table 22 accurately tabulating suicidal-ideation rates yet omitting high-risk profiling and clinical safety disclaimers).

## 4. Limitations & Boundary Assessment

1. **Four Stages Are Still Evaluated Independently Rather Than as One End-to-End Agent Loop**: Appendix 11.4 acknowledges that DE-Arch, DE-Impl, DE-Evol, and DA are currently run as modular standalone benchmarks; chaining a single agent across "blueprint $\to$ warehouse build $\to$ schema evolution $\to$ downstream business report" would introduce severe context growth and cross-stage error compounding.
2. **Compact Per-Track Task Counts and Minor Prose-vs-Table Accounting Gaps**: Individual tracks span 30–100 tasks due to the high cost of enterprise YAML contracts and triple-audited rubrics. In addition, some narrative figures in Section 2.4 (e.g., 4,612 LOC / 43 files / 412 columns) and a Section 3.2 reference to a 50-task validation-subset high score (`56.14%` vs. full 100-task `50.84%`) slightly diverge from the canonical summary tables—practitioners should treat Tables 2, 3, 5, and 6 and the open-source repository as authoritative.
3. **Pronounced Bilingual GSB Gaps**: Several strong models suffer sharp drops on the Chinese DA suite across Readability, Analytical Depth, and Visualization (e.g., Kimi-K2: EN `41.89` $\to$ ZH `31.22`; DeepSeek-V3.1: EN `34.33` $\to$ ZH `27.75`), highlighting how Chinese reference-report strength and CJK chart font rendering (note the repository bundles `SimHei.ttf`) amplify cross-lingual divergence.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Pair Permissive Enterprise Open-Source Schemas with Controllable Synthetic Stressors to Resolve the Privacy–Realism Paradox

- **Paper / First-Hand Anchor**: Rather than assembling toy single-table prompts, DAComp-DE standardizes **73 Apache-2.0/MIT enterprise SaaS dbt projects** into pure SQL and writes a Python data synthesizer enforcing PK/FK invariants, conditional column dependencies, temporal seasonality, and deliberate dirty-data stressors (e.g., duplicate `is_most_recent = true` rows, currency/timezone clashes).
- **Actionable Practice**: For enterprise warehouse, BI, ERP, or financial compliance benchmarks, adopt the **"real open-source schema/logic skeleton + rule-driven relationally consistent synthetic data"** paradigm: package recurring production failure modes as **parameterized stressor plugins** (duplicate keys, late-arriving facts, timezone drift, null spikes, FX rate gaps), achieving 100% PII compliance while controlling table scale and ensuring every cleaning and aggregation branch is actually exercised.
- **Boundaries & Pitfalls**: Synthetic data's main trap is overly smooth uniform distributions that leave no real story for exploratory analysis; for open-ended DA synthesis, explicitly plant **diagnosable structural causal signals and anomalous sub-populations** (e.g., a specific region-category margin collapse) rather than pure random noise.

### 2. Institutionalize "8-Choose-2 Voting + Code-First Anchor Rubrics + 5-Model Coverage Probing" for Open-Ended Synthesis

- **Paper / First-Hand Anchor**: To produce auditable ground truth for open business tasks, DAComp-DA executes a tight four-step builder loop: draft 8 prompts per DB and let 5 experts vote to retain 2 $\to$ have 3 experts execute reference code to compute exact Anchor Values before writing four-level multi-path rubrics $\to$ run 5 heterogeneous LLMs to uncover valid unlisted paths.
- **Actionable Practice**: Standardize **"Code-First Grounding + Multi-Model Path Discovery"** in open-ended AutoBench Builder pipelines:
  1. Require annotators or synthesis agents to execute an analytical notebook inside a sandbox and freeze all intermediate quantitative anchors before drafting a single rubric line;
  2. Roll out 4–5 diverse models (reasoning, coding, generalist) on small exploratory batches to cluster valid alternative methodologies, merging equivalent paths while rejecting half-finished partial paths, and assigning truly open aspects to tiered "pseudo-code steps + methodology principles" ground-truth cards.
- **Boundaries & Pitfalls**: Multi-path rubrics easily degenerate into leniency if partial work is mistakenly granted its own path; enforce a hard review checklist verifying that every Path is methodologically distinct and complete, preventing shortcuts from earning dedicated scoring lanes.

### 3. Eliminate Specification Ambiguity Pre-Release via Node-First / Delta-First Multi-Agent Convergence Probing

- **Paper / First-Hand Anchor**: To reconcile enterprise realism with deterministic verification (Appendix 11.2), DAComp-DE freezes per-node contracts (`data_contract.yaml`) for DE-Impl and runs trial agents against them—**tightening the spec whenever agents diverge across valid interpretations**—while structuring DE-Evol around explicit verifiable deltas with pre-/post-change anchors.
- **Actionable Practice**: Embed **"Multi-Frontier Consistency Probing (Ambiguity Probe)"** as an automated pre-ingestion QC gate for complex long-instruction or repository-scale benchmarks: ask 2–3 frontier models to implement the draft spec independently; whenever strong models stably diverge on edge definitions (null-to-zero vs. drop, timezone truncation, inclusive vs. exclusive date bounds, refund handling in GMV), flag the item as **underspecified** and tighten the contract before freezing instead of shipping false-negative landmines.
- **Boundaries & Pitfalls**: Tightening specs must never turn a business problem into line-by-line SQL pseudocode translation (which destroys architectural reasoning); lock down only **externally observable business semantics and output schema invariants**, preserving internal implementation freedom.

### 4. Construct Non-Monotonic, Cross-Layer, Cross-Axis Task Portfolios for Durable Anti-Saturation

- **Paper / First-Hand Anchor**: DAComp proves that merely lengthening single SQL queries is quickly solved by coding models, whereas combining **cross-layer DAG orchestration (CS 61.98 $\to$ CFS 30.79), brownfield impact localization (higher DE-Evol omission than DE-Impl), medium-scale complex rewrites, and open-ended narrative/visual delivery** caps even GPT-5 at 43.45 (DE) and 50.84 (DA), clearly separating `o3` (calculator profile) from `Qwen3-Coder` (strong engineering, weak analysis).
- **Actionable Practice**: Design next-generation data/coding agent benchmarks across four balanced quadrants: (1) **Greenfield builds vs. Brownfield evolution**; (2) **Deterministic contract engineering (Hard) vs. Underspecified open planning & reporting (Soft)**; (3) explicit **structured + unstructured field coupling** (as in Table 20 requiring joint querying of structured columns and free-text descriptions) plus **autonomous chart generation** (pre-installing CJK/Latin fonts like `SimHei.ttf` inside containers) to stress-test planning, execution, interpretation, and presentation end to end.
- **Boundaries & Pitfalls**: Brownfield tasks and 30k-token contracts (`data_contract.yaml`) heavily strain context and turn budgets; builders must ship clear workspace navigation conventions, explicit container memory/timeout specifications (e.g., 16 GB RAM for DuckDB `CS` verification), and symmetric bilingual localization checks.

### 5. Co-Lock Bilingual Sandbox Font/Environment Contracts and Matched Reference Pools for Isomorphic Multilingual Benchmarks

- **Paper / First-Hand Anchor**: DAComp releases an isomorphic 210-task Chinese mirror **`DAComp-zh`** and explicitly bundles `SimHei.ttf` inside `methods/da-agent/da_agent/envs/` to prevent garbled Matplotlib CJK glyphs; even so, strong models drop markedly on Chinese DA (`Kimi-K2`: 41.89 $\to$ 31.22; `DeepSeek-V3.1`: 34.33 $\to$ 27.75), exposing real cross-lingual toolchain and reporting gaps.
- **Actionable Practice**: Building a bilingual analytics or office agent benchmark requires far more than machine-translating prompts—lock down three pillars simultaneously: (1) pre-install standard English and CJK sans-serif fonts inside containers and advertise font names in environment docs so missing system fonts never masquerade as model visualization flaws; (2) localize database domain terms, metric definitions, and rubric anchors end to end; and (3) if using relative baseline pools (GSB), generate and audit each language's reference pool using matched-tier models in that native language so cross-lingual difficulty scales remain calibrated.
- **Boundaries & Pitfalls**: Mixing non-ASCII identifiers directly into SQL table/column names invites engine-specific quoting and casing failures; keep physical table/column names normalized ASCII while supplying bilingual business annotations in the schema dictionary.

## References & Provenance

- **Source Collection Entry**: [`Material-Collection/04-data-analysis-benchmark.md`](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 2)
- **Paper & Official Site**: [arXiv:2512.04324](https://arxiv.org/abs/2512.04324) · [Project Site](https://da-comp.github.io/)
- **Open-Source Code & Dataset**: [GitHub: `ByteDance-Seed/DAComp`](https://github.com/ByteDance-Seed/DAComp) · [Hugging Face: `DAComp/dacomp-da`](https://huggingface.co/datasets/DAComp/dacomp-da)
- **Related Notes in This KB**: [`DSBench-DA`](./dsbench-da.md) · [`DataSciBench`](./datascibench.md) · [`WideSearch`](./widesearch.md)
- **Verification Scope (Full First-Hand Audit)**: Full close reading of arXiv HTML `2512.04324` (main text plus Appendices 6–11 covering construction protocols, data synthesis details, rubric examples, and failure cases), project site, Hugging Face `DAComp/dacomp-da` dataset metadata, and GitHub repository sources (`README.md`, `dacomp-da/tasks/dacomp-da.jsonl`, `dacomp-de/evaluation_suite/README.md`, and `methods/da-agent`). All reported statistics and architectural details match first-hand sources.
