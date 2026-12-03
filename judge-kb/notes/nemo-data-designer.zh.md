---
title: 'NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation'
short_name: NeMo Data Designer
year: 2026
authors: NVIDIA (Johnny Greco, Nabin Mulepati, Andre Manoel, Eric Tramel, Kirit Thadaka, Mike Knepper, Dhruv Nathawani, Dane Corneil, Yev Meyer, Alex Watson, Maarten Van Segbroeck)
tags:
- 确定性验证
- Rubric 设计
- 统计稳健性与防漂移
category: 21-data-synthesis
one_liner: 将确定性校验、多维结构化 LLM 裁判与过滤后分布审计内嵌为 DAG 一等列的质量治理体系。
links:
  paper: https://arxiv.org/abs/2609.17699
  code: https://github.com/NVIDIA-NeMo/DataDesigner
  site: https://docs.nvidia.com/nemo/datadesigner/
  dataset: https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA
---

# NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation

[English](./nemo-data-designer.md) | **中文**

> **核心提要**：NeMo Data Designer（NDD，Apache-2.0，报告对应 v0.9.0）表面上是一套支撑约 **10 万亿 Token** 生产规模的多模态合成数据框架，但从评测与 Judge 工程视角审视，其最大价值在于将**质量门禁（Validators & LLM/VLM Judges）**、**旁路交互取证（Traces）**与**过滤后分布画像（Profiling & Drift Audit）**原生提升为声明式列依赖 DAG 的一等节点。NDD 明确确立“客观契约靠确定性验证器、语义标准靠与生成器解耦的结构化多维裁判”的分层判分原则，并在源码层面实现了静态 Python/SQL Linter（`ruff`/`sqlfluff`）、本地可调用函数、跨信任边界远程 HTTP 验证器、结构化 `Score` Rubric 裁判列（`LLMJudgeColumnConfig`）以及 `JudgeScoreProfiler` 分布画像工具；更通过六大实战案例（JSON/SQL 68% 瀑布淘汰、搜索 Agent 14% 轨迹留存、1,140 万长文档 VLM 裁判过滤、提示敏感度 15 pp 震荡治理、普查人口学红队与长程评测人群）深刻揭示了“验证即选择、选择必改分布”的系统级评测规律。

## 1. 论文全景与评测视角的核心问题

合成数据生成（SDG）早已深入 LLM 预训练、后训练、多模态理解与 Agent 轨迹合成全链路，但多数工程实践仍把“生成”与“验证”杂糅在脆弱的胶水脚本里，导致三类高频质量失控：

1. **判分与生成耦合、难以溯源**：校验逻辑藏在单个大 Prompt 或事后临时脚本中，失败原因无法定位到具体生成阶段，也无法保留被拒样本以复盘判分器本身是否过严或漏杀。
2. **滥用同源 LLM 裁判掩盖客观错误与共享盲区**：把本可程序化检验的 Schema 合规性、SQL 方言语法、引用格式丢给同一个生成模型自评，导致生成与裁判共享盲区且放大表面文风偏好。
3. **只审终态均分、忽视筛选造成的分布漂移与提示脆弱性**：激进的拒绝采样（Rejection Sampling）虽然拉高留存样本的平均分，却往往无声抹除高难度、罕见方言或冷门子群；与此同时，评测与训练模板的细微措辞变动即可在早期模型上引发高达 **15 个百分点** 的分数震荡。

NDD 的整体解法是用**声明式列依赖 DAG（YAML / `DataDesignerConfigBuilder` 等价）**统一描述数据生成、确定性校验、语义打分与视图导出：上游由 `SeedDatasetColumn`、14 类统计 `SamplerColumn`（含条件参数与列间不等式约束）和级联贝叶斯网络 `SDG-PGMs` 提供可控统计接地；中游由异步行组调度器与 AIMD 自适应限流层调度文本、代码、结构化、图像、嵌入及 MCP 工具生成；下游将各类 Validator 与 LLM/VLM Judge 作为显式图节点接入，配合 `preview()` 小样本双审（同时检查通过与被拒记录）与 `DataDesignerDatasetProfiler` 完成闭环质检。

## 2. NDD 分层质检架构：确定性验证器、结构化 Judge 与画像审计

