---
title: "SWE-smith: Scaling Data for Software Engineering Agents"
short_name: SWE-smith
year: 2025
authors: Stanford University, Princeton University, Alibaba Qwen (John Yang, Kilian Lieret, Carlos E. Jimenez, Alexander Wettig, Kabir Khandpur, Yanzhe Zhang, Binyuan Hui, Ofir Press, Ludwig Schmidt, Diyi Yang)
tags:
  - Sandbox & Runtime
  - Automated Synthesis Loops
  - Task Design
category: 21-data-synthesis
one_liner: Inverts environment setup order to build 128 unified repo snapshots and 50K executable SWE tasks, training a 40.2% SOTA model cheaply.
links:
  paper: https://arxiv.org/abs/2504.21798
  code: https://github.com/SWE-bench/SWE-smith
  dataset: https://huggingface.co/datasets/SWE-bench/SWE-smith
  site: https://swesmith.com/
---

# SWE-smith: Scaling Data for Software Engineering Agents

**English** | [中文](./swe-smith.zh.md)

> **Executive Summary**: A landmark software-engineering data synthesis work jointly published by Stanford, Princeton, and Alibaba Qwen as a **NeurIPS 2025 Datasets & Benchmarks Spotlight**. Confronting the three deadlocks of traditional SWE-bench collection ("find historical PRs first, then retroactively reconstruct stale dependency environments per instance")—heavy human labor (hundreds of engineer-hours), per-instance Docker storage explosion ([SWE-Gym](./swe-gym.md) consumes 6 TB for just 2.4K tasks), and abysmal PR yield (only 2.46%)—SWE-smith introduces an **inverted "unified snapshot environment first, in-place batch defect synthesis second" paradigm**. Using SWE-agent semi-automatically to configure unified execution environments across **128 zero-overlap open-source Python repositories** (just **125 Docker images / 290.54 GB**, roughly **500×** smaller than an equivalent SWE-bench footprint), the framework synthesizes bugs in place via four engines—**LM Generation (Modify/Rewrite), Procedural AST Mutation (13 zero-cost operators), Same-File/Same-Module Bug Combination, and LM Historical PR Mirroring**—then filters them through a 2-minute Fail-to-Pass (F2P) unit-test execution funnel to produce **50,137 executable tasks** (paper full release, built for only **\$1,360** and ~**20 human hours**; the open-source repository has since expanded to 12 programming languages, with the main Hugging Face dataset reaching 59,136 instances / 222 images). Fine-tuning `Qwen2.5-Coder-Instruct-32B` on just **5,016** successful Claude 3.7 Sonnet trajectories yields **SWE-agent-LM-32B**, achieving **40.2% (+33.4 pp) on SWE-bench Verified and 30.7% on Lite** under **single-attempt Pass@1 with zero inference-time scaling**, setting a new open-weight SOTA.

## 1. Motivation & Paradigm Inversion: Breaking the "Impossible Trinity" of SWE Dataset Scale and Storage

Open-source software engineering (SWE) agent training corpora have long suffered from polarization: scraping static GitHub PRs (`SWE-bench-train` 19K, `SWE-fixer` 115K) lacks executable sandboxes and test feedback, confining models to static patch imitation or brittle lexical similarity; conversely, building real historical execution environments via the SWE-bench recipe ([SWE-Gym](./swe-gym.md) 2.4K / 11 repos, R2E-Gym 4.6K / 10 repos) runs headlong into the harsh funnel of "historical PR must simultaneously link an issue, modify tests, and survive manual dependency reconstruction across legacy commits."

SWE-smith completely inverts the workflow—**build one unified execution environment at a repository's latest snapshot first, then continuously synthesize defect tasks that break existing unit tests inside that single environment**:

| Open-Source SWE Training Dataset (Table 2) | Task Scale | Repos Covered | Executable Env | Data Source | Total Image Storage |
| :--- | :---: | :---: | :---: | :---: | :---: |
| R2E (Jain et al., 2024) | 0.25K | 137 | ✅ | Synthetic | 270 GB |
| R2E-Gym Subset (Jain et al., 2025) | 4.6K | 10 | ✅ | Synthetic | 4 TB |
| SWE-bench-extra (Nebius, 2024) | 6.38K | 2K | ✅ | Real PRs | Unreported |
| SWE-bench-train / SWE-fixer | 19K / 115K | 37 / 856 | ❌ | Real PRs | — |
| [SWE-Gym](./swe-gym.md) (Pan et al., 2024) | 2.4K | 11 | ✅ | Real PRs | 6 TB |
| **SWE-smith (this work)** | **50.1K** | **128** | **✅** | **Synthetic + PR Mirror** | **295 GB (measured 290.54 GB)** |

In an end-to-end head-to-head benchmark on `pallets/flask` (Appendix C.2), the cost and throughput gains of inverting the pipeline are striking:

| Comparison Axis (`pallets/flask` Case Study) | Traditional SWE-bench Collection | SWE-smith Inverted Synthesis (LM Modify only) | Efficiency Multiplier |
| :--- | :---: | :---: | :---: |
| Raw PRs / Candidate Patches → Valid Tasks | 2,434 PRs → 107 pre-filtered → **11 tasks (0.45%)** | 402 candidates → **267 tasks (66.4%)** | **24.3×** valid tasks |
| Human Setup & Verification Effort | **38 human hours** (multi-version dependency setup) | **10 minutes** (single snapshot env setup) | **228×** less labor |
| Amortized Time & API Cost per Valid Task | **207.3 min / task** | **10.6 sec / task** (23m gen + 14m val) + **\$0.00613** | **>1,100×** faster |
| Test Coverage Breadth (**Bug Coverage**) | **7.25%** (breaks only 15 / 207 tests) | **89.03%** (breaks 422 / 474 tests) | **12.3×** broader coverage |

Furthermore, because each `(repo, commit)` requires only **1 Docker image** rather than 1 per task (5–6 GB each), scaling to 50K tasks consumes just **290.54 GB** (versus **50–150 TB** for SWE-bench at the same scale—a **500×** savings). The task instance schema also simplifies drastically (Appendix A.1: requiring only `repo / instance_id / base_commit / patch / problem_statement / created_at / FAIL_TO_PASS / PASS_TO_PASS`, completely eliminating cross-version fields like `version`, `environment_setup_commit`, and `hints_text`, with reversing `patch` serving directly as the gold solution).

## 2. Unified Environment Construction & Full Breakdown of the Four Task Synthesis Engines

```text
[Stage 1: Decontaminated Repo Selection & Semi-Automated Setup (PyPI Top 5,000, Nov 2024)]
  • Filter: GitHub Stars ≥ 1,000, permissive/non-commercial OSS licenses (Table 6), strictly excluding all 12 SWE-bench test repos
  • Setup: SWE-agent + Claude 3.5 Sonnet reads CONTRIBUTING.md, installs deps, runs pytest (cap 150 steps/$2; avg 17 steps/$0.72/<2 min)
  • Light human check: extract install/test commands (~7 min/repo) + reuse test parser (~1 min/repo), requiring ≥80% baseline tests pass
  • Output: 128 Python repos (17 discarded, ~18–20 human hours total, $160), frozen into 125 Docker images (290.54 GB)
                                          │
                                          ▼
[Stage 2: Four Repo-Agnostic Bug Synthesis Engines → 100,074 Candidate .diff Patches]
  ├── (1) LM Generation (o3-mini): AST-extract non-test funcs/classes → LM Modify (inject logic bug) / LM Rewrite (mask body; rewrite from sig+docstring)
  ├── (2) Procedural AST (0 cost): 11 complexity/structure pre-filters + 4 families of 13 probabilistic AST mutation operators
  ├── (3) Combine Bugs   (0 cost): non-overlapping combos from verified single-func pool via Same-File (Alg.1) or Same-Module depth=2 tree (Alg.2)
  └── (4) PR Mirroring   (o3-mini): fetch real 2023+ PRs editing ≤8 files; have reasoning model rewrite inverted PR file-by-file on latest snapshot
                                          │
                                          ▼
[Stage 3: Deterministic F2P Execution Verification Funnel (2-Minute Timeout Cutoff)]
  • Apply patch & run full test suite (swesmith/harness/valid.py): keep only patches breaking ≥1 passing test (F2P ≥ 1) within <2 min
  • Push as branches to mirror repos → 50,137 valid tasks (50.1% yield; mean 381 tasks/repo, max pandas at 2,277 tasks)
                                          │
                                          ▼
[Stage 4: SWE-bench Verified-Style Issue Text Synthesis ($0.0254/task)]
  • Inputs: 1 random Verified exemplar + bug diff + F2P list + 1 random F2P test source + error log → natural GitHub Issue description
```

