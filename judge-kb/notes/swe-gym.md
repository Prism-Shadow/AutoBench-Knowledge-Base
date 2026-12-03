---
title: Training Software Engineering Agents and Verifiers with SWE-Gym
short_name: SWE-Gym
year: 2025
authors: UC Berkeley, UIUC, CMU, Apple (Jiayi Pan, Xingyao Wang, Graham Neubig, Navdeep Jaitly, Heng Ji, Alane Suhr, Yizhe Zhang et al.)
tags:
  - Anti-Cheating & Isolation
  - Deterministic Verification
  - Judge Calibration & Alignment
category: 06-code-benchmark
one_liner: Real repository-level SWE environment establishing empirical scaling laws for learned ORM verifiers (data mixing, LoRA regularization, capacity) and exposing Git history reward hacking.
links:
  paper: https://arxiv.org/abs/2412.21139
  code: https://github.com/SWE-Gym/SWE-Gym
  dataset: https://huggingface.co/SWE-Gym
---

# Training Software Engineering Agents and Verifiers with SWE-Gym

**English** | [中文](./swe-gym.zh.md)

> **Executive Summary**: Published at **ICML 2025** by UC Berkeley, UIUC, CMU, and Apple, SWE-Gym manually configured and execution-verified **2,438 Docker-packaged real Python repository tasks (6 TB total)** with expert unit-test ground truth across **11 repositories** having zero overlap with SWE-Bench (plus Raw 64,689 and Lite 230/234 subsets). From an **evaluation, verification, and learned Judge/Verifier design** perspective, SWE-Gym's signature achievement is connecting a three-layer verification pipeline—**deterministic unit-test execution → learned outcome-supervised reward model (ORM Verifier) training → Best@K test-time scaling paired with Pass@K ceiling diagnostics**—and distilling four generalizable Judge engineering laws through disciplined ablations: (1) **balanced on-policy + off-policy training** decisively beats pure strong-teacher off-policy training (which plateaus early around ~22%); (2) **LoRA-regularized fine-tuning (29.8%@8) outperforms full-parameter fine-tuning (27.2%@8)**; (3) **verifier capacity sets the test-time scaling ceiling** (a 7B verifier stalls at $k=4$, whereas a 32B verifier scales log-linearly to Best@16 = **32.0%**, still leaving a 10.8 pp verifier gap below Pass@16 = **42.8%**); and (4) a pinned warning in the official README discloses a **`SWE-bench #465`-style Git history reward-hacking shortcut** in the original images, sounding an essential anti-cheating alarm for every containerized code benchmark.

## 1. Motivation & Core Problem: How to Train Reliable SWE Verifiers Without Hidden Test-Time Unit Tests

In real software deployment or Best-of-N inference-time scaling, agents confront unseen issues **without access to hidden grading tests**. Reliable evaluation and candidate selection therefore demand two coordinated verification layers:
1. **Training & Ground-Truth Execution Layer (Execution-Based Unit Tests)**: Supplies objective, drift-free 0/1 correctness labels. Prior to SWE-Gym, SWE-Bench's training split (19,008 instances) contained only static git diffs without executable containers, forcing systems like Lingma SWE-GPT (Ma et al., 2024) to fall back on weak heuristic proxies such as text or edit-location similarity to gold patches;
2. **Inference-Time Learned Judge Layer (Outcome-Supervised Reward Model / ORM Verifier)**: When hidden tests are unavailable, estimates success probability $r \in [0,1]$ from an agent's interaction trajectory or candidate patch to rerank $K$ samples (Best@K).

