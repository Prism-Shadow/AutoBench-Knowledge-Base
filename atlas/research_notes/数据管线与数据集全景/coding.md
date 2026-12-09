# Coding / Software-Engineering: open data-generation pipelines and datasets (as of Dec 2026)

Scope: coding.swe, coding.terminal, coding.build, coding.web, coding.competitive, coding.function.
Method note: about 20 web searches, then about 60 fetches of primary pages (arXiv abstract/HTML, GitHub READMEs, HF cards). I snowballed through the related-work and comparison tables of SETA (2607.10891), SWE-Stream (2610.20193), ProgramGen (2612.03336), X-Coder (2601.06953), Envs-FORGE (2608.14312) and the awesome-visual-coding list. **The shared WebSearch budget ran out partway through.** Because of that, the leaves Vibe Code Bench, CursorBench, SWE-sweep, FrontierCode, DesignArena, AA-3D and Code Arena were not looked up directly. The user-known items FACET, LegoEnv, Terminal-Universe, RST, "Environment Evolution for Terminal Agents" and MiniMax MSynth/Mill were also not re-verified. Numbers marked "(unverified)" or "(memory)" were not confirmed on a primary page this session. **Org attributions are mostly inferred from author lists**, because arXiv abstract pages rarely show affiliations. Verified exceptions are Nebius (SWE-rebench), Together (CoderForge), Ai2 (SERA), NVIDIA (Nemotron-Terminal HF collection), Hugging Face (Repo2RLEnv), Abundant AI (SWE-gen), Tsinghua+MSR (X-Coder), IDEA/HKUST-GZ (Envs-FORGE), Epoch/Datacurve (leaf context) and Lego-X (ProgramGen HF org). Treat every other org label as unverified. Model names in the sources (e.g., "Qwen3.8-27B", "Claude Opus 4.8", "GPT-5.5") are reproduced as reported.

---

## Q1. Per subdomain, which open pipelines/datasets are strongest, and how is each constructed?

### Takeaway
In 2026, SWE and terminal data generation became industrial, with tens of thousands to about 800k executable environments. Build-from-scratch was the fastest-growing new area: at least 6 environment pipelines appeared from June to December 2026, and ProgramGen is the strongest one that is actually released. Frontend/visual-design and 3D are the weakest in open, reusable, verified pipelines. Most strong 2026 web-RL papers have no data release. Competitive/function-level data is mature: the 2026 frontier there is test-case quality and synthetic-problem difficulty, not volume.

### Cited Findings

#### A. coding.swe (repo-level issue resolution / feature work)

