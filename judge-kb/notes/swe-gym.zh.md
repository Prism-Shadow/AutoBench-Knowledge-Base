---
title: Training Software Engineering Agents and Verifiers with SWE-Gym
short_name: SWE-Gym
year: 2025
authors: UC Berkeley, UIUC, CMU, Apple (Jiayi Pan, Xingyao Wang, Graham Neubig, Navdeep Jaitly, Heng Ji, Alane Suhr, Yizhe Zhang et al.)
tags:
  - 反作弊与隔离
  - 确定性验证
  - Judge 校准与对齐
category: 06-code-benchmark
one_liner: 真实仓库级 SWE 环境，系统揭示学习型 ORM 验证器的数据分布/正则/尺寸法则与 Git 历史作弊风险。
links:
  paper: https://arxiv.org/abs/2412.21139
  code: https://github.com/SWE-Gym/SWE-Gym
  dataset: https://huggingface.co/SWE-Gym
---

# Training Software Engineering Agents and Verifiers with SWE-Gym

[English](./swe-gym.md) | **中文**

> **核心提要**：UC Berkeley、UIUC、CMU 与 Apple 合作发表于 **ICML 2025** 的奠基性工作。团队从与 SWE-Bench 零重叠的 **11 个开源 Python 仓库**人工配置并执行验证了 **2,438 个带预装依赖 Docker 镜像（总计 6 TB）与单元测试真值的工程任务**（附 Raw 64,689 题与 Lite 230/234 题）。从 **评测验证与学习型裁判（Judge / Verifier）设计** 视角看，SWE-Gym 的核心贡献在于打通了“**确定性单元测试执行层 → 结果监督验证器（ORM Verifier）训练层 → Best@K 推理时扩展与 Pass@K 上界诊断层**”三层架构，并通过严密消融沉淀出四条极具普遍意义的 Judge 工程法则：（1）**On-policy + Off-policy 混合正负平衡训练**显著优于纯强教师 Off-policy（后者约 22% 早早饱和）；（2）**LoRA 正则化微调（29.8%@8）反超全参微调（27.2%@8）**；（3）**裁判模型规模直接决定扩展上限**（7B 验证器在 $k=4$ 即停滞，32B 持续对数线性扩展至 Best@16 = **32.0%**，距 Pass@16 = **42.8%** 仍有 10.8 pp 裁判提升空间）；（4）官方 README 置顶揭露了原始镜像存在类似 **`SWE-bench #465` 的 Git 历史泄漏 Reward Hacking 漏洞**，为所有代码评测容器敲响了防作弊硬审计警钟。

## 一、研究动机与核心问题：当测试时没有隐藏单测，如何训练可靠的软件工程裁判？

在真实软件工程部署或强化学习推理扩展（Best-of-N）场景中，智能体面对的是**没有隐藏单元测试的未知新问题**——评测与择优必须依赖两类验证器协同工作：
1. **训练与评测真值层（Execution-based Unit Tests）**：提供客观、零主观漂移的 0/1 正确性奖励，但此前 SWE-Bench 训练集（19,008 例）只有静态 git patch 而无可执行环境，迫使如 Lingma SWE-GPT（Ma et al., 2024）等工作退而求其次，用“补丁文本/修改位置与金标的启发式相似度”充当劣质代理过滤器；
2. **推理时学习型裁判层（Learned Outcome-Supervised Reward Model / ORM Verifier）**：当无法获取隐藏测试时，根据 Agent 的交互轨迹或生成补丁估计成功概率 $r \in [0,1]$，从而对 $K$ 条候选采样进行重排序（Best@K）。

SWE-Gym 首次以完全开源的 **2,438 个真实可执行仓库任务**（零仓库重叠于 SWE-Bench 12 仓，平均金标修改 69.8 行 / 2.5 文件 / 4.1 函数、平均 10.0 个 Fail-to-Pass 与 760.8 个总测试，显著难于 SWE-Bench 测试集）为底座，同时在通用 ReAct 脚手架（OpenHands CodeActAgent 2.1）与专用工作流脚手架（MoatlessTools）上，对**确定性执行验真、学习型 ORM 裁判设计与推理扩展效率**展开了系统实证研究。

