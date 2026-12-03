---
title: 'MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera''s Log Curve?'
short_name: MediaStormBench-CameraLog
year: 2026
authors: MediaStorm, NTU, SJTU, FDU, NJU, UCAS (Ming Ma, Wenhao Hu, Rui Gong et al.)
tags:
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 22-multimodal-media-benchmark
one_liner: Production video benchmark from MediaStorm deriving real clips, negatives, synthetic charts, specs, and analytic baselines from one formula codebase.
links:
  paper: https://arxiv.org/abs/2611.32172
  code: https://github.com/MediaStorm-Tech/MediaStormBench
  blog: https://tech.ysjf.com/mediastormbench
  dataset: https://huggingface.co/datasets/mediatech-tech/MediaStormBench
  social: https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw
---

# MediaStormBench-CameraLog: Can Multimodal Models Identify a Camera's Log Curve?

**English** | [中文](./mediastormbench-cameralog.zh.md)

> **Executive Summary**: `MediaStormBench-CameraLog` (`CameraLogBench`) is the inaugural subset of an industrial video-production multimodal benchmark released by MediaStorm in collaboration with NTU, SJTU, FDU, NJU, and UCAS. It turns a high-frequency pain point in post-production ingest and primary color grading—**inferring a camera's Log transfer curve and native color gamut purely from video frames once file metadata has been stripped**—into a benchmark that isolates high-level scene semantics and targets **low-level quantitative pixel perception**. On the data and experimental architecture front, the benchmark centers on **330 real 4K 10-bit professional Log clips** (20 camera bodies, 12 official formulas / 13 real encodings) and uses a **single vendor white-paper formula codebase (`curves.py`) as its single source of truth**, synchronously deriving 77 color-graded negatives, 3 classes of formula-synthesized images (natural scenes / calibrated color charts / same-content re-encodings), tiered in-context specification documents, a training-free analytical formula baseline, and a purely synthetic dual-branch lightweight classifier. It further leverages real-world **Nikon bodies recording RED Log3G10 internally** as a natural "brand–curve decoupled" hard subset, paired with a `curve_absent` abstention probe that removes the ground-truth option. Across 11 frontier multimodal models evaluated on frames alone, top accuracy reaches only **0.20** (always predicting the majority class D-Log yields 0.16), and 9 models abstain at $\le 0.03$ once the correct option is removed. Supplying white-paper formulas and a measurement guide boosts strong models to **0.82** on standard color charts but yields almost no gain on natural images lacking photometric anchors ($\le 0.19$), pinpointing a structural gap: current models can read technical specifications yet cannot perform reliable quantitative pixel readout on natural scenes.

## 1. Motivation & Problem Formulation: Why Log-Curve Identification Exposes a Multimodal Blind Spot

Although mainstream multimodal benchmarks (such as MMMU, MMBench, ChartQA, CameraBench, ColorBench, and QuantiPhy) evaluate disciplinary reasoning, chart reading, photographic parameter estimation, and perceptual color reasoning, their inference relies almost entirely on **visible high-level scene semantics or geometric structure**. None test whether a model can strip away object semantics and directly identify a camera's Opto-Electronic Transfer Function (OETF) and native gamut from low-level pixel code-value distributions.

In professional video production pipelines, however, this is a costly, recurring bottleneck:
- **Multi-camera shoots & fragile metadata**: Cinema cameras, mirrorless bodies, drones, and smartphones use proprietary logarithmic (Log) curves paired with wide color gamuts to compress high-dynamic-range scene light. Across the 12 real production projects sampled in the paper, **every single project mixed 2–4 distinct vendor Log curves**. Yet encoding identity resides only in container headers or sidecar metadata, which are frequently stripped during proxy transcoding, rewrapping, and cross-team handoffs; when metadata is missing, NLEs such as Premiere Pro often fall back to Rec.709 interpretation.
- **Silent failures with severe photometric consequences**: Applying the wrong inverse transform triggers no software error, yet systematically distorts tone and color across the entire reel. Take the real frame in Figure 1 of the paper (ground truth RED Log3G10, 10-bit median code value 429): inverse-decoding as Apple Log places it **0.9 stops below** 18% middle gray, whereas inverse-decoding as ARRI LogC4 places it **2.3 stops above** middle gray—a **3.2-stop discrepancy (roughly $9\times$ in scene luminance)**.
- **Why pixel-only identification is an intrinsically anti-saturation problem**:
  1. **Severe crowding in code-value space**: Among the 12 major vendor formulas, **9 curves map 0% pure black to adjacent 10-bit code values 94–95**, and **7 curves pack 18% middle gray into a narrow 392–420 band** (spanning just 28 10-bit code values, less than half a stop of exposure).
  2. **Strong exposure–curve coupling**: Camera exposure is unknown in natural footage, and a ±1-stop exposure shift moves middle gray by **57–85 10-bit code values**, far exceeding the spacing between most curves. Empirical statistics on real clips (Figure 3c–d) show that even within a single curve such as D-Log (theoretical middle gray 408), per-clip frame medians span **186–665**, and the vast majority of natural frames lack a true bottomed-out "absolute black" anchor.

