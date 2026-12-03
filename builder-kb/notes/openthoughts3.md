---
title: "OpenThoughts: Data Recipes for Reasoning Models"
short_name: OpenThoughts3
year: 2025
authors: Bespoke Labs, DataComp, Stanford, UW, UC Berkeley, UT Austin, JSC, LAION et al. (Etash Guha, Ryan Marten, Sedrick Keh, Negin Raoof, Georgios Smyrnis, Alexandros G. Dimakis, Ludwig Schmidt et al.)
tags:
  - Automated Synthesis Loops
  - Behavioral Probing & Filtering
  - Difficulty & Anti-Saturation
category: 21-data-synthesis
one_liner: Over 1,000 controlled ablations distill a minimalist reasoning data recipe scaled via 16x QwQ-32B sampling into the 1.2M open dataset.
links:
  paper: https://arxiv.org/abs/2506.04178
  code: https://github.com/open-thoughts/open-thoughts
  dataset: https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
  blog: https://www.open-thoughts.ai/blog/ot3
---

# OpenThoughts: Data Recipes for Reasoning Models

**English** | [中文](./openthoughts3.zh.md)

> **Executive Summary**: A systematic study of frontier reasoning-data synthesis jointly released by Bespoke Labs and the DataComp community alongside Stanford, UW, UC Berkeley, UT Austin, JSC, and LAION. Addressing the longstanding opacity of SFT data recipes behind SOTA reasoning models (such as DeepSeek-R1-Distill and Nemotron) and the community's reliance on intuition-driven pipeline patching, the team conducted **1,000+ strictly volume-controlled experiments** across Math, Code, and Science over six pipeline stages—"**question sourcing → source mixing → question filtering → deduplication & multi-sampling → answer verification filtering → teacher model selection**" (each generating a fixed $31{,}600$ examples to fine-tune `Qwen2.5-7B-Instruct`). The resulting minimalist yet counterintuitive recipe was scaled into **OpenThoughts3-1.2M** (850K Math / 250K Code / 100K Science, built via $16\times$ `QwQ-32B` sampling over 75K curated seed questions while **skipping answer verification filtering**, released under Apache-2.0). Trained with pure SFT (no RL), **OpenThinker3-7B** scores **55.3%** average across 12 reasoning benchmarks, setting a new 7B/8B open-data SOTA—outperforming `DeepSeek-R1-Distill-Qwen-7B` by **+15.3 / +17.2 / +17.7 / +20.5 pp** on strictly sealed **AIME 2025 (53.3%)**, **LiveCodeBench 06/24–01/25 (51.7%)**, **HMMT 02/25 (42.7%)**, and **GPQA Diamond (53.7%)**, and surpassing RL-trained `Nemotron-Nano-8B` (53.2%) and `AceReason-7B` (52.9%).

## 1. Motivation, Four-Generation Evolution & Controlled Experimental Testbed

DeepSeek-R1 and o3 demonstrated that SFT alone on long chain-of-thought (`<think>...</think>`) trajectories can elicit strong reasoning in small-to-medium models. Yet early open reproductions (Sky-T1, s1, LIMO, OpenR1), constrained by annotation and compute budgets, probed only tiny slices of the design space and inherited unverified heuristics—assuming that mixing more sources is always better, higher-ranked teachers always distill better, and verifier filtering is mandatory. Across four generations, the OpenThoughts team systematically pushed the open SFT reasoning frontier (Table 2):

| Generation / Representative 7B Model | Core Data Assets & Recipe Evolution | AIME24 | AIME25 | GPQA-D | LCB 05/23–05/24 |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Bespoke-Stratos-7B** | 17K, reusing Sky-T1 questions + DeepSeek-R1 annotation + GPT-4o-mini verification | 14.3 | 12.7 | 31.8 | 27.4 |
| **OpenThinker-7B** | 114K (89K Math / 20K Code / 4K Sci / 1K Puzzles) + R1 annotation + LLM/unit-test verification | 29.3 | 25.3 | 44.1 | 38.8 |
| **OpenThinker2-7B** | 1M (600K verified OpenR1-Math + 200K unverified + 26-source sweep selection) | 60.7 | 38.7 | 47.0 | 56.3 |
| **OpenThinker3-7B** | **1.2M (1,000+ ablations finalized + QwQ-32B 16× sampling + zero verification filtering)** | **69.0** | **53.3** | **53.7** | **64.5** |

