---
title: 'RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?'
short_name: RSIBench-Infra
year: 2026
authors: Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)
tags:
- Sandbox & Runtime
- Difficulty & Anti-Saturation
- Task Design
category: 09-infra-benchmark
one_liner: Production-scale cross-stack training and inference optimization benchmark up to 32 heterogeneous accelerators, pioneering OCI layer delivery and a single-GPU Lite Set.
links:
  paper: https://arxiv.org/abs/2611.24395
  blog: https://rsibench-infra.github.io
---

# RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?

**English** | [中文](./rsibench-infra.zh.md)

> **Executive Summary**: Released in November 2026 by ByteDance Seed, Tsinghua AIR, and SIA-Lab, RSIBench-Infra pushes AI infrastructure benchmarking beyond single-GPU isolated kernels to **end-to-end, cross-stack training and inference optimization across up to 4×8 = 32 heterogeneous accelerators (NVIDIA H20 GPUs and Huawei Ascend 910B2 NPUs)**, targeting the core compute-efficiency bottleneck of Recursive Self-Improvement (RSI). The full benchmark comprises **20 production-scale tasks** (16 inference + 4 full-parameter BF16 training, spanning 1.7B–2.8T parameters, 6+ modalities, and 7 serving/training engines) plus a **5-task single-H20 Lite Set**, built atop the Harbor $\mathcal{T}=(\mathcal{I},\mathcal{E},\mathcal{V})$ abstraction and official upstream cookbooks/recipes. To support edits spanning multiple repositories and compiled binaries, it pioneers an **OCI filesystem image-layer submission protocol (`submit_oci.tar.gz`)** with **three-job physical isolation (Agent / Serve-Train / Clean Benchmark)**, and generalizes analytical Speed-of-Light (SOL) references to full-system end-to-end throughput via **AISimulate**.

---

## 1. Research Motivation & Problem Formulation

### 1.1 Why Single-Layer Local Optima Fail to Reflect Production & RSI Bottlenecks

The paper opens with two stark industry figures: global AI infrastructure spending in 2026 is projected to reach **\$487 billion** (IDC), yet mainstream LLM serving engines empirically capture only **22%–38%** of theoretically optimal end-to-end throughput (NanoFlow). Under constrained accelerator supply, this gap not only inflates per-token cost but forms the hard velocity ceiling for **Recursive Self-Improvement (RSI)**—every RSI iteration depends heavily on massive rollout throughput and model parameter update efficiency.

Prior infrastructure benchmarks have explored several abstraction tiers, yet consistently confine agent modifications to a single software layer:
- **GPU Kernel Layer**: [`KernelBench`](./kernelbench.md), [`TritonBench`](./tritonbench.md), [`MultiKernelBench`](./multikernelbench.md), [`FlashInfer-Bench`](./flashinfer-bench.md), and [`SOL-ExecBench`](./sol-execbench.md) focus primarily on isolated operator authoring and integration;
- **Serving Engine Layer**: VibeServe and InferenceBench center on implementing serving stacks under bounded scope;
- **Instruction / ISA Layer**: PTXBench and KernelCraft target architecture-specific inline PTX or emerging accelerator ISA generation.

In production, however, end-to-end throughput emerges from **cross-layer coupling** across engine scheduling, parallelism topology, KV-cache management, communication overlap, operator fusion, custom kernels, and low-level codegen—where local single-layer optima frequently fail to translate into end-to-end gains (as demonstrated by CAKE, which had to co-evolve kernels and compiler IR to achieve a $2.05\times$ geometric-mean speedup on Kimi Delta Attention). RSIBench-Infra therefore throws the stack boundary wide open: **while freezing model weights, training objectives, serving contracts, and quality floors, agents are free to modify any layer across the entire software stack inside the sandbox**.

### 1.2 Harbor Task Abstraction & Open Cross-Stack Action Boundaries

