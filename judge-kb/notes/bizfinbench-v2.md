---
title: 'BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation'
short_name: BizFinBench.v2
year: 2026
authors: HiThink Research & Shanghai University of Finance and Economics
tags:
- Deterministic Verification
- Task Authenticity & Anti-Leakage
- Solvability & Grader Self-Checks
category: 01-finance-benchmark
one_liner: 28,860-item US/China financial benchmark combining pure rule-based deterministic grading with slippage- and fee-aware live trading simulation.
links:
  paper: https://arxiv.org/abs/2601.06401
  code: https://github.com/HiThink-Research/BizFinBench.v2
  blog: https://hithink-research.github.io/BizFinBench.v2/
  dataset: https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2
---

# BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation

**English** | [中文](./bizfinbench-v2.zh.md)

> **Executive Summary**: Accepted at ICML 2026 (HiThink Research & Shanghai University of Finance and Economics). Addressing the dual distortions of existing financial benchmarks—detachment from production workflows and exclusive reliance on static offline questions—BizFinBench.v2 builds a dual-track, bilingual evaluation suite of 4 scenarios, 8 offline + 2 online tasks, and **28,860 verifiable items** mined from real Chinese A-share and US equity platform queries. From an evaluation and grading (Judge) perspective, its defining hallmark is **completely eliminating dynamic LLM-as-a-Judge**: all 9 offline and time-windowed online tasks rely on **pure rule-based deterministic verification** (covering bilingual JSON key extraction, high-precision numeric comparison, and anti-cheating tolerance-interval consistency gates), while online Portfolio Asset Allocation (PAA) settles via live risk-adjusted financial metrics under explicit microstructure friction alongside traditional quantitative baselines, anchored by an independent blind human financial expert bar of **84.8%**. A deep source-code audit of the official `eval_*.py` scripts simultaneously uncovers subtle fragilities in reasoning-chain stripping, JSON candidate ranking, and ultra-strict floating-point tolerances (`1e-9`), offering a high-signal empirical case study for grader self-checks and format-vs-capability disentanglement.

## 1. Research Motivation, Task Landscape & Core Evaluation Challenges

Existing financial benchmarks (FinEval, CFLUE, FinQA, ConvFinQA, FinMaster, FinBen, FinanceMath, FinanceReasoning) suffer from two systemic biases: first, items stem largely from rewritten exams or synthetic generation, stripping out real-world typos, redundant long contexts, and cross-source conflicts so fine-tuned models can game leaderboards while failing in production; second, purely static offline single-shot QA cannot measure real-time judgment or live risk control under streaming market information.

BizFinBench.v2 recasts evaluation into a **dual-track framework of "Core Business Capability (8 offline tasks) + Online Performance (2 real-time tasks)"**, spanning retail and institutional queries across Chinese A-shares and US equities (28,860 bounded verifiable items + theoretically unbounded hourly PAA trading). All offline tasks pass through a three-stage quality funnel: "multi-dimensional platform clustering & PII de-identification -> item-by-item curation by 10 frontline business experts (>5 yrs experience) deliberately retaining real perturbations -> three-group cross-validation by 6 senior financial institute experts (>10 yrs experience)."