To quantify each data operator's causal impact under a disciplined budget, the team built a standardized **volume-controlled sequential ablation testbed** (Section 4 & Appendices D–F):
- **Log-Midpoint Volume-Controlled Grid**: Every ablation locks dataset size at **$31{,}600$ examples** (the logarithmic midpoint between 10K and 100K, $10^{4.5}\approx 31{,}600$), keeping DeepSeek-R1 API annotation cost per run to roughly **\$300** and striking an optimal balance between statistical signal-to-noise ratio and thousand-run exploratory throughput;
- **Four-Tier Adaptive Training Hyperparameters (`LLaMA-Factory` + DeepSpeed ZeRO-3, Table 9)**: Every run uses cosine decay, warmup `0.1`, weight decay `0`, AdamW ($\beta_1=0.9, \beta_2=0.999$), and the `<think>...</think>` template (Appendix D.4 confirms parity with complex SkyT1 delimiters), switching across four presets by dataset scale to ensure adequate gradient steps:

| Preset Tier | Dataset Scale | Learning Rate | Global Batch Size | Epochs | Sequence Packing | Engineering Rationale (Appendices D.2–D.3) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Micro** | `< 1K` | `1e-5` | 32 | 13 | No | Prevents under-training from too few optimizer steps on tiny sets |
| **Small** | `1K – 3.16K` | `2e-5` | 96 | 7 | No | Same rationale; preserves per-sample gradient fidelity |
| **Medium** | `3.16K – 31.6K` | `4e-5` | 128 | 5 | No | Primary configuration for 1,000+ controlled ablations |
| **Large** | `> 31.6K` | `8e-5` | 512 | 5 | **Yes (greedy packing)** | Packs short sequences without truncating long CoTs; Table 10 confirms no accuracy drop |

- **Strict Dev/Held-Out Separation + Dual-Criteria Decontamination**: Every stage decision is selected by average performance across **8 development benchmarks** (Math: AIME24 / AMC23 / MATH500; Code: CodeElo / CodeForces / LCB 05/23–05/24; Science: GPQA-D / JEEBench), while **4 held-out benchmarks** (AIME25, HMMT 02/25, HLE text multiple-choice 512 items, LCB 06/24–01/25) remain completely sealed until the final 1.2M model finishes training. All pipelines enforce `Indel ≥ 75% ∨ Qwen2 13-gram` decontamination (achieving 99.6% recall and 1.4% false-positive deletion on a 6,092-sample calibration testbed).

## 2. Six-Stage Data Synthesis Pipeline & Five Counterintuitive Core Findings

OpenThoughts3 locks in winning strategies greedily stage by stage and scales the finalized combination into the **OpenThoughts3-1.2M** production funnel (verified against Paper Fig. 4, the Hugging Face dataset card, and live `open-thoughts/OpenThoughts3-1.2M` shards):

