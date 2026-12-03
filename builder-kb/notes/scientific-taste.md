---
title: AI Can Learn Scientific Taste
short_name: Scientific Taste (RLCF)
year: 2026
authors: Shanghai Innovation Institute, OpenMOSS Team & Fudan University (Jingqi Tong, Mingzhe Li, Hangcheng Li, Xinchi Chen, Jun Zhao, Xipeng Qiu et al.)
tags:
- Ground Truth & Reference Solutions
- Behavioral Probing & Filtering
- Multi-Agent & Experiment Orchestration
category: 20-auto-research
one_liner: Constructs taste supervision from large-scale same-subfield, contemporaneous citation pairs and multi-axis control sets, optimizing open-ended ideation via round-robin GRPO.
links:
  paper: https://arxiv.org/abs/2603.14473
  code: https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste
  blog: https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/
  dataset: https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste
---

# AI Can Learn Scientific Taste

**English** | [中文](./scientific-taste.zh.md)

> **Executive Summary**: This paper is a landmark empirical study in Auto-Research demonstrating that **scientific taste is both learnable and scalable**. Addressing two central bottlenecks—existing AI Scientists focus on execution ("how to do it") while lacking problem-selection intuition ("what is worth doing"), and open-ended research lacks both RLVR's objective ground truth and scalable RLHF labels that capture long-horizon community consensus—the authors propose **RLCF (Reinforcement Learning from Community Feedback)**, a three-stage paradigm. First, they construct **720,341** same-subcategory, contemporaneous citation-preference pairs (**SciJudgeBench**) from 2.1M arXiv papers. Second, they train a generative judge (**Scientific Judge**) via GRPO; the 30B variant reaches **82.7%** on the main benchmark, surpassing GPT-5.4 Thinking (81.6%) while generalizing consistently across time, disciplines, and ICLR/Altmetric/bioRxiv. Third, they use the lightweight 4B judge to drive **Comparison-Based GRPO (in-group round-robin win-rate reward)** for aligning an open-ended ideation generator (**Scientific Thinker**), boosting a 30B model's average win rate against frontier closed-source models (GPT-5.2, GLM-5, Gemini 3 Pro) from **30.3% / 27.8%** to **54.2% / 54.2%**. For benchmark Builders, its deconfounded pairwise data construction, min-cost-flow balanced sampling, and round-robin proposal filtering offer a systematic engineering blueprint for curating high-value open-ended tasks and datasets.

## Motivation & Formalizing "Scientific Taste"

Existing AI Scientist efforts concentrate primarily on **literature retrieval** (e.g., Deep Research, Search-R1) and **experimental execution** (e.g., MLE-bench, The AI Scientist-v2, Agent Laboratory)—essentially solving how to execute once a direction is given. However, human studies (Si et al., 2024) reveal that while LLMs can generate superficially novel ideas, they struggle to separate genuinely high-impact research breakthroughs from "novel yet trivial" ideas. Drawing on Hume's view that the joint verdict of qualified judges establishes the standard of taste and Kant's notion of *sensus communis*, the authors argue that scientific taste is not arbitrary subjective preference, but rather a consensus signal emerging organically from long-term community interaction and reuse—whose most representative observable proxy is **long-term citations**.

To render "taste" computable and trainable, the paper introduces a three-level mathematical formalization:

1. **Potential Impact**: Let $c_t(p)$ be the nonnegative random variable representing new citations accrued by paper $p$ in year $t$ after publication. Its cumulative expected impact is defined as:
   $$I(p) = \lim_{N \to \infty} \sum_{t=1}^{N} \mathbb{E}[c_t(p)]$$
   A subtle mathematical point is that for seminal foundational papers, the series $I(p)$ itself may diverge to $+\infty$. In Appendix D (Proposition 1), the authors prove rigorously that even when $I(p_a) = I(p_b) = +\infty$, as long as the finite-horizon difference sequence $\Delta_N = I_N(p_a) - I_N(p_b) = \sum_{t=1}^N (\mathbb{E}[c_t(p_a)] - \mathbb{E}[c_t(p_b)])$ has a limit in $\mathbb{R} \cup \{+\infty\}$ (for instance, when there exists a time $T$ after which $d_t \ge 0$), **the pairwise partial order $p_a \succ p_b \iff \lim_{N\to\infty}\Delta_N > 0$ remains strictly well-defined**. This proof fundamentally explains why, for modeling long-term open-ended value, **pairwise relative ordering is mathematically more robust than absolute scalar scoring**.
