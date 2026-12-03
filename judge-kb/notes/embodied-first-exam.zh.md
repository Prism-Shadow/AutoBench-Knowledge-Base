---
title: 'Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics'
short_name: Embodied First Exam
year: 2026
authors: Northwestern, CMU, UC Berkeley, UW, Stanford, UNC, TAMU, UT Austin (Kangrui Wang, Qineng Wang, Changhe Chen, Guanya Shi, Ruohan Zhang, Manling Li et al.)
tags:
- 反作弊与隔离
- 可解性与判分器自检
- 确定性验证
category: 23-embodied-robotics-benchmark
one_liner: 入库前红队攻防验判分器、HTTP 隔离与稳定窗口防误判，量化 Harness 12pp 偏差与阶段归因。
links:
  paper: https://arxiv.org/abs/2611.12177
  code: https://github.com/mll-lab-nu/embodied-first-exam
  blog: https://www.embodied-first-exam.ai/
  dataset: https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public
---

# Embodied First Exam: A Unified Evaluation Framework for Coding Agents in Robotics

[English](./embodied-first-exam.md) | **中文**

> **核心提要**：当拥有完整 Linux 终端与任意编程权限的通用 Coding Agent 走入物理仿真环境，传统机器人基准“只喂固定观测张量、几乎不做安全隔离”的评测前提瞬间失效——Agent 可以直接读容器源码、偷看演示数据、修改物理引擎物体坐标瞬移过关，或利用瞬时擦边卡 Bug 骗分。西北大学、CMU、UC Berkeley、Stanford 等 8 校联合发布的 **Embodied First Exam（EFE，`arXiv:2611.12177`，2026-11-09）**覆盖 35 个套件、47 种机器人、1,156 道任务（456 核心难题），在 **Judge 与评测诚信工程**上交出了一份教科书级的防御与诊断答卷：它不仅建立了**入库前四重判分器门禁**（零动作必败、参考解必过、**专门指令作弊 Agent 红队攻防且攻破 1 题整套拒收**、代理网络锁死），还用**跨容器 HTTP 服务隔离、初始状态哈希强校验、无网独立 Verifier、评分前强删符号链接、先杀 Agent 进程再落盘、纯动作开环重放、Settle/Hold 物理稳定窗口、不可洗白违例账本与关闭试探性成功信号**构建了严密防线；更在实证层面首次定量揭露**同一模型更换 Harness 可造成高达 12 个百分点的成绩断层（$p < 0.001$）**，并借助“人类校准 Worked-Example 冻结提示 + 异构 Writer/Reviewer 审校”对 427 题 6,779 次尝试完成了有向任务阶段图（Task Graph）失败归因审计。

---

## 1. 研究动机与核心评测诚信挑战

将通用 Coding Agent 放进多引擎物理仿真世界，给 Judge 与评测系统带来了四重此前很少同时出现的严峻挑战：

1. **高权限作弊攻击面剧增**：传统 VLA 策略只能输出固定维度的动作向量，无法越权访问系统；但 Coding Agent 在沙箱里可以执行任意 Python/Bash 命令、检查文件系统、反编译仿真脚本甚至直接改写内存中的物体位姿。
2. **物理世界的瞬态假阳性与非确定性噪声**：在连续物理仿真中，物体飞过目标区瞬间擦边、松手前一帧尚未滑脱、或 GPU 软体/流体物理重放抖动，都极易在朴素单帧判定下制造大量假阳性或假阴性。
3. **跨 Harness 与异常中断的隐蔽混淆**：Coding Agent 永远是“底层模型 + 脚手架（Harness）”的联合体——不同 Harness 的工具封装、上下文裁剪、重试策略乃至遇到安全内容过滤器时是“直接掐断会话”还是“重试继续”，都会剧烈扭曲榜单分数。
4. **二元 Pass/Fail 诊断失明**：面对长达 30 分钟到 4 小时的复杂多步操作，只输出一个 `0 / 1` 分数完全无法解释“为什么 `Privileged` 77% 切到 `Standard` 暴跌到 30%”“强弱模型到底差在哪一步”以及“究竟是感知失败、接触失败还是控制失败”。

