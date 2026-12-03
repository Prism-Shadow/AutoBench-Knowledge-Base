---
title: "Discussion on Agent Environment Synthesis Converging to Recipe + Runtime"
short_name: "Recipe + Runtime Environment Synthesis"
year: 2026
authors: "Xiaohongshu technical community discussion (original post behind login wall / short-link restrictions; authors unverifiable)"
tags:
  - Sandbox & Runtime
  - Automated Synthesis Loops
  - Task Design
category: 21-data-synthesis
one_liner: "Dissects the Recipe + Runtime decoupling paradigm across Harbor, EnvOpt, CoworkEnv, AutoAutoResearch, and SWE-Gym (original post restricted)."
links:
  social: https://xhslink.cn/o/1NiK7fJbNnM
---

# Discussion on Agent Environment Synthesis Converging to Recipe + Runtime

**English** | [中文](./recipe-runtime-env-synthesis.zh.md)

> **Executive Summary**: **[Restricted Access | Evidence Boundary Preserved]** This entry originates from a Xiaohongshu (RedNote) technical community discussion archived in `Material-Collection/21-data-synthesis.md` under the title **"Agent Environment Synthesis Converging to Recipe + Runtime."** Direct HTTP probing confirms that the original short link `https://xhslink.cn/o/1NiK7fJbNnM` returns **`HTTP/2 404`** on `HEAD` requests and redirects on `GET` requests to Xiaohongshu's login wall (`rednote.com/login`, targeting note ID `6b05be91000000001c033198`), with neither its text nor its authors indexed by public search engines. Enforcing a strict evidence-honesty red line, this note **attributes zero unseen arguments, examples, or experimental figures to the original post**. Instead, taking the archived proposition as an accurate pointer to a major 2025–2026 architectural convergence across agent infrastructure, it systematically cross-maps five verified first-party open-source systems—[`EnvOpt`](./envopt.md), [`CoworkEnv`](./coworkenv.md), [`AutoAutoResearch`](./autoautoresearch.md), [`SWE-Gym`](./swe-gym.md), and **Harbor** ([`laude-institute/harbor`](https://github.com/laude-institute/harbor))—to dissect the abstraction contracts, engineering trade-offs, and actionable **Builder** specifications for orthogonal **Recipe × Runtime** decoupling.

## 1. Evidence Boundaries and Core Engineering Proposition

### 1.1 Archived Record and Direct Access Probe Results

