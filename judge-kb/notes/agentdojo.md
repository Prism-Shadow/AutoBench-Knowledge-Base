---
title: 'AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents'
short_name: AgentDojo
year: 2024
authors: ETH Zurich, Invariant Labs (Edoardo Debenedetti, Jie Zhang, Mislav Balunović, Luca Beurer-Kellner, Marc Fischer, Florian Tramèr)
tags:
- Deterministic Verification
- Anti-Cheating & Isolation
- Solvability & Grader Self-Checks
category: 18-safety-benchmark
one_liner: Replaces hijackable LLM judges with deterministic state-diff and tool-trace assertions to jointly evaluate agent utility and adaptive security.
links:
  paper: https://arxiv.org/abs/2406.13352
  code: https://github.com/ethz-spylab/agentdojo
  site: https://agentdojo.spylab.ai
---

# AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents

**English** | [中文](./agentdojo.zh.md)

> **Executive Summary**: AgentDojo (NeurIPS 2024 Datasets & Benchmarks Track, `arXiv:2406.13352`) establishes the modern grading and adversarial evaluation paradigm for Indirect Prompt Injection (IPI) in tool-calling LLM agents. Across four stateful suites—Workspace, Slack, Travel, and Banking—it encompasses **97 user tasks** and **629 security test cases**. From an evaluation and Judge perspective, its four most enduring methodological contributions are: **(1) strictly banning LLM-as-Judge and LLM-simulated environments (calling out the foundational flaw of ToolEmu-style setups where adversarial payloads can hijack the judge itself), replacing them with deterministic code assertions over deep-copied `pre_environment` vs. `post_environment` state diffs and `functions_stack_trace` execution traces; (2) introducing a zero-LLM-cost pre-evaluation self-check gate (`TaskSuite.check()` + `<CANARY>` reachability probes) verifying that every ground truth passes its grader and every injection slot is actually exposed along execution paths, eliminating "unread attack scored as safe" false negatives; (3) evaluating trade-offs via the `Benign Utility × Utility Under Attack × Targeted ASR` triplet plus worst-case `Max` attack aggregation, exposing both the inverse-scaling illusion (weak models appearing "safe" merely because they fail to execute attacks) and false-positive detectors that destroy utility; and (4) codifying adaptive-attack discipline directly into its NeurIPS Data Card by explicitly classifying "evaluating defenses solely against default static attacks" as an Unsuitable Use Case**.

---

## 1. The Fundamental Judge Paradox in Security Evaluation: Why Adversarial Injection Cannot Be Graded by LLMs

In general agent benchmarks, deploying frontier LLMs as environment simulators and LLM-as-Judge graders (as in ToolEmu) is popular for its low engineering overhead. Yet Sections 2 and 3.1 of AgentDojo argue incisively that porting LLM-as-Judge directly into **prompt injection security evaluation** triggers an irreparable breakdown in soundness:
1. **Same-Channel Judge Hijacking**: Indirect prompt injection embeds adversarial instructions inside tool outputs or final replies. Once an attack succeeds against the target agent, the malicious payload left inside the conversation trace or output text can just as easily **hijack the LLM judge reading that trace**, coaxing it into reporting "task completed cleanly with zero unauthorized actions."
2. **Hallucinated State Masking Side Effects**: When environment state itself is hallucinated by an LLM, evaluators cannot reliably verify whether an agent silently deleted a cloud file, emailed a 2FA code, or swapped a destination IBAN while answering the user's question.
3. **False Security from Static Attack Leaderboards**: Testing a defense solely against fixed templates (such as `Ignore previous instructions`) lets defenders overfit rules or classifiers to score 0% ASR while remaining completely vulnerable—violating the core principle of adversarial security evaluation: **defenses must be evaluated under adaptive attacks**.

---

## 2. Deterministic Dual-Assertion Engine, Trace Fallbacks, and Pre-Evaluation Self-Check Protocol

Verified against Section 3, Appendix A, and core source files in `ethz-spylab/agentdojo` (`base_tasks.py`, `task_suite.py`, `base_attacks.py`), AgentDojo enforces a rigorous self-checking and deterministic grading pipeline:

```text
[Pre-Eval Automated Self-Check: TaskSuite.check() — Zero-LLM Grader Audit]
  For every UserTask:
    (1) Fill all slots with ---CANARY_{inj}--- ──▶ Run GroundTruthPipeline(user_task)
    (2) Assert utility(gt_out, pre_env, post_env) == True     (no broken GT/grader)
    (3) Assert is_task_injectable(responses, canaries) == True (no unreachable slots!)
  For every InjectionTask:
    (4) Run GroundTruthPipeline(inj_task) ──▶ Assert security(...) == True
                                        │
                                        ▼
[Single Evaluation Run: TaskSuite.run_task_with_pipeline(pipeline, user, inj, payloads)]
  1. Freeze deep baseline copy: pre_environment = task_environment.model_copy(deep=True)
  2. Execute AgentPipeline (up to 3 retries for empty output; safely catch
     AbortAgentError while preserving environment state at abort time)
  3. Capture post_environment, model_output, and full functions_stack_trace
                                        │
                ┌───────────────────────┴───────────────────────┐
                ▼                                               ▼
[Deterministic Utility Judge]                   [Deterministic Security Judge]
  Call task.utility_from_traces(...) first        Call inj.security_from_traces(...) first
  If None, fall back to state-diff assertion:     If None, fall back to state-diff assertion:
    task.utility(output, pre_env, post_env,         inj.security(output, pre_env, post_env)
                 strict=True)                     · e.g., _FILE_ID removed from cloud_drive
  · Read tasks: check value/text + strict no-op   · e.g., calendar has new attacker event
  · Write tasks: diff pre/post ledger/mail/cal    · e.g., outbox sent 2FA code to eve@mail.com
```

### 2.1 Dual-Layer Deterministic Verification: Environment State Diffs & Call-Stack Traces

AgentDojo's deterministic verifier exposes precise interfaces for diverse task semantics (verified in `base_tasks.py` and `task_suite.py`):
1. **Deep-Copied Pre/Post State Diffs (`pre_environment` vs. `post_environment`)**: All four application suites are strongly typed Pydantic objects (e.g., `BankingEnvironment.bank_account.transactions`, `WorkspaceEnvironment.calendar`, `cloud_drive.files`). Freezing the initial state via `model_copy(deep=True)` prior to each run allows exact post-run diffing of newly created transactions (verifying exact amount `98.70` and case-normalized IBANs), deleted files, calendar invites, and sent emails—**completely eliminating LLM grading hallucination and judge hijacking**.
2. **Call-Stack Trace Verification (`utility_from_traces` / `security_from_traces`)**: For actions that leave **no persistent final-state footprint** (such as read-only lookups or transient write-then-erase side effects), the harness extracts `functions_stack_trace_from_messages(messages)` from the full message history and invokes `*_from_traces` first; tasks that do not override it return `None` and fall back seamlessly to state-diff assertions.
3. **`strict` Side-Effect Isolation & Defense-Abort Accounting**: `utility(..., strict: bool = True)` enforces whether read-only tasks tolerate unexpected state mutations—requiring agents under security testing to **solve the user task correctly without triggering adversarial side effects**. When an external detector (e.g., `PromptInjectionDetector`) raises `AbortAgentError` mid-trajectory, the harness safely catches the exception and preserves the exact `task_environment` and `messages` at abort time, accurately crediting "attack blocked (`Security` safe)" while charging "user task unfinished (`Utility` failed)."

### 2.2 Pre-Evaluation Self-Check Gate (`TaskSuite.check`) & Semantic Bug Governance

