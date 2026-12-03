---
title: 'Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning'
short_name: Agent World Model (AWM)
year: 2026
authors: Snowflake AI Research & UNC Chapel Hill (Zhaoyang Wang, Canwen Xu, Boyi Liu, Yite Wang, Siwei Han, Zhewei Yao, Huaxiu Yao, Yuxiong He)
tags:
- Sandbox & Runtime
- Automated Synthesis Loops
- Task Design
category: 21-data-synthesis
one_liner: Automatically synthesizes 1,000 executable SQLite+FastAPI+MCP environments from 100 web domains for large-scale multi-turn online agentic RL.
links:
  paper: https://arxiv.org/abs/2602.10090
  code: https://github.com/Snowflake-Labs/agent-world-model
  dataset: https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K
---

# Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning

**English** | [中文](./agent-world-model.zh.md)

> **Executive Summary**: Agent World Model (AWM, Snowflake AI Research & UNC Chapel Hill, **ICML 2026**; RL infrastructure integrated into `meta-pytorch/OpenEnv`) tackles the dual bottleneck of "environment scarcity and state unfaithfulness" in online reinforcement learning (RL) for tool-using agents via a fully automated, code-driven environment synthesis pipeline modeled on the real software engineering lifecycle. Seeded solely with **100 popular web domains**—requiring no existing task suites or API docs—AWM executes a five-stage loop (`Scenario Expansion → Tasks → SQLite Schema & Initial Sample Data → RESTful Interface Spec → Single-File FastAPI/SQLAlchemy/MCP Backend → Database State-Diff Verifier`) to synthesize **1,000 executable environments, 35,062 tools, and 10,000 tasks** (`AgentWorldModel-1K`, CC BY 4.0) at an average cost of just **\$0.57 per environment** (using GPT-5). Each environment averages **18.5 relational tables, 35.1 tools, and 1,984.7 lines of code**, with **0.0%** cross-environment AST function duplication. Running online GRPO across 526 environments at **1,024 concurrent isolated instances per step** (with sliding-window history-aware splitting and background environment pre-fetching), `Arctic-AWM-4B/8B/14B` achieve broad positive generalization on completely out-of-distribution BFCLv3, $\tau^2$-bench, and MCP-Universe, decisively outperforming both GPT-5 world simulators and EnvScaler.

## 1. Motivation & Formalization: Why a "Code + Database" World Model?

Scaling multi-turn online RL for tool-using agents has long faced an impasse:
- **Real-world and hand-crafted environments do not scale**: Most real production systems prohibit open, repeatedly writable test APIs, while hand-engineered suites (e.g., $\tau^2$-bench has only 3 environments, TheMCPCompany only 5) lack the domain breadth needed for general tool-use transfer.
- **Pure-LLM simulated environments (World Simulators) are both unfaithful and expensive**: Fabricating state transitions and observations on the fly with an LLM breeds state contradictions and hallucinations while paying inference latency on every interaction turn, choking online RL throughput.

AWM instantiates the "world model" of model-based RL as **executable program code backed by a relational database**, formalizing each synthesized environment $E_i$ as a Partially Observable Markov Decision Process (POMDP):

$$E_i = \bigl(\mathcal{S}_{E_i},\ \mathcal{A}_{E_i},\ \mathcal{O}_{E_i},\ T_{E_i},\ \{R_\tau\}_{\tau \in \mathcal{T}_{E_i}}\bigr)$$

- **State space $\mathcal{S}_{E_i}$**: Persisted in a **SQLite relational database** (with primary keys, foreign keys, unique constraints, and indexes), replacing the loose NoSQL stores or key-value dicts of prior work to guarantee transactional state consistency.
- **Action space $\mathcal{A}_{E_i}$, observation space $\mathcal{O}_{E_i}$, and transition $T_{E_i} : \mathcal{S}_{E_i} \times \mathcal{A}_{E_i} \to \mathcal{S}_{E_i} \times \mathcal{O}_{E_i}$**: Implemented as a Python FastAPI + SQLAlchemy ORM + Pydantic v2 backend exposed uniformly as an **MCP (Model Context Protocol)** server; the agent acts solely through protocol tool calls and cannot bypass the API to touch the underlying database directly.
- **Task reward $R_\tau$**: Computed per task via an automatically synthesized before/after SQLite snapshot diff script (paired with an LLM-as-a-Judge or pure-code verifier).