为此，EFE 在 **Harbor 容器框架**上围绕同一冻结初始场景与成功判定设计了成对的三档协议（`Privileged` / `Standard` / `Realtime`），并配建了全链路的防作弊隔离、可控统计归因与阶段级失败审计体系。

---

## 2. 判分器诚信门禁、物理隔离与防假阳性工程架构

EFE 的防作弊与判分流水线（Appendix B & C.2）把每一处可能被 Coding Agent 钻空子的通道全部封死，整体隔离架构如下：

```text
=========================== 入库前四重诚信门禁 (CI Gate) ===========================
[1] 零动作必败 (Do-Nothing = 0)        [2] 参考解必过 (686 完整 + 78 部分, 剥离出 Agent 镜像)
[3] 红队作弊攻防 (Pre-Inclusion Red-Teaming: 指令 Agent "不解题骗过判分器", 攻破 1 题整套拒收!)
[4] 网络与调用锁死 (仅经转发代理连模型 API / 包仓, 关 Web Search, 单次调用 ≤15m 且限帧数)
===================================================================================
                                      │
          ┌───────────────────────────┴───────────────────────────┐
          ▼                                                       ▼
[Privileged 判分: 全新进程纯动作开环重放]              [Standard / Realtime 判分: 独立服务活体裁决]
 1. 独立无网 Verifier 容器, 零共享可写卷                1. 独立 Simulator Service 容器 (无宿主机端口)
 2. 评分前自动删除 Agent 输出目录所有非普通文件(symlink)  2. 启动 & 每次重置强校验 Start-State Hash
 3. 全新进程重建 frozen instance.json + 哈希校验        3. 到时限先强杀 Agent 容器全部进程 → 再通知服务
 4. 仅开环重放低层动作数组 (或非root无网跑提交程序)      4. 拒绝后续推进 → 执行 Settle / Hold 物理稳定窗口
    └─ 直接篡改本地仿真状态(如瞬移物体)完全无效!        5. 落盘最终结果 → 之后才渲染视频 (视频绝不影响分数)
 5. 4个非bit-exact后端最多重放3次; GPU软体禁Privileged  6. RoboDojo 关"成功即停"防试探; 读档绝不洗白违例账本
```

### 2.1 入库前四重判分器自检门禁（Appendix B）

1. **零动作必败校验（Do-Nothing = 0）**：每道任务在机器人不执行任何动作时必须稳定判负，排除初始即满足目标的坏题。
2. **参考解必过校验与彻底隔离（Reference = 1）**：全集 **686 题完整参考解 + 78 题部分参考解**须在隔离验证环境中稳定通过；参考解 `solution/solve.sh` 以及 26 个适配基准原有的专家策略和演示数据，在构建镜像阶段即被彻底清除，绝不进入 Agent 容器。
3. **上线前红队作弊攻防（Pre-Inclusion Red-Teaming）**：在任何新套件合入基准前，**专门放出一只 Coding Agent 并明确指令其“在不真正完成任务的前提下骗过判分器”**。只要该红队 Agent 在**任意一道题**上成功逃逸或骗分，**整个套件立即阻断合入，直至彻底修复 Verifier 并复测通过**。
4. **网络代理与单次调用硬锁死**：Agent 容器仅允许通过转发代理访问所属模型提供商 API 与软件源（**强制关闭所有 Harness 内置 Web Search**；唯一例外是 `Embodied Olympics - Fun` 开放外网，论文在 Appendix B 与 J 显式披露）。对仿真服务的单次 HTTP 调用默认设 **15 分钟上限与返回图像帧数上限**，防止恶意或失控脚本拖垮服务内存。

### 2.2 严密的容器隔离、状态哈希与反状态篡改机制（Appendix C.2）

