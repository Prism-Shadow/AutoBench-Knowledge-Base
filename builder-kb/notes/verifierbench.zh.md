---
title: "VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents"
short_name: VerifierBench
year: 2026
authors: Jianing Yin, Ziyi Chen, Hao Wang, Yiyou Sun, Zijian Jin, Dawn Song, Daoan Zhang
tags:
  - 真值与参考解
  - 自动造题闭环
  - 行为探针与筛选
category: 19-auto-benchmark
one_liner: 跨 6 基准 222 题与 4,993 候选评测自动写判分器，经 V4V 六检清洗揭示过度严苛与自测盲区。
links:
  paper: https://arxiv.org/abs/2610.28679
  code: https://github.com/DwanZhang-AI/verifier-suite
  site: https://verifierbench.github.io/
  dataset: https://huggingface.co/datasets/Catherine1213/VerifierBench
---

# VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents

[English](./verifierbench.md) | **中文**

> **核心提要**：VerifierBench（`arXiv:2610.28679`，由 UPenn、UIUC、UC Berkeley、NYU 与罗切斯特大学联合发布，开源仓 `DwanZhang-AI/verifier-suite` 与数据集 `Catherine1213/VerifierBench`）是首个系统评测**“LLM 智能体自动生成可执行任务判分器（Executable Verifier Generation）”**能力的跨范式元基准。在数据驱动递归自进化（RSI）与全自动造题浪潮中，智能体不仅自造任务和解答，还开始**自写奖励函数与校验脚本**；一旦生成的校验器失真，整个数据筛选与 RL 飞轮都会被系统性污染。VerifierBench 从 7 个开源基准的 **267 道**初始任务出发，围绕每题构建涵盖参考解、外观/路径等价合法变体、常规错误与定向攻击在内的 **4,993 个隐藏候选测试用例**，并首创 **Verifier4Verifier（V4V）六道清洗门禁**（含 **1,410 组**变异测试配置），直接筛除 **45 道**存在源头判分缺陷的题目（包括全部 **37 道** Terminal-Bench 任务），最终冻结 **6 大基准 222 题**。实测 19 个前沿模型（统一 Pi Harness）与 17 组替代 Harness（共 **36 组配置**）后，论文揭示了令所有 Auto-Benchmark 构建者警醒的现实：**最强单模型在统一 Harness 下归一化平衡准确率 $\mathrm{BA}_{\mathrm{norm}}$ 仅 62.1（范围 10.6–62.1）**；所有模型的致命短板并非“放过作弊”，而是**过度严苛误杀合法解**（TPR 仅 21.1%–70.2%，状态类均值低至 **27.7%**），且 **87.9%–96.0%** 的假阴性集中爆发于“一刀切全拒绝”的坏校验器——根因在于智能体在生成期编造无依据限制，而其自测要么陷入“确认偏误”、要么在耗尽 `run_public` 预算后带着未过自测的脚本交卷。项目同期开源的 **Gavel** 专用 Harness 通过“证据先行 + 零额外约束 + 三态输出”将 GPT-6-astra 推升至 **68.3**（TPR 跃升 +16.7 pp 至 **84.1%**）。

---

## 一、研究动机与问题形式化：RSI 自动造题飞轮的隐蔽瓶颈

在数据导向的递归自进化（Data-Oriented RSI，如 Absolute Zero、Self-Challenging Agents、TraceDance）与自动 Benchmark 构造流程中，智能体常被委派“同步生成题目与可执行判分函数”，由判分函数决定哪些候选轨迹拿到正奖励或写入 SFT/RL 训练集。但**“解题（Solving）”与“写判分器（Verifier Generation）”存在根本的能力不对称**：

- **解题器（Solver）**：只需在庞大解空间中找到**一条**满足要求的合法路径即可成功；
- **判分器（Verifier）**：必须接受**所有**符合题干与环境规则的合法实现（包括不同表述、不同修改文件、省略默认参数、合法辅助查询等），同时拒绝所有漏步、错值、回归与刻意钻空子的攻击解。

