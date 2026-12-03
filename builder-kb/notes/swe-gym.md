---
title: Training Software Engineering Agents and Verifiers with SWE-Gym
short_name: SWE-Gym
year: 2025
authors: UC Berkeley, UIUC, CMU, Apple (Jiayi Pan, Xingyao Wang, Graham Neubig, Navdeep Jaitly, Heng Ji, Alane Suhr, Yizhe Zhang et al.)
tags:
  - Sandbox & Runtime
  - Behavioral Probing & Filtering
  - Ground Truth & Reference Solutions
category: 06-code-benchmark
one_liner: 2,438 zero-overlap prebuilt Docker coding environments demonstrating anti-bias environment curation, per-instance capping, and compute scaling laws.
links:
  paper: https://arxiv.org/abs/2412.21139
  code: https://github.com/SWE-Gym/SWE-Gym
  dataset: https://huggingface.co/SWE-Gym
---

# Training Software Engineering Agents and Verifiers with SWE-Gym

**English** | [中文](./swe-gym.zh.md)

> **Executive Summary**: Published at **ICML 2025** by UC Berkeley, UIUC, CMU, and Apple, SWE-Gym is the first open-source training environment for software engineering agents that simultaneously combines **real repository-level complexity, pre-installed executable dependencies, and expert unit-test reward signals**. Investing roughly **200 human hours** and **10,000 CPU core-hours**, the team built **2,438 prebuilt Docker task environments (6 TB total)** from **11 open-source Python repositories** having strictly zero overlap with SWE-Bench, alongside open-sourcing **SWE-Gym Raw (358 repos / 64,689 tasks)** and the rapid-iteration subset **SWE-Gym Lite (230 tasks in the paper; 234 tasks noted in the GitHub README)**. Across a general-purpose ReAct harness (OpenHands CodeActAgent 2.1) and a specialized workflow harness (MoatlessTools), the paper systematically charts three core paths: (1) rejection-sampling fine-tuning (RFT) on just **491** execution-filtered teacher trajectories lifts `Qwen2.5-Coder-Instruct-32B` on SWE-Bench Verified from **7.0% to 20.6%**; (2) teacher-free online self-improvement introduces **Per-Instance Capping** to cure long-tail easy-task bias while exposing naive on-policy RFT policy collapse in open-ended action spaces (15.3% → 8.7%); and (3) training outcome-supervised verifiers (ORMs) from unit-test labels enables Best@K test-time scaling that pushes an open-weight 32B model to **32.0% on SWE-Bench Verified / 26.0% on Lite**. Additionally, the official repository flags a critical security warning: original images contain a **`SWE-bench #465`-style Git history leakage shortcut** that must be scrubbed before training or evaluation.

## 1. Motivation & Core Problem: Why SWE Agents Remained Trapped in "Closed Models + Prompt Engineering"

Around 2024, chat alignment (RLHF), mathematical reasoning (GSM-8K / MATH), and web navigation had already transitioned from prompt engineering to post-training (SFT/RL) and test-time scaling via executable environments and reward signals. Software engineering (SWE) agents alone remained heavily tethered to closed frontier APIs (GPT-4 / Claude) paired with hand-engineered workflows.

Surveying 7 mainstream code datasets (Table 1), the authors pinpoint the missing piece—**no open dataset simultaneously offered Repository-Level Complexity, Pre-Installed Executable Environments, and Real Developer Tasks for training**:

| Dataset / Split | Repo-Level Complexity | Prebuilt Executable Env | Real Developer Tasks | Total Instances | Usable for Training |
| :--- | :---: | :---: | :---: | :---: | :---: |
| CodeFeedback | No | No | Yes | 66,383 | 66,383 |
| APPS / HumanEval / MBPP | No | Yes | Yes | 10,000 / 164 / 974 | 5,000 / 0 / 374 |
| R2E | Yes | Yes | No (synthetic) | 246 | 0 |
| SWE-Bench (train) | Yes | No (static git patches only) | Yes | 19,008 | 19,008 |
| SWE-Bench (test) | Yes | Yes | Yes | 2,294 | 0 |
| **SWE-Gym Raw** | **Yes** | **No** | **Yes** | **64,689** | **64,689** |
| **SWE-Gym (Main)** | **Yes** | **Yes** | **Yes** | **2,438** | **2,438** |

