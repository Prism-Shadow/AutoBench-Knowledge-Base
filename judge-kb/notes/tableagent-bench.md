---
title: 'How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild'
short_name: TableAgent-Bench
year: 2026
authors: Jingwang Huang, Jie Zhang, Haoyang Zeng, Changzai Pan, Xianjie Wu, Guanting Dong, Jiaheng Liu, Wei Zhang, Mingyu Zheng, Chunxiao Liu, Kaiwen Wei, Jiang Zhong, Jian Yang (Chongqing University, China Telecom AI, Beihang University, Renmin University of China, Nanjing University, IIE CAS)
tags:
- Rubric Design
- Judge Calibration & Alignment
- Performance & Anti-Saturation Metrics
category: 05-table-qa-benchmark
one_liner: ICML 2026 table evaluation framework TAEF diagnosing long-horizon trajectories via 4-dimension 9-metric grading, 3-LLM majority voting, and source-code auditing.
links:
  paper: https://proceedings.mlr.press/v306/huang26cf.html
  code: https://github.com/201983290498/TableAgentBench
  site: https://201983290498.github.io/TableAgentBench/
---

# How Far Can LLM Agents Reason with Tables? Benchmarking Multi-Turn Agentic Table Question Answering in the Wild

**English** | [中文](./tableagent-bench.zh.md)

> **Executive Summary**: In open multi-table, multi-turn industrial Table Question Answering (TableQA), relying solely on terminal Exact Match or lexical-overlap metrics such as ROUGE/BLEU can neither evaluate open-ended responses that blend numerical derivations with qualitative trend conclusions nor disentangle process failures—such as selecting the wrong table, exhausting step budgets on code errors, or cascading mid-dialogue errors—from a black-box aggregate score. Published at **ICML 2026 (PMLR Vol. 306)**, **TableAgent-Bench** (2,275 bilingual industrial tables, 1,310 multi-turn dialogues, 5,617 sub-questions) introduces **TAEF (Table-centric Agent Evaluation Framework)**, an automated joint process-and-outcome evaluation framework. TAEF constructs **9 complementary metrics across four dimensions**—**tool calling, table localization, sub-question response quality, and trajectory-level reliability** ($R_{\text{success}}$, TRR, TRP, IC, CQ, $\text{Avg@3}_{\text{sub}}$, Avg@3, $T_{\text{total}}$, CR)—where IC and CQ are adjudicated via **majority voting across a 3-model judge panel (GPT-5 + Qwen-Max + DeepSeek-V3.2)**, achieving **Cohen's $\kappa=0.851$** human-judge agreement on 100 sampled trajectories. Evaluation across 25 models shows that top frontier models reach **95%–100%** completion rate (CR), yet peak at just **53.40%** Information Coverage (IC) and remain pinned at **5.00%** strict all-turn trajectory pass rate (Avg@3). Through a line-by-line source audit of the open-source `TableAgentBench` repository, we further uncover six frontline evaluation-engineering lessons covering fixed absolute tolerance ($\le 0.1$), LLM-based fuzzy table-source matching, an OpenAI tool-format parsing bug, CQ prompt drift, and in-process `exec()` isolation boundaries.

---

## 1. Evaluation Problem Formulation: Why Traditional TableQA Graders Fail in Multi-Turn Agent Settings

Traditional TableQA benchmarks (e.g., WTQ, TabFact, TAT-QA) assume single-turn static inputs and short string or single-number outputs, allowing string Exact Match or simple deterministic scripts to suffice. Once the task scales to realistic multi-turn industrial analytics in TableAgent-Bench (averaging 4.15 tables per directory, 4.29 turns per dialogue, and 6 cross-turn dependency topologies), evaluation immediately hits three structural failure points:

1. **Entangled Deterministic and Open-Ended Outputs**: A single sub-question ground truth routinely mixes exact quantitative figures (e.g., "cost per kilometer of 41,459 ten-thousand RMB, accounting for 10.89%"), conditional determinations (e.g., "data missing, turnover ratio cannot be computed"), and qualitative trend conclusions—rendering lexical overlap metrics (ROUGE-L / BLEU) completely unreliable;
2. **Black-Box Outcome Scores Mask True Bottlenecks**: Assigning only a terminal 0/1 score cannot distinguish whether an agent guessed correctly from parametric memory, missed a crucial worksheet during retrieval, or terminated early after looping on Python `KeyError` exceptions caused by merged cells;
3. **Score Hedging and Full-Table Dumping**: If a grader rewards Information Coverage alone, models can trivially game high recall by listing mutually contradictory guesses ("it might be A, or possibly B") or dumping an entire raw CSV verbatim into their final reply.

TAEF addresses these challenges by persisting complete multi-turn execution traces (user queries, agent reasoning, tool arguments and outputs, final JSON answers, and declared `data_source`) and feeding them into a modular four-prong pipeline combining **deterministic trace parsing + structured scoring-point judging + reference-free anti-gaming content quality judging + table-dependency verification**.

---

## 2. TAEF Four-Dimension Nine-Metric Evaluation System & Judging Pipeline

Synthesizing Section 4.2, Appendix D.3, and the open-source `src/evaluation/` modules (`trace_analysis.py`, `base_metric.py`, `evaluation_judge.py`, `batch_evaluator.py`), TAEF's end-to-end grading pipeline operates as follows:

```text
Multi-Turn Trace JSON (conversation_trace, metadata)  +  Ground Truth (samples.json: checkout_list)
         │
         ▼
[Step 1: Trace Parsing & Forced Turn Alignment (trace_analysis.py)]
  ├─ Auto-detect format: OpenAI Function-Call format (tool_calls / role="tool") vs. Legacy XML tag format
  ├─ Extract per-turn (query, tool_call_turns, answer, data_source)
  └─ Force-align against checkout_list: unanswered turns after hitting the 70-step cap ──▶ flag is_missing = True
         │
         ├──▶ [Dimension 1: Tool Calling (ToolMetric, Deterministic)]
         │      • R_success = N_success / N_total (error-free tool execution rate across the full task)
         │      • Extra source-code metrics: total_tokens, tool_parallelism (avg parallel tool calls/turn)
         │
         ├──▶ [Dimension 2: Table Localization (TableDependMetric)]
         │      • Compare agent-declared data_source (P) vs. human-verified related_tables (G)
         │      • TRR = |P ∩ G| / |G| (Table Retrieval Recall), TRP = |P ∩ G| / |P| (Table Retrieval Precision)
         │
         ├──▶ [Dimension 3: Sub-Question Quality (AccuracyMetric + QualityMetric, 3-LLM Voting Panel)]
         │      • IC (Information Coverage): matched scoring points C / total scoring points N
         │      • CQ (Content Quality, Reference-Free 1–5 + 1–5): Answer-Internal Consistency + Task-Irrelevant Redundancy
         │
         └──▶ [Dimension 4: Trajectory-Level Aggregation (BatchEvaluator, Strict vs. Non-Strict)]
                • Avg@3_sub: Sub-question strict full-coverage pass rate (coverage_ratio >= 1.0, averaged over 3 runs)
                • Avg@3:     Trajectory strict all-pass rate (every sub-question in the dialogue satisfies coverage_ratio >= 1.0)
                • T_total:   Total tool-calling steps per trajectory  |  CR = N_complete / N_task (completion rate within 70 steps)
```

### 2.1 Mathematical Definitions of the Four Dimensions & Nine Metrics

1. **Tool Calling Reliability**: Measures execution stability over the entire task:
   $$R_{\text{success}} = \frac{N_{\text{success}}}{N_{\text{total}}}$$
   where $N_{\text{success}}$ is the number of tool invocations executed without runtime errors and $N_{\text{total}}$ is total invocation attempts.
