---
title: AI Can Learn Scientific Taste
short_name: Scientific Taste (RLCF)
year: 2026
authors: Shanghai Innovation Institute, OpenMOSS Team & Fudan University (Jingqi Tong, Mingzhe Li, Hangcheng Li, Xinchi Chen, Jun Zhao, Xipeng Qiu et al.)
tags:
- 真值与参考解
- 行为探针与筛选
- 多智能体与实验编排
category: 20-auto-research
one_liner: 借大规模同域同期引用偏序与多维控制集构造品味监督，并用循环赛 GRPO 优化开放立意生成。
links:
  paper: https://arxiv.org/abs/2603.14473
  code: https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste
  blog: https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/
  dataset: https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste
---

# AI Can Learn Scientific Taste

[English](./scientific-taste.md) | **中文**

> **核心提要**：本文是 Auto-Research 领域论证**“科学品味（Scientific Taste）可学习且可缩放”**的代表性实证工作。针对现有 AI Scientist 聚焦执行（“怎么做”）而缺乏选题直觉（“什么值得做”）、以及开放研究任务既无 RLVR 客观标准答案又难靠昂贵 RLHF 捕捉长期社区共识的双重困境，作者提出 **RLCF（Reinforcement Learning from Community Feedback）** 三阶段范式：先从 210 万篇 arXiv 论文构造 **720,341 对**同子类同期引用偏序数据（**SciJudgeBench**），再用 GRPO 训练生成式裁判 **Scientific Judge**（30B 版本在主测试集以 **82.7%** 超越 GPT-5.4 Thinking 的 81.6%，且跨时间、跨学科、跨 ICLR/Altmetric/bioRxiv 稳定泛化），最后以 4B 轻量裁判驱动 **Comparison-Based GRPO（组内全循环赛胜率奖励）** 对齐开放式立意生成器 **Scientific Thinker**，使 30B 模型对前沿闭源模型（GPT-5.2、GLM-5、Gemini 3 Pro）的平均胜率从 **30.3% / 27.8%** 跃升至 **54.2% / 54.2%**。对 Builder 而言，其偏序数据去混淆构造、最小费用流配平采样以及循环赛提案筛选机制，为构建开放域高价值题目与数据集提供了系统工程样板。

## 研究动机与“科学品味”的形式化定义

现有 AI Scientist 工作主要集中在**文献检索**（如 Deep Research、Search-R1）与**实验执行**（如 MLE-bench、The AI Scientist-v2、Agent Laboratory），本质上解决的是“给定方向后如何落地”。然而人类研究发现（Si et al., 2024），LLM 虽然能生成表面新颖的构想，却难以区分真正具有长期学术价值的突破口与“新颖但琐碎”的平庸想法。作者援引休谟（Hume）关于“合格评判者共同裁决构成品味标准”以及康德（Kant）“共通感（*sensus communis*）”的观点，指出科学品味并非纯粹主观偏好，而是在科学共同体长期交互与复用中自然涌现的共识信号——其最具代表性的可观测代理就是**长期引用（Citations）**。

为使“品味”可计算、可训练，论文给出了三层递进的数学形式化定义：

1. **潜在长期影响力（Potential Impact）**：设论文 $p$ 发表后第 $t$ 年获得的新增引用数为非负随机变量 $c_t(p)$，其累计期望影响力定义为：
   $$I(p) = \lim_{N \to \infty} \sum_{t=1}^{N} \mathbb{E}[c_t(p)]$$
   一个关键数学细节是：对于某些经典奠基论文，级数 $I(p)$ 本身可能发散至 $+\infty$。作者在 Appendix D 中严格证明（Proposition 1），即使 $I(p_a) = I(p_b) = +\infty$，只要有限期差值序列 $\Delta_N = I_N(p_a) - I_N(p_b) = \sum_{t=1}^N (\mathbb{E}[c_t(p_a)] - \mathbb{E}[c_t(p_b)])$ 在 $\mathbb{R} \cup \{+\infty\}$ 中存在极限（例如存在时刻 $T$ 使此后 $d_t \ge 0$），**成对偏序关系 $p_a \succ p_b \iff \lim_{N\to\infty}\Delta_N > 0$ 依然严格良定义**。这一证明从根本上说明：在开放域长期价值建模中，**成对相对排序比绝对标量打分在数学上更稳健**。
