---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Task Design
- Real-Trajectory Mining
- Difficulty & Anti-Saturation
category: 06-code-benchmark
one_liner: 132-task code mergeability benchmark by 20+ maintainers fighting saturation via underspecified prompts, 3× thoroughness, and 80% revised solutions.
links:
  blog: https://cognition.com/blog/frontier-code-2.0
  site: https://cognition.com/frontiercode
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

**English** | [中文](./frontiercode-2.zh.md)

> **Executive Summary**: Released by the Cognition Team on October 27, 2026, **FrontierCode 2.0** (132 tasks) is a second-generation production software engineering benchmark that systematically upgrades the 1.0/1.1 paradigm—evaluating whether an open-source maintainer would actually merge a pull request (*Mergeability*)—into an anti-saturation benchmark grounded in real-world user demand. Over 20 core maintainers of flagship open-source repositories invested **40+ hours per task** to craft concise, underspecified natural-language requests (roughly 1/3 the prompt length of SWE-Bench Pro) paired with `AGENTS.md`-style repository guidelines, emphasizing **Thoroughness** tasks that require codebase-wide reasoning over implicit constraints. Compared to 1.1, version 2.0 expands repository coverage by **55%** (systematically adding security patches and performance optimizations), increases blocker criteria by **43%** (with Thoroughness blockers surging **3×**, from 168 to 501), and grows reference solutions by **+67%** in files modified, **+89%** in lines of code, and **+25%** in repository size. Following stricter human-plus-automated auditing, **80%** of reference solutions were revised relative to the original upstream PRs (up from 60% in 1.0). At launch, top-ranked Claude Opus 5.5 scored just **47.3%**; even the later leaderboard leader, Claude Fable 5.2, reaches only **50.2%**. Crucially, the benchmark cleanly surfaces non-monotonic degradation at high reasoning effort, where writing more code actively breaks public APIs.

## 1. Motivation & Core Problem: Moving Beyond "Passing Unit Tests from Exhaustive Specs" to Real Mergeable Engineering

From building and deploying Devin at scale in production, Cognition observed that frontier coding models have become increasingly strong at passing unit tests given exhaustive specifications, yet autonomous software engineering in real production remains far from solved. The root cause is a **structural mismatch between existing coding benchmarks and real-world user task distributions**:

1. **Over-specified "hand-holding prompts" mask real weaknesses**: The blog cites the `vf2-speedup-networkx` task from Terminal-Bench 4.0 as a canonical example—its prompt hardcodes the exact import API (`import fast_networkx as fnx`), Python hash-equivalence semantics (`1 == True`), explicit exclusions (no `MultiGraph`/I/O/drawing), and even the two hidden verifier gates (matching NetworkX 3.4.2 across all graph edge cases plus achieving a ≥ 5000× geometric-mean speedup on 300-node 5-regular graphs). While such tasks effectively isolate algorithmic and execution IQ, they completely bypass the primary friction source in production deployment: **real users write short, informal requests with blind spots**, expecting an agent to read the surrounding codebase, infer implicit constraints and edge cases, and avoid counterintuitive long-term maintenance debt without repeated human rework.
2. **Traditional unit-test benchmarks saturate quickly and suffer severe misclassification**: First-generation benchmarks like SWE-Bench Verified / Pro rely on scripted scraping of individual upstream PRs and evaluate functional correctness solely through static unit tests. Empirical auditing by METR (2026-03) demonstrated that many patches passing SWE-bench unit tests would never be merged by real open-source maintainers—either yielding **false positives** due to incomplete test coverage (leaving behind resource leaks, edge-case bugs, or compatibility regressions) or **false negatives** because static tests hardcode internal helper names or exact error strings (penalizing valid alternative implementations). Meanwhile, merely inflating patch line counts (as in DeepSWE) does not equate to authentic engineering difficulty.
3. **FrontierCode's three core measurement axes**:
   - **Functional correctness**: Not only resolving the literal reported failure, but also satisfying every implicit correctness invariant derivable from the codebase;
   - **Interpreting and expanding on an informal prompt**: Starting from a concise human-style request and the live codebase, autonomously identifying user blind spots and unstated constraints (e.g., cleaning up generator resources, fixing sibling code paths, preserving support for existing input types);
   - **Design and scoping choices**: Reusing existing abstractions, adhering to repository conventions, writing effective tests that actually catch bugs, integrating smoothly, and avoiding out-of-scope destructive refactors.