从开源代码（`packages/data-designer-config` 与 `packages/data-designer-engine`）及论文 §2.3–2.7、§3.3 核验，NDD 的质量评估栈由四层互补机制构成：

```text
  上游候选列 (LLMText / LLMCode / LLMStructured / Image / MCP Trace)
                           │
                           ▼
 ┌─────────────────────────────────────────────────────────────────────────┐
 │ Layer 1: 确定性验证列 (ValidationColumnConfig, drop=False 保留诊断)      │
 │  ├─ ValidatorType.CODE:                                                 │
 │  │   • PythonValidator (AST + ruff 静态映射 Pylint 5 级错误与 0–10 分)  │
 │  │   • SQLValidator (sqlfluff 分方言 PRS 语法错误 + DECIMAL 等规则检查)  │
 │  ├─ ValidatorType.LOCAL_CALLABLE: 批处理 DataFrame 任意确定性断言/Schema │
 │  └─ ValidatorType.REMOTE: 跨边界 HTTP 验证服务 (沙箱执行/单测/外部核验)  │
 └─────────────────────────┬───────────────────────────────────────────────┘
                           ▼
 ┌─────────────────────────────────────────────────────────────────────────┐
 │ Layer 2: 多维结构化语义裁判列 (LLMJudgeColumnConfig + list[Score])      │
 │  • 独立逻辑别名 critic (如 temperature=0.1，可绑定异族/更强 VLM 模型)    │
 │  • 每个 Score(name, description, options={分档: 判准}) 强制结构化输出    │
 │  • 支持 multi_modal_context (图像/页面接地审查) 与可选 MCP 工具核查      │
 │  • 旁路保留 {col}__trace 与 {col}__reasoning_content 供裁判审计          │
 └─────────────────────────┬───────────────────────────────────────────────┘
                           ▼
 ┌─────────────────────────────────────────────────────────────────────────┐
 │ Layer 3: 质量瀑布筛选与旁路证据留存 (Rejection Sampling + Provenance)   │
 │  • 通过集经 Processor 重塑导出 (Chat / BEIR / 评测视图)                  │
 │  • 被拒集保留失败标志、裁判分与中间列，供 preview() 与多轮迭代归因       │
 └─────────────────────────┬───────────────────────────────────────────────┘
                           ▼
 ┌─────────────────────────────────────────────────────────────────────────┐
 │ Layer 4: 数据集画像与分布漂移审计 (DataDesignerDatasetProfiler)          │
 │  • JudgeScoreProfiler：汇总裁判分直方图、均值分布及代表性打分+理由抽样   │
 │  • 过滤前后 Sampler/Seed 覆盖分布对比，检测拒绝采样引发的难例/子群偏移   │
 └─────────────────────────────────────────────────────────────────────────┘
```

### 2.1 三类确定性验证器的精准边界（源码核验）

NDD 明确主张“凡属客观可判定的格式、语法、Schema 与引用要求，一律前置确定性验证，不交由 LLM Judge 猜测”。源码中 `ValidationColumnConfig` 支持三种模式：

1. **内建静态代码与方言验证器（`ValidatorType.CODE`）**：
   - `PythonValidator`（`engine/validators/python.py`）：采用 `ast` 与 `ruff` 对生成代码做静态分析，将告警映射为 `fatal / error / warning / convention / refactor` 五级并按 Pylint 公式计算连续评分（存在 `fatal` 直接归 0），**全程不执行不可信生成代码**，安全快速但仅能捕获语法与静态规范缺陷，无法替代功能单测。
   - `SQLValidator`（`engine/validators/sql.py`）：调用 `sqlfluff.lint` 按指定方言（PostgreSQL、MySQL、SQLite、TSQL、BigQuery、ANSI 等）检测 `PRS` 解析错误及特定语法坑（如无精度 `DECIMAL(n)` 问题），同样属于静态方言检查。
2. **本地可调用验证器（`ValidatorType.LOCAL_CALLABLE`）**：接受 `Callable[[pd.DataFrame], pd.DataFrame]`，可高效执行 JSON Schema 严格校验、YAML/XML/TOML/CSV 解析、正则答案对齐、引用编号覆盖率核验或内存级 SQLite 沙箱执行验证。
3. **远程 HTTP 验证服务（`ValidatorType.REMOTE`）**：将需要独立运行环境、重型数据库执行、编译单测或受控隔离沙箱的验证剥离到外部 HTTP 服务，明确划清进程外信任边界（配置超时、重试、作用域凭据与网络文件系统隔离）。