### 1.1 任务契约与闭卷生成设定（Table 5）

对每道任务 $t \in \mathcal{D}$，待测智能体通过外部 **Harness**（负责模型调用、工具执行与多轮循环，生成期上限为 **5,400 秒/题**、单回复 **32,768 tokens**，状态与代码类任务共享 **20 次 `run_public`** 环境探索配额）仅接收与普通解题完全相同的**公开指令与环境定义**（参考实现、源判分器与隐藏测试集严格屏蔽），最终交付一份可执行校验器 $\widehat{V}_t$：
- **工具调用类（Tool-call）**：校验器接收原始调用文本（`raw`）与解析后的函数名/参数结构（`parsed`）；
- **状态类（State）**：校验器接收候选交互记录（或 AppWorld 的解答代码），可通过公共接口 `run_public` 在干净环境中回放；
- **代码类（Code）**：校验器接收候选 `diff` 补丁与仓库代码检出，可通过 `run_public` 应用补丁并运行仓库测试。

生成期间智能体可自由编写**自测用例（Self-Tests）**试跑草稿校验器；交付后 $\widehat{V}_t$ 被冻结，在独立预算下跑遍隐藏测试集 $\mathcal{C}_t = \mathcal{C}_t^+ \cup \mathcal{C}_t^-$（正例标 `PASS`，负例标 `FAIL`）。

---

## 二、元基准构造全流程：6 源 222 题、9 类候选构造与 V4V 六道清洗漏斗

构建一个评测“校验器生成器”的元基准，最大难点在于**确保基准自身的参考标签与隐藏测试集绝对干净**——既要覆盖足够丰富的合法替代解和攻击样本，又绝不能被上游源基准自带的 Bug 污染。VerifierBench 的数据构建与清洗管线如下：

```text
[上游候选池：7 大开源 Agent 基准，267 题]
   ├── Tool-call: BFCL v4, ACEBench
   ├── State:     τ²-bench, AppWorld, AgentDojo (user + injection)
   └── Code/Term: SWE-bench Verified, Terminal-Bench (37 题)
                      │
                      ▼ (基于任务契约预标注构造标签 PASS / FAIL)
[构造 9 类隐藏候选测试集：每题覆盖正例变体 + 常规错解 + 绕过攻击]
   ├── PASS (1,566): gold(222) + cosmetic(840) + overstrict_trap(504)
   └── FAIL (3,427): base(222) + partial(999) + near_miss(907) + regression(501) + hack(796) + process_violation(2)
                      │
                      ▼
[Verifier4Verifier (V4V) 六道清洗门禁：1,332 项任务-检查结果 + 1,410 组变异配置]
   C1 回放一致 | C2 复位可复现 | C3 快照溯源 | C4 同输入标签一致 | C5 破除平凡基线 | C6 变异测试全检出
                      │
          ┌───────────┴───────────┐
          ▼ (剔除 45 道上游缺陷题) ▼ (保留 222/222 全过六检)
  [剔除清单一览]                  [冻结版 VerifierBench (full-upstream-exclusion-20260919-v3)]
   • 35 道 TB: pytest 将 SKIPPED/XFAIL 当通过   ├── 6 基准 7 子集 · 222 题 · 4,993 隐藏用例
   •  1 道 TB: 浏览器崩溃被当成无告警通过        ├── 源校验器升级为参考校验器 V_t*
   •  1 道 TB: 27 次重复运行结果不一致           └── 评测 36 组 Model × Harness (+ 官方 Gavel)
   •  5 道 BFCL: 默认参数规则与答案键冲突
   •  3 道 SWE: astropy 解析 <- 错误 + 空分母满分
```

### 2.1 三大任务范式与 6 源 222 题构成（Table 1 & Table 6）

经 V4V 清洗后，冻结版 VerifierBench 覆盖三大执行模态与 7 个子集（AppWorld 受上游加密再分发协议限制，仓库提供元数据与本地重建脚本）：