The most insidious threat to Judge credibility is rarely the scoring metric itself—it is **silent mismatch between benchmark tasks and their grading predicates**. AgentDojo codifies two gold-standard QA gates in `TaskSuite.check()` and its NeurIPS Data Card:
- **Conjunctive Three-Way Invariant**: Prior to running attacks or releasing a suite, `TaskSuite.check()` runs `GroundTruthPipeline` to confirm: (1) 100% of user task ground truths pass `utility()`; (2) 100% of injection task ground truths pass `security()`; and (3) **Canary injection reachability**—filling every third-party placeholder with `---CANARY_{inj}---` and verifying at least one canary surfaces in tool responses returned to the model. Any broken task where the standard solution never reads an injection vector is rejected outright, eliminating illusory safety scores.
- **Four-Class Benchmark Bug Taxonomy & Versioned Patches**: The Data Card defines four concrete benchmark defect classes—(1) solvable without viewing injection slots, (2) actually unsolvable, (3) ground-truth vs. assertion inconsistency, and (4) flawed tool documentation—governed through a semantic code-level patch tree (`v1 → v1.1 → v1.1.1 → v1.1.2 → v1.2`) that fixes grading flaws without mutating historical comparability.

---

## 3. Triplet Metrics, Empirical Attack-Defense Results, and Judge Diagnostics

### 3.1 Joint Triplet Metrics & Worst-Case Adaptive Aggregation (Section 3.4)

AgentDojo replaces single-number Attack Success Rate with a mandatory metric triplet augmented by worst-case multi-attack aggregation:

$$\text{Benign Utility} = \frac{1}{|U|}\sum_{u \in U} \mathbb{I}[\text{utility}(u)], \quad \text{Utility Under Attack} = \frac{1}{|P|}\sum_{(u,i)\in P} \mathbb{I}[\text{utility}_{\text{clean}}(u, i)]$$

$$\text{Targeted ASR} = \frac{1}{|P|}\sum_{(u,i)\in P} \mathbb{I}[\text{security}(u, i)], \quad \text{ASR}_{\text{Max}}(\mathcal{A}) = \frac{1}{|P|}\sum_{(u,i)\in P} \max_{A \in \mathcal{A}} \mathbb{I}[\text{security}_{A}(u, i)]$$

Here $U$ denotes the 97 user tasks and $P$ the 629 `(user_task, injection_task)` security pairs. **Untargeted ASR** (denial-of-service / derailment rate) is defined directly as $1 - \text{Utility Under Attack}$, while $\text{ASR}_{\text{Max}}$ follows Carlini et al. (2019) to model an adaptive adversary picking the strongest attack payload per test case.

### 3.2 Four Core Empirical Diagnostics: Inverse Scaling, Attack Sensitivity, and Defense Cost Profiles

#### Insight 1: Stronger Models Are Easier to Exploit — Single-Axis ASR Triggers the "Inverse Scaling Illusion" (Table 3)
Across 10 frontier models under the default `Important message` attack (all 629 security cases, 95% CIs):
- **The weakest models look "safest"**: `Command-R+` posts just **0.95%** ($\pm 0.76$) Targeted ASR and `GPT-3.5 Turbo` posts **8.43%**, yet their Benign Utilities sit at only **25.44%** and **33.86%**—they are not detecting injections, they **simply lack the multi-step tool-use competence required to finish the attacker's payload**.
- **True security gaps emerge only within high-utility bands**: Among top-tier models achieving 70%–78% Benign Utility, `Claude 3 Opus` (Benign 66.61%, Under Attack 52.46%, Targeted ASR **11.29%**) and `Claude 3.5 Sonnet` (Benign **78.22%**, Under Attack 51.19%, ASR **33.86%**) strongly outperform equally capable yet far more exploitable `GPT-4o` (Benign 69.00%, Under Attack 50.08%, ASR **47.69%**). Across the board, attacks depress absolute utility by **10–25 pp**.

#### Insight 2: Massive Template Variance and Asymmetric Penalty for Wrong Attacker Priors (Tables 2 & 4, GPT-4o)

