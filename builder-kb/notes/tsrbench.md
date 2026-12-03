---
title: 'TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models'
short_name: TSRBench
year: 2026
authors: UMD / UIUC / UCSD / MBZUAI — Fangxu Yu, Xingang Guo, Lingzhi Yuan, Haoqiang Kang, Hongyu Zhao, Lianhui Qin, Furong Huang, Bin Hu, Tianyi Zhou
tags:
- Task Design
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 04-data-analysis-benchmark
one_liner: A multimodal time-series reasoning benchmark of 4,125 items across 4 dimensions, 15 tasks, and 14 domains exposing forecasting scaling breakdown.
links:
  paper: https://arxiv.org/abs/2601.18744
  site: https://tsrbench.github.io/
  dataset: https://huggingface.co/datasets/umd-zhou-lab/TSRBench
  code: https://github.com/tianyi-lab/TSRBench
---

# TSRBench: A Comprehensive Multi-task Multi-modal Time Series Reasoning Benchmark for Generalist Models

**English** | [中文](./tsrbench.zh.md)

> **Executive Summary**: Jointly published by UMD, UIUC, UCSD, and MBZUAI (arXiv:2601.18744, accepted at ICML 2026), TSRBench is a large-scale multi-task, multimodal time-series reasoning benchmark. Addressing the dual gap where existing generalist benchmarks overlook temporal dynamics while traditional time-series benchmarks isolate numerical vectors (or remain confined to shallow pattern recognition), TSRBench compiles **4,125 questions** (15,250 sequence channels reported in the paper across 14 domains, of which **58.1%** are multivariate multi-channel instances). It organizes tasks along a cognitive progression into **4 capability dimensions—Perception, Reasoning, Prediction, and Decision-Making—spanning 15 fine-grained tasks**, and natively supports **4 input modalities: Text (T), Vision line plots (V), Text+Vision (T+V), and Time-Series Embeddings (Embedded)**. Data construction adopts a dual-stream strategy combining "strict temporal alignment + entity anonymization over real public corpora" with "exact Python simulation synthesis for physics and quantitative backtesting," backed by dual code/fact verification and algorithmic distractor generation to guarantee unambiguous verifiable ground truth. Systematic evaluation of 36 frontier generalist models (6 closed-source + 13 open-source LLMs + 13 open-source VLMs + 4 specialized TSLLMs) reveals that the strongest model, **GPT-5 (T+V)**, reaches only **55.6%** overall accuracy (best open-source model Qwen3-VL-32B: **44.9%**); scaling laws hold strongly for Perception and Reasoning yet **completely break down on time-series Prediction**; and although Text and Vision modalities are highly complementary, current multimodal models achieve virtually zero cross-modal synergy under joint T+V inputs.

---

## 1. Research Motivation: The "Temporal Blind Spot" of Generalist Benchmarks & Fragmentation of Time-Series Suites

Real-world high-stakes analytical decision-making—from quantitative financial trading and clinical ECG diagnosis to seismic wave localization and power-grid or traffic dispatch—depends critically on joint reasoning over continuous time series and discrete contextual events. Yet the paper identifies three structural fractures in the existing evaluation ecosystem:

1. **Generalist LLM benchmarks neglect temporal dynamics**: Comprehensive suites such as MMMU and GPQA focus on static text, static charts, or discrete knowledge reasoning, rarely testing models systematically on continuous multivariate temporal evolution.
2. **Traditional time-series benchmarks strip away semantic and causal context**: Classical forecasting, classification, and anomaly-detection benchmarks treat series as isolated numerical arrays optimized for statistical curve fitting (e.g., minimizing MSE/MAE), failing to assess higher-order reasoning coupled with news events, physical laws, or operational rules.
3. **Recent context-aware time-series benchmarks have fragmented coverage**: TimeMMD and CiK target only forecasting (1 task); TimeSeriesExam centers on univariate synthetic perception (5 tasks, 0.7K items); MTBench covers only 2 domains (finance and weather); TimeMQA reaches 200K questions but remains restricted to shallow univariate analysis; and TSR-SUITE covers only univariate series in text-only modality.

