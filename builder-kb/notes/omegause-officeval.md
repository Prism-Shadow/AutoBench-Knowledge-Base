---
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
tags:
- Task Design
- Difficulty & Anti-Saturation
- Ground Truth & Reference Solutions
category: 07-cowork-multi-turn-benchmark
one_liner: Long-horizon office-suite benchmark built via a 1,715-to-100 expert funnel and quality-gated human-time and market-price anchors.
links:
  paper: https://arxiv.org/abs/2607.27155
  code: https://github.com/baidu-frontier-research/OmegaUse-OfficeVal
  blog: https://omegause-officeval.github.io/
  dataset: https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal
---

# OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding

**English** | [中文](./omegause-officeval.zh.md)

> **Executive Summary**: Released in July 2026 by the Baidu Agent Frontier Team, OmegaUse-OfficeVal is a fully open-source, long-horizon office-suite benchmark. Through a four-stage **1,715 → 595 → 282 → 100** expert screening funnel and sanitized reconstruction pipeline, it curates 100 authentic entry-level workplace office workflows (spanning 220 multimodal input files and 115 editable deliverables) and binds **every individual task** to two empirical economic anchors: non-LLM-assisted **human completion time $H_t$** (mean 2.32 h, max 8.35 h) and a **market price proxy $P_t$** (mean \$6.86, max \$29.20). Using a trajectory-agnostic design paired with deterministic code verification on final deliverables, it measures agents' real-world office delivery capabilities. Empirical evaluation shows that while all frontier models crush humans on cost and speed, the highest unweighted score (GLM-5.2 at 17.91) still trails the junior human baseline (27.79) by nearly 10 points; under economic weighting, the leaderboard flips in favor of the highly cost-effective Qwen3.7-Plus. Furthermore, in long-horizon deliverable workflows, pure coding actions (14.41) dramatically outperform pure GUI actions (0.78)—a striking reversal of short-horizon findings on OSWorld.

---

## 1. Research Motivation & Core Design Principles

As coding agents move into production software engineering, transitioning "from Vibe Coding to Vibe Working" has emerged as the next central frontier for general-purpose agents. However, the paper argues that three existing benchmark families still fail to answer the single most practical production question: **when handed a real office request that takes hours of human effort, can an agent deliver a correct, ready-to-use, editable file at reasonable cost—and how many real human hours or dollars of market value does that deliverable represent?**

1. **General Productivity Benchmarks (GDPVal, RLI, ALE, SWE-Lancer, APEX, etc.)**: Although centered on realistic professional work, they suffer from two systemic gaps—**closed assets** and **coarse economic granularity**. GDPVal and ALE open-source only subsets and restrict access to reference outputs; RLI releases only 10 public samples while keeping its 230-task main evaluation suite private. Aside from SWE-Lancer's binding to Upwork payout prices, most benchmarks map economic value only at the coarse occupation level without publishing **task-level** human hours and price labels.
2. **Office Automation Benchmarks (OfficeBench, OdysseyBench, SpreadsheetBench, PPT-Eval, DocOps, etc.)**: These typically quantify complexity by application count, action steps, or dialogue turns. Most consist of bounded short-horizon operations or standardized certification exercises (such as Mind the Gap / OfficeEval), lacking long-horizon workflows calibrated by hours of real human labor and economic metadata.
3. **Computer-Use / GUI Benchmarks (OSWorld, Windows Agent Arena, OSWorld 2.0, etc.)**: Even OSWorld 2.0, which pushes median human completion time up to 1.6 hours, remains fundamentally oriented around **GUI interaction trajectories and desktop environment state transitions** within controlled virtual machines, rather than evaluating the usability, editability, and human repair burden of the final office deliverables themselves.

