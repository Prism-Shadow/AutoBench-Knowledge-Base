---
title: 'Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning'
short_name: Agent World Model (AWM)
year: 2026
authors: Snowflake AI Research & UNC Chapel Hill (Zhaoyang Wang, Canwen Xu, Boyi Liu, Yite Wang, Siwei Han, Zhewei Yao, Huaxiu Yao, Yuxiong He)
tags:
- 确定性验证
- Judge 校准与对齐
- 可解性与判分器自检
category: 21-data-synthesis
one_liner: 结合 SQLite 状态差分取证、步级格式闸门与四类 LLM 裁判的混合验证范式及可靠性实证。
links:
  paper: https://arxiv.org/abs/2602.10090
  code: https://github.com/Snowflake-Labs/agent-world-model
  dataset: https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K
---

# Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning

[English](./agent-world-model.md) | **中文**

> **核心提要**：Agent World Model（AWM，Snowflake AI Research & UNC Chapel Hill，**ICML 2026**）不仅以 **\$0.57 / 环境** 自动合成了 1,000 个 SQLite+FastAPI+MCP 可执行工具调用环境（`AgentWorldModel-1K`），更在“不完美合成环境如何构造高信噪比判分器”这一核心 Judge 难题上交出了极具说服力的受控消融与实证解剖。论文对比了 **LLM-only 轨迹裁判**、**纯代码数据库差分判分器（`--mode code`）**与 **代码增强 LLM 裁判（Code-Augmented LLM-as-a-Judge，`--mode sql`）** 三种范式：实验证明，单纯靠轨迹猜结论易受“局部工具调用成功但操作错实体”的假阳性欺骗，而僵化纯代码校验在遇到幂等操作或合成环境偶发瑕疵（~4% 运行时错误）时又频发假阴性；将 **只读 SQLite 前后库状态差分取证 + 显式成败判准** 喂给四分类 LLM 裁判（叠加 6 条步级格式早停闸门），在 Qwen3-4B / 8B / 14B 全部尺寸及 BFCLv3 / $\tau^2$-bench / MCP-Universe 三基准上取得压倒性最优，且跨 5 次重复评测实现 **95.5% 配对一致率**与 **Fleiss' $\kappa = 0.891$**，每步 1,024 并发样本裁判成本仅约 **\$1.80**。

## 1. 论文全景与评测核心矛盾：为何纯代码与纯 LLM 裁判双双折戟？

AWM 的首要目标是解决多轮工具调用 Agent 在线 RL 缺乏大规模可执行环境的问题：从 100 个域名种子出发，通过「场景扩增（CRUD 过滤 + 0.85 去重）→ 每场景 10 条 API 可解无登录任务 → SQLite DDL + 初始样例数据 → 两段式 API Spec + FastAPI/SQLAlchemy/MCP 后端（均 18.5 表、35.1 工具、1,985 行代码）→ 任务级验证器」自动化流水线，配以最多 5 轮基于报错摘要的自修复，合成 1,000 个可执行环境与 10,000 条任务，并在 526 个环境中以每步 1,024 并发实例训练出泛化能力强劲的 `Arctic-AWM-4B/8B/14B`。

然而，从 Judge 与 Verifier 工程视角审视，大规模自动合成环境立刻暴露出一个尖锐的悖论：**即便是代码+数据库驱动的环境，在千级规模上也必然是不完美的**——AWM 人工抽检显示 **74%–83%** 的合成环境至少存在 1 处边界 Bug（44% 为缺空值/边界校验，14% 为数据库约束冲突），在线 RL 中仍有约 **4%** 的轨迹会撞上环境内部错误。在这一现实前提下，两种直觉上最流行的判分方案均出现严重失真：

