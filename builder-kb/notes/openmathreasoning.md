---
title: 'AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset'
short_name: OpenMathReasoning
year: 2025
authors: NVIDIA (Ivan Moshkov, Darragh Hanley, Ivan Sorokin, Shubham Toshniwal, Christof Henkel, Benedikt Schifferer, Wei Du, Igor Gitman)
tags:
- Automated Synthesis Loops
- Ground Truth & Reference Solutions
- Difficulty & Anti-Saturation
category: 21-data-synthesis
one_liner: AIMO-2 winning pipeline cleaning AoPS to synthesize 3.2M long CoT, 1.7M tool-integrated reasoning, and 566K GenSelect training examples.
links:
  paper: https://arxiv.org/abs/2504.16891
  code: https://github.com/NVIDIA-NeMo/Skills
  dataset: https://huggingface.co/datasets/nvidia/OpenMathReasoning
---

# AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset

**English** | [中文](./openmathreasoning.zh.md)

> **Executive Summary**: NVIDIA's NeMo team won 1st place globally in the **AI Mathematical Olympiad – Progress Prize 2 (AIMO-2)** with a **34 / 50** private-leaderboard score (under strict offline 4×L4 GPU, 5-hour sequential inference limits), while fully open-sourcing the `OpenMathReasoning` dataset (CC BY 4.0), the `NeMo-Skills` pipeline (Apache-2.0), and the `OpenMath-Nemotron-{1.5B, 7B, 14B, 32B}` model family. From a dataset-construction (Builder) standpoint, the work establishes three end-to-end engineering pillars for competition-math synthesis: (1) an **AoPS problem cleaning, proof-to-answer conversion, and LLM decontamination pipeline** (filtering 620K posts to 540K problems, with the released solution splits covering **306K problems + 193K problem-only items**, plus a counterintuitive finding that recovering 137K dropped converted-proof problems actually degraded SFT); (2) an **iterative Tool-Integrated Reasoning (TIR) synthesis loop cold-started from a lightly fine-tuned instruct model** (1.2M → two-axis code-value filtering to 15K Stage-0 → 260K → **1.7M TIR**, equipped with programmable code-execution budget controls); and (3) **Generative Solution Selection (GenSelect, 566K)** paired with faithful summary rewriting. Combining single-model three-mode joint SFT, Stage-2 Olympiad hard-problem refinement, and linear CoT/TIR weight merging, `OpenMath-Nemotron-32B` reaches **93.3% / 80.0% / 73.5% / 15.7%** on AIME24 / AIME25 / HMMT-24-25 / HLE-Math, setting new open-weights records across the board.

## 1. Competition Context & Core Data-Synthesis Bottlenecks

AIMO-2 requires open-weights models running offline on 4×NVIDIA L4 GPUs within a 5-hour total time cap to solve 50 previously unpublished national-Olympiad-level math problems sequentially. Early exploration revealed three hard obstacles when attempting naive distillation from DeepSeek-R1 or QwQ-32B:

1. **Scarcity of High-Quality Auto-Verifiable Hard Problems**: Community forums (such as AoPS) mix easy middle-school questions, incomplete items dependent on missing figures, multiple-choice and binary yes/no items, and vast numbers of pure proof problems lacking auto-gradable final answers—alongside substantial contamination overlap with AIME and HMMT.
2. **Frontier Reasoning Models Resist Prompt-Induced Tool-Integrated Reasoning (TIR)**: Zero-shot or few-shot prompting DeepSeek-R1 or QwQ-32B to interleave Python execution inside long reasoning chains failed almost uniformly—which the authors attribute to deep reasoning RL eroding general formatting and instruction-following flexibility.
3. **Impoverished Native Summaries & Test-Time Scaling Bottlenecks**: DeepSeek-R1's post-`</think>` summaries frequently collapse to a single token (e.g., outputting only `"0"` in Appendix E), starving downstream comparative judges (GenSelect) of inspectable derivations and leaving a wide gap between `majority@k` and `pass@k`.

## 2. End-to-End Data Synthesis & Filtering Architecture