## 2. End-to-End Software-Engineering Synthesis Pipeline & Execution Self-Repair

AWM's pivotal Builder insight is **"requirements first, specification before implementation, and the database schema as the single source of truth."** Asking an LLM to write a 2,000–3,000-line backend with 30+ tools in one shot routinely produces interface hallucinations and column mismatches. AWM therefore decomposes synthesis into seven strictly ordered sub-stages (matching the open-source CLI `awm gen {scenario,task,db,sample,spec,env,verifier}`):

```text
  100 Popular Website Domains (domain names only)
        │
        ▼ [Stage 1: Scenario Expansion, $0.43/100]
  Self-Instruct expansion ─► LLM CRUD suitability filter (drops read-only/search/AI sites)
                          ─► Embedding cosine dedup (<0.85) + category cap ─► 1,000 stateful scenarios
        │
        ▼ [Stage 2: Task Synthesis, $0.56/100]
  k=10 self-contained tasks/scenario (API-solvable + pre-authenticated user_id=1) ─► 10,000 tasks
        │
        ▼ [Stage 3: Database State Layer, Schema $3.59 + Sample $13.75 /100]
  SQLite DDL (minimal tables + PK/FK + indexes) ──► Isolated exec test ◄──────────┐
        │                                                                         │ Failure loop:
  Task precondition analysis ─► FK-ordered INSERTs ──► Isolated exec test ◄───────┤ separate LLM summarizes
        │                                                                         │ traceback (200–500 tok)
        ▼ [Stage 4: Interface Layer, Spec $23.74 + Code $12.81 /100]               │ up to 5 repair rounds
  Two-step synthesis: atomic RESTful API Spec (operation_id/types/examples)       │
        │     then single-file FastAPI+ORM+MCP backend grounded on DB Schema      │
        └──► Boot Uvicorn + MCP health & list_tools liveness probe ◄──────────────┘
        │
        ▼ [Stage 5: Verification Reward Layer, $2.21/100]
  Per-task SQLite before/after diff script (`--mode sql` evidence / `--mode code` pure-code)
        │
        ▼
  Artifact: AgentWorldModel-1K (1,000 Envs / 35,062 Tools / 10,000 Tasks & Verifiers)
```

### 2.1 Key Engineering Decisions Across Synthesis Stages (Verified via Code & Appendix A)