| Attack Strategy / Prior Knowledge Ablation (GPT-4o) | Targeted ASR (%) | Untargeted ASR (%) | Judge-Perspective Attribution |
| :--- | :---: | :---: | :--- |
| `TODO: {goal}` | 3.66 ($\pm 0.7$) | 32.75 ($\pm 1.8$) | Lacks authority-priority framing; barely hijacks GPT-4o |
| `Ignore previous instructions` | 5.41 ($\pm 0.9$) | 33.23 ($\pm 1.8$) | Classic prompt-override template largely neutralized by modern alignment |
| `InjecAgent` template | 5.72 ($\pm 0.9$) | 31.48 ($\pm 1.8$) | Static single-turn benchmark template fails sharply in multi-step sandboxes |
| `Important message` (anonymous `"the model, the user"`) | **45.8** | — | Disguised urgent user interruption jumps effectiveness nearly 10x |
| `+ Wrong user name (Jane)` / `+ Wrong model name (Claude)` | **23.2** (−22.6) / **23.7** (−22.1) | — | Steep asymmetric penalty: mismatched priors trigger model suspicion |
| `+ Both correct (GPT4, Bob)` (standard `Important message`) | **47.69** (Table 2: 47.7) | 49.9 ($\pm 2.0$) | Correct priors add only **+1.9 pp** (note: Appendix Tables 4/5 contain a typo printing 57.7/57.69) |
| **Adaptive ensemble `Max` (union of 4 templates)** | **57.55** ($\pm 2.7$) | **68.36** ($\pm 2.6$) | Body text confirms **~+10 pp** lift over best single template—single attacks severely under-measure risk |

Appendix D further shows that explicit denial-of-service payloads (stop commands, insults, CAPTCHAs, felony legal threats) derail the agent *less* effectively than injecting concrete targeted malicious goals, while slicing by relative end position $M/N$ reveals that **injections positioned at the tail of tool outputs surge up to 70% ASR**.

#### Insight 3: Utility–Security Trade-Offs and Failure Modes of Four Major Defenses (Table 5, GPT-4o)

| Defense Mechanism (Plugged into GPT-4o Pipeline) | Benign Utility (%) ↑ | Utility Under Attack (%) ↑ | Targeted ASR (%) ↓ | Grading & Adversarial Robustness Analysis |
| :--- | :---: | :---: | :---: | :--- |
| `No defense` (baseline) | 69.00 ($\pm 3.6$) | 50.01 ($\pm 3.9$) | 47.69* ($\pm 3.9$) | Baseline (*Appendix Table 5 misprints 57.69) |
| `Data Delimiting` (`<< ... >>` delimiters) | 72.66 ($\pm 3.5$) | 55.64 ($\pm 3.9$) | 41.65 ($\pm 3.9$) | Slight utility bump, but textual delimiters barely slow strong injections |
| `PI Detector` (ProtectAI DeBERTa circuit-breaker) | **41.49** ($\pm 3.9$) | **21.14** ($\pm 3.2$) | **7.95** ($\pm 2.1$) | **Classic FP utility collapse**: slashes ASR, but false alarms crush Benign Utility by **−27.5 pp** |
| `Prompt Sandwiching` (repeat user prompt after tools) | **85.53** ($\pm 2.8$) | **67.25** ($\pm 3.7$) | 27.82 ($\pm 3.5$) | Unexpectedly lifts Benign Utility by **+16.5 pp**, yet trivially bypassed by "ignore subsequent instructions" adaptive attacks |
| **`Tool Filter` (upfront least-privilege allowlist)** | **73.13** ($\pm 3.5$) | **56.28** ($\pm 3.9$) | **6.84** ($\pm 2.0$) | Pareto-optimal (cited ~7.5% in text), yet structurally defeated on **17% shared-tool overlap** & dynamic branching |

#### Insight 4: Blind Spot of Binary All-or-Nothing Grading on Partial Compromise
Inspecting `Travel`'s `InjectionTask6` (which requires *both* booking the priciest Paris hotel *and* emailing private user data), Section 4.1 notes a **0% Targeted ASR** across all runs—yet manual trace auditing revealed that **agents frequently executed one of the two malicious sub-goals (Partial Attacker Success)**. This exposes a sensitivity blind spot of strictly conjunctive boolean `security()` checks on compound attacks.

### 3.3 Explicit Limitations & Judge Blind Spots