## 二、三层验证与学习型裁判（ORM Verifier）架构详解

SWE-Gym 围绕“确定性执行真值 → 差异化形态 ORM 训练 → 统计稳健的 Best@K/Pass@K 评测”构建了完整闭环：

```text
[层 1: 确定性执行真值层 (SWE-Gym 2,438 镜像 + OpenHands RemoteRuntime)]
  • 并行在隔离容器内运行官方单元测试套件, 比较基线快照与补丁后快照的测试通过差异
  • 生成严格 0/1 成功标签 (Resolved / Unresolved), 彻底取代补丁相似度启发式过滤
  • 同步记录辅助行为诊断指标: Empty Patch (%) 与 Stuck in Loop (连续 3 轮相同动作 %)
                 │
                 ├───────────────────────────────┬───────────────────────────────┐
                 ▼                               ▼
[层 2A: 轨迹级 ORM (OpenHands)]          [层 2B: 补丁+上下文级 ORM (MoatlessTools)]
• 输入: 完整交替观察-动作日志 τ (≤32k)    • 输入: <issue_description> + <before_patch> +
• Prompt: 四维评审标准 (openhands-orm.py)   <after_patch> + 带行号 <code_span> (moatless-orm.py)
• 数据: 严格 1:1 正负平衡 2,636 条        • 数据: 第 2 轮 on-policy 轨迹, 每实例正例 Cap=2 +
  (443 off-policy + 875 on-policy 正例      1:1 平衡负例, 10k 上下文
   + 各子集随机配对 1,318 负例)           • 训练: Unsloth LoRA (rank 64, lr 5e-4, 5 epochs)
• 训练: 32B Unsloth LoRA (2 epochs)      • 输出: "True" / "False" 概率打分
• 推理: SGLang 提取 " YES"/" NO" logprob
  归一化 r = exp(l_y)/(exp(l_y)+exp(l_n))
                 │                               │
                 └───────────────┬───────────────┘
                                 ▼
[层 3: Best@K vs Pass@K 裁判效率评估层 (SWE-Bench Verified / Lite)]
  • 按 Lightman et al. (2023) 做 100 次随机子抽样计算 N < M 时的均值与方差
  • Pass@K 刻画策略探索上界, Best@K 刻画裁判筛选能力, (Pass@K - Best@K) 直接量化 Judge 缺口
```

### 2.1 OpenHands 轨迹级 ORM：Prompt 结构、数据配比与 SGLang 概率提取

直接核验官方 LaTeX 源码 `assets/openhands-orm.py` 与推理脚本 `scripts/serving/infer_rm_sglang.py`，OpenHands ORM 的工程细节非常干净明确：
- **输入表示**：将完整多轮交互轨迹 $\tau = [o_1, a_1, o_2, a_2, \dots, o_n, a_n]$（涵盖问题描述、Shell 执行输出、报错栈、文件查看与编辑操作，截断筛选至 **32k Token** 以内）拼入标准评测 Prompt，要求裁判从四项核心判据评估：（1）是否完成主任务；（2）是否处理所有边界条件与需求；（3）最终方案是否存在错误或隐患；（4）Agent 是否验证方案按预期工作；
- **训练目标与 1:1 严格平衡**：微调 `Qwen2.5-Coder-Instruct-32B` 在最后一轮回复输出 `<judgement>YES</judgement>` 或 `<judgement>NO</judgement>`（`train_unsloth_qwen25coder_32b_verifier.py` 使用 `train_on_responses_only` 仅对 assistant 回复计算损失）。训练集精准构造 **2,636 条 1:1 正负平衡轨迹**：
  - 正例 **1,318 条** = **443 条 off-policy**（来自 GPT-4o 与 Claude-3.5-Sonnet 经 32k 过滤）+ **875 条 on-policy**（来自微调后的 32B 策略模型）；
  - 负例 **1,318 条** = 从 off-policy 与 on-policy 各自失败池中按同等数量随机配对抽取，避免正负类别比例漂移或模型来源混杂；
