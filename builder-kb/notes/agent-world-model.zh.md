---
title: 'Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning'
short_name: Agent World Model (AWM)
year: 2026
authors: Snowflake AI Research & UNC Chapel Hill (Zhaoyang Wang, Canwen Xu, Boyi Liu, Yite Wang, Siwei Han, Zhewei Yao, Huaxiu Yao, Yuxiong He)
tags:
- 沙箱与 Runtime
- 自动造题闭环
- 任务设计
category: 21-data-synthesis
one_liner: 从百个域名自动合成千个 SQLite+FastAPI+MCP 可执行环境，支撑大规模多轮在线 RL。
links:
  paper: https://arxiv.org/abs/2602.10090
  code: https://github.com/Snowflake-Labs/agent-world-model
  dataset: https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K
---

# Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning

[English](./agent-world-model.md) | **中文**

> **核心提要**：Agent World Model（AWM，Snowflake AI Research & UNC Chapel Hill，**ICML 2026**，RL 基础设施已合入 `meta-pytorch/OpenEnv`）面向工具调用 Agent 在线强化学习（RL）的“环境稀缺与状态失真”瓶颈，提出了一套遵循真实软件工程生命周期的全自动代码驱动环境合成管线。AWM 仅以 **100 个热门网站域名** 为种子，不依赖任何既有任务集或 API 文档，按「场景扩增 → 需求任务 → SQLite 数据库 Schema 与初始样例数据 → RESTful 接口规格 → FastAPI/SQLAlchemy/MCP 单文件后端 → 数据库状态差分验证器」五阶闭环，以平均 **\$0.57 / 环境**（GPT-5）的超低成本批量合成 **1,000 个可执行环境、35,062 个工具与 10,000 条任务**（`AgentWorldModel-1K`，CC BY 4.0），平均每个环境包含 **18.5 张关系表、35.1 个工具与 1,984.7 行代码**，跨环境 AST 函数重复率为 **0.0%**。基于其中 526 个环境开展每步 **1,024 并发隔离实例**的在线 GRPO（含滑动窗口历史感知切分与后台环境预取），`Arctic-AWM-4B/8B/14B` 在完全分布外的 BFCLv3、$\tau^2$-bench 与 MCP-Universe 上实现全面正向泛化，显著击败 GPT-5 环境模拟器与 EnvScaler。

## 1. 研究动机与形式化建模：为什么需要“代码+数据库”世界模型？

多轮工具调用 Agent 的大规模在线 RL 长期卡在两难境地：
- **真实世界与人工环境难以规模化**：绝大多数真实业务系统不开放可反复写入的测试 API，人工精雕的环境（如 $\tau^2$-bench 仅 3 个、TheMCPCompany 仅 5 个）无法撑起通用工具调用泛化所需的广度。
- **纯 LLM 模拟环境（World Simulator）既失真又昂贵**：每一步状态转移与观测都靠大模型临时编造，极易出现状态前后矛盾与幻觉，且每步交互都需推理调用，拖垮在线 RL 吞吐。

AWM 提出把基于模型的强化学习中的“世界模型”具象化为**可执行的程序代码 + 关系型数据库**，将每个合成环境 $E_i$ 严谨实例化为部分可观测马尔可夫决策过程（POMDP）：

$$E_i = \bigl(\mathcal{S}_{E_i},\ \mathcal{A}_{E_i},\ \mathcal{O}_{E_i},\ T_{E_i},\ \{R_\tau\}_{\tau \in \mathcal{T}_{E_i}}\bigr)$$

- **状态空间 $\mathcal{S}_{E_i}$**：由 **SQLite 关系型数据库**（含主键、外键、唯一约束与索引）持久化承载，取代此前工作中简陋的 NoSQL 或键值字典，强制约束状态转移的事务一致性。
- **动作空间 $\mathcal{A}_{E_i}$、观测空间 $\mathcal{O}_{E_i}$ 与状态转移 $T_{E_i} : \mathcal{S}_{E_i} \times \mathcal{A}_{E_i} \to \mathcal{S}_{E_i} \times \mathcal{O}_{E_i}$**：由基于 FastAPI + SQLAlchemy ORM + Pydantic v2 构建并统一暴露为 **MCP（Model Context Protocol）** 服务的 Python 接口层实现，Agent 只能通过协议调用工具、无法越权直操底层数据库。
- **任务奖励 $R_\tau$**：由针对每条任务生成的数据库前后快照差分脚本（配合 LLM-as-a-Judge 或纯代码判定）输出。

