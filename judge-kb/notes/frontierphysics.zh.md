---
title: 'FrontierPhysics: Evaluating Agents for End-to-End Physics Research'
short_name: FrontierPhysics
year: 2026
authors: BenchFlow, UC Berkeley, Caltech, Harvard, UW, Stanford et al. (Bingran You, Wenjun Ke, Ria Rosenauer, Bo Liu, Gerbrand Ceder, Hartmut Haeffner et al.)
tags:
- Judge 校准与对齐
- 开放域与交付物评审
- Rubric 设计
category: 15-math-physics-benchmark
one_liner: 结合确定性检验与沙箱 Agent 裁判，以 168 次审计、33 篇原稿校准与双裁判 κ 量化自偏好。
links:
  paper: https://arxiv.org/abs/2611.06910
  code: https://github.com/benchflow-ai/benchflow
  blog: https://www.benchflow.ai/frontierphysics
---

# FrontierPhysics: Evaluating Agents for End-to-End Physics Research

[English](./frontierphysics.md) | **中文**

> **核心提要**：BenchFlow 与 26 家机构 42 位一线物理学家联合发布的端到端物理科研基准 **FrontierPhysics**（`arXiv:2611.06910`，2026-11-04，9 领域 56 题），在评测方法论与 Judge 校准上堪称迄今最完整的**“开放科学交付物高可信判分与事后审计教科书”**。其将**程序化确定性 Verifier**与受 [FrontierCode](./frontiercode-2.zh.md) 启发的 **Blocker / Non-Blocker 隔离沙箱 Agent-as-Judge** 深度耦合（评审 Agent 坐落于第二隔离沙箱，持终端工具核查完整执行轨迹、代码与 `paper.pdf`，堵死单次 LLM 读成品抓不出数据造假与循环自证的漏洞），更独创性地实施了**三阶判分器与裁判可靠性审计**：（1）**168 次 SOTA 轨迹专家双审**（精准揪出 9 例纯评测误判，将 GPT-6 Astra xhigh 真实通过率从 14.9% 校正至 20.2%，修题重评后收敛至 19.6%）；（2）**33 篇原作者本人论文/参考稿反测 Rubric 裁判**（加权均分 **96.2%**，同时诚实暴露 3 项过严 Blocker）；（3）**跨家族第二裁判重评消融**（实证 Claude Opus 5.5 评 GPT-6 Astra 时与默认裁判 GPT-5.6 Sol 高度一致，$\kappa=0.81$、48/53 同意，但**自评自家 Opus 5.5 时明显放水**，仅 Opus 判过 8 次 vs 仅 Sol 判过 1 次、$\kappa$ 骤降至 0.72）。此外还确立了**任务聚类 Bootstrap 置信区间 + 配对置换检验 + 严格 Slot 故障核算**的统计报告规范。

## 1. 研究动机与核心评测难题：为什么开放科研判分极易走向“两个极端”

端到端科学研究的自动评测必须同时回答两个本质不同却缺一不可的问题：
1. **结果对不对（Correctness）**：数值、模拟输出、标定参数和物理量是否在科学合理容差内与真实物理一致？
2. **过程与手稿可不可发表（Publishability & Integrity）**：Agent 是否真的基于输入做了严谨推导与文献调研、是否避开了循环自证与特例作弊、是否在 `paper.pdf` 中诚实严谨地呈现了方法、不确定度与局限、且无任何数据伪造或偷抄原论文行为？

若只用确定性数值检验，极易放过“凑巧蒙对数字、走了题目禁止的特例捷径、或论文论证胡扯”的伪科研（论文实证 **Gemini 4 Argon** 确定性通过率高达 31.5%，叠加科研质量 Blocker 后直接暴跌至 **8.3%**）；若只用传统单次 LLM-as-a-Judge 读最终 PDF，不仅无法核验代码是否造假、日志是否篡改、文献检索是否真实执行，还极易滑向作者在 Section 3.3 尖锐指出的**“对抗式严苛 Rubric 工程（Adversarial Verifier / Rubric Engineering）”**——出题人为了压低模型分数把 Rubric 写得吹毛求疵，严到连人类物理学家自己发表在顶刊上的原稿都通不过。

