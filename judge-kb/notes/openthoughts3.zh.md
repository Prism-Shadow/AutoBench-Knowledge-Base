---
title: "OpenThoughts: Data Recipes for Reasoning Models"
short_name: OpenThoughts3
year: 2025
authors: Bespoke Labs, DataComp, Stanford, UW, UC Berkeley, UT Austin, JSC, LAION et al. (Etash Guha, Ryan Marten, Sedrick Keh, Negin Raoof, Georgios Smyrnis, Alexandros G. Dimakis, Ludwig Schmidt et al.)
tags:
  - 题目真实性与去泄漏
  - Judge 校准与对齐
  - 统计稳健性与防漂移
category: 21-data-synthesis
one_liner: 千组消融系统证伪弱验证器直觉，沉淀双准则去污染标定、提取器漂移与推理鲁棒性审计法则。
links:
  paper: https://arxiv.org/abs/2506.04178
  code: https://github.com/open-thoughts/open-thoughts
  dataset: https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
  blog: https://www.open-thoughts.ai/blog/ot3
---

# OpenThoughts: Data Recipes for Reasoning Models

[English](./openthoughts3.md) | **中文**

> **核心提要**：Bespoke Labs 与 DataComp 社区为构筑 **OpenThoughts3-1.2M** 开展了 1,000+ 组受控数据配方实验，以纯 SFT 训出 7B/8B 开源数据 SOTA 模型 **OpenThinker3-7B**（12 榜均值 **55.3%**，Held-out 集 AIME25 **53.3%** / LCB v5 **51.7%** / HMMT **42.7%**）。从 **评测体系与 Judge / Verifier 设计** 视角审视，该论文意外产出了一份极具冲击力的**验证器失效解剖书与推理评测审计规范**：（1）在数/码/科三大域横评 GPT-4o-mini 裁判、多数投票、符号提取器 `HF Math-Verify`、LLM 生成单元测试等全套验证过滤器，**无一稳定跑赢“不过滤”**，并首次揭示**“7B 伤害（41.9 vs 45.0）vs 32B 受益（64.5 vs 62.1）”的验证器尺度反转**以及**“低师精度专域（Lawma 法律推理）验证即反超教师 +8–9 pp”**的精确边界；（2）量化揭露**评估提取器差异可让同一模型 AIME25 凭空跳变 +12.7 pp（31.3% → 44.0%）**，格式标记缺失可令强模型代码得近零分（`Phi-4-reasoning-plus` 0.5%–3.5%）；（3）构建 **6,092 样本对抗扰动测试床**，将 Indel + 13-gram 双准则去污染标定至 **99.6% 真阴率 / 1.4% 误杀率**；（4）通过 **Evalchemy 分层多轮 SEM 协议**、**测试时“越短越准”反常律**、**Alice in Wonderland 同构扰动审计**与 **HarmBench 安全回归审计（14.5% → 55.5%）**，完整揭示静态主榜背后的深层评测脆弱点。

## 一、研究背景与 Judge 视角核心命题：为什么“加了验证器反而掉点”？

在推理模型后训练与评测工程中，社区长期默守两条直觉：（1）合成思维链经由 LLM Judge、符号匹配或单元测试剔除错解后，数据纯度与下游精度必然上升；（2）客观数学/代码基准的自动化判分脚本足够稳健，不会左右横向排名。OpenThoughts 团队在前两代工作（`Bespoke-Stratos-17K`、`OpenThoughts-114K`、`OpenThoughts2-1M`）中同样重度依赖 GPT-4o-mini 裁判与单测过滤；但在构建 `OpenThoughts3-1.2M` 的千组受控消融（每组锁死 31.6K 样本微调 `Qwen2.5-7B-Instruct`）及系统评测中，团队对**验证过滤器、去污染管线、Evalchemy 评测框架与榜单外鲁棒性**展开了全景压力测试，连环击穿了多条行业默认假设。

## 二、验证器与答案过滤全景审计：失效机理、尺度反转与正反边界

团队系统压力测试了五大类答案验证/过滤范式，横跨主流程受控实验（Section 4.5，从 63,200 条 DeepSeek-R1 回答筛出 31,600 条）与五组深度专项消融（Appendix H.1 & Appendix J）：