## 2. 端到端软件工程式合成管线与执行期自修复

AWM 最核心的 Builder 洞察在于**“需求驱动、先规格后实现、以数据库 Schema 为唯一真值源”**。直接让大模型一次性写出 2,000–3,000 行含 30+ 工具的后端代码极易产生接口幻觉与字段错配，因此 AWM 将合成拆解为严格有序的七个子环节（对应开源 CLI `awm gen {scenario,task,db,sample,spec,env,verifier}`）：

```text
  100 个热门网站域名 (仅用域名)
        │
        ▼ [Stage 1: Scenario 扩增, $0.43/100]
  Self-Instruct 扩展 ─► LLM CRUD 适宜度过滤 (剔除纯内容/搜索/AI 站)
                     ─► 嵌入余弦去重 (<0.85) + 类目配额上限 ─► 1,000 有状态场景
        │
        ▼ [Stage 2: Task 需求合成, $0.56/100]
  每场景 k=10 条自包含任务 (强制 API 可解 + 跳过登录 user_id=1) ─► 10,000 任务
        │
        ▼ [Stage 3: Database 状态层, Schema $3.59 + Sample $13.75 /100]
  SQLite DDL 生成 (最小必要表+主外键+索引) ──► 隔离执行测试 ◄─┐
        │                                                    │ 失败回溯
  任务前置条件分析 ─► 依外键顺序 INSERT 样例数据 ──► 执行测试 ◄─┤ 独立 LLM 压缩报错
        │                                                    │ (200–500 tok)
        ▼ [Stage 4: Interface 交互层, Spec $23.74 + Code $12.81 /100]  最多 5 轮自修复
  两段式合成：先出原子化 RESTful API Spec (operation_id/类型/示例)      │
        │     再以 DB Schema 为真值源生成单文件 FastAPI+ORM+MCP 后端     │
        └──► 启动 Uvicorn + MCP health & list_tools 探活检验 ◄──────────┘
        │
        ▼ [Stage 5: Verification 奖励层, $2.21/100]
  每任务生成 SQLite 前后库差分脚本 (`--mode sql` 证据提取 / `--mode code` 纯代码判分)
        │
        ▼
  产物：AgentWorldModel-1K (1,000 Envs / 35,062 Tools / 10,000 Tasks & Verifiers)
```

### 2.1 各阶段关键造境工程决策（源码与 Appendix A 核验）

1. **有状态 CRUD 场景准入与反坍缩（§3.1 & Fig. 10–11）**：Prompt 明确区分“可逼真合成的结构化数据”（价格、库存、订单状态、日程、传感器读数）与“不可逼真合成的内容型站点”（新闻正文、维基百科、真实排序搜索引擎、AI 聊天机器人），通过 LLM 分类器过滤只读站点、嵌入相似度阈值 `0.85` 去重并限制电商等热门类目占比，产出涵盖电商、金融、航旅、医疗、LMS、CRM、物联网、物流与合规审计的 1,000 个异构场景。
2. **需求前置与去鉴权简化（§3.2 & Fig. 12）**：每场景生成 $k=10$ 条具体、参数齐全（含具体商品名、预算、日期等，无需额外追问）的 API 可解任务，控制单环境复杂度在大模型可靠编码范围内；同时统一假定**已完成认证（`user_id=1`）**，剥离密码哈希、会话 Token 与登录流程，把有限上下文预算聚焦在深层业务逻辑上。
3. **前置条件感知的初始数据合成（§3.3.1 & Fig. 14–15）**：空表无法跑通查询/更新/删除任务。Sample Data 阶段显式要求模型逐条剖析 10 个任务的前置条件，并满足 7 类覆盖规则（检索任务必须同时造匹配与不匹配行、列表任务至少 5–10 条、更新/删除任务预置可改/可删记录、聚合任务保证统计基数、含时间跨度与状态多样化），按外键依赖拓扑生成单行标准 `INSERT INTO table (cols) VALUES (vals);` 语句，且 `users` 表首行固定为 `id=1`。
4. **先原子化 Spec、后单文件代码，冲突时以 DB Schema 裁决（Fig. 16–20）**：先生成面向 Agent 友好的机器可读 REST 规格（强调原子化、可组合的基础 CRUD 接口而非巨无霸端点，隐式绑定 `user_id=1`、含 80 字内 summary 与 200 字内单行 description），再生成零外部依赖的单文件 FastAPI + SQLAlchemy ORM + Pydantic v2 服务。提示词设置了极细的避坑守则（禁止 `metadata`/`query` 撞 SQLAlchemy 保留字、Python 关键字字段用尾下划线映射 `Field(..., alias=...)`、禁止动态构造 `response_model`、禁止 Pydantic v1 `orm_mode`），并强制声明：**若 API Spec 与 DB Schema 冲突，一律以 DB Schema 为唯一真值源**。值得注意的是，为压低代码生成出错率，Fig. 19 第 10 条硬性禁止在后端代码里写 `try/except`、`HTTPException` 与额外输入校验——这一取舍直接影响了后文分析的边界 Bug 形态。
5. **轻量级执行自修复机制与容错阈值（§3.3.1 & Appendix A.3）**：每步代码产出后立即在隔离环境中执行 DDL、跑通 INSERT 或启动 MCP 服务测活（`awm/core/check.py` 检查服务响应与 `list_tools`）。一旦报错，先用独立 LLM 调用将完整 Traceback 压缩为 200–500 Token 的根因修复摘要再附回原 Prompt 重试，上限 5 轮。为控制整体成本，Schema 与样例数据允许 **$\le 10\%$** 局部表/行失败，而环境服务启动保持 **0%** 失败容忍（5 轮均超阈值则择优保留最低错误率版本）。