1. **纯 LLM 轨迹裁判（LLM-only Judge）假阳性泛滥**：只看 Agent 与工具的对话文字、不核对真实数据库底层状态，极易被“模型自己编造成功总结”或“工具返回 200 OK 但实际建了重复记录/改错了目标实体”的表象蒙骗。
2. **纯代码确定性判分器（Code-only Judge）假阴性偏高**：作者特别点出，即便是 WebArena、$\tau^2$-bench、SWE-Bench 等人工精制基准也因硬编码校验脆弱而多次返工修订；在合成环境中，一旦遇到**幂等操作**（初始与终态快照恰好一致）、**查询类自由文本答案的正则漏匹配**或**偶发服务端异常**，僵化二元代码脚本就会把正确交互误杀为 0 分，且无法区分“Agent 能力错”与“环境自己崩了”。

## 2. AWM 混合分层验证与判分器合成体系

为兼顾数据库状态的**客观取证精度**与大模型对轨迹语境的**容错归因弹性**，AWM 在开源实现（`awm/core/verifier.py`、`awm/core/verify.py`、`awm/prompts.py`）中落地了一套“步级硬格式闸门 + 终态只读数据库差分取证 + 优先级四分类裁判”双阶段判分流水线，并同步开源纯代码版验证器供对照：

```text
  在线交互每步 t (Two-Level MCP: list_tools + call_tool)
         │
         ▼
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ Stage 1: 步级规则格式校验与早停闸门 (Appendix A.4)                        │
 │  规则 1–5 (Agent 侧): 非空<think> / 工具名合法 / JSON参数合Schema /       │
 │            首步且仅调一次 list_tools / 多轮含≥1次有效业务调用              │
 │            ──► 任一违反：判 Format Error (r_t = -1.0) 并立即早停          │
 │  规则 6 (环境侧): MCP 服务器返回超时或 5xx 内部错误                       │
 │            ──► 触发：判 Environment Error (r_t = 0.0) 并立即早停          │
 └──────────────────────────────────┬───────────────────────────────────────┘
                                    │ 正常结束 rollout (留存 initial.db & final.db)
                                    ▼
 ┌──────────────────────────────────────────────────────────────────────────┐
 │ Stage 2: 终态判分双模式 (awm verify --mode sql | code)                    │
 │  • 只读保护：执行前临时 os.chmod(db, 0o444) 防验证脚本意外改写库文件       │
 │                                                                          │
 │  [推荐模式 --mode sql: 代码增强 LLM-as-a-Judge]                           │
 │   1) 自动合成的 Python SQLite 函数读 initial.db & final.db 提取结构化差分  │
 │      + 附带自然语言 success_criteria & failure_criteria (Fig. 21)         │
 │   2) GPT-5 裁判联合审查 trajectory + DB 差分证据 (Fig. 22)，按严格优先级： │
 │      Completed (1.0) > Environment Error (0.0) > Agent Error (0.0)       │
 │      > Partially Completed (0.1)，并强制输出 confidence_score & evidence  │
 │                                                                          │
 │  [对照模式 --mode code: 纯代码确定性判分器 (gen_verifier.pure_code.jsonl)] │
 │   • 读取 initial.db、final.db 及 final_answer（查询题靠正则交叉核对）     │
 │   • 100% 确定才返回 {"result": "complete"} (1.0)，其余一律 "others" (0.0) │
 └──────────────────────────────────────────────────────────────────────────┘
```

### 2.1 自动合成验证脚本的契约设计与真实样例解剖（Fig. 21, 26–27）

在验证器合成阶段（每 100 个环境成本仅 **\$2.21**），AWM 将场景名、任务描述与**初始数据库完整 Dump**喂给 LLM，要求输出包含五字段的 JSON（`reasoning`、`python_code`、`function_name`、`success_criteria`、`failure_criteria`）：

