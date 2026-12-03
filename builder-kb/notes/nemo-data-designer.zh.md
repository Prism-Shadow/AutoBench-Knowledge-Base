---
title: 'NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation'
short_name: NeMo Data Designer
year: 2026
authors: NVIDIA (Johnny Greco, Nabin Mulepati, Andre Manoel, Eric Tramel, Kirit Thadaka, Mike Knepper, Dhruv Nathawani, Dane Corneil, Yev Meyer, Alex Watson, Maarten Van Segbroeck)
tags:
- 自动造题闭环
- 任务设计
- 行为探针与筛选
category: 21-data-synthesis
one_liner: 声明式 DAG 列依赖合成框架，融合统计采样、PGM 人口学接地与插件化多模态流水线。
links:
  paper: https://arxiv.org/abs/2609.17699
  code: https://github.com/NVIDIA-NeMo/DataDesigner
  site: https://docs.nvidia.com/nemo/datadesigner/
  dataset: https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA
---

# NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation

[English](./nemo-data-designer.md) | **中文**

> **核心提要**：NeMo Data Designer（NDD，Apache-2.0，报告基于 v0.9.0）是 NVIDIA 开源的通用多模态合成数据生成（SDG）框架，已支撑 Nemotron 系列模型研发及企业生产中约 **10 万亿 Token** 的合成数据生成。NDD 的核心工程理念是将散落在胶水脚本里的造数流程重构为**可检查、可复用、人类与 Agent 均可直接编排的声明式列依赖 DAG**：以「统计接地（Statistical Grounding）」为先导，把主题、难度、方言、脏数据模式、人口学画像（含配套 `SDG-PGMs` 级联贝叶斯网络与 100 万条 `Nemotron-Personas-USA`）作为一等公民的采样列注入生成条件；通过 `preview() → 审查诊断 → 修订配方 → create()` 迭代闭环与行组级异步调度 + AIMD 自适应限流引擎解耦“造数规格”与“模型托管/分布式部署”；在结构化输出、Text-to-SQL/CQL、MCP 搜索 Agent 轨迹、1,140 万条长文档 VQA、提示鲁棒性与全球多语种人物画像等六大场景均取得显著下游收益。

## 1. 研究动机与设计哲学：从“胶水脚本”到声明式统计接地

在预训练数据枯竭、后训练指令/推理轨迹扩张以及多模态与 Agent 能力演进的背景下，合成数据已从辅助增强变为大模型生命周期的核心基础设施。论文梳理大量前沿实证后指出，决定合成数据上限的并非原始生成体量，而是三个长期靠一次性胶水代码勉强维持的工程支柱：

1. **刻意控制组成与多样性（Deliberate Composition & Diversity）**：仅在 Prompt 里嘱咐大模型“请尽量多样化”，模型往往坍缩到狭窄的高频模板（如年龄呈钟形正态分布、场景高度同质）；必须通过显式分布控制覆盖长尾与难例。
2. **质量核验与溯源（Verification & Provenance）**：原始生成必须经过可编程验证与语义裁判筛选，且保留中间字段、推理/工具轨迹与被拒样本诊断，否则难以迭代定位缺陷。
3. **与真实世界接地（Real-World Grounding）**：在脱离真实文档、真实 Schema 或真实人口统计分布的闭环里反复自产自销，极易触发分布漂移与模型坍缩（Model Collapse）。

为此，NDD 将合成数据工程抽象为四个一等设计原则：**声明式可审计配置（YAML / `DataDesignerConfigBuilder` 等价）**、**统计接地（Statistical Grounding）**、**内置预览-修订迭代闭环（`preview()` → `create()`）**以及**插件化多模态可扩展性**，并同时面向人类数据工程师与编码 Agent（官方仓库甚至提供兼容 Claude Code 与 Codex 的 `data-designer` Skill）。

## 2. 系统架构：DAG 列编译器、异步执行引擎与外部边界

NDD 在架构上严格分离**数据集声明规格**、**异步调度运行时**与**外部不可信服务边界**（模型端点、MCP 工具、远程验证器、插件包），确保同一份配置既可在本地快速 `preview()`，又能无缝切换到企业网关或 Slurm 多分片集群全量执行：

