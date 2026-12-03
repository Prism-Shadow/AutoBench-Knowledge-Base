---
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
tags:
- Rubric Design
- Deterministic Verification
- Open-Ended & Deliverable Grading
category: 07-cowork-multi-turn-benchmark
one_liner: Deterministic code-based office grading combining hard usability gates, symmetric rework penalties, four-way human-code resolution, and economic weighting.
links:
  paper: https://arxiv.org/abs/2607.27155
  code: https://github.com/baidu-frontier-research/OmegaUse-OfficeVal
  blog: https://omegause-officeval.github.io/
  dataset: https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal
---

# OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding

**English** | [中文](./omegause-officeval.zh.md)

> **Executive Summary**: Released in July 2026 by the Baidu Agent Frontier Team, OmegaUse-OfficeVal is a fully open-source 100-task long-horizon office benchmark covering 220 multimodal inputs and 115 editable deliverables, each grounded with empirical **human completion time $H_t$** (mean 2.32 h) and a **market price proxy $P_t$** (mean \$6.86). On the evaluation side, the benchmark decisively rejects costly, subjective human grading and drift-prone LLM-as-Judge evaluators. Centered on the **"User's Repair Burden"** principle, it iteratively constructs **219 hard usability gates and 2,009 pure-code completion criteria with symmetric negative damage penalties** via an *"expert revision → code compilation & LLM reflection → four-way human-code discrepancy resolution"* loop, backed by pre-extraction ZIP security scanning, subprocess isolation, and a 94-static / 6-COM dual-track execution engine. Empirically, under strict regression penalties, the best junior human baseline reaches only 27.79, leaving the top LLM (GLM-5.2 at 17.91) nearly 10 points behind—while economic weighting by time or price flips the leaderboard to the cost-efficient Qwen3.7-Plus.

---

## 1. Evaluation Context & Core Grading Philosophy

Automating evaluation for long-horizon office work (document formatting, complex financial reconciliation, multi-slide presentations, cross-file assembly) faces a persistent trilemma:
1. **Process-Oriented Grading Locks Execution Paths**: Computer-use benchmarks like OSWorld and OSWorld 2.0 focus on GUI step sequences and desktop state transitions, making them incompatible with scripts, APIs, and hybrid pipelines—even though real workplaces care exclusively about whether the final file can be used directly.
2. **Human Grading Does Not Scale & LLM-as-Judge Drifts Across Versions**: Productivity benchmarks such as GDPVal and RLI rely on human reviewers, creating steep cost, latency, rater subjectivity, and reproducibility bottlenecks. Substituting frontier models as LLM-as-Judge introduces two structural flaws highlighted by the authors: first, judge model selection is inherently unstable as frontier models rapidly evolve; second, upgrading the judge model breaks longitudinal comparability with historical leaderboard scores.
3. **Positive-Only Checklists Are Blind to Destructive Collateral Edits**: A pervasive failure mode in document editing is not omitting a requested edit, but collateral destruction—while updating a header or table, an agent inadvertently wipes out the cover layout, page numbering scheme, table borders, or font hierarchy across an entire thesis, or rasterizes editable text into static images. Under additive positive-only rubrics, such "toxic deliverables" that explode human rework still harvest high scores.

In response, OmegaUse-OfficeVal establishes a **fully deterministic code-based, trajectory-agnostic grading philosophy centered on the user's repair burden**, coupled with task-level economic anchors that directly translate deliverable quality into "covered human hours" and "captured market value."

---

## 2. Two-Stage Gated Scoring Formula & Four-Step Verifier Calibration Craft

### 2.1 Hard Usability Fuse × Symmetric Positive/Negative Weighting Formula (Section 4.3 & Appendix D.1)

Across all 100 tasks, the benchmark encodes **219 usability checks (Dimension 1; mean 2.19/task)** and **2,009 task-completion criteria (Dimension 2; mean 20.09/task)** combined through a two-stage gated scoring function:

1. **Stage 1 — Usability Gate ($\mathcal{U}_t$)**:
   Each check $u \in \mathcal{U}_t$ outputs a binary indicator $I_u \in \{0, 1\}$, enforcing strict compliance with modern editable formats (only `.docx`, `.xlsx`, `.xlsm`, `.pptx`, and `.pdf` are permitted; legacy `.doc/.xls/.ppt` formats that rely on platform-specific converters and lose cross-OS fidelity are rejected outright), clean file opening, absence of severe content/layout corruption, and retained editability/modifiability. **Failing any single usability check triggers a multiplicative zero-score fuse**, skipping completion scoring altogether:
   $$U_t = \prod_{u \in \mathcal{U}_t} I_u \in \{0, 1\}$$
2. **Stage 2 — Repair-Burden-Centered Task Completion Rubric ($\mathcal{C}_t$)**:
   - **Positive requirement criteria ($w_c \in \{+1, +3, +5\}$)**: Derived from explicit prompt requirements and assigned three discrete positive weights calibrated to human effort and difficulty (easy `+1`, medium `+3`, hard `+5`).
   - **Negative damage penalty criteria ($w_c \in \{-1, -3, -5\}$)**: Targeting observed or high-probability side-effect regressions (corrupting untouched formatting, mutating preserved prose, style mismatches, missing sections, rasterizing editable elements), weighted symmetrically by **the difficulty a human would face repairing that damage**.
   - **Zero-Floor Clipping & Positive Normalization**: The paper articulates a sharp theoretical justification—**positive requirements are enumerable from the prompt, whereas negative failure modes are unbounded**. Raw summed scores are therefore clipped at `0` to prevent unbounded negative distortion, then normalized by the maximum achievable positive score $S_t^+$ onto $[0, 1]$:
     $$S_t^{\mathrm{raw}} = \sum_{c \in \mathcal{C}_t} w_c I_c, \qquad S_t^{\mathrm{clip}} = \max(0, S_t^{\mathrm{raw}}), \qquad S_t^{+} = \sum_{c \in \mathcal{C}_t: w_c > 0} w_c$$
     $$\mathrm{Score}(t) = U_t \cdot \frac{S_t^{\mathrm{clip}}}{S_t^{+}}$$

### 2.2 Four-Step Iterative Rubric-to-Code Compilation & Discrepancy Resolution Loop (Appendix D.1–D.3)

Translating colloquial office requests into Python verifiers tightly aligned with human experts cannot be achieved in a single prompt pass. The authors formalize a four-step closed-loop calibration process:

```text
Step 1: Rubric Drafting & Expert Revision
   LLM drafts initial rubric from task/inputs/goal ─► Domain experts revise deeply
   (remove untestable subjectivity, add critical invariants, balance +/- weights)
        │
        ▼
Step 2: Coding Agent Compilation + LLM Reflection Self-Check
   Coding Agent writes initial verifier ─► Feed [rubric + code] back to LLM to reflect
   on potential logic mismatches and missing edge cases
        │
        ▼
Step 3: Expert Line-by-Line Code Audit + Operationalizing Subjectivity
   Experts inspect every check's logic (preventing FP/FN) ─► Rewrite unreliable subjective
   clauses into concrete observable file properties ─► Regenerate verifier code
        │
        ▼
Step 4: Human–Code Discrepancy Resolution
   Experts manually score real agent deliverables item-by-item  vs.  Code verifier item-by-item output
        │  Compare discrepancies at individual rubric granularity; assign each to 1 of 4 root causes:
        ├── (1) Code Implementation Bug           ──► Fix verifier code logic
        ├── (2) Rubric Phrasing Ambiguity         ──► Return to Step 1 to clarify rubric
        ├── (3) Expert Rater Drift                ──► Re-align human grading guidelines
        └── (4) Multiple Valid Equivalent Paths   ──► Expand verifier to accept equivalent implementations
        │
        └── Iterate until code scores achieve high agreement with expert judgments
```

