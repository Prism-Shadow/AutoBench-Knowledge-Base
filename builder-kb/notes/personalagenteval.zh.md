---
title: "PersonalAgentEval & Personal Agents' Last Exam (PALE): Evaluating Personal Agents in Dynamic Digital Worlds"
short_name: PersonalAgentEval (PALE)
year: 2026
authors: MatrAIx (Xiaomin Li & MatrAIx Core Team)
tags:
- 沙箱与 Runtime
- 任务设计
- 难度与抗饱和
category: 24-personal-agent-benchmark
one_liner: MatrAIx 个人与 CLAW 智能体基准，以 Persona 8B、LifePack 1.0、虚拟时钟 MCP 运行时与 Harbor 多会话适配器扩展动态数字世界。
links:
  code: https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam
  blog: https://personalagenteval.com/PALE/
  site: https://personalagenteval.com/
  social: https://x.com/XiaominLi98/status/2128574099517784571
---

# PersonalAgentEval & Personal Agents' Last Exam (PALE): Evaluating Personal Agents in Dynamic Digital Worlds

[English](./personalagenteval.md) | **中文**

> **核心提要**：由 **MatrAIx** 推出（2026-10-14 发布 v1，2026-11-15 开源 **Personal Agents' Last Exam / PALE**，2026-12-03 发布 v2 长文与 40 款个人/CLAW 智能体全景榜），`PersonalAgentEval (PAE)` 与 `PALE` 为个人智能体及 CLAW 类 Agent 基准构建提出了范式级转向：**“扩展人而非扩展题（Scale People, Not Tasks / Every User Is a World）”**。不同于编程基准只需在同一共享代码仓库里不断加题、靠预写单测验收，个人智能体活在每个用户高度异质、随时间演化的数字生活世界里（横跨数月邮件/短信/账单、局部过期的日历与独立第三方）。从数据集与环境构建（Builder）视角直接审计其开源仓库，该工作沉淀了四项高价值工程资产：（1）**六维世界扩展框架**（人口、深度、覆盖 15 域与 7 款共享/参考 MCP 应用的广度、覆盖 `2025-01-01` 至 `2026-12-31` 的确定性虚拟时钟、自洽完整性与开放性）；（2）依托 **Persona 8B**（`83 亿` 虚拟人物 × `1,290` 属性，`arXiv:2608.04205`）与**“想模拟真实用户，就得把 LLM 变笨”**实证洞见构建的用户模拟器工程；（3）支持 Harbor 的 **LifePack v1.0** 任务封装格式（含全文件 SHA-256 `manifest.json` 与依赖内容摘要锁）、**Runtime v1.6.0** 角色分离 MCP 运行时以及 **harbor-steps v0.2.1** 多会话适配器；（4）通过双轨 PR 流程与**人物复用积分衰减公式 `1 + 0.5 × (n - 1)`** 激励打造全新用户世界、遏制低质换皮克隆的社区治理机制。

## 一、研究动机与核心范式转换：为何编程基准范式在个人智能体上彻底失效

MatrAIx 在 2026-12-03 发布长文中记录了 2026 年个人与 CLAW 类智能体的全面爆发：开源生态中 `OpenClaw` 已达 **394,868** Star / **82,944** Fork（截至 2026-11-20），`Hermes Agent` **264,838** Star、`nanobot` **50,222**、`ZeroClaw` **33,522**、`NanoClaw` **31,128**；闭源阵营中 `OpenAI Dots`、`Anthropic Claude Duet`、`Meta Muse`（上线 6 周破千万用户）、`Google Gemini Spark/Tasks`、`Microsoft Autopilot`、`xAI Grok Bot`、`Instinct`、`Town`、`Hark Pro`、`Poke`、`Manus Cue`、`Qwen Go` 密集登场。

然而既有基准构建方法仍停留在**编程智能体（Coding Agent）范式**，迁移至个人智能体场景存在根本性结构错配：