```text
[Stages 1–2: Top 1–2 Sources]     [Stage 3: LLM Question Filter]     [Stage 4: Dedup + Subsample]    [Stages 5–6: Unfiltered 16x Teacher]
┌──────────────────────────────┐  ┌───────────────────────────────┐  ┌────────────────────────────┐  ┌────────────────────────────────────┐
│ Math (Top-1, scaled to ~3M): │  │ GPT-4.1-mini response-length  │  │ Exact Dedup + Subsample    │  │ QwQ-32B 16x sampling (no filter)   │
│  openmath-2-math             │─▶│   → keep longest Top 180K     │─▶│   → 53,125 questions       │─▶│   → 850,000 Math examples          │
├──────────────────────────────┤  ├───────────────────────────────┤  ├────────────────────────────┤  ├────────────────────────────────────┤
│ Code (Top-2):                │  │ GPT-4o-mini ICPC 1–10 rubric  │  │ No Dedup + Subsample       │  │ QwQ-32B 16x sampling (no filter)   │
│  OpenCodeReasoning +         │─▶│ difficulty filter (keep 6–10) │─▶│   → 15,625 questions       │─▶│   → 250,000 Code examples          │
│  StackExchange-CodeGolf      │  │   → keep Top 60K              │  │                            │  │                                    │
├──────────────────────────────┤  ├───────────────────────────────┤  ├────────────────────────────┤  ├────────────────────────────────────┤
│ Science (Top-2):             │  │ GPT-4.1-mini response-length  │  │ Exact Dedup + Subsample    │  │ QwQ-32B 16x sampling (no filter)   │
│  StackExchange-Physics +     │─▶│   → keep longest Top 60K      │─▶│   → 6,250 questions        │─▶│   → 100,000 Science examples       │
│  OrganicChemistry PDF pipe   │  │                               │  │                            │  │                                    │
└──────────────────────────────┘  └───────────────────────────────┘  └────────────────────────────┘  └────────────────────────────────────┘
                                                                      Total 75,000 seed questions ──▶ Final OpenThoughts3-1.2M (59.8 GB)
```

### 2.1 Question Sourcing & Mixing: Narrow High-Quality Sources Beat Multi-Source Mixes, and Web Corpora Lack Long Reasoning Chains (Section 4.1–4.2 & Appendices P, R.1, S.1–S.2)

The team systematically benchmarked **62 question sources** (27 Code / 21 Math / 14 Science spanning fully synthetic, semi-synthetic, and human-authored pools, each uniformly annotated with 31.6K DeepSeek-R1 responses), revealing massive top-to-bottom dispersion (Tables 3 & 32–34):

| Domain | Top-2 Winning Sources (8-Bench Avg / In-Domain Avg) | Synthesis Form & Typical Construction Method | Bottom-Ranked Source (Avg / Gap) |
| :--- | :--- | :--- | :--- |
| **Code** | ① `StackExchange-CodeGolf` (**38.8** / 25.3)<br>② `nvidia/OpenCodeReasoning` (**38.4** / 27.5) | Human minimalist coding puzzles + competitive programming synthetic suite (`KodCode-V1` 37.7 ranks third) | `sql-create-context` (21.6 / **-17.2 pp**) |
| **Math** | ① `ai2-adapt-dev/openmath-2-math` (**38.1** / 58.8)<br>② `AI-MO/NuminaMath-1.5` (**37.4** / 58.5) | Synthetic evolutionary math problems + scanned competition problems (`MathPile*` 36.2, `AutoMathText*` 35.7) | `Lap1official/Math*` (24.4 / **-13.7 pp**) |
| **Science** | ① `StackExchange-Physics` (**34.3** / 43.2)<br>② `OrganicChemistry-PDF*` (**34.0** / 45.3) | Human physics Q&A + **custom 5-step PDF extraction pipeline** (Gemini-2.0-Flash-Lite OCR → GPT-4o-mini extraction/rephrasing/dual structured boolean filters) | `AdapterOcean/biology` (21.9 / **-12.4 pp**) |

- **Falsifying Direct Web Mining of Long CoT (Appendix P)**: The authors trained a FastText classifier using OpenThoughts-114K trajectories as positives to mine long reasoning text from `DCLM-RefinedWeb` (CommonCrawl). Retrieved passages amounted only to short textbook examples (e.g., 10-line linear function steps), proving that public web corpora lack the extended self-reflective chains required by modern reasoning models and necessitating teacher synthesis;
- **Counterintuitive Finding 1 — Mixing More Sources Monotonically Degrades Performance (Tables 4 & 35–37)**: Uniform mixing ablations across Top $N\in\{1,2,4,8,16\}$ sources show that **all three domains peak at Top 1 or Top 2**—Code `Top 2 (41.3)` > `Top 1 (39.9)` > `Top 4 (38.6)` > `Top 8 (37.0)` > `Top 16 (36.4)` (**4.9 pp gap**); Math `Top 1 (37.6, Math 60.1)` decisively outperforms `Top 2 (34.3)` and `Top 16 (33.8)`; Science `Top 2 (33.7, Sci 44.8)` leads `Top 16 (30.8)`. The conclusion is unambiguous: **under a fixed sample budget, source purity far outweighs raw source-count diversity**.