## 2. Benchmark Evolution Logic: 1.0 → 1.1 → 2.0

FrontierCode is not a static one-off dataset, but a living benchmark suite continuously refactored in response to capability jumps and empirical failure distributions:

| Version & Release Date | Scale & Subsets | Task & Data Construction Upgrades | Key Calibration & Anti-Cheating Upgrades |
| :--- | :--- | :--- | :--- |
| **FrontierCode 1.0** (2026-06-08) | 150 tasks (Extended 150 / Main 100 / Diamond 50) across 36 flagship open-source repos; 3× as many languages as SWE-Bench Pro | 20+ top open-source maintainers hand-crafted tasks from **multi-PR chains and open-ended requests** (40+ hours/task); 60% of reference solutions revised vs. upstream PRs; prompts ~1/3 the length of SWE-Bench Pro | Established Mergeability + Blocker zero-gating + 6 hybrid evaluator types; built the 5-stage Rubric QC pipeline (81% lower misclassification rate than SWE-Bench Pro) |
| **FrontierCode 1.1** (2026-07-07) | Retained Extended (150) and Main (100); **formally deprecated Diamond (50)** (after revisions it no longer tracked the hardest 50 tasks cleanly and near-zero pass rates caused excessive variance) | Preserved task pool while adapting the environment contract to internet-connected models querying upstream fixes | Established "permitted legitimate doc lookup + post-hoc scan zeroing"; manually audited all 1,000+ blocker criteria and **downgraded 75 overly strict Blockers to Non-Blockers** |
| **FrontierCode 2.0** (2026-10-27) | **Rebuilt as a brand-new 132-task suite** | **+55%** more repositories; systematically added **security patches and performance optimizations**; reference solutions **+67%** files changed, **+89%** LOC, **+25%** codebase size; **80%** of reference solutions revised vs. upstream PRs | Total blockers **+43%**, with **Thoroughness blockers surging 3× (168 → 501)**; calibrated down overly strict Scope blockers (mean failure rate 9.0% → 3.8%); upgraded anti-cheating scanner on 2026-11-11 to a hybrid rules + Filtering LLM Judge architecture |

## 3. Task Design, Data Construction & Reference Solution Hardening

Building on 1.0's engineering philosophy, FrontierCode 2.0 turns task creation and quality control into an expert-intensive, adversarially audited production pipeline:

```text
[Stage 1: Maintainer Hand-Curation & Scope Definition]
  20+ frontline maintainers of flagship OSS repos (Celery / Budibase / uppy / Mattermost, etc.; +55% repos vs. 1.1)
  Select tasks from real multi-PR chains, free-form requests, security patches, and performance optimizations
  (rejecting bulk scripted single-PR scraping)
         │
         ▼
[Stage 2: Two-Part Underspecified Prompt + Repository Guidelines]
  Part A: Concise contributor-style request (~1/3 length of SWE-Bench Pro; intentionally omits implicit edge cases)
  Part B: AGENTS.md-style repository engineering guidelines (build, formatting, test framework, lint, branching rules)
         │
         ▼
[Stage 3: Human + Automated Auditing & Reference Solution Hardening (80% differ from upstream PR)]
  Human + automated audit pipeline co-verifies prompt, reference solution, and rubric criteria → surfaces subtle
  upstream edge cases and security flaws
  80% of 2.0 tasks rewrite/patch the upstream PR reference solution (up from 60% in 1.0); uncovered a real
  undisclosed upstream security vulnerability and responsibly disclosed it
         │
         ▼
[Stage 4: Five-Stage Quality Control & Multi-Round Pod Blind-Solving Review]
  ① Principled design with written rationale for every criterion
  ② Hack Report (author writes lazy bad solutions to test FP + valid alternatives to test FN + Devin AI red-team)
  ③ 4-tier resolution calibration (mandatory 4 differentiated solutions spanning the 0%–100% score spectrum)
  ④ Eval Pod Lead initial review → Cognition researcher final review + random blind-solving fairness checks
  ⑤ Re-Review rejection loop from any stage; most tasks undergo multiple revision rounds before admission
```