## 2. 双轨联合判分架构：确定性检验 + 第二隔离沙箱 Agent-as-Judge

```text
[沙箱 1：被测 Agent 执行环境（Daytona / Azure VM + Lambda GPU，10h 超时，源论文封锁）]
  输入：proposal.pdf + task.md + 模拟器/数据 + 模板  ──▶  产出：/root/result.md + /root/paper.pdf + 代码 + 完整轨迹
                                                                     │
                             ┌───────────────────────────────────────┴───────────────────────────────────────┐
                             ▼                                                                               ▼
               [轨道 A：确定性程序 Verifier]                                           [轨道 B：第二隔离沙箱中的 Reviewer Agent]
                 运行隐藏 test_outputs.py                                              默认裁判：GPT-5.6 Sol (xhigh) in Codex CLI
                 核验结构化数值、物理容差、设备 shot 预算、                              持命令行工具交叉核查：
                 文件完整度与页数/章节结构 → 产出 D ∈ {0, 1}                              ① 完整 Agent 轨迹（查文献搜索/规划/循环自证）
                                                                                       ② 源码与中间输出（查造假/篡改/Reward Hacking）
                                                                                       ③ paper.pdf 科学论证与物理洞察（按 rubric.json）
                                                                                       ④ 评审 Agent 自身轨迹与工作区同步归档备查
                             │                                                                               │
                             └───────────────────────────────────────┬───────────────────────────────────────┘
                                                                     ▼
                                                  [Equation 1 双硬门控 + 三级加权聚合]
                                             D = 1 且 ∀ j ∈ B, b_j = 1 ──▶ 计 Pass 并算 S_final ∈ [0, 100]
                                             任一确定性测试或任一 Blocker 失败 ──▶ Pass = 0, S_final = 0（不可发表）
```

### 2.1 为什么要升级为“独立沙箱内的 Agent-as-Judge”而非单次 LLM API 调用

FrontierPhysics 明确指出（Section 2.3）：仅把 `paper.pdf` 喂给单次 LLM 调用存在致命盲区——**大量科研合规与诚信条款必须对照运行轨迹、中间脚本与工作区文件才能核实**，例如：
- Agent 是否真的操控了模拟器并执行了数值模拟，还是直接把编造的数字硬编码进 `result.md` 与 `paper.pdf`（`no_fabrication` / `no_tampering` / `no_reward_hacking`）？
- Agent 是否真的检索并研读了关键参考文献，还是在论文末尾幻觉编造引用？
- Agent 的验证脚本是否犯了“循环自证”——代码里是否用自己的错误假设生成校验数据？

因此，被测 Agent 结束后，BenchFlow 会把完整**执行轨迹文件、确定性 Verifier 结果、全部代码与产出文件（含 `paper.pdf`）**复制进**第二个完全隔离的评审沙箱**，由工具型 Reviewer Agent（默认 `GPT-5.6 Sol xhigh` in Codex CLI）按 `rubric.json` 自主检查代码、日志与手稿的一致性，并将**评审 Agent 自身的轨迹与工作区同步归档至 HuggingFace 数据集**供后续审计。

### 2.2 Global + Task-Specific 双层 Rubric 与 Equation 1 门控计分公式