2. **判断能力（`JudgeCap`）**：设 $\mathcal{D}$ 为同领域、同期配对论文分布，真实偏序标签 $y(p_a, p_b) = \mathbb{1}[I(p_a) > I(p_b)]$，模型 $\theta$ 的判断力定义为期望成对准确率：
   $$\textsc{JudgeCap}(\theta) = \mathbb{E}_{(p_a, p_b) \sim \mathcal{D}} \Big[\mathbb{1}\big[\textsc{Judge}_\theta(p_a, p_b) = y(p_a, p_b)\big]\Big]$$
3. **立意能力（`ThinkerCap`）**：给定种子参考论文 $s \in \mathcal{S}$，模型 $\phi$ 生成后续研究构想 $\textsc{Thinker}_\phi(s)$，其立意能力定义为生成构想的期望潜在影响力：
   $$\textsc{ThinkerCap}(\phi) = \mathbb{E}_{s \sim \mathcal{S}}\Big[I\big(\textsc{Thinker}_\phi(s)\big)\Big]$$

将三者统一，拥有强科学品味的 AI 系统需同时具备高 `JudgeCap` 与高 `ThinkerCap`。在训练范式定位上，论文清晰区分了三种路线：**RLVR** 绑定可精确验证的客观真值（数学/代码），难以迁移至开放科研立意；**RLHF** 依赖昂贵个体标注，既难大规模扩展，也难以反映跨年演化的共同体共识；而 **RLCF（Reinforcement Learning from Community Feedback）** 直接将大规模自然涌现的社区长期行为信号转化为可扩展的偏序监督。

## RLCF 框架与 SciJudgeBench 大规模偏序数据工程

RLCF 由“社区偏好构造 → 生成式裁判建模 → 比较式立意对齐”三阶段闭环构成：

```text
Stage 1: 社区反馈偏序构造 (SciJudgeBench)
  2.9M arXiv 全库 ─▶ 2.3M 含引用 ─▶ 2.1M (截至2024) 论文池
      │  同子学科 + 相近发表窗口 + c_hi - c_lo >= 8 & 相对差 >= 30%
      ▼
  720,341 训练对 (仅保留 Title + Abstract + Published Date)
      │
Stage 2: 偏好建模 (Scientific Judge, GRPO)
      ▼
  输入 (Paper A, Paper B) ─▶ 采样 G=8 条 <think>推理</think><answer>A/B</answer>
      │  二元奖励 r_i ∈ {0, 1}，MS-SWIFT GRPO (β=0.03, ε=0.20, ε_high=0.25)
      ▼
  冻结生成式裁判 SciJudge (如 SciJudge-Qwen3-4B / 30B)
      │
Stage 3: 开放域立意对齐 (Scientific Thinker, Comparison-Based GRPO)
      ▼
  种子论文 s (4,000 篇 2025.1–7 高引论文) ─▶ 策略采样 G=8 个候选构想 {o_1,...,o_8}
      │  SciJudge 执行组内全循环赛 C(8,2)=28 场成对比较 ─▶ 胜率奖励 r_i ∈ [0, 1]
      ▼
  GRPO 更新策略 (β=0.001, lr=5e-7) ─▶ SciThinker (4B / 30B)
```

从数据集构造（Builder）视角看，**Appendix A 披露的 SciJudgeBench 数据清洗、阈值分层与配平抽样工程极具参考价值**：

### 1. 训练数据漏斗与显式学科分类
- **源池清洗**：收集截至 2025 年 12 月 7 日的 **290 万篇** arXiv 论文元数据，其中成功获取引用数的有 **230 万篇**，截取截至 2024 年底发表的 **210 万篇**作为训练论文池（严格与 2025 年时间 OOD 测试集隔离）。每条记录仅向模型暴露**标题、摘要与发表日期**（隐去作者、机构与正文），避免直接泄露显式署名。
- **四级学科映射**：依据 arXiv 主类别划分为 4 个顶层学科——`Computer Science`（39 个子类）、`Physics`（51 个子类）、`Mathematics`（30 个子类）以及 **`Others`**（论文特别说明并非杂项残余桶，而是显式聚合了 `Economics`、`EESS`、`Quantitative Biology`、`Quantitative Finance` 与 `Statistics` 共 30 个子类）。
- **配对阈值与自然偏斜**：在同子类、相近发表时间窗口内配对，令 $c_{\mathrm{hi}}, c_{\mathrm{lo}}$ 分别为较高与较低引用数，保留满足**绝对差 $c_{\mathrm{hi}} - c_{\mathrm{lo}} \ge 8$ 且相对差 $(c_{\mathrm{hi}} - c_{\mathrm{lo}})/c_{\mathrm{hi}} \ge 0.30$** 的样本对。最终得到 **720,341 对**（即 1,440,682 条配对级论文记录；单篇论文可在多个配对中复用，非独立论文去重数）。各学科分布极不均衡：**Physics 占 598,426 对（83.1%）**，CS 75,530 对（10.5%），Math 32,182 对（4.5%），Others 14,203 对（2.0%）。