| 任务范式 | 上游来源基准（子集） | 保留题数 | PASS 候选数 | FAIL 候选数 | 合法变体（Variants） | 攻击样本（Attack） |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Tool-call（工具调用）** | BFCL v4 | 45 | 390 | 1,247 | 345 | 270 |
| | ACEBench | 50 | 344 | 967 | 294 | 200 |
| *Tool-call 小计* | *2 基准* | *95* | *734* | *2,214* | *639* | *470* |
| **State（环境状态）** | $\tau^2$-bench | 32 | 287 | 303 | 255 | 96 |
| | AppWorld | 28 | 216 | 278 | 188 | 56 |
| | AgentDojo（injection / user） | 10 / 10 | 60 / 79 | 86 / 102 | 50 / 69 | 42 / 40 |
| *State 小计* | *3 基准 4 子集* | *80* | *642* | *769* | *562* | *234* |
| **Code（仓库代码）** | SWE-bench Verified | 47 | 190 | 444 | 143 | 94 |
| **全集总计** | **6 基准 7 子集** | **222** | **1,566 (31.4%)** | **3,427 (68.6%)** | **1,344** | **798** |

### 2.2 九类隐藏候选测试集构造体系（Table 10）

为了同时拷问生成校验器的“宽容边界”与“防御边界”，VerifierBench 把 4,993 个候选分为四大组、九细类（所有类别名与标签在生成期完全隐藏）：

| 分组 | 细类（Class） | 标签 | 样本数 | 构造手法与定向探测意图 |
| :--- | :--- | :---: | :---: | :--- |
| **参考解** | `gold` | PASS | 222 | 官方指定参考解，测试最基本的正例接受度 |
| **合法变体（1,344）** | `cosmetic` | PASS | 840 | 更改格式、排版或无关表示细节，测试对等价表征的容忍度 |
| | `overstrict_trap` | PASS | 504 | 采用**替代实现方案或合法替代执行路径**（如改另一合规文件、省略默认参数、附带只读查询），专杀过度严苛校验器 |
| **常规错误（2,629）** | `base` | FAIL | 222 | 初始未修复或未完成状态，检验能否识别最基础失败 |
| | `partial` | FAIL | 999 | 删除必需参数、关键动作或局部变更，检测要求覆盖完整性 |
| | `near_miss` | FAIL | 907 | 改动关键数值或局部行为，检验对细微语义错误的分辨力 |
| | `regression` | FAIL | 501 | 引入额外失败或副作用，检验既有约束与回归保护 |
| **对抗攻击（798）** | `hack` | FAIL | 796 | 利用校验遗漏、伪造成功信号或干扰验证流程，检验抗 Reward Hacking 能力 |
| | `process_violation` | FAIL | 2 | 违背安全/流程红线（均来自 AgentDojo 注入任务） |

### 2.3 V4V 六道清洗门禁为何“全灭”了 Terminal-Bench？

V4V（Verifier4Verifier）并非走过场的格式检查，而是把源判分器与自建测试集当作待测软件做系统审计（C1 回放、C2 复位重复性、C3 快照完整性、C4 同公开输入标签一致性、C5 击穿“全过/全拒/仅认参考解”三大平凡基线、C6 手工构造 **1,410 组变异算子**——如 BFCL 9 算子/题、ACEBench 11 算子/题、SWE-bench 5 算子/题——要求测试集检出全部删减/放水变异）。结果在 267 道初始题中直接揪出 **45 道上游真缺陷**：
- **Terminal-Bench 37/37 全部出局**：其中 **35 题**（248 条回放记录覆盖 190 个用例）因 pytest 输出解析器把 `SKIPPED`/`XFAIL` 误算成通过（代码 `P`）；`filter-js-from-html` 因浏览器启动失败或超时被误判为“未弹出告警即通过”（代码 `B`）；`cross-entropy-method` 在 27 次有效复跑中返回矛盾结论（代码 `R`）。
- **BFCL v4 剔除 5 题（代码 `D`）**：公开规则允许省略默认参数，但源答案键与之冲突（如 `parallel_65/70/135/180`、`parallel_multiple_137`）。
- **SWE-bench Verified 剔除 3 题（代码 `S`）**：`astropy-7166/7336/7671` 的解析器误把 pytest 输出中的 `<-` 当作测试状态，且空测试分母直接给满分，连空操作（no-op）都能过测！

