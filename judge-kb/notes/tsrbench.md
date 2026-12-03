---
title: 'TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models'
short_name: TSRBench
year: 2026
authors: UMD / UIUC / UCSD / MBZUAI — Fangxu Yu, Xingang Guo, Lingzhi Yuan, Haoqiang Kang, Hongyu Zhao, Lianhui Qin, Furong Huang, Bin Hu, Tianyi Zhou
tags:
- Task Authenticity & Anti-Leakage
- Deterministic Verification
- Performance & Anti-Saturation Metrics
category: 04-data-analysis-benchmark
one_liner: Audits TSRBench's 4,125-item dual verification, 5-gram anti-leakage checks, scaling diagnostics, and five high-risk scoring-pipeline vulnerabilities.
links:
  paper: https://arxiv.org/abs/2601.18744
  site: https://tsrbench.github.io/
  dataset: https://huggingface.co/datasets/umd-zhou-lab/TSRBench
  code: https://github.com/tianyi-lab/TSRBench
---

# TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models

**English** | [中文](./tsrbench.zh.md)

> **Executive Summary**: Jointly released by UMD, UIUC, UCSD, and MBZUAI (arXiv:2601.18744, ICML 2026), TSRBench is a multi-task, multimodal time-series reasoning benchmark for generalist models covering **4 capability dimensions (Perception / Reasoning / Prediction / Decision-Making), 15 fine-grained tasks, and 4,125 multiple-choice questions**, systematically evaluating 36 closed- and open-source LLMs, VLMs, and TSLLMs. Examined from a **Judge, verifier, and evaluation-methodology perspective**, TSRBench contributes four highly transferable evaluation instruments: (1) construction-time deterministic verification via **Code Verifier + Fact Verifier** alongside MCQ format-fidelity validation (reproducing MCQ scaling correlations under open-ended nMAE); (2) **entity anonymization + 5-gram contamination auditing** (GPT-5 at just 0.4%); (3) a **multi-dimensional diagnostic suite** (modality intersection/union complementarity, cross-dimension Spearman correlations, cross-model mean–variance quadrants, and 150-case four-way manual error attribution); and (4) **controlled ablations over visual resolution and statistical tool augmentation**. Simultaneously, a first-hand line-by-line source audit of `evaluation/evaluate.py` and the inference scripts uncovers 5 high-risk evaluation hazards: unguarded `eval()` causing **unparseable samples to be silently dropped from the denominator**, hardcoded category typos (`Anolmaly Detection`), **mismatched downsampling strides** between text and multimodal pipelines, and distorted micro-averages mixing 2-option and 5-option tasks.

---

## 1. Evaluated Models & Overview of the Unified TSRBench Testing Protocol

TSRBench establishes a unified testing harness across four architecturally distinct model families: closed-source generalist/reasoning models (DeepSeek-V3.2, Gemini-2.5-Flash, Claude-4.5-Haiku, o4-mini, GPT-5-mini, GPT-5; 6 models), open-source LLMs (Qwen2.5/3, Gemma3, InternLM3, GPT-OSS, TimeOmni-1; 13 models), open-source VLMs (Qwen2.5-VL/3-VL, InternVL3.5, Llama-4-Scout, Phi4-Multimodal, MiniCPM-V-4.5, MiMo-VL; 13 models), and specialized time-series language models TSLLMs (ChatTS-14B, TS-Reasoner-7B, two OpenTSLM-3B variants; 4 models).

To ensure cross-model and cross-modality comparability, TSRBench consolidates all 15 tasks into **deterministic multiple-choice question (MCQ) accuracy evaluation**:

```text
[Raw Time Series X = {x_1..x_m} + Contextual Question Q + Candidate Choices C]
         │
         ├─► Text (T) Adapter: comma-separated 2-decimal float strings inside <ts><ts/> placeholders
         ├─► Vision (V) Adapter: matplotlib 100 PPI JPEG (stacked multivariate subplots + shared x-axis + grid + titles)
         ├─► Multimodal (T+V) Adapter: single prompt combining both text series and 100 PPI line plots
         └─► Embedded Adapter: mapped to time-series token embeddings via each TSLLM's native projector
                │
                ▼
[Structured Output Constraint] OpenAI response_format json_schema -> {"reasoning": str, "answer": str}
                │
                ▼
[Deterministic Scorer] evaluation/evaluate.py -> evaluate_MCQ(label, response)
                └─ strip punctuation/spaces -> compare lowercased first char to ground-truth label -> 15-task & Overall Acc
```

**Two critical evaluation-protocol validity checks**:

1. **Does MCQ faithfully proxy open-ended numerical forecasting (Appendix F.3, Table 8)?** Formulating Time Series Forecasting (TSF) as 4-way MCQ often raises concerns about oversimplification or format distortion. The authors re-evaluated all LLMs and VLMs under an open-ended numerical forecasting setup scored by normalized Mean Absolute Error (nMAE) and compared parameter-scale Spearman rank correlations $\rho$: capability rankings and scaling breakdown align closely across both formats, providing rigorous statistical backing for using algorithmically perturbed MCQs as a proxy for complex numerical extrapolation.
2. **Data decontamination & authenticity audit (Appendix D.3–D.4, Table 7)**: During construction, real news and sports corpora undergo mandatory **entity anonymization** (e.g., `Lakers → Team A`, `James Harden → Player 1`), with Code/Fact Verifiers validating ground truth and algorithmic perturbations crafting guaranteed-false distractors (e.g., inverted ground-truth trajectories). Following Xu et al. (2024), the authors concatenate stems, text sequences, and answers and sample $K=20$ random spans to test 5-gram completion hit rates, finding negligible leakage:

| Validity Check: TSF Scale Rank Corr. $\rho$ (Table 8) | MCQ Format | Open-Ended (nMAE) | Anti-Leakage Audit: 5-gram Hit Rate (Table 7) | Hit Rate (%) |
| :--- | :---: | :---: | :--- | :---: |
| **LLMs (13 models)** | $-0.55$ | $-0.61$ | **o4-mini** ($K=20$ positions) | **0.3%** |
| **VLMs (13 models)** | $-0.03$ | $-0.05$ | **GPT-5-mini** ($K=20$ positions) | **0.1%** |
| *Conclusion* | *Closely aligned* | *Not a format artifact* | **GPT-5** ($K=20$ positions) | **0.4%** |

---

## 2. Core Evaluation Results & Four High-Value Diagnostic Frameworks

On the main leaderboard (Table 2), frontier models exhibit a stark "capable perception, steep higher-order cliff" profile: top closed model **GPT-5 (T+V)** achieves **55.6%** overall (reaching 84.9% on PR and 93.3% on AR, yet only 37.8% on TSF, 31.9% on QualDM, and 34.3% on QuantDM); higher test-time compute budgets deliver clear gains (`GPT-5-mini-high` 54.1%, +7.2% over base; `o4-mini-high` 52.5%, +4.3% over base); the strongest open models are **Qwen3-VL-32B (44.9%)** and **Qwen2.5-72B (42.4%)**, still >10 percentage points behind GPT-5; and the 4 specialized TSLLMs top out at **36.4%** (TS-Reasoner-7B), showing that small-scale domain fine-tuning has yet to overcome general reasoning bottlenecks.