### 2. 多维评测集与反混杂控制集的精细抽样
为确保测试集既有高信噪比又杜绝捷径与泄漏，作者针对不同验证目的设计了六套独立构造规则：

| 测试子集 | 规模 | 论文去重与隔离策略 | 配对匹配键与信噪比阈值 | 平衡与抽样算法 |
| :--- | :---: | :--- | :--- | :--- |
| **Main (In-Domain)** | 1,000 对（源自 8,830 对源池） | 全源池论文与训练集**论文级严格不交** | 同子类同期；更严阈值 $c_{\mathrm{hi}}-c_{\mathrm{lo}} \ge 32$ 且相对差 $\ge 50\%$ | **最大余数法（largest-remainder）**对齐年份/学科，**最小费用流（min-cost-flow）**联合匹配年份×学科×答案精确 500A/500B，单元格内按确定性哈希选取，并监控前两级子类对与引用差分位数分布 |
| **Temporal OOD (2025)** | 904 对（1,808 篇独立论文） | 2025 年发表，与训练期完全时间隔离；基于 2026-07-22 NASA ADS 快照；无论文复用 | 同自然月 + 相同有序前两级 arXiv 子类；相对差 $\ge 50\%$，绝对差采用**学科自适应阈值网格** $\delta_g \in \{12,\dots,32\}$（CS/Physics 选 32，Math/Others 选 12） | 每科设上限（CS 300、Physics 300、Math 200 [实得 104]、Others 200），按月均衡抽样并精确配平 452A/452B |
| **ICLR Metric OOD** | 611 对（2017–2026） | 同年同行评审投稿 | 先按年剔除审稿人**平均信心最低 50%** 与**评分方差最高 50%** 的噪声稿件，仅留每年均分 Top 10% 与 Bottom 10%（每侧上限 75 篇），中位分差 6.1/10 | 按中位数切分后半区内随机打乱一一配对 |
| **Altmetric Metric OOD** | 599 对（1,198 篇独立论文） | 从 8,830 对主源池抽取（13,360/17,660 条有分），无全局论文复用 | 同前两级子类 + 同年；关注度绝对差 $\ge 96$ 且相对差 $\ge 50\%$ | 顺序无复用配对，近似平衡（300A/299B） |
| **Author & Institution Control** | 541 对（1,082 篇独立论文） | CSRankings 教授 2015–2024 arXiv 论文（排除主源池重叠） | **同一位教授 + 同季度 + 同前两级子类**；NASA ADS 引用差 $\ge 12$ 且相对差 $\ge 50\%$ | **最大基数无重叠匹配（maximum-cardinality non-overlapping matching）**，271A/270B |
| **Embedding Topic Control** | 245 对 | 从主源池重配对，排除原主源池已出现配对 | 同顶层学科 + 同前两级子类 + 同年；`Qwen3-Embedding-8B` 标题+摘要余弦相似度 $\ge 0.70$（中位 0.749），引用差 $\ge 32$（中位 64） | 非重叠配对，123A/122B |
| **bioRxiv Biology OOD** | 160 对 | 训练集完全未覆盖的生物学预印本平台 | 同生物子学科；绝对引用差 $\ge 24$ 且相对差 $\ge 75\%$（中位差 134） | 同常规配对逻辑 |

### 3. Scientific Thinker 的种子数据构造
在 Stage 3 立意训练中，作者选取 **2025 年高引论文**作为种子输入：训练集包含 2025 年 1–7 月的 **4,000 篇**种子论文；评测集分为域内（同期 **200 篇**）与时间 OOD（2025 年 8–12 月 **200 篇**）。提示词（Appendix C.1）要求模型基于种子论文核心思想进行启发式思考，不必拘泥原任务场景，可改进缺陷、跨领域迁移或提出新问题，最终严格输出适中长度的 `Title:` 与 `Abstract:`。

## 训练机制：生成式 Judge 与 Comparison-Based GRPO 立意生成

