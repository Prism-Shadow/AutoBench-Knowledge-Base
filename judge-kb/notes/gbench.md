---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- Statistical Robustness & Anti-Drift
- Anti-Cheating & Isolation
- Solvability & Grader Self-Checks
category: 19-auto-benchmark
one_liner: "DeepMind's unified evaluation harness ensuring trustworthy leaderboards via dual-hash anti-drift contracts, hard-error attribution, and chat-template twin probes."
links:
  code: https://github.com/google-deepmind/gbench
---

# gBench: Performance and Capability Benchmarks for Open Models

**English** | [中文](./gbench.zh.md)

> **Executive Summary**: `gBench` is Google DeepMind's open-source (Apache-2.0, 2026) unified capability evaluation and serving stress-testing harness for open-weight LLMs and VLMs, integrating 86(+2) academic/agent suites, a 16-case deterministic Golden Set smoke suite, the 60-scenario GemmaClaw agentic quality suite, and open-loop SLO stress tests behind a single OpenAI-compatible `/v1` interface. From an evaluation-auditing and Judge-design perspective, `gBench` is a **textbook engineering reference for anti-silent-distortion and comparability governance**: it introduces an **11-field `(subject_id, scaffold_id)` anti-drift contract** that cleanly decouples model identity from scaffold configuration, enforces a **`canonical_sync.py` CI gate** combining declarative versioning with AST fingerprinting, upholds **Hard-Error over Silent-Zero** alongside a three-state exit-code contract, and pioneers **two-sided presence assertions + chat-template sensitive twin pairs + runtime tokenizer leak detection** to structurally separate "weak model capability" from "inference-server template, timeout, or infrastructure failure."

## Motivation & Core Problem: Why Benchmark Scores Quietly Lose Comparability

`docs/GOSPEL.md` and `docs/scaffold-versioning.md` pinpoint the core credibility crisis of open-model benchmarking: **benchmark scores are interpretable only when model changes are strictly separated from scaffold changes, and infrastructure failures are never disguised as model failures**. In real-world engineering, leaderboards are routinely ruined by four forms of silent contamination:

1. **Silent scaffold drift**: Prompt templates, few-shot counts, sampling temperature, thinking toggles, grading scripts, judge-model cascades, or even an unregistered environment variable quietly change between runs. Afterward, score deltas could reflect either weight improvements or scaffold drift—with zero audit trail to tell them apart.
2. **Infrastructure failures silently recorded as 0**: When Docker's subnet pool runs dry, a third-party search API rejects requests, a judge model hits a safety refusal, or an endpoint serves a mismatched model name returning 404, naive harnesses catch exceptions and log `score = 0`, blaming the model for infra outages (`gBench` discloses an early `terminal_bench` incident where exhausting Docker's 31 default subnets killed 69/89 tasks yet reported a spurious 6.74%).
3. **Silent chat-template corruption on inference servers**: When a Jinja chat template mis-serializes multi-turn histories or `tool_calls`/`tool` replay, inference engines **emit no error whatsoever**; they silently feed malformed text never seen during training, dragging strong weights down and getting misdiagnosed as poor capability.
4. **Silent transport and client truncation**: Underlying SDKs (like `litellm 1.87`) hiding 600-second timeouts and automatic retries, or proxies rewriting non-streaming requests into reassembled streams, subtly alter the distribution of model outputs with no warning in evaluation reports.

To eliminate all four failure modes systematically, `gBench` builds an end-to-end evaluation governance stack spanning **pre-run version pinning → in-run traffic/template/error monitoring → post-run honest disclosure and statistical certification**.

## Overall Framework: Four Evaluation Pillars over a Unified `/v1` Protocol

`gBench` drives four pillars through a standard OpenAI `/v1` API (locally managed vLLM or `--remote-endpoint`), sharing unified metadata provenance (`metadata.json`, `summary.json`, `eval_summary.csv`) and a unified exit-code contract:

- **Tier 1 — Academic & Domain Evals (`--evals`)**: `--evals all` covers **86** canonical Python suites tightly aligned with upstream implementations (spanning 6 pillars: General Knowledge & Scientific Reasoning, Math & Proofs, Coding & Algorithms, Long-Context & Retrieval, Tool Use & Agentic Workflows, Multimodal Vision & Grounding), plus 2 heavyweight opt-in suites (`ui_control_osworld` requiring `/dev/kvm`, and `swe_lancer` modifying host `DOCKER-USER` iptables and requiring ~1.3 TB of images); supports `--eval-plugins-dir` dynamic plugins and `--eval-custom-jsonl` zero-code datasets.
- **Tier 2 — Golden Set Deterministic Smoke Suite (`--golden-only`)**: 16 deterministic checks spanning code, math, tool calling, pure JSON, safety refusal, multimodal vision/audio, and chat templates, specifically engineered to probe deployment and serialization health.
- **Tier 3 — Agentic Quality (`--quality-only`)**: The GemmaClaw multi-turn tool/memory/plugin-routing suite pinned to an exact commit (e.g., `d8bc6989` / `gemmaclaw-v2026.8.3`, 60 scenarios), running inside a dual-UID air-gapped container that reaches model endpoints and Gemini auxiliary models strictly via a host-side Unix socket relay.
- **Serving & Stress Performance Pillar (`--campaign` / `--stress-test`)**: Measures TTFT / TPOT / ITL / throughput with multi-iteration coefficient-of-variation repeatability gating (default `--max-cv-percent 5.0`), and certifies maximum sustainable QPS via open-loop Poisson sweeps plus a P99 SLO certification queue (≥1,099 requests, ~1,400 issued, ±9% precision).

## Deep Dive into Evaluation Governance, Grading & Anti-Drift Mechanisms

### 1. The 11-Field `(subject_id, scaffold_id)` Anti-Drift Contract & CI Gate

`docs/scaffold-versioning.md` formalizes `gBench`'s foundational comparability theory: partitioning all experimental control variables into a **Subject axis (2 fields)** and a **Scaffold axis (9 fields)**, hashed independently into `subject_id` and `scaffold_id`:

```text
Experimental Condition = (Subject Axis, Scaffold Axis)
  ├── subject_id  <-- model_checkpoint, quantization          [Who: model identity & format]
  └── scaffold_id <-- prompt_version, schema_version,         [How: all scaffold controls]
                      scoring_version, tool_permissions,
                      attempts, decode, dataset_snapshot,
                      serving_environment, load_shape

Valid Comparison Matrix:
  [subject_id varies, scaffold_id fixed] ==> VALID: apples-to-apples model/quant comparison
  [subject_id fixed, scaffold_id varies] ==> VALID: controlled single-model ablation
  [subject_id varies, scaffold_id varies]==> INVALID: structurally incomparable; do not combine
```

Splitting into two IDs rather than one combined hash is essential: a single combined hash would generate a distinct ID for every weight in a quantization sweep, making it impossible to verify programmatically that the scaffold stayed invariant. Building on this split, `gBench` enforces five high-rigor anti-drift rules:

1. **Honest coverage disclosure (`covers` / `unpinned`)**: The `unpinned` list is automatically derived from `covers` rather than hand-maintained, and `scaffold_id` hashes *strictly* the fields listed in `covers`—**structurally eliminating the false comfort of claiming 9 fields are pinned when only 6 actually are**. For instance, Golden Set honestly reports 8/9 pinned (`load_shape` is `unpinned`), and all Subjects honestly report 0/2 weight-level pinning (hashing model ID and serving format without yet verifying underlying weight-file SHA256 digests).
2. **Anti-omission unit test for environment variables**: In the `evals` pillar, every `GBENCH_*` environment variable read anywhere in `gBench` source code, vendored packages, or Docker entrypoints must be explicitly registered in either `RUN_SHAPING_*` (folded into `scaffold_id` and `--skip-existing` reuse checks, with deprecated aliases normalized to canonical names) or `NON_RUN_SHAPING_ENV` (annotated with an explicit `infra`/`credential`/`diagnostic`/`internal`/`removed` rationale)—otherwise **unit tests immediately fail**. Every new knob forces an explicit PR-time decision on whether it affects measurement.
3. **Resolving "content-hash churn vs. forgotten manual version bumps" (`canonical_sync.py` & `GOLDEN_SCORING_FP`)**:
   - Hashing entire Python source files breaks historical comparison chains on harmless refactors or comment edits; relying solely on manual version bumps invites silent human omission.
   - `gBench` adopts a hybrid **"declarative version drives ID + AST fingerprint gate enforces review"** paradigm:
     - Across the 86 academic suites, `scaffold_id` hashes only four explicitly declared anchors in `CANONICAL_SYNC` and shared modules `SHARED_SYNC` (linked transitively via `DEPENDS_ON`, so editing `base.py` automatically propagates to every dependent suite): `synced` date, upstream `revision` commit/version, `dataset`, and `checksum`;
     - Simultaneously, `canonical_sync.py` maintains auto-generated `CODE_FP` (a cross-Python-version deterministic SHA256 over docstring/comment-stripped Python ASTs, private imported modules, data directories, and associated Dockerfiles/constraint files) and `FP_ANCHORS`;
     - A CI gate (`.github/workflows/canonical-sync-gate.yml` running `--check-bump --base <git ref>`) requires that **any code edit changing `CODE_FP` must either bump a declarative anchor (advancing `scaffold_id`) or register the new fingerprint in `VERDICT_PRESERVING` with an explicit justification that grading is unaffected**—otherwise the PR cannot merge. Golden Set mirrors this design: manual `SCORING_VERSION` (currently v5) drives the ID, while the `GOLDEN_SCORING_FP` unit test enforces review whenever grading functions change.
4. **Append-only changelog & zero-dependency policy gates**: Modifying Golden Set test cases requires bumping `meta.version` and appending an entry to an append-only `meta.changelog` (with `meta.changelog` excluded from the hash to prevent circularity). Crucially, CI gates (`scripts/check_golden_changelog.py` and `gbench/canonical.py`) live outside `gbench.core`, use **zero third-party dependencies (pure Python stdlib)**, and share a single `canonical_json` serializer (sorted keys, integer-to-float normalization) so pure whitespace reformatting never triggers false alarms. The docs distill a vital engineering maxim: **"A policy gate that turns red on missing dependencies or whitespace tweaks will inevitably get turned off by the team."**
5. **No auto-tracking floating branches (Manual Promotion Only)**: GemmaClaw pins a concrete commit SHA (e.g., `d8bc6989`), strictly forbidding floating branch names like `"main"` as defaults (where the same string silently points to different code next week), and deliberately **refuses to ship an auto-upgrade script**—every benchmark or judge promotion must be an intentional, code-reviewed human decision.

### 2. Hard-Error over Silent-Zero, Time-Window Attribution & `leaderboard_comparable`

At the grading and reporting layer, `gBench` enforces an uncompromising honesty contract (`docs/results.md`, `docs/quality.md`, `docs/eval-suites.md`):