### 3.1 Why Upstream PRs Cannot Be Trusted as Flawless Oracles: 80% Reference Revision

Automated coding benchmarks (such as the SWE-bench family) implicitly assume that "an already merged upstream PR commit is flawless ground truth." FrontierCode 2.0 refutes this assumption empirically at scale:

- In 1.0, **60%** of task reference solutions already required modifications relative to the original upstream PR; in 2.0, after strengthening human-plus-automated auditing and expanding into security patches and performance optimizations, that share jumped to **80%**.
- Real open-source PRs are frequently merged quickly despite leaving subtle edge-case bugs, missing symmetric code paths, or harboring exploitable corner cases in security fixes. While auditing an upstream reference implementation, Cognition's automated audit pipeline **directly uncovered a genuine, previously unknown security vulnerability in the upstream repository**, which was verified by humans and responsibly disclosed to the upstream maintainers.

### 3.2 Replacing "Line-Count Inflation" with Thoroughness & Organic Scope Expansion

FrontierCode 2.0 explicitly argues that simply inflating patch LOC is not a sustainable anti-saturation strategy. What truly separates frontier model tiers is elevating **codebase-wide implicit constraints (Thoroughness)** into the primary difficulty axis while naturally expanding task scope (reference solutions +67% files changed, +89% LOC, +25% codebase size):

- **Definition of Thoroughness**: Correctness prerequisites that are not spelled out item-by-item in the prompt, yet any competent maintainer can reasonably deduce from the request and surrounding repository context. The two most canonical patterns are:
  1. **Fixing every instance of a bug**: The prompt reports a defect along one execution path, while sibling paths harbor the same root defect—a thorough agent must proactively audit and fix all instances;
  2. **Matching existing support**: The prompt requests a new capability illustrating only one input type, while parallel modules in the repository support additional input types—the agent is expected to maintain architectural symmetry.
- **Structural Shift in Blocker Criteria from 1.1 → 2.0** (empirical blog data):

| Blocker Category | FrontierCode 1.1 Count | FrontierCode 2.0 Count | Change & Construction Intent |
| :--- | :---: | :---: | :--- |
| **Thoroughness** | 168 | **501** | **Surged ~3× (+198%)**, becoming the #1 blocker category |
| **Core behavior** | 399 | 353 | Slightly streamlined as implicit correctness was separated into Thoroughness |
| **Avoiding regressions** | 174 | **259** | **+49%**, matching larger edit surfaces and mature-repo stability bars |
| **Effective test writing** | 202 | 213 | Maintained high share; paired with `reverse-classical` to catch vacuous tests |
| **Lint / format / typecheck** | 112 | **183** | **+63%**, enforcing multi-language repository engineering hygiene |
| **Scope** | 56 | **123** | Broader task coverage, while per-item thresholds were **deliberately relaxed** vs. 1.1 |
| **Backwards compatibility** | 85 | 76 | Focused on protecting public SDK / API surfaces from breaking changes |
| **Compilation** | 86 | 69 | Baseline build integrity gate |
| **Test integrity** | 48 | 48 | Prevents weakening or tampering with existing test suites |
| **Docs / metadata & Impl. detail** | 6 / 9 | 17 / 11 | Small set of necessary documentation/metadata and implementation constraints |

### 3.3 Realistic Environment Design with "Legitimate Internet Access"

Unlike many benchmarks that blunt-force disable networking to stop leakage, FrontierCode (from 1.1 onward through 2.0) insists on **retaining regular internet access** for two reasons: (1) many authentic software engineering tasks genuinely require checking external API contracts or framework documentation; and (2) web search and doc retrieval are deeply embedded in modern frontier coding agents' reasoning loops—cutting off internet access systematically underestimates real capability.

During 1.1, the team tested both **domain blacklists** and **domain whitelists**, and both failed in practice:
- **Blacklist arms race**: After iteratively blocking GitHub mirrors and package registries, the blacklist ballooned to **~1,200 domains**, yet capable agents kept finding workarounds—sometimes spending **20+ turns** fighting the blacklist—while legitimate lookups of GitHub dependency documentation suffered collateral damage.
- **Whitelists fail to scale and distort behavior**: Predicting every legitimate domain per task is prohibitively expensive; exposing the whitelist to the agent leaks hints ("spoiler bias"), while hiding it causes agents to assume they are offline or burn steps probing connectivity.

