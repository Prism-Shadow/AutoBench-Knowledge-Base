---
title: 'NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation'
short_name: NeMo Data Designer
year: 2026
authors: NVIDIA (Johnny Greco, Nabin Mulepati, Andre Manoel, Eric Tramel, Kirit Thadaka, Mike Knepper, Dhruv Nathawani, Dane Corneil, Yev Meyer, Alex Watson, Maarten Van Segbroeck)
tags:
- Automated Synthesis Loops
- Task Design
- Behavioral Probing & Filtering
category: 21-data-synthesis
one_liner: Declarative column-dependency DAG framework for multimodal synthetic data combining statistical sampling, PGM demographic grounding, and pluggable pipelines.
links:
  paper: https://arxiv.org/abs/2609.17699
  code: https://github.com/NVIDIA-NeMo/DataDesigner
  site: https://docs.nvidia.com/nemo/datadesigner/
  dataset: https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA
---

# NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation

**English** | [中文](./nemo-data-designer.zh.md)

> **Executive Summary**: NeMo Data Designer (NDD, Apache-2.0; technical report based on v0.9.0) is NVIDIA's open-source general-purpose multimodal synthetic data generation (SDG) framework, already powering roughly **10 trillion tokens** of synthetic data across Nemotron model development and enterprise production. NDD's core engineering philosophy refactors ad-hoc glue scripts into **inspectable, reusable declarative column-dependency DAGs orchestrated by both humans and coding agents**: leading with *Statistical Grounding*, it injects topics, difficulty tiers, dialects, dirty-data patterns, and demographic personas (including the companion `SDG-PGMs` cascaded Bayesian networks and the 1M-record `Nemotron-Personas-USA`) as first-class sampled conditioning columns; decouples "data-synthesis specifications" from "model hosting / distributed deployment" via an iterative `preview() → inspect & diagnose → revise recipe → create()` loop paired with row-group bounded async scheduling and AIMD adaptive admission control; and delivers substantial downstream gains across six major workloads—structured outputs, Text-to-SQL/CQL, MCP search-agent trajectories, 11.4M long-document VQA examples, prompt robustness, and global multilingual personas.

## 1. Motivation & Design Philosophy: From "Glue Scripts" to Declarative Statistical Grounding

Amid pretraining data exhaustion, expanding post-training instruction and reasoning trajectories, and rapid multimodal and agentic capability growth, synthetic data has shifted from an auxiliary augmentation to core infrastructure across the LLM lifecycle. Reviewing frontier empirical findings, the paper argues that the ceiling of synthetic data is determined not by raw token volume, but by three engineering pillars long held together by brittle one-off glue scripts:

1. **Deliberate Composition & Diversity**: Merely prompting an LLM to "be as diverse as possible" causes it to collapse onto narrow high-frequency templates (e.g., bell-curved normal age distributions and homogeneous scenarios); explicit distribution controls are required to cover long-tail regimes and hard edge cases.
2. **Verification & Provenance**: Raw generations must pass programmable verification and semantic judging while retaining intermediate fields, reasoning/tool traces, and rejected-sample diagnostics; otherwise teams cannot systematically isolate and fix pipeline defects.
3. **Real-World Grounding**: Repeatedly self-generating inside closed loops detached from real documents, authentic schemas, or empirical demographic statistics rapidly induces distribution drift and Model Collapse.

Accordingly, NDD abstracts synthetic data engineering into four first-class design principles: **declarative auditable configuration (equivalent YAML and `DataDesignerConfigBuilder` Python APIs)**, **Statistical Grounding**, a **built-in preview-and-revise iteration loop (`preview()` → `create()`)**, and **pluggable multimodal extensibility**—built simultaneously for human data engineers and coding agents (the official repository even ships a `data-designer` Skill compatible with Claude Code and Codex).

## 2. System Architecture: DAG Column Compiler, Async Execution Engine & Trust Boundaries

Architecturally, NDD strictly separates **declarative dataset specifications**, the **asynchronous scheduling runtime**, and **untrusted external service boundaries** (model endpoints, MCP tools, remote validators, third-party plugins). This ensures the exact same configuration can execute fast local `preview()` runs and scale seamlessly to enterprise gateways or multi-shard Slurm clusters:

```text
  Declarative Spec (YAML / DataDesignerConfigBuilder) + Plugin Registry (entry points)
   ├─ SeedDatasetColumn / SamplerColumn (14 sampler types + inter-column constraints) / PGMGenerator
   ├─ LLMText / LLMCode / LLMStructured / Image / Embedding / Expression / Custom
   └─ ValidationColumn (Code/LocalCallable/Remote) + LLMJudgeColumn + Processors
                                   │
                                   ▼  Compile-time static validation & topological resolution
                   ┌───────────────────────────────────┐
                   │   DAG Compiler (Jinja2 Deps)      │ ──► Statically rejects cycles /
                   │ Resolves {{col}} & multimodal refs│     health-checks only referenced aliases
                   └───────────────┬───────────────────┘
                                   ▼
   ┌─────────────────────────────────────────────────────────────────────────┐
   │  Async Runtime (Row-Group bounded memory + out-of-order Parquet resume) │
   │  • Cell-level readiness: parallel branches advance without blocking     │
   │  • Vectorized columns (Sampler/Seed/Custom) run per row-group; model    │
   │    columns schedule per row at fine granularity                         │
   │  • Fair scheduling queues (isolated by provider/model/request_domain)   │
   └───────────────┬─────────────────────────────────────────┬───────────────┘
                   │ Logical alias binding                   │ Cross-trust-boundary calls
                   │ (ModelRegistry / Facade)                │
                   ▼                                         ▼
   ┌─────────────────────────────────┐       ┌─────────────────────────────────┐
   │ AdaptiveRequestAdmission (AIMD) │       │ External Services & Isolation   │
   │ • Shared hard cap per base model│       │ • Hosted / vLLM / Enterprise    │
   │ • HTTP 429 multiplicative drop  │       │ • MCP Tools (allowlist/turns/TO)│
   │   + Retry-After cooldown        │       │ • Remote HTTP Validators        │
   │ • Transient retries re-admitted │       │                                 │
   └───────────────┬─────────────────┘       └─────────────────────────────────┘
                   ▼
   Materialized Artifacts: Primary Parquet + Processor Views + {col}__trace + Reject Diagnostics + builder_config.json
```

### 2.1 Columns as Pipeline Primitives & Implicit Jinja2 Dependency Graphs

NDD decomposes end-to-end data synthesis and transformation into independently named **Columns**, spanning five core built-in column families:

| Column Family | Representative Config Classes (Source-Verified) | Role & Execution Granularity |
| :--- | :--- | :--- |
| **Input & Statistical Grounding Layer** | `SeedDatasetColumnConfig`, `SamplerColumnConfig`, `PGMGeneratorPluginConfig` | Ingests seed corpora (documents/schemas/code/media URLs) or batch-samples control variables under explicit probability distributions, conditional parameters, and inter-column inequalities (vectorized per row-group) |
| **Multimodal & Model Generation Layer** | `LLMTextColumnConfig`, `LLMCodeColumnConfig`, `LLMStructuredColumnConfig`, `ImageColumnConfig`, `EmbeddingColumnConfig` | Binds logical `model_alias` to generate text, code, Pydantic/JSON Schema structured outputs, text-to-image outputs, and embeddings; supports `multi_modal_context` (`ImageContext`, audio/video) and `tool_alias` (MCP tool loops) |
| **Deterministic Derivation & Custom Layer** | `ExpressionColumnConfig`, `CustomColumnConfig` | Zero-LLM-cost Jinja2 derived expressions or vectorized custom Python logic, stripping parsing, string assembly, and bookkeeping out of LLM prompts |
| **Quality Gates & Sidecar Layer** | `ValidationColumnConfig`, `LLMJudgeColumnConfig`, sidecars `{col}__trace` / `{col}__reasoning_content` | Attaches deterministic validators and multi-dimensional rubric judges; persists full tool interaction history (`TraceType.ALL_MESSAGES / LAST_MESSAGE`) and reasoning chains out-of-band without polluting primary fields |
| **Post-Processing & Export Views Layer** | `DropColumnsProcessorConfig`, `SchemaTransformProcessorConfig`, plugin exporters | Reshapes batch or terminal views (e.g., Chat messages, BEIR retrieval corpora), decoupling raw intermediate columns from export views; supports `results.push_to_hub()` bundling `builder_config.json` for one-click reproducible publishing |