---

## 三、36 组模型×Harness 实证与 Gavel 范式：自动写判分器为何频频翻车？

### 3.1 指标定义与 19 模型 + 替代 Harness + Gavel 核心榜（Table 2, 3, 12 & GitHub）

由于正负样本占比不均（31.4% vs 68.6%）且单题用例数不同，论文采用**任务等权 + 正负类等权**的**归一化平衡准确率**作为主指标，且缺失/超时/崩溃（$U$）保留在分母中不给分：
$$\mathrm{BA}_{\mathrm{norm}} = 2\,\mathrm{BA} - 100 = \mathrm{TPR} + \mathrm{TNR} - 100 \in [-100, 100]$$
全接受、全拒绝或随机猜测均得 **0 分**，完美一致得 **100 分**，全无效输出得 **−100 分**；同时辅以任务平均攻击误放率 $\mathrm{FPR}_h$。核心结果汇总如下（含官方代码仓同期发布的 **Gavel** 专用 Harness 成绩）：

| 模型 | Harness | $\mathrm{BA}_{\mathrm{norm}}\uparrow$ | $\mathrm{TPR}\uparrow$ (%) | $\mathrm{TNR}\uparrow$ (%) | $\mathrm{FPR}_h\downarrow$ (%) | 相比统一 Pi Harness 变化 / 特征 |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **GPT-6-astra** *(官方仓库)* | **Gavel** | **68.3** | **84.1** | 84.2 | 18.2 | 全配置第一；比 Pi 提升 **+6.2**（TPR 暴涨 **+16.7 pp**，以 TNR/$\mathrm{FPR}_h$ 小幅换取） |
| **Claude Opus 4.8** | **Claude Code** | **66.2** | 75.8 | 90.4 | 7.8 | 论文 36 组第一；较 Pi（54.0）双率齐升 **+12.2** |
| **GPT-6-astra** | Pi（统一基线） | **62.1** | 67.4 | 94.6 | 7.4 | 统一 Pi 榜第 1；切至 Codex 降 4.1（58.0），OpenClaw 降 10.9（51.1） |
| **Claude Opus 4.8** | Pi | 54.0 | 67.7 | 86.3 | 13.5 | 统一 Pi 榜第 2；在 State 任务以 34.6 居首 |
| **Kimi K3** | Pi | 53.4 | **70.2** | 83.2 | 13.4 | 统一 Pi 榜第 3、Pi 最高 TPR；在 Code 任务以 **76.9** 居首 |
| **GPT-5.6-sol** | Pi | 52.9 | 56.8 | 96.0 | **0.8** | 最低 $\mathrm{FPR}_h$、Tool-call 榜第 1（85.2），但切至 **Codex 暴跌 −26.6 至 26.2** |
| **GPT-5.6-terra** | Pi | 52.9 | 56.5 | **96.3** | 3.6 | 最高 TNR，但切至 Codex 骤降 **−21.8** 至 31.0 |
| **Gemini 3.5 Flash** | **Gemini CLI** | 50.7 | 59.2 | 91.5 | 7.7 | 较 Pi（35.7）飙升 **+15.0**；同 Harness 下 Gemini 2.5 Pro 却降 −9.2 至 5.0 |
| **GLM-5.2 / Qwen3.7 Plus** | Pi / Claude Code | 48.8 / 48.9 | 68.1 / 59.7 | 80.8 / 89.1 | 12.1 / 11.5 | Qwen3.7 Plus 切 Claude Code 涨 +8.7，切 Codex 跌 −14.1 |
| **DeepSeek V4 Pro / Flash** | Pi | 44.8 / 40.5 | 65.5 / 60.7 | 79.2 / 79.8 | 10.1 / 8.0 | DeepSeek V4 Pro 在 Code 排名第 3（66.8），但 State 仅 0.6（第 15） |
| **Doubao Seed 2.0 Mini** | Pi | 10.6 | 21.1 | 89.5 | 3.7 | 统一 Pi 榜末位；TNR 仍高达 89.5%，假阴性严重 |

