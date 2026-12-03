---
title: "SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents"
short_name: SWE-Craft
year: 2026
authors: Anonymous (ICLR 2027 Submission 21480)
tags:
  - Automated Synthesis Loops
  - Behavioral Probing & Filtering
  - Task Design
category: 19-auto-benchmark
one_liner: Uses source-linked code property graphs to pinpoint coding-agent weak spots and synthesize multi-type tasks via decoupled spec, construction, and validation.
links:
  paper: https://openreview.net/forum?id=JtQbtZVoHo
---

# SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents

**English** | [中文](./swe-craft.zh.md)

> **Executive Summary**: SWE-Craft (a high-scoring ICLR 2027 submission under review, OpenReview Submission 21480, average rating 3.00) systematically introduces the **Target-Conditioned SWE Task Synthesis** paradigm, directly addressing the structural limitation of existing synthesis pipelines (such as random code perturbation in `SWE-smith` and byproduct test-breaking in `BugPilot`) that scale task volume without controlling the distribution of engineering capabilities. Its core innovation turns task authoring into a closed loop of **"weak-spot diagnosis → code property graph localization → specification-driven construction"**: it first profiles base-model failure trajectories through model-assisted analysis and human synthesis to define a four-dimensional **Capability Target** spanning broad task type, finer subtype, behavioral focus, and structural reasoning scope; it then leverages a **Source-Linked Code Property Graph (Source-Linked CPG)** to discover cross-function, cross-file functional modules along call, control-flow, data-flow, and state-access edges, enabling a Task Design Agent to emit an explicit specification constraining both **Required Behaviors** and **Preserved Behaviors** that drives independent construction and unit-test validation across three executable task types (`bug-fixing`, `feature-addition`, and `feature-enhancement`), followed by quality screening of `GLM-5.2` + OpenHands teacher trajectories for SFT. In a source-blinded LLM audit, SWE-Craft achieves a shared task-profile alignment score of **93.16/100** (far surpassing SWE-smith's **53.36** and BugPilot's **42.67**); fine-tuning `Ling-3.0-flash-base` on just **1,500** trajectories yields **46.88%** Pass@1 on **SWE-bench Pro** and **68.00%** on **SWE-bench Multilingual** (+7.80 / +11.33 pp over the base model, outperforming SWE-smith by +2.74 / +3.55 pp and BugPilot by +2.05 / +3.00 pp), while maintaining consistent gains over both a difficulty-matched untargeted baseline (44.92%) and a graph-free search ablation (45.55% / 66.11%).

---

## 1. Research Motivation & Problem Formulation: From "Random Perturbation at Scale" to "Capability-Targeted Task Synthesis"

Executable software engineering (SWE) tasks provide controllable closed-loop environments for evaluating and training coding agents, yet constructing high-signal tasks has long faced a dilemma between two paths: manually curating real GitHub PRs is costly and hard to steer toward specific capability gaps, whereas automated synthesis pipelines exemplified by `SWE-smith` and `BugPilot` scale cheaply but lack fine-grained control over **what engineering practices and reasoning patterns the synthesized data actually exercise**:

- **Random/local perturbation pipelines (e.g., `SWE-smith`)**: Batch-generate tasks by applying syntactic or logical mutations to function bodies and checking whether existing tests fail. Such tasks naturally skew toward localized single-function edits, struggle to reliably construct cross-module state propagation, configuration consistency, or complex error-propagation scenarios, and often leave telltale artifacts of artificial fault injection.
- **Byproduct-style fault induction (e.g., `BugPilot`)**: Instruct an agent to attempt adding new features to a repository and harvest its failed patches that "accidentally break existing tests" as bug-fixing tasks. Although closer to natural development workflows than direct perturbation, the resulting fault distribution depends heavily on incidental trial-and-error outcomes and cannot deliberately target the specific weaknesses most acute in a given base model.

### 1.1 Target-Conditioned Task Synthesis & the Four-Dimensional Capability Target