- **模式 A（`--mode sql`，证据提取型脚本）**：函数签名为 `verify_task(initial_db_path: str, final_db_path: str) -> dict`。例如在 Spotify 场景任务 *“Search for 'Blinding Lights' by The Weeknd and save it to my existing playlist 'Driving Vibes'”* 中（Fig. 26–27），生成函数以只读方式连接前后库，联表查询 `playlists`、`tracks`、`track_artists`、`artists` 与 `playlist_tracks`，输出高度结构化的 JSON 取证包：`playlist_exists`、`track_exists`、`playlist_tracks_before`、`playlist_tracks_after`、`newly_added_tracks` 及核心布尔信号 `blinding_lights_added_to_playlist`。脚本不强行下死判决，而是把客观事实交给后续裁判。
- **模式 B（`--mode code`，纯代码终裁型脚本）**：在 `awm/prompts.py` 的 `CODE_VERIFICATION_USER_PROMPT` 中，签名扩展为 `verify_task_completion(initial_db_path, final_db_path, final_answer=None) -> dict`，强制采用防御式编程，按任务类型分治：只读查询类任务用正则从 `final_answer` 抽取关键信息并与数据库记录交叉核对；写入修改类任务比对前后库增删改及字段完整性；复合任务两者皆查。**只有 100% 确定成功才返回 `"complete"`，任何异常、不确定或部分完成一律返回 `"others"`**。

### 2.2 奖励塑形、优先级仲裁与三类经典判分对比案例

终态四分类到标量 RL 奖励的映射定义为：

$$R_\tau = \begin{cases} 1.0, & \text{if } \tau\ \text{is }\texttt{Completed}, \\ 0.1, & \text{if } \tau\ \text{is }\texttt{Partially Completed}, \\ 0.0, & \text{otherwise (\texttt{Agent Error} or \texttt{Environment Error}).} \end{cases}$$

步级奖励 $r_t$ 在触发步级格式错误早停时立即赋予 $-1.0$；正常结束时将 $R_\tau$ 广播至全部动作步；环境故障早停时赋予 $0.0$。裁判 Prompt（Fig. 22）特别植入两项反误判设计：① **显式分类优先级**（`Completed > Environment Error > Agent Error > Partially Completed`），防止把服务端 5xx 故障错怪成 Agent 失误；② **诚实提醒校验脚本可能存在空返回或瑕疵**，要求裁判综合轨迹上下文审慎裁决。

论文 Appendix B.4 给出的三个真实对比案例精准展示了混合裁判如何同时压制假阴性与假阳性：

| 案例（Appendix B.4） | 轨迹与数据库实情 | LLM-only 表现 | Code-only 表现 | Code-Augmented LLM Judge 表现 |
| :--- | :--- | :--- | :--- | :--- |
| **Fig. 28：洁净只读查询** | Agent 正确调工具查出商品完整竞价历史并准确汇总 | 可能对齐，但缺乏底层数额校核 | 确定性核对统计值通过 | 差分证据与轨迹完全一致，稳健判 `Completed` |
| **Fig. 29：环境瑕疵/幂等操作** | Agent 规范创建 routine，但因合成环境状态瑕疵/幂等行为导致前后库快照无可见差分 | 仅凭轨迹可见成功 | **假阴性（误判 0 分）**——硬性要求库状态必须变化 | 结合完整轨迹确认属幂等成功路径，准确挽回 `Completed` |
| **Fig. 30：错实体写入（重复事件）** | 接口调用歧义误导 Agent 新建重复活动并在错误 `event_id` 下挂会话，局部工具调用全返回成功 | **假阳性（误判满分）**——被一连串“成功回执”蒙蔽 | 查出原目标事件未变化，判失败 | 借差分报告识破目标 `event_id` 纹丝未动，精准拦截假阳性 |

## 3. 判分器消融、裁判可靠性标定与环境质检实证

AWM 在 §5–§6 及 Appendix B 中围绕“判分策略效度、步级格式奖励、裁判复测一致性与环境可解性审计”做了极其扎实的量化检验：

### 3.1 三种验证策略的下游 RL 消融（Table 9）

在完全相同的 526 个训练环境、GRPO 超参与 3 个 OOD 评测基准上，将奖励信号切换为 `LLM-only`、`Code-only` 与 `Code-Augmented`（`--mode sql`）：

