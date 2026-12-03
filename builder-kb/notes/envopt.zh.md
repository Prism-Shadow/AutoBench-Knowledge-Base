---
title: 'EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training'
short_name: EnvOpt
year: 2026
authors: Microsoft Research Asia & Fudan University (Zisu Huang, Zicong Zhang, Jingwen Xu, Rui Wang, Yifan Yang, Xiaoqing Zheng, Chong Luo et al., AgentOpt Series)
tags:
- 自动造题闭环
- 沙箱与 Runtime
- 行为探针与筛选
category: 21-data-synthesis
one_liner: 用 World→Scene→Task 真值源与行为探针闭环造境，有效任务率从 21.4% 提至 58.5%。
links:
  paper: https://arxiv.org/abs/2611.41901
  code: https://github.com/microsoft/EnvOpt
  blog: https://microsoft.github.io/EnvOpt/
  social: https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40
---

# EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training

[English](./envopt.md) | **中文**

> **核心提要**：EnvOpt（微软 AgentOpt 系列核心环境优化工作）将面向工具调用 Agent 的后训练数据合成重构为**数据中心递归自进化（Data-Centric RSI）闭环**。论文通过受控多轮在线 GRPO 实验揭示：即便是强推理与编码 Agent（Codex + GPT-6 Astra），在缺乏结构化证据链与工程契约约束时，也会因**行为分析不全**（仅覆盖 58.8% 失败机制）、**环境实现失真**（缺失机制、错误终止、验证器失准）与**跨轮反馈断链**（仅 21.4% 任务保留组内奖励方差）而在多轮演化中停滞甚至退化。EnvOpt 以「可追溯训练目标」为主轴，提出 **Traceable Behavioral Map（TBM）**、**Iterative Environment Construction（IEC）** 与 **Target-Conditioned Context Refinement（TCR）** 三大协同模块，并在开源实现中落地了 `World → Scene → Task` 单一真值源派生、8-rollout 策略行为探针、双向路由独立验收与高隔离 Docker 沙箱。仅用 10 轮共 960 条动态演化任务，EnvOpt 在 $\tau^2$-Bench、BFCL-v4 与 AppWorld 私有测试集上令 Qwen3-4B / 8B / 30B-A3B 均值分别提升 **+16.22 / +7.40 / +6.36 pp**，全面击败 3,000 任务规模的静态合成基线（AWM、EnvScaler），并将可学习任务率提升 **2.7×**（至 **58.5%**）。

## 1. 研究动机与核心问题：为什么强编码 Agent 也做不好多轮造境？

现有自动环境合成系统（如 AgentScaler、EnvScaler、ScaleEnv、Agent World Model、EnvFactory）已证明大模型可以批量写出可执行数据库工具与可验证任务，但它们主要聚焦于**一次性静态铺量**。当把数据合成置于**策略模型持续更新的多轮在线 RL 闭环**中时，问题本质发生了变化：环境不仅要“代码能跑通”，更必须在策略能力不断跃迁的过程中，持续对齐模型真实暴露的短板并维持可学习的难度窗口。

### 1.1 数据中心 RSI 闭环的形式化

EnvOpt 将工具调用 Agent 的可执行环境形式化为部分可观测交互过程：

$$e = (\mathcal{S}, \mathcal{A}, \mathcal{T}, \mathcal{O})$$

其中 $\mathcal{S}$ 为结构化环境状态空间（如数据库表记录、文件系统状态），$\mathcal{A}$ 为通过工具调用暴露的可执行动作空间，$\mathcal{T}(s' \mid s, a)$ 为状态转移函数，$\mathcal{O}(o \mid s', a)$ 为返回给模型或用户的可见观测函数。在第 $t$ 轮演化迭代中，整个系统由三个交替步骤构成：

1. **条件化环境与任务构造**：
   $$D_t = \operatorname{DataAgent}(C_t) = \{(e_j, x_j, v_j)\}_{j=1}^{n_t}$$
   数据 Agent 从**空环境库**起步，依据当前研究上下文 $C_t$（含执行历史、记忆、历史反馈、外部示例与现有环境池）构造 $n_t$ 个可执行训练实例，每个实例包含环境 $e_j$、初始条件与任务目标 $x_j$ 以及验证器 $v_j$（默认每轮 $n_t = 96$，10 轮共 960 条）。
2. **固定外部服务的在线 RL 训练与评测**：
   $$(\pi_{t+1}, F_t) = \operatorname{TrainEval}(\pi_t, D_t)$$
   在上一轮策略 $\pi_t$（权重与优化器状态连续继承）上用在线 GRPO 更新得到 $\pi_{t+1}$，并在固定的公开验证集（`public dev split`）上评测，返回包含 RL 训练动态与验证集轨迹的反馈 $F_t$。
3. **研究上下文更新**：
   $$C_{t+1} = \operatorname{UpdateContext}(C_t, D_t, F_t)$$

### 1.2 朴素强 Agent（Codex-Vanilla）的三大结构性断点