2. **Judgment Capability (`JudgeCap`)**: Given a distribution $\mathcal{D}$ over same-field, contemporaneous paper pairs and ground-truth preference label $y(p_a, p_b) = \mathbb{1}[I(p_a) > I(p_b)]$, the judgment capability of model $\theta$ is defined as expected pairwise accuracy:
   $$\textsc{JudgeCap}(\theta) = \mathbb{E}_{(p_a, p_b) \sim \mathcal{D}} \Big[\mathbb{1}\big[\textsc{Judge}_\theta(p_a, p_b) = y(p_a, p_b)\big]\Big]$$
3. **Ideation Capability (`ThinkerCap`)**: Given a seed reference paper $s \in \mathcal{S}$, model $\phi$ generates a follow-up research idea $\textsc{Thinker}_\phi(s)$, and its ideation capability is defined as the expected potential impact of the generated idea:
   $$\textsc{ThinkerCap}(\phi) = \mathbb{E}_{s \sim \mathcal{S}}\Big[I\big(\textsc{Thinker}_\phi(s)\big)\Big]$$

Unifying all three, an AI system with strong scientific taste must exhibit both high `JudgeCap` and high `ThinkerCap`. Positioning their training paradigm, the authors draw a sharp contrast among three regimes: **RLVR** relies on exact verifiable ground truth (math/code) and does not readily transfer to open-ended research ideation; **RLHF** relies on costly individual annotations that neither scale easily nor reflect multi-year community consensus; **RLCF (Reinforcement Learning from Community Feedback)** converts naturally emerging, large-scale community behavioral signals directly into scalable preference supervision.

## The RLCF Framework & Large-Scale Pairwise Data Engineering in SciJudgeBench

RLCF forms a three-stage closed loop—Community Preference Construction → Generative Judge Modeling → Comparison-Based Ideation Alignment:

```text
Stage 1: Community-Feedback Pairwise Construction (SciJudgeBench)
  2.9M full arXiv corpus ─▶ 2.3M with citations ─▶ 2.1M (through 2024) paper pool
      │  Same subcategory + proximate pub window + c_hi - c_lo >= 8 & rel diff >= 30%
      ▼
  720,341 training pairs (retaining ONLY Title + Abstract + Published Date)
      │
Stage 2: Preference Modeling (Scientific Judge, GRPO)
      ▼
  Input (Paper A, Paper B) ─▶ Sample G=8 rollouts: <think>reasoning</think><answer>A/B</answer>
      │  Binary reward r_i ∈ {0, 1}, MS-SWIFT GRPO (β=0.03, ε=0.20, ε_high=0.25)
      ▼
  Frozen generative judge SciJudge (e.g., SciJudge-Qwen3-4B / 30B)
      │
Stage 3: Open-Ended Ideation Alignment (Scientific Thinker, Comparison-Based GRPO)
      ▼
  Seed paper s (4,000 high-citation papers from Jan–Jul 2025) ─▶ Policy samples G=8 ideas {o_1,...,o_8}
      │  SciJudge runs in-group round-robin C(8,2)=28 pairwise comparisons ─▶ win-rate reward r_i ∈ [0, 1]
      ▼
  GRPO policy update (β=0.001, lr=5e-7) ─▶ SciThinker (4B / 30B)
```

From a dataset-construction (Builder) perspective, the data cleaning, threshold stratification, and balanced sampling engineering detailed in **Appendix A** is exceptionally instructive:

### 1. Training Data Funnel & Explicit Discipline Taxonomy
- **Source Pool Cleaning**: Metadata for **2.9M** arXiv papers was collected through December 7, 2025, of which **2.3M** had successfully retrieved citation counts. Papers published through the end of 2024 (**2.1M**) form the training pool (strictly isolated from the 2025 Temporal OOD test set). Each record exposes **only Title, Abstract, and Published Date** (omitting authors, affiliations, and full text) to prevent direct leakage of explicit prestige metadata.
- **Four-Discipline Mapping**: Based on primary arXiv category, papers are grouped into four top-level disciplines—`Computer Science` (39 subcategories), `Physics` (51 subcategories), `Mathematics` (30 subcategories), and **`Others`** (the authors explicitly clarify this is not a miscellaneous residual bucket, but an explicit aggregation of `Economics`, `EESS`, `Quantitative Biology`, `Quantitative Finance`, and `Statistics`, totaling 30 subcategories).
- **Pairing Thresholds & Natural Skew**: Within the same subcategory and proximate publication window, letting $c_{\mathrm{hi}}, c_{\mathrm{lo}}$ denote the higher and lower citation counts, pairs are kept only if the **absolute gap satisfies $c_{\mathrm{hi}} - c_{\mathrm{lo}} \ge 8$ and the relative gap satisfies $(c_{\mathrm{hi}} - c_{\mathrm{lo}})/c_{\mathrm{hi}} \ge 0.30$**. This yields **720,341 pairs** (1,440,682 pair-level paper entries; an individual paper may appear in multiple pairs rather than being globally deduplicated). The natural discipline distribution is heavily skewed: **Physics accounts for 598,426 pairs (83.1%)**, CS 75,530 (10.5%), Math 32,182 (4.5%), and Others 14,203 (2.0%).

