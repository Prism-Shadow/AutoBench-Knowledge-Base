# agents.tool / agents.general 补充检索日志

- 范围：agents.tool（toolathlon, mcp-atlas, mcpmark, tau-bench, skillsbench, bfcl）与 agents.general（agent-arena）
- 产出：`yaml/supplement_agents_tool.yaml`，共 49 条（agents.tool 43，agents.general 6）；`check_new.py ... agents.` 结果为 49 entries, 0 errors
- 日期统一取 arXiv v1 月份；`open` 只在亲眼看到 GitHub/HF 页面时记为 full/data/code，"将发布"一律记 paper

## 1. 检索记录

### Semantic Scholar 前向引用（citations API，带退避重试，共 23 个种子）

| 类型 | 种子（arXiv id，引用数） |
|---|---|
| 叶子基准 | SkillsBench 2602.12670（409）、Toolathlon 2510.25726（109）、MCP-Atlas 2602.00933（69）、MCPMark 2509.24002（59）、τ²-bench 2506.07982（853，接近单次 1000 上限但完整） |
| 已收录 agents.tool 条目 | EnvScaler 2601.05808（87）、AWM 2602.10090（90）、Agent-World 2604.18292（72）、ScaleEnv 2602.06820（42）、EnvFactory 2605.18703（29）、EigenData 2601.22607（23）、SKT 2608.02287（7）、WRIT 2606.02908（4）、AgentMercury 2608.20634（2）、Agent-Reflex 2610.17953（2）、Trajectory2Gym 2610.33568（2）、SynthAPI 2610.37648（1）、PersonaForge 2608.28378（0）、EvoMCP 2610.41479（0） |
| 用户点名条目 | ToolACE-MT 2508.12685（19）、ASTRA 2601.21558（10）、SynthAgent(web) 2511.06101（16）、AutoForge 2512.22857（15） |

- 去重后合并引用列表，排除已在 `existing_pipelines.tsv` 中的 id（known_ids 658 个）。
- 新近（2026-06 以后）的候选主要从上述引用列表里来。

### arXiv API 检索（export.arxiv.org，按提交时间倒序，约 21 组查询）

- MCP 环境合成：`MCP AND environment AND synthesi*`、`"MCP server" AND training`、`MCP AND (trajector* OR dataset)`
- 带状态校验的工具环境：`"tool-use" AND "environment synthesis"`、`"executable environments"`、`"tool environments" AND scal*`
- 函数调用数据：`"function calling" AND data AND synthesi*`、`BFCL AND data`
- 多轮与模拟用户：`"multi-turn" AND tool AND dialogue AND synthes*`、`"user simulator" AND tool`
- 叶子基准名：`tau-bench / tau2-bench`、`Toolathlon`、`MCPMark`、`MCP-Atlas`，以及这几个名字的组合查询
- skills：`"agent skills" AND (synthes* OR dataset OR training)`
- 通用 agent 与 Agent Arena：`"agentic" AND environments AND RL AND scal*`、`"agent arena" OR (preference AND agent AND pairwise AND tool)`、`OpenClaw / Claw-Eval / ClawBench`、`"general agent" AND (environment* OR preference) AND synthes*`、`"reward model" AND agent* AND trajector* AND preference`
- 另按 id 列表批量拉取摘要（abs_batch1–6）。

### 一手页面核验

- 单位：读 arxiv.org/html/<id>v1 的作者块，约 60 篇。
  - WEFT 2609.36887 与 BehaviorPilot 2611.39666 的 HTML 返回 404，改为下载 PDF，用 pdftotext 核对单位、校验器与数字。
- 开放程度：读 GitHub 仓库页与 README，用 HF API 查数据集和模型的存在与许可证，约 35 个仓库或数据集。

### WebSearch：共 2 次（上限 20）

1. Agent Arena 偏好或对战数据集是否公开。
   - 结论：lmarena-ai/leaderboard-dataset 有 agent 子集，但只有排行榜分数，没有原始对战，不构成管线，未收录。