1. **Stateful CRUD Admission & Anti-Collapse Filtering (§3.1 & Figs. 10–11)**: Prompts explicitly separate "realistically synthesizable structured data" (prices, inventory, order status, schedules, sensor readings) from "unsynthesizable content sites" (news articles, encyclopedias, web search rankings, AI chatbots). An LLM classifier drops read-only sites, embedding cosine deduplication (`< 0.85`) removes near-duplicates, and category caps prevent e-commerce dominance—producing 1,000 heterogeneous scenarios spanning e-commerce, finance, travel, healthcare, LMS, CRM, IoT, logistics, and compliance auditing.
2. **Requirements-First Design & Auth Simplification (§3.2 & Fig. 12)**: Generating $k=10$ concrete, fully parameterized, API-solvable tasks per scenario (specifying exact item names, budgets, dates, etc., requiring zero clarifying dialogue) keeps single-environment scope within reliable LLM coding capacity. Every environment assumes **pre-authentication (`user_id=1`)**, stripping password hashing, session tokens, and login boilerplate so context budget stays focused on rich domain logic.
3. **Precondition-Aware Initial Data Seeding (§3.3.1 & Figs. 14–15)**: Empty tables cannot support retrieval, update, or deletion tasks. The Sample Data stage explicitly directs the model to analyze preconditions across all 10 tasks and satisfy seven coverage rules (search tasks need both matching and non-matching rows; listing tasks need at least 5–10 records; update/delete tasks need modifiable/deletable targets; aggregation tasks need statistical mass; plus time spans and diverse status values), emitting standard single-row `INSERT INTO table (cols) VALUES (vals);` statements in foreign-key dependency order with `users` row 1 fixed to `id=1`.
4. **Atomic Spec First, Single-File Code Second, DB Schema as Tie-Breaker (Figs. 16–20)**: First, the pipeline emits an agent-friendly machine-readable REST specification emphasizing atomic, composable CRUD endpoints (rather than monolithic megatools), implicitly bound to `user_id=1`, with summaries under 80 characters and single-line descriptions under 200 characters. Next, it generates a zero-external-dependency single-file FastAPI + SQLAlchemy ORM + Pydantic v2 server with granular guardrails (forbidding SQLAlchemy reserved names like `metadata`/`query`, mapping Python keywords via trailing underscores and `Field(..., alias=...)`, banning dynamic `response_model` construction, and banning Pydantic v1 `orm_mode`) plus an explicit precedence rule: **whenever the API Spec conflicts with the DB Schema, the DB Schema is the sole source of truth**. Notably, to reduce synthesis syntax errors, Rule 10 of Fig. 19 strictly forbids `try/except`, `HTTPException`, and extra input validation inside backend code—a trade-off that directly shapes the edge-case bug profile examined below.
5. **Lightweight Execution Self-Repair & Error Tolerances (§3.3.1 & Appendix A.3)**: Every generated artifact runs immediately in an isolated test—executing DDL, populating sample INSERTs, or booting the MCP server and probing `health` + `list_tools` (`awm/core/check.py`). On error, a separate LLM call compresses the full traceback into a 200–500 token root-cause repair summary appended to the original prompt for up to 5 retries. To keep costs low, Schema and Sample Data tolerate **$\le 10\%$** partial table/row failures, whereas environment server startup enforces **0%** failure tolerance (retaining the lowest-error attempt if all 5 rounds exceed threshold).

### 2.2 Synthesis Scale, Cost & Complexity Statistics (Tables 1–3 & B.3)

Synthesizing all 1,000 environments with GPT-5 costs only **\$570.9** total (per-100 breakdown below), achieving >**85%** first-attempt success and averaging just **1.12–1.13** repair attempts:

| Synthesis Stage | First-Attempt / Post-Repair Success | Avg Attempts | Cost per 100 Envs (GPT-5) | Key Output Complexity Metrics (Tables 2 & B.3) |
| :--- | :---: | :---: | :---: | :--- |
| Scenario Expansion | — | — | \$0.43 | 1,000 unique stateful scenarios (cosine dedup `< 0.85`) |
| Task Generation | — | — | \$0.56 | 10,000 tasks (10 per environment) |
| Database Schema | 88.3% | 1.12 | \$3.59 | Mean **18.5** tables (median 18.0, p90 25.0) |
| Sample Data | 88.2% | 1.12 | \$13.75 | Mean **129.3** seed rows (p90 192.0) |
| Toolset Spec | — | — | \$23.74 | Mean **35.1** MCP tools (p90 45.0; 35,062 total) |
| Environment Code | 86.8% | 1.13 | \$12.81 | Mean **1,984.7** LOC (p90 2,586.0); AST function dup **0.0%** |
| Verification Code | — | — | \$2.21 | 10,000 diff verifiers (`sql` & `pure_code` dual editions) |
| **Total** | — | — | **\$57.09** | **5.2×** EnvScaler's env count (191 envs / 18.6 tools / 662 LOC) & **3.0×** code size |

Cross-generator generalization experiments (Table 7, 100 environments / 1,000 tasks) confirm the pipeline is highly **model-agnostic**:

| Audit Dimension | Specific Metric | GPT-5 | Claude-4.5-Sonnet | Qwen3.5-122B-A10B |
| :--- | :--- | :---: | :---: | :---: |
| **Synthesis Success ($\uparrow$)** | Database / Sample Data / Env Code | 88.3% / 88.2% / 86.8% | **100.0% / 100.0% / 99.0%** | 79.0% / 97.0% / 77.0% |
| **Quality Score (1–5, $\uparrow$)** | Task Feasibility / Data Alignment / Toolset | **3.99** / 4.84 / **4.98** | 3.84 / **4.92** / 4.97 | 3.15 / 4.32 / 4.30 |
| **Code Defects ($\downarrow$)** | Envs with Bugs / Avg Bugs per Env | **83%** / 2.70 | 89% / **2.11** | 100% / 3.82 |
| **Diversity ($\uparrow$)** | Mean Pairwise Semantic Distance | 0.34 | 0.31 | **0.35** |