### 2.1 Four Bug Synthesis Engines & Full Dataset Statistics (Tables 1, 10, 12, 14)

| Synthesis Strategy | Repos Covered | Candidate Patches | Valid Tasks | Yield % | Cost / Candidate | Median F2P (IQR) | Median Lines / Funcs / Files | Difficulty (1–9)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LM Modify** (inject bug) | 108 | 31,950 | 17,887 | 56.0% | 0.38¢ | 4 (1–17)† | 3 / 1 / 1 | **3.304** (easiest) |
| **LM Rewrite** (blind rewrite) | 128 | 11,908 | 4,173 | 35.0% | 3.93¢ | 4 (1–17)† | 24 / 1 / 1 | **5.272** (harder) |
| **Procedural AST** (13 ops) | 121 | 38,857 | 15,641 | 40.2% | **0.00¢** | 7 (2–32) | 5 (7†) / 1 / 1 | **3.596** (moderate-easy) |
| **Combine Bugs** (file+module) | 124 | 10,416 | 10,092 | **96.9%** | **0.00¢** | **15 (5–48)** | 11 (19†) / **2** / 1–2 | **5.720** (hardest) |
| **PR Mirroring** (inverted PR) | 108 | 6,934 | 2,344 | 33.8% | 5.53¢ | 3 (1–14) | 14 (20†) / **2** / 1–2 | **4.876** (near-real) |
| **Full Dataset (Total)** | **128** | **100,074** | **50,137** | **50.1%** | **2.32¢** | **6** | **5** | **5.27–5.72** |

> *Note: First median-edited-lines values are from Table 1; values marked `†` are from Table 12 (which reports combined LM as 6 lines / F2P 4). Difficulty scores come from a Qwen2.5-32B judge fine-tuned on 1,699 human time-effort labels mapped to easy=1 / med=5 / hard=9 (reference points: SWE-bench **5.014**, Verified **3.960**, [SWE-Gym](./swe-gym.md) **5.625**). Total dataset construction cost is only **\$1,360** (\$1,000 bug generation + \$160 automated setup + \$200 for 10K synthetic issues).*

Key implementation details across the four engines merit close Builder study (Appendix B):
1. **LM Modify vs. LM Rewrite (`o3-mini-2025-01-31`)**: Although `LM Modify` is cheap and high-yield, manual inspection reveals **severe pattern homogenization**—open-ended bug-injection prompts predominantly produce trivial swaps like `a=a; b=b → a=b; b=a`, and prompts must explicitly ban "adding inline comments pointing to the bug" or "introducing syntax/undefined-variable errors." By contrast, `LM Rewrite` strips out the target function body and asks the model to reimplement it earnestly from the surrounding file, signature, and docstring—producing far more realistic, harder edge-case and logic mistakes (difficulty 5.272, median 24 edited lines).
2. **Procedural AST Zero-Cost 13 Operators (Tables 7, 8, 10)**: Candidate AST nodes first pass 11 pre-filters (defining complexity = conditionals + loops + boolean ops + exception handlers + comparisons, with `filter_min/max_complexity` discarding trivial getters/setters and bloated mega-functions), then undergo mutations controlled by probability `likelihood`:

| AST Mutation Family | 13 Concrete Operators (Parentheses Show Table 10 Empirical Yield / Valid Instances) | Core Pre-Filter Conditions |
| :--- | :--- | :--- |
| **Class Structure** | Remove class method (`47.09%` / 1,180), remove base-class inheritance (`33.05%` / 463), shuffle class method order (`1.88%` / 47) | Class def + min complexity / has base classes |
| **Control Flow** | Invert `if/else` bodies (**`49.44%`** / 2,321), shuffle function statement lines (`44.34%` / 4,015) | Contains `if-else` / min & max complexity bounds |
| **Expressions** | Perturb numeric constant $\pm 1$ (`35.55%` / 257), truncate op chain $a+b+c\to a+b$ (`30.12%` / 225), swap operator e.g. $+\to -$ (`29.86%` / 450), swap operand order (`22.56%` / 483) | Func def + contains binary/boolean ops + min complexity |
| **Statement Removal** | Remove assignment (**`48.65%`** / 2,661), remove `for/while` loop (`44.22%` / 860), remove `if` conditional (`43.70%` / 2,311), remove `try/with` wrapper (`41.63%` / 368) | Func def + target syntax block + min complexity |

3. **Combine Bug Patches (Algs. 1 & 2)**: Aggregates only already-verified (F2P $\ge 1$) single-function patches while enforcing that **each atomic bug participates in at most one combination** to prevent duplication. **Same-file combination** uses `num_bugs=[2,4], limit_per_file=3, max_combos=40` (**97.43%** yield, 5,865 tasks); **same-module combination** leverages the empirical rule that "75% of multi-file SWE-bench issues live within the same submodule," folding directory trees to `depth=2` (e.g., `sklearn/feature_extraction`) and keeping only combinations spanning $\ge 2$ files (`num_bugs=[2,5], limit_per_module=10, max_combos=100`, **96.16%** yield, 4,227 tasks).
4. **PR Mirroring (Resurrecting Real PRs Without Stale Dependencies)**: Inspecting 100 `sqlfluff` PRs showed naive `git apply --reverse` usually fails from line-number drift, so the team tasked `o3-mini` with **rewriting inverted PRs file-by-file** against the current snapshot given each PR diff (filtering out PRs touching $>8$ files, since no SWE-bench model had ever solved a $>6$-file task). Tested on **100 real Django SWE-bench instances**, PR Mirroring successfully recovered **92/100** (84 with identical F2P sets, 8 with strict subsets) while removing both "must link an issue (only 30.2% had one)" and "must edit tests" bottlenecks—estimating full SWE-bench replication at just **\$126.17** and 1/10th the labor.

## 3. Downstream Training Performance, Core Ablation Laws & Generalization Boundaries

Running SWE-agent (three-tool ACI: `bash`, `str_replace_editor`, `submit`; capped at 75 steps / \$2), the team sampled 17,906 `Claude 3.7 Sonnet` rollouts across 8,686 tasks (17.3% of the dataset), harvesting 6,457 resolved trajectories (**36%** solve rate). Applying **Per-Instance Cap = 3** debiasing left **5,016 trajectories** (spanning 123 repos; averaging 58 turns / 29 steps; composed of PR Mirror 1,848 + LM Rewrite 1,532 + Procedural 1,495 + Combine 130 + LM Modify 11). Closed-model function-calling traces were translated into the student's **XML `<thought>/<action>` protocol** (training on raw native format failed), and full-parameter fine-tuning via `torchtune` (lr `5e-5`, 3 epochs, 32k context window, retaining the last 5 tool observations) produced **SWE-agent-LM-32B** (Table 3):

