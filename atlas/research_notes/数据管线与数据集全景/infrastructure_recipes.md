# Cross-cutting data infrastructure and general open data recipes for LLM/agent training and evaluation (state as of Dec 2026)

Scope note: covers (1) data-processing frameworks, (2) environment/task formats and hubs, (3) general post-training recipes, (4) pretraining corpora + data-quality evaluation methods (brief), (5) data-flywheel systems, (6) surveys/meta-resources. GitHub stars, last-push dates, PyPI versions and Hugging Face (HF) row counts/licenses/30-day downloads were pulled directly from the GitHub REST API, PyPI JSON API and HF Hub/datasets-server APIs on 2026-12-06/07 (cited to the repo/dataset page). Note: the web-search budget was exhausted about two-thirds of the way through, so later verification relied on direct fetches of primary pages/APIs (arXiv API abstracts, GitHub, HF); a few items are therefore thinner (see Gaps).

Entry field order (per item): **org | date + URL | what it provides | construction/processing | scale | openness | quality evidence/adoption | relevance to Control/Eval/Evol | caveats**.

---

## KQ1. Catalog: what each item provides, how data is produced/processed, scale, openness, and evidence of quality

### Takeaway
The open stack has consolidated into: (a) a few data-processing engines (DataTrove, NeMo Curator, Data-Juicer, DataFlow) with DataFlow most-starred and the only one with natural-language/agent pipeline composition; (b) an environment layer where Harbor's containerized task format (instruction + Docker env + tests) is the cross-hub lingua franca for agentic tasks, Prime's verifiers/Environments Hub is the largest by count, OpenEnv is an interface/deployment standard under both, and NeMo Gym aggregates all of them; (c) fully open post-training recipes (Tülu 3 → Olmo 3/Dolci, OpenThoughts 1–3 → OpenThoughts-Agent, Nemotron post-training sets, SmolTalk2, SYNTHETIC-2) whose credibility rests on large controlled-ablation programs; and (d) flywheel systems that turn PRs, failures, trajectories or live interactions into verifiable tasks — the strongest ones (MiniMax MSynth/Mill, Meta Benchmark Factory) are closed, while open analogues exist (SWE-rebench V2, Terminal-Universe, OpenClaw-RL, NVIDIA Data Flywheel Blueprint [deprecated]).

### Cited Findings

#### Group 1 — Data processing / pipeline frameworks