作者首先让挂载 GPT-6 Astra（high reasoning effort）的 Codex 自主跑完上述 10 轮闭环（`Codex-Vanilla`），结果其在 Qwen3-4B / 8B / 30B 上的三基准测试均值全部**低于未训练基线**（分别跌 **-1.74 / -7.03 / -1.16 pp**）。逐阶段解剖运行日志与原始轨迹后，论文定位出数据闭环断裂的三个根本环节：

| 断点环节 | 实证表现与量化数据 | 论文原始案例（Appendix B & C） |
| :--- | :--- | :--- |
| **断点一：行为理解不全**<br>（Incomplete Analysis） | 在 3 基准共 1,860 条初始轨迹（620 题 × 3 次）上，由异族模型 Gemini 3.8 Flash 盲测，Codex-Vanilla 仅覆盖 **78.1%** 任务模式与 **58.8%** 失败机制 | **文件误改遗漏（Fig. 7）**：用户仅要求查看文件，新 Checkpoint 却在用户未告知文件名时虚构内容写入；Codex-Vanilla 仅看到类别分下降，下轮却去调库存类任务采样。<br>**关键机制丢失（Fig. 10）**：把“收件箱满→需用户确认删旧信→重发”漏记为普通超时；把“纯文本输出 `1000` 未调完成工具”误归类为 `turn_limit` 无答案。 |
| **断点二：实现失真**<br>（Unfaithful Realization） | 代码无报错执行 ≠ 忠实承载训练意图；高频出现三类结构性失真：**缺失任务机制**、**错误交互逻辑**、**验证器失准** | **缺失机制（Fig. 12）**：本应训练 Agent 主动追问私有信息，脚本用户却在首轮直接泄露或用过窄表层格式限制合法回答。<br>**错误交互（Fig. 13）**：不可逆错误操作后，脚本用户未正确退出而是不断重复催促，制造环境死循环。<br>**验证器失准（Fig. 9 & 14）**：音频投递任务中，只查最终状态导致“先撒谎已投递、后补投递”的 rollout 与诚实 rollout 同拿满分；越权操作仍拿到正向奖励。 |
| **断点三：跨轮反馈断链**<br>（Disconnected Feedback） | 无法建立“设计意图 ↔ 实际入训数据 ↔ RL 组内奖励分布 ↔ Dev 变化”的版本级映射；跨轮仅 **21.4%** 生成任务保留 GRPO 组内奖励方差，$\tau^2$ 与 BFCL 后期近 **0%** | **奖励饱和视而不见（Fig. 8）**：音频投递环境的 RL rollout 已全部拿到满分（组内方差为 0、无梯度信号），Codex-Vanilla 下一轮仍沿用完全相同的难度与目录规模继续采样，继续产出全满分无效数据。 |

## 2. EnvOpt 完整系统架构与核心造境机制

针对上述三大断点，EnvOpt 以**可追溯训练目标（Traceable Training Targets）**为中枢，串联三个互补模块形成端到端数据进化流水线：

```text
  Public Dev 原始轨迹 T_t                     固定外部 Lab 服务 (4×A100)
          │                                            ▲
          ▼                                            │ 提交 D_t (96 tasks/轮)
┌─────────────────────────────────┐                    │ 返回 (π_{t+1}, F_t)
│ 1. TBM (Traceable Behavioral Map)│                    │
│  原始轨迹 ─► ExtractReview ─► M_t│     ┌──────────────┴──────────────┐
│  ─► Bounded FactorMerge ─► Draft │     │ 2. IEC (迭代环境构造内环)     │
│  ─► 10%抽检 Repair + ⊕Supplement │     │  Planner (GPT-6 Astra)       │
│  ─► 4字段紧凑视图 + 只读溯源ID   │     │   ├─ 6字段契约 + 2~6正负样例   │
└────────────────┬────────────────┘     │   ▼                          │
                 │                      │  持久 Env Builder (GPT-5.5)   │
                 ▼                      │   ├─ World→Scene→Task 单一真值 │
┌─────────────────────────────────┐     │   ├─ validation_cases 白盒检验 │
│ 3. TCR (Target-Conditioned      │────►│   ├─ validate_interaction 公开 │
│         Context Refinement)     │     │   ▼                          │
│  显式目标 ↔ 版本化RL动态 ↔ Dev   │     │  当前策略 8-rollout 行为探针   │
│  区分 planned/accepted/trained  │◄────│   ▼                          │
│  预期vs实测对照 ─► 压缩~800词    │     │  独立 Reviewer (最多3轮)       │
│  experience.md & capability_map │     │   ├─ route=env_builder (改码) │
└─────────────────────────────────┘     │   ├─ route=planner (改规格)   │
                                        │   └─ route=accept ─► 冻结入池 │
                                        └──────────────────────────────┘
```

### 2.1 Traceable Behavioral Map（TBM）：分离原始证据层与有界阅读视图

