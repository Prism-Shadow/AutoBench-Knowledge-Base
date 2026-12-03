---
title: 'AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset'
short_name: OpenMathReasoning
year: 2025
authors: NVIDIA (Ivan Moshkov, Darragh Hanley, Ivan Sorokin, Shubham Toshniwal, Christof Henkel, Benedikt Schifferer, Wei Du, Igor Gitman)
tags:
- Judge Calibration & Alignment
- Task Authenticity & Anti-Leakage
- Performance & Anti-Saturation Metrics
category: 21-data-synthesis
one_liner: Multi-candidate comparative generative judge GenSelect, rewrite-resistant LLM decontamination, and math equivalence grading winning AIMO-2.
links:
  paper: https://arxiv.org/abs/2504.16891
  code: https://github.com/NVIDIA-NeMo/Skills
  dataset: https://huggingface.co/datasets/nvidia/OpenMathReasoning
---

# AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset

**English** | [中文](./openmathreasoning.zh.md)

> **Executive Summary**: NVIDIA NeMo's 1st-place AIMO-2 solution (34 / 50 private leaderboard) does far more than open-source the `OpenMathReasoning` dataset (3.2M long CoT + 1.7M Tool-Integrated Reasoning TIR + 566K **GenSelect**) and `OpenMath-Nemotron` models—it contributes a systematic evaluation and Judge-engineering paradigm. Its centerpiece, **GenSelect (Generative Solution Selection)**, shatters the ceilings of majority voting (`majority@k`) and isolated pointwise scoring: on 14B/32B TIR, it lifts HLE-Math accuracy from `maj@64` 11.5% / 12.5% to **14.1% / 15.7%**, and pushes 32B on AIME25 / HMMT-24-25 to **80.0% / 73.5%**. Alongside GenSelect, the repository codifies a **trivial-simplification-only math equivalence judge (`math.yaml`)**, a **rewrite-resistant LLM decontamination protocol (`check-contamination.yaml`)**, and the **time-cutoff validation suite `Comp-Math-24-25`**, while its AIMO-2 retrospective candidly dissects live evaluation reefs including **50-problem high variance, ~10% length inflation breaking wall-clock pools, and TensorRT-LLM `temperature=0` batch non-determinism**.

## 1. Overview & Core Evaluation / Judge Propositions

`OpenMathReasoning` spans three pillars: (1) scraping 620K AoPS threads, removing elementary/MCQ/yes-no/incomplete items, converting proofs into numerical problems, and running LLM decontamination into a 540K pool (released solution splits span **306K** unique problems + 193K problem-only items) to synthesize **3.2M** long CoT solutions via DeepSeek-R1 and QwQ-32B; (2) cold-starting TIR via `LIMO-Qwen-32B` + two-axis code filtering (1.2M → 15K) + two-round bootstrapping to produce **1.7M** budget-controlled TIR traces; and (3) curating **566K** GenSelect comparative judgments so one jointly trained model toggles seamlessly across CoT, TIR, and GenSelect via prompt prefixes.

Examined through an evaluation and Judge lens, the work confronts four central questions governing frontier reasoning benchmarks and Test-Time Scaling:
1. **Why does majority voting fall far short of `pass@k`?** On hard problems, wrong solutions cluster around the exact same seductive misconception while correct solutions remain a minority—so raw frequency voting (`majority@k`) systematically drowns minority truth in majority error.
2. **How do we build a high-SNR, compute-efficient generative judge?** Pointwise scoring lacks comparative anchors to expose subtle flaws, whereas running full long-CoT comparative critiques costs as much decoding compute as solving the problem itself.
3. **How do we operationalize open math equivalence grading, answer-less pseudo-ground-truth, and decontamination?** Competition answers take diverse symbolic forms (radicals, fractions, sets, parameterized expressions) that break string matching, while AoPS contains abundant name-swapped near-duplicates of public benchmarks.
4. **Why do local fixed-token benchmarks diverge from real wall-clock competitions?** Section 6.4 offers an unusually candid postmortem of why stronger checkpoints that dominated local dev sets failed to outperform an earlier 14B submission on Kaggle's live private leaderboard.

