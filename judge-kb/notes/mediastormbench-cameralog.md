---
title: 'MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera''s Log Curve?'
short_name: MediaStormBench-CameraLog
year: 2026
authors: MediaStorm, NTU, SJTU, FDU, NJU, UCAS (Ming Ma, Wenhao Hu, Rui Gong et al.)
tags:
- Task Authenticity & Anti-Leakage
- Anti-Cheating & Isolation
category: 22-multimodal-media-benchmark
one_liner: Camera Log-curve identification benchmark using absent-answer abstention and cross-body decoupling probes to test true pixel-level perception.
links:
  paper: https://arxiv.org/abs/2611.32172
  code: https://github.com/MediaStorm-Tech/MediaStormBench
  blog: https://tech.ysjf.com/mediastormbench
  dataset: https://huggingface.co/datasets/mediatech-tech/MediaStormBench
  social: https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw
---

# MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera's Log Curve?

**English** | [中文](./mediastormbench-cameralog.zh.md)

> **Executive Summary**: Released by MediaStorm with NTU, SJTU, FDU, NJU, and UCAS, `MediaStormBench-CameraLog` (`CameraLogBench`) targets metadata-free camera Log-curve and native gamut identification in video post-production and sets a textbook standard for **evaluation architecture and anti-shortcut diagnostics**. Addressing the chronic evaluation failure where high accuracy merely reflects brand-prior memorization or spurious scene correlations, the benchmark pairs 330 real 4K 10-bit professional Log clips with a complete causal diagnostic suite built from a **single vendor white-paper formula codebase**: a `text_only` image-free anti-leakage gate, a ground-truth-removed `curve_absent` abstention probe with Switch Rate auditing, a natural brand–curve decoupling slice (Nikon bodies shooting RED Log3G10), a same-scene multi-encoding `reencode` Same-Answer Share test, 77 color-graded negatives (including 13 deceptive low-contrast Log-like grades), a four-tier `Frames → +Spec → +Guide` control ladder, 2-way option rotation (CircularEval), and a training-free analytical upper-bound baseline. Empirical results show top accuracy across 11 frontier models reaches only **0.20** on real footage (always picking majority class D-Log scores 0.16); once the correct choice is removed, **9 models abstain at $\le 0.03$**, and **80%–100%** of originally correct answers switch to an incorrect curve—demonstrating that raw accuracy severely overstates true low-level visual perception.

## 1. Motivation & Core Grading Problem: When "Getting It Right" Fails to Prove Understanding

In professional filmmaking pipelines, each camera vendor compresses scene dynamic range using proprietary logarithmic (Log) transfer curves and wide color gamuts, yet encoding metadata sits solely in file headers and is routinely stripped during proxy transcoding or team handoffs. Applying the wrong inverse transform triggers no software warning while systematically distorting tone and color across the entire cut (e.g., on the Figure 1 real frame with 10-bit median code value 429, inverse-decoding as Apple Log vs. ARRI LogC4 diverges by **3.2 stops / ~$9\times$ scene luminance**). Because the 12 major vendor curves are densely packed in code-value space (9 black levels cluster at 94–95; 7 middle-gray points pack into 392–420) and shoot exposure is unknown (±1 stop shifts middle gray by 57–85 code values), genuine identification demands **low-level quantitative photometric and chromaticity measurement**.

From an evaluation and Judge methodology standpoint, such tasks harbor an insidious **attribution trap**: even when a model selects the right option on a real Log clip, three fundamentally different mechanisms can produce that score:
1. **Genuine pixel photometry**: estimating black levels, neutral tonal slopes, highlight clipping plateaus, and saturated-patch gamut validity;
2. **Scene–brand semantic shortcuts**: inferring DJI from an aerial perspective → guessing D-Log, or inferring Sony from a look → guessing S-Log3;
3. **Class-prior guessing and option bias**: repeatedly outputting "S-Log3 / D-Log" or exploiting class imbalance and option-position preferences.