To close these gaps, OmegaUse-OfficeVal enforces three non-negotiable task construction principles:
- **Principle 1 — Authentic Entry-Level Workplace Delivery & Trajectory-Agnostic Execution**: Tasks must originate from everyday workplace workflows delegable to junior employees, assistants, or interns. Prompts preserve natural, colloquial delegation phrasing (rather than artificially decomposed low-level action sequences), and grading inspects only the final delivered files—leaving agents free to use scripts, APIs, GUI interactions, or hybrid pipelines.
- **Principle 2 — Full Open-Source Release & Task-Level Dual Economic Grounding**: All 100 task instructions, input files, rubrics, code verifiers, and economic metadata are released openly. Every task records both empirical **human completion time $H_t$** and a **market price proxy $P_t$**, enabling direct apples-to-apples comparisons between model inference costs and human outsourcing prices as well as value-weighted leaderboard scoring.
- **Principle 3 — Strictly Long-Horizon, High-Difficulty Workflows**: Quick single-step operations are intentionally filtered out; only workflows requiring sustained planning, fine-grained cross-file editing, and long-horizon state retention are kept to probe the true capability frontier of modern agents.

---

## 2. End-to-End Dataset Construction Pipeline: From Demand Mining to Dual Economic Anchors

The benchmark engineering pipeline consists of three tightly coupled phases: **authentic task funneling & privacy-safe reconstruction → quality-gated dual economic signal collection → code verifier compilation & calibration**. The full data flow is illustrated below:

```text
[1,715 Real Practitioner Daily Requests + Sample Materials]
   │  Stage 1: Expert initial screening (authentic office need / clear goal / well-defined deliverable)
   ▼
[595 Candidate Tasks]
   │  Stage 2: Independent review by 3 senior experts (non-trivial / long-horizon / feasible for humans
   │           under normal office conditions; requires >= 2/3 agreement)
   ▼
[282 Long-Horizon Task Pool] ──► Curate 100 tasks for final benchmark production
   │
   ├─► Sanitized prompt rewriting (strip PII, disambiguate, drop untestable subjectivity, keep colloquial style)
   ├─► Multimodal input reconstruction (LLM generation from samples + manual deduplication / copyright audit /
   │                                    independent remake of audio, video & images / layout occlusion checks)
   ▼
[Stage 3: Final Review by 3 Senior Experts with Unanimous Approval (3/3 consensus: privacy-safe,
          executable, faithful to real office conventions)]
   │
   ├─► Economic Annotation 1: 20 interview-screened annotators without LLM assistance
   │                          (Algorithm 1 quality-gated incentives ──► H_t)
   ├─► Economic Annotation 2: ~20% real outsourcing prices + ~80% 3-expert consensus aggregation
   │                          (A/B >= 2 outlier trimming ──► P_t)
   └─► Verifier Construction: LLM draft + expert revision + Coding Agent compilation & reflection
                              + four-way human-code discrepancy resolution
```

### 2.1 Four-Stage Task Screening Funnel & Sanitized File Reconstruction (Section 4.1)

To preserve operational realism while guaranteeing full open-source compliance, the team does not simply scrub raw corporate files. Instead, it adopts a **"Sample-Grounded Reconstruction"** craft:
1. **High-Selectivity Expert Consensus Funnel**: Starting from **1,715** practitioner-submitted daily requests accompanied by sample materials, Stage 1 filters out pseudo-demands and vague deliverables to yield **595** candidates. Stage 2 subjects each candidate to independent review by 3 senior experts judging whether it is non-trivial, long-horizon, and human-feasible under normal office conditions, retaining **282** tasks with $\ge 2/3$ agreement. From this pool, **100** tasks are curated for final refinement.
2. **Balancing Natural Delegation with Verifiability**: Rewritten instructions strip all personal and organizational identifiers while experts supply missing prerequisites, eliminate ambiguities, and remove subjective criteria that cannot be reliably checked. Crucially, prompts **deliberately preserve colloquial, high-level workplace delegation language** (e.g., *"Remove the header rule on all pages before the abstract, and adjust the header rule thickness from the abstract onward to match the reference PDF"*) instead of turning specifications into step-by-step checklists.
3. **Defect-Proof Multimodal Input Reconstruction**: An LLM first drafts reconstructed documents grounded in the task request and practitioner samples. Human annotators then refine every file individually—auditing copyrights and residual sensitive information, removing repetitive paragraphs and internal contradictions typical of LLM drafts. Images and videos are **independently recreated and inspected for contextual plausibility** before embedding, accompanied by manual text-image layout audits to prevent floating misalignments, overlaps, or occluded body text.
4. **Unanimous 3/3 Final Admission Gate**: After sanitized reconstruction, every task must pass a final review with **unanimous (3/3) consensus** from three senior experts confirming zero privacy leakage, clean executability, and complete fidelity to real office language and file conventions.