SWE-Craft reformulates task generation as **Target-Conditioned Synthesis**: rather than first breaking code randomly and inspecting post hoc what task happened to emerge, **an explicit Capability Target defines the desired model behaviors and reasoning mechanisms before any code construction begins**. In the paper's experiments, capability targets are derived via **model-assisted analysis and human synthesis** over real failure trajectories of the base model (`Ling-3.0-flash-base`).

Each capability target is formalized as a four-tuple $c = (\tau_{\text{type}}, \tau_{\text{sub}}, \beta_{\text{focus}}, \sigma_{\text{scope}})$:

| Target Dimension | Symbol | Core Semantics | Empirical Examples in the Paper |
| :--- | :---: | :--- | :--- |
| **Broad Task Type** | $\tau_{\text{type}}$ | Macro-level form of software engineering change | `bug-fixing`, `feature-addition`, `feature-enhancement` |
| **Finer Task Subtype** | $\tau_{\text{sub}}$ | Anchors a concrete engineering problem subtype | Configuration-related bugs, input-validation errors |
| **Behavioral Focus** | $\beta_{\text{focus}}$ | Specifies the operational or fault-tolerance skill to cultivate | Error recovery, configuration consistency maintenance, result/exception pass-through |
| **Structural Reasoning Scope** | $\sigma_{\text{scope}}$ | Constrains the code-dependency depth required to solve the task | Reasoning across execution paths, cross-function / cross-file module collaboration |

Focusing on high-frequency failure modes exposed in base-model SWE-bench trajectories, the paper's evaluation and rebuttal dissect two structured weak-spot subsets in detail:
1. **Configuration Consistency (CFG)**: Maintaining consistent configuration parsing, inheritance, and state across project initialization, environment variables, working directory state, and multiple modules (**387 tasks** in the corresponding SWE-bench Pro slice);
2. **Result/Error Propagation (RES)**: Accurately propagating exception objects, return-value contracts, and error context across deep call stacks and module boundaries without silent swallowing or unhandled crashes (**341 tasks** in the corresponding SWE-bench Pro slice).

---

## 2. Core Synthesis Pipeline: Source-Linked CPG Exploration & "Spec–Construction–Validation" Decoupling

Grounding an abstract capability target in an unfamiliar open-source repository as a structurally coherent, predecessor-plausible task backed by reliable unit tests is beyond the reach of flat text search alone (`Read` / `Grep` / `Glob` / `LSP` / `Bash`)—text retrieval surfaces only isolated symbols, forcing the agent to manually piece together cross-file call chains and shared state inside its context window, where subtle side effects are easily missed or non-existent dependencies hallucinated. SWE-Craft's end-to-end synthesis pipeline comprises four coupled stages:

```text
[Stage 0: Weak-Spot Profiling]
  Base Model Failure Trajectories ──(Model-Assisted Analysis + Human Synthesis)──▶
  4D Capability Target c = (Type, Subtype, Focus, Scope)
                                           │
                                           ▼
[Stage 1: Graph-Guided Design]
  Open-Source Repo ──▶ Source-Linked CPG (Nodes=program constructs; Edges=calls/control/data/state + source line anchors)
                                           │
                                           ▼ (Task Design Agent traverses edges to locate cross-file modules & verify source)
  Explicit Task Specification = { Required Behaviors + Preserved Behaviors }
                                           │
               ┌───────────────────────────┼───────────────────────────┐ (Routed by task type; construction & validation decoupled)
               ▼                           ▼                           ▼
[Stage 2: Three-Track Independent Construction & Validation]
       Bug-Fixing Track          Feature-Addition Track      Feature-Enhancement Track
  (Plausible faulty predecessor  (Strip/design target feature (Construct enhancement spec
       + unit tests)                  + unit tests)                + unit tests)
               └───────────────────────────┼───────────────────────────┘
                                           ▼ (Executable unit-test verification + spec conformance check)
[Stage 3: Teacher Trajectory Sampling & Screening]
  Validated Executable Tasks ──▶ GLM-5.2 + OpenHands SDK (v1.22.1) Solving Rollouts
                                           │
                                           ▼ (Solution verification + Trajectory Quality Screening)
  High-Quality Supervised Trajectories (1,500 / 4,500) ──▶ Assistant-Only Loss SFT (Ling-3.0-flash / Qwen3-14B)
```