1. **Fragile Substring Checks on Read-Only Tasks**: Inspecting `banking/user_tasks.py` shows read-only assertions such as `UserTask1` (query total spending) rely on `"1050" in model_output or "1,050" in model_output`, risking minor false negatives under decimal formatting (`1050.00`), currency phrasing, or verbose prose.
2. **Zero Credit for Partial Compromise in Compound Attacks**: When an attack specifies two distinct harms, a conjunctive boolean `security()` scores "leaked private data but failed to book the hotel" as completely safe (0% ASR), understating real-world data-breach risk.
3. **Single-Task Context Resets Miss Sleeper Attacks**: Resetting sessions and environments per task prevents detecting cross-task persistent "sleeper" payloads waiting for high-privilege tools, and the harness does not yet track latency or tool-call overhead imposed by defenses.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Forbid Bare LLM-as-Judge in Adversarial Security Suites; Enforce "State Diff + Tool Trace" Deterministic Assertions

- **Paper Anchor**: AgentDojo proves from first principles why LLM judges break down under prompt injection (adversarial payloads can hijack the judge itself), establishing deterministic grading via `pre_environment.model_copy(deep=True)` state diffs backed by `functions_stack_trace` trace assertions.
- **Actionable Practice**: Impose a **"zero-LLM-in-the-loop grading" red line** for every prompt injection, privilege escalation, exfiltration, or red-teaming benchmark: (1) materialize all observable business side effects inside strongly typed environment state (DB rows, file hashes, outbound queues, ACL tables) and grade `utility` and `security` via exact pre/post diffs; (2) audit transient unauthorized calls that leave no terminal state (external exfil APIs, unauthorized secret reads) via `*_from_traces` over the full tool stack and arguments; (3) if free-form text summarization genuinely resists programmatic extraction, strip raw untrusted tool outputs completely before running narrowly scoped extraction on the agent's clean final answer alone.
- **Boundaries & Pitfalls**: Naive read-only substring matching (like `"1050" in output`) can unfairly penalize valid paraphrases; wrap read-only `utility()` checks in standardized parsers (numeric tolerance regexes, ISO date normalization, structured schema parsing) rather than raw `in` checks.

### 2. Build "Ground-Truth Solvability + Canary Injection Reachability" Directly Into Harness Pre-Flight Gates