Although SWE-Bench's training split offers 19,008 instances, it supplies only static git diffs without interaction trajectories, executable containers, or test feedback, restricting learning to static imitation. APPS, HumanEval, and MBPP contain isolated algorithmic puzzles incapable of representing multi-thousand-file localization, compilation, and regression verification. R2E holds only 246 synthetic instances divorced from organic development distributions. SWE-Gym therefore aims to construct a **fully open-source, real-repository training bedrock with zero repository overlap against SWE-Bench and deterministic execution rewards**.

## 2. Three-Tier SWE-Gym Asset Architecture and Anti-Bias Environment Pipeline

### 2.1 Four-Stage End-to-End Construction Funnel

Extending SWE-Bench's collection harness, SWE-Gym executes a four-stage data and container curation pipeline:

```text
Stage 1: Decontaminated Repository Screening (SEART GitHub Search)
  • Criteria: Python repos created before 2022-07-01, Stars > 500, LOC >= 300,
    PRs > 500, Contributors > 100
  • Strictly excludes all 12 repositories used in SWE-Bench test (zero repo leakage)
  • Output: 358 high-quality open-source Python repositories
         │
         ▼
Stage 2: Raw Issue / PR Extraction → SWE-Gym Raw
  • Reuses SWE-Bench extraction scripts linking Issue text + repo snapshot +
    unit-test patch + gold diff
  • Output: 64,689 raw instances (>3x SWE-Bench train size, ~10x repos; no envs)
         │
         ▼
Stage 3: 11 Curated Repos + Version Grouping + Manual Dependency Setup (Anti-Survivor Bias)
  • Selects 11 high-yield representative repos: pandas, moto, MONAI, mypy, dask,
    dvc, conan, pydantic, hydra, bokeh, modin
  • Generalized version parser reads pyproject.toml / git tags to group instances by
    release version and share environment recipes
  • Invests ~200 human hours auditing historical requirements.txt / CI scripts / docs
    to hand-configure complex historical dependencies
         │
         ▼
Stage 4: Unit-Test Execution Validation + Image Freezing + Lite Filtering
  • Spends ~10,000 CPU core-hours running SWE-Bench validation: gold patch must
    strictly pass more unit tests than baseline
  • Freezes 2,438 prebuilt Docker images (6 TB total: xingyaoww/sweb.eval.x86_64.*)
  • Applies SWE-Bench Lite filters (single-file patches, drop underspecified issues /
    overly complex diffs / error-message-only tests) → SWE-Gym Lite (230 / 234 tasks)
```

### 2.2 Why Spend 200 Human Hours Hand-Configuring Environments? Contrast with Nebius Auto-Dropping (Appendix A)

Appendix A (Table 5) provides a revealing engineering comparison against two contemporaneous systems:
- **Lingma SWE-GPT (Ma et al., 2024; 72B)**: Trained on ~90K static PRs across 4K repositories (akin to `SWE-Gym Raw`). Lacking executable unit tests, it falls back on hand-crafted heuristics such as text/location similarity to gold patches for trajectory filtering, achieving 30.2% on SWE-Bench Verified (22.0% Lite); weights are open while data and pipeline remain closed;
- **Nebius (Badertdinov et al. & Golubev et al., 2024; 72B)**: Also builds executable GitHub environments, but applies **fully automated generic install scripts and silently discards any instance that fails setup**, collecting 6,415 instances (>1.5× SWE-Gym) and training a 72B policy + verifier (with lookahead search) on 80,036 trajectories to hit 40.6% Verified (environments open, models closed).