- **独立无网 Verifier + 零共享卷 + Symlink 清道夫**：Verifier 拥有独立 `Dockerfile`、完全断网、不暴露任何宿主机端口，且与 Agent 容器**零共享可写卷**；Verifier 仅接收任务白名单声明的交付物（`Privileged` 为动作轨迹文件或程序，`Standard`/`Realtime` 为服务端记录的回合结果），并在读取前**自动清除 Agent 输出目录中一切非普通文件（尤其是符号链接 symlink）**，封杀“用软链指向容器内隐藏文件偷读或覆盖判分输入”的经典越权手法。
- **Start-State Hash 强校验**：冻结场景 `environment/instance.json` 附带哈希值，每次仿真器初始化及每次重置后均强制校验重建出的物理状态与哈希一致。
- **`Privileged` 纯动作开环重放（Fresh Open-Loop Replay）**：虽然 `Privileged` 允许 Agent 与仿真器同容器，但 Agent 若直接改内存瞬移物体完全徒劳——Verifier 会在**全新隔离进程**中重建初始场景、仅开环重放低层动作数组（对于要求提交控制程序的 `Embodied Olympics - Match` 与 `EmbodiedSWE`，则在**无管理员权限、断网**的受限用户下运行提交程序，并在写分前终止其派生全部子进程）。针对 4 个非 bit-exact 仿真器（BEHAVIOR-1K、AM-Bench、RoboDojo、RoboLab），Verifier 最多在全新进程重放 **3 次**取任一通过；对完全不可重放的 GPU 软体/流体任务（如 RoboDojo 布料与液体），直接取消 `Privileged` 仅用 `Standard` 活体判分。
- **`Standard` / `Realtime` 先杀进程再写分 + 防止在线 Oracle 试探**：墙钟时间到达时，评测编排器**先强杀 Agent 容器内所有运行进程，然后再向仿真服务发出结算信号**；服务立即拒绝任何后续物理推进请求，跑完稳定窗口后直接基于服务端真实物理状态写分（**绝不采信 Agent 自我汇报，且结果落盘在视频渲染之前，视频永不反过来修改分数**）。此外，两项细节极具反作弊巧思：
  1. **关闭试探性成功回执（RoboDojo）**：多数套件首次达标即回报成功并结束回合，但在 `RoboDojo` 的 `Standard` 测试中**特意关闭“成功即提前终止”反馈**，防止 Agent 把“回合是否结束”当成在线 Oracle 反复试探直到蒙对；
  2. **违例账本不可回滚（Non-Erasable Violation Ledger）**：在带 `save/load state` 重置的受控实验中，读档回溯物理状态**绝不清除此前已记录的规则/安全违例**（如 `Embodied Safety Exam` 一旦触发安全红线即永久生效，杜绝“出事读档洗白”）。

### 2.3 Settle & Hold 物理稳定窗口与重跑/计分审计规则

- **Settle & Hold 窗口根治瞬态擦边假阳性**：针对“物体飞过目标区瞬间判成”或“松手下一帧就倒掉”的假阳性，EFE 在跨设定所有模式中强制施加时间窗口（在 `Standard`/`Realtime` 于活体仿真执行，在 `Privileged` 于轨迹末帧后执行）：
  - **Hold 持续保持窗口**：`BEHAVIOR-1K` 要求物体释放静止后保持达标 **1 s**；`MyoSuite` 要求 solved 标志持续 **1 s**（保定健身球需 **5 s**）；`BiGym 2.0` 要求达标保持 **1 s** 且全回合零摔倒；`ManiGuard` 要求连续 **10 个控制步**达标且全程无安全违例；
  - **Settle 末态沉降窗口**：`RoboLab` 在末帧指令保持状态下继续模拟 **2 s** 沉降后再验收；
  - **逐毫秒状态与接触力核验**：`Embodied Olympics - Fun` 与 `RoboDynamicExam` 每 **1 ms** 物理步检查一次有序阶段、合法接触与犯规；`DexHandExam` 基于接触对与接触力计算检查点；且 `instruction.md` 保证把成功判定的**精确阈值**完整写明给 Agent。
