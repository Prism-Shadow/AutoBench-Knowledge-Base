# agents.search 补充检索日志（2026-12-08）

产出：`yaml/supplement_agents_search.yaml`，共 29 条新条目。`check_new.py ... agents.search` 结果为 0 errors。

## 1. 调用与预算

- **WebSearch：共 5 次**（上限 20）。查询内容：
  1. WANDR 训练或合成任务；
  2. BrowseComp-ZH 中文训练数据；
  3. DeepSearchQA 训练数据；
  4. WideSearch 表格合成数据；
  5. ResearchRubrics 训练增益。

  结果基本都已被 API 结果覆盖。新线索只有 SPADER、Table-as-Search 和 WideSeek-R1 的 HF 训练集，三者都不入选，见第 3 节。
- **Semantic Scholar citations API**（不占 WebSearch 预算）：26 次成功调用，期间多次遇到 429，靠退避重试完成。覆盖的论文：
  - 已有条目：QUEST、OpenSeeker、OpenSeeker-v2、OpenResearcher、Marco DR、REDSearcher、WideSeek-R1、WideSeek、FORT、LoHoSearch、DeepRubric、SEF、LongCat-DR、WebLeaper；
  - 叶基准：WANDR、DeepSearchQA、ResearchRubrics（两页）、WideSearch、BrowseComp-ZH（五页，共约 500 条施引）；
  - 用户已知项：OffSeeker、ORBIT。
- **arXiv API**：21 次检索（按提交日期倒序）和 8 次 id_list 摘要批量拉取。检索词包括：
  - `abs:BrowseComp` / `WideSearch` / `DeepSearchQA` / `WANDR` / `ResearchRubrics`；
  - GAIA + synthesis；deep research + synthesis；search agent / information seeking + synthesis；
  - wide / exhaustive / table filling；Chinese + 深搜；simulated / offline / virtual + RL；rubric + deep research；
  - OffSeeker / DeepForge / ORBIT 题名；Apodex / Nex-N2 / Aquila；Table-as-Search。
- **一手页面核验**：
  - 39 篇论文的 arXiv HTML，用于核对机构、仓库链接和关键数字；
  - GitHub API（gh）核对约 25 个仓库的创建时间、许可证、目录和 README；
  - HF API 核对约 30 个数据集或模型卡（gated 状态、许可证、文件）；
  - 另抓取 cmass.tech 主页；HF 数据集关键词搜索 10 次（deepresearch、browsecomp、widesearch 等）。
- 每个条目的日期都取 arXiv API 返回的 `published` 字段，即 v1 日期。

## 2. 用户已知项核验

- **DeepForge / OffSeeker**：arXiv 2601.18467，v1 为 2026-01-26，作者来自 Fudan、Tencent Hunyuan 和 HKU，EMNLP 2026。
  - GitHub `Ralph-Zhou/OffSeeker`（MIT）含 `deepforge/` 目录；HF 上有 `OffSeeker/DeepForge` 数据集，未设 gate。
  - 已收录为 `offseeker-deepforge`，`open: full`。
- **ORBIT**：arXiv 2604.01195，v1 为 2026-04-01，University of Waterloo（Jimmy Lin 组）。
  - GitHub `castorini/orbit`（Apache-2.0）；HF `orbit-ai/orbit-20k` 为 CC-BY-NC-SA-4.0。
  - 已收录为 `orbit-search`。id 不用 `orbit`，以免与 InfiMed-ORBIT 混淆。
  - 只在维基 QA 和 FRAMES 上评测，所以不加 mirrors。

## 3. 考虑后未收录的候选

**方法类：只提出训练算法或推理框架，没有可复用的数据管线**
- 训练方法与 RL 信用分配：ClueFlow、EviGraph、IterSynth、Traverse、LEAD-RL、CAFE、FALCA、E-GRPO、CaRR、SPADER、STAMP、ABSeeker、CRISP、KnowGPO。
- 推理或系统框架：Table-as-Search、WebSwarm、SearchOS、InfoSeeker、Web2BigTable、A-MapReduce、MULTILOOP、JIT-Agent。
- 其中有几篇在 WideSearch 或 DeepSearchQA 上报告了提升（如 Traverse），但贡献是方法，不是数据。

**主要贡献是模型而非数据**
- AREX（BAAI，2607.21461）：报告 BC、WideSearch、DeepSearchQA 结果，用到"verified synthetic tasks"但没有描述管线，只放出模型。
- AREX-2（2609.38288）：DeepSearchQA 93.8、GAIA 92.2，但训练数据来自 ML 和算法编程的反思轨迹，不是搜索数据；如收录应归 airnd 方向，见第 4 节。
- Agents-A1（InternScience）、Apodex 1.1、Kimi K3 / K2.5、MiroThinker-1.7 / H1（已由 `miroverse` 覆盖）、Yunque DR、IterResearch。

**已被现有条目覆盖**
- AgentFounder / Agentic CPT（2509.13310）：Tongyi 的 agentic 中期训练，已包含在 `tongyi-deepresearch` 中，数据未发布。
- WebSailor-V2：已在 `websailor` 中。
- WideSeek-R1 训练集：HF `RLinf/WideSeek-R1-train-data`，属于已有条目 `wideseek-r1`，现有条目可补"数据已发布"信息，但该 HF 页面本次未亲自打开。