### 1. Stage 2：Scientific Judge 的 GRPO 训练
模型基于 MS-SWIFT 框架使用 GRPO 进行单 epoch（`epoch=1`）训练。与传统黑盒标量 RM 不同，Scientific Judge 被训练为**生成式推理裁判**：Prompt 给定固定参考日期（`Today is 2025-12-10`）及两篇论文的发表日期、标题与摘要，要求模型先在 `<think>...</think>` 中自主构建评判维度与对比推理，再在 `<answer>A/B</answer>` 中输出单字母裁决。每个 Prompt 采样 $G=8$ 条轨迹，奖励为严格二元正确性 $r_i \in \{0, 1\}$，组内标准化优势 $\hat{A}_i = (r_i - \operatorname{mean}(\mathbf{r}))/\operatorname{std}(\mathbf{r})$，采用非对称裁剪目标（$\epsilon = 0.20, \epsilon_{\text{high}} = 0.25$）与 KL 约束（$\beta = 0.03$），学习率 `8e-7`（Cosine 调度、5% warmup）、有效 batch size 128、最大输入 2048、最大补全 4096、`temp=1.0, top_p=0.85`。算力规模按参数量从 32 张（1.5B）扩展至 64 张（3B–7B）与 128 张（$\ge 14\text{B}$）H200 等效 GPU（DeepSpeed ZeRO-2/3 + vLLM）。

### 2. Stage 3：Comparison-Based GRPO 与组内全循环赛
开放式研究立意没有标准答案，且直接要求 RM 给单个构想打绝对分极易出现标尺漂移与分数塌缩。作者提出 **Comparison-Based GRPO**：
- 给定种子论文 $x$，策略 $\pi_\theta$（基座为 `Qwen3-30B-A3B-Thinking-2507` 与 `Qwen3-4B-Thinking-2507`）采样 $G=8$ 个候选研究构想 $\{o_1, \dots, o_G\}$；
- 冻结的轻量裁判 **`SciJudge-Qwen3-4B`**（注意：即便训练 30B 推理模型，也仅需 4B 裁判！）对组内所有候选执行**全循环赛（Round-Robin Tournament）**，共进行 $\binom{8}{2}=28$ 次两两比较（比较 Prompt 移除了具体发表日期，并显式假设两篇论文“同时发表”）；
- 每个构想的标量奖励为其组内胜率：
  $$r_i = \frac{1}{G-1}\sum_{j \ne i} s(o_i, o_j), \qquad s(o_i, o_j) \in \{0, 1\}$$
- 随后直接代入标准 GRPO 目标更新策略（constant lr `5e-7`、warmup 0.1、batch 128、$\beta = 0.001$、最大补全长度扩至 `8192` 以容纳深度思考链、`top_p=0.9`）。

## 实验全景：缩放规律、跨维泛化与立意进化实证

### 1. Scientific Judge 主测、时间/指标/跨领域泛化全景
论文对所有配对测试强制采用**双序一致率（Position-Swap Consistency）**评测：交换 A/B 顺序测两次，仅当两次预测一致且均正确才计 1 分。下表汇总了核心模型家族与前沿闭源基线的全面表现（%）：