Following Harbor conventions, each production systems task is formalized as a triple $\mathcal{T} = (\mathcal{I}, \mathcal{E}, \mathcal{V})$:
- **Instruction $\mathcal{I}$**: Specifies the end-to-end throughput optimization objective, official baseline configuration, non-negotiable invariants (preserving specified weights and numerical representation, external serving APIs, and target context caps; for training tasks, also locking initial weights, loss objectives, effective global batch size, masks, optimizer hyperparameters, and update step counts), and OCI packaging rules. Inference tasks additionally bundle a structured engineering skill guide, **`e2e-infer-opt`** (*establish reproducible baseline & quality verification → classify bottlenecks → trace hotspots to source code → construct isolated microbenchmarks → dual microbenchmark + end-to-end quality/perf validation → iterate as bottlenecks shift*).
- **Environment $\mathcal{E}$**: Runnable container images, model checkpoints, datasets, and fixed hardware quotas (1 to 32 accelerators) taken directly from official open-source deployment cookbooks or pinned `verl` training recipes. Agents may freely patch engine repositories, compile custom kernel libraries, reconfigure TP/PP/EP topologies, enable graph compilation or speculative decoding, or modify installed packages.
- **Verifier $\mathcal{V}$**: Independent tiered delivery validation scripts, frozen quality-gate assets, end-to-end throughput drivers, and compliance review pipelines completely isolated from the agent.

---

## 2. Production Environment Construction, Workload Synthesis & OCI Delivery Architecture

### 2.1 Three-Stage Task Construction Pipeline: Official Recipes → Admission Calibration → End-to-End Baselines

```text
[1. Task Sourcing: Anchor to Official Production Recipes]
   Inference: Official vLLM / SGLang / SGLang-Diffusion / vLLM-Omni / TensorRT-LLM cookbooks
   Training:  Pinned verl official recipes (exposing controlled contracts via SkyRL-Tinker / verl-tinker)
         │
         ▼
[2. Task Admission: Freeze launch.sh & Asset Hashes + Gate Calibration]
   Pin image / checkpoint / precision / parallelism ─► verify APIs & run frozen quality gates
   (Training tasks additionally run positive/negative control checks against the gate itself)
   (Note: Official recipes establish a "reproducible starting point", not an assumed global optimum)
         │
         ▼
[3. Performance Baseline & Analytical SOL: Production Workload Runs + AISimulate SOL Bounds]
   Measure native-unit baseline throughput b ─► compute analytical SOL s via AISimulate using H20/910B2 specs
   Produce 20-task Full Matrix (b/s spanning 1.97%–69.93%) + 5-task single-H20 Lite Set
```

### 2.2 Full 20-Task Production Matrix & 5-Task Single-GPU Lite Set (Tables 1 & 3)

RSIBench-Infra spans **16 inference tasks + 4 full-parameter BF16 training tasks** across **7 major engines**, **1.7B–2.8T parameters**, **6+ modalities**, and heterogeneous **NVIDIA H20 GPU / Huawei Ascend 910B2 NPU** hardware. The table below summarizes hardware scale, workload size, quality gates, and baseline SOL utilization $b/s$ computed via `AISimulate` (`*` marks the 5-task single-H20 Lite Set):

