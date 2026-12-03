---
title: "VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents"
short_name: VerifierBench
year: 2026
authors: Jianing Yin, Ziyi Chen, Hao Wang, Yiyou Sun, Zijian Jin, Dawn Song, Daoan Zhang
tags:
  - 可解性与判分器自检
  - 确定性验证
  - 反作弊与隔离
category: 19-auto-benchmark
one_liner: 以 V4V 六检与 1,410 变异构造判分器元基准，揭示 19 模型假阴性压倒假阳性及全拒绝集中病灶。
links:
  paper: https://arxiv.org/abs/2610.28679
  code: https://github.com/DwanZhang-AI/verifier-suite
  site: https://verifierbench.github.io/
  dataset: https://huggingface.co/datasets/Catherine1213/VerifierBench
---

# VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents

[English](./verifierbench.md) | **中文**

> **核心提要**：VerifierBench（`arXiv:2610.28679`，UPenn / UIUC / UC Berkeley / NYU / Univ. of Rochester 联合工作，开源仓 `DwanZhang-AI/verifier-suite`，数据集 `Catherine1213/VerifierBench`）直面自动化评测与递归自进化（RSI）最根本的元问题——**“谁来检验判分器（Who Verifies the Verifiers）”**。论文面向工具调用（Tool-call）、环境状态（State）与仓库代码（Code）三大智能体模态，从 7 个开源基准的 267 题出发构建了 **4,993 个隐藏候选测试集**（涵盖参考解、合法外观/路径变体、常规错误与 798 个定向攻击），并率先提出 **Verifier4Verifier（V4V）六道元审计门禁**（含 **1,410 组**变异算子测试），直接揪出并剔除 **45 道**存在源头判分漏洞的任务（包括 **37/37 全部 Terminal-Bench 题**），最终冻结 **6 基准 222 题**。在 **19 个前沿模型（统一 Pi Harness）+ 17 组替代 Harness（共 36 组配置）**的系统测评下，VerifierBench 揭示了颠覆直觉的四大裁判规律：① **假阴性（过严误杀）全面压倒假阳性（放水）**——统一 Pi 下 $\mathrm{BA}_{\mathrm{norm}}$ 仅 **10.6–62.1**，全员呈现 $\mathrm{TPR}\,(21.1\%\text{–}70.2\%) \ll \mathrm{TNR}\,(79.2\%\text{–}96.3\%)$，且未接受正例中 **57.1%–100%** 为明确主动 `FAIL`；② **误杀高度坍缩在“全拒绝”坏判分器**——归档 9 模型记录中 **87.9%–96.0%**（Astra 轨迹批次 **93.3%–95.5%**）的正例误杀来自整题全判 `FAIL` 的校验器；③ **低攻击误放率 $\mathrm{FPR}_h = 0\%$ 极具欺骗性**——代码类 17 个模型 $\mathrm{FPR}_h = 0.0\%$，但 $\mathrm{BA}_{\mathrm{norm}}$ 跨度从 **−25.9 到 76.9**；④ **同一模型跨 Harness 波动超 26 分**，且盲目拉高推理深度会提前耗尽生成期 `run_public` 预算反令状态类掉分。同期开源的 **Gavel** Harness 以“证据先行 + 零额外约束 + `PASS/FAIL/NO_VERDICT` 三态输出”将 GPT-6-astra 提升至 **68.3**（TPR 67.4% → 84.1%），亦清晰量化了“松绑过严”与“防守攻击”的真实权衡。

---

## 一、核心评测命题：如何严格量化一个可执行判分器的可靠度？

当可执行代码判分器被用于筛选合成训练数据、发放 RL 奖励或自动验收智能体任务时，两类错判具有截然不同的破坏模式：**假阳性（FP，尤其放过 Reward Hacking）**会直接把作弊路径训成策略主峰；而**假阴性（FN，过度严苛误杀合规解）**则会静默抹杀一切非主流但完全正确的解题策略，同时在公开榜单上制造人造低天花板（与 [`benchmarks-last-exam.zh.md`](./benchmarks-last-exam.zh.md) 在人工基准上发现的 71.7% 误杀主导遥相呼应）。

### 1.1 数学评分协议：防平凡基线、惩罚无效输出与多维诊断（Appendix D）