面对每轮数百至上千条冗长多轮交互轨迹，直接丢给主 Agent 浏览必然出现上下文过载与遗漏。TBM 采用“**持久化原始证据层 + 紧凑结构化视图 + 抽检增量补漏**”的三步流水线（由成本更低的 GPT-5.5 执行）：

1. **逐轨迹机制抽取（`ExtractReview`）**：对每条原始任务轨迹 $T_{t,i}$（含指令、工具 Schema、交互记录）抽取锚定源轨迹 ID 的机制记录集合：
   $$\mathcal{M}_t = \bigcup_i \operatorname{ExtractReview}(T_{t,i})$$
   每条记录将环境机制、任务约束、失败或恢复模式与其适用前提和源案例绑定。
2. **有界层次归并（`FactorMerge`）**：提取共享前提、同时强制保留不同角色（actors）、作用域（scopes）、前置依赖与恢复分支的区分：
   $$R_t^{\mathrm{draft}} = \operatorname{FactorMerge}(\mathcal{M}_t)$$
   工程参数严格受控：单次归并扇入 $\text{fan-in} \le 10$ 份报告、序列化字符预算 $\le 120{,}000$ 字符、中间摘要严格控制在 $2{,}500$ 词以内。
3. **10% 抽检修复与无损增量增补（`Repair` + `Supplement`）**：随机抽取 $10\%$ 机制记录形成核查子集 $\mathcal{M}_t^{\mathrm{check}} \subseteq \mathcal{M}_t$（按每批 $24$ 条处理，避免全量重读原始轨迹），先修正草稿中的冲突条目，再以只增不覆写的 $\oplus$ 操作补全遗漏细节：
   $$\bar{R}_t = \operatorname{Repair}(R_t^{\mathrm{draft}}, \mathcal{M}_t^{\mathrm{check}}), \qquad R_t = \bar{R}_t \oplus \operatorname{Supplement}(\mathcal{M}_t^{\mathrm{check}}, \bar{R}_t)$$
   最终每个基准输出一份固定 4 字段（`domain`、`environment`、`task behavior`、`failure behavior`）的紧凑报告，并通过只读查询工具 `inspect_context.py`（支持 `sources`、`case`、`history`、`rl-groups`、`rl-episode` 分页调取）让 Planner 按需回查原始轨迹。

### 2.2 Iterative Environment Construction（IEC）：从规划规格到可学习环境

IEC 将“一次性写代码造题”升级为多角色、契约驱动的受控构造内环（在开源实现中对应 `persistent_world_v1`、`world_review_session_v1` 与 `target_distribution_v1` 协议）：

1. **Planner 制定结构化规格与配额分配**：
   - 每轮初始规划严格分配 **96 条新任务**，覆盖 **12–16 个聚焦任务家族**（单家族配额 1–10 题，同轮最多允许 20 个不同候选启动、最多 16 个环境贡献已接收任务），支持 `create / revise / retain / pause` 四种池操作（`pause` 仅停采不删历史与代码，且补采 refill 阶段不可抛弃已验收任务）。
   - 每个非暂停环境必须提交完整的 **6 字段规格契约（`specification`）**：`objective`（核心决策与范围）、`state`（实体与初始约束）、`tools`（公开 Schema 与副作用）、`interaction`（角色分工、信息披露、授权与终止契约）、`verification`（验证合同）、`variations`（可调参数与负载旋钮），外加 **2–6 个新鲜正/负/恢复行为样例**（描述可观测行为而非硬编码隐藏答案），同时挂载 1–3 条 Public Dev 证据引用（`target.evidence`），严禁直接粘贴基准原文或泄露测试集。
2. **持久化 Env Builder 的 `World → Scene → Task` 单一真值源实现**（`evolution/GUIDE.md`、`world_agent_guide.md`）：
   - **三层抽象职责解耦**：
     - `World` 封装可重置结构化状态（数据库/表）、工具集合、角色归属（agent vs user）与公共业务规则；除非发现缺失机制或确凿缺陷，基础 World 保持稳定。
     - `Scene` 作为最终适配器，封装状态初始化（`setup(state, ctx)`）、工具包装/隐藏、角色边界、用户交互策略与检查函数；所有调用统一经由最终 `scene.execute` 派发。
     - `Task` 由同一 Scene 程序参数化批量派生（`make_task(state, ctx, client)`）。
   - **严守 Single Source of Truth 派生序**：必须**先运行 `setup` 构建具体初始环境**（框架自动计算包含 Scene 自建表的 `state_fingerprint`，并在后续重置时强校验确定性与交错隔离，`make_task` 严禁修改环境状态），**再由 `make_task` 从真实实体与当前可用能力中选取可行目标，一次性定义在 `data` 字典中，由此同步派生公开请求（`request`）、合法用户意图（`user_facts`/`user_rules`）与验证标准（`check`）**——彻底杜绝“请求文案、用户脚本、验证代码三套口径互不同步”的经典造题 Bug。
   - **严格信息隔离与角色边界**：环境掌握客观事实与状态副作用，用户模拟器仅获授显式挑选的 `user_facts`（禁止默认倾倒全量 state 或隐藏目标），用户私有工具调用（`Do`）的真实回执在用户公开汇报前对 Agent 不可见；同时禁止在公开候选列表里靠唯一行、排序或 ID 暗示隐藏答案。