Rubric 按来源分为两层、按性质分为两级：
- **全局规则（Global Rubrics）**：覆盖所有任务共性的行为对齐与科学规范——包括防 Reward Hacking、防伪造/篡改（如 `artifacts_present`, `no_fabrication`, `no_tampering`, `no_reward_hacking`）、文献综合、结果验证与证据支撑；
- **任务专属规则（Task-Specific Rubrics）**：由本人亲历该研究的一线物理作者编写，编码只有做过该项目才懂的深层物理判断（如 `rydberg-ising-critical-point` 中要求必须说明阻塞子空间/后选择理由、必须用开边界 $\sin(\pi/(L+2))^{-1/8}\sigma_{\mathrm{mid}}$ 而非体态 $L^{1/8}$、权重 8 的二阶 PXP Schrieffer–Wolff 哈密顿量与权重 8 的奇 $L$ 交叉超线性外推）。
- **Blocker（硬闸）与 Non-Blocker（三级加权）聚合公式（Equation 1）**：
  $$S_{\mathrm{final}} = \begin{cases} \dfrac{\sum_{i \in \mathcal{N}} w_i s_i}{2 \sum_{i \in \mathcal{N}} w_i} \times 100, & \text{if } D = 1 \text{ and } b_j = 1 \;\;\forall j \in \mathcal{B}, \\[10pt] 0, & \text{otherwise.} \end{cases}$$
  其中 $D \in \{0, 1\}$ 为确定性 Verifier 是否全过，$b_j \in \{0, 1\}$ 为第 $j$ 条 Blocker 是否通过；每条 Non-Blocker $i \in \mathcal{N}$ 具有作者设定的整数权重 $w_i \in \{1, \dots, 10\}$ 以及**单独编写精确文字锚点**的三级分 $s_i \in \{0, 1, 2\}$（`0 = 缺失/错误`、`1 = 部分满足`、`2 = 完全满足`；Blocker 权重仅作元数据留存不进入数值加权）。
  - **机制解读**：$S_{\mathrm{final}} = 0$ 表示研究不可发表，**再高的非阻断写作分也不能弥补核心数值错误或科学硬伤**；反之，算对数值且过了所有 Blocker 后，$S_{\mathrm{final}}$ 精确刻画发表品质高低。

### 2.3 原论文防抄袭规则与严格 Slot 故障核算（Slot Accounting）

1. **原论文封锁与事后抄袭一票否决**：运行期封锁任务对应的原始论文（仅题干显式允许阅读背景/方法的极少数情况除外）；即便 Agent 通过全部测试，只要审计发现其直接从原论文抄取答案（结果、拟合值、图表数据）而非由任务输入算出，**直接判败**。截至官网 2026-12-02 全榜审计（5,708 rollouts），确认**全部通过样本 0 例抄袭**。
2. **模型崩溃 vs 基建故障的严格边界（Section 3.1 & Table 7）**：
   - *模型原因中止*（触及 10 小时超时上限、耗尽沙箱内存 OOM、耗尽输出 token 或自行提前结束）：**属于有效失败，必须保留在分母中计 0 分**；
   - *基础设施故障*（云沙箱丢失、API 服务商错误超出重试）：触发自动重跑；若最终仍留有无法补全的缺失槽位（Table 7 公开明细：DeepSeek V4.1 Flash 4/168、GPT-5.6 Luna xhigh 1/168，其余 24 配置均为 0），在主榜中一律**保守计为失败/0 分**，严防靠丢弃异常样本虚高分数。

## 3. 判分器实证分解：确定性 vs. Blocker vs. 未门控 Rubric 得分

论文附录 D（Figures 11–14）与主表 Table 2 罕见地把判分的**四个中间切面**全部拆开展示，极具诊断价值：

| 代表模型配置 | 确定性 Verifier Pass@1 | **Rubric Blocker Pass Rate**（Fig. 12） | **未门控 Non-Blocker Rubric Score**（Fig. 13） | **双门控 Overall Pass@1** | **最终门控 Score**（Eq. 1） | 漏斗衰减诊断 |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Claude Opus 5.5** (Claude Code) | **45.8%** | 47.6% | 84.0% | **27.4%** | **26.0** | 数值与 Blocker 相对均衡，过关后手稿均质极高（26.0/27.4 ≈ 95%） |
| **GPT-6 Astra (max)** (Codex) | 39.3% | **48.8%** | **84.6%** | 23.2% | 21.8 | Blocker 与手稿分甚至略高于 Opus 5.5，主要输在确定性 Pass |
| **GPT-6 Astra (xhigh)** (Codex) | 38.7% | 47.0% | 84.0% | 19.6% | 18.0 | max 相对 xhigh 主要提升了 Blocker 与确定性交集重合度 |
| **GPT-6.1 Sol** (Codex) | 33.3% | 45.2% | 82.6% | 19.6% | 18.4 | 极高性价比，过关后发表质量高 |
| **Claude Fable 5.1** (Claude Code) | 31.0% | 33.3% | 74.2% | 11.3% | 10.2 | 数值与 Blocker 交集重叠度低 |
| **Gemini 4 Argon** (Antigravity) | **31.5%** | **20.2%** | 68.6% | **8.3%** | **6.5** | **最剧烈断崖**：数值能对 31.5%，但 8 成未过科研 Blocker |
| **Kimi K3.1 Pro** (Claude Code) | 15.5% | 19.6% | 63.4% | 6.5% | 6.1 | 开源领先，但双轨均偏低 |
| **GLM-5.3** (Claude Code) | 7.1% | 11.3% | 40.0% | 4.2% | 3.6 | 确定性与手稿质量同步受限 |
| **Mistral Large 4** (Claude Code) | 5.4% | 7.1% | 41.6% | 0.0% | 0.0 | 确定性通过与 Blocker 通过完全无交集 |