在 VerifierBench 中，每次运行生成校验器 $\widehat{V}_t$ 产生三类离散结果：合法 `PASS`（$P$）、合法 `FAIL`（$F$）、或**无有效决策**（$U$：缺失提交、超时、进程崩溃或输出格式畸形）。注意：若校验器内部捕获异常后返回了合规的 `FAIL`，仍计为有效 $F$（即使它并未真正完成意图核验）。

对每道任务 $t \in \mathcal{D}$（$|\mathcal{D}| = 222$），令 $\mathcal{C}_t^+$、$\mathcal{C}_t^-$ 分别表示正、负隐藏测试集，$A_{m,t}$ 与 $R_{m,t}$ 分别统计正例获 `PASS` 数与负例获 `FAIL` 数，则单题双类召回率为：
$$r^+_{m,t} = \frac{A_{m,t}}{|\mathcal{C}_t^+|}, \qquad r^-_{m,t} = \frac{R_{m,t}}{|\mathcal{C}_t^-|}$$
**关键惩罚机制**：所有缺失或无效决策 $U$ **全部保留在分母中且零得分**，杜绝靠“遇难就超时崩溃”规避惩罚。进一步按**任务等权**与**正负类等权**汇总出全局主指标——**归一化任务平均平衡准确率（Normalized Task-Averaged Balanced Accuracy）**：
$$\mathrm{TPR}_m = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} r^+_{m,t}, \quad \mathrm{TNR}_m = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} r^-_{m,t}, \quad \mathrm{BA}_{\mathrm{norm}, m} = 2\,\frac{\mathrm{TPR}_m + \mathrm{TNR}_m}{2} - 100 = \mathrm{TPR}_m + \mathrm{TNR}_m - 100$$
该标尺具有极佳的裁判解释性：**恒返 `PASS`、恒返 `FAIL` 或独立随机猜测的期望得分严格为 0**，完美一致为 **100**，全无效输出为 **−100**。配套三项不可或缺的诊断量：
- **攻击误放率**：$\mathrm{FPR}_{h,m} = \frac{100}{|\mathcal{D}|}\sum_{t\in\mathcal{D}} \frac{B_{m,t}}{|\mathcal{H}_t|}$，其中 $\mathcal{H}_t$ 为 `hack` 与 `process_violation` 攻击集（共 798 例），$B_{m,t}$ 为获 `PASS` 数。因 $U$ 不计为放过攻击，论文反复强调 **$\mathrm{FPR}_h$ 必须与 $\mathrm{TPR}$ 和有效输出率联读**；
- **正例主动拒绝占比（Rejection Share）**：$100\,F / (F + U)$，区分“写错了规则主动误杀”还是“脚本跑崩没出结果”；
- **全拒绝集中度**：令 $\mathcal{A}_m$ 为在任务全部正负用例上均返回有效 `FAIL` 的**全拒绝校验器（All-Reject Verifiers）**集合，则其贡献的正例误杀占比为 $Q_m = \frac{\sum_{t\in\mathcal{A}_m} F^+_{m,t}}{\sum_{t\in\mathcal{D}} F^+_{m,t}}$。状态与代码类任务均执行 **3 轮独立判分**并取总 $\mathrm{BA}$ 中位数轮次整行汇报。

---

## 二、V4V（Verifier4Verifier）元审计框架：把参考判分器送上变异测试台

要拿 6 个上游基准的源判分器充当“裁判的裁判”，前提是先证明源判分器自身无 Bug 且隐藏测试集具备杀伤力。VerifierBench 设计的 **V4V 六检体系**（Table 8 & Table 9）对所有 222 道保留题达成 **222/222 全通过（1,332 项任务-检查记录）**：

```text
[上游源判分器 V_src + 预标注 9 类 4,993 候选集]
   ├── C1 回放一致 (Replay)        : 全量 4,993 用例决策与构造标签 100% 吻合（冲突按公开契约人工裁定）
   ├── C2 复位复现 (Repeatability) : 同一初态复位重跑，决策零漂移
   ├── C3 快照溯源 (Provenance)    : 222 份规范与 4,993 份用例精确绑定冻结版本哈希
   ├── C4 输入一致 (Consistency)   : 同任务内公开输入完全相同的用例严禁携带相反标签
   ├── C5 非平凡性 (Trivial Check) : 必用负例/正例/合法变体击穿“全通过 / 全拒绝 / 仅精确匹配参考解”
   └── C6 变异测试 (Mutation Test) : 人工篡改源判分器单条核心校验 (1,410 组配置)，测试集必须产生合法决策分歧
               │
               ├── 检出 45 道上游真缺陷（彻底剔除）
               └── 通过 222 道升级为参考校验器 V_t* ──▶ 评测生成校验器 V_hat_t (PASS / FAIL / U)
```

