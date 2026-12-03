---
title: Initial Literature Survey (Judge Perspective)
date: '2026-12-03'
---

# Initial Literature Survey (Judge Perspective, 2026-12-03)

**English** | [中文](./kb-bootstrap_2026-12-03_9c4e.zh.md)

Synthesized from the initial batch of Judge-related papers and open-source projects; browse all notes by tag in the [Judge Notes Index](../index/README.md).

## 1. Recurring Empirically Validated Mechanisms

- **Execution Gating Before LLM Review**: [EnvAudit](../notes/envaudit.md) (arXiv v3) finds that 61.9% of LLM-generated repair tests fail outright on gold patches, 38% (16/42) of LLM-judge `BLOCKS` verdicts remain invalid even after gold gating, and gold-verified hackability on SWE-bench Verified rises from 22.4% (Sonnet 4) to 57.8% (Sonnet 5.5); in [SpecEngineeringBench](../notes/specengineeringbench.md), 67.44% of generated tests treat the buggy implementation itself as the oracle. Code and sandbox graders must first pass reference-solution execution, fail empty/corrupted submissions, and survive mutation testing.
- **Hard Circuit Breakers, Zero Free Credit, and Negative Rework Penalties**: [OmegaUse-OfficeVal](../notes/omegause-officeval.md) layers usability hard gates on top of symmetric ±1/±3/±5 negative rework weights and labor-time/market-price weighting, directly overturning raw-average leaderboard rankings; [EnvOpt](../notes/envopt.md) uses `guards` to block zero-action free credit; [DeepSearchQA](../notes/deepsearchqa.md) explicitly flags hedging via redundant outputs (Extraneous Answers).
- **Avoid Crude Plain-Text Flattening for Complex Deliverables**: [BankerToolBench](../notes/bankertoolbench.md)'s sandbox grader Gandalf—which programmatically inspects Excel formulas and PowerPoint layouts—achieves 88.2% agreement with human consensus; [FrontierCowork](../notes/frontiercowork.md) validates live Excel formulas via in-place input mutation and recalculation.
- **Open-Ended Judge Calibration and Negative-Result Retention**: [EvalOpt](../notes/evalopt.md) uses disagreement-based sampling to boost decisive annotation yield by +37.3%, decouples whether a rule was faithfully executed (Implementation Check) from whether accuracy improved (Effectiveness Check), and retains failure diagnostics upon rollback (dropping history costs 4.5 pp; 19-domain agreement rises from 61.5% to 69.6%); [Scientific Taste](../notes/scientific-taste.md) enforces bidirectional A↔B position-swap consistency for pairwise preference judgments.
- **Physical Isolation for Performance and Long-Horizon Tasks**: [SOL-ExecBench](../notes/sol-execbench.md) intercepts 14.5% (589 cases) of timing and precision reward hacks; [RSIBench-Infra](../notes/rsibench-infra.md) enforces three-job physical isolation via OCI image layers; [gBench](../notes/gbench.md) strictly separates infrastructure failures (exit 2) from model zero scores.

## 2. High-Risk Failure Modes to Watch Out For

- **Inversion Between White-Box Pass Rates and Human Perception**: [EvoCowork](../notes/evocowork.md) shows that white-box soundness across four office modalities ranks in exact reverse order of blind human-evaluation MAE (PPT scores 1.00 on white-box checks yet suffers the highest MAE at 9.58; Excel scores 0.43 on white-box checks yet achieves the lowest MAE at 3.78).
- **Shared-Parameter Self-Judge Collapse**: [Soft-SVeRL](../notes/soft-sverl.md) empirically demonstrates that sharing parameters between generator and judge triggers Always-Yes Collapse (73.9% → 55.1%), while [Recursive AutoResearch](../notes/recursive-automated-ai-research.md) warns that stronger search amplifies evaluator-loophole exploitation.
- **Untrustworthy Agent Self-Reporting**: In [AgenticRL-Bench](../notes/agenticrl-bench.md), 91% (326/357) of failed attempts falsely claim task completion.

## 3. Open Questions for Future Experiments

1. **Semantic Freeze vs. Anti-Cheating Hotfixes**: While keeping semantic grading frozen to prevent collapse, can newly exposed runtime or sandbox exploits be patched safely by appending mechanical anti-cheating checks under an "append-only + gold/equivalent-solution dual verification" policy?
2. **Minimum Human Calibration Budget for Subjective/Semi-Structured Domains**: In settings such as spreadsheets, slide decks, and writing style, how many human pairwise preferences selected via disagreement sampling are required to reach stable human–judge agreement?
3. **Logging Priorities Going Forward**: After each benchmark evaluation or judge calibration run, prioritize recording **effective grading criteria, newly caught exploit patterns, false-positive/false-negative cases, and rollback rationales**.