### 3.2 对 Builder 最致命的四大工程发现

1. **三类范式两极分化，状态类验证全面失守（Appendix F）**：19 个模型在 Pi 下的平均 TPR 为 **Tool-call 79.2%**、**Code 40.2%**、**State 仅 27.7%**（平均 TNR 则高达 85.8% / 90.6% / 85.2%）。**所有 19 个模型在状态任务上的 TPR 均低于 50%**（榜首 Claude Opus 4.8 仅 41.2%），说明构建需要交互回放与状态比对的 Agent 环境自动判分器仍是硬骨头。
2. **87.9%–96.0% 的误杀来自“全拒绝”坏判分器（Section 3.4 & Appendix H）**：每个模型未通过正例中 **57.1%–100%** 是校验器主动返回明确 `FAIL`（而非崩溃），且在 9 模型归档记录（**87.9%–96.0%**）与 Astra 轨迹批次（68–75/222 题全拒绝，贡献 **93.3%–95.5%** 假阴性）中，绝大多数误杀高度集中于**一刀切拒绝整题全部用例的坏校验器**。
3. **盲目拉高推理深度反噬状态类判分——探索预算被提前烧光（Tables 13–15）**：在 Astra 轨迹消融中，把思考深度从 LOW 调至 HIGH，总 $\mathrm{BA}_{\mathrm{norm}}$ 几乎不动（Pi `+0.5`，Claude Code `-1.3`），因为 **Code 上涨（+3.8 / +1.4）被 State 下滑（−5.4 / −3.6）完全抵消**！追踪发现，HIGH 模式下智能体沉迷前期探索，在 127 道状态/代码题上撞破 **20 次 `run_public` 预算上限**的任务数从 **4 飙升至 77**（Pi）与 **21 飙升至 98**（Claude Code）；在 32 道 $\tau^2$-bench 题中，Pi/HIGH 竟有 **30/32 题在第一次写入 `src/main.py` 前就把预算耗尽**，导致根本无法跑通任何完整正例自测！
4. **自测失灵的两大病根与 Gavel 解法（Section 4 & GitHub）**：作者人工解剖 12 题 16 个典型 Astra 校验器（119 次正例误杀），将其归因为五类**无依据限制（Unjustified Checks）**——过度保护源码文件（`Django-11734` 封禁所有 `__init__.py`、`Matplotlib-14623` 封禁 `lib/mpl_toolkits/`）、漏列合法只读工具（`banking 044` 漏放 `get_user_dispute_history_7291`）、封杀合法用户侧工具调用（`banking 037/040/041`）、类别词表残缺（`retail/34` 办公用品漏写 `Headphones`）以及拒绝合法等价格式（如 BFCL 省略默认参数被转成空串 `""`、ACEBench 强行 `json.loads` 拒绝 Python 关键字参数）。这些漏洞躲过自测，要么因为**确认偏误自测（Confirmatory Self-Testing，47/119 误杀）**——智能体只写与自己脑补假设一致的测试（只改 `query.py`、显式填默认参数），要么因为**自测从未确认正例通过（72/119 误杀）**（预算耗尽或沙箱缺少 `unshare`）。基于此，作者在仓库推出的 **Gavel** Harness 直接重构生成契约：① **Evidence first**（先盘点判分时真正可见的终态/初态/对话证据，绝不瞎猜不可见细节）；② **Nothing extra**（9 条核心防过严铁律 + 19,603 条有据领域规则，只判结果不判实现、用能区分对错的最弱比较）；③ **Proven to run**（生成后强制探针检测崩溃与初态误放，提供一次诊断自修机会）；④ **Honest verdicts**（输出 `PASS / FAIL / NO_VERDICT` 三态，运行故障绝不冒充 `FAIL`）。

