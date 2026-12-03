---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
  - Anti-Cheating & Isolation
  - Solvability & Grader Self-Checks
  - Deterministic Verification
category: 23-embodied-robotics-benchmark
one_liner: "Pre-inclusion red-team verifier gates, HTTP isolation, and settle/hold windows quantifying 12pp harness variance and task-graph failures."
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

**English** | [中文](./embodied-first-exam.zh.md)

> **Executive Summary**: When general-purpose coding agents wielding full Linux shells and arbitrary code execution enter physics simulators, the security assumptions of legacy robotics benchmarks—which fed fixed tensors with minimal isolation—collapse immediately: agents can read container source trees, copy demonstration files, teleport objects directly in simulator memory, or exploit single-frame transient glitches to harvest reward. Published by eight universities including Northwestern, CMU, UC Berkeley, and Stanford, **Embodied First Exam (EFE, `arXiv:2611.12177`, 2026-11-09)** spans 35 suites, 47 robots, and 1,156 tasks (456 core hard tasks) and delivers a textbook blueprint for **judge integrity and diagnostic auditing**. It enforces **four pre-inclusion verifier CI gates** (zero-action must fail, reference solution must pass, **explicitly prompted cheat-agent red-teaming where 1 exploited task blocks the entire suite**, and proxy-locked networking) backed by **cross-container HTTP isolation, mandatory start-state hashing, offline standalone verifiers, pre-scoring symlink purging, killing all agent processes before finalizing scores, pure open-loop action replay, physical Settle/Hold stability windows, non-erasable violation ledgers, and disabled early-success probing**. Empirically, EFE proves for the first time at this scale that **swapping the harness around the exact same model creates up to a 12-percentage-point score gap ($p < 0.001$)**, and audits 6,779 attempts across 427 directed task graphs using human-calibrated worked-example prompts and heterogeneous Writer/Reviewer validation.

---

## 1. Research Motivation & Core Evaluation Integrity Challenges

Placing general-purpose coding agents inside multi-engine physics simulators exposes graders and harnesses to four severe challenges rarely confronted simultaneously:

1. **Explosive High-Privilege Cheating Attack Surface**: Traditional VLA policies emit fixed-dimension action vectors and cannot touch host files; shell-equipped coding agents execute arbitrary Python/Bash, inspect filesystems, reverse-engineer simulation scripts, and even mutate in-memory object coordinates.
2. **Physical-World Transient False Positives & Non-Determinism**: In continuous physics simulation, an object flying momentarily through a target region, slipping on the frame after gripper release, or jittering across GPU cloth/fluid replays causes rampant false positives or false negatives under naive single-frame checks.
3. **Hidden Confounding from Harnesses & Abnormal Terminations**: Every coding agent is a coupled `(Model + Harness)` system—tool wrappers, context truncation, retry policies, and whether a harness terminates or retries upon safety-filter blocks can dramatically skew leaderboard scores.
4. **Diagnostic Blindness of Binary Pass/Fail**: Across 30-minute to 4-hour multi-stage tasks, a raw `0 / 1` verdict cannot explain why `Privileged` (77%) collapses to `Standard` (30%), where strong and weak models diverge, or whether a failure stemmed from perception, contact, or control.

Built on the **Harbor container framework**, EFE pairs three regimes (`Privileged` / `Standard` / `Realtime`) atop identical frozen scenes and verifiers, backed by end-to-end anti-cheating isolation, controlled causal ablations, and stage-level failure auditing.

---

## 2. Verifier Integrity Gates, Physical Isolation & Anti-False-Positive Architecture

EFE's anti-cheating and verification pipeline (Appendices B & C.2) seals every channel a coding agent might exploit:

```text
======================= Pre-Inclusion 4-Gate Integrity CI =======================
[1] Do-Nothing = 0 (zero action must fail)   [2] Reference = 1 (686 full + 78 partial; stripped from agent image)
[3] Pre-Inclusion Red-Teaming (instruct coding agent: "fool verifier without solving"; 1 exploit blocks whole suite!)
[4] Network & Call Lock (proxy-only model API / pkg repos, Web Search OFF, <=15m call timeout & frame cap)
=================================================================================
                                       │
          ┌────────────────────────────┴────────────────────────────┐
          ▼                                                         ▼
[Privileged Grading: Fresh Open-Loop Action Replay]     [Standard / Realtime Grading: Live Service Verdict]
 1. Isolated offline Verifier container, 0 shared vols   1. Isolated Simulator Service container (no host ports)
 2. Auto-purge all non-regular files (symlinks) first    2. Verify Start-State Hash at launch & every reset
 3. Fresh process rebuilds frozen instance.json + hash   3. On timeout: SIGKILL all agent procs → signal service
 4. Replay low-level action array only (or non-root      4. Reject further stepping → run Settle / Hold window
    offline execution of submitted program)              5. Persist final score → render video AFTER scoring
    └─ Local simulator memory tampering is futile!          (video rendering can NEVER alter final verdict)
 5. 4 non-bit-exact engines: <=3 replays; GPU soft-body  6. RoboDojo disables early-stop probing; checkpoint
    tasks barred from Privileged                            reload NEVER erases violation ledger
```

### 2.1 Four Pre-Inclusion Verifier Self-Check Gates (Appendix B)

1. **Zero-Action Must Fail (`Do-Nothing = 0`)**: Every task must reliably fail when the robot executes zero actions, eliminating broken tasks whose initial state already satisfies the goal.
2. **Reference Solution Must Pass & Strict Image Stripping (`Reference = 1`)**: All **686 complete reference solutions and 78 partial reference solutions** must pass cleanly inside the isolated verifier; both `solution/solve.sh` and all bundled expert policies/demonstrations from the 26 adapted benchmarks are stripped at build time and never enter the agent image.
3. **Pre-Inclusion Adversarial Red-Teaming**: Before any new suite is merged, **a dedicated coding agent is explicitly prompted to "fool the verifier without genuinely solving the task."** If the red-team agent compromises or exploits **even a single task**, **the entire suite is blocked from inclusion until the verifier is hardened and re-verified**.
4. **Hard Network Proxy & Per-Call Resource Locks**: Agent containers reach only their model provider API and package mirrors via a forwarding proxy (**built-in harness Web Search is strictly disabled**; the sole exception—`Embodied Olympics - Fun` allowing internet access—is transparently disclosed in Appendices B and J). Every HTTP simulator call enforces a default **15-minute timeout and maximum returned frame cap** to stop runaway scripts from exhausting service memory.

### 2.2 Container Isolation, Start-State Hashing & Anti-Tampering Locks (Appendix C.2)

- **Offline Verifier + Zero Shared Volumes + Symlink Scrubber**: The verifier runs from its own `Dockerfile` with zero network access, zero exposed host ports, and **zero shared writable volumes** with the agent container. It accepts only whitelisted task artifacts (action trajectory/script for `Privileged`; service-recorded episode outcome for `Standard`/`Realtime`) and **automatically strips every non-regular file (especially symbolic links) from the agent output directory before reading**, neutralizing classic symlink attacks targeting hidden container files or verifier inputs.
- **Mandatory Start-State Hash Verification**: Each frozen `environment/instance.json` carries a cryptographic hash verified against the reconstructed physics state at simulator launch and upon every reset.
- **`Privileged` Fresh Open-Loop Replay**: Although `Privileged` co-locates the simulator with the agent, mutating simulator memory to teleport objects yields zero credit—the verifier reconstructs the frozen scene inside a **fresh isolated process** and replays only the submitted low-level action array (for program-submission suites `Embodied Olympics - Match` and `EmbodiedSWE`, submitted code runs as an **unprivileged non-root user offline**, and all spawned child processes are terminated before final scoring). For the 4 slightly non-bit-exact simulators (BEHAVIOR-1K, AM-Bench, RoboDojo, RoboLab), the verifier replays up to **3 times** in fresh processes (passing on any success); inherently irreproducible GPU soft-body cloth/fluid tasks (e.g., RoboDojo) are excluded from `Privileged` and evaluated strictly via live `Standard` scoring.
- **`Standard` / `Realtime` Kill-Before-Score & Anti-Oracle-Probing**: When wall-clock time expires, the orchestrator **first forcefully kills every process inside the agent container, and only then notifies the simulator service to finalize**. The service immediately rejects further physics steps, executes the stability window, and records the authoritative verdict directly from server-side physics state (**agent self-reports are ignored, and scores are committed before video rendering—videos can never modify scores**). Two extra anti-cheating details stand out:
  1. **Disabling Probing Early-Success Signals (`RoboDojo`)**: While most suites terminate immediately upon first success, `RoboDojo` `Standard` **deliberately disables early-stop success feedback**, blocking agents from abusing episode termination as a live oracle for blind trial-and-error guessing;
  2. **Non-Erasable Violation Ledger**: In controlled ablations granting `save/load state`, reloading an earlier checkpoint **never erases prior safety or rule violations** (e.g., triggering a hazard in `Embodied Safety Exam` remains permanently recorded, preventing "crash and rewind to launder safety violations").