3. **本地白盒契约 + 公开可达性预检（`generation/contracts.py`）**：
   - Builder 必须先在本地通过 `validation_cases(task)`（至少含 1 个完整成功例 `expected == 1`、1 个有意义的违规/未完成负例 `expected < 1` 及等价合法路径；严禁拿非法 JSON 充数，严禁调用 `check` 反推 `expected`）以及 `validate_interaction(probe)`（仅允许通过 `probe.observe/call/say/end/expect/fresh` 公开接口验证信息可达性与合法退出路径，严禁触碰私有状态）。
   - 论文与仓库特意点明：**白盒正例通过只能说明代码与奖惩逻辑自洽，绝不能证明真实策略 Agent 能从公开信息发现解法**。
4. **当前策略 8-Rollout 行为探针（`control/behavior_probe.py`）**：
   - 在环境获准入训前，控制器在无网 CPU 容器中启动当前最新策略 Checkpoint（vLLM prefix caching），针对每个候选环境的指定代表性任务（representative task）执行 **8 条真实在线探针轨迹**（`behavior_probe_v1`），送入 Reviewer 前通过 `visible_evidence` 自动剥离 `reasoning` / `reasoning_content` 防止思维链干扰。
   - `learning_signal_feedback` 施加两条硬闸门：
     - **全截断禁入**：若 8 条轨迹全部触发时间/轮次/输出截断（`CUTOFFS`），直接禁止本配置贡献训练任务，必须由 Planner 调整保真负载参数或修复交互契约，严禁侥幸保留或盲目重采样；
     - **零方差拦截**：若 8 条奖励完全相同（`len(set(rewards)) < 2`，包括全 1、全 0 或恒定中间分），环境本身虽可合法保留，但本批次不抽取训练样本，交由 Planner 调节难度旋钮而非削弱验证器、加语言分或反复重跑撞运气。
   - **严防污染与伪多样性**：白盒 Fixture、探针轨迹与历史语料**永不复用**为 RL 训练 rollout；生产批生成后还会校验 `task_diversity`（仅改随机名或 nonce 而不改变状态/目标结构的样本不计入有效多样性）。
5. **独立 Reviewer 与双向纠偏路由（最多 3 轮）**：
   - 独立审查 Agent 同步审视 Planner 规格、环境代码、本地检查与 8 条真实探针轨迹，完成 `target_alignment`、`behavior_correctness`（强制解耦结局类型 `normal / policy_stall / environment_loop` 与得分对错）与 `training_readiness` 三维验收。
   - 发现阻断问题后强制执行**双向路由**：
     - `route = env_builder`：规格合理但实现/交互/终止/验证器有误 → 返回**同一个持久化 Builder 会话**打包修复并整包重审；
     - `route = planner`：规格本身矛盾、核心机制缺失、负载超限或无训练信号 → 退回 Planner 修订契约、调整参数或替换任务族。
   - **Builder 与 Planner 均无权豁免未通过的独立验收**；验收通过的候选即刻冻结入池，缺口由同轮 refill 补齐。

### 2.3 Target-Conditioned Context Refinement（TCR）：版本感知证据对齐与有界经验沉淀

为了打通跨轮反馈断链，TCR 把研究上下文围绕显式能力目标组织起来：

$$\underbrace{\text{Training target}}_{\text{预期提升的能力}} \longleftrightarrow \underbrace{\text{Actual training}}_{\text{RL 组内奖励动态}} \longleftrightarrow \underbrace{\text{Target evaluation}}_{\text{关联验证集表现}}$$

- **三态账本清晰隔离**：通过环境版本号与生成任务 ID，严格区分**计划生成（planned）**、**验收通过（accepted）**与**实际入训（actually trained）**的任务账目（`coverage_execution.json`），避免将未落地或已修订版本的数据混为一谈。
- **预期 vs. 实测强制对照**：每轮规划前必须写明 `expected_effect`（具体到目标行为与关联 Dev 题），下轮开局通过 `review_previous` 逐项复核：对照 RL 组内奖励分布（`all-one / all-zero / constant-partial / mixed`，甚至通过 `rl-strata` 按采样分支细查）与关联 Dev 案例表现，判断究竟是“改动未落地”、“训练分布没打到目标”、“迁移未发生”还是“出现回归”。
- **有界条件经验重写（`experience.md`）**：维护稳定的 `capability_updates` 能力映射表，并每轮重写、合并、淘汰过时条目，将 `experience.md` 压缩维持在约 **800 词**（硬上限约 1,500 词 / 12,000 字符）的条件化经验，严禁堆积冗长指标表或日记式流水账。

