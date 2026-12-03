---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- Automated Synthesis Loops
- Task Design
- Difficulty & Anti-Saturation
category: 19-auto-benchmark
one_liner: Brain–cerebellum planning-execution and failure-contrast refinement harness that deterministically recasts saturated datasets into challenging multimodal benchmarks.
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

**English** | [中文](./benchharness.zh.md)

> **Executive Summary**: BenchHarness (`arXiv:2606.06462`; originally released in June 2026 as v1 *Benchmark Agent*, formally renamed *BenchHarness* in November 2026 v2 with an added feedback-refinement loop) tackles a high-leverage engineering problem: **given a natural-language evaluation goal and target item budget, how to automatically repurpose and deterministically transform existing annotated datasets into anti-saturated, high-discrimination, high-yield custom multimodal benchmarks**. The system adopts a three-stage brain–cerebellum architecture: the **Benchmark Planner (brain)** handles orthogonal subtask decomposition, dual-channel Dataset Card retrieval, real-sample auditing (`Assess`), and global quota allocation with mandatory upstream fallback; the **Benchmark Executor (cerebellum)** enforces code-level media contracts and a four-stage state machine backed by a non-LLM parameterized deterministic tool suite for single-sample synthesis, targeted web verification, and three-step QA gating with automatic replenishment; and the **Guidance Agent (refinement loop)** independently re-verifies gold labels on model failures, contrasts verified failures against matched passing controls to distill mechanism-level guidelines, and regenerates items from the raw source pool. Over the `General-Bench` pool, BenchHarness built **16 cross-modal benchmarks totaling 3,200 items** at **0.2–0.3 min/item** (**20×–25× faster** than human authoring at 5–6 min/item), achieving **98.2%** human-verified correctness, **99.1%** evidence correspondence, and **99.6%** task alignment. Paired tests on source samples already saturated at **80.0%–100.0%** accuracy show that recasting drops model scores by **5.8–72.7 pp**, expands pairwise model gaps by **+2.9 to +27.3 pp**, and lifts final-review acceptance yield to **76.7%**—**4.1× higher** than a single agent calling the same tools (**18.8%**).

---

## 1. Research Motivation & Version Evolution: Why Recasting Saturated Legacy Data Is a High-Leverage Anti-Saturation Strategy

As LLMs and MLLMs iterate rapidly, static benchmarks saturate at an accelerating pace (Figure 2 illustrates successive Qwen and Qwen-VL generations quickly hitting ceilings on classic benchmarks, compressing inter-model separation). Yet collecting raw media from scratch, recruiting domain annotators, and enforcing QA is prohibitively slow—v1 timing measurements show manual authoring of a single multimodal reasoning item averages **5–6 minutes**, far too slow for quarterly or monthly model release cycles.

A dramatically higher-leverage path is to **repurpose and deterministically recast existing large-scale annotated datasets**, leveraging their vetted raw assets and factual metadata for new evaluation goals. Prior automated benchmark builders (e.g., AutoPaperBench, ConDABench, TimeSeriesExamAgent, AutoBencher, ArenaBencher) exhibit two recurring bottlenecks: (1) **tight coupling to fixed task schemas or hand-picked source datasets**, preventing open-ended natural-language benchmark specification; and (2) **partial-stage automation** (e.g., only rewriting stems or mutating legacy items), lacking a reliable end-to-end orchestration harness connecting requirement decomposition, source discovery and sample inspection, blueprint planning, deterministic multimodal transformation, QA replenishment, and failure-feedback recasting.

> **Two-Version Evolution (v1 vs. v2)**:
> - **`v1` (2026-06, *Benchmark Agent*)**: Introduced the two-stage planning–execution multi-agent framework validated across 15 benchmarks; introduced three-dimensional **Score-and-Filter** pruning during Grounding (alignment, robustness, signal preservation) and measured authoring speed at **0.2–0.3 min/item** (vs. human Audio-based Reasoning at 6 min/item and Art Reasoning at 5 min/item, a **20×–25×** speedup).
> - **`v2` (2026-11, *BenchHarness*)**: Rebuilt **16 cross-modal benchmarks × 200 items = 3,200 items** uniformly from the `General-Bench` multimodal pool (7 Image–Text, 5 Audio–Text, 4 Image–Audio–Text), formalized the brain–cerebellum architecture, introduced the core **Refinement with Feedback** loop (secondary recasting driven by verified model failures vs. matched passes), and added 4-backbone cross-model comparisons plus full component ablations. This note centers on v2 and the open-source codebase `Shiyun-x/Benchmark-Agent`, explicitly flagging supplemental v1 findings.

