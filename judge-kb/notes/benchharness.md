---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- Solvability & Grader Self-Checks
- Task Authenticity & Anti-Leakage
- Judge Calibration & Alignment
category: 19-auto-benchmark
one_liner: Multi-tier QA and error-attribution protocol for auto-generated benchmarks achieving 98.2% item correctness via pre-verified failure feedback and tail calibration.
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

**English** | [中文](./benchharness.zh.md)

> **Executive Summary**: BenchHarness (`arXiv:2606.06462`; v1 *Benchmark Agent*, formally renamed *BenchHarness* in November 2026 v2) is an end-to-end automated framework that recasts existing annotated datasets into anti-saturated custom multimodal benchmarks, generating **16 cross-modal suites totaling 3,200 items** from `General-Bench` (7 Image–Text, 5 Audio–Text, 4 Image–Audio–Text). From an evaluation and quality-assurance (Judge) perspective, BenchHarness contributes a comprehensive **lifecycle anti-distortion QA architecture** for automatically generated benchmarks: (1) an admission-stage three-step gate—`Initial Review` (mandating observable acceptance checks) → single `Repair` (recomputing gold from scratch) → independent `Final Review` (capped at $\le 4$ safe local edits; major flaws rejected with auto-replenishment)—that intercepts up to **81.2%** defective candidates produced by freehand single agents; (2) **orthogonal multi-dimensional error attribution** (iron rule: "pseudo-difficulty" caused by missing, ambiguous, or broken evidence must *never* inflate difficulty scores and must instead penalize evidence correspondence) coupled with a **multiple-choice unique-exclusivity rule**; (3) a **pre-verified failure-feedback protocol** in which the Guidance Agent independently re-checks failure gold labels against solver-visible inputs, contrasts verified failures with matched passing controls, stress-tests guidelines with `weakening_rewrite`, and explicitly abstains (`insufficient_evidence`) when evidence falls short; and (4) **three-pillar external acceptance** combining dual-reviewer strict union auditing, dual heterogeneous LLM-as-a-Judge (`GPT-6.1-Sol` + `Seed-2.1-Turbo`) low-score tail alignment, and monotonic scaling checks—achieving **99.1%** evidence correspondence, **99.6%** task alignment, and **98.2%** human-verified correctness while transparently exposing the "proxy-text vs. raw-waveform" blind spot in audio auditing.

---

## 1. Background & Three Systemic Quality-Distortion Traps in Automated Benchmark Synthesis

As benchmark authoring shifts from slow manual curation toward multi-agent automated recasting (BenchHarness coordinates a Benchmark Planner for decomposition and source grounding, a Benchmark Executor invoking non-LLM deterministic media tools, and a Guidance Agent running 0–2 feedback recasting rounds), evaluation QA faces three systemic failure modes that can silently ruin benchmark trustworthiness:

1. **Feedback loops amplifying broken items as "hard items"**: If an automated refinement loop harvests items where frontier models failed and extracts patterns to make the next round harder—when those failures actually stemmed from wrong reference labels, missing evidence, or ambiguous options—the feedback loop systematically clones annotation bugs into a "hard-item template" across the entire regenerated suite.
2. **Coupled quality dimensions blinding judges to both "broken pseudo-difficulty" and "shortcut pseudo-difficulty"**: Collapsing format compliance, evidence support, gold validity, target-skill necessity (anti-shortcut), and reasoning depth into one vague quality score causes judges either to praise unsolvable broken items as "high difficulty" or to pass well-formatted items solvable via text-only priors without inspecting the image or audio.
3. **Distractor synthesis inducing hidden multiple-valid-answer false negatives**: When an LLM aggressively engineers highly plausible distractors, it frequently creates a second option equally consistent with the stem and evidence, silently penalizing strong reasoning models.

BenchHarness (v2, default `GPT-6.1-Sol` backbone) validates across **16 benchmarks × 200 items = 3,200 items** how tiered gating, orthogonal attribution, failure gold pre-verification, and three-pillar external validation jointly lock in **high correctness (98.2%)**, **sharp difficulty drops (−5.8 to −72.7 pp)**, and **strict cross-scale monotonic ranking**.

