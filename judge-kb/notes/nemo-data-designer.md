---
title: 'NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation'
short_name: NeMo Data Designer
year: 2026
authors: NVIDIA (Johnny Greco, Nabin Mulepati, Andre Manoel, Eric Tramel, Kirit Thadaka, Mike Knepper, Dhruv Nathawani, Dane Corneil, Yev Meyer, Alex Watson, Maarten Van Segbroeck)
tags:
- Deterministic Verification
- Rubric Design
- Statistical Robustness & Anti-Drift
category: 21-data-synthesis
one_liner: Quality-governance architecture embedding deterministic validators, structured multi-dimensional LLM judges, and post-filter distribution drift audits as first-class DAG columns.
links:
  paper: https://arxiv.org/abs/2609.17699
  code: https://github.com/NVIDIA-NeMo/DataDesigner
  site: https://docs.nvidia.com/nemo/datadesigner/
  dataset: https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA
---

# NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation

**English** | [中文](./nemo-data-designer.zh.md)

> **Executive Summary**: On the surface, NeMo Data Designer (NDD, Apache-2.0; report corresponding to v0.9.0) is a multimodal synthetic data framework supporting roughly **10 trillion tokens** of production throughput. Examined through an evaluation and Judge-engineering lens, however, its deepest contribution is elevating **quality gates (Validators & LLM/VLM Judges)**, **out-of-band interaction forensics (Traces)**, and **post-filter distribution profiling (Profiling & Drift Audit)** into first-class nodes of a declarative column-dependency DAG. NDD codifies a tiered grading principle—"objective contracts go to deterministic validators; semantic criteria go to structured multi-dimensional judges decoupled from the generator"—and ships source-level implementations of static Python/SQL linters (`ruff`/`sqlfluff`), local callables, cross-trust-boundary remote HTTP validators, structured `Score` rubric judge columns (`LLMJudgeColumnConfig`), and `JudgeScoreProfiler` distribution auditing. Across six flagship production pipelines (68% SQL/JSON waterfall rejection, 14% search-agent trajectory retention, 11.4M long-document VQA VLM-judge filtering, 15 pp prompt-sensitivity governance, and Census-grounded red-teaming/long-horizon evaluation personas), the paper uncovers a system-level evaluation law: **verification is selection, and selection inevitably alters distributions**.

## 1. Overview & Core Evaluation Challenges

Synthetic data generation (SDG) now spans LLM pretraining, post-training, multimodal comprehension, and agent trajectory synthesis, yet most production pipelines still interleave "generation" and "verification" inside fragile glue scripts, triggering three recurrent quality failures:

1. **Coupled Grading & Broken Provenance**: Validation rules buried inside monolithic prompts or throwaway post-processing scripts prevent teams from localizing which upstream stage failed, and discard rejected rows needed to audit whether graders are overly strict or leaking errors.
2. **Overusing Same-Model LLM Judges to Mask Objective Errors & Shared Blind Spots**: Delegating mechanically verifiable schema compliance, SQL dialect syntax, or citation formatting to the same generator model introduces shared blind spots and amplifies superficial stylistic bias.
3. **Inspecting Only Final Mean Scores While Ignoring Selection-Induced Drift & Prompt Fragility**: Aggressive rejection sampling boosts average scores among retained rows while silently wiping out high-difficulty items, rare dialects, and minority subgroups; meanwhile, minor wording shifts in evaluation or training templates induced swings of up to **15 percentage points** on early models.

NDD resolves these issues by expressing synthesis, deterministic validation, semantic scoring, and view export inside one **declarative column-dependency DAG (equivalent YAML / `DataDesignerConfigBuilder`)**: upstream `SeedDatasetColumn`, 14 statistical `SamplerColumn` primitives (with conditional parameters and inter-column inequality constraints), and cascaded Bayesian networks (`SDG-PGMs`) establish controllable statistical grounding; a midstream row-group async scheduler with AIMD adaptive admission drives text, code, structured, image, embedding, and MCP tool generation; and downstream Validators and LLM/VLM Judges plug in as explicit graph nodes, paired with dual-inspection `preview()` (auditing accepted and rejected rows together) and `DataDesignerDatasetProfiler` to close the QA loop.