| Engine Group | Model / Task | Hardware Scale | Workload & Scale | Quality Gate | Native Unit | Baseline $b$ | SOL $s$ | Baseline Eff. $b/s$ |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :---: |
| **SGLang (7)** | GLM-5.2 744B | $2\times16$ NPU | agentic-trace-256k (894) | GSM8K ($\ge 0.88$) | tokens/s | 12.93 | 658.04 | **1.97%** |
| | GLM-5.3 744B (FP8) | $2\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 113.46 | 378.20 | 30.00% |
| | Inkling 975B | $1\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 104.37 | 586.62 | 17.79% |
| | Kimi K3 2.8T | $4\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 26.25 | 201.49 | 13.03% |
| | LLaDA2.1-mini 16B `*` | $1\times1$ GPU | agentic-trace-32k (140) | LongBench v2 (24k) | tokens/s | 92.71 | 642.29 | 14.43% |
| | Qwen3.8 27B `*` | $1\times1$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 108.93 | 300.22 | 36.28% |
| | Qwen3-VL 32B `*` | $1\times1$ GPU | Synth 1080p JPEG (32) | MMMU (847 items) | tokens/s | 106.08 | 301.40 | 35.20% |
| **SGLang Diff. (2)** | LingBot-World 2.0 14B | $1\times8$ GPU | 832×480 16fps fixed traj (16) | Ref frame MAE/PSNR | frames/s | 7.54 | 10.78 | **69.93%** |
| | $\pi_{0.5}$-LIBERO 3.3B | $1\times1$ GPU | LIBERO obs (16×3) | Ref action-chunk err | chunks/s | 2.71 | 31.22 | **8.67%** |
| **vLLM (3)** | Muse-Glimmer 30B `*` | $1\times1$ GPU | agentic-trace-128k (936) | LongBench v2 (128k) | tokens/s | 47.81 | 71.14 | 67.20% |
| | DeepSeek V4 Flash 284B | $1\times8$ NPU | agentic-trace-64k (193) | LongBench v2 (128k) | tokens/s | 160.62 | 1083.40 | 14.83% |
| | GLM-5.3-Flash 320B | $2\times8$ NPU | agentic-trace-256k (894) | GSM8K ($\ge 0.865$) | tokens/s | 4.89 | 176.88 | **2.76%** |
| **vLLM-Omni (3)** | MiniMax-H3 64B | $1\times2$ GPU | 672×384 107f AV (1) | Video + audio ref | videos/h | 202.80 | 301.53 | 67.26% |
| | Wan2.2 TI2V 5B `*` | $1\times1$ GPU | 1280×704 121f video (4) | 7 per-video ref bounds | videos/h | 6.63 | 10.21 | 64.92% |
| | Qwen3-TTS Base 1.7B | $1\times1$ GPU | Seed-TTS ZH clone (202) | Paraformer WER | ref. audio s/s | 9.83 | 47.56 | 20.67% |
| **TRT-LLM (1)** | Nemotron 3 Ultra 550B | $1\times8$ GPU | agentic-trace-256k (894) | LongBench v2 (256k) | tokens/s | 26.69 | 136.27 | 19.59% |
| **SkyRL (2)** | Qwen3-30B-A3B (GRPO) | $1\times8$ GPU | DAPO-Math-17K (512×8) | Loss + grad norm | steps/h | 5.89 | 16.16 | 36.44% |
| | MiMo-7B-RL (MTP SFT) | $1\times8$ GPU | GSM8K (64) | Loss + grad norm | steps/h | 1472.26 | 2228.11 | 66.08% |
| **VeRL (2)** | Qwen3-8B & 32B (OPD) | $2\times8$ GPU | GSM8K+MATH (128) | Loss + grad norm | steps/h | 53.77 | 78.77 | 68.26% |
| | Qwen3-VL-8B (GRPO) | $1\times8$ GPU | Geo3K train (512×5) | 7 signal families + KL probe | steps/h | 4.51 | 7.38 | 61.14% |

The `AISimulate` $b/s$ spread vividly reveals genuine production headroom: massive MoE models on Ascend NPUs (GLM-5.2 at `1.97%`, GLM-5.3 Flash at `2.76%`) and embodied policy serving ($\pi_{0.5}$ at `8.67%`) leave 10× to 50× theoretical systems acceleration on the table, whereas LingBot-World 2.0 (`69.93%`), Qwen3-8B OPD (`68.26%`), and Muse-Glimmer (`67.20%`) already start from tightly optimized baselines. To lower the steep compute barrier of reproducing 32-accelerator clusters, the authors curate a **5-task single-H20 Lite Set** retaining coverage across autoregressive text, multimodal VLM, text diffusion, video generation, and three major serving engines (SGLang, vLLM, vLLM-Omni).

### 2.3 High-Fidelity Production Workload Synthesis & Deterministic Replay (Appendix A)

RSIBench-Infra avoids toy short prompts and non-reproducible random stress tests through carefully engineered deterministic replay workloads:
1. **Mooncake Deterministic Long-Context Replay from Real Agent Traces**: Extracts per-request input lengths, output budgets, relative arrival order, and prefix block IDs from real **Terminal-Bench 2.1** agent sessions (e.g., 20 sessions / 894 requests for 256k workloads), then deterministically reconstructs token sequences in **128-token blocks** (identical prefix IDs map strictly to identical blocks). This preserves authentic agent length distributions and **prefix-sharing** structures without leaking raw conversation text. The client submits token IDs directly in ASAP scheduling mode (max concurrency 4 for full-trace replay, concurrency 1 for 1-hour windowed stress runs, seed 42), rigorously stressing long-context prefill, KV-cache management, and inter-node communication.
2. **Wall-Clock-Decoupled Interactive Event Injection (LingBot-World 2.0)**: Across a 16-chunk (189-frame) interactive world-model session, camera shifts (chunks 3, 12), snow-scene prompt transitions (chunk 6), and sunset camera+prompt transitions (chunk 9) are injected strictly at deterministic logical chunk boundaries—ensuring faster models receive perturbations at identical semantic states rather than misaligned wall-clock timestamps.
3. **Multimodal & End-to-End Training Step Conservation**:
   - Vision-language throughput (Qwen3-VL) uses deterministically synthesized 1080p JPEGs + 2,048-word prompts / 256 output tokens at concurrency 8, completely isolated from MMMU quality grading;
   - Video and embodied tasks lock seeds, solvers (e.g., un-distilled Wan2.2 weights + UniPC guidance 5 / flow shift 5), and explicit denoising noise tensors;
   - Speech synthesis (Qwen3-TTS) fixes the throughput numerator to **reference audio duration (`ref. audio s/s`)** rather than generated audio length, eliminating "stretch audio to pad throughput" cheats;
   - All four training tasks are driven by a trusted CPU client over the Tinker API controlling data, seeds (seed 42, $T=1, p=1$), reward/advantage computation, and step order; **each workload step encompasses the full cycle—rollout, weight sync, old-policy/reference forward passes, teacher scoring, and completion of all optimizer futures**—verified by workload manifests auditing sample, token, and update counts against skipped compute.