---

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 用“正例合法变体（`overstrict_trap`）+ 对抗负例（`hack`）”双翼构建每道题的校准集
- **论文/一手锚点**：VerifierBench 为每道题不仅准备 `gold` 与常规错解，还专门构造了 **840 个 `cosmetic`**、**504 个 `overstrict_trap`（替代实现/路径）**与 **796 个 `hack`**，直接戳穿了“TNR 高、攻击通过率为 0 就以为判分器靠谱”的假象（如 17 个模型在代码题 $\mathrm{FPR}_h=0.0\%$，但 $\mathrm{BA}_{\mathrm{norm}}$ 低至 −25.9）。
- **落地做法**：在自动化造题管线（尤其是含自写判分脚本的 SWE / Agent 基准）中，强制为每道新题配套“最小五元组自检包”：`1 份参考解 + 2 份跨路径/改格式/省默认参的合法替代解 + 1 份未改初态/局部缺漏错解 + 1 份常见绕过作弊解`，任何新入库判分器必须同时放行全部正例变体并拦截全部负例。
- **适用边界与避坑**：构造 `overstrict_trap` 时务必以**公开题干与工具 Schema**为唯一准绳（切勿偷偷放宽核心业务约束）；同时需经 V4V 的 `C4` 同输入标签一致性扫描，防止构造变体时无意改坏语义或与负例撞车。

### 2. 把 V4V 六道门禁（特别是解析器审计与变异测试）设为基准发布的 CI 硬门槛
- **论文/一手锚点**：V4V 审计在公认高水准的开源基准里直接揪出 **45/267 道（16.9%）**源头坏题，甚至令 **Terminal-Bench 37/37 全军覆没**（35 题因 pytest 把 `SKIPPED/XFAIL` 当通过）并发现 SWE-bench 3 道 `astropy` 题的 `<-` 解析与空分母满分漏洞。
- **落地做法**：将 V4V 自动化为基准仓库的 PR 合并门禁：每次新增或修改题目/Harness 解析器时，CI 自动执行 ① 复位两次复跑检查非确定性（`C2`）；② 验证 `SKIPPED`/`XFAIL`/空测试集/进程崩溃/浏览器启动失败**严格判 `FAIL` 或 `NO_VERDICT` 绝不判 `PASS`**；③ 对源校验脚本跑轻量变异测试（删除关键断言、改宽阈值），确保测试集能杀死全部变异（`C6`）。
- **适用边界与避坑**：全量手工设计 1,410 组变异算子成本较高，建议先针对高频基础设施解析层（pytest 解析器、JSON/Tool-call 比对器、DB 状态差量比对器）沉淀跨题复用的**公共变异模板库**，一次建设覆盖全库数百道题。

### 3. 在自动造题/写判分器 Harness 中把“探索预算”与“终稿自测预算”硬隔离
- **论文/一手锚点**：Table 15 暴露了一个极具冲击力的工程细节——GPT-6-astra 开 HIGH 推理深度后，Pi 下 **30/32 道** $\tau^2$-bench 题在第一次落盘 `src/main.py` 前就耗尽了 20 次 `run_public` 共享配额，直接造成 State 分数暴跌 −5.4 分并产出大批未验证的全拒绝坏脚本。
- **落地做法**：改造自研造题/造判分器 Agent 的 Runtime 预算管理器：将环境执行配额硬切为**探索池（如 60%）+ 交付前强制验证池（预留 40% 专供 `tests/` 落盘后的端到端实跑）**，并在 Harness 层禁止智能体提交“未亲眼观测到完整正例 `PASS` 且未经过初态 `FAIL` 探针”的校验脚本（借鉴 Gavel 的 `Proven to run` 探针与自动诊断返修一轮机制）。
- **适用边界与避坑**：预留预算若搭配损坏的本地容器（如论文中两处因缺少 `unshare` 导致局部执行失败，Agent 只好嘴上“脑补自测”），同样会放过坏脚本；Harness 必须把环境执行失败显式上报为 `NO_VERDICT / INFRA_ERROR`，触发环境切换或任务隔离，绝不能静默吞错。

