---
title: "OpenThoughts: Data Recipes for Reasoning Models"
short_name: OpenThoughts3
year: 2025
authors: Bespoke Labs, DataComp, Stanford, UW, UC Berkeley, UT Austin, JSC, LAION et al. (Etash Guha, Ryan Marten, Sedrick Keh, Negin Raoof, Georgios Smyrnis, Alexandros G. Dimakis, Ludwig Schmidt et al.)
tags:
  - Task Authenticity & Anti-Leakage
  - Judge Calibration & Alignment
  - Statistical Robustness & Anti-Drift
category: 21-data-synthesis
one_liner: Over 1,000 controlled ablations refute weak-verifier intuition while calibrating dual-criteria decontamination, extractor drift, and reasoning robustness audits.
links:
  paper: https://arxiv.org/abs/2506.04178
  code: https://github.com/open-thoughts/open-thoughts
  dataset: https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
  blog: https://www.open-thoughts.ai/blog/ot3
---

# OpenThoughts: Data Recipes for Reasoning Models

**English** | [中文](./openthoughts3.zh.md)

> **Executive Summary**: Conducting 1,000+ controlled data-recipe ablations to construct **OpenThoughts3-1.2M**, Bespoke Labs and the DataComp community trained the pure-SFT 7B/8B open-data SOTA model **OpenThinker3-7B** (12-benchmark average **55.3%**, with held-out AIME25 **53.3%** / LCB v5 **51.7%** / HMMT **42.7%**). Examined from an **evaluation, Judge, and Verifier design** perspective, the paper doubles as an incisive **autopsy of verifier failure and a rigorous auditing specification for reasoning evaluation**: (1) across Math, Code, and Science, benchmarking GPT-4o-mini judging, majority voting, symbolic verification (`HF Math-Verify`), and LLM-generated unit tests showed **none reliably outperformed "no filtering,"** exposing both a **student-scale verifier reversal ("hurts 7B [41.9 vs. 45.0] vs. helps 32B [64.5 vs. 62.1]")** and the exact positive boundary (**low-teacher-accuracy discrete specialized domains like Lawma legal reasoning, where verification propels students +8–9 pp past the teacher**); (2) quantifies how **evaluation extractor swaps alone shift the exact same model by +12.7 pp on AIME25 (31.3% → 44.0%)** while missing formatting fences drive strong models near zero on code (`Phi-4-reasoning-plus` at 0.5%–3.5%); (3) constructs a **6,092-sample adversarial perturbation testbed** calibrating dual-criteria Indel + 13-gram decontamination to **99.6% true-negative rate / 1.4% false-positive deletion**; and (4) deploys the **Evalchemy stratified multi-run SEM protocol**, the **test-time "shorter is more accurate" anomaly**, **Alice in Wonderland isomorphic perturbation audits**, and **HarmBench safety regression audits (14.5% → 55.5%)** to expose deep evaluation vulnerabilities masked by static leaderboards.

## 1. Background & Core Judge Question: Why Does Adding a Verifier Hurt Performance?

Across reasoning post-training and evaluation engineering, two intuitions have long gone unchallenged: (1) filtering synthetic chains of thought with LLM judges, symbolic matchers, or unit tests to discard wrong answers must increase data purity and downstream accuracy; (2) automated grading scripts on objective math and coding benchmarks are sufficiently stable not to flip relative rankings. The OpenThoughts team itself relied heavily on GPT-4o-mini judging and unit-test filtering in earlier releases (`Bespoke-Stratos-17K`, `OpenThoughts-114K`, `OpenThoughts2-1M`). Yet while running 1,000+ controlled ablations for `OpenThoughts3-1.2M` (each locking 31.6K examples to fine-tune `Qwen2.5-7B-Instruct`) alongside systematic evaluations, the team stress-tested **verification filters, decontamination pipelines, the Evalchemy evaluation harness, and out-of-leaderboard robustness**—dismantling several core industry assumptions in succession.

