---
title: 'SPADE: Self-Play in Adaptive Synthetic Executable Environments'
short_name: SPADE
year: 2026
authors: Bo Liu, Simon Yu, Yiding Jiang, Ao Qu, Andrew Zhao et al. (UW, Stanford, CMU, MIT et al.)
tags:
- Automated Synthesis Loops
- Sandbox & Runtime
- Difficulty & Anti-Saturation
category: 19-auto-benchmark
one_liner: Single-model dual-role self-play coding executable Gym state-machine environments online via hint-based regret, corpus grounding, and memory to prevent saturation.
links:
  paper: https://arxiv.org/abs/2608.19197
  code: https://github.com/spade-rl/spade
  site: https://spade-rl.github.io
  dataset: https://huggingface.co/spade-rl
---

# SPADE: Self-Play in Adaptive Synthetic Executable Environments

**English** | [中文](./spade.zh.md)

> **Executive Summary**: Agentic reinforcement learning (Agentic RL) is hitting the hard wall of **static environment-pool saturation**—even as frontier labs invest over **\$1 billion per year** building handcrafted or static synthetic environments, a frozen environment distribution halts policy progress as soon as the agent masters it, whereas unanchored LLM self-play collapses under an "Invisible Leash" and mode collapse. **SPADE** (UW, Stanford, CMU, MIT et al., `arXiv:2608.19197v3`, fully open-sourced at `github.com/spade-rl/spade`) turns **environment design itself into a learnable RL policy role**: a single shared model $\pi_\theta$ alternates between **Environment Designer (`role=D`)** and **Reasoning Agent (`role=A`)**. The Designer writes complete executable Python state machines implementing the OpenAI Gym `reset()` / `step()` interface (embedding state transitions, tool backends, and verification code) along with privileged hints $h$; the Agent plays dual arms with and without hints, feeding back **Hint-Based Regret blended with a flat difficulty plateau** to train the Designer online, paired with **pretraining corpus grounding (15K documents)** and a **cross-round environment memory buffer (200-entry FIFO)** to maintain open-ended diversity and lock onto the capability frontier. Scaled to 30B (`Qwen3-30B-A3B-Instruct-2507`), SPADE achieves an **58.3** average across eight held-out reasoning and coding benchmarks (**$+8.1$** over base and **$+5.3$** over the strongest fixed-environment baseline RLVE, with gains widening monotonically from 4B $\to$ 8B $\to$ 30B). Applied unchanged to multi-turn tool use, the same recipe lifts `BFCL v4 multi-turn` by **$+5.7$** (and **$+10.3$** at 4B) and surges `ACEBench-Agent` by **$+13.9$**, marking a paradigm leap from static task pools to a self-evolving executable world factory.

---

## 1. Research Motivation: From Static Task Banks & Single-Turn QA to Co-Evolving Code Worlds

The primary supply bottleneck in modern Agentic RL is multi-turn interactive environments equipped with verifiable rewards. SPADE pinpoints the ceiling of four existing paradigms:

1. **Handcrafted and static synthetic pools inevitably saturate**: Whether curating 400 handcrafted environments as in RLVE or generating pools offline with a frozen generator as in AWM, ScaleEnv, and TermiGen, the task distribution stays static as the learner improves. Empirically, even a static environment pool synthesized offline by the stronger `GPT-5.5` captures only **35%** of SPADE's 30B gain and peaks early around step 175.
2. **Early self-play remained confined to single-turn QA**: Methods such as AZR, R-Zero, SPIRAL, and SPICE mostly emit "prompt + terminal sparse reward" single-turn tasks, missing multi-turn state transitions $T(s' \mid s, a)$, hidden-state probing, and stateful tool side effects.
3. **Self-play without external corpus grounding inevitably collapses**: Generating tasks purely from model weights runs into an "Invisible Leash," quickly converging onto a handful of repetitive templates (in SPADE's no-corpus ablation, the model generated the exact same `RotatingMazeEnv` **41 consecutive times** between steps 290 and 312!).
4. **Purely adversarial generation breeds unsolvable junk, while purely cooperative generation breeds trivial tasks**: Classical Unsupervised Environment Design (UED / PAIRED) uses minimax regret between an antagonist and protagonist on parameterized mazes to avoid unsolvable tasks, but had never scaled to unbounded code generation.

SPADE bridges this gap by unifying **Code-as-Environment** (encoding any computable MDP as a standard `reset()`/`step()` Python class) with **privileged Hint-Based Regret requiring no separate strong antagonist**, letting one model share the exact same self-play loop across two distinct regimes: **cognitive reasoning games** and **multi-turn function-calling tool environments**.

---

## 2. End-to-End Architecture: Dual-Role Co-Evolution, Corpus Grounding & Environment Memory

Built on `slime` (SGLang inference + Megatron-LM updates + Ray orchestration, with additional `tinker` support), SPADE runs single-model dual-role joint GRPO in the following closed loop:

```text
[Pretraining Corpus C (15K docs)] ──┐                  ┌── [Cross-Round Env Memory M (Cap 200 FIFO)]
  • Games: 10K DCLM Math            │                  │     • Pos seeds: win_rate∈[0.15,0.85] high-regret Top pool
    + 5K MegaScience Science        │                  │     • Neg hints: overly easy (>0.9) / hard (<0.1) class blocklist
  • Tool Use: 15K Nemotron          ▼                  ▼
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ Role D: Environment Designer π_θ(· | C, M, skill, role=D) [Rebuilds 24 envs every k]     │
│  1. Emit full Python Gym state machine e_b (reset/step; Tool Use subclasses BaseEnv)     │
│  2. Sanitize & gate: strip Markdown fences / fix f-string \boxed{} → syntax/smoke test   │
│     (+ Tool Use: 3-seed deterministic Reset Gate + LLM solvability audit), ≤5 retries    │
│  3. Read source code to craft privileged hint h_b (Designer-only; ban answers/IDs)       │
└───────────────────────────────────────────┬──────────────────────────────────────────────┘
                                            ▼
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ Role A: Reasoning Agent π_θ(· | role=A) [Interacts up to 25 turns per valid env e_b]     │
│  • Rebuild step (offset=0): G=16 unhinted rollouts → r̄_A^(0)(e_b)                        │
│                             G=16 hinted rollouts   → r̄_A^(0)(e_b | h_b) ─► step regret   │
│  • Full training window (k steps): 16×k unhinted rollouts → window win rate w̄_win(e_b)   │
│  • episode_reward: final step clip[-1,1] only if terminated=True; timeout/trunc = 0      │
└───────────────────────────────────────────┬──────────────────────────────────────────────┘
                                            ▼
┌──────────────────────────────────────────────────────────────────────────────────────────┐
│ Delayed Joint GRPO Update (Shared Weights θ)                                             │
│  • RA advantage: per-environment group z-score normalization                             │
│  • ED delayed k-step settlement: r_D^blend = 0.6·Plateau(w̄_win) + 0.4·clip(reg/0.15,0,1) │
│    per-skill mean centering + count weighting min(N_A/N_D·k, 50) + Truncated IS (TIS)    │
│  • DAPO asymmetric clipping (ε_low=0.20, ε_high=0.28); flush old envs into Memory M      │
└──────────────────────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Code-as-Environment: Unifying Cognitive Games & Multi-Turn Tool Use Under One Gym API

- **Cognitive Reasoning Games (Games Setting)**: Six cognitive skills (mathematical reasoning, logical deduction, spatial reasoning, pattern recognition, optimization, causal inference) rotate three active skills per cycle, synthesizing 8 environments per skill (**24 environments per rebuild**), with rebuild cadence $k=4$. Each generated class self-contains hidden-state initialization and multi-step `step(action)` (parsing `\boxed{...}` actions and returning text observations, process feedback scores, and `terminated`/`truncated` flags). The `SyntheticGameEnv` runner pre-injects common libraries (`math`, `itertools`, `collections`, `numpy`) to guard against missing imports, while a code sanitizer automatically repairs the f-string `\boxed{}` brace-escaping error that affects **7.4%** of raw generations.
- **Multi-Turn Tool Use (Tool-Use Setting)**: With rebuild cadence $k=8$, each cycle samples across 10 realistic business domains (banking, retail orders, customer support tickets, telecom accounts, smart home, etc.) and 4 task variants (weighted $3{:}2{:}1{:}1$), inheriting from `ToolUseBaseEnv`. The Designer only needs to implement `reset()` (initializing backend `_state`, OpenAI Function Calling `_tools`, 3–5 sequentially revealed `_user_messages`, and state predicates `_message_criteria`), `solution()`, and `tool_*` methods; the base class uniformly handles `<tool_call>` JSON parsing/dispatch, step-wise hidden-state progression to unlock the next instruction, and deadlock-preventing feedback ("currently stuck at step $i$") whenever an agent submits `<answer>done</answer>` prematurely.

### 2.2 Orthogonal Decoupling of Corpus Grounding & Cross-Round Memory

SPADE cleanly separates **"topic breadth" from "difficulty frontier"** on the Designer's input side (Section 4.3 & `env_memory.py`):
- **Pretraining corpus $C$ drives breadth ("what to test")**: Fresh documents are resampled each rebuild as grounding seeds (10K DCLM Math + 5K MegaScience documents for Games; 15K Nemotron code and API docs for Tool Use), severing closed-loop mode collapse.
- **Environment memory $M$ tracks the frontier ("how hard to test")**: A rolling FIFO buffer capped at **200 entries** stores the first 2,000 code characters, `actor_win_rate`, `regret`, and skill tag for past environments. On each rebuild, `high_regret_seeds()` retrieves top-regret same-skill environments with `win_rate` $\in [0.15, 0.85]$ as positive few-shot seeds, while `low_quality_examples()` compiles class names of overly easy ($>0.9$) or overly hard ($<0.1$) environments into a negative avoidance list to avoid regenerating mastered or unsolvable tasks.

---

## 3. Core Algorithm: Hint-Based Regret & Anti-Collapse Joint Optimization

### 3.1 From Theoretical Minimax Regret to Production Blended Rewards

SPADE defines the raw **Hint-Based Regret** of environment $e$ as the expected return gap of the same current policy with versus without privileged hint $h$:

$$r_D(e) = \bar{r}_A(e \mid h) - \bar{r}_A(e)$$

This eliminates PAIRED's overhead of maintaining a separate strong antagonist and cleanly partitions environments into three regimes: **high positive regret** (fails unhinted, succeeds hinted $\to$ precisely on the learnable frontier), **both-high zero regret** (already mastered), and **both-low zero regret** (fails even with a hint $\to$ unsolvable or far beyond current capability). Appendix E proves that under three ideal assumptions—valid generation, hint-achievable optimality, and internalizable hinted behavior (Assumptions E.1–E.3)—any pure Nash equilibrium $(D^\circ, \pi^\circ)$ satisfies $R_{\pi^\circ}(e) = R^\star(e)$ across all valid environments with zero regret everywhere.

In finite-sample ($G=16$) and small-model (4B/8B) training, however, misleading hints can drive empirical regret negative; passing negative values directly into per-skill mean centering drags the skill mean below zero, inadvertently giving positive advantage to unsolvable zero-score junk and triggering a **junk-environment death spiral**. As verified across Section 4.1, Table 5, and the open-source modules `spade/core/utils/delayed_env_rewards.py` and `rewards.py`, production Designer rewards therefore adopt a carefully engineered **strictly non-negative blended formula**:

$$r_D^{\text{blend}}(e) = 0.6 \cdot P\!\bigl(\bar{w}_{\text{win}}(e)\bigr) + 0.4 \cdot \mathrm{clip}\!\left(\frac{\bar{r}_A^{(0)}(e \mid h) - \bar{r}_A^{(0)}(e)}{0.15},\; 0,\; 1\right)$$

$$P(w) = \begin{cases} 1.0, & w \in [0.4, 0.6], \\ \max\!\bigl(0,\, 1 - \frac{0.4 - w}{0.25}\bigr), & w < 0.4, \\ \max\!\bigl(0,\, 1 - \frac{w - 0.6}{0.25}\bigr), & w > 0.6. \end{cases}$$

Four engineering details are indispensable here: (1) **plateau locks difficulty while clipped regret selects teachability**—$P(w)$ awards 1.0 across full $k$-step window win rates in $[0.4, 0.6]$ (adjusted to $[0.2, 0.4]$ later in 4B training), ramping linearly to 0 at $w \le 0.15$ or $w \ge 0.85$; (2) **same-step regret with fixed-scale normalization**—regret strictly compares the 16 hinted vs. 16 unhinted rollouts at rebuild step `offset=0` and divides by a fixed constant `0.15` rather than batch standard deviation (preventing small-variance blowup); (3) **strict non-negativity prevents gaming**—$r_D^{\text{blend}} \ge 0$ always holds, ensuring trivial or unsolvable environments incur opportunity cost under per-skill mean centering; and (4) **delayed off-policy correction and role balancing**—because waiting $k$ steps for window win rates makes Designer trajectories off-policy, gradient updates apply Truncated Importance Sampling (`spade_delayed_tis`), scale sparse Designer trajectories by $\min(\frac{N_{\text{actor}}}{N_{\text{env}}}\cdot k,\, 50)$, and combine DAPO asymmetric clipping ($\varepsilon_{\text{low}}=0.20, \varepsilon_{\text{high}}=0.28$) with role-decoupled advantage normalization for 400-step stability.

---

## 4. Full Experiments, Ablations & Emergent Curriculum Evidence

### 4.1 Cognitive Games & Multi-Turn Tool-Use Main Results (Tables 1 & 2)

Across 4B, 8B (Thinking enabled), and 30B-A3B Qwen3 backbones trained for 400 steps, all evaluations run exclusively on **strictly held-out benchmarks**:

| Setting & Model | Benchmark Suite / Key Subsets | Base Model | Fixed-Env GRPO | Fixed-Env RLVE | **SPADE (Online Co-Evolution)** | Gain vs. Base / Best Fixed Baseline |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Games (4B)** | 8-Bench Mean (AIME'25/26, GPQA-D, LCB-v6, 4×RG-Hard) | 38.9 | 39.9 | 42.5 | **44.1** | $+5.2$ / $+1.6$ |
| **Games (8B)** | 8-Bench Mean (same suite, Thinking enabled on both roles) | 49.8 | 51.0 | 53.8 | **55.5** | $+5.7$ / $+1.7$ |
| **Games (30B-A3B)** | **8-Bench Mean** (GEM also rises 41.0 $\to$ **50.2**) | 50.2 | 51.4 | 53.0 | **58.3** | **$+8.1$** / **$+5.3$** |
| ↳ 30B Breakdown | GPQA-D / LCB-v6 / RG-Math / RG-Algo / RG-Cog | 70.4 / 43.2 / 45.0 / 18.0 / 23.0 | 70.9 / 43.7 / 48.1 / 20.3 / 24.6 | 69.8 / 42.5 / 55.8 / 24.7 / 30.9 | **75.8 / 47.3 / 63.3 / 32.1 / 37.7** | GPQA $+5.4$, LCB $+4.1$, RG $+14\text{–}18$ |
| **Tool Use (4B)** | BFCL v4 / $\tau^2$-bench / ACEBench-Agent / Mean | 22.0 / 31.0 / 48.4 / 33.8 | — | — | **32.3 / 34.8 / 57.3 / 41.4** | BFCL **$+10.3$**, ACE $+8.9$ |
| **Tool Use (8B)** | BFCL v4 / $\tau^2$-bench / ACEBench-Agent / Mean | 35.4 / 26.2 / 60.0 / 40.5 | — | — | **41.8 / 29.5 / 69.0 / 46.8** | BFCL $+6.4$, ACE $+9.0$ |
| **Tool Use (30B)** | BFCL v4 / $\tau^2$-bench / ACEBench-Agent / Mean | 49.0 / 49.0 / 62.0 / 53.3 | — | — | **54.7 / 52.6 / 75.9 / 61.1** | BFCL **$+5.7$**, ACE **$+13.9$** |

- **Cross-family transfer (Figure 16)**: Applying the identical recipe to a non-Qwen backbone (`Nemotron-30B-A3B-BF16`) lifts all four Reasoning-Gym suites above base (RG-Cog $+9.6$, RG-Algo $+9.3$, RG-Math $+2.6$, RG-Logic $+3.2$).
- **Comparison against dedicated environment-synthesis systems (Table 2)**: 30B SPADE outperforms `Agent-World-14B` (53.9 / —), `AWM-14B` (51.9 / —), `EnvScaler-8B` (41.9 / 72.5), and `AgentScaler-30B-A3B` (— / 60.0) on both BFCL v4 (54.7) and ACEBench-Agent (75.9). Appendix F.3.1 transparently notes backbone and protocol differences across prior works (e.g., BFCL v3 vs. v4 and $\tau^2$ solo mode), yet the structural generalization advantage remains unmistakable.

### 4.2 Core Ablations & Code-Level Emergent Curriculum Evidence (Tables 3, 6, 7, 8)

| 30B-A3B Games Ablation Variant | ED Training | Corpus Grounding | Env Memory | Best Step | 8-Bench Mean | GEM | Vendi/$n$ $\uparrow$ | Key Dynamics & Degradation Diagnosis |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Base Model (Untrained)** | — | — | — | — | 50.2 | 41.0 | — | Baseline |
| **SPADE (Full Closed Loop)** | ✓ | ✓ | ✓ | 303 | **58.3** | **50.2** | **0.68** | Maintains near-ceiling diversity over 400 steps; learnable-frontier share doubles $0.16 \to 0.31$ |
| **ED with EMA Learning Potential** | ✓ | ✓ | ✓ | — | 55.9 | 47.4 | — | Captures only ~70% of regret's gain; unsigned deviation conflates "always-pass" with "always-fail" |
| **2-Skill Reduced Curriculum** | ✓ | ✓ | ✓ | 399 | 53.7 | 46.0 | — | Captures only half the RG gain, proving **skill breadth** drives generalization |
| **w/o Corpus Grounding** | ✓ | ✗ | ✓ | 111 | 53.5 | 45.1 | **0.04** | Total diversity collapse (TF-IDF confirmed $0.53 \to 0.05$); 41 straight rotating mazes (steps 290–312) |
| **w/o Env Memory** | ✓ | ✓ | ✗ | 111 | 53.2 | 42.4 | 0.69 | Diversity stays intact but cannot track the difficulty frontier; peaks and decays by step 111 |
| **Static GPT-5.5 Env Pool** | ✗ | ✓ | ✗ | 175 | 53.0 | 45.6 | 0.12* | Yields only 35% of SPADE's gain; LCB-v6 regresses below base (42.6 vs. 43.2) |
| **w/o ED Training & w/o Memory** | ✗ | ✓ | ✗ | 271 | **40.5** | **26.4** | 0.70 | **Drops 9.7 points below untrained base**—breadth without difficulty co-evolution causes negative-transfer collapse |

*Note: Static pre-generated pool `Vendi/n = 0.12` per Table 8 footnote.*

**Code-level emergent curriculum evidence (Table 7 & Appendix J)**: Across all **3,310 environments** produced in the 400-step flagship run, **3,310/3,310 (100%) have unique code hashes**, spanning 2,388 distinct initial states and 1,513 seed documents. With prompt templates and corpus sampling distributions held strictly constant, RL causes the Designer to spontaneously evolve higher-quality curricula: (1) program length holds steady at **~320 lines**, hidden state at **~13 variables**, and interaction horizon increases **8.8 $\to$ 9.8 turns**—never degenerating into short toy tasks; (2) across 473 physics environments, direct disclosure of governing formulas in the initial observation plunges from **25% to 5%**; (3) discrete reward tiers per environment climb from **3.7 to 5.8** (strictly intermediate partial-credit tiers rise from **2.2 to 4.0**); and (4) qualitatively, environments evolve from narrative-heavy, read-only-variable tasks like step-0 `CarOwnershipDisputeEnv` (370 lines) to tightly gated hidden-state labs like step-384 `ThermodynamicCycleManipulationLabEnv` (376 lines), while Tool-Use step-392 `CustomerSupportTicketWorkflowEnv` reflects an emergent pattern where roughly **1/5 of environments include guarded failure paths** (locked cards, unavailable agents, rejected requests) forcing active diagnostic recovery. Simultaneously, Reasoning Agent behavior evolves from step-0 verbose front-loaded derivations that stall on format errors into step-300 ultra-concise probes (median **8 tokens**) that harvest hidden-state clues before executing a single precise synthesis.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Unify Single-Turn QA and Multi-Turn Tool Tasks Through "Code-as-Environment" Gym State Machines

- **Paper Anchor**: With one minimalist Python class contract (`reset()` / `step()`, plus `ToolUseBaseEnv` encapsulating `<tool_call>` parsing, `_state`, and `_message_criteria`), SPADE spans math/physics reasoning, hidden-state experimentation, and 10 enterprise tool-use domains—delivering simultaneous out-of-distribution gains on GPQA-D ($+5.4$), LCB-v6 ($+4.1$), and ACEBench-Agent ($+13.9$).
- **Concrete Implementation**: When building our own automated task and environment synthesis pipelines (pairing well with [Recipe for Runtime Environment Synthesis](./recipe-runtime-env-synthesis.md) and [EnvOpt](./envopt.md)), replace fragmented per-domain JSON scaffolding with a **unified executable state-machine class protocol**: (1) encapsulate state and transitions in deterministic, seedable Python classes; (2) expose `tool_*` methods automatically as OpenAI Function Schemas via a shared base class with built-in anti-deadlock step hints; and (3) pre-inject common stdlib modules in the runner alongside regex sanitizers fixing `\boxed{}` brace escaping and stray Markdown fences—lifting raw executability from 84.9% cleanly to 100%.
- **Boundaries & Pitfalls**: In-memory Python state machines excel at algorithmic, scientific, and mocked API workflows, but cannot replace real filesystems, compilers, networked services, or live OS GUIs. For real software-engineering or terminal benchmarks, pair this protocol with container sandboxes and respect the "Invisible Leash" ceiling (small-to-midsize models still struggle to zero-shot 300-line systems code cleanly).

### 2. Drive Every Self-Evolving Synthesis Loop with Both "Corpus Grounding for Breadth" and "Memory Buffers for the Frontier"—Drop Either and It Collapses

- **Paper Anchor**: Tables 3 and 8 provide decisive proof: removing corpus grounding collapses `Vendi/n` **17× (0.68 $\to$ 0.04)**, producing 41 straight rotating mazes; keeping corpus grounding while dropping memory and ED training preserves `Vendi/n = 0.70` yet crashes downstream accuracy to **40.5 (9.7 points below the untrained base)**; dropping memory alone stalls and decays at step 111.
- **Concrete Implementation**: Outfit every RL or anti-saturation benchmark synthesis engine with a dual-input scheduler: (1) an **external topic stream** sampling non-repeating seeds from high-signal heterogeneous corpora (textbooks, papers, API docs, codebases), continuously guarded by dual-embedding Vendi Score alerts (SBERT + TF-IDF/LSA); and (2) an **internal frontier memory buffer** (rolling 200–500 FIFO) storing high-discrimination/high-regret historical code snippets as positive few-shot templates alongside an explicit negative blocklist of overly easy ($>0.9$) and overly hard ($<0.1$) patterns.
- **Boundaries & Pitfalls**: Noisy web corpora (like uncurated DCLM pages such as car-ownership disputes) induce early models to fabricate pseudo-complex tasks padded with read-only narrative variables. Pre-filter seed corpora for technical/structural density and monitor *active read–write state variables* rather than raw lines of code.

### 3. Abandon Static Offline Big-Model Generation in Favor of "Online Co-Evolution + Round-Robin Skill Breadth"

- **Paper Anchor**: In Table 3, a static corpus-grounded environment pool synthesized offline by the stronger `GPT-5.5` scored only 53.0 on 30B (just 35% of SPADE's gain, saturating by step 175 and hurting LCB-v6), while a 2-skill curriculum scored only 53.7 vs. 6-skill's **58.3**—confirming that dynamically tracking the learner's frontier across broad skills outperforms one-off offline generation from a stronger model.
- **Concrete Implementation**: Shift automated benchmark refresh and post-training environment factories from "batch offline generation $\to$ frozen pool" to **periodic regeneration (every $k=4\text{–}8$ rounds or major model release) + round-robin skill rotation**: retire saturated environments ($w > 0.85$) based on current target-model win rates and mutate high-regret memory seeds into deeper hidden states, lower formula leakage (mirroring SPADE's drop from 25% to 5%), and finer partial-credit granularity.
- **Boundaries & Pitfalls**: Online self-play depends heavily on the backbone's own code-synthesis and hint-following competence—Figure 13 shows empirical regret frequently dips negative on 4B/8B models and only stays robustly positive at 30B. For smaller target models, adopt an asymmetric variant: use a stronger Designer steered by the weaker target model's regret signals (via fine-tuning or in-context evolution).

### 4. Reuse "Flat Difficulty Plateau + Clipped Hint Regret + Non-Negative Centering" to Cure Automated Synthesis Reward Drift

- **Paper Anchor**: SPADE abandons pure adversarial rewards, unsigned EMA learning potential (which loses 30% of the gain), and batch std-dev normalization in favor of `0.6·Plateau([0.4, 0.6], ramp=0.25) + 0.4·clip(regret/0.15, 0, 1)`, combining non-negative blended rewards with per-skill mean centering and delayed TIS to permanently eliminate the negative-regret junk-task spiral.
- **Concrete Implementation**: In internal automated benchmark agents (whether gradient-trained or search/evolution-based; cf. [AutoBenchmark](./autobenchmark-meta-ram.md) and [RSIBench-Infra](./rsibench-infra.md)), upgrade candidate-task scoring to a two-part objective: (1) a flat win-rate plateau targeting the sweet-spot 50% discrimination band; and (2) a clipped, fixed-scale pass-rate gap between hinted/scaffolded and unhinted runs as a teachability-and-solvability probe—never normalizing by volatile batch standard deviations.
- **Boundaries & Pitfalls**: Mean-win-rate plateaus suffer from a subtle loophole flagged explicitly in `delayed_env_rewards.py` as the **Bimodal Hack**: a generator can craft environments where half the random seeds are free wins and half are impossible, gaming a 0.50 mean win rate. Track per-environment cross-seed/cross-rollout variance `win_rate_var` alongside multi-round validation.

### 5. Guard Privileged Hints Against Answer Leakage Using "Lossy Procedural Plans + Placeholder Bans"

- **Paper Anchor**: Comments in `spade/core/hint_generator.py` warn explicitly that **"leaking concrete data values in privileged hints is the #1 failure mode"**—if a hint embeds `order_id='ORD104'` or an exact file path, the Agent copy-pastes to a full score, incentivizing the Designer to fabricate garbage environments unsolvable without leaks. Tool-Use hints therefore enforce a **Lossy Procedural Plan** using abstract `<order_id>` placeholders that still force the Agent to query tools for real parameters.
- **Concrete Implementation**: Whenever privileged hints or reasoning scaffolds are used to probe regret or difficulty during synthesis, enforce domain-tailored anti-leak templates: algorithmic hints may illuminate structural invariants without giving final answers, while tool/agent hints must strictly ban literal source constants, IDs, paths, or state strings—verified before execution by a regex cross-scan rejecting any hint containing literal entity IDs or secrets extracted from `_state`.
- **Boundaries & Pitfalls**: On smaller models, overly abstract hints can confuse the Agent and drive regret negative; mitigate variance by lowering hint-generation sampling temperature (e.g., `T=0.3`) and increasing per-environment rollout group size $G$.

---

## References & Provenance

- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry #11)
- **Primary Paper** (*SPADE: Self-Play in Adaptive Synthetic Executable Environments*, `arXiv:2608.19197v3`, initially submitted 2026-08-19 / revised 2026-08-31): <https://arxiv.org/abs/2608.19197> (Full HTML: <https://arxiv.org/html/2608.19197>)
- **Official Open-Source Repository**: <https://github.com/spade-rl/spade>
- **Project Page**: <https://spade-rl.github.io>
- **Model Weights, Grounding Corpora & Generated Environments**: <https://huggingface.co/spade-rl>
- **Verification Scope**: Performed verbatim close reading of the `arXiv:2608.19197v3` HTML full text (Sections 1–10, Algorithm 1, Tables 1–8, Figures 1–21 captions, and Appendices E–J), plus direct source-code inspection of core modules in `spade/core/` and `spade/slime/` (`env_memory.py`, `hint_generator.py`, `env_validator.py`, `envs/synthetic_game_env.py`, `envs/tool_use_base_env.py`, `utils/rewards.py`, `utils/delayed_env_rewards.py`, and `slime/spade_tis.py`).
