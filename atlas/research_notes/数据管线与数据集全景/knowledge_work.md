# Data-Generation Pipelines and Datasets for Knowledge Work and Professional Domains (work.*), as of Dec 2026

Scope: work.general, work.automation, work.office, work.finance, work.legal, work.health, work.business-sim. Conventions used below:
- Each catalog entry has an ID (C1, C2, …) so later sections can refer to it without repeating it. Field order: org | date + link | subdomain | type | pipeline (source → generation → verification/rubric validation → difficulty control) | scale | openness | quality evidence | leaf it could mirror | caveats.
- "(unverified)" means the number or claim came only from a search-engine summary, a secondary listing, or memory, and was not confirmed on a primary page in this session.
- Process note: the shared web-search budget ran out partway through. After that, only primary pages already identified were fetched. Several leaves were therefore never searched: GDPx, LifeVal, GDP.pdf, Tax Agent Bench, Legal Research Bench, MentalHealthBench, CorpFin and Vals Finance Index. They are listed under Gaps.
- Model names such as "GPT-6 Astra", "Claude Fable 5", "GLM-5.2" and "Qwen3.6" are quoted as the sources write them.

---

## Q1. Are there open pipelines that synthesize realistic professional tasks with files and graders/rubrics? (work.general; also tests the claim that "almost no open pipelines exist")

### Takeaway
The earlier claim is out of date. Between Sep and Nov 2026 at least five documented pipelines appeared that synthesize file-backed occupational tasks with rubrics or execution checks, and each reports clear gains on GDPval-AA, APEX-Agents or JobBench: WorkGenesis, WorkFactory, Agent-R², WorkBorne and the MiniMax "Agentic Cowork" track. The bottleneck now is release, not existence. Most of these ship only model weights. The usable open pieces are:
- WorkFactory's Apache-2.0 repo, with a "data subset" that is still a placeholder link.
- Microsoft's 98 open synthetic computers.
- JobBench's fully documented semi-automatic pipeline plus its open 130-task set.
- APEX-Agents' open 480-task set and the Archipelago infrastructure.

### Cited Findings