### 2. Multi-Dimensional Evaluation Suites & Fine-Grained Deconfounded Control Sampling
To ensure test sets maintain both high signal-to-noise ratio (SNR) and immunity to shortcuts and leakage, the authors designed six distinct construction protocols tailored to specific validation goals:

| Test Subset | Size | Deduplication & Isolation Policy | Pairing Keys & SNR Thresholds | Balancing & Sampling Algorithm |
| :--- | :---: | :--- | :--- | :--- |
| **Main (In-Domain)** | 1,000 pairs (from 8,830-pair source pool) | Entire source pool is **strictly paper-level disjoint** from training pool | Same subcategory & period; stricter thresholds $c_{\mathrm{hi}}-c_{\mathrm{lo}} \ge 32$ and rel diff $\ge 50\%$ | **Largest-remainder method** aligns year/discipline quotas; **min-cost-flow** jointly balances year × discipline × answer to exact 500A/500B; deterministic hash selection within cells, monitoring top-2 subcategory pairs & citation-gap deciles |
| **Temporal OOD (2025)** | 904 pairs (1,808 unique papers) | Published in 2025, fully temporally isolated from training; based on 2026-07-22 NASA ADS snapshot; zero paper reuse | Same calendar month + identical ordered top-2 arXiv subcategories; rel diff $\ge 50\%$, absolute diff via **discipline-adaptive threshold grid** $\delta_g \in \{12,\dots,32\}$ (32 for CS/Physics, 12 for Math/Others) | Per-discipline caps (CS 300, Physics 300, Math 200 [104 realized], Others 200), month-balanced sampling with exact 452A/452B split |
| **ICLR Metric OOD** | 611 pairs (2017–2026) | Peer-reviewed submissions from the same year | Per year, drop bottom 50% by **mean reviewer confidence** and top 50% by **score variance**; keep only Top 10% vs. Bottom 10% by mean score (capped at 75 per side), median gap 6.1/10 | Split by median, shuffle each half, and pair one-to-one |
| **Altmetric Metric OOD** | 599 pairs (1,198 unique papers) | Drawn from the 8,830-pair main source pool (13,360/17,660 scored), zero global paper reuse | Same top-2 subcategories + same year; attention score abs diff $\ge 96$ and rel diff $\ge 50\%$ | Sequential non-reusing pairing, near-exact balance (300A/299B) |
| **Author & Institution Control** | 541 pairs (1,082 unique papers) | CSRankings faculty arXiv papers from 2015–2024 (excluding main-pool overlap) | **Same professor + same quarter + same top-2 subcategories**; NASA ADS citation diff $\ge 12$ and rel diff $\ge 50\%$ | **Maximum-cardinality non-overlapping matching**, 271A/270B |
| **Embedding Topic Control** | 245 pairs | Re-paired from main source pool, excluding pairs already present in the original pool | Same top-level discipline + same top-2 subcategories + same year; `Qwen3-Embedding-8B` title+abstract cosine similarity $\ge 0.70$ (median 0.749), citation diff $\ge 32$ (median 64) | Non-overlapping pairing, 123A/122B |
| **bioRxiv Biology OOD** | 160 pairs | Biology preprint server completely absent from training | Same biology sub-discipline; absolute citation diff $\ge 24$ and rel diff $\ge 75\%$ (median gap 134) | Same standard pairing protocol |

### 3. Seed Data Construction for Scientific Thinker
For Stage 3 ideation training, the authors select **high-citation 2025 papers** as seed inputs: the training split contains **4,000** seed papers from January–July 2025; evaluation is divided into an in-domain split (**200** contemporaneous papers) and a Temporal OOD split (**200** papers from August–December 2025). The prompt (Appendix C.1) instructs the model to brainstorm freely based on the seed paper's core ideas—without being restricted to the original task setting—by addressing limitations, transferring across domains, or formulating new problems, ultimately outputting a concise `Title:` and `Abstract:`.