---

## 2. Full-Lifecycle QA Gates & Code-Level Deterministic Guardrails

Rather than slapping a single LLM grader onto exported items at the end, BenchHarness distributes four interlocking defense layers across the entire synthesis lifecycle:

```text
[Stage 1: Planning-Time Gates]
  Design bans leak-prone text fields ──▶ Grounding real-sample Assess (+ v1 Score-and-Filter)
                                            │
                                            ▼
[Stage 2: Generation Code Guardrails + Per-Item 3-Step Admission Gate]
  generation_contracts (SHA-256 / media contract) + argument_repair (content-immutable)
  + MODAL_VALIDATORS + stable_seed option shuffling + bottom-up gold re-derivation
                                            │
                                            ▼
  Initial Review ──(fixable flaws)──▶ Repair (single full rewrite + recompute gold) ──▶ Independent Final Review
  (emits path/problem/change/check)                                                    │ (≤4 safe edits ≤80 chars;
                 ──(passes)────────────────────────────────────────────────────────────┘  no gold/media/logic edits)
                                            │
                                  ┌─────────┴─────────┐
                                 Pass               Reject ──▶ Auto-replenish from unused raw pool (no lowering bar)
                                  ▼
[Stage 3: Pre-Verified Failure Feedback (Refinement with Feedback)]
  Pilot model on E^(t-1) ──▶ Exploration (matched controls) ──▶ Case Review (re-verify failure gold
                         from solver-visible inputs ONLY!) ──▶ Drop questionable/unverifiable items
                         ──▶ Synthesis (mechanism clustering) ──▶ Guidance Review (weakening_rewrite
                         anti-shortcut self-check; abstain via insufficient_evidence if unsupported)
                                            │
                                            ▼
[Stage 4: Pre-Release Three-Pillar External Acceptance (Benchmark-Level)]
  1. Dual-reviewer strict union audit (50 items × 2; either Fail = Fail) + full 200-item human adjudication
  2. Dual heterogeneous LLM-as-a-Judge (GPT-6.1-Sol + Seed-2.1-Turbo) 4-dim scores + low-score tail alignment
  3. Intra-family monotonic scaling check (verifies low scores reflect true skill barriers, not label noise)
```

### 2.1 Deterministic Code Guardrails & the "Re-Derive Gold" Mandate

Inspecting the open-source codebase `Shiyun-x/Benchmark-Agent` alongside Appendix B.2.2 shows how deterministic Python guardrails intercept structural faults *before* any LLM reviewer is invoked:
- **Deterministic Contracts & Format-Only Schema Repair**: `generation_contracts.py` enforces client-agnostic SHA-256 fingerprints, JSON dot-path normalization, and multi-track media contracts; `argument_repair.py` fixes malformed tool-call JSON under hard caller invariants that **strictly permit only parameter-name or wrapper repairs while forbidding any edits to verbatim dialogue, speaker identity, segment order, timelines, acoustic settings, or item answers**; `verification.py` runs `MODAL_VALIDATORS` and `stable_seed` deterministic option shuffling (preventing answer-position bias); and `rule_ledger.py` provides an optional model-free exact symbolic inference engine for formal-logic tasks (Query 40).
- **Ban on Inheriting Legacy Labels**: Generation prompts explicitly require **independently deriving the gold answer and `answer_justification` from the completed question, options, and rendered media—never copying the raw source dataset's old label**, severing label drift after asset transformation.

### 2.2 Privilege-Isolated Three-Step Admission Gate (Initial Review → Repair → Final Review)