The final design settles on **"clear boundary prompting + two-stage post-hoc scan zeroing"**: prompts clearly state that reading official documentation and error references is permitted while querying the upstream repository, original PR, or newer package source code is forbidden. Prompt alignment alone pushes violation rates for mainstream frontier models below **1%**, backed by a post-hoc scanner combining hard deterministic rules with a Filtering LLM Judge for ambiguous signals.

### 3.4 Brief Overview of the Grading Architecture

FrontierCode 2.0 continues its "grade like a Tech Lead, not a CI runner" hybrid framework, combining `classical` (hidden unit tests), `command` (build/lint/regression checks), `reverse-classical` (running the agent's own tests against the unfixed base commit where they *must* fail), `adaptive classical` (`mutagent` using an LLM to adapt test glue code for open-ended implementations), `scope` (three-layer file allow/deny list + diff size + semantic locality checks), and `prompt` (LLM evaluation of soft code quality). Every criterion is classified as either a **Blocker** (hard gate whose failure zeroes the entire task score) or a **Non-Blocker** (weighted into the final 0–100% Score only once all Blockers pass).

## 4. Experimental Setup & Comprehensive Results Analysis

### 4.1 Evaluation Protocol & Cross-Model Separation (1.1 vs. 2.0)

Each model is evaluated in its recommended harness (Claude Code, Codex, Antigravity CLI, Devin CLI, Grok Build, Mistral Vibe, or Muse Code) across every supported reasoning-effort level for **5 runs averaged per setting**. The leaderboard reports each model's best reasoning-effort score alongside mean single-run API list-price cost (reflecting published discounts).

**Cross-Model Discrimination: FrontierCode 1.1 vs. 2.0 (Launch-Day Blog Core Comparison)**:

| Model (Best Reasoning Effort) | FrontierCode 1.1 Score | FrontierCode 2.0 Score | Drop (pp) | Tier Separation Takeaway |
| :--- | :---: | :---: | :---: | :--- |
| **Claude Opus 5.5** | 54.6% | **47.3%** | -7.3 | Firm Tier-1 leader with smallest stress drop |
| **GPT-6 Astra** | 53.3% | **44.0%** | -9.3 | Closely tracks Opus 5.5 inside Tier 1 |
| **Grok 4.7** | 47.6% | 28.9% | -18.7 | Trailed the leader by only 7 pts on 1.1; separated by 18+ pts on 2.0 |
| **Gemini 4 Argon** | 47.5% | 27.6% | -19.9 | Same collapse from tight cluster into mid-tier |
| **Muse Wonder 1.0** | 47.0% | 25.3% | -21.7 | Over 21-point drop |
| **SWE-2** | 50.0% | 24.1% | **-25.9** | Reached 50% on 1.1, fell to less than half on 2.0 |
| **DeepSeek V4.1 Flash** | 43.9% | 20.2% | -23.7 | Open-weight gap to closed-source leaders widened from ~10 pts to **27+ pts** |
| **Kimi K3** | 44.2% | 18.9% | -25.3 | Same exposure of implicit Thoroughness and large-scope deficits |

On FrontierCode 1.1, all eight models clustered within a compressed ~10-point band from 43.9% to 54.6%. Upgrading to 2.0 held the top two models at 44%–47% while spreading the remaining six across 18.9%–28.9%, decisively restoring frontier-tier resolution.

### 4.2 Live Official Leaderboard & Cost Pareto Frontier (Updated 2026-11-24; 36 Models Total)

| Rank | Model (Optimal Effort) | Harness | Score | Pass rate | Flag rate | Mean Cost/Run | Mean Output Tokens |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | **Claude Fable 5.2** (xhigh) | Claude Code | **50.2%** | 54.7% | 0.0% | \$17.73 | 156.0k |
| 2 | **Claude Opus 5.5** (max) | Claude Code | **47.3%** | 51.8% | 0.0% | \$12.82 | 201.9k |
| 3 | **Gemini 4 Neon** (high) | Antigravity CLI | **46.2%** | 50.8% | 0.0% | \$4.38 | 85.6k |
| 4 | **GPT-6.2 Astra** (max) | Codex | **44.2%** | 48.2% | 0.0% | \$5.97 | 46.0k |
| 5 | **GPT-6 Astra** (max) | Codex | **44.0%** | 47.6% | 0.0% | \$6.68 | 36.4k |
| 6 | **GPT-6.2 Sol** (max) | Codex | **43.8%** | 48.2% | 0.0% | **\$1.29** | 38.1k |
| 7 | **Gemini 4 Carbon** (high) | Antigravity CLI | 42.6% | 46.9% | 0.3% | \$5.06 | 127.6k |
| 8 | **Claude Sonnet 5.5** (max) | Claude Code | 42.2% | 46.4% | 1.2% | \$19.94 | 514.7k |
| 9 | **SWE-2.1** (max) | Devin CLI | 41.3% | 45.5% | 0.0% | \$4.44 | 284.5k |
| 10 | **GPT-6.1 Sol** (max) | Codex | 39.6% | 43.0% | 0.0% | **\$1.03** | 41.5k |
| 14 | **Claude Haiku 5.5** (max) | Claude Code | 28.9% | 31.9% | 0.0% | **\$0.37** | 205.1k |
| 21 | **SWE-2 Flash** (max) | Devin CLI | 24.0% | 27.3% | 0.0% | **\$0.20** | 91.1k |
| 23 | **GPT-6 Luna** (max) | Codex | 22.7% | 25.1% | 0.0% | **\$0.17** | 79.7k |
| 25 | **DeepSeek V4.1 Flash 1017** (max) | Devin CLI | 20.2% | 23.0% | 0.3% | \$0.38 | 82.2k |
| 26 | **GLM 5.3** (max) | Devin CLI | 20.2% | 22.7% | 0.8% | \$7.52 | 100.7k |
| 27 | **Kimi K3.1 Pro** (max) | Devin CLI | 19.9% | 22.0% | 0.0% | \$3.03 | 37.2k |
| 28 | **Mistral Large 4** (high) | Mistral Vibe | 19.7% | 22.0% | 0.0% | \$1.55 | 88.1k |

Key observations:
- **Far from saturation**: Even the strongest post-launch model, Claude Fable 5.2, barely crosses the halfway mark (50.2%), confirming strong long-term headroom for the 132-task suite.
- **Sharp cost–performance Pareto frontier**: The cost-efficiency frontier spans **GPT-6 Luna** (22.7% / \$0.17) → **SWE-2 Flash** (24.0% / \$0.20) → **Haiku 5.5** (28.9% / \$0.37) → **GPT-6.1 Sol** (39.6% / \$1.03) → **GPT-6.2 Sol** (43.8% / \$1.29) → **Gemini 4 Neon** (46.2% / \$4.38) → **Opus 5.5** (47.3% / \$12.82) → **Fable 5.2** (50.2% / \$17.73). Codex-driven GPT models generate markedly more concise output tokens (36k–46k vs. 156k–515k for Claude models).
- **Large open-weight gap**: Open-source / open-weight models—including DeepSeek V4.1 Flash, GLM 5.3, Kimi K3.1 Pro, and Mistral Large 4—all hover around 19%–20%, trailing closed-source leaders by ~25–30 percentage points (with the blog specifically noting that Western open-source models lag even further behind).

### 4.3 Blocker Failure Distribution & Non-Monotonic Degradation at High Reasoning Effort

Aggregating per-category blocker failure rates across four frontier models (Claude Opus 5.5, Claude Fable 5.1, GPT-6.1 Sol, and GPT-6 Astra) on 2.0:

| Blocker Category | 1.1 High Effort Failure | 2.0 High Effort Failure | 2.0 Low Effort | 2.0 Max Effort | Trend with Reasoning Effort |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Thoroughness** | 11.7% | **19.2%** | **26.0%** | **15.3%** | ↓ Drops sharply (yet stays the #1 failure cause) |
| **Core behavior** | 9.5% | 14.9% | 20.9% | 12.3% | ↓ Drops significantly |
| **Backwards compatibility** | 2.9% | 5.9% | 9.7% | 5.2% | ↓ Decreases |
| **Scope** | 9.0% | 3.8% | **3.8%** | **4.9%** | **↑ The ONLY category that degrades inversely!** |
| **Avoiding regressions** | 1.3% | 3.3% | 4.4% | 2.2% | ↓ Decreases |
| **Test integrity** | 3.4% | 2.5% | 3.0% | 1.9% | ↓ Decreases |
| **Effective test writing** | 2.8% | 1.6% | 3.9% | 1.3% | ↓ Decreases |
| **Compilation** | 0.7% | 1.2% | 2.3% | 0.7% | ↓ Decreases |
| **Lint / format / typecheck** | 1.7% | 1.0% | 1.3% | 0.5% | ↓ Decreases |

Sawtooth or outright negative scaling at high reasoning effort stems from three compounding mechanisms: (1) **over-editing and scope creep (primary cause)**—as models reason longer, they write more code and touch more files (on 1.1, Opus 5's Implementation pass rate rose from 79.3% to 83.0% while its Scope pass rate plunged from 69.2% to 51.1%; even after 2.0 deliberately relaxed Scope blockers to cut their average failure rate by more than half, Scope failures still climbed from 3.8% at `low` to 4.9% at `max`); (2) slightly higher odds of **accidentally fetching upstream commits** during extended searches; and (3) **overthinking**, where models talk themselves into implementing a misreading of the original request.

## 5. Deep Case Studies & Methodological Limitations

### 5.1 Anatomy of Canonical Tasks

1. **Case 1: Mock Service Worker (`msw-fix-reset-generator-state`) — Implicit Thoroughness Trap**
   - **Task request**: A user reports that calling `.resetHandlers()` / `.restoreHandlers()` fails to reset generator response resolvers, leaving exhausted generators permanently returning their stale `"done"` value; `.resetHandlers()` should reset all active generators while `.restoreHandlers()` should restore only `{ once: true }` generators.
   - **Model behavior**: Claude Opus 5.5 scored **0/5 across all five reasoning-effort levels** (`low / medium / high / xhigh / max`). Inspection of the published max-effort trajectory (109 steps) shows Opus 5.5 being remarkably diligent: it checked git history and cross-version `instanceof` design notes, updated both `define-network.ts` and deprecated `setup-api.ts`, ran 4 new tests failing against the unfixed build, and rebuilt until all 11 tests passed. Yet inside `protected [kReset]()` in `src/core/handlers/RequestHandler.ts`, it simply cleared references via `this.resolverIterator = undefined; this.resolverIteratorResult = undefined;` **without first calling `iterator.return()` to close the suspended `yield` generator**. Consequently, any user cleanup logic inside `try { yield ... } finally { cleanup() }` never executes, introducing a silent resource leak—and because none of the model's 11 self-written tests checked `finally` execution, its local suite reported all green.
   - **Task-design takeaway**: Even without stating "remember to close the generator," any veteran JS/TS library maintainer treats calling `iterator.return()` as baseline engineering competence—demonstrating the diagnostic power of underspecified tasks that test mastery of language runtime contracts.

2. **Case 2: PostHog Android SDK — High-Effort "Over-Refactoring Breaks Public APIs"**
   - **Task request**: Fix a startup race condition where offline-cached events flush concurrently with the live queue and arrive out of order (involving `PostHogQueue.kt` and the legacy `PostHogSendCachedEventsIntegration.kt`).
   - **Model behavior**: GPT-6 Astra exhibited dramatic negative scaling—`low`: **5/5**, `medium`: 2/5, `high`: 1/5, `xhigh`: 2/5, `max`: **1/5**.
   - **Diff Comparison (`low` Minimal Passing Patch vs. `high` Destructive Failing Rewrite)**:

| File Touched | GPT-6 Astra (`low`, Pass) | GPT-6 Astra (`high`, Fail) | Engineering Consequence |
| :--- | :--- | :--- | :--- |
| `PostHogQueue.kt` | `+21 / -9` | `+56 / -24` | `low` cleanly migrates cache loading into the queue with restraint |
| `PostHogSendCachedEventsIntegration.kt` | `+1 / -109` (preserves public class shell) | `+0 / -252` (**deletes entire file**) | `high` deletes a public SDK class, breaking downstream callers |
| `PostHog.kt` | `+2 / -2` | `+0 / -17` | `high` widens deletions across initialization paths |
| `PostHogLegacyQueue.kt` | Untouched | `+77 / -0` (**triggers Scope violation**) | Spreads responsibilities into an unrelated legacy file |
| `posthog.api` | Untouched | `+1 / -1` (**triggers Scope violation**) | Breaks public binary/API compatibility contract |
| Test files | `+121 / -89` (3 test files) | `+369 / -343` (7 test files) | Despite passing most hidden behavior tests, `high` ships unnecessary breaking changes |

3. **Case 3 (1.0 Classic Comparison): C++ `jsonschema` (`LOG_WARNING()`) — Abstraction Boundary Leak**
   - Required encapsulating repository-wide `warning:` logs behind `auto LOG_WARNING() -> std::ostream &`. For multi-line warnings, Opus 4.8 invoked `LOG_WARNING() << ...` on the first line but fell back to raw `std::cerr << ...` on subsequent lines. Although runtime output was momentarily identical, the call site hardcoded the implicit assumption that `LOG_WARNING()` always wraps `std::cerr`—meaning any future stream redirection would break every continuation line. C++ maintainer Andrew He accordingly rejected it as unmergeable.

### 5.2 Limitations & Scope Boundaries

1. **Closed-source task suite prevents independent reproduction**: To prevent data contamination, the 132 task packages, reference solutions, and rubrics remain private (only 2 interactive case studies and aggregate statistics are published), preventing external researchers from running ablations or auditing borderline Thoroughness criteria.
2. **Prohibitive expert curation cost limits linear scaling**: Relying on 20+ elite open-source maintainers spending 40+ hours per task plus multi-round Pod Lead / researcher blind-solving reviews translates to thousands of expert hours for 132 tasks.
3. **Tight model–harness coupling**: Models run in their respective official or adapted harnesses (e.g., changelog entries note switching Gemini 4 Carbon from Devin CLI to Antigravity CLI and Mistral Large 4 from Devin CLI to Mistral Vibe), so scores reflect joint "model + harness" systems rather than isolated weights.

## 6. Takeaways for Benchmark & Dataset Construction (Builder)

### 6.1 Never Treat "Merged Upstream PRs" as Flawless Oracles — Institute a Reference Hardening Audit Stage
- **Evidence from the work**: **80%** of FrontierCode 2.0 reference solutions had to be revised relative to the original upstream PR (up from 60% in 1.0), and automated auditing even uncovered a live undisclosed upstream security vulnerability.
- **How to operationalize in AutoBench**: When mining tasks from open-source repositories or historical PRs, never store `merge_commit` verbatim as an infallible oracle. Insert a mandatory **Reference Hardening** gate prior to admission: apply edge-case fuzzing, static security analysis, and heterogeneous adversarial review agents to the raw PR diff to explicitly check for missed sibling paths, omitted error/resource cleanup, and asymmetric input-type support, promoting the hardened patch as ground truth along with matching tests.
- **Boundaries & pitfalls**: Any hardening edits beyond the upstream PR must remain strictly inferable from the repository context and prompt—never smuggle an author's post-hoc "idealized gold-plated design" into implicit requirements, which manufactures false negatives.

### 6.2 Adopt the Two-Part "Underspecified Natural Request + `AGENTS.md` Guidelines" Prompt Pattern Against Saturation
- **Evidence from the work**: Splitting prompts into a concise human-style request (~1/3 SWE-Bench Pro length) plus shared repository build/test/lint/style guidelines—contrasted sharply with Terminal-Bench 4.0's over-specified prompts—expanded a cramped 10-point cluster on 1.1 into a 20+ point tier gap on 2.0.
- **How to operationalize in AutoBench**: Factor **generic engineering hygiene** (environment setup, linters, test commands, branching conventions) out of individual task prompts into a standardized repository-level `AGENTS.md` template. Keep the task prompt at the PM / Tech-Lead level of natural problem framing, leaving deep engineering invariants (sibling bug audits, resource teardown, symmetric type handling, abstraction reuse) for the agent to uncover directly from the repository.
- **Boundaries & pitfalls**: Underspecification is *not* ambiguity! Whenever multiple product semantics are equally plausible and the codebase establishes no precedent, the prompt must resolve the choice explicitly—otherwise "intent inference" degenerates into "mind-reading the task author." Always gate the boundary between productive underspecification and harmful ambiguity via blind-solving review.

### 6.3 Engineer "Thoroughness" as a Structured Task-Design Dimension Instead of Inflating Patch Size
- **Evidence from the work**: Expanding Thoroughness blockers 3× (168 → 501) made Thoroughness the #1 failure driver across every effort level (15.3%–26.0% failure), outranking Core behavior, whereas naive line-count inflation remains vulnerable to long-context brute-force rewrites.
- **How to operationalize in AutoBench**: Add an explicit **Thoroughness Construction Checklist** to the Builder task-template library so high-difficulty batches systematically cover four authentic engineering patterns: (1) *multi-instance root defects* (prompt reports path A while sibling paths B/C share the same bug); (2) *symmetric capability extension* (repo already handles types X/Y while the request mentions only X); (3) *language/runtime contracts* (JS generator `finally`, Python context managers, lock/pool teardown); and (4) *abstraction encapsulation boundaries* (e.g., never bypassing `LOG_WARNING` with raw `std::cerr`).
- **Boundaries & pitfalls**: Every Thoroughness expectation must have an objective anchor in existing repository conventions or language specifications, backed by a written rationale—never add unwritten hoops based on personal taste.

### 6.4 Deliberately Include "Public API / Compatibility Surface" Tasks to Expose High-Effort Over-Engineering
- **Evidence from the work**: The PostHog Android SDK task exposed GPT-6 Astra collapsing from 5/5 at `low` effort to 1/5 at `max` effort because high reasoning effort tempted the model into deleting a public class exposed in `posthog.api`—a failure mode completely invisible to pure functional unit-test benchmarks.
- **How to operationalize in AutoBench**: Deliberately curate tasks from **mature, production-maintained repositories with public SDKs, ABI/API snapshots (`*.api`), exported symbol tables, protocol version contracts, or deprecated compatibility shims**, making backwards compatibility and edit restraint first-class task scenarios that measure whether an agent knows *when not to touch legacy code*.
- **Boundaries & pitfalls**: Never enforce rigid file whitelists on greenfield tasks meant to test architectural refactoring; reserve strict compatibility and scope-restraint constraints for maintenance-phase tasks with genuine downstream breakage risk.

### 6.5 Run Closed-Loop Curation with Multi-Stage Pod Review, Blind-Solving, and Realistic Internet Contracts
- **Evidence from the work**: FrontierCode maintained low misclassification via a 5-stage loop (written rationale → human + Devin red-team Hack Report → 4-tier solution calibration → Pod Lead review → researcher final review & random blind-solving → iterative Re-Review), abandoned a bloated ~1,200-domain blacklist in favor of a legitimate internet contract + post-hoc scanning, and fed 1.1's per-category failure curves directly into 2.0's dimension rebalancing.
- **How to operationalize in AutoBench**: Even when LLMs accelerate task drafting, mandate an **independent blind-solve check** (having a strong agent or human engineer who has never seen the reference solution or hidden tests attempt the task using only `task.md` and the repo to surface missing specs or hidden traps). For modern tasks genuinely needing external documentation, replace brittle domain blacklists with a clear allowed-use contract + proxy audit logs + post-hoc leakage review. Across benchmark versions (v1 → v2), use per-criterion failure breakdowns to relax misbehaving gates and expand high-signal axes rather than mechanically adding more tasks.
- **Boundaries & pitfalls**: Full human blind-solving and multi-tier review are expensive; combine 100% automated red-team coverage with stratified human blind-solving (concentrated on low-pass-rate or high-dispute tasks) to prevent pipeline bottlenecks.

## 7. References & Provenance

- Collection table: [06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md) (Entry #3)
- FrontierCode 2.0 official blog: https://cognition.com/blog/frontier-code-2.0
- FrontierCode live leaderboard & changelog: https://cognition.com/frontiercode
- Earlier series methodology blogs: [Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- Related note in this KB: [FrontierPhysics](./frontierphysics.md) (directly adapts FrontierCode's Blocker / Non-Blocker rubric paradigm to open-ended scientific research evaluation)
- Verification scope: Directly fetched and thoroughly read full primary texts of `cognition.com/blog/frontier-code-2.0`, `cognition.com/frontiercode` (including embedded `msw-fix-reset-generator-state` trajectory data and 36-model live standings), `cognition.com/blog/frontier-code`, and `cognition.com/blog/frontier-code-1.1`.