All inter-column dependencies are inferred automatically from explicit configs, `multi_modal_context`, and Jinja2 placeholders in prompts (e.g., `{{ schema }}`, `{{ persona.age }}`), rejecting cycles at compile time. A single-row conditional skip halts only its downstream dependent subgraph without blocking independent branches in the same row.

### 2.2 Model Alias Decoupling, AIMD Adaptive Admission, Multimodal Dependencies & Sharding Planning

- **Provider vs. Alias Separation**: `ModelProvider` encapsulates endpoints, gateway protocols (natively supporting OpenAI-compatible and Anthropic Messages APIs), and credential references, whereas `ModelConfig` binds logical aliases (such as `generator` at `temperature=0.9` and `critic` at `temperature=0.1`) to concrete models and inference strategies. Switching between hosted APIs and self-hosted vLLM requires zero edits to business prompts.
- **`ModelFacade` Unified Inference Contract & Automatic Multimodal Edges (Appendix B.4 & C.1)**: Every model column routes through a `ModelFacade` lazily instantiated by `ModelRegistry`, standardizing prompt assembly, output parsing, **in-conversation correction or full-turn restart** after structured-output failures, multi-turn MCP tool loops, and token accounting. In multimodal pipelines, once an `ImageColumnConfig` synthesizes `scene_image` from sampled scene attributes, a downstream `LLMTextColumnConfig` simply declares `multi_modal_context=[ImageContext(column_name="scene_image")]` (supporting local generated paths or external `ModalityDataType.URL` links), and the compiler infers cross-modal DAG edges automatically with zero glue orchestration.
- **Shared Model Concurrency Caps & AIMD Rate Limiting (Appendix C.2)**: Every outbound request goes through `ModelRequestExecutor` to lease capacity from `AdaptiveRequestAdmissionController`, tracked per `(provider, underlying_model, request_domain)` under strict acquire–call–release semantics to prevent leak-on-exception. Upon receiving **HTTP 429**, the controller honors `Retry-After` cooldowns and executes **Multiplicative Decrease**, returning via **Additive Increase** after consecutive healthy windows; transient reconnect retries must also re-enter admission control, eliminating retry storms. Logical aliases sharing an underlying model (such as `generator` and `critic`) share a global hard concurrency cap so they cannot starve or overwhelm each other's quota.
- **Plugin System, Pilot Capacity Planning & Non-Intrusive Sharding (§2.7–2.8 & Appendix D)**: Standard Python `entry-points ("data_designer.plugins")` support three independent extension types: **Seed Readers** (e.g., `data-designer-github`), **Column Generators** (e.g., `SDG-PGMs`, `data-designer-retrieval-sdg`), and **Processors**. Before scaling out, Appendix D.1 prescribes a systematic **Pilot benchmarking capacity-planning checklist**, measuring five core telemetry groups prior to cluster submission:
  1. **Accepted records per unit time** and **model calls per accepted record** (exposing the true compute multiplier behind high-rejection cascades);
  2. **Request latency, retry counts, HTTP 429 frequency, and cumulative cooldown duration**;
  3. **Host RAM, local/remote I/O, and CPU utilization** (critical when local validators or Parquet serialization are heavy);
  4. **Self-hosted per-GPU utilization and VRAM headroom**—specifically noting that while higher tensor parallelism (TP) reduces single-request latency, inter-GPU communication overhead often yields lower total throughput than **lowering TP and running more replicas**;
  5. **Checkpoint storage growth curve and rejected-record ratio**.
  Once shard count is sized from pilot data, an external orchestrator (e.g., Slurm job array) launches disjoint `shard-id` jobs writing to isolated `artifact_path/dataset_name` paths—each retaining Parquet checkpoint resume (`ResumeMode.IF_POSSIBLE / ALWAYS`)—followed by external aggregation.

### 2.3 Minimal Anatomy of a Declarative Recipe (Appendix B.1 & B.7)

The same synthesis design is strictly isomorphic between YAML and Python `DataDesignerConfigBuilder`, separating runtime controls (`RunConfig`) from data-graph semantics. For MCP tool-trajectory harvesting, a column simply binds a constrained `ToolConfig` and sidecar trace toggle:

```text
ToolConfig(
  tool_alias="basic-tools",
  providers=["demo-mcp"],
  allow_tools=["get_fact"],       # strict tool allowlist
  max_tool_call_turns=5,          # hard turn cap against infinite loops
  timeout_sec=30.0                # cross-service call timeout
)
  ──► LLMTextColumnConfig(
        name="fact_response",
        model_alias="my-model-alias",
        tool_alias="basic-tools",
        with_trace=TraceType.ALL_MESSAGES  # auto-persisted to fact_response__trace
      )
```

This keeps the primary output column `fact_response` clean while automatically persisting the full Thought–Action–Observation trace into `fact_response__trace` for downstream SFT export or failure attribution.

## 3. Statistical Grounding & Probabilistic Graphical Models (`SDG-PGMs` / `Nemotron-Personas`)

NDD's signature methodology is to **lock down coverage with low-cost statistical structure first, then let LLMs supply semantic richness**, preventing open-ended LLM sampling from erasing joint distributions and minority subgroups:

1. **14 Built-In Samplers & Construction-Time Joint Constraints (`sampler_params.py` / `sampler_constraints.py`)**: Includes `category` (weighted), `subcategory` (hierarchical), `uniform / gaussian / poisson / binomial / bernoulli / bernoulli_mixture / scipy`, `datetime / timedelta`, `uuid`, and `person / person_from_faker`. Crucially, it supports **conditional sampling parameters (`conditional_params`)** alongside two construction-time inequality constraints—`ScalarInequalityConstraint` and `ColumnInequalityConstraint`—satisfying ordering relations and numeric bounds by construction rather than generating invalid rows and silently warping distributions via post-hoc filtering.
2. **Cascaded Bayesian Networks `SDG-PGMs` & Demographic Grounding (§4.6 & `NVIDIA-NeMo/SDG-PGMs`)**: For strongly correlated structured entities, NVIDIA open-sourced `SDG-PGMs` (Apache-2.0) built on `pgmpy` with a PyTorch GPU backend. Developers supply only aggregated frequency tables (such as US Census ACS 5-year tables and Rosenman et al. 2023 distributions spanning 136K first names, 126K middle names, and 338K surnames—never touching individual PII records), define multi-stage cascaded directed edges (`get_edges()`), conditional probability tables (`TabularCPD`, where `fill_na_and_gen_cpd` supports a tiny `1e-10` pseudocount against zero probabilities), latent variables (`get_latents()`), deterministic inter-stage post-processing, and adaptive-batch evidence rejection sampling (`evidence={"region": "West"}`), then attach the generator directly into NDD as a first-class `PGMGeneratorPluginConfig` column.
3. **Compound-AI Two-Stage Persona Synthesis (`Nemotron-Personas-USA`)**: A Census-driven PGM first samples high-fidelity joint demographic skeletons (capturing non-Gaussian population-pyramid ages, lifecycle-evolving marital status, state-conditioned educational attainment, 560+ occupations, ~29K ZCTA zip-code areas, and 15.2K cities), augmented with OCEAN Big Five trait descriptors. A two-stage structured LLM pipeline (v1.1 upgraded from Mixtral-8x22B in v1.0 to `openai/gpt-oss-120b`) then synthesizes an intermediate profile and six situational persona perspectives (`professional / sports / arts / travel / culinary / persona`), yielding **1 million records (6 million persona descriptions + 16 contextual attributes across 22 columns, ~936 million tokens, CC BY 4.0)**. The paper shows pure-LLM baselines fail even on univariate age histograms and joint `region × sex → education` distributions; moreover, `SDG-PGMs` is entity-agnostic and generalizes directly to products, financial transactions, or device telemetry.

## 4. Six End-to-End Synthesis Pipelines & Downstream Empirical Results

Section 4 reports six flagship production pipelines across the Nemotron family (3 Nano / 3 Super / 3 Ultra / 3 Nano Omni) and enterprise deployments (Table 1):

