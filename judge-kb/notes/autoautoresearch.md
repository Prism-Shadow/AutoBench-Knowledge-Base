---
title: '(auto)²-research: SoTA on Karpathy''s NanoChat Benchmark'
short_name: AutoAutoResearch (rekursiv.ai)
year: 2026
authors: rekursiv.ai (Dan Kondratyuk, Junpeng Lao, Ming-Chang Chiu, Joshua V. Dillon)
tags:
- Statistical Robustness & Anti-Drift
- Deterministic Verification
category: 20-auto-research
one_liner: Multi-agent autonomous research stack with three-layer parity checks, leak-free eval, and proof of inherited-recipe confounding.
links:
  code: https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat
  blog: https://rekursiv.ai/blog/autoautoresearch/
---

# (auto)²-research: SoTA on Karpathy's NanoChat Benchmark

**English** | [中文](./autoautoresearch.zh.md)

> **Executive Summary**: Released by rekursiv.ai in September 2026, **(auto)²-research (auto-autoresearch)** documents a multi-agent cluster executing **6,164 experiments** and persisting **15,099 epistemic graph nodes** over 3 days to achieve **0.887791** 10-seed mean validation BPB on Karpathy's NanoChat benchmark (single B200, 300 s budget). When thousands of concurrent experiments are driven by *Intern Savant* AI agents handing recipes across waves, **evaluation and verification distortion eclipses idea scarcity as the number-one failure risk**. From a Judge and verification engineering standpoint, this study delivers a rigorous field manual: **three-layer bit-exact parity scripts paired with a tiered testing pyramid, runtime parameter tracing to catch ineffective no-op runs, compiler generated-code auditing to block fake speedups, shard mutual-exclusion and byte-matched cross-tokenizer reference evaluation, strict separation of evidence prep from no-backdating independent qualification**, and a bombshell attribution finding—**failing to separate upstream inherited-recipe arrival times allows inherited progress to explain 97.79%–100% of apparent strategy gains!**

## Motivation & the Verification Crisis in High-Throughput Autonomous Research

### Why High-Frequency Autonomous Research Naturally Faces Five Classes of Pseudo-Progress

`(auto)²-research` orchestrates AI agents in 2-hour waves atop four open-source components—epistemic graph database **`Trackinizer`** (Postgres/PGlite + FastAPI, three core tables `inquiries`/`edges`/`change_log`), composable ML base **`Priml`**, pure-Python type-safe config library **`Configgle`** (`Fig` dataclass factories), and tree-recursive agent **`sagent`**—searching across data, tokenizers, architecture, learned N-gram memory, and custom Triton kernels on H200 (525 s proxy, 2.5 days) and B200 (300 s target, 0.5 day).

Yet running over two thousand experiments per day across dozens of handing-off agents exposed **five severe distortion modes that routinely fool coarse verification pipelines**:
1. **Silent Substrate or Compiler Drift**: Data packing or gradients fail bit-exact parity with the upstream reference—extending all the way to a PyTorch 2.11 + Triton 3.6 bug on H200 large vocabularies that **silently emitted all-zero logits during evaluation**;
2. **Ineffective Experiments (No-Op Runs)**: Agents edit config fields that never reach the consuming operator, or register duplicate optimizer ownership—burning GPU hours and polluting the graph with false negative conclusions;
3. **Hidden Data Leakage & Evaluation-Denominator Drift**: Expanding training shards accidentally ingests held-out validation `shard 7`, or swapping tokenizers silently alters validation byte coverage and denominator definitions;
4. **Microbenchmark Illusions & Linear-Additivity Myths**: Isolated kernels show 2× speedups while slowing end-to-end training; combining two independently winning changes delivers far less than their additive sum;
5. **Inherited-Progress Confounding**: When comparing agents, team shapes, or retrieval policies, receiving a freshly qualified strong upstream baseline earlier gets misattributed as superior autonomous discovery.

## Four-Layer Deterministic Verification & Anti-Leakage Architecture (Core Judge Methods)

To preserve scientific rigor across 6,164 fast-moving runs, the team erected deterministic defenses across code, runtime, data/metrics, and statistical governance:

```text
Layer 1 [Bit-Exact Base Parity + Three-Tier Testing Pyramid]
   ├─ Pin upstream Karpathy commit b11d6f28... & data SHA-256
   ├─ karpathy_data_parity (per packed token) → karpathy_parity (torch.equal params/grads) → karpathy_race (full budget)
   └─ Fast CPU tests → 2-step portable golden → native CUDA kernel tests (explicitly stating golden ≠ CUDA numeric parity)

Layer 2 [Runtime Parameter Tracing + Compiler Generated-Code Audit]
   ├─ Trace factory → override → consuming op end-to-end to catch duplicate optim ownership / coeff mismatch / false kills
   └─ Inspect TorchInductor generated code (proved pow(2) already lowered to mul; killed wasted speed screening on sight)

Layer 3 [Hard Anti-Leakage Assertions + Byte-Matched Reference Replay]
   ├─ Explicit train/val shard disjointness (blocks shard 7); tokenizer fit never reads val text; no silent output overwrites
   └─ Cross-tokenizer byte-matched reference replay; strict bpb vs literal_bpb separation; guard against silent zero logits

Layer 4 [Matched End-to-End Panels + Decoupled Qualification Governance]
   ├─ Reject isolated microbenchmarks & additive extrapolation → require same-parent matched 3-seed (final 10-seed) E2E loops
   └─ Decouple Evidence Worker (preliminary panels) from Coordinator (independent Qualified verdict; strictly no backdating)
```

### Layer 1: Three-Layer Reference Parity Scripts & an Honest Testing Pyramid

- **Three Deterministic Reference Scripts (`priml/baselines/nanochat/README.md`)**: All inputs are version-pinned with SHA-256 verification against Karpathy `autoresearch` commit `b11d6f283f866eb7e10fb776a4b8553fef873fd5`:
  1. `karpathy_data_parity`: compares data loaders packed token by packed token to eliminate input-stream drift;
  2. `karpathy_parity`: steps both models in lockstep with zero-tolerance `torch.equal` checks across every parameter and gradient;
  3. `karpathy_race`: races upstream `train.py` against `exp001` under the full wall-clock budget to calibrate runtime overhead.
- **Tiered Testing Pyramid with Explicit Scope Honesty**: The repo maintains fast CPU unit tests, a reduced 2-step portable golden (`test_exp022_two_updates_match_portable_golden`), and native GPU fused-kernel tests (`-m gpu_torch_cuda`), paired with an unusually explicit boundary statement: **the portable golden verifies logic contracts only and never certifies CUDA numerical equivalence or full-run quality** (echoing the Trigram lesson: *"Passing CPU checks is not a GPU quality result"*).
- **Catching Silent Compiler/Hardware Faults**: On 16K-vocab models, PyTorch 2.11 + Triton 3.6 on H200 hit large-matrix indexing bugs capable of **silently emitting all-zero logits at evaluation** (no crash, no exception—pure silent metric corruption). The team neutralized the hazard by explicitly routing those matmuls to ATen inside compiled models while preserving CUDA Graphs and fused attention/N-gram kernels.

### Layer 2: Runtime Parameter Tracing & Compiler Generated-Code Auditing

1. **Runtime Tracing Against Ineffective Experiments**: A meta-campaign rule mandated tracing modified parameters live from `config factory → override → consuming operator`. In production, this caught three hidden bugs: **(1) the same parameter assigned to multiple optimizers; (2) requested iteration counts mismatched against actual coefficients; and (3) overturning a previously false-negative experiment rejection**. Notably, all 4 newly cleared runs still lost to baseline—prompting the authors' sober reminder that **stricter verification protects scientific truth rather than guaranteeing immediate BPB gains**.
2. **Auditing Generated Code Instead of Guessing From Names**: In Trackinizer `AgentSession 19495` (2026-09-09 UTC), a worker spotted `pow` in a fused kernel name and proposed rewriting squaring as multiplication to unlock compiler fusion. The Scientist required inspecting actual TorchInductor generated code, which proved the compiler already lowered `pow(2)` to `mul`. The worker retracted immediately (*"I read the 'pow' token in the kernel name as proof of a pow instruction when it is only proof of a pow node in the graph. It should NOT be screened as a speed treatment."*), saving scarce GPU screening slots.

### Layer 3: Hard Anti-Leakage Checks & Byte-Matched Cross-Tokenizer Evaluation Contract