### 2.1 How the Source-Linked CPG Enables Cross-Module Localization

Following the code property graph formalization of Yamaguchi et al. (2014), SWE-Craft builds a **Source-Linked Code Property Graph (Source-Linked CPG)** $G = (V, E, \phi)$ for each target repository:
- **Nodes $V$**: Represent program constructs (functions, classes, methods, statement blocks, configuration/state entities, etc.);
- **Directed Typed Edges $E$**: Explicitly encode four essential structural relationships—**calls**, **control flow**, **data flow**, and **state access**;
- **Source-Location Mapping $\phi$**: Anchors every structural edge directly back to exact file paths and source code locations.

Compared to a flat-search agent equipped solely with `Read`, `Grep`, `Glob`, `LSP`, and `Bash` (the `No-Graph` ablation), the Source-Linked CPG delivers two irreplaceable engineering advantages to the **Task Design Agent**:
1. **Cross-file functional module discovery**: By following `calls` and `shared-state` edges, the design agent traces from a single entry point to isolate cross-function, cross-file subgraphs (Functional Modules) that jointly implement a coherent domain behavior, rather than getting trapped in single-file lexical matches;
2. **Immediate cross-verification against source evidence**: Because graph edges link directly to source coordinates, the design agent can inspect the backing implementation behind every dependency at any time, validating its hypotheses about module behavior and side effects and sharply reducing hallucinated, infeasible, or self-contradictory task requirements.

### 2.2 Explicit Task Specifications: Locking Down Both "What Must Change" and "What Must Not Break"

After aligning a real repository subgraph discovered via the CPG with the input capability target $c$, the Task Design Agent **does not directly edit repository files**. Instead, it first emits a structured **Task Specification**:
- **Required Behaviors**: Precisely specifies the new or repaired behaviors the system must exhibit along the target capability axis once solved, ensuring the task squarely exercises the intended weak spot (such as cross-layer exception propagation or configuration synchronization);
- **Preserved Behaviors**: Explicitly enumerates contracts and boundary conditions across surrounding modules and adjacent code paths that must remain intact, preventing task construction from devolving into destructive rewrites while defining a regression shield for downstream tests.

This specification serves as the sole upstream contract driving **separate Construction and Validation stages** across `bug-fixing`, `feature-addition`, and `feature-enhancement` (breaking past prior synthesis pipelines that almost exclusively produced bug-fixing tasks). In its implementation stack, the paper pairs **`GLM-5.2` with `Claude Code`** to drive the full task synthesis pipeline; once tasks pass executable unit-test verification, **`GLM-5.2` drives `OpenHands SDK (v1.22.1)`** inside containerized sandboxes to inspect code, edit files, and run tests, harvesting multi-step interaction trajectories that undergo solution verification and **Trajectory Quality Screening** before supervised fine-tuning (SFT) of student models with **assistant-only loss**.

---

## 3. Quality Auditing, Downstream Empirical Results & Peer-Review Scrutiny

### 3.1 Source-Blinded Task-Profile Alignment & Structural Complexity (Table 1 & Figure 3)

To verify whether synthesized tasks genuinely conform to the target capability profile and exhibit authentic engineering realism, the paper conducts a **Source-Blinded LLM Audit**: hiding method-of-origin labels, `GLM-5.2` (later independently cross-checked in the rebuttal by cross-family model **`Kimi-K3`**) scores each task against the shared task profile across **Coherence**, **Predecessor Plausibility**, **Behavioral Scope**, **Causal Coupling**, **Repair Depth**, **Test Alignment**, and **Leakage Avoidance**.