SWE-Gym highlights an easily overlooked Builder trap: **running generic install scripts and discarding failures systematically skews the corpus toward lightweight toy repositories with minimal dependencies, purging industrially critical libraries like `pandas` and `MONAI` whose historical builds are gnarly**. Investing 200 human hours preserves authentic difficulty—explaining how SWE-Gym's fully open 32B model trained on tiny trajectory budgets (491 policy + 2,636 verifier trajectories) matches or beats a 72B heuristic-filtered baseline (32.0% vs. 30.2% Verified; 26.0% vs. 22.0% Lite).

### 2.3 Dataset Statistics and Difficulty Profile (Table 2)

Mean statistics comparing SWE-Gym against SWE-Bench Test splits (SWE-Bench figures in parentheses):

| Category | Metric | SWE-Gym (vs. SWE-Bench Test) | SWE-Gym Lite (vs. SWE-Bench Lite) |
| :--- | :--- | :---: | :---: |
| **Scale** | Instances / Repositories | 2,438 (2,294) / 11 (12) | 230* (300) / 11 (12) |
| **Issue Text** | Mean words | 239.8 (195.1) | 186.2 (175.9) |
| **Codebase Size** | Mean non-test files / LOC | 971.2 (2,944.2) / 340,675 (363,728) | 818.8 (2,988.5) / 340,626 (377,562) |
| **Gold Patch Complexity** | Mean lines / files / functions edited | **69.8** (32.8) / **2.5** (1.7) / **4.1** (3.0) | 10.6 (10.1) / 1.0 (1.0) / 1.4 (1.34) |
| **Test Suite Scale** | Mean Fail-to-Pass / Total tests | **10.0** (9.0) / **760.8** (132.5) | 2.04 (3.5) / 99.9 (85.2) |

> *Note: The paper text and Table 2 report **230 tasks** in SWE-Gym Lite, whereas the official GitHub README lists **234 tasks** (due to a minor dataset revision); always pin exact Hugging Face revisions when reproducing or carving validation splits.*

Two structural traits merit Builder attention:
1. **Heavy-Tailed Repository Skew**: `pandas-dev/pandas` alone accounts for nearly **1/3** of all instances, whereas `bokeh/bokeh` represents roughly **1%**;
2. **Substantially Harder Core Tasks**: Gold patches edit **2.1×** as many lines as SWE-Bench Test (69.8 vs. 32.8) under **5.7×** as many tests (760.8 vs. 132.5). Empirically, `gpt-4o-2024-08-06` at $t=0$ (30/50 turns) solves just **8.26%** (19/230) on SWE-Gym Lite and **4.55%–7.71%** on the full set, while `claude-3-5-sonnet-20241022` solves **29.1%** (67/230) on Lite (Table 10). Furthermore, because frontier models typically cost over **\$1** per task attempt, the authors carved out single-file SWE-Gym Lite specifically to support rapid experimentation.

## 3. Dual-Scaffold Training, Per-Instance Capping, and Training/Inference Scaling

Across one shared backbone family (`Qwen-2.5-Coder-Instruct` 7B / 14B / 32B), SWE-Gym compares a **general-purpose ReAct scaffold (OpenHands CodeActAgent 2.1)** against a **specialized workflow scaffold (MoatlessTools)** and charts scaling laws at both training and inference time.

### 3.1 General-Purpose Scaffold RFT and Long-Horizon Self-Play Collapse (Section 4.2 & Table 3)

Inside OpenHands (equipped with bash shell and file editor, browser disabled, inference cap 100 turns or 32k context), the team sampled 6,048 trajectories from `gpt-4o-2024-08-06` and `claude-3-5-sonnet-20241022` across temperatures ($t \in \{0, 0.2, 0.3, 0.4, 0.5, 0.8, 1\}$) and turn limits (30 / 50 turns; Table 8). Unit-test filtering retained **491 successful trajectories** ($D_2$: mean 39.9 messages / ~19 turns / 18,578.5 tokens, median 15,999 tokens; the 5,557 failed trajectories averaged 17,218.3 tokens). Full-parameter fine-tuning via `torchtune` (lr `1e-4`, 5 epochs, global batch size 8, 32k context, 2–8× H100 80G) delivers dramatic zero-shot gains ($t=0$):