| Business Scenario | Task Name | Abbr. | # Items | Avg. Tokens | Evaluation Mode & Real-World Capability Tested |
| :--- | :--- | :---: | ---: | ---: | :--- |
| **BIP** (Business Information Provenance) | Anomaly Information Tracing | AIT | 3,963 | 8,679 | Offline forward/reverse lookup: pinpoint or exclude root causes of stock anomalies from noisy multi-source news |
| | Financial Multi-turn Perception | FMP | 4,497 | 10,361 | Offline multi-turn semantic alignment: map candidate descriptions back to historical multi-turn conversation indices |
| | Financial Data Description | FDD | 3,803 | 3,577 | Offline fact verification: cross-check data descriptions against raw tables to find accurate or clearly erroneous entries |
| **FLR** (Financial Logic Reasoning) | Financial Quantitative Computation | FQC | 2,000 | 1,984 | Offline distractor-laden high-precision math: mixes irrelevant formulas/data; subset intentionally unanswerable |
| | Event Logic Reasoning | ELR | 3,944 | 437 | Offline causal/temporal ordering: order 4/5/6/7/8 macro and micro financial events along a causal chain |
| | Counterfactual Inference | CI | 604 | 2,267 | Offline counterfactual deduction: perform expert-level quantitative reasoning under hypothetical policy/industry shocks |
| **SFP** (Stakeholder Feature Perception) | User Sentiment Analysis | SA | 4,000 | 3,326 | Offline subjective quantification: synthesize persona, holdings, fills, market trend, and news into a sentiment score (±10%) |
| | Financial Report Analysis | FRA | 2,000 | 19,681 | Offline long-context peer comparison: analyze 2–5 complete corporate filings for industry ranking (China A-shares only) |
| **RMD** (Real-time Market Discernment) | Stock Price Prediction | SPP | 4,049 | 5,510 | Online windowed: 100 popular US/China stocks (2025.11.05–12.24); 1-month multi-source feeds -> predict closing price (±1%) |
| | Portfolio Asset Allocation | PAA | Unbounded | — | Online live simulation (2025.11.19–2026.03.30): hourly buy/sell/hold decisions on trading days; initial \$10,000 |

## 2. Pure Rule-Based Deterministic Grading System & Official Source-Code Audit

BizFinBench.v2's boldest evaluation claim across both paper and repository is **"No Judge Model"**—all 9 accuracy-scored tasks run **deterministic Python rule scripts** (integrated into HiThink Research's `GAGE` evaluation harness), guaranteeing 100% deterministic reproducibility and high-throughput bulk execution. Auditing `utils/JsonPaser.py` and all 8 `benchmark_code/BizFinBench.v2/eval_*.py` scripts reconstructs the complete grading contract matrix:

```text
Raw Model Output (predict_result)
   │
   ├─► [Set / Multi-Select / Ordering / Computation] (AIT, FMP, FDD, FQC, CI, ELR, FRA)
   │     ├─ CoT Stripping: FMP & FRA explicitly run re.sub("[\s\S]*think>", "", text)
   │     │                 AIT/FDD/FQC/ELR do NOT strip <think>; passed directly to global JsonPaser scan
   │     ├─ Extraction Protocol:
   │     │   · JsonPaser (AIT/FDD/FQC/CI/ELR): collects ```json, json{...}, and stack-balanced {...},
   │     │     strips trailing commas and bare newlines inside strings, then tries json.loads
   │     │     **sorted by ascending string length**, returning the FIRST valid JSON object
   │     │   · Array Extraction (FMP): regex-extracts ```json[...]``` or trailing [{...}] JSON array
   │     │   · Final Boxed (FRA): re.findall("boxed\{.*?\}") taking the LAST match, stripping commas & spaces
   │     └─ Scoring Rules:
   │         · AIT: exact set = 1.0; non-empty proper subset (zero false positives) = round(|pred|/|gt|, 2); else 0.0
   │         · FMP: per description_id / "描述编号" (ZH key), compare sorted turn-ID lists; score = correct / total
   │         · FDD: strict ordered-set exact match (1.0 / 0.0)
   │         · FQC & CI (shared script): extract first float, |pred - gt| < 1e-4 -> 1.0; if non-numeric, fallback to exact string match
   │         · ELR: whitespace-stripped exact string match (keys: answer / "排序结果" [ZH key] / result)
   │         · FRA: exact match after stripping English/Chinese commas and whitespace
   │
   └─► [Business Tolerance Interval] (SA: ±10%, SPP: ±1%)
         ├─ Tail Window: scans last 8,000 chars in reverse for final answer_boxed{...} and interval_boxed{[l,u]}
         │               (supports single/double braces; fallback grabs last number / [a,b] in final 300/600 chars)
         ├─ Two-Step Hard Gate (both required):
         │   1) Anti-cheating interval consistency check: interval MUST equal [lo_mul * answer, hi_mul * answer]
         │      (SA: 0.90/1.10; SPP: 0.99/1.01) with floating-point tolerance rel_tol=1e-9, abs_tol=1e-9
         │   2) Ground-truth coverage check: 1.0 ONLY if (1) passes AND lower <= true_value <= upper, else 0.0
         └─ Diagnostic Metrics: logs successful_parses, failed_parses, and accuracy_on_successful_parses