The entire `OpenMathReasoning` pipeline is codified inside `NVIDIA-NeMo/Skills` (`recipes/openmathreasoning/pipeline/`), using `Qwen2.5-32B-Instruct` as the workhorse for cleaning, classification, summarization, and grading while coordinating `DeepSeek-R1`, `QwQ-32B`, and `LIMO-Qwen-32B` to produce three complementary SFT modalities totaling ~**5.5M** examples:

```text
  AoPS Forum Threads 620K (excluding Middle School Math)
         │  [Qwen2.5-32B-Instruct 5-Step Cleaning Pipeline]
         ▼  Extract (580K) → 4-Way Filter (MCQ/YesNo/Invalid → 550K) → Proof Conversion (260K)
            + Forum Answer Extraction (190K w/ ans / 90K w/o ans) → LLM Decontamination → 540K Pool
            (Note: HF released solution splits cover 306K problems + 193K additional_problems)
         │
         ├───────────────────────────────────────────┬───────────────────────────────────────────┐
         ▼ [Pillar 1: 3.2M Long CoT]                 ▼ [Pillar 2: 1.7M Iterative TIR]            ▼ [Pillar 3: 566K GenSelect]
  Qwen2.5-Math-72B 32-sample pass rate        Stage-0: LIMO-Qwen-32B zero-shot 1.2M       Step 1: Qwen2.5-32B rewrites
  Allocates larger budget to harder items     ─► Two-axis code filter (Novelty×Sig.)      longest faithful of 4 (≤2048 tok)
  (up to 32 candidates/problem)                + Correctness + ≤2 blocks + <tool_call>    Step 2: Sample 2–16 summaries
  DeepSeek-R1 (4.2M→2.7M) + QwQ (1.0M→0.5M)   ─► 15K high-value Stage-0 golden seeds      (≥1 right + ≥1 wrong) → QwQ-32B
  ─► Qwen2.5-32B equiv judge / maj pseudo-GT  Round-1: Fine-tune QwQ-32B (700K→260K)      comparative selection (1M→566K)
  ─► Retain 3,201,061 long CoT solutions       (drop 2-axis filter; keep correct+code)    Step 3: Qwen2.5-32B distills
                                              Round-2: Fine-tune 14B → 1,718,466 TIR      compact critiques (≤2048 tok, -1–2%)
                                              Random 1–8 execution countdown budgets
         │                                           │                                           │
         └───────────────────────────────────────────┴───────────────────────────────────────────┘
                                                     ▼
   Joint 6-Epoch SFT (5.5M, RoPE 500K, 4-ckpt avg) ─► Stage-2 Hard Olympiad SFT (2.2M, pass≤0.3 & ≥5K tok)
```

## 3. Deep Dive into the Core Synthesis Pipelines

### 3.1 Problem Cleaning, Proof Conversion, Decontamination & the "540K vs. 306K" Erratum

Starting from **620K** scraped AoPS forum threads (explicitly excluding the elementary `Middle School Math` subforum), `Qwen2.5-32B-Instruct` runs a five-step structured refinement pipeline (Tables 1–2):

| Pipeline Stage | Remaining Scale | Core Filtering Rules & Prompt Design (Appendix A) |
| :--- | :---: | :--- |
| Raw AoPS Forum Threads | 620K | Excludes `Middle School Math`; retains high-school, undergraduate, and Olympiad forums |
| 1. Problem Extraction & Rewriting | 580K | Splits each post into 0, 1, or multiple standalone problems; strips chatter and copies shared multi-part context |
| 2. Four-Way Bad-Item Filtering | 550K | Removes **multiple-choice (MCQ)**, **binary yes/no**, and **invalid items (missing figures/definitions or pure conceptual chatter)**; flags proof problems |
| 3. Proof Conversion + Answer Extraction | 550K | Rewrites **260K proof problems** into equal- or higher-difficulty answer-finding tasks; extracts only final answers (not derivations) from forum replies for non-proofs, yielding **190K with answers** + **90K without answers** |
| 4. LLM Benchmark Decontamination | 540K | Runs `check-contamination.yaml` (adapted from `lm-sys/llm-decontaminator`), ignoring name/wording swaps to drop items closely matching standard math benchmarks |