| Model | Scaffold | Training Trajectories | SWE-bench Lite (Pass@1) | SWE-bench Verified (Pass@1) |
| :--- | :--- | :---: | :---: | :---: |
| GPT-4o / Claude 3.7 Sonnet (closed ref) | SWE-agent | — | 18.3 / 48.0 | 23.0 / 58.2 |
| [SWE-Gym](./swe-gym.md)-32B (Pan et al., 2024) | OpenHands | 491 | 15.3 | 20.6 |
| SWE-fixer-72B / R2E-Gym-32B / Qwen3-235B | Respective scaffolds | 110K / 3.3K / — | 24.7 / — / — | 32.8 / 34.4 / 34.4 |
| **SWE-agent-LM-7B (this work)** | SWE-agent | 2K | 11.7 | 15.2 |
| **SWE-agent-LM-32B (this work, no Verifier)** | **SWE-agent** | **5,016** | **30.7** | **40.2 (+33.4 pp)** |

> *Size-Matched Control*: Training a 32B model on just **500 trajectories** from identical teachers (`Claude 3.5 Sonnet` [800] + `GPT-4o` [200]), SWE-smith achieves **28.2% Verified**, outperforming [SWE-Gym](./swe-gym.md) (+8.2%) and R2E-Gym (+0.7%).

Two distribution-governance details of the **5,016-trajectory final training set** merit special Builder attention (Appendix F.3, Tables 17–18):
- **Long-Tail Governance Against Repo Concentration**: Spanning **123 repositories** (91 repos with $\ge 10$ trajectories), the largest contributors are `getmoto/moto` (378), `pandas-dev/pandas` (320), `conan-io/conan` (243), `pydantic/pydantic` (209), `iterative/dvc` (181), `dask/dask` (139), and `sqlfluff/sqlfluff` (122)—far more balanced than [SWE-Gym](./swe-gym.md) (where `pandas` alone accounts for nearly 1/3);
- **Per-Instance Cap = 3 Debiasing**: Capping each instance at most 3 trajectories out of 6,457 total passes prevents easy tasks from dominating gradients; the final strategy split is `PR Mirror` (1,848, 36.8%) + `LM Rewrite` (1,532, 30.5%) + `Procedural` (1,495, 29.8%) + `Combine` (130, 2.6%) + `LM Modify` (just 11, 0.2%), virtually phasing out bottom-ranked `LM Modify`.

Five core Builder ablations (Section 4.1, Tables 4–5, Figs. 4–5 & Appendix F.4):

| Ablation A: Strategy Quality (1K tasks, matched 507 traces, 7B, Table 4) | Resolved Traces | Verified (%) | Ablation B: Issue Synthesis (600 PR Mirror, matched 259 traces, Table 5) | Resolved Traces | Verified (%) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| **PR Mirror** (inverted real PR) | 557 | **9.2 ± 1.7** | **Original** (real GitHub Issue) | 319 | **7.8 ± 1.8** |
| **LM Rewrite** (blind spec rewrite) | 507 | **8.8 ± 1.7** | **LM** (Verified-style synthetic Issue) | 328 | **7.7 ± 1.5** |
| **Procedural** (zero-cost AST mutation) | 745 | **8.6 ± 1.8** | **F2P Test** (feed test source + log directly) | 390 | 7.3 ± 1.9 |
| **LM Modify** (open-ended bug injection) | 802 | **5.7 ± 1.5** | **Fixed** (7-tier weighted templates, Table 13) | 259 | 6.4 ± 1.5 |