### 2.2 合成规模、成本与复杂度统计（Table 1–3 & B.3）

以 GPT-5 驱动全管线合成 1,000 个环境的成本仅约 **\$570.9**（每 100 个环境明细见下表），首次尝试成功率均超 **85%**，自修复平均仅需 **1.12–1.13 次**：

| 合成阶段 | 首次/自修复后成功率 | 平均尝试轮次 | 每 100 环境成本（GPT-5） | 产出核心复杂度指标（Table 2 & B.3） |
| :--- | :---: | :---: | :---: | :--- |
| Scenario 扩增 | — | — | \$0.43 | 1,000 唯一有状态场景（余弦去重 <0.85） |
| Task 需求生成 | — | — | \$0.56 | 10,000 条任务（每环境 10 条） |
| Database Schema | 88.3% | 1.12 | \$3.59 | 均值 **18.5** 张表（中位 18.0，90 分位 25.0） |
| Sample Data | 88.2% | 1.12 | \$13.75 | 均值 **129.3** 条初始记录（90 分位 192.0） |
| Toolset Spec | — | — | \$23.74 | 均值 **35.1** 个 MCP 工具（90 分位 45.0，共 35,062 个） |
| Environment Code | 86.8% | 1.13 | \$12.81 | 均值 **1,984.7** 行代码（90 分位 2,586.0）；AST 函数重复率 **0.0%** |
| Verification Code | — | — | \$2.21 | 10,000 套差分校验函数（`sql` 与 `pure_code` 双版本） |
| **合计** | — | — | **\$57.09** | 规模为 EnvScaler（191 环境/18.6 工具/662 行）的 **5.2×** 与代码量 **3.0×** |

跨生成器泛化实验（Table 7，100 环境 / 1,000 任务）证明该管线高度**模型无关**：

| 评测维度 | 具体指标 | GPT-5 | Claude-4.5-Sonnet | Qwen3.5-122B-A10B |
| :--- | :--- | :---: | :---: | :---: |
| **合成成功率 ($\uparrow$)** | Database / Sample Data / Env Code | 88.3% / 88.2% / 86.8% | **100.0% / 100.0% / 99.0%** | 79.0% / 97.0% / 77.0% |
| **质量均分 (1–5, $\uparrow$)** | Task Feasibility / Data Alignment / Toolset | **3.99** / 4.84 / **4.98** | 3.84 / **4.92** / 4.97 | 3.15 / 4.32 / 4.30 |
| **代码缺陷 ($\downarrow$)** | 含 Bug 环境占比 / 均 Bug 数 | **83%** / 2.70 | 89% / **2.11** | 100% / 3.82 |
| **多样性 ($\uparrow$)** | 平均配对语义距离（Mean Pairwise Distance） | 0.34 | 0.31 | **0.35** |