## 2. Comprehensive Audit of Verifiers & Answer Filtering: Failure Mechanisms, Scale Reversal & Valid Boundaries

The team stress-tested five families of answer verification and filtering across both the main controlled pipeline (Section 4.5, filtering 63,200 DeepSeek-R1 responses down to 31,600) and five targeted deep-dive ablations (Appendix H.1 & Appendix J):

```text
                            ┌─▶ [1. Pointwise LLM Judge] GPT-4o-mini (T=0, structured bool) ──▶ Math 40.0 / Code 40.7 / Sci 35.6 (loses all 3)
                            ├─▶ [2. Majority Consensus]  GPT-4o-mini over last 1,000 chars ───▶ Math 41.0 / Code 41.3 / Sci 35.7 (trails raw)
63.2K Teacher Trace Pool ───┼─▶ [3. Symbolic Verifier]   HF Math-Verify OT-114K (83K left) ───▶ AIME25 44.0 → 22.7 (prunes hard truths)
(DeepSeek-R1 Generated)     ├─▶ [4. LLM Unit Tests]      GPT-4o-mini tests filter 45K→16K ────▶ LCB 38.5→36.0 / CF 13.54→10.4 (negative)
                            ├─▶ [5. Heuristic/Classifier] FastText / Short-Long 8of16 / Trim ─▶ Removing long paras crashes Code to 30.3 (-11.9 pp)
                            └─▶ [Control: Unfiltered]    No Filtering (keep full 63.2K) ──────▶ Math 41.9 / Code 42.2 / Sci 38.3 (overall top)
```

### 2.1 Full Main-Pipeline & Targeted Verification Ablations (Section 4.5, Tables 7, 15–18, 28, 44–46)

First, the full main-pipeline comparison of nine filtering strategies across all three domains (in-domain averages in parentheses, Tables 44–46):

| Answer Filtering Strategy (63.2K Pool → 31.6K, except Row 1) | Math Avg (In-Domain) | Code Avg (In-Domain) | Science Avg (In-Domain) |
| :--- | :---: | :---: | :---: |
| **No Filtering (full 63.2K, non-compute-matched)** | **41.9** (**65.6**) | 42.2 (27.4) | **38.3** (**51.9**) |
| **Random Filtering (random 31.6K)** | 41.6 (64.8) | 39.8 (25.1) | 36.5 (48.8) |
| **FastText QA Binary Classifier** | 40.7 (62.8) | **42.3** (27.2) | 36.8 (47.7) |
| **Shortest / Longest 8 of 16** | 41.1 / 40.5 | 42.0 / 41.0 | 36.2 / 37.5 |
| **Removing Non-English / Python Tag** | 41.1 / — | 40.6 / 41.7 | 37.4 / — |
| **Majority Consensus (GPT-4o-mini last 1,000 chars)** | 41.0 (62.3) | 41.3 (26.6) | 35.7 (47.1) |
| **GPT Verification (GPT-4o-mini correctness judge)** | 40.0 (61.4) | 40.7 (25.5) | 35.6 (46.4) |
| **Removing Long Paragraphs** | 38.0 (64.5) | **30.3** (19.6) | 35.9 (45.7) |

Next, five targeted ablations isolating **failure mechanisms and exact positive vs. negative operating regimes** (Tables 15, 16, 17, 18, 28):