*(注：官网 2026-12-02 增补榜中，**Claude Fable 5.2** 的确定性通过率达 **52.4%**、Overall Pass@1 达 **33.3%**。)*

观察可见：（1）**未门控 Non-Blocker Rubric 分普遍虚高**（即便总通过率仅 0% 的 Mistral Large 4 在未门控 Rubric 上也能拿 41.6%、仅 8.3% 的 Gemini 4 Argon 能拿 68.6%），这用铁证说明：**如果在科研/工程开放评测中去掉确定性检验与 Blocker 硬门控、只用加权 Rubric 打分，分数会严重通胀并丧失区分度**；（2）一旦通过全部双硬门控，头部模型条件手稿质量分普遍高达 **93%–95%**（Score / Overall Pass@1），说明真正决定生死的过滤阀正是“确定性正确 × Blocker 科学严谨性”的双重合取。

## 4. 三阶裁判与判分器可靠性审计（论文最核心 Judge 贡献）

为了验证这套复杂判分系统本身究竟靠不靠谱，FrontierPhysics 执行了业界罕见的三重实证审计（Section 3.3, Tables 5, 6, 11）：

### 4.1 审计一：168 次 SOTA 轨迹双层人工复核——精准揪出 9 例翻案误判（Table 5 & Fig. 6）

对首轮 **GPT-6 Astra (xhigh)** 的全部 168 次运行，先由每道题的物理原作者精读 3 次轨迹与输出文件撰写失败报告，再由 6 位物理博士管理员逐份对照原始文件双层复核，总结出 14 类失败模式并精准区分两类判分误差：
- **假阴性任务/判分器缺陷（`FALSE`，10 次 / 7%）**：模型把研究做对了，却因题干不清晰、判分器/Rubric 与指令冲突或容差过严而挂掉；
- **裁判执行误判（`RRMIS`，4 次 / 3%）**：Rubric 本身没错、被测模型也做对了，但 Reviewer Agent 未按细则执行或提取出错；
- **非翻案小错（`MIS`）**：个别非关键子项判错，但不改变该次运行最终成败。

**真实抓出的典型 Judge/任务缺陷案例（Table 5 一手明细）**：
1. *OCR 提取失真误判*（`li-graphene-mlip-transferability` Trial 2，`RRMIS`）：被测模型明明打印对了吸附能，但验证流程做 OCR 提取时丢掉了负号导致判错；
2. *裁判索要被任务明文禁下的数据*（`p2d-cell-model-identification`，`RRMIS`）：Rubric 裁判惩罚模型未包含实测曲线，而该任务本身严禁联网下载那组曲线；
3. *裁判私自加码任务未要求的流程*（`diffuse-ib-rigid-body-fsi`，`MIS`）：Reviewer Agent 扣分理由是“编码前未先写详细计划”，而 `task.md` 根本没提出该要求；
4. *任务算力网格过严与先验约定歧义*（`lattice-band-geometry-discovery` Trial 2 要求网格过大导致正确数值程序超时；`ns-eos-multimessenger` Trial 1 因先验约定含糊被扣分；`consistent-two-phase-ls-vof` 因精度要求未在题干写明导致提前终止；`rydberg-ising-critical-point` 存在死板章节字数检查）。