```text
  声明式规格 (YAML / DataDesignerConfigBuilder) + 插件注册表 (entry points)
   ├─ SeedDatasetColumn / SamplerColumn (14类采样器 + 列间不等式约束) / PGMGenerator
   ├─ LLMText / LLMCode / LLMStructured / Image / Embedding / Expression / Custom
   └─ ValidationColumn (Code/LocalCallable/Remote) + LLMJudgeColumn + Processors
                                   │
                                   ▼  编译期静态校验与拓扑解析
                   ┌───────────────────────────────┐
                   │   DAG Compiler (Jinja2 依赖)  │ ──► 静态拦截循环依赖 /
                   │ 解析 {{col}} 与 multimodal 引用│     启动前仅健康检查被引用别名
                   └───────────────┬───────────────┘
                                   ▼
   ┌───────────────────────────────────────────────────────────────────────┐
   │  Async Runtime (行组 Row-Group 级内存有界 + Parquet 乱序断点续跑)      │
   │  • 单元格级就绪触发 (cell-level readiness)：并行分支交错推进不互相阻塞  │
   │  • 向量化列 (Sampler/Seed/Custom) 按行组运行，模型列按行细粒度调度      │
   │  • 公平调度队列 (按 provider / model / request_domain 隔离防队头阻塞)   │
   └───────────────┬───────────────────────────────────────┬───────────────┘
                   │ 逻辑别名解析 (ModelRegistry/Facade)    │ 跨信任边界调用
                   ▼                                       ▼
   ┌───────────────────────────────┐       ┌───────────────────────────────┐
   │ AdaptiveRequestAdmission (AIMD)│       │ 外部服务与隔离边界             │
   │ • 共享底层模型并发硬上限       │       │ • Hosted / vLLM / Enterprise  │
   │ • HTTP 429 驱动乘性降速+冷静期 │       │ • MCP 工具 (白名单/轮次/超时)  │
   │ • 瞬断重试独立退避且必过准入层 │       │ • Remote HTTP Validators      │
   └───────────────┬───────────────┘       └───────────────────────────────┘
                   ▼
   物化产物：主数据集 Parquet + Processor 衍生视图 + {col}__trace + 被拒诊断 + builder_config.json
```

### 2.1 列即流水线构件与 Jinja2 隐式依赖图

NDD 将整个数据生成与加工过程拆解为独立命名的**列（Column）**，核心内建列类型涵盖：

| 列族分类 | 代表配置类（源码核验） | 职责与执行粒度 |
| :--- | :--- | :--- |
| **输入与统计接地层** | `SeedDatasetColumnConfig`、`SamplerColumnConfig`、`PGMGeneratorPluginConfig` | 读入种子语料（文档/Schema/代码/媒体 URL）或按显式概率分布、条件参数与列间不等式批量采样控制变量（行组级向量化） |
| **多模态与模型生成层** | `LLMTextColumnConfig`、`LLMCodeColumnConfig`、`LLMStructuredColumnConfig`、`ImageColumnConfig`、`EmbeddingColumnConfig` | 绑定逻辑 `model_alias` 完成文本、代码、Pydantic/JSON Schema 结构化输出、文生图及嵌入生成；支持 `multi_modal_context`（`ImageContext`、音频/视频）与 `tool_alias`（MCP 工具循环） |
| **确定性派生与自定义层** | `ExpressionColumnConfig`、`CustomColumnConfig` | 零模型调用开销的 Jinja2 派生表达式或向量化自定义 Python 逻辑，将解析/拼接/簿记从 LLM Prompt 中剥离 |
| **质量门禁与副作用层** | `ValidationColumnConfig`、`LLMJudgeColumnConfig`、旁路列 `{col}__trace` / `{col}__reasoning_content` | 挂载确定性校验与多维打分裁判；工具交互历史（`TraceType.ALL_MESSAGES / LAST_MESSAGE`）与思维链独立落盘，不污染主字段 |
| **后处理与导出视图层** | `DropColumnsProcessorConfig`、`SchemaTransformProcessorConfig`、插件导出器 | 批后或终态重塑视图（如 Chat messages、BEIR 检索语料），原始中间列与导出视图解耦；支持 `results.push_to_hub()` 连同 `builder_config.json` 一键复现发布 |

所有列间依赖由框架从显式配置、`multi_modal_context` 及 Prompt 中的 Jinja2 占位符（如 `{{ schema }}`、`{{ persona.age }}`）自动推导，在编译阶段即拒绝环路；单行条件跳过（conditional skip）仅阻断其下游依赖分支，不影响同行其他独立分支推进。