1. **Shard Mutual Exclusion & Non-Overwriting Data Pipelines**: When the single largest breakthrough expanded training shards from 7 to 14 (dropping BPB from **0.96140 to 0.92088**), naive range expansion would have swallowed held-out validation `shard 7` into training! A worker implemented explicit training-shard selection with a **hard zero-overlap train/val assertion**; every tokenizer fit (BPE, Unigram16k, ConvexTok16k) is strictly barred from reading validation text; and `prepare_data` refuses silent directory overwrites to prevent stale-cache contamination.
2. **Byte-Matched Reference Replay Across Tokenizers**: Swapping tokenizers (8K BPE → 16K Unigram) simultaneously alters text density per context window and validation byte coverage. The team built a dedicated reference replay evaluator:
   - Replays the exact raw text sequences chosen by the BPE reference tokenizer, preserving source bytes and document boundaries while excluding padding and boundary tokens from loss;
   - Whenever a replayed sequence exceeds model context length, **never truncates**—instead continues across extra windows while scoring only previously unscored target tokens;
   - **Separates two byte denominators**: `bpb` divides by reference-decoded token bytes, whereas `literal_bpb` divides by literal UTF-8 bytes (diverging on partial-UTF-8 tokens; never mixed);
   - **Candid Scope Disclaimer**: Both the blog and README stress that even after exact byte matching, token-level prediction tasks across distinct tokenizers are not identical, and older unaligned tokenizer panels must never be read as isolated tokenizer ablations.

### Layer 4: Debunking Microbenchmark Illusions, Numerical-Equivalence Myths & Linearity Assumptions

| Common Evaluation Pitfall | Empirical Counterexample in `(auto)²-research` | Enforced Verification Rule |
| :--- | :--- | :--- |
| **Trusting isolated kernel microbenchmarks** | (1) **FP8 microbenchmarks ran 1.12–2.05× faster** in isolation, yet quantization overhead prevented full-loop speedups or BPB gains; (2) **CUDA Graph fwd/bwd + optimizer capture** cut host launch overhead yet slowed full steps, reduced completed updates, and hurt BPB; (3) masked optimizer microbenchmark ran **0.58–0.62 ms** vs. parent ~0.24 ms and was cut early. | Use microbenchmarks **only for early rejection of clearly slower implementations**, never for acceptance; every speed change must clear full 300 s / 525 s end-to-end training. |
| **Equating faster + lower BPB with numerical equivalence** | Fused ops (QK-Norm/RoPE, Saved-LSE), sparse N-gram updates, and single-rounded gradients altered floating-point accumulation order and moment-aging cadence; early sparse updates lowered BPB despite known arithmetic diffs. | Never report "speedup lowered BPB" as "numerically equivalent"; explicitly disclose that throughput gain and numerical semantics co-varied without isolation. |
| **Assuming independent winners add linearly** | RoPE frequency scaling and non-zero LR tail each passed 3-seed panels alone, yet their combination improved by less than the sum of their individual deltas (0.95830 → 0.95787) while still beating both singletons. | Reject additive extrapolation; merged changes must re-pass a **same-parent matched 3-seed panel** beating *every* constituent singleton. |
| **Comparing across nodes, code revs, or stale seed pools** | `exp023` (ConvexTok, H200 525 s 3-seed 0.890578) was *not* diffed against historical 10-seed `exp022` (0.887457). | Rerun a **fresh same-node, same-code control** (same-node `exp022` scored 0.888754 @ 525 s and 0.923618 @ 300 s) and compute paired deltas exclusively in-environment. |

## Independent Qualification Governance, Attribution Confounding & Empirical Results

### Core Results Summary (Single B200 300 s SoTA & Key Matched 3-Seed Combination Panels)

On Karpathy NanoChat (single B200, 300 s), rekursiv.ai's final `exp024` achieved **0.887791 Mean BPB** over 10 seeds (42–51), well ahead of publicly reported references (Hyra 0.90154, Hiloop 0.90160, Aster 0.90980, Recursive 0.91087). Representative same-parent matched 3-seed end-to-end qualification panels illustrate the verification discipline:

| Axis | Combination / Modification | Parent / Strongest Singleton → Combined Mean BPB (3-seed) | Key Verification Takeaway |
| :--- | :--- | :---: | :--- |
| **Data Supply** | Training shards 7 → 14 (explicitly excluding val shard 7) | **0.96140 → 0.92088** | Fixed backend/width/batch; single largest lever |
| **Memory** | Introduce & scale Bigram memory | 0.98840 → 0.96913 | Spans both addition and scaling |
| **Regularization** | Dedicated regularized group for 1M-bucket context tables (token emb un-decayed) | 0.96913 → 0.96707 | Routing and decay act jointly |
| **Failure Revisit** | Full-width Trigram atop regularized Bigram parent | **0.96343 → 0.95987** | Earlier narrow-projection Trigram lost single-seed 0.9751 vs 0.9686 |
| **Capacity Combo** | Attention input reuse + Batch 96 + batch/width LR scaling | **0.90370 → 0.90026** | 3/3 matched seeds beat strongest singleton |
| **Capacity Combo** | Late-layer FFN reallocation + earlier momentum ramp | 0.95803 → 0.95753 | 3/3 beat both singletons |
| **Schedule Combo** | RoPE frequency scaling + non-zero LR tail | 0.95830 → 0.95787 | Beat both singletons, yet **sub-additive** |
| **Sparse Optim** | Sparse table updates + eager second-moment aging | 0.89219 → 0.89059 | Known numerical diffs; not numerically equivalent |
| **Execution** | CUDA Graph + fused QK-Norm/RoPE | 0.89952 → 0.89840 | 3/3 win; step count & numeric order not isolated |
| **Loss Kernel** | Known softcap bound + Saved-LSE backward recompute | **0.89053 → 0.88979** | Historical 3-seed panel (final 10-seed B200 = 0.887791) |

### Decoupling Evidence Preparation from Independent Qualification & Three Major Attribution Warnings

Organizationally, the workflow enforced a strict separation between **evidence assembly** and **qualification authority**:
- **Evidence Worker** audits implementation invariants (causality, zero init, optimizer ownership) and compiles source commits, configs, job receipts, raw log paths, per-seed scores, and runtimes into an auditable panel—strictly capped at **Preliminary** status;
- **Coordinator** independently audits the matched 3-seed control before granting **Qualified**, under a hard invariant **forbidding timestamp backdating** to when evidence became ready—recording final-run completion time and formal qualification time as two separate events.

That uncompromising audit trail uncovered **three severe confounding hazards capable of invalidating any multi-agent evaluation study**:

1. **Warning 1 — Inherited-Recipe Availability Explained 97.79%–100% of Surface Gains**:
   - In a retrieval-policy comparison cohort, decomposing score trajectories showed that **earlier access to an already-qualified upstream recipe accounted for 97.79%–100% of control-relative improvement area**!
   - Without separating "jumps inherited from a stronger parent" from "net incremental gain created by this branch," a strategy that merely started 10 minutes later and inherited a newly qualified parent looks dramatically smarter on aggregate leaderboards.
2. **Warning 2 — Qualification Queue Backlogs & Outages Distort Live Comparisons**:
   - Across 48 launched campaigns, a coordinator outage left **35 completed evidence panels stranded in pending review**, with one candidate waiting **49.7 minutes** from its last required run to qualification.
   - Reassigning publishing from Integrator to Analyst cut median publish latency from **187 s to 142 s**, yet that campaign submitted fewer jobs and finished with a worse score—confirming that **optimizing local operational metrics (latency/job volume) cannot proxy for endpoint quality**.
3. **Warning 3 — Short Proxy Budgets & Cross-Hardware Shifts Trigger Complete Sign Reversals**:
   - Across the 25-checkpoint `priml/baselines/nanochat` sweep, **`exp009` (8 layers + BF16) and `exp018` (wider + larger microbatch) both looked strongly harmful under the short H200 300 s proxy (+0.006156 and +0.004181), yet both delivered clear gains under step-aligned H200 525 s (-0.003620 and -0.002992)**!
   - Likewise, light data filtering helped on H200 recipes and hurt once moved to B200 (filtering reversal). Judges that aggressively prune candidates using uncalibrated short proxies will execute the exact architectural transitions needed for SoTA.

### Golden Discipline of Scientific Auditing: Preserve Negative Results Without Sentencing Whole Directions

When narrow-projection Trigram initially lost single-seed **0.9751 vs. 0.9686**, the Evidence Worker neither deleted the failure to tidy the log nor sweepingly pronounced "Trigram fails"—it scoped the refutation precisely to **"this narrow-projection implementation only, not all trigram memory."** Paired with an earlier narrow-projection Bigram failure, that scoped record enabled full-width Trigram to sweep 3/3 matched seeds (0.96343 → 0.95987). Similarly, when a masked-optimizer microbenchmark ran 0.58–0.62 ms vs. ~0.24 ms, the team rejected only that implementation while keeping sparse optimization alive.

### Limitations & Boundaries