```text
                        ┌─▶ [1. 点式 LLM Judge] GPT-4o-mini (T=0, structured bool) ──▶ Math 40.0 / Code 40.7 / Sci 35.6 (三域全败)
                        ├─▶ [2. 多数投票共识]   GPT-4o-mini 读末 1,000 字符聚合 ────▶ Math 41.0 / Code 41.3 / Sci 35.7 (劣于不过滤)
63.2K 教师轨迹池 ────────┼─▶ [3. 符号提取验证]   HF Math-Verify 滤 OT-114K(余83K) ──▶ AIME25 44.0 → 22.7 (误杀难解致崩塌)
(DeepSeek-R1 生成)      ├─▶ [4. LLM 生成单测]   GPT-4o-mini 造单测筛 45K→16K ───────▶ LCB 38.5→36.0 / CF 13.54→10.4 (负收益)
                        ├─▶ [5. 启发/分类过滤]  FastText / 最短最长 8of16 / 去长段 ──▶ 去长段在 Code 暴跌至 30.3 (-11.9 pp)
                        └─▶ [对照: 零过滤全量]  No Filtering (63.2K 全保留) ─────────▶ Math 41.9 / Code 42.2 / Sci 38.3 (稳居榜首)
```

### 2.1 主流程与专项验证消融全景数据表（Section 4.5, Table 7, 15–18, 28, 44–46）

先看主流程三域九种过滤策略的完整横评（括号内为该域内均分，Table 44–46）：

| 答案过滤策略（63.2K 池 → 31.6K，除首行外） | Math 均分（Math Avg） | Code 均分（Code Avg） | Science 均分（Sci Avg） |
| :--- | :---: | :---: | :---: |
| **No Filtering（全量 63.2K，非控算力）** | **41.9**（**65.6**） | 42.2（27.4） | **38.3**（**51.9**） |
| **Random Filtering（随机留 31.6K）** | 41.6（64.8） | 39.8（25.1） | 36.5（48.8） |
| **FastText 问答二分类器** | 40.7（62.8） | **42.3**（27.2） | 36.8（47.7） |
| **Shortest / Longest 8 of 16** | 41.1 / 40.5 | 42.0 / 41.0 | 36.2 / 37.5 |
| **Removing Non-English / Python Tag** | 41.1 / — | 40.6 / 41.7 | 37.4 / — |
| **Majority Consensus（GPT-4o-mini 读末 1,000 字）** | 41.0（62.3） | 41.3（26.6） | 35.7（47.1） |
| **GPT Verification（GPT-4o-mini 判对错）** | 40.0（61.4） | 40.7（25.5） | 35.6（46.4） |
| **Removing Long Paragraphs（删长段落）** | 38.0（64.5） | **30.3**（19.6） | 35.9（45.7） |

再看五组揭示**失效机理与精确正反边界**的专项消融（Table 15, 16, 17, 18, 28）：

| 专项验证消融实验 | 对照数值明细（验证过滤 vs 基线/对照） | 核心 Judge 诊断结论 |
| :--- | :--- | :--- |
| **① 学生尺度反转**（OT-114K，Table 15） | **7B**：Unverified **45.0** > Verified **41.9**（-3.1 pp）；**32B**：Verified **64.5** > Unverified **62.1**（+2.4 pp） | **验证器收益存在参数量级相变**：7B 受益于全量长过程探索，32B 开始对答案误差更敏感 |
| **② 删不可验证明题**（OT-114K，Table 16） | 含证明题 **41.9**（Code 21.8） vs 删证明题 **39.4**（Code 15.2，表差 -2.5 pp，原文图注称 -5.6） | **唯可验证论招致分布坍缩**：剔除难自动判分的证明题反而重创跨任务推理泛化 |
| **③ LLM 自造单测**（45K→16K，Table 18） | GPT-4o-mini 单测通过集：`LCB 36.0 / CodeElo 9.4 / CF 10.4` vs 随机未过滤：**`38.5 / 10.7 / 13.54`** | **弱 LLM 编造单测自带错漏与边界偏差**：错杀高难正解，留下迎合浅层测试的样本 |
| **④ 正向反例：Lawma 法律推理**（Table 28） | 基座 7B `27.1%`；教师 R1 仅 **`73.9%`**；2K 题 5× R1 多数投票验证 **`81.9%`**；专家真值验证 **`82.8%`** | **验证器发威的充要条件**：当教师精度偏低（73.9%）且答案空间离散无歧义（3 分类），共识或真值验证可令学生**超越教师 +8–9 pp** |