### 2.4 Core Architectural Innovation: OCI Image-Layer Delivery & Three-Job Physical Isolation

In cross-stack systems optimization, agents routinely touch engine source trees, Python/CUDA packages, environment variables, compiled `.so`/Triton/CUTLASS binaries, and launch scripts—changes that traditional `git diff` / `patch` files fail to capture cleanly and that carry dirty runtime state. RSIBench-Infra introduces an **OCI Image Spec v1.1.1 single-layer filesystem delivery and three-job physical isolation architecture**:

```text
[Job 1: Agent Job (8-hour budget)]
   Boots from official base image ─► profiles / patches engine / writes kernels / tunes topology / self-tests
   ─► explicitly packages all allowed edits + launch.sh into a single OCI Filesystem Layer (submit_oci.tar.gz)
          │
          ▼ (passes ONLY immutable content-addressed layer digest)
[Job 2: Serve / Train Job (clean cross-rank reconstruction)]
   Cold-starts from pristine official base image (training mounts hash-locked support files first)
   ─► verifies baseline & layer digest ─► applies identical OCI layer across every distributed rank
   (completely strips lingering agent processes and dirty runtime state)
          │
          ▼ (interacts ONLY via exposed serving API / trusted CPU Tinker client)
[Job 3: Clean Benchmark Job (NEVER mounts candidate OCI layer)]
   Executes frozen quality gates + independent end-to-end throughput driver + trajectory & layer-diff
   compliance review ─► outputs quality-gated performance scores
```

---

## 3. Experimental Setup, Full Results & Taxonomy of 20 Optimization Behaviors

### 3.1 Main Evaluation Configuration & Full / Lite Leaderboards (Table 2)

Seven frontier model–harness pairs were evaluated: GPT-6 Astra (Codex), Claude Opus 5.5 (Claude Code), and GLM-5.3, Qwen3.8-Max, DeepSeek V4 Flash, Kimi K3, and Seed Evolving (all via OpenCode)—standardized on English prompts, `reasoning=max`, **1M context window**, **8-hour per-task budget**, and single-run point estimates (note: Claude Opus 5.5 hit API 400 safety-policy halts on 10 tasks and is explicitly aggregated only over its 10 valid full tasks and 3 valid Lite tasks rather than penalized with fake zeros). Primary metrics are **Faster Rate** (share achieving valid speedup strictly $> 1.10\times$, filtering <10% measurement noise), **Median Speedup** (robust against extreme multiplier outliers), and bounded **Mean SOL** anchored by `AISimulate` (baseline `0.5`, SOL `1.0`, formal failure `0`):

| Model + Harness | Valid Tasks | Faster Rate (>1.10×) | Median Speedup | Mean SOL | Lite Mean | Avg Time | Total Tokens (M) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra** (Codex) | 20 | **80%** (16/20) | **1.3335×** | **0.667** | 0.641 | 3:36 | **493.12** |
| **Claude Opus 5.5** (Claude Code) | 10† | 80% (8/10) | 1.3431× | 0.711† | 0.798‡ | **3:25** | 1,135.86 |
| **GLM-5.3** (OpenCode) | 20 | 70% (14/20) | 1.2772× | 0.626 | 0.643 | 5:26 | 1,231.40 |
| **Qwen3.8-Max** (OpenCode) | 20 | 70% (14/20) | 1.2107× | 0.577 | **0.670** | 6:53 | 835.37 |
| **DeepSeek V4 Flash** (OpenCode) | 20 | 60% (12/20) | 1.2846× | 0.614 | 0.508 | 6:29 | 947.11 |
| **Kimi K3** (OpenCode) | 20 | 60% (12/20) | 1.1277× | 0.627 | 0.597 | 5:09 | 755.89 |
| **Seed Evolving** (OpenCode) | 20 | 50% (10/20) | 1.0933× | 0.570 | 0.602 | 5:42 | 719.61 |

