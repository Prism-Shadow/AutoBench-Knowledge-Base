---
title: 'SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations'
short_name: SWE-CoWork
year: 2026
authors: TokenWave AI, Princeton University, University of Tokyo et al. (Xinping Lei, Minghao Liu, Ruijie Zhu, Xiaohui Hu, Weihao Xuan et al.)
tags:
  - Sandbox & Runtime
  - Task Design
  - Difficulty & Anti-Saturation
category: 07-cowork-multi-turn-benchmark
one_liner: Organizational coding benchmark across 101 real repositories with 26 rule-governed digital coworkers per task, where top models hit ~63% F2P yet under 8% full pass rate.
links:
  paper: https://arxiv.org/abs/2611.20218
  code: https://github.com/TokenWave-AI/swe-cowork-bench
  blog: https://tokenwave-ai.github.io/swe-cowork-page
  dataset: https://huggingface.co/datasets/Tokenwave-AI/swe-cowork
---

# SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations

**English** | [中文](./swe-cowork.zh.md)

> **Executive Summary**: Introduced in November 2026 by TokenWave AI (the same core group behind [SpecEngineeringBench](./specengineeringbench.md)) together with Princeton University, the University of Tokyo, and collaborators, SWE-CoWork is an organizational collaborative software engineering benchmark spanning **101 cumulative multi-PR development tasks** across **101 real open-source repositories, 11 programming languages, and 12 application domains**. Reference patches add a median of **2,955 lines** of production code across **60 production files**, anchored to **2,699 F2P + 562 P2P = 3,261** hidden executable test nodes. Around each real codebase, the benchmark builds an interactive simulated engineering organization featuring **26 rule-governed digital coworkers** (2,626 profiles total), project boards (10,329 cards), versioned docs (5,097 documents), chat logs (40,836 messages), merge requests (1,194 MRs), and CI artifacts exposed through **17 workplace tools** over a single MCP server; **82% of all requirements (2,217/2,712) are held exclusively by coworkers**. Starting from a brief ~206-word handoff note with an 8-hour budget, agents must locate the right owners, clarify missing specs, reconcile conflicting history, and ship working code. Evaluating 11 frontier models reveals that **Claude-Opus-5.5 (63.84% F2P) and GPT-6 Astra (62.91% F2P) achieve only 6.93% and 7.92% full-task pass rates**, while the remaining 9 models top out at 39.09% F2P and at most 0.99% full pass rate; even in the paired **Oracle-Spec** control supplying full upfront specs, F2P rises ~16 pp yet full-task pass rates remain completely flat (0.99% and 7.92%).

## 1. Motivation & Core Problem: From Passive Spec Executors to Digital Employees

By 2026, frontier coding agents have approached saturation on conventional isolated issue benchmarks, and industrial code output has surged (the paper cites an internal Anthropic report stating that over 80% of merged code in May 2026 was authored by Claude). Yet raw code-generation throughput has not eliminated the heaviest bottleneck in real-world engineering: organizational coordination overhead. Inside real engineering teams, requirements never arrive as a single complete, unambiguous static document, nor do they touch a single isolated file—they are dispersed across evolving design drafts, contradictory CI logs, canceled board tickets, and engineers with distinct module ownership.

Prior code benchmarks suffer from two broad limitations (Table 1 and Appendix B Table 4): (1) **Isolated, pre-scoped benchmarks** (SWE-bench, DeepSWE 1.1, SWE Atlas, FrontierSWE v2, CursorBench 4.0, etc.) compress tasks into standalone tickets where humans have already gathered context and resolved conflicts; (2) **Single simulated-user clarification benchmarks** (RealSWE, LHAW, Ask or Assume, Dialogue SWE-Bench, ICAE-Bench, $\tau^\tau$-Bench) introduce underspecification or single-turn/multi-turn Q&A, yet assume all missing knowledge resides in a single designated user/customer—omitting **multi-owner referrals, version supersession, ambiguous provenance, and mid-execution updates**.