| Name | Org / date / link | Type | Construction (source → generation → verification → difficulty) | Scale | Openness | Quality evidence | Mirrors leaf | Caveats |
|---|---|---|---|---|---|---|---|---|
| **SWE-rebench V2** | Nebius; Feb 2026, ICML 2026; [arXiv 2602.23866](https://arxiv.org/abs/2602.23866), [HF PRs set](https://huggingface.co/datasets/nebius/SWE-rebench-V2-PRs) | Training data + RL envs (pipeline) | Mines PR histories and linked issues. An interactive setup agent synthesizes repo-specific install and test procedures. Fail-to-pass tests are extracted. An LLM-judge ensemble filters unsound instances. A few reusable per-language templates (base image, runner, parser) make it "language-agnostic" ([search summary of arXiv/ICML/HF](https://arxiv.org/abs/2602.23866)) | 32,079 issue-linked tasks / 3,617 repos / 20 languages (paper conclusion). The ICML listing says 36k+/3.8k+. 120k+ PR-derived tasks, with 126,300 rows in the PRs train split ([ICML poster](https://icml.cc/virtual/2026/poster/63732)) | Data on HF; PRs card CC BY 4.0; pre-built images | Used as the task source for NVIDIA's Open-SWE-Traces ([2606.16038](https://arxiv.org/abs/2606.16038)) | SWE-bench Multilingual, SWE-bench Pro (multi-lang), SWE-rebench leaderboard | Count differs between ICML page and paper |
| **SWE-rebench (V1)** | Nebius; May 2025, NeurIPS 2025; [2505.20411](https://arxiv.org/abs/2505.20411) | RL envs + decontaminated live eval | Automated, continuous extraction of interactive Python tasks from GitHub. Fresh tasks from the same pipeline form a contamination-free leaderboard | 21,000+ Python tasks | [HF nebius/SWE-rebench](https://huggingface.co/datasets/nebius/SWE-rebench), [swe-rebench.com](https://swe-rebench.com) | Shows some models' SWE-bench Verified scores may be inflated by contamination | SWE-bench Verified (fresh, decontaminated version) | Python only |
| **SWE-bench-Live (RepoLaunch)** | Microsoft; May 2025; [2505.23419](https://arxiv.org/abs/2505.23419) | Live eval + pipeline | Automated curation from issues created since 2024, through environment setup. Each task has a Docker image | 1,319 tasks / 93 repos at v2 | [HF](https://huggingface.co/SWE-bench-Live), [GitHub](https://github.com/SWE-bench-Live) | Shows a substantial gap vs static SWE-bench | SWE-bench Verified/Multilingual (fresh) | Later multi-language/Windows extensions not re-verified |
| **SWE-smith** | Princeton/Stanford (Yang et al.); Apr 2025, NeurIPS 2025; [2504.21798](https://arxiv.org/abs/2504.21798) | Synthetic tasks + trajectories + pipeline | Builds one env per repo, then synthesizes instances that break existing tests. Strategies (memory): LM rewrite, procedural AST mutation, PR mirroring, bug combination | 50k instances / 128 repos | Pipeline, tasks, trajectories, models at swesmith.com | SWE-agent-LM-32B reaches 40.2% on SWE-bench Verified. SWE-Lego uses SWE-smith-style bug injection for its synthetic half ([2601.01426](https://arxiv.org/abs/2601.01426)) | SWE-bench Verified; SWE-bench Multilingual (same team; memory) | Synthetic bugs can be shallow (critique in SSR/BugPilot) |
| **R2E-Gym (SYNGEN)** | Berkeley; Apr 2025, COLM 2025; [2504.07164](https://arxiv.org/abs/2504.07164) | Procedural envs + hybrid verifiers | Builds executable envs from commits via test generation plus back-translation of commits into issue text. No human issues or tests needed | "8.7K+" tasks per abstract (other sources say 8.1K) | Envs/models/trajectories at r2e-gym.github.io | 34.4% pass@1 (32B), 51% with hybrid test-time scaling on Verified. DeepSWE-Preview (Agentica, 2025) was trained on an R2E-Gym subset (memory) | SWE-bench Verified | Python, around 10 repos (SWE-Stream Table 3 lists 10) |
| **SWE-Gym** | Pan et al.; Dec 2024; [2412.21139](https://arxiv.org/abs/2412.21139) | Real executable tasks | Real issues from Python repos with executable envs | 2,438 tasks ([SETA Table 1](https://arxiv.org/html/2607.10891v1)) | Open | First open SWE training env; standard baseline | SWE-bench Verified | Small and narrow |
| **CoderForge-Preview** | Together AI; Feb 2026; [blog](https://together.ai/blog/coderforge-preview), [HF](https://huggingface.co/datasets/togethercomputer/CoderForge-Preview) | Trajectory dataset | Qwen3-Coder-480B rollouts on existing task sets, with test-based rejection sampling. A license audit keeps permissive repos only | 258k trajectories (155k pass / 103k fail), 51k tasks, 1,655 repos | Open (HF) | Qwen3-32B goes from 23.0% to 59.4% on Verified, #1 open-data model at ≤32B. Used by SWE-Critix ([2610.13356](https://arxiv.org/pdf/2610.13356)) | SWE-bench Verified | Skewed to bug-fixing; no multi-turn user interaction |
| **SERA / Soft-Verified Generation (SVG)** | Ai2; Jan 2026, ICML 2026; [2601.20789](https://arxiv.org/abs/2601.20789), [blog](https://allenai.org/blog/open-coding-agents) | Pipeline + data + models | No unit tests. Two rollouts generate patches, and training data is accepted by partial line-level patch overlap ("soft verification"), so any repo can be a source | Not stated on the pages read | Code [allenai/SERA](https://github.com/allenai/SERA); data/models in HF collection | SERA-32B reaches 49.5% / 54.2% on Verified (32K/64K context) with SFT only, at about $2k total cost | SWE-bench Verified; private-repo specialization | Verification is weaker by design |
| **daVinci-Env / OpenSWE** | GAIR (Pengfei Liu group); Mar 2026 (v3 Oct 2026); [2603.13023](https://arxiv.org/abs/2603.13023) | Executable envs + trajectories | Multi-agent pipeline on 64 nodes: repo exploration, Dockerfile construction, eval-script generation, iterative test analysis. A difficulty-aware filter drops unsolvable or too-easy envs | 45,320 Docker envs / 12.8k+ repos. About 9k quality envs and about 13k trajectories. Cost about $1.47M | Claims Dockerfiles, eval scripts and infra are open (no link on the abs page) | OpenSWE-32B 62.4%, 72B 66.0% on Verified. +12 math / +5 science out of domain | SWE-bench Verified | Python only; release links not confirmed |
| **Scale-SWE ("Immersion in the GitHub Universe")** | RUC-affiliated authors; Feb 2026; [2602.09892](https://arxiv.org/abs/2602.09892) | Envs + trajectories | Three sandboxed agents (env setup, unit-test creation, problem-statement writing) run over 6M PRs | 100k verified instances / about 5.2k repos; 71,498 trajectories | "Will be publicly available" (unconfirmed) | Qwen3-30B-A3B-Instruct reaches 64% on Verified. Used as a baseline data source by SWE-Stream ([Table 3](https://arxiv.org/html/2610.20193)) | SWE-bench Verified | Release unconfirmed |
| **SWE-Lego** | Huawei Noah's Ark-affiliated authors (Tao, Chen, Jiang, Shang, Bai …); Jan 2026; [2601.01426](https://arxiv.org/abs/2601.01426) | Hybrid dataset + SFT recipe | Real PR tasks combined with SWE-smith-style injected bugs. Error-masked SFT with a difficulty curriculum | About 32k tasks, 18k validated trajectories | [GitHub SWE-Lego](https://github.com/SWE-Lego/SWE-Lego) | 8B 42.2%, 32B 52.6% on Verified (58.8% with TTS@16). The hybrid dataset contributes +25.6% in ablation | SWE-bench Verified | Same group later released ProgramGen ("Lego-X"); possibly related to the user-known LegoEnv (unverified) |
| **Multi-SWE-bench / Multi-SWE-RL** | ByteDance; Apr 2025; [2504.02605](https://arxiv.org/abs/2504.02605) | Eval + community RL set + open pipeline | Benchmark: 1,632 instances from 2,456 candidates, reviewed by 68 expert annotators. RL set built with an open production pipeline | 4,723 RL instances, 7 languages (Java, TS, JS, Go, Rust, C, C++) | Pipeline and tutorials open | Standard multilingual reference | SWE-bench Multilingual | Older |
| **SWE-gen** | Abundant AI; 2026; [GitHub](https://github.com/abundant-ai/SWE-gen) | Pipeline tool (PR → Harbor task) | Gates: merged PR with tests and fix, linked issue, 3–10 source files touched, LLM "substantiality" check. Tests must fail on the reverted baseline and pass after the fix. **NOP agent must score 0 and Oracle agent must score 1.** Claude Code fills Dockerfile and test-script skeletons and iterates until both checks pass | SWE-gen-JS 1,000; SWE-gen-Java 1,000; Rust/Go/C++ sets (counts not given) | Apache-2.0 | No training results on the README. Cited in ProgramGen's comparison table ([2612.03336](https://arxiv.org/html/2612.03336v1)) | SWE-bench Multilingual / Pro-style, Harbor-native; same company as SWE-Marathon ([AI Engineer talk](https://ai.engineer/talks/swe-marathon-evaluating-coding-agents-at-billion-token-scale-rishi-desai-abundant-ai)) | Small, no quality evidence yet |
| **Repo2RLEnv (FineEnvs)** | Hugging Face; 2026; [GitHub](https://github.com/huggingface/Repo2RLEnv) | Framework (multi-pipeline → Harbor) | Pipelines `pr_diff`, `pr_runtime`, `commit_runtime`, `cve_patches`, `code_instruct`, `trajectory_to_env`, and Tasksmith (LangGraph agent designs task plus private-test verifier). A quality loop probes and repairs the verifier, and each task is labeled verified / needs_repair / blocked | Showcase: HF_ML_Tasksmith, 50 verified tasks | Apache-2.0 AND MIT | No RL results reported | General SWE / terminal / reconstruction | Mostly a toolkit |
| **NVIDIA SWE trajectory line (SWE-ZERO → SWE-HERO; Open-SWE-Traces)** | NVIDIA (Ahmad, Ludwig, Majumdar, Ginsburg); Apr / Jun 2026; [2604.01496](https://arxiv.org/abs/2604.01496), [2606.16038](https://arxiv.org/abs/2606.16038) | Trajectory datasets | SWE-ZERO: 300k execution-free trajectories. SWE-HERO: 13k execution-backed (Qwen3-Coder-480B teacher). Open-SWE-Traces: OpenHands and SWE-agent harnesses on 20k permissive-license PRs from SWE-rebench-V2, with MiniMax-M2.5 thinking and Qwen3.5-122B non-thinking traces | 300k + 13k; 207,489 trajectories across 9 languages | SWE-HERO "released". Open-SWE-Traces release committed but not linked | SWE-HERO-32B 62.2% on Verified and 44.1% Multilingual zero-shot. Open-SWE-Traces 30B-A3B: 61.7% Verified / 57.1% Multilingual / 36.8% Pro | Verified, Multilingual, Pro | Distillation data, not new environments |
| **SWE-Next** (user-known) | Waterloo/TIGER (Wenhu Chen); Mar 2026; [2603.20691](https://arxiv.org/abs/2603.20691) | Tasks + trajectories | Merged PRs; base/merged commit pairs are executed and kept only if tests strictly improve with no regressions. "Repo-quarter profiles" reuse one env across nearby commits | 3,971 seed repos → 102,582 candidate pairs → 2,308 instances; 639 GB of envs | No release link on the abs page | Higher pass@1 with fewer trajectories (no numbers on the abs page) | SWE-bench Verified | Low yield (about 2.2%) |

Eval-set pipelines in this subdomain that are documented well enough to reuse:
- **SWE-Bench Pro** (Scale AI): 1,865 problems / 41 repos. Splits are public (11 repos), held-out (12) and commercial (18 proprietary startup repos). Every task is human-verified and augmented with context. Tasks take a professional "hours to days" ([2509.16941](https://arxiv.org/abs/2509.16941)). **SWE-Bench Pro Verified** is a cleaned 731-instance subset on HF; some models score substantially lower on it ([2609.08149](https://arxiv.org/pdf/2609.08149)).
- **Longtail-SWE** (Nebius): 202 tasks in 13 under-represented languages (Clojure … Swift). A solver → judge → repairer loop repairs vague descriptions and faulty tests instead of discarding them. The authors say they release instances, environments, tooling and trajectories ([2611.10304](https://arxiv.org/abs/2611.10304)).
- Leaf context found incidentally: **FrontierSWE v2** (Epoch AI, Sep 2026) has 34 tasks with a 20-hour budget each, in Epoch's own "proximus" harness ([Epoch](https://epoch.ai/benchmarks/frontierswe)). **DeepSWE** (Datacurve) has 113 original long-horizon tasks across 91 repos and 5 languages; Epoch's review rated v1.1 "Flawed", with issues in ≥23/113 tasks ([Epoch review](https://epoch.ai/benchmarks/deepswe/review)). **SWE-Marathon** has 20 project-scale tasks in 4 families (library clones, full-stack product clones, ML engineering, algorithmic). Attempts average 27.2M tokens and frontier agents solve <20% (slides: best 26% pass@1) ([2606.07682](https://arxiv.org/pdf/2606.07682)).

#### B. coding.terminal

| Name | Org / date / link | Type | Construction | Scale | Openness | Quality evidence | Mirrors | Caveats |
|---|---|---|---|---|---|---|---|---|
| **SETA (SETA-Synth / SETA-Evol)** (user-known) | Jul 2026; [2607.10891](https://arxiv.org/abs/2607.10891) | RL envs | Synth: per-source adapters turn Stack Overflow, Unix & Linux SE, Kaggle notebooks and NL2Bash into envs. Evol: expands existing envs with adaptive difficulty/diversity. Gates: **no-op test plus oracle test** per task, and a post-rollout Trajectory Judge (flagged about 2%, 94 tasks, as design flaws) | 4,567 verified envs (3,255 synth + 1,312 evolved), 14 categories | "Largest open-source verifiable terminal RL dataset" | Qwen3-8B GRPO: 12% TB2.0 vs 3.6% base (Table 3 says 10.7±1.3 vs 3.1). DeepSeek-V4-Flash: 40% → 43.0% | Terminal-Bench 2.0 | Text/table inconsistency |
| **Tmax** (user-known) | AI2/UW (Ivison, Lambert, Hajishirzi …); Jun 2026 (v2 Nov 2026); [2606.23321](https://arxiv.org/abs/2606.23321), [GitHub](https://github.com/hamishivi/tmax) | RL envs + recipe | Tasks sampled as an independent product of structured axes (taxonomy × difficulty × personas × verifier diversification). Self-contained Apptainer/Docker. Programmatic verifiers. Outcome-only RL | v1.1: 13,565 hardened tasks (`tmax/tmax-13k-v1.1` on Harbor Hub). Pre-audit TMax-15K: 14,601 | Code Apache-2.0; data ODC-BY (Gemini 3.1 Pro outputs subject to Google ToS) | 9B reaches 33% on TB2.0; recipe works 2B–27B | Terminal-Bench 2.0 | v1.1 audit removed about 1k tasks |
| **Nemotron-Terminal / Terminal-Corpus / Terminal-Task-Gen** (user-known) | NVIDIA; Feb 2026; [2602.21193](https://arxiv.org/abs/2602.21193), [HF collection](https://huggingface.co/collections/nvidia/nemotron-terminal) | SFT corpus + synthetic tasks | Seed-based and skill-based task generation, plus adapted datasets. Studies filtering, curriculum and long context | HF shows Terminal-Corpus at "366k" and Synthetic-Tasks at "29.5k" (units unlabeled). SETA's table lists Terminal-Corpus as 254k+ | Models + "most" data open | TB2.0: 8B 2.5→13.0, 14B 4.0→20.2, 32B 3.4→27.4. Standard baseline for OT-Agent and Terminal-World | Terminal-Bench 2.0 | Size discrepancy |
| **OpenThoughts-Agent** (user-known) | Stanford/UW/Laude-led consortium (50 authors); Jun 2026; [2606.24855](https://arxiv.org/abs/2606.24855), [GitHub](https://github.com/open-thoughts/OpenThoughts-Agent) | Data recipe + open pipeline | 100+ controlled ablations per pipeline stage. Task source and diversity matter most | 100K SFT examples | Apache-2.0; data and models on openthoughts.ai | Qwen3-32B averages 44.8% over 7 agentic benchmarks vs Nemotron-Terminal-32B 40.9%. Beats other open datasets at every size in compute-controlled comparisons | Terminal-Bench 2.0, SWE-bench | Per-source breakdown not on the abs page |
| **TerminalTraj** | Manchester/M-A-P (Wu, Lin, Yang, Dai …); Feb 2026, ICML 2026 Spotlight; [2602.01244](https://arxiv.org/abs/2602.01244) | Envs + trajectories | Filters quality GitHub repos, builds Docker envs, generates tasks aligned to each image, and synthesizes trajectories with **executable validation code per instance** | 32K Docker images, 50,733 verified trajectories, 8 domains | Code + data on [GitHub](https://github.com/Wusiwei0410/TerminalTraj) | TerminalTraj-32B: 35.30% TB1.0, 22.00% TB2.0 (up to +20 / +10 over base) | Terminal-Bench 1/2 | Repo-grounded, so skewed to dev-tool tasks |
| **TermiGen** | UCSB/AMD; Feb 2026; [2602.07274](https://arxiv.org/abs/2602.07274) | Envs + error-correcting trajectories | Multi-agent refinement loop produces functionally valid tasks and containers. A Generator-Critic protocol injects errors so trajectories contain recovery cycles | 3,500+ envs ([SETA Table 1](https://arxiv.org/html/2607.10891v1)) | Dataset at [ucsb-mlsec/terminal-bench-env](https://github.com/ucsb-mlsec/terminal-bench-env); paper CC BY-NC-SA | Qwen2.5-Coder-32B reaches 31.3% on "TerminalBench" (version unclear), above o4-mini | Terminal-Bench | SFT only |
| **Endless Terminals** (user-known) | Stanford/Wisconsin (Gandhi, Goodman, Papailiopoulos); Jan 2026; [2601.16443](https://arxiv.org/abs/2601.16443) | Procedural RL envs | Four stages: task descriptions → build and validate containers → completion tests → solvability filter. Vanilla PPO with binary reward | 3,255 tasks | No release link on the abs page | Large dev-set gains (Qwen2.5-7B 10.7→53.3%), but TB2.0 gains are small (2.2→3.4; Qwen3-8B 1.1→6.7) | Terminal-Bench 2.0 (weak transfer) | Synthetic tasks transfer poorly to TB2 |
| **Envs-FORGE** (user-known) | IDEA Research / HKUST-GZ; Aug 2026; [2608.14312](https://arxiv.org/html/2608.14312) | Difficulty-targeted env evolution | Estimates each seed's pass rate from verifier rewards, scores 6 "projection" actions, solves a per-seed MILP targeting pass-rate frontier **τ=0.5 (σ=0.2)**, then rewrites instruction, fixtures, oracle, tests and Dockerfile together. Only envs whose oracle gets reward 1 enter RL | 100 verified envs per method in experiments | Code: [DataArc-SynData-Toolkit](https://github.com/DataArcTech/DataArc-SynData-Toolkit) | Qwen3.5-35B GRPO: TB-core 40.0→49.2, TB2.0 23.0→29.4 (+2.1–2.4 over best fixed recipe); SWE-bench Verified 73.4→77.1 | Terminal-Bench 2.0; difficulty-controlled regeneration of any seed set | Small scale |
| **Terminal-World** (user-known) | Beihang et al.; May 2026; [2605.20876](https://arxiv.org/abs/2605.20876) | Envs via agent skills | Skills (what / when / how) co-derive instruction, environment and teacher trajectory. Skills are composed into skill teams and graphs | 5,723 envs | No release link | 32B: 31.5 TB2.0 pass@1 (+4.5 over Nemotron-Terminal-32B with 1.2% of its data); 43.8 pass@3 | Terminal-Bench 2.0 | Release unclear |
| **CLI-Universe** | M-A-P / Jiaheng Liu group; Jun 2026; [2606.22883](https://arxiv.org/abs/2606.22883) | Task-synthesis engine | Samples from a 4-axis capability taxonomy (domain, skill type, capability, engineering pillar), grounds each candidate via deep research over real technical docs, then instantiates Docker. Gates: **rubric-gated test construction, hint-conditional filtering, strict fail-to-pass**. About 2/3 of candidates discarded | CLI-Universe-6K trajectories | No release link | Qwen3-32B reaches 33.4% on TB2.0, claimed best open-data ≤32B | Terminal-Bench 2.0 | Release unclear |
| **LiteCoder-Terminal** | ISCAS; May 2026; [2605.29559](https://arxiv.org/abs/2605.29559) | SFT trajectories + RL envs | "Zero-dependency" synthesis from domain specs, no scraped repos | 11,255 SFT trajectories, 10 domains; 602 RL envs | No link on the abs page | 32B: TB1.0 29.06, TB2.0 18.54, TB-Pro 34.00; DMPO adds more | Terminal-Bench | — |
| **TerminalHorizon** | Oct 2026; [2610.13166](https://arxiv.org/abs/2610.13166), [project](https://zs1314.github.io/TerminalHorizon/) | Long-horizon envs | Starts from real professional work. Independent execution finds work the construction step skipped; the env is rebuilt with that evidence; tasks expand stage by stage on prior results | About 1.5K envs | Project page only | Gains on 12 benchmarks (numbers not on the abs page); 12-hour research case studies | Terminal-Bench, SWE-Marathon-style long horizon | — |
| **CLI-Gym** | Huawei-affiliated (unverified); Feb 2026; [2602.10999](https://arxiv.org/abs/2602.10999) | Env-intensive tasks | **Environment inversion**: agents trace Dockerfile and env history and roll a healthy env back to a broken earlier state. The task is the broken state plus its error messages | 1,655 tasks | No release link | LiberCoder reaches 46.1% on "Terminal-Bench" (+21.1) | Terminal-Bench (env-repair tasks) | TB version unclear |
| **Terminal-Bench 2.0 (own pipeline)** | Laude/Stanford, 85 authors; Jan 2026; [2601.11868](https://arxiv.org/abs/2601.11868) | Eval set | 89 human-written tasks, each with a unique environment, human solution and comprehensive tests; published with harness at tbench.ai. Companion: [terminal-bench-science](https://github.com/harbor-framework/terminal-bench-science) | 89 | Open | Reference eval | — | Hand-built; does not scale |

#### C. coding.build (from-scratch / software replication)

| Name | Org / date / link | Type | Construction | Scale | Openness | Quality evidence | Mirrors | Caveats |
|---|---|---|---|---|---|---|---|---|
| **ProgramGen** | Lego-X (same author group as SWE-Lego); 2 Dec 2026; [2612.03336](https://arxiv.org/abs/2612.03336), [HF Lego-X/ProgramGen](https://huggingface.co/datasets/Lego-X/ProgramGen) | Envs + trajectories + model | Real GitHub repos in two modes ([HTML](https://arxiv.org/html/2612.03336v1)).<br>**Forward mode** (Python): agent implements from a ≥600-word spec. A critic and rules check that the spec covers the tested interfaces. The repo's own tests are the hidden verifier. Repos need ≥20 tests, reference pass ≥90%, ≥50% line coverage.<br>**Reverse mode** (Go/Rust/C/C++): agent reimplements a reference binary it can only query. Each generated test must pass 2 reference runs and **reject 8 fixed dummy programs**. Needs ≥200 tests over ≥8 behavior categories, with up to 4 repair rounds.<br>Acceptance replays the verifier offline and checks isolation. Only failing parts are regenerated | 98k forward + 88k reverse repos processed (yield 6.0% / 9.2%). 6,122 envs (2,142 fwd / 3,980 rev; 5,931 verified). 2,585 trajectories. About 1.9M–7.3M tokens per accepted env | Apache-2.0 (release material); Harbor format; code at github.com/LegoX/ProgramGen; model ProgramGen-27B | Qwen3.8-27B: NL2Repo 39.3→46.6, ProgramBench 48.0→61.0, DeepSWE 41.6→60.2, TB2.1 60.7→70.8, SWE-bench Pro V2 Hard 76.5→84.3 | **ProgramBench, NL2Repo-Bench, DeepSWE**; transfers to SWE-bench Pro and Terminal-Bench | Brand new (Dec 2026); no explicit difficulty knob |
| **RepoFactory + Environment Evolution Loop** | Tian, Zheng, … Jian Yang, Bryan Dai; Nov 2026; [2611.21152](https://arxiv.org/abs/2611.21152) | Envs (from-scratch build) | Converts real repos into "build the complete project from a language spec" envs. **Evolves envs using proxy signals before any training**, optimizing a multiplicative objective of validity × structural coupling × implementation scope | 10,159 envs, 17 software domains | No code/data link | Qwen3.5-35B-A3B → RepoHorizen: NL2Repo-Bench +22.6 (+17.5 without evolution); +8.5 avg on 5 long-horizon benchmarks | NL2Repo-Bench, Vibe-Code-style builds | Unreleased |
| **ProgramGym (Program-Env)** | Yang, … Jinsong Su (Xiamen U.) et al.; Oct 2026; [2610.13395](https://arxiv.org/abs/2610.13395) | Envs + agent workflow | Built from existing repos. A feedback loop repairs sandbox builds and improves **black-box tests** | 1,648 envs in C/C++/Go/Rust | "Will release" | ProgramBench: SFT 34.87→42.84; Program-Agent workflow 55.71–56.25 | ProgramBench | Unreleased |
| **DeNovoSWE** | Same group as Scale-SWE; Jun 2026; [2606.10728](https://arxiv.org/abs/2606.10728) | Doc → whole-repo instances | Sandboxed agentic workflow, divide-and-conquer with critic-repair; difficulty-aware trajectory filtering | 4,818 instances | No link | Qwen3-30B-A3B on BeyondSWE-Doc2Repo: 5.8→47.2 | NL2Repo-Bench | Verification details not on the abs page |
| **MindForge** | Queen's U. (Hassan group); Jul 2026; [2607.27146](https://arxiv.org/abs/2607.27146) | Source-free envs | Open-source CLI programs become envs exposing only a compiled reference binary plus docs. Repos are disjoint from ProgramBench. GLM-5.2 teacher | Not stated | No link | Qwen3.6-27B: ProgramBench 37.98→49.51; RepoZero-C2Rust +31.00, DeepSWE +14.16, NL2Repo +10.70, Verified +5.04, Pro +5.93, Multilingual +5.22, FeatBench +4.94 | ProgramBench | Unreleased |
| **SWE-Playground** | CMU (Neubig); Dec 2025; [2512.12216](https://arxiv.org/abs/2512.12216) | Fully synthetic projects + tasks | LLMs and agents generate projects and tasks from scratch with no GitHub source. Tasks include issue reproduction via unit tests and library implementation | Not on the abs page | No link on the abs page | "Comparable performance with significantly fewer trajectories" on 3 benchmarks | NL2Repo / Commit0-style; SWE-bench | Thin evidence on the abs page |
| **Tev / Tev-Gym** | UCLA/UW-Madison/Adobe-affiliated (unverified); Oct 2026; [2610.18868](https://arxiv.org/abs/2610.18868) | Long-horizon envs with dense reward | "Latent-world-first": a hidden spec of domain, workflow and expected per-step state is built first, then rendered into the env. This gives a natural progress metric and progress-potential reward shaping | 1,170 envs, 7 domains | Project site | Tev-27B generalizes to TB3.0/4.0 subsets and reaches Opus-4.8 level on TB2.1 middle-horizon tasks | FrontierSWE / SWE-Marathon-style long horizon | Release unclear |
| **NL2Repo-Bench** (eval) | M-A-P et al.; Dec 2025, ICML 2026; [2512.12730](https://arxiv.org/pdf/2512.12730), [GitHub](https://github.com/multimodal-art-projection/NL2RepoBench) | Eval set with reusable pipeline | Empty workspace plus one requirements doc; must produce an installable Python library that passes the upstream pytest suite | 104 tasks, 9 categories | Dataset, Docker envs and toolkit open | Best agents <40% average test pass | — | Python only |
| **ProgramBench** (eval) | Princeton/Stanford/Meta (Yang, Press …); May 2026; [2605.03546](https://arxiv.org/abs/2605.03546) | Eval set | Rebuild a program from its docs plus a black-box reference executable. **Tests come from agent-driven fuzzing** (end-to-end behavioral tests, no prescribed structure) | 200 tasks (CLI tools up to FFmpeg/SQLite/PHP) | Paper CC BY 4.0; repo link not on the abs page | No model fully resolves any task; best passes ≥95% of tests on only 3% of tasks | — | — |
| Other build-from-scratch tooling cited by ProgramGen | — | — | **ProgramDistill** [2609.18805](https://arxiv.org/abs/2609.18805) (not fetched); **HarborRL** [GitHub](https://github.com/datamllab/HarborRL); **SWE-Hub SWE-Architect** (closed; see list below); **Commit0** (2024, about 54 Python libraries rebuilt from spec plus unit tests; memory) | | | | | |

#### D. coding.web (frontend, visual design, 3D)

| Name | Org / date / link | Type | Construction / reward | Scale | Openness | Quality evidence | Mirrors | Caveats |
|---|---|---|---|---|---|---|---|---|
| **ArtifactsBench** (eval + judge pipeline) | Tencent Hunyuan-affiliated (unverified); Jul 2025; [2507.04952](https://arxiv.org/abs/2507.04952) | Eval + reusable MLLM-judge | Renders each artifact and captures temporal screenshots. An MLLM judge scores screenshots plus code against a per-task checklist | 1,825 tasks | Open (artifactsbenchmark.github.io) | **94.4% ranking consistency with WebDev Arena**; >90% pairwise agreement with human experts | **Code Arena (WebDev)** as a cheap offline proxy; DesignArena | Judge, not training data |
| **WebDev Arena preference-10k** | LMArena; data from Dec 2024–Jan 2025; [HF](https://huggingface.co/datasets/lmarena-ai/webdev-arena-preference-10k) | Human preference data | Real anonymous battles on web.lmarena.ai: prompt, two model responses (code), human vote | About 10.5k battles | Custom license: research and commercial use OK, no redistribution | Ground-truth human votes | Code Arena (WebDev) reward modeling / prompt distribution | Old models; small |
| **WebGen-Bench / WebGen-Instruct + WebGen-Agent** | CUHK MMLab (H. Li); May / Sep 2025; [2505.03733](https://arxiv.org/abs/2505.03733), [2509.22644](https://arxiv.org/abs/2509.22644) | Instructions + agent + Step-GRPO | Iterative agent with VLM screenshot scores and GUI-agent test scores, used both for backtracking and as **step-level RL rewards** | 6,667 instructions ([awesome list](https://github.com/sunnykaibai/awesome-visual-coding)) | Benchmark/instructions open (agent code not linked on the abs page) | Qwen2.5-Coder-7B: WebGen-Bench accuracy 38.9→45.4; Claude-3.5-Sonnet + agent 26.4→51.9 | Code Arena WebDev; Vibe Code Bench (web apps) | VLM judge can be hacked |
| **UI2Code^N** | Zhipu / THU; Nov 2025 (v4 Jun 2026); [2511.08195](https://arxiv.org/abs/2511.08195), [GitHub](https://github.com/zai-org/UI2Code_N) | CPT+SFT+RL recipe + 9B model | Interactive visual optimization loop. **RVPO** ranks rendered candidates against each other instead of using absolute scores | Not on the abs page | Code + models open | SOTA claims on UI drafting, polishing and editing | DesignArena / screenshot-to-code | Data scale unknown |
| **VinciCoder** | Meituan-affiliated (unverified); Nov 2025, EMNLP 2026; [2511.00391](https://arxiv.org/abs/2511.00391), [GitHub](https://github.com/DocTron-hub/VinciCoder) | SFT corpus + visual RL | 1.3M direct-generation pairs plus 300k visual-feedback refinement tasks. **ViRL** reward is multi-scale patch similarity between render and target image (implementation-agnostic) | 1.6M SFT | Code, data, model open | Benchmarks not named on the abs page | Design-to-code (DesignArena-adjacent) | Image→code, not open-ended design |
| **WebCoder / Webdev-World** | Zhipu / THU (Tang); Oct 2026; [2610.23104](https://arxiv.org/abs/2610.23104), [project](https://douzj-llm.github.io/WebCoder/) | Agentic RL env + Webdev-Bench | Executable env with code editing, app execution, browser inspection and skills. An independent verifier scores the final app against requirements; progress on intermediate artifacts spreads advantage across segments; context compaction for long rollouts | Not on the abs page | Project page only | WebCoder-27B: Webdev-Bench 64.8→72.8 (Opus-4.8 65.1); Vision2Web 41.1→62.4 | **Code Arena WebDev, Vibe Code Bench** | Release unclear |
| **WebVibe-32K (reverse synthesis)** | Tencent/Shanghai AI Lab-affiliated (unverified); Nov 2026; [2611.34292](https://arxiv.org/abs/2611.34292) | Corpus | **Y→X reverse synthesis**: verify cross-page and in-page interactions in a browser first, then derive multimodal specs from replay-confirmed states. Includes reusable execution contracts | 31,542 sites | No link | InteractiveCoder-9B: Vision2Web L2 functional 20.2→55.2 | Code Arena WebDev, multimodal web | Unreleased |
| **InterWebCoder** | CUHK (Lyu); Oct 2026; [2610.28610](https://arxiv.org/abs/2610.28610) | Pages + executable tests | Records real interaction trajectories, synthesizes self-contained pages plus **test scripts**, and repairs failures with attribution. Reward = test pass rate + state-level visual similarity; >97% lower reward latency than an MLLM judge | 2,058 tasks → 1,736 verified | No link | 9B: IWR-Bench 48.54, Vision2Web 48.42 | Interactive web | Unreleased |
| **WebGrader** | Aug 2026; [2608.06474](https://arxiv.org/abs/2608.06474) | Programmatic grader for RL | Derives executable "Flow Contracts" from each request and runs them in a live browser, collecting visual, DOM, response and persistent-state evidence. An offline loop discovers verifier skills, then freezes them | Not stated | No link | 8B: WebGen-Bench 52.01% functional (+7.88 vs appearance+script reward) | Vibe Code Bench / WebDev functional | Unreleased |
| Others (2026, unreleased) | — | — | **RILA** [2609.02088](https://arxiv.org/abs/2609.02088): replays reference interactions, execution-verified data synthesis; Qwen3.5-9B IWR-Bench 40.40→57.52. **WebCatalyst** [2611.05151](https://arxiv.org/abs/2611.05151): <1K mostly-game requests, GUI assessor plus "Visual Anchor" anti-hacking; WebGen-Bench 48.8→56.9. **PrismaCoder-2M** [2610.20538] and **RAP** [2610.23230] are listed on [awesome-visual-coding](https://github.com/sunnykaibai/awesome-visual-coding) (not fetched) | | | | | |
| Older open corpora (standard refs) | — | — | **WebSight** (about 2M screenshot–HTML pairs, [2403.09029](https://arxiv.org/abs/2403.09029)), **WebCode2M** (2.56M design/code/layout triplets, [2404.06369](https://arxiv.org/abs/2404.06369)), **Web2Code** ([2406.20098](https://arxiv.org/abs/2406.20098)), **UICoder** (compiler + MLLM filtering, [2406.07739](https://arxiv.org/abs/2406.07739)). Numbers per the awesome list (secondary) | | | | | |
| 3D / CAD (nearest available to AA-3D) | — | — | CAD-Recode ([2412.14042](https://arxiv.org/abs/2412.14042)), cadrille SFT plus online RL ([2505.22914](https://arxiv.org/abs/2505.22914)), Text-to-CAD with visual feedback ([2501.19054](https://arxiv.org/abs/2501.19054)), per [awesome-visual-coding](https://github.com/sunnykaibai/awesome-visual-coding). **No open Three.js / WebGL scene-coding data pipeline found** | | | | | |

#### E. coding.competitive

| Name | Org / date / link | Type | Construction | Scale | Openness | Quality evidence | Mirrors | Caveats |
|---|---|---|---|---|---|---|---|---|
| **X-Coder** | Tsinghua + MSR; Jan 2026; [2601.06953](https://arxiv.org/html/2601.06953), [GitHub](https://github.com/JieWu02/X-Coder) | Fully synthetic tasks, solutions, tests | Features extracted from 10k TACO snippets (GPT-4o) and evolved in breadth and depth. **Two-stage generation** (select compatible features, then write the problem; one-shot prompting produced easier problems) in CF/LeetCode/AtCoder styles. Tests via prompting plus CYaRon tool-based generators. Outputs labeled by majority vote of 8 solutions (94.7% accurate on TACO). **GPT-5-high proxy solver removes zero-pass tasks (about 36.9%)**. Tests weighted by difficulty | 200k SFT + 40k RL | Open | X-Coder-14B: LCB v5 67.5 / v6 63.4 (avg@8); Codeforces 48.3 | **LiveCodeBench, Codeforces Rating** | Synthetic distribution may drift from real contests |
| **AutoCode** | LiveCodeBench Pro team (UCSD/Princeton/NYU …); Sep 2025, ICLR 2026; [2510.12803](https://arxiv.org/abs/2510.12803), [project](https://livecodebenchpro.com/projects/autocode/overview) | Problem-setter pipeline | Multi-round validation for statements and tests. **Novel variants of seed problems (rated <2200) with both a reference and a brute-force solution**, cross-checked to filter malformed problems | Not stated on the abs page | Project page | Test suites agree with official judgments about 99% of the time (HardTests <81%). Grandmasters judged novel problems contest-quality | **Codeforces Rating, LiveCodeBench (fresh problems)** | LLMs prefer recombining known algorithms ([notes](https://en.papernotes.org/ICLR2026/llm_evaluation/autocode_llms_as_problem_setters_for_competitive_programming/)) |
| **rStar-Coder** (user-known) | Microsoft Research Asia; May 2025; [2505.21297](https://arxiv.org/abs/2505.21297) | Verified problems + long-CoT solutions | Seed problems plus oracle solutions → new solvable problems. Three-step test-input generation; mutual-verification output labeling | 418K problems, 580K solutions | [microsoft/rStar](https://github.com/microsoft/rStar) | LCB: Qwen2.5-7B 17.4→57.3, 14B 23.3→62.5; USACO 7B 16.15% | LiveCodeBench | — |
| **OpenCodeReasoning / OCR-II** (user-known) | NVIDIA; 2025; [2504.01943](https://arxiv.org/abs/2504.01943), [2507.09075](https://arxiv.org/abs/2507.09075) | Distilled reasoning SFT | OCR-II: question–solution–critique triples; two-stage SFT (generation, then generation+critique); extends LCB to C++ | OCR-II: 2.5M triples / about 35K questions (OCR-I about 736k per [X-Coder Table 1](https://arxiv.org/html/2601.06953)) | Open on HF (memory) | Matches or exceeds best open distilled models (abs) | LiveCodeBench | Distillation; no new problems |
| **HardTests / HardTestGen** | CMU (Lei Li); May 2025, ICLR 2026 (v2 Nov 2026); [2505.24098](https://arxiv.org/abs/2505.24098) | Test synthesis pipeline + dataset | LLM-synthesized tests for algorithmic problems | 26.6k problems | [Site](https://leililab.github.io/HardTests/); CC BY-SA | +11.22 pts precision over existing tests; RL and rejection-sampling gains | LiveCodeBench, Codeforces | Superseded on accuracy by AutoCode |
| **CodeContests+ / CodeContests-O** | ByteDance Seed (+) / USTC; Jun 2025 / Jan 2026; [2506.05817](https://arxiv.org/abs/2506.05817), [2601.13682](https://arxiv.org/abs/2601.13682) | Test regeneration for CodeContests | +: LLM agent test generator, validated on 1.72M labeled submissions. -O: **feedback loop** that runs tests against known correct and incorrect solutions and feeds failures back to refine fidelity and discrimination | -O evaluated on about 1.1×10^7 solutions | -O: [code](https://github.com/cai-jianfeng/CodeContests-O), [HF](https://huggingface.co/datasets/caijanfeng/CodeContests-O) | -O: TPR 89.37 / TNR 90.89 (+9.37 over CC+). Qwen2.5-7B +9.52% LCB | LiveCodeBench, Codeforces | CC+ reportedly homogeneous ([RobustTests card](https://huggingface.co/datasets/sid6/RobustTests)) |
| **QueST** | Oct 2025; [2510.17715](https://arxiv.org/abs/2510.17715) | Difficult-problem generator | Random walks on a concept graph sample concept combinations. Difficulty-aware rejection keeps the hardest candidate per prompt; the generator is trained toward hard problems | Not verified | Not verified | Per [search summary](https://www.alphaxiv.org/abs/2510.17715) | LiveCodeBench hard split | Abs not fetched |
| **open-r1/codeforces** | HF; 2025; [HF](https://huggingface.co/datasets/open-r1/codeforces) | CF problems + regenerated tests | Adds tests where public tests were truncated; filters by agreement with correct human solutions | Not verified | Open | Widely used in open R1 replications | Codeforces Rating | Last updated May 2025 |
| **LiveCodeBench Pro** (eval pipeline) | Jun 2025; [2506.11928](https://arxiv.org/abs/2506.11928) | Live eval | Continuously updated Codeforces/ICPC/IOI problems; Olympiad medalists tag algorithms and dissect failures | — | livecodebenchpro.com | Best model 53% on medium, 0% on hard (2025) | Codeforces Rating / LCB | — |
| Real-data RL sets (reference) | — | — | Per [X-Coder Table 1](https://arxiv.org/html/2601.06953): DeepCoder-Preview RL 24k (real), Skywork-OR1 124k, AceReason-1.1-SFT 2.2M, Klear-Reasoner-SFT 1.5M, OpenThinker3 1.2M mixed. Test-robustness line: Klear-CodeTest [2508.05710], CodeHacker [2602.20213](https://arxiv.org/html/2602.20213v2), Robust code RL via faulty-code-driven tests [2608.24135](https://arxiv.org/pdf/2608.24135) | | | | | |

#### F. coding.function (HumanEval/MBPP, BigCodeBench, Aider Polyglot)

| Name | Link | Construction | Scale | Evidence | Mirrors |
|---|---|---|---|---|---|
| **KodCode** (user-known) | [2503.02951](https://arxiv.org/abs/2503.02951), [site](https://kodcode-ai.github.io/) | Question synthesis → solution + unit tests → self-verification, with extra attempts on hard items. Questions are rewritten into varied formats; R1 responses kept via test-based rejection | "Large-scale" (447K triplets per memory, unverified) | SOTA on HumanEval(+), MBPP(+), BigCodeBench, LCB; beats Qwen2.5-Coder-32B-Instruct | HumanEval/MBPP, BigCodeBench |
| **AceCoder** | [2502.01718](https://arxiv.org/abs/2502.01718) (TIGER-Lab) | (question, tests) pairs synthesized from existing code data. Pass rates → preference pairs → Bradley-Terry reward model, plus test-pass RL | Not on the abs page | R1-style RL from Qwen2.5-Coder-base: HumanEval+ +25% and MBPP+ +6% in 80 steps | HumanEval+/MBPP+, BigCodeBench |
| **SelfCodeAlign** | [2410.24198](https://arxiv.org/abs/2410.24198) (NeurIPS 2024) | Seed snippets → concepts → new tasks → multiple responses with tests → sandbox validation. Same model throughout, no distillation | 74k (CodeQwen1.5-7B) | HumanEval+ 67.1; basis of StarCoder2-Instruct | HumanEval/MBPP |
| **OpenCodeInstruct** | [2504.04030](https://arxiv.org/abs/2504.04030) (NVIDIA) | Each sample: question, solution, tests, execution feedback, LLM quality assessment | 5M | Gains on HumanEval, MBPP, LCB, BigCodeBench (qualitative on the abs page) | HumanEval/MBPP, BigCodeBench |
| **BigCodeBench** (eval pipeline) | [2406.15877](https://arxiv.org/abs/2406.15877) | Human–LLM collaborative construction; tasks call multiple library APIs; -Instruct variant made by auto-condensing docstrings | 1,140 tasks, 139 libraries, 7 domains, about 5.6 tests/task, 99% branch coverage | 60 LLMs ≤60% vs humans 97%; v5 updated Nov 2026 | BigCodeBench |
| **Aider Polyglot** | Aider repo (not fetched) | 225 hard Exercism exercises in C++/Go/Java/JS/Python/Rust (memory) | — | — | No dedicated open training pipeline found. Exercism-style multi-language exercises plus test files are the natural source; Multi-SWE-RL / SWE-gen give multi-language executable infrastructure |
| Older standard refs | OSS-Instruct (Magicoder), Evol-Instruct (WizardCoder), EpiCoder feature-tree synthesis ([2501.04694](https://arxiv.org/abs/2501.04694), not fetched) | | | | |

#### G. Closed / unreleased but influential pipelines (short list)

- **SWE-Universe** (Alibaba Qwen; [2602.02361](https://arxiv.org/abs/2602.02361)): 807,693 multilingual verifiable envs from 52k+ repos. Built by a custom-trained efficient building agent with **iterative self-verification and in-loop hacking detection**. Qwen3-Max-Thinking reaches 75.3% on SWE-bench Verified. No release on the abs page.
- **SWE-Stream** ([2610.20193](https://arxiv.org/abs/2610.20193)): 80,874 validated tasks / 10,728 repos / 6 languages; 118,688 trajectories. Gates: ≥1 F2P test, P2P tests on affected modules, retries (≤3/stage), and a **consistency/leakage review agent** (test patch contains no fix; description does not leak the solution). Cap of 20 tasks per repo. Qwen3-30B-A3B-Thinking: 69.0 Verified / 49.3 Multilingual / 45.42 Pro. At matched about 160M tokens it scores 45.6% on Verified vs R2E-Gym, SWE-smith and Scale-SWE ([HTML](https://arxiv.org/html/2610.20193)). No release.
- **SWE-Hub** (Baidu-affiliated, unverified; [2603.00575](https://arxiv.org/abs/2603.00575)): Env Agent, SWE-Scale (localized bug fixes), Bug Agent (cross-module regressions with symptom-only issue reports), and SWE-Architect (NL requirements → build-a-repo tasks). No numbers and no release.
- **KAT-Coder-V2.5 AutoBuilder / KwaiClawEnv** (Kuaishou; [2607.05471](https://arxiv.org/abs/2607.05471)): rebuilds multilingual repos into sandboxes with F2P/P2P verification, regenerates self-contained specs, recovers near-miss trajectories. Closed.
- **SWE-Mirror** (ByteDance; [2509.08724](https://arxiv.org/abs/2509.08724)): mirrors the semantics of real issues into 40 repos that already have Gym envs. 60,671 tasks in 4 languages; Verified +21.8 (7B) / +46.0 (32B) over Qwen2.5-Coder. No release link.
- **BugPilot** (Microsoft Research; [2510.19898](https://arxiv.org/abs/2510.19898)): agents add features, and the bugs they unintentionally introduce become tasks. FrogBoss-32B 54.6%, FrogMini-14B 45.3% on Verified; beats other bug datasets by 2% with half the data. No release link.
- **Self-Play SWE-RL (SSR)** (Meta FAIR; [2512.18552](https://arxiv.org/abs/2512.18552), ICML 2026): one agent alternates between injecting bugs (each defined by a test patch) and repairing them. Needs only sandboxed repos with installed dependencies. +10.4 Verified / +7.8 Pro self-improvement. No release. Follow-up: SWE-growth ([2611.23876](https://arxiv.org/pdf/2611.23876)).
- **SkillSynth** (Tencent; [2604.25727](https://arxiv.org/abs/2604.25727)): a skill graph with scenarios as transition nodes; sampled paths become tasks via a multi-agent harness. Used to train Hy3 Preview. No numbers and no release.
- **Recursive Environment Scaling (RES)** ([2610.16397](https://arxiv.org/abs/2610.16397)): a proposer recursively alters information access, resource relations and execution dependencies while keeping goals and checks fixed. Success drops 57–77 pts on Claw-Eval-Live, and RES-trajectory SFT wins all 9 comparisons by 7.0–14.6 pts. Code "to be released". (This may or may not be the user-known "RST"; not checked.)
- **Orchard-SWE** (Microsoft; [2605.15040](https://arxiv.org/abs/2605.15040)): Kubernetes-native env service plus RL recipe. Qwen3.5-35B-A3B reaches 69.7% on Verified (73.0% with value reranking). Framework is said to be open-source; no repo link on the abs page.
- User-listed closed items (not re-verified here): MiniMax-M4 MSynth/Mill. From memory and unverified: Qwen3-Coder (about 20k parallel RL envs), DeepSeek-V3.2 agentic task synthesis, Kimi K2/K2.5 and GLM-5 agentic data pipelines.

### Inferences
- **coding.swe**: For an open, reusable pipeline today, **SWE-rebench V2** (multilingual, open images, CC BY 4.0, already used by NVIDIA) and **SWE-smith** (synthetic, any Python repo) are the strongest regenerators. **SWE-gen / Repo2RLEnv** are the easiest to drop into a Harbor-based eval stack. SERA's soft verification is the cheapest way to get data from repos with no tests. The best 2026 numbers (SWE-Universe, SWE-Stream, Scale-SWE) come from pipelines that have not been released.
- **coding.terminal**: The open frontier is Tmax (largest audited open RL set, explicit structured axes, ODC-BY), SETA (no-op/oracle gates plus Evol difficulty), OpenThoughts-Agent (best-documented data ablations), and Nemotron-Terminal (largest SFT corpus). Envs-FORGE is the only one with an explicit numeric difficulty target (pass rate about 0.5), so it is the most "difficulty-controllable" regenerator.
- **coding.build**: ProgramGen is the only released, Harbor-format, verifier-hardened from-scratch pipeline that covers both ProgramBench-style (reverse, black-box binary) and NL2Repo-style (forward, spec) tasks. Its dummy-program rejection test is a reusable gate for any black-box test synthesis.
- **coding.web**: For mirroring Code Arena/DesignArena, the practical open stack is ArtifactsBench's checklist MLLM judge (validated against WebDev Arena) plus WebDev-Arena-10k prompts and votes plus WebGen-Instruct. The executable-test and flow-contract graders (InterWebCoder, WebGrader, WebVibe) are the 2026 trend but unreleased.
- **coding.competitive**: The regeneration recipe is effectively solved. Seed problem → AutoCode-style variant with reference + brute force → CodeContests-O-style feedback-refined tests → X-Coder-style proxy-solver difficulty filter.

### Gaps
- Search budget ran out, so the following were not looked up: Vibe Code Bench, CursorBench, SWE-sweep, FrontierCode, DesignArena, AA-3D, Code Arena construction details. The mapping to them is by task-type analogy only.
- User-known items FACET, LegoEnv, Terminal-Universe, RST, "Environment Evolution for Terminal Agents", MiniMax MSynth/Mill were not re-verified.
- Release status unconfirmed for: Scale-SWE, daVinci-Env repo link, Open-SWE-Traces, LiteCoder-Terminal, CLI-Universe, Terminal-World, Endless Terminals, SWE-Playground, WebCoder.
- No primary-source scale figures for SERA data, KodCode (447K is memory), Commit0, Aider Polyglot, QueST, WebGen-Instruct (6,667 comes from a secondary list).

---

## Q2. Mined vs synthesized vs evolved; which verification gates?

### Takeaway
SWE is dominated by **mining** (PRs/issues/commits), with synthetic bug injection as a complement. Terminal is mostly **synthesized or evolved** from Q&A sites, skills and taxonomies. Build-from-scratch **repurposes real repos** (spec- or binary-driven). Web is **synthesized or reverse-synthesized**. Competitive moved from mined to **fully synthetic, seed-evolved** problems. The most useful reusable gates are F2P+P2P, NOP-fails/Oracle-passes, dummy-program rejection, proxy-solver solvability/difficulty filters, and leakage/hacking reviews.

### Cited Findings
**Mined from real sources**
- PR/issue mining: SWE-rebench V2 ([2602.23866](https://arxiv.org/abs/2602.23866)), SWE-Next ([2603.20691](https://arxiv.org/abs/2603.20691)), Scale-SWE (6M PRs; [2602.09892](https://arxiv.org/abs/2602.09892)), SWE-Universe ([2602.02361](https://arxiv.org/abs/2602.02361)), SWE-Stream ([2610.20193](https://arxiv.org/abs/2610.20193)), SWE-gen ([GitHub](https://github.com/abundant-ai/SWE-gen)), SWE-bench-Live ([2505.23419](https://arxiv.org/abs/2505.23419)).
- Commit back-translation: R2E-Gym ([2504.07164](https://arxiv.org/abs/2504.07164)).
- Repos repurposed for from-scratch builds: ProgramGen, RepoFactory, ProgramGym, MindForge ([2612.03336](https://arxiv.org/abs/2612.03336), [2611.21152](https://arxiv.org/abs/2611.21152), [2610.13395](https://arxiv.org/abs/2610.13395), [2607.27146](https://arxiv.org/abs/2607.27146)).
- Terminal from real Q&A: SETA (Stack Overflow, Unix SE, Kaggle, NL2Bash) ([2607.10891](https://arxiv.org/html/2607.10891v1)).
- Terminal from real repos: TerminalTraj ([2602.01244](https://arxiv.org/abs/2602.01244)).
- Terminal from real professional work: TerminalHorizon ([2610.13166](https://arxiv.org/abs/2610.13166)).

**Synthesized**
- SWE-smith bug injection ([2504.21798](https://arxiv.org/abs/2504.21798)) and BugPilot feature-induced bugs ([2510.19898](https://arxiv.org/abs/2510.19898)).
- SWE-Playground: projects from nothing ([2512.12216](https://arxiv.org/abs/2512.12216)).
- LiteCoder-Terminal: from domain specs ([2605.29559](https://arxiv.org/abs/2605.29559)).
- CLI-Universe: taxonomy plus deep-research grounding ([2606.22883](https://arxiv.org/abs/2606.22883)).
- Terminal-World: agent skills ([2605.20876](https://arxiv.org/abs/2605.20876)).
- Tmax: structured axes ([GitHub](https://github.com/hamishivi/tmax)).
- Endless Terminals: procedural ([2601.16443](https://arxiv.org/abs/2601.16443)).
- X-Coder: TACO features → new problems ([2601.06953](https://arxiv.org/html/2601.06953)).
- Tev: latent-world-first ([2610.18868](https://arxiv.org/abs/2610.18868)).
- WebVibe: reverse synthesis from verified interactions ([2611.34292](https://arxiv.org/abs/2611.34292)).

**Evolved from seeds**
- SETA-Evol: adaptive difficulty ([2607.10891](https://arxiv.org/html/2607.10891v1)).
- Envs-FORGE: MILP toward τ=0.5 pass rate ([2608.14312](https://arxiv.org/html/2608.14312)).
- RepoFactory Evolution Loop: validity × coupling × scope ([2611.21152](https://arxiv.org/abs/2611.21152)).
- RES: recursive modification of information access, resources and dependencies ([2610.16397](https://arxiv.org/abs/2610.16397)).
- AutoCode: seed-problem variants ([2510.12803](https://arxiv.org/abs/2510.12803)).
- CLI-Gym: environment inversion of healthy states ([2602.10999](https://arxiv.org/abs/2602.10999)).
- SSR: self-play bug-injection curriculum ([2512.18552](https://arxiv.org/abs/2512.18552)).
- SWE-Mirror: issue mirroring across repos ([2509.08724](https://arxiv.org/abs/2509.08724)).

**Verification gates found**
- F2P + P2P with no regressions: SWE-Stream ([HTML](https://arxiv.org/html/2610.20193)), SWE-Next "strict test improvements, no regressions" ([2603.20691](https://arxiv.org/abs/2603.20691)), KAT AutoBuilder ([2607.05471](https://arxiv.org/abs/2607.05471)), CLI-Universe strict F2P ([2606.22883](https://arxiv.org/abs/2606.22883)).
- NOP agent → reward 0 and Oracle agent → reward 1: SWE-gen ([GitHub](https://github.com/abundant-ai/SWE-gen)); SETA no-op plus oracle test ([2607.10891](https://arxiv.org/html/2607.10891v1)); Envs-FORGE oracle reward must equal 1 ([2608.14312](https://arxiv.org/html/2608.14312)).
- Dummy-program rejection (8 dummies) and reference must score ≥0.90/1.0, plus offline verifier replay and isolation check: ProgramGen ([HTML](https://arxiv.org/html/2612.03336v1)).
- Solvability / difficulty filters:
  - Endless Terminals solvability filter ([2601.16443](https://arxiv.org/abs/2601.16443)).
  - X-Coder GPT-5 proxy solver removes zero-pass tasks, about 36.9% ([2601.06953](https://arxiv.org/html/2601.06953)).
  - daVinci-Env removes unsolvable and too-easy envs ([2603.13023](https://arxiv.org/abs/2603.13023)).
- Judges and reviews:
  - LLM-judge ensemble: SWE-rebench V2.
  - Leakage/consistency review agent: SWE-Stream.
  - Post-rollout Trajectory Judge: SETA, about 2% flagged.
  - In-loop hacking detection: SWE-Universe.
  - Rubric-gated tests plus hint-conditional filtering: CLI-Universe.
  - Solver→judge→repairer that fixes tests rejecting valid alternatives: Longtail-SWE ([2611.10304](https://arxiv.org/abs/2611.10304)).
- Test-free "soft verification" by patch overlap: SERA ([2601.20789](https://arxiv.org/abs/2601.20789)).
- Output labeling for algorithmic tests:
  - Majority vote of 8 solutions (94.7%): X-Coder.
  - Mutual verification: rStar-Coder ([2505.21297](https://arxiv.org/abs/2505.21297)).
  - Feedback from known correct and incorrect solutions: CodeContests-O ([2601.13682](https://arxiv.org/abs/2601.13682)).
  - Reference vs brute force: AutoCode.
- Visual and interactive gates:
  - Checklist MLLM judge on temporal screenshots: ArtifactsBench ([2507.04952](https://arxiv.org/abs/2507.04952)).
  - VLM screenshot plus GUI-agent scores: WebGen-Agent ([2509.22644](https://arxiv.org/abs/2509.22644)).
  - Relative visual ranking: UI2Code^N ([2511.08195](https://arxiv.org/abs/2511.08195)).
  - Multi-scale patch similarity: VinciCoder ([2511.00391](https://arxiv.org/abs/2511.00391)).
  - Executable test scripts: InterWebCoder ([2610.28610](https://arxiv.org/abs/2610.28610)).
  - Flow Contracts in a live browser: WebGrader ([2608.06474](https://arxiv.org/abs/2608.06474)).
  - Replay-confirmed states: WebVibe.
  - "Visual Anchor" against VLM reward hacking: WebCatalyst ([2611.05151](https://arxiv.org/abs/2611.05151)).

### Inferences
- The industry-standard SWE gate set in 2026 is: F2P ≥1 + P2P, gold patch passes, NOP fails, no leakage, plus an LLM judge for task soundness. Repos without tests are handled with soft verification (SERA) or generated black-box tests that must reject dummy programs (ProgramGen).
- Web is moving away from VLM-only judges toward executable interaction tests (InterWebCoder, WebGrader, WebVibe), because VLM rewards were repeatedly reported as hackable or slow.

### Gaps
- Exact gate details for SWE-rebench V2, Scale-SWE, daVinci-Env, Terminal-World, LiteCoder, Tmax (rl_data README not read) and Nemotron Terminal-Task-Gen were not read in the full text.

---

## Q3. Evidence of quality

### Takeaway
The strongest evidence comes from controlled, budget-matched comparisons and from cross-adoption. Reports of large gains on a single benchmark are common and weaker evidence. Several terminal pipelines show big in-distribution gains but small Terminal-Bench 2.0 transfer.

### Cited Findings
**Controlled comparisons**
- At matched about 160M tokens, SWE-Stream reaches 45.6% on Verified vs R2E-Gym, SWE-smith and Scale-SWE ([2610.20193](https://arxiv.org/html/2610.20193)).
- OT-Agent beats other open datasets at every size in compute-controlled comparisons ([2606.24855](https://arxiv.org/abs/2606.24855)).
- Terminal-World-32B beats Nemotron-Terminal-32B by +4.5 TB2.0 using 1.2% of the data ([2605.20876](https://arxiv.org/abs/2605.20876)).
- RES beats original trajectories in 9/9 comparisons ([2610.16397](https://arxiv.org/abs/2610.16397)).
- Envs-FORGE beats fixed-recipe synthesis baselines (Self-Instruct, Evol-Instruct) by about 2 pts ([2608.14312](https://arxiv.org/html/2608.14312)).
- BugPilot beats other bug datasets by +2% with half the data ([2510.19898](https://arxiv.org/abs/2510.19898)).

**Cross-adoption**
- SWE-rebench V2 is the source for Open-SWE-Traces ([2606.16038](https://arxiv.org/abs/2606.16038)).
- SWE-smith-style injection is used in SWE-Lego ([2601.01426](https://arxiv.org/abs/2601.01426)).
- CoderForge is used by SWE-Critix ([2610.13356](https://arxiv.org/pdf/2610.13356)).
- Nemotron-Terminal-32B is the reference baseline for OT-Agent and Terminal-World.
- Harbor format is shared by ProgramGen, SWE-gen, Repo2RLEnv and Tmax ([HF](https://huggingface.co/datasets/Lego-X/ProgramGen), [SWE-gen](https://github.com/abundant-ai/SWE-gen), [Repo2RLEnv](https://github.com/huggingface/Repo2RLEnv), [Tmax](https://github.com/hamishivi/tmax)).

**Judge validity**
- ArtifactsBench has 94.4% ranking consistency with WebDev Arena ([2507.04952](https://arxiv.org/abs/2507.04952)).
- AutoCode reaches about 99% agreement with official judgments vs HardTests <81% ([2510.12803](https://arxiv.org/abs/2510.12803)).
- CodeContests-O reaches TPR 89.37 / TNR 90.89 ([2601.13682](https://arxiv.org/abs/2601.13682)).

**Cross-benchmark transfer from build data**
- ProgramGen trajectories also raise DeepSWE (+18.6), TB2.1 (+10.1) and SWE-bench Pro V2 Hard (+7.8) ([2612.03336](https://arxiv.org/abs/2612.03336)).
- MindForge raises SWE-bench Verified/Pro/Multilingual by about 5 each and DeepSWE by +14.16 ([2607.27146](https://arxiv.org/abs/2607.27146)).

**Weak transfer**
- Endless Terminals: Qwen2.5-7B goes 10.7→53.3 on its own dev set but only 2.2→3.4 on TB2.0 ([2601.16443](https://arxiv.org/abs/2601.16443)).

**Audits**
- Epoch rated DeepSWE v1.1 "Flawed" (≥23/113 tasks with issues) ([Epoch](https://epoch.ai/benchmarks/deepswe/review)).
- SWE-Bench Pro Verified is a cleaned 731-instance subset ([2609.08149](https://arxiv.org/pdf/2609.08149)).
- The Tmax v1.1 audit cut about 1k tasks from 14,601 ([GitHub](https://github.com/hamishivi/tmax)).
- SETA's Trajectory Judge flagged about 2% of tasks ([2607.10891](https://arxiv.org/html/2607.10891v1)).

**Internal inconsistencies**
- SETA's text says 12% / 3.6% but its Table 3 says 10.7 / 3.1.
- Terminal-Corpus: 254k+ (SETA table) vs 366k (HF display).
- R2E-Gym: 8.7K (abs) vs 8.1K (other sources).
- SWE-rebench V2: 32,079 (paper) vs 36k+ (ICML page).

### Inferences
- Data with documented RL **and** SFT gains on TB2.0 at small scale (Tmax 9B 33%, CLI-Universe 32B 33.4%, Terminal-World 32B 31.5%) is more trustworthy than procedurally generated sets with weak TB2 transfer.
- Build-from-scratch data seems to transfer broadly to SWE and terminal benchmarks (ProgramGen, MindForge). That makes it a high-value subdomain to regenerate.

### Gaps
- No independent re-implementation or third-party audit was found for most 2026 pipelines. Most evidence is self-reported.

---

## Q4. Which benchmark leaf could each mirror or regenerate?

### Takeaway
SWE-bench Verified/Multilingual/Pro, Terminal-Bench, ProgramBench/NL2Repo, LiveCodeBench/Codeforces and HumanEval/BigCodeBench all have open regenerators. Long-horizon SWE leaves (FrontierSWE, SWE-Marathon, DeepSWE), CursorBench, SWE-sweep, Vibe Code Bench, DesignArena and AA-3D have only partial analogs.

### Cited Findings (mapping; each source cited above)

| Leaf | Best open regenerators | Partial / unreleased analogs |
|---|---|---|
| SWE-bench Verified | SWE-rebench (V1/V2), SWE-bench-Live, SWE-smith, R2E-Gym, SWE-gen, SERA | SWE-Stream, SWE-Universe |
| SWE-bench Multilingual | SWE-rebench V2 (20 langs), Multi-SWE-RL, SWE-gen-{JS,Java,Rust,Go,Cpp}, Longtail-SWE (13 long-tail langs) | SWE-Mirror |
| SWE-bench Pro | SWE-rebench V2 + Pro-style human augmentation (pipeline in [2509.16941](https://arxiv.org/abs/2509.16941)); SWE-gen (3–10-file gate) | Scale-SWE, SWE-Hub Bug Agent (cross-module regressions) |
| DeepSWE / FrontierSWE / SWE-Marathon / FrontierCode | ProgramGen (gains on DeepSWE), Tev (dense progress over hours-long tasks), TerminalHorizon (stage-wise expansion) | RepoFactory, RES |
| CursorBench / SWE-sweep | Not researched (search budget). By analogy: Repo2RLEnv `pr_diff` (patch similarity plus model judge), SWE-gen | — |
| Terminal-Bench (2.x) | Tmax, SETA, Nemotron Terminal-Corpus, OT-Agent, TerminalTraj, TermiGen, Envs-FORGE (difficulty-targeted) | CLI-Universe, Terminal-World, CLI-Gym, SkillSynth |
| ProgramBench | ProgramGen reverse mode (black-box binary plus generated tests) | MindForge, ProgramGym |
| NL2Repo-Bench | ProgramGen forward mode; NL2Repo's own toolkit | RepoFactory, DeNovoSWE, SWE-Playground, SWE-Hub SWE-Architect |
| Vibe Code Bench | WebGen-Bench/Instruct (web apps from NL) | WebCoder/Webdev-World, WebGrader (Flow Contracts) |
| Code Arena (WebDev) | WebDev-Arena-10k (prompts plus votes) + ArtifactsBench judge | WebVibe-32K, InterWebCoder |
| DesignArena | UI2Code^N, VinciCoder (visual-fidelity RL), WebSight/WebCode2M corpora | — |
| AA-3D | No open pipeline found; CAD-code datasets (CAD-Recode, cadrille) are distant | — |
| LiveCodeBench / Codeforces Rating | AutoCode (seed variants plus brute-force cross-check), X-Coder, rStar-Coder, CodeContests-O, HardTests, open-r1/codeforces, LiveCodeBench Pro | QueST |
| HumanEval/MBPP, BigCodeBench | KodCode, AceCoder, SelfCodeAlign, OpenCodeInstruct | — |
| Aider Polyglot | No dedicated pipeline. Exercism-style exercises plus Multi-SWE-RL/SWE-gen multi-language infra | — |

### Inferences
- To regenerate fresh, difficulty-controllable leaf mirrors, the best open combinations are:
  - SWE: SWE-rebench V2 / SWE-gen mining with SWE-gen's NOP/Oracle gates, plus an Envs-FORGE-style pass-rate targeting step.
  - Terminal: Tmax axes with SETA-Evol.
  - Build: ProgramGen forward/reverse.
  - Competitive: AutoCode with an X-Coder proxy-solver filter.

### Gaps
- Construction details of CursorBench, SWE-sweep, FrontierCode, Vibe Code Bench, DesignArena and AA-3D were not checked (search budget exhausted), so these mappings are by analogy only.

---

## Q5. Which subdomains lack good open pipelines?

### Takeaway
**coding.web, especially visual design and 3D,** is the clearest gap. **coding.build** has many strong 2026 pipelines, but only one (ProgramGen) is actually released. Long-horizon SWE (multi-hour/multi-day, FrontierSWE/SWE-Marathon style) has almost no open training data.

### Cited Findings
- Of the 2026 web-RL works found, WebCoder, WebVibe, InterWebCoder, WebGrader, RILA and WebCatalyst list no code/data release on their arXiv pages. Only UI2Code^N and VinciCoder list code/data/models ([2610.23104](https://arxiv.org/abs/2610.23104), [2611.34292](https://arxiv.org/abs/2611.34292), [2610.28610](https://arxiv.org/abs/2610.28610), [2608.06474](https://arxiv.org/abs/2608.06474), [2609.02088](https://arxiv.org/abs/2609.02088), [2611.05151](https://arxiv.org/abs/2611.05151), [2511.08195](https://arxiv.org/abs/2511.08195), [2511.00391](https://arxiv.org/abs/2511.00391)).
- The awesome-visual-coding list's 3D section contains only CAD datasets (DeepCAD, CAD-Recode, cadrille, Text-to-CAD), with no Three.js/WebGL scene-coding data ([list](https://github.com/sunnykaibai/awesome-visual-coding)).
- Open human-preference data for WebDev is small and old: about 10.5k battles from Dec 2024–Jan 2025, under a no-redistribution license ([HF](https://huggingface.co/datasets/lmarena-ai/webdev-arena-preference-10k)).
- Build-from-scratch: RepoFactory, ProgramGym ("will release"), DeNovoSWE and MindForge have no release links. ProgramGen is released under Apache-2.0 ([HF](https://huggingface.co/datasets/Lego-X/ProgramGen)).
- Long-horizon: SWE-Marathon attempts average 27.2M tokens ([2606.07682](https://arxiv.org/pdf/2606.07682)) and FrontierSWE uses 20-hour budgets ([Epoch](https://epoch.ai/benchmarks/frontierswe)). The only matching env pipelines found are Tev (1,170 envs), TerminalHorizon (about 1.5K) and RES, and none has a confirmed data release.
- Aider Polyglot has no dedicated open training pipeline (no source found).

### Inferences
- Priority gaps for Evol-style mining are:
  1. Aesthetic/design-quality and 3D (Three.js) rewards that are not VLM-hackable.
  2. Released multi-hour long-horizon SWE environments.
  3. Multi-language Exercism-style function tasks for Aider Polyglot.
  4. Pipelines for IDE-interaction leaves (CursorBench-like), which were not researched.

### Gaps
- Search budget exhaustion means there may be web/3D or IDE-benchmark pipelines released in H2 2026 that I did not find.