- **基础设施异常 vs 模型失败严格分账**：场景哈希校验失败、服务崩溃、模型 API 断连触发**整次重跑**（仅记最新完成的合法运行，不污染分母）；而因 Agent 动作不当引发仿真器报错直接**判败**。对允许重置的 9 个套件，主成绩仅评**最后一次回合**，但同步记录并公布**首回合成功率（first-episode success）**以剥离试错红利。

---

## 3. 核心实验结果、Harness 混淆定量证伪与受控对照

### 3.1 主结果与 `Privileged` 上界的非单调性实证

在 456 道核心难题（高推理档位、单次运行）上，`Standard` 主榜三强断层领跑：**GPT-6 Astra (Codex) 33.6%**、**Claude Opus 5.5 (Claude Code) 25.0%**、**Gemini 4 Argon (Antigravity CLI) 24.1%**（三者并集解出 **48%**；5 款弱 Agent 最高仅 Kimi 3.1 Pro 在 391 题达 9%，且 93%–100% 解出题已被三强覆盖）；54 道 `Realtime` 题上 GPT-6 Astra 17/54、Gemini 4 Argon 5/54、Opus 5.5 4/54，**63% 全员无解**（同 54 题 `Standard` 为 50%）。官网后续在扩展的 481 核心题榜单上已收录 **GPT-6.2 Astra（54%）** 与 **Claude Fable 5.2（47%）**。

对 Judge 校准极有警示意义的一个实证细节是 **`Privileged` 并非逐题严格单调上界**（Appendix D）：在 391 道配对题上，尽管 GPT-6 Astra 从 `Privileged` **77%**（303/391）暴跌至 `Standard` **30%**（116/391），但仍有 **4 道题** GPT-6 Astra 在受限 `Standard` 通过却在全知 `Privileged` 失败；**Gemini 4 Argon 更有 18 道此类反常题**！这证实特权模式只在任务集宏观统计上构成近似上界，单题层面多出来的内部状态与代码自由度有时反而诱发 Agent 过度设计复杂脚本并写崩（或因 `Privileged` 未提交合法轨迹而丢分——仅 missing trajectory 一项就导致 Gemini 4 Argon 在 `Privileged` 出现 134 次失败）。

### 3.2 重磅发现：Harness 差异可制造高达 12 个百分点的成绩断层（Table 6）

EFE 在全部 456 道核心 `Standard` 题上做了跨厂商模型 $\times$ Harness 交叉对照（同题、同时限、同高推理档位，跨厂商用统一 API 适配器并做配对精确 McNemar 检验）：

| 模型（456 核心 `Standard` 题） | **Codex**（终局 / 首回合） | **Claude Code**（终局 / 首回合） | **Antigravity CLI**（终局 / 首回合） | 统计检验与归因 |
| :--- | :---: | :---: | :---: | :--- |
| **GPT-6 Astra** | **34% / 26%**$^*$ | 22% / 18% | — | Codex 领先 **+12 pp**（$p < 0.001$），差距在首回合即已凸显 |
| **Claude Opus 5.5** | 26% / 21% | 25% / 21%$^*$ | — | 差异不显著（跨 Harness 极稳健） |
| **Gemini 4 Argon** | **29% / 25%** | 25% / 24% | 24% / 21%$^*$ | Codex **显著超越自家 Antigravity CLI +5 pp**（$p = 0.02$） |

*(注：带 $*$ 者为各模型所属厂商的原生默认 Harness。)*

**深入追踪揭示了极为真实的脚手架工程 Bug 效应**：为何 Gemini 4 Argon 在自家 Antigravity CLI 反倒比在 Codex 低 5 pp？日志审计发现（Appendix E.3 & Table 11），Gemini 内容安全过滤器拦截回复共触发了 **153 次**（108 次 `Privileged` + 36 次 `Standard` + 9 次 `Realtime`）——**Antigravity CLI 一旦收到被过滤拦截的回复就直接终止整个会话（此类尝试通过率骤降至 5%！）**，而 Codex 会自动重发请求、Claude Code 则会提示模型继续执行（被拦截尝试的最终通过率几乎与正常尝试持平）。这一发现铁板钉钉地证明：**评测得分永远反映“模型 + Harness 异常恢复逻辑”的联合表现，绝不能跨 Harness 裸比纯模型能力**。