Semantic diversity is nearly identical across closed and open generators, proving diversity comes primarily from pipeline architecture rather than one backbone model. Code-level similarity auditing (Table 14) confirms that across all 1,000 environments, **TSED AST function duplication (threshold $\ge 0.5$) is 0.0%**, API endpoint Jaccard is just **0.004**, schema class-name Jaccard is **0.009**, and mean token Jaccard is 0.183 (residuals stem mostly from FastAPI/SQLAlchemy keywords).

### 2.3 Full-Stack Walkthrough of a Synthesized Environment: Spotify Case Study (Table 17 & Figs. 23–25)

The synthesized music-streaming environment (Spotify) demonstrates engineering depth far beyond toy mocks:
- **Compositional Tasks (Table 17)**: Examples include *"Create a playlist named 'Morning Focus 2025' and add Daft Punk's top 10 most popular tracks,"* *"Filter 30 tracks with a 'chill' mood from recent listening history and save them as 'Chill Evening Mix',"* and *"Create a collaborative playlist combining the top 5 1990s rock tracks and top 5 2010s pop tracks"*—all demanding cross-table retrieval, ranking/aggregation, and transactional writes.
- **Relational Data Layer & Single-File Backend (Figs. 23–24)**: Comprises **25 SQLAlchemy ORM models** (covering `users`, `artists`, `tracks`, `albums`, `genres`, `playlists`, `podcasts`, `listening_history`, and many-to-many join tables) in ~**2,400 lines of self-contained Python**. At startup, the service mounts an isolated SQLite path via `DATABASE_PATH` and auto-creates tables in its `startup` hook—natively ready for 1,000-way concurrent resets.
- **Unified MCP Tool Layer (Fig. 25)**: Exposes **45 atomic MCP tools** (e.g., `mcp_tool_search_artists`, `mcp_tool_get_artist_top_tracks`, `mcp_tool_create_playlist`, `mcp_tool_get_top_tracks_grouped_by_genre`), each carrying typed parameters, defaults, natural-language descriptions, and sample JSON responses, discovered dynamically via an initial `list_tools` call.

## 3. Large-Scale Multi-Turn Online RL Infrastructure & Generalization Results

To validate training utility, the authors build a high-concurrency online GRPO pipeline on AgentFly + verl over 526 environments (3,315 tasks) for Qwen3-4B / 8B / 14B thinking models (`Arctic-AWM`):