2. 开放的 agentic 奖励模型和轨迹偏好数据集。
   - 找到 Plan-RewardBench（已收录）。
   - 另有 Agent-RRM 2601.22154（偏搜索与 GAIA，转 agents.search）和 OpenReward 2510.24636（偏通用奖励模型，未收录）。

## 2. 用户点名的四项

| 名称 | 核验结论 | 处理 |
|---|---|---|
| ToolACE-MT 2508.12685 | Huawei / SJTU / 哈工大深圳，ICLR 2026；未见数据或代码发布 | 收录，open: paper；增益偏小，已在 caveat 注明 |
| ASTRA 2601.21558 | 贝壳；代码 Apache-2.0；HF 只有 ASTRA-SFT-1k / ASTRA-RL-1k | 收录，open: full；caveat 注明只放出了 1k 样本 |
| SYNTHAGENT | 实为 2601.22511 "Mock Worlds, Real Skills"（USTC）；仓库 haruhi-sudo/SYNTHAGENT 只含部分数据 | 收录，open: code |
| AutoForge 2512.22857 | 通义实验室；在 τ/τ²/VitaBench/ACEBench 上评测；未见代码发布 | 收录，open: paper；摘要没有具体数字 |
| SynthAgent 2511.06101（同名的另一篇） | 面向 WebArena 的 web agent | 属 agents.computer，记入范围外 |

## 3. 收录条目要点（按优先级）

- **Davinci-Tool**（2610.16867，full）
  - 30K 条经执行校验的轨迹。
  - Qwen3-Coder-30B-A3B 在 τ²、BFCL v4 多轮、MCP-Atlas 上大幅提升，超过同族 480B 模型。
- **WEFT**（2609.36887，paper）
  - 环境、任务、harness、评估器作为整体一起演化。
  - Toolathlon-Verified 45.99%，AutomationBench 26.50%。
- **Seed-Evolve-X**（2611.38911，paper）
  - 演化种子策略加产物对比 rubric。
  - Toolathlon-Verified 36.7→49.1。
- **StateForge / ToolSpace**（2611，paper / code）
  - 两者都靠状态反推或从真实 MCP 轨迹挖依赖。
  - StateForge：4B 模型 τ² 达 91%。
  - ToolSpace：七个基准均分 +18 分，还能生成更难的 Pro 版基准。
- **SkillGym（ECNU / MBZUAI 两篇同名）与 SkillCorpus**：SkillsBench 这一侧此前目录里没有专门的数据管线，这三条补上了。
- **agents.general**
  - ClawGym、ClawEnvKit、EnvCraft、RES 构成 Claw 式通用 agent 环境这一支。
  - Qwen-AgentWorld 是世界模型式环境模拟器。
  - Plan-RewardBench 是轨迹级偏好评测。
  - 目前没有找到真正针对 Agent Arena 的公开对战或偏好数据管线。

## 4. 考虑后拒绝（附理由）

**方法或训练算法，不是数据管线：**
- CurateEvo、CM2、StateAlign、WER、Skill-α、RODS、AgentBrew、KATE、FEEs、StaGPO（"Not every user"）
- HarnessBandit、Harness Scaling、ClawGym II、Reward Engine
- SkillAlchemy、SkillX、Skill Self-Play：skill 生成或自博弈方法，没有可复用的数据或环境产出

**workshop 论文或贡献偏薄：** VeriEvolve、Turnslide、Agent Seer、UserProxyBench、StressSim（纯评测）、EdgeGen、PADMÉ、AutoGym

**缺少在所列基准上的证据，或增益太小：**

| 条目 | 理由 |
|---|---|
| Skill2Env | 没有所列基准的数字，仓库 404 |
| CrossEnv（2611.22777） | 主要报 VitaBench 和 Claw-Eval，所列基准只出现一次 |
| COVERT | BFCL 56.5→59.9，增益小 |
| TRUSTEE | NeurIPS 论文，但没有所列基准的数字 |
| AgentSkiller、UniToolCall、StateGen、DiGiT-TC | 规模或证据弱 |
| ToolRACER（Uniphore） | 增益一般 |
| KOPA / EDGE | 韩语细分场景 |
| GitSkills | 挖了 380 万 SKILL.md，但没有报告基准增益 |
| Bittensor SN15 ShoppingBench arena | 规模小，结果在噪声范围内 |