| Representative Model (Modality & Reasoning Budget) | PR | AD | ER | CD | AR | NR | DR | TSF | EP | QualDM | QuantDM | **Overall** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GPT-5 (T) | 75.7 | 61.2 | 42.3 | 55.3 | 85.3 | **72.2** | **50.0** | 37.8 | **79.7** | 31.9 | 32.0 | **55.5** |
| GPT-5 (V) | 83.6 | **69.8** | 34.6 | 37.0 | 81.3 | 64.0 | 48.0 | **38.8** | 71.9 | 26.9 | 30.0 | **52.4** |
| **GPT-5 (T+V)** | **84.9** | 61.2 | 38.9 | 50.3 | **93.3** | 72.0 | 44.0 | 37.8 | 78.1 | 31.9 | 34.3 | **55.6** |
| GPT-5-mini (T+V) / **-high** | 78.4 / 80.3 | 63.6 / 63.6 | 38.9 / **47.4** | 36.3 / **69.0** | 76.0 / 82.0 | 66.2 / 71.8 | 30.0 / 42.0 | 24.4 / 32.5 | 65.6 / 68.9 | 34.3 / 32.8 | 29.7 / 24.3 | 46.9 / **54.1** |
| o4-mini (T+V) / **-high** | 79.0 / 82.5 | 65.1 / 64.3 | 37.4 / 44.0 | 38.0 / 66.3 | 64.0 / 76.7 | 66.8 / 70.8 | 24.8 / 30.8 | 29.3 / 33.6 | 74.4 / 71.9 | 29.9 / 25.4 | 36.0 / 24.3 | 48.2 / **52.5** |
| Gemini-2.5-Flash (T+V) | 75.2 | 69.0 | 36.0 | 31.0 | 86.7 | 39.8 | 36.8 | 26.7 | 66.7 | 34.3 | **49.7** | **46.5** |
| Claude-4.5-Haiku (T+V) | 57.1 | 48.8 | 24.0 | 19.7 | 78.0 | 50.0 | 45.2 | 22.2 | 48.3 | 18.1 | 28.0 | **37.1** |
| Qwen3-VL-32B (best open) | 73.9 | 59.7 | 31.7 | 44.7 | 69.3 | 56.6 | 41.7 | 37.4 | 24.4 | 33.7 | 35.7 | **44.9** |
| Qwen2.5-72B (best open LLM) | 55.3 | 47.3 | 20.9 | 58.0 | 62.0 | 38.2 | 36.8 | 30.7 | 70.3 | 34.0 | 30.3 | **42.4** |
| TS-Reasoner-7B (best TSLLM) | 53.1 | 48.1 | 28.9 | 24.3 | 57.3 | 37.2 | 23.6 | 31.7 | 55.0 | 32.8 | 21.7 | **36.4** |

Even more valuable for Judge methodology than leaderboard rankings are the paper's **four quantitative diagnostic frameworks**:

### 2.1 Dimension- and Task-Level Scaling Correlations (Table 3 & Table 10)

