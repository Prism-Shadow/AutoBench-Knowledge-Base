# Open data-generation pipelines & datasets — REASONING & KNOWLEDGE / SCIENCE & MATHEMATICS (state as of Dec 2026)

Scope: reasoning.expert, reasoning.knowledge, reasoning.logic, reasoning.factuality, science.math, science.agentic, science.life.

Method note (read first):
- About 25 web searches ran before the shared WebSearch budget (200 calls per turn, shared by all agents) ran out partway through the logic subdomain. After that, coverage of logic, factuality, and science relied on direct fetches of known primary pages (arXiv abstract/HTML, Hugging Face cards, GitHub READMEs, official blogs). Snowballing through related-work sections was therefore shallower than requested. Only a few newest papers were mined: the Nemotron IMO-gold recipe, ATLAS RLVR lineage, ARC-TGI, ReSyn, and RLVE.
- Tag conventions: **[V]** = number/claim confirmed on a primary page this session. **[PK-unverified]** = from prior knowledge, primary page not re-fetched this session; treat the number as unverified. **[3rd-party]** = only from an aggregator/tracker.
- Entry IDs (M = math, E = expert/knowledge, L = logic, F = factuality, S = science agentic/life) are reused across sections. Format per entry: org · date · link | type | pipeline (source → generation → verification → difficulty control) | scale | openness | quality evidence | leaf mirrored | caveats.

---

## Q1. Math (science.math): strongest open problem-sourcing, verification, proof and formalization pipelines, and how difficulty is controlled

### Takeaway
For competition-level math (AIME/HMMT/GSM8K/MATH), the open stack is mature. Pipelines mine AoPS or StackExchange, generate solutions with an open reasoning model, then filter by pass rate (OpenMathReasoning, Nemotron-Math, DeepMath-103K, Big-Math). It is also heavily recycled: one 2026 lineage study traces more than 99.7% of 1.45M RLVR instances to just 20 upstream sources. The frontier has moved to (a) proof data with LLM verifiers and meta-verifiers (NVIDIA Nemotron-Math-Proofs-v3, which reached IMO-2026 gold with open data), (b) Lean formal data (NuminaMath-LEAN, Goedel-Prover-V2, Lean-GAP), and (c) time-refreshed research-level pipelines from arXiv (RealMath, MathArena ArXivMath). FrontierMath and Riemann-Bench remain closed. MathArena reported in May 2026 that final-answer competition problems no longer separate frontier models.

### Cited Findings