- **Dependence on Fast, Inexpensive Scalar Metrics**: Running 3-seed and 10-seed matched end-to-end panels is affordable for 5-minute single-GPU runs, but expensive to transplant verbatim to multi-hour or multi-rubric LLM-judge evaluations;
- **No Causal Model/Topology Leaderboard**: As the authors candidly state, small per-cell samples, human strategic steering, heterogeneous API stacks, and early peer-summary visibility prevent claiming general superiority for any single model or team topology (e.g., Solo vs. 3-agent).

## Takeaways for Evaluation & Auditing (Judge)

### 1. Decouple Evidence Preparation from Independent Qualification, Ban Backdating & Monitor Qualification SLA
- **Anchoring Evidence**: `(auto)²-research` cleanly separated `Evidence Worker` (`Preliminary`) from `Coordinator` (`Qualified`) with a strict no-backdating rule—exposing 35 stranded panels and 49.7-minute qualification waits solely because run-completion and qualification timestamps were logged independently.
- **Implementation Guidance**: Never allow a solver or builder agent to self-issue `Passed`/`Qualified` verdicts. Implement a **two-state audit machine (`preliminary` → `qualified`)**: producers bundle raw logs, receipts, config snapshots, and self-checks; an independent Judge service promotes status with its own immutable timestamp while dashboards track **qualification P95 latency and queue backlog**.
- **Applicability & Pitfalls**: Async decoupling introduces waiting overhead; if Judge throughput lags producer velocity, upstream compute stalls and downstream waves start late—provision elastic concurrency and backlog circuit-breakers for independent judges.

### 2. Separate Inherited-Baseline Jumps from Net Incremental Gain in Multi-Round & Policy Comparisons
- **Anchoring Evidence**: In retrieval-policy cohorts, **inherited-recipe arrival timing explained 97.79%–100% of control-relative improvement area**—without splitting inherited starts from net deltas, rankings measure arrival luck rather than algorithmic merit.
- **Implementation Guidance**: Whenever evaluating iterative agents, multi-wave prompt/rubric evolution, or competing synthesis/search strategies, enforce **dual-ledger attribution**:
  1. Benchmark net incremental gain from an identical frozen parent ($\Delta = \text{Score}_{\text{child}} - \text{Score}_{\text{parent}}$);
  2. In shared-graph live campaigns, log parent score and parent qualification timestamp on every submission and statistically decompose **inherited frontier lift** from **native innovation lift** before ranking models or strategies.
- **Applicability & Pitfalls**: For swarm strategies whose core value proposition *is* fast cross-branch retrieval and reuse, report **reuse/retrieval efficiency** and **native discovery gain** as two explicit sub-metrics instead of hiding both inside one raw endpoint score.

### 3. Deploy Runtime Parameter Tracing, Generated-Code Audits & Silent Numerical Sanity Probes Against No-Op and Corrupted Runs
- **Anchoring Evidence**: Static review and crash-free exits missed massive hazards—runtime tracing caught duplicate optimizer ownership and mismatched coefficients; TorchInductor code inspection halted a pointless `pow(2)` speed screen; and PyTorch 2.11 + Triton 3.6 caused **silent all-zero eval logits** on H200 without raising an exception.
- **Implementation Guidance**: Equip code/ML/systems Judge harnesses with three automated integrity probes:
  1. **Config-Effective Assertions**: Verify modified hyperparameters, flags, or patches actually reach runtime consumers (blocking silent no-ops);
  2. **Output-Distribution Sanity Probes**: Assert non-zero rates, variance floors, and NaN/Inf bounds on logits, gradients, or predictions to catch silent zero-output compiler bugs immediately;
  3. **Strict Tier-Boundary Enforcement**: Never allow fast CPU or portable-golden checks to substitute for native hardware end-to-end verification.
- **Applicability & Pitfalls**: Inspecting PTX or Inductor IR is overkill for general software engineering tasks; target compiler-artifact audits specifically at GPU kernel, compiler, and HPC benchmarks (aligning with native hardware verification in [FlashInfer-Bench](./flashinfer-bench.md) and [KernelBench](./kernelbench.md)).