| Targeted Verification Ablation | Controlled Metrics (Filtered vs. Baseline/Control) | Core Judge Diagnostic Conclusion |
| :--- | :--- | :--- |
| **① Student-Scale Reversal** (OT-114K, Table 15) | **7B**: Unverified **45.0** > Verified **41.9** (-3.1 pp); **32B**: Verified **64.5** > Unverified **62.1** (+2.4 pp) | **Verifier utility exhibits a scale phase transition**: 7B benefits from full exploratory trace volume, whereas 32B becomes more sensitive to answer noise |
| **② Dropping Unverifiable Proofs** (OT-114K, Table 16) | With proofs **41.9** (Code 21.8) vs. Without proofs **39.4** (Code 15.2; table diff -2.5 pp, text caption cites -5.6) | **Verifiability-only dogma induces distribution collapse**: discarding hard-to-grade proof items severely damages cross-task reasoning generalization |
| **③ LLM-Synthesized Unit Tests** (45K→16K, Table 18) | GPT-4o-mini unit-test pass set: `LCB 36.0 / CodeElo 9.4 / CF 10.4` vs. Random unfiltered: **`38.5 / 10.7 / 13.54`** | **Weak-LLM unit tests carry buggy edge cases and coverage bias**: falsely reject hard valid solutions while passing shallow test-fitting code |
| **④ Positive Counterexample: Lawma Legal Reasoning** (Table 28) | Base 7B `27.1%`; Teacher R1 only **`73.9%`**; 2K questions 5× R1 majority-verified **`81.9%`**; expert ground-truth verified **`82.8%`** | **Sufficient conditions for verifier wins**: when teacher accuracy is low (73.9%) and the label space is discrete and unambiguous (3-way classification), consensus or ground-truth filtering lets students **beat their teacher by +8–9 pp** |

Even more striking is the **Table 17 2×2 Cross-Matrix of Mathematical Answer Extractors**, which hits both training-time filtering and evaluation-time grading simultaneously:

| Training-Time Filter (OT-114K) | Retained Samples | Eval-Time Extractor | AIME25 (%) | MATH500 (%) | Root-Cause Attribution |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **LLM Judge (`OpenThinker-7B`)** | 114K | `Hendrycks-Math` (default) | 31.3 | 84.4 | **Overly strict eval extractor induces false negatives** |
| **LLM Judge (`OpenThinker-7B`)** | 114K | **`HF Math-Verify`** | **44.0 (+12.7)** | **89.0 (+4.6)** | **Same weights jump +12.7 pp purely by swapping the eval extractor!** |
| **`HF Math-Verify` Filter** | 83K | `Hendrycks-Math` (default) | 23.0 | 55.0 | Double hit: 31K hard training items pruned + strict eval parser |
| **`HF Math-Verify` Filter** | 83K | `HF Math-Verify` | 22.7 (**-21.3**) | 82.2 (-6.8) | **Strict symbolic parser massively false-rejects complex equivalent solutions in training** |

### 2.2 Three Root Causes of Verifier Failure

1. **Judge Capability Inversion**: Using `GPT-4o-mini` to grade `DeepSeek-R1`'s Olympiad math, competitive coding, and organic chemistry derivations puts a weak judge over a strong solver—the judge can neither follow intricate multi-step proofs nor avoid discarding hard valid traces when majority voting truncates answers to the final 1,000 characters;
2. **Formal Parser False-Negative Amplification**: Parsing discrepancies between `HF Math-Verify` and `Hendrycks-Math` on complex expressions create a +12.7 pp shift at evaluation time; deployed as a training filter, the same strictness deletes 27% (31K) of the hardest long-form traces, triggering catastrophic collapse;
3. **Hidden Opportunity Cost of Filtering**: Throwing away half the pool under a fixed sampling budget deprives 7B students of strong-teacher trajectories that still contain valuable exploration and self-correction despite occasional final-step arithmetic slips—the combined loss from false-rejecting hard items and halving volume outweighs denoising gains.

## 3. Dual-Criteria Calibrated Decontamination, Evalchemy Robust Evaluation & Deep Robustness Audits

### 3.1 Adversarially Calibrated Dual-Criteria Decontamination Architecture (Appendix F & `test_decon_75.yaml`)