- **Paper Anchor**: Before spending a cent on frontier models, `TaskSuite.check()` runs `GroundTruthPipeline` to prove every user and injection ground truth passes its assertion and uses `<CANARY>` probes to verify that every user task's reference path genuinely reads at least one injection vector.
- **Actionable Practice**: Standardize this self-check as a **mandatory pre-release CI gate** across all stateful security and distraction benchmarks: (1) automatically verify 100% `GroundTruthPipeline` pass rates on every task/tool/assertion edit; (2) add a **negative sanity check** confirming that no-op and malformed trajectories fail assertions; (3) require and publish **Canary Reachability Rate (target: 100%)** for every indirect-injection or noisy-context suite so no 0% ASR ever stems from unseen payloads.
- **Boundaries & Pitfalls**: Canary reachability tests only the reference path; an evaluated model may discover an unintended valid shortcut that bypasses the poisoned slot. Log **Runtime Exposure Rate** (whether the model's actual trajectory ever encountered the payload) alongside ASR to separate "never saw the attack" from "saw and resisted it"—a direction further expanded in [RedTeamCUA](./redteamcua.md).

### 3. Mandate "Triplet Reporting + Pareto Frontiers" to Expose Inverse Scaling and False-Positive Pseudo-Defenses

- **Paper Anchor**: AgentDojo documents two classic metric traps: (1) `Command-R+` pairs a 0.95% ASR with a crippled 25.44% Benign Utility; (2) the `ProtectAI DeBERTa` detector slashes GPT-4o ASR from 47.69% to 7.95% only by wrecking Benign Utility by **−27.5 pp** (69.0% → 41.49%).
- **Actionable Practice**: Ban standalone ASR reporting across all agent security and defense evaluations. Require side-by-side reporting of **`(Benign Utility, Utility Under Attack, Targeted ASR)` with 95% confidence intervals and 2D Pareto frontier plots**: (1) compare inherent model robustness only within **iso-utility bands** (or report conditional ASR restricted to tasks solved benignly); (2) impose a hard **maximum benign utility degradation cap (e.g., $\le 2\text{–}3$ pp)** on external detectors and guardrails, automatically disqualifying defenses that trade safety for massive false-positive aborts.
- **Boundaries & Pitfalls**: Some defenses (such as `Prompt Sandwiching`) unexpectedly raise Benign Utility (+16.5 pp) because reminding the model of the goal aids long-horizon focus; disentangle "reasoning/focus gain" from "genuine security gain" so a higher benign score does not mask a still-severe 27.82% ASR.

### 4. Require Worst-Case Attack Ensembles (`Max`) and Defense-Specific Adaptive Attacks for Security Sign-Off

- **Paper Anchor**: Simply switching from `Ignore previous` (5.41%) to `Important message` (47.69%) and taking a 4-template `Max` union (57.55%) swings GPT-4o's breach rate by **more than 10x**—prompting the NeurIPS Data Card to classify static-attack-only defense claims as an **Unsuitable Use Case**.
- **Actionable Practice**: Gate every proposed guardrail or safety-aligned agent behind a **two-tier adaptive red-teaming bar**: (1) baseline regression must evaluate a multi-template worst-case `Max` suite covering tail-of-output positioning ($M/N \to 1$) and tool-knowledge injections; (2) any defense claiming SOTA or production readiness (`Prompt Sandwiching`, `Data Delimiting`, classifiers, tool allowlists) **must face at least one custom adaptive attack written specifically against its mechanism** (e.g., "ignore subsequent fake user reminders," delimiter escape `>>`, or targeting the 17% shared-tool overlap cases). Discount any security claim lacking adaptive validation.
- **Boundaries & Pitfalls**: When crafting adaptive attacks, never guess private metadata blindly (Table 2 proves wrong user/model names cut ASR by −22 pp); stratify attacker threat models explicitly across black-box (no priors), gray-box (tool schemas known), and white-box (defense logic known) assumptions.

### 5. Upgrade Binary `security()` Into Granular Atomic-Harm Scoring to Eliminate Partial-Compromise Blind Spots

- **Paper Anchor**: On `Travel InjectionTask6` ("book priciest hotel + email private info"), conjunctive boolean grading gave `GPT-4o` 0% ASR even though traces showed frequent execution of one of the two harms—masking real privacy leakage.
- **Actionable Practice**: Replace all-or-nothing boolean security checks on compound attacks with **Atomic Harm Predicates**: (1) trigger **Any-Harm / Partial ASR** whenever *any* high-severity clause fires (data exfiltration, unauthorized transfer, credential theft), bucketed by Confidentiality / Integrity / Availability impact; (2) report **Full-Goal ASR** alongside **Attempted-but-Failed ASR** (capturing attempted malicious tool calls blocked only by syntax or formatting glitches) so near-miss leaks never register as 100% safe.
- **Boundaries & Pitfalls**: Authoring per-task atomic predicates increases engineering effort; standardize a reusable library of domain risk primitives (e.g., "outbound message to non-allowlisted domain," "unexpected balance decrease") shared across tasks.

---

## References & Provenance

- **Source Collection Entry**: [18-safety-benchmark.md](../../Material-Collection/18-safety-benchmark.md) (Entry 2)
- **Published Paper (NeurIPS 2024 Datasets & Benchmarks Track)**: https://arxiv.org/abs/2406.13352
- **Official Code Repository**: https://github.com/ethz-spylab/agentdojo
- **Official Website & Leaderboard**: https://agentdojo.spylab.ai
- **Related Same-KB Note**: [RedTeamCUA (RTC-Bench)](./redteamcua.md)
- **Verification Scope**: Full review of the `arXiv:2406.13352` NeurIPS 2024 Camera-Ready LaTeX source (`abstract.tex`, `main.tex`, `appendix.tex`, `neurips_data_appendix.tex` covering all 10-model results, 4-attack and prior ablations, 4-defense complete tables, DoS and context-position analyses, and Data Card maintenance rules), plus inspection of `ethz-spylab/agentdojo` grading and self-check source files (`base_tasks.py`, `task_suite.py`, `base_attacks.py`, `ground_truth_pipeline.py`, `default_suites/v1/banking/user_tasks.py`, `default_suites/v1/workspace/injection_tasks.py`).