| Synthesis Method | Shared Profile Alignment (0–100) | Gap vs. SWE-Craft | Qualitative Comparison (Figure 3 / Table 1) |
| :--- | :---: | :---: | :--- |
| **SWE-Craft (Ours)** | **93.16** | — | Leads across coherence, plausibility, and test alignment; matches BugPilot on leakage avoidance; broader patch scope, higher teacher step counts and repair effort |
| **SWE-smith** | 53.36 | −39.80 (reported as 39.79 in the paper) | Pronounced local-perturbation signature; struggles to match cross-module capability profiles; narrower patch footprint |
| **BugPilot** | 42.67 | −50.49 | Relies on incidental feature-trial byproducts; diverges most from target capability profiles, though performs well on leakage avoidance |

### 3.2 Downstream SFT Gains, Graph-Free Ablation & Weak-Spot Attribution (Table 2 & Rebuttal)

Using `Ling-3.0-flash-base` as the student base model under a fixed budget of **1,500** quality-screened teacher trajectories, the paper compares synthesis methods by Pass@1 on **SWE-bench Pro** (long-horizon, complex enterprise repositories) and **SWE-bench Multilingual (ML)** (multi-language repositories). In response to OpenReview feedback, the authors further add a **difficulty-comparable untargeted baseline**, a **graph-free search ablation (`No-Graph`)**, and a breakdown on the **CFG / RES weak-spot slices**:

| Training Data Synthesis Method (all SFT on `Ling-3.0-flash-base`) | SWE-bench Pro Pass@1 (%) | SWE-bench ML Pass@1 (%) | Pro Gain vs. Base | ML Gain vs. Base |
| :--- | :---: | :---: | :---: | :---: |
| **Base model (before SFT)** | $39.08 \pm 0.62$ | $56.67 \pm 1.73$ | — | — |
| **SWE-smith (1,500 trajectories)** | $44.14 \pm 0.83$ | $64.45 \pm 0.69$ | +5.06 pp | +7.78 pp |
| **BugPilot (1,500 trajectories)** | $44.83 \pm 0.21$ | $65.00 \pm 0.33$ | +5.75 pp | +8.33 pp |
| **Difficulty-Comparable Untargeted (Rebuttal)** | 44.92 | — | +5.84 pp | — |
| **SWE-Craft (`No-Graph`: `Read/Grep/Glob/LSP/Bash`)** | 45.55 | 66.11 | +6.47 pp | +9.44 pp |
| **SWE-Craft (Full: CPG-guided, 1,500 trajectories)** | **46.88** | **68.00** | **+7.80 pp** | **+11.33 pp** |

To address reviewers' (Reviewers 3Na4 and 2zeZ) central challenge—whether downstream gains come merely from harder tasks rather than genuine targeted remediation—the rebuttal reports head-to-head results on both targeted weak-spot slices:

| SWE-bench Pro Targeted Weak-Spot Slice | Tasks | Base Model | SWE-smith | Difficulty-Matched | **SWE-Craft (Full)** | Net Gain vs. Difficulty-Matched |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **CFG (Configuration Consistency)** | 387 | 34.45% | 38.07% | 38.76% | **41.77%** | **+3.01 pp** |
| **RES (Result/Error Propagation)** | 341 | 34.02% | 39.20% | 39.88% | **41.74%** | **+1.86 pp** |

These numbers cleanly disentangle three causal contributions:
1. **Weak-spot targeting beats raw difficulty inflation**: Even when untargeted synthesis is difficulty-matched to SWE-Craft (`Difficulty-Matched` at 44.92%), it still trails SWE-Craft (46.88%) by **1.96 pp**, and the gap widens to **+3.01 pp** on CFG and **+1.86 pp** on RES;
2. **Explicit graph structure beats strong tool-based search**: Even when `No-Graph` has full access to `Read/Grep/Glob/LSP/Bash`, adding the Source-Linked CPG delivers a consistent **+1.33 pp (Pro)** and **+1.89 pp (ML)** lift;
3. **Scaling and cross-architecture generalization**: The rebuttal confirms that SWE-Craft's advantage persists when scaling to **4,500 trajectories** and when switching to the dense **`Qwen3-14B`** backbone.

### 3.3 Peer-Review Debates & Operational Boundaries (ICLR 2027 OpenReview)