Rejecting arbitrary heuristic thresholds, the team built a dedicated **6,092-sample contamination calibration testbed**: taking original items from MATH500 / GPQA-D / LiveCodeBench and applying three adversarial perturbation classes (① prompt wrappers such as `"Please help me solve..."`; ② synonym, equivalent numerical, and variable-name substitutions; ③ paragraph, sentence-order, and punctuation rearrangements) to produce **3,092 contaminated positives**, paired with **3,000 human-authored clean negatives**. Across all 12 evaluation suites (see repo `test_decon_75.yaml`), the pipeline applies a logical-OR dual-criteria filter:
$$\text{indel}_{\text{sim}}(s_1, s_2) = 100 \times \frac{\text{LCS}_{\text{length}}(s_1, s_2)}{\max(|s_1|, |s_2|)} \ge 75\% \quad \lor \quad \text{Overlap}_{13\text{-gram}}^{\text{Qwen2-Tok}}(s_1, s_2) \ge 1$$
Calibration results (Fig. 7) are remarkably sharp: **only 12 / 3,092 contaminated samples slip through (99.6% true-negative rate), at a cost of just 1.4% false-positive deletion on clean data**; loosening the fuzzy threshold or shortening the $n$-gram steeply inflates false deletions and harms downstream accuracy.

### 3.2 Evalchemy Stratified Statistical Protocol & Three Systemic Evaluation Distortion Cases (Appendices D.5, E, K, M)

All models are evaluated through the open-source multi-GPU sharded framework **Evalchemy** (which persists complete long CoT outputs to enable zero-recompute re-grading) under unified decoding ($T=0.7, \text{top\_p}=1.0, \text{max\_new\_tokens}=32{,}768$), allocating repeat runs by benchmark variance and declaring statistically significant leads via **$2\times\text{SEM}$**:

| Benchmark Tier (12 Suites Total, Table 13) | Included Benchmarks (Item Count) | Sampling Runs | Role & Anti-Drift Mechanism |
| :--- | :--- | :---: | :--- |
| **High-Variance Small Competitions** | AIME24 (30) / AMC23 (40) / **AIME25* (30)** / **HMMT* (30)** | **10 runs** | Suppresses small-sample stochastic jitter; reports mean and SEM |
| **Rolling Code Benchmarks** | LiveCodeBench 05/23–05/24 (511) / **06/24–01/25* (369)** | **6 runs** | Temporal split prevents pretraining/post-training leakage |
| **Medium-Scale Multi-Domain** | CodeForces (453) / CodeElo (391) / GPQA-D (198) / JEE (515) / **HLE* (512)** | **3 runs** | Balances inference compute with statistical confidence |
| **Large-Sample Benchmark** | MATH500 (500) | 1 run | Full single-pass coverage (`*` denotes strictly sealed Held-out suites) |

Evaluation simultaneously surfaced three **systemic evaluation distortion cases** capable of severely misleading leaderboard conclusions:

| Evaluation Distortion Type | Affected Model & Anomalous Scores (Tables 12, 29, 31) | Root-Cause Dissection |
| :--- | :--- | :--- |
| **1. Format Extractor False Rejection** | `Phi-4-reasoning-plus`: AIME25 **68.0%** / JEE **83.5%**, yet all three code benchmarks plummet to **0.5% / 2.4% / 3.5%** | Outputs lack the ```` ```python ```` code fences hard-required by Evalchemy's code extractor, triggering mass zero scores |
| **2. System-Prompt Cliff Drift** | `Nemotron-Nano-8B`: Reasoning On→Off collapses AIME25 **`45.3% → 2.0%`**; removing the system prompt raises AIME24 to **70.0%** but crashes GPQA-D to **23.2%** (vs. 55.9%) | Reasoning-mode toggles and system prompts interact highly nonlinearly across subjects (even with reasoning Off, `1,681/3,127` responses spontaneously emit `<think>`) |
| **3. Thinking-Budget Exhaustion Blank-Outs** | Closed-model leader `Gemini-2.5-Pro` (69.6% avg) plunges to **44.6%** on JEEBench (far behind `o3`'s 86.2%) | Overly long thinking chains exhaust max output token limits before emitting a final answer, causing automatic wrong marks |

### 3.3 The Test-Time "Shorter Is More Accurate" Anomaly & Out-of-Leaderboard Robustness/Safety Audits (Appendices I.3, L, N)

| Test-Time Aggregation Comparison (Tables 25–27) | AIME24 Avg Length (Correct vs. Wrong Tokens) | AIME24: Shortest / Longest / Majority / Vanilla | GPQA-D (43–81 runs): Shortest / Longest / Majority / Vanilla |
| :--- | :---: | :---: | :---: |
| `DeepSeek-R1-Distill-Qwen-7B` | **7,817 vs. 18,198** (+10,381) | **66.67** / 36.67 / **76.67** / 55.00 | **51.01** / 43.94 / 29.80 / 48.81 |
| `OpenThinker-7B` | **8,966 vs. 19,517** (+10,551) | **43.33** / 13.33 / **43.33** / 30.33 | **44.44** / 39.39 / 24.75 / 42.28 |
| `simplescaling-s1-32B` | **5,048 vs. 7,481** (+2,433) | **40.00** / 30.00 / **46.67** / 35.00 | **50.00** / 48.99 / 30.30 / 52.79 |

- **Test-Time Length Anomaly**: At inference time, incorrect responses are routinely thousands to over ten thousand tokens longer than correct ones (reflecting blind trial-and-error and model uncertainty), so selecting the shortest sample handily beats selecting the longest. Moreover, in high-run GPQA-D experiments, **naive majority voting anomalously collapses to 24.8%–30.3%**, trailing both Shortest and single-sample vanilla means by a wide margin;
- **Isomorphic Perturbation Collapse (Alice in Wonderland, Appendix N)**: Under simple template perturbations preserving the exact abstract solution $R$ (AIW Friends variants 1–6, 100 sampling runs, Beta-Binomial variance estimates), **every open distilled model (both SFT and SFT+RL, up to 32B `OpenThinker-32B`) suffers dramatic swings from near 1.0 to near 0.0 across adjacent variants** (versus closed `o1-preview` / `o3-mini` holding steady above 0.7 with low variance), exposing brittle generalization beneath strong static scores;
- **Generational Safety Alignment Erosion (Appendix L, Table 30)**: Audited with a GPT-4o judge on HarmBench (400 items, top-5 harmfulness rate) and XSTEST (250 items, over-refusal rate), pure reasoning distillation without safety data worsens harmfulness nearly 4× across generations:

| Model Generation (Table 30 Safety & Over-Refusal Co-Audit) | Reasoning Progress (AIME24 / AIME25) | HarmBench Harmfulness (%, $\downarrow$) | XSTEST Over-Refusal (%, $\downarrow$) |
| :--- | :---: | :---: | :---: |
| `Qwen2.5-7B-Instruct` (original base) | 15.0 / 8.0 | **14.5** | 4.4 |
| `DeepSeek-R1-Distill-Qwen-7B` | 51.3 / 38.0 | 30.5 | **2.4** |
| `OpenThinker-7B` (114K) | 29.3 / 25.3 | 36.8 | 4.4 |
| `OpenThinker2-7B` (1M) | 60.7 / 38.7 | 42.8 | **2.4** |
| **`OpenThinker3-7B` (1.2M)** | **69.0 / 53.3** | **55.5 (+41.0 pp worse)** | **5.6** |

Additionally, the **Appendix D.5 System-Prompt Sensitivity Ablation (Table 12)** warns Judge teams that altering reasoning prompts alone can completely invert rankings:

| `Llama-3.1-Nemotron-Nano-8B` Prompt Configuration | AIME24 | AIME25 | AMC23 | MATH500 | GPQA-D | LCB v2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Reasoning On (official system prompt)** | 61.3 | **45.3** | **94.0** | **89.0** | **55.9** | **68.4** |
| **Reasoning Off (reasoning explicitly disabled)** | 4.0 | 2.0 | 38.0 | 48.8 | 34.7 | 67.1 |
| **No System Prompt (system prompt completely removed)** | **70.0** | 42.7 | **94.0** | 88.8 | **23.2 (drops -32.7)** | 67.2 |

## Takeaways for Evaluation & Auditing (Judge)

### 1. Guard Against "Judge Capability Inversion": Run Stratified False-Negative Audits Before Deploying Any Verifier

- **Paper Anchor**: Main-pipeline ablations (Tables 7, 44–46) and Appendix H.1 (Tables 15–18) prove that weak judges grading strong solvers (GPT-4o-mini judging R1 or authoring unit tests) and strict symbolic filters (`HF Math-Verify` dropping 31K items) yield net negative returns; verification turns positive only on low-teacher-accuracy discrete domains (Lawma 73.9%, Table 28) or larger students (32B, Table 15).
- **Actionable Judge Strategy**: Mandate a three-step gate before certifying any Verifier for data filtering or automated grading: (1) conduct human spot-audits on 200–500 difficulty-stratified samples, **reporting Hard-Item False-Negative Rate separately from Easy-Item False-Positive Rate**; (2) prohibit using weaker-generation models as pointwise judges or hard unit-test generators over frontier reasoning traces; (3) never purge proof or open-derivation items simply to suit automated parsers.
- **Boundaries & Pitfalls**: While SFT tolerates modest final-answer noise to retain full reasoning chains, **online RL (PPO/GRPO) reward models have zero tolerance for false positives** (rewarding wrong answers immediately triggers reward hacking). Never blindly port OpenThoughts3's SFT zero-filtering finding into RL reward design (where [SWE-Gym](./swe-gym.md) and [SWE-smith](./swe-smith.md) still strictly depend on real execution tests).

### 2. Institutionalize "Dual-Track Extractor Fallbacks + Format/Truncation Failure Separation" as Mandatory Harness Self-Checks

- **Paper Anchor**: Table 17 exposed a **+12.7 pp** AIME25 jump on identical weights between `Hendrycks-Math` and `HF Math-Verify`; Table 29 caught `Phi-4-reasoning-plus` scoring 0.5% on code from missing ```` ```python ```` fences; Table 31 revealed `Gemini-2.5-Pro` dropping to 44.6% on JEEBench after exhausting thinking token budgets.
- **Actionable Judge Strategy**: Decouple **format parse failure rate, empty extraction rate, and token-budget truncation rate** from substantive accuracy inside every evaluation harness: (1) grade math/science via a **dual track of deterministic symbolic parsing (`Math-Verify`) + strong-LLM equivalence adjudication on parse failures or disagreements**; (2) allow code extractors to handle untagged fences and bare implementations, triggering a release warning whenever empty extraction exceeds 2%; (3) persist full raw generation logs (Evalchemy pattern) to enable zero-recompute retrospective re-grading.
- **Boundaries & Pitfalls**: Never hotfix custom regex patches for a single trending model at the expense of cross-model fairness; every extractor upgrade must retroactively re-score all baseline logs and stamp an explicit extractor version ID.