| 模型规模 | 验证策略 | BFCLv3 Overall | $\tau^2$-bench Pass@1 | $\tau^2$-bench Pass@4 | MCP-Universe | 核心结论 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Qwen3-4B** | LLM-only | 51.92 | 15.65 | 35.97 | 6.70 | 无状态接地，4B BFCLv3 甚至低于未训 Base (54.92) |
| | Code-only | 55.66 | 14.93 | 32.01 | 6.15 | 假阴性损伤多轮策略学习，$\tau^2$ 反降 |
| | **Code-Augmented** | **64.50** | **22.57** | **43.89** | **6.70** | 全面大幅胜出（BFCLv3 超 Code-only **+8.84 pp**） |
| **Qwen3-8B** | LLM-only | 55.46 | 26.44 | 52.52 | 10.62 | 假阳性拖慢 BFCLv3 提升 |
| | Code-only | 60.00 | 29.59 | 52.88 | 5.59 | 在 MCP-Universe 上出现严重退化（低于 Base 6.70） |
| | **Code-Augmented** | **65.94** | **33.45** | **55.40** | **11.17** | 全基准登顶（MCP-Universe 超 Code-only **+5.58 pp**） |
| **Qwen3-14B** | LLM-only | 65.44 | 31.03 | 55.76 | 10.62 | 14B 仍落后混合方案 4.7–8.0 pp |
| | Code-only | 65.04 | 29.50 | 53.60 | 8.38 | 甚至在 $\tau^2$ 上跌破 Base（36.69） |
| | **Code-Augmented** | **70.18** | **39.03** | **57.19** | **12.29** | 全指标最优；GPT-5 裁判每步仅 **\$1.80** 且异步零阻塞 |

### 3.2 步级格式闸门效度与跨模型裁判一致性（Appendix B.1 & Table 10 / 13）

- **步级格式校验消融（Fig. 5）**：关闭 6 条步级格式约束与早停后，策略的格式错误率在 50 个优化步之后仍居高不下（**>20%**），任务完成率天花板被压死在 **<40%**；开启后格式错误率迅速收敛近零，且**平均 rollout 耗时直降约 27%**。但论文亦诚实记录了一项副作用：由于格式奖励持续鼓励调工具且训练集缺少拒答任务，8B 模型在 BFCLv3 幻觉/拒答子类上从 76.42 略降至 70.80。
- **跨模型裁判复测可靠性（Table 13，100 条 8B 轨迹 × 5 次重复评测）**：

| 评测粒度 | 稳定性指标 | GPT-5.1 | Claude-4.5-Sonnet | Qwen3.5-122B-A10B |
| :--- | :--- | :---: | :---: | :---: |
| **二分类（Completed vs. Others）**<br>（实际核心 RL 奖励信号） | Self-Consistency（5 次全一致 $\uparrow$） | **90.8%** | 82.0% | 76.3% |
| | Pairwise Agreement（配对一致率 $\uparrow$） | **95.5%** | 91.8% | 88.1% |
| | Fleiss' $\kappa$ ($\uparrow$) | **0.891** | 0.826 | 0.728 |
| | Reward Flip Rate（奖励翻转率 $\downarrow$） | **9.2%** | 18.0% | 23.7% |
| **四分类（全标签）** | Pairwise Agreement ($\uparrow$) | **91.2%** | 83.5% | 82.7% |
| | Fleiss' $\kappa$ ($\uparrow$) | **0.781** | 0.693 | 0.650 |
| | Reward Flip Rate ($\downarrow$) | **11.2%** | 25.0% | 18.6% |

即便使用开源 **Qwen3.5-122B-A10B** 充当代码增强裁判，二分类配对一致率仍达 **88.1%**（$\kappa = 0.728$），证明结构化数据库差分证据大幅收窄了不同模型家族之间的语义自由裁量空间。

### 3.3 双异族裁判环境体检与可解性审计（Table 6 & 8）