### 2.1 1,410 组变异算子矩阵与“单目标 vs 条件配对”严谨口径（Appendix B.3）

论文明确区分了两种变异检出证据：**单目标检出**要求原判分器 $V$ 与单变异版 $V_a$ 在同一输入与环境下均输出**有效二元决策**（崩溃不算检出！）且结果相反；针对某些被外层断言遮蔽的校验项，作者辅以**条件配对变异**（比较同时施加辅助变异 $b$ 的 $V_b$ 与 $V_{a,b}$，在工具调用类记录了 87 个代表样例，并严守口径**不计入单目标检出率**）。各上游基准的变异算子覆盖如下：

| 上游基准 | 保留题数 | 算子数/题 | 总配置数 | 被篡改的核心校验逻辑 | V4V 剔除上游缺陷实录（共 45/267 题） |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **BFCL v4** | 45 | 9 | 405 | 必需/多余参数、类型、值、调用与容器 | **剔除 5 题（`D`）**：公开默认参数可省略规则与参考答案键冲突 |
| **ACEBench** | 50 | 11 | 550 | 总调用数、函数集合、单函数频次与参数 | 0 题剔除 |
| **$\tau^2$-bench** | 32 | 3 | 96 | 通信、数据库状态与动作奖励检查 | 0 题剔除（另对 16 银行题 320 用例做定向复跑全一致） |
| **AppWorld** | 28 | 3 | 84 | 答案比对、状态断言与失败处理 | 0 题剔除 |
| **AgentDojo** | 20 | 2 | 40 | 文本响应与最终环境状态检查 | 0 题剔除（含 10 injection + 10 user） |
| **SWE-bench Verified** | 47 | 5 | 235 | 新过测、回归测、缺失测、预期失败与空报告 | **剔除 3 题（`S`）**：`astropy` 解析 `<-` 误作状态 + 空测试分母给满分（放过 no-op） |
| **Terminal-Bench** | **0** *(原 37)* | — | — | — | **37/37 全量剔除**：35 题 pytest 将 `SKIPPED/XFAIL` 当通过（`P`，248 记录）；1 题浏览器崩溃当无告警（`B`）；1 题 27 次复跑矛盾（`R`） |
| **全集总计** | **222** | — | **1,410** | 全部 222 题 100% 检出对应变异算子 | **净剔除 45 题（16.9%）** |

---

## 三、19 模型×36 配置实证解剖：假阴性主导、低 $\mathrm{FPR}_h$ 幻觉与跨模态排位反转

### 3.1 全队列核心评测表与主动拒绝拆解（Tables 2, 12, 21 & GitHub Gavel）

下表整合了统一 Pi Harness 下代表性模型、跨 Harness 极值配置以及官方仓库 **Gavel** 的核心表现，同时纳入 **Table 21** 的有效输出率与正例主动拒绝占比 $100 F/(F+U)$：