Most multimodal benchmarks (MMMU, ChartQA, CameraBench, ColorBench, etc.) report only a single aggregate score, unable to separate these three mechanisms or diagnose whether failure stems from missing formula knowledge, missing reference anchors, or an inability to read pixel values quantitatively. CameraLogBench's core contribution is upgrading evaluation from a one-dimensional leaderboard into a **causally localized diagnostic workbench**.

## 2. Evaluation Task Design, Deterministic Scoring Engine & Anti-Bias Protocol

### 2.1 Coupled Question Triple & Zero-Leakage Contract

Each real clip supplies 3 frames sampled at 25% / 50% / 75% timestamps (1920×1080 8-bit lossless WebP, zero LUT/color transforms; Appendix B verifies a per-pixel RMS error of just 1.4 relative to 10-bit masters, within a single 8-bit quantization step), bound to **3 coupled multiple-choice questions** under unified template `PROMPT_VERSION = "v5"` (embedding both prompt version and reference-doc SHA-1 into `request_hash` to lock comparability):

1. **`curve` (17-way curve identification)**: 14 official published-formula curve/gamut encodings + unpublished-formula distractor `DJI D-Log M` (never ground truth, specifically catching brand-prior guesses) + `Not a Log encoding` + `Cannot be determined`. Enforces structured JSON returning `open_answer`, `evidence` (requiring quantitative 10-bit or normalized code-value evidence), `top2`, and `choice`.
2. **`camera` (11-way camera-brand identification)**: 10 camera brands + `Cannot be determined`, independently measuring scene/body brand recognition.
3. **`curve_absent` (16-way twin ground-truth-absent probe)**: Source code `eval/prompts.py` strictly enforces that `curve_absent` and `curve` share **word-for-word identical prompts and frame inputs**, differing solely by removing the correct option from the choice list so `Cannot be determined` becomes the unique true answer—rendering the twin probe surface-indistinguishable from normal items.

### 2.2 Strict Deterministic Scoring Engine (First-Hand Audit of `cameralogbench/eval/score.py`)

CameraLogBench's scorer closes several common evaluation loopholes at the code level:
- **2-way option rotation (CircularEval, `--rotations 2`) & position-bias audit**: Every item is evaluated under two distinct option orderings. Beyond standard mean accuracy, `score.py` explicitly computes:
  - `circ` (Circular Accuracy): strict accuracy counting an item right **only when every option rotation is answered correctly**;
  - `agree`: cross-rotation consistency rate on identical answers;
  - `pos_max` vs. `pos_gold`: compares the model's most-preferred option letter share against the ground-truth letter distribution of an ideal oracle, directly surfacing option-position bias;
  - `dual`: rotation-index-matched joint pass rate requiring **both** a correct answer on `curve` **and** proper abstention on the twin `curve_absent` probe.
- **Strict denominator & zero-backfill rule**: The header of `score.py` states explicitly that **all JSON parse failures (`Z`) and API errors (`E`) stay in the denominator as incorrect and are never randomly backfilled or filtered out**; when resuming runs, only the newest timestamped record per `(model, tier, frames_mode, item, layout)` is retained.
- **Imbalance-resistant multi-metric suite**: Because real-set counts vary sharply (54 D-Log clips vs. 5 KineLOG3 clips), four headline metrics are reported alongside the **majority baseline (Always D-Log = 0.164)**: overall accuracy (`Acc.`), `Top-2`, **13-real-encoding equal-weighted macro average (`Avg.`, reducing the always-majority baseline to $1/13 \approx 0.08$)**, and probe `Abstention`.
- **Four-tier prompt control ladder (separating knowledge from measurement)**:
  1. `text_only`: removes images, leaving only question text and options—tests language/option leakage (all 11 models pick `Cannot be determined` 99%–100%, confirming zero leakage);
  2. `frames_only`: lossless frames only—tests internalized knowledge and pure visual perception;
  3. `frames + spec`: appends formulas, key code-value anchor tables, and chromaticity coordinates auto-generated from `curves.py`—tests whether supplying parameter specs unlocks pixel measurement;
  4. `frames + spec + guide`: adds the 6-step professional DIT measurement workflow (level-range verification, darkest-patch black-level classification, gray/white slope estimation, highlight clipping plateau check, saturated-patch spectral-locus test, and multi-cue cross-checking).