2. **Table Localization Capability**: Let $G$ denote the human-verified set of ground-truth tables required for a turn and $P$ denote the set of tables retrieved and used by the model. Table Retrieval Precision (TRP) and Table Retrieval Recall (TRR) are defined as:
   $$\text{TRP} = \frac{|P \cap G|}{|P|}, \qquad \text{TRR} = \frac{|P \cap G|}{|G|}$$
   The paper elevates **TRR** alongside **IC** as primary diagnostic metrics—high TRR is a prerequisite for avoiding missing-data errors downstream.
3. **Sub-Question Response Quality**:
   - **Information Coverage (IC)**: During Stage 3 quality control, human experts decompose each reference answer into atomic **Scoring Points** (numbers, conditions, trends, conclusions; averaging 3.69 per sub-question in the public subset). Judges evaluate whether each scoring point is fully satisfied and compute $\text{IC} = C / N$;
   - **Content Quality (CQ, Paper Appendix D.3)**: A **reference-free dual-dimension 5-point rubric** specifically engineered to deter "enumerative hedging" and "table dumping" (summing to a maximum of 10 points, matching the Table 4 scale peaking at 6.79):
     - **Answer-Internal Consistency (1–5 points)**: Ignores external factual truth and audits purely for internal logical coherence—writing "sales increased" in the analysis while concluding "sales declined" scores 1/5; hedging across multiple conflicting options ("might be A or B") to game IC scores 3/5; rigorous internal consistency scores 5/5;
     - **Task-Irrelevant Redundancy (1–5 points)**: Separates **Data Redundancy** from **Intent Redundancy**—dumping an entire source table verbatim or writing a sprawling off-topic monologue scores 1/5; attaching unrelated columns or mild over-elaboration scores 3/5; crisp, focused adherence to the core query scores 5/5.
   - **Multi-Judge Majority Voting & Human Calibration**: In main experiments, IC and CQ are adjudicated via majority voting across a **3-model panel (GPT-5, Qwen-Max, DeepSeek-V3.2)** at `temperature = 0`. To validate reliability, three human annotators blindly audited IC, CQ, and Avg@3 on **100 randomly sampled full trajectories**, yielding **Cohen's $\kappa = 0.851$** between automated evaluation and human judgment (compared with $\kappa = 0.873$ during Stage 3 dataset verification).
4. **Trajectory-Level Metrics**:
   - **Solution Quality ($\text{Avg@}k$ and $\text{Avg@}k_{\text{sub}}$)**: Inspired by VitaBench, each task is evaluated over $k=3$ repeated runs and averaged. In `batch_evaluator.py`, a single sub-question passes only when `coverage_ratio >= 1.0` (100% of scoring points covered, reported as $\text{Avg@3}_{\text{sub}}$); an entire multi-turn dialogue passes **only when every single sub-question satisfies `coverage_ratio >= 1.0`** (reported as $\text{Avg@3}$). Thus IC provides smooth credit for partial progress, while Avg@3 captures the zero-tolerance end-to-end reliability required in production delivery;
   - **Efficiency ($T_{\text{total}}$) & Process Completion Rate (CR)**: $T_{\text{total}}$ records average total tool-calling steps per trajectory; $\text{CR} = N_{\text{complete}} / N_{\text{task}}$ measures the fraction of tasks answering all sub-questions within the $S_{\max}=70$ step cap. When a trajectory hits the 70-step ceiling early and leaves trailing sub-questions unanswered, `BatchEvaluator` computes both **Strict** (missing turns scored 0 and retained in the denominator) and **Non-Strict** (missing turns excluded) Micro/Macro averages, preventing truncated runs from artificially inflating scores.

### 2.2 End-to-End Sub-Question Grading Trace (First-Hand Example from `samples.json`)

Taking Turn 3 (engineering cost breakdown comparison) of sample 0 (a Tree-topology dialogue) in the public `dataset/samples.json` illustrates how TAEF orchestrates all four grading checks on a single turn:

- **User Sub-Question**: Compare the itemized per-kilometer construction costs between the Fengming Avenue Phase I and Wanjiang Road projects, calculate the cost share of bridge engineering for each, and identify which project has both a higher absolute bridge cost and a higher bridge cost share.
- **Human-Verified Ground-Truth Table (`related_tables`)**: `["生产制造 表格 (609)_Sheet62.csv"]` *(Manufacturing Table (609), Sheet 62)*
- **Human-Annotated Scoring Points (`score_points`, $N=3$)**:
  1. Bridge engineering cost per kilometer is `41459` (ten-thousand RMB/km) for Fengming Avenue Phase I and `17591.83` (ten-thousand RMB/km) for Wanjiang Road;
  2. Fengming Avenue Phase I's per-kilometer bridge engineering cost is significantly higher than Wanjiang Road's;
  3. Fengming Avenue Phase I is the more prominent critical cost-control point, with bridge engineering accounting for `10.89%` of cost versus `5.65%` for Wanjiang Road—higher for Fengming Avenue Phase I.
- **Joint Grading Mechanics**:
  - `SCORE_POINTS_ACC_JUDGE` verifies each of the 3 scoring points independently (every sub-claim within a point must hold simultaneously—omitting `5.65%` fails point 3 entirely, dropping $\text{IC}$ to `2/3 = 0.667`, setting `Avg@3_sub = 0`, and **zeroing out `Avg@3` for the entire 5-turn dialogue**);
  - The `CQ` judge independently inspects the response without ground truth for internal self-contradiction (e.g., computing 10.89% above yet claiming Wanjiang Road is higher in the conclusion) or dumping the full budget detail table verbatim;
  - `TableDependMetric` applies LLM-based fuzzy matching rules against the agent's self-reported `data_source` (reporting either the parent workbook `生产制造 表格 (609).xlsx` or a cleaned derivative `_Sheet62_merged.csv` still counts as a match under rules 2–4, awarding $\text{TRR} = 1.0$).

---

## 3. First-Hand Code-vs-Paper Discrepancy Audit of the Open-Source Evaluation Repository

Direct inspection of the open-source `TableAgentBench` evaluation codebase uncovers 6 critical implementation details and latent pitfalls invisible from the paper prose alone yet vital for Judge engineering:

| Audit Item | Source Code Location | First-Hand Verification Finding | Impact on Evaluation Validity & Fairness |
| :--- | :--- | :--- | :--- |
| **1. Fixed Absolute Tolerance $\le 0.1$ for IC** | `AgentEvalPrompt.py` (`SCORE_POINTS_ACC_JUDGE`) | Numerical matching hardcodes an **absolute error tolerance of $\le 0.1$** (not relative percentage tolerance); additionally, the prompt's example JSON omits a comma after `"reasoning"` and leaves a trailing comma on the last field | Excessively loose for small decimal ratios (e.g., `0.05` vs. `0.14`) yet overly harsh for multi-million financial figures (e.g., `41459` vs. `41459.2`); malformed example JSON can induce parse failures in weaker judges (which silently default to score 0) |
| **2. LLM Fuzzy Table Matching + Self-Reported `data_source`** | `base_metric.py` (`TableDependMetric`) & `TABLE_COVERAGE_EVAL_PROMPT` | Because agents convert `.xlsx` to `.csv`, split sheets, and merge headers into `_merged`/`_split`/`_partN` files, TRR/TRP is not pure string intersection; an LLM matches agent-declared `data_source` against `related_tables` via 4 rules (Exact / Variant / Sheet / Inclusion) | Cleverly solves exact-match breakage from renamed intermediate files, but audits only **model-self-reported `data_source`** rather than sandbox file-read logs—omitted or hallucinated filenames distort TRR/TRP; helpfully, `batch_evaluator.py` adds a **`High Accuracy, Low Table Recall` (`cov>=1.0 & recall<1.0`) anomaly diagnostic report** to flag suspicious "right answer, wrong table" cases |
| **3. CQ Prompt & Judge-Panel Configuration Drift** | `AgentEvalPrompt.py` (`ANSWER_LLM_JUDGE`) & `evaluate.py` | Paper Appendix D.3 specifies a **reference-free 2-dimension rubric** (Consistency + Redundancy, out of 10) with **3-model majority voting**; the open-source repo instead implements a **reference-based 3-dimension rubric** (Richness / Redundancy / Contradiction, 1–5 each) and `evaluate.py` defaults to a single judge (`eval_config_key`) | External researchers running the public script cannot reproduce Table 4's CQ scale or 3-judge de-biasing 1:1; worse, `ANSWER_LLM_JUDGE` expects an `answer` field whereas the 379 public `samples.json` records supply almost exclusively `score_points` |
| **4. OpenAI-Format Tool Success Rate Bug** | `trace_analysis.py` L263–275 (`_parse_openai_format`) | The legacy XML branch checks `'[SUCCESS]' in result`; in the OpenAI `role="tool"` branch, the code writes `if 'Error' in content or 'Exception' in content: pass` and then **unconditionally hardcodes `item.success = 'success'`** | Evaluating OpenAI Function-Call traces directly with the current open-source script inflates $R_{\text{success}}$ to a bogus 100%, diverging sharply from the 22.17%–94.57% rates accurately reported in Table 4 |
| **5. Deterministic `UserAgent` Replay** | `user_agent.py` L70–83 | Comments out the LLM-driven interactive follow-up call and returns `current_item['info_item']` verbatim in sequence | Eliminates user-simulator stochasticity for strict cross-model comparability, but conflicts with V2 augmented items designed to omit constraints and elicit clarification dialogue |
| **6. Weak Sandbox Isolation Boundaries** | `code_generator.py` & `cmd_executor.py` | `PythonCodeExecutor` runs `exec(code, exec_globals)` directly inside the worker process, and its `timeout=30` parameter **is never actually enforced to interrupt execution**; `CmdExecutor` uses `shell=True` guarded only by an 18-pattern regex blacklist | Lacks container/OS-level hard isolation against malicious commands, infinite loops, or unauthorized reads of evaluation ground truth (`samples.json`) outside `/tmp`, relying solely on soft System Prompt prohibitions |

---

## 4. Diagnostic Insights Across 25 Models & Failure Mode Dissection

Table 4 evaluates 25 Thinking and Non-Thinking models under a unified 32K context window, 70-step budget, and $T=0$ across 3 runs. Representative tiers across all metrics are summarized below:

| Model (Mode) | IC (%) $\uparrow$ | $\text{Avg@3}_{\text{sub}}$ (%) $\uparrow$ | CQ $\uparrow$ | Avg@3 (%) $\uparrow$ | CR (%) $\uparrow$ | $T_{\text{total}}$ $\downarrow$ | TRR / TRP (%) $\uparrow$ | $R_{\text{success}}$ (%) $\uparrow$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Gemini-3-Pro-Preview** *(Think)* | **53.40** | **28.25** | **6.79** | **5.00** | 100.00 | 16.37 | **85.30** / **89.10** | **94.57** |
| **Claude-Haiku-4-5** *(Think)* | 51.10 | 24.38 | 5.57 | 0.00 | 97.50 | 36.62 | 76.50 / 74.50 | 94.24 |
| **GPT-5** *(Think)* | 50.20 | 24.29 | 6.23 | **5.00** | 100.00 | **16.23** | 83.80 / 82.10 | 90.77 |
| **GLM-4.7** *(Think)* | 47.40 | 26.11 | 5.75 | 4.68 | 98.12 | 28.68 | 81.80 / 83.50 | 83.60 |
| **DeepSeek-V3.2-Thinking** *(Think)* | 46.80 | 27.12 | 6.42 | 0.00 | 100.00 | 35.25 | 74.80 / 74.60 | 89.86 |
| **Kimi-K2-Thinking** *(Think)* | 45.50 | 25.42 | 5.91 | **5.00** | 100.00 | 22.15 | 82.90 / 79.80 | 88.86 |
| **Claude-Haiku-4-5** *(Non-Think)* | 41.00 | 22.60 | 5.31 | 0.00 | 80.00 | 40.20 | 72.20 / 73.00 | 43.72 |
| **DeepSeek-V3.2** *(Non-Think)* | 27.50 | 18.64 | 6.50 | 0.00 | 100.00 | 22.29 | 34.40 / 32.30 | 91.54 |
| **Qwen3-14B** *(Think / Non-Think)* | 5.15 / 3.30 | 1.61 / 0.87 | 1.71 / 1.39 | 0.00 / 0.00 | 83.9 / 92.5 | 39.5 / 44.0 | 52.9 / 44.4 (TRR) | 22.17 / 80.50 |