## Training Mechanisms: Generative Judge & Comparison-Based GRPO for Ideation

### 1. Stage 2: GRPO Training of Scientific Judge
Models are trained for a single epoch (`epoch=1`) using GRPO under the MS-SWIFT framework. Unlike traditional black-box scalar reward models, Scientific Judge is trained as a **generative reasoning judge**: the prompt provides a fixed reference date (`Today is 2025-12-10`) along with each paper's publication date, title, and abstract, instructing the model to construct evaluation criteria and comparative reasoning inside `<think>...</think>` before emitting a single-letter verdict in `<answer>A/B</answer>`. Each prompt samples $G=8$ trajectories with a strict binary correctness reward $r_i \in \{0, 1\}$, group-normalized advantage $\hat{A}_i = (r_i - \operatorname{mean}(\mathbf{r}))/\operatorname{std}(\mathbf{r})$, asymmetric clipping ($\epsilon = 0.20, \epsilon_{\text{high}} = 0.25$), and KL regularization ($\beta = 0.03$). Training uses learning rate `8e-7` (cosine schedule, 5% warmup), effective batch size 128, max prompt length 2048, max completion length 4096, and `temp=1.0, top_p=0.85`. Compute scales with parameter count from 32 GPUs (1.5B) to 64 GPUs (3B–7B) and 128 H200-equivalent GPUs ($\ge 14\text{B}$) via DeepSpeed ZeRO-2/3 + vLLM.

### 2. Stage 3: Comparison-Based GRPO & In-Group Round-Robin Tournament
Open-ended research ideation has no unique ground-truth answer, and asking an RM to assign absolute scalar scores to single ideas readily suffers from scale drift and score collapse. The authors therefore propose **Comparison-Based GRPO**:
- Given seed paper $x$, the policy $\pi_\theta$ (initialized from `Qwen3-30B-A3B-Thinking-2507` and `Qwen3-4B-Thinking-2507`) samples $G=8$ candidate research ideas $\{o_1, \dots, o_G\}$;
- The frozen lightweight judge **`SciJudge-Qwen3-4B`** (notably, even training the 30B reasoning policy only requires the 4B judge!) runs a **full round-robin tournament** over all candidates in the group, totaling $\binom{8}{2}=28$ pairwise comparisons (with publication dates removed from the comparison prompt and an explicit assumption that both papers are published simultaneously);
- Each candidate's scalar reward is its in-group win rate:
  $$r_i = \frac{1}{G-1}\sum_{j \ne i} s(o_i, o_j), \qquad s(o_i, o_j) \in \{0, 1\}$$
- These win-rate rewards plug directly into the standard GRPO update (constant lr `5e-7`, warmup 0.1, batch 128, $\beta = 0.001$, max completion extended to `8192` to support deep thinking chains, `top_p=0.9`).

## Empirical Landscape: Scaling Laws, Cross-Axis Generalization & Ideation Evolution

### 1. Scientific Judge Main Benchmark & Temporal / Metric / Cross-Domain Generalization
All pairwise evaluations enforce **Position-Swap Consistency**: every pair is evaluated twice with A/B swapped, scoring 1 only if both orders yield consistent and correct verdicts. The table below summarizes performance across model families and frontier closed-source baselines (%):