| 结构维度 | 编程智能体基准（Coding Agents） | 个人智能体基准（`PAE` / `PALE`） |
| :--- | :--- | :--- |
| **世界拓扑** | 单一共享世界（代码仓库 + 工具链 + 确定性构建） | **每个用户都是一个独立世界**（个人多账户记录、家庭/同事关系、历史冲突文档与第三方） |
| **核心扩展杠杆** | **扩展任务（Scale Tasks）**：在既有仓库上持续增加 Issue/PR | **扩展人物与世界（Scale People）**：只有先造出完整自洽的个人世界，验收条件才得以成立 |
| **评测焦点跃迁 1** | 终点产物（最终单测是否通过） | **过程输出（Process Output）**：路径、核查与授权同样关键（如花 \$10,400 订新加坡机票前是否查验儿童护照有效期） |
| **目标结构跃迁 2** | 单一静态明确目标 | **动态多目标权衡**：预算、健康安全、人际边界、隐私与变化中的偏好交织 |
| **时间跨度跃迁 3** | 孤立单次任务 | **跨会话连续剧情（`single` + `persistent`）**：前期会话决策与会话间外部事件会改变后续会话的正确答案 |

`PAE` 从 v1 延续至 PALE 的一条硬性出题不变量是**隐性个人上下文（Hidden Personal Context）**：只照字面执行 Prompt 必然失败。真正决定成败的事实——临期护照、把家宴改到周日的未读短信、宠物狗的鸡肉过敏史、医院停药通知、护工请假条或律师改期邮件——分散藏在账号历史或早期会话中，且**模拟用户绝不会主动剧透**，必须由智能体主动检索或定向追问发现。

## 二、世界构建架构：六维扩展、15 领域与虚拟时钟运行时

为避免个人基准退化为脆弱的单轮脚本或千篇一律的刻板画像，`PALE` 围绕**六大世界扩展维度**组织环境构造：

1. **Population（人口多样性）**：跨越多元人口结构、职业、家庭与文化背景（以 `Persona 8B` 和反复用贡献规则为底座）。
2. **Depth（历史纵深）**：拒绝只埋线索的“空壳账户”。PALE 明确要求外部平台数据集时间覆盖 **`2025-01-01` 至 `2026-12-31`**，并强烈建议单题包含 **≥300 个不同历史日期**的真实背景沉淀，让关键线索自然淹没在日常噪声中（反面例证：公开简化示例 `offer-start-date` 仅含 26 条记录且 7 条规则集中在同一份笔记里，导致 `gemini-4-carbon` 无提示 3/3 轻松满分）。
3. **Breadth（领域与应用广度）**：规划 **15 个环境大类**（对应 PAE v2 榜单的 **8 大评测域**：Travel、Dining、Shopping、Money、Health、Home、Work、Cross-domain），底层由模块化 App 生态支撑：
   - **5 款核心共享个人应用**（`v1.0.0`，位于 `apps/`）：`notes`、`tasks`、`contacts`、`files`、`messages`。
   - **2 款参考通信/日程应用**（`v1.3.0`，位于 `examples/apps/`）：`mail`、`calendar`。
   - **PAE 生产评测基础设施**：通过加密隧道以 MCP 或私有 Web Portal 暴露 **52 个账户工具**，直连真实产品形态（Web/桌面端、macOS 应用、WhatsApp、iMessage）。
4. **Time（确定性虚拟时间）**：基于 `@pale/runtime`（`v1.6.0`），所有 App 严禁读取宿主机真实时间 `Date.now()`，必须统一读取 `ctx.virtual_now`。跨会话时间推进通过严格屏障原语 `env.advance_time` 与会话间事件注入 `env.apply_event` 同步完成。
5. **Completeness（自洽完备性）**：任务快照完全自包含，不依赖公网实时网页或外部 API，根除基准时效腐烂（Time Rot）。
6. **Openness（开源开放性）**：开放 App SDK（`@pale/runtime`）、贡献规范（`docs/app-contribution.md`）与便携的 `LifePack 1.0` 任务封装标准。

### 端到端世界封装与多会话运行时架构图