### 2.2 Question Filtering: LLM Response Length & Difficulty Rubrics Dominate FastText / Embeddings (Section 4.3 & Appendices I.1, R.2, S.3)

Operating over million-scale candidate question pools, the team compared classical pretraining filters (256-dim bigram FastText classifiers, OpenAI `text-embedding-3-large` positive-minus-negative cosine scores) against three families of LLM filters (Tables 5 & 38–40):

| Question Filtering Strategy (8-Bench Avg / In-Domain Avg) | Math (Math Avg) | Code (Code Avg) | Science (Sci Avg) | Mechanism & Empirical Highlights |
| :--- | :---: | :---: | :---: | :--- |
| **Response Length (`GPT-4.1-mini`)** | **41.9** (**66.0**) | 40.5 (26.8) | **35.9** (**50.9**) | Prompts model to solve directly and keeps longest responses; wins Math & Science (+9.4 pp Math vs. Random) |
| **Response Length (`GPT-4.1-nano`)** | 39.4 (64.5) | 42.2 (26.6) | 35.6 (50.2) | Cheaper but slightly behind `4.1-mini` (stronger filter model beats weaker one) |
| **Difficulty-based (`GPT-4o-mini` 1–10)** | 35.5 (59.3) | **43.0** (27.7) | 33.5 (46.4) | Structured decoding anchored to ICPC/AoPS/Olympiad 1–10 rubrics; **wins Code** (keeps scores 6–10) |
| **AskLLM (`GPT-4o-mini` 1–100)** | 36.3 (58.1) | 41.6 (**28.8**) | 35.3 (47.2) | Scores relative similarity to good vs. bad question sets; consistently beats Random across all domains |
| **FastText (best pos/neg pairing)** | 35.6 (54.9) | 40.5 (26.3) | 35.1 (48.7) | Most pairings underperform Random; fails to capture deep reasoning complexity |
| **Embedding (`text-embedding-3-large`)** | 35.4 (57.0) | 36.9 (16.2) | 34.9 (48.4) | Collapses sharply on Code (-2.8 pp vs. Random) |
| **Random Selection (baseline)** | 35.2 (56.6) | 39.7 (28.6) | 33.8 (44.6) | Control baseline |

> *Engineering Pitfall Warning*: Table 39 reveals that `Response Length (GPT-4o-mini)` suffered a catastrophic collapse on Math (dropping to **6.8%**), likely because the weaker model entered degenerate verbose loops on noisy or malformed prompts; deploying length filtering in production requires anomaly checks and manual spot-auditing. Meanwhile, Appendix I.1 confirms that GPT-4o-mini's 1–10 difficulty ratings exhibit a strong monotonic negative correlation with DeepSeek-R1's empirical solve rate (>75% at difficulty 1 → <57% at difficulty 10).

### 2.3 Deduplication with 16× Multi-Sampling, Zero Answer Filtering & the "Weaker Leaderboard, Stronger Teacher" Reversal (Sections 4.4–4.6 & Appendices H.1–H.2, K, S.4–S.6)

1. **Deduplication × Multi-Sampling ($16\times$ Scaling Lever)**: Fuzzy deduplication is defined via LCS-normalized Indel similarity:
   $$\text{indel}_{\text{sim}}(s_1, s_2) = 100 \times \frac{\text{LCS}_{\text{length}}(s_1, s_2)}{\max(|s_1|, |s_2|)}$$
   Across the `{No, Exact, Fuzzy}` × `{1×, 4×, 16×}` 3×3 grid (holding total examples constant at 31.6K—meaning $16\times$ uses only $1{,}975$ unique questions!—Tables 6 & 41–43), fuzzy deduplication consistently trails, whereas **sampling 16 distinct trajectories per question matches or surpasses 1× sampling** (Science `Exact+16× = 36.2` > `No+1× = 35.5`; Code `No+16× = 41.3` > `No+1× = 39.8`; Math `Exact+16× = 40.1` trails `Exact+1× = 41.7` only marginally while providing a 16× expansion multiplier). Leveraging this finding, the team scaled **just 75,000 elite seed questions** into 1.2M examples.