### 2.2 结构化 Rubric 裁判（`LLMJudgeColumnConfig`）与生成器解耦

当评测涉及语义相关性、忠实度、视觉接地或自然度等无法用纯代码判定的维度时，NDD 通过 `LLMJudgeColumnConfig` 与 `Score` 对象强制把“自由文本点评”收敛为**显式分档 Rubric**：

- **原子化多维 Rubric 定义**：每个 `Score` 强制声明 `name`、`description`（详细评审指南）与 `options: dict[int | str, str]`（枚举每个整数或标签档位的明确定义）。在推理层，`ModelFacade` 统一管理结构化裁判响应的 Schema 校验与失败后的会话内纠偏/重跑（Appendix C.1），同时支持挂载 `multi_modal_context` 让 VLM 裁判直视原始图像页而非仅读 OCR 文本。
- **一手案例解剖——企业级 Text-to-SQL 五重 Critics 质量瀑布（`enterprise_text_to_sql.py`）**：在 `sqlfluff` 确定性方言校验（`sql_validity_result`）之后，官方配方将语义质检拆解为五个独立 `LLMJudgeColumnConfig` 列，而非塞进单个大而全的 Prompt：

| 裁判列（`LLMJudgeColumnConfig`） | 审查对象 | 源码核验的原子 `Score` 维度 | 工程意图 |
| :--- | :--- | :--- | :--- |
| `sql_prompt_judge_result` | 自然语言需求 `sql_prompt` | `naturalness_of_wording`、`specificity_and_clarity`、`absence_of_sql_jargon` | 拦截“翻译腔/直接背表名字段名”的泄题式伪自然语言需求 |
| `sql_judge_result` | 目标查询 `sql` | `relevance`、`readability`、`scalability`、`standards` | 核验查询是否真正回答需求且符合生产 SQL 规范 |
| `sql_context_judge_result` | 合成库表与样例 `sql_context` | Schema 真实性、干扰表列合理性与上下文一致性 | 拦截与需求脱节或缺少关键关联列的残缺 Schema |
| `sql_data_quality_judge_result` | 脏数据清洗处理逻辑 | `correctness_of_cleaning_logic`、`efficiency_of_cleaning_method` | 专检文本日期、货币符、嵌套 JSON 等生产脏数据转换是否准确 |
| `sql_knowledge_judge_result` | 隐含领域知识推理 | `correctness_of_knowledge_application`、`clarity_of_inference` | 核验跨行业业务公式与术语映射是否存在逻辑偷换 |

  随后再经由表达式列提取每个子维度数值（`{prefix}_{rubric}_score`）执行联合阈值过滤（300K 筛至 96.5K，剔除 ~68%），让每条被拒样本都能精确归因到“需求写坏了 / Schema 缺字段 / SQL 逻辑错 / 脏数据没洗对”的具体阶段。
- **逻辑别名解耦与共享配额治理（§2.4 & Appendix B.2 / C.2）**：通过独立的 `ModelConfig` 别名，生产管线把高温度发散的 `generator` 与低温度（如 `temperature=0.1`）的 `critic` 解耦，论文更在 §4.7 明确建议**在条件允许时将裁判模型与生成模型分离以减少共享盲区**；若二者恰指向同一底层端点，NDD 的 `AdaptiveRequestAdmissionController` 会让它们共享全局并发硬顶、按请求域独立执行 AIMD 限流，防止裁判批量打分与生成抢占配额触发 429 雪崩。
- **裁判结果画像（`JudgeScoreProfiler`）**：`DataDesignerDatasetProfiler` 自动对生成的列统计分布与缺失值，其中的 `JudgeScoreProfiler` 专门面向 `LLM_JUDGE` 列提取各维度的类别/数值直方图分布，并抽样配套的分数与评审理由（`sample_scores_and_reasoning`），让工程师在 `preview()` 与全量跑批后能迅速察觉“裁判打分坍缩到单一高分档”或“理由与分值脱节”等失准迹象。