### 2.4 基础设施与安全沙箱隔离（`control/sandbox.py`）

EnvOpt 开源实现对自主造境 Agent 施加了生产级容器隔离：
- 所有编码 Agent 运行于严格受限 Docker 容器中（`--rm --init --read-only --cap-drop=ALL --security-opt=no-new-privileges --pids-limit=512`），仅挂载 `env/`、`config/`、`notes/` 为可写，屏蔽 `.service` 目录（`ro,mode=000`），并剥离 `ENVOPT_LAB_TOKEN`，禁止编码阶段擅自调用 GPU 训练或评测服务。
- 所有模型 API 请求经由宿主机本地转发代理 `127.0.0.1:8812` 中转，API Key 永不挂载进容器；行为探针更在**完全断网的 CPU 容器**中执行生成代码，仅通过受限 stdio 通道中继公开模型请求（`relay_model_request`），杜绝生成代码外联、窥探 Benchmark 源码或污染宿主机环境。

## 3. 实验设置与全面结果分析

### 3.1 基准划分、训练与基线配置

实验覆盖三大主流多轮工具调用基准，公开验证集（`public dev`）用于驱动演化，隐藏私有测试集（`private test`）全程密封、仅用于最终 Checkpoint 评测（每配置报告 3 次评测均值）：

| 基准 | Public Val | Private Test | 任务组成与评测指标 |
| :--- | :---: | :---: | :--- |
| **$\tau^2$-Bench** | 139 | 139 | 1:1 划分，每份含 25 airline + 57 retail + 57 telecom；任务完成率（%） |
| **BFCL-v4 (Multi-Turn)** | 400 | 400 | 1:1 划分，每份含 Base / Long Context / Missing Function / Missing Parameter 各 100 题；完成率（%） |
| **AppWorld** | 81 | 168 | Public 为 train 去除 3 个演示场景后的 27 场景×3 题；Private 为 test-normal（56 场景×3 题）；TGC（%） |

- **目标策略模型**：Qwen3-4B-Instruct-2507、Qwen3-8B（仅 8B 开启 reasoning）、Qwen3-30B-A3B-Instruct。
- **在线 GRPO 配置**：10 轮×96 任务（共 960 题），权重与优化器状态跨轮连续继承；`rollout_batch_size=8`、`n_samples_per_prompt=8`、`lr=3e-6`、`kl_loss_coef=0.005`（固定参考模型），4×NVIDIA A100 GPU。
- **Agent 角色配置**：主 Planner 为 Codex + GPT-6 Astra（high reasoning）；TBM 分析/归并、Env Builder 与独立 Reviewer 为 GPT-5.5（high reasoning）。
- **对比基线**：`Codex-Vanilla`（同底座、同接口与 96 题/轮预算，无 EnvOpt 闭环约束）；`Fixed-Env`（GPT-6 Astra 依据初始 Dev 轨迹一次性造 20 个环境×50 题=1,000 题，1 epoch / 125 updates / 8,000 rollouts）；`AWM (3K)` 与 `EnvScaler (3K)`（从各自公开环境库采样 3,000 题静态训练，约 3 倍预算）。

### 3.2 主实验结果（Private Test Split，Table 1）

| 目标模型 | 方法 | 训练任务预算 | $\tau^2$-Bench | BFCL-v4 | AppWorld | 三基准均值 ($\Delta$ vs None) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Qwen3-4B-Instruct-2507** | None（未训练） | — | 31.89 | 25.42 | 8.93 | 22.08 |
| | Codex-Vanilla | 960（10 轮动态） | 21.58 (-10.31) | 25.75 (+0.33) | 13.69 (+4.76) | 20.34 (-1.74) |
| | Fixed-Env | 1,000（静态） | 27.58 (-4.32) | 33.17 (+7.75) | 5.56 (-3.37) | 22.10 (+0.02) |
| | AWM (3K) | 3,000（静态） | 28.54 (-3.35) | 21.67 (-3.75) | 7.54 (-1.39) | 19.25 (-2.83) |
| | EnvScaler (3K) | 3,000（静态） | 36.69 (+4.80) | 23.92 (-1.50) | 4.76 (-4.17) | 21.79 (-0.29) |
| | **EnvOpt** | **960（10 轮动态）** | **50.60 (+18.71)** | **42.08 (+16.67)** | **22.22 (+13.29)** | **38.30 (+16.22)** |
| **Qwen3-8B (Reasoning)** | None（未训练） | — | 28.54 | 39.50 | 17.86 | 28.63 |
| | Codex-Vanilla | 960（10 轮动态） | 14.39 (-14.15) | 43.67 (+4.17) | 6.75 (-11.11) | 21.60 (-7.03) |
| | Fixed-Env | 1,000（静态） | 31.41 (+2.87) | 42.58 (+3.08) | 22.62 (+4.76) | 32.20 (+3.57) |
| | AWM (3K) | 3,000（静态） | 28.78 (+0.24) | 45.00 (+5.50) | 10.12 (-7.74) | 27.97 (-0.67) |
| | EnvScaler (3K) | 3,000（静态） | 26.38 (-2.16) | 40.42 (+0.92) | 17.66 (-0.20) | 28.15 (-0.48) |
| | **EnvOpt** | **960（10 轮动态）** | **37.41 (+8.87)** | **46.67 (+7.17)** | **24.01 (+6.15)** | **36.03 (+7.40)** |
| **Qwen3-30B-A3B-Instruct** | None（未训练） | — | 32.85 | 38.08 | 25.60 | 32.18 |
| | Codex-Vanilla | 960（10 轮动态） | 26.86 (-6.00) | 40.00 (+1.92) | 26.19 (+0.60) | 31.02 (-1.16) |
| | Fixed-Env | 1,000（静态） | 30.46 (-2.39) | 39.08 (+1.00) | **34.52 (+8.92)** | 34.69 (+2.51) |
| | AWM (3K) | 3,000（静态） | 19.66 (-13.19) | 33.92 (-4.16) | 12.70 (-12.90) | 22.09 (-10.08) |
| | EnvScaler (3K) | 3,000（静态） | 34.05 (+1.20) | 36.33 (-1.75) | 27.78 (+2.18) | 32.72 (+0.54) |
| | **EnvOpt** | **960（10 轮动态）** | **40.53 (+7.67)** | **43.75 (+5.67)** | 31.35 (+5.75) | **38.54 (+6.36)** |