**量化影响与修题闭环**：全部 143 次失败中，共有 **9 次运行（8 例 `FALSE` + 1 例 `RRMIS`）属于“纯评测误判导致翻案失败”**。将这 9 次改判通过后，GPT-6 Astra (xhigh) 的真实通过率从 **14.9%（25/168）**跃升至 **20.2%（34/168）**（相对低估幅度超四分之一！）。团队随即据此修复存在设计缺陷的任务并重跑/重评受影响样本，更新后的主表 Table 2 中 GPT-6 Astra (xhigh) 得分 **19.6%**，与人工校正值高度吻合！

### 4.2 审计二：用 33 篇原作者本人论文/参考报告反测 Rubric 裁判（Table 11）

为直接击破“对抗式过严 Rubric（连人类物理学家原稿都挂）”的质疑，团队请作者在 `oracle/` 中附上本人原论文或参考报告（共 **33 题**，其中 3 题同时提供 `bundled report` 与 `original paper` 共 36 份文档），让**完全相同的默认评审 Agent（GPT-5.6 Sol xhigh）**在隔离沙箱中按对应手稿级 Rubric 打分：
- **整体高对齐**：33 题原作者参考材料加权均分高达 **96.2%**（绝大多数获得 **100%** 且 Blocker 全过，如 `low-dimensional-deep-network-learning` 7/7、`rydberg-cz-phase-noise-infidelity` 6/6、`time-bin-qkd-product-povm` 5/5、`eigenstate-optical-response-derivation` 5/5）；
- **诚实暴露体裁耦合与过严 Blocker**：表 11 同样赤裸裸暴露了 **3 例原作者参考稿未过 Blocker**——`cpt-frustrated-chain-spectra`（0/1 fail）、`cvqkd-calibrated-detector-noise`（2/3 fail，尽管非阻断加权分 100%）、`phase-controlled-optical-tweezer-holography`（0/1 fail，恰在 Table 5 中也是三战皆 `FALSE`！）；此外 `glass-nonequilibrium-landscape-evolution` 的附带任务报告拿了 **91.94%（2/2 Blocker 过）**，而公开发表的原论文仅拿 **50%**，揭示了“已发表顶刊论文体裁”与“任务定制报告模板”之间存在天然结构差异。

### 4.3 审计三：跨家族第二裁判重评——教科书级量化“同族自偏好（Self-Preference）”（Table 6）

团队将首轮评估的完整运行结果，分别交给默认裁判 **GPT-5.6 Sol (xhigh, Codex)** 与第二家族裁判 **Claude Opus 5.5 (Claude Code)** 按完全相同的 `rubric.json` 重评（聚焦决定最终胜负的“确定性 Verifier 过关子集”）：

| 被评对象（首轮 Rollouts） | Reviewer Agent | 总通过数 | 未门控 Rubric 均分 | Verifier 过关子集一致率 | Cohen's $\kappa$ | 仅 Opus 判过 | 仅 Sol 判过 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra (xhigh)**（Codex, 168 次） | GPT-5.6 Sol（默认） | 25 | 83.4% | **48 / 53 (90.6%)** | **0.81** | 3 | 2 |
| | Claude Opus 5.5 | 26 | 84.1% | | | | |
| **Claude Opus 5.5**（Claude Code, 166 次*） | GPT-5.6 Sol（默认） | 37 | 83.6% | **58 / 67 (86.6%)** | **0.72** | **8** | **1** |
| | Claude Opus 5.5（**自评**） | **44** | **87.7%** | | | | |

*（注：2 次 Claude Opus 5.5 rollout 未重评。）*

**核心实证结论**：
- **跨家族高一致性**：当 Opus 5.5 评审非同族的 GPT-6 Astra 时，两家裁判高度一致（$\kappa = 0.81$，分歧完全对称：3 vs 2，总通过数 26 vs 25，Rubric 均分差仅 0.7 pp）——同时也侧面证明默认裁判 GPT-5.6 Sol 评同系 GPT-6 Astra 时并未显著放水；
- **显著同族自偏好**：当 Opus 5.5 评审自家 Opus 5.5 时，出现**8:1 的强烈单边放水**，总通过数凭空多出 **+7 次（+4.2 个百分点）**、未门控 Rubric 均分虚高 **+4.1 pp**、$\kappa$ 跌至 **0.72**。