三类闭源与开源底座产出的语义多样性几乎一致，证实多样性主要源于管线结构而非特定模型。代码级相似度审计（Table 14）进一步确认：跨 1,000 个环境的 **TSED AST 函数重复率（阈值 $\ge 0.5$）为 0.0%**，API 端点名 Jaccard 仅 **0.004**，Schema 类名 Jaccard 仅 **0.009**，Token Jaccard 均值 0.183（残差主要来自 FastAPI/SQLAlchemy 语法关键字）。

### 2.3 真实合成环境全栈解剖：Spotify 案例（Table 17 & Fig. 23–25）

以合成出的音乐流媒体环境（Spotify）为例，可直观看到 AWM 的工程落地深度远超玩具 Mock：
- **复杂组合任务（Table 17）**：如 *“创建名为 ‘Morning Focus 2025’ 的歌单并添加 Daft Punk 最热门的前 10 首歌曲”*、*“基于近期收听历史筛选 ‘chill’ 情绪的 30 首歌保存为 ‘Chill Evening Mix’”*，以及 *“创建协作歌单并加入 1990s 摇滚前 5 + 2010s 流行前 5”*，均需跨表检索、排序聚合与事务写入协同完成。
- **关系型数据层与单文件服务（Fig. 23–24）**：共生成 **25 个 SQLAlchemy ORM 数据模型**（覆盖 `users`、`artists`、`tracks`、`albums`、`genres`、`playlists`、`podcasts`、`listening_history` 及多对多关联表）与约 **2,400 行自包含 Python 代码**；启动时通过 `DATABASE_PATH` 环境变量动态挂载独立 SQLite 文件并在 `startup` 钩子自动建表，原生适配千并发隔离重启。
- **统一 MCP 工具层（Fig. 25）**：对外暴露 **45 个原子化 MCP 工具**（如 `mcp_tool_search_artists`、`mcp_tool_get_artist_top_tracks`、`mcp_tool_create_playlist`、`mcp_tool_get_top_tracks_grouped_by_genre`），每个接口均附带完整参数类型、默认值、自然语言描述与返回体 JSON 示例，由 Agent 首步调用 `list_tools` 动态发现并按需串联。

## 3. 大规模多轮在线 RL 训练基础设施与泛化实证

为验证合成环境的真实训练价值，作者基于 AgentFly + verl 构建高并发在线 GRPO 管线，在 526 个环境（3,315 条任务）上训练 Qwen3-4B / 8B / 14B 思考模型（即 `Arctic-AWM` 系列）：

1. **双层元工具协议（Two-Level Tool Abstraction）**：Agent 不直接硬编码各环境数十个工具 Schema，而是只面对 `list_tools`（首步且仅允许调用一次，动态发现当前环境工具）与 `call_tool(tool_name, arguments)` 两个统一元工具，配合六条步级格式约束与错误早停（减少约 **27%** 平均 rollout 耗时）。
2. **千并发隔离与后台环境预取（Pre-fetching）**：每步训练 `batch=64 × G=16` 并发拉起 **1,024 个独立隔离的 MCP 进程与独立 SQLite 拷贝**，任务结束通过拷贝覆盖瞬时重置数据库；同时在梯度更新期间由后台线程预热下一批环境进程，掩盖服务启动延迟。
3. **历史感知训练（History-Aware Sample Splitting，§4.2）**：针对部署期滑动窗口截断历史 $h_t^{\text{trunc}}$ 与传统单前向全历史训练之间的分布错配，AWM 将每条 $T$ 轮轨迹拆成 $T$ 条独立训练样本（每条保留系统提示、首条用户任务、首轮 `list_tools` 交换及最近 $w=3$ 轮历史，仅在当前轮动作 Token 上算 loss），在 GRPO 中直接对齐截断分布：
   $$\mathcal{L}_{\text{GRPO}} = \mathbb{E}_{\tau, E_i, \{y^{(k)}\}}\!\left[\frac{1}{G}\sum_{k=1}^{G} A^{(k)} \sum_{t=1}^{T_k} \log \pi_\theta\!\left(a_t^{(k)} \mid h_t^{\text{trunc},(k)}\right)\right]$$
   配合 DAPO 高裁剪比 `0.28`、KL 系数 `0.001` 与序列级重要性采样，仅 96 步（`lr=7e-7`）即在三大完全 OOD 基准上取得强劲跃升（Table 4）：