## 2. GenSelect: Comparative Multi-Candidate Generative Judge Architecture & Distillation

GenSelect rests on a crisp empirical discovery: **placing multiple candidate solution summaries side-by-side inside one context for structured comparative auditing achieves far higher selection accuracy than scoring candidates individually—and can be co-trained inside the exact same solver backbone with zero architectural changes.** To balance readability, discriminative power, and inference efficiency, the team engineered a three-step closed loop:

```text
  Raw Long-Thinking Solutions (DeepSeek-R1 / QwQ-32B)
   └─ Problem: native post-</think> summaries collapse to 1 token (e.g. "0" in Appendix E),
      giving comparative judges no reasoning chain to audit
         │
         ▼ [Step 1: Answer-Preserving Summary Rewriting (Qwen2.5-32B-Instruct)]
  Generate 4 clear ≤2,048-tok summaries/solution ─► drop summaries whose answer drifts (<5%)
                                                 ─► replace native summaries with longest faithful one
         │
         ▼ [Step 2: Mixed Positive/Negative Group Comparison (up to 8 groups × 2–16 candidates)]
  Every group strictly holds ≥1 correct + ≥1 wrong ─► QwQ-32B 3-stage structured audit (Appendix C.3):
   1) Initial Screening: cluster by \boxed{} answer, highlight math contradictions, cut obvious errors
   2) Detailed Analysis: rigor / coherence / completeness / \boxed{} format / edge cases / self-correction
   3) Solution Comparison: efficiency / clarity / depth / robustness ─► end with `Judgment: [IDX]`
  Generate 1M comparison traces ─► drop wrong picks ─► retain 565,620 (566K) accurate judgments
         │
         ▼ [Step 3: Inference-Cost Distillation (Qwen2.5-32B-Instruct, Appendix D.1)]
  Distill verbose QwQ-32B exploratory critiques into ≤2,048-tok compact final critiques + Judgment: IDX
   • Accuracy drops only 1%–2%
   • Single 16-candidate audit fits inside ≤32,768 input tokens, shifting compute to parallel Prefill
         │
         ▼ [Test-Time Scaling Beyond 16–32 Candidates]
  Stuffing >32 candidates into one prompt degrades stability ─► switch to hierarchical subset voting:
  Repeatedly sample 16 candidates from 64, run GenSelect (64× or 8×) ─► majority vote selected answers
```

### 2.1 Three Core Judge Mechanisms & Primary Case Dissection

1. **Stripping Noisy `<think>` Chains & Auditing "Faithful Compact Summaries" (Appendix E)**: Dumping 16 raw 10K-token exploratory reasoning traces into one judge prompt overflows 128K context and buries the judge in trial-and-error noise; conversely, feeding raw DeepSeek-R1 conclusions supplies zero justification. In Appendix E's "count of 9-digit pandigital primes" problem:
   - **DeepSeek-R1 native output** (post-`</think>`): literally the single character `"0"`—making it impossible for any judge to distinguish lucky guessing from a valid proof that the digit sum $45 \equiv 0 \pmod 9$;
   - **Qwen2.5-32B-Instruct faithful rewrite**: cleanly presents a 4-step proof (digit sum 45 → divisibility by 9 → definition of prime rules out all 9-digit numbers → answer 0), free of backtracking clutter yet logically self-contained.
   Replacing native conclusions corpus-wide ($<5\%$ answer-drift discard rate) both equips the judge with auditable evidence and trains OpenMath-Nemotron models to emit structured final proofs natively.