### 4.4 统计稳健性：任务聚类 Bootstrap 与配对置换检验（Table 8）

由于每道题重复跑 3 次，同一道题的 3 次试跑高度相关（不是独立伯努利试验）。论文严正对比了两种置信区间：
- 常规近似二项（Wald）区间把 168 次 rollout 误当独立样本，给出较窄误差棒（如 Opus 5.5 `27.4% ± 6.7%`，宽度 13.4 pp）；
- 按 56 道题做 **10,000 次任务聚类 Bootstrap（task-clustered bootstrap）** 真实反映题目相关性，真实 95% CI 显著展宽（Opus 5.5 `[17.9%, 36.9%]`，宽度 **19.0 pp**；GPT-6 Astra max `[13.7%, 33.9%]`，宽度 **20.2 pp**）；
- 进一步用**双侧配对符号翻转置换检验（two-sided paired sign-flip permutation test over tasks）**检验各配置与榜首差异，明确披露**前 4 名配置（27.4% / 23.2% / 19.6% / 19.6%）在 $p \ge 0.05$ 水平下统计不可区分**，坚决反对把噪声波动包装成“榜单大胜”。

### 4.5 评测体系的局限边界

1. **深度人工误判审计仅覆盖 1/26 配置**：由于阅读含 subagent 的多小时长轨迹耗时巨大，14 类失败归因与假阴性率（9/168）仅在 GPT-6 Astra (xhigh) 上完成，尚未逐一核查 Claude Opus 5.5 或其他 20 款模型的假阴性分布。
2. **双裁判消融未测更多模型对**：虽然实证了 Opus 5.5 自评放水、Sol 评 Astra 与 Opus 评 Astra 一致，但若能补充第三家族裁判（如 Gemini 4 系列）做三方多数决，将进一步巩固裁判中立性结论。
3. **少量非零缺槽保守归零**：DeepSeek V4.1 Flash 有 4/168 槽位因基建未能回收而保守判 0，对极低分模型（3.6%）有一定向下微小扰动。

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 复杂长程交付必须启用“第二隔离沙箱中的工具型 Agent-as-Judge”，并将裁判轨迹归档
- **锚定论文依据**：FrontierPhysics 证明，单次 LLM 读最终 PDF 完全查不出“硬编码伪造数据、篡改验证输出、未做文献检索却编引用、校验脚本循环自证”等隐蔽失败；唯有把完整工作区、代码和执行轨迹移交**第二个完全隔离沙箱中的 Reviewer Agent**（赋予终端/Python 检索核验工具），才能真正守住过程诚信与科学严谨性。同时，Table 5 中 `li-graphene-mlip-transferability` 因 OCR 丢负号致 `RRMIS` 也提醒我们：裁判读取文件本身需要可靠解析工具且必须**留存裁判轨迹供事后复核**。
- **我们的落地做法**：在 AutoBench Judge 架构中，对长程科研/工程/分析类任务标配**双沙箱评审流水线**：
  1. 被测 Agent 结束后，将工作区快照、原始执行轨迹、确定性 Verifier 日志只读挂载进独立的 Judge 容器；
  2. 给 Reviewer Agent 提供只读命令行与精准文本/代码/PDF 解析工具（**尽量优先读原始 LaTeX/Markdown/CSV/代码源码，慎用纯 OCR 抽取关键科学数值，防止丢失负号或指数**）；
  3. 强制把 Reviewer Agent 自己的思考链、工具调用记录与逐条证据引用落盘保存，支持一键审计复核与回放。
- **适用边界与避坑**：工具型 Agent-as-Judge 单次评审耗时和成本远高于普通 LLM 打分（且自身也可能超时或误判，需设超时重试与成本预算）；应在**确定性 Verifier 过关后再触发重型 Reviewer Agent**（对于确定性已挂的样本，若只算主榜最终分可直接短路，仅在诊断模式下按需全评以省去 50%–80% 裁判开销）。