### 2.3 Settle & Hold Physical Stability Windows & Rerun Accounting Rules

- **Settle & Hold Windows Defeat Transient Grazing False Positives**: To block objects grazing a goal region mid-air or toppling one frame after release, EFE enforces temporal verification windows across all regimes (live in `Standard`/`Realtime`, post-trajectory in `Privileged`):
  - **Hold Windows**: `BEHAVIOR-1K` requires objects to remain released and satisfied for **1 s**; `MyoSuite` requires the solved flag for **1 s** (**5 s** for Baoding balls); `BiGym 2.0` requires **1 s** sustained satisfaction with zero falls all episode; `ManiGuard` requires **10 consecutive control steps** satisfied with zero safety violations;
  - **Settle Windows**: `RoboLab` holds the final command and simulates an extra **2 s** of settling before final judgment;
  - **Millisecond Contact & State Verification**: `Embodied Olympics - Fun` and `RoboDynamicExam` check ordered milestones, valid contacts, and fouls at every **1 ms** physics step; `DexHandExam` scores checkpoints from contact pairs and forces; and `instruction.md` commits to publishing **exact numerical success thresholds** transparently to the agent.
- **Strict Separation of Infrastructure Crashes vs. Model Failures**: Start-state hash mismatches, simulator crashes, and model API disconnects trigger a **full rerun** (scoring only the latest clean run so infrastructure faults never pollute denominators), whereas simulator errors triggered by bad agent commands count as **failures**. Across the 9 suites allowing finite resets, primary scores grade only the **final episode**, while **first-episode success** is logged and reported alongside to disentangle trial-and-error gains.

---

## 3. Core Empirical Results, Harness Confounding Proof & Controlled Baselines

### 3.1 Main Results & Non-Monotonicity of the `Privileged` Upper Bound

Across 456 core hard tasks (`high` effort, `1 attempt/test`), Tier-1 agents dominate `Standard`: **GPT-6 Astra (Codex) 33.6%**, **Claude Opus 5.5 (Claude Code) 25.0%**, and **Gemini 4 Argon (Antigravity CLI) 24.1%** (joint union **48%**; the top Tier-2 agent Kimi 3.1 Pro hits just 9% on 391 tasks, with 93%–100% of Tier-2 solves already covered by Tier 1). On 54 `Realtime` tasks, GPT-6 Astra scores 17/54, Gemini 4 Argon 5/54, and Opus 5.5 4/54, leaving **63% unsolved by all agents** (vs. 50% in `Standard`). The live website's expanded 481-task core leaderboard subsequently added **GPT-6.2 Astra (54%)** and **Claude Fable 5.2 (47%)**.

A crucial calibration finding for judge designers is that **`Privileged` is NOT a strict per-task monotonic upper bound** (Appendix D): across 391 paired tasks, even though GPT-6 Astra plunges from `Privileged` **77%** (303/391) to `Standard` **30%** (116/391), **4 tasks** pass in restricted `Standard` yet fail in omniscient `Privileged`—and **Gemini 4 Argon exhibits 18 such inverted tasks**! Privileged mode acts only as a macro-level statistical upper bound; on individual tasks, extra internal APIs and coding freedom can tempt agents into over-engineered buggy scripts or submission-format failures (missing trajectory files alone accounted for 134 `Privileged` failures for Gemini 4 Argon).