### 2.2 Natural Imbalanced Multimodal Dataset Profile (Section 3.2 & Appendix B)

OmegaUse-OfficeVal deliberately **avoids artificial uniform balancing**, preserving the organic distribution of file types and workplace domains surfaced during real demand collection so the benchmark mirrors the heterogeneous long tail of real office labor:

| Dimension | Detailed Statistics & Distribution |
| :--- | :--- |
| **Input Files (220 total)** | Image **77** / DOCX **63** / PPTX **31** / XLSX **25** / PDF **14** / Video & Audio **10** (spanning standalone and embedded multimodal assets; many details omitted from prompt text are hidden inside images, videos, and sample PDFs) |
| **Output Deliverables (115 total)** | DOCX **48** / PPTX **40** / XLSX **24** / PDF **3** (multiple tasks require delivering several linked office files; strictly enforces modern editable formats) |
| **7 Professional Domains** | Education & Exams **25%** (exam papers / lesson plans / teaching evaluations), Business Operations **20%** (ROI analyses / ad-shoot tracking), Other **18%**, Academic Papers **14%** (formatting / bilingual abstracts / references), Engineering & Tech **10%** (technical roadmaps / project proposals), Administration **9%** (choir rosters / finalist lists), Financial Data **4%** (revenue growth / payroll & attendance accounting) |
| **7 Operational Intents** | `Reformat` (restyling/layout fixes), `Restructure` (major layout shifts such as condensing 4 pages to 2 or A3 landscape), `Annotate` (adding pinyin / inserting handwritten signatures), `Extract` (parsing tables from images or documents into Excel), `Compute` (balance/commission/deduction calculations), `Beautify` (visual polish and compact presentation), `Other` |
| **Economic Scale Distribution** | Human time $H_t$: mean **2.32 h**, median **2.03 h**, range **0.08–8.35 h**; Market price proxy $P_t$: mean **\$6.86**, median **\$5.11**, range **\$0.88–\$29.20** (originally recorded in CNY and converted using the 180-day average exchange rate from 2026-01-19 to 2026-07-16: `1 CNY = 0.14609 USD`) |

### 2.3 Task-Level Dual Economic Signal Collection Protocol (Section 4.2 & Appendix C)

Measuring "human completion time" faces a classic incentive dilemma: piece-rate pay encourages workers to cut corners and submit sloppy work (underestimating time), whereas hourly pay incentivizes padding and stalling (overestimating time). OmegaUse-OfficeVal introduces two reusable game-theoretic and statistical measurement protocols:

1. **Quality-Gated Incentive Protocol for Human Completion Time (Algorithm 1)**:
   - **Screening & No-LLM Rule**: Recruit and select **20 annotators** possessing baseline office proficiency via interviews and practical sample tests; LLM assistance is strictly prohibited throughout.
   - **Randomized Dual Assignment + Zero-Score Rework Penalty**: Each task is randomly assigned to two annotators $a_1, a_2$ working independently with recorded durations $\tau_1, \tau_2$. Senior experts inspect each submission; any submission failing quality inspection must be reworked until acceptable. **All rework time is added to the annotator's total duration $\tau_i$, while their incentive score $s_i$ for that task is immediately zeroed out.**
   - **Relative Speed Incentives & 1.3× Disagreement Third-Annotator Trigger**: Daily bonuses are awarded based on ranked cumulative task scores among qualifying annotators (top 25% receive **1.5×** base daily pay; 25%–50% receive **1.25×** base daily pay). Per-task scoring follows three cases:
     - Exactly 1 annotator requires rework: the reworked annotator gets `0`, the clean pass gets `1.5`; if both require rework, both get `0`.
     - Both pass on the first attempt and $\max(\tau_1, \tau_2) \le 1.3 \min(\tau_1, \tau_2)$: durations are consistent; both receive `1.5`.
     - Both pass on the first attempt but $\max(\tau_1, \tau_2) > 1.3 \min(\tau_1, \tau_2)$: the faster annotator gets `2` and the slower gets `1`, **automatically triggering a third annotator $a_3$** under the same QA gate (if $a_3$ requires rework, score `0`; if passing cleanly with $\tau_3 < 0.7 \min(\tau_1, \tau_2)$, score `2`; if $\tau_3 > 1.3 \max(\tau_1, \tau_2)$, score `1`; otherwise `1.5`).
   - **Robust Aggregation**: Across all valid passing durations $\mathcal{T}_{\mathrm{valid}}$, $H_t$ is defined as the **mean of the two shortest valid durations**, eliminating outlier stalls or interruptions while the QA gate guarantees that the speed floor preserves usable quality.
2. **Hybrid Consensus Market Price Proxy ($P_t$)**:
   - Roughly **20%** of tasks come with explicit fees that practitioners actually paid on real online outsourcing platforms; these real transaction prices are used directly as $P_t$, anchoring genuine willingness to pay.
   - For the remaining **80%**, three domain experts independently estimate market pricing considering job category, complexity, and prevailing labor rates. Sorting their three estimates as $\min \le \mathrm{mid} \le \max$ with adjacent gaps $A = \max - \mathrm{mid}$ and $B = \mathrm{mid} - \min$: if $A/B \ge 2$, the highest estimate is discarded as an outlier and $P_t = (\min + \mathrm{mid})/2$; if $B/A \ge 2$, the lowest is discarded and $P_t = (\mathrm{mid} + \max)/2$; otherwise, all three are averaged.

### 2.4 Deterministic Code Verifiers & Sandbox Runtime Overview (Section 4.3 & Appendix D–E)

- **Two-Stage Gating + Symmetric Positive/Negative Weighting**: Rejecting costly, subjective human grading and LLM-as-Judge evaluators prone to cross-version drift, the benchmark compiles **219 usability gates** (mean 2.19/task—checking valid modern formats, clean opening, absence of severe layout corruption, and preserved editability) and **2,009 task-completion criteria** (mean 20.09/task). Positive requirements carry difficulty-calibrated weights of $+1/+3/+5$, while regressions that increase human repair burden—breaking existing layout, mutating preserved content, rasterizing editable elements—receive symmetric negative weights $-1/-3/-5$. Failing any usability gate triggers an immediate multiplicative zero; otherwise raw points are clipped at 0 and normalized by the maximum achievable positive score:
  $$U_t = \prod_{u \in \mathcal{U}_t} I_u, \qquad \mathrm{Score}(t) = U_t \cdot \frac{\max\left(0, \sum_{c \in \mathcal{C}_t} w_c I_c\right)}{\sum_{c \in \mathcal{C}_t: w_c > 0} w_c}$$
- **Unified Programmatic Sandbox & Cross-Platform Verification**: Main experiments execute inside CPU-only Docker containers running **Ubuntu 24.04.1 LTS + Python 3.10 + LibreOffice 24.2** (up to 108 equivalent CPU cores and 300 GiB RAM per container, wall-clock timeout **14,400 s** = 4 hours per task, 10 parallel task environments, up to 2 concurrent inference threads per model) using a unified internal programmatic scaffold (tool calling, shell, and file APIs, without GUI enabled). In the open-source evaluation suite, **94 tasks** rely purely on cross-platform static OOXML/document parsing, while only **6 tasks** (`001, 021, 023, 024, 025, 039`) require serialized Microsoft Office COM automation on Windows because they strictly depend on native Word pagination and rendered ink.