1. **Clear Strategy Hierarchy**: Zero-cost `Procedural` (8.6%) and `LM Rewrite` (8.8%) nearly match expensive `PR Mirror` (9.2%), whereas seemingly intuitive `LM Modify` collapses to 5.7%;
2. **Hidden Degeneration in Issue Synthesis**: `Fixed` templates slash unique actions by **31%** (379 vs. 550); feeding `F2P Test` source directly boosts teacher solves (390) but causes the student's reproduction-script writing count across 500 Verified tasks to **plunge from 379 to 127 (-66%)**;
3. **Difficulty Decoupling Effect**: Claude 3.7 solve rates drop sharply across Easy/Med/Hard (**58.6% / 41.0% / 17.0%**), yet 500-trace SFT subsets balanced at average difficulty 2 / 4 / 6 / 8 yield flat downstream accuracy (**12.4% / 10.8% / 13.6% / 12.2%**);
4. **Logarithmic Repo-Diversity Scaling & Single-Repo Specialization**: Holding volume at 700 traces while scaling covered repos from `4 → 25 → 50 → 100` produces clean **logarithmic scaling** (Fig. 5). Conversely, specializing on a single pre-2022 `SymPy` snapshot (1,276 AST-synthesized tasks, 700 trajectories) boosts performance on 22 future real SymPy tasks from **13.6% → 21.2%** at 7B and **33.3% → 42.4%** at 32B with minimal general-purpose loss;
5. **Cross-Language Transfer Bottleneck**: On the newly introduced **SWE-bench Multilingual (300 tasks / 9 languages / 42 repos)**, the Python-trained 32B model scores just **8.4%** (base 6.5%, Claude 3.7 **43.0%**), and spot checks even caught it emitting Python syntax inside non-Python codebases! Motivated by this gap, the open-source repo has expanded to **12 language Profiles** (`swesmith/profiles/{c,cpp,csharp,golang,java,javascript,php,python,ruby,rust,typescript}.py`) and **250+ environments** (with Hugging Face now offering language-split `SWE-bench/SWE-smith-[lang]` datasets).

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Broadly Adopt the Inverted "Unified Snapshot Environment First, In-Place Multi-Strategy Synthesis Second" Paradigm

- **Paper Anchor**: Inverting "per-task historical setup" into "125 unified latest-snapshot images (290.54 GB) + 50.1K in-place synthesized tasks" slashed Flask collection from 207.3 min to 10.6 sec/task, compressed storage 500×, and cut human effort to ~8 min/repo.
- **Actionable Builder Strategy**: Whenever building code, CLI, database, or long-horizon office agent sandboxes (see [CoworkEnv](./coworkenv.md) / [EnvOpt](./envopt.md)), first pair a **"setup agent (150-step cap) + light human audit ($\ge 80\%$ baseline test pass rate)"** to freeze a golden base image per high-value repo, then mount multiple synthesis engines concurrently onto that single snapshot to amortize setup down to cents per task.
- **Boundaries & Pitfalls**: Single-snapshot architecture excels for large-scale training synthesis; if PR Mirroring must resurrect very old historical bugs across major API churn, slicing 2–3 annual snapshots for huge fast-moving repos balances storage against fidelity.

### 2. Favor "Blind Spec Rewrite + Complexity-Gated AST + Module Combination + PR Mirroring" Over Open-Ended Bug Injection

- **Paper Anchor**: Table 4 proved `PR Mirror (9.2%) ≈ LM Rewrite (8.8%) ≈ Procedural (8.6%) >> LM Modify (5.7%)`, with manual audits revealing open-ended `LM Modify` collapsing into shallow variable swaps; meanwhile 13 AST operators and `depth=2` same-module combinations (matching the 75% multi-file distribution) cost zero API spend with 40%–97% yield.
- **Actionable Builder Strategy**: Structure automated task-synthesis loops around a four-way blend of **zero-cost AST mutation (with min/max complexity gates) + blind spec-based function rewriting + non-overlapping module-level combination + historical PR mirroring** (mirroring the 32B final mix: 37% PR Mirror + 31% Rewrite + 30% Procedural + 3% Combine, dropping weak LM Modify), using Bug Coverage metrics to backfill under-tested modules.
- **Boundaries & Pitfalls**: AST mutation depends on target-language parsers and baseline unit-test coverage (Table 11 flags 10 repos under 25% yield); multilingual scaling should abstract mutation operators over `tree-sitter` and pre-screen low-coverage repositories during repo selection.

### 3. Enforce Strict "Test-Source Isolation" in Issue Synthesis to Avoid Training Agents That Skip Reproduction Scripts