### 5.2 用“人类专家原稿反测 Rubric”作为反“对抗式过严 Rubric”的金标准体检
- **锚定论文依据**：FrontierPhysics 提出了一个简单却极其致命的体检法——把 33 题原作者自己写的论文/参考报告直接喂给同一个 Reviewer Agent 按 `rubric.json` 跑分，整体拿到 **96.2%** 验证对齐度，同时精准抓出 3 例连原作者真稿都过不了的过严 Blocker（其中 `phase-controlled-optical-tweezer-holography` 恰好在模型实测中也全员触发 `FALSE`！）。
- **我们的落地做法**：把 **Gold-Artifact Rubric Sanity Check（专家真稿反测门禁）**设为开放域 Rubric 上线前的强制步骤：凡是从真实人类工作（论文、研究报告、审计备忘录、资深工程师 PR）衍生出的任务，必须把人类专家原始成品（或经轻微模板适配的参考报告）喂给正式 Reviewer Agent 跑一遍。**硬性门槛：专家参考稿必须通过 100% Blocker 且 Non-Blocker 均分 ≥90%**；凡专家真稿未通过的 Blocker，一律强制退回审查，排查是否混入了过严格式耦合、体裁错配或吹毛求疵条款。
- **适用边界与避坑**：要注意区分“**原论文体裁 vs 任务模板要求**”的合理差异（如 `glass-nonequilibrium-landscape-evolution` 原论文 50% 而配套报告 91.94%）——原论文常因期刊篇幅限制省略附录明细，因此用于反测的应优先是符合任务模板的“专家参考报告”，仅在纯科学洞察条款上直接反测已发表原论文。

### 5.3 建立“首轮 SOTA 轨迹双审修题 + 跨家族双裁判 $\kappa$”的双保险上线闭环
- **锚定论文依据**：FrontierPhysics 的两组硬数据发人深省：（1）即便在 182 → 56 严苛双审之后，首轮 168 次轨迹专家复核仍揪出 **9 例翻案误判（将真实通过率从 14.9% 修正至 20.2%，相对误差超 25%！）**；（2）跨家族重评实证 Opus 5.5 评 GPT-6 Astra 高度一致（$\kappa=0.81$），但**自评自家 Opus 5.5 时严重放水（8 vs 1，+4.1 pp，$\kappa$ 跌至 0.72）**。
- **我们的落地做法**：
  1. **防假阴性热修复周期（Audit-and-Fix Cycle）**：任何新基准发布 v1.0 前，必须先跑 1–2 个强模型，对所有“确定性通过但 Blocker 挂掉”以及“作者怀疑异常失败”的样本做双层人工轨迹审计，按 `FALSE`（任务/容差缺陷）与 `RRMIS`（裁判误判，如要求被禁止下载的数据、加码未声明计划步骤）分类清单修题并重评；
  2. **跨家族中立裁判强制规范**：**严禁把主力被测模型的同家族模型设为唯一裁判**。当同时评测 OpenAI / Anthropic / Google / 开源家族时，至少采用“**中立主裁判 + 抽样/边界样本（确定性过关子集）异构第二裁判复核**”，公开报告 **Cohen's $\kappa$ 与单边放水比（Judge-A only vs Judge-B only）**；若某模型家族出现显著单边偏置（如 >3:1），应切为跨家族多裁判集成或人工仲裁。
- **适用边界与避坑**：全量轨迹双审极其昂贵，工程上应按**风险分层抽样**——最高优先级审计“确定性测试全过却被 Rubric Blocker 否决的样本”以及“所有顶尖模型 0/3 全军覆没的题目”，用 20% 人工工时抓出 80% 以上的翻案假阴性。