**1. DataTrove** — Hugging Face | active, last push 2026-12-02 | https://github.com/huggingface/datatrove
- Provides: library "to process, filter and deduplicate text data at a very large scale" with prebuilt blocks + custom blocks; platform-agnostic executors (Local, Slurm, Ray, Jobs); fsspec I/O; README now also has a synthetic-data-generation guide (custom rollouts, generation script, benchmarking) — [GitHub README](https://github.com/huggingface/datatrove)
- Scale/openness: 3,448 stars, Apache-2.0 — [GitHub](https://github.com/huggingface/datatrove)
- Evidence: FineWeb2 paper describes a FineWeb-based pipeline scaled to 1000+ languages and released "along with our pipeline, training, and evaluation codebases" — [arXiv 2506.20920](https://arxiv.org/abs/2506.20920). (That FineWeb/FineWeb2 were built specifically with DataTrove is widely known but was not re-verified on a primary page this session — unverified.)
- Relevance: Evol (dedup/filter/stat blocks reusable for regenerating task pools); Control (Slurm/Ray executors).
- Caveat: text-centric; agentic/environment data not a first-class concept.

**2. NVIDIA NeMo Curator** — NVIDIA | 26.02 (Feb 2026) Ray-based architecture for all modalities; 26.04 (Apr 2026) | https://github.com/NVIDIA-NeMo/Curator
- Provides: "repeatable, GPU-accelerated pipelines that load, filter, deduplicate, and transform large text, image, video, and audio datasets"; Slurm multi-node Ray; built-in OpenAI-compatible inference server inside pipelines for synthetic data generation (SDG)/classification — [GitHub README](https://github.com/NVIDIA-NeMo/Curator)
- Scale/openness: 1,885 stars, Apache-2.0 — [GitHub](https://github.com/NVIDIA-NeMo/Curator)
- Evidence: Data-Juicer 2.0 paper credits co-optimization with the NeMo Curator team — [arXiv 2501.14755v2](https://arxiv.org/html/2501.14755v2). (Its use for Nemotron-CC is likely but not re-verified this session — unverified.)
- Relevance: Evol (GPU-scale dedup/classification for regenerated corpora).
- Caveat: optimized for NVIDIA GPUs; no published head-to-head throughput vs DataTrove/Data-Juicer found.

**3. Data-Juicer 2.0** — Alibaba (Tongyi/ModelScope) | arXiv Dec 2024 (v3), NeurIPS 2025 D&B | https://arxiv.org/abs/2501.14755
- Provides: "100+ data processing operators spanning text, image, video, and audio," for analysis, synthesis, annotation and post-training data; Python, RESTful and "conversational commands" interfaces; adaptive Ray runtime — [arXiv abstract](https://arxiv.org/abs/2501.14755)
- Scale: "process TB-level data with 10k+ CPU cores" — [arXiv](https://arxiv.org/abs/2501.14755); 7,304 stars, Apache-2.0, pushed 2026-12-07 — [GitHub](https://github.com/datajuicer/data-juicer)
- Evidence/adoption: "widely adopted … in real-world products such as Alibaba Cloud PAI" (self-reported) — [arXiv](https://arxiv.org/abs/2501.14755); NeurIPS 2025 D&B — [NeurIPS proceedings](https://proceedings.neurips.cc/paper_files/paper/2025/hash/76dbd7e897be2eb883ede598b91270fb-Abstract-Datasets_and_Benchmarks_Track.html)
- Relevance: Evol (operator library incl. multimodal); Control (conversational command layer).
- Caveat: comparison to NeMo Curator/DataTrove is the authors' framing only.

**4. DataFlow + DataFlow-Agent** — PKU-led (OpenDCAI; with HKUST, CAS, Shanghai AI Lab, Baichuan, Ant Group) | arXiv 2025-12-18; accepted ACM SIGMOD 2027 (announced 2026-09-12) | https://arxiv.org/abs/2512.16676
- Provides: LLM-driven data-preparation framework with "nearly 200 reusable operators and six domain-general pipelines" (text, math reasoning, code, Text-to-SQL, agentic RAG, knowledge extraction), PyTorch-style pipeline API; **DataFlow-Agent** "automatically translates natural-language specifications into executable pipelines via operator synthesis, pipeline planning, and iterative verification" — [arXiv abstract](https://arxiv.org/abs/2512.16676)
- Quality evidence: "+3% execution accuracy in Text-to-SQL over SynSQL, +7% average improvements on code benchmarks, and 1–3 point gains on MATH, GSM8K, and AIME"; "a unified 10K-sample dataset produced by DataFlow enables base models to surpass counterparts trained on 1M Infinity-Instruct data" — [arXiv](https://arxiv.org/abs/2512.16676)
- Ecosystem 2026: WebUI (2026-02-02), DataFlow-Skills (2026-05-22), DataFlow-Harness "lets coding agents build DataFlow pipelines" (2026-07-18, HF paper 2607.16617), MCP access; SIGMOD 2027 acceptance — [GitHub README news](https://github.com/OpenDCAI/DataFlow)
- Scale/openness: 8,701 stars (highest of the frameworks checked), Apache-2.0; dataset `OpenDCAI/dataflow-instruct-10k` — [GitHub](https://github.com/OpenDCAI/DataFlow); [search summary of paper listing](https://huggingface.co/papers/2512.16676)
- Relevance: **Directly relevant to Evol** — the closest open precedent for "natural-language → executable data pipeline" with verification loop; Control (agent/MCP composition).
- Caveat: gains are on fairly classic SFT benchmarks; not yet shown for agentic environment generation.

**5. Distilabel** — Argilla (Hugging Face) | https://github.com/argilla-io/distilabel
- Provides: "framework for synthetic data and AI feedback" — generation + LLM-judge pipelines "based on verified research papers" — [GitHub README](https://github.com/argilla-io/distilabel)
- Scale/openness: 3,480 stars, Apache-2.0, pushed 2026-11-23 — [GitHub](https://github.com/argilla-io/distilabel)
- Caveat: README notice: "The original authors have moved on to other projects"; community maintainers now working on next release from `develop` — maintenance risk — [GitHub README](https://github.com/argilla-io/distilabel)

**6. IBM Data Prep Kit (DPK)** — IBM | https://github.com/data-prep-kit/data-prep-kit
- Provides: transforms for natural language, code and image; Python and Ray runtimes; Kubernetes jobs chained with Tekton; Parquet/ZIP/NDJSON/JSONL; targets pretraining, fine-tuning and RAG data — [GitHub README](https://github.com/data-prep-kit/data-prep-kit)
- Scale/openness: 973 stars, Apache-2.0, last push 2026-09-29 — [GitHub](https://github.com/data-prep-kit/data-prep-kit)
- Caveat: lower community traction; enterprise/RAG orientation.

**7. DataDreamer** — academic (UPenn-origin) | https://github.com/datadreamer-dev/DataDreamer
- Provides: "prompting, synthetic data generation, and training workflows," research-grade reproducibility — [GitHub README](https://github.com/datadreamer-dev/DataDreamer)
- Scale/openness: 1,127 stars, MIT; **last push 2025-02-02** — [GitHub](https://github.com/datadreamer-dev/DataDreamer)
- Caveat: effectively dormant as of Dec 2026; reference only.

#### Group 2 — Environment / task formats and hubs

**8. Harbor (+ Harbor Hub, adapters, registry)** — Laude Institute / Terminal-Bench team; GitHub org renamed `harbor-framework` | latest release v0.28.0 on 2026-12-04 (v0.27.0 2026-11-21, v0.26.0 2026-11-13) | https://github.com/harbor-framework/harbor
- Provides: framework to evaluate/optimize agents in containerized sandboxes; "official harness for Terminal-Bench-2.0"; "Generate rollouts for RL optimization"; agents such as Claude Code, OpenHands, Codex CLI; sandbox providers Daytona, Modal, LangSmith, Blaxel, Novita, Tensorlake, Runta, Sail (+ local Docker) — [GitHub README](https://github.com/harbor-framework/harbor); PyPI `harbor` 0.28.0 — [PyPI](https://pypi.org/project/harbor/)
- Adapters: `adapters/` holds **85 benchmark adapter packages** (88 entries minus 3 docs/CSV files) including swebench, swebenchpro, multi-swe-bench, osworld, gaia/gaia2, hle, tau3-bench, bfcl, theagentcompany, cybergym, livecodebench, reasoning-gym, mlgym-bench, spider2-dbt, etc. — [GitHub adapters dir](https://github.com/harbor-framework/harbor/tree/main/adapters) (counted via GitHub API). Older Terminal-Bench paper said "26 adapters" — [arXiv 2601.11868](https://arxiv.org/pdf/2601.11868)
- **Parity evidence**: `parity_summary.csv` has 296 rows covering 83 adapters, each recording source-harness vs Harbor-adapter scores (metric, model, agent, #tasks, PR link) — e.g., aa-lcr gpt-5-mini/codex 68 vs 68.7 — [parity_summary.csv](https://github.com/harbor-framework/harbor/blob/main/adapters/parity_summary.csv)
- Registry: legacy in-repo `registry.json` has 80 dataset-version entries / 75 unique dataset names / 51,625 task references, including third-party entries (scale-ai/swe-atlas-qna, scale-ai/swe-atlas-tw, termigen-environments, seta-env, swe-gen-js, openthoughts-tblite, terminal-bench-pro) — [registry.json](https://github.com/harbor-framework/harbor/blob/main/registry.json) (counted via raw file). Docs: "By default, Harbor uses Harbor Hub as the registry"; each entry = one dataset version; pin remote tasks to commit SHAs — [Harbor docs: Registries](https://docs.harborframework.com/datasets/registries)
- Harbor Hub page (fetched): terminal-bench/terminal-bench v4.0.0, 66 tasks, published Nov 3, 2026; Terminal-Bench 4.1 leaderboard with 67 entries, updated Nov 26, 2026 — [hub.harborframework.com](https://hub.harborframework.com)
- Openness/adoption: 7,793 stars, Apache-2.0 — [GitHub](https://github.com/harbor-framework/harbor). Integrated by SkyRL (official, 2026-02-17; `HarborGenerator`) — [SkyRL×Harbor post](https://novasky-ai.notion.site/skyrl-harbor); NeMo Gym v0.3.0 "Integrations with OpenEnv and Harbor" and v0.6.0 Terminus-2 agent "runs Harbor's terminal-command agent" — [NeMo Gym release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md); MiniMax Forge V2 (2026-12-04) task schemas natively support "Harbor, Uni-Agent, and AFlow" — [MiniMax Forge V2 blog](https://www.minimax.io/blog/forge-v2); OpenEnv blog lists "verifiers, harbor" as ecosystems it sits beneath — [HF blog](https://huggingface.co/blog/openenv-agentic-rl). HF 30-day downloads of Harbor-hosted Terminal-Bench mirrors (2026-09-01): ~37.8k (2.0), 14.6k (2.1), 13.3k (3.0) — [aipotluck (third-party)](https://www.aipotluck.org/org/laude-institute) (secondary)
- Relevance: **Eval** (85 adapted benchmarks with parity = ready-made benchmark-of-benchmarks substrate); **Control** (one CLI across sandboxes/agents); **Evol** (task format is the target format for synthesized tasks — e.g., Meta-Task, TermiGen, OT-Agent all emit Terminal-Bench/Harbor-format tasks).
- Caveats: total Harbor Hub dataset count not exposed on the pages fetched; registry.json may lag Hub; adapter parity is single-run for many rows.

**9. Prime Intellect verifiers + Environments Hub (+ prime-rl)** — Prime Intellect | https://github.com/PrimeIntellect-ai/verifiers
- Provides: verifiers = "library for creating environments to train and evaluate LLMs," integrated with prime-rl, Hosted Training, and the Environments Hub — [GitHub](https://github.com/PrimeIntellect-ai/verifiers); verifiers 0.3.0 added multi-agent support (Aug 2026) alongside prime-rl 0.8.0 — [Modal resource page (vendor)](https://modal.com/resources/best-environment-infrastructure-agentic-rl-frameworks); PyPI now at 0.5.0 — [PyPI](https://pypi.org/project/verifiers/). A third-party profile says "verifiers v1" (12 Jul 2026) splits environments into tasksets, harnesses and runtimes — [rl-list.com (secondary, unverified; conflicts with 0.x PyPI numbering)](https://www.rl-list.com/vendors/prime-intellect)
- Scale: homepage "start from 2,500+ community environments on the Hub" — [primeintellect.ai](https://www.primeintellect.ai/); an undated dashboard snapshot showed 1,922 — [Environments Hub dashboard](https://app.primeintellect.ai/dashboard/environments) (via search summary); "2,500+ open RL environments and 400+ contributors (June 2026)" and ">10,000 training jobs" in beta — [Modal page (vendor)](https://modal.com/resources/best-environment-infrastructure-agentic-rl-frameworks)
- Openness: verifiers 4,836 stars, MIT; prime-rl 2,293 stars, Apache-2.0 — [GitHub verifiers](https://github.com/PrimeIntellect-ai/verifiers), [GitHub prime-rl](https://github.com/PrimeIntellect-ai/prime-rl)
- Adoption: NeMo Gym v0.2.0 integrates "Prime Intellect Verifiers" — [NeMo Gym release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md); Prime is on the OpenEnv committee — [HF blog](https://huggingface.co/blog/openenv-agentic-rl)
- Relevance: Eval/Evol — largest community pool of verifiable environments to mine; Control — hosted training.
- Caveats: counts are self-reported; community environments vary widely in quality (no audit found).

**10. OpenEnv** — Meta-PyTorch + Hugging Face; now multi-org committee | launched Oct/Nov 2025; governance blog 2026-06-08 | https://huggingface.co/blog/openenv-agentic-rl
- Provides: standard to "standardize how environments are published, deployed, and consumed by agents": Gymnasium-style `reset()/step()/state()` on a client/server architecture over HTTP/WebSocket, Docker-packaged, MCP first-class; positions itself as "the deployment and interface layer underneath" verifiers/harbor rather than a competitor — [HF blog (2026-06-08)](https://huggingface.co/blog/openenv-agentic-rl)
- Governance: committee of Meta-PyTorch, Reflection, Unsloth, Modal, Prime Intellect, Nvidia, Mercor, Fleet AI, Microsoft, Hugging Face, RadixArk; supporters incl. PyTorch Foundation, vLLM, SkyRL, Lightning AI, Axolotl — [HF blog](https://huggingface.co/blog/openenv-agentic-rl); integrations work with TorchForge, verl, TRL, SkyRL — [InfoQ](https://infoq.com/news/2025/11/hugging-face-openenv/)
- Scale/openness: repo (now `openenv/OpenEnv`) 2,943 stars, BSD-3-Clause — [GitHub](https://github.com/meta-pytorch/OpenEnv); `openenv-core` 0.3.0 on PyPI — [PyPI](https://pypi.org/project/openenv-core/); the `openenv` HF org hosts 20 Spaces (HF API count; other users' environment Spaces not counted) — [HF openenv org](https://huggingface.co/openenv)
- Caveat: docs state it is experimental and APIs may change — [HF docs](https://huggingface.co/docs/openenv/index.md)
- Relevance: Control (uniform env API for orchestrating heterogeneous envs).

**11. NVIDIA NeMo Gym** — NVIDIA | v0.2.0 with Nemotron 3 Super, v0.3.0 with Nemotron 3 Ultra; PyPI 0.7.0 | https://docs.nvidia.com/nemo/gym/about/release-notes.md
- Provides: library for building/scaling RL environments; open-sources the RL environments + datasets used in Nemotron 3 training — [NeMo Gym release notes](https://docs.nvidia.com/nemo/gym/v0.3.0/about/release-notes); "NeMo-RL implements scalable RL training while NeMo-Gym provides collection of RL environments," whole post-training stack Apache 2.0 — [Nemotron 3 paper](https://arxiv.org/abs/2512.20856)
- Scale (by release): v0.2.0 "17 new training environments" + Aviary, Reasoning Gym, Verifiers integrations; v0.3.0 "70+ new environments" + OpenEnv and Harbor integrations; v0.5.0 "21 new environments across six domains"; v0.6.0 adds BixBench, GSM8K, HotpotQA and Harbor's Terminus-2 agent — [release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md)
- Openness: 1,395 stars, Apache-2.0; per-environment licenses — [GitHub](https://github.com/NVIDIA-NeMo/Gym), [PyPI](https://pypi.org/project/nemo-gym/)
- Evidence: Nemotron 3 "post-trained using multi-environment reinforcement learning" — [arXiv 2512.20856](https://arxiv.org/abs/2512.20856)
- Relevance: Control/Eval — de facto **aggregator** bridging verifiers, OpenEnv, Harbor, Aviary, Reasoning Gym.
- Caveat: "early development … evolving APIs" — [PyPI](https://pypi.org/project/nemo-gym/)

**12. SkyRL / SkyRL-Gym** — UC Berkeley NovaSky (repo now `skyrl-project/SkyRL`) | Harbor integration 2026-02-17 | https://github.com/NovaSky-AI/SkyRL
- Provides: RL training framework; SkyRL-Gym = "RL environments for LLMs implemented with the Gymnasium API" (math, code, search, text-to-SQL); `skyrl-gym` 0.3.0 on PyPI; Tinker API support — [PyPI skyrl-gym](https://pypi.org/project/skyrl-gym/), [GitHub](https://github.com/NovaSky-AI/SkyRL)
- Harbor split: "SkyRL handles the RL training, while Harbor handles agent execution, sandboxing, and verification" — [SkyRL×Harbor post](https://novasky-ai.notion.site/skyrl-harbor)
- Openness: 2,596 stars, Apache-2.0 — [GitHub](https://github.com/NovaSky-AI/SkyRL)
- Relevance: Control (trainer side of a Harbor-format task pool).

**13. Reasoning Gym** — open-thought community | arXiv 2025-05-30; NeurIPS 2025 D&B (spotlight) | https://arxiv.org/abs/2505.24760
- Provides: "over 100 data generators and verifiers" (algebra, arithmetic, geometry, graph theory, logic, games…), "virtually infinite training data with adjustable complexity," enabling "continuous evaluation across varying difficulty levels" — [arXiv](https://arxiv.org/abs/2505.24760)
- Openness/adoption: 1,558 stars, Apache-2.0, pushed 2026-11-30 — [GitHub](https://github.com/open-thought/reasoning-gym); integrated in NeMo Gym v0.2.0 — [release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md); Harbor adapter + registry entries `reasoning-gym-easy/hard` — [registry.json](https://github.com/harbor-framework/harbor/blob/main/registry.json)
- Relevance: **Evol** — canonical example of difficulty-controllable procedural task generation.
- Caveat: synthetic puzzles; limited realism.

**14. Agent Data Protocol (ADP)** — CMU NeuLab et al. | arXiv 2025-10-28 | https://arxiv.org/abs/2510.24702
- Provides: "light-weight representation language that serves as an 'interlingua' between agent datasets in diverse formats and unified agent training pipelines" (API/tool use, browsing, coding, SWE) — [arXiv](https://arxiv.org/abs/2510.24702); Pydantic schema; converters to OpenHands, SWE-agent, AgentLab formats — [GitHub README](https://github.com/neulab/agent-data-protocol)
- Scale/evidence: unified 13 existing agent datasets; SFT gives "average performance gain of ~20% over corresponding base models" — [arXiv](https://arxiv.org/abs/2510.24702)
- Openness: code and data released (HF `neulab/agent-data-collection`); repo 204 stars, no license field in GitHub API — [GitHub](https://github.com/neulab/agent-data-protocol)
- Relevance: Evol/Control — trajectory-level interchange format (complements Harbor's task-level format).

(OpenClaw-RL, listed by the caller under hubs too, is catalogued under Group 5.)

#### Group 3 — General post-training data recipes

**15. Tülu 3** — Ai2 | arXiv 2024-11-22 | https://arxiv.org/abs/2411.15124
- Provides: fully open SFT → DPO → RLVR recipe (introduced "Reinforcement Learning with Verifiable Rewards"), "multi-task evaluation scheme … with development and unseen evaluations," and "substantial decontamination of existing open datasets" — [arXiv](https://arxiv.org/abs/2411.15124)
- Scale/openness: `tulu-3-sft-mixture` = 939,343 rows, ODC-BY, 44.7k downloads/30d — [HF](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture); training code open-instruct 3,960 stars, Apache-2.0, still active — [GitHub](https://github.com/allenai/open-instruct)
- Evidence: Tülu 3 (Llama 3.1 base) surpasses Llama 3.1/Qwen 2.5/Mistral instruct and GPT-4o-mini/Claude 3.5 Haiku (authors' claim) — [arXiv](https://arxiv.org/abs/2411.15124); Olmo 3's Dolci suite keeps the same SFT → DPO → RL(VR) stage structure — [Olmo 3 paper](https://arxiv.org/pdf/2512.13961)
- Relevance: Eval (dev/unseen split + decontam protocol is a model for evaluating recipes).

**16. Olmo 3 / Olmo 3.1 + Dolci post-training suite** — Ai2 | arXiv 2025-12-15 | https://arxiv.org/abs/2512.13961
- Provides: "entire model flow … every stage, checkpoint, data point, and dependency"; flagship "Olmo 3 Think 32B … strongest fully-open thinking model" (authors' claim) — [arXiv](https://arxiv.org/abs/2512.13961). Dolci = Think SFT/DPO/RL (7B, 32B), Instruct SFT/DPO/RL, RL-Zero (math, code, IF, chat) — [Olmo 3 paper PDF](https://arxiv.org/pdf/2512.13961), [model card](https://huggingface.co/allenai/Olmo-3-7B-Instruct/blob/main/README.md)
- Scale (HF API): Dolci-Think-SFT-7B 2,268,178 rows (~36 GB parquet); Dolci-Instruct-SFT 2,152,112 rows (ODC-BY); Dolci-Think-RL-7B 102,014 prompts — [HF Dolci-Think-SFT-7B](https://huggingface.co/datasets/allenai/Dolci-Think-SFT-7B), [HF Dolci-Instruct-SFT](https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT), [HF Dolci-Think-RL-7B](https://huggingface.co/datasets/allenai/Dolci-Think-RL-7B). DPO ~150k pairs (secondary reproduction of OLMo table; unverified) — [arXiv 2601.10160](https://arxiv.org/pdf/2601.10160)
- Olmo 3.1: resumed RL on 32B Think "for an additional 21 days over the Dolci-Think-RL dataset" — [Ai2 blog](https://allenai.org/blog/olmo3)
- Relevance: Evol (stage-wise open data for every post-training stage incl. RL prompts).
- Caveat: Dolci-Think sets show no license in HF card metadata (check per-subset licenses).

**17. OpenThoughts 1–3 (OpenThoughts3-1.2M / OpenThinker3)** — OpenThoughts consortium (Stanford, UW, Berkeley, TRI, et al.) | arXiv 2506.04178; ICLR 2026 | https://arxiv.org/abs/2506.04178
- Construction: >1,000 ablation experiments over question sourcing, mixing, filtering, teacher choice, answer sampling; QwQ-32B annotations; 16× answers per question shown to be an effective way to scale a source — [arXiv/HF card](https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M)
- Scale: 1.2M (850k math, 250k code, 100k science), Apache-2.0, 64k downloads/30d — [HF](https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M)
- Evidence: OpenThinker3-7B: 53% AIME25, 51% LCB 06/24–01/25, 54% GPQA-D — [HF card](https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M); reused by SmolLM3 mid-training — [SmolLM3 blog](https://huggingface.co/blog/smollm3); ICLR 2026 poster — [ICLR](https://www.iclr.cc/virtual/2026/poster/10011246)
- Relevance: Eval of data (ablation-at-fixed-size methodology).

**18. OpenThoughts-Agent (OT-Agent)** — OpenThoughts consortium | arXiv 2026-06-23 | https://arxiv.org/abs/2606.24855
- Construction: "fully open data curation pipeline," ">100 controlled ablation experiments" on each stage; key finding: task sources and diversity matter most — [arXiv](https://arxiv.org/abs/2606.24855). Informal lessons from a team member: stronger models not necessarily better teachers; best teacher for Qwen3 was GLM-4.7-AWQ with Terminus-2 harness; synthetic rewriting/task augmentation gave no significant benefit — [Digg post (secondary)](https://digg.com/ai/hyr0sbxi)
- Scale: 100K SFT set (HF card shows 94,334 rows), scaling ladder 316 → 1K → 3.16K → 10K → 31.6K → 100K; rows = task + multi-turn trajectory; Apache-2.0 — [HF OT-Agent-SFT-100K](https://huggingface.co/datasets/open-thoughts/OpenThoughts-Agent-SFT-100K)
- Evidence: Qwen3-32B fine-tune averages 44.8% over seven agentic benchmarks vs Nemotron-Terminal-32B 40.9%; "outperforming alternative open datasets at every training set size in compute-controlled comparisons" — [arXiv](https://arxiv.org/abs/2606.24855); `openthoughts-tblite` registered in Harbor — [registry.json](https://github.com/harbor-framework/harbor/blob/main/registry.json)
- Openness: repo 316 stars, Apache-2.0 — [GitHub](https://github.com/open-thoughts/OpenThoughts-Agent)
- Relevance: **Evol** — the most complete open recipe for agentic task/trajectory data with ablation evidence.

**19. Llama-Nemotron / Nemotron post-training datasets (v1, v2, v3)** — NVIDIA | 2025–2026 | https://huggingface.co/datasets/nvidia/Llama-Nemotron-Post-Training-Dataset
- Scale: Llama-Nemotron set "roughly 30M samples" (math ~19.8M, code ~9.6M) — [NVIDIA blog](https://developer.nvidia.com/blog/build-custom-reasoning-models-with-advanced-open-post-training-datasets); mostly CC-BY-4.0 with small ODC-BY (WildChat) and CC-BY-SA (StackOverflow) subsets — [HF card](https://www.huggingface.co/datasets/nvidia/Llama-Nemotron-Post-Training-Dataset/blob/main/README.md?code=true); Nemotron-Post-Training-Dataset-v2 CC-BY-4.0, 21k downloads/30d (row count not exposed) — [HF](https://huggingface.co/datasets/nvidia/Nemotron-Post-Training-Dataset-v2); "Nemotron-post-training 3.0: 13-million-sample corpus for SFT and RL" — [NVIDIA blog (via search)](https://developer.nvidia.com/blog/inside-nvidia-nemotron-3-techniques-tools-and-data-that-make-it-efficient-and-accurate); NVIDIA states collections total "12T+ pretraining tokens and 60M+ post-training samples" — [NVIDIA Nemotron page](https://developer.nvidia.com/nemotron)
- Adoption: subset used in SmolLM3 reasoning mid-training — [SmolLM3 blog](https://huggingface.co/blog/smollm3); described in 2026 literature as the largest open post-training corpus (>40M samples) — [arXiv 2605.28146 (via search)](https://arxiv.org/pdf/2605.28146)
- Caveat: sample counts vary across NVIDIA sources (30M, 40M+, 60M+); models trained on Llama-Nemotron data may inherit Llama community license terms — [HF card](https://www.huggingface.co/datasets/nvidia/Llama-Nemotron-Post-Training-Dataset/blob/main/README.md?code=true)

**20. SmolLM3 / SmolTalk2** — Hugging Face | July 2025 | https://huggingface.co/blog/smollm3
- Construction: 11.2T-token three-stage pretraining; "mid-training" = long-context (+100B tokens) and reasoning (35B tokens from OpenThoughts3-1.2M + Llama-Nemotron-Post-Training v1.1 subset, 4 epochs ≈140B tokens); nanotron configs with exact data weights published — [SmolLM3 blog](https://huggingface.co/blog/smollm3)
- Scale: `smoltalk2` 5,226,780 rows (~56 GB parquet), 77.6k downloads/30d — [HF](https://huggingface.co/datasets/HuggingFaceTB/smoltalk2); "37.5B unique tokens" for post-training (secondary, unverified) — [arXiv 2602.15829](https://arxiv.org/pdf/2602.15829)
- Relevance: example of fully documented small-model blueprint (data weights per stage).

**21. Magpie** — UW / Allen AI | arXiv 2024-06-12 | https://arxiv.org/abs/2406.08464
- Method: feed an aligned model only the left-side chat template up to the user slot so it auto-generates user queries; 4M instructions + responses from Llama-3-Instruct, filtered to 300K — [arXiv](https://arxiv.org/abs/2406.08464)
- Evidence: Magpie-only SFT on Llama-3-8B-Base comparable to official Llama-3-8B-Instruct on some tasks and above UltraFeedback-DPO baselines on AlpacaEval/ArenaHard/WildBench — [arXiv](https://arxiv.org/abs/2406.08464)
- Openness: Magpie-Pro-300K-Filtered (llama3 license) — [HF](https://huggingface.co/datasets/Magpie-Align/Magpie-Pro-300K-Filtered); code MIT, 905 stars, last push 2025-03 — [GitHub](https://github.com/magpie-align/magpie)
- Relevance: Evol — seedless prompt generation primitive.
- Caveat: inherits source-model license; older (2024) but still a standard technique.

**22. SYNTHETIC-1 / SYNTHETIC-2** — Prime Intellect | Feb 2025 / Jul 2025 | https://primeintellect.ai/blog/synthetic-2-release
- Construction: SYNTHETIC-1 = 2M DeepSeek-R1 responses verified with task-specific verifiers — [blog](https://primeintellect.ai/blog/synthetic-1-release); SYNTHETIC-2 = "four million verified reasoning traces" from DeepSeek-R1-0528 via decentralized peer-to-peer inference — [blog](https://primeintellect.ai/blog/synthetic-2), [release](https://primeintellect.ai/blog/synthetic-2-release); SFT-verified split keeps responses with reward 1 (binary) or >0.7 (non-binary); RL split carries difficulty annotations from Qwen3-32B, Qwen3-4B and R1-0528-Qwen3-8B pass rates — [HF card](https://huggingface.co/datasets/PrimeIntellect/SYNTHETIC-2/blob/main/README.md), [HF collection](https://huggingface.co/collections/PrimeIntellect/synthetic-2)
- Openness: Apache-2.0 — [HF](https://huggingface.co/datasets/PrimeIntellect/SYNTHETIC-2)
- Caveat: card metadata (~354k examples) vs "4M traces" — counting unit unclear.
- Relevance: Evol — model-pass-rate difficulty tagging is directly reusable for difficulty control.

**23. Rufus-Air (2026 open recipe)** — arXiv 2609.29421 (Sep 2026) | https://arxiv.org/abs/2609.29421
- Eight serial stages on GLM-4.5-Air-Base (106B-A12B): SFT → Reasoning RL → Coding RL → IF RL → General Agent → Coding Agent → Search Agent → RLHF; public data, no new human annotation or in-house distillation teacher; findings: diverse SFT sets the floor, "difficulty filtering keeps RL prompts within a productive learning range," "reward reliability provides a practical principle for ordering stages" — [arXiv](https://arxiv.org/abs/2609.29421)
- Relevance: Control (stage-ordering principle), Evol (difficulty filtering).
- Caveat: licenses/repo not checked.

**24. NVIDIA open IMO-2026 recipe** — arXiv 2609.10712 (Sep 2026) | https://arxiv.org/abs/2609.10712
- SFT+RL specialists from Nemotron 3 Ultra + generate/verify/refine test-time pipeline; scored 30/42 at IMO 2026 (gold threshold); releases checkpoints and (per search summary) SFT corpus, RL problem set, benchmark under CC BY 4.0 — [arXiv](https://arxiv.org/abs/2609.10712)
- Relevance: domain recipe, listed as evidence that frontier-level 2026 recipes are being released with data.

#### Group 4 — Pretraining corpora (brief) and data-quality evaluation suites

**25. FineWeb / FineWeb-Edu / FineWeb2** — Hugging Face
- FineWeb: "more than 18.5T tokens (originally 15T tokens)," 52.45B rows, ODC-BY, 438k downloads/30d — [HF](https://huggingface.co/datasets/HuggingFaceFW/fineweb). FineWeb-Edu: 1.3T tokens (plus 5.4T in score-2 variant), ODC-BY, 564k downloads/30d — [HF](https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu)
- FineWeb2: pipeline "automatically adapted to support any language," ablated on nine languages with eval tasks "chosen through a novel selection process based on measurable criteria," plus dedup-count/quality rebalancing; >1000 languages, ~100 CC snapshots, 20 TB / 5B documents (HF: 5,021,446,423 rows) — [arXiv 2506.20920](https://arxiv.org/abs/2506.20920), [HF](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2)

**26. DCLM (DataComp-LM)** — multi-institution | arXiv 2024-06-17 | https://arxiv.org/abs/2406.11794
- A *testbed*: 240T-token CC pool, fixed OpenLM recipes, 53 downstream evals, scales 412M–7B; finding "model-based filtering is key"; DCLM-Baseline 7B → 64% MMLU with 2.6T tokens — [arXiv](https://arxiv.org/abs/2406.11794); CC-BY-4.0 — [HF](https://huggingface.co/datasets/mlfoundations/dclm-baseline-1.0)

**27. Nemotron-CC (and 2026 successors)** — NVIDIA | arXiv 2024-12-03 | https://arxiv.org/abs/2412.02595
- Classifier ensembling + synthetic rephrasing + fewer heuristic filters; 6.3T tokens with 4× more unique real tokens than DCLM; HQ subset +5.6 MMLU over DCLM at 1T tokens (8B) — [arXiv](https://arxiv.org/abs/2412.02595). Nemotron 3 adds Nemotron-CC-v2.1 (2.5T new English tokens) and Nemotron-CC-Code-v1 (428B tokens) — [Nemotron 3 Nano report](https://arxiv.org/html/2512.20848v1); NVIDIA pledges to release >10T tokens of datasets — [Nemotron 3 white paper](https://research.nvidia.com/labs/nemotron/files/NVIDIA-Nemotron-3-White-Paper.pdf)

**28. Dolma / Dolma 3** — Ai2 | https://arxiv.org/abs/2402.00159
- Dolma: 3T-token English corpus + open curation toolkit — [arXiv](https://arxiv.org/abs/2402.00159); Dolma 3 mix (Olmo 3) "~6 trillion tokens" — [HF dolma3_mix-6T-1025-7B](https://huggingface.co/datasets/allenai/dolma3_mix-6T-1025-7B); toolkit repo 1,570 stars — [GitHub](https://github.com/allenai/dolma)

**29. MegaMath** — LLM360 | arXiv 2025-04-03 | https://arxiv.org/abs/2504.02807
- Math-optimized CC re-extraction + fastText filtering, math code recalled from Stack-v2, synthetic QA/code/interleaved; 371B tokens, "validating their effectiveness through extensive ablations" — [arXiv](https://arxiv.org/abs/2504.02807)

**30. The Stack v2** — BigCode / Software Heritage | arXiv 2024-02-29 | https://arxiv.org/abs/2402.19173
- 619 programming languages from SWH archive + PRs, Kaggle notebooks, docs; 4× StarCoder-1 data; StarCoder2 trained on 3.3–4.3T tokens; releases SWHIDs for transparency — [arXiv](https://arxiv.org/abs/2402.19173); HF license "other" (gated terms) — [HF](https://huggingface.co/datasets/bigcode/the-stack-v2)

**31. DataDecide** — Ai2 | arXiv 2025-04-15; ICML 2025 | https://arxiv.org/abs/2504.11393
- 25 corpora × up to 100B tokens × models up to 1B × 3 seeds; ranking at 150M predicts best 1B dataset "~80% of comparisons correct"; no scaling-law method among 8 baselines beat single-scale ranking on the compute-decision frontier; continuous likelihood proxies make MMLU/ARC/HellaSwag/MBPP/HumanEval ">80% predictable … with just 0.01% of the compute" — [arXiv](https://arxiv.org/abs/2504.11393)

**32. open-sci-ref (0.01 → 0.02)** — LAION / Open-Ψ / OpenEuroLLM | arXiv 2509.09009 (v5) | https://arxiv.org/abs/2509.09009
- Reference baselines at 0.13B–1.7B on nine reference datasets, up to 1T tokens, one fixed documented recipe, compared on a common compute axis; Nemotron-CC-HQ strongest (1.7B on 1T tokens matches SmolLM2-1.7B with ~11× less compute); warns that "data ranking should be evaluated through multi-scale reference trajectories rather than single proxy runs" (permissive MixtureVitae changes rank with scale) — [arXiv](https://arxiv.org/abs/2509.09009)

#### Group 5 — Data flywheel systems (failures / live usage / traces → new tasks)

**33. MiniMax-M4 MSynth + Mill [closed]** — MiniMax | M4 report early Dec 2026 | https://github.com/MiniMax-AI/MiniMax-M4
- Primary (verified): M4 = open-weight (weights "soon"), 2.74T total / 66B active MoE, 1M context; "scale-out-then-scale-in" RL: specialists trained in parallel then merged via multi-teacher on-policy distillation (MOPD) — [GitHub README](https://github.com/MiniMax-AI/MiniMax-M4); RL used "the equivalent of 20% of pre-training compute," specialists "across 28 distinct domains," early M4 versions participated in "RL data construction and continuous iteration" (~15% of R&D compute) — [M4 blog](https://minimax.io/blog/m4); Forge V2 task definitions are declarative (queries, harness recipes, sandbox images, grading logic, budgets), native Harbor/Uni-Agent/AFlow schema support, "millions of sandboxes in daily production" — [Forge V2 blog (2026-12-04)](https://www.minimax.io/blog/forge-v2)
- Secondary only (unverified — technical report PDF, 15 MB, could not be fetched): MSynth generates RL tasks from real code repos, historical PRs and online model failures, can target weaknesses; four agentic domains (Coding, Cowork, Computer Use, Cybersecurity) standardized as (Query, World, Verifier) triplets with hidden tests/rubrics; **Mill** polishes every task, targeting "wrong answers that pass and right answers marked wrong" — [choco9966 tech-report tracker issue](https://github.com/choco9966/Awesome-LLM-Technical-Reports/issues/15), [XiaoHu.AI](https://xiaohu.ai/en/article/minimax-m4-tech-report/), [BestHub](https://www.besthub.dev/articles/minimax-m4-3t-moe-model-scales-rl-to-50-pretraining-compute-on-domestic-chips-7ce5247d0894)
- Relevance: **Evol reference architecture** (targeted channels + verifier refinement); closed data.

**34. Benchmark Factory** — Meta Platforms (all authors) | arXiv 2026-11-13 (cs.SE) | https://arxiv.org/abs/2611.18890
- Method: LLM meta-agent writes sourcing queries over landed production code changes, runs models of known relative strength, diagnoses failures, repairs queries/prompts/graders until candidates pass "label-free quality anchors"; holdout never drives repair — [arXiv abstract](https://arxiv.org/abs/2611.18890)
- Anchors: (1) capability ordering (higher-tier model beats lower-tier by margin δ), (2) difficulty band (all pass rates in an informative range), (3) low run-to-run variance (when repeats exist); plus source-specific anchors (e.g., precision/recall floors for a code-review judge) — [arXiv HTML](https://arxiv.org/html/2611.18890)
- Scale/results: five accepted cohort benchmarks (~590 tasks across hill-climb/holdout); rater scores 2.3 (task) / 2.6 (grader) on 1–3 scale; Opus 4.7 high vs low effort 60.6% vs 54.4% (p=0.002); GPT-5.5 vs GPT-5.4 65.8% vs 60.5% (p=0.004); 9/10 cohort comparisons in expected direction; trivial benchmark and five broken graders failed the anchors; shuffled-label null passes ≤1.4% — [arXiv](https://arxiv.org/abs/2611.18890), [HTML](https://arxiv.org/html/2611.18890)
- Openness: "The benchmarks contain internal code and cannot be released" — [arXiv HTML](https://arxiv.org/html/2611.18890)
- Relevance: **Eval + Evol** — the anchors are a ready-made acceptance test for auto-generated benchmarks. Note name collision with unrelated "LLM-Powered Benchmark Factory" (BenchMaker, ACL 2026, arXiv 2502.01683).

**35. SWE-rebench → SWE-rebench V2** — Nebius | v1 arXiv 2505.20411 (NeurIPS 2025 D&B); V2 arXiv 2026-02-27 | https://arxiv.org/abs/2602.23866
- v1: four-stage automated pipeline (collect → setup instructions → execution-based install check → quality assessment); 21,000+ Python tasks; continuously updated decontaminated leaderboard; argues some SWE-bench Verified scores may be contamination-inflated — [arXiv 2505.20411](https://arxiv.org/abs/2505.20411)
- V2: language-agnostic; interactive setup agent synthesizes install/test procedures; "ensemble of LLM judges, validated against human-verified SWE-bench annotations" filters unsound instances; 32,079 tasks / 20 languages / 3,617 repos with pre-built images + 120,000+ additional tasks; instance-level confounder flags (overly restrictive tests, underspecified descriptions) — [arXiv](https://arxiv.org/abs/2602.23866)
- Openness/adoption: HF `nebius/SWE-rebench-V2` 32,079 rows, CC-BY-4.0, 95.3k downloads/30d — [HF](https://huggingface.co/datasets/nebius/SWE-rebench-V2); tooling MIT, 97 stars — [GitHub](https://github.com/SWE-rebench/SWE-rebench-V2)
- Relevance: Evol/Eval — template for continuous-refresh, time-split decontaminated task mining.

**36. Terminal-Universe** — arXiv 2026-09-03 | https://arxiv.org/abs/2609.04148
- Method: replay file operations in recorded agent trajectories to restore pre-modification workspace; completion agent fills missing files/deps; reconstruct original intent task + synthesize new ones; scale breadth (cross-workspace queries via dependency mining) and depth (multi-round sessions via user agent) — [arXiv](https://arxiv.org/abs/2609.04148)
- Scale/evidence: 37.3k task-sufficient environments from public trajectories; SFT of Qwen3.5-27B: +11.9 on Terminal-Bench 2.1 (single-round), +13.8 on EvoCode-Bench v2 MT@4 — [arXiv](https://arxiv.org/abs/2609.04148)
- Related open terminal-task synthesis cluster (all 2026): TermiGen (multi-agent refinement to valid tasks + Docker; generator–critic for error-recovery trajectories) — [arXiv 2602.07274](https://arxiv.org/abs/2602.07274); SkillSynth (scenario-mediated skill graph for trajectory diversity) — [arXiv 2604.25727](https://arxiv.org/abs/2604.25727); Terminal-World (agent skills as synthesis primitive co-deriving instruction, env, teacher trajectory; 5,723 envs per search summary) — [arXiv 2605.20876](https://arxiv.org/abs/2605.20876); CLI-Universe (capability-taxonomy sampling + evidence-guided deep research + Dockerized multi-stage verification) — [arXiv 2606.22883](https://arxiv.org/abs/2606.22883); Meta-Task ("redefines terminal task synthesis as a Terminal-Bench-format task itself") — [arXiv 2607.27929](https://arxiv.org/abs/2607.27929). TermiGen environments are registered in Harbor (`termigen-environments`) — [registry.json](https://github.com/harbor-framework/harbor/blob/main/registry.json)
- Relevance: **Evol** — trajectories-to-environments is the most direct open "flywheel from traces."

**37. OpenClaw-RL** — Princeton-led (Gen-Verse) | arXiv 2026-03-10 | https://arxiv.org/abs/2603.10165
- Method: recovers "next-state signals" (user reply, tool output, terminal/GUI change) as online learning signal; server-client RL (policy behind an inference API, user terminals stream interactions over HTTP); extracts evaluative and directive signals asynchronously; hybrid RL objective; overlap-guided hint selection + log-prob-difference clip; unifies terminal, GUI, SWE and tool-call settings — [arXiv](https://arxiv.org/abs/2603.10165); PRM converts conversational reactions into binary rewards by majority vote; supports local GPU and Tinker — [GitHub README (via search)](https://github.com/Gen-Verse/OpenClaw-RL)
- Openness/adoption: 5,752 stars, Apache-2.0, last push 2026-05-23 — [GitHub](https://github.com/Gen-Verse/OpenClaw-RL); independent of the OpenClaw platform team — [The Decoder](https://the-decoder.com/?p=33260)
- Relevance: Evol/Control — open reference for live-usage → training signal.
- Caveat: reported gains (e.g., style adaptation within 24–36 interactions) are small-scale demos (secondary summary).

**38. NVIDIA Data Flywheel Foundational Blueprint** — NVIDIA | **deprecated Apr 2026** | https://github.com/NVIDIA-AI-Blueprints/data-flywheel
- Method: production prompt/response logs → group by task → dedup → "class-aware stratified splitting" into eval and fine-tuning sets → automated fine-tune/eval loop across NIMs via NeMo Customizer/Evaluator; claims "reduce inference costs by up to 98.6%" in internal tests (vendor claim) — [GitHub README](https://github.com/NVIDIA-AI-Blueprints/data-flywheel)
- Openness: Apache-2.0, 235 stars — [GitHub](https://github.com/NVIDIA-AI-Blueprints/data-flywheel)
- Relevance: Control — reference loop design (log schema, experiment orchestration) though aimed at distillation/cost, not difficulty-controlled task generation.

#### Group 6 — Surveys and meta-resources (entry points)

**39. "Agentic Environment Engineering for LLMs" survey** — Jiachun Li + 14 co-authors | arXiv 2026-06-10 | https://arxiv.org/abs/2606.12191 — lifecycle view (modeling, synthesis, evaluation, application); eight attributes × eight domains; symbolic vs neural synthesis; agent evolution pathways (memory-, orchestration-, trajectory-, exploration-centric); environment-evolution paradigms neural-/difficulty-/scaling-driven; future: Environment-as-a-Service — [arXiv](https://arxiv.org/abs/2606.12191). Companion: NeurIPS 2026 "Agent Environments: A Survey of Synthesis and Verification" (listing only seen) — [NeurIPS](https://neurips.cc/virtual/2026/173071)

**40. Contamination / data surveys** — Benchmark Data Contamination survey — [arXiv 2406.04244](https://arxiv.org/abs/2406.04244); contamination-detection methods survey (with LLMSanitize library) — [arXiv 2404.00699](https://arxiv.org/abs/2404.00699); static→dynamic benchmarking against contamination, proposes design principles for dynamic benchmarks — [arXiv 2502.17521](https://arxiv.org/abs/2502.17521); data-selection survey — [arXiv 2402.16827](https://arxiv.org/abs/2402.16827); synthetic-data generation/curation/evaluation survey — [arXiv 2406.15126](https://arxiv.org/abs/2406.15126)

**41. Awesome-lists / vendor roundups** — Awesome-LLM-Synthetic-Data (1,553 stars, last push 2025-06) — [GitHub](https://github.com/wasiahmad/Awesome-LLM-Synthetic-Data); LLM-Synthetic-Data (493 stars, active 2026-11) — [GitHub](https://github.com/pengr/LLM-Synthetic-Data); Awesome-LLMs-Datasets (1,487 stars) — [GitHub](https://github.com/lmmlzn/Awesome-LLMs-Datasets); Modal "best RL environment infrastructure" series (vendor-authored; each ranks Modal first; claims 3B sandboxes run as of Oct 2026) — [Modal resources](https://modal.com/resources/best-environment-infrastructure-agentic-rl-frameworks); other landscape posts not read: [DEV Community](https://dev.to/lukeo/the-rl-environment-platform-landscape-in-2026-3j5g), [Patronus](https://www.patronus.ai/resources/rl-environment-companies)

### Inferences
- For a root-level **Eval** (benchmark-of-benchmarks), Harbor already offers 85 adapters with recorded parity runs; the cheapest path is to ingest Harbor datasets and treat parity_summary.csv as a fidelity audit trail, then add OpenEnv/verifiers-native environments via NeMo Gym-style bridges.
- For **Evol**, the open building blocks map cleanly onto MiniMax's closed design: sources (SWE-rebench V2 PR mining, Terminal-Universe trajectory recovery, OpenClaw-RL live signals) → task packaging (Harbor/Terminal-Bench format = Query+World+Verifier) → verifier refinement (no open "Mill" equivalent found; SWE-rebench V2's LLM-judge ensemble + confounder flags is the nearest) → acceptance (Benchmark Factory anchors) → difficulty control (Reasoning Gym knobs; SYNTHETIC-2 / Rufus-Air pass-rate filtering).
- For pipeline authoring in **Control/Evol**, DataFlow-Agent/DataFlow-Harness is the only mature open system that composes data pipelines from natural language with iterative verification; DataTrove/NeMo Curator/Data-Juicer are execution engines rather than planners.
- Ablation density (OpenThoughts >1,000; OT-Agent >100; DataDecide 25 corpora × scales × seeds) has become the de facto evidence standard for claiming a data recipe is "good."

### Gaps
- MSynth/Mill internals (task counts, channel definitions, Mill error rates) — only secondary summaries; the 15 MB technical-report PDF exceeded the fetch limit, and downloading it was not attempted.
- Harbor Hub total dataset count — Hub page fetch surfaced only terminal-bench; counts above come from the in-repo legacy registry.json and adapters dir.
- OpenEnv environment count on the HF Hub beyond the 20 Spaces under the `openenv` org.
- Sizes of Nemotron-Post-Training-Dataset-v2/v3 and Dolci DPO sets not confirmed on primary pages; SmolTalk2 token count secondary.
- Web-search budget ran out before checking: newer 2026 fully open recipes beyond Rufus-Air/OT-Agent (e.g., any Olmo/Tülu successor), other Gymnasium-style agent gyms (AgentGym, R2E-Gym, SWE-Gym, etc.), dedicated awesome-lists of RL environments, and 2026 contamination surveys.

---

## KQ2. Which frameworks/hubs are becoming de-facto standards in late 2026?

### Takeaway
Harbor's task format/harness is the closest thing to a cross-ecosystem standard for agentic tasks (adopted by SkyRL, NeMo Gym, MiniMax Forge V2, OpenThoughts-Agent, and third-party dataset publishers), with Prime's verifiers/Environments Hub dominant by environment count and OpenEnv emerging as the governance-backed interface layer beneath both; NeMo Gym is the main aggregator. On the data-processing side there is no single standard: DataTrove (FineWeb lineage), NeMo Curator (GPU), Data-Juicer and DataFlow (highest stars; agentic composition) coexist.

### Cited Findings
- Harbor: official TB 2.0 harness; 7,793 stars; release cadence ~weekly-to-biweekly (v0.26 → v0.28 between 2026-11-13 and 2026-12-04) — [GitHub](https://github.com/harbor-framework/harbor); 85 adapters — [adapters dir](https://github.com/harbor-framework/harbor/tree/main/adapters); third-party datasets (Scale AI SWE-Atlas, TermiGen, SETA, OT-Agent tblite) in registry — [registry.json](https://github.com/harbor-framework/harbor/blob/main/registry.json)
- Cross-hub Harbor support: SkyRL official integration (Feb 2026) — [SkyRL×Harbor](https://novasky-ai.notion.site/skyrl-harbor); NeMo Gym v0.3.0 OpenEnv+Harbor integrations — [release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md); MiniMax Forge V2 native Harbor schema — [Forge V2](https://www.minimax.io/blog/forge-v2); OpenEnv explicitly supports consuming "verifiers, harbor, and others" — [HF blog](https://huggingface.co/blog/openenv-agentic-rl). No evidence found that Prime's Environments Hub natively imports Harbor tasks (Prime homepage mentions neither Harbor nor OpenEnv) — [primeintellect.ai](https://www.primeintellect.ai/)
- Terminal-task synthesis papers increasingly target Terminal-Bench/Harbor format (Meta-Task frames synthesis as a "Terminal-Bench-format task") — [arXiv 2607.27929](https://arxiv.org/abs/2607.27929); Terminal-Universe evaluates on Terminal-Bench 2.1 — [arXiv 2609.04148](https://arxiv.org/abs/2609.04148)
- Prime: 2,500+ community environments, 400+ contributors (June 2026) — [primeintellect.ai](https://www.primeintellect.ai/), [Modal page](https://modal.com/resources/best-environment-infrastructure-agentic-rl-frameworks)
- OpenEnv: committee of 11 orgs incl. Meta-PyTorch, HF, NVIDIA, Prime, Microsoft, Modal, Unsloth — [HF blog](https://huggingface.co/blog/openenv-agentic-rl); but self-described experimental — [HF docs](https://huggingface.co/docs/openenv/index.md); Modal's vendor review says no framework is "the" standard and OpenEnv "improves portability" without eliminating provider-specific config — [Modal page](https://modal.com/resources/best-environment-infrastructure-agentic-rl-frameworks)
- NeMo Gym integrates Aviary, Reasoning Gym, Verifiers (v0.2.0), OpenEnv and Harbor (v0.3.0) — [release notes](https://docs.nvidia.com/nemo/gym/about/release-notes.md)
- Data-processing traction (stars, 2026-12): DataFlow 8,701; Data-Juicer 7,304; Distilabel 3,480; DataTrove 3,448; NeMo Curator 1,885; DataDreamer 1,127 (dormant since 2025-02); Data Prep Kit 973 — GitHub API on each repo ([DataFlow](https://github.com/OpenDCAI/DataFlow), [Data-Juicer](https://github.com/datajuicer/data-juicer), [Distilabel](https://github.com/argilla-io/distilabel), [DataTrove](https://github.com/huggingface/datatrove), [Curator](https://github.com/NVIDIA-NeMo/Curator), [DataDreamer](https://github.com/datadreamer-dev/DataDreamer), [DPK](https://github.com/data-prep-kit/data-prep-kit))
- Trajectory-format standardization: ADP unifies 13 agent datasets — [arXiv 2510.24702](https://arxiv.org/abs/2510.24702)

### Inferences
- A practical "standards stack" in late 2026: Harbor task format + registry (what a task is) → OpenEnv/verifiers (how an env is served/scored) → NeMo Gym/SkyRL/prime-rl (how it is trained on) → ADP (how trajectories are exchanged). Building the root system to emit/ingest Harbor tasks maximizes interoperability.
- Stars are a weak adoption proxy; the stronger signal for Harbor is integration by independent trainers and a frontier lab (MiniMax).

### Gaps
- No neutral adoption census (e.g., which 2026 frontier/open model reports used which env standard) was found; Modal/Patronus roundups are vendor-authored.
- Whether Prime's Hub or HF Hub can host Harbor tasks natively was not confirmed.

---

## KQ3. How can the quality of a data pipeline or dataset (not just a benchmark) be evaluated?

### Takeaway
Five families of methods are established: (1) small-scale controlled training ablations with fixed recipes and multi-scale reference baselines (DCLM, DataDecide, open-sci-ref, FineWeb2, OpenThoughts/OT-Agent); (2) compute-/size-controlled downstream comparisons against alternative open datasets (scaling ladders); (3) decontamination plus dev/unseen evaluation splits and time-split freshness (Tülu 3, SWE-rebench); (4) task/environment-level validity checks — harness parity, LLM-judge ensembles validated on human labels, model-pass-rate difficulty bands, label-free anchors with null-model tests (Harbor, SWE-rebench V2, SYNTHETIC-2, Benchmark Factory, MiniMax Mill); and (5) external adoption/reuse by other model releases.

### Cited Findings
- Small-scale proxies: 150M-model rankings predict best 1B dataset ~80% of the time; continuous likelihood metrics give >80% predictability at 0.01% compute — [DataDecide](https://arxiv.org/abs/2504.11393). DCLM fixes recipe/evals (53 tasks) at 412M–7B so only data varies — [DCLM](https://arxiv.org/abs/2406.11794). open-sci-ref places runs on a common compute axis and warns single proxy runs/slopes mislead; dataset ranks can change with scale — [open-sci-ref](https://arxiv.org/abs/2509.09009). FineWeb2 selects evaluation tasks "through a novel selection process based on measurable criteria" before ablating — [FineWeb2](https://arxiv.org/abs/2506.20920). MegaMath validates each source "through extensive ablations" — [MegaMath](https://arxiv.org/abs/2504.02807)
- Post-training ablation programs: >1,000 ablations (OpenThoughts) — [HF card](https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M); >100 controlled ablations and "compute-controlled comparisons" at every training-set size (OT-Agent) — [arXiv 2606.24855](https://arxiv.org/abs/2606.24855); same-base fine-tune comparison across public datasets (Magpie) — [arXiv 2406.08464](https://arxiv.org/abs/2406.08464); 10K DataFlow set vs 1M Infinity-Instruct — [arXiv 2512.16676](https://arxiv.org/abs/2512.16676); stagewise results + difficulty filtering (Rufus-Air) — [arXiv 2609.29421](https://arxiv.org/abs/2609.29421)
- Decontamination & held-out design: Tülu 3 dev vs unseen evals and decontamination of open datasets — [arXiv 2411.15124](https://arxiv.org/abs/2411.15124); SWE-rebench time-fresh tasks for contamination-free leaderboard — [arXiv 2505.20411](https://arxiv.org/abs/2505.20411); surveys on detection and dynamic benchmarks — [arXiv 2404.00699](https://arxiv.org/abs/2404.00699), [arXiv 2502.17521](https://arxiv.org/abs/2502.17521)
- Task/env validity: Harbor parity records (296 rows, 83 adapters) comparing original vs adapted harness scores — [parity_summary.csv](https://github.com/harbor-framework/harbor/blob/main/adapters/parity_summary.csv); SWE-rebench V2 LLM-judge ensemble validated against human-verified SWE-bench annotations + confounder flags — [arXiv 2602.23866](https://arxiv.org/abs/2602.23866); SYNTHETIC-2 reward thresholds and multi-model difficulty annotations — [HF card](https://huggingface.co/datasets/PrimeIntellect/SYNTHETIC-2/blob/main/README.md); Benchmark Factory capability-ordering/difficulty-band/variance anchors, shuffled-label null (≤1.4% false pass), detection of trivial benchmark and five broken graders — [arXiv 2611.18890](https://arxiv.org/abs/2611.18890); Mill targets false-pass and false-fail verifiers (secondary) — [choco9966 issue](https://github.com/choco9966/Awesome-LLM-Technical-Reports/issues/15)
- Reuse as evidence: OpenThoughts3 and Llama-Nemotron data reused in SmolLM3 mid-training — [SmolLM3 blog](https://huggingface.co/blog/smollm3); Nemotron-CC-HQ ranked strongest reference dataset by an independent group — [open-sci-ref](https://arxiv.org/abs/2509.09009)
- Re-solve vs imitate: Terminal-Universe shows re-solving recovered tasks beats SFT on source trajectories (per search summary) and reports +11.9 TB2.1 — [arXiv 2609.04148](https://arxiv.org/abs/2609.04148)

### Inferences
- For the root Eval/Evol loop, a pipeline-quality score can combine: (a) a fixed small-model training ablation (DataDecide-style, multi-scale à la open-sci-ref) measuring downstream gain per token/compute; (b) Benchmark-Factory-style anchors on the generated tasks (ordering, difficulty band, variance, null test); (c) parity/judge-agreement checks for verifiers; and (d) contamination/time-split checks against the leaf benchmarks it targets.
- Difficulty controllability can be measured operationally as pass-rate distribution across a model ladder (SYNTHETIC-2, Benchmark Factory difficulty band, Reasoning Gym knobs).

### Gaps
- No open, general "verifier refinement" benchmark (measuring false-pass/false-fail rates of auto-generated graders) was found; Mill's metrics are unpublished in accessible sources.
- No standard metric for "realism" of synthesized tasks beyond human rater scores (Benchmark Factory 1–3 scale) was found.