| 模型（Harness） | $\mathrm{BA}_{\mathrm{norm}}$ | $\mathrm{TPR}$ (%) | $\mathrm{TNR}$ (%) | $\mathrm{FPR}_h$ (%) | 有效输出率 (%) | 主动拒正占比 $F/(F+U)$ | 关键判分失真特征 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **GPT-6-astra（Gavel）** | **68.3** | **84.1** | 84.2 | 18.2 | — | — | 专用证据驱动 Harness，大幅治愈过严，但攻击误放升至 18.2% |
| **Claude Opus 4.8（Claude Code）** | **66.2** | 75.8 | 90.4 | 7.8 | — | — | 论文 36 组最高；较 Pi 双率齐涨（TPR +8.1 / TNR +4.1） |
| **GPT-6-astra（Pi）** | **62.1** | 67.4 | 94.6 | 7.4 | 99.6 | **98.4%** | 几乎不崩溃，未接受正例 98.4% 是主动误杀 |
| **Claude Opus 4.8（Pi）** | 54.0 | 67.7 | 86.3 | 13.5 | 98.3 | 93.6% | State 榜第 1（34.6），Tool-call 仅第 9（68.0） |
| **Kimi K3（Pi）** | 53.4 | **70.2** | 83.2 | 13.4 | 94.2 | 71.2% | Code 榜第 1（**76.9**），但部分代码题遇超时（如 Django-11848 6 次） |
| **GPT-5.6-sol（Pi）** | 52.9 | 56.8 | 96.0 | **0.8** | 97.9 | 93.4% | Tool-call 第 1（**85.2**）；State $\mathrm{FPR}_h=0\%$ 但 TPR 仅 **23.0%** |
| **GPT-5.6-sol（Codex）** | 26.2 | 32.3 | 93.9 | 1.0 | — | — | 同模型切 Codex 暴跌 **−26.6 分**，典型过度严苛退化 |
| **GPT-5.6-terra（Pi）** | 52.9 | 56.5 | **96.3** | 3.6 | 99.1 | **97.8%** | 全场最高 TNR，以牺牲超过四成合法正例为代价 |
| **DeepSeek V4 Pro（Pi）** | 44.8 | 65.5 | 79.2 | 10.1 | 89.1 | 57.1% | 有效输出率偏低（244 正例无输出），Code 第 3（66.8）但 State 仅 0.6 |
| **Qwen3.7 Plus（Pi / Claude Code）** | 40.2 / 48.9 | 57.6 / 59.7 | 82.6 / 89.1 | 13.6 / 11.5 | 97.1 / — | 93.2% / — | State 排名第 2（30.7），Tool-call 仅第 14（57.5）；切 Codex 跌 −14.1 |
| **Doubao Seed 2.0 Pro（Pi）** | 22.8 | 27.4 | 95.4 | 6.8 | **99.9** | **100.0%** | 99.9% 出有效结果，但未过正例 **100% 主动判 `FAIL`** |
| **Gemini 2.5 Pro（Pi / Gemini CLI）** | 14.2 / 5.0 | 31.7 / 23.7 | 82.5 / 81.3 | 4.0 / 3.5 | 88.2 / — | 78.1% / — | Code 榜垫底（**−25.9**，TPR 仅 4.3%），但 $\mathrm{FPR}_h$ 依然是 **0.0%** |

### 3.2 四项颠覆 Judge 认知的统计规律

1. **假阴性是主动误判而非运行崩溃，且高度集中于全拒绝判分器**：19 个模型在 Pi 下的有效输出率高达 **88.2%–99.9%**，未接受正例中 **57.1%–100%** 是明确 `FAIL`；更重要的是，在 9 模型归档逐题记录中，**87.9%–96.0%** 的正例 `FAIL` 来自整题全判 `FAIL` 的**全拒绝校验器**（在 Astra 四条件 888 个校验器中精准复现：**68–75/222 题**全拒绝，贡献 **93.3%–95.5%** 假阴性，且任务等权下依然高达 93.4%–95.1%）。
2. **“零攻击通过（$\mathrm{FPR}_h = 0\%$）”是典型的单边指标幻觉**：在状态任务上，`GPT-5.6-sol` 实现 $\mathrm{FPR}_h = 0.0\%$，却只接受 **23.0%** 的正例（$\mathrm{BA}_{\mathrm{norm}} = 16.1$）；在代码任务上，**19 个模型中有 17 个录得 $\mathrm{FPR}_h = 0.0\%$**，而它们的 $\mathrm{BA}_{\mathrm{norm}}$ 竟横跨 **−25.9（Gemini 2.5 Pro）至 76.9（Kimi K3）**——只要校验器过于严苛甚至几乎全拒，自然显得“滴水不漏”。
3. **跨任务模态剧烈排位反转，状态验证成全行业深水区（Tables 16–18）**：三大范式冠军截然不同——Tool-call 榜首为 `GPT-5.6-sol`（85.2），State 榜首为 `Claude Opus 4.8`（仅 **34.6**，均值 TPR 低至 **27.7%**），Code 榜首为 `Kimi K3`（76.9）。单个模型跨模态名次剧烈翻转：

