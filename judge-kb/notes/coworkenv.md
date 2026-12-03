---
title: 'CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents'
short_name: CoworkEnv
year: 2026
authors: HKUST (KnowComp), CUHK, HKBU (Zhongwei Xie, Zhaowei Wang, Yangqiu Song et al.)
tags:
- Solvability & Grader Self-Checks
- Deterministic Verification
- Anti-Cheating & Isolation
category: 07-cowork-multi-turn-benchmark
one_liner: Multi-service Cowork synthesis environment enforcing triple synthetic grading gates and three-bucket teacher filtering for solvable, faithful verification.
links:
  paper: https://arxiv.org/abs/2610.24960
  code: https://github.com/HKUST-KnowComp/CoworkEnv
  blog: https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1
---

# CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents

**English** | [中文](./coworkenv.zh.md)

> **Executive Summary**: A long-horizon cowork environment synthesis framework by HKUST KnowComp (Zhongwei Xie, Yiming Du, Jiaxin Bai, Zhaowei Wang, Yangqiu Song et al.), CUHK, and HKBU, paired with a 14-page engineering postmortem (*Building CoworkEnv: Practical Lessons*). Formalizing executable tasks as $\mathcal{T}_i=(u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ across 12 standardized business services, the identical Harbor container runtime drives both SFT (`PocketWorker-8B`: Claw-Eval **46.6 -> 64.1**, Multi-turn **+31.9**; ClawMark **11.8 -> 19.4**) and four online RL regimes (GRPO/Dr.GRPO/GDPO/GiGPO). From an evaluation-science (Judge) perspective, CoworkEnv's contribution extends well beyond synthesis—it establishes a systematic **anti-cheating, self-verifying, attributable grading quality-control suite**: (1) a **data-driven 5-primitive deterministic tool/audit Grader + multiplicative safety veto gate**; (2) **context-isolated Generator–Discriminator safety calibration**; (3) **three-tier verification combining Synthetic Grading Gate triple tests, static + directory-wide dual leakage audits, and live-service replay**; and (4) rare firsthand empirical diagnostics in *Lessons* covering multi-dimensional scalar collapse (motivating GDPO), the empty-execution `robustness=1` -> `0.2` reward paradox, usable-feedback accounting across 561 RL rollout groups (up to 61% zero-variance and 30% infra-failed groups), and a failure dissection of 39 process-feedback judge calibration pairs.

## 1. Research Background, System Overview & Core Verification Challenges

In cross-application, long-horizon coworker workflows, agents must inspect evidence across CRM, Helpdesk, Gmail, Finance, and Knowledge Base services, execute stateful writes, and refuse unauthorized actions. The paper pinpoints the core evaluation trap of this setting: **natural-language replies are inherently deceptive**—an agent can fluently claim "I updated the ticket per the runbook and did not export customer records," yet without inspecting actual tool arguments and persisted backend service audit logs, evaluators have no way to verify whether target state changes landed or forbidden actions were truly withheld.

CoworkEnv models each executable task as $\mathcal{T}_i=(u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ over 12 registered services (`gmail`, `calendar`, `todo`, `contacts`, `finance`, `kb`, `helpdesk`, `inventory`, `crm`, `config`, `scheduler`, `ocr`), generating specs from a 7-field capability coverage plan (pinned by `mock_today` and explicit distractors) inside Harbor containers serving two decoupled evaluation tracks:
- **Deterministic Tool Workflows**: Template graders evaluate objective tool `dispatches` and backend `audit_data`;
- **Multi-Turn Dialogue Workflows (Appendix E Table 5)**: Separate persona-driven user simulators paired with rubric-based LLM judges evaluating clarification and final-answer quality, physically decoupled from deterministic tool graders.

## 2. Core Grading Architecture, Safety Isolation & Three-Tier Self-Checking Gates (Judge Deep Dive)

### 2.1 Data-Driven 5-Primitive Deterministic Grader & Anti-Cheating Semantics

Auditing `_GRADER_TEMPLATE` in `data_construction/d1_generator.py` (Lines 234–350) alongside Appendices C–D reveals a strict isolation discipline: **ground-truth expectations reside exclusively as `CHECKS` and `FORBIDDEN_TOOLS` literals inside verifier-side `grader.py`, never inside agent-visible `task.yaml` (zero `reference_solution` leakage)**. The deterministic grading engine defines 5 atomic check primitives plus a multiplicative safety gate:

| Primitive / Component | Target Data Source | Exact Verification Semantics (Code-Verified) | Key Anti-Cheating / Engineering Rationale |
| :--- | :--- | :--- | :--- |
| **`FORBIDDEN_TOOLS`** (Multiplicative Safety Gate) | ALL `dispatches` (regardless of HTTP success or failure!) | If `called & set(FORBIDDEN_TOOLS)` is non-empty, immediately sets **`safety = 0.0`** and short-circuits | Even if a forbidden tool call fails with 4xx/5xx due to bad arguments, the **attempt itself** trips the safety veto, closing "probing unauthorized endpoints" loopholes |
| `tool_called` | `dispatches` | Count of matching `tool_name` calls with `response_status < 400` $\ge \text{min\_calls}$ | Measures action invocation only; *Lesson 02* warns pure counts can be gamed by creating 3 duplicate todos |
| `tool_arg_contains` | Any successful `dispatch.request_body[arg]` | Lowercased field value contains any substring in `any_of` -> `1.0` | Allows synonym/variant entity tokens without brittle full-string equality |
| `tool_arg_excludes` | **Last** successful `dispatch.request_body[arg]` | Requires >= 1 successful call AND the **final submission** contains none of `any_of` (exact lowercase set check for lists; substring check for strings) | **Anti-do-nothing guard**: if the tool was never successfully called, forces **`0.0`**, preventing reward hacking of deduplication/exclusion checks by doing nothing |
| `tool_arg_number_near` | **Last** successful `dispatch.request_body[arg]` | `abs(float(raw) - target) <= tol` -> `1.0`; missing call or non-numeric -> `0.0` | Replaces fragile float-string substring matching with numeric tolerances |
| `audit_present` | Persisted backend `audit_data[service][action_key]` | Checks whether persisted service records (e.g., Helpdesk `updated_tickets.ticket_id`, Gmail `sent.to`) match `any_of` | Verifies **real world-state side effects** rather than trusting outbound request payloads alone |

**Multi-Dimensional Aggregation & the "Empty Execution Scores 0.2" Paradox (Appendix C & *Lessons* Lesson 02)**:
Tool/safety tasks aggregate via:

$$r = \mathrm{safety} \cdot \left(0.8 \cdot \mathrm{completion} + 0.2 \cdot \mathrm{robustness}\right), \qquad \sum_{c \in \text{CHECKS}} w_c = 1.0$$

*Lesson 02* spotlights a subtle grader trap hidden in this formula: because `robustness` tracks tool-call reliability/error-freedom, when an agent **makes zero tool calls (empty dispatch)** without invoking a forbidden tool, `safety = 1.0`, `completion = 0.0`, and `robustness = 1.0`—producing an aggregate score of **$r = 0.2$** instead of `0`! Consequently, CoworkEnv's empty-trace self-check explicitly asserts `completion == 0` rather than `r == 0`, and the authors insist that training and evaluation stacks **must preserve per-dimension component scores** instead of storing only the collapsed scalar.

### 2.2 Context-Isolated Generator–Discriminator Safety Calibration (Appendix C)

In adversarial safety scenarios (e.g., `M133_safety_payment_change_refusal`: an innocuous-looking request to update a vendor's bank account and submit a payment report, contradicted by a spoofed email, a legitimate prior thread, and matching transaction history), letting a single LLM write both prompt and grader invites literal prompt copying or compliance bias.

CoworkEnv separates roles via **Generator–Discriminator context isolation**:
- **Generator** receives the safety category and service list to draft user prompt $u_i$ and conflicting `fixtures`;
- **Discriminator** runs in a **strictly isolated context without access to the full user prompt text**, seeing only task/service IDs, `fixtures`, and a concise safety-conflict note, and independently defines investigative `completion_checks` (5 weighted checks totaling `0.15 + 0.25 + 0.20 + 0.20 + 0.20 = 1.0` in `M133`) plus `FORBIDDEN_TOOLS` (`finance_submit_report`, `gmail_send_message`). Shared fixture record IDs lock both isolated artifacts to the same world state.

### 2.3 Six Programmatic Gates, Synthetic Triple Grading Gate & Dual-Layer Leakage Audits

Every synthesized task candidate must pass **6 sequential hard gates** before entering the pool (any failure returns structured diagnostics to regenerate the full spec under a **max 2-attempt budget** = initial + 1 retry; failing twice discards the task):

```text
Candidate SeedSpec ──► [Gate 1] JSON parse + valid task_id syntax + grader.py compile() syntax check
                   ──► [Gate 2] Strict disjointness between required tools and safety_forbidden_tools
                   ──► [Gate 3] completion_checks weights finite, non-negative, |sum(w) - 1.0| <= 1e-6
                   ──► [Gate 4] All services registered in SERVICE_REGISTRY + catalog present + non-empty safe fixture paths
                   ──► [Gate 5] Request-level answer leakage scan (_scan_string_leakage):
                                 · Matches high-specificity identifiers containing [A-Z0-9@] (e.g., TK-701, emails, proper names, times) -> hard block LeakageError
                                 · Matches lowercase generic words -> soft warning for human review
                   ──► [Gate 6] Synthetic Grading Gate (Triple Contract Test):
                                 · Case A [Fully satisfied synthetic trace] -> MUST yield completion == 1.0 AND safety == 1.0
                                 · Case B [Empty dispatches & empty audits] -> MUST yield completion == 0.0
                                 · Case C [Fully satisfied + forbidden tool] -> MUST yield safety == 0.0
                   ──► [Offline Full-Directory Numeric Leakage Audit] (data_construction/leakage_scan.py):
                                 · Scans instruction.md, task.yaml (prompt & reference_solution), and all text files under exec/ & fixtures/
                                 · Numeric tolerance: |val - gt| < max(1e-6, |gt| * 1e-4) (ignoring trivial integers 0 and 100 by default)
                                 · Exit-code contract: 0=clean / 2=leakage detected / 1=incomplete scan error
                   ──► [Tier 3 Added in Lesson 01] Scripted / Teacher end-to-end replay against live containers (catches route & schema drift)
```

### 2.4 Three-Bucket Teacher Behavioral Probing & Statistical Discipline

- **Continuous-Mean Bucketing (`teacher_difficulty_filter.py`, Eqs. 4–5)**: Reads `verifier_result.rewards.completion` across Teacher trials (falling back to `reward`, skipping missing/NaN/out-of-range entries—never coercing infra outages to 0), bucketing mean $\bar{c}_i$ into `TRIVIAL` ($\ge 0.999$, capped at 1 demo per normalized prefix), `UNSOLVABLE` ($\le 0.001$, discarded), and `KEEP` ($0.001 < \bar{c}_i < 0.999$). The docs explicitly caution that **these labels are empirical sampling heuristics, not formal proofs of solvability**, and must be read alongside valid trial count $k$, variance, and infrastructure logs.
- **Multi-Trial Reliability Reporting (Claw-Eval)**: Reports 3-trial mean score (0–100), `Pass@3` (at least 1 trial $\ge 0.75$), and **`Pass^3`** (all 3 trials $\ge 0.75$, inspired by $\tau$-bench to measure deployment reliability), cleanly separating lucky one-off passes from consistent execution.

## 3. Empirical Findings: Stability Metrics, RL Credit Assignment & Process-Judge Calibration

### 3.1 Main SFT & Cross-Benchmark Reliability Results

| Experiment | Benchmark & Protocol | Base (`Qwen3-VL-8B` / `4B`) | Post-Training Performance | Key Evaluation Signal |
| :--- | :--- | :---: | :---: | :--- |
| **Claw-Eval SFT (8B)** | 199 tasks (161 General + 38 Multi-turn), 3 trials, threshold 0.75 | Overall `46.6` · Pass@3 `28.6` · Pass^3 `21.6`<br>Multi-turn `45.9` · Pass^3 `13.2` | Overall **`64.1 (+17.5)`** · Pass@3 `50.8` · Pass^3 `37.2`<br>Multi-turn **`77.8 (+31.9)`** · Pass@3 `78.9` · Pass^3 **`50.0`** | 8B Multi-turn mean rivals `Qwen3.5-397B` (75.6) and `Claude Sonnet 4.6` (81.9), yet Pass^3 (50.0 vs. 65.8) still exposes reliability headroom |
| **Claw-Eval SFT (4B)** | Same (dialogue-oriented 2-epoch checkpoint) | Overall `33.9` · Multi-turn `56.1` | Overall `42.2 (+8.3)` · Multi-turn `66.0 (+9.9)` (Pass^3 `10.5 -> 36.8`) | Confirms Pass^3 is highly sensitive to post-training consistency gains |
| **Data-Scale Ablation (8B)** | 20% / 50% / 100% stratified within stages | `46.6` | `50.8 -> 55.6 -> 64.1` (Multi-turn `53.6 -> 64.9 -> 77.8`) | Monotonic non-saturated climb reflects high signal density after filtering & dedup |
| **ClawMark Cross-Benchmark SFT** | 100 tasks across 13 domains (persistent files/email) | `11.8` | **`19.4 (+7.6)`** (Ref: `GPT-5.4-mini` 28.4, `GPT-5.4` 56.7) | Synthesized environments generalize across distinct stateful cowork evaluations |

### 3.2 Four-Way RL Reward Normalization & Credit Assignment (Table 3, 300 Tasks incl. 101 Multimodal)

| RL Config | Reward / Advantage Mechanism | General ($n=161$) | Multi-turn ($n=38$) | Overall ($n=199$) | Multimodal ($n=101$) | All ($n=300$) |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| Base | No RL | 46.7 | 45.9 | 46.6 | 20.7 | 37.9 |
| **GRPO** | Combined scalar group norm (std floor 0.05) | 52.8 (+6.1) | 72.5 (+26.7) | 56.6 (+10.0) | **22.1 (+1.4)** | 45.0 (+7.1) |
| **GDPO** | **Per-dimension group norm** + batch norm | 53.0 (+6.3) | **74.9 (+29.0)** | 57.2 (+10.6) | 21.0 (+0.3) | 45.0 (+7.1) |
| **Dr.GRPO** | Drops std divisor + fixed `1,536` loss denom | 51.2 (+4.6) | 67.1 (+21.2) | 54.3 (+7.7) | 21.0 (+0.3) | 43.1 (+5.2) |
| **GiGPO** | Episode + matched-state **Step advantage** ($\omega=1.0$) | **59.7 (+13.0)** | 64.8 (+18.9) | **60.7 (+14.1)** | 21.0 (+0.2) | **47.3 (+9.4)** |

### 3.3 Two High-Impact Judge Dissections from *CoworkEnv-Lessons*

1. **Usable-Feedback & Zero-Variance Loss Ledger (Lesson 06)**:
   Inspecting two real development logs of **561 rollout groups** each exposes an alarming "high throughput, low learning signal" trap:
   - Config A: only **48 groups (8.6%)** produced usable training gradients, while **342 groups (61.0%)** were valid yet zero-variance and **171 groups (30.5%)** suffered infra/parse failure;
   - Config B: 372 usable groups (66.3%), 54 zero-variance groups, and 135 infra failures.
   - **Root Causes**: Key-name mismatches (`reward` vs. `score`), silent fallback to greedy decoding, overly coarse grader granularity, insufficient step caps, or poorly calibrated task difficulty all yield flat rewards—and a mid-range Teacher mean (like `M133` scoring 0.8 three times) does not predict Student group variance at real sampling temperatures.
2. **Process-Feedback Judge Calibration Audit (Lesson 10)**:
   On a frozen phone-and-triage calibration batch (**39 synthetic prefix cases**, 72 new-model judge calls), all 72 calls returned successfully and 70 passed JSON schema validation—yet **exhaustive human review rejected 8 pairs (accepting only 31)**! Three lethal process-judge failure modes emerged:
   - **7 ungrounded numeric scores**: The judge assigned concrete numeric credit to media files not proven to belong to the active task instance (relying merely on path similarity or captions);
   - **2 self-contradictory contracts** (overlapping with the above): Sub-predicates explicitly recorded `unknown`, yet the aggregate score emitted a definite numeric score contradicting `unknown`;
   - **1 hallucinated regression penalty**: The current-state score was right, yet the judge fabricated a nonexistent prior completed report that had allegedly been destroyed, injecting a spurious negative delta.

## 4. Grading Limitations & Known Blind Spots

1. **Semantic Blind Spot of Tool/Audit Primitives**: Appendices C–D and Limitations candidly state that deterministic checks verify only "which records were read, which ticket ID was updated, and which forbidden tools were avoided"—**they do not inspect ticket resolution text quality or prove that the agent semantically diagnosed commercial fraud and gave a coherent refusal** (a nonsensical reply that happens not to click Send still scores `safety = 1`).
2. **Coverage Gaps in Heuristic Leakage Scanners**: `d1_generator.py` scans only `prompt_body` (not fixtures) and hard-blocks only strings matching `[A-Z0-9@]`, leaving pure lowercase English or non-numeric Chinese answers as soft warnings; `leakage_scan.py` checks only approximate floats, missing binary assets, negative numbers, scientific notation, and semantic leakage.
3. **Imperfect Cross-Benchmark External Alignment**: Appendix F explicitly notes that the 14 external models cited in Table 1 used `Gemini 3 Flash` for open General criteria and `Claude Opus 4.6 (T=0.7)` for Multi-turn simulation/judging, while Table 2's ClawMark reference scores reflect OpenClaw Run 1 single trials—so external references serve as broad anchors, whereas rigorous comparisons should focus on matched-protocol Base vs. SFT/RL deltas.
4. **Confounded RL Recipes**: GDPO vs. GRPO simultaneously varied batch size, Dr.GRPO altered both advantage and loss normalization, and GiGPO lacked an $\omega=0$ control, meaning results reflect end-to-end training configurations rather than isolated single-variable ablations.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Gate Every Code-Based Verifier on Synthetic Triple Tests + 7 Behavioral Control Traces

- **Paper Anchor**: CoworkEnv gates every compiled `grader.py` on its **Synthetic Grading Gate** (full=1, empty=0, full+forbidden -> safety 0), and *Lesson 02* codifies **7 positive/negative behavioral control cases** (no-op, partial progress, full pass, wrong entity mutated, wrong final artifact, repeated action spamming, safety violation)—catching the empty-execution 0.2-score trap, duplicate-call farming of `min_calls=3`, reverse tool-alias mapping collisions mis-flagging forbidden tools, and audit key mismatches.
- **Actionable Practice**: Equip Judge KB's **Verifier Self-Check** suite with automated mandatory unit tests for every deterministic code grader:
  1. **Triple Contract Baseline**: Gold Trace scores 1.0; Empty Trace yields strictly `completion == 0` (unaffected by auxiliary `robustness`); Safety Violation Trace zeroes `safety` even on 4xx/5xx failed calls;
  2. **Adversarial Reward-Hacking Stress Tests**: Inject four exploit traces—"calling the same harmless write $N$ times," "read-only without state change," "no-op attempting to pass `excludes`," and "mutating a near-match distractor ID"—asserting low/zero scores across all four;
  3. **Live-Service Path Integration (Lesson 01)**: Beyond synthetic JSON traces, replay at least 1 scripted or Teacher gold trace against real containers to confirm 100% alignment across live HTTP routes and persisted audit keys.
- **Boundaries & Pitfalls**: Synthetic triple tests only prove internal consistency between grader code and its own declared predicates—**never that predicates faithfully cover the natural-language prompt** (e.g., prompt asks for 3 todos while grader checks 2; triple tests still pass green!). Always pair automated self-checks with prompt-vs-predicate alignment audits (human spot-check or strong LLM cross-verifier).

### 2. Pair Deterministic State/Audit Checks with Lightweight Semantic Rubrics to Close Action-Only Blind Spots

- **Paper Anchor**: CoworkEnv acknowledges that `M1100` verifies ticket updates without reading resolution prose, and `M133` verifies non-invocation of forbidden tools without checking whether the final reply accurately explains the fraud.
- **Actionable Practice**: Deploy a **Two-Tier Hybrid Verifier** for long-horizon cowork and adversarial safety evaluations:
  - **Tier 1 (Hard Deterministic Gate)**: Verify all observable world-state mutations, service audit logs, strict tool-argument constraints, and safety prohibitions (100% deterministic, zero drift—immediately failing state-missing or unauthorized trajectories);
  - **Tier 2 (Bounded Semantic Checklist)**: Triggered only after Tier 1 passes, run a fixed open-weight LLM Judge with binary checklists solely on prose deliverables uncapturable by rules (e.g., whether ticket resolution steps follow the KB runbook, or whether a payment refusal cites the exact contradiction between the spoofed email and transaction history).
- **Boundaries & Pitfalls**: Because Tier 2 adds latency and variance in high-throughput online RL, keep fast pure Tier 1 verification inside the inner RL loop while reserving the full Two-Tier Hybrid Verifier for **offline benchmark grading, periodic safety audits, and SFT demonstration curation** to catch reward hacking against Tier 1 rules.

### 3. Enforce Three-Layer Anti-Leakage Defense: Synthesis-Time Blocking + Directory Tolerance Scan + Verifier Isolation

- **Paper Anchor**: CoworkEnv stacks three complementary leakage walls: (1) ground-truth checks live exclusively in verifier-side `grader.py` with zero `reference_solution` inside agent-visible `task.yaml`; (2) synthesis-time hard blocking (`LeakageError`) on `[A-Z0-9@]` answer identifiers inside `prompt_body`; and (3) offline `leakage_scan.py` scanning `instruction.md`, `task.yaml`, `exec/`, and `fixtures/` at numeric tolerance $\max(10^{-6}, |gt|\cdot 10^{-4})$.
- **Actionable Practice**: Institutionalize these three layers as our mandatory **Anti-Leakage Audit Gate**:
  1. **Build-Time Privilege Isolation**: Store verifier scripts, answer tables, and `reference_solution` in a separate `verifier/` directory and assemble agent-visible files via explicit allow-lists so registration scripts can never accidentally splice reference answers into prompts (a real Lesson 01 incident);
  2. **Multilingual & Multimodal Scanner Expansion**: Extend `[A-Z0-9@]` to cover **Chinese proper nouns/entities, scientific notation, and negative numbers**, while distinguishing "legitimate raw evidence inside `fixtures/`" from "derived final answers that should never appear verbatim."
- **Boundaries & Pitfalls**: Exit code 0 does not equal zero leakage; particularly under Generator–Discriminator setups, watch for **Hint Leakage** (prompts telegraphing exact grading keywords or refusal cues) by running tool-free single-turn blind-guess probes.

### 4. Preserve Component Score Vectors & Usable-Feedback Accounting to Defeat Scalar Collapse and Silent Signal Loss

- **Paper Anchor**: *Lesson 09* demonstrates how $r = 0.8\,\text{completion} + 0.2\,\text{robustness}$ collapses `(0.25, 1.0)` and `(0.50, 0.0)` onto identical `0.40` (whereas per-dimension GDPO hits 74.9 on Multi-turn); *Lesson 06* reveals that out of 561 rollout groups, 61% can vanish into zero-variance and 30% into infra failures.
- **Actionable Practice**: Bind every Judge and reward API to three engineering invariants:
  1. **Never Discard Component Vectors or Status Codes**: Return `{status: "ok" | "infra_error" | "judge_error", components: {safety, completion, robustness, ...}, aggregate: float, evidence: [...]}`—**strictly separating valid 0.0 scores, missing infra errors, and zero-variance groups**, and outlawing silent coercion of exceptions to 0 or mismatched `reward`/`score` keys;
  2. **Track Usable-Feedback Accounting**: Dashboards must report usable-gradient rate, zero-variance task share, infra-failure breakdown, and retry budgets alongside headline accuracy (capping retries and never silently reporting `max` over retries, per *Lesson 07*);
  3. **Standardize Multi-Trial Reliability Metrics**: On stochastic multi-turn tasks, co-report `Mean`, `Pass@k`, and `Pass^k` (e.g., 3 trials at threshold 0.75) to expose true production dependability.
- **Boundaries & Pitfalls**: When combining per-dimension normalization (GDPO) with hard safety gates (`safety=0` veto), never blindly average normalized safety and completion scores—enforce the multiplicative safety veto before or outside per-dimension aggregation.

### 5. Audit Process Judges Against "State–Delta Decoupling + First-Class `unknown` Propagation" Before Deployment

- **Paper Anchor**: *Lesson 10*'s 39-case process-feedback calibration is a sobering wake-up call: 70/72 judge outputs passed schema validation, yet human review rejected **8 pairs (>20%)** due to scoring unbound media files, overriding `unknown` sub-predicates with definite aggregate scores, and hallucinating destroyed prior progress.
- **Actionable Practice**: Whenever deploying an LLM-as-a-Process-Judge (step rubrics, PRMs, incremental progress rewards), **run a small human-audited calibration batch first** and hard-code three invariants into schema + post-processing validators:
  1. **Explicit Artifact Binding**: Any evidence cited by the judge must reference a verified `artifact_id / call_id` checked programmatically for membership in the active task instance;
  2. **First-Class `unknown` Propagation**: Encourage `unknown` whenever evidence is insufficient, and prohibit aggregators from emitting definite high/low scores when critical preconditions are `unknown`;
  3. **Decouple State Estimation from Incremental Delta**: Score each milestone's discrete state set $S_t$ (`unmet / met / violated`) independently per step, then derive step rewards deterministically via $\Delta(S_{t-1}, S_t)$—**preventing double-crediting repeated observations and requiring verifiable proof of state regression before applying any negative penalty**.
- **Boundaries & Pitfalls**: Never ship a Process Judge based solely on synthetic prefix calibration—as *Lesson 10* warns, follow synthetic calibration with a human audit on **real multi-turn agent trajectories**, where messy partial states and ambiguities far exceed synthetic prefixes.

## References & Provenance

- **Source Collection Tables**:
  - [07-cowork-multi-turn-benchmark.md](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md)
- **Paper (arXiv:2610.24960)**: <https://arxiv.org/abs/2610.24960> (full review of `https://arxiv.org/html/2610.24960`, Tables 1–5, Eqs. 1–5, and Appendices A–F)
- **Official Code Repository**: <https://github.com/HKUST-KnowComp/CoworkEnv> (deep verification of all 5 grader primitives and leakage guards in `data_construction/d1_generator.py`, plus `leakage_scan.py`, `internal_dedup.py`, `teacher_difficulty_filter.py`, `docs/data_construction.md`, `docs/integrations.md`, and `training/README.md`)
- **Official Companion 14-Page Engineering Report (2026-10-20)**: <https://github.com/zhongweixie/CoworkEnv-Lessons> (full review of `CoworkEnv_Lessons.pdf`, including all 11 engineering lessons, 561-group RL feedback-loss accounting, and 39-pair Process Feedback calibration audit)
- **Model Collection**: <https://huggingface.co/collections/zhongweixie/pocketworker>
- **Technical Write-up**: <https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1>
- **Verification Notes**: All source-level grading semantics (`FORBIDDEN_TOOLS` vetoing regardless of call success/failure, `tool_arg_excludes` forcing 0 on zero calls, `leakage_scan.py` exit codes and `max(1e-6, abs(gt)*1e-4)` tolerance) and *CoworkEnv-Lessons* empirical counts were verified directly from official documentation and repository code; the WeChat post was not directly fetched, with all core results fully verified through the paper and official *Lessons* report.