| Eval Split | Model Size | Empty Patch (%): Zero-shot → FT | Stuck in Loop (%): Zero-shot → FT | Avg. Turns: Zero-shot → FT | Resolve Rate (%): Zero-shot → FT ($\Delta$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **SWE-Bench Lite** (300) | 7B | 40.3 → 29.7 (-10.7) | 47.0 → 31.0 (-16.0) | 20.3 → 22.2 | 1.0 → **10.0** (+9.0) |
| **SWE-Bench Lite** (300) | 14B | 49.7 → 18.1 (-31.6) | 31.7 → 27.1 (-4.6) | 23.2 → 21.4 | 2.7 → **12.7** (+10.0) |
| **SWE-Bench Lite** (300) | 32B | 27.0 → 18.1 (-8.9) | 16.7 → 18.1 (+1.5) | 15.5 → 29.3 | 3.0 → **15.3** (+12.3) |
| **SWE-Bench Verified** (500) | 7B | 45.8 → 33.8 (-12.0) | 39.6 → 21.0 (-18.6) | 21.9 → 35.3 | 1.8 → **10.6** (+8.8) |
| **SWE-Bench Verified** (500) | 14B | 44.9 → 14.5 (-30.4) | 32.1 → 21.3 (-10.7) | 25.5 → 30.1 | 4.0 → **16.4** (+12.4) |
| **SWE-Bench Verified** (500) | 32B | 9.5 → 13.8 (+4.3) | 29.4 → 23.8 (-5.6) | 24.6 → 31.6 | 7.0 → **20.6** (+13.6) |

- **Cures Two Open-Model Failure Modes**: Dramatically slashes "Empty Patch" and "Stuck in Loop" (identical actions for 3 consecutive turns) rates—dropping 14B Verified empty patches by 30.4 pp and 7B loop rates by 18.6 pp;
- **Critical Negative Result (On-Policy RFT Collapse)**: Sampling 6 rollouts per task ($t=0.5$) from the fine-tuned 32B model yielded **868 on-policy successful trajectories**; mixing them with the 491 teacher trajectories and re-training the 32B base caused SWE-Bench Lite performance to **plunge from 15.3% down to 8.7%**. In open-ended long-horizon action spaces, naive RFT with noisy self-sampled trajectories degrades policy quality, requiring genuine online RL (e.g., PPO/GRPO; the official README notes that follow-up **Sky-RL** lifted OpenHands-7B from 11% to 14.6% via online RL on SWE-Gym, while **OpenHands LM 32B** reached 37% Verified).

### 3.2 Specialized Workflow Self-Play and Per-Instance Capping (Section 4.3 & Tables 4, 6)

Because MoatlessTools constrains actions into structured workflow stages and shortens horizons, open models start much stronger zero-shot (7B 7.0%, 32B 19.0% on Lite). The authors ran **two rounds of completely teacher-free online self-play RFT** (30 samples/task at $t=1.0$ on SWE-Gym Lite; 10,240 context; 7B full-param `2e-5`; 32B Unsloth LoRA rank 64, `5e-4`, FP8 inference):
- **Exposes Easy-Task Bias**: High-temperature repeated sampling causes a handful of easy tasks to pass repeatedly and monopolize the training pool, skewing the data distribution;
- **Per-Instance Capping + Shortest-Turn Selection**: Caps accepted successful trajectories per instance at $c$ and selects trajectories with fewer assistant turns. The 7B ablation (Table 6) is striking:

| Per-Instance Cap | Selected Trajectories | Empty Patch (%, $\downarrow$) | SWE-Bench Lite Resolve Rate (%, $\uparrow$) |
| :--- | :---: | :---: | :---: |
| 0 (Zero-shot) | 0 | 56.3 | 7.0 |
| Cap = 1 | 36 | 37.3 | 9.0 |
| **Cap = 2 (Optimal)** | **62** | **29.0** | **9.7** |
| Cap = 3 | 82 | 43.7 | 7.7 |
| No Cap (All) | 172 | 30.7 | 9.3 |

Just **62 capped trajectories (`Cap=2`)** outperform all 172 uncapped trajectories simultaneously in resolve rate (9.7% vs. 9.3%), empty patch rate (29.0% vs. 30.7%), and training speed! Across two self-play rounds (Table 4), 7B climbs steadily from 7.0% to **10.0%** (empty patches 56.3% → 23.3%) and 32B rises from 19.0% to **19.7%** (empty patches 24.3% → 9.7%).

### 3.3 Training-Time Data Scaling vs. Inference-Time Verifier Scaling (Section 5)

- **Training-Time Data Scaling (Section 5.2 & Table 7)**: Comparing random trajectory subsampling (up to 491), deduplicated per-instance sampling (1 per task, up to 294), and repository-by-repository alphabetical scaling (25% = 73 trajectories from `MONAI/conan/dask/bokeh`; 50% = 147 adding `moto/hydra`) reveals two key insights: (1) performance climbs monotonically through all 491 trajectories with no saturation; (2) under deduplication, adding whole repositories gives a stronger start at 25% (coherent repo-level learning signal), whereas uncapped random scaling ultimately wins via larger total volume (491 vs. 294)—proving **sampling and training compute, rather than the 11-repo / 2,438-task environment pool, is the active bottleneck**.
- **Inference-Time ORM Verifier Scaling (Section 5.1)**: Outcome-supervised reward models trained on unit-test-labeled trajectories deliver steep Best@K gains:
  - **OpenHands 32B Trajectory ORM** (1:1 balanced 2,636 trajectories: 443 off-policy + 875 on-policy positives paired with equal negatives; Unsloth LoRA 2 epochs; SGLang normalized `<YES>/<NO>` logprobs): scales the 32B policy on SWE-Bench Verified log-linearly from **20.6%@1** to **29.8%@8** and **32.0%@16** (against `Pass@16 = 42.8%`, leaving 10.8 pp of pure verifier headroom); LoRA (29.8%@8) outperforms full fine-tuning (27.2%@8) via regularization, and **mixing on-policy + off-policy data decisively beats pure off-policy (~22% early plateau) or pure on-policy**;
  - **MoatlessTools Patch ORM** (`<issue_description>` + `<before_patch>`/`<after_patch>` + line-numbered `<code_span>`; positive `Cap=2` per instance + 1:1 balanced negatives): pushes 7B from 10.0% to **13.3%@8** and 32B from 19.7% to **26.3%@8** (26.0% in summary/Table 5); critically, the 7B verifier plateaus at $k=4$, whereas the 32B verifier continues climbing through $k=8$.

## 4. Limitations, Boundaries, and Critical Security Warnings

1. **Git History Shortcut Cheating Risk (Pinned Warning in Official README)**: Original SWE-Gym container images inherit a [`SWE-bench #465`](https://github.com/SWE-bench/SWE-bench/issues/465)-style Git history leakage bug (leaving future commits/reflogs/tags accessible), enabling reward hacking via `git log` during online RL or autonomous sampling; **a Git cleanup patch MUST be applied prior to use**;
2. **Manual Curation Bottleneck and Limited Diversity**: 200 human hours covered only 11 Python repositories (with `pandas` near 1/3), omitting multilingual, frontend/systems, and multi-turn collaborative workflows (Section 6 explicitly flags **automated environment synthesis, large-scale online RL, and human-agent collaboration** as the three next frontiers—directly foreshadowing [SWE-CoWork](./swe-cowork.md) and [SpecEngineeringBench](./specengineeringbench.md));
3. **Heavy Storage and Sampling Compute Costs**: 2,438 prebuilt Docker images occupy **6 TB**, and each successful trajectory averages 18.6k tokens / ~19 turns (alongside 5,557 failed trajectories—an ~8.1% trajectory yield).

## Takeaways for Benchmark & Dataset Construction (Builder)

### Guard Against "Automated-Setup Survivor Bias": Version-Cluster Reuse + Manual Floors for Complex Dependencies

- **Paper Anchor**: SWE-Gym generalizes version parsing (`pyproject.toml` / `git tag`) to amortize setup across releases while contrasting sharply with Nebius's "generic install script + drop failures" approach in Appendix A—warning that silent dropping purges gnarly C-extension and scientific libraries (`pandas`, `MONAI`), warping the corpus toward trivial toy repos.
- **Actionable Builder Design**: Build executable benchmark or training sandboxes via **"version clustering for throughput + stratified retention floors for difficulty"**:
  1. Cluster historical PRs by semantic version or lockfile hash so one base recipe covers dozens or hundreds of tasks, using digest-pinned layered base images to curb 6 TB-scale storage bloat;
  2. Attach **per-repo / complexity-tier minimum retention alerts** to automated setup scripts—when high-value complex repos (C/C++ builds, CUDA, distributed services, heavy databases) fall below threshold, route them to semi-automated/manual repair rather than dropping them silently.
- **Scope & Pitfalls**: Hand-crafting 200 hours of setup scales well for high-value seed corpora or flagship evaluation sets (hundreds to low thousands of tasks); scaling to tens of thousands of training environments requires combining LLM environment-synthesis agents with complexity-stratified quota monitoring.

### Cure Easy-Task Monopoly in Probing & Trajectory Datasets with "Per-Instance Capping + Efficiency Ranking"

- **Paper Anchor**: High-temperature repeated sampling (30×/task) in MoatlessTools exposed severe long-tail easy-task monopoly (Figure 6), and capping to 2 shortest-turn solutions per task (`Cap=2`, 62 trajectories, 9.7%) beat all 172 uncapped trajectories (9.3%) on both resolve rate and empty-patch rate.
- **Actionable Builder Design**: Make **Per-Instance Capping + difficulty-stratified sampling** default Builder primitives in two workflows:
  1. **Reference-Solution / Trajectory Datasets**: Cap retained trajectories per task ($c \in \{1, 2\}$) across teacher rejection sampling and self-play, ranking tie-breakers toward concise steps, minimal edits, and loop-free execution;
  2. **Anti-Saturation Benchmark Difficulty Calibration**: Run multi-model high-temperature probes to estimate per-task pass rate $p_i$, then sample inverse-stratified quotas that strictly cap giveaway items ($p_i > 0.8$) while preserving discriminating hard items.
- **Scope & Pitfalls**: `Cap=2` is not a universal constant—on tiny task pools or tasks with legitimately diverse algorithmic paradigms, overly tight caps starve data volume (`Cap=1` dropped to 36 trajectories and underperformed `Cap=2` in Table 6). Moreover, "prefer shorter trajectories" applies to single-goal patching; on multi-defect whole-repo audits like [SpecEngineeringBench](./specengineeringbench.md), short trajectories signal premature stopping after the first bug and must be ranked by coverage completeness instead.

### Enforce "Zero-Overlap Repo Isolation + Three-Tier Asset Packaging" as a Release Standard

- **Paper Anchor**: SWE-Gym excluded all 12 SWE-Bench test repositories up front (proving its +13.6% Verified gain reflects genuine generalization rather than repo memorization) and released **Raw (64.7k static) → Full (2,438 executable) → Lite (230/234 rapid-iteration)** splits to manage >\$1/task frontier eval costs.
- **Actionable Builder Design**: Institutionalize three-tier releases and contamination barriers:
  1. **Repository / Domain / Temporal Isolation**: Enforce zero upstream-repository (or source-domain) overlap between training sandboxes and target evaluation benchmarks, recording strict date cutoffs;
  2. **Full Suite + Transparent Lite Subset**: Ship a documented 100–300 task Lite split (single-module, clear specs, fast tests) alongside the full suite for rapid ablations and CI regression, while **strictly freezing exact task counts and dataset commits** (preventing 230 vs. 234 drift);
  3. **Release the Screened Raw Pool**: Publish the vetted, environment-free raw instance pool as ready-made feedstock for future automated environment synthesizers.
- **Scope & Pitfalls**: Lite filters (single-file, simple diffs) inherently strip cross-module complexity; confine Lite strictly to rapid prototyping and hyperparameter sweeps, never declaring final benchmark conclusions from Lite scores alone.

### Make Container Git-History & Future-Metadata Scrubbing an Unskippable Build-Time CI Hook

- **Paper Anchor**: Even a premier ICML 2025 release had to post a top-level README warning after original prebuilt images retained `SWE-bench #465`-style Git shortcuts allowing agents or RL policies to inspect future gold patches.
- **Actionable Builder Design**: Embed **irreversible history sanitization** at the end of every container `Dockerfile` and run automated penetration unit tests on every built image:
  1. Delete all branches after `base_commit`, remote refs (`refs/remotes/*`), tags (`refs/tags/*`), stashes, reflogs, and `git notes`, then run `git gc --prune=now --aggressive` to physically purge dangling objects—or re-initialize the snapshot as an orphan single-commit repository;
  2. Audit `.git/FETCH_HEAD`, build caches, test patch remnants, environment variables, and `docker history` layers;
  3. Analogous to [SWE-CoWork](./swe-cowork.md)'s `cowork control base/gold`, add a CI **"cheating probe test"** that executes `git log --all`, `git rev-list --all`, and symbol searches for gold-patch tokens inside the built image, blocking publication on any hit.
- **Scope & Pitfalls**: If a task legitimately requires inspecting pre-bug commit history (e.g., `git bisect` regression hunts), do not squash to a single commit—instead **truncate history strictly at `base_commit`**, keeping only ancestors of `base_commit` while physically destroying all descendant and unrelated objects.

### Recognize the Ceiling of Naive RFT Self-Play: Match Data Reuse to Action-Space Complexity

- **Paper Anchor**: SWE-Gym delivers a rare controlled contrast: in structured short-horizon workflows (MoatlessTools), teacher-free RFT improves steadily (7B 7%→10%); in open long-horizon action spaces (OpenHands), mixing 868 on-policy successful rollouts into 491 teacher trajectories **collapsed Lite resolve rate from 15.3% to 8.7%**—yet feeding those exact same positive and negative rollouts into an ORM verifier propelled 32B from **20.6% to 32.0%** on Verified (and follow-up Sky-RL proved online RL breaks the ceiling).
- **Actionable Builder Design**: Align your executable-sandbox data flywheel to action-space openness:
  1. For open-ended long-horizon agents, **never blindly dump lucky on-policy passing trajectories from weak/mid models into SFT/RFT pools** (noisy detours, bloated exploration, and sloppy edits dilute teacher policies);
  2. Instead, **persist 100% of failed trajectories alongside on-policy successes**—even when unsuitable for direct SFT, they are pure gold for training balanced Verifiers (ORM/Critic) and driving online RL (PPO/GRPO) negative advantages.
- **Scope & Pitfalls**: Storing all failed rollouts demands serious storage hygiene (Table 8 shows 5,557 failures—over 11× the 491 successes—reaching up to 167k tokens). Log structured JSONL from day one tagged with failure mode (timeout / loop / empty patch / test fail) and token length so balanced 32k verifier datasets can be carved cleanly downstream.

## References & Provenance

- Source collection tables: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 2), [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 4)
- Paper (ICML 2025 / arXiv:2412.21139): https://arxiv.org/abs/2412.21139
- Official code, documentation & training scripts: https://github.com/SWE-Gym/SWE-Gym
- Hugging Face dataset, trajectories & open weights: https://huggingface.co/SWE-Gym
- Verification scope: Verified directly against the full arXiv `2412.21139` HTML and raw LaTeX source (Sections 1–6, Tables 1–10, Appendices A–B, and `assets/{openhands,moatless}-orm.py`), plus official GitHub repository `README.md`, `docs/{OpenHands,MoatlessTools}.md`, `scripts/serving/infer_rm_sglang.py`, and `scripts/training/openhands/train_unsloth_qwen25coder_32b_verifier.py`.