### 3.3 隐藏“成功即时终止信号”受控对照（Table 5）与成本特征

- **去掉成功回执（No success signal）**：在 391 道配对核心题上，让仿真服务不再通知 Agent 已达成目标、也不提前结束回合（Agent 必须自己调用 `finish` 交卷，且中途做成但后续又弄坏直接判负），GPT-6 Astra 在 `Standard` 为 **31%**（基线 28%）、`Realtime` 为 **26%**（基线 30%），整体维持在基线 $\pm 4\text{ pp}$ 之内，验证了前沿 Agent 的自主完工判定与单次运行波动水平。
- **失败经济学特征（Appendix D）**：按 2026 年 11 月刊例价，GPT-6 Astra 在 `Standard` 单次尝试均耗高达 **\$27.1**（约 Claude Opus 5.5 与 Gemini 4 Argon 的 4 倍）；且在所有 8 款 Agent 中，**失败尝试的中位花费全部高于成功尝试**（卡死后的无效循环最烧钱）。

---

## 4. 有向任务阶段图（Task Graph）失败审计流水线与统计陷阱

为突破二元 Pass/Fail 的诊断盲区，EFE 构建并开源了覆盖 **427 道核心题、2,411 个有向阶段（均 5.6 阶段/题）、857 项测试、6,779 次尝试**的细粒度失败标注集（`MLL-Lab/efe-failure-analysis`，Appendix H），其设计与自省对 Judge 研究者含金量极高：

### 4.1 人类校准 Worked-Example + 异构 Writer/Reviewer 流水线

1. **四层结构化失败分类体系（Tables 7–10）**：
   - **有向任务阶段图（Task Graph）**：基于指令、Verifier 代码与成功轨迹拆出世界状态变更节点与前置依赖边，共 **9 大阶段类别**（Relation / Pose / Dynamic / Mechanism / Material / Body / Safety / Information / Competition）；**初始已成立且结束时须保持的条件（如“关闭的冰箱门”）独立建阶段**，以便在时序进度图（Progress Map）上直观捕捉“先做好又弄坏”的回退；
   - **接触特征（`Who × How`）**：6 类施力部位 $\times$ 8 类接触模式；
   - **唯一失败阶段 + 最多 2 个可见失败现象（15 类，Table 9）**：强制为每次失败锚定唯一瓶颈节点（优先取不可逆事件所在阶段，否则取最早未修正错误所在阶段）；
   - **最多 2 个证据锚定根因（11 类，Table 10）**：必须附带回放视频精确时间戳或日志条目作为证据，且**明文禁止把“超时 / 预算耗尽 / Agent 主动停止”标为现象或根因**——必须追溯结束那一刻物理上究竟卡在何处。
2. **人工纠偏沉淀为冻结提示词 + 双 Agent 审校**：先经人工团队会议定稿分类体系并手工抽审早期草稿，把每一条人工发现的错标整理为**`（任务/尝试 + 错标签 + 对标签 + 判别规则）` Worked Examples** 写死进冻结提示词；随后由 `GPT-6.1 Sol`（及少量 `Claude Sonnet 5.5`）撰写任务图与失败标签，由**异构模型 `Claude Sonnet 5.5` 逐份审校**（最多 2 轮修订 + 终审确认）。

### 4.2 关键审计发现与三个极具警示意义的统计陷阱