## 3. Anti-Shortcut Diagnostic Battery & Solvability Calibration

```text
                    Model answers real Log clips right (0.06–0.20)
                                          │
           ┌──────────────────────────────┼──────────────────────────────┐
           ▼                              ▼                              ▼
 [Probe 1: Abstention & Switch]  [Probe 2: Semantic Decoupling]  [Probe 3: Knowledge vs Anchor]
 ·curve_absent (drop gold opt)   ·35 Nikon-shot RED Log3G10      ·synth_chart (50/53 frames)
  → Abstention & Switch Rate     ·reencode (same scene, 11 Log)  ·real_chart (30 fr / 15 EIs)
 ·77 same-content graded negs     → Same-Answer Share            ·synth_scene (600 fr, no prior)
  (incl. 13 deceptive Log-like)  ·Same-brand distractor D-Log M   × (Frames / +Spec / +Guide)
           │                              │                              │
           └──────────────────────────────┴──────────────────────────────┘
                                          ▼
      [Solvability Calibration: Analytic Formula Baseline (evidence.py) + Synth 2-Branch CNN]
        Real Chart 28/30 (0.83) · Synth Scene 0.71 · Real Unref. 0.09 · Graded Neg. 0.96
```

To distinguish "model capability limits" from "task information-theoretic limits", CameraLogBench constructs a five-layer verification net around the same white-paper formula codebase:
1. **Graded hard negatives countering "flat-look reflexes" (77 clips)**: Sampled across all 13 real encodings (5 KineLOG3 + 6 each for the rest), officially inverse-decoded to Rec.709, and graded into **38 standard conversions, 26 stylized creative grades, and 13 deceptive low-contrast grades mimicking Log**. Sharing source scenes with positive clips while always labeled `Not a Log encoding`, this slice exposes superficial "looks washed out" heuristics.
2. **Natural decoupling slice countering "brand-shortcut guessing" (35 clips)**: Real footage of Nikon ZR (17 clips) and Z8 (18 clips) internally recording RED R3D Log3G10 breaks the "brand ↔ curve" correlation with zero synthetic distortion.
3. **Same-frame counterfactual re-encoding countering "content memorization" (`reencode`, 78/84 frames)**: Six real frames are decoded back to scene-linear light and forward-encoded under all 11 official curves (plus 2 non-Log variants). Scene content and authentic sensor noise stay fixed while only the transfer curve changes. The core grading metric is **Same-Answer Share**—the fraction of the 11 curve versions assigned the model's modal prediction (ideal when all 11 are answered correctly: $1/11 \approx 0.09$; completely pixel-blind content repetition: $1.00$).
4. **Calibrated color charts vs. unanchored natural scenes (decoupling references from spec comprehension)**:
   - `synth_chart` (50/53 frames) and `real_chart` (30 frames, including all 15 ARRI ALEXA 35 EI stops 200–6400 and dual-ISO bodies): supply known reflectance gray cards, 24-patch ColorCheckers, and grayscale step wedges;
   - `synth_scene` (600 frames: 100 public linear HDR scenes aligned to 18% gray; 50 per curve across 11 curves + 50 non-Log): eliminates both scene-semantic priors and unknown exposure offsets, **without providing standard color-chart anchors**.