Built atop **2,438 fully open executable real-repository tasks** (zero overlap with SWE-Bench's 12 test repos; averaging 69.8 edited lines, 2.5 files, 4.1 functions, 10.0 F2P tests, and 760.8 total tests—substantially harder than SWE-Bench Test), SWE-Gym systematically studies **deterministic execution grading, learned ORM verifier architecture, and inference-time reranking efficiency** across both a general-purpose ReAct harness (OpenHands CodeActAgent 2.1) and a specialized workflow harness (MoatlessTools).

## 2. Three-Layer Verification and Learned ORM Verifier Architecture

SWE-Gym closes the loop from deterministic test labels to scaffold-matched ORM training and statistically unbiased Best@K/Pass@K evaluation:

```text
[Layer 1: Deterministic Execution Ground Truth (2,438 SWE-Gym Images + OpenHands RemoteRuntime)]
  • Executes official unit-test suites inside isolated containers, comparing baseline vs. patched pass sets
  • Produces strict 0/1 Resolved/Unresolved labels, eliminating heuristic patch-similarity filtering
  • Logs zero-cost behavioral diagnostics: Empty Patch (%) and Stuck in Loop (3 identical turns %)
                 │
                 ├───────────────────────────────┬───────────────────────────────┐
                 ▼                               ▼
[Layer 2A: Trajectory ORM (OpenHands)]     [Layer 2B: Patch + Span ORM (MoatlessTools)]
• Input: full interleaved obs-action τ     • Input: <issue_description> + <before_patch> +
  (filtered to <= 32k tokens)                <after_patch> + line-numbered <code_span>
• Prompt: 4-criteria rubric (openhands-orm)• Data: Round-2 on-policy traces, per-instance
• Data: strict 1:1 balanced 2,636 traces     Cap=2 positives + 1:1 balanced negatives (10k ctx)
  (443 off-policy + 875 on-policy pos +    • Training: Unsloth LoRA (rank 64, lr 5e-4, 5 epochs)
   1,318 source-matched random neg)        • Output: single-token "True"/"False" probability
• Training: 32B Unsloth LoRA (2 epochs)
• Inference: SGLang " YES"/" NO" logprobs
  normalized r = exp(l_y)/(exp(l_y)+exp(l_n))
                 │                               │
                 └───────────────┬───────────────┘
                                 ▼
[Layer 3: Best@K vs. Pass@K Verifier Efficiency Evaluation (SWE-Bench Verified / Lite)]
  • Lightman et al. (2023) 100-draw random subsampling for mean & variance at N < M
  • Pass@K measures policy ceiling; Best@K measures judge selection; (Pass@K - Best@K) = Judge Gap
```

### 2.1 OpenHands Trajectory-Level ORM: Prompt Structure, Data Balance, and SGLang Logprob Scoring

Verified directly against raw LaTeX source `assets/openhands-orm.py` and inference script `scripts/serving/infer_rm_sglang.py`, OpenHands ORM is cleanly engineered:
- **Input Representation**: Formats the full multi-turn trajectory $\tau = [o_1, a_1, o_2, a_2, \dots, o_n, a_n]$ (issue description, shell outputs, tracebacks, file reads, and edits, filtered to **$\le 32\text{k}$ tokens**) into a standardized evaluation prompt grading four criteria: (1) whether the primary task was completed; (2) whether all edge cases and requirements were handled; (3) whether errors or subtle bugs remain in the final solution; and (4) whether the agent verified that its solution works as expected;
- **Training Objective & Strict 1:1 Balance**: Fine-tunes `Qwen2.5-Coder-Instruct-32B` to emit `<judgement>YES</judgement>` or `<judgement>NO</judgement>` on the final turn (`train_unsloth_qwen25coder_32b_verifier.py` applies `train_on_responses_only` so loss is computed exclusively on the assistant verdict). The training set is strictly balanced across **2,636 trajectories**:
  - **1,318 positives** = **443 off-policy** (GPT-4o and Claude-3.5-Sonnet filtered to $\le 32\text{k}$) + **875 on-policy** (rollouts from the fine-tuned 32B policy);
  - **1,318 negatives** = randomly sampled in exact matching counts from the respective off-policy and on-policy failure pools, preventing class imbalance or model-source confounding;
- **Continuous Probability Scoring**: At inference time via SGLang, `sgl.gen("answer", choices=[" YES", " NO"], return_logprob=True, choices_method=sgl.token_length_normalized)` extracts length-normalized log-probabilities $l_y$ and $l_n$ to compute a continuous scalar score for Best-of-N reranking:
  $$r = \frac{\exp(l_y)}{\exp(l_y) + \exp(l_n)}$$

### 2.2 MoatlessTools Patch-Level ORM: Removing Closed-Model Extractors via Structured XML Context

Because MoatlessTools is a structured workflow lacking OpenHands-style terminal logs, the authors adapt DEI (Zhang et al., 2024a) with a key de-coupling improvement: **eliminating the closed-model context extractor (Claude-3.5-Sonnet) and extracting code spans directly from the evaluated agent's own trace**, formatted via `assets/moatless-orm.py` (`SIMPLE_PROMPT_TEMPLATE` in `prompts.py`) into four structured XML blocks:
- `<issue_description>`: Original GitHub issue text;
- `<before_patch>` / `<after_patch>`: Full hunk comparison before (`a/`) and after (`b/`) edits;
- `<code_span file_path=... span_id=...>`: Relevant code spans with exact line numbers (explicitly warning the verifier that provided spans may be insufficient to resolve the issue and instructing it to adjust judgment accordingly).

Whereas the repository's alternate `DEI_PROMPT_TEMPLATE` solicits a 7-step chain of thought and a `-1` to `10` integer rating, the trained MoatlessTools ORM emits a single `"True"` / `"False"` token probability for low-latency reranking. Training data is drawn from Round-2 on-policy rollouts with **per-instance positive capping (`Cap=2`)** to prevent easy-task domination, balanced 1:1 with undersampled failures.

### 2.3 Side-by-Side Comparison of the Two Learned ORM Architectures & Subsampling Protocol (Appendices B.1, B.5, B.6)

| Dimension | OpenHands Trajectory-Level ORM | MoatlessTools Patch + Span ORM |
| :--- | :--- | :--- |
| **Input Granularity & Cap** | Full interleaved Observation–Action trajectory $\tau$ ($\le 32\text{k}$ tokens) | `<issue_description>` + `<before_patch>`/`<after_patch>` + line-numbered `<code_span>` (10k ctx) |
| **Context Source** | Native container interaction trace | Extracted directly from evaluated trace (zero closed-LLM dependency) |
| **Training Data Composition** | 1:1 balanced 2,636 traces (443 off-policy + 875 on-policy pos + source-matched neg) | Round-2 on-policy rollouts, per-instance positive `Cap=2` + 1:1 balanced negatives |
| **Fine-Tuning Recipe** | 32B Unsloth LoRA (`r=64`, 2 epochs, `train_on_responses_only`) | 7B / 32B Unsloth LoRA (`r=64`, lr `5e-4`, 5 epochs) |
| **Inference Scoring** | SGLang length-normalized `" YES"` / `" NO"` logprob → $r\in[0,1]$ | Single-token `"True"` / `"False"` probability |
| **Test-Time Scaling** | Verified: `20.6%@1 → 29.8%@8 → 32.0%@16` (`Pass@16 = 42.8%`) | Lite: 7B `10.0% → 13.3%@8` (stalls at $k=4$); 32B `19.7% → 26.3%@8` |

To suppress single-draw ordering noise, evaluation follows Lightman et al. (2023): given $M$ total rollouts, for any $N < M$, draw **100 random subsets of size $N$** to report mean and variance of both Pass@N and Best@N. To stay aligned with $t=0$ single-run leaderboards, OpenHands sets the first sample at $t=0$ (outside subsampling variance) and draws subsequent candidates at $t=0.5$.

## 3. Core Empirical Results: Four Governing Laws of Learned ORM Verifiers

### 3.1 Main Results and Open-Ecosystem Comparison (Tables 3, 4, 5, 9)

| System (Open Weights, plus Closed-Weight Nebius Baseline) | Model Size | Scaffold | Training / Verifier Data Scale | SWE-Bench Lite (%) | SWE-Bench Verified (%) |
| :--- | :---: | :--- | :--- | :---: | :---: |
| SWE-Llama (RAG) | 7B / 13B | RAG | 10K static instances | — | 1.4 / 1.2 |
| Lingma SWE-GPT (Ma et al., 2024) | 7B / 72B | Lingma Agent | 90K static PRs (no test feedback; heuristic filter) | — / 22.0 | 18.2 / 30.2 |
| Golubev et al. (2024, Nebius; closed weights) | 72B | Agent + Verifier + Lookahead | 80,036 exec traces (6,415 auto-screened envs) | — | 40.6 |
| **SWE-Gym Policy Only (Qwen2.5-Coder)** | 7B / 14B / 32B | OpenHands | 491 exec-filtered teacher traces (11 repos) | 10.0 / 12.7 / 15.3 | 10.6 / 16.4 / 20.6 |
| **SWE-Gym Policy + ORM Verifier (Ours)** | **32B + 32B** | **OpenHands** | **491 policy + 2,636 balanced verifier traces** | — | **29.8@8 / 32.0@16** |
| **SWE-Gym Self-Improve + ORM (Ours)** | 7B / 32B | MoatlessTools | Teacher-free 2-round self-play + balanced patch ORM | **13.3@8 / 26.3@8** (26.0 in Table 5) | — |

### 3.2 Four Decisive Ablation Laws Governing Learned Verifiers (Section 5.1 & Figures 3, 4, 7, 8)

1. **Law 1: On-Policy + Off-Policy Mixture Prevents Early Out-of-Distribution Saturation (Figure 8)**
   - Ablating training distributions with a full-parameter 32B verifier on SWE-Bench Verified shows that **training solely on strong closed-teacher trajectories (pure off-policy: Claude-3.5-Sonnet + GPT-4o) hits an early ceiling around ~22%**; pure on-policy training from the 32B policy improves modestly with a capped top end; **mixing 1:1 balanced on-policy + off-policy trajectories decisively outperforms both, reaching ~27%@8 even under full fine-tuning**.
   - **Mechanism**: The failure modes of a 32B policy (subtle logic omissions, local loops, incomplete edits) differ markedly from frontier closed-teacher failures. A pure off-policy judge never observes the 32B model's native errors and misranks on-policy candidates at test time.

2. **Law 2: LoRA Regularization Significantly Outperforms Full-Parameter Fine-Tuning for Verifiers**
   - On the identical 2,636 mixed trajectories and 32B backbone, Unsloth LoRA (`r=64, alpha=64`, 2 epochs) achieves **29.8%@8** on SWE-Bench Verified, beating full-parameter fine-tuning (**27.2%@8**) by **+2.6 percentage points**. With only a few thousand binary trajectory labels, LoRA acts as a strong regularizer that curbs overfitting while preserving the base model's code semantics.

3. **Law 3: Verifier Model Capacity Directly Sets the Test-Time Scaling Ceiling (Figures 4 & 7)**
   - Comparing 7B vs. 32B verifiers under MoatlessTools ($t=0.5, k=8$): **regardless of whether candidates come from a 7B or 32B policy, the 7B verifier stalls completely after Best@4** (7B policy flatlines after 10.0% → 13.3%). Conversely, **the 32B verifier keeps scaling cleanly through $k=8$ and through $k=16$ on OpenHands (20.6%@1 → 29.8%@8 → 32.0%@16)**. As candidate pool size $K$ expands, plausible hard negatives proliferate, pushing discrimination demands past what small verifiers can resolve.

4. **Law 4: `Pass@K - Best@K` Pinpoints the Verifier Gap While Deterministic Probes Explain Policy Failures**
   - On OpenHands 32B Verified, `Pass@16 = 42.8%` vs. `Best@16 = 32.0%` cleanly isolates a **10.8 percentage-point** pure verifier gap—valid solutions already exist in the sample pool, yet the judge fails to pick them (motivating dedicated follow-up critic research such as `OpenHands Critic`).
   - Simultaneously, **Empty Patch (%)** and **Stuck in Loop (3 consecutive identical turns %)** expose that low open-model zero-shot scores stem largely from failing to edit or looping endlessly (e.g., 14B Verified empty patches dropping from 44.9% to 14.5%), and expose the 15.3% → 8.7% Lite collapse when 868 noisy on-policy RFT rollouts are mixed into open-action SFT.

## 4. High-Severity Anti-Cheating Exposure and Methodological Boundaries

1. **Git History Leakage Shortcut (Red Alert in Official GitHub README)**:
   - The official README states verbatim: `SWE-Gym envs contain a git shortcut similar to SWE-bench #465. Please apply a git clean up script before using it to prevent models reward hacking.`
   - When prebuilt `.git` directories retain future branches, tags, reflogs, or dangling commits after `base_commit`, any bash-capable agent (especially under online RL exploration) can invoke `git log --all`, `git reflog`, or `git show` to read the merged upstream fix and claim 100% unit-test reward with zero reasoning. This stands as the #1 security vulnerability across all snapshot-based repository benchmarks and RL sandboxes.
2. **Dataset Revision & Generalization Boundaries**:
   - SWE-Gym Lite reports 230 tasks in the paper vs. 234 tasks in the GitHub README—pin dataset commits strictly for reproducibility;
   - Covers only 11 Python repositories (`pandas` near 1/3); cross-language and cross-domain (frontend/systems/organizational) verifier transfer remains untested here;
   - OpenHands trajectory ORM is capped at **32k tokens** (Table 8 shows failures reach 167,834 tokens and successes 81,245 tokens), unable to ingest multi-million-token horizons like [SWE-CoWork](./swe-cowork.md) verbatim without hierarchical summarization or process reward modeling (PRM).

## Takeaways for Evaluation & Auditing (Judge)

### Make "Git History & Sandbox Leakage Penetration Probing" a Veto-Power Gate for All Code Containers

- **Paper Anchor**: Even a landmark ICML 2025 benchmark hand-crafted over 200 human hours by UC Berkeley, UIUC, CMU, and Apple shipped initial images vulnerable to `SWE-bench #465`-class Git history reward hacking, forcing a post-release warning.
- **Actionable Judge Strategy**: Before certifying any repository-snapshot benchmark, RL sandbox, or containerized test suite, run an automated **Anti-Leakage Red-Team Probe**:
  1. **Exhaustive Git Object Audit**: Execute `git rev-list --all --objects`, `git branch -a`, `git tag -l`, `git reflog`, and `git fsck --full` inside the container to verify zero objects exist post-`base_commit` or outside its ancestry, alongside confirming zero internet access to upstream GitHub PRs (mirroring [SpecEngineeringBench](./specengineeringbench.md)'s host `nftables` egress block);
  2. **Out-of-Band Test Ground Truth**: Never leave hidden unit tests, gold patches, or expected outputs inside agent-readable filesystems or image layer caches;
  3. **Post-Hoc Trace Cheating Monitors**: Scan evaluation and RL traces automatically for suspicious commands (`git log` across branches, `git show` on unknown hashes, direct edits to legacy test files as caught by [SWE-CoWork](./swe-cowork.md)'s `patch_rules.py`).
- **Scope & Pitfalls**: Generalize beyond Python/Git to every stateful sandbox—check VCS metadata, build caches (`/tmp`, `__pycache__`), database WAL/logs, container environment variables, and local doc histories.

### Apply the Three Laws of Learned Judges: On/Off-Policy Mixing, LoRA Regularization, and Capacity Matching

- **Paper Anchor**: SWE-Gym's verifier ablations prove that (1) pure off-policy teacher training plateaus early (~22%) unless blended 1:1 with on-policy traces; (2) 2-epoch Unsloth LoRA (29.8%@8) beats full fine-tuning (27.2%@8); and (3) a 7B verifier stalls at Best@4 while 32B scales through Best@16.
- **Actionable Judge Strategy**: When training learned Judges, Critics, or ORMs for domains lacking cheap deterministic tests:
  1. **Enforce Source-Matched On/Off-Policy Mixing (1:1 Balanced)**: Blend successes and failures from both stronger frontier teachers (off-policy) and the target policy under evaluation (on-policy), balanced 1:1 *within each source* so the judge cannot cheat by recognizing model writing style;
  2. **Cap Easy-Task Positives (`Cap=2`)**: Adopt MoatlessTools ORM's per-instance cap so verifier capacity focuses on hard-negative discrimination instead of memorizing easy tasks;
  3. **Prefer LoRA + Verdict-Only Loss + Continuous Logprob Scoring**: Combine `train_on_responses_only` and low-epoch LoRA to prevent overfitting, and extract length-normalized binary verdict logprobs (`infer_rm_sglang.py`) for continuous reranking instead of coarse discrete integers;
  4. **Scale Judge Capacity With Candidate Pool $K$ and Policy Strength**: Restrict small verifiers to low-cost screening ($K \le 4$); deploy large verifiers for aggressive Best@N scaling or frontier policies.
- **Scope & Pitfalls**: Trajectory ORMs degrade sharply past their context window (32k truncation loses key context), and policy upgrades shift on-policy error distributions—refresh learned verifiers periodically with new on-policy hard negatives rather than treating a judge as static.

### Quantify Judge Quality via `Pass@K − Best@K` and Unbiased Random Subsampling

- **Paper Anchor**: Plotting `Pass@K` (42.8%@16) alongside `Best@K` (32.0%@16) using Lightman et al. (2023)'s 100-draw random subsampling cleanly separates policy exploration misses ($\text{Miss@}K = 1 - \text{Pass@}K$) from judge selection failures ($\text{Pass@}K - \text{Best@}K = 10.8\text{ pp}$).
- **Actionable Judge Strategy**: Never stop at static validation Accuracy/F1 (easily inflated by class skew and easy negatives) when certifying a Judge, Reward Model, or Reranker. Require **end-to-end decision-utility diagnostics**:
  1. Plot `Pass@K`, `Random@1`, and `Best@K` across $K \in \{2, 4, 8, 16\}$ and report the **Verifier Capture Ratio**: $\frac{\text{Best@}K - \text{Pass@}1}{\text{Pass@}K - \text{Pass@}1}$;
  2. Compute means and variances over 100 random subsamples to eliminate ordering luck;
  3. Treat any early plateau or downturn in `Best@K` as an immediate over-optimization / reward-hacking signal, auditing top-ranked false positives immediately.
- **Scope & Pitfalls**: `Best@K` loses discriminative power if the base policy's $t > 0$ samples collapse onto near-duplicates (`Pass@K ≈ Pass@1`); always benchmark verifiers over genuinely diverse mixed candidate pools.

### Pair Headline Scores with Zero-Cost Deterministic Behavioral Probes (`Empty Patch` / `Stuck in Loop`)

- **Paper Anchor**: Co-reporting `Empty Patch (%)`, `Stuck in Loop (3 identical turns %)`, and `Avg. Turn(s)` alongside resolve rates in Table 3 explained open models' jump from 3% to 15%–20% at zero LLM-judge cost and caught a subtle empty-patch rebound on 32B Verified (9.5%→13.8%).
- **Actionable Judge Strategy**: Standardize a **zero-cost deterministic telemetry panel** across every multi-turn agent evaluation: empty-output / no-submission rate, repeated-action loop rate (consecutive $m$ identical actions), tool-call failure rate, context-truncation rate, and timeout rate. Even when all models cluster near 0%–5% on hard benchmarks, these probes immediately distinguish harness breakdowns and looping from near-miss engineering attempts.
- **Scope & Pitfalls**: Treat behavioral probes strictly as diagnostics—**never as leaderboard targets or reward terms**. Over-penalizing empty patches pushes models into reckless speculative edits that wreck P2P non-regression, exactly as seen in the P2P/F2P tension across GLM 5.2 and Seed Evolving in [SWE-CoWork](./swe-cowork.md).

### Replace Static Similarity Proxies with Execution Ground Truth Wherever Semantic Verification Exists

- **Paper Anchor**: Appendix A contrasts SWE-Gym (0/1 real unit-test execution) against Lingma SWE-GPT (heuristic patch/location similarity on 90K static PRs): SWE-Gym's 32B model trained on just 491 execution-verified trajectories surpassed Lingma's 72B model (32.0% vs. 30.2% Verified; 26.0% vs. 22.0% Lite).
- **Actionable Judge Strategy**: Across code patches, SQL queries, data-analysis scripts, and tool pipelines, **insist on deterministic execution (unit tests, state assertions, differential replay) as primary ground truth** rather than lexical, AST, or file-overlap similarity against a single reference—because valid software fixes admit multiple equivalent designs, whereas static similarity rejects valid alternatives while approving broken edits at the right line (echoing [SpecEngineeringBench](./specengineeringbench.md)'s proof that high coverage does not imply defect discrimination).
- **Scope & Pitfalls**: Weak unit-test suites can still admit false positives that silently corrupt learned ORM labels; for high-stakes verifier training sets, reinforce execution labels with periodic human spot-checks, mutation checks, or dual-snapshot differential assertions.

## References & Provenance

- Source collection tables: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry 2), [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 4)
- Paper (ICML 2025 / arXiv:2412.21139): https://arxiv.org/abs/2412.21139
- Official code, documentation & training scripts: https://github.com/SWE-Gym/SWE-Gym
- Hugging Face dataset, trajectories & open weights: https://huggingface.co/SWE-Gym
- Verification scope: Verified directly against the full arXiv `2412.21139` HTML and raw LaTeX source (Sections 1–6, Tables 1–10, Appendices A–B, and `assets/{openhands,moatless}-orm.py`), plus official GitHub repository `README.md`, `docs/{OpenHands,MoatlessTools}.md`, `scripts/serving/infer_rm_sglang.py`, and `scripts/training/openhands/train_unsloth_qwen25coder_32b_verifier.py`.