- **Never emit fake zeros (`withheld` / `infra_required`)**: Whenever infrastructure is missing, Docker images are unbuilt, API keys are invalid, or every scenario in a run is tainted by harness errors leaving zero clean samples, `gBench` either hard-errors with `infra_required` or records `pass_rate` / `accuracy` as `null` (printed as `withheld` in the CLI)—**never degrading to 0% or falling back to low-fidelity proxies** (the earlier text-only `cybergym` stand-in was outright removed).
- **Three-state exit-code precedence**: Strictly separates `0` (all pillars passed), `1` (**model verdict failure**, i.e., a Golden Set case failed), and `2` (**harness/infrastructure failure**, including `INFRA REQUIRED`, `ERROR`, `TIMEOUT`, unreachable endpoint, GPU/VRAM rejection, or incomplete shards). Exit code **`2` strictly takes precedence over `1`**—infrastructure crashes are never allowed to masquerade as model failures.
- **Fine-grained HTTP status triage & ±1-second time-window attribution (`docs/quality.md`)**:
  - At the Relay layer, model errors and infrastructure errors are cleanly split: model-endpoint `400`/`422` responses (context overflow or malformed request) count against the model; by contrast, suite-side `401`/`403`/`408`/`429`/`5xx`, non-`400/422` `4xx` responses (such as `404` when an endpoint serves the wrong model ID), Gemini auxiliary `4xx/5xx`, `SAFETY`/`RECITATION`/`NO_IMAGE` empty responses, `MAX_TOKENS` truncations, broken streams, and worker framework crashes are all logged as `harness_errors`.
  - **±1-second window surgical exclusion**: Because each GemmaClaw scenario executes in its own worker with recorded `[startedAt, finishedAt]` bounds, the relay compares every harness error timestamp against all scenario windows (padded by ±1 s), moves every overlapping scenario—whether it passed or failed—into `harness_error_scenarios`, and **removes it from the denominator**. If any `unattributed_harness_errors` cannot be mapped to a specific scenario window, the **entire run is `withheld`** (preferring no score over a potentially tainted score).