2. **Structured "Cluster-by-Answer → Surface Contradictions → Deep Audit" Rubric (Appendix C.3)**: Rather than vaguely asking "which solution is best?", the GenSelect prompt mandates three explicit passes: (1) **Initial Screening** (group candidates by `\boxed{}` answer, pinpoint concrete mathematical contradictions between conflicting groups, eliminate clearly flawed paths); (2) **Detailed Analysis** (audit precision, logical coherence, completeness, `\boxed{}` formatting, edge cases, and self-correction quality); and (3) **Solution Comparison** (weigh efficiency, clarity, depth, and robustness before emitting `Judgment: [IDX]`). This structure sharply curbs position bias and superficial skimming across 16 similar candidates.
3. **Context Capacity Wall & High Small-Sample Leverage (Figure 2)**: Figure 2 surfaces two practical scaling laws: (1) **GenSelect delivers its largest relative lift at smaller sample counts ($k \le 16$)**, where majority voting suffers ties or gets hijacked by common misconceptions; (2) past **32 candidates**, stuffing all summaries into one prompt causes instability and diminishing returns, requiring two-level **"16-candidate subset GenSelect + cross-subset majority voting."**

## 3. Task Authenticity Governance, Decontamination & Two Auxiliary Judges

Beyond GenSelect, the paper and `NVIDIA-NeMo/Skills` ship three judges and guards directly applicable to math benchmarking and synthesis QA:

### 3.1 Four-Way Bad-Item Gate, Rewrite-Resistant LLM Decontamination & Time-Cutoff Validation

- **Problem Validity Classifier (Appendices A.1–A.4)**: `Qwen2.5-32B-Instruct` sequentially filters out multiple-choice questions (eliminating option-guessing), binary yes/no items (50% blind-guess noise), and invalid items relying on missing external figures, missing definitions, or pure conceptual discussion (620K threads → 580K extracted → 550K valid).
- **Semantic LLM Decontamination (`check-contamination.yaml`)**: Directly adapted from `lm-sys/llm-decontaminator`, explicitly instructing the judge to **"ignore minor changes in names or phrasing; flag `True` whenever two problems are highly similar and yield the same answer."** This removed an additional **10K** suspect items (550K → 540K), closing the exact-string/n-gram blind spot on renamed or paraphrased leaks.
- **Anti-Leakage Time-Cutoff Dev Set `Comp-Math-24-25` (Table 4)**: To mirror AIMO-2 difficulty while minimizing pretraining leakage, the team assembled **256** post-2024 competition items—AIME24 (30), AIME25 (30), HMMT Nov 24 (62), HMMT Feb 24 (68), and HMMT Feb 25 (66)—explicitly excluding proofs and partial-credit estimation problems to guarantee exact-grading compatibility.

### 3.2 Math Equivalence Judge (`math.yaml`) & Two-Axis Tool-Value Process Judge (Appendices B.2–B.3)

- **Context-Aware Math Equivalence Judge**: Powers both training-set filtering and final HMMT / HLE-Math leaderboard scoring (adapted from OpenAI `simple-evals`). The judge writes a concise `Reasoning` block before outputting `Yes / No`, bound by a crucial anti-leniency red line: **"only trivial simplifications are allowed when comparing answers"** (e.g., reordered factors or $3/2 = 1.5$ → `Yes`, whereas replacing $12\sqrt{35}$ with the approximation `71` → strictly `No`), preventing the judge from completing unfinished derivations on the model's behalf.
- **Process-Level Code-Value Two-Axis Judge (Stage-0 TIR Culling)**: Built to purge meaningless Python arithmetic checks (such as Appendix F.2 calling `math.gcd(5, 13)` on two known primes), cutting 1.2M candidates down to 15K along two orthogonal axes:

| Process Judge Axis | Enumerated Tiers & Hard Criteria (Appendices B.2–B.3) | Concrete Examples |
| :--- | :--- | :--- |
| **Novelty** | `NovelCalculation` (output never appeared in any form in prior text) vs. `Verification` (re-checks prior arithmetic; **when in doubt, default strictly to `Verification`**) | Comment says `# Should print 143` or text already computed $37\pi \approx 116.23$ before calling Python → both `Verification` |
| **Significance** | `Significant` (virtually infeasible by hand) / `Moderate` (tedious & error-prone yet feasible) / `Trivial` (trivial hand calculation with no real leverage) | 11-city TSP over 3.62M permutations (`Significant`) vs. 4-variable linear system (`Moderate`) vs. quadratic formula / binomial substitution (`Trivial`) |

  Crucially for Judge designers: the team empirically discovered that **retaining this two-axis process judge in Round-1 actually lowered final accuracy**, leading them to drop process micro-filtering after Stage-0 and revert strictly to terminal answer correctness.

## 4. Empirical Evaluation, GenSelect Scaling Gains & Competition Reliability Postmortem

### 4.1 Majority Voting vs. Self-GenSelect vs. 32B-GenSelect Comparison (Table 7)

All models sample 64 rollouts at `32,768` max tokens, `temperature=0.6`, `top_p=0.95`; GenSelect draws 16 of 64 candidates 64 times and takes the majority vote of selected answers (HLE-Math comprises 975 text-only math items):

| Base Solver Model | Selection / Eval Strategy | AIME24 | AIME25 | HMMT-24-25 | HLE-Math | Net Gain over `maj@64` (HMMT / HLE) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **OpenMath-Nemotron-1.5B (TIR)** | `pass@1` / `maj@64` | 52.0 / 83.3 | 39.7 / 70.0 | 37.2 / 60.7 | 2.5 / 6.2 | Baseline |
| | `+ Self GenSelect (1.5B)` | 83.3 | 70.0 | 62.2 | 7.9 | **+1.5 / +1.7 pp** |
| | `+ 32B GenSelect` | 83.3 | 70.0 | **62.8** | **8.3** | **+2.1 / +2.1 pp** |
| **OpenMath-Nemotron-7B (TIR)** | `pass@1` / `maj@64` | 72.9 / 83.3 | 57.5 / 76.7 | 54.6 / 66.3 | 7.8 / 10.8 | Baseline |
| | `+ Self GenSelect (7B)` | **86.7** | 76.7 | 68.4 | 11.5 | **+2.1 / +0.7 pp** |
| | `+ 32B GenSelect` | **86.7** | 76.7 | **69.9** | **11.9** | **+3.6 / +1.1 pp** |
| **OpenMath-Nemotron-14B (TIR)** | `pass@1` / `maj@64` | 76.3 / 86.7 | 61.3 / 76.7 | 58.6 / 70.9 | 9.5 / 11.5 | Baseline |
| | `+ Self GenSelect (14B)` | 86.7 | 76.7 | **72.4** | **14.1** | **+1.5 / +2.6 pp** |
| | `+ 32B GenSelect` | **90.0** | 76.7 | 71.9 | 13.7 | **+1.0 / +2.2 pp** |
| **OpenMath-Nemotron-32B (TIR)** | `pass@1` / `maj@64` | 78.4 / 93.3 | 64.2 / 76.7 | 59.7 / 70.9 | 9.2 / 12.5 | Baseline |
| | **`+ Self GenSelect (32B)`** | **93.3** | **80.0** | **73.5** | **15.7** | **+2.6 / +3.2 pp** (AIME25 **+3.3 pp**) |
| **External Frontier Baseline** | DeepSeek-R1 (`pass@1` / `maj@64`) | 79.1 / 86.7 | 64.3 / 73.3 | 53.0 / 59.2 | 10.5 / 11.4 | 32B+GS beats 671B R1 by **+4.3 to +14.3 pp** |