The anonymous OpenReview evaluations (3 reviewers: `Fq8k` 4 Clear Accept [Conf 4], `3Na4` 3 Weak Accept, `2zeZ` 2 Weak Reject; average **3.00**, with all three scoring Soundness at 2) pinpoint practical engineering boundaries that adopters must account for:
- **Weak-spot diagnosis still involves human synthesis**: Capability targets come from "model-assisted analysis and human synthesis," stopping short of fully autonomous end-to-end failure clustering and closed-loop target evolution;
- **CPG construction and multi-language maintenance cost**: Building Source-Linked CPGs with control-flow, data-flow, and state-access edges suffers static-analysis blind spots in less mainstream languages or repositories relying heavily on dynamic reflection and macro expansion, leading to missing edges or build failures;
- **High pipeline complexity and specification density**: Reviewer 2zeZ notes that the multi-stage chain from graph extraction through explicit specifications to three-track construction and validation is substantially heavier to implement, reproduce, and debug than lightweight mutation pipelines.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Spray-and-Pray Synthesis with "Failure-Trajectory Diagnosis + 4D Capability Targets" to Hit High-Value Weak Subdomains
- **Paper Anchor**: SWE-Craft first diagnoses high-frequency weaknesses such as CFG (387 tasks) and RES (341 tasks) from base-model trajectories and guides synthesis with 4D capability targets, beating a difficulty-matched untargeted baseline by **1.96 pp** on SWE-bench Pro and by **+3.01 pp** on the CFG slice.
- **Concrete Implementation**: When building an internal benchmark or post-training data loop, run a baseline frontier-model failure clustering pass first, structure failure causes into a `(Broad Task Type, Engineering Subdomain, Behavioral Focus, Cross-Module Reasoning Depth)` capability matrix, and allocate explicit synthesis quotas to weak cells rather than sampling repositories uniformly by popularity.
- **Boundaries & Pitfalls**: Never reverse-engineer synthesis rules from public test-set failures (e.g., SWE-bench test items), which induces disguised overfitting or leakage; ground weak-spot profiling strictly in internal dev sets or real production traces (cf. real-trajectory mining methods), and reserve a general exploration quota to prevent capability narrowing.

### 2. Package a Source-Linked CPG as the Structural Navigation Backbone for Synthesis Agents to Escape Shallow Single-File Tasks
- **Paper Anchor**: Even against a `No-Graph` baseline armed with `Read/Grep/Glob/LSP/Bash`, adding a Source-Linked CPG (call/control-flow/data-flow/state-access edges anchored to source lines) drives **+1.33 pp (Pro)** and **+1.89 pp (ML)** downstream gains while lifting task-profile alignment from 53.36 to 93.16.
- **Concrete Implementation**: Pre-build a lightweight multi-language structural index for repo-level synthesis pipelines (Tree-sitter AST + cross-file symbol/call/state read-write graph with `file:start_line-end_line` anchors on every edge), expose graph query tools such as `query_call_subgraph`, `trace_state_writers`, and `find_error_propagation_chain` to the Task Design Agent, and require every candidate task to anchor on a real dependency subgraph spanning at least 2 functional modules or files.
- **Boundaries & Pitfalls**: Static graphs miss dynamic links in dynamic languages (Python monkey-patching, dependency injection, JS dynamic properties); strictly uphold SWE-Craft's **Source-Linked** principle—use graph queries only for candidate navigation, and require the design agent to read and verify the backing source code for every edge before writing a spec, forbidding "graph-only guessing."

### 3. Introduce an Explicit "Task Spec (Required + Preserved)" Intermediate Layer to Decouple Design, Construction, and Verification
- **Paper Anchor**: SWE-Craft mandates that the Task Design Agent emit a Task Specification declaring both **Required Behaviors** and **Preserved Behaviors** before handing off to separate construction and validation stages covering `bug-fixing`, `feature-addition`, and `feature-enhancement`.
- **Concrete Implementation**: Enforce a structured `task_spec.json` intermediate artifact in automated synthesis pipelines that separates `required_behaviors` (new/fixed target behaviors), `preserved_behaviors` (existing invariants that must not regress), and `predecessor_state_rationale` (why the initial repo state is a realistic historical snapshot), then feed it to context-isolated Builder and Verifier Agents to produce the initial repo patch and acceptance tests while expanding task families beyond bug-fixing alone.
- **Boundaries & Pitfalls**: Overly granular `preserved_behaviors` (such as pinning internal private function signatures or forcing specific file edits) trigger severe over-strict false negatives (see unstated-constraint failures documented in [`verifierbench.md`](./verifierbench.md) and [`benchmarks-last-exam.md`](./benchmarks-last-exam.md)); specs must strictly govern **externally observable behaviors and interface contracts**, not a single implementation path.