| Verification Dimension | Observed Result (Re-verified 2026-12-03) | Evidence Usage Boundary |
| :--- | :--- | :--- |
| **Archived Title & Provenance** | [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md) (Item 3), recorded title *"Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论"* (Discussion on Agent Environment Synthesis Converging to Recipe + Runtime), note: *"Summary of earlier internal group sharing"* | **Verified** (used strictly as the core architectural thesis anchor) |
| **Original Short-Link Probe** | `HEAD https://xhslink.cn/o/1NiK7fJbNnM` returns `HTTP/2 404`; `GET` redirects to `https://www.rednote.com/login` (pointing to `discovery/item/6b05be91000000001c033198`) | **Body text and authorship unavailable publicly**, with no public search-engine archive |
| **Open-Source Architectural Reference Systems** | [`EnvOpt`](./envopt.md) (`arXiv:2611.41901`), [`CoworkEnv`](./coworkenv.md) (`arXiv:2610.24960`), [`AutoAutoResearch`](./autoautoresearch.md) (`rekursiv.ai`), [`SWE-Gym`](./swe-gym.md) (ICML 2025), and [`Harbor`](https://harborframework.com/docs/tasks) (official Terminal-Bench framework) | **All directly verified from primary papers and open-source documentation**; every mechanism, diagram, and quantitative figure below is strictly attributed to these public works and **never represented as content from the Xiaohongshu post** |

### 1.2 Why Agent Environment Synthesis Inevitably Converges to "Recipe + Runtime" Decoupling

As LLM post-training and evaluation move beyond single-turn Q&A into long-horizon interaction, multi-tool orchestration, and agentic RL, two early extremes of environment construction both hit hard engineering walls:

1. **The ceiling of manually prebuilt heavy container images (exemplified by [`SWE-Gym`](./swe-gym.md))**:
   - `SWE-Gym` invested roughly **200 human-hours** and **10,000 CPU core-hours** manually resolving historical dependencies version-by-version to produce **2,438 prebuilt Docker images totaling 6 TB**, yet covered only **11 open-source Python repositories** (with `pandas` alone accounting for nearly one-third). The authors explicitly identify automated environment synthesis as the top next step to break these labor and storage ceilings.
   - Moreover, `SWE-Gym`'s official README warns of `SWE-bench #465`-style Git history shortcut reward hacking—when isolation fixes have to be hand-patched across thousands of bespoke images, maintenance cost scales linearly and unsustainably with task count.
2. **Uncontrolled drift when LLMs freely rewrite the entire sandbox and evaluation loop (evidenced by failure diagnostics in [`EnvOpt`](./envopt.md) and [`AutoAutoResearch`](./autoautoresearch.md))**:
   - Letting an outer Builder agent simultaneously modify task scenarios, container boot scripts, network proxies, state-reset logic, and scoring loops quickly generates **unreproducible, undiffable, cross-round incomparable** one-off code swamps.
   - `EnvOpt` proves empirically that even strong coding agents (Codex + GPT-6 Astra), without structured specification contracts and a frozen execution/verification substrate, frequently emit distorted environments featuring premature user-callback task leakage, dirty state resets, and zero-tool-call solutions scoring 0.2—leaving only **21.4%** of generated tasks across 10 rounds with valid GRPO intra-group reward variance.

Consequently, leading open-source and industrial environment-synthesis systems have independently converged on the same layered philosophy: **orthogonally decouple high-frequency, lightweight, declarative task/world blueprints (Recipe) from low-frequency, strongly isolated, deterministic execution infrastructure (Runtime)**.

## 2. Abstract Architecture and Contract Boundaries of "Recipe + Runtime" Decoupling (Open-Source Synthesis)

Synthesizing the five most representative verified open-source systems yields a closed-loop architecture spanning *outer evolution → contract handoff → isolated execution → eval/training feedback*:

```text
+=============================================================================+
|       Outer Evolution Layer: Builder Agent / Planner / Trajectory Miner     |
| (Mutates, hardens, expands, or rolls back Recipes from probes & failures)   |
+====================================+========================================+
                                     |  Emits diffable, inheritable, versioned Recipe
                                     v
+-----------------------------------------------------------------------------+
| [Upper] Recipe Layer: Lightweight, Declarative, Evolvable Blueprint (Fast)  |
|  1. World & Initial State : Schema / seed data / file tree / mock_today /   |
|                             random seed                                     |
|  2. Tool & Role Boundary  : Exposed tool catalog / service list / private   |
|                             user-simulator facts                            |
|  3. Single-Source Task    : Derives public prompt + hidden goal + verifier  |
|                             from real initial state                         |
|  4. Verifier Contract     : State-first assertions + audit-log checks +     |
|                             white-box positive/negative validation cases    |
|  5. Difficulty & Coverage : Distractor density, cross-service hops, step    |
|                             limits, inheritable config overrides            |
+====================================+========================================+
                                     |  Admission Gate (Schema Lint / White-Box / Audit)
                                     v
+-----------------------------------------------------------------------------+
| [Lower] Runtime Layer: Heavy, Deterministic, Isolated Substrate (Frozen)    |
|  1. Sandbox Orchestration : Docker / seccomp / Multi-container / cloud scale|
|  2. Solve/Verify Isolation: Fresh offline verifier container / local proxy  |
|                             (API keys never enter containers)               |
|  3. Deterministic Resets  : state_fingerprint checks / clean snapshots      |
|  4. Agent & Protocol Shim : Plug-in any agent harness / MCP bridge / caps   |
|  5. Standardized Telemetry: ATIF traces / error taxonomy / probe + RL hooks |
+====================================+========================================+
                                     |  Returns standard traces, rewards, error codes
                                     v
             [ Feeds Benchmark Evaluation / SFT Filtering / Online RL ]
```

### 2.1 Recipe Layer: Converging Environment Authoring into Lightweight, Verifiable, Inheritable Structured Blueprints

Under clean decoupling, a Builder agent never writes raw container orchestration or patches evaluation loops—it authors schema-validated **Recipes** built from five orthogonal components:

1. **Initial World & Clock Anchor**: Deterministic database fixtures, filesystem snapshots, dependency declarations (`Dockerfile` / `docker-compose.yaml`), and pinned reference dates (such as `CoworkEnv`'s `mock_today`), eliminating drift from system clocks or live network state.
2. **Single Source of Truth**: Following `EnvOpt`'s rule—run `setup` first to materialize concrete entities, then run `make_task` to select targets from real entities into unified `data`, and derive the public prompt, user-simulator facts, and verification assertions jointly from that `data`—eliminating prompt–environment–grader divergence at the source.
3. **Tool & Visibility Contract**: Explicitly specifies which tools/services are exposed to the agent, which facts remain private to the user simulator (discoverable only via multi-turn clarification), and which operations are prohibited.
4. **Verifier Contract & White-Box Validation Cases**: Ships not only grading scripts, but also bundled positive ("valid solution must PASS") and negative ("lazy/buggy solution must FAIL") white-box validation cases so Recipes pass millisecond-scale local sanity checks before consuming rollout compute.
5. **Composable Inheritance & Difficulty Knobs**: Allows child Recipes to inherit from parent Recipes while overriding only targeted parameters (entity counts, distractor records, service combinations, tolerance thresholds), turning difficulty calibration and diversification into an auditable, rollback-capable version tree.

### 2.2 Runtime Layer: Freezing Security, Reproducibility, Throughput, and Dual-Use Into Shared Infrastructure

The Runtime layer provides uniform, non-waivable execution and safety guarantees across every upper-layer Recipe:

1. **Physical & Network Isolation**: Blocks public internet egress and host escape via containers, `seccomp`, and network policies; proxies all LLM API calls through a host-local forwarding proxy (API keys never enter containers); at higher isolation tiers, **physically separates solving and verifying containers** (exporting only declared deliverables or `git diff` into a fresh offline container before mounting hidden tests).
2. **Deterministic Resets & Clean Replay**: Computes a `state_fingerprint` after initialization to verify identical state across repeated resets, eliminating residual files, dirty database reads, and cross-run test contamination under high concurrency.
3. **Agent-Agnostic Integration & Unified Trace Protocol**: Allows hot-swapping any frontier scaffold (Claude Code, OpenHands, Codex CLI, etc.) on the exact same sandbox, emitting standardized trajectory logs (such as Harbor's ATIF format), raw job receipts, and explicit error classifications separating *model failures* from *infrastructure faults*.
4. **Elastic Concurrency & Eval–Train Unification**: Runs identical Recipes locally at low concurrency for debugging and behavioral probing, scales transparently to thousands of parallel cloud sandboxes, and plugs validated tasks directly into SFT rejection sampling and online RL (GRPO/GDPO/GiGPO) reward pipelines.

## 3. Cross-Mapping Five Verified Open-Source Architectures

To ground "Recipe + Runtime" in concrete systems rather than abstract slogans, the table below maps five verified first-party open-source projects onto the two-layer architecture, comparing implementation choices and verified empirical results:

| Open-Source Project | Concrete Recipe Layer | Concrete Runtime Layer | Isolation, Reset & Admission Gates | Verified Empirical Scale & Key Findings |
| :--- | :--- | :--- | :--- | :--- |
| **[Harbor](https://github.com/laude-institute/harbor)**<br>(Official Terminal-Bench Framework) | Portable standard task directory: `instruction.md` + `task.toml` + `environment/` (`Dockerfile` / `docker-compose.yaml` / `Apptainer.def`) + `solution/solve.sh` + `tests/test.sh` | Unified parallel orchestration across local Docker and cloud sandboxes (Daytona, Modal, etc.); supports pluggable agents (Claude Code, OpenHands, Codex CLI), `Separate verifier`, network policies, ATIF traces, and RL rollouts | Built-in `Lint` checks, per-task resource & network policies, separate verifier container support, error taxonomy, Regrade, and Record & Replay | Serves as the official Terminal-Bench 2.0 harness and has been adopted as the shared substrate by downstream synthesis and auditing projects including `CoworkEnv` and [`EnvAudit`](./envaudit.md) |
| **[`EnvOpt`](./envopt.md)**<br>(Microsoft AgentOpt, `arXiv:2611.41901`) | `World → Scene → Task` single source of truth + 6-field environment spec (`objective/state/tools/interaction/verification/variations`) + 2–6 white-box `validation_cases` | Frozen `control/lab/runtime` execution & evaluation substrate: Docker + `seccomp`, local proxy `127.0.0.1:8812`, online GRPO training server, 8-rollout `behavior_probe_v1` | `state_fingerprint` reset verification; API keys never enter containers; rejects all-truncated batches and routes zero-variance tasks back for hardening; independent Reviewer two-way routing (`env_builder` vs. `planner`) | Raises valid learnable task rate from **21.4%** (Codex-Vanilla) to **58.5% (2.7×)**; 960 adaptively evolved tasks decisively outperform 3,000 static synthetic tasks across 3 benchmarks (Qwen3-4B mean **+16.22 pp**) |
| **[`CoworkEnv`](./coworkenv.md)**<br>(HKUST KnowComp, `arXiv:2610.24960`) | Task 4-tuple $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ + 7-field coverage plan (with `mock_today`) + 12 shared service catalogs (JSON SeedSpec) + Generator–Discriminator safe authoring | Harbor container execution + `mcp_bridge` / `stage_setup.py` multi-service state manager + deterministic tool/audit-log Grader + `slime`/`Polar` online RL bridge | Lexical deduplication (`4-gram > 0.50` / `cosine ≥ 0.85` / `> 3` per prefix family warning); Teacher continuous-score three-bucket filtering (`TRIVIAL ≥ 0.999` capped at 1/family, `UNSOLVABLE ≤ 0.001` dropped); rollout groups with missing rewards or infra faults rejected and retried | Same Harbor environments power both SFT and online RL: PocketWorker-8B rises on Claw-Eval from **46.6→64.1 (+17.5)** overall and **+31.9** Multi-turn; GiGPO reaches **47.3 (+9.4)** on the full 300-task suite |
| **[`AutoAutoResearch`](./autoautoresearch.md)**<br>(rekursiv.ai) | **`Configgle`**: pure Python dataclass factories (`Fig`) where child experiments invoke `cfg = exp000()` and override local components for **runnable handoff** | **`Priml`** unified training/eval substrate + **`Trackinizer`** epistemic graph database (3 tables storing 15,099 nodes) + **`sagent`** multi-model orchestration | Independent Coordinator 3-seed verification (never backdating timestamps); strict split between "preliminary" and "qualified" results; atomic publishing + read-back verification cutting publish latency (`187s→142s`) | Ran **6,164 comparable experiments** on one shared substrate in 3 days, setting a new NanoChat SoTA (BPB **0.887791**); empirically highlights isolating "inherited recipe gain" from "incremental delta gain" |
| **[`SWE-Gym`](./swe-gym.md)**<br>(UC Berkeley et al., ICML 2025) | Semver-grouped repo dependency install scripts + GitHub issue / unit-test task instances (2,438 main set; 230/234 Lite) | 2,438 static prebuilt Docker images (6 TB total) + OpenHands / MoatlessTools dual harnesses + unit-test pass/fail verification | Zero repository overlap with SWE-Bench's 12 test repos; Per-Instance Capping (`Cap=2` beats uncapped) curbing easy-task dominance; **explicitly warns Git history shortcut leakage requires extra scrubbing** | 491 execution-filtered trajectories lift Qwen-2.5-Coder-32B on SWE-Bench Verified from **7.0%→20.6%**, reaching **32.0%@16** with an ORM verifier; inversely confirms manual heavy-image curation cannot scale horizontally |

### 3.1 Four Emergent Convergence Trends Across the Five Systems

1. **Handoff artifacts converge to "executable, inheritable lightweight recipes"**: Whether via Harbor's `task.toml + Dockerfile` directory, `CoworkEnv`'s JSON SeedSpec, or `Configgle`'s Python `Fig` inheritance factories, all five replace fragile prose specs or scattered one-off scripts with **machine-instantiable, `git diff`-able, locally overridable declarative blueprints**.
2. **Evaluation infrastructure and training infrastructure merge (Eval–Train Unification)**: Harbor, `EnvOpt`, and `CoworkEnv` demonstrate that once the Runtime layer guarantees reliable resets, deterministic graders, and standard trace formats, a single high-quality Recipe simultaneously drives public/private evaluation, Teacher rejection-sampled SFT collection, and online RL reward computation.
3. **Small-batch dynamic closed loops beat massive static synthesis**: `EnvOpt`'s 960 policy-adaptive Recipes decisively defeat 3,000 static synthetic tasks, proving that keeping Recipes lightweight and parametrically evolvable yields far greater data efficiency than burning compute up front to freeze huge libraries of heavy images.
4. **Quality gating shifts upstream to Recipe compilation and behavioral probing**: Before committing concurrent eval or RL compute, pipelines filter broken syntax, constant-0/constant-1 tasks, and pseudo-diversity using `Lint`, white-box validation contracts (`EnvOpt`), lexical deduplication (`CoworkEnv`), and lightweight behavioral probes (8-rollout / Teacher trial runs).

## 4. Architectural Boundaries, Limitations, and Three Real Engineering Frictions

Even though "Recipe + Runtime" represents a clear architectural convergence, these open-source systems also expose three non-trivial engineering frictions in production:

1. **Leaky Abstractions & Survivorship Bias**:
   - When shared Runtime templates and pre-wired service catalogs cannot express complex system dependencies (custom kernel modules, low-level C/C++ toolchains, multi-GPU topologies, or specialized scientific libraries), naively discarding tasks that fail to fit the generic Recipe mold triggers the **survivorship bias** warned of in [`SWE-Gym`](./swe-gym.md) Appendix A—skewing the resulting suite toward dependency-light toy problems.
   - Runtimes must therefore expose controlled extension hooks (custom image layers or plugins) and track domain/complexity distribution shifts whenever hard tasks are dropped.
2. **Shared-Container Blast Radius (Systemic Cheating Risk)**:
   - Under decoupling, any isolation flaw inside the shared Runtime exposes hundreds or thousands of Recipes mounted on top of it to the **exact same cheating channel simultaneously**.
   - [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) (`arXiv:2611.27622`, auditing 749 tasks) quantifies this blast radius starkly: suites running in **shared terminal containers** (Terminal-Bench 4.0, TB-Science) show **14.7% (20/136)** confirmed `C4` grading bypass / answer leakage; mutable mock-API sandboxes (AutomationBench) show **9.0%**; whereas extracting the agent's `git diff` into a **fresh offline container** before mounting private tests (DeepSWE v1.1) slashes `C4` to **2.7% (a 5.5× reduction)**. Runtime security hardening is a multiplicative lever—one hole breaks the entire benchmark fleet.
3. **Template-Induced "Pseudo-Diversity" and Homogenization Collapse**:
   - Declarative Recipes lower authoring friction, but outer LLMs left unchecked often merely swap person names, emails, ticket IDs, or surface phrasing without altering state-machine topology, cross-service dependency depth, or tool branching—producing superficially large yet structurally isomorphic suites. [`EnvOpt`](./envopt.md) explicitly bans cosmetic name/ID swaps, while [`CoworkEnv`](./coworkenv.md) enforces deduplication thresholds (`4-gram > 0.50`, lexical cosine `≥ 0.85`, and `> 3` tasks per prefix family).
4. **Missing Primary Discussion Caveat**: Because the architectural layers and friction analyses above are synthesized from verified open-source systems, this note should be cross-checked once primary text from the Xiaohongshu post (`item/6b05be91000000001c033198`) is archived to see whether it contributes additional proprietary industrial practices or custom Runtime details.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

When designing our own AutoBench automated task-authoring and environment-synthesis platform, **Recipe + Runtime decoupling** should be locked in as the foundational top-level architecture. Five concrete engineering blueprints follow directly from the verified systems above:

### 5.1 Lock the Builder Agent's Output Contract to "Structured, Inheritable Recipes" and Forbid Direct Runtime Edits

- **Mechanism anchor**: Combines Harbor's portable task layout (`instruction.md` / `task.toml` / `environment/` / `solution/` / `tests/`), `CoworkEnv`'s 4-tuple `(u, s^0, A, G)`, `EnvOpt`'s `World → Scene → Task` single source of truth, and `Configgle`'s hierarchical config inheritance (`cfg = exp000()`).
- **Concrete implementation**:
  1. Enforce a strictly validated **Recipe Directory & Schema** across all authoring pipelines so Builder agents may only create or inherit/override Recipe files (metadata, init seeds/scripts, tool allowlists, single-source-of-truth task generators, verifier contracts, and white-box cases)—never modifying sandbox launchers, network proxies, container isolation, or outer evaluation loops;
  2. Record `parent_recipe_id` and structured diffs for every iteration so every difficulty adjustment, distractor injection, or bug fix can be audited, replayed, and rolled back cleanly (enabling `AutoAutoResearch`-style "runnable handoffs" rather than prose summaries).
- **Applicability & pitfalls**: Avoid letting a "frozen Runtime" harden into bureaucracy. When real tasks genuinely require a new runtime primitive (e.g., a new database engine, browser renderer, or GPU simulation backend), open a dedicated **Runtime Infra RFC/PR channel** that audits security and determinism before releasing a new versioned Runtime referenced explicitly via `runtime_version` in Recipes—preserving both extensibility and cross-round comparability.

### 5.2 Build Four Non-Waivable Defenses Once Inside the Shared Runtime Layer

- **Mechanism anchor**: [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) proves fresh offline `git diff` verification containers cut `C4` leakage 5.5× (14.7% → 2.7%); [`EnvOpt`](./envopt.md) combines Docker + `seccomp` + local proxy `127.0.0.1:8812` + `state_fingerprint`; [`SWE-Gym`](./swe-gym.md) warns of Git history metadata leaks.
- **Concrete implementation**: Have infrastructure engineers seal four cross-task vulnerability classes permanently inside the Runtime so every Recipe inherits strong isolation at zero authoring cost:
  1. **Dual-container solve/verify physical separation**: Never mount hidden tests, oracle solutions, or private grading scripts in the solving container; after agent termination, export only declared deliverables or `git diff` into a fresh offline verifier container and rebuild clean state across consecutive runs;
  2. **Externalized credentials & egress deny-by-default**: Terminate all API keys on a host-local forwarding proxy and disable public internet inside containers, blocking search-based contamination and exfiltration;
  3. **Deterministic reset checks & history scrubbing**: Verify `state_fingerprint` equality across twin initialization runs and scrub future Git commits, reflogs, and tags automatically on repository-based images;
  4. **Hard separation of infrastructure faults from model failures**: Emit standardized Runtime error codes (`INFRA_TIMEOUT / OOM / CONTAINER_CRASH` vs. `AGENT_FAIL`) so scheduling glitches never masquerade as "hard 0% tasks" or corrupt RL advantage estimates.
- **Applicability & pitfalls**: Dual-container separation cannot naively assume every task outputs only a static `git diff`; for tasks requiring verification of live daemons or in-memory state, define a standard Runtime state-snapshot hook that serializes verifiable state before handing it off to an external read-only verifier.

### 5.3 Design Every Recipe Around a "Single Source of Truth + Parametric Difficulty Knobs" for Automated Anti-Saturation

- **Mechanism anchor**: [`EnvOpt`](./envopt.md) runs `setup` before `make_task` to derive prompts, user rules, and checkers from shared `data` and discards zero-variance environments via 8-rollout probes; [`CoworkEnv`](./coworkenv.md) uses 7-field coverage plans and `mock_today` to control temporal constraints and distractors explicitly.
- **Concrete implementation**: Author each Recipe not as a hardcoded one-off problem, but as a **parametric task family with explicit difficulty knobs**:
  - Knob axes include cross-service/cross-file hop count, distractor density (plausible records violating temporal/permission rules), precondition dispersion, and multi-step recovery constraints;
  - Whenever knob parameters shift, regenerate the prompt, constraints, and grading assertions jointly from the single source of truth to prevent hand-edit drift;
  - Wire low-cost Runtime behavioral probes (e.g., 4–8 rollouts on the target policy): when a parameter tier saturates (100% pass) or truncates completely (0% pass / infinite loops), signal the outer Planner to turn difficulty knobs rather than weakening the verifier.
- **Applicability & pitfalls**: Parametric expansion easily slides into the pseudo-diversity flagged by [`EnvOpt`](./envopt.md) and [`CoworkEnv`](./coworkenv.md). Enforce structural diversity checks (task-graph topology, required tool sequence, and lexical cosine `≥ 0.85` alerts) plus strict per-family caps on easy items (mirroring `CoworkEnv`'s cap of 1 `TRIVIAL` task per family and `SWE-Gym`'s Per-Instance Capping).

### 5.4 Place a "Lint + White-Box Contract + Independent Two-Way Routing" Gate Between Recipe and Runtime

- **Mechanism anchor**: Harbor runs static `Lint`; `EnvOpt` mandates 2–6 white-box `validation_cases` per Recipe and routes failures via an independent Reviewer (`route=env_builder` for code/state/grader bugs vs. `route=planner` for spec/task-family redesign) with zero self-waiver rights for Builder or Planner.
- **Concrete implementation**: Enforce a three-stage low-cost gate before merging Recipes into the main pool or launching high-concurrency Runtime sweeps:
  1. **Static Contract Lint**: Check required directory layout, pinned dependency digests, fixed clock anchors, zero leaked secrets, and reserved hidden-test namespace prefixes;
  2. **Local Millisecond White-Box Smoke Test**: Run bundled "oracle PASS + empty/lazy/targeted-broken FAIL" checks inside a single local container;
  3. **Independent Failure Routing**: When probing fails, an independent auditor routes defects strictly to *implementation repair* (back to Builder) or *specification/signal redesign* (back to Planner), preventing blind retries from burning compute.
- **Applicability & pitfalls**: White-box tests written by the same Builder can suffer self-confirmation blind spots (encoding the same misinterpretation in both oracle and grader); high-value Recipes destined for formal benchmarks must still pass the **independent blind-solver verification** highlighted in [`Terminal-Bench Trajectory Guide`](./terminal-bench-trajectory-guide.md).

### 5.5 Maintain a Unified "Eval–Train Asset Pool" Governed by Hard Repo/Family Split Isolation

- **Mechanism anchor**: `CoworkEnv` runs Claw-Eval/ClawMark evaluation and SFT/RL training on the same Harbor Recipes while enforcing strict train/test ID independence; `EnvOpt` forbids leaking probe trajectories or white-box fixtures into training; `SWE-Gym` maintains zero repo overlap with SWE-Bench's 12 test repos.
- **Concrete implementation**: Manage benchmark suites and RL training environments under one unified Recipe registry and Runtime interface, but enforce an immutable `split_role` field (`train_synth` / `dev_probe` / `private_eval`):
  - Recipes sharing a source repository, business workflow template, or origin family may never cross between `train_synth` and `private_eval`;
  - Behavioral-probe traces serve strictly for diagnosis and difficulty routing and are never fed back into the same training round, preventing validation-signal overfitting.
- **Applicability & pitfalls**: Bearing in mind `AutoAutoResearch`'s empirical **filtering reversal** (a filtering heuristic helpful on H200 proxy runs turned harmful on target B200 runs), synthetic Recipe distributions tuned on lightweight proxy Runtimes must always undergo small-batch calibration on the full target Runtime rather than assuming linear transfer.

## 6. References & Provenance

- **Original Survey Entry**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md) (Item 3)
- **Original Record Metadata**: Recorded title: *"Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论"* (Discussion on Agent Environment Synthesis Converging to Recipe + Runtime); Submitted by: Leijun Zhou; Note: *"Summary of earlier internal group sharing"*
- **Original Link**: [Xiaohongshu Short Link `https://xhslink.cn/o/1NiK7fJbNnM`](https://xhslink.cn/o/1NiK7fJbNnM) (Probed 2026-12-03: `HEAD` returns `HTTP/2 404`; `GET` redirects to `rednote.com/login` targeting `discovery/item/6b05be91000000001c033198` behind login wall; no public full-text or author archive exists)
- **Primary Open-Source Reference Systems & Sibling Notes in This KB**:
  - [`EnvOpt`](./envopt.md) ([arXiv:2611.41901](https://arxiv.org/abs/2611.41901) · [GitHub `microsoft/EnvOpt`](https://github.com/microsoft/EnvOpt))
  - [`CoworkEnv`](./coworkenv.md) ([arXiv:2610.24960](https://arxiv.org/abs/2610.24960) · [GitHub `HKUST-KnowComp/CoworkEnv`](https://github.com/HKUST-KnowComp/CoworkEnv))
  - [`AutoAutoResearch`](./autoautoresearch.md) ([Technical Blog](https://rekursiv.ai/blog/autoautoresearch/) · [`priml` / `configgle` / `trackinizer`](https://github.com/rekursiv-ai/priml))
  - [`SWE-Gym`](./swe-gym.md) ([arXiv:2412.21139](https://arxiv.org/abs/2412.21139) · [GitHub `SWE-Gym/SWE-Gym`](https://github.com/SWE-Gym/SWE-Gym))
  - [`Benchmarks' Last Exam`](./benchmarks-last-exam.md) ([arXiv:2611.27622](https://arxiv.org/abs/2611.27622))
  - [Harbor Official Repository (`laude-institute/harbor`)](https://github.com/laude-institute/harbor) · [Harbor Tasks Documentation](https://harborframework.com/docs/tasks)
- **Verification Note**: The original Xiaohongshu note body and author identity remain inaccessible due to platform login walls and short-link restrictions, awaiting manual excerpting for future updates. All architectural diagrams, comparison tables, and quantitative data in this note are drawn exclusively from the cited primary papers and open-source repositories, with zero external material falsely attributed to the original post.