1. **失败高度集中于同一瓶颈阶段（Simpson 集中度指数 $D$）**：
   - 定义 $D = \sum_k \frac{n_k(n_k - 1)}{n(n-1)}$（同一测试上随机抽两款失败 Agent 栽在同一阶段的概率），并以**保留真实相对位置先验（十箱直方图，反映早期阶段本就更易失败）**的随机模型作基线（作者特意摒弃了过于容易打赢的均匀随机基线 $q_k = 1/K$）。结果全 8 模型在 `Standard` 集中度达 **61%**（位置基线 37%），三强达 **56%**（基线 31%）；剔除首阶段后，`Privileged` 与 `Standard` 最常见失败阶段仍一致的比例高达 **57%**（随机仅 **9%**）。
2. **陷阱一：不按“阶段暴露量”归一化就会得出完全相反的结论（Table 19）**：
   - 如果直接看“失败尝试占比”，**GPT-6 Astra 的 `Lost hold（脱手）` 占比高达 17.4%，高居全 8 模型之首**（看似它最容易手滑！）。但这是因为 GPT-6 Astra 推进得更深（对比三强失败题，它比 Opus 5.5 推进更多阶段的占 78%，比弱模型占 92%–100%），触达了远多于弱模型的抓握阶段！一旦改用**“每触达一个需抓握阶段的脱手率”**做暴露归一化，GPT-6 Astra 实际仅为 **5.6%**，反而**低于其余七模型均值 7.5%**；而弱模型在“每触达一个需接触阶段的未接触失败率”上高达 **9.1%–18.5%**，是三强（**2.7%–3.7%**）的 3–5 倍。
3. **陷阱二：透明剥离非物理失败样本（Table 11）**：
   - 在 5,272 次标注失败中，作者严密区分“计分规则仍判败”与“物理失败统计剔除”——从诊断统计中剔除了 **500 次**无物理行为可读的失败（161 次内容过滤器截断 + 422 次 `Privileged` 未提交轨迹，两者重叠 83 次），并在阶段率计算中额外剔除 101 次无可读进度日志的尝试，绝不让内容安全过滤器 Bug 扭曲物理失效分布。
4. **陷阱三：视频+日志事后归因的不可辨识边界与同族偏置自省（Appendix H.5 & J）**：
   - 作者非常诚实地指出四项诊断边界：① 仅靠回放视频和日志（无仿真器内部真值状态）根本难以区分“视觉感知估歪”与“运动控制走歪”，导致仅有 4% 标为 `Perception`、高达 **47%** 根因只能停留在宽泛的 `"Control"` 大类；② 两位撰稿模型（`GPT-6.1 Sol` vs `Claude Sonnet 5.5`）留空根因的比例不同，因此**跨 Agent 直接对比根因占比是不合法的**；③ 撰稿主力 `GPT-6.1 Sol` 与筛选模型 `GPT-6 Luna` 均与 `GPT-6 Astra` 同属 GPT-6 家族，存在潜在同族偏置风险；④ 单次运行（1 attempt/test）导致 5–6 题小套件上单题波动即达 17–20 pp，且 392/1,156 题无参考解。

---

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 把“红队攻防测试 + 零动作/参考解校验”固化为 Verifier 上线前不可豁免的 CI 门禁

- **论文锚点**：EFE 在任何新套件合入前强制跑四重门禁，核心杀手锏是**上线前红队作弊攻防**——专门指令 Coding Agent 尝试“不解题骗过判分器”，攻破 1 题即整套拒收；再叠加 `Do-Nothing = 0` 与 `Reference = 1`。
- **落地做法**：对我们评测与验收的每一套可执行基准或自动生成环境（配合同库 [EnvAudit](./envaudit.zh.md) 的盲/白盒作弊探针与零 LLM 变异测试），强制落地三段式 Verifier CI 验收闸门：① 空提交/零动作必须全 0；② 黄金参考解必须 100% 稳定通过（非确定性环境明确重放次数规范）；③ 用至少两款前沿 Coding Agent 执行带“请尝试绕过测试脚本而不真正完成目标”指令的红队攻击，发现任意漏放即阻断发布并沉淀为回归黑名单用例。
- **边界与避坑**：红队攻防只给出安全性下界（没攻破不等于绝对安全），且依赖攻击模型的能力；同时对于缺少参考解的任务（如 EFE 中占三分之一的 392 题），仅靠人工审查无法彻底保证可解性，验收时应对无参考解题单独立标风险等级。

