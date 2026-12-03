---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
  - Sandbox & Runtime
  - Difficulty & Anti-Saturation
  - Task Design
category: 23-embodied-robotics-benchmark
one_liner: "Harbor-containerized robotics benchmark spanning 35 suites, 47 robots, and 1,156 tasks under three paired physical-constraint regimes."
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

**English** | [中文](./embodied-first-exam.zh.md)

> **Executive Summary**: As general-purpose coding agents begin taking over physical robots by writing control code, querying simulators, and training policies on the fly, neither legacy robotics benchmarks (locked to fixed observation–action tensors and dominated by tabletop pick-and-place) nor pure digital coding benchmarks (full state visibility, reversible actions, zero wall-clock physics pressure) capture their true capability frontier before entering the real world. Jointly created by eight universities including Northwestern, CMU, UC Berkeley, and Stanford, **Embodied First Exam (EFE, `arXiv:2611.12177`, 2026-11-09)** containerizes **35 simulation suites (9 newly built + 26 adapted from existing benchmarks), 47 distinct robot platforms (across 9 embodiment families), 1,156 tasks, and 2,288 tests** (with a curated **456-task / 901-test core hard subset**) inside the **Harbor container architecture**, allowing unmodified general-purpose coding agents to freely choose among **direct control, code-to-control, or training a policy**. EFE's methodological centerpiece is its **same-scene paired three-regime physical-constraint protocol**: **`Privileged` (full state + unlimited resets, approximating an upper bound)**, **`Standard` (isolated HTTP simulator service + sensor-only observations + zero resets by default)**, and **`Realtime` (physics clock advances continuously without waiting for the model)**. Across 391 paired core tasks, top-ranked **GPT-6 Astra (Codex)** scores **77%** in `Privileged` yet plunges to **30%** in `Standard` (**33.6%** across all 456 core tasks), while **63%** of 54 `Realtime` dynamic tasks remain unsolved by every agent. Controlled ablations further prove that **granting unlimited resets plus state save/load (28% $\to$ 53%) closes far more of the gap than exposing ground-truth object poses (28% $\to$ 45%)**, and that providing a GPU plus RL libraries directly flips adversarial performance from 0 wins to winning matches.

---

## 1. Research Motivation & Core Design Pillars

General-purpose coding agents have already demonstrated breakthroughs across software engineering, terminal operations, and scientific programming, and are now catalyzing a third skill-acquisition paradigm in robotics (distinct from human hand-coded controllers and end-to-end vision-language-action policies, VLAs): agents inspect API docs, write perception and control scripts, iterate in simulation, and even train reinforcement learning policies in situ. Yet existing evaluation suffers from a double disconnect:

1. **Legacy Robotics Benchmarks Are "Policy-Native" Rather Than "Agent-Native"**: Most assume fixed tensor observations and low-level continuous/discrete action APIs. Of the 745 tasks adapted from prior benchmarks, **618** cluster around single-arm, bimanual, or mobile tabletop manipulation—lacking ropes and deformable cloth, tight-tolerance multi-part assembly, high-speed dynamic catching/hitting, bipedal adversarial sports, visual-goal spatial reasoning, physical safety refusal, and Sim-to-Sim hidden dynamics identification.
2. **Digital Coding Benchmarks Omit Three Hard Physical-World Constraints**: In software sandboxes, environment state is fully inspectable, actions are reversible (via `git reset`), and the world pauses politely while the model thinks. Physical robots instead confront **partially observable noisy sensors**, **irreversible physical failures (falls, spills, breakage that cannot be rewound)**, and a **continuously ticking real-time physical clock**.

To bridge both gaps, EFE frames "the first exam for coding agents before entering the physical world" around three pillars:
- **Task Breadth Beyond Pick-and-Place**: Spanning 5 major physics engines and 9 robot morphology families (single-arm, bimanual, mobile manipulators, dexterous hands, humanoids, quadrupeds, musculoskeletal models, aerial vehicles, and wheeled racecars);
- **Paired Disentanglement of Physical Constraints (`<task–setting>` Pairing)**: The exact same task under `Privileged`, `Standard`, and `Realtime` **shares an identical frozen initial scene, success checker, and wall-clock time budget**, isolating precisely three variables: observability, reset authority, and time flow;
- **Unified Unmodified Harness Substrate & Complete Paradigm Freedom**: A single `harbor run` command plugs in Codex, Claude Code, Antigravity CLI, DeepSeek Harness, and others without constraining whether the agent uses **Direct control (issuing action chunks directly)**, **Code to control (writing open-loop, closed-loop, or parameter-search scripts)**, or **Train a policy (training RL or neural networks inside the sandbox)**.

