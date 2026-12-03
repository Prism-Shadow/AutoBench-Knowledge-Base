---
title: 'Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning'
short_name: Agent World Model (AWM)
year: 2026
authors: Snowflake AI Research & UNC Chapel Hill (Zhaoyang Wang, Canwen Xu, Boyi Liu, Yite Wang, Siwei Han, Zhewei Yao, Huaxiu Yao, Yuxiong He)
tags:
- Deterministic Verification
- Judge Calibration & Alignment
- Solvability & Grader Self-Checks
category: 21-data-synthesis
one_liner: Hybrid verification paradigm combining SQLite state-diff forensics, step-level format gates, and a four-class LLM judge with reliability benchmarks.
links:
  paper: https://arxiv.org/abs/2602.10090
  code: https://github.com/Snowflake-Labs/agent-world-model
  dataset: https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K
---

# Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning

**English** | [中文](./agent-world-model.zh.md)

> **Executive Summary**: Agent World Model (AWM, Snowflake AI Research & UNC Chapel Hill, **ICML 2026**) does not merely synthesize 1,000 executable SQLite+FastAPI+MCP tool-use environments (`AgentWorldModel-1K`) at **\$0.57 per environment**—it delivers a highly persuasive controlled ablation and forensic analysis of a central Judge-engineering dilemma: **how to build high-SNR graders for imperfect synthetic environments**. Comparing **LLM-only trajectory judges**, **pure-code database diff verifiers (`--mode code`)**, and **Code-Augmented LLM-as-a-Judge (`--mode sql`)**, the paper shows that trajectory-only judging suffers rampant false positives when local tool calls succeed on the wrong entity, whereas brittle pure-code scripts trigger false negatives on idempotent actions or sporadic synthetic-environment flaws (~4% runtime errors). Feeding **read-only before/after SQLite state diffs plus explicit pass/fail criteria** into a four-class LLM judge (layered atop six step-level format early-stop gates) decisively dominates across Qwen3-4B / 8B / 14B and all three OOD benchmarks (BFCLv3, $\tau^2$-bench, MCP-Universe), achieving **95.5% pairwise agreement** and **Fleiss' $\kappa = 0.891$** across 5 repeated evaluations at roughly **\$1.80** per 1,024-rollout step.

## 1. Overview & Core Evaluation Paradox: Why Both Pure-Code and Pure-LLM Judges Fail

AWM addresses the scarcity of large-scale executable environments for online multi-turn agentic RL: starting from 100 web domains, its automated pipeline (`Scenario Expansion with CRUD filter + 0.85 dedup → 10 auth-free API-solvable tasks/scenario → SQLite DDL + seed data → two-stage API Spec + FastAPI/SQLAlchemy/MCP backend averaging 18.5 tables, 35.1 tools, 1,985 LOC → task verifiers`, with up to 5 error-summary repair rounds) generates 1,000 executable environments and 10,000 tasks, training high-transfer `Arctic-AWM-4B/8B/14B` across 526 environments at 1,024 concurrent instances per step.

Seen from a Judge and verifier perspective, however, scaling synthetic environments to the thousands immediately exposes an acute paradox: **even code-and-database-driven environments are inevitably imperfect at scale**. Manual inspection reveals **74%–83%** of AWM environments have at least one edge-case bug (44% missing null/boundary checks, 14% database constraint conflicts), and ~**4%** of online RL trajectories encounter internal server errors. Under these real-world conditions, both intuitive grading paradigms fail systematically:

1. **Pure-LLM Trajectory Judges (`LLM-only`) Suffer False Positives**: Inspecting only agent–tool transcripts without verifying underlying database state leaves the judge easily fooled by fabricated completion summaries or sequences where tools return `200 OK` while creating duplicate rows or modifying the wrong target entity.
2. **Pure-Code Deterministic Verifiers (`Code-only`) Suffer False Negatives**: As the authors emphasize, even hand-crafted benchmarks like WebArena, $\tau^2$-bench, and SWE-Bench needed repeated patching due to brittle hardcoded assertions. In synthetic environments, **idempotent operations** (where initial and final DB snapshots look identical), **regex misses on free-text query answers**, or **transient server quirks** cause rigid binary code scripts to wrongly assign zero credit—and cannot distinguish "agent mistake" from "environment crash."

## 2. AWM Hybrid Layered Verification & Automated Verifier Synthesis Stack

