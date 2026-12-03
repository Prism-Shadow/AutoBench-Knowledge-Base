---
title: Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论
short_name: Recipe + Runtime 环境合成
year: 2026
authors: 小红书技术社区讨论（原帖受登录墙与短链访问限制，作者暂不可核验）
tags:
- 沙箱与 Runtime
- 自动造题闭环
- 任务设计
category: 21-data-synthesis
one_liner: 对照 Harbor、EnvOpt 等拆解 Recipe+Runtime 解耦范式（原帖受限）。
links:
  social: https://xhslink.cn/o/1NiK7fJbNnM
---

# Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论

[English](./recipe-runtime-env-synthesis.md) | **中文**

> **核心提要**：**[受限访问｜保留证据边界]** 本条目源于团队在 `Material-Collection/21-data-synthesis.md` 收录的一篇小红书技术社区讨论——**《Agent 环境合成收敛为 Recipe + Runtime》**。经实测探测，原始短链 `https://xhslink.cn/o/1NiK7fJbNnM` 在 `HEAD` 请求下返回 **`HTTP/2 404`**，在 `GET` 请求下重定向至小红书登录墙（`rednote.com/login`，目标笔记 ID `6b05be91000000001c033198`），且公开搜索引擎未收录其正文或作者信息。本文严守证据诚实红线：**不向原帖归因任何未见观点、案例或实验数字**；而是围绕该收录命题本身所精准捕捉的 2025–2026 年行业架构收敛方向，系统对照库内已核验的一手开源工作——[`EnvOpt`](./envopt.zh.md)、[`CoworkEnv`](./coworkenv.zh.md)、[`AutoAutoResearch`](./autoautoresearch.zh.md)、[`SWE-Gym`](./swe-gym.zh.md) 以及 **Harbor**（[`laude-institute/harbor`](https://github.com/laude-institute/harbor)），完整拆解“Recipe 层 × Runtime 层”解耦的抽象契约、工程利弊与面向数据集/基准建造者（Builder）的落地设计规范。

## 1. 证据边界与核心工程命题

### 1.1 原始收录信息与实测访问状态

| 核验维度 | 实测结果（2026-12-03 复核） | 证据使用边界 |
| :--- | :--- | :--- |
| **收录标题与出处** | [`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)（序号 3），标题“Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论”，备注“群内前期分享汇总” | **已核实**（作为核心行业命题锚点） |
| **原短链探测** | `HEAD https://xhslink.cn/o/1NiK7fJbNnM` 返回 `HTTP/2 404`；`GET` 重定向至 `https://www.rednote.com/login`（参数含 `discovery/item/6b05be91000000001c033198`） | **正文与作者不可公开获取**，公开搜索亦无原文存档 |
| **行业架构对照材料** | [`EnvOpt`](./envopt.zh.md)（`arXiv:2611.41901`）、[`CoworkEnv`](./coworkenv.zh.md)（`arXiv:2610.24960`）、[`AutoAutoResearch`](./autoautoresearch.zh.md)（`rekursiv.ai`）、[`SWE-Gym`](./swe-gym.zh.md)（ICML 2025）、[`Harbor`](https://harborframework.com/docs/tasks)（Terminal-Bench 官方框架） | **全部直接核验自一手论文与开源文档**；下文所有机制、架构图与实证数字均严格归属于上述公开工作，**绝不冒充原小红书帖子内容** |

### 1.2 为什么 Agent 环境合成会必然走向 “Recipe + Runtime” 解耦？

随着大语言模型后训练与评测从静态单轮问答进入长程交互、多工具编排与 Agentic RL 阶段，早期两类极端建环方式都撞上了工程墙：

1. **纯手工预构建重镜像的天花板（以 [`SWE-Gym`](./swe-gym.zh.md) 为典型坐标）**：
   - `SWE-Gym` 投入约 **200 人工小时**与 **10,000 CPU 核时**，手工逐版本配通复杂历史依赖，构建出 **2,438 个预构建 Docker 镜像（总计 6 TB）**，但最终仅覆盖 **11 个开源 Python 仓库**（且 `pandas` 单仓占近 1/3）。论文作者在局限中直接指出，“自动化环境合成”是突破人力与存储瓶颈的首要下一步。
   - 此外，`SWE-Gym` 官方 README 还专门警示存在类似 `SWE-bench #465` 的 Git 历史捷径 Reward Hacking 漏洞——若每个任务包都靠各自散落的镜像自行修补隔离逻辑，维护成本将随任务量呈线性爆炸。
2. **让 LLM 端到端自由重写整套沙箱与评测循环的失控（以 [`EnvOpt`](./envopt.zh.md) 与 [`AutoAutoResearch`](./autoautoresearch.zh.md) 的失败诊断为证）**：
   - 当外层 Builder Agent 同时改写业务场景、底层容器脚本、网络代理、状态重置逻辑与打分循环时，极易产生**不可复现、难以 diff、跨轮指标不可比**的“一次性代码泥潭”。
   - `EnvOpt` 实证表明，即便使用强编码代理（Codex + GPT-6 Astra），在缺乏结构化规格约束与固定执行验证底座时，也会高频出现“用户回调提前泄题”“状态未干净重置”“0 次工具调用直接拿 0.2 分”等实现失真，最终跨 10 轮仅有 **21.4%** 的生成任务保留有效 GRPO 组内奖励方差。

因此，开源与工业界的前沿 Agent 环境合成系统不约而同地收敛到了同一套分层哲学：**把高频变异、轻量化、声明式的业务与任务蓝图（Recipe）与低频演进、强隔离、确定性的执行底座（Runtime）彻底正交解耦**。

## 2. “Recipe + Runtime” 双层解耦的抽象架构与契约边界（行业开源综合）

综合当前最具代表性的 5 套开源实践，完整的 `Recipe + Runtime` 解耦体系可以抽象为一条“外环演化 → 契约交接 → 隔离执行 → 训练/评测回流”的闭环管线：

```text
+=============================================================================+
|             外环演进层：Builder Agent / Planner / 轨迹挖矿 / 进化引擎         |
|   （基于上轮行为探针、失败轨迹与覆盖计划，高频生成/变异/调难/回滚 Recipe）      |
+====================================+========================================+
                                     |  输出可 diff、可继承、版本化 Recipe 包
                                     v
+-----------------------------------------------------------------------------+
|  [上层] Recipe 层：轻量、声明式、可演化的任务与环境蓝图（高频变动）             |
|   1. 世界与初始态规格 ：Schema / 种子数据 / 文件树 / mock_today / 随机种子     |
|   2. 工具与角色边界   ：暴露接口目录 / 服务清单 / 用户模拟器私有事实边界       |
|   3. 单一真值源任务   ：由真实初始状态同步派生公开题干 + 隐藏目标 + 验证规则   |
|   4. 验证器契约       ：状态优先断言 + 审计日志检查 + 白盒正负验收样例         |
|   5. 难度与覆盖旋钮   ：干扰项数量、跨服务跳数、步骤约束、配置继承覆写         |
+====================================+========================================+
                                     |  契约准入卡口（Schema Lint / 白盒正负测试 / 独立评审）
                                     v
+-----------------------------------------------------------------------------+
|  [底层] Runtime 层：重基建、确定性、高并发隔离执行底座（稳定、跨轮冻结）       |
|   1. 隔离沙箱调度     ：Docker / seccomp / Multi-container / 云端千级并发      |
|   2. 解题/验测物理隔离：独立断网验测容器 / 凭据本地代理（Key 不进容器）        |
|   3. 确定性状态管理   ：状态指纹校验（state_fingerprint）/ 快照与无残留重置     |
|   4. Agent 与协议适配 ：统一挂载任意 Agent 脚手架 / 工具 MCP 桥接 / 步数超时   |
|   5. 标准化可观测回执 ：ATIF 轨迹落盘 / 错误分类 / 行为探针与 RL/SFT 双接口    |
+====================================+========================================+
                                     |  返回标准轨迹、奖励分布、错误分类与探针信号
                                     v
                  [ 回流至基准榜单评测 / SFT 轨迹筛选 / 在线 RL 训练 ]
```

### 2.1 Recipe 层：把“造环境”收敛为编写轻量、可验证、可继承的结构化配方

在成熟解耦体系中，Builder Agent 不再直接写裸容器编排或魔改评测框架，而是只负责产出满足严格 Schema 的 `Recipe`。一个完备的 Recipe 通常包含五个正交要素：

1. **初始世界与时间锚点（Initial State & Clock Anchor）**：确定性的数据库 fixtures、文件系统快照、依赖声明文件（如 `Dockerfile` / `docker-compose.yaml`）以及固定参考日期（如 `CoworkEnv` 的 `mock_today`），消除系统时间与外部网络波动导致的非确定性。
2. **单一真值源（Single Source of Truth）**：如 `EnvOpt` 强调的“先 `setup` 建具体状态 → 再 `make_task` 从真实实体中选定目标存入统一 `data` → 由此同步派生公开请求、用户模拟器事实与验收规则”，从源头根除题面、环境与验证器三者脱节。
3. **工具契约与信息边界（Tool & Visibility Contract）**：声明哪些服务/工具对 Agent 暴露、哪些数据属于用户侧私有事实（必须经多轮澄清才能获知）、哪些操作属于安全禁区。
4. **验证器契约与白盒自检用例（Verifier Contract & Validation Cases）**：不仅提供判分脚本，还随 Recipe 打包“合法正例必过 + 典型错解/偷懒解必挂”的白盒契约样例，使 Recipe 在投入昂贵 Rollout 之前就能完成毫秒级自检。
5. **可继承的变异与难度旋钮（Composable Inheritance & Difficulty Knobs）**：允许子 Recipe 直接继承父 Recipe 并仅覆写局部参数（实体规模、干扰记录数、服务组合、容差阈值），让“调难”和“扩多样”变成可追踪、可回滚的版本树。

### 2.2 Runtime 层：把“安全、复现、吞吐与双用”一次性沉淀为冻结基建

Runtime 层对所有上层 Recipe 提供统一、不可豁免的执行与安全保障：

1. **物理与网络隔离**：通过容器/seccomp/网络策略阻断外网访问与宿主泄漏；所有 LLM API 请求经本地转发代理中转（API Key 永不注入容器）；更高安全等级支持**解题容器与验测容器物理分离**（仅导出提交产物或 `git diff` 至全新断网容器再挂载隐藏测试）。
2. **确定性重置与无污染复跑**：在任务初始化后计算 `state_fingerprint` 校验多次重置一致性，避免并发容器或跨轮测试间出现文件残留、数据库脏读与测试文件交叉污染。
3. **Agent 无关的统一接入与轨迹协议**：支持任意前沿脚手架（Claude Code、OpenHands、Codex CLI 等）在同一套沙箱上热插拔对比，并统一输出结构化轨迹格式（如 Harbor 的 ATIF 格式）、原始作业回执与错误分类（严格区分“模型解题失败”与“基础设施故障”）。
4. **高并发弹性伸缩与 Eval-Train 同源复用**：同一套 Runtime 既能低并发跑本地调试与行为探针，也能一键切换云端沙箱提供商跑数千并发 Rollout，并将通过校验的任务直接接入 SFT 轨迹采集与在线 RL（GRPO/GDPO/GiGPO 等）奖励结算。

## 3. 五大已核验开源架构的横向映射对照

为了避免“Recipe + Runtime”流于空泛概念，下表将 5 项已核验的一手开源工作严格映射到双层架构框架中，展示各家在工程实现上的异同与实证效果：

| 开源项目 | Recipe 层具体形态 | Runtime 层具体形态 | 隔离 / 重置与准入机制 | 已核验实证规模与关键结论 |
| :--- | :--- | :--- | :--- | :--- |
| **[Harbor](https://github.com/laude-institute/harbor)**<br>（Terminal-Bench 官方框架） | 便携式标准任务目录：`instruction.md` + `task.toml` + `environment/`（`Dockerfile` / `docker-compose.yaml` / `Apptainer.def`）+ `solution/solve.sh` + `tests/test.sh` | 跨本地 Docker 与云端沙箱（Daytona、Modal 等）的统一并行编排引擎；支持任意 Agent（Claude Code、OpenHands、Codex CLI）、`Separate verifier`、网络策略、ATIF 轨迹与 RL Rollout | 内置 `Lint` 校验、任务级资源与网络策略、支持独立验测器（Separate verifier）、错误分类、Regrade 与 Record & Replay | 成为 Terminal-Bench 2.0 官方 Harness，并已被 `CoworkEnv`、[`EnvAudit`](./envaudit.zh.md) 等多项下游合成与审计工作采纳为共同底座 |
| **[`EnvOpt`](./envopt.zh.md)**<br>（Microsoft AgentOpt, `arXiv:2611.41901`） | `World → Scene → Task` 单一真值源 + 6 字段环境规格（`objective/state/tools/interaction/verification/variations`）+ 2–6 条 `validation_cases` 白盒正负契约 | `control/lab/runtime` 固定执行与评测底座：Docker + seccomp、本地代理 `127.0.0.1:8812`、在线 GRPO 训练服务、8-rollout `behavior_probe_v1` | `state_fingerprint` 校验确定性重置；API Key 永不进容器；8 条全截断禁入、奖励全同（无方差）回炉调难；独立 Reviewer 双向路由（`env_builder` vs `planner`） | 有效可学习任务率从 Codex-Vanilla 的 **21.4%** 跃升至 **58.5%（2.7×）**；960 个自适应演进任务在 3 基准上显著击败 3,000 个静态合成任务（Qwen3-4B 均值 **+16.22 pp**） |
| **[`CoworkEnv`](./coworkenv.zh.md)**<br>（HKUST KnowComp, `arXiv:2610.24960`） | 任务四元组 $\mathcal{T}_i = (u_i, s_i^0, \mathcal{A}_i, \mathcal{G}_i)$ + 7 字段覆盖计划（含 `mock_today`）+ 12 类共享服务目录（JSON SeedSpec）+ Generator-Discriminator 安全设题 | Harbor 容器执行层 + `mcp_bridge` / `stage_setup.py` 多服务状态管理 + 确定性工具/审计日志 Grader + `slime`/`Polar` 在线 RL 桥接 | 词法去重（4-gram > 0.50 / cosine ≥ 0.85 / 同族 > 3 预警）；Teacher 连续分三桶过滤（`TRIVIAL ≥ 0.999` 限每族 1 条、`UNSOLVABLE ≤ 0.001` 剔除）；缺奖励或基建故障 rollout group 直接拒收重试 | 同一套 Harbor 环境直通 SFT 与在线 RL：PocketWorker-8B 在 Claw-Eval 总分 **46.6→64.1（+17.5）**、Multi-turn **+31.9**；GiGPO 在 300 题全集达 **47.3（+9.4）** |
| **[`AutoAutoResearch`](./autoautoresearch.zh.md)**<br>（rekursiv.ai） | **`Configgle`**：纯 Python dataclass 工厂（`Fig`），子实验直接调用 `cfg = exp000()` 覆写局部组件，实现**可运行交接（runnable handoff）** | **`Priml`** 统一实验/训练底座 + **`Trackinizer`** 认识论图谱库（三表存 15,099 节点）+ **`sagent`** 多模型编排 | Coordinator 独立 3-seed 验收（绝不倒填时间戳）；强制区分“初步结果”与“合格结果”；原子发布 + 读回校验压低发布延迟（187s→142s） | 3 天在共享底座上跑通 **6,164 场可对比实验** 刷新 NanoChat SoTA（BPB **0.887791**）；实证警示必须剥离“继承配方收益”与“新增改动收益” |
| **[`SWE-Gym`](./swe-gym.zh.md)**<br>（UC Berkeley 等, ICML 2025） | 按语义版本分组的仓库依赖配置脚本 + GitHub Issue / 单元测试实例（主集 2,438 题，Lite 230/234 题） | 2,438 个预构建静态 Docker 镜像（总计 6 TB）+ OpenHands / MoatlessTools 双脚手架 + 单元测试结果验证 | 与 SWE-Bench 12 仓库零重叠防污染；Per-Instance Capping（`Cap=2` 优于无上限）纠偏易题长尾；**警示 Git 历史捷径泄漏需额外清洗** | 491 条执行过滤轨迹令 Qwen-2.5-Coder-32B 在 SWE-Bench Verified 从 **7.0%→20.6%**，叠加 ORM Verifier 达 **32.0%@16**；反面印证手工重镜像模式难以横向无限扩展 |

### 3.1 跨五套系统涌现出的四条共性收敛趋势

1. **交接介质收敛为“可执行、可继承的轻量配方”**：无论 Harbor 的 `task.toml + Dockerfile` 目录、`CoworkEnv` 的 JSON SeedSpec，还是 `Configgle` 的 Python `Fig` 继承函数，核心都在用**机器可直接实例化、可 `git diff`、可局部覆写的声明式配方**取代脆弱的自然语言文档或散落一次性脚本。
2. **评测底座与训练底座趋向合一（Eval-Train Unification）**：Harbor、`EnvOpt` 和 `CoworkEnv` 均证明，一旦 Runtime 层沉淀了可靠的沙箱重置、确定性验证器与标准轨迹格式，同一份高质量 Recipe 就能同时服务“公开/私有基准评测”“Teacher 拒采 SFT 轨迹收集”与“在线 RL 奖励计算”。
3. **动态小批闭环全面击败静态大水漫灌**：`EnvOpt` 用 960 个沿策略弱点动态演化的 Recipe 显著打赢 3,000 个静态合成环境，表明把 Recipe 做轻、做成可由外环高频调整的参数化资产，其数据效率远高于一次性烧钱冻结海量重镜像。
4. **准入机制前置到 Recipe 编译与行为探针层**：在投入高昂的并发评测或 RL 算力之前，先用 `Lint`、白盒正负例契约（`EnvOpt`）、词法去重（`CoworkEnv`）和少量当前策略探针（8-rollout / Teacher 试跑）过滤掉语法残缺、恒 0/恒 1 与伪多样性配方。

## 4. 架构边界、局限与三类真实工程摩擦

即使“Recipe + Runtime”已成为清晰收敛方向，上述开源工作也同步暴露了该架构在落地中不可忽视的三大工程摩擦：

1. **漏水抽象与“幸存者偏差”（Leaky Abstraction & Survivorship Bias）**：
   - 当底层 Runtime 模板与共享服务目录覆盖不到某些高度复杂的系统依赖（如特定内核模块、C/C++ 底层编译链、多 GPU 硬件或复杂科学计算库）时，如果自动化流水线简单丢弃“无法一键套入通用 Recipe 模板”的任务，就会触发 [`SWE-Gym`](./swe-gym.zh.md) Appendix A 深刻警示的**幸存者偏差**——最终题库向依赖极简、逻辑浅层的玩具项目严重漂移。
   - 因此，Runtime 必须预留“受控扩展口”（如自定义镜像分层或插件机制），并在剔除复杂任务时监控领域与复杂度分布偏移。
2. **共享 Runtime 的系统性作弊风险（Shared-Container Blast Radius）**：
   - 解耦后如果底层 Runtime 本身存在隔离缺陷，所有挂载在其上的成百上千个 Recipe 会**同时暴露于同一套作弊通道**。
   - [`Benchmarks' Last Exam`](./benchmarks-last-exam.zh.md)（`arXiv:2611.27622`）对 749 题的实证审计直接给出了量化警示：使用**共享终端容器**的基准（Terminal-Bench 4.0、TB-Science），确认 `C4`（判分绕过与答案泄漏）高达 **14.7%（20/136）**；可变 Mock-API 沙箱（AutomationBench）为 **9.0%**；而将 Agent 产出的 `git diff` 单独提取到**全新断网容器**后再挂载私测（DeepSWE v1.1），`C4` 立即骤降至 **2.7%（下降 5.5×）**。这说明 Runtime 的安全加固是乘数级杠杆，一旦做漏就会全局失守。
3. **配方模板化带来的“伪多样性”与同质化塌缩**：
   - 声明式 Recipe 虽然降低了造题门槛，但外层 LLM 若只是机械替换实体人名、邮箱、任务 ID 或调整表面措辞，而不改变状态机拓扑、跨服务依赖深度或工具交互分支，就会产出看似庞大实则同构的“伪多样题库”。[`EnvOpt`](./envopt.zh.md) 明确禁止仅改随机名/ID 的伪多样性，[`CoworkEnv`](./coworkenv.zh.md) 亦专门设置了 `4-gram > 0.50` / 词法余弦 `≥ 0.85` / 同前缀家族 `> 3` 的去重红线。
4. **原始讨论缺失提示**：本文关于 `Recipe + Runtime` 的具体架构分层与摩擦分析均源自公开开源系统综合，待人工补齐原小红书笔记（`item/6b05be91000000001c033198`）内容后，再核对原帖是否包含额外独特观点（如特定工业实践或自研 Runtime 细节）。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

在自建 AutoBench 自动化造题与环境合成体系时，“Recipe + Runtime 解耦”应作为顶层基础设施架构直接定型。以下 5 项设计方案可直接指导我们的工程实现：

### 5.1 死锁 Builder Agent 的输出契约为“结构化可继承 Recipe”，严禁其直接触碰 Runtime 底座

- **机制锚点**：融合 Harbor 的便携任务目录（`instruction.md` / `task.toml` / `environment/` / `solution/` / `tests/`）、`CoworkEnv` 的四元组 `(u, s^0, A, G)`、`EnvOpt` 的 `World → Scene → Task` 单一真值源以及 `Configgle` 的层次化配置继承（`cfg = exp000()`）。
- **落地做法**：
  1. 为所有造题管线统一定义一份强校验的 **Recipe Directory & Schema 规范**，要求 Builder Agent 只能产出或继承修改 Recipe 文件（任务元数据、初始状态脚本/Seed、工具白名单、单一真值源生成逻辑、判分契约与白盒正负例），绝不允许其修改沙箱启动器、网络代理、容器隔离或评测主循环代码；
  2. 为每次 Recipe 迭代记录 `parent_recipe_id` 与结构化 diff，确保任何一次调难、加干扰项或修 Bug 都可精确回溯、复跑与回滚（像 `AutoAutoResearch` 那样实现“可运行交接”而非仅靠 Markdown 经验总结交接）。
- **适用边界与避坑**：切忌让“冻结 Runtime”演变为僵化官僚。当真实业务任务确实需要全新运行时原语（例如新增某种数据库引擎、浏览器渲染器或 GPU 仿真后端）时，应设立独立的 **Runtime Infra RFC/PR 通道**，经安全与确定性审计后合入底座版本，再由 Recipe 通过显式 `runtime_version` 字段声明引用，既保扩展性又不破坏跨轮可比性。

### 5.2 在 Runtime 层一次性做厚四道不可豁免底座防线

- **机制锚点**：[`Benchmarks' Last Exam`](./benchmarks-last-exam.zh.md) 证明全新断网 `git diff` 验测容器将 `C4` 作弊率从 14.7% 压降 5.5× 至 2.7%；[`EnvOpt`](./envopt.zh.md) 采用 Docker + seccomp + 本地转发代理 `127.0.0.1:8812` + `state_fingerprint`；[`SWE-Gym`](./swe-gym.zh.md) 警示 Git 历史元数据泄漏。
- **落地做法**：由基础设施团队在 Runtime 层统一封死四类跨任务通用漏洞，让所有上层 Recipe 零成本继承高安全等级：
  1. **解题与验测双容器物理隔离**：解题容器内绝不挂载隐藏测试、参考解与私密评判脚本；Agent 结束运行后，Runtime 仅提取显式声明的交付物或 `git diff` 到全新断网验测容器再执行判分，且连续测试轮次间强制重建文件态；
  2. **凭据外置与出网白名单**：API Key 统一由宿主机本地转发代理托管，容器内默认禁公网，彻底切断模型检索原题或外传数据的通道；
  3. **确定性重置与敏感历史清洗**：初始化阶段自动校验两次重置的 `state_fingerprint` 一致性，并对代码仓库类镜像默认执行未来 commit / reflog / tag 清洗；
  4. **严格分离基础设施异常与模型失败**：Runtime 回执必须输出标准化错误码（区分 `INFRA_TIMEOUT / OOM / CONTAINER_CRASH` 与 `AGENT_FAIL`），杜绝把调度超时当成“高难 0 分题”或污染 RL 优势估计。
- **适用边界与避坑**：双容器分离对“需要验收长驻后台进程或内存态”的任务需要额外设计状态导出协议（如在 Runtime 中先调用标准化状态快照钩子导出可序列化状态，再交由外部只读验测器核验），不能粗暴假设所有任务都只有 `git diff` 产物。

### 5.3 在 Recipe 内显式设计“单一真值源 + 参数化难度旋钮”，支撑自动化抗饱和迭代

- **机制锚点**：[`EnvOpt`](./envopt.zh.md) 先执行 `setup` 生成实体、再通过 `make_task` 从统一 `data` 同步派生题干/用户规则/Checker，配合 8-rollout 行为探针自动淘汰无方差环境；[`CoworkEnv`](./coworkenv.zh.md) 通过 7 字段覆盖计划与 `mock_today` 显式注入时效与干扰记录。
- **落地做法**：每个 Recipe 不应只编码一道写死的单题，而应尽量抽象为**带显式难度旋钮的参数化任务族**：
  - 旋钮维度包括：关联服务/文件跳数、干扰项密度（相似但不符合时效/权限条件的 distractor）、前置信息分散度、多步恢复约束等；
  - 所有旋钮参数改变后，必须由单一真值源同步重新计算题面、合法约束与验收断言，避免人工手改引发三方失配；
  - 接入 Runtime 的低成本行为探针（如对当前目标策略跑 4–8 条 rollout），当某参数档位全部通过（饱和）或全部触达截断（过难/死循环）时，自动通知外环 Planner 旋动难度参数而非削弱判分器。
- **适用边界与避坑**：参数化扩增极易滑向 [`EnvOpt`](./envopt.zh.md) 与 [`CoworkEnv`](./coworkenv.zh.md) 共同警示的“伪多样性”。必须在流水线里嵌入结构多样性校验（如检查任务图拓扑、必需工具序列与词法余弦相似度 `>= 0.85` 预警），并设置每类简单模板的入库上限（参考 `CoworkEnv` 对 `TRIVIAL` 家族限留 1 条与 `SWE-Gym` 的 `Per-Instance Capping`）。

### 5.4 把“Lint + 白盒正负契约 + 独立双向路由”建在 Recipe 到 Runtime 的闸口上

- **机制锚点**：Harbor 内置 `Lint`；`EnvOpt` 要求每个 Recipe 附带 2–6 条 `validation_cases` 白盒正负契约，并由独立 Reviewer 执行 `route=env_builder`（修代码/状态/判分器）vs `route=planner`（改规格/换任务族）双向路由，且 Builder 与 Planner 均无权豁免验收。
- **落地做法**：在 Recipe 合并进主库并触发大规模并发 Runtime 试跑之前，设立三级低成本流水线闸口：
  1. **静态契约 Lint**：检查必需目录文件、声明依赖版本锁定、固定时钟锚点、未泄漏密钥与命名空间前缀；
  2. **本地毫秒级白盒冒烟**：在单容器内强制跑通 Recipe 自带的“参考解 PASS + 空解/偷懒解/定向破坏解 FAIL”白盒用例；
  3. **错误分流路由**：若探针阶段出现异常，由独立审计节点明确归因到“实现失真（回退 Builder 修 Recipe 代码）”或“目标无信号/规格矛盾（回退 Planner 重设任务）”，阻止盲目重试白烧算力。
- **适用边界与避坑**：白盒正负例由同一 Builder 编写时容易产生“自问自答”盲区（把错误理解同时写进参考解和验证器），因此对进入正式 Benchmark 的高价值 Recipe，仍需叠加 [`terminal-bench-trajectory-guide.zh.md`](./terminal-bench-trajectory-guide.zh.md) 所强调的**未见参考解的独立盲解验证**。

### 5.5 规划“Eval-Train 同源资产池”并建立严格的仓库/家族级隔离红线

- **机制锚点**：`CoworkEnv` 用同一套 Harbor Recipe 同时支撑 Claw-Eval/ClawMark 评测与 SFT/RL 训练，且严格确保合成训练任务 ID 独立于测试集；`EnvOpt` 禁止将探针轨迹与白盒 Fixture 复用于训练；`SWE-Gym` 强制 11 个训练仓库与 SWE-Bench 12 个测试仓库零重叠。
- **落地做法**：借助统一 Runtime 接口，将“评测集建造”和“训练环境合成”纳入同一套 Recipe 规范管理，但必须在资产注册表中强制硬标记 `split_role`（`train_synth` / `dev_probe` / `private_eval`）：
  - 同一代码仓库、同一业务场景模板或同一母本家族的 Recipe 严禁跨 `train_synth` 与 `private_eval` 出现；
  - 行为探针产生的失败/成功轨迹只用于诊断与难度路由，默认不直接回灌同一轮训练池，防止验证反馈过拟合。
- **适用边界与避坑**：如 `AutoAutoResearch` 实证发现的 **filtering reversal（过滤策略在 H200 代理上有效、迁移至 B200 反而有害）**，在轻量代理 Runtime 上调优出的合成 Recipe 分布，迁移至完整目标评测环境时必须做小批校准验证，切忌无条件假设代理收益线性外推。

## 6. 原始资料与溯源

- **原始收录位置**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)（序号 3）
- **原始记录**：标题“Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论”，提交人：周雷竣，备注：“群内前期分享汇总”
- **原始链接**：[小红书短链 `https://xhslink.cn/o/1NiK7fJbNnM`](https://xhslink.cn/o/1NiK7fJbNnM)（2026-12-03 实测：`HEAD` 返回 `HTTP/2 404`，`GET` 跳转至 `rednote.com/login` 目标 `discovery/item/6b05be91000000001c033198` 登录墙，公开检索无全文与作者存档）
- **核心架构对照的一手开源工作与同库精读**：
  - [`EnvOpt`](./envopt.zh.md)（[arXiv:2611.41901](https://arxiv.org/abs/2611.41901) · [GitHub `microsoft/EnvOpt`](https://github.com/microsoft/EnvOpt)）
  - [`CoworkEnv`](./coworkenv.zh.md)（[arXiv:2610.24960](https://arxiv.org/abs/2610.24960) · [GitHub `HKUST-KnowComp/CoworkEnv`](https://github.com/HKUST-KnowComp/CoworkEnv)）
  - [`AutoAutoResearch`](./autoautoresearch.zh.md)（[技术博客](https://rekursiv.ai/blog/autoautoresearch/) · [`priml` / `configgle` / `trackinizer`](https://github.com/rekursiv-ai/priml)）
  - [`SWE-Gym`](./swe-gym.zh.md)（[arXiv:2412.21139](https://arxiv.org/abs/2412.21139) · [GitHub `SWE-Gym/SWE-Gym`](https://github.com/SWE-Gym/SWE-Gym)）
  - [`Benchmarks' Last Exam`](./benchmarks-last-exam.zh.md)（[arXiv:2611.27622](https://arxiv.org/abs/2611.27622)）
  - [Harbor 官方仓库 (`laude-institute/harbor`)](https://github.com/laude-institute/harbor) · [Harbor Tasks 文档](https://harborframework.com/docs/tasks)
- **核验说明**：原小红书笔记正文与作者信息受平台限制暂不可及，待人工补充原文摘录后更新；本文中全部具体架构图、对比表与量化数据均来自上述明确标注出处的公开论文与开源仓库，未将任何外部信息虚构归因于原帖。