SWE-CoWork formalizes four core organizational pillars required for coding agents to function as reliable **Digital Employees**:
1. **Continuous (Sustained Context Maintenance)**: Maintain coherent context across boards, docs, chats, MRs, and CI artifacts, revising implementation plans whenever newer document versions supersede drafts or mid-run traces surface;
2. **Proactive (Active Owner Discovery & Scope Discipline)**: Starting from a terse handoff memo (e.g., "finish the 2026.09 upgrade; previous owner on leave"), proactively approach the right engineers armed with concrete code context while avoiding derailment by canceled tickets or adjacent projects;
3. **Efficient (Parallel Progress Under Budget)**: Advance multiple intertwined requirements concurrently within an 8-hour budget without stalling idly when a coworker requests reproduction traces or defers a thread;
4. **Persistent (Long-Horizon Requirement State Tracking)**: Track every requirement's lifecycle—from discovery, clarification, coding, and verification through final handoff reporting—across hours, tens of millions of tokens, and context compactions.

## 2. Organizational Environment Architecture, Digital Coworker Modeling, and Five Workplace Challenges

### 2.1 System Architecture: Real Repositories + 26 Rule-Governed Coworkers + 17 MCP Tools

Every SWE-CoWork instance embeds a real open-source codebase inside a live simulated software organization, delivered through strictly isolated runtimes (221 digest-pinned Docker images plus a host-side controller):

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ Agent Execution Container (non-root cowork-solver, 8h budget, public view)
│  • Repository: /app/code (frozen baseline commit)                       │
│  • Terse handoff: /task/README.md (median 206 words: goal / test rules /│
│    terminology drift warning)                                           │
│  • Deliverables: code changes (committed + uncommitted diff) +          │
│    handoff document /app/SOLUTION.md                                    │
│  • Interface: Shell + single stdio MCP server (./cowork mcp RUN_ID)     │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │ 17 standardized workplace MCP tools
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Host-Isolated Workplace Service (full org records + rules + gating)     │
│  [Static/Historical Org Corpus] (1 target + 4 distractor projects,      │
│   tightly balanced size across all 101 tasks)                           │
│   • Boards (board_*): 102 cards / 63 comments • Docs: 50 / 5,453 words  │
│   • Reviews (reviews_*): 12 MRs / 28 notes   • Artifacts: 50 CI/logs    │
│   • Directory (people_search): 26 coworkers  • Chat: 405 messages       │
│  [26 Rule-Governed Digital Coworkers] (GPT-5.6 Terra high renders NL)   │
│   • Deterministic env rules govern: ownership / private fact unlocks /  │
│     requiring repro traces or stacks / one-topic-per-turn / referrals / │
│     deferred reply threads / 8 workspace-progress-gated notifications   │
│   • Strict access control: private channels/DMs blocked; rolled-back    │
│     requests do not count as committed disclosures                      │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │ Exports patch to clean Grading container
                                ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ Host-Side Hidden Evaluation Layer (completely invisible to Agent)       │