To combine **objective database-state forensics** with **contextual error-attribution resilience**, AWM's open-source implementation (`awm/core/verifier.py`, `awm/core/verify.py`, `awm/prompts.py`) builds a two-stage pipeline—step-level hard format gates + read-only terminal DB diff forensics + priority-ordered four-class judging—while releasing pure-code verifiers for controlled comparison:

```text
  Per-Step Online Rollout t (Two-Level MCP: list_tools + call_tool)
         │
         ▼
 ┌────────────────────────────────────────────────────────────────────────────┐
 │ Stage 1: Step-Level Rule Format Gate & Early Stopping (Appendix A.4)       │
 │  Rules 1–5 (Agent side): non-empty <think> / valid tool name / valid JSON  │
 │             schema args / call list_tools once on turn 1 / >=1 real call   │
 │             ──► Any violation: Format Error (r_t = -1.0) & immediate stop  │
 │  Rule 6 (Env side): MCP server timeout or 5xx internal error               │
 │             ──► Triggered: Environment Error (r_t = 0.0) & immediate stop  │
 └──────────────────────────────────┬─────────────────────────────────────────┘
                                    │ Normal termination (save initial.db & final.db)
                                    ▼
 ┌────────────────────────────────────────────────────────────────────────────┐
 │ Stage 2: Dual-Mode Terminal Grading (awm verify --mode sql | code)         │
 │  • Read-only guard: temporary os.chmod(db, 0o444) before executing script  │
 │                                                                            │
 │  [Recommended --mode sql: Code-Augmented LLM-as-a-Judge]                   │
 │   1) Auto-synthesized Python SQLite function diffs initial.db & final.db   │
 │      into structured JSON + natural-language success/failure_criteria      │
 │   2) GPT-5 judge audits trajectory + DB diff evidence (Fig. 22) under      │
 │      strict precedence: Completed (1.0) > Environment Error (0.0) >        │
 │      Agent Error (0.0) > Partially Completed (0.1) + confidence & evidence │
 │                                                                            │
 │  [Baseline --mode code: Pure-Code Verifier (gen_verifier.pure_code.jsonl)] │
 │   • Reads initial.db, final.db & final_answer (regex checks for queries)   │
 │   • Returns {"result": "complete"} (1.0) only if 100% certain, else 0.0    │
 └────────────────────────────────────────────────────────────────────────────┘
```

### 2.1 Verifier Synthesis Contract & Concrete Walkthrough (Figs. 21, 26–27)

During verifier synthesis (costing only **\$2.21 per 100 environments**), AWM feeds the scenario name, task statement, and **full initial database dump** to an LLM, generating a five-field JSON payload (`reasoning`, `python_code`, `function_name`, `success_criteria`, `failure_criteria`):

- **Mode A (`--mode sql`, Evidence-Extraction Script)**: Uses signature `verify_task(initial_db_path: str, final_db_path: str) -> dict`. For the Spotify task *"Search for 'Blinding Lights' by The Weeknd and save it to my existing playlist 'Driving Vibes'"* (Figs. 26–27), the synthesized script opens both SQLite snapshots read-only, joins `playlists`, `tracks`, `track_artists`, `artists`, and `playlist_tracks`, and outputs a crisp forensic JSON package: `playlist_exists`, `track_exists`, `playlist_tracks_before`, `playlist_tracks_after`, `newly_added_tracks`, and boolean `blinding_lights_added_to_playlist`. The script surfaces objective facts without issuing a brittle hard verdict.
- **Mode B (`--mode code`, Pure-Code Terminal Verifier)**: Defined by `CODE_VERIFICATION_USER_PROMPT` in `awm/prompts.py`, extending the signature to `verify_task_completion(initial_db_path, final_db_path, final_answer=None) -> dict` with defensive branching by task type: read-only queries cross-check regex-extracted fields from `final_answer` against database records; state-mutating tasks verify before/after inserts, updates, deletes, and field integrity; hybrid tasks check both. **It returns `"complete"` only when 100% certain; any exception, ambiguity, or partial completion returns `"others"`.**

### 2.2 Reward Shaping, Priority Arbitration & Three Classic Comparison Cases

Terminal four-class labels map to scalar RL rewards via:

$$R_\tau = \begin{cases} 1.0, & \text{if } \tau\ \text{is }\texttt{Completed}, \\ 0.1, & \text{if } \tau\ \text{is }\texttt{Partially Completed}, \\ 0.0, & \text{otherwise (\texttt{Agent Error} or \texttt{Environment Error}).} \end{cases}$$