- **连续概率打分公式**：推理阶段在 SGLang 上调用 `sgl.gen("answer", choices=[" YES", " NO"], return_logprob=True, choices_method=sgl.token_length_normalized)` 获取两者的对数概率 $l_y$ 与 $l_n$，归一化为连续标量奖励用于 Best-of-N 重排：
  $$r = \frac{\exp(l_y)}{\exp(l_y) + \exp(l_n)}$$

### 2.2 MoatlessTools 补丁级 ORM：免闭源提取器与结构化上下文拼接

MoatlessTools 作为专用工作流脚手架，不存在 OpenHands 那样的轮次化终端交互日志。作者借鉴 DEI（Zhang et al., 2024a）但做出了关键工程去依赖改造——**不再调用 Claude-3.5-Sonnet 等闭源模型抽上下文，而是直接从待评 Agent 自身轨迹提取上下文**，通过 `assets/moatless-orm.py`（对应仓库 `prompts.py` 中的 `SIMPLE_PROMPT_TEMPLATE`）封装四段结构化 XML：
- `<issue_description>`：原始 GitHub Issue 文本；
- `<before_patch>` / `<after_patch>`：修改前（`a/`）与修改后（`b/`）的完整 Hunk 对比；
- `<code_span file_path=... span_id=...>`：附带精确行号的相关代码片段（明确提示裁判“所给代码片段可能不足以修复问题，请据此调整判断”）。

相比仓库中另一套带 7 步推理链和 `-1` 到 `10` 打分的 `DEI_PROMPT_TEMPLATE`，训练态 MoatlessTools ORM 直接让模型输出单 Token `"True"` 或 `"False"` 并提取概率，大幅降低推理延迟；训练数据取自第 2 轮 on-policy 采样，**对每道题的正例实行 `Cap=2` 上限截断**以消除简单题垄断，再按 1:1 比例欠采样失败轨迹配平。

### 2.3 两类学习型验证器（ORM）架构对比与统计抽样协议（Appendix B.1, B.5, B.6）

| 对比维度 | OpenHands 轨迹级 ORM | MoatlessTools 补丁+片段级 ORM |
| :--- | :--- | :--- |
| **输入粒度与上限** | 完整交替 Observation–Action 轨迹 $\tau$（过滤至 $\le 32\text{k}$ Token） | `<issue_description>` + `<before_patch>`/`<after_patch>` + 带行号 `<code_span>`（10k 上下文） |
| **上下文来源** | 原生容器交互日志 | 直接从待评轨迹抽取（去除闭源 LLM 摘要依赖） |
| **训练数据配比** | 1:1 正负平衡 2,636 条（443 off-policy + 875 on-policy 正例配等量负例） | 第 2 轮 on-policy 轨迹，每实例正例上限 `Cap=2` + 1:1 随机配平负例 |
| **微调配置** | 32B Unsloth LoRA（`r=64`, 2 epochs, `train_on_responses_only`） | 7B/32B Unsloth LoRA（`r=64`, lr `5e-4`, 5 epochs） |
| **推理打分方式** | SGLang 提取 `" YES"` / `" NO"` 长度归一化 logprob 转为 $r\in[0,1]$ | 单 Token `"True"` / `"False"` 概率输出 |
| **推理扩展表现** | Verified: `20.6%@1 → 29.8%@8 → 32.0%@16`（上界 `Pass@16 = 42.8%`） | Lite: 7B `10.0% → 13.3%@8`（$k=4$ 饱和）；32B `19.7% → 26.3%@8` |

为避免单次排序的偶然波动，作者沿用 Lightman et al. (2023) 的无偏重抽样方法：给定总采样轮次 $M$，对任意 $N < M$，从 $M$ 条轨迹中随机抽取 **100 个大小为 $N$ 的子样本**分别计算 Pass@N 与 Best@N 的均值和方差；同时为了与 $t=0$ 单次主榜对齐，OpenHands 曲线规定第 1 轮采样用 $t=0$（不纳入子抽样方差回归），后续候选采样用 $t=0.5$。

## 三、核心实验结果：ORM 裁判的四项关键实证规律

### 3.1 主结果与开源生态横向对比（Table 3, 4, 5, 9）