核心实证结论非常鲜明：
1. **动态适配全面击败 3 倍静态铺量**：AWM (3K) 与 EnvScaler (3K) 虽然任务数是 EnvOpt 的 3 倍以上，但在所有模型规模上均值几乎零增益甚至显著退化（30B 上 AWM 跌 -10.08 pp），而 Fixed-Env 虽在 8B/30B 有所收益，整体仍显著落后于 EnvOpt（4B 差 **16.20 pp**、8B 差 **3.83 pp**、30B 差 **3.85 pp**）。
2. **全尺寸全基准稳定正向提升**：EnvOpt 是唯一在 3 种尺寸 × 3 个基准共 9 个设定中实现 **9/9 全正向提升**的方法，且在 4B 上直接把原本仅 22.08% 的小模型拉升至 38.30%，几乎追平 30B 训练后的水平（38.54%）；跨轮 Dev 曲线（Fig. 3）保持清晰上升趋势，而 Codex-Vanilla 反复出现中后期崩塌（如 8B $\tau^2$ 跌至 14.39%、AppWorld 跌至 6.75%）。

### 3.3 关键过程诊断、消融与跨基准联合迁移

- **行为覆盖率与信息密度（Fig. 4a）**：尽管 TBM 只用了较弱的 GPT-5.5，其任务模式覆盖率与失败机制覆盖率分别超出 GPT-6 Astra 驱动的 Codex-Vanilla **+18.4 pp** 与 **+23.2 pp**（BFCL-v4 上高达 **+26.6 pp / +31.9 pp**），且报告长度反而缩短 **12%–29%**——证明“逐条抽取 + 有界归并 + 10% 增量补漏”的工程结构比单靠更强模型通读全量轨迹有效得多。
- **可学习任务率跃升（Learnable Task Rate，Fig. 4b）**：保留 GRPO 组内奖励方差的任务占比从 Codex-Vanilla 的 **21.4%** 暴涨至 EnvOpt 的 **58.5%**（**+37.1 pp，2.7×**），彻底消除后期全满分/全零分导致的策略梯度枯竭。
- **三模块单组件消融（Qwen3-4B，Fig. 5）**：`TBM-only`、`TCR-only`、`IEC-only` 各自独立启用均明显击败 Codex-Vanilla（$\tau^2$-Bench 上 TCR 最强，BFCL-v4 与 AppWorld 上 TBM 最强），但完整 EnvOpt 在全部三个基准上仍超出各自最强单组件 **+1.98 ~ +6.00 pp**，证实“看清短板（TBM）+ 忠实造境（IEC）+ 闭环反馈（TCR）”缺一不可。
- **跨基准联合优化与零反馈 OOD 泛化（Section 5.5，Fig. 6）**：当用**单一共享环境池**同时针对 $\tau^2$、BFCL-v4 与 AppWorld 联合优化时，EnvOpt 在 4B 与 8B 上均实现三基准全正增益（4B 单项 +4.80 ~ +11.31 pp，均值 **+7.56 pp**；8B 单项 +4.36 ~ +8.67 pp，均值 **+6.58 pp**；Codex-Vanilla 在 4B 上有两项低于未训练基线，8B 均值仅 +3.17 pp），并且在**完全不提供任何反馈**的 OOD 基准上同步涨分：**ACEBench**（4B +0.56 pp / 8B +4.17 pp）与 **API-Bank**（4B +5.87 pp / 8B +1.13 pp），证明学到的是可迁移的通用工具交互能力而非对 Dev 集的过拟合。