Per-step reward $r_t$ assigns $-1.0$ immediately upon step-level format-error early stopping, broadcasts $R_\tau$ across action turns on normal completion, and assigns $0.0$ upon environment-fault early stopping. The judge prompt (Fig. 22) embeds two anti-misjudgment guardrails: (1) **explicit label precedence** (`Completed > Environment Error > Agent Error > Partially Completed`) preventing 5xx backend crashes from being blamed on the agent; and (2) an **explicit caveat that verifier scripts may return empty or imperfect outputs**, instructing the judge to synthesize both diff evidence and trajectory context carefully.

Three real case studies in Appendix B.4 illustrate how the hybrid judge suppresses both false negatives and false positives simultaneously:

| Case Study (Appendix B.4) | Ground-Truth Trajectory & DB Reality | LLM-only Behavior | Code-only Behavior | Code-Augmented LLM Judge Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Fig. 28: Clean Read-Only Query** | Agent correctly retrieves full auction bid history and summarizes accurately | May align, but lacks underlying numeric verification | Deterministically verifies aggregate stats and passes | Diff evidence and trajectory fully agree; robustly labels `Completed` |
| **Fig. 29: Env Quirk / Idempotent Action** | Agent validly creates a routine, yet an environment quirk / idempotent state leaves no visible DB snapshot diff | Sees success from trajectory alone | **False negative (wrongly scores 0)**—rigidly demands a DB mutation | Reviews full trajectory, recognizes idempotent success path, recovers `Completed` |
| **Fig. 30: Wrong-Entity Write (Duplicate Event)** | Ambiguous API misleads agent into creating a duplicate event and attaching a session to the wrong `event_id`; every tool call returns HTTP 200 | **False positive (wrongly awards full credit)**—fooled by unbroken "success" receipts | Sees original target event untouched; marks failure | Diff report exposes untouched target `event_id`; cleanly blocks the false positive |

## 3. Verifier Ablations, Judge Reliability Calibration & Environment Audits

Sections 5–6 and Appendix B deliver rigorous quantitative evidence across reward-signal ablations, step-format gates, repeated-eval judge reliability, and cross-family environment solvability audits:

### 3.1 Downstream RL Ablation Across Three Verification Paradigms (Table 9)

Holding the 526 training environments, GRPO hyperparameters, and 3 OOD benchmarks fixed while swapping solely the verifier among `LLM-only`, `Code-only`, and `Code-Augmented` (`--mode sql`):

| Model Scale | Verification Strategy | BFCLv3 Overall | $\tau^2$-bench Pass@1 | $\tau^2$-bench Pass@4 | MCP-Universe | Key Takeaway |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Qwen3-4B** | LLM-only | 51.92 | 15.65 | 35.97 | 6.70 | Ungrounded; 4B BFCLv3 drops below untrained Base (54.92) |
| | Code-only | 55.66 | 14.93 | 32.01 | 6.15 | False negatives hurt multi-turn learning; $\tau^2$ regresses |
| | **Code-Augmented** | **64.50** | **22.57** | **43.89** | **6.70** | Sweeps all metrics (beats Code-only on BFCLv3 by **+8.84 pp**) |
| **Qwen3-8B** | LLM-only | 55.46 | 26.44 | 52.52 | 10.62 | False positives drag down BFCLv3 gain |
| | Code-only | 60.00 | 29.59 | 52.88 | 5.59 | Severe MCP-Universe drop (below Base 6.70) |
| | **Code-Augmented** | **65.94** | **33.45** | **55.40** | **11.17** | Tops every benchmark (+**5.58 pp** over Code-only on MCP-Universe) |
| **Qwen3-14B** | LLM-only | 65.44 | 31.03 | 55.76 | 10.62 | Still trails hybrid by 4.7–8.0 pp at 14B |
| | Code-only | 65.04 | 29.50 | 53.60 | 8.38 | Falls below Base (36.69) on $\tau^2$-bench |
| | **Code-Augmented** | **70.18** | **39.03** | **57.19** | **12.29** | Best everywhere; GPT-5 judge costs only **\$1.80/step**, async non-blocking |

### 3.2 Step-Level Format Gate Efficacy & Cross-Model Judge Reliability (Appendix B.1 & Tables 10 / 13)