为避免单裁判偏见，作者同时动用 **GPT-5.1** 与 **Claude-4.5-Sonnet** 对 100 个抽样环境做 1–5 分制三维度质检与代码 Bug 审计，并与 EnvScaler 对照：
- **三维度打分**：AWM 在 Task Feasibility（GPT-5.1 / Sonnet: **3.68 / 3.99** vs EnvScaler 2.94 / 3.14）、Data Alignment（**4.04 / 4.84** vs 3.73 / 4.11）与 Toolset Completeness（**3.65 / 4.98** vs 2.89 / 4.06）上全线胜出；
- **关键区分指标——阻塞任务率（Blocked Tasks）**：AWM 仅 **14.0% / 11.5%**，而 EnvScaler 高达 **57.1% / 46.8%**——在 RL 与 Benchmark 中，阻塞任务会系统性注入不可恢复的假负例噪声。
- **跨基准协议适配公平性（Appendix A.5）**：在评测 $\tau^2$-bench、BFCLv3 与 MCP-Universe 时，作者编写无损格式转换器（`mcp-adapted-bench`），将模型统一的 `call_tool` 映射为各基准原生函数调用并剔除 `list_tools` 元调用，确保测到的是任务求解能力而非工具协议壳子，并在长上下文任务中通过 RoPE 扩至 131K 并将历史窗口由 $w=3$ 放宽至 $w=10$（不过 Table 11 也提醒：训练与评测窗口失配会让 `w/ HL` 模型在 $\tau^2$ 上从 22.57 骤降至 9.35）。

## 4. 源码安全审查与方法论局限

直接审读 `awm/core/verify.py` 源码及论文 Limitations，从 Judge 审计与反作弊视角还必须指出四点重要隐患：

1. **进程内 `exec()` 的沙箱隔离缺口**：`verify.py` 在执行自动生成的 `verifier_code` 时，仅通过 `os.chmod(path, 0o444)` 临时把两个 SQLite 文件设为只读，随后直接在宿主 Python 进程内调用 `exec(verifier_code, namespace)`，且命名空间暴露了完整的 `__builtins__` 与 `os` 模块！对于不可信或大规模 LLM 自动生成的验证代码，这种做法缺乏容器/子进程与权限隔离（对照 [EnvOpt](./envopt.zh.md) 的只读断网容器沙箱），也不妨碍恶意或 Bug 脚本绕过 `chmod` 或触发宿主副作用。
2. **仅做运行时测活、缺乏语义级判分器自检**：AWM 的自修复闭环只检验 DDL/INSERT/服务启动不报异常，**并未对 10,000 个生成的验证脚本逐条执行正负测试用例（如白盒成功例与反事实失败例）自检**；作者也在 Limitations 中承认，逻辑不一致与隐蔽验证 Bug 尚未通过主动语义验证或人工审校消除。
3. **无人工金标校准裁判绝对准确率**：Table 13 测量的是同一模型多次采样的**自一致性（Reliability / Fleiss' $\kappa$）**，并未汇报代码增强裁判相对于人类专家标注的绝对准确率（Validity / Precision & Recall）——高复测一致率说明方差低，但不能完全排除系统性偏差。
4. **未测试对抗性观测与 Prompt 注入**：代码增强裁判直接读取 `trajectory` 原文；若在安全或开放评测中，恶意工具输出或被测 Agent 故意在最终回复里夹带 Prompt 注入指令，未做证据面净化与角色隔离的 LLM 裁判仍存在被操纵风险（论文明确指出当前不含恶意工具输出与观测注入评测）。

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 在不完美/复杂环境中优先采用「只读状态差分取证 + 结构化 LLM 终裁」混合架构

