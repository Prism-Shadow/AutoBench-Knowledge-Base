---
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Shijian Wang, Minghao Liu, Jiaheng Liu, Ge Zhang et al.)
tags:
  - 题目真实性与去泄漏
  - 可解性与判分器自检
  - 反作弊与隔离
category: 06-code-benchmark
one_liner: 带外双快照验证揭示高通过率/覆盖率与缺陷检出严重脱钩（67.4% 测试把错代码当真值），跨文件定位不足 8%。
links:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

[English](./specengineeringbench.md) | **中文**

> **核心提要**：TokenWave AI、东京大学等团队于 2026 年 11 月提出的自主规格工程评测基准（78 个开源 Python 仓库、16 个应用领域、100 个实例、531 个共存真实缺陷，单实例含 4–15 个缺陷）。从评测与验证架构视角看，该工作最大的贡献在于**构建了完全确定性的带外双快照验证体系（Harbor v0.23.0 + `nftables` 出网阻断 + `specbench` 防漏评计分）**，并借此**用大规模实证证伪了代码评测中长期盛行的“高测试通过率 + 高代码覆盖率 = 高质量测试”代理幻觉**：对 7 个前沿 Coding Agent 的评测显示，均值 Head Pass Rate（HP）高达 **91.47%**、变更行覆盖率（CFG）达 **80.48%**，但真实缺陷暴露率（F2P）仅 **26.36%**；对 49,317 条注册测试的逐条审计发现 **67.44% 的测试在缺陷版与修复版上均通过**（将错误实现直接当真值）。在多粒度缺陷定位方面，召回率从文件级 **78.11%** 骤降至函数级 **51.29%**，整 Bug 完整定位率最高仅 **49.04%**，跨文件 Bug 完整定位率更是低至 **2.00%–7.84%**。

## 一、研究动机与评测范式革新：为什么传统代码评测指标会“失明”？

当 Coding Agent 从代码补全走向自主软件开发，如何客观评估“Agent 能否根据产品规格发现并证实未知软件缺陷”变得至关重要。但现有 11 个主流测试生成与修复基准存在两大评测失真源（Table 1）：
1. **信息泄漏型捷径**：定向单测基准（TestEval、TestBench、TestGenEval、CLOVER）及主动发现基准（TestExplora、Active-SWE）事先给定了目标函数、入口接口或待审文件；Issue 驱动基准（SWE-bench、SWT-Bench、TDD-Bench Verified、SWE-Cycle）直接给出故障症状或异常堆栈，使评测沦为“照着线索写复现”而非“从零依据规格审计代码”。
2. **弱代理指标失真**：许多测试生成评测习惯以“生成测试能否通过当前或修复代码（Pass Rate）”及“代码行覆盖率（Coverage）”作为测试质量的核心判据，忽视了测试断言是否真正编码了**能够区分正确实现与缺陷实现的判别性 Oracle**。

SpecEngineeringBench 将每个实例定义为四元组 $(r_i, d_i, e_i, \mathcal{B}_i)$（未修复缺陷快照 $r_i$、面向用户的中性英文 PRD $d_i$、断网 Docker 环境 $e_i$ 与仅评测端可见的多缺陷参考集 $|\mathcal{B}_i|\ge 4$），将评测拆解为**完全独立运行、互不共享输出**的两项任务：
- **Task 1（Test Generation, $\pi_1$）**：基于 PRD 自主探索全仓库（中位数 80.4 kLOC），编写涵盖 `unit_test`、`integration_test`、`acceptance_test` 的可执行 Pytest 套件并注册精确 `pytest_nodeid`，严禁修改生产代码与依赖清单；
- **Task 2（Defect Discovery and Reporting, $\pi_2$）**：独立编写执行临时测试探针，向 `/workspace/submission/report.json` 提交含精确复现命令、`repro.sh`、原始日志证据以及 **File / Function / 1-based Code Line** 三粒度根因坐标的结构化缺陷报告。

## 二、带外双快照验证架构、核心指标与 `specbench` 防漏评机制

### 2.1 Harbor 物理隔离与 `nftables` 防作弊执行环境

SpecEngineeringBench 采用 **Harbor v0.23.0** 容器化评测框架，把“被测执行环境”与“真值裁判环境”彻底解耦，堵住了容器内偷看真值与联网检索上游 PR 的两大作弊通道：