| 模型 | CS | Math | Physics | Others | **主测均值** | **2025 Temporal OOD (904对)** | **CS-Only 泛化总分** | **ICLR (611对)** | **Altmetric (599对)** | **bioRxiv (160对)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Qwen3-4B-Instruct | 58.1 | 71.1 | 51.8 | 55.8 | 58.1 | 64.7 | 58.1 | 65.3 | 70.5 | 53.1 |
| **SciJudge-Qwen3-4B** | 78.6 | 82.8 | 74.1 | 75.5 | **77.3 (+19.2)** | **80.9 (+16.2)** | **68.9 (+10.8)** | **79.4 (+14.1)** | **82.6 (+12.2)** | **56.3 (+3.1)** |
| Qwen3-30B-A3B-Instruct | 73.4 | 79.9 | 64.4 | 63.9 | 69.7 | 71.7 | 69.7 | 76.8 | 78.1 | 65.0 |
| **SciJudge-Qwen3-30B** | 83.5 | **89.7** | **81.2** | 77.4 | **82.7 (+13.0)** | **83.1 (+11.4)** | **76.4 (+6.7)** | **88.5 (+11.8)** | **86.3 (+8.2)** | **70.6 (+5.6)** |
| Qwen2.5-1.5B → SciJudge | 4.0→60.1 | 6.4→66.7 | 5.3→60.3 | 5.8→62.0 | 5.3→**61.9** | 23.3→**66.3** | 5.3→**55.2** | 1.6→**73.7** | 8.2→**63.1** | 5.0→**42.5** |
| Qwen2.5-3B → SciJudge | 22.2→73.4 | 36.3→80.4 | 27.1→70.6 | 28.4→68.3 | 28.0→**72.8** | 25.1→**65.9** | 28.0→**68.2** | 15.2→**78.4** | 28.0→**76.3** | 12.5→**55.0** |
| Qwen2.5-7B → SciJudge | 48.0→75.8 | 53.9→85.8 | 48.8→73.2 | 51.4→74.0 | 50.2→**76.6** | 47.1→**68.8** | 50.2→**72.2** | 46.6→**78.2** | 59.3→**79.0** | 36.3→**61.9** |
| Qwen2.5-14B → SciJudge | 53.2→80.2 | 70.1→86.8 | 56.2→77.1 | 55.8→77.4 | 58.2→**79.9** | 56.1→**72.5** | 58.2→**79.6** | 42.6→**85.4** | 67.1→**84.1** | 50.6→**64.4** |
| Qwen2.5-32B → SciJudge | 62.5→82.7 | 73.5→86.8 | 60.3→79.4 | 60.1→78.4 | 63.5→**81.5** | 59.3→**73.9** | 63.5→**81.8** | 58.4→**84.8** | 71.0→**83.0** | 46.9→**68.1** |
| Llama3.1-8B → SciJudge | 47.6→58.9 | 53.9→62.8 | 45.3→54.7 | 38.9→57.2 | 46.3→**57.9** | 45.5→**58.7** | 46.3→**55.5** | 46.6→**68.9** | 49.1→**64.9** | 28.8→**38.8** |
| **GPT-5.4 Thinking** | **87.5** | 84.8 | 77.4 | **78.4** | 81.6 | — | — | — | — | — |
| MiniMax-M3 / GLM-5.1 / DS-v3.2 Thinking | 86.7/84.3/73.0 | 83.8/80.9/76.0 | 72.9/68.8/63.2 | 72.6/75.0/65.4 | 78.5/76.4/68.7 | — | — | — | — | — |

核心定量规律极其清晰：
- **数据量与参数量双缩放**：随着训练样本量增加，测试准确率呈近似**对数线性（log-linear）上升**；Qwen2.5 家族从 1.5B 到 32B 训练后严格单调提升（61.9% → 72.8% → 76.6% → 79.9% → 81.5%）；**`SciJudge-Qwen3-30B` 以 82.7% 均值反超 GPT-5.4 Thinking（81.6%）**，尤其在 Math（+4.9 pp）和 Physics（+3.8 pp）显著领先。
- **跨学科迁移甚至出现“以少胜多”现象**：仅在 **CS 单学科**（75,530 对，仅占全集约 10.5%）训练的 `SciJudge-Qwen2.5-32B`，跨全科均值竟达 **81.8%**（反超全量训练的 81.5%），且在未见的 Math（87.3%）、Physics（79.1%）、Others（78.9%）上全面上涨，说明科学品味包含强跨学科共通模式，且全量集中 83.1% 的 Physics 占比并非最优配比。
- **反记忆与反混杂强验证**：针对预训练截断时间质疑，Appendix B.6 划出严格晚于 Qwen3-2507 发布日（2025-07-30 / 08-06）的 **2025 年 9–12 月子集（194 对）**，Qwen3-4B（68.6%→80.4%）与 Qwen3-30B（69.6%→81.4%）均取得 **+11.9 pp** 增益，与 1–7 月绝对水平（80.9% / 83.4%）几乎无衰减；在同教授同机构控制集（541 对）与高相似主题控制集（245 对）上，增益稳健维持在 **+8.3 至 +11.8 pp**。
- **通用能力无损（Table 12）**：在 MMLU-Pro、GPQA、MATH、GSM8K、SimpleQA 上，Qwen3-4B 变动在 −0.5 至 +0.6 pp 之间，Qwen3-30B 均值变动仅 −0.22 pp。