---

## 2. Three-Stage Brain–Cerebellum Authoring Architecture & Engineering Details

BenchHarness decomposes end-to-end benchmark synthesis into high-level planning (Benchmark Planner), low-level contract-bound execution (Benchmark Executor), and feedback-driven regeneration (Refinement with Feedback):

```text
Natural-language evaluation requirement R + target item count (query JSON)
                        │
                        ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  Module 1: Benchmark Planner (Brain — Compilation, Grounding & Quotas)      ║
║  ┌──────────────┐   ┌─────────────────────────────────┐   ┌──────────────┐  ║
║  │ Design Agent │──▶│ Grounding Agent                 │──▶│ Allocation   │  ║
║  │ Proposer     │   │ Preference → Search(BM25+TFIDF) │   │ Agent        │  ║
║  │ Revise/Discard   │ → Assess(inspect real samples)  │   │ Alloc→Diagnose  ║
║  │ (1-3 orthog. │◀──┤ → Plan (≥1 verified blueprint,   │◀──┤ →Adjustment  │  ║
║  │  subtasks)   │   │   capped at 5 per subtask)      │   │              │  ║
║  └──────────────┘   └─────────────────────────────────┘   └──────────────┘  ║
║       ▲ ────── Mandatory upstream fallback (no viable source / quota gap) ──┘
╚══════════════════════════════════════╤══════════════════════════════════════╝
                                       │ emits executable plan B = {(s_i, {(d_ij, b_ij, q_ij)})}
                                       ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  Module 2: Benchmark Executor (Cerebellum — 4-Stage Machine + Det. Tools)   ║
║  For each allocated raw sample (code-level contracts + per-stage disk cache):║
║   1. Proposal (2-3 distinct directions + targeted Web Search for 1st-hand   ║
║                factual evidence only when needed)                           ║
║   2. Design   (item-level spec: media edits, target skill hook, distractor  ║
║                exclusivity boundaries; web search disabled)                 ║
║   3. Generation (non-LLM parameterized deterministic tools + bottom-up gold ║
║                  re-derivation from final artifact; Replan on blockage)     ║
║   4. Quality Review (Initial Review → single Repair → independent Final)    ║
║   5. Auto-Replenishment (sample unused source items if passes < quota q_ij) ║
╚══════════════════════════════════════╤══════════════════════════════════════╝
                                       │ exports initial benchmark E^(0)
                                       ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  Module 3: Refinement with Feedback (0-2 Failure/Control Recasting Rounds)  ║
║  Pilot feedback model on E^(t-1) ──▶ Guidance Agent 4-step pipeline:        ║
║    Exploration(matched passing controls) → Case Review(re-verify failure    ║
║    gold FIRST!) → Synthesis(mechanism clustering) → Guidance Review         ║
║    (weakening_rewrite anti-shortcut self-check; abstain if unsupported)     ║
║  Emits subtask guidance g_i^(t) ──▶ back to Executor on [RAW SOURCE POOL]   ║
╚═════════════════════════════════════════════════════════════════════════════╝
```

### 2.1 Benchmark Planner (Brain): Three-Agent Planning Loop with Mandatory Fallback

Given a broad natural-language requirement $R$ (e.g., *"I want to evaluate whether a model can understand a target speaker amid overlapping speech."*) and a target item budget, the Planner outputs a structured construction plan:

$$\mathcal{B} = \{(s_i, \mathcal{G}_i)\}_{i=1}^{N}, \quad \mathcal{G}_i = \{(d_{i,j}, b_{i,j}, q_{i,j})\}$$

where $s_i$ is a testable subtask, $d_{i,j}$ is a chosen source dataset, $b_{i,j}$ is a dataset-level transformation blueprint, and $q_{i,j}$ is the initial sample quota. Three specialized agents cooperate with mandatory **upstream fallback**:

1. **Design Agent (Orthogonal Subtask Decomposition & Schema Locking)**:
   - Compiles abstract evaluation goals into **1–3** single-item input–output orthogonal subtasks $\mathcal{S} = \{s_i\}$, specifying `id`, `name`, `description`, `answer_type` (preferring `choice`, followed by `binary`/`label`/`span`), `modalities`, `sample_schema`, and `keywords`;
   - Operates via an explicit tool loop: `proposer(guidance)` drafts candidates → `process_proposed_subtasks(accepted_subtask_ids)` selects finalists → `llm_revise_one_subtask` patches local defects / `discard_subtask` drops redundancies → `case_resolved` freezes the spec;
   - **Critical Anti-Leakage Constraint (Appendix B.2.1)**: Explicitly bans redundant text fields in multimodal input schemas that could bypass genuine perception, and mandates embedding multiple-choice options inside the `question` text.
2. **Grounding Agent (Dual-Channel Retrieval + Real-Sample `Assess` + Blueprint `Plan`)**:
   - Guided by a pivotal engineering principle: **evaluate a dataset's *transformation feasibility and potential*, not its raw off-the-shelf quality**—original media content, annotations, and correct QA are treated as trusted facts (legacy wrong options are *not* trusted), so even a dataset mismatched in original modality or difficulty is valuable if preset tools can bridge it.
   - Executes three structured steps:
     - **`Search` (with `Preference`)**: `Preference` first characterizes ideal source modalities, annotation structures, and domains for the subtask; **BM25 + TF-IDF cosine similarity** then retrieves candidate pool $\mathcal{D}_i$ over local Dataset Cards (built via `built_dataset_card.py` pointing to `raw_meta.source_json`) across **dual channels (native task description + available asset metadata)**;
     - **`Assess` (Real-Sample Inspection)**: Opens and inspects representative raw samples in batch to resolve concrete doubts about each candidate dataset—eliminating "card summary vs. actual data" mismatches;
     - **`Plan` (Dataset-Level Blueprinting)**: Combines inspection findings with Executor tool specifications to draft dataset-level blueprint $b_{i,j}$ (leaving item-level instantiation to the Executor), maintaining a compressed `working_note` decision log and capping each subtask at **5** `planned/ready` blueprints to curb search drift (paired in v1 with three-dimensional alignment/robustness/signal-preservation Score-and-Filter pruning).
   - **Mandatory Fallback Gate**: Downstream handoff occurs *only* when every $s_i \in \mathcal{S}$ has at least one vetted $(d_{i,j}, b_{i,j})$; otherwise concrete gaps are passed back as `grounding_feedback` **forcing the Design Agent to revise subtask definitions**.
3. **Allocation Agent (Quota Solving & Bottleneck Diagnosis)**:
   - Runs a controlled `attempt_allocation → diagnose_allocation → [set_subtask_allocation_order / set_subtask_dataset_allocation_order / refine_quota]` tuning loop (explicitly forbidding parameter oscillation) to balance subtask priority and real dataset capacity into quotas $q_{i,j}$; hard capacity deficits bounce diagnostics back upstream for redesign or re-grounding.

### 2.2 Benchmark Executor (Cerebellum): Four-Stage Controlled State Machine, Non-LLM Deterministic Tools & Code Contracts