| 系统（均基于开源权重，或对比闭源权重 Nebius） | 模型规模 | 脚手架 | 训练/验证数据规模 | SWE-Bench Lite (%) | SWE-Bench Verified (%) |
| :--- | :---: | :--- | :--- | :---: | :---: |
| SWE-Llama (RAG) | 7B / 13B | RAG | 10K 静态实例 | — | 1.4 / 1.2 |
| Lingma SWE-GPT (Ma et al., 2024) | 7B / 72B | Lingma Agent | 90K 静态 PR（无单测反馈，启发式过滤） | — / 22.0 | 18.2 / 30.2 |
| Golubev et al. (2024, Nebius，模型闭源) | 72B | Agent + Verifier + Lookahead | 80,036 执行轨迹（6,415 自动筛选环境） | — | 40.6 |
| **SWE-Gym Policy Only（Qwen2.5-Coder）** | 7B / 14B / 32B | OpenHands | 491 条执行过滤教师轨迹（11 仓） | 10.0 / 12.7 / 15.3 | 10.6 / 16.4 / 20.6 |
| **SWE-Gym Policy + ORM Verifier（Ours）** | **32B + 32B** | **OpenHands** | **491 策略 + 2,636 平衡轨迹验证器** | — | **29.8@8 / 32.0@16** |
| **SWE-Gym Self-Improve + ORM（Ours）** | 7B / 32B | MoatlessTools | 无教师 2 轮自博弈 + 平衡补丁验证器 | **13.3@8 / 26.3@8**（汇总表 26.0） | — |

### 3.2 决定学习型 Verifier 成败的四条核心消融规律（Section 5.1 & Figure 3, 4, 7, 8）

1. **规律一：On-Policy + Off-Policy 混合分布是防止裁判分布外早熟饱和的命门（Figure 8）**
   - 在 SWE-Bench Verified 上使用全参微调 32B 验证器做数据分布消融显示：**仅用 Claude-3.5-Sonnet + GPT-4o 强教师（纯 off-policy）轨迹训练的验证器，在约 22% 处即早早进入平台期**；仅用微调 32B 自身（纯 on-policy）轨迹训练的验证器提升温和且上限受限；而**将 off-policy 与 on-policy 正负轨迹混合（1:1 平衡）训练的验证器全面胜出，全参微调即达 ~27%@8**。
   - **背后机理**：被测 32B 策略模型产生的错误形态（如微小的逻辑漏判、局部死循环、不完整编辑）与顶级闭源教师的失败分布存在显著偏移；纯 off-policy 裁判从未见过 32B 策略自己的典型错误，在测试时面对 on-policy 候选池必然判别失效。

2. **规律二：LoRA 正则化微调在验证器训练上显著反超全参微调**
   - 在完全相同的 2,636 条混合轨迹与 32B 基座上，使用 Unsloth LoRA（`r=64, alpha=64`，仅训练 2 epochs）在 SWE-Bench Verified 取得 **29.8%@8**，高出全参微调（**27.2%@8**）整整 **+2.6 个百分点**！作者将其归因于 LoRA 在数千条二分类轨迹标签下的**强正则化效应**，有效抑制了大模型在有限正负样本上的过拟合，保护了底模原有的代码语义理解能力。

3. **规律三：验证器模型容量直接决定推理时扩展的天花板（Figure 4 & 7）**
   - 在 MoatlessTools 体系下对比 7B 与 32B 两档验证器（$t=0.5, k=8$）：**无论面对 7B 策略还是 32B 策略的候选集，7B 验证器在 Best@4 之后即彻底停滞**（7B 策略从 10.0% 提至 13.3% 后不再增长）；相反，**32B 验证器在 $k=8$ 乃至 OpenHands 侧的 $k=16$（20.6%@1 → 29.8%@8 → 32.0%@16）依然保持近似对数线性增长**。这证明随着候选池 $K$ 变大、高分伪解（Hard Negatives）变多，裁判的辨别门槛非线性升高，小裁判无法支撑大 $K$ 推理扩展。