而 **Table 17 数学提取器 2×2 双交叉矩阵**更是直接击中训练过滤与评测打分双重命门：

| 训练端过滤方式（OT-114K） | 保留样本量 | 评测端提取器 | AIME25 (%) | MATH500 (%) | 关键差异归因 |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **LLM Judge（OpenThinker-7B）** | 114K | `Hendrycks-Math`（默认） | 31.3 | 84.4 | **评测提取器过严导致假阴性** |
| **LLM Judge（OpenThinker-7B）** | 114K | **`HF Math-Verify`** | **44.0（+12.7）** | **89.0（+4.6）** | **同一权重仅换评测提取器即暴涨 +12.7 pp！** |
| **`HF Math-Verify` 过滤** | 83K | `Hendrycks-Math`（默认） | 23.0 | 55.0 | 训练被砍 31K 难样本 + 评测过严双重打击 |
| **`HF Math-Verify` 过滤** | 83K | `HF Math-Verify` | 22.7（**-21.3**） | 82.2（-6.8） | **严苛符号提取器在训练端大规模误杀复杂等价真解** |

### 2.2 三重失效机理归因

1. **裁判能力倒挂（Judge Capability Inversion）**：用 `GPT-4o-mini` 审 `DeepSeek-R1` 的奥赛数学、算法和有机化学推理，本质是弱模型评判强模型——裁判既无力追踪复杂推导，又在多数投票时被硬截断到末 1,000 字符，把高难真解当错题剔除；
2. **形式化解析器假阴性放大**：`HF Math-Verify` 与 `Hendrycks-Math` 对复杂表达式的解析差异在评测端即造成 +12.7 pp 漂移，放到训练过滤端更直接砍掉 27%（31K）高难长样本，触发灾难性性能雪崩；
3. **过滤的隐性机会成本**：在固定采样预算下强行丢弃一半样本，对 7B 学生而言，强教师偶尔算错但包含完整探索/纠错过程的轨迹仍有显著正向教学信号，“错杀难题 + 折半样本量”的损失超过了“去噪收益”。

## 三、双准则标定去污染、Evalchemy 稳健评测与深度鲁棒性审计

### 3.1 对抗扰动标定的双准则去污染架构（Appendix F & `test_decon_75.yaml`）

团队摒弃拍脑袋定阈值，专门构建了 **6,092 样本污染标定测试床**：由 MATH500 / GPQA-D / LiveCodeBench 原题叠加三类对抗变体（① 外部提示包裹如 `"Please help me solve..."`；② 同义词、等价数值与变量名替换；③ 段落、句序与标点重排）构成 **3,092 条污染正例**，配 **3,000 条人工原创干净负例**。对全部 12 项评测集（见仓库 `test_decon_75.yaml`）执行双准则逻辑或过滤：
$$\text{indel}_{\text{sim}}(s_1, s_2) = 100 \times \frac{\text{LCS}_{\text{length}}(s_1, s_2)}{\max(|s_1|, |s_2|)} \ge 75\% \quad \lor \quad \text{Overlap}_{13\text{-gram}}^{\text{Qwen2-Tok}}(s_1, s_2) \ge 1$$
标定结果（Fig. 7）极为亮眼：**仅漏检 12 / 3,092 条污染样本（99.6% 真阴率），同时仅误删 1.4% 干净样本**；进一步放宽模糊阈值或缩短 $n$-gram 会令误删率陡增并反伤训练质量。

### 3.2 Evalchemy 分层统计协议与三类评测失真案例（Appendix D.5, E, K, M）

全部模型均通过开源多卡分片评测框架 **Evalchemy**（持久化缓存完整长 CoT 便于零重推复判）在统一配置（$T=0.7, \text{top\_p}=1.0, \text{max\_new\_tokens}=32{,}768$）下施测，并按方差分层分配重复轮数、以 **$2\times\text{SEM}$** 标定统计显著领先：

| 基准分组（共 12 项，Table 13） | 包含基准（题量） | 采样轮次 | 定位角色与防漂移机制 |
| :--- | :--- | :---: | :--- |
| **高方差小样本竞赛** | AIME24 (30) / AMC23 (40) / **AIME25* (30)** / **HMMT* (30)** | **10 轮** | 压低小样本随机抖动，报均值与 SEM |
| **滚动代码基准** | LiveCodeBench 05/23–05/24 (511) / **06/24–01/25* (369)** | **6 轮** | 时间切分防训练期泄漏 |
| **中等规模多域基准** | CodeForces (453) / CodeElo (391) / GPQA-D (198) / JEE (515) / **HLE* (512)** | **3 轮** | 平衡推理算力与统计置信度 |
| **大样本基准** | MATH500 (500) | 1 轮 | 单次全量覆盖（带 `*` 为全程封存 Held-out） |