### 2. Scientific Thinker 立意对齐结果
评测采用三强模型集成（GPT-5.2-high、GLM-5、Gemini 3 Pro，`temp=0`，50% 随机换序多数投票；该集成先在 SciJudgeBench 上核验准确率达 **84.4%**）：
- **RM 质量决定立意上限（Figure 5）**：以 `SciJudge-Qwen3-4B` 为裁判时，`SciThinker-30B / 4B` 对各自基座的域内胜率达 **81.5% / 76.5%**，时间 OOD 达 **83.0% / 76.0%**；若换用未训练基座 `Qwen3-4B-Instruct` 做裁判，30B 胜率明显滑落至域内 **73.0%**、OOD **70.5%**（尤其 OOD 差距扩大至 12.5 pp）。
- **直面前沿闭源模型（Table 7）**：

| 策略模型 | 评测集 | vs. GPT-5.2 | vs. GLM-5 | vs. Gemini 3 Pro | 平均胜率 (%) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Qwen3-30B-A3B-Thinking（基座） | In-Domain (200) | 37.5 | 33.0 | 20.5 | 30.3 |
| **`SciThinker-30B`** | In-Domain (200) | **61.0 (+23.5)** | **58.5 (+25.5)** | **43.0 (+22.5)** | **54.2 (+23.9)** |
| Qwen3-30B-A3B-Thinking（基座） | Temporal OOD (200) | 36.0 | 29.5 | 18.0 | 27.8 |
| **`SciThinker-30B`** | Temporal OOD (200) | **59.0 (+23.0)** | **61.0 (+31.5)** | **42.5 (+24.5)** | **54.2 (+26.4)** |

## 定性案例拆解、品味漂移风险与方法边界

精读 Appendix E 与 Appendix F 的完整推理轨迹，能看到主表数字背后极为关键的深层特征与隐患：

1. **Thinker 提案质量的“范式迁移”（Appendix E 三案例）**：
   - *案例 1（种子论文：`The Invisible Leash`）*：基座模型提议在预训练阶段注入合成高熵数据做“Distributional Priming”（落地成本极高）；`SciThinker-30B` 则提出 **UG-VR**——直接在现有 RLVR 训练期加入不确定性引导探索奖励，低摩擦、高复用且直击熵-奖励权衡，三名裁判一致判胜。
   - *案例 2（种子论文：`DianJin-R1`）*：基座提出用贝叶斯神经网络主动追问缺失财务数据的静态补全方案；`SciThinker-30B` 转向更具普适性的 **MarketFlow**（流式市场数据 + 轻量在线 GRPO 波动率自适应奖励校准）。
   - *案例 3（OOD 种子论文：`rStar2-Agent`）*：基座提出常规的多智能体协作委派框架（CoRAG）；`SciThinker-30B` 精准锚定固定工具集瓶颈，提出免重训动态新工具适配框架（**MetaAgent**）。
2. **摘要级立意隐藏的“实证幻觉”与执行断层（Ideation–Execution Gap）**：由于 Thinker 输出格式被限定为学术论文的 Title + Abstract，三个案例中模型均在摘要中“凭空写出”完整实验结论（如 *“Across math, code, and scientific tasks, UG-VR achieves dual improvement...”*）。这意味着当前闭环优化的只是**“论文立意包装与方向潜力”**，尚未接入任何真实代码执行与实验检验，存在向“高大上范式叙事 + 热门方法词（如 online GRPO）”过拟合的潜在风险。
3. **仅靠标题+摘要暴露的隐式品牌线索与叙事陷阱（Appendix F）**：尽管移除了作者与机构字段，在 `StructSense` vs `Gemini 2.5`、`GSPO` vs `Self-Foveate`、`Jukebox` vs `Neural MOS` 等案例中，`SciJudge-30B` 的思维链仍显式提取了摘要中残留的品牌锚点（如 *"Gemini branding from Google DeepMind"*、*"tied to Qwen3"*、*"OpenAI's reputation"*、*"jukebox.openai.com"*）作为高引依据；而在 `OpenCIL` vs `YOLOv11 Overview` 的失败案例中，4B 模型位置翻车，30B 模型虽双序一致却编造了看似严密但错误的故事（高估“新基准 + 提前 3 个月发表”，低估 YOLO 生态名的爆款效应）。
4. **方法适用边界**：引用信号天生带有延迟引爆（“睡美人”论文）与社区热点跟风偏置；仅看标题与摘要无法审查数学推导漏洞、实验伪造或工程可行性；学科粒度仍较粗，且未验证生成构想真实落地后的实验成功率。

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 用“自然社区偏序 + 多维分层匹配”解决开放域造题缺乏标量真值的难题
- **论文锚点**：Appendix D 证明了长期价值绝对值可能发散或难以标定，但同条件下的成对偏序严格良定义；Stage 1 将 210 万篇 arXiv 的自然引用转化为 72 万对同子类、同期偏序监督，绕开了昂贵的人工绝对分标注。
- **Builder 落地做法**：当我们构建开放域评测集（如科研立意、产品方案设计、复杂系统架构题、金融/法律分析题）或训练“造题筛选器”时，不必强行让专家给单道题或单份答案打 1–10 绝对分。应优先挖掘**业务或社区中自然沉淀的长期反馈信号**（如真实 PR 采纳/回滚、论文引用、开源库下载量、工单复开率、历史 Benchmark 被社区高频使用的题型），按**“同领域 + 同周期 + 显著差距双阈值（绝对差 + 相对差）”**配对构建偏序监督池。
- **边界与避坑**：自然社区信号必然存在高度长尾与学科/类目偏斜（如 SciJudgeBench 中 Physics 高达 83.1%，而 CS 单科训练反而在 Qwen2.5-32B 上达到更高跨科均值）。构建多领域偏序训练集时，**切忌按原始自然体量直接混合训练**，应按领域重要性做配额重采样或温度平滑，防止单一高产领域主导模型品味。