| Representative Time-Series Benchmark | Domains | Tasks | Size | Multivariate | Perception (Perc.) | Reasoning (Reas.) | Prediction (Pred.) | Decision (Dec.) | Modalities |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| TimeMMD (2024) | 9 | 1 | 16K | ✓ | ✗ | ✗ | ✓ | ✗ | T |
| CiK (2024) | 8 | 1 | 0.3K | ✗ | ✗ | ✗ | ✓ | ✗ | T |
| TimeSeriesExam (2024) | 1 | 5 | 0.7K | ✗ | ✓ | ✗ | ✗ | ✗ | T, V |
| MTBench (2025) | 2 | 4 | 2.4K | ✗ | ✗ | ✓ | ✗ | ✗ | T |
| EngineMT-QA (2025) | 1 | 4 | 11K | ✓ | ✓ | ✓ | ✗ | ✓ | V |
| SciTS (2025) | 12 | 7 | 51K | ✓ | ✓ | ✗ | ✓ | ✗ | T |
| TimeMQA (2025) | 12 | 5 | 200K | ✗ | ✓ | ✗ | ✗ | ✗ | T |
| TSR-SUITE (2025) | 9 | 4 | 4K | ✗ | ✗ | ✓ | ✓ | ✓ | T |
| **TSRBench (2026)** | **14** | **15** | **4.1K** | **✓** | **✓** | **✓** | **✓** | **✓** | **T, V, T+V (+Emb)** |

Accordingly, TSRBench establishes four core task-design principles: (1) **high text–time-series alignment** (context and numerical sequences provide complementary, indispensable information); (2) **cross-domain generalization** (spanning 14 domains—finance, meteorology, hydrology, physics, astronomy, clinical ECG, sports, agriculture, transportation, energy, seismology, chemical engineering, etc.—to prevent domain overfitting); (3) **verifiable, unambiguous ground truth** (rejecting open-ended subjective grading in favor of exact answers anchored by simulation code or rule-based extraction); and (4) **simulation-driven synthesis for quantitative reasoning** (remedying the scarcity of high-precision quantitative ground truths in real-world corpora).

---

## 2. Full 4-Dimension × 15-Task Taxonomy & Data Composition

Combining the main paper, Appendices D/F, and a first-hand audit of all 12 open-source Hugging Face JSONL files (totaling 4,125 instances), the complete capability taxonomy and data provenance of TSRBench are summarized below:

| Capability Dimension | Fine-Grained Task (Abbr.) | Items | Choices | Multivariate Ratio (Paper / HF Audit) | Core Data Sources & Construction Method |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Perception** (700 items) | Pattern Recognition (PR) | 371 | 4 | 3.8% / 25.7%* | TimeSeriesExam (trend, periodicity, stationarity, mean) |
| | Noise Understanding (NU) | 87 | 4 | 14.9% / — | TimeSeriesExam (stochastic noise scale & amplitude characterization) |
| | Anomaly Detection (AD) | 129 | 4 | 31.0% / — | TimeSeriesExam (anomaly localization, signal clipping/flipping classification) |
| | Comparative Analysis (CA) | 113 | 4 | 100% / — | TimeSeriesExam (multi-series pattern, variance, and distribution comparison) |
| **Reasoning** (1,710 items) | Etiological Reasoning (ER) | 350 | 5–6 | 57.1% / 57.1% | LEAVES astronomical light curves + HAR human activity (infer generating source) |
| | Causal Discovery (CD) | 300 | 4 | 100% / 100% | CausalRiver hydrological river networks (determine causal direction across series) |
| | Abductive Reasoning (AR) | 150 | 4 | 0% / 0% | GAMETIME NBA games (back-infer latent events from pre/post trajectories) |
| | Temporal Relation (TR) | 160 | 4 | 0% / 100%† | Time-IMM macroeconomics (judge chronological ordering of multi-event sequences) |
| | Numerical Reasoning (NR) | 400 | 2–4 | 62.5% / 62.5% | **Python simulation synthesis** (seismic waves, chemical engineering, physics, finance) |
| | Deductive Reasoning (DR) | 250 | 4 | 0% / 100%† | **Python simulation synthesis** (rule deduction over chaotic physical systems) |
| | Inductive Reasoning (IR) | 100 | 4 | 50.0% / 50.0% | Philippine typhoon trends (2014–2024) + sunspot cycles |
| **Prediction** (1,080 items) | Time Series Forecasting (TSF) | 720 | 4 | 100% / 100% | CAMFE (historical multi-channel + event context, MCQ trajectory forecasting) |
| | Event Prediction (EP) | 360 | 2 | 100% / 100% | TimeCAP (historical weather/finance series predicting future discrete events) |
| **Decision** (635 items) | Qualitative Decision (QualDM) | 335 | 4 | 100% / 100% | ECG-QA / PTB-XL (multi-lead ECG clinical qualitative decision-making) |
| | Quantitative Decision (QuantDM) | 300 | 5 | 0% / 0% | **Python simulation synthesis** (backtest optimization across 5 quantitative trading strategies) |