**Critical Primary-Source Erratum (Disclosed on the Hugging Face Dataset Card)**: Although the paper cites 540K unique problems, NVIDIA transparently notes on the `nvidia/OpenMathReasoning` card that **the actual CoT/TIR/GenSelect solution splits span 306K unique problems** (plus `193,170` solution-free `additional_problems`), and all released OpenMath-Nemotron models were trained on and are fully reproducible from this 306K subset. Beyond formatting filters, decontamination, and items unsolved by teacher models, the gap stemmed from an engineering bug that silently dropped **137K converted-proof problems**. Crucially, the team's follow-up experiment uncovered a striking result: **fixing the bug and adding those 137K converted-proof problems back into training actually degraded SFT performance** (notably, the Kaggle-winning 14B model's 2.2M CoT subset also deliberately excluded all converted-proof items). Automatically turning proofs into short-answer prompts readily injects hidden ambiguity or faulty pseudo-ground-truth, proving that blind volume expansion can actively harm reasoning accuracy.

### 3.2 Difficulty-Weighted CoT Synthesis & Pseudo-Ground-Truth Construction (§2.3)

To concentrate expensive `DeepSeek-R1` and `QwQ-32B` compute on high-leverage problems, the team runs **32 samples** of `Qwen2.5-Math-72B-Instruct` on problems with known answers to estimate empirical difficulty (`pass_rate_72b_tir`), dynamically scaling generation budgets toward harder items (up to 32 candidates/problem at `temperature=0.7`, `top_p=0.95`, max `16,384` tokens). During filtering:
- For problems with forum-extracted answers, `Qwen2.5-32B-Instruct` (`math.yaml` equivalence judge, permitting only trivial simplifications) discards wrong solutions;
- For the **90K answer-less problems and all converted proofs**, the **majority-vote answer across candidates serves as pseudo-ground-truth**. From 5.2M raw candidates (DeepSeek-R1 4.2M + QwQ-32B 1.0M), filtering retains **3.2M** (`3,201,061` solutions: 2.7M DeepSeek-R1, 0.5M QwQ-32B).

### 3.3 Iterative TIR Cold-Start & Two-Axis Code-Value Filtering (§3)

Solving the "strong reasoning models refuse to emit Python via prompting" barrier relies on a **two-stage stepping stone + adaptive filter relaxation**:

1. **Stage-0 Cold-Start via a Lightly Fine-Tuned Reasoning Model**: The authors observed that `LIMO-Qwen-32B`—fine-tuned on only ~1K reasoning examples—retains both long-horizon reasoning and general instruction following. Under zero-shot prompting, roughly half of problems yielded Python execution, producing **1.2M** raw TIR candidates (up to 8 executions each).
2. **Strict Two-Axis Code Contribution Filtering (1.2M → 15K, 98.75% Rejection Rate!)**: Manual inspection showed raw TIR generations were flooded with pointless arithmetic sanity checks (e.g., Appendix F.2 calling `math.gcd(5, 13)` after already noting both 5 and 13 are prime). `Qwen2.5-32B-Instruct` therefore annotates every code block along two orthogonal axes (Appendices B.2–B.3):
   - **Novelty**: `NovelCalculation` (computes a result not previously present in the text) vs. `Verification` (merely checks earlier calculations; ambiguous cases default strictly to `Verification`);
   - **Significance**: `Significant` (virtually impossible by hand, such as enumerating 3.62M permutations for an 11-city TSP) vs. `Moderate` (tedious and error-prone by hand, such as a 4×4 linear system or Diophantine search) vs. `Trivial` (trivial hand arithmetic like quadratic roots or simple combinations).
   Keeping only solutions with "$\ge 1$ `Novel & Significant` block, or $>50\%$ `Novel & Moderate` blocks," a correct final answer, code present, and **$\le 2$ code blocks**—and replacing ` ```python ... ``` ` with `<tool_call>...</tool_call>` to remove Markdown parsing ambiguity—distills **15K Stage-0 golden seeds**.