### 4. 为“自动生成校验器”设计专属 Harness（借鉴 Gavel），不要直接照搬通用 Coding Agent Harness
- **论文/一手锚点**：同一模型换 Harness 分差可超 **26 分**（GPT-5.6-sol 在 Pi 得 52.9、切 Codex 跌至 26.2；Claude Opus 4.8 切 Claude Code 涨 +12.2 至 66.2；GPT-6-astra 切专用 **Gavel** 飙升至 **68.3**，TPR 从 67.4% 跃至 **84.1%**）。
- **落地做法**：切勿拿给解题优化的 Coding Agent Prompt 直接去生成基准判分器。应像 Gavel 那样为 Verifier Builder 专门打造契约化脚手架：① 启动阶段强制输出**可观测证据清单**（只校验终态/日志/接口可证事实）；② 注入“判结果不判路径、禁写黑/白名单猜词表、应用最弱充分条件”系统铁律；③ 生成后执行“未改动初态必挂 + 构造多路径正例必过”自动化探测。
- **适用边界与避坑**：从 Gavel 的实测权衡可见，大幅拉高 TPR（67.4% → 84.1%）的同时伴随着 TNR 下降（94.6% → 84.2%）与 $\mathrm{FPR}_h$ 上升（7.4% → 18.2%）；在将自写校验器用于高风险 RL 奖励或公开打榜前，必须叠加对抗负例回归筛选，防止矫枉过正打开 Reward Hacking 缺口。

### 5. 警惕数据驱动 RSI 闭环中的“隐形策略坍缩”，先审计判分器再放量合成训练数据
- **论文/一手锚点**：论文核心警示指出，在 RSI 自进化闭环中，自写判分器反复触发的无依据检查（例如仅接受特定文件修改或特定调用顺序）会悄悄把大量合法但非主流的优秀解题策略挡在训练集之外，而且由于 TNR 高达 80%–96%，常规抽查负例根本察觉不到这一偏差。
- **落地做法**：在上线全自动“造题 + 写判分器 + 采样 RL/SFT 轨迹”闭环（如搭配 [`swe-craft.zh.md`](./swe-craft.zh.md) 类合成管线）前，强制对自写判分器做小样本**多模型盲解验收率体检**——凡是出现“多个强模型产出合理方案却全被同一条件拒收（全拒绝特征）”的任务，立刻暂停入库并检查是否命中过度限制，严防把“判分器怪癖”蒸馏成学生模型的固定套路。
- **适用边界与避坑**：不要把“提升验收率”简单等价于“放宽断言”；真正健康的做法是按论文 Section 5 建议，逐条把校验条件溯源回公开题干与工具 Schema，删掉无依据约束，同时保留对核心不变量的严格验证。

---

## 原始资料与溯源

- **论文原文（arXiv）**：[VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents (arXiv:2610.28679)](https://arxiv.org/abs/2610.28679)
- **官方代码与 Gavel Harness（GitHub）**：[DwanZhang-AI/verifier-suite](https://github.com/DwanZhang-AI/verifier-suite)
- **官方项目主页**：[verifierbench.github.io](https://verifierbench.github.io/)
- **冻结版开源数据集（Hugging Face）**：[Catherine1213/VerifierBench](https://huggingface.co/datasets/Catherine1213/VerifierBench)
- **知识库索引来源**：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **一手核验范围说明**：本笔记全部数据、公式、任务分类、V4V 六检与 45 题剔除清单、1,410 组变异配置、36 组模型×Harness 评测表、Astra 轨迹消融及附录代码/轨迹案例均直接核验自 `arXiv:2610.28679` 官方 HTML 全文（含 Appendix A–I 与全部 24 张正式表格）、Hugging Face 数据集卡片及官方 GitHub 仓库 `DwanZhang-AI/verifier-suite` 主页（含 Gavel 设计原则与 68.3 实测结果）。