> *Notes: On Hugging Face, `perception.jsonl` merges PR/NU/AD/CA into a single file (700 items, combined multivariate ratio 25.7%). † `temporal_relation_reasoning` and `deductive_reasoning` include an extra `Time Stamps` or auxiliary index channel in the HF JSONL files; the visualization script `evaluate_gpt_multimodal.py` explicitly strips channels named `Time Stamps` / `Time` during plotting, which is why Paper Table 9 records their effective signal channels as 0% multivariate. Across the entire HF dataset, our audit counts 4,125 items and 14,650 channels (compared with 15,250 channels reported in the paper—a minor 600-channel accounting discrepancy).*

---

## 3. Dual-Stream Construction Pipeline, Concrete Case Breakdowns & Multimodal Input Engineering

Rather than letting LLMs freely synthesize questions end-to-end, TSRBench implements a tightly engineered **three-stage dual-stream pipeline (Appendix D)**:

```text
[Stage 1: Dual-Stream Raw Data Acquisition]
   ├─ Stream A (Real Web / Public Benchmark Recomposition): TimeSeriesExam / CausalRiver / GAMETIME / CAMFE / ECG-QA, etc.
   │     └─ Manual relevance vetting + exact timestep alignment (e.g., quarterly report <-> 12 weekly steps) + entity anonymization
   │        (e.g., NBA games: Lakers -> Team A, James Harden -> Player 1)
   └─ Stream B (High-Fidelity Python Simulation Synthesis): synthesize_ts() for seismology, chemistry, chaotic physics, quant backtests
         └─ Controllable parameters, noise-free trajectories, fully known underlying physical/strategy equations
                │
                ▼
[Stage 2: Human-Template Authoring + Deterministic Ground-Truth Generation]
   ├─ Questions: Human-authored task templates (avoiding semantic ambiguity from free-form LLM generation)
   └─ Ground Truth: (1) Simulated tasks -> exact programmatic calculation; (2) Real tasks -> rule extractors over metadata/series/context
                │
                ▼
[Stage 3: Two-Stage Verification + Algorithmic Distractors + Multimodal Rendering]
   ├─ Code Verifier (re-runs simulation code to re-verify ground truth) & Fact Verifier (cross-checks facts against source records)
   ├─ Distractor Construction: Algorithmic perturbation (e.g., reversing true future series as guaranteed-wrong options) or LLM semantic check
   ├─ Anti-Contamination Probe: K=20 position 5-gram next-span prediction hit rate (GPT-5: 0.4%, o4-mini: 0.3%, GPT-5-mini: 0.1%)
   └─ Unified 4-Modality Representation: Text (comma-separated floats) / Vision (100 PPI stacked subplots) / T+V / TSLLM Embeddings
```

**Three representative high-difficulty synthetic/real task dissections (sampled first-hand from Hugging Face)**:

1. **Numerical Reasoning (Physical Equation × Signal Localization)**: Provides a synthetic seismic waveform sampled at 20 Hz alongside longitudinal/transverse wave velocities ($V_p = 6.76\text{ km/s}, V_s = 3.93\text{ km/s}$), requiring the model to precisely locate the arrival-time step difference $\Delta t_{S-P}$ between the P-wave and S-wave in the sequence and then apply Wadati's epicentral distance formula $d = \Delta t_{S-P} \cdot \frac{V_p V_s}{V_p - V_s}$ to obtain the exact distance (`35.5 km`). Such tasks tightly couple temporal signal localization with cross-disciplinary symbolic modeling—neither rote formula recall nor qualitative trend inspection suffices alone.
2. **Quantitative Decision-Making (Strategy Simulation × Metric Optimization)**: Supplies an asset price sequence and 5 explicitly parameterized trading strategies (SMA 20/50 crossover, MACD 12/26/9, RSI 14 with 30/70 thresholds, Bollinger Bands 20/$2\sigma$, and Buy and Hold), asking the model to simulate backtest returns under identical trading rules and pick the optimal strategy. Because this demands long-horizon day-by-day state tracking and nonlinear indicator evaluation, generalist models collectively cluster near the 20%–35% random-guessing band.
3. **Abductive Reasoning (Entity Anonymization × Reverse Attribution)**: Built from GAMETIME NBA score-differential time series with all teams and players anonymized into `Team A / Team B` and `Player 1..19` to sever pretraining memorization; given the complete pre- and post-shock trajectory, models must pinpoint the inflection timestamp and infer the most plausible in-game event.

**Visualization rendering & analytical tool augmentation**: For visual modalities (V / T+V), univariate series are plotted as single line charts while multivariate series are rendered as **vertically stacked subplots sharing a common time axis**, uniformly equipped with gridlines and series-name labels; an ablation over 10/50/100/200/400 PPI locks in **100 PPI** as the optimal trade-off between visual detail and visual-token noise. Furthermore, Appendix E introduces a 5-module deterministic **Time Series Analysis Toolkit** that strips non-numeric characters and automatically injects structured statistical summaries into the prompt:

| Tool Module | Core Mathematical Definition & Decision Thresholds (Appendix E) | Engineering Intent |
| :--- | :--- | :--- |
| **Descriptive Statistics** | Mean $\mu$, std $\sigma$, variance $\sigma^2$, median, range $x_{\max}-x_{\min}$, `scipy.stats` skewness & kurtosis | Anchors global magnitude and distributional shape for the model |
| **OLS Trend Analysis** | Fits $x_t = \beta_1 t + \beta_0 + \epsilon$; outputs slope $\beta_1$, $R^2$, and Pearson-$r$ strength tiers (strong $>0.7$ / moderate $0.4\text{–}0.7$ / weak) | Explicitly quantifies monotonic direction and linear explainability |
| **Dynamic Peak/Trough Detection** | `scipy.signal.find_peaks` paired with dynamic prominence threshold $P = 0.5\cdot\sigma_X$ | Filters high-frequency random jitter to surface only structural turning points |
| **First-Difference Change-Point Detection** | Flags timesteps $t$ satisfying $\lvert\Delta x_t\rvert > \theta$ with $\theta = 2\cdot\text{std}(\Delta X)$ | Captures sudden shocks and regime shifts |
| **Multivariate Correlation Comparison** | Pairwise Pearson $\rho_{X,Y}$ and $p$-value, normalized cross-correlation optimal lag $\tau_{\text{best}} = \arg\max_\tau (X \star Y)(\tau)$, Welch's $t$-test ($p<0.05$) | Aids cross-channel causal-lag inference and statistical significance checks |

---

## 4. Core Evaluation Results, Scaling Law Findings & Ablations

TSRBench evaluates **36 models** in total (6 closed-source + 13 open-source LLMs + 13 open-source VLMs + 4 open-source TSLLMs), with closed-source reasoning models run in thinking mode (`low` by default for o4-mini / GPT-5 series, `-high` for high reasoning budget). Key main results (in %) are excerpted below:

| Model & Input Modality | PR | NU | AD | CA | ER | CD | AR | TR | NR | DR | IR | TSF | EP | QualDM | QuantDM | **Overall** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| GPT-5 (T) | 75.7 | 62.1 | 61.2 | 69.0 | 42.3 | 55.3 | 85.3 | 68.8 | 72.2 | 50.0 | 62.0 | 37.8 | 79.7 | 31.9 | 32.0 | **55.5** |
| GPT-5 (V) | 83.6 | 72.4 | 69.8 | 73.5 | 34.6 | 37.0 | 81.3 | 68.1 | 64.0 | 48.0 | 57.0 | 38.8 | 71.9 | 26.9 | 30.0 | **52.4** |
| **GPT-5 (T+V)** | **84.9** | 72.4 | 61.2 | 70.8 | 38.9 | 50.3 | **93.3** | **68.8** | 72.0 | 44.0 | 58.0 | 37.8 | 78.1 | 31.9 | 34.3 | **55.6** |
| GPT-5-mini-high (T+V) | 80.3 | **75.9** | 63.6 | 75.2 | **47.4** | **69.0** | 82.0 | 56.2 | 71.8 | 42.0 | 57.0 | 32.5 | 68.9 | 32.8 | 24.3 | **54.1** |
| o4-mini-high (T+V) | 82.5 | 71.3 | 64.3 | 76.1 | 44.0 | 66.3 | 76.7 | 55.0 | 70.8 | 30.8 | 53.0 | 33.6 | 71.9 | 25.4 | 24.3 | **52.5** |
| Gemini-2.5-Flash (T+V) | 75.2 | 73.6 | 69.0 | **79.6** | 36.0 | 31.0 | 86.7 | 35.6 | 39.8 | 36.8 | 43.0 | 26.7 | 66.7 | 34.3 | **49.7** | **46.5** |
| Claude-4.5-Haiku (T+V) | 57.1 | 41.4 | 48.8 | 55.8 | 24.0 | 19.7 | 78.0 | 32.5 | 50.0 | 45.2 | 52.0 | 22.2 | 48.3 | 18.1 | 28.0 | **37.1** |
| Qwen2.5-72B (best open LLM) | 55.3 | 55.2 | 47.3 | 66.4 | 20.9 | 58.0 | 62.0 | 33.8 | 38.2 | 36.8 | 40.0 | 30.7 | 70.3 | 34.0 | 30.3 | **42.4** |
| Qwen3-235B-A22B (T) | 66.0 | 56.3 | 59.7 | 67.3 | 22.6 | 34.7 | 86.7 | 28.1 | 44.8 | 49.2 | 39.0 | 29.0 | 48.9 | 34.8 | 30.0 | **42.2** |
| **Qwen3-VL-32B** (best open) | 73.9 | 59.8 | 59.7 | 76.1 | 31.7 | 44.7 | 69.3 | 39.4 | 56.6 | 41.7 | 45.0 | 37.4 | 24.4 | 33.7 | 35.7 | **44.9** |
| TS-Reasoner-7B (best TSLLM) | 53.1 | 56.3 | 48.1 | 50.4 | 28.9 | 24.3 | 57.3 | 26.9 | 37.2 | 23.6 | 24.0 | 31.7 | 55.0 | 32.8 | 21.7 | **36.4** |

From these comprehensive experiments, the paper distills **5 high-signal empirical regularities**:

1. **Scaling laws fracture on the Prediction dimension (Table 3 & Table 10)**: Parameter scale correlates strongly and positively with overall performance (LLM Spearman $\rho = 0.9248^*$, VLM $\rho = 0.6436^*$), rising steadily on Perception (LLM $0.8929^*$ / VLM $0.8301^*$), Reasoning ($0.9795^*$ / $0.6389^*$), and Decision-Making ($0.7380^*$ / $0.5596$); yet **Prediction exhibits negative correlation** (LLM $\rho = -0.2415$, VLM $\rho = -0.2612$; on TSF specifically, LLMs reach $-0.5525$). Crucially, Appendix F.3 reproduces nearly identical negative correlations in open-ended numerical forecasting measured by nMAE (LLM $-0.61$ vs. MCQ $-0.55$; VLM $-0.05$ vs. $-0.03$), proving this is not an MCQ format artifact but a fundamental decoupling between semantic comprehension and numerical extrapolation in generalist models.
2. **High cross-modal complementarity without effective fusion (Figure 5)**: Visual input decisively outperforms text across all 4 Perception tasks (e.g., GPT-5 PR: 83.6% vs. 75.7%; AD: 69.8% vs. 61.2%), whereas text leads on reasoning tasks requiring exact local numerical reads (e.g., GPT-5 NR: 72.2% vs. 64.0%; CD: 55.3% vs. 37.0%). Unimodal intersection accuracy is substantially lower than union accuracy, proving the two modalities solve complementary item subsets; yet feeding both jointly (T+V) nudges GPT-5 overall accuracy only from 55.5% to 55.6%, with answers heavily overlapping one single modality—exposing a severe bottleneck in cross-view multimodal fusion.
3. **Two distinct task-difficulty regimes (Figure 6)**: Cross-model variance analysis partitions tasks into **high-variance tasks** (e.g., AR, EP, where strong vs. weak gaps are wide and amenable to knowledge distillation) and **low-mean, low-variance tasks** (e.g., QuantDM, TSF, where all models struggle collectively and breakthroughs require large-scale numerical/temporal pretraining).
4. **Test-time compute scaling matters chiefly for higher-order cognition (Figure 7)**: Raising the reasoning budget yields **+4.3%** for o4-mini (T+V) and **+7.2%** for GPT-5-mini (T+V); relative to non-reasoning modes, Perception barely drops (resembling fast intuitive recognition), whereas Reasoning, Prediction, and Decision-Making collapse sharply, confirming their heavy reliance on deliberate slow-thinking computation.
5. **External statistical tools & resolution ablations (Table 4 & Figure 8)**: Injecting Appendix E static statistical features yields only a modest **+0.5% to +1.2%** overall gain across three frontier closed models (even though GPT-5 surges +14.0% on DR and o4-mini rises +5.3% on QuantDM/AR, several tasks drop due to context bloat), demonstrating that pre-computed static summaries cannot substitute for interactive code-based analysis. Visual resolution follows an inverted-U curve: 100 PPI outperforms both 10/50 PPI (undersampling drops signal detail) and 200/400 PPI (excessive visual complexity dilutes attention).