- **Paper Anchor**: Table 5 proved that injecting F2P test source and logs into synthetic issues inflates teacher solve count (390) while causing students on unseen benchmarks to **write 66% fewer reproduction scripts** (379 → 127); fixed templates slash action diversity by 31%; only Verified-style natural LM issues match real GitHub issues (7.7% vs. 7.8%).
- **Actionable Builder Strategy**: When back-translating synthesized tasks into problem statements, **never paste grading unit-test source, assertion internals, or exact internal line numbers**; anchor generation with real high-quality bug reports as few-shot exemplars and describe "expected behavior, observed failure, and minimal reproduction clues" strictly from a black-box user viewpoint so traces practice the full "localize → reproduce → fix → verify" workflow.
- **Boundaries & Pitfalls**: LM-generated issues can still suffer from underspecification or accidental spoilers; promoting synthetic tasks into an official evaluation benchmark demands adding SWE-bench Verified-grade ambiguity and spoiler audits beyond bare F2P execution checks.

### 4. Build Dual-Track Assets—Multi-Repo Multilingual Generalists & Single-Repo Private Specialists—Without Assuming Cross-Language Transfer

- **Paper Anchor**: Scaling covered repos from 4 to 100 yields clean logarithmic lift (Fig. 5), and single-repo SymPy specialization (700 traces) lifts 32B by +9.1 pp (33.3% → 42.4%, Fig. 4); yet pure-Python training collapses to 8.4% on 9-language SWE-bench Multilingual, showing near-zero transfer.
- **Actionable Builder Strategy**: (1) For **generalist foundations**, prioritize repository breadth and multilingual quotas (prefer 100 repos × 50 tasks over 5 repos × 1,000 tasks) backed by dedicated per-language container Profiles; (2) for **enterprise private-repo specialists**, run one-click trunk snapshot setup + AST/Rewrite batch synthesis directly on core internal repositories to train specialized agents at minimal cost.
- **Boundaries & Pitfalls**: Always enforce **Per-Instance Capping (e.g., Cap=3)** and per-repo ceilings during trajectory curation so massive repos like `moto` (378) or `pandas` (320) do not hijack gradient updates.

### 5. Standardize "Protocol-Decoupled Trajectory Translation + Train/Inference Context-Window Alignment" as a Hard Post-Processing Gate

- **Paper Anchor**: Appendix F.1 found closed-teacher native function-calling traces fail when directly fine-tuning open XML-format students and must be translated; meanwhile inference retains only the last 5 tool observations to stay within 32k context.
- **Actionable Builder Strategy**: Persist trajectories in a **model-agnostic Canonical Action-Observation IR**, then render SFT datasets through a unified formatter matching the exact target student template (including empty-command receipts and history truncation windows), verified by round-trip parser replay unit tests guaranteeing 100% byte consistency.
- **Boundaries & Pitfalls**: Any mismatch in observation-truncation policy between training and inference causes long-horizon agents to forget previously inspected files and enter repetitive `str_replace_editor view` loops (Section 4.2 measured >25% of trajectories hitting $\ge 10$ consecutive repeats).

## References & Provenance

- Source collection table: [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 10)
- Paper (NeurIPS 2025 D&B Spotlight / arXiv:2504.21798): https://arxiv.org/abs/2504.21798
- Official project site & documentation: https://swesmith.com/
- Official open-source codebase (MIT): https://github.com/SWE-bench/SWE-smith
- Hugging Face task dataset (MIT): https://huggingface.co/datasets/SWE-bench/SWE-smith
- Verification scope: Directly read the full HTML text of arXiv `2504.21798` (Sections 1–6, Tables 1–5, Appendices A–G, Tables 6–18, and Algorithms 1–2), verified `swesmith.com`, the GitHub `README.md`, and source modules under `swesmith/{profiles,bug_gen,issue_gen,harness}`, and directly queried Hugging Face `datasets-server` to confirm the live open dataset's expansion to 59,136 instances / 222 images and 12 language Profiles.