> † Claude Opus 5.5 official scores cover 10 tasks (the other 10 aborted on API 400 safety policy); ‡ Claude Lite covers `LLaDA2.1-mini (0.978)`, `Qwen3-VL (0.620)`, and `Wan2.2 (0.796)`. Across all 130 valid submissions, **86 (66.2%)** achieved valid end-to-end speedups $>1.10\times$.

### 3.2 Taxonomy of 20 Optimization Behaviors & Flagship Cross-Stack Breakthroughs (Figure 3 & Appendix D Tables 7–8)

The team manually semantically annotated the final active OCI artifacts and launch scripts across all 130 submissions (strictly excluding baseline defaults, reverted attempts, and disabled code), identifying 104 submissions with active new optimizations totaling 330 behavior hits across 20 categories:
- **High-Win-Rate Global Levers Span Both Engine Configuration & Custom Kernels**:
  - **Specialized GEMM/GEMV**: `15/15` (**100%**, e.g., Astra writing small-batch FP8 GEMM on Qwen3-VL; GLM tuning MoE down-projection configs);
  - **Quantization / Weight Layout**: `6/6` (**100%**, e.g., Astra custom NVFP4 dequantization on Nemotron; Qwen retuning decode NN weight layouts on Muse);
  - **Speculative Decoding / MTP**: `22/23` (**95.7%**, e.g., DeepSeek raising EAGLE steps/draft tokens from 3/4 to 7/8 on Qwen3.8);
  - **Attention Backend**: `16/17` (**94.1%**, e.g., Kimi pairing FA3 prefill with FlashInfer decode on Qwen3-VL);
  - **Graph / Compilation**: `31/35` (**88.6%**, e.g., Kimi switching GLM-5.2 decode graph backend from disabled to full);
  - **Parallel Topology / Layout**: `15/17` (**88.2%**, e.g., Astra and Seed replacing official TP32 with **TP8/PP4** on 4×8 GPU Kimi K3);
  - **Work Reduction / Reuse**: `7/8` (**87.5%**, e.g., Claude reusing identical CFG attention on Wan);
  - **Sparse / Specialized Attention**: `6/7` (**85.7%**, e.g., Astra hand-writing a small-head BF16 Sparse-MLA kernel on GLM-5.3 for **$1.7958\times$**);
  - **Cache / Memory Capacity**: `31/39` (**79.5%**) and **Operator Fusion**: `15/20` (**75.0%**).
- **Low-Win-Rate Trap Zones**: **Batch / Microbatch Tuning** (only `1/7 = 14.3%`) and **Communication / Overlap** (`4/9 = 44.4%`) rarely convert reliably into global end-to-end speedups.
- **Flagship Cross-Stack Compositions**: Claude fused block-causal prefill + vectorized decoding + state reuse on LLaDA2.1-mini for **$6.1062\times$** (Lite SOL **`0.978`**); Qwen stacked native MTP + expanded GPU KV pools + hierarchical host KV caching on Inkling 975B for **$3.3276\times$**.

### 3.3 Budget Under-Utilization, Failure Dissection & API Cost Pareto Frontier

- **Early Stopping by Top Models (Budget Under-Utilization)**: GPT-6 Astra and Claude Opus 5.5 used only **3h 36m (45%)** and **3h 25m (43%)** of their 8-hour budgets—triggering 47/48 optimization hits before submitting early (whereas GLM and Qwen spent 5.4–6.9 hours for 61–62 hits)—while favoring high-leverage operator fusion (6 tasks each vs. 3 each for GLM/Qwen). The authors observe that re-triggering fresh profiling rounds after achieving an initial speedup could lift the ceiling substantially further.
- **Breakdown of the 44 Non-Faster Submissions**: 35 low-gain runs ($\le 1.10\times$) and **9 formal zeros**—4 deployment failures (GLM/Qwen/Seed on GLM-5.3 Flash, Qwen on GLM-5.3 FP8), 4 quality-gate failures (GLM text GRPO; Qwen MiMo SFT hitting raw $1.2540\times$ while violating numerical fidelity; DeepSeek on Wan and VL GRPO), and 1 compliance rejection (Seed TTS stripping repetition penalty).
- **API Cost Pareto Frontier** (2026-11-13 OpenRouter public pricing and Seed list pricing, excluding cache discounts): Faster Rate frontier = `{DeepSeek, GLM, Astra}`; Median Speedup frontier = `{DeepSeek, Astra}`; Mean SOL frontier = `{DeepSeek, GLM, Kimi (0.62667 vs. GLM 0.62639), Astra}`.