| Model | CS | Math | Physics | Others | **Main Overall** | **2025 Temporal OOD (904 pairs)** | **CS-Only Generalization** | **ICLR (611 pairs)** | **Altmetric (599 pairs)** | **bioRxiv (160 pairs)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Qwen3-4B-Instruct | 58.1 | 71.1 | 51.8 | 55.8 | 58.1 | 64.7 | 58.1 | 65.3 | 70.5 | 53.1 |
| **SciJudge-Qwen3-4B** | 78.6 | 82.8 | 74.1 | 75.5 | **77.3 (+19.2)** | **80.9 (+16.2)** | **68.9 (+10.8)** | **79.4 (+14.1)** | **82.6 (+12.2)** | **56.3 (+3.1)** |
| Qwen3-30B-A3B-Instruct | 73.4 | 79.9 | 64.4 | 63.9 | 69.7 | 71.7 | 69.7 | 76.8 | 78.1 | 65.0 |
| **SciJudge-Qwen3-30B** | 83.5 | **89.7** | **81.2** | 77.4 | **82.7 (+13.0)** | **83.1 (+11.4)** | **76.4 (+6.7)** | **88.5 (+11.8)** | **86.3 (+8.2)** | **70.6 (+5.6)** |
| Qwen2.5-1.5B → SciJudge | 4.0→60.1 | 6.4→66.7 | 5.3→60.3 | 5.8→62.0 | 5.3→**61.9** | 23.3→**66.3** | 5.3→**55.2** | 1.6→**73.7** | 8.2→**63.1** | 5.0→**42.5** |
| Qwen2.5-3B → SciJudge | 22.2→73.4 | 36.3→80.4 | 27.1→70.6 | 28.4→68.3 | 28.0→**72.8** | 25.1→**65.9** | 28.0→**68.2** | 15.2→**78.4** | 28.0→**76.3** | 12.5→**55.0** |
| Qwen2.5-7B → SciJudge | 48.0→75.8 | 53.9→85.8 | 48.8→73.2 | 51.4→74.0 | 50.2→**76.6** | 47.1→**68.8** | 50.2→**72.2** | 46.6→**78.2** | 59.3→**79.0** | 36.3→**61.9** |
| Qwen2.5-14B → SciJudge | 53.2→80.2 | 70.1→86.8 | 56.2→77.1 | 55.8→77.4 | 58.2→**79.9** | 56.1→**72.5** | 58.2→**79.6** | 42.6→**85.4** | 67.1→**84.1** | 50.6→**64.4** |
| Qwen2.5-32B → SciJudge | 62.5→82.7 | 73.5→86.8 | 60.3→79.4 | 60.1→78.4 | 63.5→**81.5** | 59.3→**73.9** | 63.5→**81.8** | 58.4→**84.8** | 71.0→**83.0** | 46.9→**68.1** |
| Llama3.1-8B → SciJudge | 47.6→58.9 | 53.9→62.8 | 45.3→54.7 | 38.9→57.2 | 46.3→**57.9** | 45.5→**58.7** | 46.3→**55.5** | 46.6→**68.9** | 49.1→**64.9** | 28.8→**38.8** |
| **GPT-5.4 Thinking** | **87.5** | 84.8 | 77.4 | **78.4** | 81.6 | — | — | — | — | — |
| MiniMax-M3 / GLM-5.1 / DS-v3.2 Thinking | 86.7/84.3/73.0 | 83.8/80.9/76.0 | 72.9/68.8/63.2 | 72.6/75.0/65.4 | 78.5/76.4/68.7 | — | — | — | — | — |

The core quantitative laws are unambiguous:
- **Dual Data & Parameter Scaling**: Test accuracy improves approximately **log-linearly** with training data size; across Qwen2.5 from 1.5B to 32B, post-RLCF performance increases strictly monotonically (61.9% → 72.8% → 76.6% → 79.9% → 81.5%); **`SciJudge-Qwen3-30B` reaches 82.7% overall, outperforming GPT-5.4 Thinking (81.6%)**, with substantial leads in Math (+4.9 pp) and Physics (+3.8 pp).
- **Cross-Discipline Transfer Even Shows a "Less-Is-More" Effect**: Trained **solely on CS** (75,530 pairs, just ~10.5% of the full dataset), `SciJudge-Qwen2.5-32B` achieves **81.8%** overall across all four disciplines—actually edging out full-dataset training (81.5%)—with strong gains across unseen Math (87.3%), Physics (79.1%), and Others (78.9%). This indicates both that scientific taste contains strongly shared cross-disciplinary patterns and that the natural 83.1% Physics share in the full corpus is suboptimal as a training mixture.
- **Strong Anti-Memorization & Anti-Confounding Verification**: To address pretraining cutoff concerns, Appendix B.6 isolates a **September–December 2025 subset (194 pairs)** strictly post-dating Qwen3-2507's public release dates (2025-07-30 / 08-06). Both Qwen3-4B (68.6%→80.4%) and Qwen3-30B (69.6%→81.4%) gain **+11.9 pp**, showing virtually zero decay relative to January–July levels (80.9% / 83.4%). On both the Same-Professor/Institution Control (541 pairs) and High-Similarity Topic Control (245 pairs), gains hold robustly at **+8.3 to +11.8 pp**.
- **No Degradation on General Capabilities (Table 12)**: Across MMLU-Pro, GPQA, MATH, GSM8K, and SimpleQA, Qwen3-4B shifts by only −0.5 to +0.6 pp, and Qwen3-30B averages just −0.22 pp.

