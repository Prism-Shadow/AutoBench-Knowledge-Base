# abk：面向 agent 的 benchmark 知识 CLI

> 设计稿 v0.3，2026-12-08。M1（只读 CLI）已实现：`abk/abk.py`、`abk/SKILL.md`、`abk/tests/`、`abk/eval/`。
> 文中的数字都是对 2026-12-08 版 `taxonomy.json` / `pipelines.json` 的实测；第 5 节的示例是 `abk` 本身对真实数据的输出（v0.2 里是一次性原型的输出），只有第 6 节 `propose` 的反馈是示意。
> 相对 v0.2 的改动、调研核实和 E1 试点结果见第 11 节；需要你拍板的新问题是第 10 节的 D7、D8。
> v0.4（同日）：新增资源库，把每个 benchmark 的论文、代码、数据下载到实验室服务器，见第 12 节。

## 0. 一句话

把 AutoBench Atlas 的两棵树（189 个 benchmark、547 条数据管线、589 条对标边）做成一个外部 agent 能直接调用的只读 CLI `abk`，再加一个"提议 → 自动校验 → 人工合并"的写入闭环，让 agent 既能用这份知识，也能帮它长大。

是否值得做，由第 7 节的评测来判定：如果 agent 用 `abk` 的效果比不上直接读仓库文件，就停在最便宜的形态（SKILL.md + JSON 索引）。

## 1. 为什么值得做

### 1.1 外部 agent 缺什么

这份数据有三样东西，是模型自身知识和网页搜索都给不了的：

1. **带日期的现状判断。** 每个 benchmark 有 status（frontier / candidate / active / saturated），frontier 的依据是 9 家 2026 下半年旗舰发布表的引用（`cited_by`）。20 个已退场的 benchmark 进了归档，并写明后继。这些是时效性很强的事实：547 条管线里有 286 条是 2026 年的，118 条在 2026-07 之后，很可能不在多数模型的训练数据里。
2. **benchmark 和数据管线之间带类型的关系。** 589 条 `mirrors` 边说明哪条管线能为哪个 benchmark 造数据，每条管线还有 4 个分面：产物、来源、判分、开放度。"想提升 OSWorld，有哪些开源、带状态校验的环境或轨迹"这种问题，网页搜索只能给你一堆论文，这里能直接给出 4 条。
3. **已知的空白。** 56 个 benchmark 还没有任何管线，其中 24 个是 frontier；Agents' Last Exam 被 6 家引用，FrontierCode 被 5 家引用，都是空白。这直接就是"挖数据管线"（根节点 Evol 层）的选题清单。

### 1.2 现有替代品