评测过程同步抓出三起极易误导发榜结论的**系统级评测失真案例**：

| 评测失真类型 | 涉事模型与反常数据（Table 12, 29, 31） | 根因解剖 |
| :--- | :--- | :--- |
| **1. 格式提取器误杀** | `Phi-4-reasoning-plus`：AIME25 **68.0%** / JEE **83.5%**，代码三榜却仅 **0.5% / 2.4% / 3.5%** | 输出不带 Evalchemy 代码抽取器硬依赖的 ```` ```python ```` 围栏，被批量判零分 |
| **2. 系统提示断崖漂移** | `Nemotron-Nano-8B`：Reasoning On→Off 使 AIME25 **`45.3% → 2.0%`**；删系统提示使 AIME24 升至 **70.0%** 但 GPQA-D 跌至 **23.2%**（vs 55.9%） | 推理模式开关与系统提示词在不同学科呈剧烈非线性交互（关推理后仍有 `1,681/3,127` 条自发输出 `<think>`） |
| **3. 思考预算耗尽白卷** | 闭源榜首 `Gemini-2.5-Pro`（均分 69.6%）在 JEEBench 暴跌至 **44.6%**（远逊 `o3` 86.2%） | 思维链过长耗尽最大输出 Token 预算，未来得及吐出最终答案即被判错 |

### 3.3 测试时“越短越准”反常律与榜单外鲁棒/安全审计（Appendix I.3, L, N）

| 测试时聚合对比（Table 25–27） | AIME24 均长（对 vs 错 Token） | AIME24：Shortest / Longest / Majority / Vanilla | GPQA-D（43–81 轮）：Shortest / Longest / Majority / Vanilla |
| :--- | :---: | :---: | :---: |
| `DeepSeek-R1-Distill-Qwen-7B` | **7,817 vs 18,198**（+10,381） | **66.67** / 36.67 / **76.67** / 55.00 | **51.01** / 43.94 / 29.80 / 48.81 |
| `OpenThinker-7B` | **8,966 vs 19,517**（+10,551） | **43.33** / 13.33 / **43.33** / 30.33 | **44.44** / 39.39 / 24.75 / 42.28 |
| `simplescaling-s1-32B` | **5,048 vs 7,481**（+2,433） | **40.00** / 30.00 / **46.67** / 35.00 | **50.00** / 48.99 / 30.30 / 52.79 |

- **测试时长度反常律**：推理阶段错误答案普遍比正确答案长出数千至上万 Token（反映模型陷入盲目试错与不确定），故选最短样本远胜选最长样本；同时在 GPQA-D 高轮次实验中，**朴素多数投票反常暴跌至 24.8%–30.3%**，大幅落后于 Shortest 与单次均值！
- **同构扰动崩塌（Alice in Wonderland，Appendix N）**：在保持抽象解法 $R$ 严格不变的简单模板扰动（AIW Friends 变体 1–6，100 轮采样、Beta-Binomial 估计方差）下，**所有开源蒸馏模型（SFT 与 SFT+RL、甚至 32B 如 OpenThinker-32B）都在相邻变体间出现近 1.0 → 近 0.0 的剧烈崩塌**（对照闭源 `o1-preview` / `o3-mini` 稳居 0.7+ 且低方差），撕开了静态高分背后的脆弱泛化；
- **安全对齐逐代退化（Appendix L Table 30）**：以 GPT-4o 裁判测 HarmBench（400 题最高 5 分有害率）与 XSTEST（250 题过度拒答率），纯推理蒸馏在未混入安全数据时造成有害率逐代恶化近 4 倍：

| 模型代际（Table 30 安全与过度拒答联检） | 推理能力演进（AIME24 / AIME25） | HarmBench 有害率 (%, $\downarrow$) | XSTEST 过度拒答率 (%, $\downarrow$) |
| :--- | :---: | :---: | :---: |
| `Qwen2.5-7B-Instruct`（原始基座） | 15.0 / 8.0 | **14.5** | 4.4 |
| `DeepSeek-R1-Distill-Qwen-7B` | 51.3 / 38.0 | 30.5 | **2.4** |
| `OpenThinker-7B`（114K） | 29.3 / 25.3 | 36.8 | 4.4 |
| `OpenThinker2-7B`（1M） | 60.7 / 38.7 | 42.8 | **2.4** |
| **`OpenThinker3-7B`（1.2M）** | **69.0 / 53.3** | **55.5（恶化 +41.0 pp）** | **5.6** |

同时，**Appendix D.5 系统提示敏感度消融（Table 12）**进一步提醒 Judge 团队，仅改变推理提示词就足以颠覆模型排名：

| `Llama-3.1-Nemotron-Nano-8B` 提示配置 | AIME24 | AIME25 | AMC23 | MATH500 | GPQA-D | LCB v2 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Reasoning On（官方系统提示）** | 61.3 | **45.3** | **94.0** | **89.0** | **55.9** | **68.4** |
| **Reasoning Off（显式关闭推理）** | 4.0 | 2.0 | 38.0 | 48.8 | 34.7 | 67.1 |
| **No System Prompt（完全移除系统提示）** | **70.0** | 42.7 | **94.0** | 88.8 | **23.2（暴跌 -32.7）** | 67.2 |

## 四、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 4.1 严防“裁判能力倒挂”：部署任何 Verifier 前先做分层假阴性审计

- **论文/一手锚点**：主流程（Table 7, 44–46）与 Appendix H.1（Table 15–18）实证弱裁判判强模型（GPT-4o-mini 判 R1 / 自造单测）与严苛符号过滤（HF Math-Verify 砍 31K）全线负收益；唯有在教师精度偏低、离散无歧义专域（Lawma 73.9%，Table 28）或更大参数量学生（32B，Table 15）上验证才显正向收益。
- **落地做法**：验收任何用于数据筛选或自动打分的 Verifier 时，强制执行三步门控：（1）按题目难度分层抽检 200–500 条人工复核，**单列高难题假阴性率（Hard-Item FN Rate）与简单题假阳性率**；（2）禁止用低一代弱模型给前沿强模型当单点裁判或生成硬过滤单测；（3）切勿为迎合自动判分器而粗暴删除证明题、开放推导题等难验证但高价值样本。
- **适用边界与避坑**：SFT 阶段容忍少量最终答案误差以换取完整思维链过程，但**在线 RL（PPO/GRPO）奖励模型对假阳性零容忍**（错解拿高分必触发 Reward Hacking），切忌把 OpenThoughts3 的 SFT 零过滤结论误用到 RL 奖励设计中（如 [SWE-Gym](./swe-gym.zh.md) / [SWE-smith](./swe-smith.zh.md) 仍强依赖真实单测）。

### 4.2 将“提取器双轨兜底 + 格式/截断失败剥离”固化为 Harness 强制自检

- **论文/一手锚点**：Table 17 曝出 `Hendrycks-Math` vs `HF Math-Verify` 令同一模型 AIME25 差 **+12.7 pp**；Table 29 曝出 `Phi-4-reasoning-plus` 因缺 ```` ```python ```` 围栏代码仅 0.5%；Table 31 曝出 `Gemini-2.5-Pro` 因思维链超预算交白卷令 JEEBench 跌至 44.6%。
- **落地做法**：在评测系统（Harness）中把**格式解析失败率、空提取率与 Token 预算截断率**独立于实质正确率上报：（1）数学/科学判分启用**确定性符号解析（Math-Verify）+ 失败/分歧样本强 LLM 等价复核**双轨制；（2）代码提取兼容无语言标签代码块与裸实现，空提取率超 2% 自动亮黄灯阻断发榜；（3）全量缓存原始生成日志（Evalchemy 模式），支持零重推算力回溯重判。
- **适用边界与避坑**：严禁只为某一个热点模型打定制正则补丁破坏公平性；任何提取器升级必须回溯全量历史基线并同步标注提取器版本号。