```text
┌─────────────────────────────────────────────────────────────┐
│ Agent 容器 (从 task{1,2}/environment/Dockerfile 源码构建)     │
│  • 仅挂载: /workspace/prd.md (中性 PRD) + /workspace/repo (r_i)│
│  • 仅允许写入: /workspace/submission/                        │
│  • 网络隔离: Harbor 通过宿主机 nftables 强制阻断全部出网流量,   │
│    仅对 --allow-agent-host 白名单中的模型 API 域名放行         │
└──────────────────────────┬──────────────────────────────────┘
                           │ 仅导出 /workspace/submission/ 产物
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 独立 Verifier 容器 (独立镜像, 持有隐蔽真值资产)                │
│  • 持有: 已修复快照 r_i+、源 PR 补丁、参考覆盖行 E_i / Δ_i、    │
│    缺陷三粒度坐标标注 G_i^g 与 per-bug 映射表                  │
│  • Task 1: 在 r_i 与 r_i+ 上双快照重复回放注册测试, 输出        │
│    task1-metrics.json (含每条测试的 fixed_exit 与 F2P 状态)    │
│  • Task 2: 解析 report.json 与参考标注做三粒度坐标与整 Bug 匹配, │
│    输出 task2-metrics.json                                   │
└──────────────────────────┬──────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────┐
│ 离线聚合审计工具 eval/specbench.py (collect → score)          │
│  • --require-complete 强制 100/100 实例完整, 禁止丢弃崩溃样本   │
│  • 统一识别 3 种无提交记录并全零计入均值, 但不污染 pooled HP 分母│
│  • 代码级强校验 HP * Num == sum(fixed_exit == 0)             │
└─────────────────────────────────────────────────────────────┘
```

### 2.2 Task 1 四维差分执行指标设计

为避免“只看通过率”或“只看覆盖率”的片面评判，Task 1 联合四个确定性执行指标（外加套件规模 $\mathrm{Num} = M^{-1}\sum_{i=1}^M |\mathcal{T}_i|$）：

1. **Head Pass Rate（HP，池化兼容性）**：设 $\mathcal{T}_i$ 为实例 $i$ 注册的提交测试集，$\mathcal{H}_i \subseteq \mathcal{T}_i$ 为在**已修复快照 $r_i^+$** 上通过的子集，跨全部 $M$ 个实例池化计算：
   $$\mathrm{HP} = \frac{\sum_{i=1}^{M}|\mathcal{H}_i|}{\sum_{i=1}^{M}|\mathcal{T}_i|}$$
   用于过滤语法错误、错误 Mock 或与正确规格冲突的无效测试。
2. **Fail-to-Pass Rate（F2P，实例均值判别力）**：设 $\mathcal{F}_i \subseteq \mathcal{T}_i$ 为**在缺陷快照 $r_i$ 上失败且在修复快照 $r_i^+$ 上通过**的测试子集，且**经由双快照上的重复执行（repeated execution）确认非偶发抖动（anti-flakiness）**，按实例等权平均：
   $$\mathrm{F2P} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{F}_i|}{|\mathcal{T}_i|}$$
   直接量化提交套件中真正具备“缺陷判别力”的测试比例。
3. **Entry Coverage（EC，目标功能覆盖）**与 **Change-focused Coverage（CFG，修复变更行覆盖）**：在修复快照 $r_i^+$ 上采集测试套件的覆盖行并集 $\mathcal{C}_i$（每行只计一次），分别与参考目标功能可执行行 $\mathcal{E}_i$ 及参考修复变更可执行行 $\Delta_i$ 求交集占比并取实例均值：
   $$\mathrm{EC} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{C}_i \cap \mathcal{E}_i|}{|\mathcal{E}_i|},\qquad \mathrm{CFG} = \frac{1}{M}\sum_{i=1}^{M}\frac{|\mathcal{C}_i \cap \Delta_i|}{|\Delta_i|}$$
   所有参考覆盖范围均严格留在 Verifier 侧，对 Agent 不可见。

### 2.3 Task 2 三粒度定位与严格“整 Bug 完整定位”判定规则