3. **Two-Round Self-Bootstrapping (15K → 260K → 1.7M)**: Round-1 fine-tunes `QwQ-32B` on the 15K seeds (7 epochs, `lr=5e-6`), generating 700K candidates filtered down to **260K**. **Critical counterintuitive finding**: continuing to enforce the two-axis Novelty/Significance filter in Round-1 *hurt* downstream accuracy, so from Round-1 onward the team dropped two-axis filtering and retained solely "correct answer + code executed." Round-2 then fine-tunes their in-house CoT-14B model to bootstrap the final **1.7M** (`1,718,466`) TIR dataset.
4. **Programmable Code-Execution Budget Control (§3.4 & Appendices F.1 / F.3)**: To stop models from spiraling into endless code loops at test time, synthesis randomly assigns each problem a budget $B \in [1, 8]$ written into the prompt, appends explicit countdown system messages after every sandbox execution, and drops any training trajectory that attempts to call code after hitting zero:

```text
<tool_call> ... Python numerical solver / brute-force search ... </tool_call>
output: array([-0.93580304, 2.03210427])
system: Remaining code executions: 3. You will not be able to call code when you run out...
   └─ Triggered at 0: "You have run out of code executions! ... continue relying on analytical skills."
   └─ Model behavior (Appendix F.3): "Hmm, it seems I've reached the limit of code executions.
      Let me check the solution provided by the code." ─► smoothly pivots back to analytical math
```

This triad—random training-time budget injection, runtime countdown observations, and violation filtering—turns unruly tool frequency into a native controllable knob.

### 3.4 Faithful Summary Rewriting, GenSelect Synthesis & Stage-2 Hard Refinement (§4–§5)

- **Corpus-Wide Faithful Summary Rewriting (§4.1)**: To fix DeepSeek-R1's single-character post-`</think>` summaries, `Qwen2.5-32B-Instruct` writes 4 candidate summaries ($\le 2,048$ tokens each) per solution across the corpus, drops any summary whose extracted answer drifts from the original ($<5\%$ discard rate), and replaces native summaries with the **longest faithful summary**—both feeding GenSelect and teaching trained models to produce readable derivations natively.
- **GenSelect Data Construction (§4.2–4.3)**: For each problem, 2–16 candidate summaries are sampled (strictly guaranteeing **$\ge 1$ correct and $\ge 1$ incorrect**, up to 8 groups/problem); `QwQ-32B` compares them to pick the best solution (1M → **566K** accurate selections), and `Qwen2.5-32B-Instruct` distills those verbose critiques into compact $\le 2,048$-token judgments (losing only 1%–2% accuracy while shifting most inference compute into parallel Prefill).
- **Multi-Mode Joint SFT & Stage-2 Olympiad Hard Refinement (§5.1)**: Starting from Qwen2.5-Base (1.5B/7B initialized from Qwen2.5-Math with RoPE base extended to `500K`), all 5.5M CoT + TIR + GenSelect rows are jointly trained for 6 epochs via mode-specific prompts (matching sequential staged SFT) and averaged across 4 equidistant checkpoints. A Stage-2 4-epoch refinement then targets a **2.2M ultra-hard subset** ("Olympiad subforums + `pass_rate_72b_tir <= 0.3` + length $\ge 5,000$ tokens"), lifting 1.5B/7B/14B CoT by +3.1 / +1.2 / +2.3 pp while leaving TIR flat or slightly down and degrading 32B (hence skipped for 32B).

## 4. Main Results, Weight Merging & AIMO-2 Competition Retrospective

### 4.1 Cross-Scale Benchmark Results (Table 7, 32K max tokens, `pass@1 (maj@64)`)