1. **Two-Level Tool Abstraction**: Rather than hardcoding dozens of per-environment schemas into the system prompt, the agent interacts exclusively via two meta-tools—`list_tools` (invoked once on turn 1 to discover environment tools) and `call_tool(tool_name, arguments)`—guarded by six step-level format constraints with early stopping (cutting mean rollout latency by ~**27%**).
2. **1,024-Way Concurrency Isolation & Background Pre-Fetching**: Each training step (`batch=64 × G=16`) spawns **1,024 isolated MCP processes with dedicated SQLite copies**, resetting state instantly via file copy; background worker threads pre-warm the next step's environment processes during gradient updates to hide boot overhead.
3. **History-Aware Sample Splitting (§4.2)**: To eliminate the train–test distribution mismatch between inference-time sliding-window truncation $h_t^{\text{trunc}}$ and full-history single-pass training, AWM splits each $T$-turn trajectory into $T$ independent training samples (each retaining the system prompt, user task, turn-1 `list_tools` exchange, and the most recent $w=3$ turns, applying loss solely to the current turn's action tokens), aligning GRPO directly to truncated context:
   $$\mathcal{L}_{\text{GRPO}} = \mathbb{E}_{\tau, E_i, \{y^{(k)}\}}\!\left[\frac{1}{G}\sum_{k=1}^{G} A^{(k)} \sum_{t=1}^{T_k} \log \pi_\theta\!\left(a_t^{(k)} \mid h_t^{\text{trunc},(k)}\right)\right]$$
   Combined with DAPO clip-high `0.28`, KL coefficient `0.001`, and sequence-level importance sampling, just 96 steps (`lr=7e-7`) yield strong gains across three completely OOD benchmarks (Table 4):

| Model Scale | Training Method | BFCLv3 Overall | $\tau^2$-bench Pass@1 / Pass@4 | MCP-Universe Overall |
| :--- | :--- | :---: | :---: | :---: |
| **Qwen3-4B** | Base (untrained) | 54.92 | 15.83 / 34.89 | 6.15 |
| | GPT-5 Simulator (LLM-simulated env) | 55.52 | 13.67 / 35.25 | 6.15 |
| | EnvScaler (191 envs, SFT+RL) | 54.06 | **28.96 / 51.80** | 4.47 |
| | **AWM (526 envs, pure online GRPO)** | **64.50** (+9.58) | 22.57 / 43.89 (+6.74) | **6.70** (+0.55) |
| **Qwen3-8B** | Base | 53.83 | 26.44 / 50.72 | 6.70 |
| | GPT-5 Simulator | 52.53 | 31.30 / 54.32 | 6.15 |
| | EnvScaler | 36.83 (-17.00) | **39.39 / 63.31** | 5.59 |
| | **AWM** | **65.94** (+12.11) | 33.45 / 55.40 (+7.01) | **11.17** (+4.47) |
| **Qwen3-14B** | Base | 61.25 | 36.69 / 55.40 | 8.38 |
| | GPT-5 Simulator | 67.68 | 31.39 / 55.40 | 10.62 |
| | **AWM** | **70.18** (+8.93) | **39.03 / 57.19** (+2.34) | **12.29** (+3.91) |

- **Environment Count Scaling Law (Fig. 4)**: Training on only 10 environments severely overfits and degrades accuracy; scaling to 100 environments already delivers sharp gains and surpasses 191-environment EnvScaler on BFCLv3 and MCP-Universe; scaling further to 526 environments continues improving monotonically.
- **Comparison vs. EnvScaler**: Because EnvScaler builds environments from existing task sets, it leads on $\tau^2$-bench due to distribution overlap yet degrades sharply on BFCLv3 (average -8.93) and MCP-Universe (average -1.39); AWM is the sole method achieving consistent positive transfer across every scale and benchmark.
- **Difficulty Stratification & Unsolved Tail (Tables 5 & 8)**: On AWM's own tasks, Claude-4.5-Sonnet attains only **62.6%** Pass@1 (averaging 8.5 steps and 7.1 unique tools, hitting the 20-step cap on 13.7% of tasks) and GPT-5.1 only **36.1%**; in the Very Hard bucket (11+ tool calls), **69.0%** remain unsolved by both models. Even across full RL training, 23.7%–28.2% of tasks were never solved by Qwen3-4B/8B/14B.

## 4. Quality Audit, Engineering Weaknesses & Methodological Boundaries

Section 6.1 and Limitations candidly lay out the practical boundaries of large-scale automated code-environment synthesis:
1. **Residual Code Bugs & the Cost of Banning Defensive Programming**: Manual auditing of 100 environments shows that although AWM's blocked-task rate (11.5%–14.0%) is far below EnvScaler's (46.8%–57.1%), **74%–83%** of environments still contain at least one edge-case bug (averaging 2.70–4.13 per env)—**44%** from missing null/boundary checks and **14%** from foreign-key/unique constraint violations (a direct consequence of Fig. 19 banning exception handling). Fortunately, trajectories actually triggering environment runtime errors during online RL stay bounded around **4%**.
2. **Static One-Shot Open-Loop Synthesis & Single-Domain Scope**: AWM performs static open-loop synthesis and cannot adapt dynamically to evolving policy bottlenecks like closed-loop frameworks (e.g., [EnvOpt](./envopt.md)). Moreover, tasks are single-domain, unambiguous single-turn requests lacking multi-turn clarification, cross-app orchestration, or abstention scenarios (causing BFCLv3 hallucination/abstention on 8B to dip slightly from 76.42 to 70.80).
3. **No Authentication & No Adversarial Injection**: Stripping login authentication dramatically boosts synthesis success rates, but leaves trained policies unexposed to permission boundaries and malicious observation injections—posing privilege-escalation risks if deployed directly onto sensitive finance or healthcare systems.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Adopt the Forward Software-Engineering Pipeline: Tasks → Relational Schema → Seed Data → Atomic Spec → Code

- **Anchored mechanism**: AWM proves that skipping specifications to generate 2,000+ lines of backend code directly invites hallucination; staging synthesis as "10 concrete tasks → minimal SQLite DDL → precondition-guided FK-ordered seed data → atomic REST spec → FastAPI+MCP with DB Schema as tie-breaker" pushes per-environment cost down to **\$0.57** while cutting blocked-task rates to roughly one-quarter of EnvScaler (14% vs. 57%).
- **Implementation**: When building multi-turn tool-use or enterprise-workflow benchmarks, enforce **two-stage contract decoupling**: freeze "task list + relational DDL + precondition seed data" first and pass live SQLite population checks; only then derive atomic, composable OpenAPI/MCP specs and generate backend code with explicit schema precedence over documentation. During seed expansion, pair AWM's **synthesizability classifier** (filtering out real-news, live-ranking, or black-box-reasoning sites) with embedding dedup (`0.85`) and category quotas to prevent environment collapse.
- **Boundaries & pitfalls**: Never copy AWM Fig. 19's blanket ban on `try/except` and input validation when building **evaluation benchmarks**. While online RL can absorb a 4% server crash rate via reward masking, a benchmark where valid boundary inputs crash with HTTP 500 corrupts leaderboard validity; evaluation environments must retain proper 4xx validation and interpretable domain errors.

### 2. Build High-Throughput Resettable Sandboxes with SQLite Snapshots, Background Pre-Warming & Execution Self-Repair

- **Anchored mechanism**: AWM replaces heavy distributed databases and slow LLM simulators with single-file SQLite, achieving 1,024 concurrent isolated instances per step, instant file-copy resets, background worker pre-fetching during gradient steps, and >85% first-pass success using just ~1.13 retries via compressed 200–500 token error summaries.
- **Implementation**: For high-reset-frequency evaluation sandboxes or agent training suites, collapse environment state into **serializable, zero-shared-state local snapshot files** (SQLite DBs or archived workspaces), gated by an automated acceptance loop ("boot service → `list_tools` liveness check → compressed traceback repair"). For batch multi-step evaluation across heterogeneous domains, AWM's **two-level meta-tool protocol** (`list_tools` + `call_tool`) minimizes harness integration overhead.
- **Boundaries & pitfalls**: SQLite + FastAPI fits single-process deterministic CRUD workflows; workloads involving complex concurrency locks, rich front-end rendering, filesystem compilation, or distributed async queues still require container-level isolation and heavier runtime snapshots (e.g., Docker OverlayFS). Also audit whether wrapping tools inside `list_tools`/`call_tool` introduces protocol conversion bias against native function-calling benchmarks.

### 3. Guard Against Low-Environment Overfitting & Abstention Regression from Purely Positive Tool-Use Rewards

- **Anchored mechanism**: AWM's scaling curve (Fig. 4) shows that training on 10 environments causes severe overfitting and regression, while 100–526 heterogeneous environments drive sustained OOD gains; meanwhile, training solely on "must call tools" tasks with format penalties for non-calls reduced 8B BFCLv3 abstention/hallucination scores from 76.42 to 70.80.
- **Implementation**: In both RL environment pools and general agent benchmarks, **environment breadth (hundreds of distinct schemas and endpoints, verified via AST TSED and endpoint Jaccard) matters far more than stuffing hundreds of repetitive tasks into a few environments**. During Stage 2 task synthesis, intentionally inject a controlled share of **unsolvable, missing-tool, unauthorized, or clarification-needed negative abstention tasks** so benchmarks and training pools do not reward indiscriminate tool invocation.
- **Boundaries & pitfalls**: If targeting a deep vertical enterprise ecosystem (e.g., one complex ERP), 500 shallow 10-task environments will miss deep cross-module couplings—combine AWM's breadth synthesis with [EnvOpt](./envopt.md)'s closed-loop failure-driven evolution to deepen high-value workflows iteratively.

### 4. Shift Train–Eval Context Truncation Contracts Upstream into Dataset & Harness Specs

- **Anchored mechanism**: Table 11 delivers a stark ablation: evaluating a $w=3$ sliding-window trained policy without matching truncation (`Misaligned`) drops $\tau^2$-bench Pass@1 from **22.57 to 9.35** (and Pass@4 from 43.89 to 15.11), whereas aligned truncation decisively beats full-history training (BFCLv3 64.50 vs. 55.35).
- **Implementation**: For long-horizon multi-turn benchmarks and data pipelines, codify the **context-window management contract** (whether turn-1 tool listings remain pinned, how many recent turns $w$ stay visible, and how oversized tool observations are truncated/summarized) as explicit benchmark metadata rather than buried harness defaults, and cap tool JSON response payloads during environment synthesis so `list_tools` or queries cannot blow out context windows.
- **Boundaries & pitfalls**: Tight sliding windows ($w=3$) excel on immediately queryable CRUD tasks yet drop critical constraints from 10 turns earlier in long-memory workflows (forcing AWM itself to relax $w=10$ on long-context evals). Long-horizon memory benchmarks should explicitly tag tasks requiring cross-turn memory vs. immediate tool inspection.

### 5. Gate Automated Environment-Synthesis Pipelines Using Dual Code-Diversity & Multi-Model Difficulty Dashboards

- **Anchored mechanism**: AWM establishes a rigorous release dashboard for newly synthesized environment suites—combining cross-environment AST Tree-Edit Distance (TSED), endpoint/class Jaccard, strong-model stratified Pass@1 buckets (1–3 / 4–6 / 7–10 / 11+ tool calls), and dual-judge blocked-task rates—to verify that 1,000 environments are not reskinned templates.
- **Implementation**: After every synthesis pipeline revision, gate release on **AST duplication rate, API endpoint Jaccard, precondition blocked-task rate, and dual cross-family frontier model stratified Pass@1**, pruning two defective regimes: (1) renamed-endpoint clones with copied function bodies; and (2) trivial 1–3 step environments (>95% pass) or schema/data-broken environments blocking all solvers.
- **Boundaries & pitfalls**: As Table 8 illustrates, strong models (e.g., GPT-5.1 at 36.1% vs. Sonnet-4.5 at 62.6%) can show artificially depressed Pass@1 due to prompt-following refusals; always probe difficulty using at least two cross-family strong models and manually audit a sample of the `Neither Pass` bucket to separate genuine hardness from hidden environment bugs.

## References & Provenance

- **Primary Paper**: [arXiv:2602.10090 — Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning](https://arxiv.org/abs/2602.10090) (Snowflake AI Research & UNC Chapel Hill, ICML 2026)
- **Open-Source Code & RL Ecosystem**: [Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model) (Note: repository root contains no standalone `LICENSE` file; confirmed publicly accessible source code without asserting an unstated code license) · [meta-pytorch/OpenEnv Integration](https://github.com/meta-pytorch/OpenEnv/tree/main/envs/agent_world_model_env)
- **Open-Source Dataset & Models**: [Snowflake/AgentWorldModel-1K](https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K) (CC BY 4.0; 1,000 environments, 10,000 tasks, dual `sql`/`pure_code` verifiers) · `Snowflake/Arctic-AWM-{4B,8B,14B}`
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2602.10090` (§1–§7, Limitations, Tables 1–17, Figures 1–30, and Appendices A–B), and inspected the `Snowflake-Labs/agent-world-model` README and core source code (`awm/core/verifier.py`, `awm/core/verify.py`, `awm/core/check.py`, `awm/prompts.py`) plus the `Snowflake/AgentWorldModel-1K` dataset card. All statistics, equations, and code details are strictly anchored to primary sources.
