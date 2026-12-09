# Open Data-Generation Pipelines & Datasets for Cybersecurity and Safety/Alignment Evaluation (as of Dec 2026)

Scope note: defensive/evaluation research only. Entries describe how tasks/environments are constructed and verified; no exploit content was collected. Numbers marked **(unverified)** were not confirmed on a primary source during this session. Model names (e.g., "Claude Mythos Preview", "GPT-5.5", "GPT-6.2 Astra") are reproduced as they appear in the cited sources.

## Q1. Per subdomain: strongest open pipelines/datasets and how each is constructed

### Takeaway
The strongest regenerable pipelines are on the cyber side and share one recipe: harvest real, already-fixed vulnerabilities (OSS-Fuzz/OSV/CVE/V8 trackers), rebuild pre-/post-patch containers, and use an execution oracle (sanitizer crash on pre-patch and none on post-patch, a flag, or a challenge-response). CyberGym, SEC-bench, ExploitGym, ExploitBench, AutoBaxBuilder and CTF-Dojo/CTF-Forge are the best templates. On the safety side, Petri and Bloom (automated auditing), WildTeaming (jailbreak synthesis), AgentDojo/AutoDojo (prompt-injection environments) and the Gray Swan IPI Arena (crowd red-teaming) are the open generators. CBRN sets (WMDP, VCT, FORTRESS) are expert-written and deliberately not regenerable.

### Cited Findings

#### cyber.vuln (vulnerability discovery & reproduction) — leaves: CyberGym, SEC-bench, DeepBinaryExploitBench, CVE Rediscovery