### 2.3 信任边界、证据可审计性与“可复现配方”

论文 §2.7 与 §3.4 将评测与质检中的安全及复现问题提升到了架构高度：
- **显式外泄与执行隔离**：外部模型端点、MCP 工具、可执行代码/SQL 验证器与第三方插件均为信任边界；可执行验证需配齐超时、网络与文件系统隔离及白名单审计；MCP 工具调用必须配置工具白名单（`allow_tools`）、最大轮次（`max_tool_call_turns`）与超时，并在训练/公开前审查或脱敏 `{col}__trace`。
- **超越字节级复现的“可审计配方”**：外部云端模型和实时工具会随时间漂移，绝对字节级复现往往不切实际；因此 NDD 把 `builder_config.json`（完整序列化种子标识、采样参数、Prompt、逻辑模型别名/版本、推理策略、校验阈值、Judge Rubric、工具配置与导出视图）连同被拒样本诊断一并归档，使任意两轮数据或评测波动均可精确归因；同时在大规模分片跑批时（Appendix D.2），各分片独立保存 `artifact_path/dataset_name` 下的被拒诊断与 Trace 溯源信息，在最终合并阶段不丢失质检审计链。

### 2.4 统计分布保真度与多样性实证基准（`Nemotron-Personas-USA` v1.1）

区别于仅看生成流畅度的粗放检验，NDD 与 `SDG-PGMs` 在 `Nemotron-Personas-USA`（v1.1，1M 记录 / 6M 人物描述 / 22 列 / 0.94B Token）上建立了多轴**群体级分布保真评估体系**：
- **单变量非高斯形态检验**：核验合成年龄呈现贴合美国出生率与死亡率历史波动的“人口金字塔”右偏分布，明确揭示纯 LLM 提示生成会坍缩为虚假钟形正态曲线；
- **二阶及高阶联合条件分布检验**：对照美国人口普查 ACS 5-year 统计表，逐项检验“婚姻状态 × 年龄段”生命周期演化、“学历层次 × 年龄段”代际波动、“州/ZCTA（2.9 万邮编区）× 25 岁以上本科学历占比”地理分布图及 **560+ 职业** 树状结构，论文实证纯 LLM 基线在所有联合分布上均告失败；
- **语义嵌入聚类多样性**：对职业人物描述计算嵌入并降维聚类，验证上游人口学骨架的丰富性真实传导到了下游自由文本语义空间，而非停留在结构化字段层面。

## 3. 六大实战案例中的验证策略与实证定量分析

将论文 Table 1 与 §4.1–4.6 按“验证机制、淘汰漏斗、评测收益”视角重组，可以清晰看到不同任务形态下确定性核验与语义裁判的配比规律：