- **论文/一手锚点**：AWM Table 9 与 Appendix B.4 给出最硬核的实证对照：无论 4B、8B 还是 14B，**代码增强 LLM 裁判（`--mode sql`）**在全部基准上显著击败纯 LLM 裁判（易放过 Fig. 30 错实体写入假阳性）与纯代码判分器（易在 Fig. 29 幂等/环境瑕疵上制造假阴性，甚至令 8B 在 MCP-Universe、14B 在 $\tau^2$ 上倒退低于 Base）。
- **落地做法**：设计复杂交互式或半确定性任务（如多表业务变更、带口头汇报的复合工作流）的 Judge 时，不必陷入“非纯代码即纯 LLM”的二元对立。推荐落地 **Two-Stage Evidence-Grounded Judge**：① 第一阶段由确定性只读代码对比初始/终态快照（数据库 Diff、文件系统 Diff、关键聚合指标），产出 JSON 证据包与显式 `success_criteria / failure_criteria`；② 第二阶段由低方差 LLM 裁判联合审视结构化 Diff 与精简动作轨迹，既用底层状态铁证兜住“嘴上说完成/改错对象”的作弊行为，又靠语境理解容忍等价合法路径与非致命环境抖动。
- **适用边界与避坑**：在面向**严肃公开排行榜**的纯确定性任务（如固定单元测试的代码题、精确 SQL 写入题）中，不应放任 LLM 裁判随手推翻确定的状态失败结论——此时只应将“状态失败但轨迹看似合理”的冲突样本路由进**人工仲裁或环境修补队列**，而不是直接放行给满分，避免把环境 Bug 掩盖成裁判宽容。

### 5.2 强制解耦「Agent 错」「格式违约」与「环境基础设施故障」，严禁把 5xx 崩盘算作模型 0 分

- **论文/一手锚点**：AWM 明确设立四分类输出（`Completed / Partially Completed / Agent Error / Environment Error`），并在裁判 Prompt 中硬编码优先级 `Completed > Environment Error > Agent Error > Partially Completed`，同时在步级校验把规则 1–5（Agent 格式错，$r_t=-1$）与规则 6（MCP 服务端 5xx/超时，$r_t=0$）彻底切分，防止环境自身 4% 的报错率污染策略更新。
- **落地做法**：在我们的 Benchmark 评测引擎与自动化质检体系中，把**四态结局分离**设为底层数据结构标准：所有工具超时、沙箱 5xx、验证脚本异常（`execution_status == "error"`）必须独立落标为 `infra_or_env_error`，**既不计入被测模型的能力分母，也不静默折算为 0 分**，而是直接触发自动重试或环境体检告警；同时对多轮评测加入步级协议守卫，及时终止已进入非法调用循环的无效轨迹以节省算力。
- **适用边界与避坑**：在 RL 训练中把格式违规赋重负分（$-1.0$）能降 27% 耗时，但也诱发了 BFCLv3 拒答能力退化；在 **Benchmark 评测**中，必须允许合法的“信息不足拒答/主动终止”，绝不能把“未调用工具”一刀切判定为格式错误。

### 5.3 为自动化合成的验证器补齐「独立隔离执行」与「正负对抗单测自检」

- **论文/一手锚点**：源码核验发现 `awm/core/verify.py` 直接在宿主进程用完整 `__builtins__` 执行 `exec(verifier_code)`（仅靠 `os.chmod(0o444)` 保护数据库文件），且合成管线仅测后端启动、未对生成的 10,000 个验证脚本做正/负样例自检。
- **落地做法**：凡由大模型自动合成的 Verifier 代码，均视为不可信代码，必须落地两道硬防线：① **强隔离只读执行**：在无网、只读挂载快照拷贝、禁用外部文件系统写权限的轻量容器或受限子进程中运行验证脚本（绝不在评测主控进程中带 `os` 权限裸跑 `exec()`）；② **判分器自检门禁（参考 [EnvOpt](./envopt.zh.md) 的白盒正负契约）**：每份验证脚本上线前，至少通过“初始库=终态库（零操作）必不判通过”“伪造错实体写入必判失败”“参考正确终态必判通过”三类最小自检，拦截空指针异常或恒返回 True 的残次校验器。
- **适用边界与避坑**：对于纯只读查询类任务（初始库与终态库完全一致），“零操作不通过”需结合 `final_answer` 核验而非仅看库 Diff；对纯代码正则匹配 `final_answer` 的查询校验，要特别防范数字格式化差异（如 `$1,200.00` vs `1200`）导致的大量误杀。

### 5.4 把「重复抽测 Fleiss' $\kappa$ + 奖励翻转率 + 人类金标效度」做成 Judge 上线准入仪表盘