**M1. OpenMathReasoning (OMR)**
- Org, date, link: NVIDIA · Apr 2025 · [HF card](https://huggingface.co/datasets/nvidia/OpenMathReasoning)
- Type: SFT data plus pipeline.
- Pipeline [V]: AoPS forum posts → problems refined/extracted with Qwen2.5-32B-Instruct → classified as `has_answer_extracted` / `no_answer_extracted` / `converted_proof` → answers extracted, or majority-voted across generated solutions → yes/no and multiple-choice items removed → benchmark decontamination → items dropped where LLMs could not produce valid solutions → solutions generated with DeepSeek-R1 and QwQ-32B ([HF](https://huggingface.co/datasets/nvidia/OpenMathReasoning)).
- Scale [V]: 306K unique problems; 3.2M CoT, 1.7M TIR and 566K GenSelect samples; 193K extra problems without solutions; viewer shows 5.68M rows.
- Openness [V]: CC-BY-4.0.
- Quality [V]: Foundation of the winning AIMO-2 Kaggle entry. OpenMath-Nemotron-32B (CoT) scores 76.5 on AIME24 and 62.5 on AIME25; with Self-GenSelect, 93.3 / 80.0.
- Mirrors: AIME, HMMT, MATH.
- **README caveats [V]:** The original "540K unique problems" figure counted questions at the start of the pipeline, not the 306K actually released. "A pipeline bug caused us to lose 137K proof-based questions." Adding them back made SFT performance regress, and the team is still testing fixes ([HF](https://huggingface.co/datasets/nvidia/OpenMathReasoning)).

**M2. Nemotron-Math (v2)**
- Org, date, link: NVIDIA · Dec 2025 (ICML 2026) · [arXiv 2512.15489](https://arxiv.org/html/2512.15489v1) · [HF card](https://huggingface.co/datasets/nvidia/Nemotron-Math-v2/blob/main/README.md)
- Type: SFT data (multi-mode distillation).
- Pipeline [V]: 85K curated AoPS problems plus 262K StackExchange-Math problems (Math StackExchange and MathOverflow) → gpt-oss-120b traces in high, medium and low reasoning modes, each with and without Python TIR → problems with pass rate ≥0.8 dropped as trivial.
- Scale [V]: 7.5M traces in the paper; the HF card reports about 7.0M after filtering (high 2,865,375 / medium 2,502,305 / low 1,718,159). The two counts conflict; the card likely reflects a later filtered release.
- Quality [V]: High mode without TIR adds 13.1% to AIME25 pass@1 for Qwen3-30B-A3B over baseline.
- Mirrors: AIME, HMMT. The StackExchange/MathOverflow portion also gives some coverage beyond competitions.
- Note: A later `nvidia/Nemotron-SFT-Math-v3` card also exists ([HF](https://huggingface.co/datasets/nvidia/Nemotron-SFT-Math-v3/blob/main/README.md)); its contents were not read.

**M3. Nemotron-Math-Proofs-v3-SFT / -RL and Nemotron-IMO-Bench**
- Org, date, link: NVIDIA (Moshkov, Gitman et al.) · Sep 2026 · [arXiv 2609.10712](https://arxiv.org/html/2609.10712)
- Type: Proof SFT data, RL problem set, and an eval set.
- SFT pipeline [V]: 15,879 hard AoPS proof problems, chosen by prior pass rates, taken from Nemotron-Math-Proofs-v1 → DeepSeek-V4-Pro (Max) writes several proofs per problem (up to 400K tokens) → unsolved problems get up to 3 refinement rounds conditioned on verifier feedback → LLM verifier scores 0 / 0.5 / 1 → meta-verifier traces judge whether the verifier was reliable → malformed or truncated outputs filtered; score-0 traces subsampled.
- SFT scale [V]: 414,890 examples over 15,818 problems: 58,543 proof generation, 67,971 refinement, 236,360 verification, 52,016 meta-verification.
- RL set [V]: 9,597 problems, kept only if Nemotron-3-Ultra solved 1–3 of 4 attempts (judged by DeepSeek-V3.2-Speciale). Reward follows DeepSeekMath-V2 with the self-analysis term removed.
- Nemotron-IMO-Bench [V]: 200 new, never-published olympiad problems written with Titu Andreescu. Difficulty was calibrated with a preliminary model run; the dev set has 3 easy / 7 medium / 10 hard / 10 unsolved problems. The paper describes no formal validation beyond this.
- Openness [V]: All three under CC BY 4.0.
- Quality [V]: 30/42 at IMO 2026 (gold cutoff 29). The verifier audit shows 1.1% false-accept but 81.3% false-reject on 300 proofs.
- Mirrors: IMO-Bench (ProofBench), proof-based HMMT/USAMO, MathArena proof evals.
- Caveat: Grading is LLM-only, with no human grading of the training data.

**M4. DeepMath-103K**
- Org, date, link: Tencent and collaborators · Apr 2025 (ICLR 2026) · [arXiv](https://arxiv.org/html/2504.11456v2) · [OpenReview](https://openreview.net/pdf/d9f7507b92be053067e42caf97b8b9d7c39d347e.pdf)
- Type: RL data.
- Pipeline [V]: About 2.87M raw questions → difficulty annotated → kept level ≥5 and answer-verifiable → semantic decontamination against benchmarks, after finding heavy overlap → 3 DeepSeek-R1 solutions per item.
- Scale [V]: About 95K problems at levels 5–9, plus 8K at levels 3–5 from SimpleRL. The v1 preprint said levels 3–10, so the range changed between versions.
- Openness: MIT according to [HF mirror cards](https://huggingface.co/datasets/noahorfx/DeepMath-103K/blob/main/README.md); the canonical card was not fetched.
- Quality [V]: Larger share of problems at level ≥5 than other RLVR math sets, per the authors.
- Mirrors: AIME, HMMT.
- Caveat [V]: In May 2025, 48 items were found with hints that leaked the answer and were fixed.

**M5. Big-Math and Big-Math-Reformulated**
- Org, date, link: SynthLabs, Stanford et al. · Feb 2025 · [arXiv 2502.17387](https://arxiv.org/abs/2502.17387) · [HF](https://huggingface.co/datasets/SynthLabsAI/Big-Math-RL-Verified)
- Type: RL data.
- Pipeline [V]: Existing open math sets are filtered with manually checked steps for three criteria: uniquely verifiable, open-ended, closed-form answer. Multiple-choice items are rewritten as open-ended ones.
- Scale [V]: More than 250K questions, plus 47K reformulated.
- Openness [V]: CC BY 4.0.
- Mirrors: MATH, AIME.
- Caveat: RL gains and the difficulty-labeling method were not confirmed on the abstract page.

**M6. DAPO-Math-17K and DAPO++ (ATLAS lineage study)**
- Link: [arXiv 2605.26971](https://arxiv.org/abs/2605.26971), May 2026.
- Finding [V]: ATLAS attributes more than 99.7% of 1.45M RLVR instances to 20 "atomic" sources. Most RLVR datasets are variants of a few shared upstream sources, and many carry contamination risk.
- DAPO++ [V]: A decontaminated set with concentrated learning signal. The paper also proposes a quality score Q that predicts how well a dataset will train under RLVR on Qwen3. Pairwise overlap numbers were not on the abstract page.
- Related [PK-unverified]: DeepScaleR-Preview has about 40K problems from AIME 1984–2023, AMC, Omni-MATH and STILL. It is cited as roughly 40K in search summaries; the dataset card was not fetched.

**M7. NuminaMath-1.5 → NuminaMath-LEAN**
- Org, date, link: Project Numina and Kimi · Apr 2025 · [HF](https://huggingface.co/datasets/AI-MO/NuminaMath-LEAN)
- Type: Formal (Lean 4) statements and proofs.
- Pipeline [V]: Challenging subset of NuminaMath-1.5 → `cn_k12`, non-competition, geometry and combinatorics problems removed because they are hard to formalize → `olympiads-ref` added (IMO, ISL, USAMO) → statements written either by human annotators or by an autoformalizer, with an `author` field recording which → human ground-truth proofs (complete / with sorry / statement only) plus Kimina-Prover RL proofs, included only where the prover succeeded.
- Scale [V]: 104,155 rows. Compiled against mathlib v4.15.0.
- Openness [V]: Apache-2.0.
- Caveats [V]: Some reference answers may be wrong and some formal statements inaccurate.
- Mirrors: Formal versions of AIME/olympiad problems; source data for MiniF2F/PutnamBench-style evaluation.

**M8. Goedel-Prover-V2**
- Org, date, link: Princeton and collaborators · Aug 2025 (ICLR 2026) · [arXiv 2508.03613](https://arxiv.org/pdf/2508.03613)
- Type: Formal-proof data-synthesis pipeline.
- Pipeline [V]: S1 = large-scale DeepSeek-Prover-V2 inference → S2 = self-correction data guided by the Lean compiler → S3 = scaffolded synthesis of tasks with increasing difficulty → continued SFT, with checkpoint averaging.
- Quality [V]: 8B reaches 84.6% on miniF2F pass@32. 32B reaches 88.0% (standard mode) and 90.4% (self-correction mode); one later review cites 88.1%.
- Openness: Models and code released. Whether the full S1–S3 training sets are public was not confirmed; HF shows only the MathOlympiadBench dataset ([HF](https://huggingface.co/Goedel-LM/Goedel-Prover-V2-8B)).
- Related [PK-unverified]: Goedel-Pset (about 1.64M autoformalized statements, Goedel-Prover v1, arXiv 2502.07640); DeepSeek-Prover-V2 subgoal decomposition (arXiv 2504.21801); Lean Workbook (arXiv 2406.03847).

**M9. Lean-GAP**
- Date, link: May 2026 · [arXiv 2606.02588](https://arxiv.org/abs/2606.02588)
- Type: Formal eval and data.
- Pipeline [V]: PDF → LaTeX → autoformalize into Lean 4 → verify that the informal and formal statements match, under heavy human oversight, which the authors call the hardest step. Checked against Lean v4.29.1 and a pinned Mathlib revision.
- Scale [V]: 430 graduate algebra problems from Dummit & Foote.
- Openness [V]: CC BY 4.0, on Kaggle.
- Mirrors: Graduate-level and research-adjacent formal math, a proxy for the Lean track of RiemannBench/FrontierMath.
- Older related [V]: FormL4 is a Mathlib4 autoformalization dataset built by informalizing Mathlib with Gemini-1.5-Pro ([GitHub](https://github.com/rookie-joe/PDA)). Herald is a natural-language-annotated Lean 4 dataset ([arXiv 2410.10878](https://arxiv.org/pdf/2410.10878)).

**M10. PromptCoT 1.0 / 2.0**
- Org, date, link: inclusionAI and collaborators · Mar / Sep 2025 · [arXiv 2509.19894](https://arxiv.org/abs/2509.19894) · [arXiv 2503.02324](https://arxiv.org/abs/2503.02324)
- Type: Synthetic problem-generation pipeline.
- Pipeline [V]: Concepts → rationale → problem. Version 1.0 fine-tunes a problem generator on rationales derived from olympiad problems. Version 2.0 replaces the hand-crafted heuristics with an expectation-maximization loop that iteratively refines rationales to guide prompt synthesis.
- Quality [V]: With self-play, Qwen3-30B-A3B-Thinking-2507 gains +4.4 on AIME24, +4.8 on AIME25 and +5.3 on HMMT25. The authors claim the generated problems are harder and distributionally distinct from human-written ones.
- Openness: Code at GitHub inclusionAI/PromptCoT. The size and license of the released prompt set were not verified.
- Mirrors: AIME, HMMT.

**M11. VHG (Verifier-backed Hard problem Generation)**
- Org, date, link: Lai, Feng, Teh, Miao · May 2026 · [arXiv 2605.06660](https://arxiv.org/abs/2605.06660)
- Type: Self-play generation pipeline.
- Pipeline [V]: Three parties: a setter writes problems, a solver attempts them, and an independent verifier checks them (hard symbolic or soft LLM-based). The setter is rewarded for validity (from the verifier) and difficulty (from the solver's performance).
- Openness: Code from Miaow-Lab.
- Quality: The abstract claims gains on indefinite integrals and general math reasoning, with no numbers on the abstract page.
- Mirrors: Difficulty-controlled synthetic AIME/MATH variants.

**M12. RealMath**
- Org, date, link: ETH Zurich SPY Lab · May 2025 (NeurIPS 2025) · [arXiv](https://arxiv.org/html/2505.12575v2) · [GitHub](https://github.com/ethz-spylab/realmath)
- Type: Continuous eval pipeline.
- Pipeline [V]: arXiv papers → LaTeX source extracted → theorems turned into verifiable QA, plus Math StackExchange questions.
- Scale [V]: 633 samples from about 9,000 papers over 9 months. The repo lists 633 math.arXiv, 111 cs.arXiv and 542 Math StackExchange items. The pipeline produces more than 70 new samples per month.
- Openness [V]: Code and data public.
- Quality [V]: Leading models score 43–49% on math.arXiv and up to 70% on Math StackExchange.
- Mirrors: **RiemannBench / FrontierMath-style research math.** This is the closest open, regenerable pipeline for those leaves.

**M13. MathArena ArXivMath, and the MathArena pipeline generally**
- Org, date, link: ETH SRI Lab and INSAIT · Feb 2026 · [ArXivMath page](https://matharena.ai/arxivmath)
- Type: Monthly refreshed eval pipeline.
- Pipeline [V]: About 4,000 new math papers per month → GPT-5.2 drafts candidate questions from abstracts, and about 90% of papers are rejected at this stage → automated checks (self-contained? missing conditions added from full-text OCR; answer not guessable from prior work; authors are mathematicians) → manual review.
- Verification [V]: SymPy/LaTeX parser, with a Gemini-3-Flash judge as fallback. Answers the judge accepts are checked manually. About 1% of responses were parser false negatives.
- Scale [V]: 40 problems in the first release (17 from Dec 2025, 23 from Jan 2026).
- Openness [V]: Questions, outputs and code public; [HF MathArena/arxivmath](https://matharena.ai/arxivmath).
- Quality [V]: GPT-5.2 (high) about 60%; Gemini-3-Pro about 56.5%.
- Caveat [V]: A reviewer judged about 30% of about 20 reviewed questions answerable from cited prior work.
- Related evals [V]: The May 2026 post lists ArXivLean (formal proofs in Lean 4), BrokenArXiv (does the model still claim a proof when the statement is false?) and USAMO-2026 proof-grading as successors to final-answer evals ([MathArena](https://matharena.ai/no_final_answer)).
- Mirrors: RiemannBench, FrontierMath, MathArena Apex.

**M14. MathArena Apex construction (a reusable adversarial-selection recipe)**
- Source: [Apex page](https://matharena.ai/apex/)
- Recipe [V]: About 100 competitions from 2025, via AoPS and primary sources → proof problems converted to final-answer form where that does not make them much easier → each candidate run 4 times on each of Grok 4, GPT-5 (High), Gemini 2.5 Pro and GLM 4.5 → discarded if any attempt is correct → 12 survivors (6 from final-answer contests, 6 adapted from IMO, TSTs and others) → re-run 16 times on 9 models.
- Openness [V]: The three SMT problems are withheld pending organizer permission.
- Saturation [V, May 2026]: Rebuilding Apex v2 from 176 new final-answer problems failed. Gemini 3.1 Pro solved all 176 at least once and 162 in all 4 attempts. GPT-5.5 solved the last unsolved Apex problem (IMO P6), and the Apex Shortlist is at 90%+ ([MathArena](https://matharena.ai/no_final_answer)).

**M15. IMO-Bench (AnswerBench / ProofBench / GradingBench)**
- Org, date, link: Google DeepMind · Nov 2025 (EMNLP 2025) · [arXiv 2511.01846](https://arxiv.org/abs/2511.01846) · [site](https://imobench.github.io)
- Type: Eval set, plus grader-training data.
- Construction [V]: 400 AnswerBench problems taken from past olympiads and altered by experts to resist memorization, 100 each in algebra, combinatorics, geometry and number theory. ProofBench has 60 problems in basic and advanced tiers, with grading guidelines for automatic grading. GradingBench has 1,000 human-graded solutions to advanced ProofBench problems. All problems were vetted by a panel of IMO medalists and mathematicians.
- Openness: Code and data at github.com/google-deepmind/superhuman/imobench.
- Quality [V]: The IMO-gold model scores 80.0% on AnswerBench and 65.7% on advanced ProofBench.
- Unverified [3rd-party]: "18 novel advanced problems by IMO medalists."
- Mirrors: IMO-Bench itself. GradingBench is directly reusable for training or validating proof graders.

**M16. Open Proof Corpus (OPC)**
- Org, date, link: ETH, INSAIT et al. · Jun 2025 (v3 Nov 2026) · [arXiv 2506.21621](https://arxiv.org/abs/2506.21621)
- Type: Proof data with human judgments.
- Scale [V]: More than 5,000 human-evaluated LLM proofs on USAMO/IMO-type problems.
- Openness [V]: CC BY 4.0.
- Quality [V]: An 8B judge fine-tuned on OPC matches Gemini-2.5-Pro at judging proof correctness.
- Mirrors: Training proof graders for IMO-Bench, HMMT and USAMO proof tracks.

**M17. GSM-Infinite**
- Org, date, link: CMU, Meta et al. · Feb 2025 · [arXiv 2502.05252](https://arxiv.org/abs/2502.05252)
- Type: Procedural generator.
- Pipeline [V]: GSM8K-style problems are modeled as computational graphs. Difficulty and context length are set by the graph, and irrelevant nodes and edges are injected as noise.
- Finding [V]: Accuracy falls off sigmoidally as complexity rises; exponentially more inference compute yields only linear gains.
- Mirrors: **GSM8K, with a continuous difficulty knob.**
- Related [PK-unverified]: GSM-Symbolic (templated GSM8K, arXiv 2410.05229), Functional MATH (arXiv 2402.19450), VarBench, DARG — already known to the user and not re-checked.

**M18. Llama-Nemotron Post-Training Dataset (math part)**
- Org, date, link: NVIDIA · v1.1 released 4/8/2025 · [HF](https://huggingface.co/datasets/nvidia/Llama-Nemotron-Post-Training-Dataset)
- Scale [V]: 22,066,397 math samples in the category table, versus about 2.7M rows shown in the viewer; the discrepancy is unexplained. v1.1 adds about 2.2M math samples.
- Generators [V]: Responses mostly from Qwen-2.5-Math-7B-Instruct (19.84M) and DeepSeek-R1 (3.93M).
- Filtering [V]: Inconsistent, easily guessed and malformed prompts removed. The page does not describe answer verification.
- Openness [V]: Mostly CC-BY-4.0; Llama community-license terms may also apply.
- Caveat: Most math responses come from a small non-reasoning model. OMR (M1) and Nemotron-Math (M2) supersede it as sources of math reasoning data.

**M19. SU-01 RL pool**
- Link: [arXiv 2605.13301](https://arxiv.org/html/2605.13301), May 2026.
- Finding [V]: The RL pool is split into 8,967 verifiable prompts and 16,287 non-verifiable proof prompts, the latter scored by a generative reward. An example of the 2026 shift toward mixed answer-and-proof RL.

**Difficulty-control mechanisms seen across these pipelines [V, from the entries above]:**
- Drop problems a strong model solves too easily: Nemotron-Math drops pass rate ≥0.8.
- Keep a band of partial success: Nemotron-Proofs-RL keeps problems solved 1–3 of 4 times; WebInstruct-verified (E7) drops items solved 8/8 or 0/8.
- Model-graded levels: DeepMath keeps level ≥5.
- Adversarial "any model solves it → discard": Apex, HLE.
- Expert tiering: FrontierMath rates Background, Creativity and Execution; Nemotron-IMO-Bench uses easy / medium / hard / unsolved.
- Self-play reward for difficulty: VHG, PromptCoT 2.0.
- Generator knobs: GSM-Infinite graph complexity.

### Inferences
- For the AIME, HMMT and GSM8K/MATH leaves, data is not the bottleneck: OMR, Nemotron-Math, DeepMath and Big-Math are plenty. The bottleneck is freshness and contamination, given ATLAS's finding that a few upstream sources dominate. To regenerate "fresh" leaf-like tasks, the most defensible recipes are (a) time-based sourcing (post-cutoff contests, monthly arXiv à la ArXivMath/RealMath), (b) an Apex-style adversarial pass@k filter against current models, and (c) generator-based variation (GSM-Infinite, GSM-Symbolic) for the easier leaves.
- For the IMO-Bench and MathArena-proof leaves, the strongest open pipeline is now NVIDIA's verifier/meta-verifier proof-data recipe (M3). Paired with OPC and IMO-GradingBench for grader calibration, it is a complete open loop: problems → proofs → LLM grading → RL. Its main weakness is a high verifier false-reject rate (81.3%).
- For the RiemannBench and FrontierMath leaves, the only open, regenerable analogues are RealMath and ArXivMath (arXiv → verifiable QA). Both admit that some items are answerable from prior work, and neither reaches the "weeks of expert effort" difficulty of FrontierMath Tier 4 or Riemann-Bench (closed; see Q6).

### Gaps
- Could not confirm: the size and license of PromptCoT 2.0's released data; whether the Goedel-Prover-V2 S1–S3 training data is public; full RL-gain numbers for Big-Math; per-dataset overlap numbers in ATLAS (only the abstract was read).
- ArXivLean and BrokenArXiv construction details were not found (only named in the May 2026 MathArena post).
- AlphaProof, Seed-Prover and Kimina-Prover data releases were not checked this session (search budget exhausted).

---

## Q2. Expert reasoning and knowledge (reasoning.expert, reasoning.knowledge): how hard expert questions are sourced and validated, and whether open pipelines exist for HLE/GPQA-style data

### Takeaway
Hard expert evaluation sets are still built by paid expert crowdsourcing with an LLM-adversarial pre-filter and multi-round human review (HLE, GPQA, SuperGPQA, CritPt). Their label noise is large: one audit found only 25.6% of HLE items verifiable as correct without modification. Open training-side pipelines that mirror these leaves are LLM-driven and verified by answer consistency, not by experts. Examples: NVIDIA task-seeded SDG (GPQA +11.1 points), NVIDIA RQA on Essential-Web, WebInstruct-verified, TextbookReasoning/MegaScience and NaturalReasoning. They reliably raise GPQA and MMLU-Pro but do not produce HLE-hard, expert-validated items.

### Cited Findings

**E1. HLE construction pipeline**
- Org, date, link: CAIS and Scale AI · Jan 2025 · [arXiv HTML](https://arxiv.org/html/2501.14249)
- Pipeline [V]: Experts submit questions → each is checked against several frontier LLMs and advances only if they fail; multiple-choice items also advance if models do worse than random on average → more than 70,000 attempts logged, about 13,000 questions forwarded to human review → Round 1: 1–3 reviews per question by graduate-degree reviewers against rubrics → Round 2: organizers and expert reviewers approve → public review period.
- Incentive [V]: $500K prize pool: $5,000 for each of the top 50 questions, $500 for each of the next 500.
- Scale [V]: 2,500 public questions plus a private held-out set. Formats are multiple choice and exact-match short answer; 1,178 authors are listed.
- Mirrors: HLE.

**E1a. HLE error audits (important caveat for any HLE mirror)**
- FutureHouse (Jul 2025) estimated about 30% of chemistry/biology answers are likely wrong ([FutureHouse](https://www.futurehouse.org/research/hle-exam)). The HLE team's follow-up found about 18% of a Bio/Chem subset problematic (as reported in the search summary of the same sources).
- HLE-Verified (Feb 2026) audited all 2,500 items: 641 verified as correct without changes (25.6%), 1,170 corrected (46.8%) and 689 uncertain (27.6%). Accuracy on the verified version rises 7–10 points across 7 models ([arXiv 2602.13964](https://arxiv.org/html/2602.13964); [HF](https://huggingface.co/datasets/skylenage/HLE-Verified/blob/main/README.md)).
- Epoch AI (Aug 2026) rates the original HLE "Flawed" ([Epoch review](https://epoch.ai/benchmarks/hle/review)).
- A non-peer-reviewed Zenodo report claims an error rate of at least 47%; treat with caution ([Zenodo](https://zenodo.org/records/18377266)).

**E2. GPQA (Diamond)**
- Org, date, link: NYU / Cohere / Anthropic · Nov 2023 · [arXiv 2311.12022](https://arxiv.org/html/2311.12022v1)
- Pipeline [PK-unverified]: Expert writer → expert validator → feedback and revision → second expert validator → three skilled non-expert validators who get unrestricted web access and spend 30+ minutes. Diamond (198 questions) keeps items where both experts agree and most non-experts fail.
- Status: The standard reference pipeline for "Google-proof" questions; numbers not re-fetched.

**E3. SuperGPQA**
- Org, date, link: M-A-P and ByteDance · Feb 2025 · [arXiv 2502.14739](https://arxiv.org/abs/2502.14739)
- Pipeline [V]: 285 graduate disciplines, more than 80 expert annotators, and "Human-LLM collaborative filtering" that refines questions using LLM responses and expert feedback.
- Scale [PK-unverified]: 26,529 questions, 10 options each.
- Quality [V]: DeepSeek-R1 scored best at 61.82%.
- License: The arXiv badge says CC0, but it may refer to the paper rather than the data.
- Mirrors: SuperGPQA, MMLU-Pro, GPQA.

**E4. CritPt**
- Org, date, link: Argonne, UIUC and others · Sep 2025 (v4 May 2026) · [arXiv 2509.26574](https://arxiv.org/abs/2509.26574) · [Epoch](https://epoch.ai/benchmarks/critpt) · [GitHub](https://github.com/CritPt-Benchmark/CritPt)
- Pipeline [V]: More than 50 active physicists from 30+ institutions write unpublished problems modeled on entry-level research projects → each full challenge is broken into checkpoints → answers in guess-resistant, machine-verifiable forms (numerical arrays, symbolic expressions, Python functions) → automated grading pipeline customized for physics.
- Scale [V]: 71 challenges / 190 checkpoints in v1; 75 / 200 per an [APS 2026 abstract](https://meetings-archive.aps.org/smt/2026/mar-f42/7/).
- Openness [V]: The repo has 70 test problems. Grading runs on a remote server with Artificial Analysis, so answer keys appear to be hidden. Submissions are limited to 10 per 24 hours, and no license is stated.
- Quality [V]: Best base model 5.7% (original) / GPT-5 (high) 4.0% (APS).
- Pipeline openness is low: the questions are open, but there are no keys and no generator.

**E5. NVIDIA task-seeded SDG**
- Org, date, link: NVIDIA · Jun 4, 2026 · [HF blog](https://huggingface.co/blog/nvidia/task-seeded-sdg)
- Type: Pretraining/midtraining SDG pipeline.
- Pipeline [V]: Public training splits from about 70 lm-eval-harness tasks (about 700 subtasks): about 3M knowledge seeds from 39 tasks and about 1.5M reasoning seeds from 34 tasks → normalized to one schema → new questions that keep the capability but change the content → solved with added reasoning and context → schema checks, deduplication, task-specific answer checks, majority-vote checks. Held-out test data excluded.
- Quality [V]: A 100B-token continuation on Nemotron-3 Nano moves GPQA from 30.8 to 41.9 (+11.1) and MMLU-Pro from 64.8 to 66.6. In the context ablation, GPQA-Diamond goes from 34.85 to 45.96.
- Openness [V]: Not publicly released; a license-compatible subset was used in Nemotron Ultra and Super pretraining.
- Caveat: Seeding from benchmark training splits makes the data intentionally "benchmark-shaped."

**E6. NVIDIA RQA (NeMo Data Designer recipe)**
- Source: [NVIDIA docs](https://docs.nvidia.com/nemo/datadesigner/dev-notes/rqa-dataset)
- Pipeline [V]: STEM subset of Essential-Web, filtered to undergraduate–graduate level, advanced reasoning depth, high technical correctness and advanced Bloom levels (about 14M documents) → chunks under 4,096 characters balanced round-robin across 8 domains and FDC codes → Qwen3-235B-A22B writes a graduate-level question inspired by each passage without referencing it → a separate call answers with only the question visible.
- Openness [V]: Released as `nvidia/Nemotron-Pretraining-Specialized-v1` (config `Nemotron-Pretraining-RQA`), with the full recipe reproducible in Data Designer. No answer verification or difficulty filter is described, and the license is not stated.
- Quality [V]: Improvements on MMLU-Pro, MATH-500, GSM8K and others for an 8B model; no numbers given.

**E7. WebInstruct-verified / General-Reasoner**
- Org, date, link: TIGER-Lab · May 2025 · [HF](https://huggingface.co/datasets/TIGER-Lab/WebInstruct-verified)
- Pipeline [V]: WebInstruct entries traced back to their source pages and re-crawled; pages without human-written answers dropped → Gemini-1.5-Pro keeps questions with verifiable short answers → Gemini-2.0-Flash produces 8 candidate answers → items with 0/8 correct dropped as ambiguous, 8/8 dropped as too easy.
- Scale [V]: About 229K train, about 1K test, plus about 232K legacy rows. 16 categories (physics, chemistry, finance, biology, history and more), 5 difficulty levels (junior high to PhD), 11 answer types.
- Openness [V]: Apache-2.0. A 1.5B general-verifier model is available for scoring.
- Mirrors: MMLU-Pro, SuperGPQA, GPQA (open-answer).

**E8. MegaScience / TextbookReasoning**
- Org, date, link: SJTU GAIR · Jul 2025 · [arXiv 2507.16812](https://arxiv.org/abs/2507.16812)
- Scale [V]: About 650K reasoning QA with reference answers from 12K university textbooks across 7 disciplines. MegaScience is a 1.25M-instance mixture chosen by per-source ablations.
- Openness [V]: Pipeline, evaluation system, data and 7 models released; license not stated on the abstract page.
- Quality [V]: Base Llama3.1, Qwen2.5 and Qwen3 models trained on it beat their official instruct versions on average across 15 benchmarks; no per-benchmark numbers on the abstract page.
- Mirrors: GPQA, MMLU-Pro, SuperGPQA, C-Eval science.

**E9. NaturalReasoning**
- Org, date, link: Meta FAIR · Feb 2025 · [arXiv 2502.13124](https://arxiv.org/abs/2502.13124)
- Scale [V]: 2.8M questions across STEM, economics and social sciences, with reference answers. Released as `facebook/natural_reasoning` under CC BY 4.0.
- Pipeline [PK-unverified]: Questions back-translated from pretraining corpora (DCLM, FineMath).
- Mirrors: MMLU-Pro, GPQA (general reasoning).

**E10. Exam-derived knowledge leaves [PK-unverified; standard reference pipelines, not re-fetched]**
- MMLU-Pro (arXiv 2406.01574): MMLU plus STEM-website, TheoremQA and SciBench questions → options expanded from 4 to 10 with GPT-4-Turbo-generated distractors → two rounds of expert review; 12K questions.
- MMLU-Redux (arXiv 2406.04127): Re-annotation of MMLU that exposed label errors.
- AGIEval (arXiv 2304.06364): Official human exams (Gaokao, SAT, LSAT and others).
- C-Eval (arXiv 2305.08322): Built mainly from mock exams in PDF/Word to reduce contamination; 52 subjects.
- CMMLU (arXiv 2306.09212): 67 subjects.
- Assessment: These are scraping-and-cleaning pipelines, not generators. Regenerating them amounts to E5/E7-style seeded synthesis.

**Leads seen only in search snippets (not verified):**
- Beam Model technical report: a synthetic graduate-course curriculum of 8–12 modules per area, plus an adversarial generate–solve–refine loop for expert tasks ([arXiv 2611.26358](https://arxiv.org/pdf/2611.26358)).
- QVAC Genesis III: MCQ generation with option-level reasoning and failure-analysis routing ([arXiv 2609.19513](https://arxiv.org/html/2609.19513)).

### Inferences
- Open pipelines for HLE/GPQA-style data fall into three tiers:
  - Tier 1, expert-validated: HLE, GPQA, SuperGPQA, CritPt. Only the questions are open; the pipelines are human processes, so they cannot be regenerated.
  - Tier 2, LLM-generated and verified by consistency: E5, E6, E7, E8, E9. Fully regenerable, with demonstrated GPQA/MMLU-Pro gains, but no expert check, and difficulty is set only by pass-rate bands.
  - Tier 3, adversarial filter plus expert review: the HLE recipe. No open, automated implementation was found.
- A practical regeneration recipe for an expert leaf: seed from textbooks/Essential-Web (E6/E8) → generate → keep only items that fail a current frontier model in k of k attempts while two independent strong solvers agree on the answer (E7's consistency trick) → expert spot-checks. Any HLE mirror should validate its answer keys against HLE-Verified's finding that only about 25% of original items survived unmodified.
- The knowledge leaves (MMLU-Pro, C-Eval/CMMLU, AGIEval, MMLU) are saturated or near-saturated exam formats. E5 (task-seeded) is the most direct open-recipe mirror, but NVIDIA has not released the data.

### Gaps
- No open, automated "HLE generator" with expert-level validation was found. AutoSciBench (closed, user-known) remains the closest described system.
- Exact SuperGPQA and MMLU-Pro numbers were not re-verified this session.
- OpenScience / Nemotron-Science synthetic-MCQ datasets and SciInstruct were not checked (search budget).
- The license of the AA-Omniscience and SuperGPQA data (as distinct from the papers) was not confirmed.

---

## Q3. Logic (reasoning.logic): procedural generator suites with difficulty knobs, ARC generators, BBH/BBEH

### Takeaway
Logic has the richest open procedural tooling. reasoning-gym (100+ generators, Apache-2.0, widely adopted including in NVIDIA Nemotron/ProRL), RLVE-Gym (400 environments with difficulty that adapts to the policy), SynLogic (35 tasks) and Enigmata (36 tasks) all ship generator-plus-verifier pairs with difficulty parameters. ReSyn (2026) has LLMs synthesize new environments. For ARC there are now three complementary generator families: ARC-GEN (Google; all 400 ARC-AGI-1 tasks plus 500 ARC-AGI-2 tasks), ARC-TGI (461 human-validated generators with reasoning chains) and NVARC (the synthetic pipeline behind the ARC Prize 2025 winner). BBEH itself is hand-built.

### Cited Findings

**L1. reasoning-gym**
- Org, date, link: open-thought community · May 2025 (NeurIPS 2025 Spotlight) · [GitHub](https://github.com/open-thought/reasoning-gym) · [arXiv 2505.24760](https://arxiv.org/html/2505.24760v1)
- Scale [V]: More than 100 tasks: algebra, arithmetic, computation, cognition, geometry, graph theory, logic, games. Infinite data with "adjustable complexity" through per-task kwargs (e.g. `max_animals`) and weighted composite datasets.
- Openness [V]: Apache-2.0.
- Adoption [V]: Used by NVIDIA ProRL/BroRL, the Nemotron 3 Super tech report, PrimeIntellect SYNTHETIC-2, Nous Atropos, Gensyn RL Swarm, Meta OptimalThinkingBench, MILA curriculum work and Apple's Multilingual Reasoning Gym; about 1.6K stars.
- Caveat [V]: No built-in curriculum scheduler.
- Mirrors: BBH and parts of BBEH.

**L2. RLVE / RLVE-Gym**
- Org, date, link: UW, AI2 et al. · Nov 2025 (v2 Jun 2026) · [arXiv 2511.07317](https://arxiv.org/abs/2511.07317)
- Scale and design [V]: 400 procedurally generated environments with verifiable rewards. Each environment shifts its difficulty distribution to track the policy's current ability.
- Quality [V]: Joint training across all 400 environments raised a strong 1.5B reasoning model by +3.37 points on average over 6 benchmarks. Continuing its original RL gained only +0.49 despite more than 3× the compute.
- Openness [V]: Code released.
- Mirrors: BBH, BBEH, general reasoning.

**L3. SynLogic**
- Org, date, link: MiniMax and HKUST · May 2025 · [arXiv 2505.19641](https://arxiv.org/abs/2505.19641)
- Design [V]: 35 logic tasks, each with rule-based verification and adjustable difficulty and quantity. Pipeline and data open-sourced (GitHub MiniMax-AI/SynLogic).
- Quality [V]: +6 on BBEH over DeepSeek-R1-Distill-Qwen-32B. Mixing it with math and code data improves generalization.
- Mirrors: BBEH, BBH.

**L4. Enigmata**
- Org, date, link: ByteDance Seed · May 2025 · [arXiv 2505.19914](https://arxiv.org/abs/2505.19914)
- Design [V]: 36 tasks in 7 categories, each with an unlimited generator and a rule-based verifier, and controllable difficulty. Ships the Enigmata-Eval benchmark.
- Quality [V]: Qwen2.5-32B-Enigmata reports beating o3-mini-high and o1 on puzzle benchmarks, with 32.8% on ARC-AGI and 0.6% on ARC-AGI-2. Adding its puzzles to Seed1.5-Thinking training improved AIME, BeyondAIME and GPQA.
- Mirrors: BBEH, ARC (weakly).

**L5. ReSyn**
- Authors, date, link: He, Weir, Bostrom, Nie, Cassel, Bayless, Rangwala · Feb 2026 · [arXiv 2602.20117](https://arxiv.org/abs/2602.20117)
- Design [V]: LLMs autonomously synthesize reasoning environments (instance generator plus verifier) covering constraint satisfaction, algorithmic puzzles and spatial reasoning. Each environment produces 16K training and 500 validation instances (search summary).
- Quality [V]: Qwen2.5-7B-Instruct trained with RL improves 27% relative on BBEH. Ablations show both verifier supervision and task diversity matter.
- Openness: Release not confirmed.
- Mirrors: BBEH. **This is the "regenerate new task families" pipeline type.**

**L6. Reasoning Core**
- Links: [arXiv 2509.18083](https://arxiv.org/html/2509.18083v1) (2025); [arXiv 2603.02208](https://arxiv.org/html/2603.02208v1) (2026)
- Design [V]: Procedural symbolic tasks (first-order logic, PDDL planning). The 2026 version is framed as a generation suite for pre- and post-training, and its authors say it reports no RLVR curves.
- Mirrors: BBH-type formal tasks.

**L7. ARC-GEN**
- Org, date, link: Google (M. Moffitt) · Nov 2025 · [GitHub](https://github.com/google/arc-gen) · [arXiv 2511.00162](https://arxiv.org/pdf/2511.00162)
- Design [V]: Mimetic procedural generators for all 400 ARC-AGI-1 training tasks. A validate command confirms all 400 generators reproduce the originals with 0 failures. Support for 500 ARC-AGI-2 tasks was added in Mar 2026. A static 100K-example set is on Kaggle.
- Adoption [V]: Official generator for the IJCAI-ECAI 2026 NeuroGolf challenge and the 2025 Google Code Golf Championship.
- Caveat [V]: No published evidence of solver gains from training on it.

**L8. ARC-TGI**
- Authors, date, link: Lehmann, Vahdati et al. · Mar 2026 · [arXiv 2603.05099](https://arxiv.org/abs/2603.05099)
- Design [V]: 461 human-refined and verified task generators (180 ARC-Mini, 215 ARC-AGI-1, 66 ARC-AGI-2). Each pairs Python sampling and transformation code with natural-language reasoning-chain templates. Task-level constraints ensure the demo pairs jointly reveal the rule.
- Openness [V]: CC BY-NC-SA 4.0 (non-commercial).
- Caveat [V]: No training experiments reported.

**L9. NVARC synthetic pipeline**
- Org, date, links: NVIDIA Kaggle Grandmasters (Sorokin, Puget) · Nov 2025 · [GitHub](https://github.com/arnuvt/NVARC) · [ARC Prize 2025 report](https://arxiv.org/abs/2601.10904) · [results](https://arcprize.org/blog/arc-prize-2025-results-analysis)
- Design [V]: A multi-stage synthetic puzzle pipeline, an improved ARChitects-style test-time-training solver, and an improved Tiny Recursive Model. Released about 103K synthetic puzzles and about 3.2M augmented puzzles.
- Quality [V]: 1st place in ARC Prize 2025 with 24.03% on the ARC-AGI-2 private set (1,455 teams). NVIDIA's blog cites 27.64% on the public leaderboard.
- Mirrors: ARC-AGI-2.
- Related [PK-unverified]: RE-ARC (Hodel, arXiv 2404.07353) and BARC (LLM-written Python generators, about 400K problems, arXiv 2411.02272) remain the standard ARC-AGI-1 generator baselines; both are already known to the user.

**L10. BBEH**
- Org, date, link: Google DeepMind · Feb 2025 · [arXiv 2502.19187](https://arxiv.org/abs/2502.19187)
- Construction [V]: Each of the 23 BBH tasks is replaced by a new task that tests a similar skill at much higher difficulty.
- Quality [V]: Best harmonic-mean accuracy is 9.8% for a general model and 44.8% for a reasoning model.
- Openness [V]: Public on GitHub (google-deepmind/bbeh).
- Caveat: The adversarial model and per-task construction details were not on the abstract page. It is a hand-built eval, not a generator.

Visual-reasoning aside [V]: TRON (Jun 2026) offers 520 rule-verifiable visual environments with local difficulty ladders ([arXiv 2606.01599](https://arxiv.org/pdf/2606.01599)). It is relevant only if ARC is approached visually.

### Inferences
- For BBH and BBEH, the best regeneration route is a reasoning-gym / SynLogic / Enigmata / RLVE task library, with RLVE-style adaptive difficulty to keep pass rates in a target band. ReSyn shows that LLM-synthesized environments can widen task diversity beyond hand-written generators, which matters because BBEH's tasks are deliberately novel.
- For ARC-AGI-1/2, generator coverage is now near-complete: ARC-GEN covers 400 + 500 tasks, ARC-TGI adds reasoning traces, NVARC adds winning-grade synthetic volume. ARC-AGI-3 (interactive) has no open generator in what I found.
- Licensing differs: reasoning-gym is Apache-2.0, ARC-TGI is NC-SA, and the licenses of ARC-GEN and NVARC were not confirmed.

### Gaps
- Search budget ran out before checking InternBootcamp, KOR-Bench, ZebraLogic, Logic-RL/K&K, ARC-AGI-3 environments and BBEH's adversarial construction details.
- The ARC-GEN and NVARC licenses and the release status of ReSyn's code were not confirmed.

---

## Q4. Factuality (reasoning.factuality): how verifiable short-answer factual datasets are built (SimpleQA-style, knowledge-graph synthesis)

### Takeaway
The leaves themselves (SimpleQA Verified, FACTS, AA-Omniscience) are human-curated or vendor-curated. Their public construction details are thin, and they rely on private splits held by Kaggle or Artificial Analysis. The documented pattern is SimpleQA's adversarial human authoring against a model, followed by cleaning: de-duplication, topic balancing and source reconciliation, as in SimpleQA Verified. Open, regenerable factual-QA generators (KG/Wikipedia-driven with popularity-based difficulty) exist in the literature, HalluLens being the most relevant recent one. Their details could not be verified this session, so factuality is a weakly covered subdomain for open pipelines.

### Cited Findings

**F1. SimpleQA Verified**
- Org, date, link: Google DeepMind / Google Research · Sep 2025 (v2 Mar 2026) · [arXiv 2509.07968](https://arxiv.org/abs/2509.07968)
- Construction [V]: 1,000 prompts filtered in several stages from OpenAI's SimpleQA (de-duplication, topic balancing, source reconciliation) to fix noisy or incorrect labels, topical bias and redundancy. The autorater prompt was also revised.
- Openness [V]: Data, eval code and leaderboard on Kaggle.
- Quality [V]: Gemini 2.5 Pro F1 55.6 at release. Gemini 3 Pro later reached 72.1% accuracy ([DeepMind FACTS blog](https://deepmind.google/blog/facts-benchmark-suite-systematically-evaluating-the-factuality-of-large-language-models/)).
- Base pipeline [PK-unverified]: Original SimpleQA (OpenAI, arXiv 2411.04368) had about 4.3K questions written by trainers adversarially against GPT-4, each verified by a second independent trainer, with a single indisputable answer.

**F2. FACTS Benchmark Suite**
- Org, date, link: Google DeepMind and Kaggle · Dec 9, 2025 · [blog](https://deepmind.google/blog/facts-benchmark-suite-systematically-evaluating-the-factuality-of-large-language-models/)
- Components [V]:
  - Parametric: 1,052 public / 1,052 private; Wikipedia-answerable trivia reflecting user interest.
  - Search: 890 public / 994 private; multi-hop lookups with a shared search tool.
  - Multimodal: 711 public / 811 private.
  - Grounding v2: size not given.
- Scoring [V]: The FACTS Score averages the four benchmarks' public and private accuracy. Gemini 3 Pro leads at 68.8%.
- Caveat [V]: Sourcing, annotation and adversarial-filtering details are not given on the blog. The stated total of 3,513 items does not match the per-component counts.

**F3. AA-Omniscience**
- Org, date, link: Artificial Analysis · Nov 2025 · [arXiv 2511.13029](https://arxiv.org/abs/2511.13029)
- Construction [V]: 6,000 questions across 42 economically relevant topics in 6 domains, derived from authoritative academic and industry sources. The generation and validation pipeline is not described on the abstract page.
- Metric [V]: The Omniscience Index runs from −100 to 100, penalizing hallucinations and rewarding abstention.
- Quality [V]: Claude 4.1 Opus led at 4.8; only 3 models scored above 0.
- Openness: The public subset size and data license were not confirmed; mostly private.

**F4. Chinese SimpleQA**
- Org, date, link: Alibaba · Nov 2024 · [arXiv 2411.07140](https://arxiv.org/abs/2411.07140)
- Construction [V]: 6 topics and 99 subtopics, with short static reference answers and a "comprehensive quality control process." Details of automated generation and RAG verification are not on the abstract page.
- Mirrors: SimpleQA (zh), C-Eval-adjacent.

**F5. HalluLens**
- Org, date, link: Meta · Apr 2025 · [arXiv 2504.17550](https://arxiv.org/abs/2504.17550)
- Design [V]: "Dynamic test set generation to mitigate data leakage" for extrinsic hallucination tasks.
- Unverified [PK-unverified]: Task names (PreciseWikiQA, LongWiki, NonExistentRefusal), Wikipedia sourcing with popularity-bucketed difficulty, and the code release were not on the abstract page.
- Mirrors: SimpleQA Verified, FACTS Parametric. **This is the most promising open "regenerate fresh factual QA" pipeline, pending verification.**

### Inferences
- A SimpleQA-style regeneration pipeline that follows from the documented steps:
  1. Sample entities or facts from Wikipedia/Wikidata, stratified by popularity to control difficulty (head vs tail).
  2. An LLM drafts a single-answer question with a source URL.
  3. Adversarial filter: keep only items a current model gets wrong or abstains on.
  4. Second-source reconciliation and de-duplication (SimpleQA Verified's steps).
  5. Topic balancing to the target leaf's distribution: AA-Omniscience's 42 topics or FACTS Parametric's "user-interest" trivia.
- Because FACTS and AA-Omniscience keep private splits, mirrors can only be checked against their public halves. Expect distribution mismatch.
- FACTS Search and agentic search factuality probably overlap with an "agentic search" subdomain covered by another researcher. Known search-QA synthesis pipelines (BrowseComp-style inversion, WebSailor SailorFog-QA) were not verified here.

### Gaps
- Not verified this session: PopQA, Head-to-Tail, LongFact/SAFE, FreshQA and KG-based synthesis pipelines; the HalluLens code release; FACTS Parametric construction (e.g. whether it was adversarially filtered against open models); AA-Omniscience's public-subset fraction.
- No open, KG-based SimpleQA generator with documented training gains was confirmed.

---

## Q5. Science (science.agentic and science.life): open pipelines for scientific data-analysis tasks, scientific code, lab protocols, chemistry and biology, and "science environment" synthesis

### Takeaway
Leaf benchmarks here (Terminal-Bench-Science, BioMysteryBench, BixBench, LAB-Bench, the LatchBio suite, the Vals Science Index) are built by expert-crowdsourcing pipelines whose processes are well documented. Some are worth copying: TB-Science's proposal → PR → domain and technical review → bar-raiser funnel (920 proposals → 70 tasks); BioMysteryBench's rule that every question rests on an objective data property and ships a validation notebook; LatchBio's design of "snapshot the workflow state, grade the endpoint deterministically." Truly automatic open generators are scarce. AutoSDT-5K (5,404 auto-collected data-driven discovery coding tasks, 92–93% expert-validated) is the main one for agentic science. ether0 (640,730 chemistry RL problems over 375 task templates) is the main RL data source in chemistry. Binder design has open wet-lab data (Proteinbase, about 3,000 validated proteins) but no task generator.

### Cited Findings

**S1. Terminal-Bench-Science (0.1 → 1.0)**
- Org, date, links: Stanford and Laude Institute (Terminal-Bench team) · 2026 · [news post](https://www.tbench.ai/news/terminal-bench-science-0-1) · [GitHub](https://github.com/harbor-framework/terminal-bench-science)
- Pipeline [V]: Open proposals → approval → PR implementing the task in the Harbor format → automated checks → parallel domain and technical review → bar-raiser approval. Criteria are objective verifiability, challenge to agents, and not already easy for frontier systems. Each task has reproducible, task-specific tests and an oracle run (the README suggests 5 oracle runs, `-k 5`).
- Funnel [V]: 920 proposals → 464 approved → 386 PRs → 70 tasks in 0.1, from 376 contributors in 22 countries. The repo now lists 96 tasks, with 1.0 PRs open until Dec 1, 2026.
- Openness [V]: Apache-2.0. The repo contains task and rubric templates and CI checks.
- Quality [V]: In the 0.1 post, Claude Opus 5 with Claude Code resolved 30.0%, and TB-Science pushes resolution down more than 10 points versus TB 3.0 for every model evaluated on both.
- Conflicting scores [3rd-party]: Later trackers claim 63–64.6% for "GPT-6 Astra" ([LLM-Stats](https://llm-stats.com/benchmarks/terminal-bench-science-0.1)). Unverified; possibly a different version or harness.
- Mirrors: TB-Science; the Harbor format can also host SciCode/BixBench-style tasks.

**S2. Vals Science Index**
- Org, date, link: Vals AI · v1 Oct 16, 2026 · [Vals](https://www.vals.ai/benchmarks/science_index)
- Composition [V]: AVG(BioMysteryBench, MysteryMechanism, Terminal-Bench-Science). MysteryMechanism asks models to recover hidden mechanisms by running experiments in a simulated lab; no construction details given.
- Scores [V]: Labeled "Proprietary." On 12/3/2026: GPT-6.2 Astra 71.77%, GPT-6 Astra 66.99%, Claude Fable 5.2 65.17%. A BenchLM snapshot from Oct 25 shows GPT-6 Astra at 65.09% ([BenchLM](https://benchlm.ai/benchmarks/vals-science-index)); the two snapshots differ.
- Pipeline openness: Low. Only two of the three components are inspectable.

**S3. SciCode**
- Org, date, link: Minyang Tian et al. (30 authors) · Jul 2024 · [arXiv 2407.13168](https://arxiv.org/abs/2407.13168)
- Construction [V]: Scientists and AI researchers decompose 80 main research-code problems into 338 subproblems across 16 sub-fields (math, physics, chemistry, biology, materials). Each subproblem tests knowledge recall, reasoning and code synthesis, and comes with scientist-annotated gold solutions and test cases.
- Quality [V]: At release, Claude 3.5 Sonnet solved 4.6% of main problems.
- Mirrors: SciCode. Regenerating it requires human scientists; no automatic generator was found.

**S4. AutoSDT / AutoSDT-5K**
- Org, date, link: OSU (Huan Sun) et al. · Jun 2025 (EMNLP 2025) · [arXiv 2506.08140](https://arxiv.org/abs/2506.08140)
- Pipeline [V]: An LLM searches diverse sources for ecologically valid, data-driven discovery tasks, then synthesizes the task instructions and code solutions.
- Scale [V]: 5,404 tasks, 4 disciplines, 756 Python packages.
- Quality [V]: Expert audit of 256 tasks found 93% ecologically valid and 92.2% of programs functionally correct. AutoSDT-Coder-32B reaches 7.8% on ScienceAgentBench (on par with GPT-4o, 2× its base) and 8.1 on DiscoveryBench (+17.4% relative).
- Mirrors: SciCode, ScienceAgentBench, the data-analysis portion of TB-Science. **This is the only open automatic generator found for agentic science tasks.**
- Related [PK-unverified]: ScienceAgentBench (102 tasks from 44 papers, expert-validated, arXiv 2410.05080); CORE-Bench (reproducibility tasks from CodeOcean capsules, arXiv 2409.11363). Both are reusable construction recipes.

**S5. BioMysteryBench**
- Org, date, link: Anthropic · Apr 29, 2026 · [Anthropic post](https://www.anthropic.com/research/Evaluating-Claude-For-Bioinformatics-With-BioMysteryBench)
- Pipeline [V]: Domain experts collect a dataset, mostly raw or lightly processed sequencing data (WGS, scRNA-seq, methylation, ChIP-seq, metagenomics, Hi-C, a few proteomics/metabolomics) → write a question about a controlled, objective property of the data → submit a validation notebook showing the signal is present → answer keys come from experimental or clinical findings or orthogonally validated metadata (e.g. a PCR assay).
- Difficulty [V]: Up to 5 experts attempt each question; it counts as human-solvable if anyone gets it right.
- Scale [V]: 99 questions: 76 human-solvable, 23 human-difficult after removing 4 broken questions. The post's counts do not fully reconcile.
- Evaluation [V]: 5 trials per problem in a container with canonical tools plus pip/conda and NCBI/Ensembl access.
- Quality [V]: About 77.4% → 23.5% from the solvable to the difficult set; Claude Mythos Preview tops out at 30% on human-difficult.
- Openness [V]: Preview data on HF (`Anthropic/BioMysteryBench-preview`); a `-full` repo exists, and a community thread asks for the eval harness ([HF](https://huggingface.co/datasets/Anthropic/BioMysteryBench-full/discussions/5)). License not stated.
- Mirrors: BioMysteryBench, BixBench.

**S6. LatchBio benchmark family (scBench, EpiBench, VariantBench, LatchBio Capabilities)**
- scBench [V] (Feb 2026, [arXiv 2602.09063](https://arxiv.org/abs/2602.09063)): 394 problems from practical scRNA-seq workflows across 6 platforms and 7 task categories. Each problem is a snapshot of the data just before an analysis step, and a deterministic grader checks whether the key biological result is recovered. 8 frontier models scored 29–53%, and less-documented platforms cost more than 40 points.
- EpiBench [V] (Jun 2026, [arXiv 2606.13602](https://arxiv.org/abs/2606.13602)): 106 evaluations over CUT&Tag/CUT&RUN, ATAC-seq, ChIP-seq and methylation. Across 16 model-harness pairs, the best was GPT-5.5 / Pi at 45.0%.
- VariantBench [3rd-party]: 118 evaluations; best 42.1%.
- LatchBio Capabilities v1.0 [3rd-party]: Equal-weight mean of 11 capability benchmarks, including SingleCellBench and SpatialBench Verified ([LLM-Stats](https://llm-stats.com/benchmarks/latchbio-capabilities)).
- Openness: Release of data or harness not confirmed on the abstract pages. The scBench paper is CC BY 4.0.

**S7. BixBench**
- Org, date, link: FutureHouse and ScienceMachine · Feb 2025 (v3 Oct 2025) · [arXiv 2503.00096](https://arxiv.org/abs/2503.00096)
- Construction [V]: More than 50 real analysis scenarios with about 300 open-answer questions requiring multi-step exploration and interpretation of biological datasets.
- Openness [V]: Agent framework open-sourced.
- Quality [V]: About 17% open-answer accuracy for GPT-4o / Claude 3.5 Sonnet; the multiple-choice setting was no better than random.

**S8. LAB-Bench**
- Org, date, link: FutureHouse · Jul 2024 · [arXiv 2407.10362](https://arxiv.org/abs/2407.10362)
- Construction [V]: More than 2,400 multiple-choice questions on literature recall and reasoning, figures and tables, database navigation, and DNA/protein sequence manipulation. A public subset is on HF (`futurehouse/lab-bench`).
- Unverified [PK-unverified]: The SeqQA and CloningScenarios subsets are programmatically templated, and about 20% is held out. These are the parts that are regenerable.
- Mirrors: LAB-Bench, plus lab-protocol reasoning (ProtocolQA).

**S9. ether0 (chemistry RL)**
- Org, date, links: FutureHouse (White, Rodriques et al.) · Jun 2025 (v2 Dec 2025) · [arXiv 2506.17238](https://arxiv.org/abs/2506.17238) · [HF ether0-benchmark](https://huggingface.co/datasets/futurehouse/ether0-benchmark)
- Training data [V]: RL on 640,730 experimentally grounded problems across 375 tasks (synthesizability, BBB permeability, receptor activity, scent, and others).
- Benchmark [V]: 325 questions (about 25 per task). Molecule-answer tasks include SMILES completion, constrained design, reaction prediction, one-step synthesis, solubility editing and IUPAC→SMILES, plus multiple-choice on safety, ADME, pKa and toxicity. Sources include USPTO/ORD, PubChem and GHS. Reward functions and problem templates are on GitHub.
- Openness [V]: Benchmark CC BY 4.0. Whether the full training set is released was not confirmed.
- Quality [V]: The authors claim it beats frontier models and human experts on molecular design; no numbers on the abstract page.
- Mirrors: Chemistry portions of TB-Science, GPQA-chemistry, LAB-Bench-style tasks.

**S10. Proteinbase and Adaptyv binder-design competitions**
- Org, link: Adaptyv Bio · [proteinbase.com](https://proteinbase.com/)
- Data [V]: More than 3,000 experimentally validated designed proteins with KD and expression data. Targets: Nipah G (1,201 tested / 116 binders), EGFR (826 / 134), PD-L1 (392 / 227), RBX1 (321 / 9). Design methods: BoltzGen, RFdiffusion, BindCraft.
- Competitions [V]: Collections from earlier competitions, plus an Anthropic × Adaptyv Protein Design Competition (5 challenges, 5,000+ proteins tested, Sep–Dec 2026).
- Openness [V]: Download is available, but no license is stated.
- Mirrors: **De novo binder design.** The validation pipeline is wet-lab SPR and binding assays, so it cannot be cheaply regenerated. In-silico proxies were not verified here.

### Inferences
- Shared construction pattern across the strongest life-science leaves (BioMysteryBench, scBench, EpiBench, BixBench):
  1. Real public raw data.
  2. Expert picks an analysis decision point.
  3. The answer is an objective, deterministic data property or an orthogonally validated fact.
  4. A validation notebook or oracle proves it is solvable.
  5. A human-solvability study sets difficulty tiers.
- That pattern is generator-friendly. An LLM pipeline could propose (dataset, decision point, checkable endpoint) triples from GEO/SRA metadata and run an oracle notebook for validation, as AutoSDT does from code repositories. No open implementation exists for bioinformatics specifically.
- TB-Science's Harbor task format (Docker, instruction, tests, oracle) plus its review rubric is the most reusable open scaffold for a science.agentic environment-synthesis pipeline. AutoSDT-style auto-collection could feed it candidates, with oracle runs and frontier-agent pass rates for difficulty calibration.
- Openness by leaf:
  - TB-Science: open, Apache-2.0.
  - SciCode, BixBench, LAB-Bench: open eval sets with no generator; LAB-Bench's SeqQA templates are a partial exception.
  - BioMysteryBench: preview data only.
  - LatchBio: data or harness release not confirmed.
  - Vals Science Index and MysteryMechanism: proprietary.
  - De novo binder design: wet-lab data only.

### Gaps
- Search budget ran out before checking BioProBench and protocol corpora (lab-protocol data), Biomni-E1/Biomni-R0 environments, ScienceAgentBench/DiscoveryBench details, ChemBench/MatSciBench, materials-science pipelines, the BixBench-Verified update, and in-silico binder-design benchmarks (e.g. BindCraft-style AF2-ipTM scoring).
- The construction of MysteryMechanism and the LatchBio harness/data licenses are unknown.
- Physics and materials agentic-data pipelines beyond CritPt were not found.

---

## Q6. Quality evidence, openness, leaf mapping; closed-but-influential pipelines; which subdomains lack open pipelines

### Takeaway
Open pipelines are strong for science.math (competition and proof level) and reasoning.logic, adequate for reasoning.knowledge (LLM-seeded synthesis with GPQA/MMLU-Pro gains), and weak for reasoning.expert at HLE difficulty, reasoning.factuality, science.agentic and science.life. In those four, the leaves are expert-crowdsourced or vendor-private, and the only open generators are AutoSDT (agentic science) and a few unverified factual-QA generators. Research-level math (RiemannBench, FrontierMath) has only arXiv-derived open analogues: RealMath and ArXivMath.

### Cited Findings

**Leaf → best open pipeline or dataset → evidence of quality** (all items cited above):

| Leaf | Best open pipeline / data | Evidence |
|---|---|---|
| AIME / HMMT | OMR (M1), Nemotron-Math (M2), DeepMath (M4), PromptCoT 2.0 (M10), Apex adversarial filter (M14) | AIMO-2 win; +13.1 AIME25; +4.4/+4.8/+5.3 AIME24/25/HMMT25 |
| GSM8K / MATH | GSM-Infinite (M17), Big-Math (M5); GSM-Symbolic / Functional MATH [PK] | Controllable-difficulty generator |
| IMO-Bench | Nemotron-Math-Proofs-v3 + Nemotron-IMO-Bench (M3), OPC (M16), IMO-GradingBench (M15) | IMO-2026 30/42 with open data |
| MathArena Apex | Apex selection recipe (M14) + ArXivMath (M13) | Recipe documented; saturated by May 2026 |
| RiemannBench / FrontierMath | RealMath (M12), ArXivMath (M13); Lean-GAP (M9) for the formal analogue | 43–60% frontier scores, i.e. still discriminative |
| HLE / GPQA Diamond / CritPt | HLE recipe (E1) as process reference; E5–E9 for training | Task-seeded SDG gives GPQA +11.1; HLE keys noisy (E1a) |
| MMLU-Pro / SuperGPQA / AGIEval / C-Eval / CMMLU / MMLU | WebInstruct-verified (E7), TextbookReasoning (E8), task-seeded SDG (E5, unreleased) | MMLU-Pro +1.8 to +2.4 (E5) |
| ARC-AGI | ARC-GEN (L7), ARC-TGI (L8), NVARC (L9); RE-ARC / BARC [PK] | NVARC 24.03% ARC-AGI-2 private (1st) |
| BBH / BBEH | reasoning-gym (L1), RLVE (L2), SynLogic (L3), Enigmata (L4), ReSyn (L5) | SynLogic +6 BBEH; ReSyn +27% relative BBEH |
| SimpleQA Verified / FACTS / AA-Omniscience | SimpleQA Verified cleaning recipe (F1); HalluLens dynamic generation (F5, details unverified) | — |
| SciCode / TB-Science | AutoSDT-5K (S4); TB-Science Harbor format and review funnel (S1) | AutoSDT-Coder-32B doubles base on ScienceAgentBench |
| BioMysteryBench / BixBench / LatchBio / LAB-Bench | Design pattern in S5–S8; ether0 for chemistry (S9) | — |
| De novo binder design | Proteinbase wet-lab data (S10) | — |

**Closed-but-influential pipelines:**
- **FrontierMath** (Epoch AI)
  - Construction [V]: Problems commissioned from mathematicians and rated on Background, Creativity and Execution, condensed into Tiers 1–3 ([about page](https://epoch.ai/frontiermath/tiers-1-4/about)). Tier 4 writers, mostly professors and postdocs, were paid for multi-week projects that each produced one problem; a May 2025 symposium also contributed. Answers are verified automatically: the model returns a Python `answer()` function. The Open Problems track uses custom verifier programs ([FAQ](https://epoch.ai/frontiermath/open-problems/about/faq)).
  - Revisions [V]: v2 corrected 123 Tier 1–3 problems and 12 Tier 4 problems, and removed 5 and 7 respectively ([Tier-4 v2](https://epoch.ai/benchmarks/frontiermath-tier-4-v2)).
  - Access [V]: OpenAI funded the benchmark and has exclusive access to a subset ([search summary of Epoch pages](https://epoch.ai/frontiermath/tier-4)).
- **Riemann-Bench** (Surge AI, Apr 2026) [V]: 25 private research problems drawn from authors' own research, often taking weeks to solve. Validated double-blind: two independent experts each solve every problem from scratch. Unique closed-form answers are checked by programmatic verifiers. Evaluation gives models web and code tools with unlimited time, and all frontier models score below 45% ([Surge blog](https://surgehq.ai/blog/riemann-bench-a-benchmark-for-moonshot-mathematics); [arXiv 2604.06802](https://arxiv.org/abs/2604.06802)). A third-party "84%" leaderboard is unverified ([LLM-Stats](https://llm-stats.com/benchmarks/riemannbench)).
- **CritPt answer keys** (server-side grading) [V] — see E4.
- **HLE private held-out set** [V] — see E1.
- **FACTS private splits** (Kaggle) [V] — see F2.
- **AA-Omniscience** (mostly private) — see F3.
- **Vals Science Index / MysteryMechanism** (proprietary) [V] — see S2.
- **BioMysteryBench full harness** (not released as of the HF discussion) — see S5.
- **NVIDIA task-seeded SDG data** (unreleased) [V] — see E5.
- **AutoSciBench** (user-known; closed).

**Weak or low-evidence items, kept out of the main list:**
- VHG (M11): no numbers confirmed.
- ARC-TGI (L8) and ARC-GEN (L7): no training-gain evidence.
- Reasoning Core 2026 (L6): no RL curves.
- Beam and QVAC Genesis III pipelines: snippets only.
- Zenodo HLE audit: not peer-reviewed.

### Inferences
- **Subdomains lacking good open pipelines, ranked by severity:**
  1. science.life: no open task generator; binder design is wet-lab bound.
  2. reasoning.factuality: leaves are private or vendor-built, and open generators were unverified.
  3. reasoning.expert at HLE/CritPt difficulty: only human pipelines, with high label noise.
  4. science.agentic: AutoSDT is the single open generator, and SciCode/TB-Science rely on human authors.
  5. Research-level math: RealMath and ArXivMath exist but are small and partly answerable from cited prior work.
- **Well served:** competition math, proof math, formal math, procedural logic, ARC.
- **Cross-cutting recommendation** for a regenerate-the-leaf engine (relevant to the root-node "Evol" idea):
  1. Combine a time-based or seeded source with LLM drafting.
  2. Verify with a symbolic checker or two-solver agreement, plus a meta-verifier where proofs are involved (M3).
  3. Control difficulty with a pass@k band against current frontier models (Apex, Nemotron-RL, WebInstruct-verified) or with generator knobs and adaptive distributions (RLVE).
  4. Audit lineage and contamination (ATLAS) and label noise (HLE-Verified) before trusting the generated tasks as a mirror.

### Gaps
- Because the search budget was exhausted, these were not snowballed or verified: InternBootcamp, KOR-Bench, ZebraLogic, PopQA/Head-to-Tail, BioProBench, Biomni, ChemBench, OpenScience/Nemotron-Science, Omni-MATH, OpenThoughts3, Skywork-OR1, Polaris and Kimina-Prover data. Several are likely strong; they should be checked in a follow-up pass.
- Third-party leaderboard numbers for 2026 models (TB-Science 63–64%, RiemannBench 84%, BioMysteryBench 80.6%) conflict with official sources and should not be used.