### 2.2 模型别名解耦、AIMD 自适应准入、多模态依赖与分片规划

- **Provider 与 Alias 分离**：`ModelProvider` 负责服务端点、网关协议（原生适配 OpenAI-compatible 与 Anthropic Messages API）与密钥引用；`ModelConfig` 则把逻辑别名（如 `generator` 配 `temperature=0.9`、`critic` 配 `temperature=0.1`）绑定到具体模型与推理策略。更换托管平台或自建 vLLM 无需改动一行业务 Prompt。
- **ModelFacade 统一推理契约与多模态自动依赖（Appendix B.4 & C.1）**：所有模型列均经由 `ModelRegistry` 懒加载的 `ModelFacade` 统一执行 Prompt 组装、输出解析、结构化失败后的**会话内纠偏（in-conversation correction）或整轮重启**、MCP 多轮工具循环与 Token 账目统计。多模态流水线中，当 `ImageColumnConfig` 按采样场景生成 `scene_image` 后，下游 `LLMTextColumnConfig` 只需声明 `multi_modal_context=[ImageContext(column_name="scene_image")]`（支持本地生成路径或 `ModalityDataType.URL` 外部链接），编译器即可自动推导跨模态依赖边，无需任何胶水编排代码。
- **共享模型上限与 AIMD 限流（Appendix C.2）**：每个出站请求经 `ModelRequestExecutor` 向 `AdaptiveRequestAdmissionController` 申请租约（lease），按 `(provider, underlying_model, request_domain)` 统计并严格实行 acquire–call–release 防止异常泄漏。当服务端返回 **HTTP 429** 时，控制器遵循 `Retry-After` 冷静期并执行**乘性降速（Multiplicative Decrease）**，连续成功窗口后再**加性恢复（Additive Increase）**，且瞬断重连重试也必须重新过准入层，彻底杜绝雪崩重试风暴。同一底层模型的 `generator` 与 `critic` 别名共享全局并发硬顶，防止互相打爆配额。
- **插件系统、Pilot 容量规划与无侵入分片（§2.7–2.8 & Appendix D）**：通过标准 Python `entry-points ("data_designer.plugins")` 可注册三类独立扩展包：**Seed Reader**（如 `data-designer-github`）、**Column Generator**（如 `SDG-PGMs`、`data-designer-retrieval-sdg`）和 **Processor**。大规模扩展前，论文在 Appendix D.1 给出了系统的 **Pilot 压测容量规划清单**，要求在提交集群作业前实测五组核心指标：
  1. **单位时间有效保留条数**与**每条保留样本的模型调用次数**（直击高淘汰率瀑布的真实算力倍数）；
  2. **请求延迟、重试次数、429 限流频次与冷却总时长**；
  3. **宿主机内存、本地/远端 I/O 与 CPU 占用**（当本地校验器或 Parquet 序列化较重时）；
  4. **自建服务单卡 GPU 利用率与显存余量**——特别指出提高张量并行（TP）虽能降低单请求延迟，但跨卡通信常使总吞吐反而不如**降低 TP、拉多副本（Replicas）**；
  5. **Checkpoint 体积增长曲线与被拒样本比例**。
  据此确定分片数后，由外部调度器（如 Slurm job array）分配互不重叠的 `shard-id` 与独立 `artifact_path/dataset_name` 并行跑批，每片自带 Parquet 断点续跑（`ResumeMode.IF_POSSIBLE / ALWAYS`），最后由外部汇总合并。

### 2.3 声明式配方最小解剖（Appendix B.1 & B.7）

同一份造数设计在 YAML 与 Python `DataDesignerConfigBuilder` 间严格等价，并将执行参数（`RunConfig`）与数据图定义剥离。例如在 MCP 工具轨迹采集中，只需在列声明中绑定受控 `ToolConfig` 与旁路开关：

```text
ToolConfig(
  tool_alias="basic-tools",
  providers=["demo-mcp"],
  allow_tools=["get_fact"],       # 严格工具白名单
  max_tool_call_turns=5,          # 轮次硬顶防死循环
  timeout_sec=30.0                # 跨服务调用超时
)
  ──► LLMTextColumnConfig(
        name="fact_response",
        model_alias="my-model-alias",
        tool_alias="basic-tools",
        with_trace=TraceType.ALL_MESSAGES  # 自动落盘至 fact_response__trace
      )
```