```

### Source-Level Technical Details & Hidden Risk Register

Direct inspection of the official grading source code exposes four mechanisms and latent pitfalls absent from the paper prose yet critical for Judge engineering:

1. **Anti-Wide-Interval Self-Consistency Gate & Its Ultra-Strict Precision Side Effect (`eval_user_sentiment_analysis.py` & `eval_stock_price_predict.py`)**:
   - SA and SPP require models to emit two lines: `answer_boxed{y}` and `interval_boxed{[l, u]}`. To block models from gaming 100% coverage with absurdly wide ranges (e.g., `[0, 10000]`), the code first verifies that the interval strictly equals `[0.90y, 1.10y]` (SA) or `[0.99y, 1.01y]` (SPP) before checking whether the true value falls inside.
   - **Critical Pitfall**: Endpoint equality uses **`rel_tol=1e-9, abs_tol=1e-9`**! Consequently, if a stock price prediction is `102.35` and the model follows standard financial convention by rounding the interval to two decimal places—`[101.33, 103.37]` instead of `[101.3265, 103.3735]`—`_check_interval_is_0p99_1p01_of_answer` immediately returns `ok=False` and awards **0 points**, even when the point prediction nails the exact ground truth! By contrast, asking the model only for the point estimate `y` and having the grader compute `0.99y <= true_value <= 1.01y` eliminates this spurious rounding penalty altogether.
2. **`JsonPaser`'s "Shortest-First" Heuristic Is Highly Fragile Under Long CoT (`utils/JsonPaser.py`)**:
   - `extract_json_from_text` neither strips reasoning-model `<think>...</think>` blocks nor prioritizes the final output; instead, it sorts all regex- and stack-matched `{...}` candidates by **ascending string length** (`uniq.sort(key=len)`) and returns the **shortest valid JSON object**.
   - While mostly harmless in concise Zero-Shot outputs, under CoT any short JSON snippet, schema example, or empty dict `{}` mentioned mid-thought hijacks extraction ahead of the final answer! Meanwhile FMP and FRA explicitly strip `think>` and match from the end, leaving extraction robustness inconsistent across tasks.
3. **Asymmetric Partial-Credit Policies (AIT / FMP vs. FDD)**:
   - AIT rewards cautious precision with graded partial credit: any non-empty proper subset of ground-truth IDs receives `round(|pred|/|gt|, 2)`, whereas including even **one false positive** drops the score to zero—faithfully reflecting finance's precision-first principle ("better to miss a minor factor than fabricate a misleading catalyst").
   - Although FDD's code retains comments referencing similar partial credit, its active execution branch still enforces strict all-or-nothing exact matching (1.0/0.0); FMP awards proportional partial credit by number of matched descriptions.
4. **"First-Number Extraction" & Exact-String Abstention Fallback Shared by FQC and CI (`eval_financial_quantitative_computation.py`)**:
   - Configuration files confirm that Counterfactual Inference (`conterfactual_cn/en`) directly reuses `eval_financial_quantitative_computation.py`. Its `extract_numeric_value` extracts the first float from the `answer` field and grades `abs(pred - gt) < 1e-4`; when no number is found (such as standard abstention text on unanswerable items), it falls back to exact string equality `str(pred).strip() == str(gt).strip()`—meaning a single extra punctuation mark or minor paraphrase on a valid refusal triggers a false zero.

### Live Performance Metrics & Human Expert Yardstick

- **Institutional Financial Metrics for PAA**: Abandoning static accuracy, PAA grades live dynamic decisions via 5 institutional metrics—**Total Return (TR)**, **Profit Factor (PF)**, **Sharpe Ratio (SR)**, **Max Drawdown (MD)**, and **Ending Total Assets (TA)**—evaluated alongside 6 traditional quantitative baselines (`MA5-MA20`, `EW_week/month/quarter`, `M_Top5/Top10`) and `SPY` inside the same friction-aware matching engine. The engine explicitly models 20-day volatility $\text{vol}_{i,t,20}$, relative volume liquidity $\text{liqRatio}_{i,t}$, dynamic spread $\text{spread}_{i,t}=0.001+0.02\,\text{vol}_{i,t,20}$, dynamic slippage $\text{slippage}_{i,t}=0.0005+0.01\,\text{vol}_{i,t,20}+\frac{0.005}{\text{liqRatio}_{i,t}+0.1}$, probabilistic fill rate $\text{prob}_{\text{fill}}=0.3+0.6\min(1,\frac{\text{liqRatio}_{i,t}}{1+\text{vol}_{i,t,20}})$, and 2.5 bps per-side commission, eliminating frictionless backtest inflation.
- **Independent Blind Human Expert Ceiling**: Two financial experts **uninvolved in data construction** took the benchmark blind, charting per-task human ceilings (AIT 92.6%, FMP 98.0%, FDD 94.5%, FQC 100%, ELR 91.7%, CI 100%, SA 57.9%, FRA 96.0%, SPP 32.3%; overall **84.8%**) and cleanly separating "intrinsic task solvability / signal-to-noise ratio" from "current model capability."

## 3. Experimental Findings: Anomalous CoT Degradation & Offline–Online Decoupling

Evaluating 21 models (6 proprietary + 11 open general + 4 open financial, with local inference on 8 x H200) across Zero-Shot, CoT (Tables 2–3), and live PAA trading (Table 4) surfaces four striking evaluation phenomena:

| Representative Model | Category | Zero-Shot Avg | CoT Avg | CoT Delta | Hard-Task Bottlenecks (ZS: SA / FRA / SPP) | Live PAA (TR / MD / SR) |
| :--- | :---: | ---: | ---: | ---: | :---: | :---: |
| **Financial Experts** | Human | **84.8** | — | — | 57.9 / 96.0 / 32.3 | — |
| **GPT-5** | Proprietary | **61.5** | 54.6 | -6.9 | 18.8 / 54.1 / 32.1 | -13.80% / -16% / -0.45 |
| **Gemini-3** | Proprietary | **61.3** | 56.5 | -4.8 | 7.4 / 50.8 / 34.9 | -6.61% / -13% / -0.20 |
| **Doubao-Seed-1.6** | Proprietary | 59.4 | 56.9 | -2.5 | 22.7 / 46.3 / 31.1 | — |
| **Claude-Sonnet-4** | Proprietary | 39.5 | **13.7** | **-25.8** | 17.3 / 47.7 / 29.1 | -2.11% / -11% / -0.05 |
| **Grok-4** | Proprietary | 37.2 | 37.7 | +0.5 | 17.8 / 45.2 / 30.3 | -10.15% / -15% / -0.32 |
| **Qwen3-235B-Thinking** | Open General | **53.3** | 52.7 | -0.6 | 16.4 / 22.5 / 36.9 | — |
| **DeepSeek-R1 (671B)** | Open General | 41.5 | **50.4** | **+8.9** | 23.9 / 50.0 / 32.3 | **+47.34%** / **-53%** / **1.25** |
| **Qwen3-32B** | Open General | 41.3 | 36.4 | -4.9 | 13.4 / 40.5 / 5.1 | — |
| **Dianjin-R1 (32B)** | Financial SFT | 35.7 | 32.5 | -3.2 | 6.7 / 46.0 / 9.9 | — |
| **FinX1 (70B)** | Financial SFT | 27.9 | 24.8 | -3.1 | 5.3 / 34.7 / 3.6 | — |
| **Fin-R1 (7B)** | Financial SFT | 11.5 | 14.2 | +2.7 | 10.9 / 24.5 / 2.9 | — |
| `EW_quarter` / `M_Top5` | Quant Baseline | — | — | — | — | +32.98% (-9.2%) / +101.71% (-56.9%) |

*(Note: Table 2 records DeepSeek-R1 at 23.9% on SA and 32.3% on SPP; Section 5 prose mistakenly prints 32.3% for SA. In Table 4, SPY ends the window at \$10,632, or approximately +6.32%.)*

From an evaluation-science vantage point, three major laws emerge:

1. **The "Domain-Overfitting Developer" Effect**: All 4 financial domain-fine-tuned LLMs (`Dianjin-R1 32B` 35.7%, `FinX1 70B` 27.9%, `Fino1 14B` 21.8%, `Fin-R1 7B` 11.5%) lag significantly behind same-size general bases (`Qwen3-32B` 41.3%, `Qwen2.5-72B` 35.9%, `Qwen2.5-7B` 21.0%), demonstrating that real business distributions immediately expose brittle domain gains acquired by overfitting open static exam sets.
2. **Complete Decoupling of Offline Accuracy and Live Risk-Adjusted Returns**: Offline #1 `GPT-5` (61.5%) places dead last in live PAA (-13.80%); `DeepSeek-R1` scores only 41.5% zero-shot offline yet posts +47.34% live return—though reporting return alone would hide its catastrophic **-53%** maximum drawdown. Neither static accuracy nor raw return alone reflects real-world deployability.
3. **Dual Causes of CoT Degradation—Cognitive Drift Compounded by Rule-Parser Fragility**:
   - **Cognitive Side (Section 6 & Appendix D.2)**: Six experts audited 500 errors per model, categorizing 5 business failures (**FSD Financial Semantic Deviation**, **Long-Term Business Logic Discontinuity**, **MIAD Multivariate Integrated Analysis Deviation**, **HCD High-Precision Computational Distortion**, and **Financial Time-Series Logical Disorder**). Comparing Zero-Shot vs. CoT error radar plots (Figure 4), longer CoT chains shift dominant errors from MIAD/HCD toward **FSD and outright hallucination** (e.g., `Claude-Sonnet-4` fabricating nonexistent news IDs and stock metrics on AIT/FMP).
   - **Grader Side (Appendix D.1 + Official Code Audit)**: Appendix D.1 explicitly logs `Grok-4` getting every reasoning step and calculation right on CI yet receiving 0 for formatting noncompliance; meanwhile on SPP, CoT crashes `GPT-5` (32.1% -> 6.0%), `Gemini-3` (34.9% -> 0.9%), and `Qwen3-235B` (36.9% -> 4.2%) while `DeepSeek-R1` holds steady at 32.8%—paired with our code audit of the two-line trailing `interval_boxed` parser and `1e-9` float tolerance gate, this cliff-drop strongly flags potential **confounding between CoT formatting/rounding violations and genuine reasoning degradation**.

## 4. Methodological Boundaries & Unresolved Blind Spots

1. **Format Failures and Capability Failures Are Conflated in Main Tables**: Although `eval_user_sentiment_analysis.py` and `eval_stock_price_predict.py` internally compute `failed_parses` and `accuracy_on_successful_parses`, Tables 2 and 3 report only a single headline `acc`—obscuring how much of CoT's collapse stems from parse/rounding rejections versus genuine forecasting error.
2. **Undisclosed Expert Blind-Test Sample Size & Agreement**: The human baseline rests on just 2 experts without specifying whether they evaluated all 28,860 items or a sample, nor reporting inter-annotator agreement (IAA/Kappa)—leaving noise-ceiling variance unquantified on low-ceiling tasks like SA (57.9%) and SPP (32.3%).
3. **Opaque Offline Three-Stage QC & Ground-Truth Definition**: Financial privacy restricts disclosure of offline QC rubrics, filtering rates, and adjudication protocols, preventing external auditors from independently verifying the objectivity of SA sentiment targets or FQC unanswerable boundaries.
4. **Closed Single-Turn Scoring Misses Open Deliverables**: All 8 offline tasks compress evaluation into IDs, rankings, or scalar numbers, leaving reasoning faithfulness, regulatory disclaimers, and long-form financial research report quality unmeasured.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Diagnose Task Signal-to-Noise Ratio with Dual Baselines (Independent Human Experts + Non-LLM Domain Baselines)

- **Paper Anchor**: BizFinBench.v2 pairs offline tasks with 2 uninvolved financial experts taking the benchmark blind (84.8% overall, but huge per-task spread: FQC/CI 100%, FRA 96.0% vs. SA 57.9%, SPP 32.3%) and pairs online PAA with 6 traditional quant strategies and `SPY` (exposing that most commercial LLMs lose to basic moving-average crossovers and equal-weight rebalancing).
- **Actionable Practice**: When auditing any new benchmark's item quality, Judge teams must mandate **per-task independent human expert blind accuracy** as a release gate:
  - Tasks where experts hit $\ge 90\%$ while frontier models score $< 60\%$ (e.g., FRA 96.0% vs. 54.1%) represent gold-standard high-solvability, high-discrimination items;
  - Tasks where expert accuracy dips below 60% or converges toward model scores (e.g., SA 57.9%, SPP 32.3%) indicate **high subjectivity or irreducible environment noise**, warranting mandatory IAA disclosure, tolerance recalibration, or quarantine from core headline weighting;
  - For decision, optimization, and retrieval tasks, always include **strong non-LLM domain baselines** to prevent relative ranking illusions among uniformly weak LLMs.
- **Boundaries & Pitfalls**: Blind expert testing must be **physically isolated** from item authors (to prevent inflated author self-scores) and must report sample sizes and confidence intervals rather than bare point averages.

### 2. Enforce Format–Capability Disentanglement Audits & Anti-False-Zero Self-Checks on Deterministic Rule Graders

- **Paper Anchor**: BizFinBench.v2's "No Judge Model" stance achieves 100% reproducibility and speed, yet our code audit uncovers three classic rule-grader traps: (1) `JsonPaser` fails to strip `<think>` and returns the shortest JSON object, mis-parsing intermediate snippets in long CoT; (2) SA/SPP's anti-wide-interval check (`interval == [0.99y, 1.01y]`) sets an extreme `rel_tol=1e-9` float tolerance that falsely zeroes out standard two-decimal-rounded correct answers; and (3) FQC's unanswerable fallback uses exact string matching, rejecting valid refusal paraphrases.
- **Actionable Practice**: Enforce four engineering standards when building or auditing any deterministic rule-based verifier:
  1. **Strip CoT + Last-Match-First Extraction**: Uniformly remove `<think>...</think>` blocks and scan backward in a trailing window for the **final** structured output block; outlaw "shortest global match" and "first number match";
  2. **Never Force Models to Compute Redundant Grader-Derivable Formats**: For tolerance checks, ask only for the point estimate `y` and compute `|y - gt| <= tol * |gt|` inside the grader (if testing self-reported interval calibration itself, enforce separate width bounds and realistic rounding tolerances such as `1e-2` or significant-digit checks—never `1e-9`);
  3. **Mandatory Dual Reporting**: Every regex/JSON-based evaluation must co-report **`parse_fail_rate`** alongside **`acc_given_parsed`** to keep formatting/rounding rejections strictly separate from reasoning drops;
  4. **Adversarial Verifier Unit-Test Suite**: Run automated regression self-checks on every grader script covering four adversarial cases: nested JSON inside long `<think>` traces, standard decimal rounding, valid abstention paraphrases, and wide-interval reward-hacking outputs.
- **Boundaries & Pitfalls**: Pure rules are not universally optimal. Whenever legitimate semantic variants exist (refusal phrasing, entity aliases, composite attributions), exact string matching causes heavy false negatives; adopt a hybrid pipeline combining **rule-based structured extraction + a lightweight fixed open-weight LLM Judge fallback for semantic equivalence**.

### 3. Deploy Domain-SFT Probes to Audit Dataset Authenticity and Anti-Overfitting Strength

- **Paper Anchor**: On BizFinBench.v2, all 4 financial domain models strong on legacy static benchmarks (`Dianjin-R1`, `FinX1`, `Fino1`, `Fin-R1`) lose decisively to parameter-matched general models, corroborating that the new benchmark escapes the narrow distribution of public financial exam pools.
- **Actionable Practice**: Incorporate a **"Domain-SFT Probe Check"** into Judge KB's **Task Authenticity & Anti-Leakage** audits: if a small vertical model fine-tuned exclusively on legacy public static items effortlessly beats strong frontier general models on a supposedly "real-world production" benchmark, treat that as a red flag for **template overfitting, exam-style distortion, or training leakage**; conversely, strong general/long-context models outperforming narrow SFT checkpoints corroborates production-distribution authenticity.
- **Boundaries & Pitfalls**: This probe targets "pseudo-real, secretly exam-like" benchmarks; if a task genuinely demands proprietary private knowledge (e.g., internal firm compliance codes), domain-model superiority is expected—always interpret the probe jointly with whether evidence is self-contained in the prompt.

### 4. Align Asymmetric Partial Credit & Multi-Dimensional Risk Vectors with Domain Risk Preferences

- **Paper Anchor**: BizFinBench.v2 moves beyond blunt 0/1 accuracy on two fronts: (1) AIT awards recall-scaled partial credit under a zero-false-positive constraint (any false positive zeroes the item), mirroring finance's "miss rather than fabricate" mandate; (2) PAA replaces scalar accuracy with a five-dimensional performance vector `(TR, PF, SR, MD, TA)`, revealing `DeepSeek-R1`'s fatal risk breakdown (-53% drawdown) behind its #1 return (+47.34%).
- **Actionable Practice**: When designing rubrics and composite metrics for high-stakes domains (finance, healthcare, security, SRE):
  - For evidence-tracing and anomaly-localization sets, pair **hard precision thresholds with recall-based partial credit** (or weighted F-beta) and apply explicit penalties for fabricated citations;
  - For multi-step decision tasks, forbid flattening risk into a single cumulative reward; co-report **return/completion metrics alongside tail-risk metrics (Max Drawdown, Safety Violation Rate, Worst-Case Latency)** and consider hard deployment veto thresholds (e.g., disqualifying any strategy breaching a drawdown cap).
- **Boundaries & Pitfalls**: Lock all asymmetric weights and veto thresholds in the pre-registered evaluation protocol to prevent post-hoc cherry-picking of metrics to favor particular models.

### 5. Operationalize Expert Error Taxonomies to Track Reasoning-Mode Failure Drift

- **Paper Anchor**: By manually auditing 500 errors per model, 6 experts uncovered **Zero-Shot -> CoT error drift** (primary failures shifting from MIAD/HCD toward FSD and hallucination, with sharply divergent model sensitivity: `DeepSeek-R1` +8.9% vs. `Claude-Sonnet-4` -25.8%).
- **Actionable Practice**: Rather than emitting opaque `0/1` scores alone, equip Judge pipelines with a **structured error taxonomy** (evidence miss/fabrication, format violation, metric-definition error, causal/temporal inversion, unanswerable over-refusal vs. hallucinated calculation) and output **error-transition matrices** whenever comparing prompting regimes, CoT modes, or agent harnesses. This delivers actionable diagnostics to model teams and immediately catches harness/parser bugs masquerading as CoT regressions.
- **Boundaries & Pitfalls**: Always draw stratified random samples for error tagging and retain raw trace provenance; whenever multiple models suffer an abrupt cliff-drop on a single subtask under CoT (like SPP here), **audit the harness and parser extraction code first before concluding model capability degradation**.

## References & Provenance

- **Source Collection Table**: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 1)
- **Paper (Accepted at ICML 2026 / arXiv v2)**: <https://arxiv.org/abs/2601.06401> (full review of `https://arxiv.org/html/2601.06401`, Tables 1–6, Appendices A–E, and Figures 1–24 case studies)
- **Official Code & Rule-Based Grading Scripts**: <https://github.com/HiThink-Research/BizFinBench.v2> (source audit of `config/offical/BizFinBench_v2_{cn,en}.yaml`, `utils/JsonPaser.py`, and all 8 `eval_*.py` scripts under `benchmark_code/BizFinBench.v2/`)
- **Project Page**: <https://hithink-research.github.io/BizFinBench.v2/>
- **Hugging Face Dataset**: <https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2> (CC BY-NC 4.0, research use only)
- **Verification Notes**: All source-level findings (`JsonPaser` ascending-length first match, SA/SPP `rel_tol=1e-9` interval consistency gate, AIT zero-FP proper-subset partial credit, shared FQC/CI script) were verified directly against the official GitHub `main` branch; main experimental figures strictly align with arXiv v2 Tables 2–4.