| Model & Inference Mode | AIME24 | AIME25 | HMMT-24-25 | HLE-Math (975 items) |
| :--- | :---: | :---: | :---: | :---: |
| DeepSeek-R1-Distill-Qwen-1.5B | 26.8 (60.0) | 21.4 (36.7) | 14.2 (26.5) | 2.9 (5.0) |
| **OpenMath-Nemotron-1.5B** CoT / TIR | 61.6 (80.0) / 52.0 (83.3) | 49.5 (66.7) / 39.7 (70.0) | 39.9 (53.6) / 37.2 (60.7) | 5.4 (5.4) / 2.5 (6.2) |
| `+ Self GenSelect` / `+ 32B GenSelect` | 83.3 / 83.3 | 70.0 / 70.0 | 62.2 / 62.8 | 7.9 / 8.3 |
| DeepSeek-R1-Distill-Qwen-7B | 54.4 (80.0) | 38.6 (53.3) | 30.6 (42.9) | 3.3 (5.2) |
| **OpenMath-Nemotron-7B** CoT / TIR (+Self GS) | 74.8 (80.0) / 72.9 (83.3) → **86.7** | 61.2 (76.7) / 57.5 (76.7) → **76.7** | 49.7 (57.7) / 54.6 (66.3) → **68.4** | 6.6 (6.6) / 7.8 (10.8) → **11.5** |
| DeepSeek-R1-Distill-Qwen-14B | 65.8 (80.0) | 48.4 (60.0) | 40.1 (52.0) | 4.2 (4.8) |
| **OpenMath-Nemotron-14B-MIX (Kaggle Winner)** | 73.7 (86.7) | 57.9 (73.3) | 50.5 (64.8) | 5.7 (6.5) |
| **OpenMath-Nemotron-14B** CoT / TIR (+Self GS) | 76.3 (83.3) / 76.3 (86.7) → **86.7** | 63.0 (76.7) / 61.3 (76.7) → **76.7** | 52.1 (60.7) / 58.6 (70.9) → **72.4** | 7.5 (7.6) / 9.5 (11.5) → **14.1** |
| QwQ-32B / DeepSeek-R1 (671B) | 78.1 (86.7) / 79.1 (86.7) | 66.5 (76.7) / 64.3 (73.3) | 55.9 (63.3) / 53.0 (59.2) | 9.0 (9.5) / 10.5 (11.4) |
| **OpenMath-Nemotron-32B** CoT / TIR | 76.5 (86.7) / 78.4 (93.3) | 62.5 (73.3) / 64.2 (76.7) | 53.0 (59.2) / 59.7 (70.9) | 8.3 (8.3) / 9.2 (12.5) |
| **`+ Self GenSelect`** | **93.3** | **80.0** | **73.5** | **15.7** |

### 4.2 Stage-2 Hard Refinement, Linear Merging & Inference Efficiency Ablations (Tables 6, 8–10 & §6)

Three crisp controlled experiments map out the trade-offs among data mix, model merging, and deployment throughput:

| Ablation Dimension | Key Configurations | Measured Outcomes | Builder Engineering Conclusion |
| :--- | :--- | :--- | :--- |
| **Stage-2 Hard SFT (Table 6)**<br>Comp-Math-24-25 `maj@64`<br>(2.2M Olympiad, `pass≤0.3`, `≥5K tok`) | 1.5B CoT / TIR<br>7B CoT / TIR<br>14B CoT / TIR | 55.1 → **58.2** / 64.1 → **64.5**<br>61.3 → **62.5** / **71.1** → 70.7<br>62.9 → **65.2** / **74.6** → 73.4 | Clear CoT gains (+1.2 to +3.1 pp), but TIR stalls or dips slightly, and 32B regresses overall (skipped) |
| **CoT + TIR Linear Merge (Table 10)**<br>Comp-Math-24-25 `maj@16 / pass@16`<br>& avg length / code calls | Pure CoT (2.2M, 8 ep)<br>Pure TIR (15K, 400 steps)<br>**`CoT*0.3 + TIR*0.7`** | 62.9 / 76.2 \| 11,203 tok \| —<br>66.8 / 80.1 \| 15,834 tok \| 2.73 calls<br>**69.1 / 81.3** \| **12,489 tok** \| **0.85 calls** | Simple linear weight interpolation beats both parent models while shrinking output length **21%** and slashing code calls **69%** |
| **4×L4 Quantization & Speculative Decoding (Table 9)**<br>Throughput (tok/s) & AIME24/25 `maj@12` | BF16 / W8A16 / W4A16<br>FP8<br>**FP8 + ReDrafter** | 210 (82.7/66.7) / 315 (82.7/66.7) / 436 (72.7/60.7)<br>310 tok/s (83.3 / 68.7)<br>**554 tok/s** (81.3 / **71.3**) | W4A16 loses 10 pp; a 3-token RNN ReDrafter trained on 100K OMR solutions (~65% full accept) yields **2.6×** speedup at full accuracy |

