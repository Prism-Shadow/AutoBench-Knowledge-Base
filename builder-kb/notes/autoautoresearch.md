---
title: '(auto)²-research: SoTA on Karpathy''s NanoChat Benchmark'
short_name: AutoAutoResearch (rekursiv.ai)
year: 2026
authors: rekursiv.ai (Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon)
tags:
- Multi-Agent & Experiment Orchestration
- Automated Synthesis Loops
category: 20-auto-research
one_liner: Open-source multi-agent wave-research stack running 6,164 experiments over 3 days with a 15k epistemic graph to set NanoChat SoTA.
links:
  code: https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat
  blog: https://rekursiv.ai/blog/autoautoresearch/
---

# (auto)²-research: SoTA on Karpathy's NanoChat Benchmark

**English** | [中文](./autoautoresearch.zh.md)

> **Executive Summary**: Published by rekursiv.ai in September 2026, **(auto)²-research (auto-autoresearch)** is a landmark engineering study in multi-agent autonomous research orchestration (Meta-Harness) and epistemic experiment memory. Confronting AI agents that possess deep technical knowledge yet struggle to judge what matters most (wryly dubbed *Intern Savants*), the team moved beyond single-agent linear tuning and open-sourced an Apache-2.0 four-part research stack—epistemic knowledge-graph database **`Trackinizer`**, composable ML experiment substrate **`Priml`**, pure-Python type-safe config inheritance library **`Configgle`**, and self-mutating tree-structured coding agent **`sagent`**—organized into 2-hour wave loops where **each wave both climbs the training-recipe frontier and rewrites the next wave's research instructions, permission boundaries, and handoff protocols**. Over 3 days, the system executed **6,164 experiments** and accumulated **15,099 graph nodes**, pushing 10-seed mean validation BPB on Karpathy's single-B200 300-second NanoChat benchmark to **0.887791** (decisively surpassing prior reported 0.90154–0.91087 records). For benchmark and dataset builders, its lessons on **runnable recipe handoffs, proxy-hardware budget scaling, preserving negative results to revisit failed implementations, meta-workflow evolution, and bottleneck postmortems** offer immediate practical leverage.

## Motivation: The "Intern Savants" Organization Problem & Wave Meta-Harness

### Why Does Single-Agent Autonomous Research Quickly Hit a Wall?

The authors frame current frontier AI agents with a resonant organizational metaphor: they behave like **"intern savants"**—brimming with encyclopedic code and theoretical knowledge, yet lacking global research taste to judge what is worth pursuing right now. Relying on a single agent iterating linearly rapidly hits four failure modes:
1. **Redundant Work & Forgotten Lessons**: After context compaction or session restarts, later attempts repeatedly rerun already-refuted ideas;
2. **Non-Executable Handoffs**: Even with rich natural-language summaries, the next agent must reconstruct code and configs from scratch, silently introducing drift;
3. **Local Optima & Premature Direction Kill-Off**: A sound hypothesis gets permanently blacklisted merely because its first rough implementation underperformed;
4. **Rigid Workflows**: Agents rarely reflect on process failures in their own timeouts, permissions, job scheduling, or publishing latency.

### Core Design of (auto)²-research: Dual-Layer Loop + Standing on Qualified Shoulders

Centered on **Karpathy's NanoChat** benchmark (single-B200 300-second budgeted training minimizing validation Bits-Per-Byte $\downarrow$), the team engineered a **two-layer evolutionary Meta-Harness operating in 2-hour waves**:
- **Inner Loop (Scientific Search)**: Within a tight 5-minute end-to-end training loop, every lever—data shards, document ordering, tokenizer, model architecture, learned N-gram memory, optimizers, and custom Triton kernels—is open to modification, and every hypothesis must survive full end-to-end training;
- **Outer Loop (Meta-Campaign)**: At the close of each wave, the system not only hands independently qualified recipes forward to 6 parallel campaigns in the next wave, but an AI meta-coordinator also audits historical session logs to **directly rewrite the next wave's research brief, permission boundaries, cutoff decision logic, and publishing contract**.