| 模型规模 | 训练方法 | BFCLv3 Overall | $\tau^2$-bench Pass@1 / Pass@4 | MCP-Universe Overall |
| :--- | :--- | :---: | :---: | :---: |
| **Qwen3-4B** | Base（未训练） | 54.92 | 15.83 / 34.89 | 6.15 |
| | GPT-5 Simulator（LLM 模拟环境） | 55.52 | 13.67 / 35.25 | 6.15 |
| | EnvScaler（191 环境 SFT+RL） | 54.06 | **28.96 / 51.80** | 4.47 |
| | **AWM（526 环境纯在线 GRPO）** | **64.50** (+9.58) | 22.57 / 43.89 (+6.74) | **6.70** (+0.55) |
| **Qwen3-8B** | Base | 53.83 | 26.44 / 50.72 | 6.70 |
| | GPT-5 Simulator | 52.53 | 31.30 / 54.32 | 6.15 |
| | EnvScaler | 36.83 (-17.00) | **39.39 / 63.31** | 5.59 |
| | **AWM** | **65.94** (+12.11) | 33.45 / 55.40 (+7.01) | **11.17** (+4.47) |
| **Qwen3-14B** | Base | 61.25 | 36.69 / 55.40 | 8.38 |
| | GPT-5 Simulator | 67.68 | 31.39 / 55.40 | 10.62 |
| | **AWM** | **70.18** (+8.93) | **39.03 / 57.19** (+2.34) | **12.29** (+3.91) |

- **环境数量缩放规律（Fig. 4）**：仅用 10 个环境会严重过拟合、表现大幅倒退；扩至 100 个环境已带来显著跃升并在 BFCLv3 与 MCP-Universe 上反超 191 环境的 EnvScaler；继续扩至 526 个环境仍呈单调上升趋势。
- **与 EnvScaler 的对比启示**：EnvScaler 依赖已有任务集造境，在 $\tau^2$-bench 上因分布重叠领先，却在 BFCLv3（平均 -8.93）与 MCP-Universe（平均 -1.39）上明显退化；AWM 则是唯一在全尺寸全基准上稳定正增益的方法。
- **难度分层与未解题率（Table 5 & 8）**：在 AWM 自身任务上，Claude-4.5-Sonnet 仅取得 **62.6%** Pass@1（平均 8.5 步、7.1 个唯一工具，13.7% 触及 20 步上限），GPT-5.1 仅 **36.1%**，11+ 工具调用的 Very Hard 桶有 **69.0%** 双方均未解出；RL 全程中仍有 23.7%–28.2% 任务从未被 Qwen3-4B/8B/14B 解通。

## 4. 质量剖析、工程短板与方法边界

论文在 §6.1 与 Limitations 中诚实剖析了大规模自动代码合成环境的现实边界：
1. **残余代码缺陷与“去防御式编程”的代价**：人工抽检 100 个环境发现，尽管 AWM 阻塞任务率（11.5%–14.0%）远低于 EnvScaler（46.8%–57.1%），仍有 **74%–83%** 的环境含至少 1 处边缘 Bug（均 2.70–4.13 个/环境），其中 **44%** 源于缺失空值/边界校验，**14%** 源于外键/唯一约束冲突（这与 Fig. 19 禁止生成异常处理直接相关），好在在线 RL 期间实际触发环境运行时错误的轨迹占比稳定维持在约 **4%**。
2. **静态一次性造境与单域边界**：AWM 属于一次性静态开环合成，无法像闭环演化系统（如 [EnvOpt](./envopt.zh.md)）那样随策略成长动态补短板；且当前任务均为单场景、单步清晰指令，未覆盖多轮澄清对话、跨应用协作或拒答场景（导致 BFCLv3 幻觉/拒答分在 8B 上由 76.42 略降至 70.80）。
3. **无鉴权与无对抗注入**：剥离登录认证虽然大幅提高了合成成功率，但也意味着模型未受过权限边界与恶意观测注入训练，直接部署到金融/医疗等高敏真实系统存在越权风险。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 落地「任务需求 → 关系型 Schema → 前置数据 → 原子 Spec → 代码」的软件工程正序流水线