| 实战场景 | 确定性验证手段 | 语义裁判 / 人工核验 | 漏斗淘汰率与关键指标 | 评测与下游实证结论 |
| :--- | :--- | :--- | :--- | :--- |
| **结构化输出与可用性**<br>（Nemotron 3 Nano / Ultra & Perplexity） | 格式解析器（JSON/YAML/XML/TOML/CSV）+ 精确 Schema 合规校验 + 引用编号正确性与覆盖率程序化核验 | 无（客观契约严格避免 LLM 裁判猜测） | 释放 9,949 条校验 JSON；直接作为 RLVR 精确奖励信号 | Nano: **JSONSchemaBench 80.2% → 86.9%**，**StructEval-Text 64.5% → 72.1%**（TOML/XML 仍最弱）；Ultra: **StructEval-T 78.6% → 82.1%** |
| **Text-to-SQL & CrowdStrike CQL** | 分方言 SQL Linter（PostgreSQL/MySQL/SQLite）；CQL 预清洗去重与敏感值脱敏 | **5 维 LLM Critics** 联合评估 SQL 语义/可读性/清洗逻辑/领域推理；CQL 过滤反向描述质量 | SQL 300K → 96.5K（**剔除 ~68%**） | BIRD: **26.77% → 41.80%**（超 GPT-OSS-120B 38.25%）；CrowdStrike 达 **96%** 合法率与 **2.50/5** 语义分（胜 Sonnet 4.5 的 94% / 2.35） |
| **多跳搜索 Agent 轨迹** | Tavily MCP 工具白名单、轮次与超时硬限制、轨迹终止态与答案核验 | 保留完整 Thought–Action–Observation 旁路轨迹供失败归因（找错实体/无视证据/超预算/综合出错） | 50K 种子 → 24K 问题 → ~7K 有效轨迹（**保留率 ~14%**，均 ~12 工具调用） | 仅保留终态答案无法教会并审计检索策略；完整轨迹使失败模式可定位且成功赋能 Nemotron 3 Super |
| **长文档 VLM 理解** | 文档/页码 ID 绑定、Nemotron Parse OCR 文本与渲染图像对齐、视觉内容分类路由 | **独立强 VLM 裁判**按 5 维过滤：正确性、问题质量、视觉接地、格式合规与训练信号强度 | ~1,140 万 VQA（~45B Token）；四条互补生成流按评测短板逐轮迭代补齐 | **MMLongBench-Doc**: **26.32% → 59.00%**（Nemotron 3 Nano Omni 达 **57.5%**） |
| **提示词鲁棒性池** | 50 组人工锚定前缀配对精确输出**正则表达式**，检验提取对齐性 | LLM 裁判过滤格式合规、正则一致性、指令顺序连贯性与语言质量 | 6 轴变体池按 **25% 规范 + 75% 变体** 混训 | 早期模型同题换问法波动高达 **15 pp**；混训后在 GPQA/MMLU-Pro/竞赛数学/LiveCodeBench 方差**减半（~2×）** |
| **Nemotron-Personas 评测人群基建** | 普查 PGM 联合分布保真检验（非高斯年龄金字塔、生命周期婚姻率、各州学历地图、560+ 职业） | 区域专家审查本地化字段与多文字版本（如印度 2 种印地语文字、比利时 4 语） | 10 区域 / 15 语版（覆盖 ~24 亿人）；USA 1M 记录（6M 人物描述） | 成为多项前沿基准的受控测试人群：**APTO** 老年红队攻击成功率 **6% → 0%**（100 题）；**AMemGym** 10 万人物长程记忆评测；**ProactBench** 50 画像 198 对话 624 触发；**PICon** 7 区域 50 轮一致性评测 |

## 4. 关键方法论洞见与评测局限剖析

论文 §6 对合成数据与自动评测的局限剖析极为清醒，直击当前 Judge 与 Benchmark 建设中的四大顽疾：

1. **裁判天花板与多模态误差传播**：管线只能筛选出它写进规则里的缺陷；一旦验证器漏掉语义错误、偏爱表面文风或 Rubric 本身存在偏置，整批留存数据都会系统性继承该盲区。这在**多模态场景尤为尖锐**：视觉接地无法做确定性校验，VLM Judge 本身是校准不完美的测量仪器；且文档管线中的 **OCR 识别错误会向下游传导**，生成语言流畅、格式完美但事实基于误识文字的“伪高质量 QA”。
2. **拒绝采样引发的隐性分布偏移（Selection-Induced Skew）**：论文明确警示，即使生成前靠统计采样器精心做到各类别均衡，过滤阶段也会优先淘汰困难题、罕见边缘案例与冷门方言——**“先均匀采样 + 后激进过滤”绝不等于“最终集分布均衡”**。必须将通过集与被拒集放在一起对照原始覆盖计划做后置分布审计。
3. **单模板评测的统计脆弱性**：在提示鲁棒性实验中，仅仅改变指令措辞、语气、位置和回答格式（任务本质完全不变），早期 Nemotron 节点的评测准确率就出现高达 **15 pp** 的剧烈摆动。这说明仅凭单一静态 Prompt 模板报告的 Benchmark 榜单分数包含极大的格式过拟合噪声。
4. **合成数据的真值错觉、隐私边界与去污染缺口**：合成记录只是在特定规格和独立性假设下生成的产物（如 Nemotron-Personas-USA 假设给定学历/年龄/性别后职业与邮编条件独立），绝不可误当作真实世界观测；同时满足 Schema 并不代表对下游有效，而条件化于真实语料的生成还可能把原记录敏感信息或公开 Benchmark 题干夹带进中间列与轨迹，必须单独实施隐私脱敏、Benchmark 重叠去污染与下游效度检验。

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 严守「静态/执行确定性前置 + 多维结构化独立裁判」的分层判分栈