```text
  [人物与世界构造]（Persona 8B / 15 大环境域 / 建议 >=300 历史日期，覆盖 2025-2026）
              │
              ▼
  [单源派生脚本]（如 authoring/build-workspace.cjs -> 同步生成 App 种子库与 rules.json）
              │
              ▼
  [LifePack v1.0 任务包]（全文件 SHA-256 manifest.json + 锁定 runtime/adapter/app 内容摘要）
   ├── task.toml & instruction.md             （Harbor 配置 + 首会话用户开场指令）
   ├── context/
   │   ├── timeline.yaml                      （权威时间主干：定义多会话节点与会话间事件）
   │   ├── events/                            （仅在会话间隙通过 env.apply_event 注入的新事件）
   │   ├── permissions.yaml                   （初始权限边界与跨模型统一开场系统文本）
   │   └── user/{persona,goals,history,script}.json
   ├── environment/{Dockerfile,workspace/}    （摘要锁定基础镜像 + 7 款 App 种子/绑定/策略）
   ├── solution/solve.sh                      （强制要求的可执行参考解，按会话分步调用）
   └── tests/{test.sh,rubrics.yaml,rules.json,reference.json,hints.md,test_outcomes.*}
              │
              ▼  node scripts/lifepack/to-harbor.cjs [--hinted | --probe]
  [Harbor 多会话执行层（harbor-steps v0.2.1）]
   ├── 单会话 setup.sh（以 root 运行，校验加盐 SHA-256 步骤载荷，执行 env.apply_event
   │   与 env.advance_time 推进全部 7 款 App，随后在 Agent 启动前【自我删除】）
   ├── 角色分离 Stdio MCP（@pale/runtime v1.6.0）
   │   ├── --role infra  （仅运维可见：load_seed / apply_event / advance_time / snapshot / reset）
   │   └── --role agent  （用户态工具 + chat.send / chat.history，配原子写与 5s 文件锁 conversation.json）
   └── 会话间全新对话上下文（不继承前序会话隐式记忆，Agent 必须落盘到 App 或查询 chat.history）
```

## 三、模拟用户工程：真实感与可控性的张力及“把 LLM 变笨”洞见

`PersonalAgentEval` 在环境构建上极具方法论深度的贡献，是把**模拟用户（Simulated User）**提升为一等环境组件进行系统建模，而非随手拼装一段 Prompt：

- **基于 `Persona 8B` 的大规模人口学接地**：依托 MatrAIx 配套工作 `Persona 8B`（`arXiv:2608.04205`，包含 **83 亿**虚拟人物 × **1,290** 维结构化属性），防止智能体过拟合到少数刻板精英画像。
- **保真度（Fidelity）与可控性（Control）的博弈**：真实人类健忘、表达模糊、不会替助手通读邮箱再把隐含约束和盘托出；但评测又需要用户严格遵循背景设定、具备可复现性。
- **“想模拟真实用户，你应该把 LLM 变笨（Make Your LLM Dumber）”**：MatrAIx 总结出一条反直觉的实证原则——**前沿强模型往往反而是更差的用户模拟器**，因为它们知识面过广、逻辑过于严密、过于乐于助人，极易在无意中帮被测 Agent 补全推理或泄露隐藏约束。刻意限制用户模拟器的能力与信息视野，是守住真实难度与防泄漏的关键。
- **关键实证引用**：
  - `RealUserSim`：经校准后模拟用户与真人的行为吻合度可从 **24.2% 提升至 45.3%**。
  - `Lost in Simulation`：仅更换驱动模拟用户的底座 LLM，即可令同一被测 Agent 的任务成功率波动**高达 9 个百分点（9pp）**——这意味着用户模拟器版本必须像容器镜像一样严格锁定。
  - `One Frozen Simulator Is Not Enough`：引入多样化用户模拟器，可将 Agent 在未见真实用户上的任务成功率提升**最高 14%**。
- **PALE 开源适配器的当前边界**：MatrAIx 闭源 PAE 评测流水线采用经保真核验的 LLM 模拟用户，而开源 `harbor-steps` v0.2.1 示例（`offer-start-date`）当前为了支持零 API Key 本地复现，在 `context/user/script.json` 中使用确定性规则/正则匹配（通过 `chat.send` 返回预设回复，例如 Kai 在第 2 会话针对确认问题回复一次 `"Yes, go ahead."`）。

## 四、开源源码深度审计：LifePack 1.0、Runtime v1.6.0 与 `offer-start-date`