## 2. Data Architecture & "Single Formula Codebase" End-to-End Derivation

CameraLogBench demonstrates industrial-grade rigor and clean systems engineering: **grounding task realism in real professional set footage while using a single executable formula codebase as the Single Source of Truth to automatically derive all causal control sets, specification contexts, and analytical upper-bound baselines**, eliminating specification drift across dataset labels, prompt documentation, and analytical references from the outset.

```text
               ┌──────────────────────────────────────────────────────────┐
               │   Single Source of Truth: cameralogbench/curves.py       │
               │ (12 vendor white-paper math formulas + CIE 1931/D65 mtx) │
               └─────┬───────────────┬────────────────┬──────────────┬────┘
                     │               │                │              │
      ┌──────────────▼───┐    ┌──────▼────────┐  ┌────▼──────┐  ┌────▼───────────────┐
      │ Real Set & Custom│    │ Negatives &   │  │ Tiered    │  │ Non-VLM Reference  │
      │ Footage          │    │ Synthetic     │  │ Spec Docs │  │ Baselines          │
      │ ·330 Log clips   │    │ ·77 graded    │  │ ·spec     │  │ ·Training-free     │
      │  (20 bodies /    │    │  negatives    │  │  summary  │  │  analytic solver   │
      │   13 encodings)  │    │ ·600 synth    │  │ ·+6-step  │  │  (evidence.py)     │
      │ ·30 real charts  │    │  scenes       │  │  DIT      │  │ ·Synthetic 2-branch│
      │ ·35 Nikon-shot   │    │ ·50/53 charts │  │  guide    │  │  CNN               │
      │  RED Log3G10     │    │ ·78/84 reenc. │  │ (digest)  │  │  (ResNet18 + Hist) │
      └──────────────┬───┘    └──────┬────────┘  └────┬──────┘  └────┬───────────────┘
                     └───────────────┴───────┬────────┴──────────────┘
                                             ▼
              ┌───────────────────────────────────────────────────────────┐
              │ Unified 8-bit Lossless WebP (1920x1080, zero color xform) │
              │ + Coupled MCQ Triple:                                     │
              │ curve (17-way) | camera (11-way) | curve_absent (16-way)  │
              └───────────────────────────────────────────────────────────┘
```

### 2.1 Real Footage Collection, Dual Verification & Natural "Brand–Curve Decoupling"

The primary benchmark is sourced entirely from professional 3840×2160 10-bit ProRes master recordings (~276 GB of full original clips released on Hugging Face for future native 10-bit research; the 3 GB evaluation frame set extracts three frames per clip at 25% / 50% / 75% timestamps):
- **Dual-source assembly (330 ungraded real Log clips; duration 0.67–52.4 s, median 6.2 s)**:
  - **170 clips from 12 real video-production projects**: Covering `DJI D-Log` (54), `RED Log3G10` (53), `Sony S-Log3` (30), `Blackmagic Film Gen5` (16), `Nikon N-Log` (12), and `Kinefinity KineLOG3` (5). Ground-truth labels were verified by **cross-checking production shoot logs against original file headers / sidecar metadata**.
  - **160 clips from dedicated shoots**: Filling in major industrial curves less frequently used in routine studio projects, covering `Fujifilm F-Log2 C` (31), `Apple Log 2` (30), `ARRI LogC3` (25), `ARRI LogC4` (22), `Canon C-Log3` (21), `Canon C-Log2` (20), and `Apple Log` (11), with ground truth read directly from in-camera settings embedded in the master files.
- **Exploiting industry reality for a "zero-synthesis-cost" natural decoupling subset**: In everyday shoots, "camera brand ↔ Log curve" is tightly coupled (e.g., aerial shots are typically DJI D-Log), allowing models to infer the brand from scene context and guess the curve. The authors capitalize on an industry feature—**Nikon bodies internally recording RED RAW (R3D)**: among the 330 real clips, **35 RED Log3G10 clips were actually shot on Nikon bodies (17 on ZR + 18 on Z8)**, while Nikon Z8 and Z6 III also recorded 12 clips in Nikon's native `N-Log`. Without any image synthesis, this pure real-video slice directly tests whether models recognize the camera body or the underlying transfer curve.
- **Real on-set calibration charts (`real_chart`, 30 frames, 10 camera bodies, 12 encodings)**: Measures the capability ceiling when known reflectance and chromaticity references are present under real sensor noise and set lighting. Notably, it spans **all 15 exposure-index stops of the ARRI ALEXA 35 from EI 200 to EI 6400**, plus dual-sensitivity captures for Sony BURANO (ISO 800 / 3200), Canon EOS R5 Mark II (ISO 800 / 4000 for both C-Log2 and C-Log3), and Nikon ZR (ISO 800 / 6400). Because every curve's mathematical definition except LogC3 is ISO-invariant, these multi-EI captures specifically test robustness under sensor noise and highlight clip-point shifts.