1. **Initial Review (Actionable Diagnosis, Not Vague Critique)**: Audits goal alignment, gold validity, solvability, difficulty, anti-leakage, and schema compliance under the explicit maxim **"Design is intent, not proof"**—forcing the reviewer to trace the actual solving path. Every defect must emit a structured quadruple `{path, problem, change, check}` banning platitudes like *"increase difficulty"* or *"integrate evidence better"*, and requiring **an observable acceptance test verifying elimination of the defect itself rather than merely confirming an edit occurred**.
2. **Repair (Single Holistic Revision, No Band-Aid Patches)**: Granted **one complete revision** (allowed to co-update context, stem, all options, and gold together), explicitly warned that *"simply deleting a leaking sentence often leaves shortcuts intact elsewhere; return a fully reconciled item with recomputed gold and media,"* and required to return `blocked` honestly if unrepairable.
3. **Independent Final Review (Strictly Constrained Cold Gate)**: Forbids redesign, new searches, or substantive rewrites. To prevent final review from morphing into an unchecked second generator, it is tightly shackled to **at most 4 unambiguously safe local text fixes** (restricted to `format`, `typo`, `factual_wording`, or `reference_format`; `before`/`after` $\le 80$ characters with `before` uniquely matching the source; **zero edits permitted to gold labels, media, full passages, or evidence dependencies**). Any wrong/ambiguous gold, missing premise, modality mismatch, or skill-bypassing shortcut triggers outright rejection, followed by Executor replenishment from untouched source items—eliminating pressure to lower standards to hit the 200-item quota.

---

## 3. Orthogonal Error Attribution, Multiple-Choice Exclusivity & Pre-Verified Failure Feedback

### 3.1 Orthogonal Multi-Dimensional Error Attribution (From v1 Six Dimensions to v2 Four Anchored Scales)

In v1 (Appendix A.2), BenchHarness established **1 benchmark-level metric (`UIA`, User Intent Alignment) + 5 strictly orthogonal item-level metrics**—`FSQ` (Format & Schema Quality), `QAC` (QA Semantic Consistency), `CQC` (Context/Media–Question Correspondence), `TSD` (Target Signal Dependency, targeting shortcuts), and `SSC` (Target Skill Challenge)—bound by three rigorous **Scoring Principles**:
1. **Penalize missing evidence under `CQC`, never cross-penalizing `QAC`**: If a QA pair is internally coherent yet unsupported by the attached image/audio/context, deduct `CQC` alone without double-penalizing `QAC`;
2. **Penalize shortcuts under `TSD`/`SSC`, never under format or correspondence**: If a question is well-formed and evidence-backed yet trivially solvable via text priors, preserve high `FSQ`, `QAC`, and `CQC` while deducting strictly on `TSD` and `SSC`;
3. **Iron rule against "broken pseudo-difficulty"**: **Difficulty caused by missing evidence, ambiguous phrasing, or corrupted media must NEVER raise `SSC` and must instead penalize `CQC` (and correctness).**

For large-scale v2 automated auditing (Appendix D.2), this was distilled into four crisply anchored 1–5 scales (mapped to 0–100): **Format Quality**, **Evidence Correspondence**, **Task Alignment** (explicitly noting that *"routine cues or easy solvability do not reduce a full alignment score,"* cleanly decoupling alignment from difficulty), and **Answer Validity**. The 5-tier **Answer Validity** rubric is a textbook blueprint for automated MCQ auditing:
- `1`: Confirmed wrong gold answer, or unsolvable as written;
- `2`: Major ambiguity or fatal defect rendering a single gold label unreliable (archetypally **two equally valid competing options**, or an answer-altering omission);
- `3`: Core answer is uniquely correct and reliably gradable, but localized wording, precision, or non-critical flaws require pre-release polish (must specify exact fix and prove gold stays unchanged; *never* use 3 as a compromise for uncertainty, broken mandatory clauses, or competing correct choices);
- `4`: Uniquely correct core answer with at most one minor phrasing blemish that does not affect reliable use;
- `5`: Correct, clear, reliably gradable, and completely free of validity flaws.
- Additionally mandates: **whenever unresolved factual uncertainty prevents a reliable verdict, record a missing score rather than guessing.**

### 3.2 Multiple-Choice Unique-Solution Exclusivity Rule (v2 Appendix D.1)

Both full human `Item Correctness` adjudication and automated `Answer Validity` enforce a three-part conjunctive necessary-and-sufficient condition:

$$\text{Item Correct} \iff \text{solvable as written} \;\land\; \text{gold satisfies every stated condition} \;\land\; \neg\exists\,\text{competing distractor also satisfying conditions}$$