---

## 3. Experimental Setup & Comprehensive Result Analysis

### 3.1 Three-Dimensional Metrics & Main Leaderboard (Section 5.1–5.2 & Appendix F)

Beyond the unweighted total score $\mathrm{Score} = \sum_{t \in \mathcal{T}} \mathrm{Score}(t)$ (ranging from 0 to 100 since $|\mathcal{T}| = 100$), the paper leverages task-level economic anchors to define **time-weighted score** $\mathrm{Score}_{\mathrm{time}} = \sum_{t \in \mathcal{T}} H_t \cdot \mathrm{Score}(t)$ (representing covered human work-hours) and **price-weighted score** $\mathrm{Score}_{\mathrm{price}} = \sum_{t \in \mathcal{T}} P_t \cdot \mathrm{Score}(t)$ (representing captured market value). The human baseline selects the highest-scoring submission among the $\ge 2$ annotators per task, serving as a "best junior office worker" reference line.

| Model / Baseline | Total $\mathrm{Score}$ ↑ | Time-Weighted $\mathrm{Score}_{\mathrm{time}}$ ↑ | Price-Weighted $\mathrm{Score}_{\mathrm{price}}$ ↑ | Avg Cost / Task (USD) ↓ | Avg Time / Task (h) ↓ | Zero-Score Rate | High-Score Rate (>50) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human (Best Annotator)** | **27.79** | **54.45** | **144.61** | \$6.8560 | 2.324 | **29%** | **21%** |
| **GLM-5.2** | **17.91** | 30.13 | 93.51 | \$1.4823 | 0.521 | — | **14%** |
| **Qwen3.7-Plus** | 17.51 | **34.73** | **106.50** | **\$0.2152** | 0.193 | **38%** | — |
| **Kimi K2.6** | 17.00 | 31.29 | 95.96 | \$0.7719 | 0.389 | — | — |
| **DeepSeek-V4-Pro** | 14.48 | 27.14 | 79.33 | \$0.6111 | **0.184** | 50% | — |
| **MiniMax M3** | 13.82 | 30.81 | 76.97 | \$1.7572 | 2.275 | 51% | — |

> Note: Entries marked "—" reflect percentages depicted only visually in Figure 7 bar plots without explicit numerical callouts in the paper text; no visual estimation is interpolated here.