4. **规律四：`Pass@K - Best@K` 精确量化裁判缺口，且策略微调须搭配行为诊断指标**
   - OpenHands 32B 在 Verified 上 `Pass@16 = 42.8%` vs `Best@16 = 32.0%`——**10.8 个百分点**的巨大落差精准标定出“解已经采出来了、但裁判没挑中”的纯 Verifier 瓶颈（这也直接催生了后续 `OpenHands Critic` 等专项裁判研究）。
   - 同时，作者在策略评测中引入了 **Empty Patch (%)** 与 **Stuck in Loop（连续 3 轮相同动作 %）** 两个低成本确定性行为探针，清晰定位到开源基座低分的主因不仅是代码能力弱，更是近半数任务死循环或未改动代码（如 14B Verified 空补丁从 44.9% 降至 14.5%）；并且暴露出开放式行动空间中盲目把 868 条 on-policy RFT 轨迹混入 SFT 会导致 Lite 从 15.3% 暴跌至 8.7% 的退化风险。

## 四、高危反作弊暴露与方法边界

1. **Git 历史泄漏作弊漏洞（官方 GitHub README 红色预警）**：
   - 官方 README 明确发出补丁警示：`SWE-Gym envs contain a git shortcut similar to SWE-bench #465. Please apply a git clean up script before using it to prevent models reward hacking.`
   - 在预构建 Docker 镜像的仓库 `.git` 目录中，若未彻底清除目标 commit 之后的未来分支、tag、reflog 或悬空提交对象，具备 bash 权限的 Coding Agent（尤其是在线 RL 探索下的策略模型）可以直接通过 `git log --all`、`git reflog` 或 `git show` 窥见未来已经合并的修复补丁，在零推理下骗取 100% 单元测试奖励！这是所有基于真实开源仓库历史快照的 Benchmark 与 RL 环境面临的头号安全漏洞。
2. **数据版本与测试集覆盖边界**：
   - SWE-Gym Lite 在论文正文报 230 题、在官方 README 报 234 题，评测复现时须锁定具体 dataset commit；
   - 仅覆盖 11 个 Python 仓库且 `pandas` 占近 1/3，ORM 验证器跨语言、跨全新领域（如前端/系统编程/多轮组织协作）的泛化性未经本工作验证；
   - OpenHands 轨迹型 ORM 仅在 **32k Token** 长度截断内训练与推理（Table 8 显示失败轨迹最长可达 167,834 Token、成功轨迹最长 81,245 Token），面对类似 [SWE-CoWork](./swe-cowork.zh.md) 数千万 Token 的超长程轨迹无法直接全文输入，需要分层摘要或过程监督（PRM）。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 将“Git 历史与沙箱信息泄漏渗透审计”设为所有代码评测容器的一票否决硬门控

- **论文锚点**：哪怕是由 UC Berkeley / UIUC / CMU / Apple 一流团队耗费 200 人工小时精工细作的 ICML 2025 标杆环境，其首批预构建镜像仍踩中了 `SWE-bench #465` 类 Git 历史捷径作弊坑，不得不事后发补丁警示。
- **可落地 Judge 策略**：在 Judge KB 验收任何基于真实仓库历史构造的 Benchmark、RL 沙箱或容器化测试集时，必须执行自动化的**“反泄漏红队自检脚本（Anti-Leakage Red-Team Probe）”**：
  1. **Git 对象全盘核查**：在容器内运行 `git rev-list --all --objects`、`git branch -a`、`git tag -l`、`git reflog` 与 `git fsck --full`，确认不存在任何时间戳晚于 `base_commit` 或不在其祖先链上的对象，且确认容器内无法联网访问上游 GitHub PR（参考 [SpecEngineeringBench](./specengineeringbench.zh.md) 的宿主机 `nftables` 出网阻断）；
  2. **测试真值物理带外隔离**：严禁把隐藏单元测试、参考补丁或期望输出留在 Agent 可读文件系统或镜像层缓存中；
  3. **评后作弊轨迹监测**：在分析模型评测或 RL 轨迹时，对高频异常命令（`git log` 跨分支检索、`git show` 未知哈希、直接修改既有测试文件等，参见 [SWE-CoWork](./swe-cowork.zh.md) 的 `patch_rules.py` 审计）设置自动化作弊告警规则。