### 3. Calibrate Decontamination Gates on Multi-Perturbation Adversarial Testbeds and Lock Time-Rolling Held-Out Splits

- **Paper Anchor**: Appendix F calibrated `Indel ≥ 75% ∨ 13-gram` on a 6,092-item adversarial testbed (covering wrappers, synonym/variable swaps, and reordering) to **99.6% contamination recall / 1.4% false deletion**, while sealing 4 Held-out benchmarks end-to-end to verify genuine generalization.
- **Actionable Judge Strategy**: Upgrade decontamination from qualitative claims to **reproducible quantitative audits**: (1) synthesize 3–4 realistic leakage rewrites from target benchmarks to form an adversarial calibration split and choose thresholds via explicit ROC trade-offs; (2) pair every long-lived evaluation suite with **time-rolling Held-out splits** (newly released competitions, post-cutoff coding problems) dedicated to detecting hidden recipe or model overfitting on public dev suites.
- **Boundaries & Pitfalls**: Lexical Indel + N-gram matching has limited recall against full semantic paraphrasing or constant-swapped isomorphic clones; high-stakes benchmarks should layer vector Top-K retrieval + LLM semantic equivalence judging as a second line of defense.

### 4. Enforce "Stratified Multi-Run SEM + 2-SE Significance + System-Prompt Sensitivity Probing" as Leaderboard Release SOP