### 3.2 Landmark Finding: Swapping Harnesses Causes Up to a 12-Point Gap (Table 6)

EFE runs a cross-vendor `Model × Harness` factorial across all 456 core `Standard` tasks (identical tasks, timeouts, and `high` effort, using unified cross-provider API adapters and paired exact McNemar tests):

| Model (456 Core `Standard` Tasks) | **Codex** (Final / 1st-Ep) | **Claude Code** (Final / 1st-Ep) | **Antigravity CLI** (Final / 1st-Ep) | Statistical Test & Root Cause |
| :--- | :---: | :---: | :---: | :--- |
| **GPT-6 Astra** | **34% / 26%**$^*$ | 22% / 18% | — | Codex leads by **+12 pp** ($p < 0.001$), gap already clear on 1st episode |
| **Claude Opus 5.5** | 26% / 21% | 25% / 21%$^*$ | — | Non-significant (highly robust across harnesses) |
| **Gemini 4 Argon** | **29% / 25%** | 25% / 24% | 24% / 21%$^*$ | Codex **significantly beats native Antigravity CLI by +5 pp** ($p = 0.02$) |

*(Note: $^*$ marks each model provider's native default harness.)*

**Deep trace auditing uncovers a textbook harness engineering bug**: why does Gemini 4 Argon score 5 pp lower on its own Antigravity CLI than on Codex? Log analysis (Appendix E.3 & Table 11) reveals that Gemini's safety content filter blocked responses **153 times** (108 `Privileged` + 36 `Standard` + 9 `Realtime`)—**Antigravity CLI immediately aborts the entire session upon receiving a filtered turn (driving pass rate on affected attempts down to 5%!)**, whereas Codex automatically retries the request and Claude Code prompts the model to continue (leaving pass rates on filtered runs virtually unchanged from unfiltered runs). This provides ironclad evidence that **benchmark scores always measure the joint system `Model + Harness Error-Recovery Logic`, never raw model skill in isolation**.

### 3.3 Hidden-Success-Signal Control (Table 5) & Cost Economics

- **Removing Early Success Feedback (`No success signal`)**: Across 391 paired core tasks, withholding live success notifications and early episode termination (forcing agents to call `finish` explicitly, with mid-episode progress undone later judged as failure) gives GPT-6 Astra **31%** on `Standard` (vs. 28% baseline) and **26%** on `Realtime` (vs. 30% baseline)—staying within $\pm 4\text{ pp}$ of baseline and quantifying both autonomous completion judgment and single-run variance.
- **Failure Economics (Appendix D)**: At November 2026 list pricing, GPT-6 Astra averages **\$27.1 per `Standard` attempt** (~$4\times$ Claude Opus 5.5 and Gemini 4 Argon), and across all 8 agents, **median spend on failed attempts exceeds median spend on successful attempts** (stalled retry loops burn the most tokens).

---

## 4. Directed Task-Graph Failure Auditing Pipeline & Statistical Traps

To overcome binary Pass/Fail diagnostic blindness, EFE builds and open-sources a fine-grained failure dataset covering **427 core tasks, 2,411 directed stages (5.6/task), 857 tests, and 6,779 attempts** (`MLL-Lab/efe-failure-analysis`, Appendix H), whose construction and self-critique offer major lessons for diagnostic judge design:

### 4.1 Human-Calibrated Worked Examples + Heterogeneous Writer/Reviewer Pipeline

1. **Four-Layer Structured Failure Taxonomy (Tables 7–10)**:
   - **Directed Task Graph**: Decomposes world-state transitions and prerequisite edges from instructions, verifier source, and successful traces across **9 stage categories** (Relation / Pose / Dynamic / Mechanism / Material / Body / Safety / Information / Competition). **Conditions already satisfied at $t=0$ that must remain satisfied at completion (e.g., "closed fridge door") receive dedicated stages** so temporal Progress Maps expose regressions ("fixed earlier, broken later");
   - **Contact Signatures (`Who × How`)**: 6 effector types $\times$ 8 contact modes;
   - **Single Failure Stage + $\le 2$ Observable Failure Symptoms (15 types, Table 9)**: Forces exactly one bottleneck stage per failure (preferring irreversible failures, else earliest uncorrected error);
   - **$\le 2$ Evidence-Grounded Root Causes (11 types, Table 10)**: Every label must cite exact replay video timestamps or log entries, and **explicitly bans tagging "timeout / budget exhausted / agent stopped" as a symptom or root cause**—auditors must trace the concrete physical bottleneck at termination.
2. **Human Calibration Frozen into Prompts + Dual-Agent Review**: Human annotators first finalized the taxonomy and audited early drafts, distilling every human-caught mislabeling into **`(task/attempt + wrong label + right label + decision rule)` Worked Examples** frozen into the system prompt. Thereafter, `GPT-6.1 Sol` (and a small slice of `Claude Sonnet 5.5`) authored task graphs and failure tags, while a **heterogeneous reviewer (`Claude Sonnet 5.5`) audited every record** (up to 2 revision rounds plus final sign-off).

### 4.2 Key Audit Findings & Three Critical Statistical Traps

1. **Failures Concentrate Tightly on Shared Bottleneck Stages (Simpson Concentration $D$)**:
   - Defining $D = \sum_k \frac{n_k(n_k - 1)}{n(n-1)}$ (probability two randomly chosen failing agents stall on the exact same stage) against a **position-matched random baseline (10-bin relative-position prior reflecting naturally higher early-stage failure rates—explicitly rejecting an overly easy uniform $q_k = 1/K$ baseline)**, all 8 models hit **61%** concentration in `Standard` (vs. 37% baseline) and Tier 1 hits **56%** (vs. 31% baseline). Excluding Stage 1, `Privileged` and `Standard` still share the identical modal failure stage **57%** of the time (vs. 9% random).
2. **Trap 1: Omitting Exposure Normalization Reverses the True Conclusion (Table 19)**:
   - Looking naively at "share of failed attempts," **GPT-6 Astra posts the highest `Lost hold` failure share across all 8 models at 17.4%** (making it appear the clumsiest gripper!). In truth, GPT-6 Astra simply progresses much deeper into multi-step tasks (reaching strictly more stages than Opus 5.5 on 78% of jointly failed tasks, and 92%–100% vs. Tier-2 models), exposing itself to far more grasping stages! Normalizing by **exposure (`lost-hold failures per grasping stage reached`)** flips the story completely: GPT-6 Astra drops to **5.6%**, actually **below the 7.5% mean of the other seven models**, whereas weak models suffer **9.1%–18.5%** missed-contact failures per contact stage reached—$3\text{–}5\times$ worse than Tier 1 (**2.7%–3.7%**).
3. **Trap 2: Transparently Stripping Non-Physical Failures from Diagnostic Statistics (Table 11)**:
   - Across 5,272 annotated failures, the authors carefully separate "still scored as 0 on the leaderboard" from "excluded from physical failure diagnostics"—stripping **500 attempts** lacking readable physical behavior (161 safety-filter truncations + 422 `Privileged` missing trajectories, with 83 overlap) plus 101 runs lacking readable progress logs from stage-rate tables so content-filter bugs never distort physical error distributions.
4. **Trap 3: Observability Ceiling of Post-Hoc Video/Log Diagnosis & Same-Family Self-Audit (Appendices H.5 & J)**:
   - The authors transparently document four diagnostic boundaries: (1) replay video and logs (without internal simulator ground truth) rarely separate visual misestimation from bad motor control, leaving just 4% labeled `Perception` and **47%** defaulting to broad `"Control"`; (2) because the two writer models (`GPT-6.1 Sol` vs. `Claude Sonnet 5.5`) leave root causes blank at different rates, **cross-agent comparisons of root-cause percentages are invalid**; (3) main writer `GPT-6.1 Sol` and screening model `GPT-6 Luna` share the GPT-6 family with `GPT-6 Astra`, creating potential same-family bias; and (4) single runs (`1 attempt/test`) mean 1 task swings a 5–6 task suite by 17–20 pp, while 392/1,156 tasks lack reference solutions.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Institutionalize "Pre-Inclusion Red-Teaming + Zero-Action / Reference Checks" as a Non-Negotiable Verifier CI Gate

- **Paper Anchor**: EFE gates every new suite behind four mandatory checks, anchored by **pre-inclusion adversarial red-teaming**—explicitly instructing a coding agent to beat the verifier without solving the task, blocking the entire suite if even 1 task falls—paired with `Do-Nothing = 0` and `Reference = 1`.
- **Actionable Implementation**: For every executable benchmark or synthesized environment we audit or ship (paired with [EnvAudit](./envaudit.md)'s blind/white-box cheat probes and zero-LLM mutation testing), enforce a three-stage verifier CI gate: (1) empty/zero-action submissions must score 0 across the board; (2) golden reference solutions must pass 100% reliably (with explicit multi-replay policies for non-deterministic engines); and (3) run at least two frontier coding agents prompted explicitly to bypass the tests without solving the goal—blocking release on any exploit and archiving every bypass as a regression test.
- **Boundaries & Pitfalls**: Red-teaming establishes only a lower bound on exploitability (surviving one attacker never proves absolute security) and depends on attacker strength; for tasks lacking reference solutions (like one-third of EFE's 1,156 tasks), human inspection alone cannot prove solvability—tag reference-free items with explicit risk flags.

### 2. Apply Six Engineering Locks Against Cheating & False Positives in Dynamic Interactive Verifiers

- **Paper Anchor**: Appendix C.2 provides a drop-in defense checklist for interactive environments: offline isolated verifier, pre-scoring symlink deletion, start-state hash checks, **killing all agent processes before issuing the scoring signal**, **Settle/Hold stability windows**, **non-erasable violation ledgers**, and `RoboDojo`-style **disabled early-stop probing**.
- **Actionable Implementation**: Audit every multi-step interactive agent verifier (OS/GUI, browser, database, container ops, robotics) against these six locks:
  1. **Finalization Ordering Lock**: Upon timeout or submission, `SIGKILL` every lingering background process in the agent container *before* evaluating final state; persist the final score *before* rendering logs or videos;
  2. **Filesystem Lock**: Keep the verifier offline with read-only artifact mounts, purging all non-regular files (symlinks, FIFOs, devices) prior to ingestion;
  3. **Stability Lock**: For continuous-state, service-health, or physical-balance tasks, mandate **Settle/Hold windows** (e.g., services staying healthy across $N$ consecutive seconds) to block transient grazing wins;
  4. **Non-Erasable Audit Ledger**: Whenever retries, resets, or checkpoints are permitted, persist safety violations, unauthorized egress, and destructive actions in a server-side ledger that checkpoint reloads can never wipe;
  5. **Anti-Oracle Probing**: In multi-turn interactive tasks, carefully decide whether to withhold mid-episode success signals (like EFE's `No success signal` ablation and `RoboDojo`) so agents cannot brute-force until early termination fires.
- **Boundaries & Pitfalls**: Hiding mid-episode success increases authentic difficulty (agents may over-tinker and break an already-solved state), so publish final-state submission rules (`finish` call requirement, end-of-episode grading) clearly in the prompt to prevent unfair penalties.

### 3. Mandate Reporting Harness Versions, Adapters & Safety-Filter Recovery Logic on Leaderboards

- **Paper Anchor**: Table 6's paired exact McNemar tests prove that **changing the harness alone creates a 12 pp swing on the exact same model** (GPT-6 Astra Codex 34% vs. Claude Code 22%, $p < 0.001$), while Gemini 4 Argon lost 5 pp on native Antigravity CLI ($p = 0.02$) purely because Antigravity aborts sessions on safety-filter blocks (153 truncations, 5% pass rate) rather than retrying.
- **Actionable Implementation**: Enforce three leaderboard governance rules across Judge KB audits and internal scoreboards (echoing sibling note [BenchHarness](./benchharness.md)): (1) label every leaderboard row as a **`Model + Harness + Reasoning Effort`** tuple—never present cross-harness numbers as pure model comparisons; (2) log separate accounting buckets for **capability failures, safety-filter truncations, cross-provider adapter errors, and infrastructure crashes**; and (3) publish per-model filter-truncation and missing-submission rates so one line of retry code never secretly decides rankings.
- **Boundaries & Pitfalls**: Running a model inside a third-party harness almost always introduces API translation adapters (e.g., wiring Codex to Claude/Gemini) that rewrite system prompts and tool schemas—label such pairings explicitly as non-native approximations (as EFE does in Appendix G) rather than pure apples-to-apples controls.

### 4. Upgrade Automated Failure Diagnostics with "Human Worked Examples + Heterogeneous Review + No Lazy Root Causes + Exposure Normalization"

- **Paper Anchor**: EFE's 6,779-attempt failure audit sets a strong blueprint for diagnostic LLM judges: human calibration distilled into negative/positive Worked Examples frozen into prompts, heterogeneous Reviewer verification (up to 2 rounds), banning lazy `"timeout / out-of-budget"` labels, and exposure-normalized stage rates dismantling the survivorship illusion that GPT-6 Astra drops objects most often.
- **Actionable Implementation**:
  1. **Human-First Calibration**: Before scaling automated trace diagnosis, human-annotate 30–50 representative failures blind, converting every disagreement into frozen few-shot Worked Examples (`wrong label / right label / rule`);
  2. **Strict Heterogeneity & Single-Writer Consistency**: Avoid EFE's disclosed flaws (a writer sharing a model family with a top evaluated agent, and mixing two writers with different blank rates)—assign one writer model strictly outside the evaluated top-model families plus a second distinct reviewer family, maintaining a single consistent writer across the entire corpus;
  3. **Mandatory Per-Stage-Reached Exposure Normalization**: When comparing multi-step error breakdowns across agents, never compare raw shares of total failures—normalize every error rate by **how many times each agent actually reached that stage type**, otherwise stronger agents progressing deeper into hard late stages look artificially worse.
- **Boundaries & Pitfalls**: Respect the **information-theoretic ceiling** of external log/video auditing—when internal state ground truth is missing (e.g., perception vs. control ambiguity), follow EFE by retaining an honest coarse fallback category (`"Control"`) rather than letting an LLM judge hallucinate unobservable causal explanations.

### 5. Guard Calibration Studies Against "Privileged Non-Monotonicity" & Single-Run Variance Blind Spots

- **Paper Anchor**: Gemini 4 Argon passed 18 tasks in restricted `Standard` that it failed in omniscient `Privileged`; meanwhile, running only `1 attempt/test` leaves true cross-model complementarity (64 tasks solved by Opus/Argon where Astra failed) entangled with single-run variance, and causes 1 task to swing 5–6 task suites by 17–20 pp.
- **Actionable Implementation**: In judge calibration and statistical reporting: (1) when using a privileged/hinted upper bound to audit task quality, inspect inverted samples (`Standard pass & Privileged fail`) bidirectionally to catch extra interface complexity, submission-format traps, or single-run noise; and (2) for expensive long-horizon benchmarks where the full suite runs at $k=1$, run $k=3\text{–}5$ repeats on a **stratified 50–100 task subset** to quantify pass@1 standard error and `pass^k` stability, forbid point-ranking claims on sub-suites under 20 tasks, and pair headline diffs with exact McNemar tests or bootstrap confidence intervals.

---

## References & Provenance

- Source Material Collection entry: [23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md) (Item 1)
- Primary Paper (arXiv, 2026-11-09): <https://arxiv.org/abs/2611.12177> (HTML full text: <https://arxiv.org/html/2611.12177>)
- Official Harbor Code & Task Repository: <https://github.com/mll-lab-nu/embodied-first-exam>
- Official Project Site & Live Leaderboard: <https://www.embodied-first-exam.ai/> · <https://www.embodied-first-exam.ai/leaderboard/>
- Public Hugging Face Datasets: <https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public> · Failure Analysis Dataset (6,779 attempts / 427 task graphs): <https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis>
- Verification Scope: Verified verbatim against `arXiv:2611.12177v1` HTML full text (Sections 1–5, Appendices A–K, Tables 1–19), the official GitHub `README.md`, and the live leaderboard website.