- **论文/一手锚点**：AWM 证明跳过规格直出 2,000+ 行工具代码极易幻觉失配；采用“先定 10 条具体需求 → 推导出最小 SQLite DDL → 依任务前置条件按外键拓扑灌样例数据 → 拆出原子化 REST Spec → 以 DB Schema 为最终裁决源生成 FastAPI+MCP”五阶流水线，不仅把单环境合成成本压到 **\$0.57**，还把环境阻塞率压到 EnvScaler 的约四分之一（14% vs 57%）。
- **落地做法**：在我们自研多轮工具调用或企业工作流 Benchmark 时，强制实行**两级契约解耦**：先冻结“任务清单 + 关系型数据库 DDL + 前置条件数据”三件套并通过真实 SQLite 灌库自检，再由独立阶段产出原子化、可组合的 OpenAPI/MCP 工具规格，最后生成后端并明文规定“Schema 优先级高于文档”。同时在种子扩增阶段借鉴 AWM 的**可合成性分类器**（明确过滤依赖真实新闻正文、实时排序或黑盒推理的场景）+ 嵌入去重（0.85）+ 类目配额上限，避免环境池坍缩。
- **适用边界与避坑**：切忌为了提高一次通过率照搬 AWM Fig. 19“完全禁止 `try/except` 与参数校验”的做法——在 RL 训练中 4% 崩溃可由奖励屏蔽容忍，但在 **Benchmark 评测**中，一个合法边界入参触发 500 内部崩溃会直接污染榜单公正性；评测环境构造必须保留规范的 4xx 参数校验与可解释业务报错。

### 5.2 用「SQLite 文件快照拷贝 + 后台预热 + 轻量级执行自修复」打造高吞吐可重置沙箱

- **论文/一手锚点**：AWM 用单文件 SQLite 替代重型分布式数据库或昂贵 LLM 模拟器，实现每步 1,024 并发独立实例与秒级文件拷贝重置，并用后台线程在梯度更新期预取下一批服务；每阶段靠“隔离执行 + 200–500 Token 报错摘要回喂”仅用均 1.13 次自修复即达成 >85% 首次成功率。
- **落地做法**：构建需要高频重置的评测沙箱或 Agent 训练环境时，优先将环境状态收敛为**可序列化、零跨实例共享的轻量本地状态文件**（SQLite DB / 压缩工作区快照），并通过“先启动服务 → 自动 `list_tools` 探活 → 报错摘要压缩再修补”的流水线自动化验收。面对长时多步批量评测，可复用 AWM 的**双层元工具协议**（`list_tools` + `call_tool`）降低跨环境 Harness 适配成本。
- **适用边界与避坑**：SQLite+FastAPI 仅适用于单进程可表达的确定性 CRUD 业务；涉及复杂并发锁、富前端渲染、文件系统编译或跨多服务异步消息队列的场景，仍需容器级隔离与更重的运行态快照（如 Docker OverlayFS）。此外，`list_tools` 统一封装虽利于跨基准迁移，但评测时需注意是否与原基准原生 Function Calling 协议存在格式转换偏差。

### 5.3 警惕「低数量环境过拟合」与「纯正向工具奖励诱发拒答退化」

- **论文/一手锚点**：AWM 缩放实验（Fig. 4）显示仅在 10 个环境上训练会导致严重过拟合、性能大跌，扩到 100–526 个异构环境才释放持续 OOD 泛化；同时，因合成任务全为“必须调工具完成”且格式奖励惩罚不调工具，导致 BFCLv3 拒答/幻觉类指标出现退化（8B 从 76.42 降至 70.80）。
- **落地做法**：无论是合成 RL 环境池还是构造通用 Agent 评测集，**环境广度（数百级异构 Schema 与端点，且需用 AST TSED 与端点 Jaccard 核验真多样性）比单环境硬凑上百条同质任务更关键**；同时在任务生成 Stage 2 中，必须按比例主动注入**不可解/缺工具/缺权限/需澄清的负向拒答任务**，防止造出的基准或训练池只奖励“逢题必调工具”的盲动策略。
- **适用边界与避坑**：如果目标业务本身是高深度垂直生态（如特定企业 ERP），单纯铺量 500 个浅层 10-task 玩具环境反而难以覆盖深层业务耦合——此时应将 AWM 的广度合成与 [EnvOpt](./envopt.zh.md) 的多轮短板迭代机制结合，先广度打底、再针对高频失败机制做深度演化。