Given plan $\mathcal{B}$, the Executor processes allocated raw samples individually (treating blueprint $b_{i,j}$ as an initial guide adaptable to each item's reality), persisting intermediate artifacts per substage to disk (`cache/<query_id>/`) for resumable large-scale synthesis:

1. **Proposal (Multi-Direction Divergence + Targeted External Grounding)**:
   - Inspects the item's raw content, media, and verified labels, proposing **2–3 materially distinct** transformation directions (each anchored via `source_refs` to raw field paths);
   - Explicitly warns that *"piling on extra facts, viewpoints, or longer options does not constitute genuine difficulty"*; invokes targeted Web Search *only* when a concrete concept needs external factual backing (prioritizing authoritative primary sources), logging key facts and real URLs into internal `evidence` for downstream verification (without needlessly leaking them to test-takers).
   - *Paper Example (Figure 7, Animal Reasoning)*: Starting solely from a German Shepherd photo and breed label, the Executor queries the breed's historical working role ("tending" sheep along unfenced farmland perimeters to protect crops), crafting an applied scenario question distinguishing four herding styles (*driving / leading / fetching / tending*).
2. **Design (Item-Level Detailed Specification)**:
   - Selects the strongest direction and jointly designs "media manipulation" and "QA logic" (web search is locked out here): specifies which source premises remain explicit, which must be inferred, and which evidence interaction chain uniquely dictates the answer; for multiple choice, pre-defines **substantive mutual-exclusivity boundaries between the gold option and plausible distractors**, deferring final wording and labels to Generation.
3. **Generation (Non-LLM Parameterized Deterministic Tools + `Replan` Recovery)**:
   - **Purely Deterministic Non-LLM Transformation Suite (Appendix B.1 & v1 Appendix A.3)**: Every perceptual transformation executes via explicitly parameterized programmatic operators—preventing generative-model semantic hallucinations and guaranteeing 100% reproducible provenance:
     - *Text-to-Speech (TTS)*: Controls language, speaking rate, volume, and pitch while locking speaker-voice identity across turns (the codebase uses `synthesize_audio.py` with MiniMax voice profiles to render audio jobs `evaluation_with_audio_settings.json → evaluation_ready.json`);
     - *Speech Segment Mixing*: Concatenates or mixes multiple utterances into **overlapping speech** using exact start/end timestamps, pauses, and per-track gains;
     - *Environmental Noise Injection*: Mixes specified ambient background noise across three calibrated tiers (low / medium / high);
     - *Background Music Mixing*: Preserves foreground speech duration while blending music featuring **sung English lyrics and accompaniment** (drawn from local `JamendoLyrics`) at calibrated signal-to-noise ratios to create intense semantic interference;
     - *Image Degradation*: Applies controllable levels 1–5 visual degradation (spatial blur, photometric distortion, compression artifacts, occlusion, noise) plus resizing;
     - *Speech-to-Text (STT)* and deterministic file/data-structure processing.
   - **Bottom-Up Gold Re-Derivation & `Replan` Fallback**: Before returning an item, Generation must **independently re-derive and justify the gold answer from the completed question and synthesized media** (never blindly inheriting legacy labels). If missing premises or constraint clashes block generation, a **`Replan`** template restructures a feasible design from existing source assets without new searches.
4. **Quality Review & Automatic Replenishment**:
   - Items flow through `Initial Review` (outputting exact fault location, cause, actionable fix, and observable check) → `Repair` (single holistic rewrite recomputing gold, forbidding lazy deletion of lines that leaves hidden shortcuts) → independent `Final Review` (allowing at most 4 safe local text edits $\le 80$ chars; any major flaw is rejected outright). Whenever passing items fall short of quota $q_{i,j}$, the Executor automatically draws fresh samples from the unused raw pool to replenish.
5. **Open-Source Code-Level Engineering Guardrails (verified in `Shiyun-x/Benchmark-Agent`)**:
   - `generation_contracts.py`: Client-agnostic deterministic content/media contracts enforcing SHA-256 fingerprints, JSON dot-path normalization, and multi-track audio/dialogue job validation;
   - `argument_repair.py`: Standalone schema fixer correcting malformed tool arguments under strict caller invariants that **forbid altering verbatim dialogue text, speaker identity, segment order, timelines, acoustic settings, or item answers**;
   - `verification.py`: Built-in modality validators (`MODAL_VALIDATORS`) and deterministic `stable_seed` option shuffling to eliminate position bias;
   - `rule_ledger.py`: Optional model-free exact symbolic rule-ledger inference engine for structured symbolic-logic queries (e.g., Query 40), guaranteeing zero hallucination in formal deduction.

### 2.3 Refinement with Feedback (Core v2 Innovation): Failure-vs.-Control Recasting Loop

After exporting initial benchmark $\mathcal{E}^{(0)}$, BenchHarness executes **0–2 rounds** of feedback refinement (piloted in main experiments with `Qwen3.8-27B` for image–text and `Qwen3.8-Omni-Flash` for audio-bearing benchmarks; across 16 benchmarks, 2 used 0 rounds, 9 used 1 round, and 5 used 2 rounds). Its **Guidance Agent** enforces four disciplined diagnostic steps to avoid "blindly cranking difficulty" or "amplifying broken items":

1. **Exploration (Matched Passing Control Selection)**: Selects **passing control items** closest in asset type, goal, and scope to representative failures within each subtask to establish a clean counterfactual baseline.
2. **Case Review (Re-Verify Failure Gold Labels First!)**: Audits every failure's reference answer and supporting evidence using *only* solver-visible inputs—**any item with dubious gold or missing key media is flagged `questionable`/`unverifiable` and strictly barred from guiding refinement**. Only verified true failures are dissected for tempting distractors and decisive evidence chains, while passing controls document already-solved distinctions or shortcuts.
3. **Synthesis (Mechanism-Level Rather Than Topic-Level Clustering)**: Clusters verified failures by *"which evidence interaction broke + why the distractor looked plausible"* into transferable English subtask guidelines $g_i^{(t)}$, detailing tempting cues, decisive distinctions, and observable triggers in raw assets while isolating item IDs out of the guidance field.
4. **Guidance Review (`weakening_rewrite` Anti-Shortcut Check & Abstention Gate)**:
   - For every candidate guideline, forces generation of **the easiest valid question conforming to its wording (`weakening_rewrite`)**—if that easy variant dodges the observed failure mechanism, the guideline must tighten applicability conditions, explicitly exclude the trivial variant, or be discarded;
   - If too few verified failures remain after review, explicitly returns `readiness = insufficient_evidence`, `mechanisms = []`, and `guidance = ""`—refusing to fabricate rules.
5. **Regeneration from the Raw Source Pool**: The decisive anti-overfitting boundary—**the Executor receives only the raw untouched source pool and $g_i^{(t)}$, with zero visibility into prior failed items or analysis logs**, re-running Proposal → Design → Generation → Quality Review from scratch to build $\mathcal{E}^{(t)}$ and re-evaluating with the same pilot model.

---

## 3. Panorama of 16 Cross-Modal Benchmarks, Empirical Results & Component Ablations

### 3.1 Sixteen Cross-Modal Benchmarks & Paired Anti-Saturation Results

Using default backbone `GPT-6.1-Sol` over the `General-Bench` pool, BenchHarness synthesized **16 benchmarks × 200 items = 3,200 items**:
- **Image–Text (7 benchmarks)**: Visual Answerability, Textual Misdirection, Narrative Causality, Diagnostic Evidence, Artwork Reasoning, Geographic Reasoning, Animal Reasoning;
- **Audio–Text (5 benchmarks)**: Target-Speaker Tracking (reference voiceprint + overlapping speech), Speaker Attribution (tracking cross-turn speaker-conditioned updates under continuous background music), Audio Misdirection, Audio Answerability, Lyric Interference (tracking spoken overrides and negations over sung English lyrics);
- **Image–Audio–Text (4 benchmarks)**: Visual Coverage (multi-view photos + spoken query classifying present/absent/undeterminable), Visual Detail QA, Scene Misdirection (both speech and text **collude in a plausible false interpretation** that models must overturn using the true photo—on which MiniCPM-o 4.5 and Qwen3-Omni-30B-A3B score just **1.5%**!), Art-Historical Reasoning.

**Core Quality, Difficulty & Discrimination Evidence (v2 Tables 1–3 & Figures 4–6)**:
1. **High Yield & Human–LLM Agreement**: Across all 16 benchmarks, strict dual-reviewer union auditing (50 items/benchmark; Fail by either reviewer counts as Fail) yields **99.1%** evidence correspondence (9/16 perfect) and **99.6%** task alignment (7/16 perfect); full 200-item human adjudication reaches **98.2%** mean item correctness (range 96.0%–100.0%). Dual heterogeneous LLM judges (`GPT-6.1-Sol` + `Seed-2.1-Turbo`) average **98.3–99.9** across four dimensions and align tightly with humans in the low-score failure tail.
2. **Breaking Saturation on Legacy Source Samples (6 paired benchmarks with native source accuracy)**: The exact same models already scored **80.0%–100.0%** on the untouched source samples; BenchHarness recasting lowered scores by **5.8–72.7 pp** while widening pairwise absolute model gaps by **+2.9 to +27.3 pp**.
3. **Strict Monotonic Scaling Across Sizes and Generations**:
   - On the 7 Image–Text benchmarks, **8 of 9** open-weight models average **below 65%** (only `DeepSeek-V4.1-Flash` breaks 65%), while `Qwen3-VL-8B → 32B` and `Qwen3.5-9B → 27B` scale strictly monotonically on **all 7 benchmarks**; proprietary flagships likewise separate cleanly (`GPT-6.1-Sol` beats `GPT-5.6-Sol` on all 7; `Gemini-3.8-Flash` beats `3.6-Flash` on all 7);
   - On the 9 audio-bearing benchmarks, **all 5** open-weight Omni models average **below 65%** (peaking at `Qwen3.8-Omni-Flash` 62.9%), and the 4 Qwen Omni models (`Qwen3-Omni-30B-A3B < 3.5-Omni-Flash < 3.5-Omni-Plus < 3.8-Omni-Flash`) preserve **100% identical relative ordering across all 9 benchmarks**.

### 3.2 Cross-Backbone Generality & Component Ablations (v2 Tables 4–5)

Two decisive attribution studies were run across 3 representative cross-modal benchmarks (Artwork Reasoning, Audio Answerability, Scene Misdirection; 200 items each):

1. **Direct Generation (single agent writing Python to search cards + calling the exact same tools) vs. BenchHarness across 4 open/closed backbones**:
   - Every backbone gained substantially inside BenchHarness: mean Task Alignment jumped from **78.2 to 92.1 (+13.9)** and Answer Validity from **91.2 to 95.8 (+4.6)**, with *all four* backbones (including `DeepSeek-V4.1-Flash`, `Qwen3.5-397B-A17B`, and `Gemini-3.8-Flash`) scoring **$\ge 85.4$** across all four quality dimensions (e.g., `Qwen3.5-397B-A17B` on Audio Answerability surged in Format Quality 85.4→100.0, Evidence Corr. 81.7→98.4, Task Align. 73.3→94.8). This proves **systematic harness orchestration—not dependence on one flagship proprietary model—is the primary driver of authoring quality**.
2. **Component Ablation with Fixed `GPT-6.1-Sol` Backbone (mean & breakdown across 3 representative benchmarks)**:

| Ablation Setting | Mean Task Align. (Artwork / Audio / Scene) | Mean Answer Valid. | Final Review Pass Yield (Artwork / Audio / Scene) | Core Construction Attribution |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6** (99.2 / 99.5 / 100.0) | **98.9** | **76.7%** (72.0 / 87.0 / 71.0) | Planning, real-sample audit, controlled execution & refinement maximize quality & yield |
| w/o Refinement (0 feedback rounds) | 99.6 (99.6 / 99.7 / 99.6) | 99.5 | **67.7%** (62.5 / 79.5 / 61.0) | Failure-contrast refinement not only targets difficulty but lifts final yield by **+9.0 pp** |
| w/o Grounding (raw BM25+TF-IDF) | 93.8 (95.8 / 91.6 / 94.0) | 94.6 | **53.2%** (26.5 / 80.5 / 52.5) | Skipping `Preference/Assess/Plan` crashes Artwork yield to **26.5%** (−23.5 pp mean) |
| w/o Design (no decomposition) | 83.9 (95.8 / 87.1 / 68.8) | 93.6 | **41.0%** (47.5 / 32.0 / 43.5) | Unsplit tri-modal requirement tanks Scene Misdirection alignment to **68.8** |
| **w/o Executor (light agent + same tools)** | **90.1** (94.2 / 95.9 / 80.3) | **95.4** | **18.8%** (15.5 / 23.0 / 18.0) | **Biggest yield bottleneck**: keeping the exact blueprint & tools without 4-stage execution collapses yield >4× (>81% rejected) |

### 3.3 Limitations & Applicability Boundaries

1. **Source Pool & Operator Ceiling**: BenchHarness thrives on transforming existing annotated assets; if a domain lacks indexable Dataset Cards or demands capabilities beyond preset deterministic operators (e.g., novel physics simulators or private enterprise DBs), it cannot synthesize environments ex nihilo.
2. **Static Single-Turn QA Scope**: Currently restricted to single-turn input–output perception and reasoning items, not yet covering multi-step stateful container sandboxes as in [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) or [EnvAudit](./envaudit.md).
3. **Single-Family Feedback Overfitting Risk & Proxy-Text Audio Blind Spot**: Refinement piloted only `Qwen3.8-27B` / `Qwen3.8-Omni-Flash`, necessitating external held-out monitors under multi-round iteration; moreover, audio refinement and automated review inspect transcripts and synthesis parameters rather than rendered waveforms (whereas test models hear raw audio), unable to catch acoustic masking distortion—prompting the authors to recommend retaining lightweight human final checks.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Invest First in a "Dataset Card Asset Catalog + Parameterized Deterministic Operator Suite" to Recast Legacy Data Before Collecting from Scratch
- **Paper Anchor**: BenchHarness proves you do not always need 5–6 min/item fresh annotation; pairing standardized local Dataset Cards with non-LLM deterministic operators (overlapping speech, sung-lyric background music, 1–5 visual degradation, cross-modal misdirection) recasts 80%–100%-saturated legacy datasets in **0.2–0.3 min/item**, dropping accuracy by 5.8–72.7 pp while widening model separation and preserving monotonic scaling.
- **Concrete Implementation**: Abstract existing saturated public benchmarks and internal historical corpora into a unified **Dataset Card registry** (capturing modalities, schema fields, sample counts, trusted annotation fields, and raw file paths), and maintain an **LLM-decoupled library of deterministic perturbation/composition operators** (audio mixing, visual degradation, table/document noise, cross-file contradiction injection, code-repo variants). Whenever a new evaluation need arrives, evaluate "legacy asset + deterministic transform + targeted authoritative retrieval" first.
- **Boundaries & Pitfalls**: Recasting hinges on legacy label integrity—strictly enforce BenchHarness's Grounding rule: **treat only raw assets, ground-truth annotations, and correct QA as facts; never trust legacy distractors as factual statements**. For genuinely net-new interaction surfaces (novel GUIs, new lab simulators), fresh environment construction remains unavoidable.

### 2. Enforce Three Hard Planner Gates: Orthogonal Subtask Splitting, Real-Sample `Assess` Auditing & Upstream Fallback
- **Paper Anchor**: Component ablations deliver stark quantitative warnings: dropping `Design` decomposition slashes tri-modal alignment (Scene Misdirection) to **68.8** and yield by 35.7 pp; replacing `Grounding`'s real-sample `Assess` + blueprinting with raw BM25+TF-IDF crashes Artwork Reasoning yield from **72.0% to 26.5%**.
- **Concrete Implementation**: Never wire a planner to retrieve Top-K datasets straight from a one-sentence prompt and start generating. Structure it as a three-step state machine with mandatory fallback: (1) compile compound goals into 1–3 orthogonal subtasks with leak-proof `sample_schema`; (2) **inspect 3–5 real raw samples per retrieved Dataset Card (`Assess`)** before drafting a blueprint; and (3) **bounce back upstream automatically** whenever a subtask lacks a verified blueprint or quota capacity, rather than forcing unsuitable sources.
- **Boundaries & Pitfalls**: Real-sample auditing and fallback retries add planning-stage token overhead; emulate BenchHarness by setting hard budgets (e.g., max 5 planned/ready blueprints per subtask and oscillation-guarded quota iterations) so planning remains a tiny fraction of total cost.

### 3. Replace Single-Agent Freehand Generation with a Four-Stage Controlled Executor State Machine & Code-Level Invariant Contracts
- **Paper Anchor**: The single most striking ablation is `w/o Executor`—keeping the *exact* same sources, blueprints, deterministic tools, and final review gate, replacing four-stage execution with a single freehand agent slashes yield from **76.7% to 18.8%** (>81% wasted compute). Conversely, wrapping even open-weight 397B or lightweight proprietary backbones in the structured harness lifts every quality metric above **85.4**.
- **Concrete Implementation**: Abandon monolithic "one big system prompt" item generators. Partition per-sample synthesis into four isolated stages: **multi-direction Proposal (targeted primary-source retrieval with saved URLs) → search-locked Design (explicit distractor-exclusivity logic) → contract-enforced Generation (bottom-up gold re-derivation + `Replan` fallback) → Initial Review / single Repair / independent Final Review + auto-replenishment**. Codify deterministic invariants in Python (`generation_contracts` SHA-256 & path checks, content-immutable `argument_repair`, per-stage disk caches for resumability, seeded option shuffling).
- **Boundaries & Pitfalls**: Longer serial state machines add engineering surface area; always persist JSON checkpoints at every substage during iteration so modifying a downstream prompt (e.g., Repair) never forces re-running upstream search or media rendering.

### 4. Close the Anti-Overfitting Difficulty Loop via "Verify Failure Gold → Contrast Matched Controls → `weakening_rewrite` Self-Check → Regenerate from Raw Pool"
- **Paper Anchor**: v2's Refinement with Feedback simultaneously increased difficulty and boosted final-review yield by **+9.0 pp** (67.7% → 76.7%) using four anti-degradation pillars: (1) never extract difficulty lessons from unverified failure labels; (2) contrast against matched passing controls to confirm true failure mechanisms; (3) stress-test every candidate rule with a **`weakening_rewrite` easiest-variant attack**, returning `insufficient_evidence` if support collapses; and (4) **regenerate cleanly from the raw untouched source pool** instead of patching old failed items.
- **Boundaries & Pitfalls**: Relying on a single pilot model family (e.g., Qwen3.8) across multiple refinement rounds risks overfitting to that family's quirks; in production, pilot with **at least 2 heterogeneous model families** and monitor an **external held-out model** across rounds to verify cross-family monotonic scaling and discrimination gains.

### 5. Extend Brain–Cerebellum Orchestration Beyond Static QA to Executable Sandboxes & Native-Media Verification
- **Paper Anchor**: While BenchHarness currently targets static QA/multiple choice and audits audio via proxy transcripts, its Planner–Executor–Cache separation is highly modular.
- **Concrete Implementation**: To scale automated synthesis to tool-use, repo-level coding, or long-horizon office workflows, retain BenchHarness's **Planner (decomposition + asset-card auditing + quota solver) + Controlled Executor + Deterministic Operator Suite** skeleton, swapping text/media transforms for executable environment and test-fixture synthesizers (cf. [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md)), and appending **native rendered-artifact inspection** (e.g., passing actual mixed WAV files to Omni judges for intelligibility checks rather than trusting synthesis parameter JSON).
- **Boundaries & Pitfalls**: Moving from static QA to executable sandboxes outstrips single-pass text repair; integrate container isolation, gold-solution execution checks, and adversarial negative tests (cf. [EnvAudit](./envaudit.md) and [Benchmarks' Last Exam](./benchmarks-last-exam.md)) as mandatory Executor admission gates.

---

## References & Provenance

- **Source Collection Sheet**: [19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md) (Entry #7)
- **Paper (v1: 2026-06-04 *Benchmark Agent*; v2: 2026-11-25 *BenchHarness*)**: https://arxiv.org/abs/2606.06462
- **Official Code Repository**: https://github.com/Shiyun-x/Benchmark-Agent
- **Project Page & Interactive Samples**: https://benchmarkagent.github.io/
- **Related Cross-Reference Notes**: [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.md) · [EnvAudit](./envaudit.md) · [Benchmarks' Last Exam](./benchmarks-last-exam.md)
- **Verification Scope**: Full close reading of `arXiv:2606.06462v2` HTML (Sections 1–5, Tables 1–5, Appendices A–F including all 16 benchmark requirement/subtask specs, complete Planner/Executor/Guidance prompt templates, and 16 failure case studies) plus key sections of `arXiv:2606.06462v1` (Score-and-Filter, Table 5 timing study, Appendix A.2 orthogonal metrics), cross-verified against the `Shiyun-x/Benchmark-Agent` README and core source modules (`generation_contracts.py`, `argument_repair.py`, `rule_ledger.py`, `verification.py`).