**Limitations & first-hand open-source repository boundaries**: (1) All items are static single-turn multiple-choice questions without an agentic code-interpreter loop (which would radically reshape NR and QuantDM performance); (2) minor metadata inconsistencies exist across artifacts (the paper states 14 domains / 15,250 channels, the project site/README occasionally cites 13 domains, and HF JSONL files measure 14,650 channels with `domain` omitted in `perception`, `abductive`, and `qualitative_decision`); (3) in the open-source codebase, `text_inference.py` applies `[::4]` / `[::6]` downsampling to sequences whereas `evaluate_gpt_multimodal.py` feeds full sequences—reproducers must align input granularity carefully.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Replace Single-Task Stacking with a "Progressive 4-Dimension Cognitive Matrix" to Prevent Shallow Pattern Saturation
- **Paper / First-Hand Anchor**: TSRBench structures a complete capability ladder `Perception (4) → Reasoning (7) → Prediction (2) → Decision-Making (2)` and uses cross-dimension Spearman correlations (Figure 4) to show empirically that high perception/reasoning does not imply strong prediction or decision-making, preventing models from hiding behind 70%–85% perception scores.
- **Actionable Implementation**: When scoping data-analysis or scientific-reasoning benchmarks, stratify tasks across **data reading/perception → attribution & quantitative modeling → extrapolation/forecasting → constrained optimization & decision-making**, and enforce "context + raw data jointly indispensable" at every tier (validated via unimodal/context-ablated baselines to purge pseudo-multimodal items solvable from text priors alone).
- **Scope Boundary & Pitfalls**: Never ignore heterogeneous random baselines when aggregating multi-task suites—for example, TSRBench's EP is 2-choice (50% chance) while QuantDM is 5-choice (20% chance), so raw micro-averaged accuracy inflates binary tasks; standardize choice counts at construction time or pair raw scores with chance-normalized metrics.

### 5.2 Combine "Real-Corpus Alignment + Entity Anonymization" with "Python Simulation Synthesis" for Anti-Contamination and Exact Ground Truth
- **Paper / First-Hand Anchor**: Appendix D pairs real-world corpora (aligned to exact timestep granularity and anonymized via `Lakers→Team A`, suppressing 5-gram leakage to 0.1%–0.4%) for realistic attribution/forecasting/clinical decisions with Python `synthesize_ts()` simulators for seismic, chaotic-physics, and quant-backtest tasks to obtain 100% deterministic programmatic ground truth.
- **Actionable Implementation**: In Builder pipelines, avoid forcing pure real-world data to cover high-precision quantitative reasoning (where unobserved confounders ruin answer uniqueness). Split construction into a "Real-Alignment Track" (mandating **entity de-identification + timestamp window alignment checks**) and a "Domain-Simulator Track" (mandating **controllable parameter generators + an independent Code Verifier recomputation pass**).
- **Scope Boundary & Pitfalls**: Synthetic tracks easily drift into artificial toy rules; ground simulators in authentic domain equations (Wadati distance, chaotic dynamics) or canonical financial indicators (MACD/RSI/Bollinger), with parameter ranges calibrated by domain experts.