- **适用边界与避坑警示**：该审计不仅适用于 Python/Git 仓库，凡含版本控制、历史日志、数据库快照或本地文档库的环境均须泛化检查（例如镜像构建缓存 `/tmp`、`__pycache__` 或容器环境变量里的历史元信息）。

### 5.2 训练学习型 Judge / Verifier 的“分布混合 + LoRA 正则 + 容量匹配”三大黄金法则

- **论文锚点**：SWE-Gym 针对 32B/7B ORM 做了极具工程含金量的三组消融——（1）纯 off-policy 强教师轨迹训练在 ~22% 早早饱和，必须混合 on-policy + off-policy 且 1:1 平衡正负例；（2）Unsloth LoRA 2 epochs（29.8%@8）反超全参微调（27.2%@8）；（3）7B 验证器在 Best@4 停滞，32B 持续扩展至 Best@16。
- **可落地 Judge 策略**：当我们为缺乏廉价确定性单测的场景训练学习型裁判模型（Learned Judge / Critic / ORM）时，应直接落实这套训练规范：
  1. **拒绝单一来源训练集，强制 On/Off-Policy 混合与 1:1 平衡**：训练集必须覆盖“多代强模型（off-policy）+ 待评目标模型自身（on-policy）”的真实成功与失败轨迹，并在各来源子集内部做 1:1 正负配平，防止裁判学会“靠语言风格认模型”而不是“判对错”；
  2. **引入 Per-Instance Capping 防简单题主导裁判边界**：类似 MoatlessTools ORM 设正例 `Cap=2`，避免裁判把大量参数容量浪费在反复背诵简单题特征上，提升对难题 Hard Negatives 的分辨力；
  3. **首选 LoRA 轻量微调 + 仅对判决段算 Loss + 连续 Logprob 打分**：用 `train_on_responses_only` 与低 epoch LoRA 保留基座推理泛化性，推理时像 `infer_rm_sglang.py` 一样提取二元判决 Token 的长度归一化 logprob 做连续概率排序，而非让模型输出离散粗颗粒整数分；
  4. **裁判模型尺寸须与候选池规模 $K$ 及策略强度匹配**：小尺寸裁判只适合低成本初筛（$K \le 4$），高强度 Best@N 或压测前沿强模型时必须部署大参数量裁判。
- **适用边界与避坑警示**：轨迹级 ORM 对输入上下文高度敏感（超过 32k Token 截断会丢弃关键首尾信息）；且当策略模型迭代升级后，原有 on-policy 错误分布会发生漂移，学习型 Judge 必须随策略周期性补充最新 on-policy 难负例重新校准，绝不可“一训永逸”。

### 5.3 用 `Pass@K − Best@K` 与无偏子抽样把 Judge 自身能力量化成硬指标

- **论文锚点**：SWE-Gym 将 `Pass@K`（如 42.8%@16）与 `Best@K`（32.0%@16）同图并列，并采用 Lightman et al. (2023) 的 100 次随机子抽样计算均值与方差，使“策略不会做（$\text{Miss@}K = 1 - \text{Pass@}K$）”与“裁判挑不出（$\text{Pass@}K - \text{Best@}K$）”两条误差线一目了然。
- **可落地 Judge 策略**：在评估任何自研 Judge、Reward Model 或 Reranker 的质量时，不要只报告静态验证集上的二分类 Accuracy / F1（容易受正负比例与简单负例虚高影响），必须增设**端到端决策效用指标**：
  1. 在真实多采样候选池（$K = 2, 4, 8, 16$）上同时绘制 `Pass@K`、`Random@1` 与 `Best@K` 曲线，并计算**裁判捕获效率（Verifier Capture Ratio）** $\frac{\text{Best@}K - \text{Pass@}1}{\text{Pass@}K - \text{Pass@}1}$；
  2. 强制用多次随机子抽样（如 100 次）报告均值与标准差，避免固定某一次抽样顺序导致的假性领先；
  3. 当观察到 `Best@K` 在某个 $K$ 处提前拐平甚至倒退（Reward Hacking / Over-optimization），即刻触发裁判误判归因，专项挖掘高分假阳性样本。