**C1. WorkGenesis**
- Org and date: Shanghai Jiao Tong University and Endless Frontier, 30 Sep 2026, [arXiv 2609.39325](https://arxiv.org/html/2609.39325v1).
- Subdomain and type: work.general; pipeline plus a 20K-unit training corpus (SFT).
- Pipeline:
  - The synthesis request bundles an instruction, an O*NET "occupation playbook", tools (web search, fetch, code, image viewing) and a lineage memory. The memory stores source URLs and SHA-256 hashes so later units avoid duplicate anchors.
  - An agent finds and checks real public "anchor" documents on the web.
  - Scenario synthesis builds companion attachments, a work request (role, context, objective, audience, constraints, delivery format) and a weighted rubric averaging 42.10 items per task.
  - An independent executor (GLM-5.2 under the Stirrup harness) renders a reference deliverable.
  - Execution-guided consistency check: an LLM evaluator scores every rubric item. Each lost point is attributed to the agent, the rubric or the task. Rubric and task defects drive revisions while the real anchors stay fixed. A scenario is discarded after three failed rounds.
  - Rubric or task defects per unit fell from 1.66 and 0.92 to 0.
  - There is no separate mechanism for calibrating difficulty.
- Scale: 65 O*NET occupations, 20K units, 20K GLM-5.2 trajectories.
- Quality: Fx-Work-35B (from Qwen3.6-35B-A3B) improved GDPvalAA-v2 Elo from 1053 to 1352, APEX-Agents pass@1 from 13.4 to 25.2, and JobBench Main from 14.99 to 25.19. Cost is about $0.77 per task.
- Openness: only the model is released (HF endless-frontier/Fx-Work). No dataset or pipeline-code URL or license appears in the paper.
- Mirrors: GDPval, APEX-Agents, JobBench, AA-Briefcase.
- Caveat: the abstract says it "surpasses frontier models", but in the table it beats only the DeepSeek-V4 previews. All source: [WorkGenesis](https://arxiv.org/html/2609.39325v1).

**C2. WorkFactory**
- Org and date: IQuestLab, v1 27 Oct 2026 / v3 9 Nov 2026, [arXiv 2610.37161](https://arxiv.org/abs/2610.37161).
- Subdomain and type: work.general; pipeline, training data and models.
- Pipeline:
  - Hybrid intent sourcing from occupations, skills and deliverables.
  - A Semantic Workflow Graph (the README calls it an "information support graph") maps each task's information requirements, dependencies and file locations.
  - The graph drives instantiation of an executable workspace.
  - An adversarial execution-refinement loop, using clean probe executions, finds missing or inconsistent information and repairs it while keeping the original intent.
  - Retained environments produce teacher trajectories for SFT.
  - No rubric or grader stage is described. Training is SFT only.
- Scale: 112,686 tasks, 612 occupations, 23 occupational groups, 4.15 reference files per task on average.
- Quality: WorkPilot-35B-A3B improved GDPval-AA v2.1 Elo from 879 to 1565. WorkPilot-27B reached 1612 and WorkPilot-4B 1375. These are "local estimates calibrated to GDPval-AA v2.1". The README also claims gains on JobBench, Workspace-Bench and OmegaUse-OfficeVal without numbers. Data-scaling curves go up to 110k tasks.
- Openness: the GitHub repo is Apache-2.0, but the dataset link in the README is a placeholder anchor and no pipeline code is visible. Release is partial at best. Sources: [arXiv](https://arxiv.org/abs/2610.37161), [GitHub](https://github.com/IQuestLab/WorkFactory).
- Mirrors: GDPval, JobBench, Workspace-Bench-style workspace tasks.

**C3. Synthetic Computers at Scale**
- Org and date: Microsoft (Ge, Peng, Cheng, Gao), 30 Apr 2026, [arXiv 2604.28181](https://arxiv.org/abs/2604.28181).
- Subdomain and type: work.general / work.office; environment generator plus released environments.
- Pipeline:
  - Generates synthetic user computers with realistic folder hierarchies and content-rich documents, spreadsheets and presentations.
  - One agent writes month-scale, persona-specific productivity objectives.
  - A second agent plays the user, working with simulated collaborators until the objectives are met. Each run takes more than 8 h and averages more than 2,000 turns.
- Scale: 1,000 computers built. 98 are released (48 macOS, 50 Windows). Each comes with persona, profile, collaborators, monthly objectives, project index, filesystem policy, file list and file-relationship graph; the files themselves ship as a 1.4 GB archive.
- Openness: data under MIT on [HF microsoft/synthetic-computers-at-scale](https://huggingface.co/datasets/microsoft/synthetic-computers-at-scale). A secondary list says "100 released"; the HF card says 98 ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).
- Quality: the abstract reports "significant gains" in- and out-of-domain but gives no benchmark numbers ([arXiv](https://arxiv.org/abs/2604.28181)).
- Mirrors: AA-Briefcase (multi-week projects with thousands of files), Workspace-Bench, GDPval.

**C4. JobBench**
- Org and date: a multi-institution team led by UC Santa Barbara, 25 May 2026, NeurIPS 2026, [arXiv 2605.26329](https://arxiv.org/html/2605.26329).
- Subdomain and type: work.general; eval set whose pipeline is documented well enough to rerun.
- Pipeline:
  - Task selection: WorkBank desire-to-delegate scores (1,500+ workers, 1–5 per O*NET duty) are combined with OEWS-2024 wages to estimate economic exposure. The 35 occupations with desire above 3 are kept, and a feasibility filter keeps duties that are digitalizable, evaluable and supportable.
  - Authoring: experts recruited from Prolific (about 26.5 per occupation) and Upwork (job-success rate above 90%) draft task sketches. AI then expands each sketch into a workspace of reference files, a query and rubric chains.
  - Files: 51.7% of main-set files are real public records; the rest are synthesized. All Easy-set files are real.
  - Three quality gates:
    1. An audit agent checks consistency, plausibility and rubric correctness.
    2. Annotators polish instructions and prune weak rubrics.
    3. In a multi-agent solve trial, a task is kept only if the union of passed criteria covers more than 90% of its rubric.
  - 71% of tasks pass all three gates.
  - Difficulty is split into Easy (65 tasks: local files only, fewer challenges) and Main (65 tasks: conflicting sources, web search, more deliverables).
- Scale: 130 tasks, 502 files in 17 formats, 4,631 binary criteria (35.6 per task).
- Quality: the best model (Claude Opus 4.7 with Claude Code) scores 45.9%. Rubric chains are all-or-nothing.
- Openness: data on [HF JobBench/job-bench](https://huggingface.co/datasets/JobBench/job-bench), code on [GitHub](https://github.com/Job-Bench/job-bench-eval). No dataset license is stated. Sources: [arXiv abs](https://arxiv.org/abs/2605.26329), [project page](https://job-bench.github.io/).
- Mirrors: JobBench, GDPval.

**C5. APEX-Agents and Archipelago**
- Org and date: Mercor, 20 Jan 2026 (v3 23 Feb 2026), [arXiv 2601.14242](https://arxiv.org/html/2601.14242v3).
- Subdomain and type: work.general / finance / legal; eval set plus open execution infrastructure.
- Pipeline:
  - World building: 256 experts (mean 12.9 years of experience; ex-BCG/McKinsey, Morgan Stanley/Citi, Fortune-500 lawyers) role-play a project over 5–10 simulated days. Each world averages about 166 files and 9 apps with 63 tools.
  - Entities: 22 worlds are fictional, 9 use real companies in fictional scenarios, 2 are mixed. Two banking worlds add EDGAR and market-data apps (187 tools).
  - Tasks are adversarially tested against frontier agents.
  - Rubrics average 4.06 binary criteria per task, and experts write gold outputs.
  - Baselining: independent experts redid 20% of tasks. 10% had minor issues, which were fixed across the dataset.
  - Judge: Gemini 3 Flash, with 98.5% accuracy on 747 human-labelled criteria.
- Scale: 480 tasks in 33 worlds (10 banking, 11 consulting, 12 law; 160 tasks per job).
- Openness: "open source… (n=480)" under CC-BY, and Archipelago is open (Docker sandbox, MCP gateway, snapshot-diff grading) ([arXiv](https://arxiv.org/html/2601.14242v3), [Mercor blog](https://mercor.com/blog/introducing-apex-agents)).
- Caveat: the HF dataset card says use "for training, fine-tuning, or parameter fitting is forbidden" ([HF mercor/apex-agents](https://huggingface.co/datasets/mercor/apex-agents), seen in a search snippet). This conflicts with the CC-BY label.
- Mirrors: APEX-Agents. The world-building recipe also suits BankerToolBench and Harvey LAB.

**C6. Agent-R²** (documented, not released)
- Date and link: 5 Nov 2026, [arXiv 2611.08219](https://arxiv.org/abs/2611.08219).
- Pipeline: real occupational seeds, workflow evidence mined from a corpus, and authentic web-sourced files feed workflow extraction. Each instance gets deliverable-level rubrics. 10k candidates are filtered to 4k instances, then used for SFT followed by rubric-based RL.
- Quality: the 4B model scores 51.0% on GDPval versus 48.0% for Qwen3-235B-A22B-Thinking-2507, and 14.8% on OfficeQA versus 13.8%. The authors report less shortcut behaviour, i.e. fewer plausible but ungrounded deliverables.
- Openness: no code, data or model links. Source: [arXiv](https://arxiv.org/abs/2611.08219).

**C7. WorkBorne** (documented, not released)
- Date and link: 10 Oct 2026, [arXiv 2610.14915](https://arxiv.org/abs/2610.14915).
- Pipeline: the unit is the "artifact transition": who performs the task, which artifacts define the start and end states, and how they relate. Artifact corpora are gathered by iterative web retrieval, transitions are discovered among them, and each is instantiated as a grounded task.
- Scale: 1,061 corpora, 7,882 environments, 15,485 trajectories (53.6% exceed 30 turns).
- Quality: Terminal-Bench 2.1 rises from 43.1% to 61.8% and ClawEval General from 75.0 to 80.2. It beats the TMax, RST and Terminal-Universe synthesis baselines.
- Openness: no release statement. Source: [arXiv](https://arxiv.org/abs/2610.14915).

**C8. Agents' Last Exam (ALE)**
- Org and date: UC Berkeley RDI, June 2026 (v4 25 Oct 2026), [arXiv 2606.05405](https://arxiv.org/abs/2606.05405).
- Type: eval set (it is also a leaf).
- Construction: 250+ industry experts; non-physical industries from O*NET / SOC-2018; 1K+ tasks in 55 subfields and 13 clusters; "living" benchmark with verifiable outcomes. Average full-pass rate on the hardest tier is below 1%.
- Openness: code on [GitHub](https://github.com/rdi-berkeley/agents-last-exam). v1.1 has 122 public tasks across 55 sub-industries (from the search summary of the [RDI blog](https://rdi.berkeley.edu/blog/agents-last-exam)).
- Quality caveat: [Epoch AI's review](https://epoch.ai/benchmarks/agents-last-exam/review) rates v1.1 "Flawed". The prompt bans web search, and the grader compares against values written in its public code (from the search summary).

**Background the team already has (not repeated):** the GDPval gold set has 220 of 1,320 tasks open, covering 44 occupations ([arXiv 2510.04374](https://arxiv.org/abs/2510.04374), [HF openai/gdpval](https://huggingface.co/datasets/openai/gdpval/viewer/default/train?p=2)). Also known: EnvCommons/GDPVal, Agent-AutoBench, Benchmark Factory.

### Inferences
- For regenerating GDPval, APEX or JobBench-like leaves, the best recipe to re-implement combines WorkGenesis's evidence-first anchoring and defect attribution (C1) with JobBench's three gates, especially the solve-trial union-coverage gate above 90% (C4), and APEX's independent-expert baselining of 20% of tasks (C5). All three are described in enough detail to rebuild.
- WorkGenesis, WorkFactory and Agent-R² all report large Elo or pass@1 gains from synthetic occupational tasks alone. That is good evidence that synthetic occupational tasks transfer to GDPval and APEX-style evaluation. However, evaluation is usually by LLM judges: GPT-5.5 and Gemini-3.6-flash for WorkGenesis, and "local estimates" for WorkFactory. The gains are therefore not human-graded.
- Difficulty control is weak across all of them. None has an explicit difficulty knob other than JobBench's Easy/Main split and the solve-trial filtering. This is the main gap for "difficulty-controllable" regeneration.

### Gaps
- Licenses and release of WorkGenesis's 20K units and of WorkFactory's data subset could not be confirmed.
- The Sage-A1.5 environment pool (reportedly 1,000+ professional workflow environments evolved from a few dozen seeds) is known only from a search summary. The abstract page covers only the model ([arXiv 2610.28578](https://arxiv.org/abs/2610.28578)).
- RLI ([arXiv 2510.26787](https://arxiv.org/abs/2510.26787); CC BY 4.0; best agent 2.5%): its construction details and public-subset size were not fetched.
- GDPx and LifeVal: no information found before the search budget ran out.

---

## Q2. How are rubrics generated and validated? (rubric-RL datasets; expert vs. LLM-generated rubrics)

### Takeaway
There are three families:
1. **Expert-written rubrics validated by independent experts or baselining.** HealthBench, PRBench, ProfBench, APEX-Agents, BankerToolBench, Harvey LAB and BlueFin. These are evaluation-grade; most are open, but some restrict training use.
2. **LLM-generated rubrics validated by multi-model aggregation, preference consistency or execution.** RubricHub, OpenRubrics, RaR, WorkGenesis. These are training-grade, and RubricHub is fully open (data, synthesis code, Apache-2.0).
3. **Rubrics derived from source documents.** LEGIT issue trees built from judgments, and HuatuoGPT-3 rubrics built from PMC case reports and checked against the source text.

Execution-grounded validation is the most rigorous automated method seen: run an agent, attribute every lost criterion to the agent, the rubric or the task, and repair or discard. WorkGenesis and JobBench both use a version of it.

### Cited Findings

**C9. RubricHub**
- Date and link: 13 Jan 2026, ACL 2026, [arXiv 2601.08430](https://arxiv.org/abs/2601.08430).
- Type: rubric data plus synthesis code.
- Pipeline (coarse-to-fine):
  1. Principle-guided, response-grounded criterion generation.
  2. Multi-model aggregation (e.g. GPT-5.1 and Gemini 3 Pro) to reduce single-source bias.
  3. "Difficulty evolution", which sharpens criteria to separate excellent from exceptional responses and avoid saturation.
- Scale: about 110k query–rubric pairs. Medical 27.1%, Science 27.1%, Writing 15.9%, Chat 9.0%, the rest instruction-following. Writing and Medical average more than 30 criteria per query.
- Openness:
  - Data on HF (sojuL/RubricHub_v1).
  - Synthesis code released 2026-02-03.
  - Apache-2.0.
  - The rule-based RuRL grader is "coming soon".
  - Source: [GitHub](https://github.com/teqkilla/RubricHub).
- Quality: Qwen3-14B after RuFT and RuRL scores 69.3 on HealthBench versus 67.2 for GPT-5 ([GitHub](https://github.com/teqkilla/RubricHub)). RISE-RL reused 86,355 of its prompts, including 29,681 Health ([RISE-RL](https://arxiv.org/pdf/2608.09123), search snippet).
- Mirrors: HealthBench. It is also a general seed for rubric-RL on writing-style deliverables (the GDPval prose part).

**C10. Rubrics as Rewards (RaR)**
- Org and date: Scale AI, Jul 2025, [arXiv 2507.17746](https://arxiv.org/abs/2507.17746).
- Type: method plus datasets.
- Rubric-based on-policy RL improves over Likert LLM-judge rewards by up to 31% relative on HealthBench and 7% on GPQA-Diamond. Rubric rewards also line up better with small judges.
- Caveat: the RaR-Medicine-20k and RaR-Science-20k HF pages returned 401 (gated or moved), so their sizes, fields and license are unverified ([HF](https://huggingface.co/datasets/anisha2102/RaR-Medicine-20k)).

**C11. OpenRubrics / Contrastive Rubric Generation**
- Date and link: Oct 2025, v3 Feb 2026, [arXiv 2510.07743](https://arxiv.org/abs/2510.07743).
- Pipeline: rubrics are derived by contrasting preferred and rejected responses, producing "hard rules" (explicit constraints) and "principles" (implicit qualities). Noisy rubrics are dropped unless they preserve the preference label.
- Quality: Rubric-RM beats size-matched reward models by 8.4%, and gains carry over to instruction-following and biomedical policy benchmarks.
- Openness: dataset and reward models released (v3 note). The dataset size was not seen. Source: [arXiv](https://arxiv.org/abs/2510.07743).

**C12. ProfBench**
- Org and date: NVIDIA, Oct 2025, ICLR 2026, [arXiv 2510.18941](https://arxiv.org/abs/2510.18941).
- Type: expert rubric eval plus judge-calibration data.
- Content: 7,000+ response–criterion pairs graded by Physics PhDs, Chemistry PhDs, Finance MBAs and Consulting MBAs. The authors' LLM judges cut evaluation cost 2–3 orders of magnitude and mitigate self-enhancement bias. GPT-5-high scores 65.9%.
- Openness: HF nvidia/ProfBench and GitHub NVlabs/ProfBench. The license is not stated on the abstract page. Source: [arXiv](https://arxiv.org/abs/2510.18941).

**C13. PRBench** (expert rubric eval for finance and legal)
- Org and date: Scale AI, 14 Nov 2025, [arXiv 2511.11562](https://arxiv.org/abs/2511.11562).
- Content: 1,100 tasks and 19,356 criteria written by 182 professionals (JD, CFA, or 6+ years of experience), spanning 114 countries and 47 US jurisdictions. Rubrics went through a quality pipeline that included independent expert validation.
- Openness: tasks and criteria are stated to be open-sourced; the URL and license were not seen.
- Quality: the best models score only 0.39 (Finance Hard) and 0.37 (Legal Hard). Source: [arXiv](https://arxiv.org/abs/2511.11562).

Other expert-rubric references (detailed in later sections):
- HealthBench: 262 physicians, 5,000 conversations ([OpenAI](https://openai.com/index/healthbench/)).
- BankerToolBench: about 150 weighted criteria per task (C21).
- Harvey LAB: 75k+ criteria (C24).
- BlueFin: 3,225 criteria, judge α = 0.826 against expert consensus (C20).

Known failure modes of rubric RL:
- Reward hacking is now a sub-literature: [Reward Hacking in Rubric-Based RL](https://arxiv.org/pdf/2605.12474), [Rubric Dropout](https://arxiv.org/pdf/2608.11669), [Protocol-Level Rubrics](https://arxiv.org/pdf/2609.38847). Titles only; not read.
- Rubric RL improved correctness but reduced issue coverage in legal reasoning ([LEGIT](https://arxiv.org/abs/2512.01020)).

### Inferences
- For regenerating professional leaves, a defensible rubric stack is:
  1. Generate rubrics grounded in source documents (WorkGenesis / HuatuoGPT-3 style).
  2. Aggregate across models and evolve them for difficulty (RubricHub).
  3. Validate by execution: solve-trial coverage plus defect attribution (JobBench / WorkGenesis).
  4. Calibrate the judge on a small expert-labelled set (APEX: 747 labels; BlueFin: α against consensus).
- All-or-nothing scoring is the current norm on frontier leaves: Harvey LAB, JobBench chains, BTB v1.2 weight-10 criteria. A regenerated mirror should report both partial credit and all-pass.

### Gaps
- No open, validated rubric dataset specifically for finance or legal deliverables used as RL training data was found. PRBench and ProfBench are evaluation sets, and LEGIT's release was not confirmed.
- RaR dataset details remain unverified because the HF pages returned 401.

---

## Q3. Office documents and spreadsheets (work.office: OfficeQA Pro, GDP.pdf, SpreadsheetBench, AA-AnalystAgent)

### Takeaway
Spreadsheet manipulation has a complete open training stack in Spreadsheet-RL:
- tasks mined from forums into paired input and oracle workbooks;
- 5.9K training tasks under CC BY-SA;
- a gym with a reward service that recalculates in real Excel;
- 4B and 8B checkpoints.

PDF/document QA has an open, large substrate (OfficeQA's parsed Treasury corpus) and a well-documented but internal synthesis loop (Databricks asynth). Slide and document generation training data appears only in closed model reports (MiniMax Cowork).

### Cited Findings

**C14. Spreadsheet-RL**
- Org and date: Chi et al., 21 May 2026, [arXiv 2605.22642](https://arxiv.org/html/2605.22642v1).
- Type: pipeline, training data, RL environment and models.
- Pipeline:
  - Source: ExcelForum threads, reported as 18,855 threads with 32,691 attachments (search snippet of the paper).
  - A "Spreadsheet Data Agent" turns each thread into an `input.xlsx` / `target.xlsx` pair plus an `instruction.json`.
  - Agent and rule filters reduce these to 5,925 training tasks. The paper text elsewhere says 5,928.
  - Reward: the edited workbook is uploaded to an async reward service that recalculates it in real Excel on Windows and compares answer ranges with the oracle.
  - The training framework is a verl fork with SandboxFusion.
- Scale: 11,006 tasks in the archive, including test splits SpreadsheetBench (2,722), SpreadsheetBench-2 non-visual (297), SpreadsheetBench-Verified (400) and Domain-Spreadsheet (1,662).
- Openness: CC BY-SA 4.0 for the top-level release; models Spreadsheet-RL-4B and 8B ([GitHub](https://github.com/Spreadsheet-RL/Spreadsheet-RL), [HF](https://huggingface.co/datasets/Spreadsheet-RL/Spreadsheet-RL)).
- Quality: on SpreadsheetBench Pass@1, Qwen3-4B-Thinking goes from 12.0 to 23.4 after RL. Domain-Spreadsheet goes from 8.4 to 17.2. The 8B model goes from 15.9 to 22.3 ([GitHub](https://github.com/Spreadsheet-RL/Spreadsheet-RL)).
- Downstream reuse: SheetAlign ([arXiv 2611.26069](https://arxiv.org/abs/2611.26069)) samples from the 5,925 tasks and reaches 32.8% on SpreadsheetBench with Qwen3-4B. SheetAlign's own code is "upon publication".
- Mirrors: SpreadsheetBench (and Verified / 2), and the spreadsheet half of AA-AnalystAgent and EMB.
- Caveat: the reward needs licensed Excel on Windows.

**C15. OfficeQA Pro and OfficeQA Pro V2**
- Org and date: Databricks; [arXiv 2603.08655](https://arxiv.org/abs/2603.08655); V2 announced on the [Databricks blog](https://www.databricks.com/blog/introducing-officeqa-pro-v2-new-benchmark-enterprise-grounded-reasoning).
- Type: eval set plus open corpus.
- Original OfficeQA: built by hand over 89,000 Treasury Bulletin pages; OfficeQA Pro has 133 questions ([search summary](https://arxiv.org/html/2603.08655v1)).
- V2 pipeline:
  - Internal "asynth" library. A synthesizer is seeded with a random time period, an analytical method, a target number of source documents and a salient topic (topics from a USAFacts list).
  - A synthesis agent searches the corpus and writes the question with a traceable reasoning chain.
  - Automated gates check source fidelity, relevance, diversity and answerability.
  - Independent solver agents attempt each question, and a verification agent reviews their trajectories.
  - Humans review each sample against frontier-model solutions.
  - Questions answerable from parametric knowledge or web search alone are removed.
  - Difficulty is set implicitly through the seed parameters: an average of 6.7 documents per question, and 74.4% need at least 4 sources.
- Scale: V2 has 90 questions over about 1,400 PDFs and about 120,000 pages (1793–2024).
- Openness: benchmark plus parsed corpus on HF, eval code on GitHub; question CSVs are gated. The asynth library is not released. No license is stated ([Databricks](https://www.databricks.com/blog/introducing-officeqa-pro-v2-new-benchmark-enterprise-grounded-reasoning)).
- Quality: Claude Code and Codex baselines average 26.0%; the best team reaches 63.3%.
- Mirrors: OfficeQA Pro and, plausibly, GDP.pdf. The open parsed corpus plus the documented seed scheme is enough to regenerate fresh questions.

**C16. OdysseyBench and HomerAgents**
- Org and date: Microsoft, 12 Aug 2025, [arXiv 2508.09124](https://arxiv.org/abs/2508.09124).
- Type: eval set plus generation framework.
- Pipeline: HomerAgents, a multi-agent framework with three stages: environment exploration, task generation and dialogue synthesis. Tasks require pulling facts from long interaction histories across Word, Excel, PDF, Email and Calendar.
- Scale: 300 OdysseyBench+ tasks from real use cases and 302 OdysseyBench-Neo tasks that were synthesized.
- Openness: the authors "release both OdysseyBench and HomerAgents", but no repository URL was seen (unverified). Source: [arXiv](https://arxiv.org/abs/2508.09124).
- Mirrors: office workflows with long context (GDPval office tasks, AA-Briefcase).

**C17. Workspace-Bench 1.0**
- Date and link: May 2026, [arXiv 2605.03596](https://arxiv.org/abs/2605.03596).
- Type: eval set.
- Content: 5 worker profiles, 74 file types, 20,476 files (up to 20 GB), 388 tasks each with its own file-dependency graph, and 7,399 rubrics. A Lite version has 100 tasks.
- Quality: the best agent reaches about 60% versus 80.7% for humans.
- Openness: a secondary list says MIT with an HF release and a Chinese version; the abstract page shows no link ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).
- Mirrors: AA-Briefcase (a large file corpus spread across weeks).

Other office-related resources (secondary listing only, not opened) ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)):
- OfficeBench (2024, Apache-2.0).
- DuMateBench (2026; 200 tasks over documents, spreadsheets and slides; data released).
- SpreadsheetArena ([arXiv 2603.10002](https://arxiv.org/html/2603.10002)): preference decomposition for spreadsheets; title only.

**MiniMax M2-series "Agentic Cowork"** (closed; documented)
- Office tasks: anchored on GDPval seed tasks, with a larger corpus self-synthesized by occupation and regional or cultural sub-variants. Each task has several query versions at different levels of specificity and a structured deliverable spec. The multi-axis rubric covers positive and negative behaviours, critical errors, regional fit and depth. Trajectories that fabricate data are removed.
- Spreadsheets:
  - *Workbook-walk synthesis*: an agent applies atomic operations to seed workbooks, intermediate states become new seeds, and tasks are derived in reverse.
  - *Evidence-driven* finance synthesis: real tools are run first and tasks are reverse-derived from the traces.
  - Verification is a value-level match after an external engine recalculates formulas.
- Slides: built from business documents, or by editing real decks. Acceptance combines execution, agent judgment, rule-based layout checks and a visual scorer.
- No data and no scale numbers are given. Source: [MiniMax-M2 series report, arXiv 2605.26494](https://arxiv.org/html/2605.26494).
- The M4 report (Dec 2026) could not be read: the PDF is larger than 10 MB ([GitHub](https://github.com/MiniMax-AI/MiniMax-M4)).

### Inferences
- The "workbook-walk" reverse-derivation and "recalc-then-value-match" verification (MiniMax) are directly compatible with Spreadsheet-RL's open reward service. Together they give an open-source route to difficulty-controllable spreadsheet tasks, with walk length as the difficulty knob.
- For OfficeQA Pro and GDP.pdf mirrors, the OfficeQA Pro V2 seed tuple (period, method, number of documents, topic) gives explicit difficulty control. Re-implementing it over the open parsed corpus is straightforward. The documents-per-question count is the natural difficulty parameter.

### Gaps
- No open training data for slide or document generation with validated graders was found.
- GDP.pdf and the sources of AA-AnalystAgent are unknown. AA-AnalystAgent is a private set of 80 questions in 14 domains, graded by numeric equivalence plus an LLM matcher under the open Stirrup harness ([Artificial Analysis](https://artificialanalysis.ai/articles/aa-analyst-agent)).

---

## Q4. Finance (Finance Agent, Frontier Finance, Tax Agent Bench, BankerToolBench, EMB, CorpFin, PRBench, Vals Finance Index)

### Takeaway
Finance now has several open, expert-rubric evaluation environments: BankerToolBench, PRBench, ProfBench, BlueFin and GAUGE. BankerToolBench also ships reusable tool data (SEC filings for about 690 companies plus a market-data platform) and an open agentic verifier. That makes it the best substrate for regenerating banking-deliverable tasks. No open *training* pipeline for financial modeling or banking deliverables was found. Mint-Agent and MiniMax describe data engines but release no data.

### Cited Findings

**C18. Finance Agent Benchmark**
- Org and date: Vals AI, [arXiv 2508.00828](https://arxiv.org/abs/2508.00828) (submitted 20 May 2025).
- Type: eval set.
- Construction: 537 expert-authored questions over recent SEC filings, organized by a 9-category taxonomy built with experts from banks, hedge funds and private-equity firms. Questions went through accuracy review. The harness provides Google Search and EDGAR tools.
- Quality: o3 scores 46.8% at $3.79 per query.
- Caveats: the public-subset size is unverified. Mint-Agent reports "FinanceAgentBench v1.1 76.00% / v2 60.49%", which implies a v2 exists ([Mint-Agent](https://arxiv.org/abs/2608.16386)).

**C19. GAUGE** ("One Analyst Is Not Ground Truth")
- Date and link: Jul 2026, v2 Sep 2026, [arXiv 2607.24889](https://arxiv.org/abs/2607.24889).
- Type: eval methodology plus data.
- Finding: when analysts' models of the same company are graded against each other, the median score is 0.33. Single-reference grading is therefore unreliable.
- Grading design: deterministic mechanical checks, rubric judgments, and numeric rules that score judgment-bearing quantities against ranges observed in professional practice.
- Validation: expertise ordering, held-out professional values, and robustness to the LM judge.
- Scale: 1,001 professional valuations covering 922 companies and all 25 GICS industry groups.
- Finding: agents build models far better than they derive company-specific assumptions, and the gap persists after fine-tuning.
- Openness: stated as "publicly released", but no link yet.
- Mirrors: EMB, Frontier Finance. Its grader design suits mirrors with no single reference answer.

**C20. BlueFin**
- Date and link: 29 May 2026, [arXiv 2605.30907](https://arxiv.org/abs/2605.30907).
- Type: eval set.
- Content: 131 tasks over finance workbooks covering synthesis, manipulation and comprehension; 3,225 expert-validated rubric criteria. The LM judge agent reaches α = 0.826 against expert consensus, with macro-F1 0.839.
- Quality: the strongest models average under 50%, and are weakest on "dynamic correctness".
- Openness: dataset and open-source harness claimed; CC BY-NC-SA 4.0.
- Mirrors: EMB, AA-AnalystAgent, Frontier Finance.

**C21. BankerToolBench (BTB)**
- Org and date: Handshake AI, 13 Apr 2026, NeurIPS 2026, [arXiv 2604.11304](https://arxiv.org/abs/2604.11304).
- Type: eval environment, with reusable tools and verifier.
- Construction:
  - 100 tasks built with 502 investment bankers (Goldman Sachs, JPMorgan, Evercore and others). Human completion averages about 5 h, up to 21 h.
  - Agents navigate a data room plus a market-data platform and an SEC EDGAR filings database for about 690 US public companies. Deliverables are Excel models, PPT decks and PDF/Word memos.
  - Rubrics average about 150 criteria per task, weighted 1/3/5/10.
  - v1.1 added an expert validation layer. In v1.2 a task passes only if every weight-10 criterion passes.
  - Grading is done by "Gandalf", an open agentic verifier that opens and checks the deliverables. The suite is packaged in Harbor format.
- Openness: code Apache-2.0, data CC-BY-4.0 ([GitHub](https://github.com/Handshake-AI-Research/bankertoolbench)).
- Quality: the best of 9 models (GPT-5.4) fails nearly half the criteria, and bankers rate 0% of outputs client-ready ([search summary of the abstract](https://arxiv.org/abs/2604.11304)).
- Mirrors: BankerToolBench, EMB, APEX-Agents (banking).
- Caveat: the NeurIPS slides say "3100 tasks", which conflicts with the paper's 100.

**C13 (PRBench, finance half) and C12 (ProfBench, Finance and Consulting MBA)** also apply here.

Other finance items:
- **FrontierFinance** ([arXiv 2604.05912](https://arxiv.org/abs/2604.05912)): 25 modeling tasks (3-statement, LBO, lender, DCF, merger) averaging more than 18 h of skilled labor each, graded by an LLM judge. Openness was not checked (search summary).
- **EMB (Vals AI)**: a private leaderboard on IB/PE Excel modeling. v1.1 is dated 19 Oct 2026, and the top score is Claude Fable 5.1 at about 76.7% ([Vals EMB v1.1](https://www.vals.ai/benchmarks/emb-v1-1); search summary).
- **Stanford EDGAR Filings Dataset** ([arXiv 2606.18192](https://arxiv.org/pdf/2606.18192)): an open, layout-faithful MultiMarkdown reconstruction of SEC filings. It also describes generating new documents by swapping entities, dates, labels and values while keeping the layout. Known only from a search snippet (unverified). It is a potential substrate for filings-based task synthesis that avoids contamination.

Closed or documented finance engines:
- **Mint-Agent** ([arXiv 2608.16386](https://arxiv.org/abs/2608.16386)): a data engine that builds atomic financial-capability tasks plus long-horizon agentic tasks from real financial sources; training is SFT, OPD and RLVR, then merging. It reports FinanceAgentBench v1.1 76.00%, RFC-Bench 98.33% and FinSearchComp T2 69.86%. No data or code links.
- **MiniMax Cowork** finance and spreadsheet synthesis (see Q3).
- **FinEvo** ([arXiv 2611.28239](https://arxiv.org/pdf/2611.28239), "recursive self-improvement for long-horizon financial modeling"): the method was not confirmed.
- An expert-guided dense-rubric RL paper for financial-services retrieval ([arXiv 2610.26932](https://arxiv.org/abs/2610.26932)) reports +6% Recall@3; no release.

### Inferences
- The most practical open route to fresh BankerToolBench or EMB-like tasks is:
  1. Reuse BTB's EDGAR corpus, market-data tool and Gandalf verifier.
  2. Generate data-room scenarios with a WorkGenesis-style anchor-and-verify loop.
  3. Grade with GAUGE-style range rules for assumption-driven quantities, plus weighted rubric criteria (BTB) and a judge calibrated to expert consensus (BlueFin).
- Finance Agent-style QA over filings is the easiest to regenerate. Answers can be fixed by tool outputs, following MiniMax's "evidence-driven reverse derivation", which is closed but documented.

### Gaps
- No information was gathered on Tax Agent Bench, CorpFin or Vals Finance Index; the search budget ran out.
- No open training dataset for financial modeling (Excel LBO/DCF) with validated graders was found.
- The public subsets and licenses of PRBench and Finance Agent were not confirmed.

---

## Q5. Legal (Harvey LAB, Legal Research Bench, LegalBench)

### Takeaway
Legal has one large open agentic evaluation with expert rubrics, Harvey LAB (about 2,010 tasks, MIT). There are also open reasoning evals (LegalBench, PRBench-Legal) and a rubric-derivation method that suits training data, LEGIT. Harvey states that it built an internal document- and scenario-generation pipeline to scale LAB, but the code for it was not seen. No open agentic legal training pipeline was confirmed.

### Cited Findings

**C24. Harvey LAB (Legal Agent Benchmark)**
- Org and date: Harvey, launched 6 May 2026 ([Harvey blog](https://harvey.ai/blog/introducing-harveys-legal-agent-benchmark)).
- Type: eval environment plus harness.
- Construction:
  - Tasks come from real client matters handled by practicing lawyers, split into the discrete assignments an associate would get.
  - Each task is a closed matter file (documents, firm templates, emails) plus an instruction and a required work product (memo, redline, issues list or filing).
  - A document- and scenario-generation pipeline (Julio Pereyra) scales task creation. The worked example uses a fictional acquisition.
  - Rubrics are atomic pass/fail criteria tied to specific deliverable files, under all-pass grading. The example task has 57 criteria and 9 planted issues.
  - No formal rubric-validation process is described. Community auditing is invited.
- Scale: 1,250 tasks and 75k+ criteria at launch. The repo badge now shows 2,010 tasks across 24 practice areas plus contracting ([GitHub](https://github.com/harveyai/harvey-labs)). NVIDIA NeMo Gym pins v0.2.0 at 2,010 tasks ([NVIDIA docs](https://docs.nvidia.com/nemo/gym/evaluation/legal-agent-bench)). Mercor lists 1,749 tasks and 100k+ criteria ([Mercor](https://www.mercor.com/apex/partner-benchmarks/harvey-lab-leaderboard/)).
- Openness: MIT; `lab-core` harness. The repo has no statement on training use.
- Mirrors: Harvey LAB, Legal Research Bench (partially), APEX-Agents (law).
- Caveat: LawNext notes that the task choices reflect Harvey's view of what good legal work looks like ([LawNext](https://www.lawnext.com/2026/05/some-thoughts-on-harveys-launch-of-lab-an-open-source-long-horizon-benchmark-for-legal-ai-agents.html)).

**C25. LEGIT (Legal Issue Trees)**
- Date and link: Nov 2025, ACL 2026, [arXiv 2512.01020](https://arxiv.org/abs/2512.01020).
- Type: dataset (eval and RL rubric source).
- Pipeline: court judgments are converted into hierarchical trees of the parties' arguments and the court's conclusions, and the trees serve as rubrics for issue coverage and correctness. Reliability is checked with human expert annotations and by comparison with coarser rubrics.
- Scale: 24K instances and 3,697 case types (the type count is from a search snippet).
- Quality: RAG improves overall reasoning. RL with rubrics improves correctness but reduces coverage.
- Openness: a search snippet says code and data are released, but the abstract page shows no URL (unverified). The jurisdiction is not stated on the abstract page.
- Mirrors: LegalBench-style reasoning, PRBench-Legal, Legal Research Bench.

**Other legal references**
- **LegalBench** ([arXiv 2308.11462](https://arxiv.org/pdf/2308.11462), 2023): the standard collaboratively built legal-reasoning eval. Its task count (162 in the paper) was not re-fetched in this session.
- **CLERC** ([arXiv 2406.17186](https://arxiv.org/pdf/2406.17186)): an open-source pipeline that turns the Caselaw Access Project into legal retrieval and RAG-analysis data, for both training and evaluation (from the search summary). It suits legal-research leaves.
- **PRBench-Legal** (C13): 47 US jurisdictions plus international tasks.

### Inferences
- A Harvey LAB mirror could be regenerated by:
  1. Running a WorkGenesis-style synthesis that plants issues in synthetic matter files, as LAB's example plants 9 issues.
  2. Using the planted issues as ground-truth rubric anchors.
  3. Validating with LEGIT-style issue trees taken from real judgments.
  The "planted issues → criteria" design gives a natural difficulty knob: the number and subtlety of planted issues.

### Gaps
- Legal Research Bench could not be identified before the search budget ran out.
- Whether Harvey's scenario-generation scripts are in the public repo is unconfirmed (there is a `scripts/` folder whose contents were not visible).
- Licenses for LEGIT and CLERC data were not confirmed.

---

## Q6. Health and medical (HealthBench, MentalHealthBench, MedXpertQA)

### Takeaway
Health is the best-supplied professional domain for *open, rubric-based RL training data*:
- RubricHub (about 30k health prompts, Apache-2.0).
- OnePO-Medical-20K, with an open 8B rubric grader.
- RaR-Medicine (unverified).
- MedCaseReasoning (14.5k case-report cases).

These datasets have pushed 4B–27B open models to HealthBench scores of about 67–71. MedXpertQA's own construction pipeline is documented: difficulty filtering, synthesis to reduce leakage, and expert review. Mental health was not covered.

### Cited Findings

**C26. HealthBench** (reference leaf; open)
- Org and date: OpenAI, May 2025 ([OpenAI](https://openai.com/index/healthbench/)).
- Construction: 262 physicians from 60 countries wrote 5,000 conversations, each with its own rubric.
- Variants: Consensus (34 criteria) and Hard. Data and eval are in OpenAI's repo ([OpenAI](https://openai.com/index/healthbench/); [paper](https://cdn.openai.com/pdf/bd7a39d5-9e9f-47b3-903c-8b847ca650c7/healthbench_paper.pdf)).
- "HealthBench Professional" scores are reported by HuatuoGPT-3, but its provenance was not checked.

**C27. HuatuoGPT-3 / OnePO-Medical-20K**
- Org and date: FreedomIntelligence (CUHK-SZ), 5 Oct 2026, [arXiv 2610.05966](https://arxiv.org/abs/2610.05966).
- Type: RL training data, grader and models.
- Data: 20,338 tasks.
  - 10,191 multiple-choice questions with exact-match rewards.
  - 10,147 open-ended tasks scored against clinical criteria. A search snippet of the paper says these come from PMC-OA case reports, and that GPT-5 Chat checks each rubric against the source case to drop hallucinated or clinically unreasonable criteria (unverified detail).
- Openness: HuatuoGPT-3-Grader-8B (rubric reward model) released; code Apache-2.0; the dataset license was not stated ([GitHub](https://github.com/FreedomIntelligence/HuatuoGPT-3)).
- Quality: 70.1 HealthBench Total for the 27B model, and 71.4 / 68.3 HealthBench Professional for 27B / 9B. The OnePO method beats SFT+RL by 2.7 points with only 20K samples.
- Mirrors: HealthBench (open-ended half), MedXpertQA (MCQ half).

**C9 (RubricHub, medical share 27.1%)** and **C10 (RaR-Medicine)** apply here as well.

**C28. InfiMed-ORBIT**
- Date and link: Oct 2025, v5 May 2026, [arXiv 2510.15859](https://arxiv.org/abs/2510.15859).
- Method: rubrics generated per case to guide incremental RL on medical dialogue, without a knowledge base or a fine-tuned judge.
- Quality: with only 2k samples, Qwen3-4B-Instruct improves on HealthBench-Hard from 7.0 to 27.5.
- Openness: release not confirmed.

**C29. MedXpertQA** (leaf; open)
- Org and date: Tsinghua C3I, ICML 2025, [arXiv 2501.18362](https://arxiv.org/abs/2501.18362).
- Construction: filtering and augmentation to raise difficulty above MedQA; specialty board-style questions; data synthesis to reduce leakage; multiple rounds of expert review.
- Scale: 4,460 questions, 17 specialties, 11 body systems; Text and MM (multimodal) subsets; a reasoning subset.
- Openness: [GitHub TsinghuaC3I/MedXpertQA](https://github.com/TsinghuaC3I/MedXpertQA); license not stated.

**C30. MedCaseReasoning**
- Org and date: Stanford (Zou lab), May 2025, [arXiv 2505.11733](https://arxiv.org/abs/2505.11733).
- Content: 14,489 diagnostic QA cases from open-access case reports, with reasoning statements derived from clinicians' own reasoning.
- Quality: fine-tuning gives +29% diagnostic accuracy and +41% reasoning recall (relative).
- Openness: data, code and models open ([GitHub](https://github.com/kevinwu23/Stanford-MedCaseReasoning)).
- Mirrors: MedXpertQA (diagnosis), and HealthBench's completeness axis.

Other health items:
- **MedAgentGym** ([arXiv 2506.04405](https://arxiv.org/abs/2506.04405)): an executable code-sandbox environment with 72,413 instances in 129 categories from 12 biomedical scenarios. Online RL gives +45.28%. Release of trajectories is not confirmed on the abstract page.
- **ClinConsensus** ([arXiv 2603.02097](https://arxiv.org/pdf/2603.02097)): Chinese physician-curated rubrics, 2,500 cases with 30 criteria each. Eval only (search summary).

### Inferences
- HealthBench mirrors can be regenerated with open parts: PMC case reports → rubrics written by an LLM grounded in the case and checked against the source (HuatuoGPT-3 style) → multi-model aggregation and difficulty evolution (RubricHub) → reward from the open Grader-8B or a frontier judge. MedXpertQA-style MCQs can follow its own documented pipeline: filter by model difficulty, rewrite or synthesize to reduce leakage, then expert review.

### Gaps
- MentalHealthBench and any mental-health dialogue or rubric pipelines were not researched (search budget exhausted).
- Multi-turn patient-simulator environments (for example AgentClinic or MedAgentBench) were not verified this session.

---

## Q7. Workflow / automation environments (simulated SaaS, CRM, email/calendar, enterprise) — work.automation

### Takeaway
This is the best-covered area for *open environments and environment generators*:
- Agent World Model: 1,000 SQLite/MCP environments, data under CC BY 4.0.
- EnvScaler (MIT).
- EnterpriseLab and EnterpriseBench (Fujitsu).
- Gaia2/ARE.
- TheAgentCompany.
- CRMArena-Pro.
- Open synthetic enterprise data substrates: OrgForge, EnterpriseRAG-Bench, HERB, EnronQA.

AutomationBench itself is public (600 tasks, programmatic state assertions, hosted on the Prime Intellect Environments Hub), but its task-construction method is not documented.

### Cited Findings

**C22. AutomationBench**
- Org and date: Zapier, about 20 Apr 2026, [arXiv 2604.18934](https://arxiv.org/html/2604.18934).
- Type: eval environment (usable for RL).
- Construction:
  - 600 public tasks, 100 each in sales, marketing, operations, support, finance and HR, plus 200 unscored "simple" tasks.
  - 47 simulated SaaS apps with about 500 endpoints.
  - Each task has trigger data and a pre-populated initial state.
  - Grading is by programmatic assertions on the final world state only; there is no LLM judge.
  - `partial_credit` is explicitly offered as an RL reward.
  - A held-out private set is harder and gets harder across versions to avoid saturation.
- Openness: the CLI `auto-bench` and the env on the Prime Intellect Hub. No license is stated in the README ([README](https://raw.githubusercontent.com/zapier/AutomationBench/4a8e1061254004d9dac807054eed33fad7d1ff14/README.md); [Zapier blog](https://zapier.com/blog/introducing-automationbench/)).
- Caveats: how tasks were authored is undocumented. One Zapier page says "47 real tools"; the README and paper say simulated.

**C23. Agent World Model (AWM)**
- Org and date: Snowflake, Feb 2026, ICML 2026, [arXiv 2602.10090](https://arxiv.org/abs/2602.10090).
- Type: environment-synthesis pipeline plus environments.
- Pipeline: a fully synthetic, code-driven, database-backed generator: scenario → schema → seed data → MCP tools → verifiers over database state. The stage list comes from a secondary listing; the abstract confirms the code- and database-driven design and database-state rewards.
- Scale: 1,000 environments. "10,000 tasks" is from a search summary (unverified).
- Openness: code on [GitHub Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model) (license not identified). HF AgentWorldModel-1K is CC BY 4.0 per a secondary list ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).
- Quality: training on synthetic environments only gives strong out-of-distribution generalization on three benchmarks (not named on the abstract page).
- Mirrors: AutomationBench, i.e. state-assertion SaaS workflows.

**EnterpriseLab + EnterpriseBench** (Fujitsu Research)
- EnterpriseLab ([arXiv 2603.21630](https://arxiv.org/abs/2603.21630), Mar 2026): MCP-exposed enterprise apps (EnterpriseArena: 15 apps, 140+ tools across IT, HR, sales and engineering), automated trajectory synthesis from environment schemas, and integrated training. 8B models match GPT-4o on its workflows at 8–10x lower cost, with about +10% on EnterpriseBench and CRMArena.
- The abstract page lists no code link. A secondary list gives GitHub ast-fri/EnterpriseLab, no license identified. EnterpriseBench has 500 tasks under MIT ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).

**CRMArena / CRMArena-Pro** (Salesforce)
- Source: [arXiv 2505.18878](https://arxiv.org/abs/2505.18878).
- Content: 19 expert-validated task types over sales, service and CPQ; B2B and B2C Salesforce orgs; persona-driven multi-turn interactions; confidentiality tests.
- Quality: top agents reach about 58% single-turn and about 35% multi-turn.
- Openness: HF Salesforce/CRMArena and CRMArenaPro, with B2B/B2C schemas; live sandbox orgs with credentials in the README; CC BY-NC 4.0, research use only ([GitHub](https://github.com/SalesforceAIResearch/CRMArena)).
- The synthetic CRM-data generation procedure was not verified in this session.

**Other open environments** (from [awesome list](https://github.com/gumlau/awesome-workplace-agent-environments); a secondary source, not individually opened)

| Environment | Content | License |
|---|---|---|
| TheAgentCompany (CMU) | 175 tasks; GitLab, chat, ownCloud, Plane | MIT |
| Gaia2 / ARE (Meta) | 12 apps, 101 tools, 1,120 scenarios | MIT / CC BY 4.0 |
| EnvScaler (RUC) | 191 environments; skeleton → scenario → verification functions | MIT |
| WorkBench | 690 tasks | MIT |
| SaaS-Bench (UniPat) | 23 systems, 106 tasks | Apache-2.0 code |
| Toolathlon (HKUST) | 32 apps, 604 tools, 108 tasks | not stated |

**Open data substrates** (same list)

| Dataset | Content | License |
|---|---|---|
| OrgForge | synthetic Slack, Jira, Confluence, email, tickets | MIT |
| EnterpriseRAG-Bench (Onyx) | about 500K synthetic documents, 500 questions; generation framework released | MIT |
| HERB (Salesforce) | 39,190 items | CC BY-NC |
| EnronQA | 103,638 emails, 528,304 QA pairs | CC BY 4.0 |

Infrastructure: Prime Intellect `verifiers` (MIT), HF OpenEnv (BSD-3) and Harbor (Apache-2.0) are common env/task formats; BTB ships in Harbor format (C21). The listing says the Prime Intellect Environments Hub held "2,500+" community environments as of 10 Nov 2026 (unverified).

### Inferences
- AutomationBench mirrors are the easiest leaves to regenerate procedurally: an AWM or EnvScaler-style generator (schema → seed state → tools → state-assertion verifiers) produces the same reward type, programmatic assertions on final state. Difficulty can be controlled by the number of apps, assertions and distractor records.

### Gaps
- AutomationBench's authoring pipeline and license are unknown.
- Most entries in this section come from a secondary curated list, and their licenses and scale need checking per repository.

---

## Q8. Business simulators (Vending-Bench, YC-Bench) — work.business-sim

### Takeaway
YC-Bench is the one open, seedable, deterministic business simulator. It is MIT-licensed, uses a SQLite discrete-event engine and TOML presets, and works as a regenerable environment. Vending-Bench and Vending-Bench 2 are well documented but no code was found. Beyond these two, open business-sim generators with difficulty control are scarce.

### Cited Findings

**C31. YC-Bench**
- Org and date: Collinear AI, 1 Apr 2026, ICML 2026, [arXiv 2604.01212](https://arxiv.org/abs/2604.01212).
- Type: open simulation environment.
- Design:
  - The agent is CEO of an AI startup for 1–3 simulated years, acting only through a CLI against a SQLite discrete-event simulation.
  - A 20-turn context window forces use of a scratchpad.
  - Contracts come from a marketplace in 4 domains, with reward, work quantity and deadline. A missed deadline costs 35% of the reward and lowers prestige.
  - Employees are tiered, with uneven per-domain productivity.
  - Hidden adversarial clients inflate work after acceptance.
  - `--seed` gives deterministic runs, and TOML presets expose the tunable parameters.
- Quality: 12 models × 3 seeds. Only 3 models reliably beat the $200K starting capital. Claude Opus 4.6 averages $1.27M; GLM-5 reaches $1.21M at 11x lower cost. Failing to detect adversarial clients causes 47% of bankruptcies.
- Openness: MIT ([GitHub](https://github.com/collinear-ai/yc-bench); [docs](https://www.mintlify.com/collinear-ai/yc-bench)).
- Mirrors: YC-Bench, and a Vending-Bench-like long-horizon coherence test.

**Vending-Bench, Vending-Bench 2 and Arena** (Andon Labs; closed code)
- Vending-Bench ([arXiv 2502.15840](https://arxiv.org/abs/2502.15840)): runs exceed 20M tokens. The paper links no code repository.
- Vending-Bench 2 design: $500 starting balance, 1 simulated year, a $2 daily fee, and termination after 10 days unpaid. Suppliers are found by web search and may be adversarial (bait-and-switch, delays). Ordering and negotiation happen by email, and payments are irreversible. Demand depends on weekday, season, weather and price. The context window is about 69K tokens, and output tokens are charged at $100 per million.
- Scoring is the final bank balance; the top score is about $16.8K, against an estimated "good strategy" of about $63K.
- The Arena variant is multi-agent and competitive.
- No open-source status is stated ([Andon Labs](https://andonlabs.com/evals/vending-bench-2)).

### Inferences
- A Vending-Bench mirror would have to be re-implemented from the published design. YC-Bench's seed and preset architecture is a ready template for a difficulty-controllable generator: share of adversarial clients, deadlines, starting capital and context budget.

### Gaps
- No open re-implementation of Vending-Bench was found (unverified; search budget ran out).
- YC-Bench's preset-to-difficulty mapping is not documented.

---

## Q9. Leaf mirror map, closed-but-influential pipelines, and gap assessment by subdomain

### Takeaway
By subdomain, open pipeline support ranks roughly as follows:

| Rank | Subdomain | Status |
|---|---|---|
| 1 | work.automation | open env generators + open envs |
| 2 | work.health | open rubric-RL data + grader |
| 3 | work.office (spreadsheets) | Spreadsheet-RL end to end |
| 4 | work.finance | open expert evals + tool data, no training pipeline |
| 5 | work.general | many documented pipelines, little released data or code |
| 6 | work.legal | open eval (LAB), no training pipeline |
| 7 | work.business-sim | YC-Bench only |

The claim that "almost no open training pipelines" exist is wrong as a statement about *documented pipelines*. It is roughly right as a statement about *fully released pipelines with code, data and rubrics* for work.general.

### Cited Findings

**Leaf → best open mirror source** (C-numbers refer to the entries above)

work.general
- **Agents' Last Exam**: open v1.1 (122 public tasks, GitHub), but Epoch flags grader flaws (C8). To regenerate: C1 or C2 recipe plus outcome checkers.
- **GDPval**: 220 gold tasks. To regenerate: WorkGenesis (C1, not released), WorkFactory (C2, partial), Agent-R² (C6), MiniMax Cowork (closed). Open seeds: JobBench (C4), Synthetic Computers (C3).
- **AA-Briefcase**:
  - Private: 4 multi-week scenarios, 91 tasks, about 2,000 files, 3,500+ emails, 25,000 Slack messages, graded by rubric plus pairwise analytical and presentation scores.
  - Public: one Lite scenario (Due Diligence) on HF, built by experts from Google, McKinsey and BCG ([Artificial Analysis](https://artificialanalysis.ai/articles/aa-briefcase)).
  - To regenerate: Synthetic Computers (C3), Workspace-Bench (C17), OrgForge, HERB.
- **APEX-Agents**: open 480 tasks, but there is a training-use conflict (C5). The world-building recipe is documented.
- **JobBench**: open, with a documented pipeline (C4).
- **RLI**: best agent 2.5%; public subset not checked ([arXiv](https://arxiv.org/abs/2510.26787)).
- **GDPx, LifeVal**: not found.

work.automation
- **AutomationBench**: public 600 tasks plus a Prime Intellect env (C22). To regenerate: AWM (C23), EnvScaler, EnterpriseLab.

work.office
- **OfficeQA Pro**: open corpus plus documented asynth seeding (C15).
- **GDP.pdf**: not identified; the C15 corpus and pipeline is the closest PDF analogue.
- **SpreadsheetBench**: Spreadsheet-RL (C14).
- **AA-AnalystAgent**: private, 80 questions ([Artificial Analysis](https://artificialanalysis.ai/articles/aa-analyst-agent)). To regenerate: C14, C15, C20.

work.finance
- **Finance Agent**: C18; regenerate via evidence-driven reverse derivation over EDGAR (BTB tool data, C21).
- **Frontier Finance and EMB**: C19, C20, C21.
- **BankerToolBench**: C21, open.
- **PRBench**: C13, open.
- **Tax Agent Bench, CorpFin, Vals Finance Index**: not researched.

work.legal
- **Harvey LAB**: C24, open, MIT.
- **LegalBench**: open.
- **Legal Research Bench**: not identified; candidates are C25 (LEGIT) and CLERC.

work.health
- **HealthBench**: C26; regenerate with C9, C27, C10.
- **MedXpertQA**: C29, with its pipeline; also C30.
- **MentalHealthBench**: not researched.

work.business-sim
- **YC-Bench**: open (C31).
- **Vending-Bench**: design only.

**Closed or not-released but influential pipelines** (documented enough to re-implement)
- WorkGenesis (C1): model only.
- Agent-R² (C6) and WorkBorne (C7): no release.
- Sage-A1.5 ([arXiv 2610.28578](https://arxiv.org/abs/2610.28578)): model only; the environment pool is unverified.
- MiniMax M2-series Agentic Cowork ([arXiv 2605.26494](https://arxiv.org/html/2605.26494)): GDPval-anchored office synthesis, workbook-walk spreadsheet synthesis, slide pipeline. MiniMax-M2 reports GDPval-AA 50.0. The M4 report was not read.
- Databricks KARL ([arXiv 2603.05218](https://arxiv.org/abs/2603.05218)): an "agentic synthesis pipeline" with iterative bootstrapping for enterprise-search RL over six KARLBench regimes; release not stated. Databricks asynth for OfficeQA Pro V2 is internal (C15).
- Mint-Agent finance data engine ([arXiv 2608.16386](https://arxiv.org/abs/2608.16386)).
- EnterpriseClawBench ([arXiv 2606.23654](https://arxiv.org/abs/2606.23654)): 852 tasks mined from proprietary enterprise sessions, each with recovered fixtures, rewritten prompts, hard rules and semantic rubrics. Data is withheld; only the protocol and one sanitized example are released.
- Surge AI Corecraft: 1,150 customer-support tasks; not released ([awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).
- Mercor's SkyRL training guide claims that fewer than 1,000 expert-labelled tasks nearly double an open model's APEX-Agents score. The page returned 403; claim unverified ([Mercor](https://www.mercor.com/blog/training-frontier-knowledge-work-agents-a-397b-rl-training-guide-with-skyrl/)).
- Commercial environment vendors: Fleet, Centific RLEaaS (FinSim and MedSim), Scale, Mercor, AfterQuery, Copula Lab, UniPat ([Centific](https://www.centific.com/blog/centific-launches-rl-environments-as-a-service-the-first-industry-authentic-training-infrastructure-for-enterprise-ai-agents); [awesome list](https://github.com/gumlau/awesome-workplace-agent-environments)).

### Inferences
**Gap assessment by subdomain**

- **work.general** (largest share of frontier leaves)
  - Pipelines now exist and work: WorkGenesis, WorkFactory and Agent-R² report +300 to +700 GDPval-AA Elo, or roughly doubled APEX pass@1, at 4B–35B scale.
  - What is missing is a released, end-to-end open implementation with rubrics. The closest open combination is JobBench's gates, APEX's Archipelago infrastructure and baselining, and Synthetic Computers' environments, with C1's loop re-implemented.
  - Difficulty control is the weakest part across all of them.
- **work.office**
  - Spreadsheets: solved for open training (C14).
  - Document QA: an open substrate exists, but the generator is internal (C15).
  - Slides and documents as *deliverables*: true gap; only closed MiniMax recipes exist.
- **work.finance**
  - Evaluation side: strong, open, expert-rubric environments with tool data (C21, C13, C12, C20, C19).
  - Training side: a true gap for financial-modeling and banking-deliverable training data.
  - Grading insight from GAUGE: single-reference grading of financial models is invalid, with median 0.33 agreement between analysts. Mirrors must use range-based checks.
- **work.legal**
  - Evaluation side: one large open agentic eval (C24) plus reasoning evals.
  - Training side: only LEGIT-style rubric derivation (release unconfirmed). This is a true gap for agentic legal training pipelines.
- **work.health**: well supplied for rubric-RL on HealthBench-style tasks and for MCQ reasoning. Mental health and multi-turn clinical sims are unassessed.
- **work.automation**: well supplied (C22, C23, EnvScaler, EnterpriseLab, Gaia2, TheAgentCompany, CRMArena-Pro, open data substrates).
- **work.business-sim**: thin. There is one open seedable simulator (C31). Vending-Bench is closed, and there is no general procedural business-scenario generator.

### Gaps
- Leaves not researched because the shared web-search budget ran out: GDPx, LifeVal, GDP.pdf, Tax Agent Bench, CorpFin, Vals Finance Index, Legal Research Bench and MentalHealthBench. Their construction and openness should be checked in a follow-up.
- Many licenses and scales in Q7 rest on one secondary curated list ([awesome-workplace-agent-environments](https://github.com/gumlau/awesome-workplace-agent-environments)) and need per-repository checks.
- The MiniMax-M4 technical report (Dec 2026), which likely holds the newest "Cowork" details, could not be fetched because the PDF exceeds the fetch size limit.