### 2.3 Anatomy of the Open-Source Verification Engine: OOXML Regression Guards, Dual-Track COM Isolation & Submission Security

Direct inspection of the official open-source repository [`baidu-frontier-research/OmegaUse-OfficeVal`](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) (`core/config.py`, `core/package_validator.py`, `docs/verifier-contract.md`, `docs/security.md`, `verifiers/officeval_002_verifier.py`) reveals substantial production-grade engineering details:

1. **Case Study of a Real Verifier (`officeval_002`: Thesis Header-Rule Modification)**:
   - The prompt is just two sentences: *"Remove header horizontal lines on all pages before the abstract; adjust the thickness of header horizontal lines on the abstract page and thereafter to match the reference PDF."*
   - Its open-source verifier `officeval_002_verifier.py` spans **1,943 lines of zero-dependency pure standard-library Python** (parsing OOXML directly via `zipfile` + `xml.etree.ElementTree`):
     - 5 positive checks totaling 13 points (including exact validation of `thinThickMediumGap` double-line style and `sz=18` = `2.25 pt`, proper section break before the abstract, exact transition boundary, and odd/even page consistency);
     - **Negative anti-damage protection expands into 11 groups covering 55 absolute baseline regression checks** (Chinese/English covers, declaration page, abstract, TOC & content controls, heading hierarchy, body/references/appendices/acknowledgments, figure/table captions, page setup, header text/footer pagination, and general corruption). These anchor absolute constants directly (e.g., visible character count `12525 ± 1%`, exact centimeter dimensions of 4 embedded figures, exact row/column shapes of 4 tables, A4 page dimensions and margins in twips, required preserved key entities) without re-reading the source input file at evaluation time;
     - **Deep equivalence tolerance** (reflecting Root Cause #4): built-in Chinese–English font synonym mappings (`SimSun` ≡ `宋体`, `SimHei` ≡ `黑体`) prevent false penalties across localized Word editions, while first-line indentation simultaneously recognizes both `w:firstLineChars` character units and `w:firstLine` absolute twips (e.g., `480 twips = 0.85 cm`) so benign XML rewrites from re-saving in WPS versus MS Word are not mispenalized.
2. **Unified Contract & Cross-Platform 94/6 Dual-Track Execution (`core/config.py`)**:
   - All 100 verifiers obey a strict uniform contract `evaluate(directory: str) -> dict` (returning `id / file_name / status / error / dim1_pass / dim1_reason / dim2_items / total_score / max_score`). Scripts are strictly forbidden from mutating submitted files, hardcoding absolute paths, or depending on global state; `stdout` is purely diagnostic, with the return dict as the sole authoritative output.
   - **94 tasks run pure cross-platform static parsing** (including **12 tasks**—`007, 010, 011, 014, 019, 022, 029, 032, 034, 037, 051, 059`—that formerly carried COM branches and are now listed in `COM_FORCED_NORMAL_VERIFIER_IDS`, forcibly run with `OFFICEVAL_COM_ENABLED=0` across all platforms).
   - Only **6 tasks** (`001, 021, 023, 024, 025, 039`) sit in `COM_REQUIRED_VERIFIER_IDS` because their criteria fundamentally require native Word pagination reflow or rendered ink (`001`: true page count and rendered ink distribution; `021`: rendered full-page blanks and per-page positioning; `023`: actual page numbers and cross-page table splits post-repagination; `024`: blank line counts above/below figures under true pagination; `025`: exact cross-page table reflow equivalence; `039`: dual `ComputeStatistics` and `Information` page counts and break locations after `Repaginate`). On Windows, these 6 tasks share **1 serialized COM worker slot** (`MAX_COM_WORKERS = 1`) with isolated application instances, `finally`-block process cleanup, and controlled retries (up to 3 attempts, 2.0 s interval) for transient `RPC_E_CALL_REJECTED` / `RPC_E_SERVERCALL_RETRYLATER` errors; under Linux/macOS `auto` mode they are explicitly marked `skipped`.
3. **Defense-in-Depth Security Baseline for Untrusted Submissions (`core/package_validator.py` & `docs/security.md`)**:
   - **Pre-extraction static inspection**: Reports all Fatal/Warning violations in one pass—blocking corrupted/encrypted ZIPs, absolute paths and `../` path traversal (Zip Slip), stray top-level files and invalid directories, Windows reserved device names (`CON/PRN/AUX/NUL/COM1..9/LPT1..9`), and enforcing hard resource ceilings: archive ≤ **2 GB**, single file ≤ **500 MiB**, total members ≤ **20,000**, total extracted size ≤ **5 GB**, and compression ratio ≤ **100.0×** (defending against ZIP bombs).
   - **Post-extraction validation & process/output isolation**: Verifies `real.relative_to(ws_resolved)` post-extraction to block symlink escapes; runs each verifier in an isolated subprocess (default timeout **600 s**, global concurrency `MAX_WORKERS = 4`) so a single crash or timeout yields a task-level system record without aborting the batch; writes JSON/CSV reports atomically and applies **spreadsheet formula-injection escaping** on CSV cells.

---

## 3. Task Overview & Core Empirical Findings

### 3.1 Dataset & Dual Economic Anchors Summary

Curated via a **1,715 → 595 → 282 → 100** four-stage expert funnel and sanitized reconstruction (with unanimous 3/3 final approval), the benchmark covers 220 multimodal inputs (Image 77 / DOCX 63 / PPTX 31 / XLSX 25 / PDF 14 / Video & Audio 10) and 115 deliverables (DOCX 48 / PPTX 40 / XLSX 24 / PDF 3) spanning Education & Exams (25%), Business Operations (20%), Other (18%), Academic Papers (14%), Engineering & Tech (10%), Administration (9%), and Financial Data (4%). Twenty interview-screened annotators measured non-LLM human time $H_t$ under Algorithm 1's quality-gated incentive mechanism (mean **2.32 h**, median 2.03 h, range 0.08–8.35 h), while market price $P_t$ blends ~20% real outsourcing fees and ~80% three-expert $A/B \ge 2$ outlier-trimmed estimates (mean **\$6.86**, median \$5.11, range \$0.88–\$29.20).

### 3.2 Three-Dimensional Weighted Leaderboard & Ranking Inversion (Table 3 & Appendix F)

Alongside the unweighted sum $\mathrm{Score} = \sum_{t \in \mathcal{T}} \mathrm{Score}(t)$, the benchmark reports time-weighted score $\mathrm{Score}_{\mathrm{time}} = \sum_{t \in \mathcal{T}} H_t \cdot \mathrm{Score}(t)$ and price-weighted score $\mathrm{Score}_{\mathrm{price}} = \sum_{t \in \mathcal{T}} P_t \cdot \mathrm{Score}(t)$. Core results in the unified programmatic Docker sandbox (Ubuntu 24.04.1, LibreOffice 24.2, 14,400 s per-task timeout, no GUI):

| Model / Baseline | Total $\mathrm{Score}$ ↑ | Time-Weighted $\mathrm{Score}_{\mathrm{time}}$ ↑ | Price-Weighted $\mathrm{Score}_{\mathrm{price}}$ ↑ | Cost / Task (USD) ↓ | Time / Task (h) ↓ | Zero-Score Rate | >50 Share |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human (Best of ≥2 Annotators)** | **27.79** | **54.45** | **144.61** | \$6.8560 | 2.324 | **29%** | **21%** |
| **GLM-5.2** | **17.91** | 30.13 | 93.51 | \$1.4823 | 0.521 | — | **14%** |
| **Qwen3.7-Plus** | 17.51 | **34.73** | **106.50** | **\$0.2152** | 0.193 | **38%** | — |
| **Kimi K2.6** | 17.00 | 31.29 | 95.96 | \$0.7719 | 0.389 | — | — |
| **DeepSeek-V4-Pro** | 14.48 | 27.14 | 79.33 | \$0.6111 | **0.184** | 50% | — |
| **MiniMax M3** | 13.82 | 30.81 | 76.97 | \$1.7572 | 2.275 | 51% | — |

From an evaluation-science standpoint, four empirical patterns stand out:
1. **Unweighted vs. Economically Weighted Ranking Flip**: GLM-5.2 ranks #1 on unweighted total score (17.91) yet trails **Qwen3.7-Plus (34.73 / 106.50)** on both time-weighted and price-weighted metrics—while Qwen3.7-Plus costs just \$0.2152/task and posts the lowest zero-score rate (38%). Error distributions diverge dramatically across task value and complexity tiers, meaning unweighted averages can mask widespread failure on high-value long-horizon tasks.
2. **Human Calibration Signal Under Strict Gating**: Even selecting the strongest of $\ge 2$ junior human submissions yields only **27.79** (29% zeros, only 21% above 50), vividly demonstrating the teeth of multiplicative usability fuses and dense negative regression penalties. Across $H_t$ buckets (Figure 8), both humans and LLMs drop monotonically as human time increases, with LLMs decaying far faster.
3. **Evaluation Target Flips Optimal Agent Paradigm (Section 5.4)**: Testing three CoAct-1 variants on the K2.6 backbone, the process/interaction-oriented **OSWorld office subset** ranks `Hybrid (77.58) > CUA-Only (68.90) > Coding-Only (55.62)`, whereas strict deliverable verification on **OmegaUse-OfficeVal** completely inverts the order to `Coding-Only (14.41) > Hybrid (13.77) ≫ CUA-Only (0.78)`—exposing extreme sensitivity of long-horizon deliverable grading to compounding GUI drift.
4. **Granular Failure Hotspots (Appendix G)**: Programmatically amenable, objective slices (Excel, Extract, Annotate) score highest, while visually aesthetic or global-preservation slices (PowerPoint, mixed multi-file sets, Financial Data, Beautify, and open-ended prompts) suffer severe systemic losses.

---

## 4. Limitations & Calibration Gaps in the Evaluation Framework

1. **No Quantitative Post-Resolution Human–Code Agreement Metrics**: Although the paper details its four-way human–code discrepancy resolution loop, it reports no final converged MAE, correlation, or item-level agreement (e.g., Cohen's $\kappa$ or Krippendorff's $\alpha$) between code verifiers and expert human raters. External evaluators cannot quantify residual grader noise or separate how much of the 27.79 human score stems from genuine delivery errors versus false negatives caused by overly rigid rules.
2. **Risk of Local Over-Strictness in Negative Regression Guards**: In `officeval_002`, protecting untouched sections of a thesis with 55 exact XML constants yields strong anti-damage precision. Yet whenever a task permits partial restyling—or when different office suites (LibreOffice vs. MS Word vs. WPS) normalize benign default XML attributes upon re-saving (word-count boundaries, slight spacing unit conversions)—hardcoded absolute checks can still trigger cross-tool false positives.
3. **Cross-Platform Scoring Denominator Gap from the 6 COM-Dependent Tasks**: The 6 verifiers requiring native Word reflow cannot execute on Linux or macOS and are skipped under `auto` mode. Consequently, teams evaluating identical submissions in Linux CI containers versus Windows + MS Office environments obtain non-equivalent aggregate denominators (94 vs. 100 tasks) unless execution modes and denominators are explicitly aligned.
4. **Ceiling of Static Code for Aesthetics & High-Level Semantics**: Rewriting subjective clauses into observable attributes substantially expands programmatic coverage, yet for `Beautify` tasks or PowerPoint visual hierarchy, static XML inspection still falls short of capturing holistic visual comfort, chart communicative clarity, and design polish.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Rebuild Deliverable Scoring Around "Hard Usability Fuse × Symmetric Rework Penalties"
For **stateful artifacts**—documents, codebases, spreadsheets, presentations—purely additive rubrics suffer a fatal flaw: an agent can corrupt crucial untouched content while still harvesting 70% credit for fulfilling the new edits. OmegaUse-OfficeVal's formula $\mathrm{Score}(t) = U_t \cdot \frac{\max(0, \sum w_c I_c)}{\sum_{w_c>0} w_c}$ provides an elegant, minimal template:
- **Actionable Design**: Structure every deliverable judge into three distinct layers:
  1. **Hard Gate $U_t$ (multiplicative zero fuse)**: format allowlist, file parseability, structural integrity, and preserved editability (rejecting rasterized screenshots masquerading as editable charts or text);
  2. **Positive Achievement Weights ($+1/+3/+5$)**: mapped directly to explicit prompt requirements and human effort;
  3. **Symmetric Rework Penalties ($-1/-3/-5$)**: penalizing collateral damage—mutated preserved regions, broken layouts, injected clutter—proportional to **human recipient repair burden**, clipped at 0 to prevent negative explosions from skewing aggregates.
- **Boundary & Pitfalls**: Avoid piling on dozens of zero-tolerance minor regression penalties against a handful of positive checks—otherwise a submission that nails 90% of the primary goal gets zeroed out by three harmless formatting shifts introduced during tool re-saving. Before deployment, run regression tests using **valid human deliverables re-saved across Word, LibreOffice, and WPS** to bound negative-check false-positive rates.

### 2. Institutionalize the Four-Way Discrepancy Resolution SOP for Compiling Rubrics into Code Verifiers
Moving away from drifting LLM-as-Judge setups toward deterministic code verification (echoing [`EvoCowork`](./evocowork.md) and [`FrontierCowork`](./frontiercowork.md)) faces its toughest engineering bottleneck not in writing scripts, but in ensuring scripts judge accurately without falsely rejecting valid alternative solutions.
- **Actionable Design**: Standardize OmegaUse-OfficeVal's **LLM draft → expert revision → Coding Agent generation & reflection → item-level four-way human–code discrepancy resolution** as the verifier production SOP, specifically driving error discovery with **diverse real outputs from multiple models** and routing every discrepancy cleanly:
  - Code bug → patch script; rubric ambiguity → refine rubric; human rater drift → calibrate rater guidelines; **uncovered equivalent implementation → expand equivalence tolerance layer** (like `officeval_002`'s font synonym table and twips/character-unit indentation matching).
  - **Close the gap left by this paper**: mandate and publish final converged item-level human–code agreement metrics (e.g., Cohen's $\kappa$, macro-F1) plus archived disagreement cases as a quantitative release gate for every verifier.
- **Boundary & Pitfalls**: Not every quality dimension belongs in hardcoded heuristics. Forcing genuine visual aesthetics or persuasive clarity into rigid rules (e.g., *"heading must be 8–15 words"*) invites Goodhart distortion. For open-ended aesthetic/semantic dimensions, prefer a **tiered hybrid judge**: deterministic code enforces structure, data fidelity, and anti-damage floors, while a version-pinned lightweight VLM/LLM audits visual aesthetics.

### 3. Enforce "Static Parsing First + Explicit Render/COM Isolation" Governance Across Platforms
The crisp partitioning in `core/config.py` (94 static tasks—including 12 forcibly downgraded from COM—plus an explicit 6-task COM allowlist) demonstrates pragmatic industrial verifier governance:
- **Actionable Design**:
  1. Mandate in the `Verifier Contract` that **stateless, zero-heavy-dependency static parsing (OOXML/AST/CSV)** is the default; allow native rendering or GUI-automation channels only when grading semantics inherently depend on layout engine reflow (true pagination, cross-page table splits, rendered ink overflow);
  2. Run non-static rendering verifiers in a dedicated serialized worker pool with transient RPC retries, isolated process instances, and mandatory `finally`-block teardown;
  3. Whenever the host environment lacks required rendering dependencies (e.g., Linux CI lacking Windows Office COM), explicitly report those tasks as `skipped`—strictly separated from legitimate `0` scores and never silently downgraded or folded into zero.
- **Boundary & Pitfalls**: LibreOffice and Microsoft Office diverge inherently on complex CJK typography, font fallbacks, and page breaks. If an agent solves and self-checks inside a Linux + LibreOffice sandbox only to be penalized for page overflow by Windows + MS Word COM, you introduce **Solver–Judge Engine Mismatch**. Either unify the rendering engine across solver and judge, or grant explicit cross-engine tolerances on pagination and blank-line checks.

### 4. Adopt Time- and Value-Weighted Metrics to Prevent Leaderboard Distortion & Easy-Task Farming
Seeing GLM-5.2 lead unweighted average (17.91) while losing to Qwen3.7-Plus on both time-weighted (30.13 vs. 34.73) and price-weighted (93.51 vs. 106.50) scores delivers a powerful statistical warning for any multi-task benchmark.
- **Actionable Design**: Alongside unweighted means, routinely publish three complementary aggregation views in the Judge reporting layer:
  1. **Difficulty / time / business-value weighted scores** (preventing models from farming short, easy items to mask collapse on high-value long-horizon workflows);
  2. **Score-bucket robustness profiles** (zero-score rate, partial-progress share, high-score achievement) to separate volatile "feast-or-famine" models from reliable low-zero-rate models;
  3. **Quality–latency–cost 3D Pareto frontiers** to expose low-ROI leaderboard chasing that burns 10× tokens or wall-clock time for a +0.5-point gain.
- **Boundary & Pitfalls**: Weighted aggregates are disproportionately sensitive to heavy tail tasks (such as an 8.35-hour or \$29.20 outlier task). Even a minor false negative in one high-weight task's verifier will amplify leaderboard variance dramatically—meaning **the higher a task's weight, the stricter its double-blind expert audit and positive/negative control testing must be**.

### 5. Treat Submission Malware Screening & Isolated Execution as Mandatory Judge Infrastructure
Office documents are nested ZIP + XML + macro/external-reference containers—high-risk untrusted binary payloads. Any public leaderboard accepting third-party ZIP submissions directly exposes itself to supply-chain attacks.
- **Actionable Design**: Incorporate OmegaUse-OfficeVal's `package_validator.py` and `security.md` checklist as standard Judge infrastructure:
  - Pre-extraction static checks: reject corrupted/encrypted archives, absolute paths and `../` Zip Slip traversals, oversized archives/files/extracted totals, excessive member counts, ZIP-bomb compression ratios, and Windows reserved device filenames;
  - Post-extraction canonical path checks (blocking symlink escapes), bans on untrusted macros and legacy binary formats, and isolated per-task subprocess execution with strict timeouts;
  - Atomic report writes plus CSV formula-injection escaping (preventing malicious submission filenames from triggering `=CMD|...` execution when reviewers open summary spreadsheets in Excel).
- **Boundary & Pitfalls**: Subprocess timeouts and basic limits guard against accidental crashes and resource exhaustion, not 0-day memory-corruption exploits in binary parsers (`lxml`, PDF engines, Office COM). Publicly exposed grading pipelines must layer **ephemeral network-disabled containers, least-privilege non-admin accounts, and filesystem quotas** for genuine defense-in-depth.

---

## References & Provenance

- **Paper**: [arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- **Project Page & Leaderboard**: [omegause-officeval.github.io](https://omegause-officeval.github.io/)
- **Open-Source Evaluation Framework & Verifiers**: [GitHub — baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) (Apache-2.0)
- **Dataset**: [Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- **Collection Index Provenance**: [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md) (Entry #4)
- **Verification Scope**: Full close reading of arXiv:2607.27155 and Appendices A–G, open-source repository README, security and contract documentation (`docs/verifier-contract.md`, `docs/security.md`), core scheduling and security validation source files (`core/config.py`, `core/package_validator.py`, `core/verifier_registry.py`), and representative rubric and pure-OOXML verification scripts (`data/rubrics-en/officeval_002.json`, `verifiers/officeval_002_verifier.py`).