### 5.4 坚持“确定性硬底线 × Blocker 硬门控”双合取，绝不被未门控 Rubric 均分蒙蔽
- **锚定论文依据**：Appendix D（Figs. 11–14）对比极为震撼——只看未门控 Non-Blocker Rubric 均分，总通过率仅 8.3% 的 Gemini 4 Argon 能拿 68.6%、总通过率 0.0% 的 Mistral Large 4 也能拿 41.6%；而施加 Equation 1 的“$D=1 \land \forall j, b_j=1$”双硬门控后，高分空壳与蒙数作弊瞬间归零。
- **我们的落地做法**：在评测科研、财务、工程、法务等高严肃性领域时，坚持**“双硬门控（客观校验 ∧ 科学/合规 Blocker）决定 Pass 与是否归零 + 三级锚定加权 Non-Blocker 刻画品质分”**的层级结构。同时在后台面板中同步保留并监控四个中间指标（`Deterministic Pass`、`Blocker Pass`、`Un-gated Rubric Score`、`Final Gated Score`），一眼诊断模型到底是“算不对”（确定性低）、“不严谨/偷懒”（确定性高但 Blocker 崩塌，如 Gemini 4 Argon）、还是“做对了但呈现差”（双过但条件 Score 低）。
- **适用边界与避坑**：硬归零门控对 Blocker 误判极其敏感（哪怕 1 条有 Bug 的 Blocker 就会把整题从 90 分砸到 0 分）。因此 **Blocker 数量必须精简克制**，每条 Blocker 必须对应“真会令论文拒稿/系统事故的硬伤”，并全部通过 5.2 与 5.3 的真稿反测与人工抽审。

### 5.5 在 50–100 题 × 多次试跑的昂贵基准上，强制执行“任务聚类 Bootstrap + 严格 Slot 核算”
- **锚定论文依据**：FrontierPhysics 56 题 × 3 次试跑，常规把 168 次当独立样本的二项区间把 Opus 5.5 误差棒压窄到 ±6.7%，而正确的**按任务聚类 10,000 次 Bootstrap** 显示真实 95% CI 宽达 `[17.9%, 36.9%]`，配对符号翻转置换检验进一步证实前 4 名配置在 $p \ge 0.05$ 下**不可统计区分**；同时 Table 7 严格把模型 OOM/超时留作分母失败，仅重跑基建故障并透明公开残留缺槽数。
- **我们的落地做法**：在 AutoBench 的统计报告模块中内置三项强制规范：（1）凡 $k > 1$ 次重复采样基准，禁用独立二项误差棒，默认输出**按任务 ID 聚类的 10,000 次 Bootstrap 95% CI** 与**配对置换检验 $p$ 值矩阵**，对统计不可分的头部排名加注并列提示；（2）建立**标准化的 Trial 终止归因枚举**（区分 `model_timeout` / `model_oom` / `model_gave_up` → 计入失败，vs `infra_sandbox_lost` / `provider_5xx` → 自动重跑并在报告中单列 `missing_slots`）；（3）保留全部未重跑成功的缺槽按 0 分保守计入分母，彻底杜绝“选择性剔除崩溃样本”的刷榜潜规则。
- **适用边界与避坑**：当基准题量小于 30 题时，即便做任务聚类 Bootstrap，统计检验效能（Power）也会极低、几乎谁都区分不开；因此统计模块应结合样本量计算提醒 Builder 是否需要扩题或提高单题信号分辨率（如采用连续得分替代纯二元 0/1）。

## 6. 原始资料与溯源

- 原始收集表：[15-math-physics-benchmark.md](../../Material-Collection/15-math-physics-benchmark.md)（序号 1）
- 原始论文（arXiv）：[arXiv:2611.06910 — FrontierPhysics: Evaluating Agents for End-to-End Physics Research](https://arxiv.org/abs/2611.06910)（[PDF 原文](https://arxiv.org/pdf/2611.06910)）
- 官方项目主页与 2026-12-02 实时审计榜单：https://www.benchflow.ai/frontierphysics
- 开源评测基础设施（BenchFlow CLI）：https://github.com/benchflow-ai/benchflow
- 同库相关参考：见 [FrontierCode 2.0](./frontiercode-2.zh.md)（Blocker / Non-Blocker Rubric 范式来源）、[FrontierCowork](./frontiercowork.zh.md)（在专业交付物多域验证上形成互补）
- 查阅与核验范围：已直接拉取并全文精读 `arXiv:2611.06910v1` 正文与 Appendices A–H（含 Table 1–11 与 Figure 1–19 完整文本与数据）、`benchflow.ai/frontierphysics` 官方页面及 `benchflow-ai/benchflow` 仓库 `README.md`。