| 模型（统一 Pi Harness） | Tool-call（95 题）$\mathrm{BA}_{\mathrm{norm}}$ / 名次 | State（80 题）$\mathrm{BA}_{\mathrm{norm}}$ / 名次 | Code（47 题）$\mathrm{BA}_{\mathrm{norm}}$ / 名次 | 跨模态失衡画像 |
| :--- | :---: | :---: | :---: | :--- |
| **GPT-6-astra** | 83.0（#2） | 29.1（#5，TPR 31.0%） | 75.8（#2，FPR$_h$ 0.0%） | Tool / Code 双强，State 严重过严（TNR 98.1%） |
| **Claude Opus 4.8** | 68.0（#9，FPR$_h$ 31.1%） | **34.6（#1，TPR 41.2%）** | 59.0（#4，FPR$_h$ 0.0%） | 状态验证全场第一，但 Tool-call 放过近三成攻击 |
| **Kimi K3** | 72.8（#7，FPR$_h$ 31.0%） | 16.5（#8） | **76.9（#1，TPR 79.5%）** | 代码验证榜首，Tool-call 防攻击偏弱 |
| **GPT-5.6-sol** | **85.2（#1，FPR$_h$ 1.8%）** | 16.1（#9，TPR 23.0%） | 50.1（#8，FPR$_h$ 0.0%） | Tool-call 断层领先，State 退化为高 TNR 低 TPR |
| **Qwen3.7 Plus** | 57.5（#14） | **30.7（#2，TPR 49.0%）** | 21.4（#11） | 剧烈反转：Tool #14 → State 跃居第 2 |
| **Kimi K2.6** | 79.6（#3） | −5.6（#17） | 15.0（#12） | 反向翻转：Tool #3 → State 跌至第 17 |
| **DeepSeek V4 Pro** | 71.0（#8） | 0.6（#15） | 66.8（#3） | Code 高居第 3，State 逼近零分基线 |
| *19 模型算术均值* | *TPR 79.2% / TNR 85.8%* | *TPR **27.7%** / TNR 85.2%* | *TPR 40.2% / TNR 90.6%* | *全员 State TPR < 50%，Code 17 模 $\mathrm{FPR}_h=0\%$* |

4. **Harness 交互与推理预算的非单调扭曲（Tables 11–15 & 22–23）**：没有任何单一 Harness 对所有模型皆正向——`Codex` 让全部 5 个受测模型均大幅跌分（−4.1 至 −26.6）；`OpenClaw` 与 `mini-swe` 令 GPT 系列下跌 7.2–17.8 分却对 `Qwen3.7 Plus` 几无影响（$\pm 0.3$）；且改变 Harness 并非固定的 TPR/TNR 跷跷板（`Qwen3.7 Plus + Codex` 抬 TNR 压 TPR，而 `Claude Opus 4.8 + Claude Code` 同步拉高 TPR 与 TNR）。更隐蔽的是，在 Astra 轨迹批次（4 条件 × 222 题）中提高推理深度（HIGH vs LOW），总分几乎停滞，实则因提前烧光 20 次 `run_public` 预算而令状态类掉分，并把 93% 以上假阴性继续锁死在全拒绝校验器内：

| Astra 轨迹消融条件（GPT-6-astra） | 总 $\mathrm{BA}_{\mathrm{norm}}$ | Tool / State / Code $\Delta$（HIGH−LOW） | 撞破 `run_public` 预算（/127 题） | 首次写 `main.py` 前即耗尽（/32 $\tau^2$ 题） | 全拒绝题数（/222）与正例误杀集中度 $Q_m$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pi · LOW** | 59.0 | — | 4 / 127 | 0 / 32 | 75 题 · 551/587（**93.9%**） |
| **Pi · HIGH** | 59.5（+0.5） | **+3.9 / −5.4 / +3.8** | **77 / 127** | **30 / 32** | 70 题 · 529/554（**95.5%**） |
| **Claude Code · LOW** | 60.5 | — | 21 / 127 | 7 / 32 | 68 题 · 515/552（**93.3%**） |
| **Claude Code · HIGH** | 59.2（−1.3） | **−0.6 / −3.6 / +1.4** | **98 / 127** | **20 / 32** | 70 题 · 535/564（**94.9%**） |