2. **Counterintuitive Finding 3 — Answer Verification/Filtering Fails to Beat "No Filtering" Across the Board (Tables 7 & 44–46)**: Generating 63,200 responses and filtering down to 31,600 via GPT-4o-mini correctness judging, majority consensus over the final 1,000 characters, shortest/longest 8-of-16, FastText, non-English removal, long-paragraph removal, or Python code-tag filtering, **`No Filtering` (retaining all 63.2K) went undefeated across all three domains** (Math 41.9 > Random 41.6 > Majority 41.0 > GPT Verification 40.0; Code 42.2 ties FastText 42.3 > Majority 41.3 > GPT Verification 40.7; Science 38.3 > Longest 37.5 > GPT Verification 35.6). Appendix H.1 further shows that `HF Math-Verify` filtering (pruning OT-114K to 83K) crashes AIME25 (44.0 → 22.7), GPT-4o-mini synthesized unit tests lose across all three code benchmarks, deleting unverifiable proof questions drops overall score by 2.5 pp, and reveals a **student-scale phase transition (Table 15)**: on OT-114K, verification filtering **hurts at 7B (unverified 45.0 > verified 41.9)** and turns positive only at **32B (verified 64.5 > unverified 62.1)**. OpenThoughts3-1.2M therefore cleanly drops answer filtering altogether.
3. **Counterintuitive Finding 4 — Weaker Leaderboard Models Can Be Stronger Teachers (Tables 8, 29, 47–49)**: Although `DeepSeek-R1` outscores `QwQ-32B` on the 12-benchmark average (65.3 vs. 64.2, especially CodeElo +9.4, GPQA-D +8.7, and JEEBench +22.4), when distilling into `Qwen2.5-7B-Instruct`, **`QwQ-32B` wins decisively in every domain** (Math **44.2 vs. 41.6/40.6**, Math Avg 71.6 vs. 64.8/62.5; Code **44.2 vs. 42.3/38.0**; Science **39.1 vs. 35.9**). Appendix H.2 likewise shows `Claude 3.7 Sonnet (thinking)` trails R1 when distilling on S1K, Code, and Science. Strikingly, `OpenThinker3-7B` scores **72.4%** on JEEBench, surpassing its own teacher `QwQ-32B` (69.9%).

## 3. Scaling, Main Leaderboard Results & Four Production-Grade Boundaries

Scaling the winning recipe to **1.2M** (`QwQ-32B` annotation required **22,000 H100 GPU-h** on 16× GH200 nodes; a single full-parameter 7B fine-tune took **25,000 A100 GPU-h** on 512 A100s; full-suite evaluation required only 32 GH200 GPU-h), `OpenThinker3-7B` tops the open-data 7B/8B reasoning leaderboard (Table 1):