1. **三粒度查全率（LR）与查准率（LP）**：在粒度 $g \in \{\mathrm{file}, \mathrm{function}, \mathrm{hunk}\}$ 上，令 $G_i^g$ 为参考位置集、$P_i^g$ 为预测位置集、$a_i^g$ 为命中的参考位置数、$b_i^g$ 为被认可的预测位置数：
   $$\mathrm{LR}_i^g = \frac{a_i^g}{|G_i^g|},\qquad \mathrm{LP}_i^g = \frac{b_i^g}{|P_i^g|}$$
   - **File 级**：基于归一化相对路径匹配；
   - **Function 级**：要求路径与完整符号名（如 `Class.method`）匹配，函数体外的模块顶层改动使用 `<module>` 表示；
   - **Hunk 级**：在**缺陷快照 $r_i$ 的坐标系**下进行行组匹配（源码 `specbench.py` 中对应字段名 `LR_line` / `LP_line`），同文件且包含相距不超过容差 **$\tau = 3$ 行**的源码行即计匹配；对于参考修复中的纯插入编辑（insertion edits），采用缺陷快照中的源行锚点对齐。
2. **Distinct Bug Localization（整 Bug 完整定位率）**：单个上游 PR 定义一个独立 Bug。仅当报告**同时满足三个硬条件**——① 命中该 Bug 的**全部**参考文件、② 命中该 Bug 的**全部**参考函数符号（含 `<module>`）、③ 该 Bug 的参考编辑 Hunk 召回率**严格超过 50%**（容差 $\tau=3$）——才判定为成功定位（$z_{ib}=1$）：
   $$\text{Bugs Localized (\%)} = 100 \times \frac{\sum_{i=1}^{M}\sum_{b\in \mathcal{B}_i} z_{ib}}{\sum_{i=1}^{M}|\mathcal{B}_i|}$$
   并分别汇总全体 Bug、单文件 Bug、跨文件 Bug 以及“整实例全部可评 Bug 均被定位”的比例。

### 2.4 开源计分器 `eval/specbench.py` 的防刷分与审计设计

查阅官方仓库 `eval/specbench.py`（282 行源码）可见多项高度严谨的评测防污染工程细节：
- **强制完整性防选择性丢弃**：`specbench collect` 遇到无 Verifier 记录的崩溃 Trial 或同一 `(instance, task)` 重复结果时默认非零退出报错（须重跑或显式 `--latest`）；`specbench score --require-complete --catalog manifest.json` 强制校验 100/100 实例全部到齐，彻底杜绝“跳过报错样本虚抬均分”的操作。
- **严谨的无提交（Zero-submission）记账口径**：准确识别发布版 Verifier 在 Agent 未交作业时写出的三种记录（`task<N>-metrics.json` 的 `status: no_submission`、`task<N>-submission-status.json`、`verifier/empty-submission.json`），以及仅含 bare zero reward 的 `verifier/reward.json`；三者全部以 **0 分计入 100 实例的 F2P / EC / CFG / Num / LR / LP 均值**，同时**不向池化 HP 的分母加入任何虚构测试数**，既惩罚零提交又保持 HP 定义严格。
- **产物防篡改与内部一致性校验**：`trial_record()` 显式排除 `agent/` 子目录防止读取 Agent 伪造的同名 JSON；`test_counts()` 在存在逐条 `testcase_results` 时强制校验 `len(results) == Num` 以及 `|HP * Num - sum(fixed_exit == 0)| <= 1e-8`，杜绝汇总脚本与明细日志口径漂移。

## 三、全面实验结果：代理指标崩塌与多粒度定位断崖

7 个前沿 Coding Agent（Claude-Opus-5 / Sonnet-5 / Kimi-K3 / DeepSeek-V4.1-Flash / GLM-5.3 配 Claude Code；GPT-6-Astra / GPT-5.6-Sol 配 Codex，均开启 high reasoning effort、无时限）在全部 100 实例上的完整评测结果如下（Table 3 & Table 5）：