## 2. NDD Tiered Quality-Inspection Architecture: Deterministic Validators, Structured Judges & Profiling Audits

Verified directly against the open-source codebase (`packages/data-designer-config` and `packages/data-designer-engine`) and Sections 2.3–2.7 & 3.3, NDD's evaluation stack comprises four complementary tiers:

```text
  Upstream Candidate Columns (LLMText / LLMCode / LLMStructured / Image / MCP Trace)
                           │
                           ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ Layer 1: Deterministic Validation Column (ValidationColumnConfig,         │
 │          drop=False to preserve diagnostics)                              │
 │  ├─ ValidatorType.CODE:                                                   │
 │  │   • PythonValidator (AST + ruff mapped to 5 Pylint tiers & 0–10 score) │
 │  │   • SQLValidator (sqlfluff per-dialect PRS parse & DECIMAL rules)      │
 │  ├─ ValidatorType.LOCAL_CALLABLE: batch DataFrame assertions / schemas    │
 │  └─ ValidatorType.REMOTE: cross-boundary HTTP service (sandbox/unit tests)│
 └─────────────────────────┬─────────────────────────────────────────────────┘
                           ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ Layer 2: Multi-Dimensional Structured Semantic Judge                      │
 │          (LLMJudgeColumnConfig + list[Score])                             │
 │  • Dedicated logical alias critic (e.g. temperature=0.1; cross-family/VLM)│
 │  • Each Score(name, description, options={tier: anchor}) enforces schema  │
 │  • Supports multi_modal_context (image/page grounding) & optional MCP     │
 │  • Retains {col}__trace & {col}__reasoning_content out-of-band for audit  │
 └─────────────────────────┬─────────────────────────────────────────────────┘
                           ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ Layer 3: Quality Waterfall Filtering & Sidecar Provenance                 │
 │  • Accepted set reshaped via Processors (Chat / BEIR / Eval views)        │
 │  • Rejected set retains fail flags, judge scores & intermediates for      │
 │    preview() and multi-round root-cause attribution                       │
 └─────────────────────────┬─────────────────────────────────────────────────┘
                           ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ Layer 4: Dataset Profiling & Distribution Drift Audit                     │
 │          (DataDesignerDatasetProfiler)                                    │
 │  • JudgeScoreProfiler: score histograms, means & sampled score+reasoning  │
 │  • Pre- vs. post-filter Sampler/Seed coverage comparison to catch         │
 │    hard-case and subgroup attrition induced by rejection sampling         │
 └───────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Precise Boundaries of the Three Deterministic Validator Modes (Source-Verified)

NDD establishes a clear rule: *every objectively decidable format, syntax, schema, or citation contract belongs in front-loaded deterministic validation rather than LLM Judge guesswork.* `ValidationColumnConfig` provides three distinct modes in source code:

1. **Built-In Static Code & Dialect Validators (`ValidatorType.CODE`)**:
   - `PythonValidator` (`engine/validators/python.py`): runs `ast` and `ruff` static analysis on generated code, mapping findings onto five severity tiers (`fatal / error / warning / convention / refactor`) and computing a continuous Pylint-formula score (`fatal` forces 0). **It never executes untrusted generated code**—fast and safe, yet strictly limited to syntax and static style checks rather than functional unit tests.
   - `SQLValidator` (`engine/validators/sql.py`): invokes `sqlfluff.lint` under the target dialect (PostgreSQL, MySQL, SQLite, TSQL, BigQuery, ANSI, etc.) to flag `PRS` syntax errors and dialect pitfalls (e.g., precision-less `DECIMAL(n)` issues), likewise remaining purely static.
2. **Local Callable Validators (`ValidatorType.LOCAL_CALLABLE`)**: accepts `Callable[[pd.DataFrame], pd.DataFrame]` for high-throughput strict JSON Schema validation, YAML/XML/TOML/CSV parsing, regex answer alignment, citation-ID coverage verification, or in-memory SQLite execution checks.
3. **Remote HTTP Validation Services (`ValidatorType.REMOTE`)**: offloads isolated runtimes, heavy database execution, compiled unit tests, or sandboxed verification to external HTTP services across an explicit out-of-process trust boundary (with timeouts, retries, scoped credentials, and network/filesystem isolation).

### 2.2 Structured Rubric Judges (`LLMJudgeColumnConfig`) & Generator Decoupling

When grading demands semantic relevance, faithfulness, visual grounding, or naturalness beyond deterministic code, NDD uses `LLMJudgeColumnConfig` and `Score` objects to collapse free-form commentary into **explicit tiered rubrics**:

- **Atomic Multi-Dimensional Rubric Spec**: Each `Score` requires `name`, `description` (detailed scoring guidelines), and `options: dict[int | str, str]` (explicit definitions for every integer or categorical tier). At runtime, `ModelFacade` enforces structured schema validation with in-conversation correction or restart on malformed outputs (Appendix C.1), and supports attaching `multi_modal_context` so VLM judges inspect raw rendered pages rather than relying solely on OCR text.
- **Primary Case Study—Enterprise Text-to-SQL Five-Critic Waterfall (`enterprise_text_to_sql.py`)**: Following deterministic `sqlfluff` dialect checks (`sql_validity_result`), the official recipe splits semantic QA across five dedicated `LLMJudgeColumnConfig` columns rather than one monolithic prompt:

| Judge Column (`LLMJudgeColumnConfig`) | Target Artifact | Source-Verified Atomic `Score` Dimensions | Engineering Intent |
| :--- | :--- | :--- | :--- |
| `sql_prompt_judge_result` | Natural-language request `sql_prompt` | `naturalness_of_wording`, `specificity_and_clarity`, `absence_of_sql_jargon` | Catch "translationese" or answer-leaking prompts that verbatim recite table/column names |
| `sql_judge_result` | Target query `sql` | `relevance`, `readability`, `scalability`, `standards` | Verify the SQL actually answers the request and conforms to production SQL norms |
| `sql_context_judge_result` | Synthetic schema & samples `sql_context` | Schema realism, distractor table/column plausibility, contextual consistency | Reject incomplete schemas missing key join columns or mismatched with the prompt |
| `sql_data_quality_judge_result` | Dirty-data cleaning logic | `correctness_of_cleaning_logic`, `efficiency_of_cleaning_method` | Specifically audit transformations on messy production values (text dates, currency symbols, nested JSON) |
| `sql_knowledge_judge_result` | Implicit domain reasoning | `correctness_of_knowledge_application`, `clarity_of_inference` | Verify cross-industry business formulas and terminology mappings without logical sleight of hand |

  Downstream expression columns extract numeric sub-scores (`{prefix}_{rubric}_score`) for joint threshold filtering (pruning 300K down to 96.5K, ~68% rejected), allowing every rejected record to be pinpointed to an exact stage: malformed request, broken schema, wrong SQL logic, or flawed dirty-data cleaning.
- **Logical Alias Decoupling & Shared Quota Governance (§2.4 & Appendix B.2 / C.2)**: Dedicated `ModelConfig` aliases separate high-temperature creative `generator` runs from low-temperature (e.g., `temperature=0.1`) `critic` runs; Section 4.7 explicitly recommends **separating judge and generator models whenever feasible to reduce shared blind spots**. When both aliases point to the same underlying endpoint, `AdaptiveRequestAdmissionController` enforces a shared global concurrency cap with per-domain AIMD rate limiting so batch judging and generation cannot trigger mutual HTTP 429 cascades.
- **Judge Score Profiling (`JudgeScoreProfiler`)**: `DataDesignerDatasetProfiler` summarizes column distributions and missingness automatically, while `JudgeScoreProfiler` targets `LLM_JUDGE` columns to extract categorical/numeric score histograms and sample paired scores with rationales (`sample_scores_and_reasoning`). This immediately surfaces miscalibration during `preview()` or full runs—such as scores collapsing onto one top tier or rationales contradicting selected rubric levels.

### 2.3 Trust Boundaries, Evidence Auditability & "Auditable Recipes"

Sections 2.7 and 3.4 elevate evaluation security and reproducibility to architectural primitives:
- **Explicit Exfiltration & Execution Isolation**: External model endpoints, MCP tools, executable code/SQL validators, and third-party plugins all constitute trust boundaries. Executable validators require timeouts, network/filesystem isolation, and allowlist auditing; MCP tool loops require explicit tool allowlists (`allow_tools`), turn ceilings (`max_tool_call_turns`), and timeouts, with `{col}__trace` audited or redacted before training or public release.
- **"Auditable Recipes" Beyond Bit-Exact Reproducibility**: Because cloud models and live tools drift over time, bit-exact replay is frequently unattainable. NDD therefore archives `builder_config.json` (serializing seed IDs, sampler parameters, prompts, logical aliases/versions, inference configs, validator thresholds, judge rubrics, tool specs, and export views) alongside rejected-sample diagnostics, enabling precise attribution of any cross-run evaluation or data drift. In sharded batch jobs (Appendix D.2), each shard independently preserves its reject diagnostics and trace provenance under `artifact_path/dataset_name` so audit chains survive final merging intact.

### 2.4 Statistical Fidelity & Diversity Auditing Benchmark (`Nemotron-Personas-USA` v1.1)

Moving beyond superficial fluency checks, NDD and `SDG-PGMs` establish a multi-axis **population-level distribution fidelity audit** on `Nemotron-Personas-USA` (v1.1: 1M records, 6M persona descriptions, 22 columns, 0.94B tokens):
- **Univariate Non-Gaussian Shape Checks**: Confirms synthetic age reproduces the right-skewed US "population pyramid" driven by historical birth and mortality waves, exposing how pure-LLM prompting collapses into an artificial bell-shaped Gaussian.
- **Second- and Higher-Order Joint Conditional Checks**: Validates against US Census ACS 5-year tables across "marital status × age bracket" lifecycle curves, "education level × age bracket" generational shifts, state/ZCTA (29K zip areas) maps of bachelor's attainment among adults 25+, and a **560+ occupation** hierarchy—where pure-LLM baselines empirically fail across every joint distribution.
- **Semantic Embedding Cluster Diversity**: Embeds and clusters occupational persona texts to prove upstream demographic diversity genuinely propagates into free-text semantic space rather than staying confined to tabular metadata.

## 3. Verification Strategies & Quantitative Empirical Analysis Across Six Production Pipelines

Reorganizing Table 1 and Sections 4.1–4.6 by verification mechanism, rejection funnel, and empirical impact highlights how deterministic checks and semantic judges pair across task regimes:

| Production Scenario | Deterministic Verification | Semantic Judge / Human Audit | Rejection Funnel & Key Metrics | Evaluation & Downstream Findings |
| :--- | :--- | :--- | :--- | :--- |
| **Structured Outputs & Usability**<br>(Nemotron 3 Nano / Ultra & Perplexity) | Format parsers (JSON/YAML/XML/TOML/CSV) + strict schema compliance + programmatic citation-ID accuracy & coverage checks | None (objective contracts strictly avoid LLM judge guessing) | Released 9,949 verified JSON items; directly supplies exact RLVR rewards | Nano: **JSONSchemaBench 80.2% → 86.9%**, **StructEval-Text 64.5% → 72.1%** (TOML/XML remain weakest); Ultra: **StructEval-T 78.6% → 82.1%** |
| **Text-to-SQL & CrowdStrike CQL** | Dialect-specific SQL linter (PostgreSQL/MySQL/SQLite); CQL pre-cleaning, dedup & sensitive-value anonymization | **5-dimensional LLM Critics** jointly scoring SQL semantics/readability/cleaning/domain inference; CQL filters reverse-labeled description quality | SQL 300K → 96.5K (**~68% rejected**) | BIRD: **26.77% → 41.80%** (beating GPT-OSS-120B's 38.25%); CrowdStrike hits **96%** validity & **2.50/5** semantics (beating Sonnet 4.5's 94% / 2.35) |
| **Multi-Hop Search Agent Trajectories** | Tavily MCP tool allowlist, hard turn/timeout limits, terminal-state & answer verification | Full Thought–Action–Observation sidecar traces retained for failure attribution (wrong entity / ignored evidence / budget exhaustion / synthesis error) | 50K seeds → 24K questions → ~7K valid traces (**~14% retention**, mean ~12 tool calls) | Retaining only final answers cannot teach or audit search strategy; full traces make failure modes attributable and powered Nemotron 3 Super |
| **Long-Document VLM Understanding** | Document/page ID binding, alignment of Nemotron Parse OCR text with rendered images, visual content routing | **Independent strong VLM Judge** filtering on 5 axes: correctness, question quality, visual grounding, format compliance & training signal strength | ~11.4M VQA (~45B tokens); 4 complementary streams iteratively patched via eval gaps | **MMLongBench-Doc**: **26.32% → 59.00%** (Nemotron 3 Nano Omni achieves **57.5%**) |
| **Prompt Robustness Pool** | 50 human-anchored prefixes paired with exact output **regular expressions** verifying extraction alignment | LLM judge filters format compliance, regex consistency, instruction-order coherence & linguistic quality | 6-axis variant pool mixed at **25% canonical + 75% variants** | Early checkpoints swung up to **15 pp** under rephrasing; mixing cut variance **~2×** on GPQA, MMLU-Pro, competition math & LiveCodeBench |
| **Nemotron-Personas Eval Population Infrastructure** | Census PGM joint-distribution fidelity audits (non-Gaussian age pyramid, lifecycle marriage rates, state education maps, 560+ occupations) | Regional experts audit localized fields & multi-script editions (e.g., 2 Hindi scripts in India, 4 languages in Belgium) | 10 regions / 15 language editions (~2.4B population); USA 1M records (6M descriptions) | Powers controlled benchmark populations: **APTO** elderly red-team attack success **6% → 0%** (100 prompts); **AMemGym** 100K-persona long-term memory; **ProactBench** 50 personas / 198 dialogs / 624 triggers; **PICon** 7 regions / 50-turn consistency |

## 4. Key Methodological Insights & Evaluation Limitations

Section 6 offers an unusually clear-eyed diagnosis of four structural pathologies in synthetic data and automated evaluation:

1. **Judge Ceilings & Multimodal Error Propagation**: A pipeline can only reject defects encoded in its checks; if a validator misses semantic bugs, rewards superficial prose, or embeds rubric bias, the entire surviving dataset inherits that blind spot. This is **most acute in multimodal settings**: visual grounding resists deterministic checking, VLM judges are imperfectly calibrated measurement instruments, and **upstream OCR errors propagate downstream**, yielding fluent, schema-valid "pseudo-high-quality QA" built atop misread text.
2. **Selection-Induced Distribution Skew**: Even if statistical samplers enforce spotless pre-generation balance, filtering preferentially eliminates hard items, rare edge cases, and low-resource dialects—**"uniform pre-sampling + aggressive post-filtering" never implies a balanced final dataset**. Post-filter audits must evaluate accepted and rejected sets together against the intended coverage plan.
3. **Statistical Fragility of Single-Template Benchmarks**: In the prompt-robustness study, altering only instruction phrasing, tone, placement, and answer formatting (leaving core task semantics unchanged) drove accuracy swings up to **15 pp** on early Nemotron checkpoints—showing that leaderboards scored under a single frozen prompt template contain substantial template-overfitting noise.
4. **Synthetic Ground-Truth Illusion, Privacy Gaps & Decontamination Blind Spots**: Synthetic records are artifacts of specific schemas and independence assumptions (e.g., `Nemotron-Personas-USA` assumes occupation and ZIP code are conditionally independent given education, age, and sex) and must never be mistaken for real-world observations. Passing schema checks does not guarantee downstream validity, and real-corpus conditioning can carry sensitive fields or benchmark items into intermediate columns and traces—mandating separate privacy redaction, benchmark decontamination, and downstream validity testing.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Enforce a Tiered Grading Stack: Static/Execution Determinism First, Structured Independent Judges Second

- **Anchored mechanism**: NDD uses pure programmatic parsing and citation checks for structured outputs and Perplexity tasks; in Text-to-SQL it runs `sqlfluff` first and then five atomic `Score(name, description, options)` low-temperature `critic` judges; its source code cleanly distinguishes non-executing static linters (`PythonValidator` / `SQLValidator`) from out-of-process execution (`RemoteValidator`).
- **Implementation**: Standardize benchmark Judge pipelines around a three-stage funnel: (1) **cheap static deterministic gate** (format parsers, JSON/YAML schemas, regex extraction, static AST/SQL syntax) to catch hard defects at zero model cost; (2) **isolated execution sandbox layer** (remote HTTP/container validators running unit tests or real DB state checks) replacing subjective guesses with ground-truth execution; and (3) **structured multi-dimensional semantic judge** reserved strictly for genuine semantic/visual criteria, using low temperature, unambiguous enumerated rubric tiers, and a **cross-family or stronger judge decoupled from the evaluated/generator model**.
- **Boundaries & pitfalls**: Never mistake static linters like `ruff` or `sqlfluff` for functional correctness—100% syntactically valid SQL can still query the wrong table or drop a `WHERE` predicate. Likewise, in document VQA or OCR-backed evaluations, never feed only OCR text to a judge without passing rendered page images via `multi_modal_context`, lest OCR errors become "ground truth" and penalize models that read the image accurately.

### 2. Mandate Pre- vs. Post-Filter Distribution Drift Audits & Judge Score Profiling in Every QA Release

- **Anchored mechanism**: NDD stresses across §3.3 and §6 that rejection sampling reshapes distributions, ships `DataDesignerDatasetProfiler` and `JudgeScoreProfiler` (automatic score histograms plus paired `sample_scores_and_reasoning`), and requires `preview()` to inspect rejected records alongside accepted ones.
- **Implementation**: Institutionalize two automated audit reports whenever filtering synthesized datasets or calibrating LLM judges: (1) an **Accepted vs. Rejected Coverage Diff Table** slicing rejection rates by domain, difficulty, language/dialect, and task type—triggering immediate manual inspection whenever hard or long-tail strata exhibit elevated attrition to distinguish generator weakness from systematic judge false negatives; and (2) a **Judge Score & Rationale Profile** that blocks release and forces rubric revision if >90% of scores collapse into a single tier or sampled rationales contradict rubric anchor definitions.
- **Boundaries & pitfalls**: `JudgeScoreProfiler` surfaces distributional anomalies (low variance, severe skew) but cannot prove a judge is *accurate*; for high-stakes or open-ended dimensions (especially visual grounding and domain semantics), stratified blind human calibration (agreement / MAE) remains essential to establish validity.

### 3. Measure & Mitigate Benchmark Prompt-Sensitivity Drift via Regex-Paired Multi-Shell Perturbation Suites

- **Anchored mechanism**: NDD's prompt-robustness study exposed **15 pp** accuracy swings on identical problems under wrapper perturbations (prefix, tone, strictness, verbosity, format shell), and cut cross-benchmark variance by **~2×** via a 6-axis regex-aligned variant pool.
- **Implementation**: Move benchmark acceptance and leaderboard reporting beyond single-template point estimates. Following NDD's 6-axis perturbation design, maintain **3–5 semantically equivalent instruction shells paired with deterministic regex/schema extractors** per core benchmark, reporting both **cross-template mean and Prompt-Sensitivity Spread (range / std)**—simultaneously exposing template-overfit models and catching brittle format parsers causing evaluation false negatives.
- **Boundaries & pitfalls**: Regex-paired format shells fit objective extractable answers (multiple-choice, numeric, structured fields); imposing rigid wrappers on long-form open-ended writing can harm reasoning expression, where "format compliance" and "core answer quality" should be graded in separate rubric dimensions rather than zeroing out the entire response.

### 4. Replace Ad-Hoc Toy Personas with Census/Statistically Grounded Populations (`PGM Personas`) for Interactive & Red-Team Evals

- **Anchored mechanism**: `Nemotron-Personas` reproduces joint demographic distributions across age, marital lifecycle, regional education, and 560+ occupations via Census-driven `SDG-PGMs`, powering **APTO** elderly safety red-teaming (attack success 6% → 0%), **AMemGym** 100K-persona memory evals, **ProactBench** proactive triggers, and **PICon** 50-turn persona consistency—eliminating the blind spot of LLMs defaulting to repetitive young English-speaking middle-class personas.
- **Implementation**: When building multi-turn interactive evaluations, safety red-teaming suites, personalization memory tests, or simulated-user harnesses (similar to simulated users in [EnvOpt](./envopt.md)), replace a handful of handwritten stereotypes with a **statistically grounded structured persona pool** explicitly spanning elderly, varied education/regional/occupational, multilingual, and personality strata, reporting stratified pass rates and safety failure rates per subgroup to uncover hidden failures on non-mainstream users.
- **Boundaries & pitfalls**: PGMs reflect only marginal and lower-order conditionals present in source tables (plus conditional-independence approximations); synthetic-population red-teaming cannot substitute for real-world fairness proofs—high-stakes safety and compliance audits must follow broad synthetic screening with domain experts and target-population field testing.

### 5. Codify Sidecar Trace Retention, Exfiltration-Safe Boundaries & Auditable Recipes as the Evaluation Trust Baseline

- **Anchored mechanism**: NDD isolates MCP interaction histories (`{col}__trace`) and reasoning chains out-of-band from final outputs, enforces allowlists/timeouts/isolation across remote validators and tool trust boundaries, and bundles immutable `builder_config.json` specs for cross-run attribution.
- **Implementation**: Bind **raw tool traces, deterministic validator error logs, item-level judge scores and rationales, and frozen judge configs** to a single evaluation run ID inside the harness. Strictly control the judge's visible evidence surface (passing only required inputs, genuine tool receipts, and final deliverables—guarding against hidden chain-of-thought persuasion or prompt injection), and enforce benchmark decontamination plus PII redaction as mandatory pre-release gates.
- **Boundaries & pitfalls**: Full trace and diagnostic archival introduces substantial storage and compliance overhead at multi-million scale; apply tiered redaction and access auditing to traces touching external APIs or private corpora so evaluation logs never become secondary leakage vectors.

## References & Provenance

- **Primary Paper**: [arXiv:2609.17699 — NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation](https://arxiv.org/abs/2609.17699) (NVIDIA, 2026-09, describing v0.9.0)
- **Official Documentation & Open-Source Code**: [NeMo Data Designer Docs](https://docs.nvidia.com/nemo/datadesigner/) · [NVIDIA-NeMo/DataDesigner](https://github.com/NVIDIA-NeMo/DataDesigner) (Apache-2.0) · [NVIDIA-NeMo/SDG-PGMs](https://github.com/NVIDIA-NeMo/SDG-PGMs) (Apache-2.0)
- **Companion Open-Source Dataset**: [nvidia/Nemotron-Personas-USA](https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA) (v1.1, 1M records / 6M persona descriptions, CC BY 4.0)
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2609.17699` (§1–§9, Table 1, Figures 1–10, and Appendices A–D) and inspected source code in `NVIDIA-NeMo/DataDesigner` (`column_configs.py`, `validator_params.py`, `validators/python.py`, `validators/sql.py`, `analysis/dataset_profiler.py`, `analysis/column_profilers/judge_score_profiler.py`, `docs/assets/recipes/code_generation/enterprise_text_to_sql.py`), the `NVIDIA-NeMo/SDG-PGMs` README, and the `nvidia/Nemotron-Personas-USA` dataset card. All API names, validation logic, and experimental figures are strictly anchored to primary sources.