| Model (Open Data ✅/❌) | Method | Data Size | 12-Bench Avg | AIME24 | MATH500 | LCB v2 | GPQA-D | JEE | AIME25* | HMMT* | LCB v5* | HLE* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Qwen2.5-7B-Instruct` (base) | — | — | 24.0 | 15.0 | 70.8 | 36.2 | 24.6 | 33.9 | 8.0 | 2.0 | 16.3 | 12.7 |
| `DS-R1-Distill-Qwen-7B` ❌ | SFT | 800K | 42.9 | 51.3 | 88.0 | 48.7 | 33.2 | 50.4 | 38.0 | 25.0 | 34.5 | 12.4 |
| `AM-1.4M` (repro) ✅ | SFT | 1.4M | 42.1 | 28.3 | 87.4 | 54.5 | 48.3 | 61.1 | 28.7 | 19.0 | 40.3 | 9.5 |
| `OpenR1-Distill-7B` ✅ | SFT | 350K | 47.2 | 57.7 | 88.0 | 37.9 | **58.9** | 68.7 | 39.7 | 25.7 | 30.7 | 12.4 |
| `NemoNano-1M` (repro) ✅ | SFT | 1M | 47.3 | 55.0 | 86.8 | 58.0 | 52.9 | 61.0 | 41.3 | 24.7 | 42.2 | 2.1 |
| `Skywork-7B` ✅ | RL | 119K | 51.6 | 68.3 | 90.2 | 60.4 | 50.2 | 55.3 | 47.3 | 32.7 | 43.8 | 10.7 |
| `AceReason-7B` ✅ | RL | 57K | 52.9 | **71.0** | 89.8 | 60.5 | 52.9 | 64.3 | 50.7 | 33.3 | 44.3 | 10.9 |
| `Nemotron-Nano-8B` ✅ | SFT+RL | 3.9M | 53.2 | 62.0 | 89.4 | **68.0** | 52.9 | 70.7 | 48.0 | 26.7 | 50.9 | 12.0 |
| **`OpenThinker3-7B`** ✅ | **SFT** | **1.2M** | **55.3** | 69.0 | **90.0** | 64.5 | 53.7 | **72.4** | **53.3** | **42.7** | **51.7** | 10.2 |

> *Note: Benchmarks marked with `*` are the 4 strictly sealed Held-out suites; `LCB v2 = 05/23–05/24`, `LCB v5 = 06/24–01/25`. `OpenThinker3-7B`'s average also surpasses `gpt-4.1-mini` (53.0), `Grok-3` (50.7), and `gpt-4.1` (47.4) (Table 31), while still trailing frontier closed models `o3` (67.0) and `Gemini-2.5-Pro` (69.6).*

The paper's appendices expose four easily overlooked engineering and compliance boundaries:

| Reasoning-Chain Compression (12K Full `<think>` Subset, Table 22) | Avg Trace Length (Tokens) | AIME24 | MATH500 | GPQA-D | LCB v2 | 4-Bench Avg (Rel. Change) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline (full long CoT + self-reflection retained)** | **11,593** | **34.0** | **84.0** | **45.6** | **40.7** | **51.4** (—) |
| `Filter > 8192` (drop traces > 8K tokens) | 4,775 | 22.0 | 79.6 | 44.4 | 30.3 | 42.3 (**-17.6%**) |
| `Filter > 4096` (drop traces > 4K tokens) | 2,305 | 18.3 | 74.6 | 42.6 | 31.7 | 39.9 (**-22.3%**) |
| `Filter > 2048` (drop traces > 2K tokens) | 1,343 | 16.7 | 70.2 | 32.3 | 26.9 | 34.2 (**-33.3%**) |
| **`No Self-Reflection` (strip `wait` / `but wait` turns)** | **328** | **5.0** | **61.8** | **31.5** | **19.2** | **26.3 (-49.1%)** |

1. **Long Reasoning & Self-Reflection Cannot Be Hard-Pruned (Appendix H.3)**: As shown above, merely removing self-reflective backtracking collapses AIME24 from 34.0 to 5.0 and cuts the average nearly in half (**-49.1%**); even preserving self-reflection while filtering out longer traces triggers stepped degradation of -17.6% to -33.3%;
2. **Cross-Backbone Transfer Holds, but HLE Resists Scaling (Appendices G, G.1 & I.2)**: Fine-tuning `Llama-3.1-8B-Instruct` on a 100K subset delivers comparable gains (AMC23 `15.8 → 75.2` [+59.4], MATH500 `43.2 → 83.8` [+40.6], LCB `13.1 → 44.4` [+31.3], Table 14). However, scaling to 1M saturates AMC23/MATH500, **HLE barely responds to scale (stalling at ~10%)**, and LCB exhibits a brief dip at 100K (breakdown shows medium/hard items rise monotonically while the dip stems solely from easy items);
3. **Cross-Domain Transfer Mirage (Appendix H.5, Table 24)**: Two code subsets differing by 10.6 pp on science GPQA-D in isolation (47.3 vs. 36.7) converge to an identical **52.7 vs. 52.7** once in-domain science data is mixed in—demonstrating that selecting single-domain recipes by all-domain average can be misled by illusory cross-domain gains that evaporate under joint training;
4. **Safety Degradation & Copyright Debt (Appendices L & Q)**: Pure reasoning SFT drives HarmBench harmful response rates from the base model's **14.5%** up to **55.5%** (OT1 36.8 → OT2 42.8 → OT3 55.5) while pushing XSTEST over-refusal to 5.6%. Meanwhile, Appendix Q explicitly discloses that the organic chemistry PDF extraction source includes multiple `all rights reserved` textbooks—requiring upstream license scrubbing before commercial deployment.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Build a "Log-Midpoint Volume-Controlled Grid + Sealed Held-Out Suite" Recipe Testbed

- **Paper Anchor**: OpenThoughts3 ran 1,000+ single-variable ablations at $N = 31{,}600$ (~\$300 annotation cost per run) with four scale-adaptive hyperparameter presets and non-truncating greedy packing, keeping 4 held-out benchmarks completely sealed until the final 1.2M run completed.
- **Actionable Builder Strategy**: Before launching any large-scale synthetic training set or automated task-generation loop, stand up a **"volume-controlled golden midpoint (10K–30K) single-variable matrix"** to lock down sourcing, mixing, filtering, sampling multiplicity, and teacher choice stage by stage while plotting a Fig. 3-style cumulative lift curve; physically sequester generalization benchmarks in a sealed Held-out list throughout recipe search.
- **Boundaries & Pitfalls**: Greedy sequential ablation assumes weak cross-stage coupling. As Table 15 (7B vs. 32B verification reversal) and Table 24 (vanishing cross-domain gains) demonstrate, **tightly coupled choices—especially verification filtering and multi-domain mix ratios—must be re-validated at the target student scale and in the full multi-domain mixture** rather than extrapolated blindly from 7B single-domain runs or into RL.

### 2. Adopt the Dual-Leverage "Narrow High-Quality Sources (Top 1–2) + 16× Multi-Trajectory Expansion" Paradigm

- **Paper Anchor**: Across all three domains, Top 4/8/16 multi-source blends consistently lost to Top 1–2 (by up to 4.9 pp on Code); conversely, applying 16× multi-sampling to just 75,000 elite seed questions scaled cleanly to 1.2M while matching or outperforming 1× sampling.
- **Actionable Builder Strategy**: When building reasoning datasets, invest first in **source signal-to-noise auditing** (see [DatumWell Data Taste](./data-taste-datumwell.md)), ruthlessly cutting mid- and long-tail sources that dilute average quality to concentrate on the Top 1–2 master pools; then use high-temperature multi-sampling ($4\times\text{–}16\times$) to exploit **solution-path diversity** past the scarcity ceiling of high-grade unique prompts.
- **Boundaries & Pitfalls**: This lever is tailored to **multi-path complex reasoning SFT**. When building **evaluation benchmarks** (where duplicate stems are forbidden) or **interactive SWE environments** (such as [SWE-Gym](./swe-gym.md) / [SWE-smith](./swe-smith.md)), repeated sampling of the same prompt lets easy tasks dominate—requiring inverse Per-Instance Capping (cap 2–3) and repository-diversity floors.

### 3. Replace FastText / Embedding Filters with "Strong Lightweight LLM Response Length + Structured Difficulty Rubrics"

- **Paper Anchor**: Across 30+ filtering ablations in three domains, FastText and `text-embedding-3-large` broadly failed; `GPT-4.1-mini` response length topped Math (+9.4 pp Math Avg) and Science, while `GPT-4o-mini` structured 1–10 ICPC difficulty scoring won Code (retaining 6–10, 43.0 vs. 39.7 Random).
- **Actionable Builder Strategy**: Deploy dual-track LLM behavioral probes across million-scale raw question funnels: (1) for derivation-heavy math/science problems, have a cost-efficient strong model attempt solutions and retain high-reasoning-density items by **response length**; (2) for algorithmic/coding tasks, filter trivial items with exemplar-anchored **1–10 structured-decoding rubrics** and calibrate difficulty monotonicity against empirical teacher solve rates (replicating Fig. 11).
- **Boundaries & Pitfalls**: Guard rigorously against the Table 39 failure where `GPT-4o-mini` length filtering collapsed Math accuracy to **6.8%**—always pair length filters with **upper length caps, N-gram repetition blockers, and Top-100 manual spot checks** to verify long outputs reflect genuine reasoning depth rather than degenerate loops or prompt garbage.

### 4. Select Teachers by Empirical Student Distillation, and Never Hard-Prune Long Self-Reflection Traces During SFT

- **Paper Anchor**: `QwQ-32B` trailed `DeepSeek-R1` on standalone leaderboards (-22.4 pp on JEEBench) yet beat R1 across all three domains when distilled into `Qwen2.5-7B-Instruct`; stripping self-reflection markers or dropping traces over 2K–8K tokens caused -17.6% to -49.1% relative collapses (Table 22).
- **Actionable Builder Strategy**: **Never pick a synthesis teacher solely from raw leaderboard scores**—run empirical 10K–30K controlled distillation bake-offs across 2–3 candidate teachers (prioritizing reasoning models sharing model-family/tokenizer affinity with the student). During SFT, **preserve full self-reflection, backtracking, and error-correction structures intact**, deferring length control and overthinking reduction to downstream RL.
- **Boundaries & Pitfalls**: `QwQ-32B`'s advantage for `Qwen2.5-7B` may partially reflect same-family distributional affinity; when switching to heterogeneous student backbones (e.g., Llama), rerun small-scale teacher comparisons and verify that teacher output formatting cleanly matches evaluation parsers (preventing missing-fence failures like `Phi-4-reasoning-plus`).

### 5. Proactively Govern Three Production Landmines: Cross-Domain Selection Drift, Safety Regression & Copyright Debt

- **Paper Anchor**: Table 24 showed cross-domain lift vanishing under multi-domain mixing; Table 30 revealed pure reasoning SFT nearly quadrupling HarmBench harmfulness to 55.5%; Appendix Q exposed `all rights reserved` textbooks entering PDF-extracted organic chemistry data.
- **Actionable Builder Strategy**: Lock three production red lines at project inception: (1) evaluate single-domain ablations primarily by **in-domain metrics**, finalizing mix ratios via joint multi-domain ablations; (2) blend 1%–5% high-quality safety-alignment trajectories containing `<think>` chains into the final reasoning SFT mix and run HarmBench + XSTEST dual gating every generation; (3) maintain a source-license allowlist ledger that blocks copyrighted textbooks before ingestion.
- **Boundaries & Pitfalls**: Over-weighting safety data can inflate over-refusal (XSTEST) or suppress long-thinking triggers; include safety mix ratios in controlled ablations and retain explicit safety reasoning chains to prevent stylistic mismatch.

## References & Provenance

- Source collection table: [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 9)
- Paper (arXiv:2506.04178): https://arxiv.org/abs/2506.04178
- Official code & 1,000+ ablation configs repository (Apache-2.0): https://github.com/open-thoughts/open-thoughts
- Hugging Face dataset (Apache-2.0): https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
- Official release blog: https://www.open-thoughts.ai/blog/ot3
- Verification scope: Directly read the full HTML text of arXiv `2506.04178` (Sections 1–6, Tables 1–8, and Appendices A–S with all ablation Tables 9–49), verified the official `ot3` blog, GitHub `README.md`, and pipeline configs under `open_thoughts_3/dcft/data_strategies/{HeroRun3,decontamination_work,_C2_MSD}`, and queried Hugging Face `datasets-server` directly to confirm live `domain` / `source` / `difficulty` distributions of `OpenThoughts3-1.2M` (while spotting a typo in the repo README table mislabeling `DS-R1-Qwen-7B` scores as `32B`; this note strictly follows Paper Table 1).