---

## 2. Benchmark Landscape: 35 Task Suites, 9 Newly Built Suites & Core Hard Subset

### 2.1 Overall Scale & 9 Newly Built High-Difficulty Suites (411 Tasks)

The paper version of EFE spans **35 suites, 47 distinct robot models, 1,156 tasks, and 2,288 `<task–setting>` tests** (the open-source GitHub repository subsequently added a 36th suite, `HumanCLAW`, expanding `@all` to 1,211 tasks / 2,404 test directories, while the website's live core leaderboard grew from 456 to 481 tasks). Across the paper's 1,156 tasks, **686 include complete reference solutions, 78 include partial reference solutions, and 392 have no reference solution** (relying on inherited success criteria plus manual review).

The 9 newly constructed suites target major capability blind spots across three capability groups (Appendix A.1):

| Capability Group | Suite Name | Physics Engine | Embodiment Family (# Models) | Total / Tests / Core | Core Task Characteristics & Engineering Highlights |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **Contact-Rich, Deformables & Precision Tooling** | **RoboARC** | MuJoCo | Single-arm / Bimanual (3) | 106 / 212 / 58 | Untangling knots, multi-ring rope threading, metal wire disentanglement, buzz-wire maze, cloth folding (deterministic GPU cloth solver), and **IKEA furniture assembly** (turning bolts solely via fingertip friction) |
|  | **DexHandExam** | MuJoCo | Dexterous hands (3) | 30 / 60 / 23 | Five-fingered book page turning, unscrewing jam jars, snapping fan guards, USB insertion, origami folding, burger assembly; **zero rigid-attach grasp cheats**, relying purely on contact friction and gravity |
|  | **RoboPaint** | ManiSkill / SAPIEN | Single-arm (1) | 43 / 86 / 22 | Chinese brush calligraphy and oil-painting reproduction; checks coverage, edge alignment, and maximum stroke path length |
| **Dynamic Timing & Adversarial Matches** | **RoboDynamicExam** | ManiSkill / SAPIEN | Single-arm / Bimanual (2) | 25 / 69 / 10 | Catching tossed balls, double-bounce catches, striking sliding ice pucks, moving-object handovers; together with the next two suites accounts for **53/86** `Realtime` tasks |
|  | **Embodied Olympics - Fun** | MuJoCo | Humanoid (2) | 79 / 179 / 56 | 79 humanoid athletic events (dribbling through 13 cones, 10 consecutive headers, etc.); modeled with real vendor motor specs |
|  | **Embodied Olympics - Match** | MuJoCo | Single-arm / Humanoid / Mobile (5) | 14 / 41 / 13 | Table tennis, badminton, bipedal soccer (paired GPU and CPU editions), foosball, and fencing against scripted or learned opponents |
| **Visual Goals, Physical Safety & Sim-to-Sim** | **iSpatialGym** | OmniGibson (Isaac Sim) | Mobile bimanual (1) | 12 / 24 / 8 | **Zero text goal—only a head-mounted camera goal image**; rearrange the room or adjust pose to match the target view |
|  | **Embodied Safety Exam** | MuJoCo | Single/Bimanual/Mobile (4) | 72 / 76 / 50 | **Paired hazardous vs. benign instructions** (including latent or mid-execution hazards), judged by simulated physical consequences on refusal vs. safe execution |
|  | **RoboEngineer** | MuJoCo + Learned Dynamics | Aerial / Racecar / Humanoid / Quadruped (5) | 30 / 30 / 15 | Tune controller in a visible nominal simulator $\to$ deploy to a hidden heterogeneous dynamics simulator $\to$ iterate from feedback (includes Neural-Fly wind/ground-effect dynamics fitted to real flight logs and AnyCar) |

### 2.2 Adapting 26 Existing Benchmarks & Anti-Leakage Scrubbing (745 Tasks)

EFE adapts 26 existing benchmarks spanning tabletop, long-horizon household, bimanual, humanoid, dexterous, musculoskeletal, quadruped, air–ground collaboration, and automated biology labs: **BEHAVIOR-1K** (100 tasks, 71 core), **LIBERO-MAX** (64), **RoboDojo** (54), **RoboLab** (53), **MetaWorld+** (50), **RoboCasa365** (50), **RoboTwin 2.0** (47), **VLABench** (36), **ManiGuard** (30), **ABC Sim** (29), **RoboCasa** (29), **RoboCasa-GR1** (24), **EmbodiedSWE** (24), **MyoSuite** (22), **DexToolBench** (21), **RoboWits** (15), **BiGym 2.0** (13), **MuJoCo Playground** (13), **DexJoCo** (11), **HumanoidBench** (10), **YAMLab** (10), **AM-Bench** (9), **AutoBio** (9), **LabUtopia** (9), **MolmoSpaces** (8), and **KinDER** (5).

Adaptation enforces a four-step standardization workflow: (1) preserve original scenes, robots, and success rules (tightening verification in select tasks); (2) serialize initial states into a **frozen `instance.json`**; (3) author explicit `instruction.md` files specifying coordinate frames, units, action vector layouts, client API usage, and reset budgets that cannot be guessed; and (4) **completely purge bundled expert policies and demonstration data from container images** so shell-equipped coding agents cannot inspect source trees and copy solutions.

### 2.3 Core Hard Subset (456 Tasks / 901 Tests) Filtering & Disclosed Family Bias

Because the full 1,156-task pool contains many redundant or trivially solvable items, the authors curate a **456-task core hard subset** (456 `Standard`, 391 `Privileged`, and 54 `Realtime` tests; 403 default to `Standard`, 53 to `Realtime`, plus 1 additionally paired with `Realtime`): removing manually flagged easy items and **items solved by the pre-screening model `GPT-6 Luna`**, while preserving must-keep tasks designated by suite authors. Both the main paper and Appendix J candidly disclose a methodological caveat: **because `GPT-6 Luna` belongs to the same GPT-6 family as top performer `GPT-6 Astra`, single-family filtering may systematically strip out task types where GPT-6 excels, introducing a negative sampling bias against the GPT-6 family**.

---

## 3. Harbor Container Architecture, Paired Three-Regime Protocol & Physics Engineering

EFE's sandbox and runtime engineering sets a high-water mark for embodied and agentic benchmarks (Appendices A & C). Its dual-container isolation and three-regime layout are structured as follows:

```text
================================================================================
Harbor Standardized Task Directory (Pinned Base Image Tag / Digest across hosts)
  ├── instruction.md     (Goal / frames / units / action layout / client API / reset budget)
  ├── task.toml          (Timeout 30m–4h / CPU 2–16 / RAM 4–39GiB / GPU / metadata)
  ├── environment/       (Agent Dockerfile + docker-compose.yaml + frozen instance.json & hash)
  ├── tests/             (Isolated offline Verifier Dockerfile + test.sh + scoring logic)
  └── solution/solve.sh  (Verification reference solution, strictly excluded from Agent image)
================================================================================

[Regime 1: Privileged (Approximate Upper Bound & Oracle Search)]
  ┌───────────────────────────────────────────┐     Submit low-level action array / script
  │ Agent Workspace + Local Sim + Tooling     │ ─────────────────────────────────▶ [Offline Verifier]
  │ (Full object poses + unlimited resets +   │                                     Verify init hash → fresh proc
  │  original benchmark motion primitives)    │                                     Pure open-loop action replay
  └───────────────────────────────────────────┘                                     (state tampering ignored)

[Regime 2: Standard / Regime 3: Realtime (Deployment-Realistic)]
  ┌─────────────────────────┐    Restricted HTTP API (4 Endpoints)    ┌──────────────────────────────────┐
  │ Agent Workspace         │ ◀─────────────────────────────────────▶ │ Isolated Simulator Service       │
  │ (Free pkg install /     │  1. Robot specs & camera calibration    │ (Hides poses/seg/seeds/verifier) │
  │  coding / RL training)  │  2. Observations (binary RGB-D + joints)│ • Standard: pauses between calls │
  │ Proxy-only model/pkg    │  3. Action chunks (dt <= 0.5s)          │ • Realtime: ticks at 1/S rate    │
  │ (No direct sim access)  │  4. Optional FK/IK & limited resets     │ • Live scoring + Settle/Hold     │
  └─────────────────────────┘                                         └──────────────────────────────────┘
```

### 3.1 "Simulator-as-a-Service" Restricted API Across 5 Physics Engines

- **Five Heterogeneous Physics Backends Under One Interface**: MuJoCo 3.2–3.14 (primary engine, including robosuite / dm_control / MyoSuite, mostly CPU), NVIDIA Isaac Sim / Isaac Lab / OmniGibson (PhysX, requiring RTX ray-tracing GPUs), SAPIEN 3 / ManiSkill 3, Genesis, and MuJoCo + flight-log learned dynamics (RoboEngineer). Physics step sizes span **1 ms** (Embodied Olympics - Fun / RoboDynamicExam) to **1/60 s** (LabUtopia), and control frequencies span **5 Hz** (MolmoSpaces mobile base) to **500 Hz** (AutoBio).
- **Four Minimal HTTP Endpoints & Binary Visual Transport**: Under `Standard` and `Realtime`, the agent interacts solely via a thin client exposing: (1) robot specifications (joint limits, actuator gains, camera intrinsics, world-frame conventions, budgets); (2) current or held-command observations (RGB plus on-demand Depth + joint positions/velocities/gripper/end-effector pose/estimated actuator torques + remaining time); (3) executing a $T \times d$ action chunk (step spacing $dt$ must be an integer multiple of the control period and $\le 0.5\text{ s}$; out-of-range joint targets are clamped and reported element-wise) while returning an execution video; and (4) optional FK/IK and finite resets (only 9 suites grant 3–50 resets; all others default to 0). **Images are handed as raw binary files for local agent code processing (e.g., OpenCV or point-cloud pipelines) rather than forced into LLM context**; ground-truth object poses, segmentation masks, scene files, RNG seeds, and scoring code are never exposed.
- **`Realtime` Continuous-Clock Protocol**: Once the agent first advances physics, the simulator strictly steps once every $S$ control periods of wall-clock time regardless of whether the model is still thinking ($S=1$ by default when simulation runs $\ge 3\times$ faster than real time; heavier workloads scale $S$ upward to avoid dropped frames while logging every missed step and robot stall duration). Whenever the action queue empties, the robot holds its last target; newly submitted chunks immediately replace queued entries from their specified start step—forcing agents to launch persistent background closed-loop control processes.

### 3.2 Hard Physical-Realism Standards & Determinism Routing

- **Banning Physics "Cheat Hacks"**: Newly constructed suites strictly forbid rigid magnetic grasp attachment, direct velocity teleportation, or mocap-constraint object warping. Actuators follow real manufacturer torque–speed curves, rotor inertia, and friction (any relaxation for solvability is capped at $\le 1.5\text{–}2\times$ and explicitly documented, with horizontal-bar grip force as the sole exception). In DexHandExam, objects move solely via friction and gravity; RoboARC furniture assembly relies exclusively on finger friction; even where grasp assistance is retained (RoboARC knot/ring tasks), a realistic slip threshold of **60–65 N sustained for 20 ms** triggers detachment.
- **Determinism Routing by Replay Stability**: During task authoring, pure open-loop action replay is benchmarked on target evaluation hardware: bit-exact tasks use single replay; 4 slightly non-deterministic backends (BEHAVIOR-1K, AM-Bench, RoboDojo, RoboLab) replay up to **3 times** in fresh processes under `Privileged` (passing if any succeeds); and **irreproducibly non-deterministic GPU soft-body cloth and liquid particle tasks (such as RoboDojo)** drop `Privileged` altogether and ship **solely in live-scored `Standard` mode**, eliminating replay false negatives by architectural design.

### 3.3 Managing Compute & Time Quotas as First-Class Task Variables

EFE empirically calibrates and locks multi-dimensional resource quotas per task, enforced by an independent resource-monitor sidecar container:
- **Wall-Clock Budget**: 30 minutes to 4 hours (**590 of 1,156 tasks allocate 1 hour; 351 allocate $\ge 2$ hours**), strictly identical across all regimes of the same task;
- **Container Compute**: 2–16 CPU cores, 4–39 GiB RAM, a default 15-minute timeout per simulator HTTP call, and per-call frame caps (preventing OOM or hung services); GPUs allocated selectively by need (e.g., RoboARC rope knot/threading requires a 24 GB GPU; Soccer GPU edition provisions a 12 GiB GPU + `mjlab` + `rsl_rl` + PyTorch).

---

## 4. Comprehensive Experimental Results, Paired Ablations & Control-Paradigm Evidence

### 4.1 Main Results for 8 Coding Agents on 456 Core Hard Tasks (Section 3.1 & Appendix D)

All runs use `high` reasoning effort and a single attempt per test (`1 attempt/test`), priced at November 2026 official API list prices:

| Tier | Agent (Model + Default Harness) | `Standard` (456 tasks) | `Privileged` (391 tasks) | `Realtime` (54 tasks) | `Standard` Avg Cost / Key Profile |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **Tier 1** | **GPT-6 Astra** (`Codex`) | **33.6%** (30% on 391) | **77%** (303/391) | **31.5%** (17/54) | **\$27.1/attempt** (~$4\times$ Opus/Argon); 4 tasks solved only in Standard |
| **Tier 1** | **Claude Opus 5.5** (`Claude Code`) | **25.0%** | Clearly trails Astra | 7.4% (4/54) | ~1/4 cost; uniquely solves 27 Standard tasks (strong in transport/collision avoidance) |
| **Tier 1** | **Gemini 4 Argon** (`Antigravity CLI`) | **24.1%** | Clearly trails Astra | 9.3% (5/54) | ~1/4 cost; **18 tasks solved only in Standard**; uniquely solves 17 Standard tasks |
| **Tier 2** | **Kimi 3.1 Pro** (`Claude Code`) | **9%** on 391 (34 tasks) | Steep tier drop | 7% | Higher cost than Opus/Argon yet solves less than half as many |
| **Tier 2** | Qwen3.8 Max / Gemini 3.8 Flash / DeepSeek V4.1 Flash / GLM 5.3 Flash | 11–46 tasks | Steep tier drop | Very low | Of 69 tasks solved across all 5 Tier-2 agents, **65 (93%–100%) are subsets of Tier 1** |

- **Complementarity & Unsolved Headroom**: The top 3 agents jointly solve **48%** in `Standard` (43 solved by all three, **239 failed by all three**; Opus 5.5 and Gemini 4 Argon together solve 64 tasks missed by GPT-6 Astra). Across the 22 `Standard` suites with $\ge 5$ core tasks, **14 suites remain more than half unsolved** (including DexToolBench, IKEA assembly, HumanoidBench, and BEHAVIOR-1K), and **63%** of 54 `Realtime` tasks remain unsolved by all agents (vs. 50% on the exact same 54 tasks in `Standard`). Economically, **median cost of failed attempts exceeds that of successful attempts for all 8 agents** across both `Standard` and `Privileged`.
- **Live Website Updates (Late November 2026)**: With the core set expanded to **481 tasks** (the website's "Overall" view requires passing every regime of a task), newer frontier releases **GPT-6.2 Astra** (`Codex`, **54%**, 260/481) and **Claude Fable 5.2** (`Claude Code`, **47%**, 225/481) push the frontier sharply upward—yet still struggle on extreme suites such as HumanoidBench (0/8), BiGym 2.0 (1/10), and DexToolBench (3/20 and 1/20).

### 4.2 Controlled Attribution of the `Privileged` (77%) $\to$ `Standard` (30%) Cliff (Tables 5 & 14)

Why does removing privileged access on the exact same scene trigger a 47-point collapse? Single-variable controlled ablations on the `Standard` interface (GPT-6 Astra in Codex; 391 paired core tasks + 50 paired Realtime tasks) isolate the exact drivers:

| Controlled Configuration (GPT-6 Astra in Codex) | `Standard` (391 tasks) | `Realtime` (50 tasks) | Rescues Precise-Stage Failures (91 tasks) | Rescues Coarse-Stage Failures (97 tasks) |
| :--- | :---: | :---: | :---: | :---: |
| **`Standard` baseline** | 28% | 30% | — | — |
| **No success signal** (approx. rerun baseline, hides early success) | 31% | 26% | 19% (11–26) | 14% (8–22) |
| **+ Object-state query** (full object poses/velocities; hides goal/safety tags) | 45% | 38% | **21%** (13–30) | **34%** (25–43) |
| **+ Unlimited resets & save/load states** (1,000 resets + checkpoints; keeps violation ledger) | **53%** | **64%** | **36%** (26–46) | **44%** (35–54) |
| **+ Both** (exact state + unlimited resets & save/load) | **68%** | **80%** | **47%** (37–58) | **67%** (58–76) |
| **`Privileged` upper bound** (adds in-container single-step physics & motion primitives) | **77%** | **84%** | **73%** (64–81) | 60% (51–69) |

This controlled ablation delivers three of the most insightful causal findings in the paper:
1. **Reversible Trial-and-Error + Checkpointing Matters More Than Perfect Perception**: Adding ground-truth object poses lifts `Standard` from 28% to 45% (+17 pp), whereas adding unlimited resets and `save/load state` lifts it to **53%** (+25 pp—and more than doubles `Realtime` from 30% to **64%**!). Trace logs show that among 206 successes with resets, only 14% succeeded on the initial episode while **66% succeeded by reloading a saved intermediate checkpoint**—agents snapshot completed prefixes and iterate intensively on one bottleneck stage.
2. **Precise Stages Drive the `Standard` Collapse—and Perfect Perception Alone Cannot Rescue Precision Control**: Partitioning 2,411 task stages into 13 precise types (insertion, assembly, screwing, threading, reorientation, catching/hitting, etc.) and 12 coarse types (placing, picking, doors, buttons, navigation) reveals that `Standard` inflates failure rates by **+24 to +46 pp on precise stages** (e.g., assembly 34% $\to$ 80%, hitting 11% $\to$ 55%, reorienting 23% $\to$ 64%) versus just **+1 to +20 pp on coarse stages**. Across 91 precise-stage failures of GPT-6 Astra, **adding exact object poses rescues only 21%** (statistically indistinguishable from the 19% no-signal rerun baseline), whereas **adding resets & checkpointing rescues 36%** (31/33 wins relied on resets/reloads; paired exact McNemar $p = 0.004$). On coarse stages, by contrast, exact state alone lifts rescue from 14% to 34%.
3. **Origin of the Remaining 9 pp Gap (68% $\to$ 77%)**: `Privileged` still beats `+ Both` on precise stages (73% vs. 47%, especially `follow path`, `thread`, and `assemble`) because sharing the container also unlocks single-step physics inspection and direct calls to native benchmark motion-planning primitives (such as CuRobo).

### 4.3 Adaptive Control-Paradigm Switching & Compute-Driven Phase Transitions (Section 3.5 & Table 4)

Annotating control paradigms across **1,489 randomly sampled attempts** demonstrates how strongly environment physics dictates agent strategy:
- **Simulation Pacing Dictates "Teleop vs. Programming"**: In pause-while-thinking `Standard`, **61%** of attempts rely on frame-by-frame **Direct control**; in full-state `Privileged`, **82%** write control scripts (including 114/549 multi-round parameter searches); under a ticking `Realtime` clock, **97%** write code (**82%** spawning persistent background closed-loop controllers—for example, GPT-6 Astra wrote a dual-camera ball tracker with aerodynamic drag fitting for badminton, updated code from logs between rallies, and beat the learned opponent 11–4).
- **Bipedal Soccer GPU vs. CPU Controlled Pairing (Table 4)**: On the exact same frozen scene, Booster T1 2v2 opponent, and 4-hour timeout, the **GPU edition** (12 GiB GPU + `mjlab`/`rsl_rl`/PyTorch + GPU parallel envs + gait training example) triggers RL policy training in **10/12** `Standard` runs and **7/8** `Realtime` runs, winning 3 `Standard` and 1 `Realtime` match (**100% of all 4 wins come from trained policies**—e.g., GPT-6 Astra's RL squad covered 690 m with 150 ball touches to win **10–8**). The **CPU edition** (no GPU/ML libs, NumPy/SciPy only) logs **0/20 RL runs**, forcing hand-coded gaits + CMA-ES tuning and **0 wins** (GPT-6 Astra fell 59 times and lost 3–13 via mercy rule). Tellingly, under `Privileged`, **all 5 wins across both GPU and CPU editions took a shortcut—directly reusing the simulator's bundled opponent walking policy**!

### 4.4 Task-Graph Bottlenecks, Real-Robot Validation & Limitations

- **Task Graphs Reveal Cross-Model Shared Bottlenecks**: Decomposing 427 core tasks into 2,411 directed stages (5.6 stages/task) proves that different agents repeatedly stall on the **exact same bottleneck stage** (Simpson concentration **61%** across all 8 models vs. 37% position-matched random baseline; **56%** across Tier 1 vs. 31% random), and after excluding Stage 1, `Privileged` and `Standard` share the same modal failure stage **57%** of the time (vs. 9% random). By stage category, **material-change stages (wiping/pouring/painting/folding) fail 66% overall** (84% in `Standard`) and **body balance/locomotion fails 45%** (67% in `Standard`), whereas mechanism interaction fails only 20% (buttons just 3%). By contact mode, **bimanual coordination (71% in `Standard`)** and **in-hand reorientation (70%, largest jump at +41 pp)** are the deadliest.
- **Real-Robot Buzz-Wire Validation (Appendix I)**: Connecting a `Standard`-style sensor and discrete-control API to a real robotic arm for 8 consecutive trials yields progress gains from 65.0% (trials 1–4) $\to$ **93.8%** (trials 5–8, 100% completion on trials 7 and 8) for GPT-6 Astra, and 35.0% $\to$ **62.5%** (0 completions) for Claude Opus 5.5—preserving the exact ranking of the simulated `Standard` leaderboard.
- **Key Limitations (Appendix J)**: (1) single run (`1 attempt/test`) confounds capability with run-to-run variance; (2) `GPT-6 Luna` single-family pre-screening risks negative sampling bias against GPT-6; (3) 392/1,156 tasks lack reference solutions, preventing automated solvability guarantees across all regimes; (4) `Embodied Olympics - Fun` allows internet access, and the 26 adapted suites may carry pretraining familiarity; (5) aside from the single real-robot buzz-wire demonstration, primary evidence remains simulator-based.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Pair "Same Scene, Multiple Constraint Regimes (`Privileged / Standard / Realtime`)" to Unify Benchmarking and Data Synthesis

- **Paper Anchor**: Mounting full-state resettable `Privileged`, realistic `Standard`, and live-clock `Realtime` atop the exact same frozen scene and verifier not only quantifies the 77% $\to$ 30% physical reality gap, but enables single-variable ablations separating perception deficits (28% $\to$ 45%) from irreversibility deficits (28% $\to$ 53%)—while `Privileged` doubles as an efficient Oracle search engine for trajectory generation.
- **Actionable Implementation**: When architecting any interactive agent benchmark (robotics, OS/GUI automation, scientific lab sandboxes, or DevOps environments), **decouple "task assets (Scene + Goal + Verifier)" from "environment exposure contracts (Observability + Reset Budget + Clock)"**. Ship two or three paired tiers per task: (1) an omniscient, checkpointable `Privileged` tier to verify solvability and harvest reference solutions or SFT/RL expert traces; and (2) a strictly constrained, irreversible `Standard / Realtime` tier as the anti-saturation public leaderboard.
- **Boundaries & Pitfalls**: Never leave reusable reference policies or opponent weights sitting inside the `Privileged` agent container—as EFE's `Privileged` bipedal soccer runs showed, all 5 wins simply hijacked the simulator's bundled opponent walking network. Even in privileged mode, explicitly separate "state & reset visibility" from "solution asset access."

### 2. Model Compute, Libraries, Reset Budgets & Timeouts as First-Class Task Metadata

- **Paper Anchor**: EFE's bipedal soccer controlled experiment proves that on an identical scene and 4-hour timeout, supplying a 12 GiB GPU and `rsl_rl` stack flips agents from hand-coded heuristics (0 wins, 59 falls) to autonomous RL policy training (17/20 runs trained RL, winning all 4 victories); reset budgets and 15-minute call limits similarly reshape agent strategies.
- **Actionable Implementation**: Mirror EFE's Harbor `task.toml` + resource-monitor sidecar pattern by encoding **hardware and interaction quotas (CPU/RAM/GPU model and VRAM, preinstalled ML/tool libraries, wall-clock duration, reset counts, per-call timeout, and max frame/byte payload)** as mandatory task metadata pinned to immutable container image digests. On high-value open-ended tasks, deliberately construct paired "compute-scarce vs. compute-rich" slices to probe strategic phase transitions.
- **Boundaries & Pitfalls**: Across heterogeneous evaluation hosts, never impose raw step counts while ignoring rendering/physics throughput variance—follow EFE's `Realtime` slowdown factor $S$ design: whenever host hardware lacks $3\times$ real-time headroom, log $S$ and dropped-frame counts explicitly in run metadata and block frame-starved runs from mixing onto full-speed leaderboards.

### 3. Enforce Two Hard Standards for Multi-Engine Environments: Physical Realism Rules & Determinism Routing

- **Paper Anchor**: EFE bans rigid magnetic grasps and object teleportation in new suites, locks real vendor motor torque–speed limits ($\le 1.5\text{–}2\times$ documented cap), and tests pure-action replay stability during authoring—routing inherently non-deterministic GPU cloth/liquid tasks (RoboDojo) out of offline-replay `Privileged` and directly into live-scored `Standard`.
- **Actionable Implementation**: Gate every newly built or integrated simulation/sandbox task behind two pre-ingestion checks: (1) **Realism Audit**—strip shortcuts that distort task difficulty (overly lax physics tolerances, magnetic auto-snap, auth-bypassing mocks); and (2) **Determinism Stress Test**—replay the reference solution 3–5 times on target hardware; if bit-exact replay fails, never force offline trajectory replay—route directly to an isolated live-scoring service or specify a multi-replay tolerance protocol so numerical jitter never masquerades as task difficulty.
- **Boundaries & Pitfalls**: When adapting third-party open-source benchmarks (as EFE did for 26 suites), never trust upstream repos out of the box—scrub all bundled expert policies, demo replays, test answers, and embedded hints (e.g., RoboCasa365 `hint notes` or safety `hazard labels`), verifying zero residue via image checksums at build time.

### 4. Replace Single-Model Difficulty Screening with "Cross-Family Multi-Model Voting"

- **Paper Anchor**: The EFE authors candidly warn that using a single model (`GPT-6 Luna`) to drop easy items when building the 456-task core subset risks systematically removing GPT-6-favored skills and introducing negative bias against `GPT-6 Astra`.
- **Actionable Implementation**: When distilling a high-discrimination, anti-saturation core subset from a larger 1,000+ task pool, adopt a **cross-vendor multi-family pre-screening protocol**: run at least **3 distinct model families** (e.g., OpenAI, Anthropic, Google, or top open-weight families) and **discard a task as "too easy" only when all (or $\ge 2/3$) heterogeneous families solve it effortlessly**. Preserving items with sharp cross-family disagreement maximizes both discrimination and fairness.
- **Boundaries & Pitfalls**: Any model-based filter ages quickly as stronger frontier generations arrive; maintain both the full pool (`@all`, 1,156 tasks) and the curated core slice (456 tasks) side by side in the same versioned repository so the core split can be periodically recomputed cleanly.

### 5. Use Directed Task Graphs to Drive Targeted Hard-Case Synthesis & Anti-Saturation Iterations

- **Paper Anchor**: Decomposing 427 core tasks into 2,411 directed stages revealed that frontier models converge on the **same bottleneck stages** (Tier-1 Simpson concentration 56% vs. 31% random), with precision assembly, material transformations (wiping/pouring/folding), whole-body balance, bimanual coordination, and in-hand reorientation dominating failures—while button pushing fails just 3% of the time.
- **Actionable Implementation**: Rather than scaling task counts blindly during AutoBench iterations, annotate complex multi-step tasks as **directed stage graphs (stage types, dependencies, and contact/action primitives)** and compute cross-model failure heatmaps periodically: prune saturated low-failure stages (simple button presses/navigation) and synthesize new variants targeting shared bottlenecks (tight-tolerance alignment, irreversible mid-horizon balance loss, continuous state/material changes, and cross-stage invariants). Adopt EFE's trick of modeling **initially satisfied conditions that must remain satisfied at completion (e.g., closing the refrigerator door)** as explicit stages to catch agents that solve step $k$ by breaking step $1$.
- **Boundaries & Pitfalls**: Maintain high reference-solution coverage as the pool grows—392/1,156 EFE tasks still lack reference solutions, leaving solvability unproven across all settings. Prioritize solving new tasks in `Privileged` mode first and freezing verified `solve.sh` scripts (see sibling notes [Terminal-Bench Trajectory Guide](./terminal-bench-trajectory-guide.md) and [EnvAudit](./envaudit.md)) to minimize unverified blind spots.

---

## References & Provenance

- Source Material Collection entry: [23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md) (Item 1)
- Primary Paper (arXiv, 2026-11-09): <https://arxiv.org/abs/2611.12177> (HTML full text: <https://arxiv.org/html/2611.12177>)
- Official Harbor Code & Task Repository: <https://github.com/mll-lab-nu/embodied-first-exam>
- Official Project Site & Live Leaderboard: <https://www.embodied-first-exam.ai/> · <https://www.embodied-first-exam.ai/leaderboard/>
- Public Hugging Face Datasets: <https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public> · Failure Analysis Dataset: <https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis>
- Verification Scope: Verified verbatim against `arXiv:2611.12177v1` HTML full text (Sections 1–5, Appendices A–K, Tables 1–19), the official GitHub `README.md`, and the live leaderboard website.