Two sharp Judge-scaling laws emerge:
1. **The Harder the Open Benchmark, the Bigger GenSelect's Edge over Majority Voting**: Gains saturate on 30-problem AIME24, yet on tough **HMMT-24-25** and ultra-hard **HLE-Math**, even a **1.5B self-judging GenSelect** pushes HLE-Math from 6.2% to 7.9%, while 14B/32B Self-GenSelect delivers **+2.6 / +3.2 pp** gains (remarkably, 14B Self-GenSelect even edges out external 32B GenSelect on HMMT and HLE-Math, highlighting the cost-effectiveness of in-distribution self-judging).
2. **Metric Inversion Between `pass@1` and `maj@64` Under High Unfinished Rates (Table 8, % missing `\boxed{}` at 32K)**:

| Model Scale | CoT Unfinished Rate | TIR Unfinished Rate | Metric Inversion Example (AIME24) |
| :--- | :---: | :---: | :--- |
| **1.5B** | 2.23% | **40.31%** | `pass@1` plunges from CoT 61.6 to TIR 52.0, yet `maj@64` climbs from 80.0 to **83.3** |
| **7B** | 0.98% | **6.45%** | `pass@1` dips (74.8 → 72.9), while `maj@64` rises 80.0 → **83.3** (HMMT 57.7 → **66.3**) |
| **14B** | 1.13% | **4.06%** | `pass@1` ties (76.3), while `maj@64` jumps 83.3 → **86.7** (HMMT 60.7 → **70.9**) |

Unstable tool loops give smaller TIR models high cutoff rates, yet completed TIR trajectories are so accurate that multi-sample aggregation flips the ranking—proving that reporting `pass@1` alone severely mischaracterizes test-time scaling headroom.

### 4.2 Four Live Evaluation & Reliability Reefs Exposed in AIMO-2 (§6.3–6.4 & HF Erratum)

1. **Small-Sample Leaderboard Variance & Aggregate Means Masking Tail Hardness**: AIMO-2's public leaderboard contains only 50 problems with 1 submission/day, driving massive stochastic noise. More tellingly, **OpenMath-Nemotron-7B matched or beat the Kaggle 14B model on local dev sets, yet even with extra samples and longer budgets on Kaggle, 7B could never match 14B live**—showing aggregate averages can be inflated on mid-tier items while the handful of hardest tail problems still hinge on raw model capacity.
2. **Fixed-Token Evaluation vs. Real Wall-Clock Budget Mismatch**: Local evals enforce fixed token caps per problem, whereas live scoring imposes a 5-hour wall-clock budget with a shared pool (350s + up to 210s buffer). Stronger late checkpoints grew **~10% longer** on average, burning the shared buffer on easy questions and causing "higher local score, lower live score."
3. **Inference-Engine Non-Determinism at `temperature=0`**: Under TensorRT-LLM with `temperature=0` and `redrafter_greedy_search`, batching identical prompts still diverges into highly varied outputs via accumulated floating-point rounding differences—a major warning for harnesses assuming greedy decoding guarantees reproducibility.
4. **Pseudo-Ground-Truth Backfire on Auto-Converted Problems (HF Erratum)**: The 90K answer-less problems and 260K converted proofs depended on majority-vote pseudo-ground-truth; restoring the bug-dropped 137K converted proofs degraded SFT, underscoring how unanchored automated conversions silently corrupt calibration.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Upgrade Best-of-N & Open-Ended Grading via "Faithful Summary Rewriting + Grouped Comparative Judging (GenSelect)"