- **Small-Model TIR Unfinished-Rate Trap (Table 8)**: Under a 32K token budget, 1.5B TIR fails to reach `\boxed{}` on **40.31%** of items (vs. 2.23% for CoT; 7B TIR 6.45% vs. CoT 0.98%; 14B TIR 4.06% vs. CoT 1.13%), dragging 1.5B `pass@1` below CoT even while multi-sample voting reverses the ranking.
- **AIMO-2 Live Competition & Time-Budget Postmortem (§6.3–6.4)**: The Kaggle-winning 14B submission omitted GenSelect (due to the 5-hour offline cap) and converted proofs, pairing TensorRT-LLM **FP8 + ReDrafter** with a 350s base budget + 210s shared time buffer (560s per-problem cap), early stopping once 4–5 of 16 parallel rollouts agreed with straggler cancellation, and a Flask Python sandbox capped at 6 executions, 2s/call, and 200-char stdout truncation. Tellingly, stronger later checkpoints averaged **~10% longer outputs**, exhausting the shared time pool normally accrued on easy problems and preventing them from beating the earlier winning 14B submission. The team also uncovered that even with `temperature=0` and `redrafter_greedy_search`, batching identical prompts in TensorRT-LLM produces substantial decoding diversity via accumulated floating-point rounding drift.

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Beware Silent Poisoning from Automated Problem Rewriting—Gate Every Sub-Source via Independent Ablation

- **Anchored mechanism**: The `OpenMathReasoning` Hugging Face card discloses a priceless counterintuitive accident: a pipeline bug dropped **137K converted-proof problems**, and restoring them into training **actively degraded SFT accuracy**; similarly, the Kaggle-winning 14B 2.2M CoT subset excluded all converted proofs, and Stage 0 explicitly stripped AoPS `Middle School Math`.
- **Implementation**: Never blend "auto-converted task variants" (proof-to-short-answer, open-QA-to-MCQ) blindly with native human-authored problems. Maintain strict provenance tags like OpenMathReasoning's `problem_type` (`has_answer_extracted / no_answer_extracted / converted_proof`) and run controlled **incremental sub-source ablations** before admission—discarding any synthetic slice that injects pseudo-label noise or hurts target metrics.
- **Boundaries & pitfalls**: Pure majority-vote pseudo-ground-truth (`no_answer_extracted` and `converted_proof`) hardcodes shared teacher misconceptions whenever problems exceed teacher competence; restrict majority-vote labeling strictly to regimes where teacher `maj@32` is substantially above chance with high consensus confidence.

### 2. Solve Cold-Start Tool-Data Synthesis via "Light Instruct Stepping Stone + Strict Seed Filtering, Then Relaxed Bootstrapping"

- **Anchored mechanism**: Frontier reasoning models (DeepSeek-R1/QwQ-32B) refused prompt-induced TIR; the team instead used instruction-following `LIMO-Qwen-32B` for 1.2M raw samples, applied **Novelty × Significance filtering** to extract 15K golden seeds (98.75% rejected, removing trivial sanity checks), fine-tuned QwQ-32B, and **explicitly removed the two-axis filter in Round-1** to scale up to 1.7M without choking diversity.
- **Implementation**: When bootstrapping new tool protocols, sandboxes, or hybrid reasoning patterns (e.g., code + search), stop fighting heavily RL-tuned models on zero-shot formatting. Use a two-phase recipe: **"instruction-compliant stepping-stone model + ultra-strict seed culling (top 1%–5% where tools provide irreplaceable value) → fine-tune strong backbone → relax process micro-filtering to terminal correctness + basic tool contract for large-scale self-bootstrapping."**
- **Boundaries & pitfalls**: Strict Stage-0 filtering carries high generation discard cost; also monitor **Unfinished Rate** on smaller models (40.31% on 1.5B TIR) and cap tool turns or blend CoT/TIR mixes so smaller policies do not get trapped in execution loops.

### 3. Bake Explicit Compute-Budget Countdowns & Readable Terminal Summaries Directly into the Data Contract