The system's activity curve (Figure 3b) revealed an intriguing **phase shift**: early AI scientists fired massive bursts of parallel experiments for breadth; as failed attempts accumulated in the graph and cheap wins dried up, agents spontaneously slowed launch frequency, spending more time reading historical graph context and designing deeper architectural and kernel breakthroughs.

## Open-Source Four-Layer Infrastructure Stack & Multi-Agent Wave Orchestration

rekursiv.ai open-sourced the entire infrastructure stack powering this experiment factory under Apache-2.0, cleanly separating concerns across four composable layers that function as a "research operating system":

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  Meta-Coordinator (Cross-Wave Meta-Orchestration + Human Strategic Steering)│
│  · Independently audits matched 3-seed panels → grants Qualified (no backdate)│
│  · Packages runnable recipe + failure history + revised prompts → 6 parallel│
│    campaigns in the next wave                                              │
└────────────────────────────────────┬───────────────────────────────────────┘
                                     ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  sagent (Tree-Recursive Multi-Model Coding Agent; hot model/compaction     │
│          switching; unified cross-provider USD budget cap)                 │
│   ┌──────────────┐      ┌───────────────┐      ┌────────────────────────┐  │
│   │Lead Scientist│ ──▶  │  Integrator   │ ──▶  │    Evidence Worker     │  │
│   │Research Intent│     │Shared Pkg+GPU │      │Impl Checks+Evidence Pnl│  │
│   └──────┬───────┘      └───────┬───────┘      └───────────┬────────────┘  │
└──────────┼──────────────────────┼──────────────────────────┼───────────────┘
           └──────────────────────┼──────────────────────────┘
                                  ▼  (Collaborate via Trackinizer Room & API)
┌─────────────────────────────────┴──────────────────────────────────────────┐
│  Trackinizer (Epistemic Knowledge Graph DB: Postgres/PGlite + FastAPI,     │
│               3 core tables: inquiries / edges / change_log)               │
│  · Unified Inquiry abstraction → Issue (work) + Artifact (Exp/Belief/Code) │
│  · Time-ordered directed edges: produces / supersedes / narrows / requires │
└─────────────────────────────────┬──────────────────────────────────────────┘
                                  ▼  (Experiment Config & Execution Substrate)