**未发布数据，且没有可提取的本叶基准数字**
- PrimeSeeker（2609.35816）：9,221 条专家轨迹；论文给出的 GitHub `PengLinzhi/PrimeSeeker` 返回 404；只报告相对自身 SFT 的提升，未提取到绝对分数。
- 其余：GRADS（安全、软件工程和科学文档领域，无链接）、DocArena（Adobe，文档搜索）、DRP（Tencent，仓库 404，只评 DeepResearch Bench）、MetaResearcher（基于 LiteResearcher，已写进其 caveat）、SSRL（LLM 自模拟搜索，偏方法）、Agentic Self-Learning（ASL）、DR-Venus（复用 1 万条开源数据，只做清洗与重采样）。

**偏薄或证据不足**
- BMGQ（ByteDance，2510.24151）：HF 只有加密的英文小样本（少于 1K 题），未见本叶基准训练结果。
- TaskEvolving（2608.02163）：500 题评测集加 RL 栈，无本叶基准增益。
- Wikidata Search Traces（PleIAs）：KG / SPARQL 方向，与网页搜索叶基准无关。
- 查询级 rubric 生成器（2602.03619）：只评 DeepResearch Bench，未见数据发布页面。
- DR-rubric（2606.01091）和 SCORE（2606.04507）：rubric RL 方法。
- ArenaRL / Open-DeepResearch（Tongyi，2601.06487）：2,216 条 RL 训练题，主要贡献是锦标赛式 RL 方法。

**评测集本身，没有可复用的构建管线**
- LiveBrowseComp（人工编写）、K-BrowseComp、Ko-WideSearch、MExAS、OpenDS-World、DeepStress、LoHoSearch（已收录）、Cross-lingual BC-Plus。
- SnapshotBrowseComp（PFN，日语 250 题，配固定网页快照语料）。

**低质量或营销性数据集**
- HF `yatin-superintelligence/Edge-Agent-Reasoning-WebSearch-260K` 及多个同名副本：数据卡自称"synthetically expert-engineered"，内容是查询拆解，不是搜索轨迹，也没有验证。

## 4. 范围外发现（未写入 YAML）

**agents.computer**
- HyWe / HyWeCollector（2610.16319）：搜索与网页操作混合的轨迹合成，HyWeBench 100 题。
- 2610.30181 OpenDS-World：真实网页交互评测。

**多模态搜索**（本叶无对应基准）
- SearchEyes（2607.05943；旧笔记提到过但未入表）、UNIBROWSE、MMSearchArt、Search-RSI、VideoResearchAgent、MTA-Agent、OpenSearch-VL。

**其他方向**
- coding.terminal / work.office：NexForge（2607.14186），用 Terminal-Bench 2.0 与 GDPval 证明效果，数据用于训练 Nex-N2。
- work.legal / work.finance：VADE（TIGER-AI-Lab，2611.30202），从专业公开来源构造可验证分析任务。
- airnd：AREX-2（见第 3 节）。
- reasoning.expert：SciResearcher（2605.01489），合成前沿科学任务。
- 领域深研：WinSyn（企业 QA）、ProductResearch（电商）、QuarkMedSearch / MedResearcher-R1（医疗）。

## 5. 疑似注入指令

在抓取的 arXiv HTML、HF 数据集卡和 cmass.tech 中，用常见注入短语做了关键词扫描，未发现针对 AI 的指令。

## 6. 未能核实或未检查的内容

**WANDR 缺口没有补上**
- WANDR 只有 1 篇施引论文（CAFE）。没有找到为 WANDR 再生任务或报告 WANDR 增益的工作。
- WebSearch 也确认 WANDR 任务源自私有产品日志。

**DeepSearchQA 有了间接覆盖，但仍无专门再生管线**
- 报告 DeepSearchQA 增益的有：Iris（管线未开源）、DR Tulu 2。
- CMASS 把 71 道 DSQA 题投影到固定语料。
- VERITAS 和 TRQA 属于同类的"穷举 / 全召回"生成器。

**中文专属数据仍然缺**
- 中文专属的 BrowseComp-ZH 合成数据仍未找到。
- 相关进展：EvoBrowseComp 有中文 400 题（评测），MindDR Bench 和 Step 的 ADR-Bench 是中文评测，MindDR 和 SearchArt 报告了 BC-ZH 增益，但数据都未发布。

**数字与发布状态的细节**
- S1-DeepResearch 和 SSP 的本叶基准具体分数没有从 HTML 表格中抽出。
- O-Researcher 和 AFM 的 HF 数据集只看了 API 元数据，没有逐文件检查。
- `DeepSearch-World` 的代码是 HF 上的 tar 包，内容未解开检查。
- `Bathys` 的 gated 状态取自 HF API 的 `gated: auto`。
- `Mind-ParaWorld` 的机构由 HF 组织名推断，HTML 作者块中没有机构信息。
- Iris 的 org 只写了"AllSpark Team"，论文未给出公司名。

**未展开的线索**
- S2 施引列表每页 100 条，ResearchRubrics 和 BrowseComp-ZH 已翻页；BrowseComp 原版（2504.12516）的施引太多，没有拉取，靠 arXiv `abs:BrowseComp` 检索（185 条）替代。
- arXiv 检索按提交日期倒序，每个查询最多 50–200 条，更早的结果可能漏掉。
- 只在其他论文表格中出现的 XYZ-Aquila、Nex-N2 的搜索数据来源没有追查。