直接审计 `MatrAIx-ai/Personal-Agents-Last-Exam` 仓库代码与规范，可以提取出六条在纯论文中极少披露的高价值工程实践：

1. **全链路密码学输入锁（`manifest.json` + `content_snapshot`）**：构建器 `scripts/lifepack/to-harbor.cjs` 在拷贝任何文件前，会先校验包内全文件的 SHA-256 哈希，以及锁定依赖的 Runtime、App 与 Adapter `content_snapshot` 摘要；只要上游代码或种子记录发生未声明漂移，构建直接显式报错，强制走 `build-workspace.cjs` → `manifest.cjs` 显式刷新，彻底杜绝静默漂移。
2. **单源真值生成（`authoring/build-workspace.cjs`）**：在 `offer-start-date` 中，同一份作者脚本同时生成 7 款 App 的初始种子记录与 `tests/rules.json`，根治人工改完邮件/日历日期却忘改测试断言导致的“造题自相矛盾”顽疾。
3. **跨 Harness 统一通信契约（`chat.send` / `chat.history` + 5 秒文件锁）**：为避免针对每款 Agent（Claude Code、Gemini CLI、OpenClaw 等）解析五花八门的私有聊天日志，所有对外对话统一经由 MCP 工具 `chat.send` 与 `chat.history` 落盘到 `conversation.json`，并采用原子替换与 **5 秒文件系统互斥锁**防止并发工具调用写坏对话记录。
4. **Docker 构建缓存同秒陈旧哈希陷阱修复**：早期适配器曾遇到 Docker 构建缓存因文件修改落在同一秒内而复用旧步骤检查值的隐蔽 Bug；`harbor-steps` v0.2.1 改为将**步骤校验值直接编码进文件名**，彻底切断构建缓存污染。
5. **多 MCP 服务器 Schema 带来的真实 Token 开销暴涨**：在 2 会话示例 `offer-start-date`（Kai Deng 综合留任奖、离职通知期、律师动态改期与 3 天休假诉求确定入职日期，且律师在 11 月 16 日与 11 月 19 日两次会话之间改期）上，实测 Gemini CLI（`gemini-4-carbon`）单次完整运行消耗约 **114 万输入 Token**（含 53 万缓存）与 **6.7 万输出 Token**，耗时约 **23 分钟**——比原 Proposal 预估的 `40K–100K` 高出 **10 倍以上**，主因正是**每次请求都携带 8 个并发 MCP 服务器的完整工具列表**。
6. **无 Docker 极速本地自检（`local-run.cjs --check`）**：在拉起 Harbor/Docker 容器前，作者可直接用 Node.js 在数秒内跑通参考解、5 条替代/负向脚本路径与零操作基线，极大压缩造题调试周期。

## 五、社区治理、反克隆积分机制与已披露系统边界

由于高质量个人世界构造成本极高，`PALE` 在 `CONTRIBUTING.md` 中将生态治理直接写进流程制度：

- **双轨单 PR 生命周期**：作者先提交 **Proposal PR**（定义人物、历史脉络、多会话时间线与验收方案），经维护者评审通过（`/approve-plan <sha>`）后必须在**同一 PR 内**于 **14 天内**交付 Environment v1，再依次经 `/submit-implementation` → `/accept-implementation` 合入主干。
- **反人物克隆的边际递减积分**：贡献者累计 **3 积分**即可获得论文共同作者席位，但复用同一人物构造 $n$ 道题时积分按递减公式结算：
  $$\text{Credits}(n) = 1 + 0.5 \times (n - 1)$$
  从机制上鼓励社区“扩展新人物世界”，而非在同一人物壳子上批量刷低信息量变体题。