### 2. Scientific Thinker Ideation Alignment Results
Evaluation uses a three-model frontier ensemble (GPT-5.2-high, GLM-5, Gemini 3 Pro, `temp=0`, 50% randomized order swap, majority vote; this ensemble is first meta-validated on SciJudgeBench at **84.4%** accuracy):
- **RM Quality Governs the Ideation Ceiling (Figure 5)**: With `SciJudge-Qwen3-4B` as reward model, `SciThinker-30B / 4B` beat their base models at **81.5% / 76.5%** in-domain and **83.0% / 76.0%** on Temporal OOD. Swapping in the untrained base `Qwen3-4B-Instruct` as judge drops 30B win rates to **73.0%** in-domain and **70.5%** OOD (widening the OOD gap to 12.5 pp).
- **Head-to-Head Against Frontier Closed Models (Table 7)**:

| Policy Model | Eval Split | vs. GPT-5.2 | vs. GLM-5 | vs. Gemini 3 Pro | Avg Win Rate (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Qwen3-30B-A3B-Thinking (Base) | In-Domain (200) | 37.5 | 33.0 | 20.5 | 30.3 |
| **`SciThinker-30B`** | In-Domain (200) | **61.0 (+23.5)** | **58.5 (+25.5)** | **43.0 (+22.5)** | **54.2 (+23.9)** |
| Qwen3-30B-A3B-Thinking (Base) | Temporal OOD (200) | 36.0 | 29.5 | 18.0 | 27.8 |
| **`SciThinker-30B`** | Temporal OOD (200) | **59.0 (+23.0)** | **61.0 (+31.5)** | **42.5 (+24.5)** | **54.2 (+26.4)** |

## Qualitative Case Breakdown, Taste-Drift Risks & Methodological Boundaries

Close reading of the full reasoning traces in Appendices E and F reveals critical behavioral shifts and hidden pitfalls behind the headline numbers:

1. **A "Paradigm Shift" in Thinker Proposal Quality (Three Cases in Appendix E)**:
   - *Case 1 (Seed paper: `The Invisible Leash`)*: The base model proposes injecting synthetic high-entropy data during pretraining ("Distributional Priming") at prohibitive adoption cost; `SciThinker-30B` instead proposes **UG-VR**—adding an uncertainty-guided exploration bonus directly into existing RLVR training—low-friction, broadly reusable, and targeting the entropy–reward trade-off directly, winning unanimously across all three judges.
   - *Case 2 (Seed paper: `DianJin-R1`)*: The base model proposes a static Bayesian neural network for actively querying missing financial data; `SciThinker-30B` pivots to the more general **MarketFlow** (streaming market data + lightweight online GRPO with volatility-adaptive reward calibration).
   - *Case 3 (OOD Seed paper: `rStar2-Agent`)*: The base model proposes a conventional multi-agent collaborative delegation framework (CoRAG); `SciThinker-30B` pinpoints the fixed-toolset bottleneck and proposes a retraining-free dynamic tool-adaptation framework (**MetaAgent**).
2. **"Empirical Hallucination" in Abstract-Level Ideation & the Ideation–Execution Gap**: Because Thinker's output format is constrained to an academic paper's Title + Abstract, across all three cases the model fabricates complete empirical outcomes right inside the abstract (e.g., *"Across math, code, and scientific tasks, UG-VR achieves dual improvement..."*). Consequently, the current closed loop optimizes **research framing and directional promise** without connecting to real code execution or experimental verification—creating a latent risk of overfitting to grand paradigm narratives and trending buzzwords (such as "online GRPO").
3. **Implicit Brand Cues & Narrative Traps in Title+Abstract Inputs (Appendix F)**: Even after stripping author and affiliation fields, in cases such as `StructSense` vs `Gemini 2.5`, `GSPO` vs `Self-Foveate`, and `Jukebox` vs `Neural MOS`, `SciJudge-30B`'s chain of thought still explicitly extracts residual brand anchors from the abstract text (e.g., *"Gemini branding from Google DeepMind"*, *"tied to Qwen3"*, *"OpenAI's reputation"*, *"jukebox.openai.com"*) as evidence of high citation potential. Meanwhile, in the `OpenCIL` vs `YOLOv11 Overview` failure case, the 4B model flips under position swapping, while the 30B model is order-consistent yet constructs a polished, erroneous narrative (overweighting "new benchmark + published 3 months earlier" while underestimating the viral draw of the YOLO ecosystem brand).
4. **Scope Boundaries**: Citation signals inherently carry delayed-recognition ("sleeping beauty") lag and community bandwagon bias; reading only titles and abstracts cannot audit mathematical errors, fabricated experiments, or engineering feasibility; discipline granularity remains coarse; and downstream experimental success rates of generated ideas remain unverified.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Solve Open-Ended Ground-Truth Scarcity with "Natural Community Partial Orders + Multi-Axis Stratified Matching"
- **Paper Anchor**: Appendix D proves that absolute long-term value may diverge or defy calibration while pairwise partial orders under matched conditions remain strictly well-defined; Stage 1 turns 2.1M arXiv papers' natural citations into 720K same-subcategory, contemporaneous preference pairs without costly absolute human scoring.
- **Builder Action**: When constructing open-ended benchmarks (research ideation, product/system architecture design, financial/legal analysis) or training a "problem-quality filter," avoid forcing domain experts to assign absolute 1–10 scores to individual items or answers. Instead, harvest **long-horizon community or production feedback signals** that accrue organically (real PR merges/rollbacks, citations, open-source package downloads, ticket reopen rates, historical benchmark adoption) and construct pairwise supervision using **"same domain + same cohort + dual-threshold gap (absolute + relative)"**.
- **Boundaries & Pitfalls**: Organic community signals inevitably exhibit severe long-tail skew across domains (e.g., Physics is 83.1% of SciJudgeBench, yet CS-only training beat full-data training on Qwen2.5-32B). Never mix multi-domain preference pools by raw natural volume; apply quota resampling or temperature smoothing by domain importance so a single high-volume discipline does not hijack the model's taste.

### 2. Enforce "Entity-Level Disjointness + Higher SNR Thresholds + Min-Cost-Flow Joint Balancing" for Train/Test Splits
- **Paper Anchor**: Rather than randomly splitting pairs, Appendix A.3.1 applies stricter SNR thresholds to the Main test source pool (citation diff $\ge 32$, rel diff $\ge 50\%$ vs. training $\ge 8, \ge 30\%$), enforces **strict paper-level disjointness** (preventing popular papers from leaking across train and test pairs), and uses **largest-remainder + min-cost-flow** to jointly match year × discipline × A/B answer balance (exact 500/500).
- **Builder Action**: Hard-code four mandatory release gates into any pairwise or comparative benchmark pipeline: (1) **Entity-level deduplicated isolation** (connected-component or document-level mutual exclusion so no source paper, repo, or document straddles train and test); (2) **Asymmetric SNR thresholds** (looser in training for scale, stricter in evaluation for low-noise separability); (3) **Multi-axis joint balanced sampling** (integer programming or min-cost-flow aligning difficulty, year, domain, and label position, accompanied by decile diagnostics); and (4) **Category-adaptive threshold grids** (mirroring Temporal OOD's $\delta_g$ search so niche or lower-volume categories are not wiped out by a uniform high cutoff).
- **Boundaries & Pitfalls**: Raising test thresholds improves SNR but can skew the benchmark toward easy extreme-gap pairs (e.g., ICLR retains only Top 10% vs. Bottom 10%). When publishing a high-discrimination benchmark, also log and report difficulty slices across **citation-gap (or signal-gap) deciles** so fine-grained mid-range discrimination is not masked by extreme pairs.

### 3. Filter High-Value Proposals in Auto-Problem Generation via "Lightweight Specialist Judge + In-Group Round-Robin"
- **Paper Anchor**: Stage 3 demonstrates that a calibrated **4B** generative judge (`SciJudge-Qwen3-4B`) running $G=8$ in-group round-robin tournaments ($\binom{8}{2}=28$ pairwise comparisons) aligns a 30B reasoning policy to beat GPT-5.2 and GLM-5 (average win rate leaping from 30.3% to 54.2%), dramatically outperforming an uncalibrated base judge of identical size (83.0% vs. 70.5% OOD win rate).
- **Builder Action**: In automated problem-generation pipelines (where a generator proposes $G$ candidate task ideas from a seed document, repo, or log), replace high-variance pointwise scoring prompts in the **proposal-selection layer** with **in-group round-robin win-rate ranking** (or Swiss-system approximations). Distill accumulated "good-problem vs. bad-problem" pairwise preferences into a **4B–8B specialist selection judge** to guide much larger problem generators online at low cost—highly complementary to the data-value curation approach in [Data Taste / DatumWell](./data-taste-datumwell.md).
- **Boundaries & Pitfalls**: Full round-robin scales as $O(G^2)$, becoming expensive once candidate pools exceed $G > 16$. Run semantic deduplication and rule-based pre-filtering first, then execute round-robin on Top-$K$ survivors or use Elo/Swiss-system pairing. Continuously monitor **length bias and buzzword inflation** so tournament rewards do not push generators toward flashy framing devoid of hard technical constraints.

### 4. Guard Against "Brand Cue Leakage" in Plain Text by Running Two-Stage Entity Sanitization
- **Paper Anchor**: Appendix F shows that even when explicit author and institution metadata are stripped, leaving model brand names, institutional URLs, or iconic ecosystem tags (`Gemini`, `Qwen3`, `OpenAI`, `YOLOv11`) in titles or abstracts still triggers prestige shortcuts.
- **Builder Action**: Whenever building evaluation tasks or taste-training corpora from real papers, GitHub repositories, or production reports, enforce a **two-stage entity sanitization pipeline**: (1) structurally strip authors, affiliations, repository URLs, star counts, venues, and SOTA leaderboard references; (2) replace brand names and project codenames with anonymous placeholders (`Model-X`, `Framework-A`), while maintaining a dedicated "same-author/same-org + high-semantic-similarity" deconfounded audit slice to confirm the dataset measures intrinsic problem/method merit rather than reputation recall.
- **Boundaries & Pitfalls**: Over-sanitization can break technical context (e.g., removing dependency library names prevents judging ecosystem compatibility). Distinguish carefully between **prestige/attribution tokens** (organization names, commercial brands, personal names, GitHub URLs) and **technical fact tokens** (operators, architectures, mathematical concepts), anonymizing only the former.

### 5. Decouple and Compose "Ideation Taste (Thinker)" with "Executable Sandbox Verification" to Close the Ideation–Execution Gap
- **Paper Anchor**: The paper's primary limitation is that Thinker stops at abstract-level hypothesis generation without real execution feedback (*ideation–execution gap*); yet architecturally, it supplies precisely the upstream "direction selection" layer missing from verifiable sandbox pipelines.
- **Builder Action**: Design end-to-end automated research or self-evolving benchmark systems as a **dual-loop architecture**: (1) an **upstream taste-proposal loop** (borrowing Comparison-Based GRPO and round-robin judges) selects low-friction, broadly applicable task directions targeting genuine bottlenecks from massive seed corpora; (2) a **downstream executable verification loop** (combining sandbox construction and execution verification from [AutoAutoResearch](./autoautoresearch.md), [Recursive Automated AI Research](./recursive-automated-ai-research.md), and [EnvOpt](./envopt.md)) turns proposals into runnable environments, reference solutions, and test suites, then feeds **actual execution pass rates, discrimination power, and reproduction cost** back to the upstream judge—upgrading "community citation taste" into **dual-constrained executable + high-value taste**.
- **Boundaries & Pitfalls**: Never admit polished Thinker abstracts directly into a benchmark bank without executable validation and adversarial probing; unverified open-ended ideas readily hide flawed premises, infeasible assumptions, or hallucinated experimental claims.

## References & Provenance

- **Original Collection Entry**: [`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md) (Item 1)
- **Authors & Affiliations**: Jingqi Tong, Mingzhe Li, Hangcheng Li, Yongzhuo Yang, Yurong Mou, Xinchi Chen, Jun Zhao, Ning Ding, Xuanjing Huang, Yu-Gang Jiang, Xipeng Qiu et al. (Shanghai Innovation Institute, OpenMOSS Team, Fudan University, Tsinghua University, Central South University)
- **Primary Sources**:
  - Paper: [arXiv:2603.14473 (v3, 2026-08-19)](https://arxiv.org/abs/2603.14473)
  - Code Repository: [tongjingqi/AI-Can-Learn-Scientific-Taste](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste) (Apache-2.0)
  - Datasets & Models: [Hugging Face Collection](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)
  - Project Page & Demo: [Project Page](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [Paperank Live Demo](https://paperank.open-moss.com/)
- **Verification Scope**: Full-text review of `arXiv:2603.14473v3` HTML source (Sections 1–6 and Appendices A–F: dataset construction details, min-cost-flow balancing, release-time robustness, divergent-series partial-order proof, and full Thinker/Judge case studies), cross-checked against the official GitHub README and project website.