Together with Tables 5–6 and Figures 5–9, this metric matrix exposes four high-signal empirical patterns for evaluation design:

| Diagnostic Phenomenon | Key Empirical Evidence (Table 4 / Table 6 / Figures 5–6) | Attribution & Grading Implications |
| :--- | :--- | :--- |
| **1. Three-Step Cliff: "High Completion, Moderate Coverage, Near-Zero Exact Pass"** | Gemini-3-Pro: CR **100%** $\to$ IC **53.40%** $\to$ $\text{Avg@3}_{\text{sub}}$ **28.25%** $\to$ Avg@3 **5.00%**; DeepSeek-V3.2-Thinking: CR **100%** and $\text{Avg@3}_{\text{sub}}$ **27.12%**, yet trajectory-level Avg@3 collapses to **0.00%** | Strict multi-turn pass rate decays exponentially with turn count ($0.28^{4.29} \approx 0.4\%$, held at 5% only by cross-turn difficulty correlation); **reporting CR or IC alone severely overstates production readiness**—joint reporting with Avg@k is mandatory |
| **2. Thinking Mode Boosts Table Localization & Global Intent** | Paper prose reports Kimi-K2-Thinking gains **+12.1% IC** over its non-thinking counterpart (Table 4 lists non-thinking baseline Kimi-K2-0905-Preview at 35.70% vs. Thinking at 45.50%, a +9.80 pp absolute gap); enabling Thinking on DeepSeek-V3.2 rockets **TRR from 34.40% to 74.80%** and IC from 27.50% to 46.80%; Claude-Haiku-4-5 jumps from 43.72% to 94.24% in $R_{\text{success}}$ | Explicit reasoning chains substantially improve synthesis of multi-turn tool outputs and cross-table localization, whereas non-thinking models fixate on local tool outputs or emit premature incomplete answers |
| **3. Tool Failure Rates Trigger Step Explosion & Timeout Truncation** | Python executor accounts for **58.00%** of calls with a **27.60%** error rate; low-$R_{\text{success}}$ models like Qwen3-14B-Thinking (22.17%) and Qwen3-8B-Thinking (38.38%) burn 40–63 steps and repeatedly hit the 70-step ceiling, dragging CR down to 43%–84% | **Myopic Debugging**: Agents exhaust budgets repeatedly patching syntax/column errors and forget to re-verify original user constraints once the script finally runs |
| **4. Four Failure Causes Across 100 Audited Trajectories** | **Table Understanding Errors 38%** (e.g., repeatedly triggering `NameError: all_data` in the stateless executor), **Question Understanding Deviations 36%** (off-target replies such as answering course count instead of average duration), **Table Localization Errors 21%** (improperly calling `pd.concat` on two distinct toll-station tables), **Multi-Turn Error Propagation 5%** (carrying a Turn 1 misjudgment of June profit decline into the Turn 4 final report) | Proves that **high retrieval recall alone (TRR 85%+) is far from sufficient**—74% of terminal failures occur *after* retrieving the table, during complex layout parsing and multi-facet intent coverage |

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Pair a "Localization + Coverage + Quality + Strict All-Pass" Four-Metric Dashboard with `High-IC & Low-TRR` Anti-Guessing Probes
- **Paper / First-Hand Anchor**: TAEF combines `TRR/TRP` (table finding) + `IC` (atomic point coverage) + `CQ` (internal consistency & redundancy penalties) + `Avg@3` (zero-tolerance all-turn pass rate) to expose the false comfort of "100% CR with 0%–5% Avg@3"; `batch_evaluator.py` also includes an automated report highlighting anomalous cases where `coverage >= 1.0 and recall < 1.0`.
- **Actionable Practice**: Never summarize multi-step retrieval, multi-table analytics, or long-horizon agent benchmarks with a single scalar score. Standardize a four-panel diagnostic report: (1) process input fidelity (evidence/table Recall & Precision); (2) fine-grained atomic scoring-point coverage (preserving smooth gradients against vanishing signal); (3) strict end-to-end Pass/Avg@k (measuring production-grade deliverability); and (4) automated audit hooks exporting both **"high score + low evidence recall"** (catching parametric memorization, data leakage, or omitted citations) and **"full evidence recall + low score"** (isolating genuine reasoning bottlenecks) for human spot-checking.
- **Boundaries & Pitfalls**: During early capability ramp-up when trajectory-level Avg@k hovers near 0%, never rank models by Avg@k alone (1–2 noisy items can flip rankings arbitrarily); use IC and $\text{Avg@k}_{\text{sub}}$ as primary gradient metrics and Avg@k as the anti-saturation North Star.