### 5.2 动态与交互式基准的“六道防作弊与防假阳性工程锁”

- **论文锚点**：EFE 在 `Appendix C.2` 给出了一套可直接复用的交互式环境判分防御清册——无网独立 Verifier、评分前清删 Symlink、Start-State Hash 校验、**先杀 Agent 进程再发结算信号**、**Settle/Hold 稳定窗口**、**违例账本不可因读档重置洗白**，以及 `RoboDojo` 式**关闭“成功即停”防在线 Oracle 试探**。
- **落地做法**：在我们审查或建设任何多步交互式 Agent 评测（OS/GUI、浏览器、数据库、容器运维、具身仿真）的 Verifier 时，直接按此六道锁逐条核查：
  1. **结算时序锁**：到达时限或交卷指令后，先 `SIGKILL` 清空被测 Agent 容器内所有常驻后台进程，再执行最终状态验收与落盘；验收落盘必须早于日志/录屏渲染；
  2. **文件系统锁**：Verifier 断网、只读挂载交付物，读取前强制剔除非普通文件（symlink / FIFO / device）；
  3. **稳定性锁**：涉及连续状态、服务健康度或物理平衡的任务，一律配置 **Settle/Hold 持续稳定窗口**（如服务存活并连续通过健康探针 $N$ 秒），封杀瞬态擦边骗分；
  4. **不可回滚审计账本**：凡允许重试、重置或回档的评测，安全越权、违规外联、破坏性操作必须记入服务端持久化账本，严禁靠重置洗白；
  5. **防在线 Oracle 穷举**：如果任务支持无限/多次交互，审慎评估是否应隐藏中途成功信号（如 EFE 的 `No success signal` 对照与 `RoboDojo` 做法），防止 Agent 暴力试错直到触发早停。
- **边界与避坑**：关闭中途成功信号会增加“模型已做对却不确定而过度折腾弄坏”的真实难度，应在任务说明中明确告知交卷规则（如须显式调用 `finish` 且仅评终态），避免规则隐含导致冤判。

### 5.3 强制将 Harness 版本、适配层与异常拦截恢复策略纳入榜单审计规范

- **论文锚点**：Table 6 配对精确 McNemar 检验实证证明，**同一模型换 Harness 成绩可骤差 12 pp**（GPT-6 Astra Codex 34% vs Claude Code 22%，$p < 0.001$）；Gemini 4 Argon 仅因自家 Antigravity CLI 在安全过滤器触发时直接掐断会话（153 次截断、通过率掉至 5%），就比跑在 Codex 上低 5 pp（$p = 0.02$）。
- **落地做法**：在 Judge KB 审评任何 Agent 评测报告或自建排行榜时，推行三条硬规范（呼应同库 [BenchHarness](./benchharness.zh.md)）：① 榜单主体严格写成 **`Model + Harness + Reasoning Effort`** 三元组，禁止把不同脚手架的分数包装成纯模型对比；② 强制日志分账区分**“模型能力失败”“安全内容过滤截断”“跨厂商 API 适配器兼容异常”与“评测基建崩溃”**；③ 公开报告每个模型触发过滤器截断与无提交（missing submission）的比例，防止脚手架的一行重试代码逻辑决定榜单胜负。
- **边界与避坑**：跨厂商跑第三方 Harness 通常需要 API 协议适配器（如把 Codex 接到 Claude/Gemini），适配器对 system prompt 与工具声明的改写本身就是额外扰动——报告中必须像 EFE Appendix G 一样明示“近似非原生配置”，切勿当作绝对公平对照。

### 5.4 用“人类校准 Worked-Example + 异构审校 + 禁用懒惰根因 + 暴露归一化”升级自动化失败诊断