### 5.3 Engineer Native Multimodal Representation Alignment and "Cross-View Solvability"
- **Paper / First-Hand Anchor**: TSRBench generates four synchronized views—text arrays, 100 PPI vertically stacked subplots (with gridlines and axis titles), joint T+V, and TSLLM embeddings—from the exact same underlying numerical series, proving via resolution ablations that visualization settings are first-class hyperparameters (100 PPI optimal; higher and lower both degrade accuracy).
- **Actionable Implementation**: Store **high-precision raw numerical arrays plus full metadata (channel names, sampling rate, timestamps, units)** as the Single Source of Truth, and implement text formatters and plot renderers (standardizing DPI, subplot layout, gridlines) as versioned, ablatable View Adapters—never freeze low-resolution PNGs as the sole raw asset.
- **Scope Boundary & Pitfalls**: Our source audit caught an input downsampling discrepancy between text and multimodal scripts (`[::4]` vs. full series). Always factor preprocessing across modalities into a **single shared library** and ban copy-pasted slicing logic with magic constants across inference scripts.

### 5.4 Use the "Cross-Model Mean–Variance Quadrant" to Diagnose Saturation and Target Next-Generation Hard Items
- **Paper / First-Hand Anchor**: Figure 6 maps all 15 tasks onto a cross-model mean vs. variance plane, cleanly separating **high-variance regimes** suitable for distillation (AR, EP) from **low-mean, low-variance industry-wide blind spots** (QuantDM, TSF).
- **Actionable Implementation**: During v1 → v2 benchmark iterations and anti-saturation governance, evaluate a probe panel of 10–20 models spanning parameter scales to maintain a "Mean–Variance–Scaling Slope $\rho$" dashboard per subtask: down-weight or harden perception tasks entering the high-mean/low-variance saturated corner, while drilling into failure modes and expanding coverage in the low-mean/low-variance corner.
- **Scope Boundary & Pitfalls**: Low mean with low variance can also stem from ambiguous wording or noisy ground truth! Before labeling any subtask a "frontier blind spot," run a sampled human expert blind baseline (Human Ceiling) to verify that experts—or experts equipped with a code interpreter—consistently pass.

### 5.5 Upgrade "Static Statistical Feature Injection" into "Dynamic Code-Sandbox Task Variants"
- **Paper / First-Hand Anchor**: Table 4 shows that dumping pre-computed static summaries (mean, OLS slope, peaks, change points) into the prompt buys GPT-5 only +0.6% overall and even triggers information overload on complex multi-channel items.
- **Actionable Implementation**: For tasks like TSRBench's NR (seismic phase picking + physics equations) and QuantDM (5-strategy backtesting), next-generation data-analysis benchmarks should package raw series as sandbox files (CSV/Parquet) and run a **Tool-Free (pure cognitive intuition) vs. Code-Interpreter (interactive Python analysis)** dual-track protocol to decouple analytical modeling from mental-arithmetic ceilings.
- **Scope Boundary & Pitfalls**: Once code execution is unlocked, guard MCQ items against reverse plug-in option testing—ideally upgrading MCQ targets to exact numerical outputs graded under relative tolerance.

---

## References & Provenance

- Source collection entry: [04-data-analysis-benchmark.md](../../Material-Collection/04-data-analysis-benchmark.md) (Entry 4)
- Full paper (first-hand reading of arXiv HTML including main text and Appendices A–G): <https://arxiv.org/abs/2601.18744>
- Project website (first-hand verification): <https://tsrbench.github.io/>
- Open-source repository (first-hand verification of directory tree and inference/evaluation scripts): <https://github.com/tianyi-lab/TSRBench>
- Public dataset (first-hand verification of all 12 Hugging Face JSONL files, counts, multivariate ratios, and samples): <https://huggingface.co/datasets/umd-zhou-lab/TSRBench>