该设计使最终输出列 `fact_response` 保持干净，同时完整 Thought–Action–Observation 轨迹被框架自动旁路持久化到 `fact_response__trace`，供后续 SFT 导出或失败归因直接消费。

## 3. 统计接地与概率图模型（SDG-PGMs / Nemotron-Personas）

NDD 最具辨识度的造数方法论是**先用低成本统计结构锁死覆盖面，再用 LLM 填充语义血肉**，避免让大模型在开放采样中丢失联合分布与长尾子群体：

1. **14 类内建采样器与构造期联合约束（`sampler_params.py` / `sampler_constraints.py`）**：内建 `category`（支持加权）、`subcategory`（层次联动）、`uniform / gaussian / poisson / binomial / bernoulli / bernoulli_mixture / scipy`、`datetime / timedelta`、`uuid` 以及 `person / person_from_faker`。更关键的是支持**条件采样参数（`conditional_params`）**与两类构造期不等式约束——标量不等式 `ScalarInequalityConstraint` 和列间不等式 `ColumnInequalityConstraint`——直接按构造满足变量序关系与阈值约束，避免“先乱生成再丢弃”造成隐性分布扭曲。
2. **级联贝叶斯网络 `SDG-PGMs` 与人口学接地（§4.6 & `NVIDIA-NeMo/SDG-PGMs`）**：针对强相关结构化实体，NVIDIA 开源了基于 `pgmpy` 与 PyTorch GPU 后端的 `SDG-PGMs`（Apache-2.0）。开发者仅需提供聚合频数表（如美国人口普查 ACS 5-year 统计表与 Rosenman et al. 2023 的 13.6 万名字/12.6 万中间名/33.8 万姓氏分布，无需触碰真实个人行记录），即可定义多阶段级联有向边 `get_edges()`、条件概率表 `TabularCPD`（`fill_na_and_gen_cpd` 支持极小伪计数 `1e-10` 防零概率）、潜变量 `get_latents()`、阶段间确定性后处理与带自适应批次的证据拒绝采样（`evidence={"region": "West"}`），再通过 `PGMGeneratorPluginConfig` 作为一等列接入 NDD。
3. **复合 AI 两阶段人物合成（`Nemotron-Personas-USA`）**：先由普查驱动的 PGM 采样高保真联合人口学骨架（涵盖非高斯人口金字塔年龄、随生命周期演变的婚姻状态、按州分布的教育程度与 560+ 职业、约 2.9 万 ZCTA 邮编区与 1.52 万城市），叠加 OCEAN 大五人格描述符；再经两阶段结构化 LLM（v1.1 采用 `openai/gpt-oss-120b` 替代 v1.0 的 Mixtral-8x22B）分别生成中间档案与 6 个场景化人物视角（`professional / sports / arts / travel / culinary / persona`），最终产出 **100 万条记录（含 600 万条人物描述 + 16 个上下文属性，共 22 列、约 9.36 亿 Token，CC BY 4.0）**。论文指出纯 LLM 基线连单变量年龄分布与“地域×性别→学历”联合分布都无法复现；且 `SDG-PGMs` 实体无关，可直接推广至商品、金融交易或设备遥测等任意结构化业务对象。

## 4. 六大端到端合成流水线与下游实证效果

论文在 Section 4 系统汇报了 NDD 在 Nemotron 系列（3 Nano / 3 Super / 3 Ultra / 3 Nano Omni）及多家企业落地中的六大代表性造数案例（Table 1）：