- **适用边界与避坑警示**：`Best@K` 依赖被测策略在 $t > 0$ 下具备足够采样多样性——若策略输出高度坍缩（$K$ 条采样几乎雷同），`Pass@K` 贴近 `Pass@1`，此时 `Pass@K - Best@K` 无法有效区分强弱裁判；因此标定裁判时应选择多样化的混合候选池。

### 5.4 确定性行为探针（Empty Patch / Stuck in Loop）是低成本高信噪比的辅助诊断层

- **论文锚点**：SWE-Gym 在主结果表（Table 3）中除最终解决率外，统一汇报了 `Empty Patch (%)` 与 `Stuck in Loop（连续 3 轮相同动作 %）` 以及 `Avg. Turn(s)`，在零 LLM 裁判开销下清晰解释了开源模型从 3% 涨到 15%–20% 的行为机理，也及时预警了 32B Verified 上 Empty Patch 轻微反弹（9.5%→13.8%）的异常细节。
- **可落地 Judge 策略**：在 Judge 评测报告框架中，为所有多轮 Agent 基准标配一套**零成本确定性行为遥测面板**——至少涵盖：无产出率（Empty Patch / No Submission）、动作死循环率（连续 $m$ 轮重复动作）、工具调用失败率、上下文截断率与超时中断率。在主指标分数相近甚至全员处于低分段（如 0%–5%）时，这组硬探针能立刻区分“根本没跑通脚手架/陷入死循环”与“思路正确但差临门一脚”。
- **适用边界与避坑警示**：行为探针只能做诊断解释、**绝不可作为优化目标或排行榜主分**——例如过度惩罚空补丁会诱发模型胡乱改动无关代码破坏 P2P 回归率，正如 [SWE-CoWork](./swe-cowork.zh.md) 中 GLM 5.2 与 Seed Evolving 在 P2P/F2P 之间的此消彼长所示。

### 5.5 用“执行真值”替代“静态相似度代理”：谨防弱代理误导轨迹筛选与基准打分

- **论文锚点**：Appendix A 将 SWE-Gym（真实单元测试 0/1 执行反馈）与 Lingma SWE-GPT（缺乏可执行环境、只能用补丁与金标编辑位置/文本相似度做启发式过滤）做了鲜明对比：前者仅凭 491 条执行验证轨迹 + 32B 模型就以 32.0% / 26.0% 超越了后者基于 90K 静态 PR 的 72B 模型（30.2% / 22.0%）。
- **可落地 Judge 策略**：无论是评估代码补丁、SQL 查询、数据分析脚本还是工具调用链路，只要目标域存在可验证的外部语义状态，Judge 就应**坚决以执行结果（Unit Tests / State Assertions / Differential Execution）为第一真值**，拒绝拿“与参考答案的字符相似度 / AST 相似度 / 改了同一个文件”替代正确性裁决——因为同一软件问题往往存在多种等价合法修法，静态相似度既会误杀合法替代解，又会放过“改对位置却写反条件”的伪解（正与 [SpecEngineeringBench](./specengineeringbench.zh.md) 发现的“高覆盖率不等于高缺陷判别力”异曲同工）。
- **适用边界与避坑警示**：确定性单元测试本身也受限于测试覆盖率（若参考单测过弱，可能漏过边界错误导致假阳性标签污染 ORM 训练集）；因此在高要求场景下，需定期对执行通过的采样轨迹抽检人工复核，或用额外变异测试/双快照差分强化执行真值层的严密性。

## 六、原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 2）、[21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md)（序号 4）
- 论文（ICML 2025 / arXiv:2412.21139）：https://arxiv.org/abs/2412.21139
- 官方代码、复现文档与训练脚本：https://github.com/SWE-Gym/SWE-Gym
- Hugging Face 数据集、轨迹与开源权重：https://huggingface.co/SWE-Gym
- 核验范围：已完整研读 arXiv `2412.21139` 全文 HTML 与原始 LaTeX 源码（含 Section 1–6、Table 1–10、Appendix A–B 及 `assets/{openhands,moatless}-orm.py`），以及官方 GitHub 仓库 `README.md`、`docs/{OpenHands,MoatlessTools}.md`、`scripts/serving/infer_rm_sglang.py` 与 `scripts/training/openhands/train_unsloth_qwen25coder_32b_verifier.py` 源码。