### 2. 训练/评测集分离必须坚持“实体级不交 + 更高信噪比阈值 + 最小费用流联合配平”
- **论文锚点**：Appendix A.3.1 在构造主测试集时没有简单随机切分，而是先对源池施加比训练集更严的信噪比门槛（引用差 $\ge 32$、相对差 $\ge 50\%$ vs 训练集 $\ge 8, \ge 30\%$），强制**论文级完全不交**（避免同一篇热门论文既出现在训练集又出现在测试集造成隐式泄漏），再用**最大余数法 + 最小费用流（min-cost-flow）**精确联合配平年份 × 学科 × A/B 答案分布（500/500）。
- **Builder 落地做法**：在构建任意成对偏好或对比型 Benchmark 时，将以下四步固化为数据集发布流水线的硬门槛：① **实体级去重隔离**（图连通分量或单文档级互斥，杜绝同一题源/同一代码库/同一文档跨 train/test 复用）；② **非对称信噪比门槛**（训练集可适度放宽以保规模，评测集必须拉高差距阈值以确保标签低噪、可区分）；③ **多维联合配平抽样**（使用整数规划或最小费用流同时对齐难度、年份、领域与标签位置，并输出分位数诊断报告）；④ **类别自适应阈值网格**（仿照 2025 Temporal OOD 的 $\delta_g$ 网格搜索，防止小众/低频类目被统一高阈值清零）。
- **边界与避坑**：拉高评测集阈值虽提升了信噪比，但也可能让评测集偏向“头尾分明”的容易对（例如 ICLR 只保留 Top 10% vs Bottom 10%）。在正式发布高区分度 Benchmark 时，应同时记录并分层报告**不同差距分位数（citation-gap deciles）**上的难度切片，防止中段精细区分能力被极端样本掩盖。

### 3. 在自动化造题（Auto-Problem Generation）中用“轻量专项裁判 + 组内循环赛”筛选高价值题目提案
- **论文锚点**：Stage 3 证明仅 **4B 参数**的精校生成式裁判 `SciJudge-Qwen3-4B`，通过组内 $G=8$ 全循环赛（$\binom{8}{2}=28$ 次两两比较）即可将 30B 推理模型对齐到击败 GPT-5.2 与 GLM-5（平均胜率从 30.3% 跃升至 54.2%），且显著优于未校准的同尺寸基座裁判（OOD 胜率 83.0% vs 70.5%）。
- **Builder 落地做法**：在自动化造题管线（给定种子文档/代码库/日志，先让生成器批量提出 $G$ 个候选任务构想）的**选题过滤层**，放弃高方差的单点打分 Prompt，改用**组内循环赛胜率排序（Round-Robin Tournament）**或瑞士轮近似筛选高价值提案；并且只需投入中等算力将团队沉淀的“好题 vs 坏题”偏序样本蒸馏成一个 **4B–8B 轻量专项选题裁判**，即可低成本在线引导更强的大参数造题生成器（与 [Data Taste / DatumWell](./data-taste-datumwell.zh.md) 的数据价值筛选思路高度互补）。
- **边界与避坑**：全循环赛计算复杂度为 $O(G^2)$，当候选池扩展至 $G > 16$ 时推理开销激增，工程上应先做语义去重与规则初筛，再在 Top-$K$ 候选上跑循环赛或采用 Elo/瑞士轮采样；同时务必监控**长度偏置与空话套话偏好**，避免循环赛奖励把造题器推向“题目包装华丽但缺乏硬核约束”的风格漂移。