- **源码与文档直白披露的四大局限**：
  1. **公开示例仍过简**：`offer-start-date` 目前仅含 **26 条记录**（原 Proposal PR #177 规划约 80 条），且 Kai 的 7 条决策规则集中写在单篇笔记内，导致 `gemini-4-carbon` 无提示 3/3 全通过（`20/20`），尚不足以代表正式入库难度。
  2. **事件触发模型受限**：`harbor-steps` v0.2.1 仅支持“用户发起会话 + 会话间固定时间事件”，明确不支持（会直接报错）**外部事件主动唤醒 Agent**、**会话中途实时插入事件**以及**依赖 Agent 历史行为动态分叉的条件事件**。
  3. **公开适配器 Harness 实测覆盖窄**：目前仅验证了 Gemini CLI（`gemini-4-carbon`），示例包尚未纳入正式资格名单模型的完整盲测/提示测轨迹。
  4. **贡献者地域与核心题库限制**：PALE 当前限制仅北美机构/组织关联者可提交贡献，且 PAE v2 40 款 Agent 榜单所用的私有评测题库保持闭源以防数据污染。

## 基准与数据集构建要点（Builder 视角）

### 1. 将多会话智能体数据合成从“Prompt 变体”彻底转向“世界优先生成（World-First）”

- **来源锚点**：`PAE` 的核心命题（“Scale People, Not Tasks”）与 `offer-start-date` 的反面教训（26 条记录、7 条规则集中单笔记 → `gemini-4-carbon` 3/3 轻松满分）共同印证：个人与办公协同基准的真实难度来自**长周期多源信息熵与跨源冲突**，而非把题面写长。
- **可落地做法**：在 AutoBench 中将造题显式拆为两阶段：（1）**世界生成器（World Generator）**先产出人物/组织画像及跨 6–24 个月、覆盖 4–7 款互联应用（邮件/日历/笔记/文件/消息/任务/联系人）的 **≥100–300 个日期节点历史记录**，刻意保留旧版草稿、过期日程与分散线索；（2）**连续剧情生成器（Storyline Generator）**再基于世界派生 2–4 轮会话及会话间状态突变事件（`timeline.yaml` + `events/`），并模仿 `build-workspace.cjs` 采用**单源脚本同步生成种子数据与真值规则**，杜绝种子与断言脱节。
- **边界与避坑**：盲目堆砌背景文档会制造无解的大海捞针或暴涨 Token 成本。必须保证所有决定性线索位于合理的常规检索/收件箱排查路径上，同时参照 `offer-start-date` 实测的 **114 万输入 Token（8 个 MCP 服务）**开销，在合成阶段显式控制工具 Schema 体积与干扰项信噪比。

### 2. 将模拟用户视为“严格锁版且刻意受限”的一等环境组件

- **来源锚点**：`PAE` 援引实证指出仅换模拟用户底座即可带来高达 **9pp** 的 Agent 得分波动，多样化模拟器可提升未见真人成功率 **14%**，且 MatrAIx 实践证明前沿强模型因“太聪明太热心”往往反而不适合扮演真实人类用户。
- **可落地做法**：严禁把模拟用户当作不锁版本的临时脚本。固定模拟用户模型 ID、采样超参及严格信息隔离（不可见 Rubric、参考解与用户未提及的账目线索）；在自动化基准合成中实行**双轨配置**——CI 冒烟与本地快速迭代使用确定性 `script.json`，正式评测切换至**多风格、刻意限制能力/信息量的 LLM 模拟用户池**，并在入库前专项抽检模拟用户是否发生隐性约束剧透。
- **边界与避坑**：过于死板的正则脚本无法承接强 Agent 发出的合理变式追问，易制造假阴性。审计模拟用户轨迹时必须同时检查“过度剧透（假阳性）”与“装傻拒答有效追问（假阴性）”。

### 3. 在有状态多应用沙箱中强推“虚拟时钟 + 角色分离 MCP + 协议级会话日志”

- **来源锚点**：`@pale/runtime` v1.6.0 强制要求 `ctx.virtual_now` 替代系统时钟、以 `--role infra` / `--role agent` 彻底隔离管理操作与用户工具，并通过带 5 秒文件锁的 `chat.send` / `chat.history` 实现与 Harness 解耦的跨会话记录。
- **可落地做法**：为 AutoBench 所有有状态环境立下三条底层接口契约：（1）全服务共享单一**可注入虚拟时钟**及时间推进屏障，确保跨月/跨年任务永久可复现；（2）MCP/工具面在协议层硬隔离**基础设施管理接口与被测 Agent 接口**，使 Agent 根本看不到事件注入与快照工具；（3）用标准对话工具写原子锁日志，避免为每种 Agent Harness 编写脆弱的私有日志解析器。
- **边界与避坑**：多服务并发暴露海量 MCP 工具会迅速推高每轮上下文成本，应优先设计紧凑工具集或按需发现网关；同时留意 Docker 构建缓存的同秒时间戳复用陷阱，把步骤校验摘要编码进文件名以防构建层污染。