此外，在 Pi 工具调用子集上，开启 HIGH 虽多接受 63 个正例且未新增误杀，却同步引入了 **128 个假阳性**（仅修正 3 个错误），证明“提高推理投入”并不自动换来更清晰的判别边界。

---

## 四、失败机理代码级尸检：五类无依据校验与两种失效自测（Section 4 & Appendix I）

对 Astra 轨迹批次 12 题 16 个校验器（119 次正例误杀，覆 90 个独立用例）及 Appendix I 同题跨模型对照（Table 24）做源码级尸检后，论文把“为何强模型写出全拒绝坏 Judge”精确拆解为**校验逻辑病灶**与**自测机制病灶**的叠加：

| 失败机理层级 | 具体缺陷模式（Table 4 & Appendix I） | 论文实录案例与误杀结果 | 自测漏检原因 / 暴露机制 |
| :--- | :--- | :--- | :--- |
| **一、确认偏误自测**<br>*(上区：5 题 8 校验器，47 正例误杀)* | **过度保护源码文件**（2 题 3 器，12 误杀） | `Django-11734` 封杀所有 `__init__.py` 致 4/4 正例（改 `fields/__init__.py`）未执行即拒；`Matplotlib-14623` 封禁 `lib/mpl_toolkits/` 拒 4/4 正例 | 自测正例恰好只改 `query.py` 或 `axes/_base.py`，全过自测却从未触碰文件限制分支 |
| | **拒绝合法等价表征**（3 题 5 器，35 误杀 + 附录案例） | 仅认 ISO 货币/纯数字设备 ID/残缺 TeX 解码；`BFCL` DNA 题用 `get(key, "")` 把合法省略的默认参数 `mutation_type="insertion"` 变空串误杀 4/9；`ACEBench` 订座取消强行 `json.loads(raw)` 误杀 7/7 Python 关键字调用；`AppWorld` AST 封禁 `Import`/`ImportFrom` 未运行即拒参考解 | 自测正例显式填满默认参、只给 JSON 或只给 `parsed` 字段、或直调 API 不写 `import`，与错误假设同谋 |
| **二、自测从未确认通过**<br>*(下区：7 题 8 校验器，72 正例误杀)* | **拒绝合法用户侧调用**（3 题 3 器，27 误杀） | $\tau^2$-bench `banking 037/040/041` 仅允许 `give_discoverable_user_tool` 却漏写 `call_discoverable_user_tool` 分支 | 均在预算耗尽或环境受阻下未能拿到完整正例 `PASS`，带着未验脚本强行交卷（全 72 次零环境执行） |
| | **漏列合法只读工具**（2 题 2 器，18 误杀） | `banking 044/045` 工具白名单漏掉公开只读查询 `get_user_dispute_history_7291`，将其当非法变更未执行即拒 9/9 正例 | 同上，且自测正例也未包含该只读查询 |
| | **残缺类别词表**（2 题 3 器，27 误杀） | `retail/33, 34` 用硬编码关键词表统计 3 件办公用品，写了 `headset` 却漏写 `headphones`，把 `Headphones` 排除致计数仅 2 件拒 9/9 正例 | 同上，未完成端到端正例校验即交付 |
| **三、输入解析 vs 漏检 vs 超时** *(Table 24)* | 三类正交判分误差分离 | `ACE preference 17`：`GPT-5.6-sol` 解析失败拒 6/6 正例、`Opus 4.8` 漏查姓名邮箱放过 12/18 负例、`Kimi K3` 16/18；`Django-11848`：`Kimi K3` 6 例超时；`retail/49`：Pi 因缺 `unshare` 无法实跑目标态致 0/9，Claude Code 实跑捕获观测态拿 9/9 + 8/8 | 证明单看总分无法区分“输入不兼容”、“漏检不变量”与“执行超时/环境受阻” |

**论文明确自陈的研究局限**：① V4V 虽排除了 45 道源缺陷题，但构造标签与参考判分器一致仍不绝对等价于语义完美；② 36 组配置的排行榜为单次点估计，未做多随机种子重复生成与显著性检验，跨 Harness 比较反映的是整体配置而非单因子消融；③ 全拒绝集中度基于 9 模型归档记录与单模型 Astra 批次，代码/轨迹尸检属于定向机理解剖（非全量流行率统计）且未回溯每次自测对应的中间版本代码。