### 2. Upgrade Fixed Absolute Tolerance ($\le 0.1$) to Scale-Aware Hybrid Tolerance and Unit-Test Judge Prompts Before Release
- **Paper / First-Hand Anchor**: `SCORE_POINTS_ACC_JUDGE` hardcodes "numeric absolute error $\le 0.1$"—breaking across small decimal ratios and multi-million figures—and ships with two syntax errors (missing comma and trailing comma) in its example JSON, silently collapsing judge parse errors to `coverage_ratio = 0.0`.
- **Actionable Practice**:
  1. Adopt a **relative + absolute hybrid tolerance rule** across tabular, financial, and scientific judges (e.g., $|\hat{y} - y| \le \max(\epsilon_{\text{abs}}, \epsilon_{\text{rel}} \cdot |y|)$ with typical $\epsilon_{\text{rel}} = 1\%$ or $0.5\%$ and $\epsilon_{\text{abs}} = 10^{-3}$, paired with explicit normalization rules equating percentages like `0.1089` vs. `10.89%` and scaled units such as "ten-thousand RMB" vs. "RMB");
  2. Enforce pre-release CI unit tests over every Judge Prompt: verify embedded JSON examples pass `json.loads()`, and strictly separate **`JUDGE_PARSE_ERROR` (trigger retry or exclude from denominator)** from **model failure (score 0)** rather than silently penalizing models for judge failures.
- **Boundaries & Pitfalls**: For exact accounting reconciliation, cryptography, or discrete counts (e.g., "how many companies"), relative tolerance can wrongly accept off-by-one answers; tag tolerance profiles per scoring-point type (exact discrete count/ID vs. continuous estimate/floating-point ratio).

### 3. Deploy a "Reference-Free CQ Judge" to Neutralize Hedging & Table Dumping, While Pinning Multi-Judge Voting & Code-Paper Parity
- **Paper / First-Hand Anchor**: Appendix D.3's reference-free CQ rubric targets "might be A or B" hedging via `Answer-Internal Consistency` and raw "Table Dumps" via `Task-Irrelevant Redundancy`, backed by 3-model majority voting (GPT-5 + Qwen-Max + DeepSeek-V3.2; human agreement $\kappa = 0.851$). Yet the public repo lagged behind on an older 3-dimension single-judge script, fracturing reproducibility.
- **Actionable Practice**:
  1. Any open-ended benchmark graded by Scoring-Point Coverage (IC) **must pair an independent anti-gaming quality dimension** auditing internal contradictions, hedging, and verbatim data dumps—ideally enforced via a multiplicative gate or co-headline leaderboard column so 3,000-word "shotgun prose" cannot inflate IC;
  2. Compose multi-judge panels from cross-vendor model families (at least 3 distinct families), and enforce **version-hash pinning + code-vs-paper parity audits** so the public repository's default prompts, model roster, and aggregation formulas match the published main table identically.