- **Papers with Code** 曾经按任务追踪 benchmark 和 SOTA，2025-07-24 已关闭，域名跳转到 Hugging Face 的 Trending Papers。后者只是论文热榜，不做 benchmark 追踪。历史数据存档在 GitHub 的 `paperswithcode/paperswithcode-data`。（来源：[hyper.ai](https://hyper.ai/en/news/42900)、[Codesota](https://codesota.com/papers-with-code)，均为二手报道）
- **Epoch AI Benchmarking Hub** 记录的是模型在 benchmark 上的分数，提供 Python 客户端 `epochai`。从它的介绍看，不涉及 benchmark 和数据管线的关系。我只做了一次搜索，没有找到官方的 MCP 或 CLI。（来源：[Epoch](https://epoch.ai/latest/benchmarking-hub-update)）
- **Prism-Shadow/AutoBench-Knowledge-Base** 有 63 篇精读长文，但只能按篇读，不能按关系查。我们和它的对齐见 `kb_align/`。

所以 `abk` 的定位是：**benchmark ↔ 数据管线的关系索引，带现状和空白**。它不做分数榜（Epoch 在做，而且 `eval.md` 第 5 节已经说明厂商分数不能横向比较），不做论文搜索（S2、arXiv 更好），也不存精读全文（链接过去即可）。

### 1.3 和根节点三层的关系

- **Eval**：第 7 节的 E1 本身就是"给知识库出一份评测"。`eval.md` 提议的 `eval` 块（grader、计分、第三方审计）落地后，由 `abk show` 直接展示。
- **Evol**：`pipes` 和 `gaps` 是挖管线的入口；被拒的提议记录可以作为调研 agent 的训练和评测数据。
- **Control**：写入闭环（第 6 节）就是调度多个调研 agent 的那个循环。

## 2. 谁用，用来做什么

| 任务 | 例子 | 命令路径 |
|---|---|---|
| J1 选评测 | 给 coding agent 选几个仍有区分度的评测，并说明哪些已被替代 | `find --domain coding --status frontier` → `show` |
| J2 找数据 | 想提升 OSWorld：有哪些开源、执行或状态判分的管线 | `pipes osworld --open full --verifier exec,state` |
| J3 找选题 | 哪些被广泛引用的 frontier benchmark 还没有任何管线 | `gaps --status frontier` |
| J4 维护知识库 | 给 `work.data` 补管线，或给对标边补出处 | `gaps` → 外部检索 → `propose` → 人工 `accept` |
| J5 污染提示（v2） | 训练用了某条管线，哪些 benchmark 的分数要打折扣 | `show <pipe>` 里 `how: regen` 的边 |

J1–J3 只需要读，是第一版的全部范围。J4 需要写入闭环。J5 依赖边上的 `how` 字段（第 4.3 节），放在 v2。

## 3. 设计原则

外部依据有两份：

- Anthropic《[Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)》（2025-09-11）。
- Scale Labs《[MCP vs CLI](https://labs.scale.com/blog/mcp-vs-cli)》（2026-07-08）：50 个长程任务，同一后端分别暴露为 MCP 和 CLI。

原则如下：

1. **价值在数据和输出约定，不在传输层。** Scale 的实验里，最新的前沿模型（Opus 4.8、GPT-5.5）用 MCP 和用 CLI 效果相近；CLI 的墙钟时间慢 20%–40%，Opus 4.8 用 CLI 平均 42.2 轮，用 MCP 只要 16.0 轮。所以 CLI 只是最便宜、最易组合的载体，真正要优化的是**每次调用拿到的信息量**：`show` 直接附上前 3 条管线和分面计数，`show` 一次可以查多个 id，过滤都在命令里做完，尽量减少调用轮数。
   v0.3 补充：同一实验里 GPT-5.5 用 CLI 反而更便宜（每个解决的任务 $12.8，MCP 是 $25.2），较弱的配置（如 Opus 4.6、关推理的 GPT-5.4）在 CLI 上的差距更大，所以"CLI 更贵"取决于模型和 harness。作者把 CLI 多出的轮数归因于命令发现、重试和解析输出，并说明命令没有事先写成文档是原因之一。因此 SKILL.md 直接列出全部命令和取值，不带参数运行 `abk` 一次给出总览和全部词表（约 440 token），省掉发现成本。
2. **命令按任务设计，不按数据表设计。** 第一版只有 5 个读命令。
3. **默认精简，需要时再展开。** 对应 Anthropic 文中的 `response_format` 枚举（concise / detailed；文中的例子分别是 72 和 206 token）。默认输出一行一个实体，`--detail` 才给出 scale、gate、evidence 等长字段。例外是 caveat 和 kb_align 待核项：它们是已知疑点，卡片上默认显示（v0.3 改动）。
4. **默认分页和截断，截断时说明怎么继续。** 据该文（2025-09），Claude Code 默认把单次工具返回限制在 25,000 token。`abk` 的默认上限是 2,000 token；按下面的估算方法，实测单张卡片 150–220 token，默认参数下的列表 150–600 token。作为对比，整个两棵树的 YAML 约 12 万 token（估算方法：ASCII 字符 / 4 + 中日韩字符 × 1）。
5. **给名字，也给 id。** 每行都有可读名字，也有可以原样传给下一条命令的 id。
6. **报错要告诉 agent 怎么改。** 未知 id 给出最接近的 3 个；非法分面值列出允许值。
7. **每条输出都带 `as_of`，并如实标出不确定性。** 没有出处的边就标"无出处"；没有检索记录的空白就标"目前没找到"，不说"不存在"。
8. **默认只读，写入只能提议。**

## 4. 架构与数据

### 4.1 三层

```text
taxonomy.yaml / pipelines.yaml / coverage.yaml (v2)   source of truth, hand-edited
        | build.py (validate + render, unchanged in v1)
taxonomy.json / pipelines.json                          already built today
        | abk loads both at startup, builds reverse index in memory (~30 ms)
abk (single-file Python, stdlib only)  <-  SKILL.md tells agents when and how to call it
```

第一版**不改任何现有文件**。`abk` 直接读已经生成的两个 JSON（磁盘上合计约 700KB），启动时在内存里建反向索引。实测从启动 Python、加载两份 JSON 到做完一次模糊匹配约 30 ms，不需要数据库，也不需要单独的索引文件。等 v2 需要内容哈希和覆盖台账时，再让 `build.py` 产出 `abk.index.json`。

### 4.2 现有数据够用的部分

| 数据 | 现状 | 对 CLI 意味着什么 |
|---|---|---|
| benchmark | 189 个：frontier 137、active 37、candidate 14、saturated 1 | J1 可直接回答 |
| `cited_by` | 指向 9 个发布页（`sources`）；137 个 frontier 中有 77 个只被 1 家引用 | `show` 显示"5/9"，让 agent 自己判断分量 |
| 管线 | 547 条，必填 4 个分面；evidence 444 条有、caveat 477 条有 | J2 可直接回答 |
| 对标边 | 589 条现役，99 条归档（`mirrors_archived`） | 反向索引；入度最高的是 tau-bench 35、bfcl 35、osworld 31、swe-bench-pro 29、browsecomp 22 |
| 归档 | benchmark 20 个（带后继），管线 2 条 | `show swe-bench-verified` 能告诉 agent 去看 SWE-bench Pro |
| id | benchmark 和管线的 id 目前没有冲突 | 但没有校验保证这一点，v2 要加 |

### 4.3 v2 必须补的数据（不补的话，CLI 只是给现有数据换了个界面）

**(a) 对标边的出处。** 现在 `mirrors` 只是一串 id；`evidence` 是整条管线的采用证据（比如 Harbor 那条写的是被哪些框架集成），回答不了"为什么 X 对标 Y"。上次归档时差点把 Harbor 对 GAIA 的边改挂到 BrowseComp，问题就出在这里。v2 允许边写成对象，旧写法照样合法：

```yaml
mirrors:
  - osworld                                   # v1 form, still valid; shown as "no source"
  - {id: osworld, how: train-gain, src: "arxiv:<id>#table-3"}
  - {id: terminal-bench, how: adapter, src: "<adapter path in the harbor repo>"}
```

`how` 只有三个取值：

- `regen`：能重新生成或刷新同格式的题。
- `adapter`：通过适配器原样运行这个 benchmark。
- `train-gain`：用它的产出训练后，在这个 benchmark 上报告了提升。

`regen` 边同时就是 J5 的污染提示。补出处的工作量：547 条管线中有 497 条的链接是 arXiv，可以让 agent 读论文的结果表来补，走 `propose`。试点先做入度最高的 5 个 benchmark，共 152 条边。

**(b) 覆盖台账 `coverage.yaml`。** 记录检索到哪天、用了什么方法、额度有没有用完、已知漏了哪些。`gaps` 读它，从而区分"没找到"和"没找过"：

```yaml
- node: work.data            # subdomain id, or a benchmark id for a targeted search
  target: pipe               # what was searched for: pipe | bench
  through: 2026-12-08        # newest publication date the search reached
  methods:
    - {s2-citations: {seed: dabstep, depth: 1}}
    - {arxiv-query: "data analysis agent benchmark training"}
  exhausted: false           # true if a budget limit cut the search short
  known_missing: []
  by: <model or person>
  at: 2026-12-08
```

**(c) 现有数据的两个洞。**

- 189 个 benchmark 里有 107 个没有 `url`：只有确认过的链接才写，所以留空。对外部 agent 来说，拿不到链接就没法继续查。这是 v2 写入闭环的第一个试点任务，改动小、风险低。
- `cited_by` 只记引用了没有，不记版本和 harness。这一点暂时不改，`show` 如实显示即可，原因见 `eval.md` 第 5 节。

**(d) 可选：`eval` 块。** 如果 `eval.md` 第 4 节的提案进入 schema，`show` 直接展示 grader、计分方式和第三方审计，不需要新增命令。

## 5. 命令规格

### 5.1 公共约定

| 项 | 约定 |
|---|---|
| 输出格式 | 默认紧凑文本；`--json` 输出 `{schema, as_of, cmd, total, shown, offset, truncated, next, warnings, data}`，信封占第一行，`data` 每项占一行；`schema` 目前是 `abk/1` |
| 文本格式 | 第一行是标题行（实体卡片是 id、名字、类型 · 状态 · 子类；列表是查询回显、匹配数和排序依据；都以 `as_of` 结尾）；正文缩进两格，列表一行一个实体；`! ` 开头的是警告；最后一行是 `next:`，最多 3 条，用 `\|` 分隔 |
| `next` 可执行 | 每条都能原样执行（测试会逐条执行）。命令前缀跟随调用方式：在 PATH 上是 `abk`；否则是脚本路径（文件可执行时，如 `abk/abk.py`）或 `python3 <路径>/abk.py`；`ABK_PROG` 可覆盖。只能放宽、不能直接给命令的信息（如"去掉某个过滤会多几条"）写成数据行，不写进 `next` |
| 长度 | `--limit` 默认 20 行，`0` 表示全部；`--budget` 默认 2,000 token，超出时二分裁掉尾部的行（至少保留 1 行）；有剩余时给出 `… N more: <cmd> --offset K`，`--json` 分页同样无损 |
| 详细程度 | `--detail` 展开长字段 |
| 排序 | 确定性排序，并在标题行写明排序依据；同分时按 id 排 |
| id 解析 | 依次尝试：精确 id；忽略大小写、标点和空格的 id（`τ` 记作 `tau`）；名字和别名。非精确命中时给出 `! resolved ...` 警告；一个名字对应多个条目时全部展示并警告 |
| 过时提醒 | `as_of` 比今天早 30 天以上时加警告（`ABK_TODAY` 可固定"今天"，用于测试） |
| 退出码 | 0 成功（结果为空也算成功）；1 找不到数据文件；2 参数或分面值错误；3 未知 id；4 `propose` 校验未通过（v2） |
| 输出流 | 数据写 stdout，报错写 stderr；`--json` 时报错也是一个 JSON 对象 |
| 环境变量 | `ABK_DATA`（或 `--data DIR`）数据目录，默认是 `abk.py` 所在目录的上一级；`ABK_PROG`、`ABK_TODAY` 见上；`ABK_NO_HINTS=1` 去掉 `next` 和警告，即 E1 的 C− 组 |

### 5.2 v1：五个读命令

不带参数运行 `abk` 是第六个入口：一屏总览，包括规模计数、五个命令、status 和四个分面的全部取值，约 440 token。agent 第一次用时跑它一次，就不用再试探命令和取值。

**`abk show <id>...`**：一个或多个 benchmark、管线、归档条目、domain、subdomain 或发布表来源的卡片。id 也可以写名字（`abk show "SWE-bench Pro"`）。下面是 `abk show osworld` 的输出，约 220 token：

```text
osworld  OSWorld  [bench · frontier · agents.computer]  as_of 2026-12-08
  在真实桌面操作系统中通过 GUI 完成跨应用长程工作流（2.1 含无网 Offline 子集）
  version: 2.0 / 2.1（Full Set / Offline Set）；OSWorld-Verified
  cited_by: anthropic google minimax kimi qwen (5/9 launch tables)
  url: https://os-world.github.io
  pipelines: 31 (0/31 edges cite a source)
    artifact: traj 17 env 9 rl 3 eval 1 tool 1
    verifier: rubric 15 state 10 exec 2 match 2 human 1 sim 1
    open: paper 10 full 8 code 8 data 5
  top 3 (open, then newest):
    mai-gym          2026-10 env/synth/state/full  MAI-Gym
    hybridcua        2026-09 traj/synth/state/full HybridCUA
    scalecua-verigen 2026-07 rl/synth/state/full   SCALECUA / VeriGen
next: abk pipes osworld --open full | abk find --sub agents.computer --status frontier
```

`next` 会随情况变化。比如 benchmark 没有管线时（约 150 token）：

```text
agents-last-exam  Agents' Last Exam  [bench · frontier · work.general]  as_of 2026-12-08
  UC Berkeley RDI 出品，长程、有经济价值、结果可验证的职业任务（Google 评测文档称 v1.1 为 122 题）
  version: v1.1（ALL / CLI）
  cited_by: openai google kimi deepseek glm qwen (6/9 launch tables)
  url: https://agents-last-exam.org/leaderboard
  pipelines: 0 (gap: none found so far, not proven absent; no search ledger yet)
next: abk find --sub work.general --kind pipe | abk gaps work | abk find --sub work.general --status frontier
```

v0.2 在这里给的是 `abk propose ...`，但 v1 没有这个命令，agent 照着跑只会报错。现在指向同一子类的管线：同类任务的管线往往是最近的线索。

归档条目的卡片写明原所在子类、退场理由、后继，以及原来对标它的管线现在对标什么：

```text
swe-bench-verified  SWE-bench Verified  [archived bench · was saturated · from coding.swe]  as_of 2026-12-08
  500 道人工校验的 GitHub issue 修复题；头部模型已超 80%，2026 旗舰表基本弃用
  retired: 头部超 80%，2026 旗舰表基本弃用
  successor: swe-bench-pro (SWE-bench Pro, frontier 1/9)
  edges re-hung to: swe-bench-pro (same task format)
  former pipelines: 23; they now mirror: swe-bench-pro 23 deepswe 1 nl2repo 1 programbench 1 tau-bench 1 terminal-bench 1
    swe-rebench-v2 2026-02 env/mined/exec/full   SWE-rebench V2  → now: swe-bench-pro
    sera           2026-01 traj/synth/match/full SERA / Soft-Verified Generation (SVG)  → now: swe-bench-pro
    ...（共 5 行）
    … 18 more: abk pipes swe-bench-verified
next: abk show swe-bench-pro | abk pipes swe-bench-verified
```

管线卡片默认显示 caveat、它对标的每个 benchmark 的状态和引用数，以及 `[0/N edges cite a source]`。

**`abk pipes <bench-id>...`**：反向查哪些管线能为这个 benchmark 造数据。可以按分面过滤（逗号表示"或"），也可以加 `--since YYYY-MM`。输出约 155 token：

```text
pipes osworld  4 of 31 match --verifier exec,state --open full  sort: open, then newest  as_of 2026-12-08
  mai-gym          2026-10 env/synth/state/full      MAI-Gym
  hybridcua        2026-09 traj/synth/state/full     HybridCUA
  scalecua-verigen 2026-07 rl/synth/state/full       SCALECUA / VeriGen
  harbor           2025-08 tool/procedural/exec/full Harbor (+ Harbor Hub, adapters, registr…
  without --verifier: 8 · --open: 12
! no edge cites a source yet; 'mirrors' is curated per pipeline, not verified per edge
next: abk show mai-gym hybridcua scalecua-verigen | abk pipes osworld --verifier exec,state
```

- `without --verifier: 8 · --open: 12`：每个过滤条件单独去掉后会有多少条。v0.2 把它写成 `next: drop --verifier to see 8`，不是能执行的命令。
- 默认排序是开放度优先、再按日期从新到旧：对"想拿来用"的问题，`full` 的管线比新但只有论文的更有用。`--sort date` 只按日期，`--sort name` 按名字。
- 多个 benchmark 时取并集，行尾用 `→ b1,b2` 标出服务哪几个（`abk pipes lvbench videomme`）。
- 给归档 benchmark 时列出原来的管线，并标出它们现在对标什么。
- 误把管线 id 传给 `pipes` 时，报错直接列出这条管线对标的 benchmark，并给出 `show` 命令。

**`abk gaps [node]`**：列出空白，按 status、再按引用数排序。`abk gaps --limit 6` 的输出：

```text
gaps  56 of 189 benchmarks have no pipeline (frontier 24 candidate 14 active 18)  sort: status, most cited  as_of 2026-12-08
  agents-last-exam          frontier  6/9  work.general           Agents' Last Exam
  frontiercode              frontier  5/9  coding.swe             FrontierCode
  aa-coding-agent-index     frontier  2/9  composite.index        Artificial Analysis Coding Agent Index
  aa-index                  frontier  2/9  composite.index        Artificial Analysis Intelligence Index
  tax-agent-bench           frontier  2/9  work.finance           Tax Agent Bench
  vals-index                frontier  2/9  composite.index        Vals Index
  … 50 more: abk gaps --limit 6 --offset 6
  32 pipelines mirror only archived benchmarks: abk gaps --orphans
! no search ledger yet, so a gap means 'none found so far', not 'none exists'
! 8 benchmarks in scope carry open kb_align questions (shown on their abk show cards)
next: abk show agents-last-exam frontiercode aa-coding-agent-index | abk gaps work | abk find --sub work.general --kind pipe
```

- **空白跟随过滤条件。** 加上管线过滤后，`gaps` 列的是"没有符合条件的管线"的 benchmark。对想拿数据的人，只有论文的覆盖和没有覆盖差别不大：

  | 条件 | 全部 benchmark | 其中 frontier |
  |---|---|---|
  | 没有任何管线 | 56 | 24 |
  | `--open full,data,code` | 73 | 38 |
  | `--open full,data` | 82 | 47 |
  | `--open full` | 103 | 63 |

- `--orphans` 列出只对标归档 benchmark 的 32 条管线（它们在活跃树里"没有用处"，可能需要改挂）。
- `alignment.yaml` 里标了 `check` 的待核项挪到了对应条目的卡片上；`gaps` 只统计范围内有几个。v2 再给每个子类加上"检索到哪天"。

**`abk find [text] [filters]`**：搜索。

- 过滤条件：`--kind bench|pipe`、`--status`、`--cited-by`、`--min-cited`、`--domain`、`--sub`、`--artifact`、`--source`、`--verifier`、`--open`、`--since`、`--via`。benchmark 专属的过滤（`--status --cited-by --min-cited`）和管线专属的过滤（四个分面和 `--since`）隐含 `--kind`；两类混用或与 `--kind` 冲突时报错，退出码 2。
- 打分按词进行：每个词与 id、别名或名字完全相同（忽略大小写和标点）记 3 分，是它们的子串记 2 分，是 desc、org、scale、version 或所在子类、domain 名字的子串记 1 分；英文复数会去掉词尾 s 再试。整个查询恰好是某个条目的 id、名字或别名时再加 10 分。所有词都要命中；没有结果时退回"任一词命中"，并给出警告。中文查询按子串匹配 desc。
- 没有命中时，用 `difflib` 给出最接近的 3 个 id 或名字。
- `<text>` 可以省略，此时就是纯过滤。

**`abk tree [node]`**：按 domain → subdomain → 叶子浏览，每个节点带计数：benchmark 数、管线数、空白数。根节点每个 subdomain 一行；domain 节点列出叶子 id，`*` 标出空白。`abk tree agents`（约 180 token）：

```text
tree agents  Agents & Tool Use  bench 19 · pipes 219 · gaps 3  as_of 2026-12-08
  agents.tool              Tool Use & MCP                     bench 6   pipes 68  gaps 0
    toolathlon mcp-atlas mcpmark tau-bench skillsbench bfcl
  agents.computer          Computer & Mobile Use              bench 4   pipes 85  gaps 0
    osworld androidworld mobileworld webarena
  agents.search            Agentic Search & Deep Research     bench 6   pipes 57  gaps 1
    wandr* deepsearchqa browsecomp widesearch researchrubrics browsecomp-zh
  agents.general           General Agent Preference           bench 3   pipes 9   gaps 2
    agent-arena claw-eval* agencybench*
  (* = no pipeline yet)
next: abk tree agents.tool | abk gaps agents
```

节点可以写全 id（`agents.computer`）、唯一的后半段（`computer`）或英文名。`--depth 1` 只给节点行。不带参数的根节点输出每个 subdomain 一行，约 590 token。

### 5.3 报错示例

都是 `abk` 的实际输出：

```text
$ abk show osworld-v
error: no benchmark or pipeline 'osworld-v'
did you mean: osworld | worldvqa | jedi-osworld-g
$ abk pipes osworld --verifier execution
error: --verifier must be one of exec, state, formal, match, sim, rubric, human, pref; got 'execution' (did you mean exec?)
```

第一例退出码 3，第二例退出码 2。`show` 里只有部分 id 未知时，已知的照常输出到 stdout，未知的报到 stderr，退出码 3。

### 5.4 v2 / v3 新增命令

| 命令 | 版本 | 作用 |
|---|---|---|
| `propose <file>` | v2 | 提交新增、修改、归档或补边；跑全部校验并逐条反馈；通过后存入 `proposals/` |
| `accept <proposal>` | v2 | 给人用：按文本插入 YAML（保留注释），重新构建，写入 `CHANGELOG.md` |
| `coverage record <file>` | v2 | 把一次检索记入台账 |
| `diff --since <date>` | v3 | 列出某日以来的新增、状态变化和归档，也就是"benchmark channel"的订阅入口；需要 git 历史 |
| `verify <id>` | v3 | 列出这条记录的每个说法及其出处，交给另一个 agent 逐条核对 |

## 6. 写入闭环

### 6.1 流程

```text
abk gaps → abk show → external search (S2 citation snowball / arXiv listing / HF)
  → write proposal YAML → abk propose (feedback) → fix → re-propose until clean
  → human: abk accept → build.py → coverage updated → gaps shrink
```

### 6.2 提议文件

```yaml
op: add                    # add | edit | archive | edge
kind: pipe
where: work.data
entry: {id: ..., name: ..., date: 2026-11, url: "https://arxiv.org/abs/...", desc: ...,
        artifact: traj, source: mined, verifier: exec, open: full}
edges: [{id: dabstep, how: train-gain, src: "arxiv:<id>#table-2"}]
searched: {...}            # same shape as a coverage.yaml entry
by: <model or person>
```

### 6.3 校验

| 级别 | 检查项 |
|---|---|
| 阻断 ✗ | schema 和必填字段；分面取值；id 唯一（benchmark、管线、归档三者之间也不能冲突）；引用的 id 必须存在；新边必须带 `src`；`frontier` 必须有 `cited_by` |
| 警告 ! | 疑似重复（名字相似度 ≥ 0.85，或 url / arXiv id 相同）；日期晚于今天；`open: full` 却没有数据链接 |
| 联网 `--online` | 链接能否打开；arXiv 标题和日期是否与提议一致（Semantic Scholar 批量接口，`kb_align` 里已用过） |

阻断项复用 `build.py` 的校验。前提是先做一次小重构：现在 `fail()` 遇到第一个错误就退出，要改成 `validate(data) -> list[str]`，一次返回全部错误。

反馈示意（以下内容为虚构，用来说明格式）：

```text
propose proposals/2026-12-09-003.yaml  add pipe hybrid-cua-8k → agents.computer
  ✗ edges[0].src missing: new edges need a source (paper table, adapter path, or release note)
  ! possible duplicate of hybridcua (HybridCUA, 2026-09): same arXiv id
  ✓ schema, facet values, ids
result: 1 blocking, 1 warning — not stored
next: fix and re-run | abk show hybridcua
```

### 6.4 关口

真正的关口是人工审 diff。`accept` 只是方便人操作的命令；SKILL.md 会写明 agent 不得运行它。约束靠流程（git 和 review）保证，不靠技术手段拦截。

被拒的提议和拒绝原因都要保留，它们是 E2 的数据，也是 Evol 层的原料。

## 7. 评测（每阶段的去留门槛）

### 7.1 E1：读侧能不能让 agent 答得更准、更省

**题目**：40 道，dev 和 held-out 各 20 道（按 Anthropic 文中的做法，用 held-out 集防止过拟合）。标准答案由函数从冻结的索引算出，所以可以自动判分。

| 类型 | 例题 | 标准答案 |
|---|---|---|
| 查找 | OSWorld 被哪几家发布表引用？ | {anthropic, google, minimax, kimi, qwen} |
| 过滤 | 能为 OSWorld 造数据、完全开源、判分为 exec 或 state 的管线 | {mai-gym, hybridcua, scalecua-verigen, harbor} |
| 关系 | SWE-bench Verified 被什么替代？原来对标它的管线现在对标什么？ | swe-bench-pro；以及对应的管线集合 |
| 空白 | 被至少 5 家引用、却没有任何管线的 frontier benchmark | {agents-last-exam, frontiercode} |
| 新鲜度 | 2026-07 之后发布的同类问题 | 从 118 条 2026-07 之后的管线里算出 |

**对照组**：

- A：只用模型自身知识和网页搜索。
- B：给仓库文件和 shell，允许 grep 和 python。
- C：给 `abk` 和 SKILL.md。
- C−：`abk` 去掉 `next` 和警告（消融）。

**设置**：至少 2 个模型家族，每题每组跑 3 次。held-out 部分共 20 × 4 × 2 × 3 = 480 次运行。

**指标**（与 Anthropic 文中一致，另加一项）：

- 集合 F1。
- 幻觉 id 率：答案里出现、但索引里没有的 id 所占比例。
- token 用量、工具调用次数、墙钟时间、工具报错次数。

**门槛**（提前定好，避免事后挑指标）：

- **C 相对 B**：F1 高 10 个点以上；或 F1 持平，但 token 不超过 B 的 50%。
- **幻觉 id 率**：C 不超过 1%。
- **C 相对 A**：在空白题和新鲜度题上明显更好。做不到这一点，说明这份数据本身的价值不成立。
- **C 相对 C−**：如果没有差别，就删掉 `next`，让输出更简单。
- **不达标时**：停在"SKILL.md + JSON 索引"这一最便宜的形态，不进入写侧。

**局限**：标准答案和 `abk` 出自同一份数据，所以 E1 只能检验"取数是否忠实、是否高效"，不能检验数据本身对不对。数据对不对由 E2 的人工复核和 `check` 待核项来回答。

**v0.3 试点**：已在 dev 集上做了一次小规模试点（Claude 的 haiku 和 sonnet，没有 A 组和第二个模型家族），结果见第 11.4 节：C 和 B 一样准（全部 F1 = 1），token 达不到上面的门槛。据此建议的修订见第 11.5 节，是否采纳列为 D7。题目生成和判分已实现在 `abk/eval/e1.py`；C− 组用 `ABK_NO_HINTS=1` 实现。

### 7.2 E2：写侧能不能补全知识库

做法是"留出重发现"：

- 冻结一份副本，从中删掉 30 条有 arXiv 链接、日期在 2026-07 之后的管线。
- 尽量挑在被测模型训练截止之后发布的，避免模型凭记忆答出来。
- 让 agent 从 `gaps` 出发，在固定检索额度内走完整个闭环。

**指标**：

- 召回：被删的条目找回了多少。
- 分面一致率：与原条目的 4 个分面是否一致。
- 新提议的精度：人工复核抽 20 条。
- 重复拦截率：预先混入几条重复提议，看能拦下多少。
- 每条被接受的提议需要人工改几处、花多少 token 和时间。

门槛先在 dev 部分校准，再固定下来。

### 7.3 E3：试运行中的生产指标

用这个闭环去补那 56 个空白时，记录：每小时被接受的条目数、拒绝原因分布、人工改动量。这些记录就是第一份运行日志。

## 8. 里程碑

| 阶段 | 产出 | 验收 |
|---|---|---|
| M1 只读 CLI（已完成） | `abk/abk.py`（只用标准库，估计 400–600 行，实际 1,369 行）、`abk/SKILL.md`、`abk/tests/`（在冻结数据上做输出快照测试）、`abk/eval/e1.py` | 测试通过；E1 dev 的每道题都能在 3 次调用内答出；默认输出不超过 2,000 token；不改动任何现有文件。都已满足，见第 11.1 节 |
| M2 E1 评测 | 题目、运行脚本、结果报告（题目生成和判分已有，缺运行脚本和正式结果） | 先定 D7，再按第 7.1 节的门槛决定是否继续 |
| M3 写侧与 schema v2 | 校验重构为 `validate()`；对象形式的边；`coverage.yaml`；`propose` / `accept` / `coverage record`；`CHANGELOG.md` | 重构前后 `build.py` 的产物逐字节相同；试点补完 107 个 benchmark 链接，以及 5 个高入度 benchmark 的 152 条边的出处 |
| M4 E2 与试运行 | 留出重发现实验；补 56 个空白的运行日志 | 达到第 7.2 节校准后的门槛 |
| M5 分发与订阅 | 公开仓库或实验室内部仓库；`pipx` / `uvx` 安装；`abk sync`；`diff --since` | 外部 agent 不需要克隆整个仓库就能使用 |

关于 MCP：只有当目标客户端没有 shell 时才做，从同一份命令规格生成。不要给同一个 agent 同时提供 MCP 和 CLI。Scale 的实验里，两者都给时，模型几乎总是退回去用 MCP，CLI 基本没被用到。

目录布局：

```text
abk/
  DESIGN.md      this document
  abk.py         CLI: reads ../taxonomy.json, ../pipelines.json, ../kb_align/alignment.yaml
  SKILL.md       agent-facing usage guide
  tests/
    test_abk.py  golden, contract and data-independent tests
    data/        frozen copy of the data the tests and E1 run on
    golden/      expected outputs, one file per case
  eval/
    e1.py        E1 questions, gold answers, reachability check, grader
    results/     raw run records (pilot-2026-12-08.jsonl)
coverage.yaml    search ledger (v2)
proposals/       one YAML per agent proposal (v2)
CHANGELOG.md     accepted changes (v2)
```

## 9. 风险

| 风险 | 应对 |
|---|---|
| 数据过期，agent 却当成最新 | 每条输出带 `as_of`；`gaps` 显示检索到哪天；v3 的 `diff` 提供变更订阅 |
| agent 过度信任没有出处的边 | 卡片上写明"0/N edges cite a source"，`pipes` 加警告；v2 起新边必须带出处 |
| 没人维护，知识库慢慢过时 | 闭环要足够便宜，E2 专门测每条被接受提议的人工成本；成本太高就说明闭环不可行 |
| 低质量提议刷屏 | 阻断校验、疑似重复检测、人工关口；保留被拒记录 |
| 范围又膨胀成"全量知识库迁移" | 守住第 1.2 节的非目标；每个阶段过门槛才进入下一阶段 |
| 评测只能证明"取数忠实" | 第 7.1 节已写明这个局限；数据正确性交给 E2 和待核项 |
| desc 是中文，外部 agent 可能是英文环境 | 前沿模型读中文没有问题；是否加 `desc_en` 列为待决策项 D2 |

## 10. 需要你决定的事

- **D1 是否在这个目录 `git init`。** `diff`、CHANGELOG 和人工审 diff 都依赖 git。M3 之前要定。
- **D2 desc 的语言。** 维持中文；或加 `desc_en`，由模型翻译并标为未核实。
- **D3 发布范围。** 实验室内部，还是公开。这决定 M5 的形态。
- **D4 和 Prism-Shadow 仓库的关系。** 只链接，还是迁移。他们的 89 个作品里，有 55 个已对齐到我们的条目（含归档条目）并带有精读笔记；只链接的做法是把笔记 URL 挂到 `notes` 字段，`--detail` 时显示。我建议只链接。
- **D5 `eval.md` 的 `eval` 块是否并入 schema v2。**
- **D6 E1 / E2 用哪两个模型家族、多少预算。**
- **D7 E1 怎么改。** 试点（第 11.4 节）里，在"函数可算"的题上，读 JSON + python 的 B 组和 C 组一样准；C 只在逐题冷启动时省 token，总 token 约为 B 的 88%，扣除固定开销后约 58%，都没到第 7.1 节"不超过 50%"的门槛。我建议按第 11.5 节修订（逐题冷启动、加入陷阱题、加弱模型和第二家族），门槛不放宽。另外要定"token"按总量还是按扣除固定开销后的量计：这必须在跑 held-out 之前定，否则就是事后挑指标。
- **D8 数据里的疑似问题要不要修。** 见第 11.6 节，例如 `olmo-3-dolci` 和 `olmo3-dolci` 疑似重复。`abk` 没有改任何数据。

## 11. v0.3：实现、质疑与试点

### 11.1 实现了什么

| 文件 | 内容 |
|---|---|
| `abk/abk.py` | CLI 本体，1,369 行，只用标准库，在本机 Python 3.13.5 上测试。每次调用 20–45 ms |
| `abk/SKILL.md` | 给 agent 的用法说明，见附录 A |
| `abk/tests/test_abk.py` | 19 个测试。49 个输出快照（冻结数据在 `tests/data/`）；输出约定：标题行带 `as_of`、默认 budget、`next` 逐条执行、JSON 信封、JSON 分页无损、报错走 stderr、未知 id 的候选、id 解析、消融开关、过时提醒、只有年份的日期、过滤隐含 kind；不经过 `abk`、直接从原始 JSON 算的对照：设计稿里的计数、反向索引、alignment 读取结果与 PyYAML 一致；E1 参考路径可达、判分器正确 |
| `abk/eval/e1.py` | E1 题目生成（10 个模板，dev 和 held-out 各 20 题）；标准答案不经过 `abk`，直接从原始 JSON 算；`check` 验证每题都有不超过 3 次调用的参考命令序列，且输出包含全部标准答案；`grade` 计算集合 F1 和幻觉 id 率 |
| `abk/eval/results/pilot-2026-12-08.jsonl` | 第 11.4 节试点的原始记录 |

直接运行：

```bash
python3 abk/abk.py show osworld
```

或者放到 PATH 上（`abk.py` 按自身的真实路径找数据，符号链接可用，已在仓库外的目录里试过）：

```bash
ln -s "$PWD/abk/abk.py" ~/.local/bin/abk
```

测试和 E1 可达性检查：

```bash
python3 -m unittest discover -s abk/tests
```

```bash
python3 abk/eval/e1.py check
```

M1 验收（第 8 节）：

- 测试通过：19 个全部通过。
- E1 dev 的每道题都能在 3 次调用内答出：`e1.py check` 对 dev 和 held-out 共 40 题全部通过。
- 默认输出不超过 2,000 token：默认参数下最长的是三张卡片的 `show`，约 620 token；更长的输出由 budget 截断，有测试覆盖。
- 不改动任何现有文件：只在 `abk/` 下新增文件，并把本设计稿改为 v0.3。

### 11.2 对 v0.2 的质疑和改动

| # | v0.2 的问题 | v0.3 的做法 |
|---|---|---|
| 1 | `next` 里有不能执行的内容：`drop --verifier to see 8`，以及 v1 并不存在的 `abk propose` | `next` 只放能原样执行的命令，测试逐条执行；"放宽后有几条"改成数据行 `without --verifier: 8 · --open: 12` |
| 2 | `next` 写死了 `abk`，而 agent 常常用 `python3 …/abk.py` 调用 | 前缀跟随调用方式，`ABK_PROG` 可覆盖 |
| 3 | 只认精确 id，`show "SWE-bench Pro"`、`show OSWorld` 都要多花一轮 | 三级解析（第 5.1 节），并用警告说明解析成了什么 |
| 4 | `find` 按整串打分，多词查询只有整串恰好出现时才能命中 | 按词打分，所有词命中的优先；没有时退回任一词命中，并给出警告 |
| 5 | `gaps` 只算"零管线"，但对想拿数据的人，只有论文的覆盖也是空白：103 个 benchmark 没有 `full` 管线 | 空白跟随过滤条件；另加 `--orphans` |
| 6 | `check` 待核项放在 `gaps` 里，查某个条目时反而看不到 | 挪到条目卡片上，`gaps` 只计数 |
| 7 | 21 条管线的日期只有年份，`--since 2026-07` 时算不算没有定义 | 不算，并在警告里列出被排除的条目 |
| 8 | 没有定义 benchmark 过滤和管线过滤混用时怎么办 | 过滤隐含 kind；冲突时退出码 2，并提示改用 `pipes` |
| 9 | 没有一次调用的总览，agent 要靠试探学会命令和取值。Scale 的作者把 CLI 多出的轮数部分归因于此 | 不带参数的 `abk` 给出总览和全部词表；SKILL.md 列出全部命令 |
| 10 | 只打印 `as_of`，数据过时没有提示 | 超过 30 天加警告 |
| 11 | caveat 只在 `--detail` 里出现，agent 容易漏掉已知疑点 | caveat 默认显示 |
| 12 | 根节点 `tree` 展开后很长 | 根节点每个 subdomain 一行；domain 节点列叶子 id，用 `*` 标空白 |
| 13 | 没有定义把归档 benchmark 传给 `pipes` 时怎么办，也不支持多个 benchmark | 归档的列出原来的管线及其现在的对标；多个 benchmark 取并集，并标出每行服务哪几个 |
| 14 | `--json` 是否受 budget 约束、怎么分页没有定义 | 同样受约束；`data` 每项一行；分页无损，有测试覆盖 |
| 15 | 退出码没有覆盖"找不到数据文件" | 退出码 1，报错提示 `--data` 和 `ABK_DATA` |
| 16 | C− 消融需要另做一个版本的 CLI | 环境变量 `ABK_NO_HINTS=1` |
| 17 | 读 `alignment.yaml` 要么引入 PyYAML，要么手写解析器、可能读错 | 只读需要的字段的专用解析器；测试里和 PyYAML 的结果逐条比对（这个测试抓到过一次真实的解析错误） |
| 18 | 试点里 agent 猜过的写法会报错：`--subdomain`、`gaps --domain`、`abk help`，以及把命令存进 shell 变量（zsh 不拆分变量） | 前三个都接受；最后一个在 SKILL.md 里说明，改用 shell 函数 |

### 11.3 调研核实

- **Scale Labs《MCP vs CLI》**：v0.2 引用的数字（50 个任务、同一后端、墙钟慢 20%–40%、Opus 4.8 的 42.2 / 16.0 轮、两者都给时几乎总用 MCP）都核实无误。v0.2 漏掉了：GPT-5.5 用 CLI 更省（每解决一个任务 $12.8，MCP 是 $25.2）；较弱的配置差距更大（Opus 4.6 在 Env2 上 MCP 8.5%、CLI 17.7%）；实验里的 CLI 是从 MCP schema 生成的，模型只通过一个指向 `--help` 的简短 skill 了解它。对 `abk` 的含义见第 3 节原则 1 的补充。
- **Anthropic《Writing effective tools for agents》**：25,000 token 上限、72 / 206 token 的例子、可执行的报错、分页过滤和截断、用可读名字代替 UUID、held-out 测试集都核实无误。文中还说没有哪种输出格式在所有模型上最好，要用评测来定。
- **Agent Skills 规范**（agentskills.io 和 Anthropic 文档）：`name` 与目录同名，1–64 个字符；`description` 不超过 1,024 字符，写清做什么和何时用，用第三人称；正文建议少于 5,000 token、500 行；要在各平台通用，只能用规范里的六个字段。`abk/SKILL.md` 都满足。
- **面向 agent 的 CLI 设计**：没有找到 OpenAI、GitHub 等一方的指南，只有实践者文章（Poehnelt 2026-03、Algolia 2026-05），建议 JSON 或 NDJSON 输出、schema 自省、随附 SKILL.md。比较输出格式的几项研究结论不一（Markdown-KV、CSV、TOON、JSON 各有胜负，且依赖模型）。所以 `abk` 默认用紧凑文本、`--json` 备用，要不要换格式交给评测决定。
- **没找到依据的做法**：`next` 这类"建议下一条命令"和确定性排序，都没有找到外部依据。`next` 的去留只能看 E1 的 C 对 C−。
- **替代品现状**：今天用 `curl -I` 检查，paperswithcode.com 302 跳转到 Hugging Face Trending Papers；关闭日期 2025-07-24 仍然只有二手来源。Epoch 只提供 CSV、交互页面和 `epochai` Python 包，没有官方 CLI 或 MCP。没有找到把 benchmark 和训练数据管线或环境关联起来的公开索引，最接近的是 Prime Intellect Environments Hub（RL 环境注册表）和 Hugging Face Community Evals。这个结论受检索范围所限。

### 11.4 E1 试点（dev 集，不是正式 E1）

设置：

- Claude Code 子 agent，模型 haiku 和 sonnet，只有一个模型家族；每格只跑 1 次；没有 A 组。
- B：仓库文件 + shell + python。C：`abk` + SKILL.md。C−：C 加 `ABK_NO_HINTS=1`。
- 两种用法。**批量**：一个 agent 一次答完 20 道 dev 题。**冷启动**：每题新开一个 agent（haiku，6 道题）。
- token、工具调用次数和时间取自 harness 对每个 agent 的用量统计，包含系统提示等固定开销。为估计固定开销，另跑了一个不用工具的 haiku agent：43,057 token。
- 全部答案由 `e1.py grade` 判分。原始记录在 `abk/eval/results/pilot-2026-12-08.jsonl`。

批量（20 题）：

| 组 | 模型 | F1 | 幻觉 id 率 | token | 工具调用 | 秒 |
|---|---|---|---|---|---|---|
| B | haiku | 1.00 | 0 | 74,298 | 10 | 49.9 |
| C | haiku | 1.00 | 0 | 72,155 | 12 | 46.7 |
| C− | haiku | 1.00 | 0 | 66,573 | 8 | 36.3 |
| B | sonnet | 1.00 | 0 | 57,752 | 5 | 24.9 |
| C | sonnet | 1.00 | 0 | 61,151 | 7 | 24.1 |

冷启动（haiku，6 题平均，F1 都是 1.00）：

| 组 | token | 扣除固定开销后 | 工具调用 | 秒 |
|---|---|---|---|---|
| B | 61,252 | 18,195 | 5.33 | 23.8 |
| C | 53,668 | 10,611 | 3.67 | 13.9 |

解读：

1. **准确率饱和。** 两组全对，没有幻觉 id。这批题都是"函数可算"的，B 组写一段 python 读 JSON 就能算出同样的答案，所以分不出 C 和 B 的准确率。
2. **批量时没有省 token。** C 对 B 的 token 比是 97%（haiku）和 106%（sonnet）：一次答 20 题，B 读懂数据结构的成本被摊薄了。
3. **冷启动时省，但不够门槛。** C 的总 token 是 B 的 88%，扣除固定开销后是 58%；调用次数少 31%，时间少 42%。第 7.1 节的门槛是"F1 持平且 token 不超过 B 的 50%"，两种算法都没过。
4. **没有 agent 用过 `next`。** 批量时 C− 反而比 C 省（66,573 对 72,155 token）。样本太小，不能据此删掉 `next`，但也没有支持它的证据。
5. **局限**：每格只有 1 次运行；只有一个模型家族；固定开销是用一次运行估计的；题目和 `abk` 是同一轮工作写的，题型可能偏向 `abk` 擅长的问法，而即便如此 C 也没有明显优势。

### 11.5 建议的 E1 修订（D7）

1. **逐题冷启动。** 真实用法是一次一个问题，批量会摊薄 B 的学习成本。报告扣除固定开销后的 token，以及每答对一题的成本（Scale 用的就是这个指标）。
2. **加入 `abk` 已经编码、而原始 JSON 需要额外推理的题**：名字和别名（"SWE-bench Pro"）、问已归档 benchmark 的管线、只有年份的日期落在 `--since` 边界上、过滤后的空白（"没有可用管线"）、应答"目前没找到"而不是"不存在"的题。这类题 B 更容易出错，也正是 `abk` 想提供的价值。必须在看到正式结果之前写好。
3. **加更弱的模型和第二个模型家族。** Scale 的结果里，差距在较弱的配置上才拉开。
4. **门槛不放宽。** 修订后 C 仍然没过门槛，就按原计划停下：保留现在的 `abk` 和 SKILL.md（不需要改数据，维护成本很低），不进入写侧。
5. **`next` 的去留**由修订后的 C 对 C− 决定。如果仍然没有 agent 使用，就删掉，只保留"去掉某个过滤会多几条"那一行数据。

### 11.6 数据里发现的问题（都没有改动数据）

- `olmo-3-dolci`（infra.recipe，traj/synth/match/full）和 `olmo3-dolci`（language.if，traj/synth/pref/data）链接的是同一篇论文 arXiv 2512.13961，疑似重复，或者应该合并成一条。
- 21 条管线的 `date` 只有年份。
- 32 条管线只对标归档 benchmark（`abk gaps --orphans`），可能需要改挂。
- 3 个归档 benchmark（drop、hellaswag、hellaswag-pro）的 `from` 是 `language.basic`，这个子类已不在树上；`abk` 照常显示。
- 30 条管线和某个 benchmark 同名（忽略大小写和标点后相同），例如 `swe-bench-pro-pipeline` 的名字是 "SWE-Bench Pro"。按名字解析时 id 层级优先，所以 `abk` 不会解析错，但对人来说容易混淆。

### 11.7 下一步

1. 你决定 D6、D7，以及 D8 要不要修数据。
2. M2：按第 11.5 节改题，写运行脚本，跑正式 E1。
3. 过了门槛才进入 M3（写侧）。`abk` 读边时已经按 v2 的对象形式归一化成 `{id, how, src}`，schema 升级时 CLI 的改动很小。

## 12. 资源库：把论文、代码、数据下载到实验室服务器（v0.4）

v0.3 之前的 `abk` 只回答"有哪些 benchmark、哪些管线能为它造数据"。真正用起来还要拿到 benchmark 本身：论文、评测代码和题目数据。v0.4 加了一个资源库：每个 benchmark 的链接登记在 `assets.yaml`，`abk/mirror.py` 把它们下载到镜像主机（通过 `ABK_MIRROR_HOST` 和 `ABK_MIRROR_ROOT` 配置，如 `mirror-host:/data/atlas-mirror`），`abk show` 的卡片上显示链接和镜像状态。CLI 仍然只是访问方式之一；资源库本身是目录加清单，不依赖 CLI 也能用。

### 12.1 登记表 `assets.yaml`

和 `taxonomy.yaml` 一样是手改的源文件，`python3 abk/mirror.py build` 校验后生成 `assets.json`（`abk` 和镜像主机读它）。每个 benchmark 一条：

```yaml
- id: osworld
  paper: [arxiv:2404.07972]              # arxiv:<id> | url:<PDF>
  code: [github:xlang-ai/OSWorld]        # github:<owner>/<repo>
  data: [github:xlang-ai/OSWorld]        # hf:<owner>/<name> | github:... | url:<direct file>
  home: https://os-world.github.io
  access: open                           # open | partial | gated | private
  note: VM images are pulled by the harness at run time
  checked: 2026-12-08 agent
```

- 只收官方来源；第三方转存只在没有官方版本时才用，并在 `note` 里说明。
- `access` 描述的是 benchmark 本身能不能拿到，和管线的 `open` 分面是两回事。`abk find --access open` 可以按它过滤。
- 链接要经过 API 核实（arXiv、GitHub、Hugging Face）。`mirror.py check` 随时重新核实全部链接，有失效的就以退出码 1 结束。

### 12.2 镜像主机上的布局

```text
<ABK_MIRROR_ROOT>/
  store/paper/arxiv/<id>.pdf              one copy per link, shared by all benchmarks that cite it
  store/code/github/<owner>/<repo>/       shallow git checkout (commit in the manifest)
  store/data/hf/<owner>/<name>/           snapshot at the revision in the manifest
  store/{paper,data}/url/<hash>-<file>
  bench/<id>/{paper,code,data}/           relative symlinks into store/
  bench/<id>/info.json                    registry entry + fetch state of every link
  manifest.jsonl                          one line per fetch attempt; the last line per link is current
  README.md                               generated table of benchmarks and fetch counts
  assets.json, mirror.py, .venv/, logs/
```

按链接去重存一份，再按 benchmark 建视图：同一个仓库或论文常被几个 benchmark 共用（例如一个仓库同时放代码和数据），也方便以后让数据管线复用同一个 store。下载下来的代码只存放，不执行。

### 12.3 网络实测与分工（2026-12-08）

| 来源 | 镜像主机 | 本机 |
|---|---|---|
| arXiv PDF | 约 30 KB/s | 约 0.3 MB/s |
| github.com（git clone） | TLS 被断开 | 36 MB 用 13.5 s |
| huggingface.co | 不通 | 约 1 MB/s |
| hf-mirror.com | 约 7.5 MB/s | — |
| raw.githubusercontent.com、Google Drive | 不通 | 通 |
| Zenodo、GCS、S3 | 通 | — |
| 本机到镜像主机 | — | 约 7 MB/s |

据此分工：论文和代码在本机下载，用 rsync 推到镜像主机，推完立即删掉本地副本（本机只剩 17 GB）；Hugging Face 数据在镜像主机上经 hf-mirror.com 下载，放在 tmux 里跑，本机断线不影响；`url:` 数据按主机分流，GitHub、Google Drive 和 web.archive.org 上的走本机（单个文件上限 5 GB），其余在镜像主机下载。

hf-mirror.com 按 IP 限流。一开始用 `snapshot_download` 逐个文件请求，遇到有上万个小文件的数据集（如 swe-cowork 有 23,970 个文件），很快就收到 HTTP 429，每次要等约 3 分钟，之后连元数据接口也被限流。现在的做法与常用的 hfd 脚本相同：先从 hf-mirror 浅克隆数据集的 git 仓库，跳过 LFS 内容，所有普通文件一次拿到；再只逐个下载 LFS 大文件；最后检查是否还有 LFS 指针文件残留，并删掉 `.git`。swe-cowork 用这种方式克隆只要 15 秒，之后只剩 100 个 LFS 文件要单独下载。元数据请求遇到 429 时退避重试，数据集之间间隔 5 秒。要下载的 LFS 文件清单从克隆下来的指针文件里读，不用 API 的文件列表：API 最多只列 10 万个文件，claude-protein-binder-design 有 12.9 万个，按 API 列表下载会漏掉 5856 个。指针文件里记着每个文件的真实大小，克隆之后会用它再核对一次 20 GB 上限。文件名作为 `allow_patterns` 传入前要先转义，否则含 `[1]` 之类字符的文件名匹配不上自己。hf-mirror 实在拿不到的，可以用 `fetch --hf-local` 在本机直连 huggingface.co 补下（单个上限 5 GB）。

防护：

- 单个数据集超过 20 GB、代码仓库超过 3 GB 时不下载，清单里记为 `deferred` 并写明大小，等你确认后用 `--max-gb` 放行。
- 镜像目录所在分区是共享盘（14.6 TB，下载前空闲 7.3 TB）。任何一次下载如果会让空闲空间低于 1 TB，同样记为 `deferred`。
- Hugging Face 上 gated 的数据需要账号接受条款，记为 `gated`，不代为申请。
- 每次下载先写到 `.partial`，完成后再改名，中断不会留下半份数据。
- 本机一批下载中连续失败 10 次就停下，不再把剩下的链接都记成失败。第一轮下载时本机中途睡眠，网络断开后有 41 篇论文、135 个仓库被记成了失败；长时间的下载建议用 `caffeinate -i` 运行。

### 12.4 命令

```bash
python3 abk/mirror.py build
```

```bash
python3 abk/mirror.py check
```

```bash
python3 abk/mirror.py plan --kind data
```

```bash
python3 abk/mirror.py fetch
```

```bash
python3 abk/mirror.py fetch --kind data --hf-local
```

```bash
python3 abk/mirror.py status
```

`fetch` 可以带 benchmark id 和 `--kind paper,code,data`；默认跳过清单里已经是 `ok` 的链接，所以可以反复运行。`status` 把镜像主机上的清单拉回本机，写成 `mirror.json`，`abk` 读它显示镜像状态。

## 附录 A：SKILL.md

正式版本在 `abk/SKILL.md`：60 行，`name` 与目录同名，description 404 字符，用第三人称，只用规范里的字段。相对 v0.2 草稿的改动：

- 按任务列出全部命令和例子，以及 status 和四个分面的全部取值：Scale 的作者把 CLI 多出的轮数部分归因于命令没有事先写成文档。
- 说明不在 PATH 上时怎么运行；提醒用 shell 函数，不要把命令存进变量（zsh 不拆分变量，试点里有 agent 在这里出错）。
- 去掉 `abk propose` 和 `abk accept`：v1 没有这两个命令。改为"告诉用户改什么、为什么，附出处链接"。
- 加上"信任与局限"：0 条管线不等于不存在；边没有出处；caveat 和待核项要转述给用户；`--since` 如何处理只有年份的日期；`cited_by` 不含分数；desc 是中文。

## 附录 B：依据

- 本仓库数据：`taxonomy.json` / `pipelines.json`（2026-12-08 构建）；`eval.md`；`kb_align/ALIGNMENT.md`。
- Anthropic, *Writing effective tools for agents — with agents*, 2025-09-11. https://www.anthropic.com/engineering/writing-tools-for-agents
- Scale Labs, *MCP vs CLI*, 2026-07-08. https://labs.scale.com/blog/mcp-vs-cli
- Papers with Code 关闭：hyper.ai https://hyper.ai/en/news/42900 ；Codesota https://codesota.com/papers-with-code （二手报道）
- Epoch AI Benchmarking Hub：https://epoch.ai/latest/benchmarking-hub-update
- Agent Skills 规范：https://agentskills.io/specification ；Anthropic Skills 最佳实践：https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- 面向 agent 的 CLI 实践：Poehnelt https://justin.poehnelt.com/posts/rewrite-your-cli-for-ai-agents/ ；Algolia https://www.algolia.com/blog/engineering/we-rewrote-the-algolia-cli-for-ai-agents
- 输出格式对比：https://www.improvingagents.com/blog/best-input-data-format-for-llms ；TOON https://github.com/toon-format/toon ；Kutschka & Geiger, arXiv 2605.29676
- Epoch 数据获取页：https://epoch.ai/benchmarks/use-this-data ；Hugging Face Community Evals：https://huggingface.co/blog/community-evals