- **论文/一手锚点**：NDD 在结构化输出与 Perplexity 引用任务中完全采用程序化解析与引用核验；在 Text-to-SQL 中先跑 `sqlfluff` 方言检查，再用 5 个拆解到原子 `Score(name, description, options)` 维度的低温度 `critic` 裁判瀑布筛选；源码也清晰区分了不执行代码的静态 Linter（`PythonValidator` / `SQLValidator`）与跨边界执行型 `RemoteValidator`。
- **落地做法**：在搭建我们的 Benchmark Judge 流水线时，强制实行三层漏斗：① **廉价静态确定性层**（格式解析、JSON/YAML Schema、正则提取、AST/SQL 静态语法检查），零成本先拦硬伤；② **隔离沙箱执行层**（如远程 HTTP/容器验证器跑单元测试、真实 DB 终态核验），用确定性执行结果替代主观猜测；③ **结构化多维语义裁判层**（仅处理确实需要语义/视觉理解的维度，强制采用带清晰分档定义的枚举 Rubric、低温度设置，且裁判模型必须与被测/生成模型**跨族或更强独立绑定**）。
- **适用边界与避坑**：切忌把 `ruff` 或 `sqlfluff` 这类静态 Linter 误当成功能正确性验证器——语法 100% 合法的 SQL 依然可能查错表或漏掉 `WHERE` 条件；同理，对于长文档 VQA 等依赖上游 OCR/解析工具的评测，严禁只让裁判看 OCR 文本而不把原始渲染图放进 `multi_modal_context`，否则 OCR 错字会被包装成“标准答案”误杀真正看懂原图的模型。

### 5.2 把「过滤前后分布漂移审计 + 裁判分数画像」纳入数据集与 Judge 质检必选项

- **论文/一手锚点**：NDD 在 §3.3、§6 强调拒绝采样必然改写分布，且在引擎中内置了 `DataDesignerDatasetProfiler` 与 `JudgeScoreProfiler`（自动统计裁判打分直方图并抽样“分数 + 理由”供复核），并要求 `preview()` 同步审查被拒记录。
- **落地做法**：无论是在筛选造题数据集，还是在迭代校准 LLM Judge 时，都应固化两项自动化审计报告：① **通过集 vs. 被拒集的覆盖度差分表**——按领域、难度层级、语言/方言、题型统计淘汰率，若某高难或长尾分组淘汰率显著高于均值，立即触发人工抽检判断是“生成能力不足”还是“验证器/Judge 存在系统性误杀”；② **Judge 分数分布与理由抽检画像**——一旦发现某 Rubric 维度 90% 以上样本坍缩在单一分档，或抽样理由与选项定义自相矛盾，直接阻塞发布并修订 Rubric 锚点定义。
- **适用边界与避坑**：`JudgeScoreProfiler` 只能暴露分数分布异常（如方差过小、极端偏态），不能自动证明裁判“判得对”；对于高风险或开放域维度（尤其是视觉接地与专业领域语义），仍必须配合分层人工盲审校准（计算人机一致率 / MAE）才能确认裁判效度。

### 5.3 用「正则配对多壳扰动测试」测量并治理 Benchmark 的提示敏感度漂移

- **论文/一手锚点**：NDD 提示鲁棒性研究揭示，早期模型在完全相同的题目上仅更换指令前缀、语气、严格度、冗长度或格式壳，准确率就能剧烈波动 **15 pp**；通过 6 轴可控变体池 + 正则对齐裁判验证，成功将跨基准敏感度方差压缩约 **2×**。
- **落地做法**：在评测集验收与榜单报告机制中，不应只汇报单一固定模板下的点估计分数。可基于 NDD 的 6 轴扰动思路，为每个核心 Benchmark 维护 **3–5 套语义严格等价、带确定性正则/Schema 解析配对的指令外壳**，在模型发布评测时计算**跨模板均值与极差/标准差（Prompt-Sensitivity Spread）**——既能识破针对官方模板过拟合的“刷榜模型”，也能提前捕获因输出格式解析器过窄造成的评测假阴性。
- **适用边界与避坑**：正则配对的格式约束只能覆盖可抽取答案的客观题（如选择、数值、结构化提取）；在自由长文或开放任务上引入过严格式壳反而可能损害模型推理表达，此时应把“格式遵循度”与“核心答案正确性”分列打分而非一刀切扣零。