| Application Scenario | Core Synthesis Recipe & Multi-Stage Pipeline | Scale & Retention Rate | Downstream Empirical Gains |
| :--- | :--- | :--- | :--- |
| **Structured Outputs & Model Usability**<br>(Nemotron 3 Nano & Ultra / Perplexity) | Sample topic, schema complexity, format (JSON/YAML/XML/TOML/CSV), and layout → generate schemas & grounding docs → multi-candidate generation → deterministic parser & citation-coverage checks feeding RLVR | Nano released **9,949** verified JSON records; Ultra covers 5 formats + nested extraction + single/multi-source inline citations | Nano: **JSONSchemaBench 80.2% → 86.9%**, **StructEval-Text 64.5% → 72.1%**; Ultra: **StructEval-T 78.6% → 82.1%** |
| **Text-to-SQL & CrowdStrike CQL**<br>(Staged Structured Synthesis + Reverse Labeling) | SQL: sample industry/dialect/complexity/dirty-data patterns (text dates, currency symbols, nested JSON)/distractor tables & columns → staged prompt, schema & SQL generation → dialect linter + **5-dimensional LLM Critics** waterfall.<br>CQL: reverse-generate multi-persona natural-language requests from deduplicated, anonymized analyst CQL | SQL generated **300K**, retained **96.5K** across PG/MySQL/SQLite (~**68%** filtered out); anonymized production CrowdStrike CQL set | BIRD: **26.77% → 41.80%** (beating GPT-OSS-120B's 38.25%); CrowdStrike fine-tuned Llama-3.3-Nemotron-Super-49B-v1.5 hits **96%** validity & **2.50/5** semantics (beating Claude Sonnet 4.5's 94% / 2.35) |
| **Multi-Hop Search Agent Trajectories**<br>(Live MCP Interaction + Trace Retention) | Sample **4–8 hop** Wikidata paths → verbalize into natural language while **obfuscating intermediate entities** to block keyword shortcuts → live web search via Tavily MCP (allowlist/turns/timeout enforced) → keep full Thought–Action–Observation traces for SFT | **50K** graph seeds → **24K** questions → ~**7K** valid trajectories (~**14%** end-to-end retention, mean ~**12** tool calls) | Preserves full multi-turn search trial-and-error and evidence-synthesis traces; folded into **Nemotron 3 Super** SFT mix |
| **Long-Document VLM Understanding**<br>(Four Complementary Streams + Eval-Driven Iteration) | Split one PDF corpus into 4 complementary streams: (1) Nemotron Parse OCR-grounded text QA; (2) visually classified single-page VQA; (3) general single-page QA; (4) grouped multi-page / full-document QA; filter via an independent VLM judge; iteratively patch document types & reasoning modes exposed by evals | ~**11.4M** VQA examples (~**45B tokens** across questions, answers, reasoning chains, and vision tokens) | **MMLongBench-Doc** dev checkpoint **26.32% → 59.00%**; released Nemotron 3 Nano Omni (reasoning-on) reaches **57.5%** |
| **Prompt Robustness Pool**<br>(Controllable Linguistic Diversity) | 50 human-anchored prefixes + regex-paired answer formats → column-wise sampling across **6 axes** (sentence type / tone / strictness / verbosity / domain / instruction order) to synthesize prefixes, format directives & assembled templates → judge filters regex alignment & coherence | Verified interchangeable instruction pool mixed at **25% canonical + 75% variants** into SFT/RL | Early checkpoints swung up to **15 pp** under rephrasing of identical questions; mixing cut prompt-sensitivity variance by **~2×** across GPQA, MMLU-Pro, competition math, and LiveCodeBench |
| **Global Multilingual Personas**<br>(Nemotron-Personas Ecosystem) | Census PGM + OCEAN personality + two-stage structured LLM + regional expert-model localization (avoiding naive machine translation) | **10** regional sets, **15** language/script editions covering ~**2.4B** people (410K downloads) | Powered Nemotron-Nano-9B-v2-Japanese (4B-token Japanese tool calling, #1 <10B on Nejumi v4), NTT DATA legal QA (450 → 138K+, **15.3% → 79.3%**), Ai2 Olmo 3 Think (220K), and more |

### 4.1 Explicit Boundaries & Limitations (§6)

The authors are candid about the structural ceilings of the framework:
- **Ground-Truth & Verification Ceiling**: A synthesis pipeline only optimizes what its checks inspect; whenever target phenomena lack domain expertise, seed corpora, or automated verifiers (especially multimodal visual grounding, where OCR misreads propagate upstream to create "formally polished yet factually distorted" QA), real data and human review remain indispensable.
- **Rejection Sampling Skews Preserved Distributions**: Even when pre-generation sampling is meticulously balanced, aggressive quality waterfalls (such as 68% rejection in Text-to-SQL or 14% retention in Search Agents) disproportionately eliminate high-difficulty, rare, or niche-dialect rows, severely skewing the retained corpus.
- **Privacy & Decontamination Are Not Automatic**: Constructing PGMs from aggregate statistical tables reduces individual exposure but **does not constitute formal differential privacy** (`SDG-PGMs` explicitly notes pairing with tools such as Safe Synthesizer); when conditioning on real enterprise records, intermediate columns and tool traces can still leak sensitive fields or collide with public benchmarks, and `Nemotron-Personas-USA` carries structural approximations dictated by public tables (e.g., conditional independence between occupation and ZIP code given education, age, and sex).

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Verbal Prompt Pleas for Diversity with Declarative Statistical Grounding & Construction-Time Joint Constraints

- **Anchored mechanism**: NDD elevates 14 statistical samplers, `conditional_params`, inter-column inequalities (`ColumnInequalityConstraint`), and `SDG-PGMs` cascaded Bayesian networks to first-class upstream DAG columns; the Text-to-SQL recipe explicitly samples over a dozen orthogonal axes (industry × dialect × dirty-data pattern × distractor tables/columns × phrasing style) rather than asking LLMs to "be creative."
- **Implementation**: Before authoring any new benchmark or large-scale synthesis pipeline, freeze an explicit **Coverage Spec**—declaring domains, difficulty tiers, edge-case perturbations (dirty formats, missing fields, multi-hop depth), user personas, and deliverable schemas as deterministic YAML/Python sampling columns injected into generation prompts. For tightly coupled multi-attribute domains (medical records, financial invoices, enterprise RBAC), adopt lightweight PGMs or conditional frequency tables to enforce plausible combinations up front instead of discarding malformed rows post hoc.
- **Boundaries & pitfalls**: Never perform blind Cartesian cross-products merely to fill a grid, which floods the pipeline with implausible synthetic scenarios. Wherever axes exhibit semantic mutual exclusion, constrain the feasible region via `conditional_params`, inter-column inequalities, or hierarchical `subcategory` samplers, and spot-check corner combinations for real-world plausibility during `preview()`.

### 2. Adopt "Entity-Obfuscated Multi-Hop Paths + Reverse Anonymized Labeling" for High-Signal Task Authoring

- **Anchored mechanism**: Two high-difficulty NDD recipes illustrate potent ground-truth authoring patterns: (1) the Search Agent pipeline starts from 4–8 hop Wikidata paths and **obfuscates intermediate entities** to block direct keyword lookups, then captures live MCP search traces averaging 12 tool calls; (2) the CrowdStrike pipeline begins with **deduplicated, anonymized production analyst CQL** and performs **Reverse Labeling** from executable structured code into multi-persona natural-language requests.
- **Implementation**: When building anti-saturation, shortcut-resistant benchmarks, favor **"verifiable ground-truth skeleton first, natural-language task statement second"** reverse authoring—extracting and anonymizing complex executable solutions from knowledge graphs, real SQL/API logs, or transactional database traces, then synthesizing varied persona/verbosity prompts while moderately generalizing or obfuscating intermediate anchors to compel genuine multi-step retrieval and reasoning.
- **Boundaries & pitfalls**: Entity obfuscation easily introduces **multi-solution ambiguity** (multiple real entities matching the obfuscated clues) or temporal drift (live web answers changing over time). For benchmark evaluation, reverse-authored prompts must pass a dedicated "unique solvability + frozen corpus snapshot" gate instead of hardcoding mutable live web facts as static single answers.

### 3. Institutionalize the "Small-Batch `preview()` → Waterfall Filtering → Post-Filter Distribution Audit" Loop

- **Anchored mechanism**: NDD makes `preview()` a mandatory workflow checkpoint ("inspect small-batch sampling distributions, rendered prompts, duplication, and whether validators catch intended bad cases before invoking `create()`"), while warning across §3.3 and §6 that rejection sampling raises mean quality while silently purging hard and long-tail strata.
- **Implementation**: Before launching any full-scale synthesis batch, enforce a 20–50 record `preview` audit that **inspects both accepted and rejected records side-by-side**. After any heavy quality waterfall (e.g., >50% rejection), run a mandatory pre-filter vs. post-filter distribution diff across primary slices (difficulty, subdomain, dialect/modality). When high-difficulty strata or niche subdomains suffer disproportionate attrition, rebalance upstream seed quotas or decompose the generation DAG (e.g., adding intermediate planning or self-correction columns) rather than blindly scaling raw sampling volume.
- **Boundaries & pitfalls**: When retention on a hard tier drops below 5%–10%, brute-force rejection sampling not only explodes compute budgets but tends to select "pseudo-hard" items that accidentally match easy templates; shift to stronger model aliases or adopt iterative diagnostic environment/generator repair as in [EnvOpt](./envopt.md).

### 4. Make Recipe Auditability, Sidecar Trace Retention & Inference Decoupling the Default Engineering Contract

- **Anchored mechanism**: NDD decouples logical `model_alias` from `ModelProvider`, bundles immutable `builder_config.json` automatically during `results.push_to_hub()`, persists MCP interaction traces (`{col}__trace`), reasoning chains, and judge scores in separate sidecar columns, and sizes Slurm shards via Pilot telemetry (accepted rows/time and model calls/accepted row).
- **Implementation**: Enforce **"data + recipe co-versioning"** across internal benchmark-synthesis infrastructure: every dataset release must bind an immutable declarative config (seed IDs/versions, sampling parameters, prompt templates, logical aliases and temperatures, filter thresholds, and export transforms) and retain rejected items plus tool traces for regression forensics. Protect long-running jobs with AIMD admission control and row-group Parquet checkpointing, never hardcoding endpoint URLs, API keys, or concurrency logic inside task-synthesis scripts.
- **Boundaries & pitfalls**: Persisting full intermediate columns and tool traces multiplies storage footprints and risks retaining sensitive seed snippets; prior to public release or downstream training, run explicit `Processor` stages for redaction, column pruning, and decontamination, keeping "full audit stores" strictly isolated from "published training/eval views."

### 5. Repurpose Controllable Instruction-Variant Pools for Overfitting-Resistant & Robustness Benchmarks

- **Anchored mechanism**: Using just 50 human-anchored prefixes paired with answer regexes across 6 linguistic/formatting axes, NDD exposed up to **15 pp** accuracy swings on identical problems under rephrasing and halved cross-benchmark sensitivity variance via 25%/75% variant mixing.
- **Implementation**: Avoid freezing a single canonical prompt template per benchmark item. Borrowing NDD's separated-column architecture, decouple the "core semantic problem stem" from "verifiable prefix/tone/format wrappers," generating **multiple semantically equivalent, regex- and judge-verified instruction shells** for every benchmark to stress-test pre-release prompt robustness and defeat template memorization.
- **Boundaries & pitfalls**: Instruction variants must maintain **zero drift in task semantics and grading boundaries** (never mutating "round strictly to two decimal places" into "give a rough estimate"); every variant wrapper must remain bound to a mechanically verifiable extraction regex or schema contract so formatting ambiguity does not inject evaluation noise.

## References & Provenance

- **Primary Paper**: [arXiv:2609.17699 — NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation](https://arxiv.org/abs/2609.17699) (NVIDIA, 2026-09, describing v0.9.0)
- **Official Documentation & Open-Source Code**: [NeMo Data Designer Docs](https://docs.nvidia.com/nemo/datadesigner/) · [NVIDIA-NeMo/DataDesigner](https://github.com/NVIDIA-NeMo/DataDesigner) (Apache-2.0) · [NVIDIA-NeMo/SDG-PGMs](https://github.com/NVIDIA-NeMo/SDG-PGMs) (Apache-2.0)
- **Companion Open-Source Dataset**: [nvidia/Nemotron-Personas-USA](https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA) (v1.1, 1M records / 6M persona descriptions, CC BY 4.0)
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2609.17699` (§1–§9, Table 1, Figures 1–10, and Appendices A–D) and directly inspected the `NVIDIA-NeMo/DataDesigner` repository README and source code (`column_configs.py`, `column_types.py`, `sampler_params.py`, `sampler_constraints.py`, `validator_params.py`, `validators/python.py`, `validators/sql.py`, `analysis/dataset_profiler.py`, `enterprise_text_to_sql.py`), the `NVIDIA-NeMo/SDG-PGMs` README, and the `nvidia/Nemotron-Personas-USA` dataset card. No unverified external developer notes were cited; all figures and API names are strictly anchored to these primary sources.