- **Anchored mechanism**: OpenMathReasoning demonstrates that on hard reasoning suites (HMMT / HLE-Math), side-by-side comparative auditing (cluster by answer → surface contradictions → audit rigor → output unique index) systematically beats majority voting and pointwise scoring; pairing faithful summaries ($\le 2,048$ tokens) with distilled compact critiques fits 16-way comparisons inside 32K Prefill at only 1%–2% accuracy loss.
- **Implementation**: Operationalize three Judge-engineering practices: (1) for reasoning-model evaluation, **never dump 10K-token raw `<think>` dumps into a judge, nor allow bare final numbers**—require a clean separation between private thinking and a structured auditable deliverable (verified for conclusion consistency); (2) for pairwise/listwise grading and multi-candidate reranking, adopt a **"cluster by conclusion to expose contradictions first, then audit $\le 16$ candidates jointly"** listwise prompt, switching to repeated random 16-candidate subsets + cross-round voting past 16–32 candidates to avoid context degradation; (3) distill compact judge critiques from strong-teacher verified verdicts for low-latency specialized judges.
- **Boundaries & pitfalls**: GenSelect shines when errors are diverse and hard to spot pointwise, yet when all candidates are wrong it cannot conjure a correct answer out of thin air (remaining bounded by `pass@k`). In benchmark/leaderboard judging, guard against length bias favoring eloquent-yet-flawed answers by randomizing candidate index order and aggregating across multiple permutations.

### 2. Build Math/STEM Eval Infrastructure on "Symbolic Equivalence + Trivial-Only LLM Judge + Rewrite-Resistant Decontamination"

- **Anchored mechanism**: `NVIDIA-NeMo/Skills` grades HMMT and HLE-Math via `math.yaml` (strictly limiting the judge to "trivial simplifications only," reasoning before Yes/No), decontaminates 550K items down to 540K via `check-contamination.yaml` (ignoring name/wording swaps), and prevents temporal leakage with `Comp-Math-24-25`.
- **Implementation**: Institutionalize three gates across STEM benchmarks: (1) **tiered equivalence grading**—run fast deterministic symbolic/numeric checks (SymPy / high-precision tolerance) first, escalating only ambiguous symbolic expressions to a constrained LLM judge forbidden from performing non-trivial derivations; (2) **dual-mode decontamination**—pair n-gram/embedding neighbor retrieval with rewrite-resistant semantic LLM decontamination to catch name-swapped or rephrased leaks; (3) **rolling time-cutoff refreshment**—continuously ingest post-cutoff competition problems while banning high-guess MCQ/yes-no and missing-figure items.
- **Boundaries & pitfalls**: Flagging contamination purely on "very similar + same answer" risks false positives on coincidental numeric matches and misses **template-level leaks** where only numeric constants change while the exact solution trick is 100% identical—high-stakes leaderboards should track "same-trick, different-constants" as an explicit template-contamination warning.

### 3. Mandate Four-Dimensional Evaluation Reporting (Quality + Length + Unfinished Rate + Wall-Clock Cost)

- **Anchored mechanism**: Table 8 and §6.4 expose two severe evaluation distortions: (1) 1.5B TIR's **40.31%** unfinished rate completely inverted `pass@1` vs. `maj@64` rankings; (2) a mere **~10%** increase in average output length sank stronger checkpoints under real 5-hour dynamic time caps, while 7B matched 14B on aggregate dev means yet trailed on the hardest competition tail.
- **Implementation**: Retire single-number leaderboard reporting for thinking models and tool-using agents in favor of a mandatory four-axis panel: (1) **dual quality metrics** (`pass@1` for single-shot stability alongside `maj@k / GenSelect@k` and `pass@k` for scaling headroom); (2) **Unfinished / Cutoff Rate**, separating "ran out of budget without answering" from "answered incorrectly"; (3) **compute & latency telemetry** (mean tokens, mean tool calls, and **Accuracy-vs-Compute Pareto frontiers** under fixed wall-clock/token caps); and (4) **hard-tail slice scores** (e.g., top 10%–20% hardest items) so mid-difficulty averages never mask real capability gaps.
- **Boundaries & pitfalls**: Dynamic early-stopping and shared time pools introduce strong problem-ordering variance (hard problems first draining the pool vs. easy problems first building buffer); scientific model comparisons must cleanly separate **strict per-item fixed-budget evals** from **system-level dynamic-scheduling evals**.