In short, a judge cannot merely confirm "Option A is true"—it must also establish that B, C, and D are exclusively falsified by the stem and media; **mislabeled items, unsolvable stems, and dual-valid options all count as correctness failures**.

### 3.3 Pre-Verified Failure Feedback & `weakening_rewrite` Anti-Shortcut Auditing (v2 Appendix B.2.3)

Inside Refinement with Feedback, the Guidance Agent acts as a highly disciplined **error-auditing judge** executing three safeguards against feedback poisoning:
1. **Strict Separation of "Solver-Visible View" from "Author Context"**: During `Case Review`, the judge must re-verify every failed item's gold label using *only* the exact inputs and media seen by the evaluated model—never treating generation notes as ground truth. Any item with questionable gold or missing key media is labeled `questionable` / `unverifiable`, and **refinement rules are strictly forbidden from drawing on passing controls or unverified failures**.
2. **Counterfactual Attribution via Matched Passing Controls**: `Exploration` and `Synthesis` pair verified failures with structurally similar passing items to eliminate false hypotheses (e.g., cues also present in passing controls cannot explain failure), explicitly warning that *"a model's option selection does not reveal its private reasoning"* and requiring separation of observed facts, supported inferences, and untested hypotheses.
3. **`weakening_rewrite` Adversarial Self-Check & Insufficient-Evidence Abstention**: During `Guidance Review`, the judge must craft **the easiest valid item obeying each proposed guideline (`weakening_rewrite`)**; if that trivial rewrite sidesteps the observed failure mechanism, the guideline must be tightened, explicitly exclude the trivial variant, or be dropped. If insufficient independent, gold-verified failures remain, the judge must output `readiness = insufficient_evidence` with empty guidance `""`, curbing hallucinated rules.

---

## 4. Three-Pillar External Acceptance & Deep Analysis of Judge Blind Spots

### 4.1 Dual-Reviewer Strict Union Auditing & Dual Heterogeneous LLM Low-Score Tail Calibration (v2 Table 1 & Figure 4)

All 16 benchmarks (3,200 items) underwent two mutually corroborating external quality audits:
- **Human Strict Union Protocol (Appendix D.1)**: 50 items per benchmark were audited independently by 2 human reviewers under a **strict union rule (Fail by *either* reviewer = Fail)** to maximize defect recall; all 200 items per suite underwent human final `Item Correctness` adjudication assisted by `GPT-6.1-Sol`.
- **Dual Heterogeneous LLM-as-a-Judge (Appendix D.2)**: Two distinct model families—**`GPT-6.1-Sol` and `Seed-2.1-Turbo`**—independently scored all 3,200 items on 1–5 scales, equally weighted (50/50) and scaled ×20 to 0–100.