| Model Family | Overall ($\rho$) | Perception ($\rho$) | Reasoning ($\rho$) | Prediction ($\rho$) | Decision-Making ($\rho$) | TSF Subtask ($\rho$) | EP Subtask ($\rho$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LLMs (13 models)** | **0.9248 (*)** | **0.8929 (*)** | **0.9795 (*)** | $-0.2415$ | **0.7380 (*)** | $-0.5525$ | $-0.0046$ |
| **VLMs (13 models)** | **0.6436 (*)** | **0.8301 (*)** | **0.6389 (*)** | $-0.2612$ | $0.5596$ | $0.0280$ | $-0.3684$ |

> *Note: `(*)` denotes statistical significance at $p \le 0.05$. Cross-dimension correlations (Figure 4) further confirm that Perception, Reasoning, and Decision-Making correlate strongly and positively with one another, while Prediction is nearly decoupled from all three.*

### 2.2 Modality Complementarity (Intersection vs. Union) & Fusion-Failure Detection (Figure 5)
Looking at headline totals alone invites the false conclusion that "Text and Vision perform about the same" (GPT-5 Text 55.5% vs. Vision 52.4%). By computing **unimodal correct-answer Intersection vs. Union**, the authors reveal a strikingly low intersection alongside a much higher union, proving that Vision (excelling at global morphological perception) and Text (excelling at precise local numerical reasoning) solve highly complementary subsets. Computing the **agreement rate between joint T+V outputs and each unimodal answer** (Figure 5 right) then shows that T+V merely echoes one single modality's existing answer rather than capturing the union ceiling. This "unimodal intersection/union + multimodal gain attribution" protocol transfers directly as a standard diagnostic for multimodal Judges.

### 2.3 Cross-Model Mean–Variance Quadrants & 150-Case Manual Error Attribution (Figure 6 & Figure 9)
- **Variance stratification**: Aggregating task means and variances across all 36 models cleanly separates "high-variance distillable tasks" (AR, EP) from "low-mean, low-variance industry-wide blind spots" (QuantDM, TSF).
- **Four-category manual failure attribution (§4.5)**: Stratified random sampling of **150 error cases** (10 per task) from GPT-5 (T+V), Gemini-2.5-Flash (T+V), and Claude-4.5-Haiku (T+V) classifies failures into **Reasoning, Perception, Question Understanding, and Domain Knowledge**. Quantitative breakdowns show that **reasoning and temporal perception errors overwhelmingly dominate**, whereas stem-comprehension or niche domain-knowledge failures are negligible—ruling out stem ambiguity or obscure trivia as confounders of construct validity.

### 2.4 External Tool Augmentation & Visual Resolution Sensitivity Ablations (Table 4 & Figure 8)
- **Static statistical tool injection (Appendix E & Table 4)**: Pre-computing descriptive stats, OLS trend, dynamic peaks/troughs ($P=0.5\sigma_X$), change points ($|\Delta x_t|>2\,\text{std}(\Delta X)$), and multivariate cross-correlation / Welch's $t$-tests and appending them to prompts produces the following per-task shifts (in percentage points $\Delta$):

| Model (T+V + Stats Toolkit $\Delta$) | PR | NU | AD | CD | AR | TR | NR | DR | IR | TSF | EP | QualDM | QuantDM | **Overall $\Delta$** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| o4-mini (T+V) | $-1.6$ | $0.0$ | $+1.6$ | $+1.3$ | **$+5.3$** | $+4.4$ | $-1.8$ | $+0.8$ | $-3.0$ | $+4.6$ | $-3.3$ | $+4.7$ | **$+5.3$** | **$+1.2$** |
| GPT-5-mini (T+V) | $-0.5$ | $+1.2$ | $+2.3$ | $-2.6$ | $-4.0$ | $+1.3$ | $+1.3$ | $-1.6$ | $-3.0$ | $+2.1$ | $-1.2$ | $+1.5$ | **$+5.0$** | **$+0.5$** |
| GPT-5 (T+V) | $-2.2$ | $-3.4$ | $+3.1$ | $-3.3$ | $-2.6$ | $+1.2$ | $+2.5$ | **$+14.0$** | $+4.0$ | $+1.4$ | $-0.9$ | $-3.2$ | $-1.3$ | **$+0.6$** |

  Non-selective static feature injection yields negligible net gains while inducing sharp positive/negative swings across tasks (GPT-5 jumps +14.0% on DR while dropping >3% on NU/CD/QualDM), showing that redundant tool outputs actively disrupt attention allocation.
- **Inverted-U visual resolution sensitivity**: Sweeping 10 / 50 / 100 / 200 / 400 PPI shows **100 PPI is optimal**; lower resolutions erase fine fluctuations, higher ones inject excessive visual tokens that distract global judgment, and T+V text sequences markedly cushion the accuracy drop at low resolutions (10–50 PPI).
- **Full 4,125-item HF option-baseline & filename-mapping audit**: Inspecting all 12 Hugging Face JSONL files pinpoints random-guessing baseline disparities and exact filename mismatches against `evaluate.py`:

| Dimension | Actual HF File (Expected Name in `evaluate.py`) | Items | Choices $K$ | Chance Baseline $1/K$ | Key Accounting / Audit Note |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Perception | `perception.jsonl` (4 subtasks merged) | 700 | 4 | 25.0% | `AD` hardcoded typo: `Anolmaly Detection` |
| Reasoning | `etiological_reasoning.jsonl` | 350 | 5 (200) / 6 (150) | 20.0% / 16.7% | Much harder than 4-choice; lowest random baseline |
| Reasoning | `causal` / `abductive` / `temporal` / `deductive` / `inductive` | 960 | 4 | 25.0% | Standard 4-choice (`abductive` nested under `multiple_choice_question`) |
| Reasoning | `numerical_reasoning.jsonl` (expected `math_reasoning`) | 400 | 2 (7) / 3 (19) / 4 (374) | 25.0%–50.0% | Filename mismatch with script; mixes 2/3-choice items |
| Prediction | `time_series_forecasting.jsonl` | 720 | 4 | 25.0% | Largest single subtask (17.5% of entire benchmark) |
| Prediction | `event_prediction.jsonl` (expected `event_forecast`) | 360 | **2** | **50.0%** | **100% binary choice; random guessing scores 50%** |
| Decision | `qualitative_decision.jsonl` (expected `pattern_decision`) | 335 | 4 | 25.0% | Filename mismatch with script |
| Decision | `quantitative_decision.jsonl` | 300 | **5** | **20.0%** | 5-choice strategy backtest; all models near chance |

---

## 3. Source-Level Deep Audit of Open-Source Scoring & Inference Pipelines (5 High-Risk Vulnerabilities)

A line-by-line audit of `tianyi-lab/TSRBench`'s core scoring script `evaluation/evaluate.py`, inference scripts (`text_inference.py`, `text_inference_opensource.py`, `evaluate_gpt_multimodal.py`), and all 12 Hugging Face JSONL files reveals 5 engineering flaws with material consequences for reproducibility and grading fairness:

| Vulnerability ID | Source / Data Location | Observed Code or Data Behavior | Concrete Impact on Scoring Fairness & Comparability |
| :--- | :--- | :--- | :--- |
| **Bug 1 (Critical)** | `evaluation/evaluate.py:27–35, 112–113, 152–154` | `evaluate_MCQ` parses JSON via `eval()`, returning `None` on parse failure or missing `"answer"` key; the main loop executes `continue` on `None`, **excluding the item from `total_count`** | **Fatal denominator-shrinkage vulnerability (Selection Bias)**: If a weak or erratic model outputs malformed JSON on hard items, those failures are silently dropped from the denominator instead of scored as 0, artificially inflating accuracy; running `eval()` on untrusted model outputs also introduces arbitrary code-execution security risks. |
| **Bug 2 (Critical)** | `text_inference.py:67–70, 104` vs. `evaluate_gpt_multimodal.py:162–166` | Closed-source text script downsamples float series by `[::4]` (non-float by `[::6]`) and passes `extra_body={"chat_template_kwargs": {"thinking": False}}`; multimodal script feeds full un-downsampled series; `text_inference_opensource.py:66` even contains a missing `]` syntax error | **Asymmetric cross-modal information**: Reproducers comparing T vs. T+V out of the box silently discard 75%–83% of timesteps in text-only runs, skewing modality comparisons; the syntax error in the open-source text script indicates manual drift between released code and paper runs. |
| **Bug 3 (Medium)** | `evaluation/evaluate.py:38–42` | Strips only `, $ * ( )` and spaces, then compares `answer_idx[0].lower()` to the ground-truth letter | **First-character mismatch penalty**: If a model outputs `"Option B"`, `"The answer is C"`, or the option text itself instead of a bare letter, grabbing `'o'`/`'t'` marks a correct answer wrong (while `json_schema` mitigates this for closed APIs, open models without grammar decoding suffer format penalties). |
| **Bug 4 (Medium)** | `evaluation/evaluate.py:120, 206` & HF `perception.jsonl` | Hardcodes misspelled category `cat == "Anolmaly Detection"`, and expects filenames `math_reasoning` / `event_forecast` / `pattern_decision` that diverge from HF filenames `numerical_reasoning` / `event_prediction` / `qualitative_decision` | Wiring the evaluation script directly to HF files causes silent `None` returns (skipping entire subtasks), easily yielding partial-task aggregate totals in automated pipelines without raising an error. |
| **Bug 5 (Metric Accounting)** | Choice-count audit across all 12 HF JSONL files | All 360 `event_prediction` items are **2-choice** (50% chance), 300 `quantitative_decision` items are **5-choice** (20% chance), `etiological_reasoning` is **5–6 choice**, and `numerical_reasoning` mixes 2/3/4 choices | **Micro-average distortion from unequal chance baselines**: Weak models leverage binary EP items to boost overall micro-average (e.g., Qwen3-1.7B hits 67.8% on EP, surpassing 32B-class models on several subtasks), yet the main table reports neither chance-corrected net gain (Adjusted Accuracy) nor equal-weighted macro averages. |

---

## Takeaways for Evaluation & Auditing (Judge)

### 4.1 Ban "Silent Skipping of Unparseable Samples"—Enforce an Invariant-Denominator & Safe-Parsing Contract
- **Paper / First-Hand Anchor**: Our source audit uncovered that `evaluation/evaluate.py:112–113` executes `continue` whenever `evaluate_MCQ` returns `None`, computing accuracy over `len(accuracy)` rather than `len(dataset)` while parsing responses with unsafe `eval()`.
- **Actionable Implementation**: Institutionalize an **"Invariant Denominator Assertion"** across all Judge pipelines: (1) lock `N_expected = len(dataset)` before scoring begins, scoring missing replies, API timeouts, or malformed formats explicitly as `0.0` while logging `parse_error_rate` and `missing_rate` separately; (2) ban `eval()` completely in favor of `json.loads()` plus controlled regex fallbacks (supporting `Option A` and `\boxed{A}`); (3) require every aggregate scorecard to report **Coverage = parsed items / total benchmark items**, closing the "filter failures to inflate accuracy" loophole.
- **Scope Boundary & Pitfalls**: Genuine inference-infrastructure outages (e.g., transient API 503s) must be retried to 100% completion inside the inference runner before entering the grader—never masked inside the scorer by shrinking the denominator.

### 4.2 Gate Every Proxy Format (MCQ / Rubric) Behind a Mandatory "Surrogate Validity Audit"
- **Paper / First-Hand Anchor**: Rather than merely asserting in prose that MCQ forecasting is reasonable, TSRBench Appendix F.3 tests open-ended numerical forecasting (nMAE) across all 26 LLMs/VLMs and verifies Spearman $\rho$ alignment ($-0.55$ vs. $-0.61$; $-0.03$ vs. $-0.05$) between proxy and continuous performance.
- **Actionable Implementation**: Whenever we compress open-ended analysis, forecasting, or code deliverables into MCQs or lightweight proxies to cut cost or reduce LLM-Judge variance, enforce a **Surrogate Validity Audit** on a 10%–20% stratified subset: compute Spearman $\rho$ and Kendall's $\tau$ between the proxy score and the true end-to-end metric (nMAE, execution pass rate, or blind expert grading), requiring a threshold (e.g., $\rho \ge 0.85$) before locking the official protocol.
- **Scope Boundary & Pitfalls**: High rank correlation validates **relative ordering** only, not absolute difficulty equivalence—elimination strategies on MCQs still inflate absolute accuracy, so reports must explicitly state the task format and never equate MCQ forecasting accuracy with production numerical accuracy.

### 4.3 Pair Multimodal and Multi-Choice Benchmarks with "Modality Attribution Slices" & "Chance-Corrected Metrics"
- **Paper / First-Hand Anchor**: TSRBench's T vs. V intersection/union and T+V overlap analysis (Figure 5) punctures the illusion that "highest T+V headline score = cross-modal fusion," while the HF audit reveals how mixing 2-choice and 5–6-choice tasks dilutes hard-task weights in micro-averages.
- **Actionable Implementation**: Add two standard derived metrics to our Judge report templates: (1) for multimodal suites, mandate **unimodal intersection, unimodal oracle union, and net cross-modal fusion gain** $\text{FusionGain} = \text{Acc}(T+V) - \max(\text{Acc}(T), \text{Acc}(V))$ to measure genuine signal integration quantitatively; (2) for heterogeneous-choice MCQ benchmarks, pair raw accuracy with **Chance-Corrected Accuracy**:
  $$\text{Acc}_{\text{adj}} = \frac{\text{Acc} - \frac{1}{K}}{1 - \frac{1}{K}}$$
  alongside dimension-equalized Macro-Avg so binary subtasks cannot dominate leaderboard totals.
- **Scope Boundary & Pitfalls**: When weak models score below the random floor $1/K$, $\text{Acc}_{\text{adj}}$ becomes negative; clearly document its interpretation (systematic misguidance or format-parsing collapse) in charts and leaderboard legends.

### 4.4 Build a Dual-Insurance Anti-Drift System Combining "Decontamination Audits" and "Preprocessing Hash Locking"
- **Paper / First-Hand Anchor**: TSRBench runs $K=20$ position 5-gram leakage probes (Table 7) and 5-tier visual PPI ablations (Figure 8), yet its open-source scripts accidentally introduced unaligned `[::4]` downsampling and mismatched filenames across modalities.
- **Actionable Implementation**: Run two automated health checks before certifying external benchmarks or shipping internal releases: (1) **Authenticity & Leakage Audit**—periodically re-run n-gram completion hit rates and a series-stripped "Blind Baseline" on new models to catch memorized or language-prior shortcuts; (2) **Preprocessing Hash Lock**—encapsulate float formatting precision, sequence slicing (banning implicit downsampling), and image DPI/dimensions/fonts into a single version-hashed deterministic module so T, V, and T+V tracks ingest strictly equivalent underlying information.
- **Scope Boundary & Pitfalls**: 5-gram completion checks have limited sensitivity to paraphrased or numerically perturbed "semantic contamination," so combine them with entity anonymization, dynamic parameter resampling, and Blind Baseline monitoring.

### 4.5 Turn Leaderboard Numbers into Actionable Diagnostics via "Cross-Model Variance + Stratified Manual Attribution"
- **Paper / First-Hand Anchor**: TSRBench combines cross-36-model variance analysis (distillation opportunities vs. pretraining bottlenecks) with 150 stratified manual error reviews (10/task across Reasoning, Perception, Question Understanding, and Domain Knowledge) to prove that low scores reflect genuine reasoning/perception failures rather than stem ambiguity.
- **Actionable Implementation**: Rather than outputting a bare accuracy table when certifying a benchmark or new model checkpoint, configure our Judge harness to generate a **"Subtask Mean–Variance Map + Scaling Correlation $\rho$ + 100–150 Stratified Error Attribution Table."** If manual review finds `Question Understanding` or ground-truth dispute rates exceeding 5%, halt model conclusions and trigger benchmark repair first.
- **Scope Boundary & Pitfalls**: Scaling correlation $\rho$ is statistically noisy when estimated on only 3–4 same-sized models; evaluate at least 8–10 open models from the same family spanning multiple orders of magnitude (1B–200B+) before reporting scaling slopes.

---

## References & Provenance

- Source collection entry: [04-data-analysis-benchmark.md](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 4)
- Full paper (first-hand reading of arXiv HTML including main text and Appendices A–G): <https://arxiv.org/abs/2601.18744>
- Project website (first-hand verification): <https://tsrbench.github.io/>
- Open-source repository (line-by-line first-hand source audit of `evaluation/evaluate.py`, `inference/text_gpt/text_inference.py`, `inference/text_opensource/text_inference_opensource.py`, and `inference/multimodal_gpt/evaluate_gpt_multimodal.py`): <https://github.com/tianyi-lab/TSRBench>
- Public dataset (first-hand audit of structure, item counts, choice counts, and field completeness across all 12 Hugging Face JSONL files): <https://huggingface.co/datasets/umd-zhou-lab/TSRBench>
