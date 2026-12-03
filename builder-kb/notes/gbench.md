---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- Sandbox & Runtime
- Behavioral Probing & Filtering
category: 19-auto-benchmark
one_liner: "DeepMind's unified open-model evaluation and serving harness using progress relays, dual-UID air-gapped sandboxes, and pooled orchestration to eliminate silent distortion."
links:
  code: https://github.com/google-deepmind/gbench
---

# gBench: Performance and Capability Benchmarks for Open Models

**English** | [中文](./gbench.zh.md)

> **Executive Summary**: `gBench` is Google DeepMind's open-source (Apache-2.0, 2026) unified capability evaluation and serving stress-testing engineering harness for open-weight LLMs and VLMs. Through a single OpenAI-compatible `/v1` interface, it bridges **four pillars**: 86 canonical academic and agent evaluation suites (plus 2 heavyweight container suites requiring explicit opt-in), a 16-case deterministic Golden Set deployment smoke suite (with built-in chat-template twin isolation pairs), the 60-scenario GemmaClaw multi-turn agentic quality suite, and open-loop serving stress tests with P99 SLO certification. Viewed from a dataset and benchmark construction runtime perspective, `gBench`'s core engineering contribution is not a single new question set, but a systematic cure for the most insidious infrastructure distortions in large-scale agent and multimodal benchmarking: replacing fixed hard timeouts that truncate long decodes with a **progress-driven `EndpointRelay`**, eliminating agent credential theft via **dual-UID air-gapped containers + a host-side Unix socket key relay**, and turning a 783-minute serial sweep of 84+ suites into a reproducible, auditable, horizontally scalable production runtime via **fully snapshot-pinned local Docker images and a pooled orchestrator** (`--preflight` / `--smoke` / `--parallel-suites` / `--shard`).

## Motivation & Core Problem: Why Open-Model Evaluations Keep Misfiring

In `docs/GOSPEL.md`, the Google DeepMind team points directly to a structural blind spot before releasing or deploying open-weight models: engineering teams must simultaneously answer two tightly coupled questions—**"How fast can this model run under this hardware and inference-engine configuration?"** and **"Under this concurrency and serving setup, do reasoning and tool calling still stay correct?"** In practice, however, these two questions have long been fractured by three splits:

1. **Performance tools and capability scripts live in separate worlds**: Throughput/latency tools (such as `vllm bench serve`) only report tokens/s and TTFT, while academic evaluation harnesses only report static dataset accuracy. Because they run under different serving flags, context lengths, and decoding templates, teams cannot verify whether high concurrency or a new inference optimization silently broke reasoning correctness or tool calling.
2. **Evaluation scripts are tightly coupled to a single inference backend**: Most benchmarks hardcode a specific SDK or local HuggingFace inference path; switching between vLLM, Ollama, or managed Cloud Run endpoints forces teams to rewrite the harness.
3. **Unguarded hardware tiers, runtime environments, and hidden timeouts**: Without standardized GPU tier validation and load-shape definitions, cross-hardware scores become incomparable. Worse still, in large-scale agent benchmark sweeps, infrastructure failures—hidden 600-second timeouts buried in underlying clients, exhaustion of Docker's default 31-subnet address pool, cross-suite port collisions, or silent chat-template corruption on the inference server—are routinely recorded as **0% model scores** with no alarm, severely contaminating evaluation conclusions.

`gBench`'s overarching design philosophy is to **treat the evaluation scaffold and runtime environment as first-class citizens on par with model weights**: all four pillars share the same `/v1` protocol surface, the same `(subject_id, scaffold_id)` dual-hash contract, and the same honest engineering discipline of **never silently reporting 0 when infrastructure fails**.

## System Overview: Unified `/v1` Interface & Four-Pillar Architecture

`gBench` can either automatically launch, monitor, and tear down a local vLLM server, or target any external OpenAI-compatible endpoint via `--remote-endpoint <URL>/v1` (verified against vLLM, Ollama, and Cloud Run). Its layered architecture is structured as follows:

```text
+===================================================================================+
|                      gBench CLI / Pool Orchestrator / Web UI                      |
|   --preflight (30s check) | --smoke (1-sample probe) | --parallel-suites / --shard|
+===================================================================================+
         |                          |                         |                |
         v                          v                         v                v
+-----------------+      +--------------------+     +------------------+  +-------------+
| Tier 1: Evals   |      | Tier 2: Golden Set |     | Tier 3: Agent QA |  | Serving/SLO |
| 86(+2) suites   |      | 16 deterministic   |     | GemmaClaw 60     |  | Throughput/ |
| 6 cap. pillars  |      | w/ template twins  |     | Dual-UID air-gap |  | Open-loop   |
+-----------------+      +--------------------+     +------------------+  +-------------+
         |                          |                         |                |
         +----------+---------------+------------+------------+                |
                    |                            |                             |
                    v                            v                             |
         +---------------------+     +-------------------------+               |
         |    EndpointRelay    |     |   Unix Socket Key Relay |               |
         | Progress/Shape/Probe|     | (Keys stay on host only)|               |
         +---------------------+     +-------------------------+               |
                    |                            |                             |
                    +-------------+--------------+-----------------------------+
                                  v
+===================================================================================+
|                    OpenAI-Compatible REST API (/v1)                               |
|  Mode A: Local managed vLLM (reads config.json to verify GPU/TPU tier & timeout)  |
|  Mode B: External endpoint (--remote-endpoint; GKE multi-Pod async_proxy.py)      |
+===================================================================================+
```

