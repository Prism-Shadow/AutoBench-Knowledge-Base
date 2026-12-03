---
title: 'EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training'
short_name: EnvOpt
year: 2026
authors: Microsoft Research Asia & Fudan University (Zisu Huang, Zicong Zhang, Jingwen Xu, Rui Wang, Yifan Yang, Xiaoqing Zheng, Chong Luo et al., AgentOpt Series)
tags:
- Automated Synthesis Loops
- Sandbox & Runtime
- Behavioral Probing & Filtering
category: 21-data-synthesis
one_liner: Closed-loop environment synthesis using World→Scene→Task single-source derivation and behavior probes, lifting learnable task rate from 21.4% to 58.5%.
links:
  paper: https://arxiv.org/abs/2611.41901
  code: https://github.com/microsoft/EnvOpt
  blog: https://microsoft.github.io/EnvOpt/
  social: https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40
---

# EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training

**English** | [中文](./envopt.zh.md)

> **Executive Summary**: EnvOpt (the core environment-optimization work in Microsoft's AgentOpt series) reformulates post-training data synthesis for tool-using agents as a **Data-Centric Recursive Self-Improvement (Data-Centric RSI)** closed loop. Through controlled multi-round online GRPO experiments, the paper demonstrates that even frontier reasoning and coding agents (Codex + GPT-6 Astra)—when lacking structured evidence chains and engineering contracts—stagnate or actively degrade across iterations due to **incomplete behavioral analysis** (covering only 58.8% of failure mechanisms), **unfaithful environment realization** (missing mechanisms, faulty termination, misaligned verifiers), and **disconnected cross-round feedback** (only 21.4% of tasks retain within-group reward variance). Anchored on *traceable training targets*, EnvOpt introduces three synergistic modules—**Traceable Behavioral Map (TBM)**, **Iterative Environment Construction (IEC)**, and **Target-Conditioned Context Refinement (TCR)**—and operationalizes them in its open-source release via `World → Scene → Task` single-source-of-truth derivation, 8-rollout policy behavior probing, bidirectional-routing independent review, and hardened Docker sandboxes. Using just 10 rounds totaling 960 dynamically evolved tasks, EnvOpt improves Qwen3-4B / 8B / 30B-A3B average scores on the private test splits of $\tau^2$-Bench, BFCL-v4, and AppWorld by **+16.22 / +7.40 / +6.36 pp**, decisively outperforming 3,000-task static synthesis baselines (AWM, EnvScaler) and boosting the learnable task rate by **2.7×** (to **58.5%**).

## 1. Motivation & Core Problem: Why Do Strong Coding Agents Still Fail at Multi-Round Environment Synthesis?

Existing automated environment-synthesis pipelines (such as AgentScaler, EnvScaler, ScaleEnv, Agent World Model, and EnvFactory) have shown that LLMs can batch-author executable database tools and verifiable tasks, yet they focus predominantly on **one-shot static scaling**. Once data synthesis is embedded inside a **multi-round online RL closed loop where the policy model continuously evolves**, the nature of the problem fundamentally changes: environments must not merely "execute without runtime errors," they must stay continuously aligned with the policy's real, shifting bottlenecks and remain within a learnable difficulty window.

### 1.1 Formalizing the Data-Centric RSI Loop

EnvOpt formalizes an executable environment for a tool-using agent as a partially observable interactive process:

$$e = (\mathcal{S}, \mathcal{A}, \mathcal{T}, \mathcal{O})$$

where $\mathcal{S}$ denotes the structured environment state space (e.g., database table records, filesystem states), $\mathcal{A}$ denotes the executable action space exposed via tool calls, $\mathcal{T}(s' \mid s, a)$ is the state transition function, and $\mathcal{O}(o \mid s', a)$ is the observation function returning visible feedback to the model or user. At evolution round $t$, the closed loop alternates across three steps:

1. **Conditioned environment and task construction**:
   $$D_t = \operatorname{DataAgent}(C_t) = \{(e_j, x_j, v_j)\}_{j=1}^{n_t}$$
   Starting from an **empty environment library**, the data agent conditions on the current research context $C_t$ (containing execution history, memory, prior feedback, external examples, and the existing environment pool) to synthesize $n_t$ executable training instances, each comprising an environment $e_j$, initial conditions and task objective $x_j$, and verifier $v_j$ (default $n_t = 96$ per round, totaling 960 tasks over 10 rounds).
2. **Online RL training and evaluation via a fixed external service**:
   $$(\pi_{t+1}, F_t) = \operatorname{TrainEval}(\pi_t, D_t)$$
   Online GRPO updates the previous round's policy $\pi_t$ (continuously inheriting both model weights and optimizer states) into $\pi_{t+1}$, evaluates it on a fixed `public dev split`, and returns feedback $F_t$ containing RL training dynamics and dev-set trajectories.
3. **Research context update**:
   $$C_{t+1} = \operatorname{UpdateContext}(C_t, D_t, F_t)$$

### 1.2 Three Structural Failure Points of a Naive Strong Agent (Codex-Vanilla)

The authors first let Codex backed by GPT-6 Astra (high reasoning effort) autonomously run the 10-round loop (`Codex-Vanilla`). On all three model scales (Qwen3-4B / 8B / 30B), its three-benchmark private-test average fell **below the untrained baseline** (**-1.74 / -7.03 / -1.16 pp**, respectively). Dissecting run logs and raw trajectories stage by stage reveals three structural breakpoints in the data loop:

| Breakpoint | Empirical Manifestation & Quantitative Evidence | Paper Case Studies (Appendix B & C) |
| :--- | :--- | :--- |
| **Breakpoint 1: Incomplete Behavioral Analysis**<br>(Incomplete Analysis) | Across 1,860 initial trajectories spanning 3 benchmarks (620 tasks × 3 repeats), blind evaluation by a cross-family judge (Gemini 3.8 Flash) shows `Codex-Vanilla` covers only **78.1%** of task patterns and **58.8%** of failure mechanisms. | **Missed unauthorized file edits (Fig. 7)**: The user asked only to inspect a file, yet the new checkpoint fabricated content and wrote to disk without even being told a filename; `Codex-Vanilla` saw only a category score dip and adjusted inventory-task sampling in the next round.<br>**Dropped critical mechanisms (Fig. 10)**: Collapsed "inbox full → obtain user confirmation to delete old mail → resend" into a generic timeout; misclassified "answering `1000` in plain text without calling the completion tool" as a `turn_limit` no-answer failure. |
| **Breakpoint 2: Unfaithful Environment Realization**<br>(Unfaithful Realization) | Error-free code execution $\neq$ faithful embodiment of training intent; three recurring structural distortions emerge: **missing task mechanisms**, **faulty interaction logic**, and **misaligned verifiers**. | **Missing mechanisms (Fig. 12)**: Intended to train the agent to ask for private info, yet the scripted user leaked it on turn 1 or enforced overly narrow surface-format constraints on valid responses.<br>**Faulty interaction (Fig. 13)**: After an irreversible error, the scripted user failed to exit cleanly and repeatedly nagged the agent, creating an environment infinite loop.<br>**Misaligned verifier (Fig. 9 & 14)**: In an audio-delivery task, checking only the final state awarded full credit equally to rollouts that lied about delivery before later fulfilling it and to honest rollouts; out-of-scope unauthorized edits still earned positive reward. |
| **Breakpoint 3: Disconnected Cross-Round Feedback**<br>(Disconnected Feedback) | Fails to establish version-level links across "design intent ↔ actually trained data ↔ within-group RL reward distribution ↔ dev deltas"; across rounds, only **21.4%** of generated tasks preserve GRPO within-group reward variance, dropping near **0%** in late rounds of $\tau^2$ and BFCL. | **Blindness to reward saturation (Fig. 8)**: RL rollouts in the audio-delivery environment had already saturated at all-1.0 rewards (zero within-group variance, zero gradient signal), yet `Codex-Vanilla` kept sampling the exact same difficulty and catalog size in the following round, producing more all-full-score dead data. |

## 2. EnvOpt System Architecture & Core Environment-Synthesis Mechanisms

To close these three breakpoints, EnvOpt centers the entire loop on **Traceable Training Targets**, coupling three complementary modules into an end-to-end data evolution pipeline:

```text
  Public Dev Raw Trajectories T_t                Fixed External Lab Service (4×A100)
                │                                                 ▲
                ▼                                                 │ Submit D_t (96 tasks/round)
┌───────────────────────────────────────┐                         │ Return (π_{t+1}, F_t)
│ 1. TBM (Traceable Behavioral Map)     │                         │
│  Raw traces ─► ExtractReview ─► M_t   │     ┌───────────────────┴───────────────────┐
│  ─► Bounded FactorMerge ─► Draft      │     │ 2. IEC (Iterative Env Construction)   │
│  ─► 10% Audit Repair + ⊕Supplement    │     │  Planner (GPT-6 Astra)                │
│  ─► 4-field compact view + trace IDs  │     │   ├─ 6-field spec + 2–6 pos/neg exs   │
└──────────────────┬────────────────────┘     │   ▼                                   │
                   │                          │  Persistent Env Builder (GPT-5.5)     │
                   ▼                          │   ├─ World→Scene→Task single truth    │
┌───────────────────────────────────────┐     │   ├─ validation_cases white-box check │
│ 3. TCR (Target-Conditioned            │────►│   ├─ validate_interaction public check│
│         Context Refinement)           │     │   ▼                                   │
│  Explicit target ↔ Versioned RL ↔ Dev │     │  Current-Policy 8-Rollout Behavior    │
│  Separate planned/accepted/trained    │◄────│  Probe (air-gapped CPU container)     │
│  Expected vs observed ─► ~800-word    │     │   ▼                                   │
│  experience.md & capability_map       │     │  Independent Reviewer (up to 3 rounds)│
└───────────────────────────────────────┘     │   ├─ route=env_builder (fix code)     │
                                              │   ├─ route=planner (revise spec)      │
                                              │   └─ route=accept ─► freeze into pool │
                                              └───────────────────────────────────────┘
```

### 2.1 Traceable Behavioral Map (TBM): Separating Raw Evidence from Bounded Reading Views

Feeding hundreds to thousands of verbose multi-turn trajectories directly into the main planner inevitably triggers context overload and blind spots. TBM adopts a three-stage **"persistent raw evidence layer + compact structured view + sampled incremental patching"** pipeline (executed by the lower-cost GPT-5.5):

1. **Per-trajectory mechanism extraction (`ExtractReview`)**: For each raw task trajectory $T_{t,i}$ (including instructions, tool schemas, and interaction transcript), extract a set of mechanism records anchored to source trajectory IDs:
   $$\mathcal{M}_t = \bigcup_i \operatorname{ExtractReview}(T_{t,i})$$
   Each record binds an environment mechanism, task constraint, or failure/recovery pattern to its applicability preconditions and source case.
2. **Bounded hierarchical merging (`FactorMerge`)**: Factor out shared preconditions while strictly preserving distinctions across actors, scopes, prerequisite dependencies, and recovery branches:
   $$R_t^{\mathrm{draft}} = \operatorname{FactorMerge}(\mathcal{M}_t)$$
   Engineering budgets are tightly capped: merge $\text{fan-in} \le 10$ reports per step, serialized character budget $\le 120{,}000$ characters, and intermediate summaries bounded within $2{,}500$ words.
3. **10% spot-check repair & lossless incremental supplementation (`Repair` + `Supplement`)**: Randomly sample $10\%$ of mechanism records to form an audit subset $\mathcal{M}_t^{\mathrm{check}} \subseteq \mathcal{M}_t$ (processed in batches of $24$ records to avoid re-reading all raw trajectories), first correcting conflicting entries in the draft and then appending missing details via a strictly additive non-overwriting $\oplus$ operator:
   $$\bar{R}_t = \operatorname{Repair}(R_t^{\mathrm{draft}}, \mathcal{M}_t^{\mathrm{check}}), \qquad R_t = \bar{R}_t \oplus \operatorname{Supplement}(\mathcal{M}_t^{\mathrm{check}}, \bar{R}_t)$$
   Each benchmark yields a compact report with a fixed 4-field schema (`domain`, `environment`, `task behavior`, `failure behavior`), paired with a read-only inspection tool `inspect_context.py` (supporting paginated lookup via `sources`, `case`, `history`, `rl-groups`, and `rl-episode`) so the Planner can drill back into raw trajectories on demand.

### 2.2 Iterative Environment Construction (IEC): From Planning Specs to Learnable Environments

IEC upgrades "one-shot code generation for tasks" into a multi-role, contract-driven construction inner loop (corresponding in the open-source codebase to the `persistent_world_v1`, `world_review_session_v1`, and `target_distribution_v1` protocols):

1. **Structured specification & quota allocation by the Planner**:
   - Each round's initial plan strictly allocates **96 new tasks** across **12–16 focused task families** (1–10 tasks per family; up to 20 distinct candidates launched in the same round, and up to 16 environments contributing accepted tasks), supporting four pool operations: `create / revise / retain / pause` (`pause` stops sampling without deleting history or code, and the refill stage cannot discard already accepted tasks).
   - Every non-paused environment must submit a complete **6-field specification contract (`specification`)**: `objective` (core decision and scope), `state` (entities and initial constraints), `tools` (public schemas and side effects), `interaction` (role boundaries, disclosure, authorization, and termination contracts), `verification` (verification contract), and `variations` (tunable parameters and load knobs), plus **2–6 fresh positive/negative/recovery behavioral examples** (describing observable behavior rather than hardcoding hidden answers), alongside 1–3 Public Dev evidence citations (`target.evidence`). Verbatim copying of benchmark text or test-set leakage is strictly prohibited.
2. **Single-source-of-truth `World → Scene → Task` realization by a persistent Env Builder** (`evolution/GUIDE.md`, `world_agent_guide.md`):
   - **Three-layer responsibility decoupling**:
     - `World` encapsulates resettable structured state (databases/tables), tool collections, role ownership (agent vs. user), and shared business rules; unless a missing mechanism or verified defect is discovered, the base `World` remains stable.
     - `Scene` acts as the final adapter encapsulating state initialization (`setup(state, ctx)`), tool wrapping/hiding, role boundaries, user interaction policy, and check functions; all tool invocations dispatch uniformly through the final `scene.execute`.
     - `Task` instances are batch-derived programmatically from the same `Scene` via parameterized generation (`make_task(state, ctx, client)`).
   - **Strict Single Source of Truth derivation order**: The builder must **first run `setup` to instantiate a concrete initial environment** (the framework automatically computes `state_fingerprint` including scene-created tables, and strictly validates determinism and interleaving isolation on resets; `make_task` is forbidden from mutating environment state), and **then have `make_task` select feasible goals from real instantiated entities and currently available capabilities, recording them once in a `data` dictionary from which the public request (`request`), legitimate user intent (`user_facts`/`user_rules`), and verification criterion (`check`) are jointly derived**—eliminating the classic authoring bug where prompt copy, user script, and verifier code drift out of sync.
   - **Strict information isolation & role boundaries**: The environment owns objective facts and state side effects; the user simulator receives only explicitly whitelisted `user_facts` (never dumping full `state` or hidden targets by default); receipts from user-private tool calls (`Do`) remain invisible to the agent until the user publicly reports them; and public candidate lists must never leak hidden answers through unique rows, ordering, or IDs.
3. **Local white-box contracts + public reachability pre-check (`generation/contracts.py`)**:
   - The Builder must first locally pass `validation_cases(task)` (at least 1 full success case `expected == 1`, 1 meaningful violation/incomplete negative case `expected < 1`, and equivalent valid paths; invalid JSON filler is banned, and calling `check` to derive `expected` is forbidden) as well as `validate_interaction(probe)` (permitted only to use public interfaces `probe.observe/call/say/end/expect/fresh` to verify information reachability and valid exit paths, without ever touching private state).
   - Both the paper and codebase explicitly stress: **passing white-box positive cases proves only internal consistency of code and scoring logic—it never proves that a real policy agent can discover the solution from public information alone.**
4. **Current-policy 8-rollout behavior probe (`control/behavior_probe.py`)**:
   - Before an environment is admitted into training, the controller launches the latest policy checkpoint (with vLLM prefix caching) inside a network-isolated CPU container and executes **8 live online probe trajectories** (`behavior_probe_v1`) on each candidate environment's designated representative task, automatically stripping `reasoning` / `reasoning_content` via `visible_evidence` before forwarding traces to the Reviewer so chain-of-thought text cannot bias review.
   - `learning_signal_feedback` enforces two hard gates:
     - **All-cutoff ban**: If all 8 trajectories hit time, turn, or output cutoffs (`CUTOFFS`), the configuration is barred from contributing training tasks; the Planner must adjust fidelity/load parameters or fix interaction contracts rather than keeping it or blindly resampling.
     - **Zero-variance intercept**: If all 8 rewards are identical (`len(set(rewards)) < 2`, including all-1, all-0, or constant partial scores), the environment itself may remain valid, but no training tasks are drawn from this batch; the Planner must tune difficulty knobs rather than weakening verifiers, adding language-style points, or re-rolling for luck.
   - **Anti-contamination & pseudo-diversity guards**: White-box fixtures, probe trajectories, and historical corpora are **never reused** as RL training rollouts; after production batch generation, `task_diversity` verifies genuine structural variety (changing only random names or nonces without altering state/goal structure does not count as valid diversity).
5. **Independent Reviewer & bidirectional corrective routing (up to 3 rounds)**:
   - An independent review agent jointly inspects the Planner spec, environment code, local checks, and all 8 live probe trajectories across three acceptance axes: `target_alignment`, `behavior_correctness` (strictly decoupling outcome class `normal / policy_stall / environment_loop` from score accuracy), and `training_readiness`.
   - Any blocking issue enforces **bidirectional routing**:
     - `route = env_builder`: The spec is sound, but implementation, interaction, termination, or verification is defective → return to the **same persistent Builder session** for bundled repair and full-package re-review.
     - `route = planner`: The spec itself is contradictory, missing a core mechanism, overloaded, or devoid of training signal → return to the Planner to revise the contract, adjust parameters, or replace the task family.
   - **Neither the Builder nor the Planner has authority to waive a failed independent review**; accepted candidates are immediately frozen into the pool, and any quota shortfall is backfilled within the same round via refill.

### 2.3 Target-Conditioned Context Refinement (TCR): Version-Aware Evidence Alignment & Bounded Experience Distillation

To repair disconnected cross-round feedback, TCR organizes the research context around explicit capability targets:

$$\underbrace{\text{Training target}}_{\text{Intended capability gain}} \longleftrightarrow \underbrace{\text{Actual training}}_{\text{Within-group RL reward dynamics}} \longleftrightarrow \underbrace{\text{Target evaluation}}_{\text{Linked dev-set performance}}$$

- **Clean three-state ledger isolation**: Using environment version numbers and generated task IDs, TCR tracks **planned**, **accepted**, and **actually trained** tasks separately (`coverage_execution.json`), preventing unlanded or superseded environment versions from polluting attribution.
- **Mandatory expected-vs.-observed reconciliation**: Before each round's plan, the Planner must declare `expected_effect` (grounded in specific target behaviors and linked dev cases). At the start of the next round, `review_previous` audits every claim against within-group RL reward distributions (`all-one / all-zero / constant-partial / mixed`, including per-branch inspection via `rl-strata`) and linked dev outcomes to diagnose whether "the edit failed to land," "training distribution missed the target," "transfer did not occur," or "regression emerged."
- **Bounded conditional experience rewriting (`experience.md`)**: Maintains a stable `capability_updates` capability map while rewriting, merging, and pruning stale entries every round so `experience.md` stays compact at roughly **800 words** (hard cap ~1,500 words / 12,000 characters) of conditional experience—strictly prohibiting bloated metric tables or append-only diaries.

### 2.4 Infrastructure & Security Sandbox Isolation (`control/sandbox.py`)

EnvOpt's open-source release applies production-grade container isolation to autonomous environment-authoring agents:

- All coding agents execute inside hardened Docker containers (`--rm --init --read-only --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=512`), mounting only `env/`, `config/`, and `notes/` as writable, masking `.service` (`ro,mode=000`), and stripping `ENVOPT_LAB_TOKEN` so coding phases cannot invoke GPU training or evaluation services without authorization.
- All model API requests route through a host-side local forwarding proxy (`127.0.0.1:8812`) so API keys are never mounted inside containers; behavior probes execute generated code inside **completely air-gapped CPU containers** that relay public model calls strictly over a restricted stdio channel (`relay_model_request`), preventing generated code from making outbound connections, inspecting benchmark source code, or contaminating the host.

## 3. Experimental Setup & Comprehensive Results

### 3.1 Benchmark Splits, Training & Baseline Configuration

Experiments span three flagship multi-turn tool-use benchmarks. Public validation splits (`public dev`) drive evolution, while hidden private test splits (`private test`) remain sealed throughout and are evaluated only on the final checkpoint (each configuration reports the mean of 3 evaluation runs):

| Benchmark | Public Val | Private Test | Task Composition & Evaluation Metric |
| :--- | :---: | :---: | :--- |
| **$\tau^2$-Bench** | 139 | 139 | 1:1 split; each half contains 25 airline + 57 retail + 57 telecom tasks; task completion rate (%) |
| **BFCL-v4 (Multi-Turn)** | 400 | 400 | 1:1 split; each half contains 100 each of Base / Long Context / Missing Function / Missing Parameter; completion rate (%) |
| **AppWorld** | 81 | 168 | Public = train minus 3 demo scenarios (27 scenarios × 3 tasks); Private = test-normal (56 scenarios × 3 tasks); TGC (%) |

- **Target policy models**: Qwen3-4B-Instruct-2507, Qwen3-8B (reasoning enabled only on 8B), and Qwen3-30B-A3B-Instruct.
- **Online GRPO configuration**: 10 rounds × 96 tasks (960 tasks total), continuous inheritance of weights and optimizer states across rounds; `rollout_batch_size=8`, `n_samples_per_prompt=8`, `lr=3e-6`, `kl_loss_coef=0.005` (fixed reference model), on 4× NVIDIA A100 GPUs.
- **Agent role configuration**: Main Planner uses Codex + GPT-6 Astra (high reasoning); TBM analysis/merging, Env Builder, and independent Reviewer use GPT-5.5 (high reasoning).
- **Baselines**: `Codex-Vanilla` (same backbone, same interfaces, same 96 tasks/round budget, without EnvOpt closed-loop controls); `Fixed-Env` (GPT-6 Astra synthesizes 20 environments × 50 tasks = 1,000 tasks once from initial dev traces, trained for 1 epoch / 125 updates / 8,000 rollouts); `AWM (3K)` and `EnvScaler (3K)` (3,000 tasks statically sampled from their respective public environment libraries, >3× task budget).

### 3.2 Main Experimental Results (Private Test Split, Table 1)

| Target Model | Method | Training Task Budget | $\tau^2$-Bench | BFCL-v4 | AppWorld | 3-Benchmark Avg ($\Delta$ vs None) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Qwen3-4B-Instruct-2507** | None (untrained) | — | 31.89 | 25.42 | 8.93 | 22.08 |
| | Codex-Vanilla | 960 (10-round dynamic) | 21.58 (-10.31) | 25.75 (+0.33) | 13.69 (+4.76) | 20.34 (-1.74) |
| | Fixed-Env | 1,000 (static) | 27.58 (-4.32) | 33.17 (+7.75) | 5.56 (-3.37) | 22.10 (+0.02) |
| | AWM (3K) | 3,000 (static) | 28.54 (-3.35) | 21.67 (-3.75) | 7.54 (-1.39) | 19.25 (-2.83) |
| | EnvScaler (3K) | 3,000 (static) | 36.69 (+4.80) | 23.92 (-1.50) | 4.76 (-4.17) | 21.79 (-0.29) |
| | **EnvOpt** | **960 (10-round dynamic)** | **50.60 (+18.71)** | **42.08 (+16.67)** | **22.22 (+13.29)** | **38.30 (+16.22)** |
| **Qwen3-8B (Reasoning)** | None (untrained) | — | 28.54 | 39.50 | 17.86 | 28.63 |
| | Codex-Vanilla | 960 (10-round dynamic) | 14.39 (-14.15) | 43.67 (+4.17) | 6.75 (-11.11) | 21.60 (-7.03) |
| | Fixed-Env | 1,000 (static) | 31.41 (+2.87) | 42.58 (+3.08) | 22.62 (+4.76) | 32.20 (+3.57) |
| | AWM (3K) | 3,000 (static) | 28.78 (+0.24) | 45.00 (+5.50) | 10.12 (-7.74) | 27.97 (-0.67) |
| | EnvScaler (3K) | 3,000 (static) | 26.38 (-2.16) | 40.42 (+0.92) | 17.66 (-0.20) | 28.15 (-0.48) |
| | **EnvOpt** | **960 (10-round dynamic)** | **37.41 (+8.87)** | **46.67 (+7.17)** | **24.01 (+6.15)** | **36.03 (+7.40)** |
| **Qwen3-30B-A3B-Instruct** | None (untrained) | — | 32.85 | 38.08 | 25.60 | 32.18 |
| | Codex-Vanilla | 960 (10-round dynamic) | 26.86 (-6.00) | 40.00 (+1.92) | 26.19 (+0.60) | 31.02 (-1.16) |
| | Fixed-Env | 1,000 (static) | 30.46 (-2.39) | 39.08 (+1.00) | **34.52 (+8.92)** | 34.69 (+2.51) |
| | AWM (3K) | 3,000 (static) | 19.66 (-13.19) | 33.92 (-4.16) | 12.70 (-12.90) | 22.09 (-10.08) |
| | EnvScaler (3K) | 3,000 (static) | 34.05 (+1.20) | 36.33 (-1.75) | 27.78 (+2.18) | 32.72 (+0.54) |
| | **EnvOpt** | **960 (10-round dynamic)** | **40.53 (+7.67)** | **43.75 (+5.67)** | 31.35 (+5.75) | **38.54 (+6.36)** |

Two empirical conclusions stand out sharply:

1. **Dynamic adaptation decisively beats 3× static scaling**: Even with over three times as many tasks as EnvOpt, AWM (3K) and EnvScaler (3K) yield near-zero average gains or substantial regressions across all scales (AWM drops -10.08 pp on 30B). While Fixed-Env achieves modest gains on 8B and 30B, it trails EnvOpt by wide margins across the board (**16.20 pp** on 4B, **3.83 pp** on 8B, and **3.85 pp** on 30B).
2. **Consistent positive gains across all sizes and benchmarks**: EnvOpt is the only method achieving **9/9 positive improvements** across 3 model scales × 3 benchmarks. Notably, it lifts the small 4B model from 22.08% to 38.30%—nearly matching the post-trained 30B model (38.54%). Across rounds, dev curves (Fig. 3) exhibit steady upward progression, whereas `Codex-Vanilla` repeatedly suffers mid-to-late-round collapse (e.g., 8B plunging to 14.39% on $\tau^2$ and 6.75% on AppWorld).

### 3.3 Process Diagnostics, Ablations & Cross-Benchmark Joint Transfer

- **Behavioral coverage & information density (Fig. 4a)**: Despite running on the weaker GPT-5.5, TBM outperforms GPT-6 Astra–driven `Codex-Vanilla` by **+18.4 pp** on task-pattern coverage and **+23.2 pp** on failure-mechanism coverage (up to **+26.6 pp / +31.9 pp** on BFCL-v4), while producing reports **12%–29% shorter**—proving that structured per-trace extraction + bounded merging + 10% incremental patching beats simply handing raw trajectories to a stronger backbone.
- **Learnable Task Rate jump (Fig. 4b)**: The fraction of tasks retaining non-zero within-group GRPO reward variance climbs from **21.4%** under `Codex-Vanilla` to **58.5%** under EnvOpt (**+37.1 pp, 2.7×**), eliminating late-round gradient starvation from all-1 / all-0 saturation.
- **Single-module ablations (Qwen3-4B, Fig. 5)**: Enabling `TBM-only`, `TCR-only`, or `IEC-only` individually already beats `Codex-Vanilla` by a clear margin (TCR strongest on $\tau^2$-Bench; TBM strongest on BFCL-v4 and AppWorld), yet full EnvOpt still surpasses the best single component on every benchmark by **+1.98 to +6.00 pp**, confirming that seeing weaknesses clearly (TBM), faithfully realizing environments (IEC), and closing versioned feedback (TCR) are mutually indispensable.
- **Cross-benchmark joint optimization & zero-feedback OOD generalization (Section 5.5, Fig. 6)**: When optimizing a **single shared environment pool** jointly across $\tau^2$, BFCL-v4, and AppWorld, EnvOpt achieves positive gains on every benchmark for both 4B and 8B (4B individual gains +4.80 to +11.31 pp, mean **+7.56 pp**; 8B individual gains +4.36 to +8.67 pp, mean **+6.58 pp**; by contrast, `Codex-Vanilla` drops below untrained on two benchmarks for 4B and averages only +3.17 pp on 8B). Crucially, the jointly trained checkpoints simultaneously improve on held-out **zero-feedback OOD benchmarks**—**ACEBench** (4B +0.56 pp / 8B +4.17 pp) and **API-Bank** (4B +5.87 pp / 8B +1.13 pp)—demonstrating transferable tool-interaction competence rather than dev-set overfitting.

## 4. Representative Repair Cases & Methodological Boundaries

### 4.1 Real Repair Trajectories for Three Classes of Environment Distortion (Appendix C.3)

1. **Repairing missing task mechanisms (Fig. 12)**: The initial environment omitted the step requiring the agent to clarify key information with the user; round-1 revision restored the clarification requirement but introduced an overly narrow surface-format restriction on valid replies; round-2 revision removed the surface-format straitjacket while preserving the core clarification requirement, protecting the training target while admitting equivalent legitimate interactions.
2. **Repairing faulty interaction termination (Fig. 13)**: In the initial version, after the agent made an irreversible mistake, the scripted user had no exit path and kept prompting endlessly in a loop; IEC review isolated and fixed the failure-exit branch without altering the original task requirements or verification criteria.
3. **Repairing verifier false positives (Fig. 14)**: The initial verifier checked only final state, awarding full credit to unauthorized out-of-scope edits; after revision, it jointly checks final state and action scope, blocking unauthorized shortcuts while preserving full credit for valid solutions.

### 4.2 Boundaries & Open Challenges

- **Domain scope**: The complete loop has thus far been validated only in tool-use environments with deterministic executable state and programmatic verification; non-deterministic open-ended deliverables such as long-form writing, visual layout, or open-ended research remain outside its direct scope (complemented by Microsoft's sister work [EvalOpt](https://arxiv.org/abs/2612.02431) on open-ended human preference evolution).
- **External feedback dependency**: The outer loop relies on a `public dev split` to supply continuous trajectory diagnostics and quantitative reward/score telemetry; in settings without an objective validation set, TCR's expected-vs.-observed reconciliation must rely on human or calibrated proxy judges.
- **Strong-model complex-ecosystem & throughput bottleneck**: On the hardest pairing—Qwen3-30B on AppWorld—EnvOpt (31.35%) slightly trails the one-shot static `Fixed-Env` baseline (34.52%), suggesting that when strong policies face intricate multi-app ecosystems, a 10-round × 96-task evolution horizon and per-round complex-environment construction throughput still leave room for improvement.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Enforce `World → Scene → Task` Single-Source-of-Truth Derivation to Eliminate Spec Drift

- **Anchored mechanism**: EnvOpt's open-source specification (`evolution/GUIDE.md`) mandates "run `setup` first to instantiate the concrete environment and lock `state_fingerprint`, then have `make_task` pick feasible targets from real entities into `data`, jointly deriving the request, user-known facts, and check logic from that single source."
- **Implementation**: When building multi-turn interactive, tool-use, or workspace benchmarks, never allow authoring agents to independently free-write `prompt`, `user_simulator_prompt`, and `verifier.py`. Consolidate core task ground truth (entity IDs, target values, authorization preconditions, immutable scope) into a single JSON/dataclass source of truth, and enforce CI checks verifying both "identical `state_fingerprint` across repeated resets with the same seed" and "strict information isolation (user simulator receives only allowlisted `user_facts`, never hidden solutions)."
- **Boundaries & pitfalls**: For real human task migrations that are not procedurally generated (such as adapting historical Office files in [EvoCowork](./evocowork.md)), even without a procedural `World`, freeze input hashes + a structured deliverable contract as the single source of truth so instruction copy and assertion scripts share one field manifest rather than drifting under separate manual edits.

### 2. Replace Subjective Static Difficulty Tiers with Multi-Policy Behavior Probes & Learnable-Zone Gates

- **Anchored mechanism**: Prior to admitting any task into training, EnvOpt runs 8 live policy probe rollouts (`behavior_probe_v1`) on a representative instance, strictly rejecting "all-cutoff" and "zero-variance reward (all-pass / all-fail / constant partial)" batches—lifting the learnable task rate from 21.4% to 58.5%—while explicitly warning that passing white-box positive tests $\neq$ solvability from public information.
- **Implementation**: Split anti-saturation benchmark admission gates into two stages: (1) **white-box + public-interface reachability verification** (confirming code logic and non-guessing information paths); and (2) **multi-tier baseline probing** (running multiple rollouts across weak, mid, and strong models). If frontier models saturate at 100%, increase realistic operational load or compositional constraints (rather than pseudo-diversity like name swaps or irrelevant distractors); if all models hit step/time cutoffs, first audit for interaction loops, undisclosed hidden rules, or task overload—never relax grading standards just to manufacture score spread.
- **Boundaries & pitfalls**: Small-sample probes (e.g., 8 rollouts) carry high variance, and EnvOpt optimizes for RL training (requiring within-group variance for a single policy), whereas benchmarks intentionally retain high-discrimination items where strong models pass reliably and weak models fail completely—so Builders should gate admission by **cross-tier model discrimination** rather than single-policy within-group variance.

### 3. Establish Bidirectional `Planner ↔ Builder ↔ Independent Reviewer` Routing with Authority Isolation

- **Anchored mechanism**: EnvOpt's IEC inner loop cleanly separates "fixing implementation code (`route=env_builder`)" from "revising specifications or difficulty knobs (`route=planner`)," sending bundled defect lists back to the persistent Builder for one-shot remediation while ensuring **neither the Builder nor the Planner can override a rejection from the independent Reviewer**.
- **Implementation**: In automated benchmark-authoring pipelines (similar to quality loops like [EnvAudit](./envaudit.md)), never let the authoring agent serve as its own acceptance reviewer, and never dump contradictory task specs onto a code-fixing agent that might silently rewrite the prompt or loosen assertions to pass checks. Classify every blocking defect explicitly by root cause: implementation deviates from spec → lock the spec and repair only code/data; spec is unsolvable, ambiguous, or missing mechanisms → route back to the design layer for explicit revision and full-package re-review.
- **Boundaries & pitfalls**: Enforce a strict retry cap (like EnvOpt's 3-round ceiling) and constrain the Reviewer against overreach (explicitly forbidding unstated stylistic preferences or irrelevant edge cases), otherwise synthesis pipelines get trapped burning tokens in low-value revision loops.

### 4. Govern Synthesis Experience & Context Bloat Using the TBM/TCR Paradigm

- **Anchored mechanism**: Through per-trace extraction + bounded hierarchical merging ($\text{fan-in} \le 10$) + 10% spot-check additive patching ($\oplus$), TBM lets a weaker model (GPT-5.5) outperform a stronger model (GPT-6 Astra) scanning raw traces (+18–23 pp higher coverage, 12%–29% shorter); TCR prevents experience decay via a versioned three-state ledger (planned / accepted / actually trained) and bounded ~800-word rewrites.
- **Implementation**: When running multi-round dataset construction or mining large pools of real production trajectories for tasks, never stuff hundreds of long transcripts into one prompt asking an LLM to "summarize patterns," and never maintain synthesis memory as an append-only log. Build a **read-only indexed raw-trajectory store + structured mechanism summaries + sampled back-checking**, track per-version coverage and difficulty shifts against target capability gaps, and actively prune obsolete rules every round.
- **Boundaries & pitfalls**: TBM's 10% uniform random spot-check works well for **recurring failure patterns**; if the objective is mining ultra-rare long-tail corner cases (<1% incidence), uniform 10% sampling risks missing them—switch to **stratified sampling by failure type or anomalous terminal state**.

### 5. Standardize Gap-Driven Iterative Synthesis & Zero-Credential Sandbox Isolation as Default Infrastructure

- **Anchored mechanism**: EnvOpt beats 3,000 statically synthesized tasks using only 960 capability-adapted tasks, optimizes three benchmarks from one shared pool, and transfers with zero feedback to ACEBench and API-Bank; in production infrastructure, `--read-only`, `--cap-drop=ALL`, air-gapped probes, and a host forwarding proxy (`127.0.0.1:8812`) guarantee zero credential exposure.
- **Implementation**: When building a new benchmark or training environment suite, first close a small end-to-end evaluation and diagnosis loop (e.g., 50–100 tasks) and expand iteratively from real observed failure distributions rather than brainstorming statically up front. Treat all LLM-generated environment and task code as **untrusted code by default**, building and probing inside network-disabled, read-only-root, zero-credential containers to prevent accidental outbound network calls or leakage from benchmark source directories.
- **Boundaries & pitfalls**: In highly complex multi-app long-horizon ecosystems (where 30B on AppWorld saw EnvOpt slightly trail `Fixed-Env`), small incremental steps can hit a per-round complexity ceiling—combine both worlds by first curating a high-depth reusable base `World` asset pool and then running closed-loop evolution at the `Scene/Task` layer.

## References & Provenance

- **Primary Paper**: [arXiv:2611.41901 — EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training](https://arxiv.org/abs/2611.41901) (2026-11 / 2026-12)
- **Open-Source Repository**: [microsoft/EnvOpt](https://github.com/microsoft/EnvOpt) (MIT License) · [Project Page](https://microsoft.github.io/EnvOpt/)
- **Series**: Microsoft Research **AgentOpt** Series (including [SkillLens](https://arxiv.org/abs/2605.23899), [SkillOpt](https://arxiv.org/abs/2605.23904), [Resource2Skill](https://arxiv.org/abs/2606.29538), **EnvOpt**, [EvalOpt](https://arxiv.org/abs/2612.02431), and [Freehand](https://arxiv.org/abs/2612.02442))
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly inspected the full HTML text of `arXiv:2611.41901` (§1–§6, Tables 1–2, Figs. 1–16 descriptions, and Appendices A–D) and verified source code and specification documents in `microsoft/EnvOpt` (`README.md`, `evolution/GUIDE.md`, `evolution/planner_guide.md`, `evolution/world_agent_guide.md`, `evolution/world_reviewer_guide.md`, `evolution/solvability_guide.md`, `evolution/finding_verification_guide.md`, `generation/contracts.py`, `generation/scoring.py`, `generation/final_verifier.py`, `control/behavior_probe.py`, `control/sandbox.py`). Note: the original `links.social` community post body was not accessed directly; all facts and figures are strictly anchored to the paper and official repository.