### 5.4 把「训练-评测上下文截断契约对齐」前移至数据与 Harness 设计阶段

- **论文/一手锚点**：AWM Table 11 给出震撼消融：在滑动窗口 $w=3$ 下训练的模型若评测时不截断（Misaligned），$\tau^2$-bench Pass@1 直接从 **22.57 暴跌至 9.35**（Pass@4 从 43.89 跌至 15.11）；而训练与评测对齐截断策略则显著击败全历史训练（BFCLv3 64.50 vs 55.35）。
- **落地做法**：构建长程多轮 Benchmark 与数据管线时，必须将**上下文窗口管理协议**（如是否保留首轮工具清单、滑动保留多少历史轮次、超长观测如何摘要/截断）作为显式配置写入 Benchmark 元数据与数据集契约，而不是留作评测脚本里的隐式默认参数；在合成长程任务时也要显式控制工具返回 JSON 的体积，避免单次 `list_tools` 或查询返回撑爆上下文。
- **适用边界与避坑**：固定窗口截断（$w=3$）在单步可查证的 CRUD 任务里表现优异，但在需要回溯 10 轮前用户口头约束或跨多表推理的长程任务中可能丢失关键前提（AWM 评测长上下文时也不得不放宽到 $w=10$）；设计长程记忆 Benchmark 时应明确区分“依赖即时工具观测”与“依赖跨轮状态记忆”的任务类型。

### 5.5 用「多级代码与难度双指标」验收自动造境管线本身

- **论文/一手锚点**：AWM 建立了非常完整的新环境集质检面板：包括跨环境 AST 结构编辑距离（TSED）、端点/类名 Jaccard、强模型分层步数 Pass@1 分布（1–3 / 4–6 / 7–10 / 11+ 工具调用）以及多裁判阻塞率对比，证明“千个环境不是千篇一律的换皮模板”。
- **落地做法**：每次迭代自动化造境流水线后，把 **AST 重复率、API 端点 Jaccard、前置条件可解阻塞率、以及双强模型（异族模型）分层步数通过率**设为发版仪表盘，重点剔除两类劣质环境：① 端点换名但函数体抄袭的伪多样环境；② 强模型在 1–3 步即 95% 通关或因 Schema/样例数据断裂导致全员阻塞的无效环境。
- **适用边界与避坑**：如 Table 8 所示，强模型（如 GPT-5.1）有时会因系统提示遵循偏好出现意外拒答拉低表面 Pass@1（36.1% vs Sonnet-4.5 的 62.6%）；因此用模型探针标定任务难度时，必须交叉比对至少两个异族强模型，并对“两者皆败（Neither Pass）”的桶做抽样人工排障，区分“真高难”与“环境隐性 Bug”。

## 原始资料与溯源

- **论文原文**：[arXiv:2602.10090 — Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning](https://arxiv.org/abs/2602.10090)（Snowflake AI Research & UNC Chapel Hill，ICML 2026）
- **开源代码与 RL 生态**：[Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model)（注：核验仓库根目录未包含独立 `LICENSE` 文件，故此处仅确认源码公开可访问，不对其代码许可作未经声明的推断） · [meta-pytorch/OpenEnv 集成](https://github.com/meta-pytorch/OpenEnv/tree/main/envs/agent_world_model_env)
- **开源数据集与模型**：[Snowflake/AgentWorldModel-1K](https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K)（CC BY 4.0，含 1,000 环境、10,000 任务与 `sql`/`pure_code` 双模式验证器） · `Snowflake/Arctic-AWM-{4B,8B,14B}`
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2602.10090` HTML 全文（正文 §1–§7、Limitations、Table 1–17、Figure 1–30 及 Appendix A–B），并核验 `Snowflake-Labs/agent-world-model` 仓库 README 及核心源码（`awm/core/verifier.py`、`awm/core/verify.py`、`awm/core/check.py`、`awm/prompts.py`）与 `Snowflake/AgentWorldModel-1K` 数据集卡片；全部数据、公式与代码细节均严格锚定一手来源。