- **Explicit comparability tagging (`leaderboard_comparable`)**: Any run involving subset sampling (`--eval-limit`), single-shard execution, self-judging, substituted search/embedding/auxiliary backends (e.g., Gemini Google Search replacing BFCL's SerpAPI/DuckDuckGo or MCP-Atlas's 4 search servers, `gemini-embedding-001` replacing TAU-3's `text-embedding-3-large`), relay-injected `max_tokens`, or harness errors automatically sets `leaderboard_comparable: false` and itemizes every deviation in `leaderboard_comparable_reason`.

### 3. Two-Sided Presence Assertions, Chat-Template Twin Pairs & Offline Template Verification

For deterministic rule-based grading and deployment diagnostics, `docs/golden-set.md` and `tools/template_checks/README.md` establish a clever three-layer verification stack:

1. **Two-sided presence assertions & punctuation/boundary normalization**:
   - Golden Set string checks (`contains_all`, `refusal`) enforce **two-sided assertions**: the response must match `expected_outputs` *and* must **not** contain `expected_not_contains` (preventing models from gaming substring checks by parroting the prompt or wrapping an answer inside contradictory disclaimers).
   - `SCORING_VERSION` v5 normalizes curly quotes and apostrophe variants (`U+2018`, `U+2019`, `U+02BC`, `U+FF07`) to ASCII `'`, closing the classic trap where a model writes `can’t` while rules check for `can't`, causing missed refusals or forbidden-phrase escapes.
   - Custom JSONL evaluation (`custom_jsonl`) strictly validates `eval_type` (unknown values abort immediately rather than silently falling back to `contains`): `contains` enforces whole-word boundary matching (stopping `4` from matching `14`), while `numeric` uses a `1e-4` tolerance and dual-parses comma-containing numbers as both thousands separators (`299,792,458`) and lists (`85,90,100`).
2. **Chat-template sensitive twin pairs (isolating "broken template" from "weak model")**:
   - Two dedicated pairs (4 cases total)—`template_tool_response` (containing `assistant.tool_calls` and a `tool` replay linked by `tool_call_id`) and `template_multi_turn` (a 5-turn alternating dialogue asking for "the second repository")—are each paired with a semantically identical single-turn plain-text user prompt `*_twin` (with unit test `test_template_subset_is_paired` enforcing identical assertions and guaranteeing each twin stays single-turn, tool-free, and media-free):

| Sensitive Case (Multi-Turn / Tool Replay) | Twin Control Case (Single-Turn Plain Text) | Exact Root-Cause Diagnosis |
| :---: | :---: | :--- |
| PASS | PASS | Server-side chat-template serialization is healthy |
| **FAIL** | **PASS** | Model has the capability to read and solve the task; **fault isolated to server chat-template serialization drop/corruption** |
| FAIL | FAIL | Model itself cannot solve the task; do not blame the chat template |

3. **Runtime dynamic template-leak vocabulary extraction + offline Jinja conformance tests**:
   - To catch the inverse defect (a template failing to consume delimiters and leaking scaffold tokens into visible output), `SCORING_VERSION` v3/v4 dynamically reads all special tokens and template-referenced added tokens directly from the evaluated model's own tokenizer (`forbid_chat_template_tokens`), plus literal delimiters matching `<|...|>` or underscore-bearing `<start_of_turn>` parsed from custom `--chat-template` files (`template_literal_delimiters`), automatically filtering out pure whitespace, single characters, and pure alphanumeric/underscore strings to avoid false positives, and logs the check in `chat_template_leak_check`. **If tokenizer loading fails or yields an empty list, it raises a hard harness error rather than silently skipping.**
   - Addressing the limitation that online twin pairs reveal *that* a template is broken but not *which line* failed, `tools/template_checks/test_chat_template_gemma4.py` provides GPU-free offline testing: rendering `chat_template.jinja` in a sandboxed Jinja environment and diffing it line-by-line against the training-time serializer `google-deepmind/dialog` (covering turn wrapping, merging, tool declarations/calls/replay, thinking channels, multimodal placeholders, and continuation). Of 48 checks, 29 must pass and 19 carry **`xfail(strict=True)`** (documenting known gaps in shipped templates—as soon as a new template fixes a gap, strict xfail turns into XPASS and forces an update, preventing stale expected-failure annotations from quietly lying).

### 4. `EndpointRelay` Measurement Hygiene & Statistical Robustness (Stress & Repeatability)

From the Judge angle of auditing whether the evaluation pipeline itself is honest, `gBench` closes several easily overlooked traffic and statistical loopholes:

- **Traffic-layer auditing (`docs/relay.md`)**: Beyond progress heartbeats (including `vllm:kv_cache_usage_perc`), the relay logs per-request `shape_check` audits (catching silent drift in `temperature`, `enable_thinking`, or `max_tokens`), tracks `client_close_ages` to expose hidden 600 s / 1,800 s / 3,660 s client disconnects, and empirically warns against rewriting non-streaming requests into reassembled streams just to obtain streaming progress (2 of 13 paired requests on vLLM 0.26.1rc1 diverged on trailing newlines before tool calls and `finish_reason` semantics).
- **Statistical robustness & refusing false precision (`docs/performance.md`, `gbench/analysis/perf_sweep.py`)**:
  - Repeatability gating computes multi-iteration coefficient of variation $\text{CV} = (\text{Std}/\text{Mean})\times 100\%$ (default `<= 5%` valid, `5%–10%` elevated warning, `> 10%` invalid). On dynamic-length real datasets (`chat-like`/`custom`/`hf`), it automatically switches the repeatability metric from `requests/s` to `output tokens/s` so natural sample-length variance does not trigger false rejections.
  - Open-loop stress sweeps strictly **refuse linear interpolation inside `[pass, fail]` brackets**, reporting the lower median across repeats as the primary metric. When repeat spread falls below a single 2× grid step, it sets `spread_below_step = true` and refuses to emit CV/CI (**refusing false precision**). Dual pre/post sampling via `drained()` (verifying zero queued requests *and* flat `request_success`/`prompt_tokens`) and `foreign_requests()` detects third-party background load so tainted measurements on shared inference hosts never sneak into reports.

## Empirical Case Studies, Real Distortions Exposed & Methodological Limitations

`gBench`'s documentation quantifies real measurement distortions caught by these mechanisms in production sweeps:

1. **Hidden client-timeout contamination (2026-10-10, 84 suites `--eval-limit 5`)**: `litellm 1.87` inside SWE-agent silently enforced a 600 s timeout and triggered 3 OpenAI SDK retries; the relay logged at least **12** legitimate long decodes forcibly severed and resampled at 600 s, with zero trace in the upstream evaluation report.
2. **Unrelayed keyless-endpoint context-window blowup (2026-10-11 `--smoke`)**: Because early code mounted the relay only when an endpoint required an API key, `aider_polyglot` ran without `max_tokens`, filling the entire 262,144-token window (1,738 s) and falsely passing an overly loose early shape check; unconditionally mounting the relay and tightening `request shape` rules closed the loophole completely.
3. **Empirical streaming-reassembly semantic drift (2026-10-11, vLLM 0.26.1rc1, `gemma-4-26B-A4B-it`, T=0)**: Across 13 identical paired requests producing 100% identical token IDs, reassembled streaming diverged from native non-streaming on both "trailing newline in prose before tool calls" and "`finish_reason` under `tool_choice=required` (`stop` vs. `tool_calls`)"—enough to flip downstream agent parser branches, proving silent stream conversion breaks comparability.
4. **Spurious floor score from Docker subnet exhaustion**: Exhausting Docker's default 31 subnets crashed 69/89 `terminal_bench` tasks with empty trajectories yet initially reported a fake 6.74% capability floor.

**Honestly Disclosed Boundaries & Limitations**:
1. **Chat-template twin isolation is a structural argument rather than a quantitative fault-injection study**: `docs/golden-set.md` candidly admits it has not yet systematically injected diverse broken templates against real weights to calibrate false-positive/false-negative rates; its diagnostic power rests on the logical premise that twins remain minimal single-turn plain text.
2. **Remote black-box opacity & weight-digest gap**: Against `--remote-endpoint`, `serving_environment` hashes only the endpoint URL without auditing server quantization or engine builds; `subject_id` similarly omits weight-file SHA verification, so a silent cloud hot-swap behind the same model ID will not trigger a `subject_id` change.
3. **Alignment trade-offs from auxiliary/search substitutions**: Substituting Gemini APIs for upstream SerpAPI/OpenAI components in `bfcl`, `mcp_atlas`, `tau3`, and `quality` is honestly flagged via `leaderboard_comparable = false`, but strict apples-to-apples comparison against external upstream leaderboards still requires restoring original upstream services.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Adopt "Dual-Hash Contracts + AST Fingerprint Gates" for Judge Version Governance to Eliminate Silent Grader Drift

- **Source anchor**: `gBench` enforces "compare models only when `scaffold_id` is fixed and `subject_id` varies" via `(subject_id, scaffold_id)`, and solves the churn-vs.-omission dilemma through `canonical_sync.py`'s declarative version anchors + AST `CODE_FP` / `VERDICT_PRESERVING` CI gate + exhaustive env-var registration unit tests.
- **Actionable implementation**: In AutoBench's Judge platform, every published score must carry a machine-generated **`judge_scaffold_id`** hashing at minimum: declarative grader/rubric versions, judge-model cascade and temperature, decoding and max-output budgets, dataset content digests, and all active `RUN_SHAPING` environment variables. Deploy zero-dependency (pure stdlib) AST fingerprint and `meta.changelog` gates in CI: any PR touching grading code, extraction regexes, or rubric prompts must explicitly either bump the grading version (breaking naive concatenation with old leaderboards) or register `VERDICT_PRESERVING` with human review. Never hardcode floating branch names or auto-pull live judge templates.
- **Boundaries & pitfalls**: Do not hash the entire repository's Git commit SHA into `judge_scaffold_id` (`docs/scaffold-versioning.md` explicitly warns this invalidates all historical comparability on unrelated doc edits, rendering the ID useless). Always mirror `gBench`'s honesty by exposing every unpinned blind spot (such as opaque remote closed-API backends) in `unpinned` and `leaderboard_comparable_reason`.

### 2. Enforce Strict "Three-State Verdicts & Time-Window Contamination Exclusion": Never Let Infra Errors Pollute Model or Task Scores

- **Source anchor**: `gBench` practices Hard-Error over Silent-Zero (`withheld`/`infra_required` instead of fake zeros), ranks exit code `2` (harness error) strictly above `1` (model failure), separates HTTP `400/422` from `404/429/5xx`, and uses **±1-second time-window exclusion + full-run withholding on unattributed errors** in GemmaClaw.
- **Actionable implementation**: Whether auditing new dataset quality (pass rate, discrimination power) or publishing model leaderboards, upgrade Judge outcomes from binary (Pass/Fail) to **three-state (Pass / Fail / Infra-Withheld)**:
  1. Judge API throttling, safety refusals, `MAX_TOKENS` truncations, sandbox subnet/disk exhaustion, failed image builds, and dead external tool services must all be tagged `infra_error` and excluded from the denominator—never scored as 0;
  2. For asynchronous or multi-step long-horizon runs, map relay or external-service glitches to impacted trials via event timestamps; if unattributed errors exceed tolerance, withhold the entire batch and trigger a rerun;
  3. This discipline is doubly critical during automated hard-task filtering (mining low-Pass@1 problems)—without it, the Judge mistakes "broken tasks where everyone got 0 due to infra crashes or timeouts" for "elite ultra-hard tasks" and admits garbage into the golden benchmark!
- **Boundaries & pitfalls**: Guard against the inverse failure mode of over-attributing real model failures to infrastructure—for example, a model generating invalid JSON/overflowing context (triggering `400`/`422`) or writing an infinite loop inside the sandbox (triggering execution timeout) is a genuine capability failure, not an infra fault, and must be separated via a tight error-code and error-source allowlist like `gBench`'s.

### 3. Install Low-Cost "Twin Diagnostic Probes + Runtime Template-Leak Self-Checks" Before Formal Scoring

- **Source anchor**: `gBench` Golden Set isolates inference-server chat-template bugs via multi-turn/tool-replay vs. single-turn plain-text twin pairs, dynamically extracts delimiters from the model's tokenizer at runtime to catch template leaks, and runs GPU-free `xfail(strict=True)` offline template conformance tests pre-release.
- **Actionable implementation**: Before evaluating any new open-weight model (especially on custom inference engines or novel quantizations) on multi-turn agent, tool-calling, or chain-of-thought benchmarks, run a sub-1-minute **Deployment Sanity Check**: (1) execute 2–4 twin pairs ("tool replay / multi-turn context vs. equivalent single-turn plain text") and immediately trip a circuit breaker refusing leaderboard publication if sensitive cases fail while twins pass; (2) dynamically scan visible outputs for leaked tokenizer special tokens or reasoning delimiters; and (3) explicitly block misconfigured `--reasoning-parser` setups where reasoning traces spill into final answers (`docs/distributed-gbench.md` highlights this as the #1 killer of `--thinking` evals).
- **Boundaries & pitfalls**: Twin pairs must be frozen by unit tests to guarantee enduring structural equivalence (preventing future edits from widening difficulty gaps between twins). For closed black-box APIs without local tokenizer files, dynamic special-token extraction is unavailable and must fall back to regex libraries of known family delimiters plus manual spot audits.

### 4. Harden Deterministic Rule Graders with "Two-Sided Presence Assertions + Punctuation/Boundary Normalization + Hard-Fail on Invalid Types"

- **Source anchor**: `gBench` Golden Set and `custom_jsonl` expose four classic pitfalls of deterministic graders: positive-only checks gamed by rambling/self-contradictory text, curly apostrophes (`U+2019`) bypassing `can't` refusal/ban rules, substring checks letting `4` match `14`, comma ambiguity between thousands separators and lists, and unknown `eval_type` values silently falling back to loose matching.
- **Actionable implementation**: Turn these into a static Judge audit checklist whenever vetting or auto-generating deterministic verifiers: (1) write string graders as two-sided assertions (`must_contain` + `must_not_contain`), especially for safety refusals, multiple choice, and short answers; (2) normalize Unicode quotes/punctuation and whitespace prior to matching, and default numeric/keyword matchers to word boundaries with thousands-separator-aware dual parsing; (3) hard-fail immediately on any misspelled grader field or missing ground truth—never silently degrade to fuzzy matching.
- **Boundaries & pitfalls**: Keep forbidden lists lean to avoid false negatives on legitimate explanatory responses (e.g., a model eliminating option B before choosing A shouldn't trip a ban on B). Reserve `must_not_contain` strictly for mutually exclusive hallucinations, leaked template markers, or forbidden code patterns, backed by paired positive/negative unit tests.

### 5. Audit the Evaluation Pipeline Itself at the Transport & Statistical Layers: Hidden Timeouts, Streaming Drift & Foreign Load

- **Source anchor**: `gBench` used `EndpointRelay` to catch `litellm`'s hidden 600 s client disconnects (`client_close_ages`) and two classes of vLLM streaming-reassembly semantic drift, while enforcing `CV` repeatability gates, `spread_below_step` anti-false-precision flags, and `foreign_requests()` detection on shared hosts.
- **Actionable implementation**: A Judge must audit not only models and tasks, but **evaluation runs themselves (Run Audit)**: (1) for every long-horizon agent or high-thinking run, inspect proxy disconnect-age histograms and `shape_check` reports, flagging any run with 600 s / 1,800 s disconnect spikes or non-zero `temperature`/`enable_thinking`/`max_tokens` violations as contaminated; (2) forbid evaluation gateways from silently converting between streaming and non-streaming modes without proven byte-level equivalence; and (3) for latency-, throughput-, or time-budgeted evaluations, verify absence of concurrent contention or foreign traffic and report honest brackets rather than fabricated confidence intervals when grid resolution is coarse.
- **Boundaries & pitfalls**: Complete traffic auditing requires all model calls to traverse a unified proxy or tap; for third-party agent frameworks that hardcode external endpoints and bypass the proxy, verify during preflight/smoke that recorded tap request counts are non-zero so "proxy bypasses" are caught immediately.

## References & Provenance

- Official Open-Source Repository: [google-deepmind/gbench](https://github.com/google-deepmind/gbench) (Apache-2.0, 2026)
- Verified Primary Architecture Docs & Source Files:
  - [`README.md`](https://github.com/google-deepmind/gbench/blob/main/README.md) · [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md) (11-field dual-hash contract, `canonical_sync.py` AST gate, and append-only changelog)
  - [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md) · [`tools/template_checks/README.md`](https://github.com/google-deepmind/gbench/blob/main/tools/template_checks/README.md) (two-sided assertions, chat-template twin isolation pairs, runtime tokenizer leak checks, and `xfail(strict=True)` offline template tests)
  - [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md) · [`docs/quality.md`](https://github.com/google-deepmind/gbench/blob/main/docs/quality.md) (three-state exit codes, ±1 s time-window error attribution, `withheld` policy, and `leaderboard_comparable`)
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md) · [`docs/smoke.md`](https://github.com/google-deepmind/gbench/blob/main/docs/smoke.md) · [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md)
  - [`docs/performance.md`](https://github.com/google-deepmind/gbench/blob/main/docs/performance.md) · [`docs/distributed-gbench.md`](https://github.com/google-deepmind/gbench/blob/main/docs/distributed-gbench.md) · [`docs/evals/docker-sandboxes.md`](https://github.com/google-deepmind/gbench/blob/main/docs/evals/docker-sandboxes.md) · [`gbench/analysis/perf_sweep.py`](https://github.com/google-deepmind/gbench/blob/main/gbench/analysis/perf_sweep.py)
- Original Collection Entry: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- Verification Scope: Directly fetched and audited all primary Markdown docs and core Python modules listed above; all contract fields, version progressions (`SCORING_VERSION` v2–v5), empirical comparison tables, and limitations strictly match repository primary records.
