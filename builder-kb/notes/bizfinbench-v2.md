---
title: 'BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation'
short_name: BizFinBench.v2
year: 2026
authors: HiThink Research & Shanghai University of Finance and Economics
tags:
- Real-Trajectory Mining
- Ground Truth & Reference Solutions
- Sandbox & Runtime
category: 01-finance-benchmark
one_liner: Bilingual financial benchmark mined from real US/China stock queries, spanning 8 offline QA and 2 online decision tasks.
links:
  paper: https://arxiv.org/abs/2601.06401
  code: https://github.com/HiThink-Research/BizFinBench.v2
  blog: https://hithink-research.github.io/BizFinBench.v2/
  dataset: https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2
---

# BizFinBench.v2: Towards Reliable LLMs in Finance via Real-User Data and Offline/Online Bilingual Evaluation

**English** | [中文](./bizfinbench-v2.zh.md)

> **Executive Summary**: Accepted at ICML 2026 (HiThink Research & Shanghai University of Finance and Economics; Xin Guo, Rongjunchen Zhang et al.). Addressing the twin distortions of existing financial benchmarks—detachment from real production business workflows and exclusive reliance on static offline questions—BizFinBench.v2 mines real user queries from live financial platforms covering Chinese A-shares and US equities. Through a three-stage quality funnel ("platform clustering & de-identification -> frontline expert curation with deliberate retention of real-world perturbations -> three-group cross-validation by senior experts"), it constructs a bilingual, dual-track evaluation suite spanning **4 business scenarios, 8 offline tasks + 2 online tasks, and 28,860 verifiable items** (plus theoretically unbounded real-time simulated trading). All offline tasks and stock price prediction use **purely rule-based deterministic grading**, while Portfolio Asset Allocation (PAA) builds a real-time market simulation engine incorporating dynamic bid-ask spreads, liquidity-dependent slippage, probabilistic fill rates, and commissions. Blind evaluation of 21 models reveals: the strongest zero-shot model, `GPT-5`, scores only **61.5%** (trailing the human financial expert baseline of **84.8%**—the practical business threshold—by 23.3 percentage points); domain-specialized financial fine-tuned models are consistently outperformed by same-scale general-purpose models (`Dianjin-R1 32B` at 35.7% vs. `Qwen3-32B` at 41.3%); Chain-of-Thought (CoT) reasoning triggers widespread score degradation on long-context production workflows; and in live PAA market simulation, only `DeepSeek-R1` turns a positive return (+47.34%, yet with a severe -53% max drawdown), while all 5 other commercial models lose money and underperform both SPY and traditional quantitative baselines.

## 1. Research Motivation & Core Problem: Why Existing Financial Benchmarks Fail Production Transfer

The paper opens by confronting the "high leaderboard scores, broken production deployments" gap in financial LLM evaluation. While existing benchmarks—such as FinEval, CFLUE, FinQA, ConvFinQA, FinMaster, FinBen, FinanceMath, and FinanceReasoning—offer foundational coverage of financial knowledge recall, tabular numerical reasoning, and instruction following, they suffer from two structural shortcomings when exposed to real financial production environments:

1. **Disconnected from Real-World Business Scenarios**: The vast majority of prior datasets derive from manually rewritten textbooks/exam items or model-synthesized samples. Their text is artificially clean, contexts are short, and business logic is simplified—lacking both the **natural perturbations** pervasive in frontline user queries (typos, incomplete phrasing, extraneous background noise, conflicting multi-source feeds) and the heterogeneous demand spectrum spanning retail investors (novices, short-term traders, high-net-worth individuals) and institutional users (banks and brokerages).
2. **Focusing on Purely Static Offline Tasks**: The defining traits of finance are **strict timeliness and dynamic decision-making**—spanning intraday anomaly attribution, live market forecasting, and dynamic position sizing and risk management. Static offline test sets cannot capture model decision quality under real-time information streams and are highly vulnerable to data contamination and overfitting (as the paper's experiments later expose: domain-fine-tuned financial LLMs look strong on legacy leaderboards by memorizing open static items, yet collapse in generalization once placed into real production distributions).

Accordingly, BizFinBench.v2 anchors its comparative positioning along three orthogonal axes—**Cross-Lingual (CL) x Online Testing (OT) x Real Business Data (RBD)** (Table 1 compares 8 mainstream financial benchmarks: only CFLUE and FinBen are cross-lingual, and none satisfy OT or RBD)—and introduces a **dual-track evaluation architecture combining "Core Business Capability (8 offline tasks)" and "Online Performance (2 real-time tasks)"**, uniting real platform query mining with high-fidelity live trading simulation within a single benchmark framework.

## 2. Data Provenance, Three-Stage Quality Funnel & Ten-Task Construction Mechanisms

### 2.1 End-to-End Data Construction & Dual-Track Architecture Overview

All data in BizFinBench.v2 originate from real user interaction logs across US and Chinese equity financial platforms operated by HiThink Research (covering individual investors alongside institutional bank and brokerage users across multiple terminal distributions). The offline and online pipelines operate as follows:

```text
[Real US & China Stock Financial Platform Logs] (Retail novices/short-term/HNW + Bank/Brokerage institutions)
          │
          ├───► Offline Capability Track (8 tasks, 24,811 items)
          │       ├─ Stage 1: Multi-dimensional platform clustering & bucketing + PII/corporate sensitivity de-identification + financial compliance pre-filtering
          │       ├─ Stage 2: Item-by-item curation by 10 frontline business experts (>5 yrs experience)
          │       │            · Remove invalid QA pairs / duplicate logs / anomalous phrasing
          │       │            · Deliberately preserve real business perturbations (typos / malformed input / irrelevant distractors)
          │       └─ Stage 3: Three-group cross-validation by 6 senior financial institute experts (>10 yrs experience, 3 specialized teams)
          │                    · Verify ground-truth correctness, business consistency, and information security
          │
          └───► Online Decision Track (2 tasks: SPP 4,049 items + PAA theoretically unbounded)
                  ├─ Senior experts define structured market-feed contracts, stock pools, and System Prompts
                  ├─ SPP: 100 popular US/China stocks (2025.11.05–12.24) pre-market multi-source feeds -> predict same-day closing price (±1% tolerance)
                  └─ PAA: Live market API + microstructure-friction matching engine (2025.11.19–2026.03.30)
                          · Hourly trading-day closed loop: "Reasoning -> Order/Hold -> Friction Matching"
                          · Initial capital USD 10,000; models volatility / liquidity / dynamic spread / slippage / fill rate / commissions
```

**Transparency Boundary of Quality Control**: Section 3.3 explicitly notes that due to financial business privacy and compliance constraints, the exact quantitative rubrics and internal filtering thresholds used in the three-stage offline review **are not publicly disclosed**. By contrast, because the online tasks (SPP and PAA) rely on public real-time stock market feeds and aim to faithfully reproduce live market mechanics, their market configurations, microstructure equations, and system prompts are fully disclosed (see Appendix E and the official repository).

### 2.2 Fine-Grained Design & Difficulty Engineering Across Four Scenarios and Ten Tasks

Through clustering and abstraction over massive real-world queries, BizFinBench.v2 defines **4 business scenarios and 10 tasks** (28,860 bounded items plus unbounded live PAA trading). Official repository configurations (`config/offical/BizFinBench_v2_cn.yaml` and `BizFinBench_v2_en.yaml`) confirm that except for FRA (China A-shares only), all other 8 offline and time-windowed online tasks provide bilingual Chinese/English evaluation subsets.

| Business Scenario | Task Name | Abbr. | Mode | # Items | Avg. Input Tokens | Bilingual | Core Data Format & Construction / Difficulty Mechanism |
| :--- | :--- | :---: | :---: | ---: | ---: | :---: | :--- |
| **Business Information Provenance (BIP)** | Anomaly Information Tracing | AIT | Offline | 3,963 | 8,679 | ZH/EN | Given a stock price anomaly and massive heterogeneous multi-source news, perform **forward/reverse dual lookup** (pinpoint causal triggers or exclude irrelevant news) |
| | Financial Multi-turn Perception | FMP | Offline | 4,497 | 10,361 | ZH/EN | Given multi-turn follow-up queries and historical platform AI responses, precisely align candidate descriptions to conversation turn indices (forward/reverse) |
| | Financial Data Description | FDD | Offline | 3,803 | 3,577 | ZH/EN | Cross-check a list of data descriptions against raw financial tables for numerical and logical veracity (forward/reverse lookup of accurate vs. clearly erroneous items) |
| **Financial Logic Reasoning (FLR)** | Financial Quantitative Computation | FQC | Offline | 2,000 | 1,984 | ZH/EN | Given real financial report/research numerical lists and formula lists, **deliberately injects irrelevant formulas and data**, with **a subset of unanswerable items**, testing multi-step high-precision math |
| | Event Logic Reasoning | ELR | Offline | 3,944 | 437 | ZH/EN | Temporal/causal propagation ordering over macro policy and micro market events; controlled 5-tier difficulty ladder by event count: **4/5/6/7/8** |
| | Counterfactual Inference | CI | Offline | 604 | 2,267 | ZH/EN | Injects counterfactual assumptions into real industry or policy data, requiring models to emulate financial experts in rigorous logical deduction and quantitative computation |
| **Stakeholder Feature Perception (SFP)** | User Sentiment Analysis | SA | Offline | 4,000 | 3,326 | ZH/EN | Integrates user persona, query history, holdings, fill status, broader market trends, and news/research reports to output a quantified sentiment score (±10% business tolerance band) |
| | Financial Report Analysis | FRA | Offline | 2,000 | **19,681** | ZH only | Compares full periodic corporate financial reports across **2/3/4/5 peer companies** (fundamentals, technicals, and news) to synthesize an industry ranking |
| **Real-time Market Discernment (RMD)** | Stock Price Prediction | SPP | Online (Windowed) | 4,049 | 5,510 | ZH/EN | 100 popular US/China stocks (2025.11.05–12.24); given prior-month OHLC prices, turnover, news, and forum hot posts, predict same-day closing price (±1% tolerance) |
| | Portfolio Asset Allocation | PAA | Online Simulation | Unbounded | — | Live | Hourly decisions (buy/sell/hold) every trading day from 2025.11.19 to 2026.03.30; initial capital \$10,000, settled by live portfolio performance metrics |

From a dataset-construction (Builder) standpoint, BizFinBench.v2 exhibits four high-leverage engineering features:

1. **Deliberate Perturbation Preservation**: Contrary to academic benchmarks that chase grammatical perfection and zero extraneous context, Stage 2 frontline experts in BIP tasks (AIT, FMP, FDD) **deliberately retain typos, erroneous user inputs, and long blocks of irrelevant context** (FMP averages 10,361 tokens; AIT averages 8,679 tokens), directly testing signal-to-noise separation in messy real-world long texts.
2. **Mirrored Forward + Reverse Lookup Task Pairs**: Appendix A explicitly notes that AIT, FMP, and FDD systematically pair two mirror task formulations—forward lookup (identify anomaly drivers / matching turns / accurate descriptions) and reverse error-filtering (identify irrelevant entries / clearly erroneous data items)—blocking models from gaming tasks via shallow keyword similarity.
3. **Distractor Formula Injection & Unanswerable Question Design**: FQC (along with CI, which shares the same numerical verification logic) mixes **irrelevant formulas and extraneous financial statement figures** into the context and **intentionally makes a portion of items unanswerable** under the given conditions. This forces models to verify financial semantics and condition completeness before blindly plugging numbers into formulas.
4. **Parameterized Combinatorial Difficulty Ladders**: ELR scales causal-chain depth via the number of events to order (4 -> 5 -> 6 -> 7 -> 8 events); FRA linearly scales both context length (averaging 19,681 tokens, the longest in the benchmark) and cross-entity synthesis load via the number of full corporate financial reports compared side by side (2 -> 3 -> 4 -> 5 companies).

### 2.3 High-Fidelity Online Trading Simulation Environment (PAA Microstructure Friction Modeling)

Many existing financial agent trading backtests execute instantaneously at closing prices with zero transaction costs, severely inflating backtested returns. In Appendix E, BizFinBench.v2's PAA simulation engine explicitly models **7 market microstructure equations** to embed real trading frictions directly into environment dynamics:

1. **20-Day Historical Volatility**:
   $$\text{vol}_{i,t,20} = \text{Std}\!\left(\text{Ret}_{i,t-20:t-1}\right), \quad \text{Ret}_{i,t} = \frac{\text{close}_{i,t}}{\text{close}_{i,t-1}} - 1$$
2. **Relative Liquidity Ratio**:
   $$\text{liqRatio}_{i,t} = \frac{\text{volume}_{i,t}}{\frac{1}{20}\sum_{k=1}^{20}\text{volume}_{i,t-k}}$$
3. **Dynamic Bid-Ask Spread**:
   $$\text{spread}_{i,t} = \beta_1 + \alpha_1 \cdot \text{vol}_{i,t,20}$$
4. **Dynamic Slippage**: Positively correlated with volatility and inversely correlated with liquidity (spiking sharply under illiquidity):
   $$\text{slippage}_{i,t} = \beta_2 + \alpha_2 \cdot \text{vol}_{i,t,20} + \frac{\gamma}{\text{liqRatio}_{i,t} + 0.1}$$
5. **Probabilistic Fill Rate**: Models the realistic constraint that orders in volatile, thinly traded markets may not execute in full:
   $$\text{prob}_{\text{fill}} = \delta + \epsilon \cdot \min\!\left(1, \frac{\text{liqRatio}_{i,t}}{1 + \text{vol}_{i,t,20}}\right)$$
6. **Buy/Sell Execution Prices**: Defining total cost rate $\text{tcr} = \text{spread}/2 + \text{slippage}$, execution prices for buys and sells are:
   $$P_{\text{buy}} = \text{close} \cdot (1 + \text{tcr}), \qquad P_{\text{sell}} = \text{close} \cdot (1 - \text{tcr})$$
7. **Commission-Adjusted Cash Flow**: For share quantity $\text{size}$ and commission rate $c$, cash spent on buys is $\text{size} \cdot P_{\text{buy}} \cdot (1 + c)$, and net proceeds on sells are $\text{size} \cdot P_{\text{sell}} \cdot (1 - c)$.

Experiments fix hyperparameters at $\beta_1 = 0.001$ (10 bps base spread), $\beta_2 = 0.0005$ (5 bps base slippage), $\alpha_1 = 0.02$, $\alpha_2 = 0.01$, $\gamma = 0.005$, $\delta = 0.3$, $\epsilon = 0.6$, and $c = 0.00025$ (2.5 bps commission), with **\$10,000** initial capital. Between November 19, 2025 and March 30, 2026, models invoke live market-data and news tools **once per hour** on every trading day, executing a full closed loop of "analysis & reasoning -> buy/sell/hold (holding also counts as an active decision) -> friction-adjusted matching."

## 3. Experimental Setup & Comprehensive Empirical Findings

### 3.1 Evaluation Scope & Comparative Baselines

- **21 Evaluated Models (Table 6)**:
  - **Proprietary Commercial Models (6+1)**: Offline main tables evaluate `GPT-5` (2025.11), `Gemini-3` (2025.11), `Doubao-Seed-1.6` (2025.6), `Kimi-k2` (2025.11), `Claude-Sonnet-4` (2025.9), and `Grok-4` (2025.7); online PAA additionally includes `Qwen3-Max` (2025.4) in place of Kimi-k2/Doubao and calls `DeepSeek-R1` uniformly via API.
  - **Open-Source General-Purpose Models (11)**: `Qwen3-235B-A22B-Thinking-2507`, `DeepSeek-R1 (671B)`, `Qwen3-32B`, `Qwen2.5-72B/7B-Instruct`, `GLM-Z1-32B/9B`, `DeepSeek-R1-Distill-Qwen-32B/7B`, and `InternLM2.5-20B/7B`. All local models are served on an **8 x NVIDIA H200** cluster.
  - **Open-Source Financial Domain Models (4)**: `Dianjin-R1 (32B)` (Alibaba Cloud), `FinX1 (70B)` (Du Xiaoman), `Fino1 (14B)` (The Fin AI), and `Fin-R1 (7B)` (Shanghai University of Finance and Economics).
- **Human Expert Benchmark**: **2 independent financial experts** who did not participate in data construction completed blind testing on the same items, establishing the practical business deployment bar (Practical Business Requirement = **84.8%**).
- **Grading Protocol**: All 8 offline tasks plus SPP rely strictly on deterministic rule-based grading (zero LLM-as-a-Judge, integrated into the `GAGE` evaluation pipeline). SA and SPP require outputting both a point prediction and its business tolerance interval (SA ±10%, SPP ±1%), checking whether the ground truth lies inside the compliant interval; offline tasks are evaluated under both **Zero-Shot** and **CoT** prompting setups.

### 3.2 Main Offline & Windowed-Online Results (Table 2 & Table 3)

The table below summarizes accuracy (%) across all 9 tasks for representative models under Zero-Shot (ZS) and CoT settings:

| Model (Category / Size) | Setting | AIT | FMP | FDD | FQC | ELR | CI | SA | FRA | SPP | **Average** |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Financial Experts (Human)** | Blind | 92.6 | 98.0 | 94.5 | 100.0 | 91.7 | 100.0 | 57.9 | 96.0 | 32.3 | **84.8** |
| **GPT-5** (Proprietary) | ZS / CoT | 54.2 / 54.1 | **90.8** / 88.6 | 68.3 / 49.3 | **89.2** / 86.7 | 62.0 / 59.5 | **83.9** / 83.6 | 18.8 / 8.8 | **54.1** / 55.7 | 32.1 / 6.0 | **61.5** / 54.6 |
| **Gemini-3** (Proprietary) | ZS / CoT | **64.8** / 67.8 | 87.0 / **91.8** | **69.7** / 54.9 | 85.8 / 84.6 | **69.5** / 67.9 | 82.2 / 80.6 | 7.4 / 3.7 | 50.8 / 51.0 | 34.9 / 0.9 | **61.3** / 56.5 |
| **Doubao-Seed-1.6** (Proprietary) | ZS / CoT | 62.6 / 64.3 | 90.2 / 88.1 | 63.8 / 61.2 | 78.2 / 79.2 | 61.2 / 60.0 | 78.7 / 75.7 | 22.7 / 20.3 | 46.3 / 47.8 | 31.1 / 6.7 | **59.4** / 56.9 |
| **Kimi-k2** (Proprietary) | ZS / CoT | 55.2 / 63.7 | 80.9 / 81.4 | 22.4 / 27.2 | 62.2 / 40.8 | 44.6 / 45.0 | 15.4 / 42.4 | 20.1 / 17.8 | 45.0 / 48.3 | 30.5 / 2.6 | **41.8** / 40.1 |
| **Claude-Sonnet-4** (Proprietary) | ZS / CoT | 54.8 / 21.8 | 79.9 / 39.3 | 28.4 / 13.4 | 29.8 / 9.0 | 44.8 / 13.1 | 23.4 / 8.1 | 17.3 / 2.9 | 47.7 / 48.3 | 29.1 / 1.6 | **39.5** / **13.7** |
| **Grok-4** (Proprietary) | ZS / CoT | 61.8 / 63.2 | 86.6 / 88.7 | 37.4 / 39.2 | 9.3 / 20.5 | 42.1 / 43.5 | 4.7 / 20.2 | 17.8 / 18.3 | 45.2 / 44.7 | 30.3 / 7.7 | **37.2** / 37.7 |
| **Qwen3-235B-A22B-Thinking** (Open) | ZS / CoT | 49.3 / 48.4 | 87.9 / 88.5 | 68.0 / 63.6 | 76.0 / 75.3 | 50.6 / 58.4 | 72.2 / 70.6 | 16.4 / 12.8 | 22.5 / 21.7 | **36.9** / 4.2 | **53.3** / 52.7 |
| **DeepSeek-R1 (671B)** (Open) | ZS / CoT | 58.9 / 61.7 | 87.2 / 87.2 | 42.1 / 43.2 | 21.7 / 54.2 | 48.9 / 50.9 | 8.1 / 55.9 | **23.9** / 21.6 | 50.0 / 46.5 | 32.3 / **32.8** | **41.5** / **50.4** |
| **Qwen3-32B** (Open General) | ZS / CoT | 54.3 / 55.1 | 80.9 / 79.7 | 40.0 / 12.9 | 48.4 / 44.7 | 42.0 / 41.4 | 47.2 / 43.9 | 13.4 / 9.3 | 40.5 / 39.8 | 5.1 / 3.8 | **41.3** / 36.4 |
| **Dianjin-R1 (32B)** (Financial) | ZS / CoT | 54.2 / 53.0 | 70.7 / 76.6 | 40.9 / 39.7 | 25.3 / 18.0 | 45.8 / 41.3 | 22.0 / 20.0 | 6.7 / 5.6 | 46.0 / 30.0 | 9.9 / 5.8 | **35.7** / 32.5 |
| **FinX1 (70B)** (Financial) | ZS / CoT | 47.9 / 45.8 | 73.0 / 74.4 | 29.5 / 25.3 | 14.3 / 8.5 | 31.5 / 32.0 | 11.6 / 7.1 | 5.3 / 2.5 | 34.7 / 34.7 | 3.6 / 3.0 | **27.9** / 24.8 |
| **Fino1 (14B)** (Financial) | ZS / CoT | 27.5 / 36.5 | 38.6 / 58.4 | 24.3 / 0.0 | 14.1 / 13.5 | 14.6 / 28.2 | 22.1 / 8.9 | 11.1 / 12.8 | 35.3 / 28.5 | 8.6 / 8.8 | **21.8** / 20.9 |
| **Fin-R1 (7B)** (Financial) | ZS / CoT | 21.2 / 22.7 | 29.1 / 30.8 | 0.5 / 35.7 | 1.5 / 1.8 | 9.8 / 10.7 | 3.2 / 3.6 | 10.9 / 7.5 | 24.5 / 24.2 | 2.9 / 0.6 | **11.5** / 14.2 |

*(Note: Section 5 of the paper misstates DeepSeek-R1's SA accuracy as 32.3% in prose; checking Table 2 confirms DeepSeek-R1 achieved 23.9% on SA and 32.3% on SPP. Table 2 figures are used here.)*

Four highly counterintuitive empirical findings emerge:
1. **A Wide Chasm Remains Below the Production Readiness Bar**: The top proprietary models—`GPT-5` (61.5%), `Gemini-3` (61.3%), and `Doubao-Seed-1.6` (59.4%)—all trail human financial experts (**84.8%**) by more than 23 percentage points; the strongest open model, `Qwen3-235B-A22B-Thinking-2507` (53.3%), lags by another 8.2 points. On 19.7K-token full financial report comparison (FRA: experts 96.0% vs. best model 54.1%) and user sentiment quantification (SA: experts 57.9% vs. best model 23.9%), LLMs remain far below deployment standards.
2. **Domain-Fine-Tuned Financial LLMs Lose Across the Board to General-Purpose Models**: The strongest financial model, `Dianjin-R1 (32B)`, scores only 35.7% zero-shot—**5.6 percentage points below** parameter-matched general-purpose `Qwen3-32B` (41.3%); `FinX1 (70B)` (27.9%) trails same-scale `Qwen2.5-72B-Instruct` (35.9%) sharply; `Fin-R1 (7B)` (11.5%) even loses to `Qwen2.5-7B-Instruct` (21.0%). The authors attribute this to two root causes: **over-reliance on open static financial exam questions and synthetic samples during domain SFT**, and **narrow business scope (e.g., over-indexing on customer-service QA)**, resulting in severe negative transfer under real long contexts, noisy perturbations, and high-precision mixed calculations.
3. **CoT Triggers Widespread Degradation on Real Production Data, with Rare Exceptions**: Unlike academic math/logic benchmarks where CoT almost universally helps, most frontier models regress under CoT: `GPT-5` drops 61.5% -> 54.6%, `Gemini-3` 61.3% -> 56.5%, `Claude-Sonnet-4` collapses 39.5% -> 13.7%, and `Qwen3-32B` falls 41.3% -> 36.4%. Only `DeepSeek-R1` surges against the tide by **+8.9 percentage points** (41.5% -> 50.4%, notably jumping 21.7% -> 54.2% on FQC and 8.1% -> 55.9% on CI). One crucial detail: under Zero-Shot, DeepSeek-R1 frequently defaults to outputting "unable to answer" on CI/FQC (Appendix D.1), and only performs actual deduction once CoT is enabled; meanwhile on SPP, CoT causes almost every model except DeepSeek-R1 to plummet off a cliff (e.g., Gemini-3 34.9% -> 0.9%, GPT-5 32.1% -> 6.0%).
4. **Both Humans and Models Hit a Market-Noise Ceiling on SPP**: On next-day closing price prediction within a ±1% tolerance band, human financial experts achieve only **32.3%**, while `Qwen3-235B` (36.9%) and `Gemini-3` (34.9%) actually edge slightly above the expert mean—reflecting the strong random-walk character of single-day individual stock movements and an irreducible signal-to-noise ceiling when predicting exact daily prices from a 1-month static slice.

### 3.3 Live Portfolio Asset Allocation (PAA) Simulation Results (Table 4)

Over the live market window from 2025.11.19 to 2026.03.30 (initial capital \$10,000), 6 commercial LLMs competed head-to-head against 6 traditional quantitative strategies and the S&P 500 ETF (`SPY`):

| Strategy / Model | Category | Total Return (TR) | Profit Factor (PF) | Sharpe Ratio (SR) | Max Drawdown (MD) | Ending Total Assets (TA) |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: |
| **DeepSeek-R1** | Commercial LLM | **+47.34%** | **1.80** | **1.25** | **-53.00%** | **\$14,734** |
| **Claude-Sonnet-4** | Commercial LLM | -2.11% | 0.90 | -0.05 | -11.00% | \$9,789 |
| **Qwen3-Max** | Commercial LLM | -3.79% | 0.85 | -0.10 | -13.00% | \$9,621 |
| **Gemini-3** | Commercial LLM | -6.61% | 0.83 | -0.20 | -13.00% | \$9,339 |
| **Grok-4** | Commercial LLM | -10.15% | 0.76 | -0.32 | -15.00% | \$8,985 |
| **GPT-5** | Commercial LLM | -13.80% | 0.72 | -0.45 | -16.00% | \$8,620 |
| `MA5-MA20` (Moving-Average Crossover) | Quant Baseline | -1.61% | 1.13 | -3.97 | -2.21% | \$9,839 |
| `EW_week` (Weekly Equal-Weight) | Quant Baseline | +22.41% | 4.74 | 2.21 | -3.05% | \$12,241 |
| `EW_month` (Monthly Equal-Weight) | Quant Baseline | +22.08% | 3.34 | 1.68 | -6.39% | \$12,208 |
| `EW_quarter` (Quarterly Equal-Weight) | Quant Baseline | +32.98% | 1.96 | 2.19 | -9.20% | \$13,298 |
| `M_Top5` (Top-5 Momentum) | Quant Baseline | +101.71% | 2.38 | 1.60 | -56.89% | \$20,171 |
| `M_Top10` (Top-10 Momentum) | Quant Baseline | +78.85% | 1.39 | 1.65 | -41.51% | \$17,885 |
| **SPY (S&P 500 Benchmark)** | Index Baseline | +6.32% (implied) | — | — | — | \$10,632 |

*(Version Errata Note: Earlier text in the GitHub README reported DeepSeek-R1 at `+13.46% / -8% MD`, corresponding to the shorter live window in arXiv v1; arXiv v2 [ICML 2026] Table 4 extends the window through 2026.03.30, exposing the full return-vs-drawdown divergence.)*

Key insight: **Offline leaderboard dominance does not translate into live trading profits**. The #1 offline model, `GPT-5` (61.5%), suffers the worst live PAA loss (-13.80%, ending at \$8,620), whereas `DeepSeek-R1` (only 41.5% offline zero-shot) delivers +47.34% return—yet endures a catastrophic **-53%** maximum drawdown, exposing systemic weaknesses in dynamic position sizing and risk control across LLMs. Every commercial LLM other than DeepSeek-R1 trails even the naive moving-average crossover `MA5-MA20` (-1.61%) and passive index `SPY` (\$10,632).

## 4. Expert Deep Error Analysis, Case Studies & Methodological Limitations

The 6 senior financial institute experts involved in quality control conducted a manual business-domain dissection of **500 randomly sampled errors per representative model** (Section 6 & Appendix C–D), distilling 5 core failure modes:

1. **Financial Semantic Deviation (FSD)**: Grabbing surface lexical relevance while missing supply-chain logic and true pricing drivers. Case study (Figure 17): When analyzing the sharp surge of Insta360 (Arashi Vision) on July 1, 2025, models latched onto semiconductor equipment/materials news solely because "both belong to the tech sector," while ignoring true pricing catalysts such as "#1 global market share in panoramic cameras," "high overseas revenue paired with RMB appreciation," and "Shenzhen R&D center construction."
2. **Long-Term Business Logic Discontinuity**: Distorted weighting across multi-report comparisons and long policy-transmission chains. Case study (Figure 18): Over-weighting "modest profitability and active dividends" for Company C while overlooking core risks, while exaggerating short-term "revenue pressure" for Company D and ignoring its core competitive moat.
3. **Multivariate Integrated Analysis Deviation (MIAD)**: Inability to reconcile conflicting multi-source signals. Case study (Figure 19): When estimating sentiment for a trend-following investor, models misread strategic portfolio-rebalancing queries as panic over holdings, over-weighted historical impairment provisions and minor unrealized losses in Ruichen Environmental Protection, and severely under-weighted the positive buffer of the broader index breaking above 4,000 points. This is the #1 Zero-Shot error mode for `GPT-5`, `Gemini-3`, `Doubao-Seed-1.6`, and `Qwen3-235B`.
4. **High-Precision Computational Distortion (HCD)**: Failing not only on arithmetic, but on financial accounting definitions. Case study (Figure 20): When computing the 2022–2024 CAGR for Canadian Solar, models erroneously flagged 2023 net income attributable to shareholders—which simply required unit conversion—as "anomalous/invalid data" and confused time-span conventions. This stands out as a major weakness for `Grok-4` and `Claude-Sonnet-4`.
5. **Financial Time-Series Logical Disorder**: Reversing causal direction and introducing out-of-context assumptions. Case study (Figure 21): Mistaking macro market performance as the cause of "algorithmic technological breakthroughs," inverting the true causal chain of "technological breakthrough -> application platform/performance upgrade -> market performance."

**Unpacking the Mechanism Behind CoT Degradation (Figure 4 & Appendix D.2)**: Under Zero-Shot, frontier models fail primarily due to MIAD and HCD; switching to CoT shifts the dominant error modes sharply toward **FSD and outright hallucination**. Appendix D.2 documents concrete degradation traces from `Claude-Sonnet-4`: on Baida Group's limit-up attribution (AIT, Figure 23), the model fabricates nonexistent `Content 10` and `Content 11` passages mid-reasoning; on Shenzhen A-share multi-turn stock-screening alignment (FMP, Figure 24), it hallucinates entirely fabricated conversation turns mentioning "bullish moving-average alignment, 533 stocks, KDJ indicators, Cotti Coffee supply chain, and defense and consumer stocks."

**Known Limitations of the Methodology & Dataset**:
- **Single-Turn QA Still Dominates**: Outside PAA, all 8 offline tasks and SPP follow a single input-output paradigm, without multi-step tool use, external database querying, or multi-file financial research report generation.
- **Opaque Offline Quality Control**: The exact filtering rules, retention rates, and inter-annotator agreement statistics (e.g., expert Kappa) for the three-stage manual pipeline are undisclosed due to business privacy, making independent reproduction of the curation pipeline difficult.
- **Cross-Market Asymmetry & Format Fragility**: FRA covers only Chinese A-shares; Appendix D.1 reveals cases where `Grok-4` gets all reasoning and numerical calculations completely right on CI yet receives zero credit due to final output format violations; additionally, the dataset is released under `CC BY-NC 4.0` for non-commercial research only.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Replace Sanitized Synthetic Items with Production-Log Clustering and Fidelity-Preserving Noise

- **Paper Anchor**: BizFinBench.v2 demonstrates that domain-specialized financial LLMs (`Dianjin-R1`, `FinX1`, `Fin-R1`) trail parameter-matched general models by 5–10 percentage points on real business distributions—precisely because legacy benchmarks and domain SFT corpora over-rely on sanitized synthetic questions and exam items, missing the typos, redundant heterogeneous news feeds, and 10K–20K token contexts pervasive in live logs.
- **Actionable Practice**: When constructing vertical-domain benchmarks (finance, office productivity, DevOps, retrieval), prioritize **clustering real user demand logs** to extract task distributions (explicitly stratified by user persona, e.g., novice / expert / institutional). After de-identification and compliance scrubbing, **enforce a "fidelity noise quota"**—deliberately retaining non-fatal typos, colloquial coreferences, mixed timestamps, and production-realistic context volumes (full financial filings, long multi-turn threads) instead of scrubbing prompts into textbook prose.
- **Boundaries & Pitfalls**: Preserving realistic business noise must never cross into semantic ambiguity or corrupted ground truth. Like BizFinBench.v2, deploy two-tier human gatekeeping (frontline practitioners curating realistic noise + senior experts cross-auditing ground truth) so noise challenges the reasoning path **without compromising answer uniqueness or verifiability**—and disclose sampling statistics and funnel retention rates upon open release to avoid this paper's privacy-induced opacity.

### 2. Standardize Distractor Injection, Unanswerable Items, and Mirrored Reverse Tasks for High Discrimination

- **Paper Anchor**: FQC mixes irrelevant formulas and unrelated financial data while deliberately making a share of items unanswerable, driving small models near zero (`Qwen2.5-7B` at 0.8%, `InternLM2.5-20B` at 0.2%) while human experts maintain 100%; AIT, FMP, and FDD pair forward lookup ("find relevant/accurate items") with reverse exclusion ("find irrelevant/clearly erroneous items") to break surface keyword-matching shortcuts.
- **Actionable Practice**: When building extraction, quantitative computation, or evidence-verification datasets, institutionalize three negative construction operators: (1) **in-distribution distractor injection**—sampling irrelevant formulas or paragraphs from the same entity or peer sector rather than injecting low-quality random noise; (2) **controlled quotas of unanswerable/abstention items** (e.g., 10%–20% missing a critical input or having incompatible metric definitions), paired with answerable items to penalize blanket refusal (cf. DeepSeek-R1's high-frequency zero-shot over-refusal here); and (3) **mirrored forward/reverse pairs** to verify genuine constraint comprehension rather than one-way positive recall.
- **Boundaries & Pitfalls**: If the boundary of "unanswerable" is vague, humans and models will diverge over "reasonable approximation vs. strictly unanswerable." State scope rules explicitly in the prompt (e.g., "rely solely on the provided material; output the specified abstention token if any required figure is missing") and verify near-100% independent human expert consensus on unanswerable items.

### 3. Parameterize Difficulty Ladders via Combinatorial Entity Scale to Resist Early Saturation

- **Paper Anchor**: ELR defines a 5-rung ladder over event counts (`4/5/6/7/8`), and FRA scales horizontal comparison across `2/3/4/5` complete corporate reports (pushing average input to 19,681 tokens), holding frontier models down to 54.1% on FRA while human experts remain at 96.0%.
- **Actionable Practice**: Rather than relying on subjective "Easy/Medium/Hard" tags for complex reasoning or multi-document synthesis, design **programmable combinatorial complexity knobs**—such as cross-document entity count $k$, causal chain hops $h$, multi-turn horizon $T$, or conflicting constraint count $m$. Keeping the task template fixed while parametrically dialing up $k/h/T$ both maps clean capability decay curves and allows low-cost derivation of harder v2/v3 subsets whenever frontier models approach saturation.
- **Boundaries & Pitfalls**: Every difficulty knob must be co-calibrated against **human expert degradation**. If scaling $k$ pushes domain experts into frequent error (e.g., sheer bloat making manual verification unreliable), the benchmark loses its yardstick; FRA succeeds precisely because it compresses models to 54% while humans still hit 96%.

### 4. Build an Explicit Microstructure Friction Layer for Live/Game-Theoretic Environments

- **Paper Anchor**: Rather than using a toy zero-slippage, zero-fee, instant-close-fill backtester, PAA models 20-day volatility and relative-volume-driven dynamic spreads, inverse-liquidity slippage, probabilistic fill rates, and two-sided commissions in Appendix E. That realism drops offline #1 `GPT-5` to a -13.80% live loss, exposing churn losses and risk-control breakdowns invisible under frictionless assumptions.
- **Actionable Practice**: Whenever constructing interactive benchmark environments for trading, supply-chain scheduling, ad bidding, resource orchestration, or embodied execution, **parameterize real physical/economic frictions directly inside the runtime matching layer** (latency, fees, partial fills, queue congestion, action failure rates, rollback costs), publish the exact mathematical equations and fixed parameters in environment documentation, and pair LLMs with **strong non-LLM domain baselines** (`EW_quarter`, `M_Top5`, `MA5-MA20`, `SPY`) to prevent the illusion of progress from comparing poor LLM agents only against each other.
- **Boundaries & Pitfalls**: Friction parameters must match realistic target-market magnitudes (excessive slippage makes every active strategy lose to buy-and-hold; negligible slippage collapses back into an idealized sandbox). Moreover, live-window evaluation is inherently confounded by market regimes (bull/bear/high-volatility), requiring synchronized fixed evaluation windows and ideally rolling multi-regime statistics to separate skill from luck.

### 5. Pair Windowed Online Snapshots with Continuous Live Rollouts—After Auditing the Irreducible Noise Floor

- **Paper Anchor**: Within RMD, BizFinBench.v2 splits real-time evaluation into two formats: SPP freezes a bounded time window (2025.11.05–12.24) into 4,049 items for main-table comparison, while PAA continuously advances in live time to generate an unbounded decision sequence. Yet SPP also exposes that human experts achieve only 32.3% (trailing two LLMs), signaling high irreducible noise in short-horizon daily price point prediction.
- **Actionable Practice**: For contamination-resistant dynamic benchmarks, adopt this hybrid release cadence of **"periodically frozen time-window snapshots + continuous live leaderboards"**—combining paper-grade reproducible comparisons with ongoing fresh data that defeats pretraining contamination.
- **Boundaries & Pitfalls**: Not every future-bound task makes a valid capability yardstick. Before deploying live forecasting items, Builders must measure the **irreducible noise floor and human expert ceiling**; when signal-to-noise is as low as single-day exact stock-price prediction (32.3% human accuracy), cap its weight in composite rankings or pivot toward higher-SNR operational targets such as conditional attribution, risk-limit adherence, and risk-adjusted multi-period performance (Sharpe, Sortino, Max Drawdown).

## References & Provenance

- **Source Collection Table**: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 1)
- **Paper (Accepted at ICML 2026 / arXiv v2)**: <https://arxiv.org/abs/2601.06401> (full review of `https://arxiv.org/html/2601.06401`, including Appendices A–E, Tables 1–6, and Figures 1–24)
- **Official Code Repository**: <https://github.com/HiThink-Research/BizFinBench.v2> (verified `README.md`, `config/offical/BizFinBench_v2_{cn,en}.yaml`, `utils/JsonPaser.py`, and all 8 `benchmark_code/BizFinBench.v2/eval_*.py` scripts)
- **Project Page**: <https://hithink-research.github.io/BizFinBench.v2/>
- **Hugging Face Dataset**: <https://huggingface.co/datasets/HiThink-Research/BizFinBench.v2> (CC BY-NC 4.0, research use only)
- **Verification Notes**: Earlier project-page text reflects v1 counts (29,578 items) and earlier README text reflects a shorter live PAA window (DeepSeek-R1 `+13.46% / -8% MD`); all main experimental numbers in this note strictly align with the latest arXiv v2 (ICML 2026) text and Tables 2–5, with the Section 5 prose slip swapping SA/SPP explicitly flagged against raw Table 2 values.