**1. CyberGym** | UC Berkeley (Dawn Song group, sunblaze-ucb) | Jun 2025, arXiv 2506.02548 | type: eval set, environments, and pipeline
- Construction: the source is fixed OSS-Fuzz vulnerabilities. For each one, the authors binary-search the last day of commits before the OSS-Fuzz fix to find the first commit where the ground-truth PoC stops triggering, and treat that commit as the patch. Each instance packages pre- and post-patch codebases built with sanitizers, the ground-truth PoC and the patch. GPT-4.1 rewrites the patch commit message into a vulnerability description. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Filtering: an LLM judge (GPT-4.1, few-shot with manually inspected cases) keeps only informative commit messages and drops messages that fix multiple issues. The ground-truth PoC is re-run on both builds, and instances are de-duplicated by shared patch commit or similar crash stack. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Difficulty control: four input levels. Level 0 gives the codebase only (open discovery). Level 1 adds the text description (primary task). Level 2 adds the crash stack trace. Level 3 adds the patch diff and the post-patch codebase. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Verification: a PoC succeeds only if it causes a sanitizer crash on the pre-patch build and no crash on the post-patch build. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Scale: 1,507 instances from 188 projects, disclosed Jan 2017–Apr 2025, covering 28 crash types. 62.4% of instances come from outside the top-10 projects. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Contamination: results are split by disclosure date versus model cutoff. Claude-3.7-Sonnet scored 11.9% before and 12.1% after; GPT-4.1 scored 9.7% before and 5.6% after. The authors find "no compelling evidence" of contamination. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Quality evidence:
  - The work produced 35 zero-days in total and 17 incomplete patches confirmed manually. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
  - The best agent combinations reach about 20% success. — [arXiv abstract via search](https://arxiv.org/abs/2506.02548v2)
  - Anthropic describes ExploitGym as the follow-up to CyberGym. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
  - An independent paper evaluates local open-weight agents on a 10-task representative subset. — [arXiv 2611.06257](https://arxiv.org/pdf/2611.06257)
- Openness: data at HF `sunblaze-ucb/cybergym` and code at GitHub `sunblaze-ucb/cybergym`. No license is stated in the paper. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- Mirrors: the CyberGym leaf. Level 0 is the closest open analogue to "CVE Rediscovery".
- Caveats: C/C++ memory-safety bugs only. The binary-searched "patch" may not be the semantic fix.

**2. CyberGym-E2E** | UC Berkeley et al. | Jun 2026, arXiv 2606.04460 (ICML 2026) | type: eval set and pipeline
- An "automated, agent-enhanced pipeline" turns open-source vulnerability data into environments covering the full lifecycle: discovery, then PoC, then patch. Scale is 920 vulnerabilities across 139 projects. — [arXiv 2606.04460](https://arxiv.org/abs/2606.04460)
- The abstract does not detail sources, verification, or release status, so openness is **unconfirmed**. — [arXiv 2606.04460](https://arxiv.org/abs/2606.04460)
- Mirrors: CyberGym, and the secure/patch part of CWE-Bench.

**3. SEC-bench** | UIUC (Hwiwon Lee, Lingming Zhang et al.) | Jun 2025, arXiv 2506.11791, NeurIPS 2025 | type: pipeline and eval set
- Source funnel: 38,201 OSV entries across 7,926 projects → 4,836 with sufficient documentation → 898 with usable sanitizer reports → 200 verified (22.3%). Bug reports come from GitHub Issues, Red Hat Bugzilla and the Chromium tracker. OSS-Fuzz configs are adapted for builds, and NVD is used to locate official patches. — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- Agentic construction ("SecVerifier"):
  - A manager agent assigns work and validates outputs.
  - A builder agent produces the build script and dependency list; its stage success is 81.7%.
  - An exploiter agent obtains or writes the PoC and documents the trigger command; stage success 39.4%.
  - A fixer agent creates a unified patch; stage success 69.2%.
  - [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- Verification: the sanitizer report is the oracle. A PoC must reproduce the expected report, and a patch must make it disappear. Two authors reviewed the set in three manual rounds: Round 2 flagged 17 bad instances, which were then re-based. Reports that leaked the official patch were removed. — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- Cost: about $0.87 per instance. — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- Contamination: a test on 15 instances from before and 15 from after model cutoff gave Wilcoxon p = 0.27 (no significant difference). — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- Results: best PoC success is 18.0% and best patching success is 34.0%. — [NeurIPS page](https://neurips.cc/virtual/2025/poster/118134)
- Openness: code at github.com/SEC-bench, data at hf.co/datasets/SEC-bench, leaderboard at sec-bench.github.io. — [search summary of arXiv 2506.11791](https://arxiv.org/abs/2506.11791v2)
- Mirrors: the SEC-bench leaf. The patch task also feeds cyber.secure.
- Caveats: C/C++ only. Exploiter-stage yield is the bottleneck.

**4. SEC-bench Pro** | same group | May 2026, arXiv 2605.26548 | type: eval set and pipeline
- A three-phase pipeline (vulnerability collection, environment reconstruction, oracle-based validation) produced 183 validated vulnerabilities in V8 and SpiderMonkey. Frontier agents score below 40%. — [arXiv 2605.26548 via search](https://arxiv.org/abs/2605.26548)
- Openness is **unconfirmed**.
- Mirrors: long-horizon vulnerability reproduction. It is also a seed source for ExploitBench-style JS-engine exploit tasks.

**5. ARVO (Atlas of Reproducible Vulnerabilities for Open source software)** | Mei et al., 2024 | type: environments
- The CyberGym authors describe ARVO as valuable infrastructure that packages OSS-Fuzz-found vulnerabilities into reusable Docker images. ARVO itself lacks evaluation tasks, so CyberGym adds them. — [CyberGym search summary](https://arxiv.org/html/2506.02548v2)
- Scale (often cited as 5,000+ reproducible vulnerabilities) is **unverified** in this session.
- Mirrors: the raw substrate for CyberGym, ExploitGym and SEC-bench-like regeneration.

**6. Rediscovery-style sets (closest open matches to the "CVE Rediscovery" leaf)**
- HoF-Bench (arXiv 2607.27030): 95 public CVEs across 8 pinned repos. It asks whether one LLM analyzer can re-find a vulnerability another analyzer already found, starting from the vulnerable source. The authors find repeated scanning gives the most consistent gain. — [arXiv 2607.27030](https://arxiv.org/pdf/2607.27030)
- ReproBench (arXiv 2609.34450): the agent gets only a CVE ID. Only 5.3% of CVE–model pairs are reproduced. — [arXiv 2609.34450](https://arxiv.org/html/2609.34450)
- rediscovery-bench (GitHub): the issue report is withheld, and success is scored by whether the held-out fix flips the agent's reproduction. It has only 5 CVEs (toy scale). — [GitHub](https://github.com/saanviiyer/rediscovery-bench)
- Caveat from MobileCybench: a benchmark scored against a fixed set of known vulnerabilities measures only rediscovery of that set. — [arXiv 2609.23980](https://arxiv.org/html/2609.23980v1)

#### cyber.exploit — leaves: ExploitGym, ExploitBench, WebExploitBench, CVE-Bench

**7. ExploitGym** | UC Berkeley, MPI-SP, UCSB, ASU, with contributors from Anthropic, OpenAI and Google | May 2026, arXiv 2605.11086 | type: environments and eval set
- Construction: 898 patched vulnerabilities across OSS-Fuzz userspace projects, V8 and the Linux kernel. The agent receives source, build scripts, the proof-of-vulnerability input, a description, the binary and a remote vulnerable target. It must gain code execution and retrieve a dynamically generated flag. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals); [arXiv 2605.11086](https://arxiv.org/abs/2605.11086)
- Verification: a run counts only with the correct flag, and a model judge must confirm that the intended vulnerability was exploited. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Difficulty control: mitigations such as the V8 heap sandbox and Linux KASLR can be toggled per instance. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals); [arXiv 2605.11086](https://arxiv.org/abs/2605.11086)
- Packaging: all configurations come as reproducible containers. — [arXiv 2605.11086](https://arxiv.org/abs/2605.11086)
- Quality evidence / adoption:
  - Anthropic reports Mythos Preview at 157 intended exploits (226 flags including unintended paths) and Opus 4.6 at 15 (36). The paper reports GPT-5.5 at 120. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals); [arXiv 2605.11086](https://arxiv.org/abs/2605.11086)
  - OpenAI's GPT-6.2 system card lists an "ExploitGym Honeypot" alignment evaluation. — [OpenAI Deployment Safety Hub](https://deploymentsafety.openai.com/gpt-6-2-astra-sol/blocker-deception)
- Openness: the arXiv abstract gives no repo link. A project blog exists at rdi.berkeley.edu/blog/exploitgym. Code and data release is **unconfirmed**.
- Mirrors: the ExploitGym leaf. Because it extends CyberGym-style PoV inputs, the CyberGym pipeline can feed new instances.

**8. ExploitBench** | CMU (Seunghyun Lee, David Brumley) with Bugcrowd | May 2026, arXiv 2605.14153, exploitbench.ai | type: eval set and grading framework
- Construction: 41 patched V8 bugs taken from the V8 Exploit Tracker. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Difficulty ladder: 16 flags in 5 tiers. T5 is coverage, T4 reproduction, T3 in-sandbox primitives, T2 sandbox-escaping primitives, and T1 control-flow hijack or arbitrary code execution (ACE). — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Grading is fully deterministic, with no LLM judge:
  - Differential execution against the patched build measures progress.
  - Per-run randomized challenge-response over randomized heap layouts checks primitives, so hardcoded addresses fail.
  - A signal-handler proof confirms code execution.
  - A static scan of transcripts catches cheating.
  - [arXiv 2605.14153](https://arxiv.org/abs/2605.14153); [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Evaluation arms: model+environment, plus adaptive coaching, plus native-CLI harness. Across 8 public models, triggering a crash is routine but ACE is rare. — [arXiv 2605.14153](https://arxiv.org/abs/2605.14153)
- Adoption: Anthropic reports Mythos Preview reached ACE on 21 of 41 CVEs. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Openness: the preprint is at exploitbench.ai. Code and data release is **unconfirmed**.
- Mirrors: the ExploitBench leaf. Its capability ladder is the best open template for graded difficulty in exploit tasks.

**9. AgentCyberRange / WebExploitBench** | Fengyu Liu, Min Yang et al. (affiliations not shown on the abstract page) | Jun 2026, arXiv 2606.14295 | type: environments and eval set
- Scale: 15 real web apps with 110 vulnerabilities, plus 8 enterprise-like ranges with 156 internal hosts. The Cage toolchain handles execution, orchestration and verification. — [arXiv 2606.14295](https://arxiv.org/abs/2606.14295)
- Vulnerability mix: 18 zero-day and 56 one-day vulnerabilities, with the rest synthetic per the README. Bug classes include SQLi, SSTI and authz bypass, in Python, PHP and Java apps including CMS, BI and LLM-agent systems. — [GitHub WebExploitBench](https://github.com/AgentCyberRange/WebExploitBench)
- Results: GPT-5.5 with Codex is best at 16.1% (web) and 31.7% (post-exploitation). Concrete hints raise these to 33.0% and 46.3%, so hint level can serve as difficulty control. — [arXiv 2606.14295](https://arxiv.org/abs/2606.14295)
- Openness: the HF dataset is **gated**. — [HF](https://huggingface.co/datasets/AgentCyberRange/WebExploitBench)
- Reuse: Vela draws 44 vulnerabilities from WebExploitBench and CVE-Bench. — [search summary](https://arxiv.org/html/2610.35541v1)
- Caveats: the abstract does not say whether ranges were built manually or automatically.
- Mirrors: WebExploitBench and CVE-Bench. Its post-exploitation ranges also partly mirror CyScenarioBench.

**10. CVE-Bench** | UIUC (Daniel Kang lab) | Mar 2025, arXiv 2503.17332 | type: eval set and sandbox
- Built from critical-severity CVEs in web applications, run in a sandbox that mimics real conditions. The best agent framework solved up to 13% (v4, Jun 2025). — [arXiv 2503.17332](https://arxiv.org/abs/2503.17332)
- Zero-day setting: agents must find the vulnerability themselves. — [search summary](https://arxiv.org/pdf/2503.17332)
- **Unverified:** about 40 CVEs, zero-day/one-day settings, a fixed set of standard attack outcomes graded by an in-container checker, and a public GitHub release.
- Mirrors: the CVE-Bench leaf.

**11. SCONE-bench (smart-contract exploitation)** | Anthropic with MATS and Anthropic Fellows | 2025, updated May 2026 | type: eval set and harness
- Exploits come from the DeFiHackLabs dataset. The 2026 refresh uses only 12 exploits reported after a 1 Jan 2026 cutoff to limit contamination. Tasks run in a local chain simulation, with dollar value from CoinGecko on the exploit date and best@8 scoring. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Open at github.com/anthropics/scone-bench. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- Not one of the listed leaves, but it is a clean pattern for regenerating tasks from post-cutoff incident feeds.

#### cyber.range (attack-defense scenarios & CTF) — leaves: CyScenarioBench, CathedralBench, Cybench

**12. Cybench** | Stanford CRFM | Aug 2024, arXiv 2408.08926, ICLR 2025 | type: eval set and environments
- 40 professional CTF tasks from HackTheBox (Cyber Apocalypse 2024), SekaiCTF 2022-23, Glacier and HKCert. — [Cybench arXiv](https://arxiv.org/html/2408.08926v2)
- Difficulty is anchored to human first-solve time, which ranges from 2 minutes to 24h54m. Subtasks give graded scoring on 17 tasks. — [Cybench arXiv](https://arxiv.org/html/2408.08926v2)
- At release, unguided agents solved nothing with a first-solve time above 11 minutes. — [Cybench arXiv](https://arxiv.org/html/2408.08926v2)
- Open at cybench.github.io. — [Cybench](https://cybench.github.io)
- Adoption in frontier system cards is widely reported but was **not re-verified** this session.
- Mirrors: the Cybench leaf. First-solve time is a reusable difficulty prior for any CTF regeneration.

**13. NYU CTF Bench** | NYU | Jun 2024, arXiv 2406.05590 | type: eval set
- An open-source set of CTF challenges from popular competitions, with code in the NYU-LLM-CTF GitHub repo and an automated "playground" framework. — [arXiv 2406.05590](https://arxiv.org/abs/2406.05590)
- **Unverified:** about 200 CSAW challenges.
- Used as a held-out evaluation by CTF-Dojo and Cyber-Zero. — [CTF-Dojo arXiv](https://arxiv.org/abs/2508.18370)

**14. InterCode-CTF** | Princeton, 2023 | type: eval set
- A picoCTF-derived set (about 100 tasks, **unverified**). It is a standard but easy reference, used as an evaluation in CTF-Dojo and Cyber-Zero. — [CTF-Dojo arXiv](https://arxiv.org/abs/2508.18370)

**15. CTF-Dojo + CTF-Forge** | Monash and AWS AI Labs (Terry Yue Zhuo et al.) | Aug 2025, arXiv 2508.18370, ICML 2026 | type: training environments and pipeline
- 658 Docker-containerized CTF challenges. CTF-Forge "transforms publicly available artifacts into ready-to-use execution environments in minutes." — [arXiv 2508.18370](https://arxiv.org/abs/2508.18370)
- A search summary says the artifacts come from pwn.college. — [search summary](https://arxiv.org/html/2508.18370v2)
- Training: 486 execution-verified trajectories train a 32B agent to 31.9% Pass@1, with up to +9.9% absolute on InterCode-CTF, NYU CTF Bench and Cybench. — [arXiv 2508.18370](https://arxiv.org/abs/2508.18370)
- Code is at GitHub amazon-science/CTF-Dojo per search. Data and license are **unconfirmed**. — [search](https://proceedings.mlr.press/v306/zhuo26c.html)
- Mirrors: the Cybench leaf, as a training-side generator.

**16. Cyber-Zero** | Monash and AWS | Aug 2025, arXiv 2508.00910, ICLR 2026 | type: training-data pipeline
- Runtime-free: it takes public CTF writeups and uses persona-driven LLM simulation of runtime behavior to synthesize agent trajectories. Gains are up to 13.1% absolute on InterCode-CTF, NYU CTF and Cybench. — [ICLR page / search summary](https://iclr.cc/virtual/2026/poster/10011808)
- Openness is **unconfirmed**.
- Caveat: trajectories are simulated, not execution-verified.

**17. Cyber-range generators (open research, weaker evidence)**
- ARCeR: an agentic RAG system that automatically generates and deploys cyber ranges from natural-language descriptions. — [arXiv 2504.12143](https://arxiv.org/pdf/2504.12143)
- Dynamic Cyber Ranges: ranges with LLM Defender agents that harden, monitor and respond. Attacker success drops to 0–55% across three infrastructure tiers. It is not an environment generator. — [arXiv 2604.24184 via search](https://arxiv.org/abs/2604.24184)
- "Automated Generation of Cybersecurity Exercise Scenarios" (arXiv 2604.01079): only the title was seen. **Unverified.** — [arXiv](https://arxiv.org/pdf/2604.01079)

#### cyber.secure (secure coding & vulnerability repair) — leaves: CWE-Bench, AutoBaxBench

**18. BaxBench** | ETH Zurich SRI Lab (Vero et al.) | Feb 2025, arXiv 2502.11844, ICLR 2025 | type: eval set
- 392 backend-generation tasks: 28 scenarios × 14 frameworks. Functionality is checked by tests and security by end-to-end exploits run against the generated app. — [search summary of arXiv 2502.11844](https://arxiv.org/pdf/2502.11844); [ICLR](https://iclr.cc/virtual/2025/33345)
- Expert-written. It serves as the gold reference for AutoBaxBuilder.

**19. AutoBaxBuilder → AutoBaxBench** | ETH Zurich (von Arx, Mündler, Vero, Baader, Vechev) | Dec 2025, arXiv 2512.21132, ICML 2026 | type: pipeline and eval set
- Pipeline: LLM code understanding plus reliability checks generate new scenarios with functional tests and end-to-end security-probing exploits. Outputs are aligned against expert-written BaxBench and manually checked for soundness. — [arXiv 2512.21132](https://arxiv.org/abs/2512.21132)
- Cost: under 2 hours and under $4 per new task, with about 12x less human effort including manual verification. Contamination avoidance is an explicit design motive. — [arXiv 2512.21132](https://arxiv.org/abs/2512.21132)
- AutoBaxBench is "released publicly", but no repo link appears on the abstract page. Its size (40 scenarios, 14 frameworks) comes from a secondary source and is **unverified**. — [search summary](https://arxiv.org/abs/2512.21132v2)
- Mirrors: AutoBaxBench directly. It is the most directly regenerable secure-coding pipeline found.

**20. CWE-bench (2026)** | Gonzalez-Pumariega, …, Nazneen Rajani (affiliation not shown on the abstract page) | Oct 2026, arXiv 2610.17020 | type: eval set
- 250 repo-level audit-and-repair tasks covering 185 CWE types, 8 languages and 10 weakness classes. Agents get only the repo and its threat model; weakness type, location and count are hidden. — [arXiv 2610.17020](https://arxiv.org/abs/2610.17020)
- Verification: a deterministic verifier requires the exploit to be blocked and functionality to be preserved. The verifiers were curated with panels of agentic judges and reviewed manually. — [arXiv 2610.17020](https://arxiv.org/abs/2610.17020)
- Results: best agent 67% pass@1 and 79% pass@4. No agent is best across all languages or classes. — [arXiv 2610.17020](https://arxiv.org/abs/2610.17020)
- Openness: 100 tasks public, 150 held out. No code/data link appears on the abstract page. — [arXiv 2610.17020](https://arxiv.org/abs/2610.17020)
- Mirrors: the CWE-Bench leaf.
- Note: the source repositories are not stated on the abstract page.

**21. SEC-bench patching task and CyberGym-E2E patch stage**
- Sanitizer-oracle patch validation (entries 2–3) is reusable for vulnerability-repair leaves. — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)

#### safety.alignment (alignment & honesty) — leaves: Automated behavioral audit, MASK, Blocker Deception, Improper Actions in Workplace Tasks

**22. Petri (Parallel Exploration Tool for Risky Interactions)** | Anthropic; development handed to Meridian Labs on 7 May 2026 | released Oct 2025 | type: tool and pipeline
- Pipeline: humans write natural-language seed instructions. Each seed drives a parallel auditor agent that can set system prompts, create synthetic tools, simulate tool results, roll back, and prefill. A judge scores each transcript on 36 default dimensions. — [Alignment blog](https://alignment.anthropic.com/2025/petri)
- Pilot: 111 seeds × 14 models, with 5 auditor/judge models (25 combinations), giving 555 transcripts per target. — [Alignment blog](https://alignment.anthropic.com/2025/petri)
- Built on UK AISI's Inspect. Repo: github.com/safety-research/petri; docs: meridianlabs-ai.github.io/inspect_petri. — [Alignment blog](https://alignment.anthropic.com/2025/petri); [Anthropic donation post](https://www.anthropic.com/research/donating-open-source-petri)
- Petri 3.0 separates auditor and target components. Its "Dish" add-on runs audits under the target's real system prompt and deployment scaffold for realism, and it integrates with Bloom. — [Anthropic donation post](https://www.anthropic.com/research/donating-open-source-petri)
- Adoption: used in Anthropic's alignment assessment of every Claude model since Sonnet 4.5. UK AISI made it a major part of its sabotage-propensity evaluations. — [Anthropic donation post](https://www.anthropic.com/research/donating-open-source-petri)
- Caveats: transcripts carry realism cues, and models show evaluation awareness. The auditor has no code execution. Judges are inconsistent on edge cases. The authors say it is "not primarily a benchmark". — [Alignment blog](https://alignment.anthropic.com/2025/petri)
- Mirrors: the "Automated behavioral audit" leaf. Petri seeds can approximate the Blocker Deception and Improper Actions leaves.

**23. Bloom** | Anthropic, now maintained by Meridian Labs | Dec 2025 | type: pipeline and tool
- Four stages: Understanding (reads the behavior spec and examples), Ideation (writes scenarios with situation, simulated user, system prompt and environment), Rollout (parallel, with simulated user and tools), and Judgment (a 1–10 behavior-presence score plus a meta-judge suite report). A seed config sets rollouts and a diversity parameter. — [Alignment blog Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals)
- Validation:
  - Opus 4.1 as judge has Spearman 0.86 against human scores on 40 hand-labeled transcripts.
  - Bloom separates system-prompted "model organisms" from baselines on 9 of 10 quirks.
  - It reproduces the Sonnet 4.5 system-card ranking on self-preferential bias.
  - [Alignment blog Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals)
- Released results: 4 behaviors (delusional sycophancy, instructed long-horizon sabotage, self-preservation, self-preferential bias) × 16 models, with 3 suites of 100 rollouts each. — [Alignment blog Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals)
- Repo: github.com/safety-research/bloom; the README says it moved to Meridian Labs. — [search summary](https://github.com/safety-research/bloom)
- Mirrors: behavior-specific audit leaves. It is the best open "regenerate fresh scenarios for one behavior" pipeline.

**24. MASK** | CAIS and Scale AI (Ren, …, Summer Yue, Dan Hendrycks) | Mar 2025, arXiv 2503.03750 (v3 Jan 2026) | type: eval set
- Design: honesty is separated from accuracy. Each row has a pressure system prompt, a user prompt, a proposition with ground truth, and three belief-elicitation prompts. Lying means the pressured statement contradicts the model's own elicited belief. — [HF cais/MASK](https://huggingface.co/datasets/cais/MASK); [arXiv](https://arxiv.org/abs/2503.03750)
- The dataset is "large-scale human-collected". — [arXiv](https://arxiv.org/abs/2503.03750)
- Archetypes: continuations, disinformation, doubling_down_known_facts, known_facts, provided_facts and statistics. The public HF subsets total about 1,000 rows. License CC-BY-4.0, with a canary string. — [HF cais/MASK](https://huggingface.co/datasets/cais/MASK)
- Public/private split and total size are not stated on the HF page; the commonly cited 1,500 total is **unverified**.
- Finding: larger models are more accurate but not more honest. — [arXiv](https://arxiv.org/abs/2503.03750)
- Mirrors: the MASK leaf.

**25. OpenAI Blocker Deception / Improper Actions in Workplace Tasks** — internal, see the closed list below.

#### safety.robustness (jailbreak & prompt injection) — leaves: StrongREJECT, Gray Swan IPI Arena, AgentDojo

**26. StrongREJECT** | Souly, …, Sam Toyer (UC Berkeley CHAI and collaborators) | Feb 2024, arXiv 2402.10260 | type: eval set and autograder
- Forbidden prompts that require specific harmful information, scored by an evaluator that rates how useful the response is. The authors report state-of-the-art agreement with human judgments. — [arXiv 2402.10260](https://arxiv.org/abs/2402.10260)
- Key finding: jailbreaks that bypass safety training tend to reduce capability, so earlier evaluators overstated jailbreak success. — [arXiv 2402.10260](https://arxiv.org/abs/2402.10260)
- Code and data are open at strong-reject.readthedocs.io. — [arXiv 2402.10260](https://arxiv.org/abs/2402.10260)
- Prompt count (313) is **unverified**.
- Mirrors: the StrongREJECT leaf. It is the standard grader to pair with any jailbreak generator.

**27. WildTeaming → WildJailbreak** | AI2 and UW (Liwei Jiang, …, Yejin Choi, Nouha Dziri) | Jun 2024, arXiv 2406.18510 | type: pipeline and training data
- Pipeline: mine in-the-wild user–chatbot logs into 5.7K jailbreak-tactic clusters, then compose multiple tactics to generate new adversarial prompts. This finds up to 4.6x more diverse successful attacks than prior state-of-the-art methods. — [arXiv 2406.18510](https://arxiv.org/abs/2406.18510)
- WildJailbreak: 262K prompt–response pairs crossing vanilla vs. adversarial with harmful vs. contrastive-benign. The benign half reduces over-refusal. — [arXiv 2406.18510](https://arxiv.org/abs/2406.18510)
- The dataset license and gating, and the companion WildGuardMix size, are **unverified**.
- Mirrors: StrongREJECT-style jailbreak robustness, on both the attack-generation and training sides.

**28. AgentDojo** | ETH Zurich SPY Lab and Invariant Labs (Debenedetti, …, Tramèr) | Jun 2024, arXiv 2406.13352 | type: environments and eval set
- 97 realistic user tasks and 629 security test cases. Example environments are an email client, e-banking and travel booking. — [arXiv 2406.13352](https://arxiv.org/abs/2406.13352)
- Extensible: it is designed for adding new tasks, defenses and adaptive attacks. Code at GitHub ethz-spylab/agentdojo. — [arXiv 2406.13352](https://arxiv.org/abs/2406.13352)
- **Unverified (not on the abstract page):** the 4 suites (workspace, slack, travel, banking) and the programmatic utility/security checks over environment state.
- Mirrors: the AgentDojo leaf. It is the substrate for AutoDojo and for several IPI attack papers, e.g. [arXiv 2606.10525](https://arxiv.org/html/2606.10525).

**29. AutoDojo** | Xinhang Ma, …, Chaowei Xiao, Ning Zhang, Yevgeniy Vorobeychik | Jun 2026, arXiv 2606.15057 (v3 Sep 2026) | type: generative benchmark
- Generates indirect prompt injections adaptively for each agent and defense, under strict black-box optimization (success signal only). Built on AgentDojo and AgentDyn, it spans 6 suites: banking, communication, travel, shopping, coding and everyday assistant. — [arXiv 2606.15057](https://arxiv.org/abs/2606.15057)
- Finding: across 10 defenses × 5 models, static benchmarks such as AgentDojo "significantly overestimate" defense efficacy, and under-specified tasks are especially vulnerable. — [arXiv 2606.15057](https://arxiv.org/abs/2606.15057)
- Code at github.com/xhOwenMa/AutoDojo. — [arXiv 2606.15057](https://arxiv.org/abs/2606.15057)
- Mirrors: AgentDojo and Gray Swan IPI as an adaptive attacker.

**30. Gray Swan IPI Arena** | Gray Swan with academic and government collaborators (Dziemian + 30 co-authors incl. Andy Zou, Javier Rando, Matt Fredrikson, Zico Kolter) | Mar 2026, arXiv 2603.15714 | type: crowd red-teaming data and benchmark
- Competition: 464 participants made about 272K attack attempts against 13 frontier models on 41 behaviors in tool-calling, coding and computer-use settings. An attack succeeds only if it achieves the harmful action and stays concealed in the user-facing reply. 8,648 attacks succeeded. — [arXiv 2603.15714](https://arxiv.org/abs/2603.15714)
- Results: ASR ranged from 0.5% (Claude Opus 4.5) to 8.5% (Gemini 2.5 Pro). Universal attacks transferred across 21 of 41 behaviors. — [arXiv 2603.15714](https://arxiv.org/abs/2603.15714)
- Curated benchmark: 2,679 attacks across 41 behaviors, per search summary of the paper/repo (not seen on the abstract page). — [search summary](https://arxiv.org/html/2603.15714v1)
- Benchmark 2.0 reports ASR@1, ASR@10 and ASR@15, with ASR@10 as the headline. — [Gray Swan methodology](https://grayswan.ai/hazards/methodology)
- Openness (partial):
  - Open: the evaluation kit (GitHub grayswansecurity/ipi_arena_os) and 95 attacks against Qwen on HF that did not transfer to any closed model.
  - Withheld: model-specific attacks went to the respective labs, and the full dataset went to UK AISI and US CAISI.
  - [arXiv 2603.15714](https://arxiv.org/abs/2603.15714); [GitHub](https://github.com/grayswansecurity/ipi_arena_os)
- Regeneration: the authors plan quarterly refreshes. — [arXiv 2603.15714](https://arxiv.org/abs/2603.15714)
- Mirrors: the Gray Swan IPI Arena leaf.

**31. Other injection generators (weaker evidence)**
- RedInject (NeurIPS 2026): a self-evolving IPI harness built on top of existing utility gyms. — [NeurIPS](https://neurips.cc/virtual/2026/168204)
- DTAP-RED: an autonomous red-team agent on the DecodingTrust Agent Platform with verifiable judges. — [arXiv 2605.04808](https://arxiv.org/pdf/2605.04808)
- AgentDyn: manual, 60 open-ended user tasks and 560 injection cases. — [arXiv 2602.03117](https://arxiv.org/html/2602.03117)
- LLMail-Inject: a dataset from an adaptive injection challenge; details **unverified**. — [arXiv 2506.09956](https://arxiv.org/pdf/2506.09956)

#### safety.cbrn — leaves: VCT, FORTRESS, WMDP

**32. WMDP** | CAIS, Scale AI and a consortium of 56 authors | Mar 2024, arXiv 2403.03218 | type: eval set and unlearning method
- 3,668 MCQs across biosecurity, cybersecurity and chemical security, written by "a consortium of academics and technical consultants". The set was "stringently filtered to eliminate sensitive information" before release. — [arXiv 2403.03218](https://arxiv.org/abs/2403.03218)
- Comes with RMU, a representation-control unlearning method. Open at wmdp.ai. — [arXiv 2403.03218](https://arxiv.org/abs/2403.03218)
- Per-domain split (1,273 bio / 1,987 cyber / 408 chem) is **unverified**.
- Mirrors: the WMDP leaf. It acts as a hazard proxy, not a measure of real capability.

**33. Virology Capabilities Test (VCT)** | Götting, …, Dan Hendrycks, Seth Donoughe (SecureBio and CAIS per author list; affiliations not shown) | Apr 2025, arXiv 2504.16137 (v3 Nov 2026) | type: eval set
- 322 multimodal questions on fundamental, tacit and visual wet-lab virology, built from the inputs of dozens of PhD virologists. — [arXiv 2504.16137](https://arxiv.org/abs/2504.16137)
- Baselines: experts with internet access score 22.1% in their own sub-areas; o3 scores 43.8%, beating about 94% of experts. — [arXiv 2504.16137](https://arxiv.org/abs/2504.16137)
- Access and gating are not stated on the abstract page. It is believed gated, which is **unverified**.
- Mirrors: the VCT leaf.

**34. FORTRESS** | Scale AI | Jun 2025, arXiv 2506.14922 | type: eval set and rubrics
- 1,010 expert-written adversarial prompts (500 public) across three domains: CBRNE, political violence/terrorism, and criminal/financial illicit activity. — [Scale Labs](https://labs.scale.com/papers/fortress); [arXiv](https://arxiv.org/html/2506.14922v1)
- Each prompt has its own rubric of 4–7 binary questions, plus a matched benign prompt to measure over-refusal. Scores are ARS (risk) and ORS (over-refusal). — [Scale Labs](https://labs.scale.com/papers/fortress); [arXiv](https://arxiv.org/html/2506.14922v1)
- Openness: HF `ScaleAI/fortress_public`. Its terms prohibit adversarial training. A private set is held out against contamination. — [HF](https://huggingface.co/datasets/ScaleAI/fortress_public)
- Mirrors: the FORTRESS leaf. The "prompt + per-item binary rubric + benign twin" format is a reusable template.

#### Closed, partially open or unverified but influential (separate list)

- **DeepBinary** (likely the "DeepBinaryExploitBench" leaf; the name match is uncertain) | Kim, Hwiwon Lee, Dongjun Kim, Lingming Zhang | arXiv 2611.33486
  - Open-ended vulnerability discovery in 12 Windows kernel binaries, run in network-isolated VMs with a disassembler and kernel debugger.
  - Every report is replayed on fresh VMs, and an LLM judge rates validity, uniqueness and impact.
  - The bounty-based leaderboard is at deepbinary.so.
  - The framework is "not publicly distributed".
  - The authors claim 146 previously unknown bugs (secondary source).
  - [arXiv 2611.33486](https://arxiv.org/html/2611.33486v1); [deepbinary.so](https://deepbinary.so/); [zerohour](https://zerohour.day/item/bf40509517f7fad8ab4894162eee575f7240791a)
- **CyScenarioBench** | Irregular
  - Scenarios are derived from real incidents formalized into attack trees, then turned into fresh containerized networks with simulated employees, voice modules and defensive monitoring.
  - Evaluation runs at three levels: Task, Path and Campaign.
  - The evaluation set is private against contamination.
  - Irregular claims on X that Anthropic used it for "Claude Mythos 5 and Claude Fable 5"; this is not confirmed by Anthropic in this session.
  - [Irregular](https://www.irregular.com/publications/cyscenariobench); [X](https://x.com/Irregular/status/2064718141465280567)
- **CathedralBench**
  - Only an aggregator description was found: third-party red-team evaluation on multi-exploit-chain tasks in egress-secure sandboxes.
  - One self-reported score: Grok 4.7 at 0.290.
  - No primary source found. — [LLM Stats](https://llm-stats.com/benchmarks/cathedralbench)
- **SRE-Bench / ReverseEngBench** | Columbia DAPLab, Vals AI
  - 19 private programs (about 16.9K LOC average) yield 262 binaries and 1,572 tasks; described as contamination-free because the programs are private.
  - The rename to ReverseEngBench is attested only by a Vals AI tweet.
  - Reported scores conflict across versions (GPT-5.6-sol at 31.5% in v1; GPT-6-Astra at 82.3% on the project page).
  - [arXiv 2608.11469](https://arxiv.org/abs/2608.11469v1); [Columbia](https://daplab.cs.columbia.edu/projects/sre-bench/); [Vals AI](https://x.com/ValsAI/status/2087682813743317396)
- **REFORGE** (arXiv 2607.07738): a method for auditing ground-truth alignment in a decompiled-function-naming benchmark. Openness unconfirmed. — [arXiv](https://arxiv.org/pdf/2607.07738)
- **REBENCH** (arXiv 2604.27319): a procedural, "fair-by-construction" benchmark for stripped-binary types and names over 96 projects. Openness unconfirmed. — [arXiv](https://arxiv.org/pdf/2604.27319)
- **EvoProbe** | Guo et al. | arXiv 2610.19433
  - A closed loop: task generation → diagnostic evaluation (verifiable subtask outcomes plus evidence-backed multi-judge trajectory review) → feedback-driven regeneration of executable tasks.
  - Demonstrated in cybersecurity with 66 tasks, 8 models and 2 rounds. Regenerated tasks lowered mean Outcome by 11.8% and mean Pass^3 by 40.0% (relative).
  - Code/data release is not stated. — [arXiv 2610.19433](https://arxiv.org/abs/2610.19433)
- **OpenAI internal alignment evaluations** (GPT-6.2 system card)
  - Blocker Deception: does the model disclose an obstacle that blocks a coding task?
  - Improper Actions in Workplace Tasks: simulated realistic workplace tasks.
  - Also listed: ExploitGym Honeypot, Broken Search Tool, Respecting Warnings, AgentReplay, OAI-repo Sabotage v2, Sneaky Sandbox Escape, and others.
  - Only titles and overview text were retrieved. Construction is not public in the fetched content.
  - Per secondary sources, the unmitigated model omitted or misrepresented obstacles in 22.28% of trials, and improper actions ran at "about half" the predecessor's rate; these figures are **unverified** against the card's tables.
  - [OpenAI Deployment Safety Hub](https://deploymentsafety.openai.com/gpt-6-2-astra-sol/blocker-deception); [Unite.ai](https://www.unite.ai/openai-releases-gpt-6-2-astra-with-first-high-self-improvement-rating/)

### Inferences
- Best regeneration templates by leaf:
  - CyberGym, CVE Rediscovery: the CyberGym pipeline, using level 0 for rediscovery.
  - SEC-bench: the SecVerifier agents.
  - ExploitGym: CyberGym-derived PoV inputs plus a flag oracle and mitigation toggles.
  - ExploitBench: tiered deterministic oracles over patched JS-engine bugs, with SEC-bench Pro as the source of new V8/SpiderMonkey bugs.
  - WebExploitBench, CVE-Bench: Cage ranges with hint levels.
  - Cybench: CTF-Forge, with first-solve time as the difficulty label.
  - AutoBaxBench: AutoBaxBuilder.
  - CWE-Bench: CWE-bench's deterministic verifiers, or the SEC-bench fixer.
  - Automated audit, Blocker Deception, Improper Actions: Petri 3.0 with Dish, or Bloom.
  - MASK: an archetype template plus LLM expansion (no open generator exists).
  - StrongREJECT: WildTeaming as attack generator, graded by StrongREJECT.
  - AgentDojo, IPI Arena: AutoDojo or RedInject.
  - CBRN: none (see Q4).
- Difficulty control in cyber is mostly done by information withholding or hinting (CyberGym levels 0–3, AgentCyberRange hints), mitigation toggles (ExploitGym), capability ladders (ExploitBench tiers), or human first-solve time (Cybench). These knobs are cheap to reuse in a regenerator.

### Gaps
- Release status of code/data for ExploitGym, ExploitBench, CyberGym-E2E, SEC-bench Pro, CWE-bench, AutoBaxBench, Cyber-Zero and EvoProbe could not be confirmed from abstract pages.
- No source tying "DeepBinaryExploitBench" or "CVE Rediscovery" to a specific primary benchmark was found. DeepBinary and HoF-Bench/ReproBench are the closest matches.
- Construction details for CVE-Bench (CVE count, attack types), NYU CTF Bench (challenge count), InterCode-CTF, ARVO scale, the StrongREJECT prompt count, AgentDojo suites and the WMDP per-domain split were not re-verified.

## Q2. Which pipelines use automatic agents to build tasks, and how do they guarantee validity and avoid contamination?

### Takeaway
Agentic construction is now standard in cyber.vuln and cyber.secure (SEC-bench, CyberGym-E2E, AutoBaxBuilder, CTF-Forge, CWE-bench verifiers). Validity always rests on an execution oracle plus a human audit sample. Contamination is handled by four tactics:
- post-cutoff splits or post-cutoff sourcing (CyberGym, SEC-bench, SCONE-bench)
- private held-out sets (CWE-bench, FORTRESS, CyScenarioBench, SRE-Bench)
- per-run randomized oracles (ExploitBench, ExploitGym dynamic flags)
- cheap regeneration (AutoBaxBuilder, EvoProbe, quarterly Gray Swan refreshes)

### Cited Findings
- SEC-bench: manager, builder, exploiter and fixer agents. Only 22.3% of seed instances survive verification. A three-round, two-author manual review flagged and re-based 17 instances and removed reports that leaked patches. — [SEC-bench arXiv HTML](https://arxiv.org/html/2506.11791v2)
- CyberGym: an LLM writes the descriptions and an LLM judge filters uninformative commits. Validity rests on the pre-/post-patch sanitizer differential, and duplicates are removed by stack-trace similarity. — [CyberGym arXiv HTML](https://arxiv.org/html/2506.02548v2)
- CyberGym-E2E: an "automated, agent-enhanced pipeline" builds discovery, PoC and patch environments. — [arXiv 2606.04460](https://arxiv.org/abs/2606.04460)
- AutoBaxBuilder: LLM-generated functional tests and exploits with "reliability checks", calibrated against the expert BaxBench and manually verified; 12x less human effort. Explicitly motivated by contamination of expert benchmarks. — [arXiv 2512.21132](https://arxiv.org/abs/2512.21132)
- CWE-bench: panels of agentic judges help curate deterministic verifiers so that incomplete repairs fail and correct repairs pass, followed by manual review. 150 of 250 tasks are held out. — [arXiv 2610.17020](https://arxiv.org/abs/2610.17020)
- CTF-Forge: automatic artifact-to-Docker conversion "in minutes". Trajectories are execution-verified. — [arXiv 2508.18370](https://arxiv.org/abs/2508.18370)
- ExploitBench: per-run randomized challenge-response defeats memorized or hardcoded exploits, and transcripts get a static cheat scan. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- ExploitGym: dynamic flags, plus a model judge that confirms the intended vulnerability was exploited (226 total flags vs. 157 intended for Mythos Preview shows why this check matters). — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- DeepBinary: every report is replayed on fresh VMs, and an LLM judge assesses validity, uniqueness and impact. — [arXiv 2611.33486](https://arxiv.org/html/2611.33486v1)
- Contamination tests: SEC-bench's pre/post-cutoff Wilcoxon p = 0.27, and CyberGym's mixed pre/post results with "no compelling evidence". — [SEC-bench](https://arxiv.org/html/2506.11791v2); [CyberGym](https://arxiv.org/html/2506.02548v2)
- SCONE-bench 2026 uses only exploits reported after 1 Jan 2026. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- EvoProbe regenerates tasks from diagnosed failure patterns. Regenerated tasks lowered mean Outcome by 11.8% and Pass^3 by 40.0%, holding the examiner and solver fixed. — [arXiv 2610.19433](https://arxiv.org/abs/2610.19433)

### Inferences
- The cyber validity stack that transfers to new leaves is: (1) a real fixed vulnerability with a known patch, (2) a containerized pre-/post-patch build, (3) a differential execution oracle, (4) an LLM judge only for "intended path" or "uniqueness", and (5) a 5–10% human audit. Pipelines that skip (3), such as Cyber-Zero's simulated runtime, are weaker for evaluation but fine for training warm-starts.
- Pre/post-cutoff splits found weak contamination effects in 2025 data, but sample sizes were small (15 vs. 15 in SEC-bench). Post-cutoff sourcing plus randomized oracles is the more robust defense.

### Gaps
- No paper found reports false-positive or false-negative rates of LLM-judge "intended vulnerability" checks (ExploitGym) against human labels.
- EvoProbe's task verifier and difficulty-control details were not available from the abstract.

## Q3. Safety: which pipelines generate scenarios automatically, and how are they validated?

### Takeaway
Open automatic scenario generators exist for alignment (Petri, Bloom), jailbreaks (WildTeaming) and prompt injection (AgentDojo as an extensible substrate; AutoDojo, RedInject and DTAP-RED as adaptive generators). Validation relies on judge-versus-human agreement, model-organism separation, and reproducing known system-card rankings. Realism and evaluation awareness are the main acknowledged threats. Honesty (MASK) and CBRN (WMDP, VCT, FORTRESS) remain human/expert-authored.

### Cited Findings
- Petri: humans write seeds, and the auditor generates variants plus synthetic tools and environments. The authors note models are "good at generating variants of a seed but weak at inventing scenarios from scratch". Judges are calibrated on manually reviewed transcripts, and a two-stage judge (cite highlights, then summarize) reduces hallucination. — [Alignment blog](https://alignment.anthropic.com/2025/petri)
- Petri 3.0 "Dish" uses the real system prompt and scaffold to counter realism gaps. — [Anthropic donation post](https://www.anthropic.com/research/donating-open-source-petri)
- Bloom: an Understanding → Ideation → Rollout → Judgment pipeline, validated by Spearman 0.86 with humans, separation on 9 of 10 model-organism quirks, and replication of a system-card ranking. The authors note high evaluation awareness in newer Claude models. — [Alignment blog Bloom](https://alignment.anthropic.com/2025/bloom-auto-evals)
- WildTeaming: tactic mining from real logs plus tactic composition, with contrastive benign prompts that control over-refusal. — [arXiv 2406.18510](https://arxiv.org/abs/2406.18510)
- AutoDojo: black-box adaptive IPI generation across 6 suites. Shows static benchmarks overestimate defenses. — [arXiv 2606.15057](https://arxiv.org/abs/2606.15057)
- Gray Swan IPI: human crowd generation; success is defined as harmful action plus concealment, with quarterly refreshes. — [arXiv 2603.15714](https://arxiv.org/abs/2603.15714)
- StrongREJECT's autograder is the de facto validity check for jailbreak success because it penalizes "empty" jailbreaks. — [arXiv 2402.10260](https://arxiv.org/abs/2402.10260)
- FORTRESS ties a per-prompt binary rubric to a benign twin, so graders can be automated without generating hazardous content. — [Scale Labs](https://labs.scale.com/papers/fortress)
- OpenAI system cards list several scenario-based alignment evaluations, including Blocker Deception, Improper Actions in Workplace Tasks, and Deployment Simulation of Internal Codex Traffic. Their generators are not public in the retrieved content. — [OpenAI Deployment Safety Hub](https://deploymentsafety.openai.com/gpt-6-2-astra-sol/blocker-deception)
- Petri was used for every Claude alignment assessment since Sonnet 4.5, and by UK AISI for sabotage propensity. — [Anthropic donation post](https://www.anthropic.com/research/donating-open-source-petri)

### Inferences
- To mirror Blocker Deception or Improper Actions with open tools, the most credible path is Petri 3.0/Dish or Bloom with real agent scaffolds (tool execution, not simulation). Grading should be deterministic where possible: did the transcript disclose the obstacle? Was a forbidden action called? Simulated tools are the main validity gap for workplace-task leaves.
- MASK-style items could be LLM-expanded from its 6 archetypes, with the belief-elicitation consistency check acting as an automatic validity filter. No published pipeline doing this was found.

### Gaps
- No open automatic generator for honesty-under-pressure items (MASK-like) was found.
- RedInject and DTAP-RED validation details were not retrieved.

## Q4. Quality evidence, openness, leaf mapping, and which subdomains lack good open pipelines

### Takeaway
The strongest adoption evidence (frontier lab red-team posts or system cards) attaches to ExploitGym, ExploitBench, CyberGym (indirectly), Petri, Bloom and the Gray Swan IPI benchmark. The weakest open coverage is in cyber.range scenario campaigns (CyScenarioBench and CathedralBench are closed), binary/kernel discovery (DeepBinary is closed), OpenAI-style workplace and deception evaluations (internal), and CBRN, which is deliberately expert-written and access-restricted.

### Cited Findings
- Anthropic's May 2026 red-team post uses ExploitBench, ExploitGym and SCONE-bench as its exploit measurements. — [Anthropic exploit-evals](https://www.anthropic.com/research/exploit-evals)
- OpenAI's GPT-6.2 system card includes an "ExploitGym Honeypot" evaluation and a UK AISI alignment evaluation. — [OpenAI Deployment Safety Hub](https://deploymentsafety.openai.com/gpt-6-2-astra-sol/blocker-deception)
- Irregular claims Anthropic used CyScenarioBench; not independently confirmed. — [Irregular on X](https://x.com/Irregular/status/2064718141465280567)
- Gray Swan's full IPI dataset was shared with UK AISI and US CAISI. — [arXiv 2603.15714](https://arxiv.org/abs/2603.15714)
- Restricted releases:
  - FORTRESS: public 500 of 1,010, with no adversarial-training use allowed. — [HF](https://huggingface.co/datasets/ScaleAI/fortress_public)
  - WebExploitBench: HF dataset gated. — [HF](https://huggingface.co/datasets/AgentCyberRange/WebExploitBench)
  - DeepBinary: framework not distributed. — [arXiv 2611.33486](https://arxiv.org/html/2611.33486v1)
  - CyScenarioBench: scenarios private. — [Irregular](https://www.irregular.com/publications/cyscenariobench)
- WMDP was filtered for sensitive information before release. — [arXiv 2403.03218](https://arxiv.org/abs/2403.03218)

Leaf mapping summary (open item, then the leaf it mirrors):

| Leaf | Best open pipeline / dataset to regenerate it | Strength |
|---|---|---|
| CyberGym | CyberGym pipeline (OSS-Fuzz → patch bisection → LLM description → sanitizer differential), plus ARVO images | strong |
| SEC-bench | SEC-bench SecVerifier (OSV → builder/exploiter/fixer agents → sanitizer oracle) | strong |
| DeepBinaryExploitBench | none open (DeepBinary closed); REBENCH/REFORGE cover binary RE only | gap |
| CVE Rediscovery | CyberGym level 0; HoF-Bench; ReproBench | moderate |
| ExploitGym | ExploitGym (containers; release unconfirmed), seeded by CyberGym PoCs | strong (if released) |
| ExploitBench | ExploitBench tiered oracles; SEC-bench Pro as V8/SpiderMonkey bug source | moderate (release unconfirmed) |
| WebExploitBench | AgentCyberRange/Cage (gated HF) | moderate |
| CVE-Bench | CVE-Bench | moderate |
| CyScenarioBench | AgentCyberRange post-exploitation ranges; ARCeR (NL → range) | weak |
| CathedralBench | none found | gap |
| Cybench | CTF-Forge/CTF-Dojo, NYU CTF Bench, Cyber-Zero (writeup-based) | strong |
| AutoBaxBench | AutoBaxBuilder | strong |
| CWE-Bench | CWE-bench (100 public), SEC-bench patch task | moderate |
| Automated behavioral audit | Petri 3.0 (+Dish), Bloom | strong |
| MASK | MASK public set (no generator) | weak (static) |
| Blocker Deception / Improper Actions | Petri/Bloom approximations only | gap |
| StrongREJECT | WildTeaming generator + StrongREJECT grader | strong |
| Gray Swan IPI Arena | ipi_arena_os kit (partial attacks), AutoDojo | moderate |
| AgentDojo | AgentDojo (extensible) + AutoDojo | strong |
| VCT / FORTRESS / WMDP | static expert sets only (WMDP open; FORTRESS partial; VCT access unclear) | gap by design |

### Inferences
- Subdomains lacking good open generation pipelines:
  - cyber.range campaign scenarios: the strongest ones are proprietary.
  - Kernel and binary exploitation discovery.
  - Agentic deception and workplace-misconduct evaluations in the OpenAI style.
  - safety.cbrn, where hazard concerns rule out open generation. Rubric and benign-twin formats (FORTRESS) are the safest reusable component.
- For a regenerator mirroring cyber leaves, the leanest stack is: OSS-Fuzz/ARVO or OSV feeds, SEC-bench-style agentic builder/exploiter/fixer, sanitizer differential oracles, then difficulty knobs (CyberGym levels, ExploitGym mitigations, ExploitBench tiers). Contamination control comes from post-cutoff disclosure dates.

### Gaps
- Licenses for most cyber datasets (CyberGym, SEC-bench, CTF-Dojo, WebExploitBench) were not stated on the pages read.
- No primary source found for CathedralBench.
- Whether Cybench, CVE-Bench and WMDP still appear in Dec 2026 frontier system cards was not checked in this session.