- **Anchored mechanism**: OpenMathReasoning shapes two often-overlooked interface behaviors at data-creation time: (1) injecting random $B \in [1, 8]$ execution caps with runtime countdown notices and purging budget violations in TIR data; (2) rewriting DeepSeek-R1's single-token conclusions via `Qwen2.5-32B-Instruct` with answer-preservation filtering ($<5\%$ drop) so models retain rich `<think>` search while outputting structured, auditable final solutions.
- **Implementation**: Never postpone test-time budget awareness or deliverable legibility to inference-time prompting hacks. Bake both into training data: (1) inject **variable step/tool budgets with live countdown observations** and drop trajectories violating limits; (2) rewrite sloppy or answer-only teacher conclusions under **strict answer-equivalence verification** so outputs natively support human auditing, automated rubrics, and comparative selection.
- **Boundaries & pitfalls**: Summary rewriting demands a hard **final-answer consistency check**, otherwise the summarizer will quietly "fix" flawed reasoning steps into the right answer, creating poisoned trajectories where chain-of-thought and final summary contradict each other.

### 4. Build Anti-Saturation Difficulty Strata Using Multi-Sample Reference Pass Rates (`pass_rate_72b`) + Length Telemetry

- **Anchored mechanism**: Empirical 32-sample pass rates from `Qwen2.5-Math-72B-Instruct` steered synthesis budgets toward harder problems, while Stage-2 refinement targeted `pass_rate <= 0.3` + `solution_length >= 5,000` tokens + Olympiad subforums (2.2M)—yet the team also flagged that this regressed 32B and risked ~10% length inflation.
- **Implementation**: Stratify anti-saturation benchmarks and curricula using **multi-sample empirical pass rates of a strong reference model** rather than subjective human Easy/Medium/Hard tags, concentrating expert annotation and multi-path synthesis into the high-information $0.05\text{–}0.35$ pass-rate band while tracking **Token Inflation** as a mandatory secondary KPI across every iteration.
- **Boundaries & pitfalls**: Filtering solely on `solution_length >= 5,000` introduces **verbosity bias**, mistaking rambling circular traces for genuinely deep solutions and sabotaging wall-clock-constrained deployments (as happened with AIMO-2's shared buffer); pair empirical difficulty buckets with concise-solution selection or weight merging to balance depth and brevity.

### 5. Use Same-Backbone Linear Weight Merging as a Low-Cost Behavioral Control Knob Beyond Data Mixing

- **Anchored mechanism**: Table 10 shows linearly merging a CoT checkpoint and a 15K-data TIR checkpoint (`0.3 : 0.7`) from the same base beats both parents (69.1% vs. 62.9%/66.8%) while slashing code invocations by nearly 70% (2.73 → 0.85) and response length by 21%.
- **Implementation**: When curating datasets with distinct behavioral profiles ("pure analytical reasoning" vs. "heavy tool usage," or "exhaustive exploration" vs. "concise execution"), avoid repeating full grid searches over raw data mix ratios from scratch. Fine-tune lightweight specialist branches from one shared base checkpoint and grid-search linear interpolation weights on validation to locate the Pareto frontier of accuracy, latency, and tool frequency.
- **Boundaries & pitfalls**: Linear weight interpolation assumes **merged models remain close in parameter space from a shared starting checkpoint** (the paper's TIR branch ran only 400 steps on top of CoT); after long divergent training runs, naive linear merging frequently collapses.

## References & Provenance

- **Primary Paper**: [arXiv:2504.16891 — AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset](https://arxiv.org/abs/2504.16891) (NVIDIA, 2025-04)
- **Open-Source Code & Recipes**: [NVIDIA-NeMo/Skills](https://github.com/NVIDIA-NeMo/Skills) (Apache-2.0; full generation, filtering, and evaluation scripts under `recipes/openmathreasoning/`)
- **Open-Source Dataset & Models**: [nvidia/OpenMathReasoning](https://huggingface.co/datasets/nvidia/OpenMathReasoning) (CC BY 4.0: `cot` 3,201,061, `tir` 1,718,466, `genselect` 565,620, and `additional_problems` 193,170) · `nvidia/OpenMath-Nemotron-{1.5B,7B,14B,14B-Kaggle,32B}`
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2504.16891` (§1–§8, Tables 1–10 including exact DOM `.ltx_phantom` numeric verification, Figures 1–4, and Appendices A–F), verified the `nvidia/OpenMathReasoning` Hugging Face dataset card (including the 540K vs. 306K and 137K converted-proof bug erratum), and inspected `NVIDIA-NeMo/Skills` configs (`recipes/openmathreasoning/pipeline/`, `check-contamination.yaml`, `math.yaml`). All figures, prompt designs, and conclusions are strictly anchored to primary sources.