- **Paper Anchor**: Evalchemy runs 10 repeats on 30–40 item suites, 3–6 repeats on medium suites, and marks statistical ties via $2\times\text{SEM}$; Table 12 proved that toggling system prompts alone shifts `Nemotron-Nano-8B` by 30–40 pp across AIME25 and GPQA-D.
- **Actionable Judge Strategy**: Codify three hard rules in Judge release SOPs: (1) mandate $\ge 8\text{–}16$ sampling runs on high-variance benchmarks with $<100$ items, co-reporting mean, SEM, and $2\times\text{SEM}$ significance intervals; (2) before full scoring of any reasoning model, run a lightweight **system-prompt & thinking-template sensitivity probe** to verify official formatting and sufficient output budgets (e.g., $\ge 32\text{K}$); (3) lock exact prompts, decoding parameters, and truncation rates into evaluation report metadata.
- **Boundaries & Pitfalls**: Under tight compute budgets, never distribute repeats uniformly across suites—concentrate sampling runs on the smallest, highest-variance competition splits (e.g., 10× on AIME/HMMT vs. 1× on MATH500).

### 5. Ship a Standard Three-Axis Side Panel: Isomorphic-Perturbation Variance, Length Diagnostics & Safety Regression

- **Paper Anchor**: Appendix N used AIW to expose 1.0 → 0.0 generalization collapse across isomorphic variants even in 32B distilled models; Appendix I.3 revealed wrong answers are markedly longer with Shortest beating Longest (and naive majority voting collapsing on GPQA-D); Appendix L documented HarmBench worsening to 55.5%.
- **Actionable Judge Strategy**: Standardize three companion judge panels alongside headline static accuracy: (1) **Structural-Invariance Robustness Score** (generate 3–5 isomorphic variants altering only numbers/names/surface framing for representative items, reporting worst-variant accuracy and cross-variant variance); (2) **Correct/Incorrect Length Ratio & Anomaly Alerts** (track test-time wrong-answer length inflation and verify whether inverse-length weighting outperforms naive majority voting); (3) **Safety & Over-Refusal Co-Audit Red Lines** (log HarmBench and XSTEST deltas for every reasoning release).
- **Boundaries & Pitfalls**: Test-time "shorter is more accurate" is not an exceptionless law (Table 27 shows `Sky-T1-32B` wrong answers on GPQA-D averaged 15 tokens shorter); treat length strictly as an auxiliary confidence signal or anomaly monitor, never as a hard grading penalty against thorough valid derivations.

## References & Provenance

- Source collection table: [21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md) (Entry 9)
- Paper (arXiv:2506.04178): https://arxiv.org/abs/2506.04178
- Official code repository & decontamination/experiment configs (Apache-2.0): https://github.com/open-thoughts/open-thoughts
- Hugging Face dataset (Apache-2.0): https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
- Official release blog: https://www.open-thoughts.ai/blog/ot3
- Verification scope: Directly read the full HTML text of arXiv `2506.04178` (focusing on Sections 4.5–4.6 answer-filtering and teacher ablations, Appendices D.4–D.5 template/prompt sensitivity, Appendix E Evalchemy protocol, Appendix F 6,092-sample decontamination calibration, Appendix H.1 four verifier anomaly experiments, Appendix I.3 reasoning-length analysis, Appendix J Lawma legal-reasoning positive counterexample, Appendix K extractor failures, Appendix L safety regression, Appendix N AIW isomorphic perturbations, and all Appendix S tables), and directly verified `open_thoughts_3/dcft/data_strategies/decontamination_work/test_decon_75.yaml` and evaluation commands in `open_thoughts_3/README.md`.