### 4. 用密码学清单锁死任务快照，并配套“无 Docker 极速本地自检环”

- **来源锚点**：`LifePack 1.0` 通过 `manifest.json` 校验全文件 SHA-256 及依赖 Runtime/App `content_snapshot`，同时配套 `local-run.cjs --check` 在无 Docker 下秒级跑通参考解、5 条对照路径与空操作基线。
- **可落地做法**：为每个合成任务包自动生成密码学 `manifest.json`，绑定数据种子、运行时与脚本版本，令任何静默漂移在构建期即报错；在自动造题流水线内层先跑轻量化进程内本地自检，快速过滤语法错误、种子冲突和参考解失败，再放行至完整容器化 Harbor 评测。
- **边界与避坑**：进程内本地运行绕过了容器权限隔离与真实 CLI Harness 交互差异，因此只能用于加速造题迭代，绝不能替代正式入库前的完整容器端到端验收。

### 5. 引入“人物复用递减预算”防合成同质化，并面向主动式 Agent 补齐事件唤醒原语

- **来源锚点**：PALE 通过 `1 + 0.5 × (n - 1)` 积分衰减公式遏制基于同一人物刷题，同时坦承 `harbor-steps` v0.2.1 尚不支持事件主动唤醒与行动条件触发事件；而 40 款个人 Agent 在榜单上得分最低的恰恰是**主动性（Proactivity，均值仅 35.2）**。
- **可落地做法**：在 AutoBench 自动化造题框架中引入**世界复用配额上限**（如单个合成用户/企业世界最多派生 2–3 题即强制重新生成新世界），维持跨任务分布熵；同时在下一代多会话 Runtime 中优先支持**外部事件异步唤醒（Wake-up）**与**基于 Agent 动作分支的第三方条件响应**，才能真正测量 L3–L5 级全天候个人与 CLAW 智能体。
- **边界与避坑**：异步唤醒与条件分支会显著放大环境不确定性与复现难度，上线前必须配套确定性事件队列、状态快照回滚与固定随机种子机制。

## References & Provenance

- 官网、2026-12-03 发布长文与 40 款 Agent 实时榜：[https://personalagenteval.com/](https://personalagenteval.com/) · [Leaderboard](https://personalagenteval.com/leaderboard/) · [V1 发布博客（2026-10-14）](https://personalagenteval.com/v1/blog/)
- Personal Agents' Last Exam (PALE) 开源主页（2026-11-15）：[https://personalagenteval.com/PALE/](https://personalagenteval.com/PALE/)
- 开源仓库（`MatrAIx-ai/Personal-Agents-Last-Exam`）：[https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam)（已直接审计 `README.md`、`CONTRIBUTING.md`、`docs/lifepack-task-format.md`、`docs/app-contribution.md`、`runtime/README.md`、`scripts/lifepack/README.md`、`apps.registry.json` 与 `examples/lifepacks/offer-start-date/README.md`）
- 创始人发布动态（Xiaomin Li, MatrAIx）：[https://x.com/XiaominLi98/status/2128574099517784571](https://x.com/XiaominLi98/status/2128574099517784571)
- 配套模拟人物底座：MatrAIx `Persona 8B`（`arXiv:2608.04205`）
- 原始材料收录条目：[`Material-Collection/24-personal-agent-benchmark.md`](../../Material-Collection/24-personal-agent-benchmark.md)（第 2 项）
- 核验范围：直接下载并完整审计了 2026-12-03 发布长文（2,060 行）、PALE 官网、V1 博客、官网实时 JSON 数据（`leaderboard.json`、`secondary.json`、`metric-definitions.json`）及 GitHub 开源仓库全套核心规范、运行时与 `offer-start-date` 示例文档。