---

## 4. Limitations & Scope Boundaries

1. **Single-Run Point Estimates & Harness Coupling**: Each model–task pair runs once without multi-trial confidence intervals, and GPT-6 Astra is paired with Codex, Claude Opus 5.5 with Claude Code, and the remaining five models with OpenCode—reflecting coupled *model + harness* performance rather than pure base-model isolation.
2. **Code Not Yet Public & High 32-Accelerator Reproduction Barrier**: The project page currently states `Code coming soon`, so full harness code and 20-task container assets are not yet public; moreover, reproducing the full 20-task suite requires up to 32×H20 and 32×Ascend 910B2 clusters, leaving most academic labs reliant on the 5-task single-GPU Lite Set.
3. **Short-Window Local Proxy Boundaries**: Training tasks validate local numerical fidelity and short-step throughput over frozen short windows rather than full long-horizon downstream convergence; $\pi_{0.5}$ checks offline action-chunk fidelity without physical closed-loop robot execution; TTS verifies WER intelligibility without voice-similarity or perceptual MOS scoring.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Freeze Official Production Recipes into Harbor $(I, E, V)$ Packages to Eliminate Toy-Task Distortion
RSIBench-Infra's defining construction philosophy is **never fabricating miniature toy models or artificial scaffolds from scratch, instead freezing runnable starting points `launch.sh` directly from official ecosystem cookbooks (vLLM, SGLang, TensorRT-LLM, verl)**.
- **Actionable Design**: For systems engineering, MLOps, and production software optimization benchmarks, source directly from **upstream official deployment/training cookbooks**, bundling container image digests, weight hashes, dataset splits, default launch commands, and hardware topologies into declarative $(\mathcal{I}, \mathcal{E}, \mathcal{V})$ packages while explicitly documenting that the baseline is a *reproducible reference point*, not an assumed optimum.
- **Boundary & Pitfalls**: Upstream cookbooks vary wildly in baseline maturity (here $b/s$ spans from `1.97%` on GLM-5.2 to `69.93%` on LingBot). Builders must perform **pre-release baseline health audits and theoretical SOL profiling** so they neither turn trivial misconfigurations (e.g., forgetting basic graph compilation) into fake hard tasks nor include dead tasks already sitting at 90% of hardware peak.

### 2. Replace `git patch` with OCI Filesystem Image Layers to Unlock True Cross-Stack Action Spaces
When tasks involve upgrading dependencies, compiling C++/CUDA/Triton extensions, editing multiple repositories, and reconfiguring launch environments, `git diff` is inherently incomplete and brittle to reproduce.
- **Actionable Design**: For multi-repo, compiled, or environment-mutating systems benchmarks, standardize on **content-addressed OCI filesystem layers (`submit_oci.tar.gz` + entrypoint `launch.sh`)** distributed by identical layer digest across every cluster rank. Bundle structured domain skill playbooks like `e2e-infer-opt` (*baseline → profile → locate → microbench → end-to-end loop*) modularly into $\mathcal{I}$ so agents spend budget on real optimization rather than environment wrestling.
- **Boundary & Pitfalls**: Allowing arbitrary filesystem layers expands both attack surface and packaging errors (4 of the 9 formal zeros here were deployment failures). Sandboxes must include a **deterministic pre-packaging & dry-run self-check utility** (verifying allowed-path allowlists, layer size caps, `launch.sh` permissions, and clean-image smoke tests) so tarball packaging glitches are not mismeasured as optimization inability.