| 应用场景 | 核心造数配方与多阶段流水线 | 数据体量与保留率 | 下游实测结果 |
| :--- | :--- | :--- | :--- |
| **结构化输出与模型可用性**<br>（Nemotron 3 Nano & Ultra / Perplexity） | 采样主题、Schema 复杂度、格式（JSON/YAML/XML/TOML/CSV）与排布 → 生成 Schema 与接地文档 → 多候选生成 → 确定性解析器与引用覆盖核验后入 RLVR | Nano 释放 **9,949** 条校验 JSON；Ultra 覆盖 5 格式 + 嵌套提取 + 单/多源行内引用 | Nano: **JSONSchemaBench 80.2% → 86.9%**，**StructEval-Text 64.5% → 72.1%**；Ultra: **StructEval-T 78.6% → 82.1%** |
| **Text-to-SQL 与 CrowdStrike CQL**<br>（分阶段结构合成 + 反向标注） | SQL：采样行业/方言/复杂度/脏数据模式（文本日期、货币符、嵌套 JSON）/干扰表列 → 分阶段生问题、Schema 与 SQL → 方言 Linter + **5 维 LLM Critics** 瀑布过滤。<br>CQL：对分析师真实脱敏去重 CQL 反向生成跨画像自然语言描述 | SQL 生成 **300K** 保留 **96.5K**（跨 PG/MySQL/SQLite，剔除约 **68%**）；CrowdStrike 脱敏真实 CQL 集 | BIRD: **26.77% → 41.80%**（超 GPT-OSS-120B 的 38.25%）；CrowdStrike 微调 Llama-3.3-Nemotron-Super-49B-v1.5 达 **96%** 合法率 & **2.50/5** 语义分（胜 Claude Sonnet 4.5 的 94% / 2.35） |
| **多跳搜索 Agent 轨迹**<br>（MCP 实时交互 + 轨迹留存） | 抽取 Wikidata **4–8 跳路径** → 转为自然语言并对中间实体**混淆藏踪（obfuscation）**防顺藤摸瓜 → 通过 Tavily MCP 执行真实网页搜索（白名单/轮次/超时受控）→ 保留完整 Thought–Action–Observation 轨迹转 SFT | **50K** 图谱种子 → **24K** 问题 → 约 **7K** 有效轨迹（端到端保留率约 **14%**，均值约 **12** 次工具调用） | 完整保留多轮检索试错与证据综合轨迹，并入 **Nemotron 3 Super** SFT 混合集 |
| **长文档 VLM 理解**<br>（四流互补 + 评测驱动迭代） | 同一 PDF 语料分出 4 条互补支流：① Nemotron Parse OCR 接地文本 QA；② 视觉分类过滤单页 VQA；③ 通用单页 QA；④ 分组多页/整文档 QA；经独立 VLM 裁判过滤；按评测暴露短板逐轮增量补齐文档类型与推理模式 | 约 **1,140 万** 条 VQA（含问题、答案、推理链与视觉 Token 约 **45B Token**） | **MMLongBench-Doc** 开发节点 **26.32% → 59.00%**；发布版 Nemotron 3 Nano Omni（reasoning-on）达 **57.5%** |
| **提示词鲁棒性池**<br>（可控语言学多样性） | 50 组人工锚定前缀 + 正则配对答案格式 → 沿 **6 条轴**（句型/语气/严格度/冗长度/领域/指令顺序）分列采样生成前缀、格式指令与拼装模板 → 裁判过滤正则对齐与连贯性 | 校验后的可互换指令池，按 **25% 规范 + 75% 变体** 混入 SFT/RL | 早期节点同题换问法波动高达 **15 pp**；混入后在 GPQA、MMLU-Pro、竞赛数学、LiveCodeBench 提示敏感度方差**降低约 2×** |
| **全球多语种人物画像**<br>（Nemotron-Personas 生态） | 普查 PGM + OCEAN 人格 + 两阶段结构化 LLM + 区域专家模型本地化（非粗暴机翻） | **10** 个区域集、**15** 种语言/文字版本，覆盖约 **24 亿** 人口（41 万次下载） | 赋能 Nemotron-Nano-9B-v2-Japanese（4B-token 日语工具调用，Nejumi v4 <10B 第一）、NTT DATA 法律 QA（450 扩至 138K+，**15.3% → 79.3%**）、Ai2 Olmo 3 Think（220K）等 |

### 4.1 显式边界与局限性（§6）

论文对框架能力边界给出了非常坦诚的警示：
- **真值与验证天花板**：造数管线只能优化它包含的检查项；当目标现象缺乏领域知识、种子语料或自动校验器（尤其是多模态视觉接地，OCR 误识还会向上游蔓延产生“形式完美但事实失真”的 QA）时，仍必须依赖真实数据与人工审查。
- **拒绝采样会扭曲既定分布**：哪怕生成前采样分布极其均衡，激进的质量瀑布（如 Text-to-SQL 剔除 68%、Search Agent 保留仅 14%）也会优先杀掉高难度、罕见或冷门方言样本，使最终保留集严重偏移。
- **隐私与去污染并非自动达成**：基于聚合统计表构造 PGM 可降低个体暴露风险，但**不等于形式化差分隐私**（`SDG-PGMs` 明确声明需配合如 Safe Synthesizer 等工具）；若条件化于真实企业记录，中间列与工具轨迹仍可能泄露敏感字段或与公开 Benchmark 撞题，且 Nemotron-Personas-USA 受限于公开统计表也隐含了“给定学历/年龄/性别后职业与邮编条件独立”等近似假设。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 用「声明式统计接地 + 构造期联合约束」替代 Prompt 口头求多样