### 5.4 用「普查/统计接地人群（PGM Personas）」替代随意编造的交互用户与红队测试集

- **论文/一手锚点**：`Nemotron-Personas` 通过普查驱动的 `SDG-PGMs` 复现真实人口的年龄、婚姻、地域学历与 560+ 职业联合分布，已被广泛用于 **APTO** 老年群体安全红队（攻击成功率 6% → 0%）、**AMemGym** 10 万人物长程记忆评测、**ProactBench** 主动交互触发评测与 **PICon** 50 轮人设一致性评测，避免了 LLM 随手生成千篇一律年轻英语中产画像的评测盲区。
- **落地做法**：在设计多轮交互、安全红队、个性化记忆或用户模拟器评测（类似 [EnvOpt](./envopt.zh.md) 中的模拟用户场景）时，用**统计接地的结构化画像池**（明确覆盖老年/低学历/多地域/跨职业/多语种与不同性格特质）取代手写寥寥几个刻板人设，按分层抽样报告各人群子集的通过率与安全失守率，暴露模型在非主流群体上的隐蔽短板。
- **适用边界与避坑**：PGM 仅反映源统计表的边际与低阶条件分布（且受公开数据维度限制存在若干条件独立近似），绝不能把合成人群红队表现直接等同于真实世界公平性证明；高敏安全与合规评测仍需在合成人群广覆盖筛查后，辅以真实领域专家与目标受众的实地测试。

### 5.5 将「旁路 Trace 留存、无外泄边界与可审计配方」固化为评测可信基线

- **论文/一手锚点**：NDD 强制将 MCP 交互历史（`{col}__trace`）与思维链独立落盘而非混入最终答案，规定远程验证器与工具必须跨显式信任边界做白名单/超时/隔离管控，并在导出时打包不可变 `builder_config.json` 实现跨轮次变更可溯源。
- **落地做法**：我们的评测 Harness 与自动质检管线应把**原始工具交互 Trace、确定性验证报错日志、Judge 逐项打分与理由、以及冻结的裁判配置文件**绑定同一评测运行 ID 全量归档；同时在调用 LLM Judge 时严格控制可见字段（按需仅向裁判展示必要输入、真实工具回执与最终交付物，防范隐藏思维链干扰或 Prompt 注入），并把 Benchmark 去污染检查与敏感数据脱敏设为上线前的独立硬门禁。
- **适用边界与避坑**：全量留存轨迹和中间诊断在千万级规模下会带来显著存储与合规风险；工程上应对包含外部 API/私有语料的 Trace 实行分级脱敏与访问审计，避免评测日志本身成为二次数据泄漏源。

## 原始资料与溯源

- **论文原文**：[arXiv:2609.17699 — NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation](https://arxiv.org/abs/2609.17699)（NVIDIA，2026-09，描述 v0.9.0）
- **官方文档与开源代码**：[NeMo Data Designer Docs](https://docs.nvidia.com/nemo/datadesigner/) · [NVIDIA-NeMo/DataDesigner](https://github.com/NVIDIA-NeMo/DataDesigner)（Apache-2.0） · [NVIDIA-NeMo/SDG-PGMs](https://github.com/NVIDIA-NeMo/SDG-PGMs)（Apache-2.0）
- **配套开源数据集**：[nvidia/Nemotron-Personas-USA](https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA)（v1.1，1M 记录 / 6M 人物描述，CC BY 4.0）
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2609.17699` HTML 全文（正文 §1–§9、Table 1、Figure 1–10 及 Appendix A–D），并核验 `NVIDIA-NeMo/DataDesigner` 仓库源码（`column_configs.py`、`validator_params.py`、`validators/python.py`、`validators/sql.py`、`analysis/dataset_profiler.py`、`analysis/column_profilers/judge_score_profiler.py`、`docs/assets/recipes/code_generation/enterprise_text_to_sql.py`）、`NVIDIA-NeMo/SDG-PGMs` README 及 `nvidia/Nemotron-Personas-USA` 数据集卡片；所有接口名、验证逻辑与实验数字均严格锚定一手来源。