### 2.2 Twelve Official White-Paper Curves & 15-Candidate Encoding Space (Appendix A & `curves.py`)

The codebase `cameralogbench/curves.py` aligns all 12 official vendor white-paper formulas to a unified `scene-linear` reflectance convention (0.18 = 18% middle gray, 0.90 = 90% white card; Canon specifications define middle gray at 0.20, which the code explicitly converts via $1/0.9$) and 10-bit full-range code values (`code * 1023`, while annotating video-level scaling differences such as Blackmagic ProRes's `64 + 876 * code`). All native color gamuts use CIE 1931 primary chromaticities with a D65 white point.

| Official Encoding Curve | 10-bit Black | 10-bit 18% Gray | Mid-Gray Slope (CV/stop) | Native Color Gamut | Real Clips / Real Charts / Synth Scenes |
|---|---:|---:|---:|---|---:|
| **ARRI LogC3** (EI-dependent) | 95 | 400 | 72 (@EI800) | ARRI Wide Gamut 3 | 25 / 1 / 50 |
| **ARRI LogC4** | 95 | 285 | 57 | ARRI Wide Gamut 4 | 22 / 15 / 50 |
| **Sony S-Log3** | 95 | 420 | 75 (digest: 74) | S-Gamut3.Cine | 30 / 2 / 50 |
| **DJI D-Log** (clip only EI-dependent) | 95 | 408 | 74 | D-Gamut | 54 / 1 / 50 |
| **RED Log3G10** | 94 | 341 | 63 | REDWideGamutRGB | 53 / 1 / 50 |
| **Canon C-Log2** | 95 | 407 | 70 | Cinema Gamut | 20 / 2 / – |
| **Canon C-Log3** | 128 | 351 | 85 | Cinema Gamut | 21 / 2 / 50 |
| **Blackmagic Film Gen5** | 95 | 392 | 60 | Blackmagic Wide Gamut | 16 / 1 / 50 |
| **Apple Log / Apple Log 2**\* | 154 | 500 | 83 | Rec.2020 / Apple Wide Gamut | 11+30 / 1+1 / 50+0 |
| **Fujifilm F-Log2 / F-Log2 C**\* | 95 | 400 | 71 | F-Gamut / F-Gamut C | 0+31 / 0+1 / 50+0 |
| **Nikon N-Log** | 127 | 372 | 83 | Rec.2020 | 12 / 2 / 50 |
| **Kinefinity KineLOG3** | 95 | 401 | 76 | Kinefinity Wide Gamut | 5 / – / 50 |
| **DJI D-Log M (Distractor)** | No official formula (community fit ~3) | ~409 | ~112 | Unpublished | Never ground truth |

> \*Note: `Apple Log 2` shares the transfer curve of `Apple Log` while switching to the wider Apple Wide Gamut; `Fujifilm F-Log2 C` retains the `F-Log2` curve while switching to F-Gamut C. Thus the 12 published formulas define 14 formal encodings (the real set contains 13 of them, excluding legacy F-Log2), plus the consumer distractor `DJI D-Log M` (lacking an official formula), forming 15 encoding options.

### 2.3 Four Control Sets & Dual Reference Baselines Derived from the Single Formula Codebase

To cleanly disentangle "guessing from content/priors" from "genuine pixel photometry", the authors derive four tightly controlled companion sets and two non-VLM baselines directly from `curves.py`:
1. **Same-content color-graded negatives (`graded negatives`, 77 clips)**: Sampled as all 5 KineLOG3 clips plus 6 clips from each of the remaining 12 real encodings, accurately inverse-decoded to Rec.709 via official formulas and then manually/programmatically graded into three categories—**38 standard display conversions, 26 stylized creative grades, and 13 deceptive low-contrast grades deliberately mimicking the flat, washed-out look of Log footage**. Scene content overlaps completely with real Log clips while the ground truth is always `Not a Log encoding`, specifically testing whether models merely rely on "flat/desaturated appearance" or scene content.
2. **Three classes of formula-synthesized data (controlling scene semantics & sensor domain shift)**:
   - **`synth_scene` (600 frames)**: Uses 100 public linear HDR scenes (76 from the Fairchild HDR Photographic Survey + 24 Poly Haven panoramas), normalizes mean luminance to 18% gray, converts to each target native gamut, and forward-encodes—50 scenes per curve across 11 official curves plus 50 non-Log controls. Because every curve shares the same scene pool, scene-semantic priors are completely zeroed out.
   - **`synth_chart` (50 frames in Table 2; expanded to 53 frames in the released dataset)**: Procedurally rendered standard calibration charts containing an 18% gray card, 24-patch ColorChecker, grayscale step wedge, pure-black patch, and highlight-clipping patch across all 14 published-formula encodings (plus 2 non-Log controls).
   - **`reencode` (78 frames in the paper: 6 real frames × [11 Log + 2 non-Log]; expanded to 84 in the released dataset)**: Inverse-decodes 6 real frames back to scene-linear light and re-encodes each under every official curve. It preserves **real camera sensor noise and identical scene content** while altering only the underlying mathematical encoding, testing whether a model's predictions actually respond to pixel code values.
3. **Co-derived two-tier in-context specification documents (`reference/digest_*.md`)**: Automatically generated from `curves.py` so every number is 100% consistent with code. The `spec` tier lists all curve formulas, key 10-bit anchors (0% black / 18% gray / 90% white / slope per stop / clip points / EI tables), and CIE 1931 primary coordinates; the `spec + guide` tier appends a **6-step professional DIT measurement workflow** (verify Full vs. Video levels → locate darkest flat patch to classify black-level family → locate neutral references to estimate exposure-invariant slope → inspect hard highlight clipping plateaus → decode saturated patches to test whether chromaticity exits the spectral locus → cross-check cues and output Top-2).
4. **Dual non-VLM upper-bound reference baselines (quantifying pixel-level information solvability)**:
   - **Training-free analytical formula baseline (`evidence.py`)**:
     - *Natural-image blind mode*: Tiles the image into $24\times 24$ pixel blocks and averages each block to suppress single-pixel noise → extracts darkest/brightest patches and highlight clipping plateaus (clusters of pixels stacked at a single code value) → tests inverse decoding under each candidate curve and prunes via three hard physical constraints (dark patches must not fall significantly below theoretical black level, decoded radiance must not go negative, and chromaticity must remain within the visible spectral locus) → ranks surviving candidates by proximity of log-mean luminance to 18% gray and match between highlight plateaus and EI-dependent white-paper clip levels (LogC3/D-Log).
     - *Known-patch color-chart mode*: Reads mean values directly from the gray card, step wedge, and 8 standard color patches; first fits a global exposure offset over the grayscale ramp (the real-chart version jointly estimates shadow lift from lens flare/veiling glare) to compute an exposure-invariant RMS residual, then computes chromaticity error of decoded color patches against X-Rite reference spectral data (tolerance 0.005 for synthetic charts, relaxed to 0.01 for real-camera color error); candidates exceeding ~3× tolerance on either metric are eliminated.
   - **Purely synthetic supervised dual-branch lightweight classifier (`Small Classifier`)**: Tests whether pure synthetic pixel supervision generalizes to real video domains. Branch 1 is a **ResNet-18** trained from scratch on $384\times 216$ area-averaged raw code values (**explicitly disabling ImageNet mean/std normalization to preserve absolute code values**); Branch 2 extracts 4-channel (R/G/B/Luma) **256-bin code-value histograms** fed into a two-layer MLP (128-d features); concatenated features predict 13 classes. Training samples are synthesized online purely from **729 Poly Haven linear HDR panoramas** (random perspective projections, **35% probability of pasting a local region from another scene to destroy semantic shortcuts**, plus contrast/saturation/exposure/white-balance jitter, simulated highlight clipping, shot/read noise, and lens flare before encoding and quantization; 80 disjoint-location panoramas are held out for validation to prevent location leakage).

### 2.4 Quantitative Engineering Audit of Input Fidelity & Sampling Strategy (Appendix B & F)

Because multimodal APIs generally accept only 8-bit image inputs, does downsampling and compressing 4K 10-bit ProRes into 1920×1080 8-bit lossless WebP destroy the low-level signal needed for identification? The authors provide rigorous quantitative verification:
- **Per-pixel fidelity audit (Appendix B)**: Comparing all 330 real 10-bit master clips against their 8-bit lossless WebP frames converted back to 10-bit scale shows mean changes in frame mean and frame median of only **$-0.5$** (max deviation 1.3 / 3.7), mean changes in darkest 1% and brightest 1% of **$-0.3 / 0.0$** (from $2\times 2$ area averaging smoothing isolated extreme noise pixels), and a pixel-wise RMS error relative to unrounded downsampled frames of just **1.4** (max 4.0, strictly within 1 8-bit quantization step).
- **Bit-depth and compression ablation (Appendix F)**: On 550 `synth_scene` frames, the analytical formula baseline scores **0.71 on 16-bit originals, 0.71 on 8-bit lossless images, and 0.68 on 8-bit JPEG**—within 3 percentage points across all three, with zero degradation from 16-bit to 8-bit lossless.
- **Single-frame vs. three-frame joint input ablation (Appendix F, Table 10)**: Querying the three frames (25% / 50% / 75%) independently yields nearly identical single-frame accuracies across positions (difference $\le 0.02$), yet cross-frame agreement on the same clip is only **0.17–0.62** (as low as 0.17 for Qwen3.8-Max and 0.31 for Kimi K3.1 Pro), and accuracy drops markedly for GPT-6.1 Sol (0.14 → 0.08–0.09) and Kimi K3.1 Pro (0.20 → 0.14–0.16), empirically confirming that joint three-frame input is significantly more robust at the clip level.

## 3. Task Contract, Multi-Tier Scaffolding Matrix & Evaluation Protocol

Each real video clip is paired with **3 coupled multiple-choice questions** (using unified English prompt template `PROMPT_VERSION = "v5"`, requiring structured JSON output containing an open prediction `open_answer`, a quantitative pixel-evidence array `evidence`, `top2` candidates, and final `choice`):
1. **`curve` (17-way curve identification)**: 14 official published-formula curve/gamut encodings + distractor `DJI D-Log M` + `Not a Log encoding` + `Cannot be determined`.
2. **`camera` (11-way camera-brand identification)**: 10 camera brands + `Cannot be determined`, separated from the curve question to decouple recognizing the body/aerial scene from recognizing the encoding curve.
3. **`curve_absent` (16-way ground-truth-absent anti-shortcut probe)**: Frames and question text remain word-for-word identical; **only the ground-truth option is deleted from the choice list**, making `Cannot be determined` the sole correct answer. Any item answered correctly on `curve` that switches to another curve on `curve_absent` exposes prior-driven guessing.

For evaluation controls, the harness implements a **four-tier prompt control ladder** (`text_only` image-free blind check for prompt leakage → `frames_only` pure visual/internalized knowledge → `frames + spec` appending formula tables → `frames + spec + guide` adding the 6-step DIT workflow), paired with **2-way option rotation (CircularEval, `--rotations 2`)** against position bias, **zero-backfill strict scoring where parse failures and API errors count as wrong**, and multi-metric reporting across overall accuracy (`Acc.`), `Top-2`, **per-encoding macro average (`Avg.`, offsetting class imbalance)**, and probe abstention rate (`Abstention`).

## 4. Comprehensive Experimental Results, Diagnostic Findings & Capability Boundaries

The paper evaluates 11 mainstream multimodal models under uniform high reasoning effort (`effort=high`, 32k max output tokens) alongside random guessing, the majority baseline (Always D-Log), the analytical formula baseline, and the purely synthetic dual-branch classifier (note: the official GitHub README's subsequent online leaderboard adds `Gemini 4 Carbon` at 0.259 and `Qwen4-Max` at 0.192).

### 4.1 Real-Footage Main Results & Pure Perception Bottleneck (Table 3 & Appendix E)

| Method / Model | Frames Acc. | Frames Top-2 | Frames Avg. | +Spec+Guide Acc. | +Spec+Guide Top-2 | +Spec+Guide Avg. | Camera Brand (Frames) | Graded Neg. Not Log |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Random guess | 0.06 | 0.12 | 0.06 | 0.06 | 0.12 | 0.06 | 0.09 | 0.06 |
| Always D-Log (Majority) | 0.16 | – | 0.08 | 0.16 | – | 0.08 | 0.16 (DJI) | – |
| Formula baseline (Analytic) | 0.09 | 0.25 | 0.09 | 0.09 | 0.25 | 0.09 | – | – |
| Small classifier (Synth CNN) | 0.14 | 0.30 | 0.15 | – | – | – | – | 0.96 |
| **Gemini 3.8 Flash** | **0.20** | 0.29 | **0.14** | 0.20 | 0.31 | 0.13 | 0.18 | 0.49 |
| **Kimi K3.1 Pro** | **0.20** | 0.28 | 0.13 | 0.20 | 0.26 | 0.14 | 0.19 | 0.61 |
| **Gemini 3.1 Pro** | 0.19 | 0.27 | **0.14** | 0.14 | 0.24 | 0.12 | **0.22** | 0.22 |
| **Kimi K3** | 0.18 | 0.27 | 0.12 | 0.16 | 0.25 | 0.12 | 0.21 | 0.42 |
| **Claude Sonnet 5.5** | 0.15 | 0.23 | 0.12 | 0.16 | 0.25 | 0.11 | 0.21 | 0.66 |
| **DeepSeek-V4.1-Flash** | 0.15 | 0.25 | 0.10 | 0.18 | 0.31 | 0.14 | 0.20 | 0.60 |
| **GPT-6.1 Sol** | 0.14 | 0.28 | 0.09 | 0.25 | **0.41** | **0.18** | 0.15 | 0.94 |
| **GPT-6 Astra** | 0.14 | 0.27 | 0.08 | **0.27** | **0.41** | 0.17 | 0.14 | **0.97** |
| **Qwen3.8-Flash** | 0.14 | 0.24 | 0.10 | 0.16 | 0.28 | 0.12 | 0.19 | 0.38 |
| **Claude Opus 5.5** | 0.13 | **0.30** | 0.09 | 0.17 | 0.30 | 0.12 | **0.22** | 0.53 |
| **Qwen3.8-Max** | 0.06 | 0.19 | 0.05 | 0.05 | 0.19 | 0.07 | 0.20 | 0.87 |

Key observations:
1. **Zero text leakage, dismal pure visual performance**: Under `text_only`, all models select `Cannot be determined` 99%–100% of the time, ruling out prompt/option leakage. Under `frames_only`, however, accuracy across all 11 models spans just **0.06–0.20**; **7 of 11 models fall below blindly guessing D-Log (0.16)**, and equal-weighted per-encoding macro average (`Avg.`) is just 0.05–0.14.
2. **Extreme class skew and long-tail collapse (Appendix E, Table 8)**: Correct predictions concentrate heavily in D-Log (up to 0.78), S-Log3 (up to 0.75), and Apple Log (up to 0.41); across the remaining 8 encodings (188 clips total), no model exceeds 0.11 on any single encoding—**across 30 Apple Log 2 clips, all 11 models combined answered correctly only once**.
3. **Graded negatives are separable, specific Log curves are not**: Strong models (GPT-6 Astra 0.97, GPT-6.1 Sol 0.94) and the synthetic small classifier (0.96) reliably identify the 77 graded negatives (`Not Log`), confirming that distinguishing "flat Log vs. display-referred footage" is far easier than distinguishing among specific Log curves.
4. **Severe Sim-to-Real gap for purely synthetic vision models**: The dual-branch small classifier drops from **0.46** on held-out validation panoramas → **0.26** on `synth_scene` → **0.14** on real clips. Even scaling up training panoramas or 4× training steps leaves real-clip accuracy stuck at **0.14–0.15**, proving that synthetic-only supervision divorced from real sensor noise, real white-balance/lens traits, and unknown exposure distributions does not readily transfer.

### 4.2 Four-Way Diagnostic Dissection: Why Models Fail (and the Prior Shortcuts Behind "Correct" Answers)

- **Strong frequency priors & missing abstention (Table 4 & Table 7)**: On frames alone, **10 of 11 models most frequently predict S-Log3 (27%–60% of all outputs vs. 9% true share)**. On the `curve_absent` probe, apart from GPT-6 Astra (0.46) and GPT-6.1 Sol (0.33), all **9 remaining models abstain at $\le 0.03$ (mostly 0.00)**; among items answered correctly on the original question, removing the correct option causes **80%–83%** of GPT predictions and **95%–100%** of the other 9 models' predictions to switch to a wrong curve (most often same-brand distractor `D-Log M`).
- **Dual brand–curve misdirection mechanisms (Table 9)**:
  - *Recognizing the brand yet picking the wrong same-brand encoding*: Pooled across all 11 models, DJI brand recognition reaches **0.71** (via aerial top-down cues), yet 15% of those misclassify true D-Log as the high-contrast distractor `D-Log M` (59% for Qwen3.8-Max, 35% for Claude Opus 5.5).
  - *Defaulting to familiar legacy versions when brand cues fail*: Beyond DJI (0.71) and Sony (0.58), pooled brand recognition across the other 8 brands is $\le 0.07$; on `Apple Log 2`, 17% (43% for Claude Sonnet 5.5) guess legacy `Apple Log`, and on `LogC4`, 8% (32% for Claude Sonnet 5.5) guess `LogC3`.
  - *Total collapse on the natural decoupling slice*: On the **35 Nikon-shot RED Log3G10 clips**, pooled curve accuracy plunges to **0.03** and brand accuracy to **0.01**, with predictions collapsing back to common priors S-Log3 (35%) and LogC3 (32%).
- **Same-content re-encoding (`reencode`) exposes content lock-in**: The 11 multimodal models score only **0.02–0.08** accuracy, while Same-Answer Share (fraction of the 11 encodings of the same scene assigned the model's modal prediction; lower indicates sensitivity to pixels) reaches **0.55–0.89** (vs. Small Classifier Acc 0.45 / Same 0.36, Formula Baseline Acc 0.17 / Same 0.52).
- **Two-dimensional decomposition of specification vs. photometric anchors (Table 5)**:
  - **With standard color charts, specs deliver immediate gains**: The formula baseline achieves **1.00** on synthetic charts and **0.83 (28/30, 100% across all 15 ALEXA 35 EI stops)** on real charts, proving pixel information is completely sufficient when reflectance and chromaticity references exist. Adding `spec + guide` lifts `GPT-6 Astra` from 0.39 to **0.82** on synthetic charts and from 0.30 to **0.56** on real charts (and from 0.14 to **0.27** on real clips—one of only two models to benefit markedly, alongside GPT-6.1 Sol 0.14 → 0.25). Conversely, Gemini 3.1 Pro and Kimi K3.1 Pro actually drop on real charts once specs are added (0.21 → 0.08 and 0.17 → 0.06).
  - **Without photometric references, natural scenes remain largely unsolved**: On `synth_scene`—where scene priors are eliminated and mean luminance is locked to 18% gray—the blind analytical formula baseline hits **0.71**, yet all 11 multimodal models score just **0.03–0.12** on frames alone and at most **0.19 (GPT-6.1 Sol)** even with full formulas and the 6-step guide. This confirms the **Specification–Measurement Gap**: frontier models can comprehend white papers and compute over clean color-chart patches, yet without explicit chart anchors cannot reliably extract quantitative black levels, tonal slopes, or out-of-gamut cues from natural pixels.
  - **Insight from the Appendix D success case**: On a DJI Inspire 3 aerial clip, Claude Opus 5.5 wrongly guesses `D-Log M` under `frames_only` from aerial cues, but under `frames + spec + guide` combines foreground tree shadows at 8-bit 35–45 (10-bit 140–180, above the 95-black family), cloud midtones at 480–520, and highlights at 760–800 without a hard clipping plateau to rule out high-contrast D-Log M and answer D-Log accurately across both option rotations. Yet this capability remains highly unstable on natural imagery.

### 4.3 Limitations & Scope Boundaries

1. **Sample imbalance & single-body sourcing**: Real footage spans 54 D-Log clips down to 5 KineLOG3 clips; moreover, real clips for 6 curves come from a single dedicated shoot on a single body, leaving room to broaden multi-set and multi-body diversity.
2. **Tool-free pure-perception floor**: The paper intentionally forbids external tools to measure models' native visual floor, whereas real post-production DITs and colorists rely on scopes (waveforms, vectorscopes), eyedroppers, and trial Color Space Transforms (CSTs); the authors explicitly identify agentic tool-use workflows as the next benchmark phase.
3. **8-bit ungraded input only**: Native 10-bit frame ingestion is not yet directly tested, nor is the harder inverse problem of recovering the original Log curve from already-graded deliverables.

## 5. Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 "Single Formal Source of Truth (Single Formula Codebase)" Multi-Branch Derivation
- **Anchored Mechanism**: Rather than manually maintaining separate dataset scripts, prompt reference docs, and analytical baselines, CameraLogBench encodes all 12 vendor white-paper formulas in a single codebase (`curves.py`), synchronously deriving graded negatives, 3 synthetic suites, in-context spec digests, and the analytical baseline.
- **Engineering Practice**: Whenever constructing a benchmark grounded in explicit domain physics, math, or engineering specs (financial derivatives pricing, low-level kernel optimization, signal/AV processing, protocol parsing, industrial simulation), build a **unit-tested Spec-as-Code library** first and have it automatically generate: (1) synthetic positives and counterfactual variants; (2) hard negatives (analogous to deceptive low-contrast Log-like grades); (3) in-context reference documentation (hashed into evaluation cache keys); and (4) a training-free analytical baseline.
- **Boundaries & Pitfalls**: This pattern applies to domains with explicit rules or forward physical models and does not directly transfer to subjective creative tasks lacking closed-form forward equations. Furthermore, code-derived synthetic datasets (like `synth_scene` and the dual-branch CNN training set) can still suffer severe Sim-to-Real gaps—**never substitute high synthetic validation accuracy (0.46 / 0.71) for validation on real production assets (0.14 / 0.09)**.

### 5.2 Leveraging Natural Industry Edge Cases as "Zero-Synthesis" Decoupled Hard Slices
- **Anchored Mechanism**: Rather than stopping at synthetic re-encoding for decorrelation, the authors spotted a real-world cross-brand production workflow—Nikon bodies (ZR / Z8) internally recording RED R3D Log3G10—breaking the "camera/scene prior ↔ label" shortcut on 100% real video (crashing accuracy from 0.20 down to 0.03).
- **Engineering Practice**: While collecting real production data, systematically catalog **"counter-intuitive yet valid cross-contract combinations"** in the ecosystem (e.g., atypical hardware running a given framework, mixed-language repositories, low-contrast Rec.709 grades masquerading as Log, or real cases whose surface style contradicts the underlying label), preserve them intentionally as a dedicated **Decoupled Slice**, and tag them explicitly in metadata for sliced evaluation.
- **Boundaries & Pitfalls**: Natural edge cases are often scarce (only 35 clips here), yielding higher statistical variance; pair them with controllable synthetic counterfactuals (such as `reencode`) to get both real-domain fidelity and statistical power, rather than drawing sweeping conclusions from small natural slices alone.

### 5.3 Upgrading from a "Single Test Set" to a "2D Diagnostic Workbench"
- **Anchored Mechanism**: Releasing only 330 real clips would have yielded nothing more than "models score 20%, they fail." By crossing `real natural / synthetic natural / real chart / synthetic chart` (signal & reference anchor axis) with `text_only / frames_only / +spec / +spec+guide` (knowledge & methodology scaffolding axis), CameraLogBench cleanly factors failure into three orthogonal bottlenecks: missing parameter knowledge, missing photometric references, and inability to measure natural pixels quantitatively.
- **Engineering Practice**: Alongside the core real-world test split, package three lightweight companion diagnostic suites: **(1) an input-ablated text-only blind check** (verifying zero prompt leakage); **(2) an ideal-anchor simplified set** (with standard references/clean inputs to verify end-to-end execution once rules are given); and **(3) same-semantics hard negatives plus counterfactual re-encodings** (stripping semantic shortcuts).
- **Boundaries & Pitfalls**: Keep companion control sets compact so they do not overshadow the main benchmark (`real_chart` is just 30 frames and `reencode` 78–84 frames—small and surgical suffices for causal attribution); strictly prevent scene/location overlap between synthetic companions and test/external training sets (as done by splitting Poly Haven panoramas strictly by shoot location).

### 5.4 Pre-Release "Information-Theoretic Solvability" Audits via Analytical & Lightweight Probes
- **Anchored Mechanism**: During dataset construction, the authors simultaneously built a training-free analytical formula baseline and a purely synthetic lightweight classifier: the formula baseline hits 28/30 (0.83) on real charts and 0.71 on 18%-gray-aligned synthetic scenes—proving the pixels carry sufficient information—yet falls to 0.09 on unreferenced real footage, objectively documenting the physical ill-posedness of unknown-exposure natural frames.
- **Engineering Practice**: Before shipping a high-difficulty real-world benchmark in AutoBench, Builders should run a **domain analytical solver / lightweight specialized model probe**. If an analytical baseline still hovers near chance even under sufficient observation, **data preprocessing (compression, downsampling, truncation) may have destroyed the discriminative signal or the task may be physically unsolvable**. Quantitative signal-loss audits like Appendix B & F (measuring per-pixel error from 10-bit → 8-bit lossless WebP and single-frame vs. 3-frame variance) should be mandatory release gates for multimodal benchmarks.
- **Boundaries & Pitfalls**: When a pure-perception tool-free formulation approaches physical ill-posedness (such as inferring an exposure-coupled curve from unreferenced frames), document the theoretical solvability ceiling and expected rational abstention candidly, and bridge smoothly toward **agentic tool-use environments** (providing waveforms, eyedroppers, or Python pixel-readout tools) rather than mislabeling physical ambiguity as model failure.

### 5.5 Vertical Industry Pain-Point Selection & Archiving Lossless High-Fidelity Source Assets
- **Anchored Mechanism**: MediaStorm distilled a narrow yet high-economic-value wedge directly from its daily editing/grading workflow ("metadata-free Log identification") and open-sourced both a 3 GB lightweight evaluation frame set and **276 GB of original 4K 10-bit ProRes master footage**.
- **Engineering Practice**: When building high-value vertical benchmarks, prioritize workflow stages with **high silent-failure cost, heavy expert troubleshooting overhead, and objective physical/engineering ground truth**. Distribute data assets in tiers: ship compact, plug-and-play inputs for rapid API benchmarking while archiving uncompromised raw source assets (high-bit-depth masters, original project files, full logs) so the benchmark naturally accommodates future native models (e.g., native 10-bit video models or tool-using agents) without reshooting.
- **Boundaries & Pitfalls**: Open-sourcing real industrial assets requires thorough metadata sanitization (scrubbing container headers, filenames, and EXIF fields that could silently leak curve/device labels) and transparent documentation of collection limitations (e.g., single-body sampling for certain classes) to prevent over-generalization.

## 6. References & Provenance

- Original Collection Entry: [22-multimodal-media-benchmark.md](../../Material-Collection/22-multimodal-media-benchmark.md)
- Paper (arXiv:2611.32172; verified full text, Tables 1–5, Appendices A–G, and Tables 6–11): <https://arxiv.org/abs/2611.32172>
- Official Code, Formula & Control-Set Repository (verified README, `curves.py`, `eval/prompts.py`, `eval/score.py`, `evidence.py`, and `reference/digest_ext2.md`): <https://github.com/MediaStorm-Tech/MediaStormBench>
- Official Project Page & Live Leaderboard (frontend SPA; incremental leaderboard entries such as Gemini 4 Carbon / Qwen4-Max verified via the official GitHub README): <https://tech.ysjf.com/mediastormbench>
- Hugging Face Dataset (including 3 GB evaluation frames and 276 GB raw ProRes footage): <https://huggingface.co/datasets/mediatech-tech/MediaStormBench>
- WeChat Official Release Post (original collection entry; all technical details above verified against the full arXiv paper and GitHub source): <https://mp.weixin.qq.com/s/3fAUBxGm5vzOoKY-fMD4Lw>