- **Step-Level Format Gate Ablation (Fig. 5)**: Disabling the six step-level format rules and early stopping leaves policy format error rates stubbornly **>20%** even past 50 RL steps and caps task completion **<40%**. Enabling them drives format errors rapidly toward zero and cuts **mean rollout wall-clock time by ~27%**. Candidly, the paper also flags a side effect: penalizing non-tool responses without abstention tasks slightly reduced 8B BFCLv3 hallucination/abstention accuracy from 76.42 to 70.80.
- **Cross-Model Judge Re-Evaluation Reliability (Table 13: 100 8B trajectories × 5 repeated runs)**:

| Label Granularity | Reliability Metric | GPT-5.1 | Claude-4.5-Sonnet | Qwen3.5-122B-A10B |
| :--- | :--- | :---: | :---: | :---: |
| **Binary (`Completed` vs. Others)**<br>(Primary RL reward signal) | Self-Consistency (all 5 agree $\uparrow$) | **90.8%** | 82.0% | 76.3% |
| | Pairwise Agreement ($\uparrow$) | **95.5%** | 91.8% | 88.1% |
| | Fleiss' $\kappa$ ($\uparrow$) | **0.891** | 0.826 | 0.728 |
| | Reward Flip Rate ($\downarrow$) | **9.2%** | 18.0% | 23.7% |
| **Four-Class (All Labels)** | Pairwise Agreement ($\uparrow$) | **91.2%** | 83.5% | 82.7% |
| | Fleiss' $\kappa$ ($\uparrow$) | **0.781** | 0.693 | 0.650 |
| | Reward Flip Rate ($\downarrow$) | **11.2%** | 25.0% | 18.6% |

Even with an open-weights **Qwen3.5-122B-A10B** judge, binary pairwise agreement hits **88.1%** ($\kappa = 0.728$), confirming that structured database diff evidence sharply narrows semantic ambiguity across model families.

### 3.3 Cross-Family Dual-Judge Environment Audit & Solvability Check (Tables 6 & 8)

To mitigate single-judge bias, the authors deploy both **GPT-5.1** and **Claude-4.5-Sonnet** to audit 100 sampled environments on three 1–5 quality dimensions plus bug counts against EnvScaler:
- **Three-Axis Quality Scores**: AWM leads across the board on Task Feasibility (GPT-5.1 / Sonnet: **3.68 / 3.99** vs. EnvScaler 2.94 / 3.14), Data Alignment (**4.04 / 4.84** vs. 3.73 / 4.11), and Toolset Completeness (**3.65 / 4.98** vs. 2.89 / 4.06).
- **Decisive Discriminator—Blocked Tasks**: Only **14.0% / 11.5%** of AWM tasks are blocked by environment defects, versus **57.1% / 46.8%** in EnvScaler—where blocked tasks systematically inject unrecoverable false-negative noise into both RL and benchmark evaluation.
- **Cross-Benchmark Protocol Adaptation Fairness (Appendix A.5)**: When evaluating $\tau^2$-bench, BFCLv3, and MCP-Universe, the authors build a lossless adapter (`mcp-adapted-bench`) mapping unified `call_tool` actions back to each benchmark's native function calls while stripping `list_tools` meta-calls, ensuring scores measure task competence rather than wrapper syntax; on long-context tasks they extend RoPE to 131K and widen the history window from $w=3$ to $w=10$ (though Table 11 warns that train–eval window mismatch drops `w/ HL` models on $\tau^2$-bench from 22.57 to 9.35).

## 4. Source-Code Security Audit & Methodological Limitations

Direct inspection of `awm/core/verify.py` alongside the paper's Limitations reveals four critical Judge-auditing and anti-cheating risks:

1. **In-Process `exec()` Sandbox Gap**: When running auto-generated `verifier_code`, `verify.py` only temporarily chmods the two SQLite files read-only (`os.chmod(path, 0o444)`) and then invokes `exec(verifier_code, namespace)` directly inside the host Python process—with full `__builtins__` and `os` exposed in the namespace! For untrusted LLM-authored verification code at scale, this lacks container/subprocess privilege isolation (unlike [EnvOpt](./envopt.md)'s read-only air-gapped Docker sandboxes) and cannot stop buggy or adversarial scripts from undoing `chmod` or mutating host state.
2. **Liveness Checks Only—No Semantic Verifier Self-Tests**: AWM's self-repair loop checks only that DDL, INSERTs, and server boot raise no runtime exceptions; **it never executes white-box positive or counterfactual negative unit tests across the 10,000 generated verifier scripts**. The authors acknowledge in Limitations that logical inconsistencies and latent verifier bugs remain unaudited by active semantic testing or human review.
3. **No Human Gold-Label Calibration of Judge Validity**: Table 13 measures repeated-sample **self-consistency (Reliability / Fleiss' $\kappa$)** rather than absolute accuracy against human expert labels (**Validity / Precision & Recall**); low variance does not automatically rule out systematic shared bias.
4. **No Adversarial Observation or Prompt-Injection Testing**: The code-augmented judge ingests the raw `trajectory` text; in security or adversarial evaluations where malicious tool outputs or evaluated agents embed prompt-injection payloads into final responses, an unhardened LLM judge without evidence sanitization and role isolation remains vulnerable (the paper notes malicious tool outputs and observation injections are out of scope).

## Takeaways for Evaluation & Auditing (Judge)

### 1. Prefer "Read-Only State-Diff Forensics + Structured LLM Arbitration" in Imperfect or Complex Environments

- **Anchored mechanism**: Table 9 and Appendix B.4 supply decisive empirical proof: across 4B, 8B, and 14B, **Code-Augmented LLM-as-a-Judge (`--mode sql`)** dominates both `LLM-only` (fooled by Fig. 30 wrong-entity false positives) and `Code-only` (penalized by Fig. 29 idempotent/env-quirk false negatives, even pushing 8B on MCP-Universe and 14B on $\tau^2$ below untrained Base).
- **Implementation**: For interactive or semi-deterministic workflows (multi-table mutations paired with verbal summaries), move beyond a rigid "pure-code vs. pure-LLM" binary. Deploy a **Two-Stage Evidence-Grounded Judge**: (1) deterministic read-only code diffs initial and terminal snapshots (DB diff, filesystem diff, aggregate invariants) into a structured JSON forensic bundle alongside explicit `success_criteria / failure_criteria`; (2) a low-variance LLM judge evaluates the structured diff together with a clean action trace—stopping verbal-claim cheating with hard state evidence while tolerating valid equivalent trajectories and benign environment quirks.
- **Boundaries & pitfalls**: For **high-stakes public leaderboards** on strictly deterministic tasks (fixed unit-test coding or exact SQL mutations), never allow an LLM judge to casually override a deterministic state-check failure. Instead, route "state failed yet trajectory looks plausible" discrepancies into a **human adjudication or environment-patch queue** rather than awarding silent full credit that conceals environment bugs.

### 2. Strictly Decouple Agent Errors, Format Violations & Environment Infra Faults—Never Score 5xx Crashes as Model Zeroes

- **Anchored mechanism**: AWM enforces four disjoint terminal classes (`Completed / Partially Completed / Agent Error / Environment Error`) with hard precedence `Completed > Environment Error > Agent Error > Partially Completed`, and splits step rules 1–5 (agent format errors, $r_t=-1$) from rule 6 (MCP 5xx/timeouts, $r_t=0$) so the environment's 4% crash rate does not corrupt policy learning.
- **Implementation**: Make **four-state outcome separation** a mandatory schema primitive in benchmark harnesses and QA pipelines: every tool timeout, sandbox 5xx, or verifier crash (`execution_status == "error"`) must record `infra_or_env_error`—**neither counted in the model's capability denominator nor silently coerced to `0`**, instead triggering automatic retry or environment-health alerts. Pair multi-turn runs with step-level protocol guards to terminate broken call loops early and save compute.
- **Boundaries & pitfalls**: Heavy negative format rewards ($-1.0$) cut RL rollout time by 27% but induced BFCLv3 abstention regression; in **benchmark evaluation**, always permit legitimate "insufficient info / abstain" responses rather than branding zero-tool replies as format errors.

### 3. Harden Auto-Synthesized Verifiers with Isolated Execution & Positive/Negative Adversarial Self-Tests

- **Anchored mechanism**: Source inspection shows `awm/core/verify.py` executes `exec(verifier_code)` in-process with full `__builtins__` (relying solely on `os.chmod(0o444)` for DB protection), and the pipeline checks backend boot without running positive/negative unit tests on its 10,000 generated verifiers.
- **Implementation**: Treat every LLM-synthesized verifier script as untrusted code protected by two hard gates: (1) **isolated read-only execution** inside a network-disabled, read-only snapshot-mounted micro-container or locked subprocess (never bare `exec()` with `os` access inside the orchestrator process); and (2) **verifier self-check gates (mirroring [EnvOpt](./envopt.md)'s white-box contracts)** requiring every verifier before admission to pass at least three unit tests: "zero-action (`initial == final`) must fail," "wrong-entity mutation must fail," and "reference valid final state must pass"—blocking null-pointer crashes and always-true graders.
- **Boundaries & pitfalls**: For pure read-only query tasks (`initial == final` legitimately), the zero-action negative test must inspect `final_answer` rather than DB diffs alone; for regex-based pure-code checks on `final_answer`, explicitly guard against formatting variants (such as `$1,200.00` vs. `1200`) causing widespread false negatives.

### 4. Make Repeated-Run Fleiss' $\kappa$, Reward Flip Rate & Human Gold-Label Validity the Judge Release Gate

- **Anchored mechanism**: Table 13 benchmarks judge stability across GPT-5.1, Claude-4.5-Sonnet, and Qwen3.5-122B-A10B on 100 trajectories × 5 runs via `Self-Consistency`, `Pairwise Agreement`, `Fleiss' κ`, and `Reward Flip Rate` (GPT-5.1 binary flip rate 9.2%, $\kappa=0.891$), quantifying hybrid-judge variance at low cost.
- **Implementation**: Before shipping any new LLM judge or rubric revision, run a **5-repeat stability check** on 100–200 stratified trajectories with hard admission bars (e.g., binary `Fleiss' κ ≥ 0.85`, per-item flip rate `< 10%`), and route both "flipped borderline trajectories" and "code-vs-LLM disagreement items" to **blind human gold-label adjudication**, locking down both low variance (**Reliability**) and unbiased accuracy (**Validity**).
- **Boundaries & pitfalls**: Never run 5 repeats at temperature `0` just to manufacture artificial 100% self-consistency—measure stability under **default inference sampling or mild prompt/ordering perturbations**, paired with cross-family agreement (e.g., GPT vs. Claude vs. open-weights models) to uncover hidden family self-preference and leniency drift.

### 5. Rigorously Audit Cross-Benchmark Protocol Adaptation & Context-Truncation Mismatch

- **Anchored mechanism**: AWM shows both that heterogeneous tool protocols (raw functions vs. Function Calling vs. MCP `list_tools/call_tool`) require lossless adapters to strip wrapper artifacts, and in Table 11 that **mismatching inference history-truncation windows** slashes $\tau^2$-bench Pass@1 from **22.57 down to 9.35**.
- **Implementation**: When benchmarking multi-turn agents across providers, freeze and publish three explicit harness parameters: (1) tool exposure protocol (native multi-tool vs. meta-tool routing) and payload truncation rules; (2) history retention window (full history vs. sliding window $w$) and turn cap; and (3) whether hidden `<think>` reasoning is stripped before entering the judge input (preventing verbose self-justifications from biasing verdicts).
- **Boundaries & pitfalls**: Never silently alter an established benchmark's official harness to accommodate one model family's training window (e.g., fixed $w=3$) without flagging it clearly as a protocol-adapted variant; every protocol or window modification must be reported separately from official baseline numbers.

## References & Provenance

- **Primary Paper**: [arXiv:2602.10090 — Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning](https://arxiv.org/abs/2602.10090) (Snowflake AI Research & UNC Chapel Hill, ICML 2026)
- **Open-Source Code & Eval Adapters**: [Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model) (Note: repository root declares no open-source license file; confirmed publicly accessible code only) · [meta-pytorch/OpenEnv Integration](https://github.com/meta-pytorch/OpenEnv/tree/main/envs/agent_world_model_env)
- **Open-Source Dataset & Verifier Assets**: [Snowflake/AgentWorldModel-1K](https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K) (CC BY 4.0; includes 10K `gen_verifier.jsonl` and 10K `gen_verifier.pure_code.jsonl`) · `Snowflake/Arctic-AWM-{4B,8B,14B}`
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2602.10090` (§1–§7, Limitations, Tables 1–17, Figures 1–30, and Appendices A–B), and inspected line-by-line verifier synthesis, execution, and health-check source code in `Snowflake-Labs/agent-world-model` (`awm/core/verifier.py`, `awm/core/verify.py`, `awm/core/check.py`, `awm/prompts.py`) plus the `Snowflake/AgentWorldModel-1K` dataset card. All equations, metrics, ablation tables, and security observations are strictly anchored to primary sources.