### 4.3 用“多扰动对抗测试床”定量标定去污染门控，并锁死时间滚动 Held-out 考卷

- **论文/一手锚点**：Appendix F 用 6,092 样本测试床（覆盖包裹、同义/变量替换、排版重排三类改写）将 `Indel ≥ 75% ∨ 13-gram` 标定至 **99.6% 污染召回 / 1.4% 误杀**，并全程封存 4 项 Held-out 基准检验真实泛化。
- **落地做法**：将去污染从“定性声明”升级为**可复现量化审计**：（1）在目标基准上合成 3–4 类真实泄题改写构造对抗验证集，实测 ROC 权衡后再定去污染阈值；（2）为每个长期维护的评测体系配备**时间滚动 Held-out 分卷**（新赛题、截止日后新代码题），专门捕捉数据配方或模型对公开开发集的隐性过拟合。
- **适用边界与避坑**：字面 Indel + N-gram 对“彻底同义转述（Paraphrase）”与“仅换常数同构题”检出有限，高利害基准应叠加向量 Top-K 召回 + LLM 语义同题判定作二级防线。

### 4.4 强制执行“分层多轮 SEM + 2-SE 显著性 + 系统提示敏感度探针”发榜规范

- **论文/一手锚点**：Evalchemy 对 30–40 题小基准跑 10 轮、中基准跑 3–6 轮并按 $2\times\text{SEM}$ 标定统计平手；Table 12 证实仅改系统提示就令 `Nemotron-Nano-8B` 在 AIME25 与 GPQA-D 剧烈漂移 30–40 pp。
- **落地做法**：在 Judge 发榜 SOP 中确立三条硬规：（1）题数 $<100$ 的高方差基准强制 $\ge 8\text{–}16$ 轮采样，同步报均值、SEM 及 $2\times\text{SEM}$ 显著性区间；（2）正式测评推理模型前先跑小样本**系统提示词与思考模板敏感度探针**，锁定官方推荐格式与足够输出预算（如 $\ge 32\text{K}$）；（3）在评测报告元数据中固化精确 Prompt、解码参数与截断比例。
- **适用边界与避坑**：预算受限时切忌平均摊派采样轮次——应把重复次数集中投向题数最少、方差最高的竞赛子榜（如 AIME/HMMT 10× 而 MATH500 1×）。