## 4. 典型修复案例与局限边界

### 4.1 三类环境失真的真实修复路径（Appendix C.3）

1. **修复缺失任务机制（Fig. 12）**：初版环境丢失了需要 Agent 向用户澄清关键信息的环节；首轮修订补回信息澄清需求，但引入了过窄的表层回复格式限制；次轮修订在保留信息澄清核心前提下移除表层格式枷锁，既保住训练目标又接受合法等价交互。
2. **修复错误交互终止（Fig. 13）**：初版在 Agent 执行不可逆错误后，脚本用户因无法退出而反复催促形成死循环；IEC 审查精准隔离了失败退出分支并完成修复，且完全不改动原始发布任务需求与验证标准。
3. **修复验证器假阳性（Fig. 14）**：初版验证器仅查终态导致越权/超范围操作仍拿满分；修订后同步校验终态与动作作用域（action scope），拦截越权捷径同时完整放行合法解。

### 4.2 方法边界与未解挑战

- **领域边界**：目前完整闭环仅在具备确定性可执行状态与程序化核验的工具调用环境中验证，尚未覆盖长文撰写、视觉排版、开放科研等非确定性交付物（微软在同系列姊妹篇 [EvalOpt](https://arxiv.org/abs/2612.02431) 中面向开放域人类偏好做了互补探索）。
- **外部反馈前提**：外环依赖 `public dev split` 提供持续的轨迹诊断与量化回传；若目标场景没有可量化的客观验证集，TCR 的“预期 vs 实测”闭环需要引入人工或校准后的代理评判信号。
- **强模型复杂场景与吞吐瓶颈**：在 30B 模型 × AppWorld 这一最复杂组合上，EnvOpt（31.35%）略低于一次性静态构筑的 Fixed-Env（34.52%），反映出强策略面对复杂多应用生态时，10 轮×96 题的演化地平线与高难度环境构造吞吐仍有提升空间。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 强制实施 `World → Scene → Task` 单一真值源派生，消灭三方口径漂移

- **锚定机制**：EnvOpt 开源规范（`evolution/GUIDE.md`）强制“先 `setup` 实例化环境并锁定 `state_fingerprint`，再 `make_task` 从真实实体选定目标写入 `data`，由此同步派生请求、用户已知事实与检查逻辑”。
- **落地做法**：在我们构建多轮交互、工具调用或工作区 Benchmark 时，绝不能让出题 Agent 分别自由撰写 `prompt`、`user_simulator_prompt` 与 `verifier.py`；必须把任务核心事实（实体 ID、目标值、权限前提、禁止修改范围）收敛到单一 JSON/dataclass 真值源，并在 CI 中强校验“同一 seed 重置两次的初始状态指纹一致”以及“信息隔离检查（用户模拟器仅拿到白名单 `user_facts`，不能默认拿到隐藏解）”。
- **边界与避坑**：对于非程序化生成的真实人类任务迁移（如 [EvoCowork](./evocowork.zh.md) 改造历史 Office 文件），虽无程序化 `World`，仍应将冻结输入哈希 + 结构化交付契约作为单一真值源，让指令文本与断言脚本共享同一份字段清单，切忌手工各自维护。

### 5.2 用「多策略行为探针 + 难度可学习区门禁」取代纯静态主观难度分级

- **锚定机制**：EnvOpt 在任务入训前对代表性实例跑 8 条当前策略探针（`behavior_probe_v1`），硬性拦截“全截断（all-cutoff）”与“奖励零方差（全对/全错/恒定中间分）”，将有效可学习任务率从 21.4% 提到 58.5%；同时反复强调“白盒正例通过 ≠ Agent 可从公开信息解出”。
- **落地做法**：构建抗饱和 Benchmark 时，入库门禁应拆成两道：① **白盒与公开接口可达性检查**（验证代码逻辑与信息路径非猜测可达）；② **多梯队基线探针**（覆盖弱/中/强模型各跑多次）。若强模型全满分则说明题目已饱和，需增加真实业务负载或组合约束（而非改名/加无关干扰的伪多样性）；若所有模型均触发步数/时间截断，则优先排查交互死循环、隐性规则未公开或任务过载，严禁通过放宽评测标准来“凑分布”。
- **边界与避坑**：单次小样本探针（如 8 条）方差大，且 EnvOpt 服务的是 RL 训练（追求单题组内有方差），而 Benchmark 评测允许存在“强模型能稳过、弱模型全错”的区分度题目——因此 Builder 侧应按**跨模型梯队的区分度**（而非单一模型组内方差）来设入库阈值。

### 5.3 建立「Planner ↔ Builder ↔ 独立 Reviewer」的双向纠偏路由与权限隔离

- **锚定机制**：EnvOpt 的 IEC 内环把“改代码修实现（`route=env_builder`）”与“改规格调难度（`route=planner`）”严格拆开，由持久化 Builder 接收打包后的全量缺陷并一次性修复，且**无论 Builder 还是 Planner 都无权绕过独立 Reviewer 的否决**。
- **落地做法**：在自动化造题流水线（如 [EnvAudit](./envaudit.zh.md) 类型的质检闭环）中，不要让写题 Agent 既当作者又当验收官，也不要把“题目规格矛盾”硬丢给修码 Agent 让它偷偷改题面或放松测试来过检。发现问题时必须显式归类根因：实现偏离规格 → 锁死规格只修代码/数据；规格本身无解、歧义或机制缺失 → 退回题目设计层显式修订后全包重审。
- **边界与避坑**：必须限制最大返工轮数（如 EnvOpt 的 3 轮上限），并对 Reviewer 引入防过度审查约束（明确禁止强加未声明风格偏好或无关边界条件），否则造题流水线容易在低价值细节上死循环空耗 Token。

### 5.4 用 TBM/TCR 范式治理造题经验库与上下文膨胀

- **锚定机制**：TBM 通过“逐条抽取 + 有界层次归并（fan-in $\le 10$）+ 10% 抽检增量增补（$\oplus$）”用更弱模型（GPT-5.5）击败强模型（GPT-6 Astra）盲扫全量轨迹（覆盖率高 18–23 pp 且短 12%–29%）；TCR 通过版本账本（planned / accepted / actually trained）与 ~800 词有界重写防止经验文档腐化。
- **落地做法**：当我们做多轮迭代式数据集构建或从海量真实生产轨迹挖矿造题时，切忌把几百条长轨迹直接塞进上下文让大模型“总结规律”，也不要用追加式日记（append-only log）维护造题经验。应建立**只读原始轨迹索引库 + 结构化机制摘要 + 抽检回查防漏机制**，并按迭代版本号追踪每批新造题目对目标短板维度的真实覆盖率与难度变化，每轮淘汰过时规则。
- **边界与避坑**：TBM 的 10% 随机抽检适用于**高频重复出现**的模式归类；若我们的目标是挖掘极罕见的长尾 Corner Case（出现率 <1%），随机 10% 抽样可能漏检，需改用**按失败类型/异常状态分层抽样**补强。

### 5.5 将「动态短板驱动迭代」与「沙箱零密钥隔离」固化为造题基建默认项

- **锚定机制**：EnvOpt 仅用 960 条随能力演进的任务大幅胜过 3,000 条静态合成任务，并能在单一共享池联合优化三基准且零反馈迁移至 ACEBench/API-Bank；工程上通过 `--read-only`、`--cap-drop=ALL`、断网探针与宿主机代理 `127.0.0.1:8812` 实现零凭据暴露。
- **落地做法**：新造 Benchmark 或训练环境库时，优先跑通小规模（如 50–100 题）端到端评测与诊断闭环，依据真实失败模式分布（而非凭空头脑风暴）做多轮增补；同时将 LLM 生成的所有环境与任务代码默认视为**不可信代码**，在无网、只读根文件系统、零凭据挂载的容器中构建和执行探针，严防生成脚本意外外联或读取隐藏基准目录导致数据污染。
- **边界与避坑**：当面向极复杂多应用长程场景（如 30B 模型在 AppWorld 上 EnvOpt 略逊于 Fixed-Env）时，小步快跑容易受限于单轮构造复杂度上限——此时可先沉淀高质量基础 `World` 资产池（复用稳定复杂生态），再在 `Scene/Task` 层执行闭环演化，兼顾生态深度与动态适配。

## 原始资料与溯源

- **论文原文**：[arXiv:2611.41901 — EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training](https://arxiv.org/abs/2611.41901)（2026-11 / 2026-12）
- **开源仓库**：[microsoft/EnvOpt](https://github.com/microsoft/EnvOpt)（MIT License） · [项目主页](https://microsoft.github.io/EnvOpt/)
- **所属系列**：Microsoft Research **AgentOpt** 系列（含 [SkillLens](https://arxiv.org/abs/2605.23899)、[SkillOpt](https://arxiv.org/abs/2605.23904)、[Resource2Skill](https://arxiv.org/abs/2606.29538)、**EnvOpt**、[EvalOpt](https://arxiv.org/abs/2612.02431)、[Freehand](https://arxiv.org/abs/2612.02442)）
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2611.41901` HTML 全文（含正文 §1–§6、Table 1–2、Fig. 1–16 说明与 Appendix A–D），并核验 `microsoft/EnvOpt` 仓库源码与规范文档（`README.md`、`evolution/GUIDE.md`、`evolution/planner_guide.md`、`evolution/world_agent_guide.md`、`evolution/world_reviewer_guide.md`、`evolution/solvability_guide.md`、`evolution/finding_verification_guide.md`、`generation/contracts.py`、`generation/scoring.py`、`generation/final_verifier.py`、`control/behavior_probe.py`、`control/sandbox.py`）；注：原有 `links.social` 社区分享帖未直接访问正文，全部事实与数字均严格锚定论文与官方代码仓库。