### 4. Restrict Process Judges to Cold-Start Shaping—Never Over-Police Solution Style in Terminal Benchmarks

- **Anchored mechanism**: While Stage-0 `Novelty × Significance` filtering purged 98.75% trivial code to bootstrap TIR brilliantly, **retaining that exact process judge in Round-1 hurt downstream accuracy**, prompting the authors to remove it and grade strictly on final correctness.
- **Implementation**: Distinguish sharply between **"training filters correcting cold-start bad habits"** and **"objective terminal benchmark graders."** In benchmark evaluation, any compliant derivation or tool trajectory reaching the verified correct result within allowed boundaries should receive full credit—never penalized for an extra verification step or non-canonical method (echoing [EnvOpt](./envopt.md)'s `finding_verification_guide`, which explicitly dismisses reviewers imposing unstated process preferences).
- **Boundaries & pitfalls**: Whenever tool economy or code efficiency is an explicit benchmark goal, report it as an **independent secondary efficiency metric** alongside primary correctness rather than folding subjective style deductions into the headline accuracy score.

### 5. Defend Evaluation Validity Against Small-Sample Variance, Pseudo-GT Contamination & Engine Non-Determinism

- **Anchored mechanism**: The paper surfaces three silent real-world noise sources at once: (1) high variance on 50-item competition boards; (2) 137K auto-converted/majority-voted problems actively degrading model calibration; and (3) TensorRT-LLM producing diverse outputs even at `temperature=0` across batched identical prompts.
- **Implementation**: Deploy three statistical-robustness safeguards in formal benchmark releases: (1) on small suites ($\le 100$ items, such as 30-item AIME), **replace single greedy runs with multi-sample means (e.g., `avg@64`) paired with confidence intervals / standard errors**; (2) never admit LLM-rewritten tasks or unverified majority-vote pseudo-ground-truth into gold test splits without stratified human auditing (restrict them to ablation-gated training pools); (3) when comparing across engines/quantization (vLLM / TensorRT-LLM / FP8 / speculative decoding), log exact quantization precision, batch size, and backend version—**never assume `temperature=0` guarantees deterministic reproducibility** (note Table 9 also warns W4A16 quantization drops AIME24 by 10 pp).
- **Boundaries & pitfalls**: High-repeat averaging multiplies evaluation compute; in day-to-day development, pair lightweight probes (e.g., `avg@8` over larger pools like 256-item `Comp-Math-24-25`) with full `avg@64` runs reserved for milestone and release comparisons.

## References & Provenance

- **Primary Paper**: [arXiv:2504.16891 — AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset](https://arxiv.org/abs/2504.16891) (NVIDIA, 2025-04)
- **Open-Source Code & Judge Configs**: [NVIDIA-NeMo/Skills](https://github.com/NVIDIA-NeMo/Skills) (Apache-2.0; verified `nemo_skills/prompt/config/judge/math.yaml`, `check-contamination.yaml`, and `recipes/openmathreasoning/`)
- **Open-Source Dataset & Models**: [nvidia/OpenMathReasoning](https://huggingface.co/datasets/nvidia/OpenMathReasoning) (CC BY 4.0: `genselect` 565,620, `cot` 3,201,061, `tir` 1,718,466, and the 540K → 306K erratum) · `nvidia/OpenMath-Nemotron-{1.5B,7B,14B,14B-Kaggle,32B}`
- **Knowledge Base Index Backlink**: [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **Verification Scope**: Directly read the full HTML text of arXiv `2504.16891` (§1–§8, Tables 1–10 including exact DOM `.ltx_phantom` numeric checks, Figures 1–4, and Appendices A–F), and verified the `nvidia/OpenMathReasoning` dataset card plus the math-equivalence judge and decontamination prompt configs in `NVIDIA-NeMo/Skills`. All metrics, case studies, and architectural analyses are strictly anchored to these primary sources.