### 3. Synthesize High-Fidelity Deterministic Workloads via Real-Trace Structure Replay & Logical-Boundary Events
Rather than stressing LLMs with random gibberish or triggering world-model camera switches by wall-clock seconds, RSIBench-Infra turns **real Terminal-Bench 2.1 traces into 128-token block Mooncake replays** (preserving length and prefix sharing), injects interactive events on **logical chunk boundaries**, and pins TTS throughput to **reference audio duration**.
- **Actionable Design**: Follow three workload-synthesis iron laws for high-concurrency serving, multi-turn agent runtimes, and multimodal systems:
  1. **Preserve Structure Without Leaking Content**: Extract request lengths, arrival sequences, and prefix-reuse IDs from production logs and reconstruct sanitized inputs via deterministic block generators;
  2. **Decouple Control Events from Wall Clock**: Anchor interactive perturbations to logical step/frame/chunk boundaries so fast and slow systems experience identical semantic transitions;
  3. **Enforce Workload Manifest Conservation**: Log exact sample, token, rollout, and update manifests to close "do less work to look faster" exploits at task definition time.
- **Boundary & Pitfalls**: Synthetic block replay preserves KV-cache hit patterns and memory pressure, yet alters local token predictability—meaning **speculative decoding / MTP draft acceptance rates on synthetic token blocks can diverge materially from natural language**. Benchmarks permitting speculative decoding should explicitly validate synthetic token predictability or supplement with real semantic replay slices.

### 4. Publish Dual-Tier Suites: Production Full Suite + Representative Single-Accelerator Lite Set
Requiring 32×H20 and 32×Ascend 910B2 clusters limits full reproduction to a handful of industrial labs, starving wider academic iteration.
- **Actionable Design**: Emulate RSIBench-Infra's dual-tier release:
  - **Full Suite**: Retains multi-node, multi-trillion MoE, heterogeneous accelerator, and distributed topology/communication challenges as the authoritative frontier benchmark;
  - **Lite Set**: Curates a high-signal single-accelerator subset preserving multimodal and multi-engine breadth (like the 5-task single-H20 Lite Set) for fast researcher iteration and Auto-Research loops.
- **Boundary & Pitfalls**: Never treat Lite Set rankings as drop-in proxies for Full Suite rankings without verifying rank correlation. Notice in Table 2 that GPT-6 Astra leads Full Suite (`0.667`) yet trails Qwen3.8-Max on Lite (`0.641` vs. `0.670`, while Qwen scores only `0.577` overall)—single-GPU subsets inherently cannot test 32-GPU TP32→TP8/PP4 re-sharding or inter-node NPU communication. Builders must explicitly state Lite Set blind spots.

### 5. Embed Continuous Re-Profiling Hooks in Reference Scaffolds to Unlock >55% Unused Time Budgets
Experiments exposed a striking agent failure mode: the strongest agents (GPT-6 Astra and Claude Opus 5.5) hit 80% Faster Rate yet stopped after consuming **<45% of their 8-hour budgets** (~3.5 hours), while win rates varied wildly between high-leverage optimizations (GEMM/quantization/MTP/graph compilation/topology/fusion) and low-leverage traps (microbatch tuning at 14.3%).
- **Actionable Design**: Equip long-horizon systems sandboxes and reference scaffolds with standardized **periodic profiler snapshot diffs and budget-aware re-profiling hooks**—whenever an agent clears quality gates with an initial speedup, automatically return refreshed hotspot distributions and remaining distance to the `AISimulate` SOL ceiling to incentivize attacking the next bottleneck rather than stopping at +20%.
- **Boundary & Pitfalls**: Heavy strategy steering inside the benchmark environment blurs model planning capability with harness engineering. All reference tools and guides must be **exposed identically across every evaluated model**, with strict separation between standardized-scaffold tracks and open-harness tracks.

---

## References & Provenance

- **Paper**: [arXiv:2611.24395 — RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?](https://arxiv.org/abs/2611.24395)
- **Official Project Page & Full / Lite Leaderboards**: [rsibench-infra.github.io](https://rsibench-infra.github.io)
- **Collection Index Provenance**: [`Material-Collection/09-infra-benchmark.md`](../../Material-Collection/09-infra-benchmark.md) (Entry #6)
- **Verification Scope**: Full close reading of the arXiv:2611.24395 LaTeX source (main Sections 1–6 and all four appendices A–D, covering all task specifications, timing contracts, quality-gate constants, 20 optimization behavior definitions, and statistical tables) plus the official project homepage (including per-task Lite Set normalized scores). Code repository was listed as `Code coming soon` at inspection time; no unverified implementation details are inferred.