### 4. 警惕纯文本元信息中的“品牌线索泄漏”，造题与筛选输入必须执行实体脱敏
- **论文锚点**：Appendix F 显示，即便已剔除作者与单位元数据，只要标题或摘要中保留了模型品牌名、机构网址或著名生态标签（如 `Gemini`、`Qwen3`、`OpenAI`、`YOLOv11`），模型依然会优先启用“名牌/大厂/爆款”捷径。
- **Builder 落地做法**：当利用真实论文、GitHub 仓库、生产报告构造评测任务或品味训练数据时，必须构建**两级实体脱敏管道**：① 结构化剥离作者、机构、仓库 URL、Star 数、发布渠道与 SOTA 榜单引用；② 对模型品牌词、项目代号执行占位符匿名化（如替换为 `Model-X`、`Framework-A`），并专门保留一小份“同作者/同机构 + 高语义相似主题”的去混淆验证切片，确保数据集测量的是问题与方法本身的内在含金量而非声望记忆。
- **边界与避坑**：过度脱敏可能破坏技术上下文（例如删除依赖库名称会导致无法判断生态兼容性）；因此应区分**声望/归属词**（机构名、商业产品名、个人姓名、GitHub 链接）与**技术事实词**（算子名、架构名、数学概念），仅脱敏前者。

### 5. 将“选题品味（Thinker）”与“沙盒可执行验证（Execution）”解耦拼接，弥合 Ideation–Execution Gap
- **论文锚点**：本文核心局限在于 Thinker 停留在摘要级假设生成，缺乏真实环境执行闭环（*ideation-execution gap*）；但从系统架构看，它恰恰补齐了现有可验证沙盒管线缺失的上游“方向选择”环节。
- **Builder 落地做法**：在构建端到端自动科研或自动 Benchmark 演化系统时，将整个流程拆解为**双环协同架构**：① **上游品味提案环**（借鉴本文 Comparison-Based GRPO 与循环赛裁判）负责从海量种子文献/需求中筛选低摩擦、高通用性、直击核心瓶颈的任务方向；② **下游可执行验证环**（结合 [AutoAutoResearch](./autoautoresearch.zh.md)、[Recursive Automated AI Research](./recursive-automated-ai-research.zh.md) 与 [EnvOpt](./envopt.zh.md) 的沙盒构造与执行验证）负责将构想转化为可运行环境、生成参考解与测试用例，并将**真实执行通过率、区分度与复现成本**回流给上游裁判，把“社区引用品味”升级为“**可执行 + 高价值**双约束品味”。
- **边界与避坑**：切忌直接用“摘要好看”的 Thinker 输出作为免检题目入库——未经过可执行校验与对抗探针测试的开放构想，极易包含隐蔽前提错误、不可落地假设或凭空虚构的实验指标。

## 原始资料与溯源

- **原始收录位置**：[`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md)（序号 1）
- **作者与机构**：Jingqi Tong, Mingzhe Li, Hangcheng Li, Yongzhuo Yang, Yurong Mou, Xinchi Chen, Jun Zhao, Ning Ding, Xuanjing Huang, Yu-Gang Jiang, Xipeng Qiu 等（上海创智学院、OpenMOSS Team、复旦大学、清华大学、中南大学）
- **一手资料链接**：
  - 论文：[arXiv:2603.14473 (v3, 2026-08-19)](https://arxiv.org/abs/2603.14473)
  - 代码仓库：[tongjingqi/AI-Can-Learn-Scientific-Taste](https://github.com/tongjingqi/AI-Can-Learn-Scientific-Taste)（Apache-2.0）
  - 数据集与模型：[Hugging Face Collection](https://huggingface.co/collections/OpenMOSS-Team/ai-can-learn-scientific-taste)
  - 项目主页与 Demo：[项目页](https://tongjingqi.github.io/AI-Can-Learn-Scientific-Taste/) · [Paperank 在线 Demo](https://paperank.open-moss.com/)
- **核验范围**：已全文精读 `arXiv:2603.14473v3` HTML 原文（含正文 Sections 1–6 及全部 Appendix A–F：数据构造细则、最小费用流配平、发布时间鲁棒性、发散级数偏序证明与 Thinker/Judge 完整案例），并交叉核对官方 GitHub README 与项目主页。