### 1. Automatic Model Discovery, Hardware Tier Validation & Context Isolation

Rather than maintaining a static model whitelist, `gBench` parses HuggingFace `config.json` directly to extract total parameter count (`total_params_b`), MoE topology (`num_local_experts`, `num_experts_per_tok`), multimodal flags (`vision_config`), and maximum positional context (`max_position_embeddings`), enforcing three runtime hardware safeguards:

- **Recommended GPU tiering & hard validation (`validate_gpu_config`)**: Assuming 80 GB datacenter accelerators (estimating BF16/FP16 weights at 2.0 B/param, FP8/INT8 at 1.0 B/param, INT4 at 0.5 B/param), baseline tiers are: `<= 20B` recommends 1 GPU (TP=1), `20.1B–80B` recommends 2 GPUs (TP=2), and `> 80B` recommends 8 GPUs (TP=8). Local runs must explicitly pass `--num-gpus` (restricted to 1/2/4/8/16); deviating from the recommended tier emits a warning, while insufficient VRAM or too few free GPUs (requiring zero active compute processes and at least 80% free memory) immediately rejects execution. Devices can be pinned by index or UUID via `--gpus` (setting `CUDA_DEVICE_ORDER=PCI_BUS_ID`), with native support for Cloud TPU (`TPU_ACCELERATOR_TYPE`) and external vLLM platform plugins (`vllm.platform_plugins`).
- **Scale-adaptive startup timeouts**: Accounting for parallel weight loading and CUDA Graph compilation in large models, local server startup timeout is computed dynamically as:
  $$\text{TimeoutSeconds} = \max\Big(600,\ \min\big(3600,\ (300 + 10 \times \text{params\_b}) \times 3 \times (1.3 \text{ if MoE else } 1.0)\big)\Big)$$
  Because Cloud TPU must compile XLA programs across distinct batch shapes, its timeout is multiplied by an additional 3× (capped at 7,200 s).
- **Environment decoupling between serving benchmarks and capability evaluations**: Serving stress runs pin `max_model_len=4096` (or the exact `--campaign` budget), explicitly disable Prefix Caching, and inject a per-run random salt (nonce) into every prompt alongside per-image independent encoding—completely eliminating artificially inflated throughput from cache hits. In contrast, capability evals, Agentic Quality, and Golden Set runs expose the model's native context window (e.g., 128K/256K for Gemma 4), keep Prefix Caching enabled, and default to `--max-logprobs 100` to satisfy `mmlu` (`logprobs=100`) protocol requirements.

### 2. Three-Tier Capability Evaluation Stack & Serving Stress Pillar

| Pillar | Scale & Entry Point | Task Structure & Runtime Mechanism |
| :--- | :--- | :--- |
| **Tier 1: Academic & Domain Evals** | `--evals all` includes **86** canonical Python suites + **2** heavyweight opt-in suites (`ui_control_osworld`, `swe_lancer`) | Spans 6 capability pillars (General Knowledge & Scientific Reasoning, Math & Proofs, Coding & Algorithms, Long-Context & Retrieval, Tool Use & Agentic Workflows, Multimodal Vision & Grounding); vision benchmarks forward raw dataset bytes without re-encoding; supports `--eval-plugins-dir` dynamic plugins and `--eval-custom-jsonl` zero-code datasets. |
| **Tier 2: Golden Set Smoke Suite** | `--golden-only`, **16** deterministic checks | Covers code execution (isolated namespace `python_exec`), math, tool calling, strict JSON, safety refusal, multimodal vision/audio (missing modalities automatically recorded as `not_applicable` and excluded from the denominator), and 4 **chat-template sensitive twin pairs**. |
| **Tier 3: Agentic Quality** | `--quality-only`, pinned to a specific GemmaClaw commit (e.g., `d8bc6989` with **60 scenarios**) | Tests multi-turn tool use, session memory retrieval, and plugin routing; executes inside a locally built and cached air-gapped `gbench-quality` Docker image; auxiliary model calls, image generation, and embeddings route through the host-side Gemini Relay and log `gemini_calls` in results. |
| **Serving & Stress Performance Pillar** | `--campaign` (6 production load shapes) & `--stress-test` open-loop sweep | 6 predefined load shapes: `chat-like` (ShareGPT V3), `agentic` (8000/400), `prefill-heavy` (8192/128), `decode-heavy` (128/2048), `mixed` (4096/1024), `long-decode` (8192/8192); open-loop Poisson sweep probes a `[pass, fail]` bracket in 2× steps, then certifies maximum sustainable QPS using a P99 SLO certification queue of ≥1,099 requests (~1,400 issued, ±9% precision). |