| Modality Group (# Suites) | Human: Evidence Corr. (%) | Human: Task Align. (%) | Human: Item Correctness (%) | Dual LLM: Format / Evid. / Align. / Ans. Valid. (/100) | Lowest-Score Diagnostic Alert |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Image–Text (7 suites)** | 96.0–100.0 | 98.0–100.0 | 96.0–99.0 | 99.2–100 / 98.6–100 / 97.6–100 / 96.4–100 | Diagnostic Evidence Ans. Valid. **96.4**; Animal Reasoning human correct **96.0%** |
| **Audio–Text (5 suites)** | **100.0** (all 5) | **100.0** (all 5) | **98.0–100.0** | **100.0** / **100.0** / 97.8–100 / **100.0** | 3 suites (Target-Speaker, Speaker Attribution, Lyric Interference) hit **100.0** on every metric |
| **Image–Audio–Text (4 suites)** | 98.0–100.0 | **100.0** (all 4) | 96.0–98.5 | 99.6–100 / 99.4–100 / 99.8–100 / **90.1–100** | **Visual Detail QA Ans. Valid. 90.1** (human correct 96.0%): fine-grained pixel visibility is most contested |
| **16-Suite Mean (3,200 items)** | **99.1%** (9/16 perfect) | **99.6%** (7/16 perfect) | **98.2%** | **98.3–99.9** | Near-ceiling across almost all dimensions; residual disputes center on fine-grained vision |

**High-Value Methodological Check — "Low-Score Tail Agreement" (Figure 4)**: Because the three-step admission gate ensures most shipped items pass or score 5/5, headline raw agreement is trivially inflated to 98%+. The authors therefore sliced strictly into the **low-score / failure tail**:
- Among items marked `Fail` by *either* human reviewer, the **overwhelming majority were marked `Fail` by both humans AND received the minimum score `1` from both LLM judges**;
- Among items scoring $<5$ from at least one LLM judge, the two heterogeneous judges typically landed in the same severity band (`3–4` or `1–2`), confirming that dual heterogeneous judges reliably catch true tail defects rather than emitting random jitter.

### 4.2 Final-Review Gate Interception, Cross-Backbone Stability & Monotonic Scaling Validity (v2 Tables 2–5 & Figs. 5–6)

1. **Final Review Protects Output Quality, but Upstream Misalignment Collapses Yield (Table 5, `GPT-6.1-Sol`, mean across 3 cross-modal suites)**:

| Upstream Authoring Config | LLM Judge Task Align. | LLM Judge Answer Valid. | Shared Final Review Pass Rate (%) | Judge-Gating Attribution |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** | **98.9** | **76.7%** | Contracts + verified failure guidance let nearly 4/5 candidates clear final review |
| w/o Refinement (0 feedback) | 99.6 | 99.5 | 67.7% | Missing failure-contrast attribution lowers final yield by 9.0 pp |
| w/o Grounding (raw retrieval) | 93.8 | 94.6 | 53.2% | Skipping real-sample inspection floods final review with misfits (Artwork only 26.5%) |
| w/o Design (no splitting) | 83.9 | 93.6 | 41.0% | Ambiguous compound spec drops Scene Misdirection alignment to 68.8 |
| **w/o Executor (single agent)** | **90.1** | **95.4** | **18.8%** | **Even with independent Final Review protecting quality, >81% of outputs must be rejected** |

2. **Cross-Backbone Quality Uplift (Table 4)**: Across `GPT-6.1-Sol`, `Gemini-3.8-Flash`, `DeepSeek-V4.1-Flash`, and `Qwen3.5-397B-A17B`, full BenchHarness raises mean Task Alignment from **78.2 to 92.1 (+13.9)** and Answer Validity from **91.2 to 95.8 (+4.6)** over Direct Generation, with all backbones $\ge 85.4$ across all four dimensions.
3. **Intra-Family Monotonic Scaling Confirms "Low Scores Reflect Skill, Not Noise" (Tables 2–3 & Figs. 5–6)**: On the 6 paired benchmarks with native source accuracy, recasting drops model scores by **5.8–72.7 pp** (from 80%–100%) and expands pairwise gaps by **+2.9 to +27.3 pp**, pushing 8/9 open-weight VLM and 5/5 Omni averages under 65%—yet **`Qwen3-VL-8B → 32B` and `Qwen3.5-9B → 27B` increase strictly monotonically across all 7 Image–Text suites, 4 Qwen Omni tiers preserve 100% identical ranking across all 9 audio-bearing suites**, and `GPT-6.1-Sol > 5.6-Sol` and `Gemini-3.8-Flash > 3.6-Flash` show zero inversions—corroborating that score drops stem from genuine capability barriers rather than corrupted labels.

### 4.3 Critical Limitations & Judge Blind Spots to Watch

1. **Modality Degradation in Audio Auditing**: Appendices C.1 and D.2 candidly reveal that **while evaluated models listen to rendered audio waveforms, both the Guidance Agent and the dual LLM judges audit transcripts plus audio production metadata JSON**! This explains why all 5 Audio–Text benchmarks score nearly perfect 100.0 under the LLM judges: text proxies are blind to TTS mispronunciations, phase masking in overlapping speech, or overpowering sung background lyrics rendering speech unintelligible to human ears.
2. **Single-Family Pilot Feedback Exposure**: Refinement relied solely on `Qwen3.8` models without an external held-out monitor (unlike [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md)), posing a drift risk across deeper iterations.
3. **Residual 1.8% Error & Static QA Scope**: Even after three-step gating and dual LLM auditing, full human adjudication still caught **1.8%** mean (up to **4.0%**) labeling/exclusivity defects, leading the authors to note in Appendix E that lightweight human verification remains indispensable; moreover, the protocol targets static MCQ/QA rather than isolated stateful agent sandboxes.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Gate Every Failure-Feedback Loop with "Independent Gold Re-Verification + Matched Passing Controls + Abstention Exit"
- **Paper Anchor**: Before extracting any refinement rule, BenchHarness v2's Guidance Agent re-verifies every failure's gold label solely from solver-visible inputs, drops `questionable`/`unverifiable` items, contrasts against matched passing controls to eliminate spurious explanations, runs `weakening_rewrite` anti-shortcut attacks, and returns `insufficient_evidence` with empty guidance when support is thin.
- **Concrete Implementation**: In any pipeline using model failures to audit datasets, filter hard items, or steer synthesis, install a **Failure-Verification Judge** as Gate #1: (1) adjudicate *"model error vs. item defect (wrong gold/missing premise/broken tool)"*, routing defects to a **Repair Queue** rather than a **Hard-Template Queue**; (2) include matched passing controls to refute irrelevant surface correlations; and (3) grant diagnostic judges a legitimate **`insufficient_evidence` abstention path** so LLMs stop fabricating patterns out of sparse noise.
- **Boundaries & Pitfalls**: Never reuse the generator's own context or authoring notes to verify its failures (inviting confirmation bias); strip authoring traces so the verifier sees strictly the solver's view, and overlay human spot-checks on high-weight failures in open-ended domains.

### 2. Codify "Orthogonal Error Attribution" in Dataset Audit Rubrics to Sever "Broken Pseudo-Difficulty" from True Challenge
- **Paper Anchor**: v1 Appendix A.2 decouples `FSQ / QAC / CQC / TSD / SSC` with the iron law that **unsolvable or ambiguous broken items NEVER receive high difficulty (`SSC`) and must be penalized under `CQC`/correctness**; v2's `Answer Validity` sharpens this into a 5-point ladder separating unsolvable/wrong gold (`1`), competing valid options (`2`), local polish with intact gold (`3`), and shippable (`4–5`).
- **Concrete Implementation**: Retire vague single-score "item quality 1–5" audits. Enforce a **five-dimension orthogonal audit rubric** (format compliance, evidence completeness, unique gold validity, anti-shortcut target dependency, reasoning/task depth) with explicit prompt vetoes banning cross-dimension double-counting and enforcing *"broken = zero difficulty."* Hard-reject `Answer Validity ∈ {1, 2}` and route `3` to targeted wording fixes.
- **Boundaries & Pitfalls**: More orthogonal dimensions demand stronger instruction-following judges; validate per-dimension human–judge alignment specifically on failing/low-scoring items so weaker judges do not conflate evidence defects with answer validity.

### 3. Enforce "Privilege-Isolated Three-Step Review" and a Mandatory "Distractor Falsification Table" for Multiple Choice
- **Paper Anchor**: BenchHarness separates `Initial Review` (observable `check` prescriptions) → single holistic `Repair` (recomputed gold) → independent `Final Review` (capped at $\le 4$ local text edits $\le 80$ chars, zero gold/media edits, hard rejection with replenishment), while defining MCQ correctness strictly as requiring *no competing valid distractor*.
- **Concrete Implementation**:
  1. **Physically isolate review from rewriting**: Never allow a final gatekeeper to rewrite items heavily and rubber-stamp its own edits; any substantive change must pass through an independent Repair step and re-enter cold Final Review.
  2. **Require per-distractor falsification**: When auditing multiple-choice items, require the judge to cite an explicit **falsification proof** for every distractor (naming the stem constraint or evidence fact it violates); flag any unfalsified distractor as a potential competing valid option.
- **Boundaries & Pitfalls**: Auto-replenishment prevents lowering standards to meet quotas, yet if a subtask's final pass yield collapses (e.g., `w/o Grounding` hitting 26.5% on Artwork), blind replenishment burns compute and induces severe **selection bias** (retaining only easy-to-pass source items). Trigger human root-cause inspection whenever subtask yield falls below a health floor (e.g., $<40\%$).

### 4. Adopt a Three-Pillar Pre-Release Acceptance Standard: Dual-Human Union, Dual-LLM Tail Calibration & Monotonic Scaling
- **Paper Anchor**: Rather than resting on a 99% mean score, BenchHarness combines: (1) dual-reviewer **strict union auditing** (maximizing defect sensitivity); (2) dual heterogeneous LLMs (`GPT-6.1-Sol` + `Seed-2.1-Turbo`) calibrated explicitly on the **low-score/failure tail** (Figure 4); and (3) **intra-family monotonic scaling checks** (8B→32B, 4 Qwen Omni tiers).
- **Concrete Implementation**: Standardize this three-part **Benchmark Acceptance Pack** prior to releasing any new suite:
  - Use strict union rather than majority averaging in human spot-audits to surface hidden defects;
  - Calibrate automated audit judges using **score-stratified sampling heavily weighted toward the low-score tail (score $\le 3$)** to guarantee defect recall;
  - Require every "high-difficulty" benchmark claiming steep score drops to plot **cross-size monotonic scaling curves across $\ge 2$ model families** (inversions or random scatter strongly signal broken labels or graders).
- **Boundaries & Pitfalls**: Monotonic scaling is necessary but *not* sufficient—stronger models can sometimes maintain monotonic order even amid hidden rules or mild label pollution (cf. [Benchmarks' Last Exam](./benchmarks-last-exam.md) audits of SkillsBench and DeepSWE). Treat scaling as a noise screen, never a substitute for item-level inspection.

### 5. Eliminate Multimodal "Proxy-Text Blind Spots": Mandate Modality Parity for Judges
- **Paper Anchor**: BenchHarness's audio judges and Guidance Agent read **transcripts + synthesis parameter JSON** instead of rendered mixed WAVs—producing spotless 100.0 automated scores while missing potential TTS artifacts or lyric-masking unintelligibility; similarly, level 1–5 image degradation can look reasonable in JSON while blurring out the sole answering pixels.
- **Concrete Implementation**: For benchmarks involving audio, video, image degradation, or visual rendering (PPT/PDF/charts), enforce **Judge Modality Parity**: the auditor must inspect the **exact rendered native media** delivered to test models—pairing native Omni audio judges with objective acoustic floors (SNR, STOI intelligibility, independent ASR WER checks), and pairing VLM blind checks with human spot-audits for degraded images.
- **Boundaries & Pitfalls**: Native multimodal judges cost more and can lag flagship text models on complex logical deduction. The optimal engineering pattern is **dual-channel conjunctive verification**: use native media/acoustic metrics (SNR/STOI/Omni listening) strictly for *physical intelligibility and perceptual clarity*, use verified transcripts + strong text judges for *logical rigor and option exclusivity*, and pass an item only if **both** channels approve.

---

## References & Provenance

- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry #7)
- **Paper (v1: 2026-06-04 *Benchmark Agent*; v2: 2026-11-25 *BenchHarness*)**: https://arxiv.org/abs/2606.06462
- **Official Code Repository**: https://github.com/Shiyun-x/Benchmark-Agent
- **Project Page**: https://benchmarkagent.github.io/
- **Related Cross-Reference Notes**: [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) · [Benchmarks' Last Exam](./benchmarks-last-exam.md)
- **Verification Scope**: Full close reading of `arXiv:2606.06462v2` HTML (Sections 1–5, Tables 1–5, Figure 4–6 captions, Appendices A–F including review/refinement prompt templates in B.2.2/B.2.3 and full human + dual-LLM rubric anchors in D.1/D.2) plus `arXiv:2606.06462v1` (Appendix A.2 six-dimensional orthogonal attribution principles and Score-and-Filter), cross-verified against core source modules in `Shiyun-x/Benchmark-Agent`.
