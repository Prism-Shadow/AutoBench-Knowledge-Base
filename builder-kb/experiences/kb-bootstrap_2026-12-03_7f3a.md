---
title: Initial Literature Survey (Builder Perspective)
date: '2026-12-03'
---

# Initial Literature Survey (Builder Perspective, 2026-12-03)

**English** | [中文](./kb-bootstrap_2026-12-03_7f3a.zh.md)

Synthesized from the initial batch of Builder-related papers and open-source projects; browse all notes by tag in the [Builder Notes Index](../index/README.md).

## 1. Recurring Empirically Validated Mechanisms

- **Single-Source-of-Truth Co-Derivation**: [EnvOpt](../notes/envopt.md) co-derives user requests, user facts, and state-first checkers from a single `World → Scene → Task` ground-truth object—paired with white-box contract tests and behavioral probes—lifting the learnable task rate from 21.4% to 58.5% (2.7×); [MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.md) co-derives positive/negative examples and an analytical baseline from one vendor-formula codebase.
- **Real Grounding Corpora and Structured Synthesis Workflows**: [AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.md) demonstrates that unconstrained autonomous benchmark generation rapidly saturates (Opus-5 reaches 98.0), whereas attaching fine-grained specifications plus read-only grounding corpora immediately drops scores by 28–46.5 points; [BenchHarness](../notes/benchharness.md) shows that a structured execution state machine lifts final-review pass rates from 18.8% to 76.7%.
- **Isolated Containers and Frozen Snapshots**: High-credibility benchmarks consistently rely on network-isolated Harbor/Docker sandboxes and date-frozen snapshots ([CoworkEnv](../notes/coworkenv.md), [BrowseComp-Plus](../notes/browsecomp-plus.md), [BankerToolBench](../notes/bankertoolbench.md)); [FreshStack](../notes/freshstack.md) combines pinned GitHub snapshots with multi-retriever oracle pooling to keep total construction cost around \$270.
- **Programmatic Ground Truth and Continuous/Sparse Anti-Saturation Metrics**: [FinMathBench](../notes/finmathbench.md) pairs 148 executable formulas with reverse variable masking to guarantee zero-error answers; [SOL-ExecBench](../notes/sol-execbench.md) replaces distorted relative speedups ($r=0.10$) with a hardware speed-of-light upper-bound `SOL Score` ($r=0.981$); [metabench](../notes/metabench.md) applies IRT sparse item selection to achieve 0.582% overall leaderboard RMSE with <3% of the original items.

## 2. Representative Construction Approaches by Domain

| Domain | Representative Works (Builder Notes) | Construction Highlights |
| :--- | :--- | :--- |
| **Infra / Performance** | [SOL-ExecBench](../notes/sol-execbench.md), [RSIBench-Infra](../notes/rsibench-infra.md), [FlashInfer-Bench](../notes/flashinfer-bench.md), [KernelBench](../notes/kernelbench.md) | 11-dimensional stratified subgraph extraction, adversarial agent spec-loophole probing, production trace quadruples, OCI image submissions, and multi-node tasks |
| **Cowork / Office** | [EvoCowork](../notes/evocowork.md), [FrontierCowork](../notes/frontiercowork.md), [OmegaUse-OfficeVal](../notes/omegause-officeval.md), [CoworkEnv](../notes/coworkenv.md) | 12-service / four-modality deliverable Harbor containers, 1,715→100 expert filtering funnel, generator-discriminator isolation |
| **Finance** | [BankerToolBench](../notes/bankertoolbench.md), [FinMathBench](../notes/finmathbench.md), [BizFinBench.v2](../notes/bizfinbench-v2.md) | 502-practitioner psychometric blueprint, offline frozen MCP services, executable formula DAG reverse masking, live stock-market simulator |
| **Software Engineering** | [SpecEngineeringBench](../notes/specengineeringbench.md), [SWE-Gym](../notes/swe-gym.md), [Terminal-Bench Trajectory Guide](../notes/terminal-bench-trajectory-guide.md) | Issue-stripped neutral PRDs, 531 coexisting defects, local failure-log slicing, per-instance capping |
| **Knowledge Retrieval / RAG** | [BrowseComp-Plus](../notes/browsecomp-plus.md), [WideSearch](../notes/widesearch.md), [FreshStack](../notes/freshstack.md), [ViDoRe V3](../notes/vidore-v3.md), [DeepSearchQA](../notes/deepsearchqa.md) | Fixed human-verified corpora, blind-context query authoring to eliminate extractive bias, broad-table completeness recall, low-cost GitHub snapshot pooling |

## 3. High-Risk Failure Modes to Watch Out For

- **Closed-Book Memorization and Post-Hoc Hint Leakage**: [BrowseComp-Plus](../notes/browsecomp-plus.md), [WideSearch](../notes/widesearch.md), and [ViDoRe V3](../notes/vidore-v3.md) all require closed-book panels to filter out pure memorization items; trajectory-sliced tasks must strictly avoid leaking fix clues.
- **In-Domain Overfitting and Blind Code-Edit Crashes**: In [EvoCowork](../notes/evocowork.md), automated evolution improves in-domain scores but yields zero or negative transfer on cross-file tasks, while AHE's blind code edits crash 31/120 runs; [AutoAutoResearch](../notes/autoautoresearch.md) warns that inherited-recipe confounding can explain 97.79%–100% of apparent gains, underscoring the need for controlled baselines and held-out validation.
- **Conflating Environment Defects with Planning Defects**: [EnvOpt](../notes/envopt.md) highlights the need to separate tool/state bugs (fix the environment) from prompt ambiguity (fix planning).

## 4. Open Questions for Future Experiments

1. **Cost–Discrimination Trade-Off**: When combining real grounding corpora with multi-baseline behavioral probing, what is the minimum construction budget needed to reach stable, high model discrimination?
2. **Cross-Task Generalization**: Once construction lessons are logged in `builder-kb/experiences/`, which practices remain effective across domains and which only hold within a single domain?
3. **Logging Priorities Going Forward**: After building each new benchmark, prioritize recording **candidate-to-accepted retention rates, effective synthesis strategies, root causes of rejected tasks, and operational pitfalls**.