- **论文/一手锚点**：AWM Table 13 通过对 100 条轨迹×5 次重复打分，跨 GPT-5.1、Claude-4.5-Sonnet 与 Qwen3.5-122B-A10B 量化汇报了 `Self-Consistency`、`Pairwise Agreement`、`Fleiss' κ` 与 `Reward Flip Rate`（GPT-5.1 二分类翻转率 9.2%、$\kappa=0.891$），以低成本证明混合裁判的低方差特性。
- **落地做法**：今后任何新版本 LLM Judge 或 Rubric 上线前，强制在 100–200 条分层抽样轨迹上跑 **5 次复测稳定性体检**（设定准入红线，例如二分类 `Fleiss' κ ≥ 0.85`、单样本翻转率 `< 10%`），并同步对其中“出现翻转的分歧样本”以及“纯代码 vs LLM 裁判冲突样本”进行**人工金标盲审**，把“低方差（Reliability）”与“无偏真值对齐（Validity）”同时卡死。
- **适用边界与避坑**：切忌在温度 `0` 下跑 5 次复测来“刷出 100% 假一致性”——复测稳定性标定应结合**默认推理采样或轻度提示词/顺序扰动**，并配合异族模型交叉一致性（如 GPT 族 vs Claude 族 vs 开源强模型）来暴露隐蔽的家族自偏好与系统性宽严漂移。

### 5.5 严格审计「跨基准协议适配」与「上下文截断窗口」引发的评测失真

- **论文/一手锚点**：AWM 不仅揭示了不同工具基准协议（直接函数名 vs Function Calling vs MCP `list_tools/call_tool`）需要无损转换器剥离格式壳，更在 Table 11 实证：**推理期历史截断窗口与模型适应窗口不匹配**，可直接把 $\tau^2$-bench Pass@1 从 **22.57 拦腰斩断至 9.35**。
- **落地做法**：在评测多轮 Agent Benchmark 或横向对比多家模型时，必须明确锁死并公开三项 Harness 变量：① 工具协议暴露方式（原生多工具 vs 元工具路由）及响应截断规则；② 历史上下文保留窗口（全历史 vs 滑动窗口 $w$）与最大交互轮数；③ 评测中模型是否被允许或禁止携带隐藏 `<think>` 推理内容进入裁判输入（避免思考链长度或自圆其说干扰裁判判断）。
- **适用边界与避坑**：不要为了迁就某一批模型的训练习惯（如固定 $w=3$）去随意改写公认基准的官方评测 Harness 却不单独标注“协议适配版”；任何对原基准交互协议或窗口策略的改动，都必须在评测报告中显式单列并与原版口径区分汇报。

## 原始资料与溯源

- **论文原文**：[arXiv:2602.10090 — Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning](https://arxiv.org/abs/2602.10090)（Snowflake AI Research & UNC Chapel Hill，ICML 2026）
- **开源代码与评测适配**：[Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model)（注：仓库未在根目录声明开源许可证文件，仅确认代码公开可查） · [meta-pytorch/OpenEnv 集成](https://github.com/meta-pytorch/OpenEnv/tree/main/envs/agent_world_model_env)
- **开源数据集与验证器资产**：[Snowflake/AgentWorldModel-1K](https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K)（CC BY 4.0，含 `gen_verifier.jsonl` 与 `gen_verifier.pure_code.jsonl` 各 10K） · `Snowflake/Arctic-AWM-{4B,8B,14B}`
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2602.10090` HTML 全文（正文 §1–§7、Limitations、Table 1–17、Figure 1–30 及 Appendix A–B），并逐行核验 `Snowflake-Labs/agent-world-model` 仓库中的验证器合成、执行与探活源码（`awm/core/verifier.py`、`awm/core/verify.py`、`awm/core/check.py`、`awm/prompts.py`）以及 `Snowflake/AgentWorldModel-1K` 数据集卡片；所有公式、指标、消融表与安全边界观察均严格锚定一手资料。