**模型报告而非管线：** Salesforce Koa（闭源模型）、Nanbeige4.2、Nemotron 3.5

**与已有条目重复：** EigenData 平台论文 2603.05553 与已收录 eigendata 同名，内容是 BFCL 审计

**研究或综述，没有发布数据：**
- Cross-Benchmark Generalization 2608.00181（Surge）
- What Makes Good Agentic Data（综述）
- How Data Scales（scaling law 研究）
- LHAW（欠指定评测）
- Trace2Env 一类：轨迹转世界模型的方法，没有给出所列基准增益

**笔记中提到但仍跳过：** MCPDisCo（配方）、MCP-Universe RL（框架）、Nemotron-Agentic-v1（负面审计）

## 5. 范围外发现（只记录，不收录）

| 去向 | 条目 |
|---|---|
| work.* | Cowork-Gym、CoworkEnv、WorkForge、LegoEnv（只报 AutomationBench）、MetaExp、Interlock、Data World、OfficeTown、GraphForge、AssetForge、EnterpriseBench Corecraft |
| work.* / coding.terminal | NexForge（terminal + GDPval） |
| coding.terminal | AutoEnvScaling |
| coding.* | Code2Skill / CodeSkillBank（ant-intl，HF apache-2.0；报 Terminal-Bench、SWE-bench） |
| agents.computer | SynthAgent web 2511.06101、EE-MCP |
| agents.search | Agent-RRM 2601.22154 |
| safety.robustness | ToolHazard |
| infra.env | Nacra |
| infra.recipe | Axion 1.0 |
| 待定 | VHD-Play（Qwen；通用函数调用与电商场景，可能属 agents.tool，但未核实对所列基准的增益） |

## 6. 疑似注入指令

- 没有观察到面向 AI 的指令文本。
- ToolSpace 的 README 要求用户注册第三方 "Boyue API" 密钥才能做在线评测。这是正常的使用说明，不是注入；我没有据此做任何操作，只在 caveat 里注明了这项依赖。

## 7. 未能核实

- **单位**：SynthTools、SPADE、SAP、ClawLoop、ClawEnvKit、RES 的作者块没有明确单位，这几条的 org 留空。
- **单位推定**：EnvCraft 依通讯作者邮箱推定为 HIT；FireFly 多数作者署名为独立研究者。
- **许可证**：多个 HF 数据集的许可证标为 other（Davinci-ToolData、SkillGym-ECNU、daVinci-Agency、MidTool-Mix），具体条款和能否商用都没细查。
- **正文数字**：只读了摘要和 README，没逐表核对的有 ToolACE-MT 的 BFCL 表、AutoForge（摘要没有数字）、GAIS、MidTool、SynthAGENT。
- **校验器归类存疑**：
  - AutoForge：EnvCraft 的对比表称其奖励为 LLM 评审，我归为 state，存疑。
  - MidTool、EnvOpt：论文里校验信号不明确，按管线描述推断。
  - ClawGym：代码加 rubric 混合校验，取 exec。
- **代码是否存在**：标为 paper 的条目（WEFT、Seed-Evolve-X、StateForge、PROVE、ToolVerse、ToolLoop、TURTLE、DIVE、LOGIGEN、HardGen、SENTINEL 等）只确认了论文里没有链接，没在 GitHub 上逐一搜同名仓库。
- **MIMESIS**：下游 8 个交互环境是否包含 τ-bench 未核实，所以没有填 mirrors。
- **Agent Arena**：没找到公开的原始对战或偏好数据；agents.general 下的条目都是通用 agent 环境，而非 Agent Arena 的直接镜像。
- **S2 覆盖**：
  - 两个高引种子（τ²-bench 853、SkillsBench 409）接近单次 1000 的拉取上限，但已拉全。
  - S2 对 2026-11 以后的新论文收录可能滞后，这段时间主要靠 arXiv 检索补。