Notably, 2 highly host-intrusive heavyweight suites are deliberately excluded from `--evals all` and run only when explicitly named: `ui_control_osworld` requires `/dev/kvm` nested virtualization and Ubuntu `qcow2` images (typically absent on standard GPU inference hosts), while `swe_lancer` requires pulling roughly **1.3 TB** of task images and its upstream harness mutates host `DOCKER-USER` iptables rules. Two additional entries—`lmarena_web_agent` (slated for replacement by canonical WebArena) and `cybergym` (whose earlier text-only stand-in was removed)—are explicitly unregistered and listed only on the roadmap, strictly upholding the principle of **"omit rather than substitute with low-fidelity proxies."**

## Deep Dive into Core Runtime & Sandbox Mechanisms

### 1. `EndpointRelay`: A Five-Layer Anti-Distortion Relay for Long-Horizon Agents

Across 15+ external agentic harnesses—including SWE-bench (Live / Pro / Multilingual / Multi-SWE / Verified), Terminal-Bench 2.1, SkillsBench, TAU-2/3, ToolBench, GAIA2, WildClawBench, Aider Polyglot, and BFCL v4 Agentic—upstream harnesses often cannot safely talk directly to the target `/v1` endpoint (they need credential injection, thinking-mode toggles, token caps, or protection against silent timeouts). `gBench` implements a unified `EndpointRelay` proxy in `swebench_common.py`, providing five critical runtime guarantees:

1. **Replacing blind hard timeouts with a "true progress clock"**:
   - Conventional 600 s or 3,600 s fixed socket timeouts both falsely kill legitimate ultra-long thinking/context generations (262,144 tokens at 120 tok/s already takes 2,185 s unloaded, and 1.4–2.4× longer under multi-suite shared-server contention) and fail to catch true server deadlocks promptly.
   - `EndpointRelay` defines "progress" via two observable signals: (a) any genuine `data:` SSE event in a streaming response (**deliberately excluding** vLLM's empty `: keep-alive` SSE comments); or (b) when a request sees no events for `IDLE_TIMEOUT_S` (default 300 s), polling vLLM's root `/metrics` twice spaced `PROGRESS_CONFIRM_S` (30 s) apart to verify per-Data-Parallel (DP) rank advancement across:
     - Token counters: `vllm:generation_tokens_total + vllm:prompt_tokens_total + vllm:iteration_tokens_total_sum + vllm:prefix_cache_queries_total`;
     - **KV-Cache occupancy (`vllm:kv_cache_usage_perc`)**: A crucial insight is that vLLM only increments `prompt_tokens_total` upon emitting the *first output token*, so during ultra-long prefills every token counter stays completely frozen—yet every prefill chunk allocates KV blocks, causing `kv_cache_usage_perc` to change continuously.
   - As long as at least one engine advances and **no DP engine holding active requests (`running + waiting > 0`) is stalled**, the relay declares the server healthy (queuing, prefilling, or preemptively recomputing) and grants another 300 s window. If all engines stall or any loaded DP engine hangs, the relay trips cleanly in ~330 s and returns HTTP 504 (`stalled_no_tokens`, attributed to endpoint failure rather than model error).
   - A dynamic total-duration safety cap still prevents infinite hangs: `request_total_s = max(TIMEOUT_S, base.request_timeout_s(budget) + 120)` (assuming a 8 tok/s floor: ~9,512 s for a 65K budget, or ~34,088 s for an uncapped 262K window).
2. **Dismantling hidden client timeout ceilings & premature-disconnect auditing (`client_close_ages`)**:
   - The relay automatically logs the lifetime of every request where the client closes the connection before the relay finishes responding, bucketing durations (`<60`, `60-300`, `300-590`, `590-610`, `610-1790`, `1790-1810`, `1810-3600`, `>=3600` seconds) and raising a `client_timeouts_suspected` alert whenever disconnects cluster around known implicit SDK timeout windows (600 s ±10 s, 1,800 s ±10 s, 3,660 s ±10 s).
   - In parallel, it overrides SWE/agent client configurations so client timeouts are explicitly set to `relay_limit + 60 s` (inversely, TAU-2/3 sets `relay_limit = client_timeout + 120 s`) and disables hidden SDK transport retries (`AGENT_CLIENT_RETRIES = 0`), completely stopping clients from silently dropping long decodes and resampling.
3. **Byte-level passthrough by default & streaming-reassembly divergence warning**:
   - Unless `GBENCH_RELAY_STREAM_UPSTREAM=1` is explicitly enabled, the relay refuses to rewrite non-streaming requests into upstream streams and reassemble them—empirical tests revealed that vLLM's streaming and non-streaming paths are not byte-equivalent (detailed in the empirical section below).
4. **One-turn follow-up smoke interception (`smoke_replies=N`)**:
   - In `--smoke` mode, the relay computes a `conversation_fingerprint` from the session's first user message and lets the first $N$ (default 1) complete 2xx model replies pass through. Once the agent parses the reply, executes its tool/shell action, and submits the next turn with a **grown message list**, the relay immediately intercepts the call and returns HTTP 400 `GBENCH_SMOKE_STOP` (without hitting the model or counting as an upstream error), marking `follow_up_arrived = true` (tallied in `smoke_second_requests`). If the follow-up message list did not grow (e.g., a bare retry), it is logged as `stopped_without_growth`. This verifies the genuine end-to-end tool execution loop across 17+ heavyweight agent suites in minutes rather than hours.
5. **Non-blocking request-shape auditing (`shape_check`) & automatic `max_tokens` backfilling**:
   - Before forwarding requests, the relay audits `temperature`, `chat_template_kwargs.enable_thinking`, and `max_tokens` against the run configuration and records any mismatches. For the 17 upstream agent suites (`AGENT_MAX_TOKENS_SUITES`) that omit `max_tokens` by default, the relay automatically injects the run's `--max-output-tokens` (preventing a single runaway generation from filling a 262K window for half an hour) while honestly recording `max_tokens_from_run` and updating `leaderboard_comparable_reason`.

### 2. Defense-in-Depth Secret Isolation & Least-Privilege Container Security

For agent benchmarks featuring arbitrary code execution (`exec`) or shell access, `gBench` demonstrates a rigorous **Zero-Key-Reach sandbox architecture**:

```text
+-----------------------------------------------------------------------+
| Host (gBench process — sole holder of GEMINI_API_KEY / VLLM_API_KEY)  |
|  └─ Unix Domain Socket Relay (0711 dir, checks x-gbench-relay-token)  |
|      ├─ Allows only 4 Gemini models × 4 methods (POST, max 64 MiB)    |
|      └─ Allows only POST /chat/completions, /completions, GET /models |
+----------------------------------^------------------------------------+
                                   | read-only bind mount /run/gbench-relay:ro
+==================================|====================================+
| Docker Container (gbench-quality): --network none --read-only         |
|  --cap-drop ALL --cap-add SETUID/SETGID --security-opt no-new-privs   |
|  --pids-limit 8192 --tmpfs /tmp,/home/qa (lo only; no net/metadata)   |
|                                                                       |
|  [UID 10002: gbrelay]                     [UID 10001: qa]             |
|   quality_relay_forwarder.py   <--127.0.0.1:18431--  GemmaClaw Suite  |
|   (reads token via stdin pipe, never disk/env)    + Model Exec Tools  |
|   (qa cannot read /proc/pid/environ|mem|maps|fd)  (zero real secrets) |
+=======================================================================+
```

- **Dual-UID process isolation (`docs/quality.md`)**: The container launches with `--network none` (blocking both the external internet and cloud metadata services such as `169.254.169.254` / `metadata.google.internal`) and a `--read-only` root filesystem. The entrypoint starts as root (retaining only `SETUID`/`SETGID`), reads a one-time relay token from the first line of a `stdin` pipe (so it never appears in argv, env vars, or disk files), spawns the local forwarder under `uid 10002 (gbrelay)` listening on `127.0.0.1:18431`, and launches the evaluation suite and model tools under `uid 10001 (qa)` (dropping all capabilities upon UID switch, combined with `no-new-privileges` to block privilege escalation). `tests/test_quality_isolation.py` empirically verifies from inside the container that `qa` can neither read `gbrelay`'s memory, environment variables, or file descriptors, nor write to `/opt/gemmaclaw` or `/usr` (`EROFS`).
- **Build-time & host-side leak prevention**: Before building images, `git archive` output is scanned end-to-end for accidentally bundled Gemini or endpoint credentials; host-side `git` commands force `-c core.hooksPath=/dev/null -c core.fsmonitor=false` to neutralize malicious repo hooks and strip dozens of common cloud/LLM credential environment variables. After container exit, only whitelisted regular JSON files (rejecting symlinks and files >64 MiB) are extracted into memory via `docker cp`—**container artifacts are never written directly to host paths or executed on the host**.
- **Separating tool containers from credentialed-server containers (`mcp_atlas`, `mcp_bench`)**: For MCP servers requiring third-party API keys (e.g., 35/36 local MCP servers in `mcp_atlas`, and 28 real MCP servers in `mcp_bench`, where 28/28 connectivity and tool-listing readiness are enforced before execution), all external credentials are strictly injected into an isolated **Credentialed-Servers container** (with zero shell, code-execution, or file I/O tools), physically separated from the container where the evaluated model runs shell/code tools. Judge Gemini keys likewise never enter any container.

### 3. Reproducible Image Pinning, Docker Subnet Pool Governance & Large-Scale Orchestration

To make 86 heterogeneous suites reproducible across multi-machine, long-running sweeps, `gBench` engineers four foundational infrastructure layers:

1. **Full-chain snapshot-level image pinning (`docs/evals/docker-sandboxes.md`)**: Every local image pins its base image by `@sha256:...` digest. Core SWE/agent images (`gbench-mini-swe-agent-v2`, `gbench-swe-bench-pro-v2`, `gbench-wildclawbench`, `gbench-skillsbench`, `gbench-swebench-v5`, etc.) not only lock Python packages via constraint files or `uv.lock`, they even pin Ubuntu/Debian OS packages to an exact snapshot timestamp (e.g., `20260925T120000Z`), cap npm/uv resolution to exact cutoffs (`NPM_CONFIG_BEFORE=2026-09-26T00:10:00Z`, `--exclude-newer 2026-10-10T19:31:32Z`), and freeze the full installed package manifest inside the image at `/opt/gbench/dpkg-versions.txt` for cross-day diffs.
2. **Docker subnet-pool exhaustion protection (`--calibrate`)**: Docker's default `default-address-pools` supplies only **31 subnets** (including `192.168.0.0/16`, which frequently collides with corporate LANs). Concurrently launching `terminal_bench` / `swe_bench_pro` / `swe_lancer` (each trial creates its own Compose network) readily exhausts the pool. `gBench` documents a painful real incident: an earlier `--sandboxes 32` run of `terminal_bench` silently lost **69/89 tasks** to subnet exhaustion and reported a meaningless **6.74%**. Now `gbench --calibrate` checks `Docker networks: N free of M` before launching, refuses to run if `--sandboxes` exceeds available subnets, and prescribes a collision-free `/14` sliced into `/24` (1,024 subnets) `daemon.json` configuration.
3. **Three-stage sweep workflow (`--preflight` → `--smoke` → `--parallel-suites N`)**:
   - `--preflight`: Sends zero LLM requests and builds zero images; serializes checks within resource families (preventing races such as BFCL and BFCL-v4-agentic writing to the same probe file) while multithreading across families, completing all 84-suite pre-checks in ~**31 seconds** (≥100 GB free disk, Docker daemon health, host and container-bridge connectivity to `/v1/models`, local images, and external API keys).
   - `--smoke`: Follows `--preflight` by launching a single-sample subprocess per suite through a transparent recording proxy (`smoke_tap.jsonl`), running an ordered 8-stage verdict pipeline (`pre-check` → `hang`/`deadline` → `result` → `harness` → `reply` → `request shape` → `tool execution` → `scoring`) while forcing `accuracy: null` and `smoke: true` so smoke outputs are never mistaken for real scores.
   - `--parallel-suites N`: Runs each suite in an isolated subprocess (separate working directory, env, and crash domain), schedules by **Longest Processing Time first (LPT)** using historical wall-clock timings (`pool_durations.json`), enforces **14 resource-conflict family caps** (e.g., `swe` capped at 2 to avoid Docker socket/disk saturation; `gaia_ports` capped at 1 to avoid `18789–18795` port collisions; `code_judge` capped at 1 to eliminate CPU timing interference; `long_context` capped at 2 to prevent 128K prompts from blowing out KV cache; `search` auto-splitting `GBENCH_SEARCH_MAX_RPS / k` where $k=\min(\text{selected}, N, 4)$), and gates admission via vLLM `/metrics` (`running + waiting < 48` before admitting the next suite).
4. **Deterministic distributed sharding & lossless merging (`--shard I/N` & `--merge`)**: Supports two horizontal scaling modes: (a) "one client to many Pods" via `vllm-gke.yaml` + `scripts/async_proxy.py` round-robining across GKE vLLM Pods (explicitly setting `--max-connections 0` to lift aiohttp's default 100-connection ceiling and raising process file-descriptor limits); and (b) "multi-node sharding + merge" where `--shard I/N` round-robin slices a deterministically ordered sample list, annotates every trace with `global_idx` and `sample_key`, and guards shared directories with per-run timestamped folders + `.gbench-run.lock` exclusive locks. `--merge` strictly checks shard completeness and disjointness, verifies matching `scaffold_id` / commit / `--eval-limit`, invokes dedicated `merge_shards` recomputation for 24 macro-metric or corpus-metric suites (`lcb`, `coco_caption`, `tau2`, `terminal_bench`, etc.), and hard-fails with exit code 2 without writing partial outputs if any shard is missing or mismatched.

## Empirical Engineering Validation, Counterintuitive Findings & System Boundaries

Because `gBench` is an engineering harness repository rather than a model-ranking paper, its documentation validates its anti-distortion mechanisms directly through large-scale real sweeps and controlled experiments rather than leaderboard claims:

| Empirical Case & Date | Experimental Setup | Exposed Silent Distortion / Key Finding | Engineering Fix & Quantified Impact |
| :--- | :--- | :--- | :--- |
| **84-Suite Full Smoke Sweep** (2026-10-09/10) | `--eval-limit 5`, serial first then manual 3-way split | ① Serial sweep took **783 min**, and 5 of 7 hard failures were missing keys/images that crashed only at the end of the queue; ② Manual 3-way split was blocked 3 h 29 min by `swe_bench_live`, while `gaia`/`gaia2`/`wildclawbench` collided on ports `18789–18795`; ③ `litellm 1.87` inside `swe_agent` hid a **600 s** client timeout with 3 retries, silently truncating and resampling at least **12** legitimate long decodes; ④ `skillsbench` had `thinking_applied: false` under `--thinking`. | Introduced `--preflight` (clears prerequisites in 31 s), 14-family pooled scheduler, and `EndpointRelay`; removed the hidden 600 s ceiling and added `client_close_ages` auditing. |
| **84-Suite End-to-End `--smoke` Replay** (2026-10-11) | `--parallel-suites 8` (`smoke-10-11-031629`), Gemma-4-26B-A4B-it | Cumulative suite time 269 min, wall-clock **42.4 min** (37 s preflight + 41.8 min pool); bottlenecks revealed that keyless endpoints bypassed the relay, causing `terminal_bench` to run all 5 trials × 17–32 turns (2,285 s) and `aider_polyglot` (no `max_tokens`) to fill the entire 262,144 context window (1,860 s). | Removed the API-key gate on the relay (always mounted even for keyless endpoints); `terminal_bench` smoke dropped from 38 min to **3.9 min**; scheduler replay showed concurrency 12 is the optimal knee (projected pool time cut to **22.2 min**, peak concurrency ≤44 below the 48 gate). |
| **Ultra-Long Prefill Progress False-Positive Test** (2026-10-11) | vLLM 0.26.1rc1, `gemma-4-26B-A4B-it` (DP=2, T=0) | During 182K and 254K-token prefills, all vLLM token counters remained flat for **7.3 s** and **12.5 s** respectively; under tightened test windows (2 s idle / 3 s confirm), healthy servers were falsely killed with 504 `stalled_no_tokens`. | Added `vllm:kv_cache_usage_perc` (updating every 0.5 s during chunked prefill); 254K requests flipped from failing to **2/2 returning 200**. |
| **Streaming-Reassembly Equivalence Control** (2026-10-11) | 13 paired requests, same model at T=0 comparing native non-streaming vs reassembled streaming | Although all 13 pairs generated identical token IDs, **2 pairs diverged in semantic/format output**: ① when prose preceded tool calls, streaming preserved trailing `"\n\n"` while non-streaming stripped it; ② under `tool_choice="required"` + thinking, streaming returned `finish_reason="stop"` whereas non-streaming returned `"tool_calls"`. | Kept `GBENCH_RELAY_STREAM_UPSTREAM` disabled by default, enforcing byte-level passthrough so the relay never silently alters agent-visible response semantics. |
| **Docker Subnet Exhaustion Incident** | `terminal_bench` `--sandboxes 32` on default Docker daemon | Exhausting Docker's default 31 subnets killed **69/89 tasks** with empty-trajectory `RuntimeError`, yet early reporting logged a spurious **6.74%** score. | Upgraded to `completed_with_errors` (excluded from denominator) + hard pre-run rejection via `--calibrate`. |

**Explicit System Limitations & Boundaries**:
1. **Opacity of black-box remote endpoints**: When evaluating external APIs via `--remote-endpoint`, `serving_environment` can only hash the endpoint URL and cannot pin the server's true quantization precision, minor engine version, or hidden soft token budget; likewise, `subject_id` hashes only model ID and format rather than underlying weight-file SHA256 digests.
2. **Gemini substitutions for closed-source dependencies in select agent suites**: Search in `bfcl`/`mcp_atlas`, dense embeddings in `tau3`, and auxiliary models in `quality` route through Gemini APIs (honestly flagged as `leaderboard_comparable = false`); strict reproduction of original upstream leaderboards still requires restoring original upstream services.
3. **Single-request hang blind spot for non-streaming calls on shared servers**: Under `--parallel-suites` / `--smoke`, when the inference server continues generating tokens for *other* concurrent suites, engine-level `/metrics` counters keep advancing; thus if a single non-streaming request hangs silently inside the server, the progress clock cannot distinguish it from normal queuing and must fall back to the outer total-duration safety cap or `GBENCH_SMOKE_DEADLINE_S`.
4. **Orphaned nested Compose artifacts after forced termination**: If SIGTERM or timeout interrupts a harness (such as Harbor) that launches secondary `docker compose` stacks via the Docker socket from inside a container, secondary containers and networks may linger; the pool orchestrator can only emit cleanup warnings and remediation commands.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Build a "Zero-Cost Pre-Filtering Liveness Funnel": Embed `--preflight` and `smoke_replies=1` into the Task-Synthesis Pipeline

- **Source anchor**: `gBench`'s 84-suite sweep proved that most large-scale benchmark crashes occur at the infrastructure and contract layer (missing images, port collisions, broken env vars, mismatched tool schemas), wasting 783 serial minutes only to surface zero-minute defects at the tail of the queue. Its remedy is a 31-second, zero-LLM `--preflight` paired with `EndpointRelay`'s 1-turn `smoke_replies=1` probe (verifying `follow_up_arrived`, cutting `terminal_bench` smoke from 38 min to 3.9 min).
- **Actionable implementation**: Whenever AutoBench synthesizes a batch of new tasks or sandbox environments, enforce two cheap gates before spending budget on full difficulty-calibration rollouts:
  1. *Static & Environment Preflight*: Concurrently verify container images, port availability, free Docker subnets, read-only/writable mount permissions, required data artifacts, and executable grading scripts;
  2. *1-Turn Action Loop Smoke Probe*: Place a lightweight relay proxy in front of a cheap reference model, allow turn 1 to complete and execute its tool action, and immediately terminate the episode with a custom stop code once turn 2 arrives with a genuinely expanded message history (proving response parsing, sandbox execution, and observation return all work end-to-end).
- **Boundaries & pitfalls**: As `docs/relay.md` warns, if an agent framework rebuilds the entire prompt from scratch each turn instead of appending conversation history (changing the first user message), a `conversation_fingerprint` hashed from the first user message breaks and must switch to an explicit `X-Session-ID` header. Moreover, smoke probes validate plumbing, not solvability or difficulty—smoke outputs must always carry `smoke: true` and be barred from entering official dataset quality metrics or reusable caches.

### 2. Enforce "Dual-UID Air-Gapped Containers + Host-Side Credential Relays" on Every Code/Shell Synthesis Sandbox

- **Source anchor**: `gBench`'s `gbench-quality` (`--network none` + `--read-only` + `uid 10001 qa` / `uid 10002 gbrelay` process isolation + stdin token delivery + strict path/model allowlist forwarding) and `mcp_atlas`/`mcp_bench`'s separation between credentialed-server containers and model code containers structurally eliminate API-key exfiltration via `/proc`, environment variables, or cloud metadata endpoints.
- **Actionable implementation**: When building synthetic environments that invoke search APIs, simulated user LLMs, databases, or third-party SaaS tools, **never** inject real API keys, proxy passwords, or cloud credentials into model-accessible containers via `docker run -e`. Use a standard security template: (1) default model sandboxes to `--network none` (or a single unidirectional Unix socket / isolated bridge); (2) keep all real secrets strictly inside a host-side relay process or a separate credentialed-service container with zero shell/file tools; (3) parse all sandbox output files purely as data—reject symlinks, cap file sizes, and never execute container artifacts on the host.
- **Boundaries & pitfalls**: Not all web-research benchmarks requiring live internet access can run under `--network none`; in those cases, pair container execution with `container_guard`-style cloud-metadata blocking (`169.254.169.254` and host RFC1918 subnets) plus a domain-allowlisted HTTP proxy, while scanning repos for leaked keys and disabling `git hooks` prior to image builds.

### 3. Protect Long-Horizon / High-Thinking Data Collection with "Progress Clocks + Hidden-Client-Timeout Auditing"

- **Source anchor**: `gBench` caught `litellm 1.87` silently enforcing a 600 s client timeout that dropped and resampled 12+ legitimate long decodes, and discovered that token counters freeze for 12.5 s during 254K prefills—causing naive token-counter watchdogs to kill healthy servers—before solving both with `SSE data:` + `/metrics` (including `kv_cache_usage_perc`) + `client_close_ages` histograms.
- **Actionable implementation**: Whether generating reference trajectories/seed tasks with frontier reasoning models or calibrating long-horizon agents (64K+ outputs or 128K+ brownfield repos), the inference gateway must: (1) explicitly override default connect/read timeouts across all underlying SDKs (OpenAI / LiteLLM / httpx) and disable silent retries; (2) replace flat 5- or 10-minute cutoffs with active progress heartbeats (streaming bytes, inference-engine KV occupancy, or sandbox CPU/IO/log activity); and (3) log a histogram of premature client disconnect ages to automatically catch hidden timeout spikes clustering at 600 s or 1,800 s.
- **Boundaries & pitfalls**: When multiple synthesis or evaluation jobs share one inference server, engine-level `/metrics` only proves the server is alive, not that a specific non-streaming request is unstuck. Long-horizon synthesis pipelines should first verify streaming vs. non-streaming semantic equivalence on the target serving engine, then enable streaming progress monitoring backed by a dynamically scaled total-time safety cap.

### 4. Treat "Snapshot-Pinned Environment Images" and "Resource-Family Pooled Orchestration" as First-Class Benchmark Deliverables

- **Source anchor**: `gBench` goes far beyond Python `constraints.txt` / `uv.lock`: it pins base images to `@sha256` digests, OS `apt` repos to exact timestamps, and npm/uv resolution to `NPM_CONFIG_BEFORE` / `--exclude-newer`, while using 14 resource-conflict family caps + `--calibrate` subnet checks to stop concurrent suites from trampling each other (preventing repeats of the 69/89 subnet-exhaustion failure).
- **Actionable implementation**: When releasing or archiving containerized AutoBench datasets, never ship a bare `Dockerfile` (`apt-get install` and `pip install` inevitably drift or break within months). Freeze base-image digests, lockfiles, and an in-image version manifest (`/opt/env-versions.txt`) at build time, and annotate every task/suite with a **resource-conflict profile** (exclusive ports, Docker Compose subnet usage, CPU-sensitive timing, long-context KV cache footprint, shared rate-limited external APIs) so a unified pooled orchestrator can schedule via LPT and family caps.
- **Boundaries & pitfalls**: Pure timestamp snapshot pinning can eventually suffer build breaks when upstream archive mirrors expire or mandatory security patches roll over; therefore CI should periodically rehearse cold builds and push built read-only artifact images to a private registry under immutable tags (`<commit>-<digest>`), never mutable `latest` tags.

### 5. Enforce "Write-Conflict-Proof & Lossless Shard-Merge Contracts" in Data Collection Pipelines

- **Source anchor**: `gBench` prevents cluster nodes from clobbering shared outputs via per-run timestamped directories + `.gbench-run.lock` exclusive locks, implements deterministic round-robin sharding (`--shard I/N`) keyed by `global_idx` + `sample_key`, and validates full-shard configuration consistency and disjointness during `--merge`, refusing to write partial results.
- **Actionable implementation**: Whenever large-scale task synthesis, trajectory filtering, or reference-solution verification is split across multiple machines, enforce three contracts from day one: (1) assign every task a deterministic global index and content-stable primary key; (2) write each worker's output to an isolated shard directory carrying a full run-configuration fingerprint (model, decoding, environment image digest, script version); (3) perform atomic validation before merging—hard-failing on any config drift, missing shard, or duplicate sample so heterogeneous half-old/half-new batches can never silently contaminate a dataset.
- **Boundaries & pitfalls**: Shard merging cannot be reduced to naive line concatenation—for synthesis or filtering workflows that depend on cross-sample paired statistics, corpus-level metrics, or stratified quota balancing, the merger must recompute aggregates and quota filters over the complete union (mirroring `gBench`'s 24 dedicated `merge_shards` handlers).

## References & Provenance

- Official Open-Source Repository: [google-deepmind/gbench](https://github.com/google-deepmind/gbench) (Apache-2.0, 2026)
- Verified Primary Architecture Docs & Source Files:
  - [`README.md`](https://github.com/google-deepmind/gbench/blob/main/README.md) · [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md) (`EndpointRelay` progress clock, empirical findings, and five core capabilities)
  - [`docs/quality.md`](https://github.com/google-deepmind/gbench/blob/main/docs/quality.md) (GemmaClaw dual-UID air-gapped container, Unix socket key relay, and error attribution)
  - [`docs/smoke.md`](https://github.com/google-deepmind/gbench/blob/main/docs/smoke.md) (`--preflight` / `--smoke` / `--parallel-suites` pool scheduling and 2026-10-11 empirical replay)
  - [`docs/evals/docker-sandboxes.md`](https://github.com/google-deepmind/gbench/blob/main/docs/evals/docker-sandboxes.md) (Docker 31-subnet exhaustion incident, `--calibrate`, and snapshot image pinning manifest)
  - [`docs/distributed-gbench.md`](https://github.com/google-deepmind/gbench/blob/main/docs/distributed-gbench.md) · [`docs/performance.md`](https://github.com/google-deepmind/gbench/blob/main/docs/performance.md) · [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md) · [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md) · [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md) · [`tools/template_checks/README.md`](https://github.com/google-deepmind/gbench/blob/main/tools/template_checks/README.md) · [`gbench/analysis/perf_sweep.py`](https://github.com/google-deepmind/gbench/blob/main/gbench/analysis/perf_sweep.py)
- Original Collection Entry: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- Verification Scope: Directly fetched and audited all primary Markdown design docs and core Python modules listed above; all timings, sample counts, timeout thresholds, and empirical case studies come verbatim from repository primary records.