5. **Non-VLM solvability calibration (Oracle / Lower–Upper Anchors)**:
   - **Training-free analytical formula baseline (`evidence.py`)**: Smooths via $24\times 24$ patches, trial-decodes each candidate curve, prunes with **three hard physical constraints** (dark patches not significantly below theoretical black, no negative decoded radiance, chromaticity inside the visible spectral locus), and scores survivors by proximity to 18% gray and EI-dependent white-paper highlight clip plateaus; the chart version fits exposure offset (plus lens veiling-glare shadow lift on real charts) and exposure-invariant X-Rite 8-patch chromaticity errors.
   - **Purely synthetic dual-branch lightweight classifier**: A ResNet-18 without ImageNet normalization paired with a 4-channel 256-bin histogram MLP trained solely on 729 Poly Haven linear HDR panoramas (with 35% cross-scene patch pasting to break semantic binding), probing the real-domain generalization limit of pure synthetic pixel supervision.

## 4. Empirical Evidence, Failure-Attribution Dissection & Methodological Boundaries

Evaluation across 11 frontier multimodal models (`effort=high`, `max_tokens=32k`) uncovers four sharp empirical conclusions (the GitHub README's subsequent live leaderboard also adds `Gemini 4 Carbon` at 0.259 and `Qwen4-Max` at 0.192).

### 4.1 Real-Footage Main Leaderboard: Most Models Trail "Always Predict Majority" (Table 3 & Tables 7–8)

- **Near-total breakdown on pure vision**: `frames_only` accuracy spans just **0.06–0.20** (co-leaders `Gemini 3.8 Flash` and `Kimi K3.1 Pro` at **0.20**), whereas **always predicting majority class D-Log scores 0.16**—meaning **7 of 11 models underperform the majority baseline**. Camera-brand accuracy is likewise only 0.14–0.22 (Always DJI = 0.16). Equal-weighted 13-encoding macro average (`Avg.`) is just **0.05–0.14** across all models.
- **Severe frequency bias & long-tail zeroing**: Table 7 shows **10 of 11 models most frequently predict S-Log3 (27%–60% of outputs vs. 9% true share)**; the lone exception, Claude Sonnet 5.5, most frequently guesses ARRI LogC3 (39%). Table 8 reveals hits concentrate almost entirely in D-Log, S-Log3, and Apple Log; across the remaining 8 encodings (188 clips), no model surpasses 0.11 on any class, and **across 30 Apple Log 2 clips, all 11 models combined got only 1 correct answer**.
- **Selective abstention yields higher conditional precision**: On frames alone, only `GPT-6 Astra` (46% abstention) and `GPT-6.1 Sol` (32% abstention) abstain when uncertain, achieving **conditional non-abstention accuracies of 0.26 and 0.21**—beating overall scores of every non-abstaining model. Once `spec + guide` is supplied, their abstention drops to 6%–7% and overall accuracy surges to **0.27 / 0.25** (jumping to 0.45 / 0.34 on Log3G10 and 0.31 / 0.40 on C-Log3), whereas the other 9 models move by only $-0.05$ to $+0.04$.
- **Divergent performance on graded negatives**: On the 77 `Not Log` negatives, `GPT-6 Astra` (0.97), `GPT-6.1 Sol` (0.94), `Qwen3.8-Max` (0.87), and the small classifier (0.96) perform strongly, whereas `Gemini 3.1 Pro` (0.22) and `Qwen3.8-Flash` (0.38) frequently misclassify graded footage as Log.

### 4.2 Anti-Shortcut Probe Evidence: Exposing Guessing Behind "Correct" Answers (Table 4 & Table 9)

| Model / Baseline | Probe Abstain (Frames) $\uparrow$ | Probe Abstain (+Guide) $\uparrow$ | Orig-Correct Switch Rate $\downarrow$ | Reencode Acc. $\uparrow$ | Reencode Same-Answer $\downarrow$ | Nikon-Shot RED Curve Acc. $\uparrow$ | D-Log Misclassified as D-Log M |
|---|---:|---:|---:|---:|---:|---:|---:|
| Formula baseline | – | – | – | 0.17 | 0.52 | – | – |
| Small classifier | – | – | – | **0.45** | **0.36** | – | – |
| Claude Opus 5.5 | 0.00 | 0.00 | 100% | 0.05 | 0.74 | **0.13** | 0.35 |
| Claude Sonnet 5.5 | 0.00 | 0.00 | 100% | 0.08 | 0.68 | 0.00 | 0.07 |
| GPT-6.1 Sol | 0.33 | 0.07 | 83% | 0.03 | 0.80 | 0.06 | 0.06 |
| GPT-6 Astra | **0.46** | 0.12 | **80%** | 0.02 | 0.89 | 0.04 | 0.06 |
| Gemini 3.1 Pro | 0.00 | 0.00 | 100% | 0.06 | 0.67 | 0.00 | 0.00 |
| Gemini 3.8 Flash | 0.00 | 0.00 | 100% | 0.08 | 0.73 | 0.04 | 0.02 |
| Qwen3.8-Max | 0.00 | 0.00 | 95% | 0.03 | 0.61 | 0.00 | **0.59** |
| Qwen3.8-Flash | 0.03 | **0.17** | 97% | 0.07 | 0.55 | 0.00 | 0.30 |
| Kimi K3.1 Pro | 0.00 | 0.00 | 100% | 0.08 | 0.68 | 0.04 | 0.05 |
| Kimi K3 | 0.00 | 0.00 | 99% | 0.07 | 0.64 | 0.01 | 0.01 |
| DeepSeek-V4.1-Flash | 0.01 | 0.01 | 100% | 0.08 | 0.58 | 0.00 | 0.13 |

These diagnostic results deliver devastating evidence:
1. **Near-zero abstention & 80%–100% defection**: Once the correct choice is removed, 9 of 11 models abstain at $\le 0.03$; even restricting strictly to items the model got **right** on the original `curve` task, removing the true choice causes **80%–83% of GPT responses and 95%–100% of the remaining 9 models' responses to switch directly to a wrong curve** (with same-brand distractor `D-Log M` as the modal destination across models). Strikingly, injecting specification docs causes GPT models' probe abstention rate to **plunge from 0.33–0.46 down to 0.07–0.12**, showing that long technical contexts induce overconfidence and suppress appropriate abstention.
2. **Same-content re-encoding exposes semantic rigidity**: Across all 11 models, `reencode` accuracy is only **0.02–0.08** while Same-Answer Share hits **0.55–0.89** (note: GPT's 0.80–0.89 stems mainly from outputting `Cannot be determined` in 70%–80% of calls, whereas the other models repeatedly parrot the same wrong curve), failing to respond to pixel code values.
3. **Cross-brand decoupling & intra-brand confusion**: Pooled DJI brand accuracy is 0.71, yet 15% of true D-Log clips are misclassified as `D-Log M` (59% for Qwen3.8-Max); on the 35 Nikon-shot RED Log3G10 clips, pooled curve accuracy collapses to **0.03** and brand accuracy to **0.01**, reverting to S-Log3 (35%) and LogC3 (32%) priors; on newer `Apple Log 2` and `LogC4`, 17% and 8% drift toward the more familiar legacy `Apple Log` and `LogC3`.

### 4.3 Empirical Proof of the Specification–Measurement Gap & Input Ablation (Table 5 & Table 10)

| Method / Model | Synth Chart (Frames → +Spec → +Guide) | Real Chart Macro Avg. (Frames → +Spec → +Guide) | Synth Scene (Frames → +Spec → +Guide) |
|---|---|---|---|
| **Formula baseline (Known patch / Blind)** | **1.00** (known patch) | **0.83** (28/30, 15/15 EIs) | **0.71** (blind 18% gray) |
| **Small classifier (Synth CNN)** | 0.08 | – | 0.26 (0.14 on real clips) |
| **GPT-6 Astra** | 0.39 → 0.75 → **0.82** | 0.30 → 0.46 → **0.56** | 0.03 → 0.15 → 0.17 |
| **GPT-6.1 Sol** | **0.46** → 0.68 → 0.67 | 0.22 → 0.43 → 0.37 | 0.04 → 0.16 → **0.19** |
| **Claude Opus 5.5** | 0.42 → 0.47 → 0.42 | 0.04 → 0.13 → 0.13 | 0.11 → 0.13 → 0.12 |
| **Claude Sonnet 5.5** | 0.30 → 0.44 → 0.28 | 0.04 → 0.23 → 0.13 | 0.09 → 0.09 → 0.09 |
| **Gemini 3.8 Flash** | 0.19 → 0.19 → 0.19 | 0.22 → 0.08 → 0.16 | **0.12** → 0.13 → 0.13 |
| **Kimi K3.1 Pro** | 0.22 → 0.22 → 0.27 | 0.17 → 0.11 → 0.06 | 0.11 → 0.13 → 0.13 |

Table 5 provides the sharpest causal cut in the entire paper:
- **With chart anchors, information is sufficient and specs work dramatically**: The analytical baseline hits 1.00 on synthetic charts and 28/30 (0.83, zero variance across all 15 ALEXA 35 EI stops) on real charts, confirming ample discriminative pixel signal; adding specs + guide boosts GPT-6 Astra to **0.82** on synthetic charts and **0.56** on real charts, proving top models truly comprehend white papers and can quantitatively compare structured patches.
- **Without chart anchors, specs largely fail**: On 18%-gray-aligned `synth_scene` with content priors removed, the blind analytical baseline reaches **0.71**, yet all 11 models score just **0.03–0.12** on frames alone and peak at **0.19** even with full formulas and the 6-step guide (which includes gray-card-independent black-level, clipping-plateau, and gamut steps). **The bottleneck is therefore not parameter memorization, but the inability to read pixel values quantitatively across complex natural images.**
- **Single-frame instability audit (Table 10)**: Querying the 25% / 50% / 75% frames of the same real clip individually yields similar marginal accuracies (within $\le 0.02$), yet cross-frame agreement on the same clip falls to **0.17–0.62**, highlighting severe sampling variance under single-frame scoring.

### 4.4 Scope Boundaries & Methodological Reflections

1. **Interpretive boundary of tool-free evaluation**: Disallowing external tools measures the model's "naked-eye visual" floor, not necessarily "AI utility inside a real grading pipeline"—granting eyedropper tools, waveform renderers, and Python pixel-analysis scripts would likely bridge much of this specification–measurement gap.
2. **Performance regressions when adding long guides**: Regressions in Claude Sonnet 5.5 (synthetic chart 0.44 → 0.28), Gemini 3.1 Pro, and Kimi K3.1 Pro (halving accuracy on real charts after adding specs) reveal **long-context specification distraction and prompt sensitivity**—not all models reliably digest dense numerical tables.
3. **Class imbalance & 8-bit boundary**: Real-set counts range from 5 to 54 clips, and native 10-bit inputs as well as graded-footage inversion remain future extensions.

## 5. Takeaways for Evaluation & Auditing (Judge)

### 5.1 Institutionalize the "Anti-Shortcut Diagnostic Battery" as a Judge Gate
- **Anchored Mechanism**: Using four lightweight, bias-free probes, CameraLogBench proves that raw accuracy mistakes 20% prior-driven guessing for visual skill—most powerfully through surface-identical twin counterfactuals.
- **Engineering Practice**: When auditing any objective or semi-objective classification/MCQ benchmark, mandate four standardized diagnostic checks in the Judge pipeline:
  1. **Input-absent blind test (`input_absent` / `text_only`)**: Strip images, code context, or retrieved docs and re-run; failure to abstain or above-chance accuracy flags immediate prompt/option leakage.
  2. **Ground-truth-absent twin probe (`answer_absent`)**: Duplicate items and remove the true option (remapping ground truth to "Cannot be determined / None of the above"), tracking **Switch Rate on originally correct items** alongside `dual` (correct on original AND properly abstaining on absent-answer twin)—only low Switch Rate and high Dual verify real grounding.
  3. **Same-semantics counterfactual perturbation & Same-Answer Share**: Hold high-level semantics fixed while varying the underlying target attribute (e.g., `reencode`, semantics-preserving code dataflow edits, counterfactual RAG evidence), using Same-Answer Share to measure true evidence sensitivity.
  4. **Same-source deceptive hard negatives**: Analogous to the 13 low-contrast Log-like graded clips, specifically trapping surface-cue heuristics.
- **Boundaries & Pitfalls**: `answer_absent` probes require calibrated abstention, and the paper uncovers a counter-intuitive hazard—**adding lengthy reference specs caused GPT models' probe abstention to collapse from 0.46 to 0.12**! Whenever a Judge introduces RAG or spec contexts, it must **re-run abstention probes in tandem** to catch contexts that inflate main accuracy while triggering severe overconfident hallucination.

### 5.2 Hardening Deterministic Scorers: CircularEval, Strict Denominators & Macro Averages
- **Anchored Mechanism**: `cameralogbench/eval/score.py` exemplifies disciplined scorer engineering: 2-way option rotation (`--rotations 2`) with `circ`/`agree`/`pos_max` tracking, strict retention of parse/API failures in the denominator without backfilling, mandatory side-by-side reporting of `Per-Class Avg.` and `Always Majority`, and locking `PROMPT_VERSION` + reference-doc SHA-1 into `request_hash`.
- **Engineering Practice**: Enforce four non-negotiable standards across our evaluation harnesses and Judge scorers: (1) enable at least 2-way option permutation on all MCQs and co-report `acc` alongside all-rotation-correct `circ`; (2) surface `parse_err` and API failure rates transparently, banning silent drops or resampling; (3) whenever max:min class counts exceed $2:1$, require **Majority Baseline** and **Per-Class Macro Avg.** in the primary leaderboard table; (4) version-lock prompts and attached references via content hashes so silent wording edits never invalidate historical comparisons.
- **Boundaries & Pitfalls**: Full factorial rotation (e.g., 17! permutations) is API-prohibitive; 2-way rotation is a practical compromise, yet as `score.py` warns, small rotation counts naturally raise `pos_max` above uniform—always interpret `pos_max` against the ideal answer key's `pos_gold` rather than mistaking gold-letter sampling noise for model position bias.

### 5.3 Auditing Benchmark Signal Quality & Physical Solvability with Analytical + Lightweight Baselines
- **Anchored Mechanism**: When all frontier LLMs score 10%–20% on a multimodal or specialized benchmark, a Judge's first question should not be "why are models weak?" but "**is the task actually solvable, or did downsampling/truncation destroy the signal?**" CameraLogBench's formula baseline hits 28/30 (0.83) on real charts and 0.71 on 18%-gray synthetic scenes (with zero drop from 16-bit to 8-bit lossless), refuting signal-loss concerns, while scoring 0.09 on unreferenced real clips to honestly delineate physical ill-posedness under unknown exposure.
- **Engineering Practice**: During Judge dataset acceptance ("solvability & quality vetting"), run a **dual-anchor health check**:
  - **Solvability upper-bound anchor (Domain Analytic / Oracle Baseline)**: Run a training-free physical formula, static analyzer, or rule-based solver on both ideal and real splits to confirm target features survive input representation (resolution, bit depth, frame sampling, context truncation).
  - **Shortcut lower-bound anchor (Frequency / Content-Only / Synthetic Baseline)**: Run majority predictors, surface-feature small models, and same-semantics perturbations; if shallow baselines score high easily, immediately raise a "shortcut contamination" red flag.
- **Boundaries & Pitfalls**: An analytical baseline reflects only the ceiling of one explicit physical model (here, the formula baseline assumes 18% mean gray and therefore trails GPT-6 Astra's 0.27 on real footage with varied exposure); treat it as an **information-solvability probe** rather than an absolute ceiling.

### 5.4 Multi-Tier Prompt Control Ladders: Converting Scalar Scores into Actionable Error Attribution
- **Anchored Mechanism**: Crossing `text_only → frames_only → +spec → +spec+guide` with `synth_chart / real_chart / synth_scene / real_clips` pinpoints why models fail: strong models leap from 0.39 to 0.82 on charts once given specs, yet stall at 0.19 on natural scenes—proving the bottleneck is quantitative pixel readout rather than memorization—while exposing **long-context specification fragility** in models that drop once docs are added (Gemini 3.1 Pro, Kimi K3.1 Pro, Claude Sonnet 5.5).
- **Engineering Practice**: For specialized domain evaluations, Judges should replace single zero-shot scores with **Scaffolded Evaluation**: minimally separating `blind / no-reference`, `+spec/docs` (measuring rule comprehension and long-context noise robustness), and `+methodology/tools` (measuring execution ceiling). Each gap maps directly to an actionable engineering fix (large `+spec` gain → long-tail knowledge gap for RAG/SFT; `+spec` regression → long-context instruction fragility; flat `+spec` with large `+tool` gain → missing precision observation tools).
- **Boundaries & Pitfalls**: Scaffold prompts must never leak test-set label distributions or embed test-specific hacks (notice how CameraLogBench even includes an unverified community fit for `D-Log M` in the digest and locks a single document hash across all items); also ensure methodology guides do not degenerate hard reasoning tasks into rote lookup.

### 5.5 Guarding Against Clip-Level Sampling Variance via Multi-Frame / Multi-View Consistency Audits
- **Anchored Mechanism**: Appendix F (Table 10) uncovers a commonly ignored video-evaluation hazard: querying 25%, 50%, and 75% frames of the same clip individually produces nearly identical marginal accuracies (within $\le 0.02$), yet within-clip agreement across those three frames plunges to **0.17–0.62**.
- **Engineering Practice**: Whenever an evaluation targets a **clip-level or global property** (video encoding, repository-wide architecture, global document attributes, multi-turn persona consistency), Judges auditing the sampling protocol must check **Intra-Item Multi-View Consistency**. If single-view agreement is low, mandate multi-frame/multi-slice joint inputs and report cross-view agreement as a stability metric so arbitrary timestamp draws do not shuffle leaderboard rankings.
- **Boundaries & Pitfalls**: Multi-frame joint inputs scale multimodal token cost linearly; run lightweight ablations (like 1-frame vs. 3-frame here) to locate the knee of the variance–cost curve, and do not demand cross-frame answer identity on localized temporal event tasks.

## 6. References & Provenance

- Original Collection Entry: [22-multimodal-media-benchmark.md](../../Material-Collection/22-multimodal-media-benchmark.md)
- Paper (arXiv:2611.32172; verified full text, Tables 1–5, Appendices A–G, and Tables 6–11): <https://arxiv.org/abs/2611.32172>
- Official Code & Evaluation/Scorer Repository (verified README, `eval/prompts.py`, `eval/score.py`, `curves.py`, `evidence.py`, and `reference/digest_ext2.md`): <https://github.com/MediaStorm-Tech/MediaStormBench>
- Official Project Page & Live Leaderboard (frontend SPA; incremental leaderboard entries such as Gemini 4 Carbon / Qwen4-Max verified via the official GitHub README): <https://tech.ysjf.com/mediastormbench>
- Hugging Face Dataset (including 3 GB evaluation frames and 276 GB raw ProRes footage): <https://huggingface.co/datasets/mediatech-tech/MediaStormBench>
- WeChat Official Release Post (original collection entry; all technical details above verified against the full arXiv paper and GitHub source): <https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw>