┌─────────────────────────────────┴──────────────────────────────────────────┐
│  Configgle (Pure-Python dataclass factory `Fig`, type-safe inheritance)    │
│  Priml     (Modular ML A/B base: model/optim/loss/metrics/data/train+bus)  │
└────────────────────────────────────────────────────────────────────────────┘
```

### Core Engineering Mechanisms of the Four Open-Source Components

1. **`Trackinizer` (Epistemic Knowledge-Graph Database)**:
   - Intentionally minimal at its core: Postgres (or lightweight PGlite) + FastAPI over just **three core tables (`inquiries`, `edges`, `change_log`)**, sustaining **15,099 nodes** of high-concurrency reads and writes across 3 days.
   - **Unified Type Contract**: Everything inherits from `Inquiry`, branching into `Issue` (tracked work items with priority, validation status, and dependency edges) and `Artifact` (outputs and knowledge objects: `Experiment`, `Belief`, `Paper`, `CodeChange`, `WebSearch`, `WebResult`, `AgentSession`). Because work and knowledge share one base class, a single set of time-ordered directed edges (`produces`/`produced_by`, `supersedes`/`superseded_by`, `narrows`/`narrowed_by`, `requires`/`required_by`, `proves`/`proved_by`, `favors`/`favored_by`) natively expresses both "work produced experiment" and "experiment refutes belief and spawns new work," eliminating knowledge silos.
2. **`Priml` (Composable ML A/B Testing Substrate)**:
   - Modularizes model blocks, optimizers, losses, metrics, math utilities, training loops, data pipelines, and inference helpers, passing open parameters downward through a `kwargs_bus`. Every agent evolves incrementally on a single shared base—eradicating the classic anti-pattern where every agent forks `train.py` into unreproducible private scripts.
3. **`Configgle` (Type-Safe Hierarchical Config Inheritance)**:
   - Replaces brittle YAML composition with pure-Python mutable dataclass factories (`Fig` and `@autofig`) verified across three static type checkers (`ty`, `basedpyright`, `pyrefly`).
   - Child experiments invoke the parent factory and override only the delta (e.g., `cfg = exp000(); cfg.channels_in = 512; return cfg`), materializing the exact object graph via `cfg.make()`. This delivers what the authors repeatedly highlight as a **"runnable handoff (not merely a readable prose report)"**—any incoming researcher reproduces the parent in one command and changes only the target variable.
4. **`sagent` (Self-Mutating, Tree-Recursive Multi-Model Coding Agent)**:
   - Automatically backgrounds long-running commands and supports mid-session hot-switching of provider, model, reasoning effort, and context compaction (e.g., a coordinator can remotely instruct a child agent via `AgentSend` to switch models and re-compact).
   - **Tree-Structured Rather Than Star-Structured Coordination**: Any spawned sub-agent can recursively spawn further sub-agents and exchange peer messages via `AgentSend` (noting that Claude Code Agent Teams are flat single-level, while Codex and Gemini lack peer messaging).
   - Converts costs across Anthropic, OpenAI, Google, and self-hosted models into unified USD accounting with a hard tree-wide `--max-budget-usd N` cap.

### Multi-Role Division, Structured Artifacts & the 90-Minute Trigram Relay

Across multiple waves, the team divided research among four roles—**Lead Scientist, Integrator, Evidence Worker, and Independent Coordinator** (contrasted against Solo runs)—coordinating inside Trackinizer campaign rooms and persisting four mandatory structured record types:
- **Research Intent**: Explicitly states the parent recipe, proposed delta, predicted outcome, control baseline, and **"what to do next if this experiment fails"**;
- **Implementation & Evidence Artifacts**: Captures source commit, static/CPU checks, job receipts, raw log pointers, per-seed metrics, and wall times—strictly separating preliminary results from independently qualified results;
- **Experiment & Belief**: Binds experiment configs/outcomes to higher-level scientific beliefs via supporting/refuting edges;
- **Campaign Handoff**: Summarizes the current best recipe, all refuted directions, open questions, and panels awaiting review.

**Textbook Cross-Role Relay — The 90-Minute Trigram Turnaround (Figure 4, 2026-09-07 UTC)**:
1. **First Narrow-Projection Failure**: Trying to add Trigram memory on top of an already-working Bigram recipe via a narrow projection scored 0.9751 on seed 42, losing to its 0.9686 parent despite comparable step counts. **The Evidence Worker preserved the code and negative result intact, explicitly scoping the refutation to "only this narrow-projection implementation, not trigram memory as a direction."**
2. **Cross-History Synthesis by Lead Scientist**: Reading this failure alongside an earlier "narrow-projection Bigram failure," the Lead Scientist hypothesized that the bottleneck was the narrow projection itself rather than trigram context, and proposed a **full-width, projection-free Trigram** on top of a newly regularized parent.
3. **Self-Checked Handoff Across Role Boundaries**: The Evidence Worker implemented and verified causal lookup, zero initialization, and optimizer parameter routing (while explicitly observing *"Passing CPU checks is not a GPU quality result"*); the Lead approved and handed off to the Integrator to merge into the shared package and launch GPU runs.
4. **3/3 Matched-Seed Sweep**: After an encouraging first seed, two additional matched seeds confirmed a clean sweep (mean **0.96343 → 0.95987**), compiled by the Evidence Worker into a complete evidence panel with receipts and raw logs.
5. **Independent Qualification & 6-Way Parallel Launch**: The Coordinator independently verified the 3-seed panel and granted Qualified (**never backdating timestamps**); between `04:48:22` and `04:49:31`—within 90 minutes of the turnaround—the recipe plus its failure history was dispatched as a shared starting point to **6 fresh parallel campaigns**, each **initializing weights from scratch** (inheriting recipes and knowledge, never training checkpoints).

### Low-Cost Proxy-Hardware Search + Target-Hardware Migration (Proxy-to-Target Scaling)

Although official scoring runs on expensive single-GPU **NVIDIA B200 (300 s)**, empirical calibration showed that **single-GPU H200 for 525 s** closely matches B200 300 s in effective optimization steps. Consequently, the first **2.5 days** of large-scale search ran on cheaper H200 clusters, with only the final **0.5 day** spent migrating and fine-tuning on B200—yielding tight agreement between `exp022` (H200 525 s, 10 seeds: **0.887457**) and `exp024` (B200 300 s, 10 seeds: **0.887791**).

## NanoChat 6,164-Experiment Recipe Evolution & Comprehensive Results

### Karpathy NanoChat Leaderboard Comparison (Single B200, 300 s Budgeted Training, BPB $\downarrow$)

| System / Team | Mean Validation BPB $\downarrow$ | Evaluation Notes |
| :--- | :---: | :--- |
| Recursive | 0.91087 | Publicly reported reference |
| Aster | 0.90980 | Publicly reported reference |
| Hiloop | 0.90160 | Publicly reported reference |
| Hyra (Tencent Hunyuan) | 0.90154 | Publicly reported reference |
| **rekursiv.ai (`exp024`)** | **0.887791** | **10-seed (42–51) mean; 6,164 experiments & 15,099 graph nodes over 3 days** |

### Cumulative Recipe Ladder (`exp000` → `exp024`) & Empirical Proof of Proxy-Budget Reversal

`priml/baselines/nanochat/README.md` publishes 25 reproducible checkpoints from baseline to final SoTA. Running the exact same ladder across **H200 300 s** (an under-budgeted proxy) and **H200 525 s** (step-matched to B200) exposes a striking construction insight:

| Checkpoint | Core Delta Over Parent | H200 300 s Mean BPB ($\Delta$) | H200 525 s Mean BPB ($\Delta$) | B200 300 s Mean BPB |
| :--- | :--- | :---: | :---: | :---: |
| `exp000` | 8-layer Karpathy baseline (measured on FA3; now FA4 default) | 1.005432 (—) | 0.973908 (—) | — |
| `exp005` | Wider 5-layer topology + larger microbatch | 0.988665 (-0.014056) | 0.961005 (-0.011777) | — |
| `exp006` | Input Bigram embedding memory | 0.969540 (-0.019125) | 0.957160 (-0.003845) | — |
| `exp007` | Input Trigram embedding + dedicated optimizer group | 0.960311 (-0.009229) | 0.949300 (-0.007860) | — |
| `exp008` | Expanded memory table capacity + LR schedule update | 0.956233 (-0.004078) | 0.938595 (-0.010705) | — |
| **`exp009`** | **Return to 8 layers + native BF16 weights** | **0.962389 (`+0.006156` regression!)** | **0.934975 (`-0.003620` gain!)** | — |
| `exp011` | Residual/output-head gating + two-layer pooling | 0.955083 (-0.006834) | 0.927435 (-0.007430) | — |
| `exp012` | Expand to 14 training shards (excluding val shard 7) | 0.955053 (-0.000030) | 0.927194 (-0.000241) | — |
| `exp013` | Per-layer hashed N-gram values + optimizer schedule rework | 0.946772 (-0.008281) | 0.910094 (-0.017100) | — |
| `exp014` | Non-uniform FFN expansion (capacity shifted toward final global attention) | 0.943577 (-0.003195) | 0.907300 (-0.002794) | — |
| `exp015` | Slight width trim + row-wise RMSProp (1 FP32 second moment per row) | 0.935564 (-0.008013) | 0.906465 (-0.000835) | — |
| `exp017` | Fused QK/RoPE kernel + persistent FP32 N-gram grad accumulation | 0.931969 (-0.003136) | 0.903610 (-0.002598) | — |
| **`exp018`** | **Wider model + larger microbatch** | **0.936150 (`+0.004181` regression!)** | **0.900618 (`-0.002992` gain!)** | — |
| `exp019` | Prior-layer attention input reuse + donor-original doc front-loading | 0.932429 (-0.003721) | 0.897725 (-0.002893) | — |
| `exp020` | 16K Unigram tokenizer + byte-matched reference eval | 0.930738 (-0.001691) | 0.894827 (-0.002898) | — |
| `exp021` | Sparse table updates + known-softcap-bound Saved-LSE loss kernel | 0.923441 (-0.007297) | 0.888283 (-0.006544) | — |
| `exp022` | Zero-initialized memory tables (10 seeds: 42–51) | 0.922382 (-0.001059) | **0.887457** (-0.000826) | — |
| `exp023` | Swap in ConvexTok 16K vocab (same-node control 0.888754) | 0.925462 (—) | 0.890578 (—) | — |
| **`exp024`** | **`exp022` migrated to B200 300 s budget (10 seeds: 42–51)** | — | — | **0.887791** |

> **Key Finding**: At both `exp009` (deepening back to 8 layers) and `exp018` (widening + larger microbatch), searching under an unaligned H200 300 s proxy made both breakthroughs look like **clear regressions** (+0.006156 and +0.004181) that would have been killed immediately. Only once the proxy budget was calibrated to H200 525 s to match B200 step counts did both structural leaps reveal their true gains (-0.003620 and -0.002992).

### Core Discoveries Across Four Search Axes (The Good, The Bad, and The Beautiful)

1. **Data Pipeline: The Largest Single Lever Was Corpus Supply, Not Kernels**
   - When early B200 runs completed more steps yet degraded validation BPB, the Lead Scientist read the learning curves and suspected small-corpus repetition overfitting (even while initially defaulting toward widening the model); human intervention escalated data supply to top priority. Holding backend, width, and batch size fixed, simply doubling training shards from 7 to 14 (explicitly excluding validation `shard 7` against leakage) slashed BPB from **0.96140 to 0.92088**.
   - Final data recipe: 14 of 15 ClimbMix shards reordered via `donor-original` (front-loading 490 documents, beating rewritten variants); a **16,384-vocab Unigram16k** tokenizer fit strictly on training text; training packing buffer shrunk from 1,000 to 256 (decoupled from eval packing).
   - **Filtering Reversal Lesson**: Light data filtering helped on earlier H200 search recipes but hurt once migrated to B200 recipes—proving data-filtering heuristics depend strongly on recipe and step-count regime and must never be frozen blindly.
2. **Capacity Allocation & Hyperparameter Scaling: Spending Compute Where It Counts**
   - Under a tight 5-minute budget, uniform widening failed, and **mid-training depth growth** lost across the board to full-depth controls—the transition phase burns wall time and perturbs optimization trajectories, and "subtracting transition time post-hoc" cannot recover unattained validation quality.
   - What truly worked was **non-uniform capacity allocation**: concentrating FFN channels toward the final global-attention layers alongside 256-token local windows, batch size 96 ($96 \times 2{,}048 = 196{,}608$ tokens/step), scaling FFN input-projection learning rates by $\sqrt{4 \times \text{model\_width} / \text{hidden\_width}}$ across uneven widths with a 1.25× multiplier on dual FFN projections, and applying square-root batch scaling to token embeddings, LM head, value embeddings, and N-gram tables when moving from batch 64 to 96.
   - **Non-Additivity of Combinations**: RoPE frequency scaling and non-zero LR tail each won independently, yet their combination yielded less than their linear sum (0.95830 → 0.95787) while still beating both singletons—proving combinations must always be re-tested end-to-end.
3. **Learned N-Gram Memory & Sparse Optimizer Engineering**
   - Bigram memory sharply cut BPB (0.98840 → 0.96913), a dedicated regularized optimizer group for million-bucket context tables (leaving token embeddings un-decayed) pushed it to 0.96707, and full-width Trigram brought it to 0.95987.
   - Making million-entry sparse lookup fast required hardware-software co-design: fused lookup/gating/attention-value mixing kernels, persistent FP32 gradient buffers, **one FP32 second moment per row** (drastically shrinking optimizer memory), single-warp active-row bitmap zeroing, single-warp sparse RMSProp updates, and **eager moment decay** (aging second moments even for untouched rows, 0.89219 → 0.89059).
4. **Custom Execution Kernels & Loss Reformulation**
   - Exploiting the known upper bound of logit softcapping eliminated standard cross-entropy's per-token max reduction; paired with Saved-LSE backward probability recomputation (reducing large FP32 intermediate retention) and single-rounded FP32 gradients, 3-seed mean dropped **0.89053 → 0.88979**; CUDA Graphs plus fused QK-Norm/RoPE cut **0.89952 → 0.89840**.
   - Low-level compiler hazard: on H200, PyTorch 2.11 + Triton 3.6 triggered indexing bugs on 16K-vocab matmuls that could **silently emit all-zero logits during evaluation**; the team explicitly routed those matmuls through ATen inside compiled models while preserving CUDA Graphs and fused attention/N-gram kernels.

## Meta-Campaign Self-Evolution Evidence, Counterintuitive Lessons & Limitations

### Five Controlled Empirical Rewrites of Meta-Campaign Prompts & Workflows

| Rewrite Axis | Original Failure Mode Exposed | Revised Meta-Instruction / Protocol | Empirical Effect & Candid Reflection |
| :--- | :--- | :--- | :--- |
| **Explicit Permissions** | One researcher assumed only hyperparameter edits were allowed, not new model components. | Subsequent briefs explicitly authorized adding custom modules. | Within minutes of unblocking, submitted hashed-bigram: initial panel dropped 0.98543 → 0.97990, later reaching 0.97110. |
| **Feasibility Cutoff Decisions** | Several agents treated minute 105 as a rigid mechanical stop line. | Reframed as a dynamic check: "is remaining time enough for staging + training + eval + logging?" | Recovered 4 additional clean, on-time experiments (none beat incumbent, but broadened information coverage). |
| **GPU Backfill & Command Batching** | Vague guidance to "keep GPUs busy" lacked concrete actions. | Instructed agents to check vetted ready jobs before long waits and batch compatible logging commands. | Produced 43 multi-tag batched commands (vs. 0 and 3 in controls) and raised accepted jobs to 106 (vs. 99/92), **yet did not yield the best final score**. |
| **Runtime Parameter Tracing** | Config overrides silently failed to propagate while runs proceeded anyway. | Mandated end-to-end parameter tracing from factory → override → consuming op. | Caught duplicate optimizer ownership, mismatched iteration/coefficient plumbing, and overturned 1 false-negative rejection (4 newly released runs all lost to baseline, proving rigor $\neq$ instant BPB drop). |
| **Publish Ownership & Receipt Recovery** | Async job receipts were dropped or duplicated, with high publish latency. | Assigned dedicated owner for parse check + atomic publish + readback check; switched to receipt-first recovery. | Moving publishing from Integrator to Analyst cut median publish latency from **187 s to 142 s** and reduced duplicates—**yet that campaign submitted fewer jobs, ended with a worse score**, and still could not prevent a later service outage from stranding 35 panels. |

### Four Striking Organizational & Systems Bottlenecks (Keep Humans in the Loop)

1. **Neither Throughput nor Team Size Predicts Scientific Breakthroughs**: In one wave, the Trigram team running **65 jobs** outperformed a Solo agent running **112 jobs**; in a later comparison, Solo won both net delta and final score; a 2-agent squad hit 0.95610, outperforming more expensive larger teams. **Running more experiments, adding more agents, or shaving local latency does not automatically produce better endpoints.**
2. **Frequent Forced Context Resets Are No Silver Bullet**: Among 16 researchers forced to reset context every 30 minutes, **15 still triggered context compaction**—meanwhile persistent long-session researchers kept delivering valid experiments right through compaction.
3. **Coordinator Queue Latency Became a Hidden Bottleneck**: Reviewing 48 launched campaigns revealed that a coordinator service outage left **35 completed evidence panels stranded awaiting qualification**, with one candidate waiting **49.7 minutes** from its final run to formal qualification. GPU utilization fluctuated wildly from **8.80% to 68.14%** across workflows (median job turnaround 6.00–6.37 minutes).
4. **Inherited-Recipe Availability Severely Confounded Policy Comparisons**: In a retrieval-policy comparison cohort, **how early a branch received an already-qualified upstream recipe explained 97.79%–100% of control-relative improvement area**! Getting a better handoff earlier is fundamentally different from discovering better ideas on one's own.

### Applicability Boundaries & Method Limitations

- **Reliance on Cheap, Fast Scalar Feedback**: NanoChat yields an unambiguous continuous metric (BPB) in 5 minutes; translating wave search and matched 3-seed panels to multi-hour evaluations or subjective multi-rubric open-ended domains sharply multiplies compute cost;
- **Humans Remain Essential in the Loop**: Setting high-level research priority (e.g., pivoting from widening to expanding training shards), configuring team topologies, and recovering crashed coordinator services still depended on human intervention;
- **Limited Comparisons Preclude Universal Rankings**: The authors explicitly caution that small per-branch sample sizes, differing provider stacks, human steering, and early peer-summary exposure preclude claiming universal superiority for any single model or team shape.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Prose Handoffs with Runnable Recipe Inheritance (`Configgle` Pattern) for Iterative Benchmark Assets
- **Anchoring Evidence**: rekursiv.ai distilled 6,164 experiments over 3 days into a clean, reproducible `exp000`–`exp024` inheritance tree not by asking agents to read multi-thousand-word prose summaries, but by expressing every recipe as a pure-Python `Configgle` factory (`cfg = exp012(); cfg.foo = bar`) pinned to SHA-256-verified data sources.
- **Implementation Guidance**: In automated synthesis loops, multi-version benchmark maintenance, or synthetic environment evolution, encode every task's generation recipe (seed sources, prompt templates, base container image, pinned dependencies, perturbation operators, resource quotas, and verifier config) as a **type-safe hierarchical configuration factory**. Each iteration inherits from the last qualified recipe and overrides only explicit deltas, guaranteeing **one-command reproducibility, clean diffs, and exact rollbacks**.
- **Applicability & Pitfalls**: Breaking upgrades in the shared substrate (such as `exp000` moving from FlashAttention-3 to FlashAttention-4) silently shift inherited historical recipes—pin substrate versions or tag immutable snapshots to prevent quiet drift.

### 2. Persist Negative Synthesis Results in an Epistemic Graph (`Trackinizer` Pattern) So One Bad Attempt Never Kills a Good Direction
- **Anchoring Evidence**: When narrow-projection Trigram failed initially (0.9751 vs. 0.9686), preserving both code and negative result with the scoped annotation *"refutes narrow projection only"* enabled the Lead Scientist to pair it with an earlier narrow-projection Bigram failure and ship full-width Trigram (0.95987) within 90 minutes, seeding 6 new campaigns.
- **Implementation Guidance**: Inside multi-round automated benchmark/environment synthesis frameworks (combining naturally with disk-backed long-term memory in [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md)), maintain a structured **synthesis epistemic graph** linking `Construct Hypothesis (Issue) → Generator Script (CodeChange) → Probes & Audits (Experiment) → Valid/Refuted Conclusion (Belief)` with directed support/refute edges. Mandate an **attribution tier on every failure (environment build error / weak implementation defect / invalid construct)** so later builder agents never permanently blacklist a fertile task family over one botched container config or weak test suite.
- **Applicability & Pitfalls**: Once graphs scale past thousands of nodes, stale negative records can drown agents or breed conservatism—build 2-hop parent-scoped retrieval and active `superseded_by` pruning into the graph layer.

### 3. Guard Proxy-to-Target Scaling Against Proxy Time-Horizon Mismatch & Filtering Reversal
- **Anchoring Evidence**: Scaling H200 525 s to proxy B200 300 s saved massive flagship GPU spend, yet `exp009` and `exp018` showed **complete sign reversal** (regressing instead of improving) under an unaligned H200 300 s proxy, while light data filtering helped on H200 and hurt on B200.
- **Implementation Guidance**: Whenever using smaller models, cheaper sandboxes, or shorter timeouts as proxies to screen candidate benchmark tasks or synthesize RL training pools, first run a **Proxy Calibration Study** aligning the governing scaling variable (effective reasoning turns, context depth, or optimization steps—not naive wall-clock seconds). Always re-verify proxy-derived filtering rules, thresholds, and difficulty tiers on a small target-model/target-hardware slice before locking them in.
- **Applicability & Pitfalls**: Not every capability dimension admits a linear proxy—emergent long-horizon planning or hardware-specific numerical edges may never appear in low-tier proxies, requiring early spot checks on the real target setup.

### 4. In Meta-Harness Evolution, Make Permission Boundaries Explicit, Budgets Dynamic, and Resist Blind Scaling or Hard Resets
- **Anchoring Evidence**: One explicit sentence authorizing custom modules unlocked hashed-bigram within minutes; switching from fixed cutoffs to feasibility-aware stopping recovered 4 clean runs; meanwhile, larger teams, higher job counts (112 vs. 65), and forced 30-minute context resets (15/16 still compacted) failed to deliver better breakthroughs.
- **Implementation Guidance**: When authoring orchestration prompts for a Multi-Agent Benchmark Builder:
  1. **Explicitly allowlist every permissible lever** (installing packages, writing custom verifiers, pulling raw grounding corpora) so conservative models do not self-censor;
  2. **Preserve contiguous deep-reasoning windows** via persistent sessions backed by structured disk/graph memory rather than frequent hard context wipes;
  3. **Invest exploration budget in heterogeneous hypotheses and close reading of failure history**, not raw concurrency or headcount inflation.
- **Applicability & Pitfalls**: Feasibility-based cutoff rules rely on reasonably accurate duration estimates per task build + probe; pair them with a lightweight rolling latency estimator and graceful wind-down buffer to prevent end-of-window stranding.

### 5. Enforce Dedicated SLAs on Qualification/Coordinator Nodes & Preserve High-Leverage Human Steering Hooks
- **Anchoring Evidence**: Coordinator outages stranded 35 completed panels across 48 campaigns with qualification waits up to 49.7 minutes, starving downstream 6-way waves—while the single largest breakthrough (-0.04 BPB by doubling training shards) stemmed from human strategic redirection after inspecting learning curves.
- **Implementation Guidance**: Never build ultra-fast task generators wired into an unmonitored single-point qualification coordinator; equip the coordinator queue with **backlog alerts, timeout failover, and idempotent receipt-first recovery**. Simultaneously expose explicit **human priority-injection hooks** so experts can pivot macro-directions (e.g., broadening source corpora or switching task substrates) whenever automated waves plateau on micro-tweaks.
- **Applicability & Pitfalls**: Log every human intervention as an explicit event node in the epistemic graph (mirroring the authors' candid attribution caveats) so post-hoc audits never confuse human breakthroughs with autonomous algorithmic gains.

## References & Provenance

- **Official Technical Blog (Full Deep Read)**: [(auto)²-research: SoTA on Karpathy's NanoChat Benchmark (rekursiv.ai, 2026-09-14)](https://rekursiv.ai/blog/autoautoresearch/)
- **NanoChat Full Experiment Recipes, Repro Commands & 25-Checkpoint Table**: [`rekursiv-ai/priml/priml/baselines/nanochat`](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat)
- **Four Open-Source Infrastructure Repositories (All Apache-2.0)**: [`trackinizer`](https://github.com/rekursiv-ai/trackinizer) · [`priml`](https://github.com/rekursiv-ai/priml) · [`configgle`](https://github.com/rekursiv-ai/configgle) · [`sagent`](https://github.com/rekursiv-ai/sagent)
- **Source Collection Backlink**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md)
- **Verification Scope**: Directly read the full official blog and all comparison tables, all 25 checkpoints across three hardware budgets in `priml/baselines/nanochat/README.md`, and the architecture documentation across all four official repositories (`trackinizer`, `priml`, `configgle`, `sagent`).