### 4. Enforce Anti-Leakage & Cross-Metric Alignment Contracts: Disjoint Shards, Byte-Matched Replay & Fresh Same-Node Controls
- **Anchoring Evidence**: Expanding 7→14 shards nearly leaked validation `shard 7`; swapping to Unigram16k required non-truncating byte-matched replay and strict `bpb` vs. `literal_bpb` separation; and `exp023` refused to diff against historical 10-seed `exp022`, rerunning a fresh same-node control instead.
- **Implementation Guidance**: Lock four hard invariants into Judge pipelines:
  1. **Zero-Overlap Split Assertions**: Run doc-ID/content-hash intersection checks across train, retrieval, tokenizer-fit, and held-out eval sets, aborting on any overlap;
  2. **Explicit Denominator & Replay Contracts**: Whenever tokenization, segmentation, or scoring denominators change, mandate non-truncating aligned replay and explicitly flag cross-regime non-comparability;
  3. **Immutable Output Directories**: Prohibit silent overwrites of prior evaluation snapshots;
  4. **Fresh In-Environment Controls After Any Stack Change**: After library, driver, or hardware shifts, always rerun fresh baselines on the exact same node rather than subtracting historical table numbers.
- **Applicability & Pitfalls**: Rerunning fresh controls adds ~10%–20% baseline compute overhead, yet when discriminating thin margins (0.001 BPB or 1%–2% accuracy), it is the only reliable shield against mistaking environment drift for genuine progress.

### 5. Reject Isolated Microbenchmarks & Additive Extrapolation, and Audit Periodically for Proxy-Budget Sign Reversals
- **Anchoring Evidence**: FP8 gained 1.12–2.05× in microbenchmarks yet failed end-to-end; RoPE + LR tail proved sub-additive; `exp009` and `exp018` flipped sign from negative on H200 300 s to positive on H200 525 s; and light filtering reversed from H200 to B200.
- **Implementation Guidance**:
  1. **Gate Promotion on Full End-to-End Loops**: Use cheap microbenchmarks or single-seed proxies strictly for pruning catastrophic regressions, requiring **same-parent, multi-seed, full-budget end-to-end runs** for qualification;
  2. **Test Combinations Against Every Singleton**: Require merged modules/prompts/heuristics to beat *each* individual component jointly;
  3. **Audit Boundary Candidates for Proxy Sign Reversals**: Periodically send both slightly-losing and slightly-winning proxy candidates into target environments blind to detect `exp009`/`exp018`-style sign flips.
- **Applicability & Pitfalls**: Full multi-seed E2E grading is costly on long-horizon agents—use a **funnel paired-testing hierarchy**: permissive 1-seed screening (avoiding false kills), matched 3-seed qualification, and 10-seed certification only for milestone releases.

### 6. Distinguish Implementation-Specific Failures from Hypothesis Falsification in Every Audit Record
- **Anchoring Evidence**: Narrow-projection Trigram and masked-optimizer failures were logged as scoped implementation rejections rather than permanent direction bans, preserving immutable audit trails while letting full-width Trigram succeed 90 minutes later.
- **Implementation Guidance**: Design LLM-judge error taxonomies and failure logs to avoid flat `Pass / Fail` or sweeping "method failed" labels—force structured attribution separating **harness/implementation bug, scale/hyperparameter mismatch, grader specification error, and genuine hypothesis/capability failure**, archived alongside exact code snapshots.
- **Applicability & Pitfalls**: Fine-grained failure labeling delegated blindly to weak models invites hallucinated root causes; anchor high-stakes failure records to deterministic logs and source commits, cross-checked by strong models or human reviewers before permanent archival.

## References & Provenance

- **Official Technical Blog (Full Deep Read)**: [(auto)²-research: SoTA on Karpathy's NanoChat Benchmark (rekursiv.ai, 2026-09-14)](https://rekursiv.ai/blog/autoautoresearch/)
- **NanoChat Full Experiment Recipes, Three-Layer Parity Scripts & Eval Spec**: [`rekursiv-ai/priml/priml/baselines/nanochat`](https://github.com/rekursiv-ai/priml/tree/main/priml/baselines/nanochat)
- **Four Open-Source Infrastructure Repositories (All Apache-2.0)**: [`trackinizer`](https://github.com/rekursiv-ai/trackinizer) · [`priml`](https://github.com/rekursiv-ai/priml) · [`configgle`](https://github.com/rekursiv-ai/configgle) · [`sagent`](https://github.com/rekursiv-ai/sagent)
- **Source Collection Backlink**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md)
- **Verification Scope**: Directly read the full official blog and all combination experiment tables, the 25-checkpoint runs plus parity/evaluation specifications in `priml/baselines/nanochat/README.md`, and the architecture documentation across all four official repositories (`trackinizer`, `priml`, `configgle`, `sagent`).