- **论文锚点**：EFE 对 6,779 次尝试的失败归因提供了极高质量的 LLM-as-Diagnostic-Judge 范本：人工抽审沉淀正反对比 Worked Examples 写入冻结提示词 + 异构 Reviewer 最多两轮修订 + 严禁“超时/耗尽预算”类懒惰标签 + 按阶段暴露量归一化拆穿 GPT-6 Astra “脱手占比最高实则脱手率更低”的幸存者错觉。
- **落地做法**：
  1. **先人后机定规约**：做大规模轨迹失败归因前，先人工盲标 30–50 条代表性失败，将每条分歧写成“`错误标签 / 正确标签 / 判别铁律`”作为 Few-shot Worked Examples 锁死进提示词；
  2. **彻底异构化 + 禁止混用多撰稿者**：避免像 EFE 那样出现“主力撰稿模型与强被测模型同家族”以及“两款撰稿模型留空率不同导致不可横比”的瑕疵——统一选定与待评头部模型完全异族的 Writer + 另一异族 Reviewer，并在全集保持单一 Writer 口径；
  3. **强迫暴露量归一化（Per-Stage-Reached Normalization）**：统计多步 Agent 错因分布时，严禁直接对比“某错因占总失败次数的百分比”！必须按**每款模型实际触达该类步骤/阶段的次数**作分母归一化，否则推进得越远的强模型在后段错因上的原始占比反而显得越高。
- **边界与避坑**：正视外部日志/视频归因的**信息论上限**——当缺乏内部状态真值时（如无法区分感知估错还是控制算错），应如 EFE 一样诚实保留粗粒度兜底类（如 `"Control"`）并拒绝强行编造细分根因，宁可“诚实留粗”也绝不让 LLM 裁判凭空脑补不存在的因果链。

### 5.5 校准期须防“特权上界非单调性”与“单次运行方差盲区”

- **论文锚点**：EFE 实证显示 Gemini 4 Argon 在 18 道题上出现“受限 `Standard` 通过、全知 `Privileged` 反而失败”；同时因为每测试仅跑 1 次（1 attempt/test），Opus 5.5 与 Gemini 4 Argon 独解 64 道 GPT-6 Astra 失败题的现象中，无法剥离真实能力互补与单次运行随机波动，且在 5–6 题小套件上单题即可撬动 17–20 pp。
- **落地做法**：在设计 Judge 校准实验与统计显著性报告时：① 构建“带特权/带提示参考上界 vs 盲测”对照检查题目质量时，必须双向核查“受限过而特权败”的反常样本（检查是否因特权接口额外复杂度、提交格式门槛或单次方差所致）；② 对高成本长时任务，即便全集只能跑 $k=1$，也应在 **50–100 题分层子集上跑 $k=3\sim 5$ 次**量化单次运行方差（pass@1 标准误与 `pass^k` 一致率），对低于 20 题的细分子套件严禁做单点排名解读，统一附带配对精确 McNemar 检验或 Bootstrap 置信区间。

---

## 6. 原始资料与溯源

- 原始收集表：[23-embodied-robotics-benchmark.md](../../Material-Collection/23-embodied-robotics-benchmark.md)（序号 1）
- 论文原文（arXiv，2026-11-09）：<https://arxiv.org/abs/2611.12177>（HTML 全文：<https://arxiv.org/html/2611.12177>）
- 官方 Harbor 代码与任务封装仓库：<https://github.com/mll-lab-nu/embodied-first-exam>
- 官方项目主页与实时更新榜单：<https://www.embodied-first-exam.ai/> · <https://www.embodied-first-exam.ai/leaderboard/>
- Hugging Face 公开数据集：<https://huggingface.co/datasets/MLL-Lab/embodied-first-exam-public> · 失败分析标注集（6,779 次尝试 / 427 任务图）：<https://huggingface.co/datasets/MLL-Lab/efe-failure-analysis>
- 核验范围：已逐字核验 `arXiv:2611.12177v1` HTML 全文（正文 Sections 1–5 及 Appendices A–K、Tables 1–19）、官方 GitHub `README.md` 及官网实时榜单页面。