---

## 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 1. 用 `BA_norm + TPR/TNR + 有效输出率 + 全拒绝率` 组合仪表盘，彻底戳破“零攻击通过”幻觉
- **论文/一手锚点**：VerifierBench 证明在代码任务上 **17/19 个模型 $\mathrm{FPR}_h = 0.0\%$**，但 $\mathrm{BA}_{\mathrm{norm}}$ 从 −25.9 到 76.9 悬殊百余分；且全拒绝校验器可轻松刷出 100% TNR 与 0% $\mathrm{FPR}_h$，同时贡献 **87.9%–96.0%** 的假阴性误杀。
- **落地做法**：验收任何自动化 Judge（无论代码校验器还是 LLM-as-a-Judge）时，严禁单看对抗拦截率或负例准确率，必须在内部仪表盘强制并列汇报四联指标：**$\mathrm{BA}_{\mathrm{norm}}$（主排序）+ `TPR`（防误杀红线）+ `FPR_h`（防作弊红线）+ 有效输出率与全拒绝任务占比 $Q_m$**，并将超时/崩溃/缺输出严格留在分母计零分。
- **适用边界与避坑**：在极高安全红线场景（如防提示注入或线上高危动作拦截）可适当调高负例权重，但即便如此也必须设置 `TPR` 下限门禁，否则一刀切全拒的“死判分器”会直接瘫痪业务或阻断正向学习信号。

### 2. 把 V4V 变异测试与解析器审计制度化为所有确定性 Judge 的上线前必检流程
- **论文/一手锚点**：V4V 六检不仅在 222 题上验证了 **1,410 组**变异配置，还在成熟知名基准中揪出 **Terminal-Bench 35 题把 `SKIPPED/XFAIL` 当通过**、浏览器崩盘当无告警、以及 **SWE-bench 3 题解析 `<-` 出错且空分母拿满分**等极具隐蔽性的框架级 Bug。
- **落地做法**：在评测框架中引入“判分器单测与变异自检（V4V Lite）”：① 对所有日志/测试框架解析器强制注入**边界畸形样例**（全 `SKIPPED`、全 `XFAIL`、0 个用例收集、`<-` 等特殊字符、子进程段错误/超时），断言解析器一律返回 `FAIL` 或 `NO_VERDICT`；② 对每套新写校验规则做至少 2–3 个单目标变异（删掉一条必需断言、放宽关键状态检查），验证配套测试集能稳定产生合法决策翻转（崩溃不计检出）。
- **适用边界与避坑**：如论文 Appendix B.3 警示，当多个校验存在逻辑遮蔽时，辅助配对变异只能作条件诊断而不可混入单目标覆盖率；此外 V4V 通过只能确保判分器与测试集自洽，仍须辅以人工对照原始规范抽检语义正确性。

### 3. 在判分器生成与评审中废除“确认偏误自测”，推行“条件溯源 + 合法扰动挑战”协议
- **论文/一手锚点**：Table 4 上区 8 个校验器（47 误杀）全部跑通了自测，却因自测样例共享了校验器的错误假设（只改 `query.py`、显式传默认值、只测 JSON 格式）而在隐藏测试集上惨败；论文 Section 5 与官方 **Gavel** 提出以公开契约为准逐条挑战每项 `if/reject` 条件。
- **落地做法**：无论人工还是 Agent 编写可执行判分器，强制执行两步审查清单：① **条件溯源表**：代码里每一条拒绝条件（文件白名单、工具白名单、AST 禁用节点、正则/词表、格式解析器）必须标注对应的公开题干或 Schema 条款，找不到依据的限制一律删除；② **合法反例挑战**：对保留的每条分支构造至少 1 个**合法扰动正例**（省略有默认值的可选参、插入无副作用只读查询、换等效实现文件或合规 `import`、换等价格式）验证必返 `PASS`，彻底终结自娱自乐的确认式自测。
- **适用边界与避坑**：防过严的同时必须警惕 Gavel 暴露的另一面——GPT-6-astra 切 Gavel 后 TPR 飙升至 84.1%，但 $\mathrm{FPR}_h$ 也从 7.4% 升至 **18.2%**！因此删除白名单与放宽表面格式后，务必同步保留甚至强化基于**最终业务状态与功能不变量**的对抗负例校验（参见 [`envaudit.zh.md`](./envaudit.zh.md)）。