- **论文/一手锚点**：NDD 将 14 类统计采样器、`conditional_params`、列间不等式（`ColumnInequalityConstraint`）及 `SDG-PGMs` 级联贝叶斯网络设为生成图的上游一等列，Text-to-SQL  recipe 更显式采样“行业×方言×脏数据模式×干扰表列×语言风格”十余条正交轴，彻底杜绝让 LLM 自行“自由发挥多样性”。
- **落地做法**：在我们设计新 Benchmark 或大规模造题任务时，先冻结一份显式的**覆盖度设计矩阵（Coverage Spec）**——用 YAML/Python 采样列提前把业务领域、难度档位、边界干扰（脏数据、缺失字段、多跳深度）、用户画像与交付格式固定下来，再把这些确定性字段注入生成 Prompt。涉及多属性强耦合场景（如医疗病例、金融账单、企业组织权限）时，引入轻量级 PGM 或条件频数表从源头保证组合合理性，而不是靠事后丢弃畸形样本。
- **适用边界与避坑**：切忌为了“填满网格”盲目做笛卡尔全排列导致大量不合常理的伪场景；当不同轴之间存在强语义互斥时，必须借助 `conditional_params`、列间不等式或层级 `subcategory` 采样收窄可行空间，并在 `preview()` 阶段抽检边缘组合的真实业务合理性。

### 5.2 将「实体混淆多跳路径 + 反向脱敏标注」纳入高含金量出题范式

- **论文/一手锚点**：NDD 在两个高难度案例中展示了两种极高效的真值构造技巧：① 搜索 Agent 管线从 Wikidata 4–8 跳路径出发，对**中间实体做语义混淆**阻断模型靠关键词直搜拿捷径，再通过受控 MCP 实时检索捕获平均 12 步的完整工具轨迹；② CrowdStrike 案例从分析师真实生产 CQL 出发，先**去重与脱敏**再做“结构化代码 → 多画像自然语言需求”的**反向标注（Reverse Labeling）**。
- **落地做法**：构建抗饱和、防捷径的 Benchmark 时，优先采用“**先有可验证真值骨架，再反推自然语言题面**”的逆向造题路径——例如先从知识图谱、真实 SQL/API 日志或结构化数据库事务流中提取/脱敏高复杂度可执行解法，再按不同角色/冗长度生成自然语言问题，并对中间锚点施加适度实体泛化或混淆，迫使模型真正完成多步检索与推理。
- **适用边界与避坑**：实体混淆极易引入“多解歧义”（多个真实实体同时满足混淆后的描述）或时效漂移（实时网页答案随时间变动）；在 Benchmark 场景下，反向生成的题面必须过一轮“唯一可解性 + 语料快照冻结”校验，避免把开放时变网页直接写死为静态单答案。

### 5.3 建立「小批 `preview()` → 瀑布筛查 → 过滤后分布审计」的造数闭环

- **论文/一手锚点**：NDD 将 `preview()` 设为硬性工作流节点，明确提出“先看小样本的采样分布、Prompt 实际拼接、重复度、验证器是否真能杀掉预期坏例，再跑 `create()`”；同时在 §3.3 与 §6 反复警告“拒绝采样虽提均值质量，却会悄悄删光高难与长尾样本”。
- **落地做法**：任何批量合成管线上线全量生成前，强制执行 20–50 条 `preview` 审查，**同步抽检通过集与被拒集（rejected records）**；全量跑完质量瀑布（如剔除率 >50%）后，必须把“过滤前采样分布”与“过滤后保留分布”按核心维度（难度、子领域、方言/模态）做对比审计。一旦发现高难层级或特定子域被验证器过度误杀，回到上游种子配额或生成阶段拆分（如增加中间规划/自修正列）进行再平衡，而非盲目拉大采样倍数硬凑数量。
- **适用边界与避坑**：若某类高难度任务保留率低于 5%–10%，继续无脑做纯拒绝采样不仅成本爆炸，还容易只筛出“恰好踩中简单模板”的伪高难样本；此时应转向更强模型别名或参考 [EnvOpt](./envopt.zh.md) 的迭代诊断修补机制优化生成器与环境本身。