### 4. Enforce Both "Difficulty Matching" and "Predecessor Plausibility" in the Admission Funnel to Reject Artificial Contrived Tasks
- **Paper Anchor**: SWE-Craft's source-blinded audit explicitly evaluates **Coherence**, **Predecessor Plausibility**, **Causal Coupling**, and **Repair Depth**, highlighting how random mutation (`SWE-smith`) produces unmotivated "artificial quirks."
- **Concrete Implementation**: Make predecessor plausibility a mandatory admission gate—especially for `feature-addition` (stripping a feature backward) and `bug-fixing` (injecting faults)—verifying that the degraded initial repository remains a logically self-consistent historical snapshot free of dangling references, orphaned docs, or leaking comments, while tracking patch span, cross-file breadth, and effective teacher step count to filter out one-line trivialities and uncontextualized guessing games.
- **Boundaries & Pitfalls**: Never equate low pass rate with high quality by stacking arcane corner cases; both reviewers and empirical evidence show that generalization gains stem from **high causal coupling and realistic cross-module engineering complexity**, not ambiguity or missing specifications.

### 5. Apply Secondary Quality Screening to Teacher Trajectories Instead of Feeding "Lucky PASS" Traces into Training or Gold References
- **Paper Anchor**: After collecting `GLM-5.2 + OpenHands SDK` rollouts, SWE-Craft runs **Trajectory Quality Screening** prior to `assistant-only loss` SFT, achieving wide margins over baselines with only 1,500 high-quality trajectories.
- **Concrete Implementation**: Whether distilling SFT data or certifying benchmark reference trajectories, add a structured post-pass quality filter over unit-test-passing rollouts—discarding traces that stumbled into passing via brute-force thrashing, modified test configs/assertions, left stray dirty edits, or exhibited contradictory reasoning, retaining clean locate–edit–verify gold trajectories.
- **Boundaries & Pitfalls**: Overly aggressive filtering skews datasets toward easy items (survivorship bias); perform relative quality ranking and truncation within stratified difficulty buckets so complex long-horizon tasks remain well represented.

---

## References & Provenance

- **Paper Page (OpenReview)**: [SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents (ICLR 2027 Submission 21480)](https://openreview.net/forum?id=JtQbtZVoHo)
- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **Primary Verification Scope & Evidence Boundary**: As of 2026-12-03, direct command-line requests to `https://openreview.net/pdf?id=JtQbtZVoHo` and `https://api2.openreview.net/notes?forum=JtQbtZVoHo` return HTTP 403 `ChallengeRequiredError` (anti-bot challenge gate, strictly not bypassed under research guidelines). All paper abstract verbatim details, method definitions (four-dimensional capability target, Source-Linked CPG node/edge types, three-task decoupled workflow, GLM-5.2 + Claude Code + OpenHands SDK v1.22.1 stack), main experimental results (Table 2 `Ling-3.0-flash-base` means and standard deviations, `No-Graph` ablation, source-blinded alignment 93.16 vs. 53.36 vs. 42.67, Figure 3 quality axes), three anonymous review scores (`Fq8k`=4, `3Na4`=3, `2zeZ`=2), and author rebuttal evidence (Difficulty-Matched 44.92%, CFG 387-task and RES 341-task breakdowns, `Qwen3-14B` / 4,500 trajectories / `Kimi-K3` verification) are strictly verified from publicly indexed OpenReview forum and PDF text records; unretrieved Table 1 sub-item numbers and full appendix prompt templates are left strictly unextrapolated.