Four core empirical findings emerge:
1. **Hard Quality Gap & Elevated Zero-Score Rates**: Even under strict negative regression penalties, the best junior human baseline scores only **27.79** (21% of tasks >50, 29% zero scores), underscoring the exacting demands of long-horizon office delivery. The strongest LLM (GLM-5.2 at 17.91) still lags junior humans by nearly **10 points**, while DeepSeek-V4-Pro and MiniMax M3 score zero on half or more of the benchmark (50% and 51%).
2. **Economic Weighting Reverses the Leaderboard**: GLM-5.2 claims first place in unweighted average thanks to the highest share of >50 scores (14%). However, once weighted by human hours or market price, **Qwen3.7-Plus (34.73 / 106.50) decisively overtakes the entire field**, at a per-task inference cost of only **\$0.2152** (under 1/30 of the \$6.8560 human outsourcing average and less than 1/6 of GLM-5.2's cost), while achieving the lowest zero-score rate among all LLMs (38%) and the largest share in the partial-progress buckets $(0,20]$ and $(20,50]$. Excelling on shorter tasks and steadily delivering on high-value long-horizon tasks prove to be distinct capabilities.
3. **Speed & Cost Advantages Do Not Translate Directly into Delivery Reliability**: Most LLMs finish in 0.18–0.52 hours (4–12× faster than humans) at costs from roughly twenty cents to under two dollars, yet speed does not predict quality—DeepSeek-V4-Pro is the fastest (0.184 h) yet ranks fourth, whereas MiniMax M3 spends 2.275 h (nearly matching human duration) at the highest cost (\$1.7572) while finishing last (13.82).
4. **Empirical Human Time $H_t$ Accurately Calibrates True Difficulty (Figure 8)**: Stratifying tasks by $H_t$ buckets shows monotonic, substantial score declines for both humans and every LLM as $H_t$ increases—with LLMs decaying far more steeply than humans—validating empirical human completion time as a higher-fidelity long-horizon difficulty ruler than step count or app count.

### 3.2 Critical Controlled Experiment: Dramatic Reversal of Coding Actions vs. GUI Actions (Section 5.4)

Using **Kimi K2.6** as the base model under the **CoAct-1** framework, the authors evaluate three action-space variants—**CoAct-Hybrid** (dynamic routing between GUI and code), **CoAct-Coding-Only** (programmatic code actions only), and **CoAct-CUA-Only** (GUI computer-use actions only)—across both the OSWorld office subset (`libreoffice_calc/impress/writer`) and OmegaUse-OfficeVal:

| CoAct Variant (K2.6 Backbone) | OSWorld Office Subset Score | OmegaUse-OfficeVal Score | Observed Trend |
| :--- | :---: | :---: | :--- |
| **CoAct-Hybrid** | **77.58** | 13.77 | Dominant on OSWorld; slightly behind pure code on long-horizon office tasks |
| **CoAct-Coding-Only** | 55.62 | **14.41** | Lowest on OSWorld, yet #1 on long-horizon deliverable verification |
| **CoAct-CUA-Only** | 68.90 | **0.78** | Strong on OSWorld, yet suffers near-total collapse on long-horizon office workflows |

This **dramatic ranking inversion** carries major methodological implications: on shorter, frontend-interactive benchmarks like OSWorld where visual grounding drives task success, combining GUI and code works best. Once tasks scale to a 2.32-hour human mean with dense formatting/data constraints and strict final-file inspection, pure GUI agents collapse completely (0.78) under element-grounding ambiguity, long action chains, and irreversible compounding errors—whereas direct Python/OOXML/script manipulation via coding actions proves vastly more reliable. The authors cautiously note that this does not negate the long-term utility of GUI control, but rather highlights that dynamic routing—"when to invoke scripts for precision edits versus when to visually inspect layout"—remains an open research challenge.

### 3.3 Fine-Grained Capability Breakdown by Domain, File Type, and Intent (Appendix G)

- **Domain Specialization**: No single model dominates every vertical—GLM-5.2 leads Engineering & Tech, Qwen3.7-Plus leads Business Operations, DeepSeek-V4-Pro leads Academic Papers, Kimi K2.6 is most robust on the long-tail "Other" category, and MiniMax M3 is relatively stronger on Administration. **Financial Data** emerges as a shared weak spot across virtually all LLMs.
- **Deliverable File-Type Divergence**: Models perform noticeably better on **Word and Excel** than on **PowerPoint and multi-file mixed deliverables**. Because spreadsheet formulas and tabular operations naturally align with programmatic scripting, several models approach junior human performance on Excel.
- **Operational Intent Divergence**: Structurally well-specified intents—**Annotate** (where GLM-5.2 stands out) and **Extract** (where Qwen3.7-Plus stands out)—yield the highest scores. Conversely, **Beautify** and open-ended **Other** instructions—which depend on visual aesthetics, layout consistency, and avoiding collateral damage to existing styles—suffer severe score drops across the board.

---

## 4. Limitations & Scope Boundaries

1. **No Visual Feedback Loop in the Main Experiment**: The unified internal scaffold exposes only shell commands and programmatic file I/O, with neither rendered page inspection nor GUI visual self-checking. This puts models at a structural disadvantage on PPT beautification, overflow prevention, and text-image alignment, making it difficult to disentangle "lack of visual aesthetic competence" from "missing render-and-inspect tooling."
2. **Dual Interpretation of Harsh Negative Rubrics & the Human Baseline**: Seeing the best of $\ge 2$ junior humans score only 27.79 (with 29% zeros) confirms both genuine task length/detail density and a subtle risk: high-density, zero-tolerance regression penalties (checking dozens of untouched formatting invariants per task) may be stricter than real workplace acceptance standards. If a manager would deem a file "ready after a 1-minute tweak" while a verifier penalizes a harmless untouched font attribute all the way down to zero, the benchmark risks **over-strictness**.
3. **Cross-Platform COM Residual & Missing Quantitative Calibration Metrics**: Although the open-source repository statically parses 94 tasks (forcibly downgrading 12 former COM verifiers to static parsing), 6 tasks still strictly require Windows + Microsoft Office COM and are skipped under Linux CI, complicating 100-task apples-to-apples reproduction across platforms. Moreover, the paper does not report quantitative post-resolution human–code agreement metrics (such as MAE, Pearson $r$, or Krippendorff's $\alpha$).

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Break the Privacy-Realism Deadlock with Sample-Grounded Reconstruction & 3/3 Unanimous Review
Real enterprise files can almost never be open-sourced directly, whereas synthetic documents drafted from scratch by LLMs look unmistakably artificial—hollow content, overly sterile formatting, and none of the messy edge cases found in real work. OmegaUse-OfficeVal's **1,715 → 595 → 282 → 100 funnel + sample-grounded sanitized reconstruction** offers a practical engineering middle path:
- **Actionable Design**: For office and multi-turn collaborative dataset pipelines, adopt a five-step production flow: *(1) collect authentic ticket requests + sample structural blueprints → (2) LLM-generate sanitized entities and prose → (3) human-audit and strip LLM repetition and residual PII → (4) independently recreate audio/video/images and manually check text-image occlusion → (5) require unanimous multi-expert admission*. Crucially, **preserve natural, colloquial user delegation phrasing** rather than rewriting prompts into spoon-fed step-by-step scripts.
- **Boundary & Pitfalls**: Sample-grounded reconstruction can quietly wash out the exact "nasty structural edge cases" that made the original document hard (cross-section headers, implicit merged cells, embedded fonts, chained formula dependencies). After reconstruction, domain experts must verify **Structural Fidelity** against the original sample—otherwise a 3-hour real challenge degenerates into a sterile 10-minute toy task.

### 2. Capture Low-Noise Difficulty & Economic Rulers via Quality-Gated Incentives & Outlier Trimming
Rather than slapping subjective `Easy / Medium / Hard` tags onto tasks, OmegaUse-OfficeVal demonstrates that **empirical human time $H_t$** correlates monotonically and negatively with model scores, serving as an objective difficulty scale. Its **Algorithm 1** directly closes the classic crowdsourcing timing loophole:
- **Actionable Design**: Whenever collecting human baselines and difficulty metadata, defend simultaneously against both "rushing sloppy work" and "padding hours":
  1. Include all rework duration in total recorded time while **zeroing out incentive points** for any submission that fails first-pass QA, making careless submission unprofitable;
  2. Use randomized double-blind dual assignment, automatically trigger a third annotator whenever $\max/\min > 1.3\times$, and aggregate via the **mean of the two shortest valid durations** to trim random outlier stalls;
  3. Pair duration measurements with real market prices and three-expert $A/B \ge 2$ outlier-trimmed price estimates to support value-weighted leaderboards and ROI Pareto analyses.
- **Boundary & Pitfalls**: This protocol requires fast, high-throughput expert QA turnaround; if reviewing a submission takes 30 minutes of manual inspection, QA becomes a severe bottleneck. Furthermore, protocols must explicitly distinguish "pure manual baselines" from "non-LLM baselines permitted to use traditional macros/scripts" so timing semantics stay consistent.

### 3. Design "Concise Prompt + Rich Multimodal Attachments" with Implicit Visual/Document Constraints
Across OmegaUse-OfficeVal's 100 tasks, there are **220 input files (including 77 images and 10 audio/video clips)**, with critical formatting rules, tabular numbers, and aesthetic targets residing inside reference PDFs, screenshots, or recordings rather than being spelled out in prompt text.
- **Actionable Design**: When building next-generation Cowork and document-generation benchmarks (cf. sibling notes [`CoworkEnv`](./coworkenv.md), [`EvoCowork`](./evocowork.md), and [`FrontierCowork`](./frontiercowork.md)), break the habit of monolithic all-text prompts. Construct composite inputs pairing **concise colloquial instructions with heterogeneous multimodal attachments (reference layout PDFs, whiteboard photos, meeting recordings, multi-sheet raw sources)** to genuinely test cross-modal extraction, grounding, and cross-document synthesis.
- **Boundary & Pitfalls**: Whenever constraints hide inside multimodal attachments, Builders must verify upfront that every implicit cue is **objectively legible and unambiguous** (e.g., line weights and font styles in a reference PDF are visually distinct) and coordinate allowable tolerance bands with verification engineers—avoiding penalizing models for blurry screenshots.

### 4. Enforce Trajectory-Agnostic Deliverable Contracts While Designing Thoughtful Default Action Spaces
The CoAct-1 ablation delivers a stark engineering wake-up call: on the exact same K2.6 backbone, pure GUI control scores **68.90** on OSWorld yet plummets to **0.78** on OmegaUse-OfficeVal, whereas pure coding actions top the chart at **14.41**.
- **Actionable Design**:
  1. Lock only the **final deliverable contract** (file formats, directory layout, editability) while leaving the execution trajectory unconstrained—allowing agents to exploit Python/OOXML scripting for bulk accuracy while letting stronger future multimodal agents integrate visual inspection or GUI refinements;
  2. Equip official reference sandboxes not only with shell, Python, and LibreOffice/document libraries, but also with **native headless render-to-image utilities (e.g., LibreOffice → PDF → PNG page viewer tools)** so code-first agents can run an "edit via script → render & visually inspect → refine" closed loop instead of failing PPT/layout tasks purely from toolchain blindness.
- **Boundary & Pitfalls**: Trajectory-agnostic grading works only when final artifact checks capture everything that matters. For tasks whose core objective involves interactive collaboration, approval workflows, or permission boundaries (such as [`SWE-CoWork`](./swe-cowork.md)), offline file inspection alone is insufficient and must be paired with state-transition auditing.

### 5. Guard Against "Over-Strictness" Pushing Past the Difficulty Floor via Human-Baseline Health Audits
Seeing the best junior human baseline score only **27.79** (with 29% zeros) certainly prevents rapid benchmark saturation, yet it also sounds an alarm for Builder-side **difficulty calibration and solvability auditing**.
- **Actionable Design**: Before freezing a hard long-horizon suite, enforce a **human-baseline health check** on every task (e.g., verifying that at least one proficient practitioner attains a strong score after reasonable iteration, or explicitly separating "genuine human oversight" from "zero scores triggered by overly brittle rules or underspecified implicit prohibitions"). Any task where multiple humans score zero should undergo mandatory triage to determine whether the task hides an unannounced formatting trap.
- **Boundary & Pitfalls**: Never manufacture artificial difficulty by piling on nitpicky formatting constraints orthogonal to business intent just to drag down LLM scores. Durable anti-saturation comes from **multi-step dependency chains, cross-file consistency, long-horizon planning, and authentic domain complexity**, not fragile traps that fail humans and agents alike.

---

## References & Provenance

- **Paper**: [arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- **Project Page & Leaderboard**: [omegause-officeval.github.io](https://omegause-officeval.github.io/)
- **Open-Source Code & Verification Harness**: [GitHub — baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) (Apache-2.0)
- **Dataset**: [Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- **Collection Index Provenance**: [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md) (Entry #4)
- **Verification Scope**: Full close reading of arXiv:2607.27155 including all appendices (Appendix A–G, Algorithm 1, Tables 1–5), official project homepage, open-source repository README, and core source files (`core/config.py`, `core/package_validator.py`, `core/verifier_registry.py`, `docs/verifier-contract.md`, `docs/security.md`, `data/rubrics-en/officeval_002.json`, and `verifiers/officeval_002_verifier.py`).