### 5.4 把「配方可审计性、旁路轨迹留存与推理层解耦」做成默认工程契约

- **论文/一手锚点**：NDD 将逻辑 `model_alias` 与 `ModelProvider` 解耦，在 `results.push_to_hub()` 中强制随数据集一并归档 `builder_config.json`，并把 MCP 工具全交互历史（`{col}__trace`）、思维链与验证得分作为独立旁路列保留；在大规模生成时通过 Pilot 压测记录“单位时间有效保留条数”与“每条有效样本的模型调用次数”，再交由 Slurm 按分片独立运行。
- **落地做法**：在内部造题基础设施中强制实行“**数据与配方同版本归档**”——每批 Benchmark/训练集产出必须绑定不可变的声明式配置文件（含种子 ID/版本、采样分布参数、Prompt 模板、逻辑模型别名与温度、过滤阈值与导出视图脚本），并持久化被过滤的坏例与工具轨迹以便回溯退化原因；同时在运行时用 AIMD 限流 + 行组 Parquet Checkpoint 兜底长时作业，切忌把 endpoint URL、API 密钥和并发调度写死在造题业务脚本里。
- **适用边界与避坑**：保留完整中间列与工具轨迹会成倍推高存储体积，且可能无意留存原始种子里的敏感信息；面向外部公开或送入下游训练前，必须通过显式 `Processor` 阶段执行脱敏裁剪与去污染检查，严格区分“开发审计全量库”与“训练/评测发布视图”。

### 5.5 将「可控指令变体池」复用到抗过拟合与鲁棒性评测集构造

- **论文/一手锚点**：NDD 的提示鲁棒性案例仅凭 50 组人工锚定前缀+正则格式，沿 6 条语言学/格式轴合成可验证指令池，就揭示出早期模型同题换问法高达 **15 pp** 的剧烈震荡，并借 25%/75% 混训将敏感度方差砍半。
- **落地做法**：在构建 Benchmark 题库时，不要只为每道题固化单一官方模板；可以借鉴 NDD 的分离列配方，将“核心语义题干”与“可验证前缀/语气/输出格式壳”解耦，为每个评测集配套生成经过正则与语义双检的**多套等价指令外壳**，既能做发布前的提示鲁棒性压力测试，也能防止被测模型对固定 prompt 模板产生表面过拟合。
- **适用边界与避坑**：构造指令变体时必须严格保证**任务语义与答案判定边界零漂移**（例如不能把“严格保留两位小数”误改成“给出大致估算”）；所有变体外壳必须绑定可机械验证的输出解析正则或 Schema 契约，避免因格式指令含糊引入评测噪声。

## 原始资料与溯源

- **论文原文**：[arXiv:2609.17699 — NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation](https://arxiv.org/abs/2609.17699)（NVIDIA，2026-09，描述 v0.9.0）
- **官方文档与开源代码**：[NeMo Data Designer Docs](https://docs.nvidia.com/nemo/datadesigner/) · [NVIDIA-NeMo/DataDesigner](https://github.com/NVIDIA-NeMo/DataDesigner)（Apache-2.0） · [NVIDIA-NeMo/SDG-PGMs](https://github.com/NVIDIA-NeMo/SDG-PGMs)（Apache-2.0）
- **配套开源数据集**：[nvidia/Nemotron-Personas-USA](https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA)（v1.1，1M 记录 / 6M 人物描述，CC BY 4.0）
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2609.17699` HTML 全文（正文 §1–§9、Table 1、Figure 1–10 及 Appendix A–D），并直接核验 `NVIDIA-NeMo/DataDesigner` 仓库 README 及源码（`column_configs.py`、`column_types.py`、`sampler_params.py`、`sampler_constraints.py`、`validator_params.py`、`validators/python.py`、`validators/sql.py`、`analysis/dataset_profiler.py`、`enterprise_text_to_sql.py`）、`NVIDIA-NeMo/SDG-PGMs` README 与 `nvidia/Nemotron-Personas-USA` 数据集卡片；文中未引用未核验的外部开发笔记全文细节，全部数据与接口名均锚定上述一手资料。