- **Boundaries & Pitfalls**: Tripling judge calls triples API cost; a pragmatic tiered workflow uses a single calibrated lightweight judge for daily iteration and the full 3-family voting panel + 100-item blind human $\kappa$ audit for official leaderboard releases.

### 4. Upgrade Table Attribution (TRR/TRP) and Tool Success Rate ($R_{\text{success}}$) from Soft Self-Reporting to Low-Level Sandbox Execution Auditing
- **Paper / First-Hand Anchor**: In the open-source codebase, `TableDependMetric` inspects only the agent's self-reported `data_source` string via 4-rule LLM fuzzy matching, while `_parse_openai_format` erroneously hardcodes `item.success = 'success'` on the OpenAI tool-call branch.
- **Actionable Practice**:
  1. **Bind tool success rates directly to structured `ToolResult.success` booleans and process exit codes returned by executors**, writing an immutable `tool_exec_ok: true/false` field at trace logging time instead of guessing success post hoc by regex-parsing natural-language logs;
  2. **Audit table localization via dual-track verification**: keep self-reported `data_source` to measure citation faithfulness, while logging physical files actually opened/read at the sandbox layer (tracking deterministic lineage graphs across `xlsx -> csv -> merged`) to replace LLM filename guesswork and eliminate distortion from silent reads or fabricated citations.
- **Boundaries & Pitfalls**: Tracing files opened inside `python_code_executor` requires `sys.addaudithook`, container `strace`, or read-only filesystem interception—and must exclude passive directory listings (`ls`/`find`) so only tables whose contents were genuinely read enter the used-table set $P$.

### 5. Enforce Container-Level Hard Isolation & Timeout Breakers to Close Security and Cheating Holes in In-Process `exec()`
- **Paper / First-Hand Anchor**: Source auditing reveals that `PythonCodeExecutor` invokes `exec()` directly inside the worker process without enforcing its `timeout=30` parameter, and `CmdExecutor` relies on `shell=True` + an 18-pattern regex blacklist alongside soft System Prompt warnings not to access paths outside `/tmp`.
- **Actionable Practice**: Any evaluation harness permitting evaluated agents to execute Python or Shell code on external submissions or closed-model leaderboards must isolate execution inside **network-disabled containers or microVMs (Docker / gVisor / Firecracker) with read-only table mounts and hard CPU, memory, and wall-clock timeout breakers**, guaranteeing that ground-truth files (`samples.json`) and API keys never appear in mounted paths or environment variables. Preserve `BatchEvaluator`'s sound reporting practice of jointly disclosing both **Strict (including missing steps)** and **Non-Strict (excluding missing steps)** statistics alongside exact denominators.
- **Boundaries & Pitfalls**: Container cold-start latency can slow evaluation; combine pre-warmed container pools with per-task writable OverlayFS resets to achieve millisecond-level recovery alongside strong security isolation.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 3, TableAgent-Bench)
- Official paper (ICML 2026, PMLR Vol. 306, pp. 48385–48418): <https://proceedings.mlr.press/v306/huang26cf.html> (PDF: <https://raw.githubusercontent.com/mlresearch/v306/main/assets/huang26cf/huang26cf.pdf>)
- Official open-source code & evaluation implementation: <https://github.com/201983290498/TableAgentBench>
- Official project page: <https://201983290498.github.io/TableAgentBench/>
- Verification scope: Page-by-page verification of the full 34-page PMLR PDF (main text + Tables 1–8 + Figures 1–10 + Appendices A–D), plus line-by-line source audit of `evaluate.py`, `src/evaluation/base_metric.py`, `src/evaluation/batch_evaluator.py`, `src/evaluation/evaluation_judge.py`, `src/evaluation/trace_analysis.py`, `src/prompts/AgentEvalPrompt.py`, `src/agents/user_agent.py`, `src/tools/code_generator.py`, and `src/tools/cmd_executor.py`.