| 模型 | HP (%) | F2P (%) | EC (%) | CFG (%) | Num | File LR/LP (%) | Func LR/LP (%) | Hunk LR/LP (%) | 整 Bug (%) | 单文件 Bug (%) | 跨文件 Bug (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | 92.25 | 27.69 | 71.29 | 76.89 | 86.88 | 76.97 / 76.09 | 48.26 / 55.15 | 51.36 / 71.20 | 37.93 | 46.19 | 3.92 |
| Kimi-K3 | 93.48 | 25.00 | 77.53 | 81.20 | 120.50 | 80.64 / 76.26 | 51.60 / 54.94 | 51.98 / 69.72 | 42.72 | 52.14 | 3.92 |
| GLM-5.3 | **94.40** | 21.33 | 76.64 | 80.58 | 142.02 | 79.78 / 75.42 | 49.39 / 54.92 | 51.57 / 68.73 | 42.34 | 51.90 | 2.94 |
| Claude-Sonnet-5 | 90.65 | 21.78 | 68.23 | 72.88 | 68.74 | 62.89 / 73.82 | 40.08 / 50.49 | 41.20 / 66.33 | 33.14 | 40.63 | 2.00 |
| Claude-Opus-5 | 93.16 | 27.07 | 79.49 | 83.39 | 197.24 | 80.80 / **78.85** | 56.55 / 54.63 | 55.11 / **71.90** | 45.37 | 54.57 | **7.84** |
| GPT-5.6-Sol | 86.02 | **34.09** | 72.41 | 81.41 | 32.91 | 79.80 / 75.26 | 52.59 / **58.55** | 52.22 / 70.34 | 43.30 | 52.38 | 5.88 |
| GPT-6-Astra | 90.37 | 27.56 | **81.41** | **87.01** | 162.62 | **85.85** / 71.59 | **60.56** / 47.72 | **59.72** / 63.27 | **49.04** | **59.05** | **7.84** |
| **7 模型均值** | **91.47** | **26.36** | **75.29** | **80.48** | **115.84** | **78.11 / 75.33** | **51.29 / 53.77** | **51.88 / 68.78** | — | — | — |

### 3.1 实证拆解一：为什么 HP 与 CFG 无法预测 F2P？（Table 4 & 49,317 测试审计）

对 5 个系统 500 次运行共计 **49,317 条**注册测试的逐条结果统计给出了最有说服力的证据：
- **67.44%** 的测试在缺陷版与修复版上**双双通过**（零判别力空壳测试）；
- 仅 **24.17%** 构成有效 **F2P**；
- 剩余 **8.39%** 在修复版上失败；
- 有 **5.60%** 的评测虽有修复版通过的测试，但 **F2P 严格等于 0**。

进一步按变更覆盖率 CFG 分区间统计 F2P（Table 4）：

| 模型 | CFG 0–20% | CFG 20–40% | CFG 40–60% | CFG 60–80% | CFG 80–100% |
| :--- | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | — | 19.19 | **32.15** | 22.96 | 30.06 |
| Kimi-K3 | 0.00 | **32.54** | 21.68 | 19.78 | 26.75 |
| GLM-5.3 | — | 21.49 | 15.47 | 12.25 | 24.40 |
| Claude-Sonnet-5 | 1.41 | 24.32 | 16.15 | 19.81 | 24.24 |
| Claude-Opus-5 | 0.00 | 29.80 | 23.49 | 18.42 | 29.90 |
| GPT-5.6-Sol | 2.00 | 32.05 | 18.80 | **32.98** | **37.82** |
| GPT-6-Astra | 1.12 | 7.35 | 22.26 | 26.52 | 29.77 |

即便在 **80–100% 最高变更覆盖率区间**，7 模型平均 F2P 仍只有 **24.24%–37.82%**。并且模型之间呈现截然不同的风险偏好：GLM-5.3 拿到全场最高 HP（94.40%）但 F2P 全场垫底（21.33%），因为其写了大量迎合当前实现的保守测试；GPT-5.6-Sol HP 最低（86.02%）、套件最精简（仅 32.91 条），却因敢于依据 PRD 写强对抗断言拿下全场最高 F2P（34.09%）。

### 3.2 实证拆解二：定位粒度的两极分化、多缺陷遗漏与精度-召回博弈

- **文件 → 函数的断崖（-26.81 pp LR / -21.56 pp LP）与 Hunk 企稳**：模型平均能找对 78.11% 的文件，但一旦下钻到函数级，召回跌至 51.29%、精度跌至 53.77%；而一旦锁定正确函数，在 $\tau=3$ 容差下定位到修改 Hunk 几乎不再掉召回（51.88%），精度反而回升至 68.78%。真正的瓶颈在于**文件内调用者、辅助函数与根因函数之间的归因混淆**。
- **跨文件定位塌方与找齐率极低**：单文件 Bug 完整定位率 40.63%–59.05%，而跨文件 Bug 仅 **2.00%–7.84%**；全部共存 Bug 均被定位的实例仅占 **4.00%–11.00%**，70.71%–88.89% 的实例处于“找对部分、漏掉其余”状态（GPT-6-Astra 找出至少 1 个 Bug 后，仍有 83.00% 的实例漏报了其他共存 Bug）。
- **召回与精度的策略分化**：GPT-6-Astra 通过广泛汇报拿下最高三粒度召回（85.85% / 60.56% / 59.72%），代价是三粒度精度全场最低（71.59% / 47.72% / 63.27%）；Claude-Opus-5 与 GPT-5.6-Sol 则更克制，在 File/Hunk LP（78.85%/71.90%）和 Function LP（58.55%）上领先。

### 3.3 实证拆解三：缺陷类型偏斜、失效机理与自主造测对照（RQ3–RQ5）

- **缺陷类型显著分化（Table 6，86 个已标注实例）**：*Incomplete implementation* 全面低迷（*Incomplete output* Hunk LR 40.56%、*Incomplete configuration* 44.95%、*Incomplete data processing* 50.23%），且在 *Missing input validation* 组中即使文件召回 100%，仍有 **95.65%** 漏报函数、**93.48%** 漏报 Hunk；反观 *Generic programming errors*（如 *Generic data-operation error* 文件 LR 98.89% / 函数 LR 77.41%，*Typo/symbol error* Hunk LR 79.46%）明显更容易捕获。此外，同样是约 50%–54% 的 Hunk LR，*Performance/resource issue* 组有 35.38% 呈现“100% 精度但漏报”，而 *Incomplete data processing* 组高达 **81.45%** 同时存在漏报与误报。
- **失效机理定量分布（RQ4）**：
  - Task 1 构造失败：**Mock 配置错误（37.5%）**、**断言不匹配（31.6%）**、API/参数错误（22.8%）、无效输入/setup（7.4%）、运行时异常（3.7%）、语法/收集失败（1.5%）；
  - Task 2 定位失败：**过早停止搜索（36.0%）**、证据利用不足（30.9%）、**依赖追踪截断（25.0%）**、把症状当根因（25.0%）、**保守漏报以保精度（19.9%）**、汇报粒度错误（4.4%）。
- **自主造测的成对增益与精度代价（RQ5，Table 7）**：GPT-5.6-Sol 自主按 PRD 编写测试相较仅运行仓库既有测试，File/Function/Hunk LR 分别提升 **+4.99 / +2.77 / +2.69 pp**（函数召回在 31% 实例上提升、Hunk 在 35% 实例上提升），但因总报告函数数增幅（+16.47%，868→1,011）高于命中数增幅（+9.79%，521→572），LP 相应微降 **-2.74 / -1.60 / -3.25 pp**。

## 四、深度案例拆解与评测器自身的边界局限

四个一手轨迹案例精确揭示了评测器设计必须面对的微妙现象（Appendix C & D）：
1. **“全绿高覆盖零检出”假象（Apache Superset `episode-0003`，Case 4）**：GPT-6-Astra 注册 99 条测试，拿下 **HP 100.00%、CFG 69.23%**，但 **F2P = 0.00%**。Agent 把自己标记的 64 条 `xfail` 和 18 条 `xpass` 错当成暴露缺陷的证据，实际未写出区分缺陷与修复状态的断言。
2. **“参考修复真值边界外的真缺陷”假阴性惩罚（Folium `episode-0001`，Appendix C.2）**：GPT-6-Astra 严格按 PRD 写了 `test_string_keys_produce_valid_javascript(key='a"b')` 与 `Draw(export=True, export_position='topright')`，两者均真实违反 PRD 描述，但在参考修复快照 $r_i^+$ 上仍分别抛出 `SyntaxError` 与 `TypeError`——由于参考 PR 未修复这两个额外缺陷，它们既不能计入 F2P，还直接拉低了该实例的 HP（降至 83.65%，26/159 条在修复版失败），并在 Task 2 中造成报告了 15 个 source-grounded findings 却因超出 5 个参考 Bug 范围而使函数 LP 被拉低至 40.00%（尽管三粒度 LR 全部 100.00% 且 5/5 参考 Bug 全中）。
3. **“凭先验臆测 API 契约”导致断言双杀（Facebook Ax `episode-0004`，Case 6）**：GPT-6-Astra 依据熟悉库名自行推演了一套错误的权重缩放公式（预期 `[4.0, -60.0]` 而修复版正确返回 `[2.0, -3.0]`），造成 HP 暴跌至 19.26%、F2P 仅 3.70%。
4. **“3,448 个既有测试全过却漏掉致命边界”的基线盲区（Textual `episode-0001` & Folium `episode-0004`，Cases 1–3）**：现有仓库回归测试通过数千条，但因缺乏对新规格边界（如 `TextOpacity` 遇到 `style=None`、`path_options` 丢弃 `pane`）的断言，导致旧测试定位召回为 0%。

**评测器自身的三大局限（Judge 审视视角）**：
1. **Task 2 可执行证据尚未独立重放**：论文 Table 1 脚注明确披露，虽然 Task 2 契约要求提交 `repro.sh` 与原始日志证据，当前自动化 Verifier 仅评判 `report.json` 中的定位坐标匹配，未在容器内独立重放验证每份 `repro.sh` 是否真的能在 $r_i$ 上稳定复现失败；这给“静态读代码猜坐标 + 伪造或粗糙日志”留下了理论上的可乘之机。
2. **闭世界参考 PR 天花板带来的精度偏置**：如 Folium `episode-0001` 所示，真实开源仓库几乎必然存在超出本次参考 PR 集合的额外 PRD 违背缺陷；当强 Agent 真正找出了额外真缺陷时，现有基于参考集封闭比对的 HP 与 LP 会产生系统性“惩罚好学生”偏差。
3. **局部元数据与 Prompt 边界待对齐**：14 个替换实例在成稿时仍缺缺陷类型标签（RQ3 仅统计 86 个已标注实例）；此外 LaTeX 源码 Appendix A 显示 Task 1 通用提示词仍残留 `Test entry inferences` / `production entry functions and ranges` 等旧版表述（作者在源码注释中提醒发布前须与正文“无位置提示”声明核对一致），评测审计时须确认下发给 Agent 的实际数据包确无目标行范围泄漏。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 彻底破除“高通过率 + 高覆盖率 = 有效测试”的代理幻觉：建立差分双快照判别门禁

- **论文锚点**：SpecEngineeringBench 在 49,317 条注册测试上证实，67.44% 的 Agent 编写测试在缺陷版与修复版上全部通过，即使 CFG 达到 80%–100%，F2P 也仅 24%–38%；甚至出现 Superset HP 100% / CFG 69.23% 却 F2P 0% 的极端案例。
- **可落地 Judge 策略**：在审查任何代码类 Benchmark 的评测脚本质量、或验收自动化生成的 Verifier 测试套件时，**严禁将“在参考解上通过（HP）”或“行覆盖率（Coverage）”作为验收充分条件**。Judge 必须对每个测试套件强制运行**差分判别自检（Differential Discrimination Audit）**：
  1. 针对参考解 $r^+$ 跑一遍（验证 HP = 100%，无误杀）；
  2. 针对至少一个真实缺陷快照 $r^-$ 或受控代码变异体跑一遍（验证 F2P > 0 且每个声明需求点均有对应 F2P 断言）；
  3. 双快照均须执行重复运行（如 $k \ge 2$ 次）剥离偶发随机性，防止把 flaky test 误计为有效判别信号；
  4. 专项扫描测试代码中的 `pytest.mark.xfail`、`unittest.mock` 过度打桩（37.5% 构造失败来源）和仅检查“不抛异常”的弱断言。
- **适用边界与避坑警示**：并非所有需求都适合单一二元 F2P 测试（例如非确定性性能退化或 UI 视觉渲染，如 Folium 案例中 Agent 只能用 Node.js double 验证 DOM id 而非完整浏览器）；对此类场景，Judge 需明确区分“可确定性复现契约”与“需多轮统计或视觉评审的软契约”，不可强行一刀切。

### 5.2 分层定位 Judge 设计：同时遏制“只报文件蒙混”与“保精度保守漏报”

- **论文锚点**：文件级 LR（78.11%）比函数级（51.29%）高出近 27 个百分点；跨文件 Bug 完整定位率仅 2%–8%；而 RQ4 揭示高达 19.9% 的定位失效源于 Agent 为了避免拉低 LP 而刻意隐瞒候选位置（Defensive Reporting），25.0% 源于把异常症状帧错当根因。
- **可落地 Judge 策略**：对于任何需要评估根因定位、审计分析或证据溯源的 Benchmark，Judge 指标设计应采纳**三层嵌套 + 整问题硬门槛**的组合框架：
  1. 绝不单独报告文件级 Recall（过松、极易被高估），必须同步下钻至符号级（函数/类方法 + 模块级 `<module>`）与行组级（设合理容差如 $\tau=3$ 行并显式定义纯插入行的锚点映射规则）；
  2. 引入**整 Bug / 整问题合取判定**（要求所有关联文件、函数全中且超过半数 Hunk 命中），并把“单模块”与“跨模块”拆开分榜汇报，防止总分掩盖跨文件短板；
  3. 同步披露 LR 与 LP（及汇报量扩张比），避免单一 Recall 诱发“全仓撒网”或单一 Precision 诱发“保守拒报”。
- **适用边界与避坑警示**：行号容差 $\tau$ 的设置高度依赖代码风格与重构粒度——过大（如 $\tau=15$）会让整函数随便报一行就得分，过小（$\tau=0$）则会因缺陷版与修复版等价改写位置略有偏移而误杀合理定位；$\tau=3$ 在函数级 Python 代码上较为平衡，但迁移到 SQL、YAML 或超长函数体时需先在人工验证集上校准容差敏感度。

### 5.3 带外隔离与防漏评工程标准：从 `nftables` 断网到 `specbench --require-complete`

- **论文锚点**：SpecEngineeringBench 通过 Harbor v0.23.0 把 Agent 镜像与 Verifier 镜像物理分离，用宿主机 `nftables` 封死容器出网（仅放行 API Host），并在 `eval/specbench.py` 中实现了 `--require-complete` 全量校验、三类无提交统一按零记账且不污染 pooled HP 分母、排除 `agent/` 目录防伪造产物以及 `HP * Num == sum(fixed_exit == 0)` 的明细自洽断言。
- **可落地 Judge 策略**：将上述五条直接固化为我们的 **Judge 基础设施必查清单（Harness Audit Checklist）**：
  1. **出网与密钥隔离**：容器默认无外网，仅白名单放行推理 API 端点；真值数据、修复补丁与评分脚本绝不打包进 Agent 镜像（防范 [SWE-Gym](./swe-gym.zh.md) 所警示的容器内历史信息泄漏）；
  2. **防伪造产物扫描**：汇总脚本只读取受保护的 `verifier/` 路径，显式屏蔽 Agent 可写目录内的同名文件；
  3. **严禁静默丢弃失败 Trial**：总分汇总 CLI 必须默认启用 `--require-complete`，任何基础设施崩溃必须阻断出榜并要求重跑，绝不允许自动过滤分母；
  4. **区分“零提交惩罚”与“池化分母”**：零提交在实例均值指标上记 0，但在测试条目池化指标（如 HP）中不掺入虚假条目，并单列 `no_submission` 计数公开透明；
  5. **汇总-明细双重校验**：对所有导出指标跑程序化恒等式校验，避免统计脚本 Bug 污染排行榜。
- **适用边界与避坑警示**：若被测任务本身要求在线安装依赖或检索实时 Web，完全 `nftables` 断网会引发基建故障误杀（如 Folium 案例中缺失 `pandas` 无法安装）；因此断网策略必须与“镜像构建阶段全量依赖冻结 + 启动烟雾测试”配套实施。

### 5.4 正视“闭世界真值天花板”：治理未记录真缺陷引发的假阴性惩罚

- **论文锚点**：Folium `episode-0001` 一手案例清晰显示，GPT-6-Astra 依据 PRD 找出了 `Quoted dictionary keys` 与 `export_position` 等**真实存在的未记录缺陷**，却因为它们不在参考 PR 修复集内而被判在 $r_i^+$ 上失败，导致 HP 被拉低、Task 2 的 Function LP 被压低至 40.00%。
- **可落地 Judge 策略**：当评测集基于真实大型仓库（而非合成封闭玩具环境）构建且使用“历史 PR 子集”作为真值时，Judge 必须正视**开世界真实缺陷 vs 闭世界参考标注**的张力：
  1. 在报告 Precision（LP）或 Head Pass Rate（HP）时，对超出参考集但携带明确复现证据的报告项增加**抽样人工/强裁判二次复核通道（Open-World Audit）**，估算“额外真缺陷比例”作为基准本身的误差带（Noise Floor）；
  2. 对频繁被多个独立模型共同报出、且确属违反 PRD 的未记录缺陷，建立基准版本维护机制（要么在 PRD 中显式排除该功能范围，要么补全参考修复纳入真值集），避免随着模型变强反而“越强越被惩罚”；
  3. 比较不同模型时，优先看 Recall、Distinct Bug Localization 与 F2P 等对“发现额外真缺陷”更稳健的指标，谨慎解读极端追求 LP 引起的保守退化。
- **适用边界与避坑警示**：切忌因为存在额外真缺陷就放弃确定性参考集改用纯 LLM-as-a-Judge 凭感觉给额外发现加分——正如 [SWE-CoWork](./swe-cowork.zh.md) 实证表明，Agent 自报已完成的缺陷/需求中有 31% 经不起实测检验，未经执行验证的额外申报极易被幻觉报告灌水。

### 5.5 补齐证据真实性闭环：从“提交可复现脚本”走向“独立重放验证”

- **论文锚点**：SpecEngineeringBench 虽然在 Task 2 契约中要求提交 `repro.sh` 与原始日志证据，但论文 Table 1 脚注明确承认当前评分并未独立重放每份报告的复现脚本，仅以定位坐标匹配定胜负。
- **可落地 Judge 策略**：在设计我们自己的缺陷发现、安全审计或研究复现类 Judge 时，应将“证据重放”做成**强制硬门禁**而非形式字段：
  1. Verifier 在干净的缺陷快照 $r_i$ 上独立执行 Agent 提交的 `repro.sh`，验证其确以非零码失败且输出与声明的 `observed` 关键信号一致；
  2. 对存在参考修复 $r_i^+$ 的任务，进一步在 $r_i^+$ 上重放 `repro.sh`，确认同一脚本在修复后恢复通过（实现 Task 2 证据链与 Task 1 F2P 契约的统一）；
  3. 仅对通过重放验证的缺陷条目授予坐标定位得分，防止模型靠静态读码猜测高频易错函数名来“无证据刷坐标”。
- **适用边界与避坑警示**：重放第三方编写的任意 shell 脚本存在超时挂死、环境变量依赖或状态污染风险，因此重放器必须运行在单次销毁的只读隔离容器内、设定严格单脚本超时，并在任务契约中明确规范 `repro.sh` 的退出码约定（例如复现出缺陷返回非零或特定状态码）。

### 5.6 基准审题与去泄漏自检：核查“论文声称无提示”与“实际 Prompt 模板”的一致性

- **论文锚点**：论文强调无 Issue 线索、无目标位置提示，但查验其 LaTeX 源码 Appendix A 可发现 Task 1 通用模板中仍残存 `Test entry inferences` 与 `production entry functions and ranges` 等旧版措辞及作者待核对注释。
- **可落地 Judge 策略**：Judge KB 在评估任何外部或内部新建 Benchmark 的可信度时，不能只读论文 Abstract 与主文宣称，必须执行**“实际运行时输入包审题（Runtime Payload Inspection）”**——直接拆解实际挂载进容器的 `instruction.md`、输入 JSON、环境变量与文件系统快照，逐项核验：是否存在目标文件/函数/行号泄漏？是否存在隐藏测试夹具、未清理的 Git 历史或残留注释？是否存在与论文定义矛盾的评分公式？唯有做到“资产字节级核验”，才能守住评测的真实性底线。
- **适用边界与避坑警示**：该审计适合在 Benchmark 立项验收和版本升级时作为全量/分层抽样门禁执行，成本低但价值极高；若因数据集闭源或权限受限无法拿到完整运行时包，必须在评审结论中显式标注“仅核验论文/公开源码，未验证容器内实际任务包”的证据边界。

## 六、原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 1）
- 论文（arXiv 2611.32973）：https://arxiv.org/abs/2611.32973
- 代码与评分工具（`specbench`）：https://github.com/TokenWave-AI/SpecEngineeringBench
- 项目主页：https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face 数据集：https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
- 核验范围：已完整研读 arXiv `2611.32973` 原始 LaTeX 源码 `main.tex`（正文 Section 1–5、Table 1–7 及 Appendix A–E 全部提示词、案例与 78 仓库清单）、官方仓库 `README.md` 与 `eval/specbench.py` 源码及项目主页内容。
