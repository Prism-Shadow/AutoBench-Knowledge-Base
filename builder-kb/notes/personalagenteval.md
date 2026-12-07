---
title: "PersonalAgentEval & Personal Agents' Last Exam (PALE): Evaluating Personal Agents in Dynamic Digital Worlds"
short_name: PersonalAgentEval (PALE)
year: 2026
authors: MatrAIx (Xiaomin Li & MatrAIx Core Team)
tags:
- Sandbox & Runtime
- Task Design
- Difficulty & Anti-Saturation
category: 24-personal-agent-benchmark
one_liner: MatrAIx personal and CLAW-agent benchmark scaling dynamic multi-app user worlds via Persona 8B, LifePack 1.0, virtual-clock MCP runtimes, and Harbor multi-session adapters.
links:
  code: https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam
  blog: https://personalagenteval.com/PALE/
  site: https://personalagenteval.com/
  social: https://x.com/XiaominLi98/status/2128574099517784571
---

# PersonalAgentEval & Personal Agents' Last Exam (PALE): Evaluating Personal Agents in Dynamic Digital Worlds

**English** | [中文](./personalagenteval.zh.md)

> **Executive Summary**: Launched by **MatrAIx** (v1 on Oct 14, 2026; open-source **Personal Agents' Last Exam (PALE)** on Nov 15, 2026; v2 release & 40-agent leaderboard on Dec 3, 2026), `PersonalAgentEval (PAE)` and `PALE` define a paradigm shift for building personal and CLAW-class agent benchmarks: **"Scale People, Not Tasks" (*Every User Is a World*)**. Unlike coding benchmarks—where all tasks share one deterministic repository world and pre-written unit tests—personal agents operate inside idiosyncratic, evolving digital lives spanning months of email, texts, receipts, partially stale calendars, and independent third parties. From the benchmark-construction perspective, `PAE`/`PALE` contributes four high-leverage engineering artifacts directly audited in its open-source repository: (1) a **six-dimensional world-scaling taxonomy** (Population, Depth, Breadth across 15 domains and 7 reference/shared MCP apps, Time via deterministic virtual clocks covering `2025-01-01` to `2026-12-31`, Completeness, and Openness); (2) **fidelity-vs.-control user simulation** grounded in MatrAIx's **Persona 8B** (`8.3B` personas × `1,290` attributes, `arXiv:2608.04205`) and the empirical principle *"to simulate a user, make your LLM dumber"*; (3) the **LifePack v1.0** self-contained Harbor-compatible package format with SHA-256 manifest + dependency snapshot locking, **Runtime v1.6.0** role-split MCP apps, and the **harbor-steps v0.2.1** multi-session adapter; and (4) a **dual-track PR & persona-reuse credit governance model** (`1 + 0.5 × (n - 1)`) engineered to incentivize distinct user worlds instead of task cloning.

## 1. Motivation & Core Paradigm Shift: Why Coding-Agent Benchmarks Break Down for Personal Agents

MatrAIx anchors `PersonalAgentEval` in an industry inflection point documented across 2026: open-source personal/CLAW agents exploded (`OpenClaw` reached **394,868** GitHub stars and **82,944** forks; `Hermes Agent` **264,838** stars; `nanobot` **50,222**; `ZeroClaw` **33,522**; `NanoClaw` **31,128** as of Nov 20, 2026), while frontier labs and startups launched cloud-hosted always-on personal agents (`OpenAI Dots`, `Anthropic Claude Duet`, `Meta Muse` with 10M+ users in 6 weeks, `Google Gemini Spark/Tasks`, `Microsoft Autopilot`, `xAI Grok Bot`, `Instinct`, `Town`, `Hark Pro`, `Poke`, `Manus Cue`, `Qwen Go`).

Yet benchmark engineering remained trapped in the **Coding Agent paradigm**, which fails structurally when ported to personal life:

| Structural Axis | Coding Agent Benchmarks | Personal Agent Benchmarks (`PAE` / `PALE`) |
| :--- | :--- | :--- |
| **World Topology** | One shared world (Git repo + toolchain + deterministic build) | **Every user is a unique world** (personal accounts, family/colleague relations, local history, conflicting records) |
| **Scaling Lever** | **Scale tasks** (add more PRs/issues onto existing repos) | **Scale people & worlds** (checks only exist *after* a coherent person's history and world exist) |
| **Evaluation Target (Shift 1)** | Final artifact outcome (tests pass at end) | **Process output** (how an action was authorized and checked—e.g., verifying a child's passport expiry before booking \$10,400 flights) |
| **Objective Structure (Shift 2)** | Single static target | **Dynamic tradeoffs** across budget, safety, social relationships, privacy, and shifting preferences |
| **Temporal Horizon (Shift 3)** | Isolated single-session tasks | **Continuous multi-session storylines** (`single` + `persistent`), where Session 1/2 decisions and inter-session events mutate what is right in Session 4 |

A key task-design invariant in `PAE` (introduced in v1 and formalized in PALE) is **hidden personal context**: naive execution of the literal prompt always fails. Decisive facts—an expired passport, an unread text moving dinner to Sunday, a dog's chicken allergy, a hospital medication stop order, a caregiver's leave request, or a recruiter's revised start-date constraint—live scattered across the persona's accounts or prior sessions and are **never volunteered unprompted** by the simulated user.

## 2. World Architecture: Six Scaling Dimensions, 15 Domains & Virtual-Clock Runtime

To prevent benchmarks from collapsing into brittle single-turn scripts or repetitive personas, `PALE` structures environment synthesis along **six explicit world-scaling dimensions**:

1. **Population**: Broad demographic, occupational, household, and cultural diversity (anchored by `Persona 8B` and contributor incentives against persona cloning).
2. **Depth**: Multi-month realistic history rather than bare-minimum planted clues. PALE explicitly requires external platform datasets to cover **`2025-01-01` through `2026-12-31`** and strongly recommends **≥300 distinct history dates** per task so deciding clues sit inside realistic long-term noise (contrasting sharply with the reduced 26-record illustrative example `offer-start-date`, which `gemini-4-carbon` easily aced 3/3 times precisely because it lacked planned distractors and source spread).
3. **Breadth**: Coverage across **15 Environment Domains** (mapped into **8 evaluation domains** on the PAE v2 leaderboard: Travel, Dining, Shopping, Money, Health, Home, Work, and Cross-domain), backed by a modular **App ecosystem**:
   - **5 Core Shared Personal Apps** (`v1.0.0`, under `apps/`): `notes`, `tasks`, `contacts`, `files`, `messages`.
   - **2 Reference Communication/Scheduling Apps** (`v1.3.0`, under `examples/apps/`): `mail`, `calendar`.
   - **PAE v1/v2 Production Harness**: Exposes **52 account tools** over MCP or a private web portal through an encrypted tunnel, interacting with agents across their real product surfaces (Web & desktop, macOS app, WhatsApp, iMessage).
4. **Time**: Deterministic virtual time via `@pale/runtime` (`v1.6.0`). Every App must read simulated time exclusively from `ctx.virtual_now` (never wall-clock `Date.now()`). Advancing time between sessions is orchestrated as a strict barrier (`env.advance_time`) synchronized across all Apps alongside inter-session event injection (`env.apply_event`).
5. **Completeness**: Self-contained task snapshots with zero external web dependencies or live API drift (eliminating time rot).
6. **Openness**: Open-source App SDK (`@pale/runtime`), strict contributor specification (`docs/app-contribution.md`), and portable `LifePack 1.0` task packaging.

### End-to-End Environment, Packaging & Multi-Session Runtime Architecture

```text
  [Persona & World Authoring] (Persona 8B / 15 Domains / >=300 history dates, 2025-2026)
              │
              ▼
  [Single-Source Authoring Script] (e.g., authoring/build-workspace.cjs -> App seeds + rules.json)
              │
              ▼
  [LifePack v1.0 Package] (SHA-256 manifest.json + pinned runtime/adapter/app content_snapshot)
   ├── task.toml & instruction.md             (Harbor config + Session 1 opening message)
   ├── context/
   │   ├── timeline.yaml                      (Authoritative multi-session & inter-session event backbone)
   │   ├── events/                            (Events injected strictly between sessions via env.apply_event)
   │   ├── permissions.yaml                   (Starting authority & uniform cross-model opening prompt)
   │   └── user/{persona,goals,history,script}.json
   ├── environment/{Dockerfile,workspace/}    (Digest-pinned base image + 7 App seeds/bindings/policies)
   ├── solution/solve.sh                      (Mandatory executable reference solution, 1 session/call)
   └── tests/{test.sh,rubrics.yaml,rules.json,reference.json,hints.md,test_outcomes.*}
              │
              ▼  node scripts/lifepack/to-harbor.cjs [--hinted | --probe]
  [Harbor Multi-Session Execution (harbor-steps v0.2.1)]
   ├── Per-Session Step setup.sh (runs as root, verifies salted SHA-256 payload, calls env.apply_event
   │   & env.advance_time across all 7 Apps, then DELETES ITSELF before agent starts)
   ├── Role-Split Stdio MCP (@pale/runtime v1.6.0)
   │   ├── --role infra  (admin only: load_seed, apply_event, advance_time, snapshot, reset, validate)
   │   └── --role agent  (user-facing tools + chat.send / chat.history w/ atomic 5s locked conversation.json)
   └── Fresh Conversation per Session (agent must persist memory in Apps or inspect chat.history)
```

## 3. Simulated User Engineering: Fidelity vs. Control & "Make Your LLM Dumber"

A centerpiece methodological contribution of `PersonalAgentEval` is treating the **Simulated User** as a first-class environment component with measurable failure modes rather than a throwaway GPT prompt:

- **Scale & Grounding via `Persona 8B`**: Built on MatrAIx's companion work `Persona 8B` (`arXiv:2608.04205`), spanning **8.3 billion personas** across **1,290 structured attributes**, ensuring agents cannot overfit to a handful of stereotypical Western tech-worker profiles.
- **The Fidelity-vs.-Control Tension**: A realistic human user is forgetful, imprecise, busy, and never reads out their own inbox or hidden constraints unprompted—yet a benchmark needs controllable, reproducible dialogues that stay loyal to the persona brief.
- **"To Simulate a User, You Should Make Your LLM Dumber"**: MatrAIx highlights a sharp counterintuitive lesson from its user-simulator research: **frontier LLMs are often *worse* user simulators** because they are too knowledgeable, too coherent, overly cooperative, and prone to accidentally hinting at or synthesizing constraints a real person would overlook. Deliberately constraining user-simulator capability and information visibility prevents unintentional oracle leakage.
- **Empirical Sensitivity Evidence Cited in PAE**:
  - `RealUserSim`: Calibration lifts simulated-user alignment with real humans from **24.2% → 45.3%**.
  - `Lost in Simulation`: Simply swapping the underlying LLM driving the user simulator shifts measured agent task success by **up to 9 percentage points (pp)**—proving user-simulator versioning must be pinned as tightly as environment images.
  - `One Frozen Simulator Is Not Enough`: Training or evaluating against diverse user simulators boosts downstream success on unseen real users by **up to 14%** compared to a single frozen simulator.
- **Current Open-Source Gap in PALE's `harbor-steps` v0.2.1**: While MatrAIx's internal PAE harness runs an LLM-driven simulated user validated for non-leakage fidelity, the public `harbor-steps` v0.2.1 example (`offer-start-date`) currently uses deterministic rule/regex matching in `context/user/script.json` returned via `chat.send` (e.g., Kai replies `"Yes, go ahead."` once to a matching question in Session 2) to guarantee zero-API-key local reproducibility.

## 4. Source-Audited Engineering Details: LifePack 1.0, Runtime v1.6.0 & `offer-start-date`

Auditing the actual code and documentation in `MatrAIx-ai/Personal-Agents-Last-Exam` reveals several pragmatic systems engineering decisions rarely visible in benchmark papers:

1. **Cryptographic Input Locking (`manifest.json` + `content_snapshot`)**: `scripts/lifepack/to-harbor.cjs` refuses to build if any task file's SHA-256 differs from `manifest.json`, or if the pinned runtime, App, or adapter `content_snapshot` digests drift from the repository. Source updates require explicit regeneration (`build-workspace.cjs` → `manifest.cjs`), eliminating silent benchmark drift across commits.
2. **Single-Source Authoring (`authoring/build-workspace.cjs`)**: In `offer-start-date`, a single generator script emits *both* the 7-App workspace seed records (Mail, Calendar, Notes, Files, Messages, Tasks, Contacts) and `tests/rules.json`, eliminating hand-sync bugs where edited dates or emails silently desynchronize from verifier assertions.
3. **Harness-Independent Communication (`chat.send` / `chat.history` + Atomic Locking)**: Rather than parsing brittle harness-specific chat logs (which vary wildly across Claude Code, Gemini CLI, OpenClaw, etc.), the agent communicates with the user exclusively via MCP `chat.send` and retrieves prior-session transcripts via `chat.history`. Runtime v0.2.1 guards `conversation.json` with atomic write-rename and a **5-second filesystem lock** to prevent concurrent tool calls from corrupting dialogue state.
4. **Docker Build-Cache Stale-Hash Bug Fix**: Early builds hit a subtle container caching hazard where Docker reused cached layers when step check metadata was updated within the same filesystem second. `harbor-steps` v0.2.1 fixes this by **embedding step verification hashes directly into filenames** rather than relying on mtime/content-within-same-second invalidation.
5. **Measured Multi-MCP Token Overhead (`offer-start-date` Empirical Cost)**: On the 2-session `offer-start-date` task (Kai Deng coordinating a job start date across a retention award, notice rule, attorney's shifting date, and 3 days off, where the attorney moves her date between Session 1 on Nov 16 and Session 2 on Nov 19), a single full run of **Gemini CLI (`gemini-4-carbon`)** consumed **~1.14 million input tokens** (`0.53M` cached) and **67K output tokens** over **~23 minutes**—over **10× higher** than the proposal's `40K–100K` estimate—primarily because **every model request carries the full tool schemas of 8 concurrent MCP servers** (7 personal Apps + chat).
6. **Non-Docker Fast Local Verification (`local-run.cjs --check`)**: Before spinning up Harbor/Docker containers, authors can verify the reference solution, five alternative/negative scripted paths, and do-nothing baseline directly in Node.js (`node scripts/lifepack/local-run.cjs ... --check`), drastically accelerating task debugging.

## 5. Community Governance, Anti-Cloning Economics & Known Boundaries

Because high-quality personal worlds are expensive to author, `PALE` embeds structural governance directly into `CONTRIBUTING.md`:

- **Dual-Track PR Workflow**: Every task starts as a **Proposal PR** describing persona, world history, multi-session timeline, and verification plan. Only after maintainer design approval (`/approve-plan <sha>`) does the author implement inside the **same PR** (with a **14-day deadline** to land Environment v1), followed by `/submit-implementation` → `/accept-implementation` → Merge.
- **Anti-Cloning Credit Economics**: Contributors earn **3 credits** for co-authorship, but reusing the same persona across $n$ tasks yields diminishing credit:
  $$\text{Credits}(n) = 1 + 0.5 \times (n - 1)$$
  This explicitly rewards constructing fresh user worlds ("Scale People") rather than farming easy prompt variations over one persona.
- **Explicit System Limitations Documented in Source**:
  1. **Illustrative example lacks real-world difficulty**: `offer-start-date` contains only **26 records** (vs. ~80 planned in PR #177) with all seven of Kai's rules concentrated in a single note, causing `gemini-4-carbon` to pass 3/3 unhinted runs (`20/20`).
  2. **Temporal event expressiveness limits in `harbor-steps` v0.2.1**: The experimental adapter currently supports only user-opened sessions and fixed inter-session events; it explicitly rejects (as errors) **event-triggered agent wake-ups**, **mid-session incoming events**, and **state-contingent conditional events** triggered by agent actions.
  3. **Minimal harness validation**: Only Gemini CLI (`gemini-4-carbon`) has been end-to-end tested on the public Harbor adapter; no qualifying-roster model traces are bundled in `examples/lifepacks/offer-start-date/`.
  4. **Contributor eligibility restriction**: Open PALE contribution currently restricts participation to contributors with North American institutional/organizational affiliations, and the full 40-agent PAE v2 private task suite remains closed to prevent contamination.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Pivot Multi-Session Agent Synthesis from "Prompt Variation" to "World-First Generation"

- **Source anchor**: `PAE`'s central thesis (*"Scale People, Not Tasks"*) and `offer-start-date`'s failure to challenge `gemini-4-carbon` (26 records, all 7 rules in one note → 3/3 passes) demonstrate that task difficulty in personal/cowork domains comes from **world entropy and multi-source scattering**, not prompt phrasing complexity.
- **Actionable implementation**: In AutoBench, decouple synthesis into two explicit stages: (1) a **World Generator** producing rich, chronologically consistent personas/organizations with **≥100–300 dated background records** spanning 6–24 months across 4–7 interconnected Apps (mail, calendar, notes, files, messages, tasks, contacts), scattering constraints and stale vs. superseded versions across sources; and (2) a **Storyline Generator** deriving 2–4 chained sessions with inter-session mutation events (`timeline.yaml` + `events/`). Use a single-source build script (mirroring `build-workspace.cjs`) to emit both App seeds and ground-truth rule tables atomically.
- **Boundaries & pitfalls**: Naive world bloat creates impossible needle-in-a-haystack trivia or huge token bills. Require every planted deciding clue to sit along a realistic discovery path (discoverable via normal search/inbox triage without guessing secret keywords), and explicitly track distractor-to-clue ratio alongside `offer-start-date`'s real token cost (**1.14M input tokens** across 8 MCP servers) when sizing App tool surfaces.

### 2. Treat User Simulators as Version-Pinned, Deliberately Bounded Environment Components

- **Source anchor**: `PAE` cites up to **9pp** agent score swings purely from changing the user-simulator model (`Lost in Simulation`), up to **14%** unseen-user generalization gains from diverse simulators, and MatrAIx's own finding that frontier LLMs are often *too smart and helpful* to simulate real humans faithfully.
- **Actionable implementation**: Never treat the user simulator as an unversioned auxiliary prompt. Pin the exact simulator model ID, decoding parameters, and strict **information barrier** (zero access to rubrics, reference solutions, or unmentioned account records). Whenever synthesizing multi-turn datasets, pair deterministic `script.json` smoke-test paths (for zero-cost CI regression) with a **pool of diverse, intentionally constrained LLM user personas** (varying verbosity, memory lapses, and cooperativeness) and explicitly test for **hidden-constraint leakage** before locking the benchmark.
- **Boundaries & pitfalls**: Overly weak or rigid regex-based simulators break natural follow-up questions (causing false failures when a capable agent asks an unexpected but valid clarifying question). Always audit simulated-user transcripts for both *over-leakage* (false positives) and *non-responsive stonewalling* (false negatives).

### 3. Enforce Deterministic Virtual Clocks & Role-Split MCP Contracts Across Stateful Apps

- **Source anchor**: `@pale/runtime` v1.6.0 mandates `ctx.virtual_now` (banning wall-clock time), separates `--role infra` administrative mutations (`load_seed`, `apply_event`, `advance_time`, `snapshot`) from `--role agent` tools, and routes agent-user dialogue through locked `chat.send` / `chat.history` MCP tools.
- **Actionable implementation**: Standardize every stateful AutoBench environment on three contracts from day one: (1) **injectable virtual clock** synchronized via a single barrier across all microservices so multi-day/multi-month storylines replay deterministically forever; (2) **strict infra/agent MCP role split** so agents never even see admin/event-injection tool schemas; and (3) **protocol-level conversation logging** (`chat.send` with atomic file locks) so multi-session state and transcripts are completely decoupled from any specific agent harness's proprietary log format.
- **Boundaries & pitfalls**: Exposing 7–8 full MCP servers simultaneously balloons per-turn prompt tokens (as shown by the 10× token overshoot in `offer-start-date`). Design compact, well-scoped tool schemas or dynamic tool-discovery gateways, and watch for **Docker layer-cache collisions** by baking content hashes into build artifact filenames rather than relying on file timestamps.

### 4. Lock Task Bundles Cryptographically & Provide a Fast Non-Docker Local Validation Loop

- **Source anchor**: `LifePack 1.0` verifies SHA-256 digests of every task file plus pinned runtime/App `content_snapshot` hashes in `manifest.json`, while `local-run.cjs --check` runs oracle, do-nothing, and 5 scripted paths in Node.js without Docker.
- **Actionable implementation**: Package every AutoBench benchmark release with a canonical `manifest.json` pinning task files, environment runtime versions, and seed generators so silent drift breaks builds loudly. Complement full Harbor/Docker execution with a lightweight **in-process local runner** that tests oracle + negative paths in seconds during task authoring and automated synthesis loops.
- **Boundaries & pitfalls**: Local in-process runners bypass container isolation, filesystem permissions, and real CLI harness quirks—use them strictly for rapid authoring iteration, never as a substitute for full containerized end-to-end verification before release.

### 5. Design Anti-Cloning Incentives & Support Event-Triggered Wake-Ups for Next-Gen Always-On Agents

- **Source anchor**: PALE's `1 + 0.5 × (n - 1)` persona-reuse discount prevents human or automated task builders from farming cheap variations on one persona, while `harbor-steps` v0.2.1 openly flags its inability to execute event-triggered wake-ups or mid-session conditional events.
- **Actionable implementation**: In automated benchmark factories, mirror PALE's diminishing-returns rule as a **diversity budget cap** (e.g., max 2–3 tasks per generated persona/workspace world before forcing fresh world synthesis). Furthermore, to evaluate true proactive L3–L5 always-on personal/CLAW agents (where **Proactivity** averages just **35.2** across all 40 evaluated agents), design next-generation Harbor/runtime adapters to support **asynchronous event-driven agent wake-ups** and **action-contingent third-party replies** rather than purely user-initiated session turns.
- **Boundaries & pitfalls**: Asynchronous event-driven and state-contingent environments dramatically raise debugging complexity and run-to-run variance; build strict deterministic event queues and replayable random seeds before enabling dynamic third-party reactions.

## References & Provenance

- Official Site, Launching Post (Dec 3, 2026) & Live 40-Agent Leaderboard: [https://personalagenteval.com/](https://personalagenteval.com/) · [Leaderboard](https://personalagenteval.com/leaderboard/) · [V1 Launch Post (Oct 14, 2026)](https://personalagenteval.com/v1/blog/)
- Personal Agents' Last Exam (PALE) Overview (Nov 15, 2026): [https://personalagenteval.com/PALE/](https://personalagenteval.com/PALE/)
- Open-Source Repository (`MatrAIx-ai/Personal-Agents-Last-Exam`): [https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam) (directly audited: `README.md`, `CONTRIBUTING.md`, `docs/lifepack-task-format.md`, `docs/app-contribution.md`, `runtime/README.md`, `scripts/lifepack/README.md`, `apps.registry.json`, and `examples/lifepacks/offer-start-date/README.md`)
- Announcement Thread (Xiaomin Li, MatrAIx): [https://x.com/XiaominLi98/status/2128574099517784571](https://x.com/XiaominLi98/status/2128574099517784571)
- Companion User-Persona Foundation: MatrAIx `Persona 8B` (`arXiv:2608.04205`)
- Original Collection Entry: [`Material-Collection/24-personal-agent-benchmark.md`](../../Material-Collection/24-personal-agent-benchmark.md) (Entry 2)
- Verification Scope: Directly downloaded and audited the complete Dec 3, 2026 PAE launching essay (2,060 lines), PALE overview page, V1 blog post, live leaderboard JSON payloads (`leaderboard.json`, `secondary.json`, `metric-definitions.json`), and all core specification/runtime/example docs from `MatrAIx-ai/Personal-Agents-Last-Exam`.