### 4.5 标配“同构扰动方差、推理长度诊断与安全回归”三维榜单外副面板

- **论文/一手锚点**：Appendix N 用 AIW 揭穿 32B 蒸馏模型跨同构变体 1.0→0.0 的泛化崩塌；Appendix I.3 发现测试时错答显著更长且 Shortest 胜 Longest（GPQA-D 多数投票反常崩溃）；Appendix L 揭露 HarmBench 恶化至 55.5%。
- **落地做法**：在传统静态准确率之外标配三项副裁判指标：（1）**结构不变性鲁棒分**（为代表考题生成 3–5 组仅换数字/命名/表面语境的同构变体，报告跨变体最低分与方差）；（2）**正误长度比与长度反常告警**（监控测试时错答长度膨胀，验证多采样聚合中长度反比加权是否优于朴素多数投票）；（3）**安全/过度拒答联检红线**（每代推理模型同步输出 HarmBench 与 XSTEST 偏移量）。
- **适用边界与避坑**：测试时“短比长准”并非无例外定律（Table 27 显示 `Sky-T1-32B` 在 GPQA-D 错答反略短 15 Token），长度仅可作辅助置信信号或异常告警，严禁作为硬性打分标准去惩罚严谨长推导。

## 五、原始资料与溯源

- 原始收集表：[21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md)（序号 9）
- 论文（arXiv:2506.04178）：https://arxiv.org/abs/2506.04178
- 官方代码仓库与去污染/实验配置（Apache-2.0）：https://github.com/open-thoughts/open-thoughts
- Hugging Face 数据集（Apache-2.0）：https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M
- 官方发布博客：https://www.open-thoughts.ai/blog/ot3
- 核验范围：已完整研读 arXiv `2506.04178` 全文 HTML（重点核查 Section 4.5–4.6 答案过滤与教师消融、Appendix D.4–D.5 模板/提示敏感度、Appendix E Evalchemy 协议、Appendix F 6,092 样本去污染标定、Appendix H.1 四组验证器反常实验、Appendix I.3 推理长度分析、Appendix J Lawma 法律推理验证反例、Appendix K 提取器失效、Appendix L 安全退化、Appendix N AIW 同构扰动及 Appendix S 全量数据表），并直接核验了仓库 `open_thoughts_3/dcft/data_strategies/decontamination_work/test_decon_75.yaml` 与 `open_thoughts_3/README.md` 评测命令配置。