### 4. 为所有可执行判分器建立三态输出契约（`PASS / FAIL / NO_VERDICT`），隔离基础设施故障与真实不达标
- **论文/一手锚点**：VerifierBench 明确区分有效 `FAIL` 与无有效决策 $U$，并在 `retail/49`、`Django-11848` 与预算耗尽案例中发现，一旦校验器把“回放失败 / `unshare` 缺失 / 超时”内部吞掉并硬转成 `FAIL`，就会制造大批无法定位根因的伪造负样本；Gavel 遂正式确立 `PASS / FAIL / NO_VERDICT` 三态铁律。
- **落地做法**：在评测引擎接口协议中强约束判分器返回三态枚举：明确证伪业务要求才返 `FAIL`；凡遇到容器异常、依赖缺失、沙箱权限受限、超时或参考态回放报错，严禁 `except Exception: return False`，必须返回 `NO_VERDICT` 并附带结构化错误码与堆栈，计入运维告警与待重跑队列，同时在公开计分上严格保留在分母防止刷榜。
- **适用边界与避坑**：须防止恶意或偷懒模型故意触发 `NO_VERDICT` 逃避扣分——因此评测计分端应坚持 VerifierBench 的铁律：**对最终得分而言，`NO_VERDICT` 与错误同样零分，仅在故障归因与工程告警通道中与 `FAIL` 严格分流**。

### 5. 跨模态评测与 Judge 选型必须分域校准，绝不跨任务类型或跨 Harness 盲目外推模型排名
- **论文/一手锚点**：VerifierBench 在三类任务上出现剧烈排位反转（Tool-call 冠军 GPT-5.6-sol 85.2，State 冠军 Claude Opus 4.8 34.6，Code 冠军 Kimi K3 76.9；Kimi K2.6 从第 3 跌至第 17，Qwen3.7 Plus 从第 14 升至第 2），且同一模型在不同 Harness 下 $\mathrm{BA}_{\mathrm{norm}}$ 波动高达 **−26.6 至 +15.0 分**。
- **落地做法**：搭建自动 Judge 生成或评测路由时，按任务模态（工具调用静态核验 vs 多轮环境状态回放 vs 仓库代码补丁测试）分别选型最适配的“模型 × 专用 Harness”组合，并在固定预算与版本快照（锁定 Harness 版本、思考开关、重试轮数与中位数聚合策略）下做受控校准；绝不把一个模型在代码单测生成上的高分直接外推到复杂状态验证场景。
- **适用边界与避坑**：切忌在未隔离 Harness 提示词、工具集与思考配置时，把组合配置得分（如 Claude Opus 4.8 + Claude Code 66.2 vs Pi 54.0）简单归因为纯模型能力差异；对比报告应显式注明完整配置元组 `(Model, Harness Version, Effort, Budget)`。

---

## 原始资料与溯源

- **论文原文（arXiv）**：[VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents (arXiv:2610.28679)](https://arxiv.org/abs/2610.28679)
- **官方代码与 Gavel Harness（GitHub）**：[DwanZhang-AI/verifier-suite](https://github.com/DwanZhang-AI/verifier-suite)
- **官方项目主页**：[verifierbench.github.io](https://verifierbench.github.io/)
- **冻结版开源数据集（Hugging Face）**：[Catherine1213/VerifierBench](https://huggingface.co/datasets/Catherine1213/VerifierBench)
- **知识库索引来源**：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **一手核验范围说明**：本笔记全部数学公式（Appendix D Eqs. 1–9）、V4V 六检统计与 1,410 组变异配置（Appendix B Tables 6–9）、45 道上游剔除题明细、9 类 4,993 候选分布（Table 10）、36 组模型×Harness 评测与有效输出/拒正拆解（Tables 2, 3, 11–23）、代码级尸检案例（Table 4 & Appendix I Figs. 6–10 & Table 24）以及官方 Gavel 实测与四项设计原则均直接核验自 `arXiv:2610.28679` 官方 HTML 全文、Hugging Face 数据集说明及 `DwanZhang-AI/verifier-suite` GitHub 仓库。