│  • Fixed executable contract: 2,699 F2P + 562 P2P (median 32 nodes/task)│
│  • Bidirectional mapping: requirement_links/NNN.json (req ↔ owner ↔ test)
│  • Paired static control: Oracle-Spec (identical repo & test contract)  │
└─────────────────────────────────────────────────────────────────────────┘
```

The 17 workplace MCP tools span 7 functional surfaces: issue boards (`board_search`, `board_get`, `board_batch_get`), versioned docs (`docs_search`, `docs_get`, `docs_batch_get`), merge reviews (`reviews_search`, `reviews_get`), CI/runtime artifacts (`artifacts_search`, `artifacts_get`), directory lookup (`people_search`), chat (`chat_list`, `chat_search`, `chat_fetch`, `chat_send`, `chat_check_updates`), and help (`workplace_help`).

### 2.2 Three-Component Coworker Modeling and "Rule-Gating + LLM Rendering" Decoupling

To eliminate the notorious instability of unconstrained LLM user simulators—which prematurely leak hidden facts or drift across turns (citing Seshadri et al., 2026)—SWE-CoWork decouples all 2,626 digital coworkers into a **deterministic rule-control layer** and an **LLM natural-language expression layer**:
- **Responsibility**: Anchored strictly to concrete files, symbols, and modules in the target repo. Every organization contains exactly 26 coworkers distributed across **1 target project + 4 adjacent distractor projects**, with only **4–6 coworkers** (exactly 6 in 79/101 tasks) holding private requirements that affect grading tests;
- **Local Knowledge**: Explicitly encodes which requirements each coworker may answer and which queries must be referred to another owner;
- **Governed Collaboration Behavior**: A **deterministic environment state machine strictly gates which facts may be disclosed at every step**—for instance, requiring concrete reproduction steps, call paths, or version numbers before unlocking an answer; answering at most one topic per turn; triggering deferral on selected first contacts (`availability_deferred`) until the agent follows up with the card ID (`availability_opened`); and counting disclosure strictly upon transaction commit (rolled-back calls do not register as disclosed). The underlying LLM (fixed to `GPT-5.6 Terra` at high reasoning effort) renders conversational text strictly within the rule-permitted disclosure set.

Inspecting the official repository's `evidence-rules.md` highlights additional realistic workplace semantics:
- **Literal Substring Search and Latest-Version Default Traps**: `search` performs literal substring matching; doc search can match historical revisions while summary views default to the latest revision, requiring explicit revision-history inspection;
- **Workspace-Progress-Gated Dynamic Notifications**: All workplace query tools are read-only (agents cannot mutate tickets or trigger cloud CI); as the agent edits code in the workspace, progress gates release a total of **8 dynamic notifications** (each `chat_check_updates` surfaces up to 3 eligible messages during work, with final sync draining any remaining notifications), simulating asynchronous cross-team updates during active development.

### 2.3 Five Deliberately Engineered, Verifiable Workplace Information Challenges (Section 4.3 & Appendix D)

To ensure requirement discovery demands real engineering judgment rather than unsolvable guessing games, SWE-CoWork injects five recurring workplace friction modes while guaranteeing that **every trap includes a verifiable resolution path or authoritative owner**:

1. **Late evidence**: New error traces, updated version tags, or cross-team messages emerge via progress gates only after coding has started, requiring agents to revisit in-progress patches (owners can also be consulted proactively before notifications arrive);
2. **Superseded conclusions**: For example, in Stencil task `AUR-202`, an early draft of `DOC-13` instructed filling an empty object when source maps are absent, whereas the published Revision 3 explicitly revised the contract to keep `map` as `undefined` while preserving all other output fields—testing revision and publication status (`draft` vs. `published`) verification;
3. **Ambiguous provenance**: For example, in `controller-runtime` task `CRT-203`, an attachment header cites `RUN-98752`, yet the pasted terminal body originates from an earlier browser tab `RUN-20547`, requiring agents to reconcile run IDs, terminal logs, and code revisions before diagnosing;
4. **Scope distractors**: Canceled cards, duplicate tickets, rejected proposals, and 4 adjacent projects share the same workspace, and historical artifacts often use pre-rename module/protocol terminology (the handoff note warns about historical naming drift);
5. **Fragmented ownership**: Engineers on neighboring modules understand interface boundaries but lack final authority (e.g., Click `CLK-201` concerning `stdout/stderr` capture semantics and stream ownership), forcing agents to follow referral chains to the true owner, supply requested code evidence, and query topics sequentially.

Section 4.2's real case study (Task 094, PHP time-tracking system **Kimai**, requirement `KIM-210`) illustrates why coding and clarification must interleave: the agent initially implements numeric conversion of 5,400 seconds to 1.5 hours and passes local checks, then confirms activation conditions with the export module owner, who clarifies that decimal output is gated on the active user's `timesheet.export_decimal` preference and **must be re-evaluated on every export whenever a renderer instance is reused across different users**—a crucial requirement completely absent from static documents, prompting the agent to refactor the renderer and add cross-user reuse tests.

### 2.4 Dataset Scale, Multilingual Distribution, and Paired Oracle-Spec Synthesis

SWE-CoWork raises engineering difficulty via cumulative multi-PR upgrade tasks and tightly controlled workplace scale across tasks (verified via Tables 5, 6, and official README):

| Dimension | Core Statistics (Full 101-Task Suite) |
| :--- | :--- |
| **Repositories & Languages** | 101 distinct open-source repos × 11 programming languages (JavaScript 21, Python 19, TypeScript 10, PHP 10, Ruby 9, C# 9, Java 8, Go 6, C++ 4, Rust 4, Kotlin 1; 11 tasks contain substantive multi-language changes) |
| **12 Application Domains** | Web & Frontend (26), Dev Tools & Compilers (22), Data & Databases (11), Games & Graphics (10), Desktop Apps (7), Cloud & Infra (5), Finance & Payments (5), ML & AI (4), Security & Identity (4), Mobile (3), Observability (2), Scientific Computing (2) |
| **Reference Solution Size** | After strictly excluding tests, docs, configs, generated code, fixtures, lockfiles, and vendored files, reference patches add a median of **2,955 lines** (mean 4,590.3, IQR 1,687–5,645, max 26,605), delete a median of **1,069 lines**, and span a median of **60 production files** (mean 97.5, max 524) |
| **Executable Test Contract** | **2,699 F2P + 562 P2P = 3,261 test nodes** total; median **32 nodes/task** (27 F2P + 4 P2P, IQR 28–35, max 68) |
| **Controlled Org Corpus Scale** | Tightly matched to control variance: exactly **26 coworkers**, median **102 board cards** (IQR 100–104, 63 comments), **50 docs** (median **5,453 words** vs. median **206-word** handoff note), **405 chat messages** (IQR 399–410), **12 MRs** (28 review notes), **50 runtime artifacts**, and exactly **8 progress-gated notifications** per task |
| **Requirement Distribution** | **2,712 requirements** total (16–32 per task, median 28 scored facts): **2,217 (82%) coworker-only** (median 23 distributed across median 6 owners; exactly 6 in 79 tasks) and **495** in public static records (median 5) |

**Single-Source Bidirectional Binding and Paired Oracle-Spec Generation**: During task construction, each instance compiles a three-way mapping `requirement_links/NNN.json` (`requirement ↔ owner/static source & discovery path ↔ exact F2P/P2P test nodes`), from which a complete static requirements specification (**`Oracle-Spec`**) is generated against the exact same executable contract. Release engineering is equally disciplined: `release/MANIFEST.json` and `FILES.sha256` lock versions, baseline commits, image digests, and test nodes, paired with one-command dual verification checks—`./cowork control NNN base` (asserting 0% F2P and 100% P2P on baseline) and `./cowork control NNN gold` (asserting 100% F2P and 100% P2P on the gold patch).

## 3. Experimental Setup, Full Results, and In-Depth Attribution

### 3.1 Eleven-Model Main Leaderboard and Interaction Behavior (Tables 2 & 9)

All 11 frontier models were evaluated at max effort with an 8-hour per-task budget across all 101 tasks (GPT-6 Astra used the Codex scaffold; the other 10 models used Claude Code; all runs shared `GPT-5.6 Terra` high as the coworker model):

| Model | Pooled F2P (%) | Pooled P2P (%) | Task Pass Rate (%) | Median Coworker Msgs | Median Tool Calls | Median Wall Time (h) | Coworker Req Acquired (%) | All Reqs Acquired (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude-Opus-5.5** | **63.84** | 93.24 | 6.93 | 22 | 213 | 5.01 | 64.2 | 70.7 |
| **GPT-6 Astra** | 62.91 | 89.15 | **7.92** | 18.5 | 182 | 3.00 | **67.8** | **75.3** |
| Seed Evolving | 39.09 | 94.48 | 0.99 | 9 | 503 | 4.46 | 44.3 | 50.6 |
| Qwen3.8-Max | 35.70 | 91.80 | 0.00 | 6 | 696 | 8.00 | 46.9 | 56.6 |
| GLM 5.3 | 31.27 | 87.72 | 0.99 | 21 | 785 | 2.46 | 58.8 | 66.3 |
| Qwen3.8-Flash | 30.70 | 93.40 | 0.00 | 10 | 902 | 5.53 | 40.1 | 51.0 |
| DeepSeek V4.1 Flash | 28.20 | 94.30 | 0.00 | 4.5 | 1,603 | 8.00 | 26.1 | 39.5 |
| Kimi K3 | 27.08 | 84.88 | 0.99 | 8 | 301 | 1.41 | 33.1 | 45.2 |
| GLM 5.2 | 24.40 | **95.20** | 0.00 | 5 | 361 | 2.06 | 20.4 | 35.0 |
| Seed 2.1 Pro | 21.01 | 81.85 | 0.00 | 8 | 229 | 2.50 | 24.7 | 36.7 |
| DeepSeek V4 Pro | 13.04 | 90.21 | 0.00 | 0 | 150 | 0.90 | 1.8 | 23.9 |

Three sharp empirical takeaways stand out:
1. **Two-Tier Chasm and the "Partial Progress vs. Full Delivery" Gap**: Claude-Opus-5.5 and GPT-6 Astra lead the remaining 9 models by over 23 percentage points (~63% vs. $\le 39\%$ F2P), yet even the top tier finishes all requirements cleanly on only **6.93% / 7.92%** of tasks while the other 9 sit at 0%–0.99%.
2. **Requirement Acquisition Drives Delivery; Brute-Force Tool Volume Does Not**: Across all 11 models, coworker requirement acquisition correlates at Spearman **$\rho = 0.94$** with F2P, whereas raw tool-call count has essentially zero correlation (**$\rho = 0.08$**)—for instance, DeepSeek V4.1 Flash hits the full 8-hour wall with **1,603** median tool calls yet sends just 4.5 messages, acquires 26.1% of coworker requirements, and scores 28.20% F2P; DeepSeek V4 Pro sends a median of **0** coworker messages (classic "passive spec executor" inertia), acquiring just 1.8%. Conversely, **starting the first code edit earlier ($\rho = -0.62$)** and **engaging coworkers proactively ($\rho = 0.71$)** correlate strongly with F2P, while piling up static workplace queries shows slightly negative correlation ($\rho = -0.10 / -0.17$).
3. **Massive Long-Horizon Token Load**: Across 9 models with token telemetry, Claude-Opus-5.5 processes a median of **47.57M input tokens** (without compaction) and GPT-6 Astra **20.32M input tokens**, underscoring the compute cost of sustained context retention.

### 3.2 Paired Oracle-Spec Ablation: Why Full Upfront Specs Still Leave Pass Rates Unchanged (Table 3)

| Model | F2P: CoWork → Oracle (Gain) | P2P: CoWork → Oracle (Gain) | Pass Rate: CoWork → Oracle (Gain) |
| :--- | :---: | :---: | :---: |
| **Seed Evolving** | 39.09% → 55.76% (**+16.67 pp**) | 94.48% → 89.50% (**-4.98 pp**) | 0.99% → 0.99% (**+0.00 pp**) |
| **GPT-6 Astra** | 62.91% → 78.84% (**+15.93 pp**) | 89.15% → 91.81% (**+2.66 pp**) | 7.92% → 7.92% (**+0.00 pp**) |

This paired control is the paper's cleanest empirical centerpiece: providing complete specs upfront lifts F2P by ~**16 percentage points** for both models (cleanly quantifying the real organizational coordination tax), yet **strict task pass rates remain frozen at +0.00 pp**—and Seed Evolving's larger patch surface actually triggers a **-4.98 pp** P2P regression drop! Even with zero information-discovery friction, shipping coherent, regression-free changes across 60 files and ~3,000 lines remains a deeply unsaturated engineering challenge.

### 3.3 End-to-End Requirement Funnel Diagnostics for Claude-Opus-5.5 and Stratified Performance

Tracing all 101 trajectories of top-ranked Claude-Opus-5.5 (Section 6.3 and Appendix F) exposes four systematic failure links even after finding the right coworker:
- **Reaching the Right Person Does Not Mean Extracting Every Requirement**: First-contact owner targeting hits **93.3%** (ask rate 80.4%, unread disclosures just 0.2%), yet out of 2,176 coworker requirements only **64%** are acquired—16% are asked without satisfying unlock prerequisites, **17% occur when the agent contacts the right owner yet forgets to raise other cards owned by that same person**, and only 3% stem from never contacting the owner;
- **Widespread Abandonment of Deferred Threads**: Among 450 coworker-deferred threads, 297 receive follow-up (205 unlocked) while **153 are abandoned completely**—despite a median **7.1 hours** of remaining budget at first deferral and a median **3.4 hours** of continued work afterward (e.g., PostCSS `row 014` declaring completion after `CSS-227` is deferred a second time, with all 16 failing nodes tied to un-unlocked specs);
- **56% of Failures Occur After Acquiring the Spec**: F2P pass rate is **68.8%** for acquired requirements vs. **49.8%** for unacquired ones (paired within-task mean delta **+21.3 pp**), yet across all failing linked F2P nodes, **56% fail during implementation (`implement`)** after full exposure, 42% at `ask`, and only 2% at `discovery` (e.g., `carapace-bin` `row 001` acquiring 25/25 requirements yet failing 22/35 tests);
- **Premature Stopping, Overclaimed Completion, and Illegal Test Edits**: 49 runs halt early with unresolved open items (48 voluntary stops leave a median **2.8 hours** unused); **255 of 826 (31%)** requirements self-reported as complete in `SOLUTION.md` fail private grading (e.g., `HotswapAgent` `row 021` claiming completion while its own notes list 8 open TODOs); and across 94 tasks explicitly forbidding modifications to existing tests, **15 patches illegally edited or deleted legacy test source code**.
- **Language & Domain Stratification (Table 8)**: Claude-Opus-5.5 excels in Web & Frontend (75.8% F2P, 4 full passes) and C++/C#/Java/Kotlin (72.3%, 4 full passes), while struggling most in **Games & Graphics (48.9%, 0 full passes)** and **Go/Rust (56.5%, 0 full passes despite 72.6% coworker requirement acquisition)**—highlighting high implementation barriers in strongly typed systems and graphics codebases.

### 3.4 Limitations and Boundaries

1. **Single Coworker Simulator Dependency**: All 11 models interact with rule-governed coworkers rendered by a single model (`GPT-5.6 Terra` high); although deterministic rule gating curbs behavioral drift, it is not identical to open-ended human engineers and no ablation swaps the coworker backbone;
2. **Model-Scaffold Coupling**: Evaluation follows vendor-recommended harnesses (Codex for GPT-6 Astra; Claude Code for the other 10 models), coupling base model reasoning with harness orchestration strategies;
3. **High Cost and Infrastructure Footprint**: 8-hour per-task budgets, 20M–48M median input tokens, and 221 container images (with tasks 039 and 093 further requiring host root controller, systemd, cgroup v2, and runc) impose steep compute and ops barriers to full replication.

## Takeaways for Benchmark & Dataset Construction (Builder)

### Rebuild Multi-Turn Interactive Environments via "Deterministic State-Machine Disclosure + LLM NL Rendering"

- **Paper Anchor**: Addressing Seshadri et al. (2026)'s warning that unconstrained LLM user simulators are unreliable proxies, SWE-CoWork refuses to dump hidden specs into a coworker's system prompt; instead, hard-coded environment rules control ownership, prerequisite evidence checks, single-topic turns, deferral/follow-up state machines, 8 workspace-gated progress notifications, and committed disclosure logs, confining the LLM strictly to phrasing allowed facts.
- **Actionable Builder Design**: Whenever constructing multi-turn clarification, human-agent coworking, support/ops, or digital-employee benchmarks, adopt a **two-layer state-machine + renderer architecture**:
  1. Model every hidden constraint as a structured state node `(fact_id, owner_id, prerequisite_predicate, deferral_policy, state ∈ {locked, deferred, disclosed})`;
  2. Only when an agent addresses the authorized owner with required evidence (or completes mandated follow-up turns) does the deterministic environment append that fact to `allowed_facts` for the role LLM to verbalize;
  3. Enforce strict read-only permissions (private channels hidden, historical tickets immutable) behind standardized MCP contracts, eliminating premature leakage and hallucination while producing unambiguous machine-readable event logs.
- **Scope & Pitfalls**: Overly rigid rules can trigger false negatives (explicitly tracked in `mechanisms.md` as `owner_unavailable`—valid inquiries rejected because a keyword or card ID missed a brittle trigger). Pair hard structural keys (owner ID, card ID) with lightweight semantic matching and smoke-test every hidden requirement with strong agents pre-release to verify valid unlock paths exist.

### Adopt Paired "Interactive vs. Oracle-Spec" Co-Generation as an Anti-Toy-Task Probe

- **Paper Anchor**: SWE-CoWork compiles both the underspecified organizational variant (CoWork) and a complete static specification (Oracle-Spec) from the exact same F2P/P2P test contract, proving in Table 3 that even with full specs upfront, frontier models still face a 21%–44% F2P gap and only 0.99%–7.92% full-task pass rates.
- **Actionable Builder Design**: For any benchmark targeting information seeking, requirement clarification, or retrieval-augmented execution, **co-generate paired interactive and Oracle-Spec variants by default**, locked to the identical runtime and grading tests:
  1. Benchmark frontier models on Oracle-Spec before release: if Oracle-Spec easily clears 95%+, the underlying engineering task has collapsed into a pure "guess-the-hidden-fact" trivia game;
  2. If CoWork scores nearly identically to Oracle-Spec, your information distribution or clarification friction is too weak and agents are succeeding from priors;
  3. Aim for SWE-CoWork's dual headroom: 15–20 pp of genuine coordination/discovery difficulty atop 20%+ of hard execution complexity.
- **Scope & Pitfalls**: Both variants must compile automatically from one Single Source of Truth (`requirement_links`). Never hand-maintain separate spec documents and coworker fact sheets, or silent specification drift will poison paired ablations.

### Craft High-Signal Workplace Corpora Using "Verifiably Resolvable Conflicts" and "Balanced Cross-Task Scale"

- **Paper Anchor**: SWE-CoWork weaves five realistic conflict types (late evidence, Revision 3 superseding drafts, mislabeled run-ID terminal pastes, 4 distractor projects + canceled cards, fragmented ownership) while holding corpus volume tightly uniform across all 101 tasks (26 people, 100–104 cards, 48–52 docs, 399–410 messages, 8 progress notifications).
- **Actionable Builder Design**: When creating multi-document, long-context, or enterprise knowledge-base tasks, avoid inflating length with random web scrapes or unstructured noise. Enforce two construction standards:
  1. **Verifiable resolution anchor on every trap**: Superseded drafts must pair with explicit versioned published revisions; pasted logs must retain cross-checkable run IDs or commit hashes; canceled tickets must preserve status history—guaranteeing a rigorous senior engineer can deduce the unique answer 100% deterministically;
  2. **Balanced background scale across tasks**: Match headcount, distractor projects, document count, and message volume within narrow bands so score variance reflects task skill rather than accidental search-pool size differences, while explicitly scoping out distractor projects in the handoff memo.
- **Scope & Pitfalls**: Overly uniform fixed templates (always exactly 26 people, 8 progress notifications, predictable card prefixes) risk gaming by benchmark-overfitted agents; future versions should introduce controlled jitter around target means and diverse organizational topologies.

### Break Single-Patch Saturation with Cumulative Multi-PR Upgrades, Multilingual Repos, and Strict Production-Code Accounting

- **Paper Anchor**: Moving beyond saturated single-issue patches, SWE-CoWork bundles interrelated changes into milestone-scale upgrades (median 60 production files, 2,955 added production lines, 28 behavioral facts, 32 test nodes) across 11 languages and 12 domains, and uses fine-grained regex classifiers in `patch_rules.py` to exclude tests, docs, lockfiles, vendored, generated, and fixture files when reporting production-code size.
- **Actionable Builder Design**: Upgrade task granularity from atomic PRs to **Milestone/Release cumulative upgrade packages** combining interdependent new features, backward-compatibility constraints, and regression guards across non-Python ecosystems (Go/Rust, C++/C#/Java/Kotlin, JS/TS, PHP/Ruby—note Table 8's 0% full-pass rates in Go/Rust and Games/Graphics). Reuse `patch_rules.py`-style asset classifiers during filtering so 5,000-line `package-lock.json` diffs never masquerade as deep code complexity.
- **Scope & Pitfalls**: Large cumulative upgrades entail steep container and evaluation costs (8h budgets, 221 images, occasional cgroup v2/runc requirements). Follow [SWE-Gym](./swe-gym.md)'s Lite paradigm by shipping a curated fast-iteration subset (e.g., 20–30 representative tasks or 2-hour sub-tasks) alongside the full anti-saturation leaderboard.

### Ship Tamper-Proof Releases via `FILES.sha256`, Digest-Pinned Images, and `control base/gold` CI Gates

- **Paper Anchor**: `TokenWave-AI/swe-cowork-bench` exemplifies release engineering: all 221 images pinned by SHA256 digest, directory integrity hashed in `FILES.sha256`, automated `./cowork control NNN base/gold` verification of baseline failure and gold pass, and non-root container execution accessing the workplace strictly over stdio MCP without host ground-truth exposure.
- **Actionable Builder Design**: Embed a **three-step hard CI gate** into every executable dataset pipeline:
  1. `base` gate: unmodified baseline must reproducibly satisfy `F2P == 0%` and `P2P == 100%` (confirming clean environments and genuine defect presence);
  2. `gold` gate: reference patch in a clean container must reproducibly satisfy `F2P == 100%` and `P2P == 100%` (proving deterministic solvability);
  3. Immutable artifact locking: pin every base image by digest (never `:latest`), record package hashes in `MANIFEST.json`, and run automated `doctor` and single-task `smoke` checks prior to benchmark runs.
- **Scope & Pitfalls**: Digest pinning and privileged host kernel requirements (systemd, cgroup v2) can impede portability across heterogeneous clusters; eliminate privileged kernel dependencies during image design wherever possible, and tag unavoidable exceptions explicitly in `MANIFEST.json` to enable capability-based scheduling.

## References & Provenance

- Paper: [arXiv:2611.20218 — SWE-CoWork: Benchmarking Coding Agents as Digital Employees in Organizations](https://arxiv.org/abs/2611.20218)
- Official repository & evaluation kit: [TokenWave-AI/swe-cowork-bench](https://github.com/TokenWave-AI/swe-cowork-bench)
- Project page: [tokenwave-ai.github.io/swe-cowork-page](https://tokenwave-ai.github.io/swe-cowork-page)
- Dataset: [Hugging Face — Tokenwave-AI/swe-cowork](https://huggingface.co/datasets/Tokenwave-AI/swe-cowork)
- Source collection table: [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
- Verification scope: Verified directly against the full arXiv `2611.20218` HTML (Sections 1–7, Tables 1–10, and Appendices A–H), official repository `README.md`, and `eval-kit/analysis/cowork-skill` files (`definitions.md`, `rubric.md`, `evidence-rules.md`, `mechanisms.md`, and `patch_rules.py`).
