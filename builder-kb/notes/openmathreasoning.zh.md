---
title: 'AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset'
short_name: OpenMathReasoning
year: 2025
authors: NVIDIA (Ivan Moshkov, Darragh Hanley, Ivan Sorokin, Shubham Toshniwal, Christof Henkel, Benedikt Schifferer, Wei Du, Igor Gitman)
tags:
- 自动造题闭环
- 真值与参考解
- 难度与抗饱和
category: 21-data-synthesis
one_liner: 清洗 AoPS 合成 3.2M 长推理、1.7M 工具推理与 566K 择优数据的竞赛夺冠方案。
links:
  paper: https://arxiv.org/abs/2504.16891
  code: https://github.com/NVIDIA-NeMo/Skills
  dataset: https://huggingface.co/datasets/nvidia/OpenMathReasoning
---

# AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset

[English](./openmathreasoning.md) | **中文**

> **核心提要**：NVIDIA NeMo 团队凭借本方案以 **34 / 50** 的私有榜成绩夺得 **AI Mathematical Olympiad - Progress Prize 2（AIMO-2）** 全球第一（受限于 4×L4 GPU、离线 5 小时单题顺序推理），并全量开源了 `OpenMathReasoning` 数据集（CC BY 4.0）、`NeMo-Skills` 流水线（Apache-2.0）与 `OpenMath-Nemotron-{1.5B, 7B, 14B, 32B}` 系列模型。从数据集构建（Builder）视角看，本文完整打通了竞赛数学合成数据的三大核心工程支柱：① **AoPS 题库清洗、证明转解答与 LLM 去污染流水线**（620K 帖筛至 540K 题，实际开源解集覆盖 **306K 题 + 193K 纯题**，并披露了恢复 137K 丢失证明题反而令 SFT 掉点的反直觉发现）；② **从轻度微调指令模型冷启动的迭代式工具集成推理（TIR）合成闭环**（1.2M → 两轴代码价值过滤至 15K Stage-0 → 260K → **1.7M TIR**，附可编程代码执行次数预算控制）；③ **生成式解选择（GenSelect，566K）与摘要重构数据配方**。结合单模型三模式联合 SFT、奥赛难题二阶段微调与 CoT/TIR 线性权重合并，`OpenMath-Nemotron-32B` 在 AIME24 / AIME25 / HMMT-24-25 / HLE-Math 上分别达到 **93.3% / 80.0% / 73.5% / 15.7%**，全面刷新开源权重纪录。

## 1. 竞赛背景与核心造数挑战

AIMO-2 要求开源模型在离线 4×NVIDIA L4 GPU 与 5 小时总时限内，逐题求解 50 道从未在互联网公开过的国家级奥赛难度数学题。NVIDIA 团队在早期探索中发现，单靠直接蒸馏 DeepSeek-R1 或 QwQ-32B 面临三道硬瓶颈：

1. **高质量可自动核验难题稀缺**：互联网论坛（如 AoPS）混杂着初中低难水题、依赖外部配图的残题、选择题、是非题与大量无法自动判分的纯证明题，且极易与 AIME/HMMT 等基准发生题面污染。
2. **强推理模型无法靠 Prompt 诱发工具集成推理（TIR）**：直接用零样本或少样本 Prompt 要求 DeepSeek-R1 或 QwQ-32B 在长思考中穿插 Python 计算，几乎全部失败——作者归因于深度推理强化学习显著削弱了通用格式指令遵循能力。
3. **长推理的原生摘要极度匮乏与测试时缩放瓶颈**：DeepSeek-R1 在 `</think>` 后的终态摘要往往短至单个数字（如附录 E 中仅输出 `"0"`），既不利于下游对比择优（GenSelect），又无法有效缩小 `majority@k` 与 `pass@k` 之间的巨大鸿沟。

## 2. 端到端数据合成与筛选架构总览

整套 `OpenMathReasoning` 造数工程完全沉淀在 `NVIDIA-NeMo/Skills`（`recipes/openmathreasoning/pipeline/`）中，以 `Qwen2.5-32B-Instruct` 作为通用数据清洗/分类/摘要/判定底座，以 `DeepSeek-R1`、`QwQ-32B` 与 `LIMO-Qwen-32B` 协同生产三大模态数据（总计约 **5.5M** 条 SFT 训练样本）：

```text
  AoPS 社区讨论帖 620K (剔除 Middle School Math)
         │  [Qwen2.5-32B-Instruct 五步清洗管线]
         ▼  抽取(580K) → 4类目过滤(MCQ/是非/残题→550K) → 证明转解答(260K)
            + 讨论区抽答案(190K有答 / 90K无答) → LLM 基准去污染 → 540K 题库
            (注：HF 实发解集对应 306K 题 + 193K additional_problems)
         │
         ├──────────────────────────────────────────┬─────────────────────────────────┐
         ▼ [支柱一: 3.2M 长 CoT 合成]                ▼ [支柱二: 1.7M 迭代 TIR 合成]     ▼ [支柱三: 566K GenSelect]
  Qwen2.5-Math-72B 32次采样估算难度           Stage-0: LIMO-Qwen-32B 零样本生 1.2M   步骤1: Qwen2.5-32B 重写全库
  困难题分配更多预算 (至多 32 候选/题)          ─► 两轴代码过滤 (新颖性×重要性)        4选1忠实长摘要 (≤2048 tok)
  DeepSeek-R1 (4.2M→2.7M) + QwQ (1.0M→0.5M)    + 正确性 + ≤2代码块 + <tool_call>    步骤2: 每题采样2~16摘要(含正负)
  ─► Qwen2.5-32B 等价判分 / 无答取众数伪真值   ─► 精选 15K 高价值 Stage-0 种子         QwQ-32B 对比择优 (1M→566K)
  ─► 留存 3,201,061 条长 CoT                   Round-1: 微调 QwQ-32B 生 700K→260K   步骤3: Qwen2.5-32B 蒸馏精简
                                              (此轮撤销两轴过滤, 保留纯正确+用码)     对比批评 (≤2048 tok, 仅降1-2%)
                                              Round-2: 微调 14B 生 1,718,466 TIR
                                              全程随机注入 1~8 次代码预算倒计时提示
         │                                          │                                 │
         └──────────────────────────────────────────┴─────────────────────────────────┘
                                                    ▼
   联合 6 Epoch SFT (5.5M, RoPE 500K, 4 Checkpoint 平均) ─► 奥赛难题二阶段 SFT (2.2M, pass≤0.3 & ≥5K tok)
```

## 3. 核心造数流水线深度拆解

### 3.1 题目清洗、证明转换、去污染与“540K vs 306K”数据勘误

作者从 AoPS 论坛爬取 **620K** 条讨论帖（明确排除过于基础的 `Middle School Math` 板块），由 `Qwen2.5-32B-Instruct` 执行五步结构化提纯（Table 1–2）：

| 流水线阶段 | 剩余规模 | 核心清洗规则与 Prompt 设计（Appendix A） |
| :--- | :---: | :--- |
| 原始 AoPS 讨论帖 | 620K | 剔除 `Middle School Math` 板块，保留高中/大学/奥赛层级讨论 |
| 1. 题目抽取与重述 | 580K | 从单帖拆分 0/1/多道独立题，剥离灌水/个人吐槽并补全多子题共享上下文 |
| 2. 四维分类剔坏题 | 550K | 过滤**选择题（MCQ）**、**二元是非题**及**缺图/缺定义/纯概念讨论的无效题**；识别证明题 |
| 3. 证明转解答 + 抽答案 | 550K | 将 **260K 证明题**改写为同难度或更高难度的数值/表达式题；非证明题仅从回复抽取终态答案（不抽完整过程），得 **190K 有答案** + **90K 无答案** |
| 4. LLM 基准去污染 | 540K | 采用 `check-contamination.yaml`（改编自 `lm-sys/llm-decontaminator`），忽略人名与词序微调，剔除与主流数学基准高度相似题 |

**必须重视的一手勘误（Hugging Face 数据集卡片披露）**：论文正文报告 540K 唯一题目，但 NVIDIA 在 `nvidia/OpenMathReasoning` 卡片中坦诚说明，**实际产出 CoT/TIR/GenSelect 解集的唯一题数为 306K**（另附 `193,170` 条无解 `additional_problems`），所有已发布 OpenMath-Nemotron 模型均基于该 306K 子集训练并完全可复现。差额除格式筛选、去污染与强模型仍解不出的题目外，还源于一处工程 Bug 意外丢失了 **137K 证明改编题**——而最具启发性的后续实验发现是：**当团队修复 Bug 将这 137K 题重新加回训练集时，SFT 下游效果反而出现退化**（无独有偶，AIMO-2 夺冠版 14B 模型的 2.2M CoT 子集也主动排除了全部证明转换题！）。这说明大模型自动把证明题改写成填空题时极易引入隐性噪声或伪真值，盲目堆量反伤精排效果。

### 3.2 难度加权 CoT 合成与伪真值构造（§2.3）

为把昂贵的 `DeepSeek-R1` 与 `QwQ-32B` 算力砸在刀刃上，作者先用 `Qwen2.5-Math-72B-Instruct` 对已知答案题目执行 **32 次采样**计算通过率（`pass_rate_72b_tir`）作为客观难度标尺，按难度动态倾斜生成配额（每题至多 32 条，温度 `0.7`、`top_p=0.95`、上限 `16,384` tokens）。过滤阶段：
- 对有论坛答案的题目，用 `Qwen2.5-32B-Instruct`（`math.yaml` 等价裁判，仅允许平凡化简）筛去错解；
- 对 **90K 无论坛答案题及全部证明转换题**，取全部候选生成中的**众数答案（majority vote）作为伪真值**。最终从 5.2M 原始生成（DeepSeek-R1 4.2M + QwQ-32B 1.0M）留存 **3.2M**（`3,201,061` 条，DeepSeek-R1 占 2.7M、QwQ 占 0.5M）。

### 3.3 迭代式 TIR 冷启动与“两轴代码价值过滤”（§3）

破解“强推理模型不听指令调 Python”的精妙之处在于**两级跳板 + 分阶段切换过滤强度**：

1. **Stage-0 借轻度推理指令模型冷启动**：论文敏锐洞察到仅在约 1K 推理样本上微调的 `LIMO-Qwen-32B` 同时保住了长思考能力与指令遵循能力。零样本提示下约一半问题成功产出 Python 代码，共合成 **1.2M** 原始 TIR 候选（至多 8 次执行）。
2. **两轴代码贡献度严滤（1.2M → 15K，剔除率高达 98.75%！）**：作者抽检发现原始 TIR 充斥大量毫无意义的“算术验算”（如附录 F.2 明知 5 和 13 都是素数还要调用 `math.gcd(5, 13)`）。遂用 `Qwen2.5-32B-Instruct` 对每个代码块做双轴标注（Appendix B.2–B.3）：
   - **新颖性（Novelty）**：`NovelCalculation`（产出此前文本未出现的新计算结果）vs. `Verification`（仅验算前文已知数，存疑一律归 `Verification`）；
   - **重要性（Significance）**：`Significant`（人力几乎不可完成的暴力搜索/大规模仿真，如 11 城 TSP 362 万排列）vs. `Moderate`（手工易错繁琐，如 4×4 线性方程组或丢番图穷举）vs. `Trivial`（手算秒出的二次方程/简单组合）。
   仅保留满足“$\ge 1$ 个 `Novel & Significant` 代码块，或 $>50\%$ 为 `Novel & Moderate` 代码块”、终态答案正确、含代码且**代码块数 $\le 2$** 的样本，并将 ` ```python ... ``` ` 统一替换为 `<tool_call>...</tool_call>` 消除 Markdown 解析歧义，浓缩出 **15K Stage-0 黄金种子**。
3. **两轮自举扩张（15K → 260K → 1.7M）**：第一轮用 15K 微调 `QwQ-32B`（7 epochs，`lr=5e-6`）生成 700K、筛得 **260K**；**关键反直觉发现**：在 Round-1 继续套用新颖性/重要性过滤反而**损害性能**，故从 Round-1 起撤销两轴过滤、仅保留“答案正确 + 使用代码”。第二轮再微调自家 CoT-14B 模型自举生成终版 **1.7M**（`1,718,466` 条）TIR 数据。
4. **可编程代码执行次数控制（§3.4 & Appendix F.1 / F.3）**：为避免推理期陷入无休止调代码，生成全程为每题随机指派预算 $B \in [1, 8]$ 写入 Prompt，并在每次沙箱执行回执后由系统追加显式倒计时观测，训练前剔除任何超预算尝试调用的轨迹：

```text
<tool_call> ... Python 数值求解 / 枚举代码 ... </tool_call>
output: array([-0.93580304, 2.03210427])
system: Remaining code executions: 3. You will not be able to call code when you run out...
   └─ 耗尽时触发: "You have run out of code executions! ... continue relying on analytical skills."
   └─ 模型反应 (Appendix F.3): "Hmm, it seems I've reached the limit of code executions.
      Let me check the solution provided by the code." ─► 顺滑切回纯数学解析推导
```

这种“数据期随机预算注入 + 运行时倒计时反馈 + 越界样本过滤”的三件套，把原本难以靠系统提示词管住的工具调用频次转化成了原生可控行为。

### 3.4 摘要重写、GenSelect 造数与二阶段难题精炼（§4–§5）

- **全库忠实摘要重构（§4.1）**：针对 DeepSeek-R1 终态摘要退化为单字的问题，用 `Qwen2.5-32B-Instruct` 对全库每条解生成 4 份 $\le 2,048$ token 的清晰总结，过滤答案偏离原解的伪摘要（弃样率 $<5\%$）后取**最长忠实摘要**替换原生总结——不仅供 GenSelect 对比，更让训出的模型原生自带可读长摘要。
- **GenSelect 数据合成（§4.2–4.3）**：每题随机抽 2–16 份摘要（硬性保证**至少 1 正 + 1 负**，至多 8 组/题），让 `QwQ-32B` 对比挑出最佳解（1M 筛出 **566K** 选对样本），再由 `Qwen2.5-32B-Instruct` 把冗长对比过程蒸馏成 $\le 2,048$ token 的紧凑批评（仅损失 1%–2% 精度，却让推理期绝大部分算力转入高并行 Prefill）。
- **多模式联合 SFT 与奥赛难题二阶段微调（§5.1）**：在 Qwen2.5-Base（1.5B/7B 起自 Qwen2.5-Math 并将 RoPE 基频扩至 `500K`）上，将 CoT + TIR + GenSelect 共 5.5M 样本按不同 Prompt 联合训 6 epochs（效果媲美分阶段序贯微调），取 4 个等距 Checkpoint 权重平均；随后专门筛选“奥赛板块 + `pass_rate_72b_tir <= 0.3` + 解长度 $\ge 5,000$ token”的 **2.2M 极难子集**做 4 epochs 二阶段微调（1.5B/7B/14B 的 CoT 分别涨 +3.1 / +1.2 / +2.3 pp，但 TIR 微平或微跌、32B 出现退化故跳过）。

## 4. 主实验、模型合并与 AIMO-2 竞赛工程复盘

### 4.1 跨尺寸核心评测结果（Table 7，32K 输出上限，`pass@1 (maj@64)`）

| 模型与推理模式 | AIME24 | AIME25 | HMMT-24-25 | HLE-Math (975题) |
| :--- | :---: | :---: | :---: | :---: |
| DeepSeek-R1-Distill-Qwen-1.5B | 26.8 (60.0) | 21.4 (36.7) | 14.2 (26.5) | 2.9 (5.0) |
| **OpenMath-Nemotron-1.5B** CoT / TIR | 61.6 (80.0) / 52.0 (83.3) | 49.5 (66.7) / 39.7 (70.0) | 39.9 (53.6) / 37.2 (60.7) | 5.4 (5.4) / 2.5 (6.2) |
| `+ Self GenSelect` / `+ 32B GenSelect` | 83.3 / 83.3 | 70.0 / 70.0 | 62.2 / 62.8 | 7.9 / 8.3 |
| DeepSeek-R1-Distill-Qwen-7B | 54.4 (80.0) | 38.6 (53.3) | 30.6 (42.9) | 3.3 (5.2) |
| **OpenMath-Nemotron-7B** CoT / TIR (+Self GS) | 74.8 (80.0) / 72.9 (83.3) → **86.7** | 61.2 (76.7) / 57.5 (76.7) → **76.7** | 49.7 (57.7) / 54.6 (66.3) → **68.4** | 6.6 (6.6) / 7.8 (10.8) → **11.5** |
| DeepSeek-R1-Distill-Qwen-14B | 65.8 (80.0) | 48.4 (60.0) | 40.1 (52.0) | 4.2 (4.8) |
| **OpenMath-Nemotron-14B-MIX (Kaggle 夺冠版)** | 73.7 (86.7) | 57.9 (73.3) | 50.5 (64.8) | 5.7 (6.5) |
| **OpenMath-Nemotron-14B** CoT / TIR (+Self GS) | 76.3 (83.3) / 76.3 (86.7) → **86.7** | 63.0 (76.7) / 61.3 (76.7) → **76.7** | 52.1 (60.7) / 58.6 (70.9) → **72.4** | 7.5 (7.6) / 9.5 (11.5) → **14.1** |
| QwQ-32B / DeepSeek-R1 (671B) | 78.1 (86.7) / 79.1 (86.7) | 66.5 (76.7) / 64.3 (73.3) | 55.9 (63.3) / 53.0 (59.2) | 9.0 (9.5) / 10.5 (11.4) |
| **OpenMath-Nemotron-32B** CoT / TIR | 76.5 (86.7) / 78.4 (93.3) | 62.5 (73.3) / 64.2 (76.7) | 53.0 (59.2) / 59.7 (70.9) | 8.3 (8.3) / 9.2 (12.5) |
| **`+ Self GenSelect`** | **93.3** | **80.0** | **73.5** | **15.7** |

### 4.2 二阶段难题精炼、线性合并与推理优化消融（Table 6, 8–10 & §6）

论文用三组极其干净的受控实验拆解了数据配比、模型融合与部署推理效率之间的真实权衡：

| 消融实验维度 | 关键对照配置 | 核心实测数据 | Builder 工程结论 |
| :--- | :--- | :--- | :--- |
| **二阶段难题 SFT（Table 6）**<br>Comp-Math-24-25 `maj@64`<br>（2.2M 奥赛、`pass≤0.3`、`≥5K tok`） | 1.5B CoT / TIR<br>7B CoT / TIR<br>14B CoT / TIR | 55.1 → **58.2** / 64.1 → **64.5**<br>61.3 → **62.5** / **71.1** → 70.7<br>62.9 → **65.2** / **74.6** → 73.4 | 纯 CoT 收益显著（+1.2 ~ +3.1 pp），但 TIR 持平或微降，32B 甚至整体退化故跳过 |
| **CoT + TIR 线性合并（Table 10）**<br>Comp-Math-24-25 `maj@16 / pass@16`<br>及均长 / 代码调用次数 | 纯 CoT（2.2M 8ep）<br>纯 TIR（15K 400 步）<br>**`CoT*0.3 + TIR*0.7`** | 62.9 / 76.2 \| 11,203 tok \| —<br>66.8 / 80.1 \| 15,834 tok \| 2.73 次<br>**69.1 / 81.3** \| **12,489 tok** \| **0.85 次** | 极简线性权重合并反超全部单模型，同时将输出长度缩短 **21%**、代码调用锐减 **69%** |
| **4×L4 推理量化与投机解码（Table 9）**<br>吞吐（tok/s）与 AIME24/25 `maj@12` | BF16 / W8A16 / W4A16<br>FP8<br>**FP8 + ReDrafter** | 210 (82.7/66.7) / 315 (82.7/66.7) / 436 (72.7/60.7)<br>310 tok/s (83.3 / 68.7)<br>**554 tok/s** (81.3 / **71.3**) | W4A16 虽快但精度崩 10 pp；在 100K OMR 解上训练的 3-token RNN ReDrafter（~65% 全接受）提速 **2.6×** 且精度不损 |

- **小模型 TIR 的未完成率陷阱（Table 8）**：在 32K 输出预算下，1.5B 的 TIR 未产出 `\boxed{}` 的未完成率高达 **40.31%**（CoT 仅 2.23%；7B TIR 为 6.45% vs CoT 0.98%，14B TIR 为 4.06% vs CoT 1.13%），导致小模型 `pass@1` 反而低于 CoT，只在多采样投票下才反超。
- **AIMO-2 竞赛实战与时限复盘（§6.3–6.4）**：Kaggle 夺冠版 14B 放弃了 GenSelect（受限于 5 小时离线时间）和证明转换题，在 TensorRT-LLM **FP8 + ReDrafter** 之上配套了 350s 基础时限 + 210s 共享时间池（单题上限 560s）、16 并发中前 4–5 票一致即早停与拖尾取消，以及每题至多 6 次调用、单次 2s 超时、截断前 200 字符的 Flask Python 沙箱。然而后期更强 Checkpoint 因平均生成长度意外增加 **~10%**，透支了依赖简单题省时反哺难题的共享时间池，导致最终未能换下早期 14B 夺冠提交；同时团队还发现，即便设 `temperature=0` 与 `redrafter_greedy_search`，TensorRT-LLM 批处理相同 Prompt 仍会因底层浮点微小误差累积产出可观的多样性。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 警惕「合成题改写扩量」的隐性毒化：必须对每个子来源做独立消融放行

- **论文/一手锚点**：OpenMathReasoning 在 HF 卡片中自曝了一起价值连城的反直觉事故——管线 Bug 意外丢掉 **137K 证明转换题**，事后找回并加回训练集反而导致 **SFT 掉点**；同时 AIMO-2 夺冠 14B 的 2.2M CoT 子集也主动排除了全部证明转换题，且数据准备第一步就果断剔除了 AoPS 的 `Middle School Math` 低难板块。
- **落地做法**：在我们自建或扩增推理/工具 Benchmark 与训练语料时，严禁把“自动化题型转换产物（如证明转填空、开放问答转单选）”和“原生高质量真题”直接混为一锅端。必须像 OpenMathReasoning 的 `problem_type` 字段（`has_answer_extracted / no_answer_extracted / converted_proof`）一样保留严格来源标签，上线前按子来源做小规模**增量消融检验**——凡拉低目标能力或引入伪真值噪声的合成子集，宁缺毋滥。
- **适用边界与避坑**：对于纯众数投票伪真值（`no_answer_extracted` 与 `converted_proof`），当题目本身超出教师模型能力边界导致群体共识一致犯错时，众数投票会把系统性错解固化进训练集；该策略只适用于**教师模型在目标难度的 `maj@32` 显著高于随机且具有高一致置信度**的题域。

### 5.2 用「轻度微调指令跳板 + 初期严滤、后期放开」两段法攻克冷启动工具数据合成

- **论文/一手锚点**：最强推理模型（DeepSeek-R1/QwQ-32B）无法直接靠 Prompt 稳定输出 TIR；团队先借保留指令遵循的 `LIMO-Qwen-32B` 产出 1.2M 原始样本，再用**新颖性×重要性两轴严滤**浓缩出 15K 高纯度 Stage-0 种子（剔除 98.75% 伪验算废代码），微调 QwQ-32B 后在 Round-1 **果断撤掉两轴过滤**以避免过度削减多样性与规模，最终自举至 1.7M。
- **落地做法**：当我们为新工具协议、新沙箱或新思维范式（如代码+检索混合推理）合成冷启动数据时，不要死磕最强闭源/重度 RL 模型去硬磨 Prompt 格式；可采用“**强指令遵循轻量跳板模型 + 极严种子质检（只留工具带来不可替代增益的 1%–5% 黄金种子）→ 微调强底座 → 放宽过程微操过滤、仅保终态正确与基本工具契约规模化自举**”的两段式策略。
- **适用边界与避坑**：Stage-0 严滤虽能迅速教模型“何时该用工具”，但也伴随极高的样本丢弃成本；同时要监控合成数据在中小模型上的**未完成率（Unfinished Rate）**（如 1.5B TIR 高达 40.31%），必要时控制单题最大工具轮次或引入 CoT/TIR 混合配比防止小模型陷入代码死循环。

### 5.3 把「显式计算预算倒计时」与「原生可读长摘要」直接烘焙进训练数据契约

- **论文/一手锚点**：OpenMathReasoning 在数据层做了两项极易被忽略却影响深远的“接口塑形”：① 在 TIR 数据中随机设定 $B \in [1,8]$ 次代码上限并注入剩余次数系统通知、剔除越界样本，使模型习得显式预算规划；② 用 `Qwen2.5-32B-Instruct` 重写全库 DeepSeek-R1 的单字极短总结，保证生成模型既保留深度 `<think>` 探索、又输出结构化可判读的终态推理摘要（弃样率 $<5\%$）。
- **落地做法**：构建任何面向多步工具调用或测试时缩放（Test-Time Scaling）的数据集时，不要把推理期需要的“预算意识”和“交付物可读性”留到推理 Prompt 里临时抱佛脚。应在数据合成期就：① 将**可变步数/工具次数预算与倒计时观测**注入训练样本并清理违约轨迹；② 对教师模型过于潦草或只吐答案的终态回复执行**答案保真检验下的摘要重写**，使其天然适配下游人类审查、自动化 Rubric 评估与生成式多解择优。
- **适用边界与避坑**：重写摘要时必须执行像论文一样的**终态答案一致性硬核验**，否则摘要模型极易在整理过程里偷偷“脑补改对”原本错误的推导，制造思考链与总结自相矛盾的脏数据。

### 5.4 用「多采样基线通过率（`pass_rate_72b`）+ 解长度双标尺」构建抗饱和困难分层

- **论文/一手锚点**：团队用 `Qwen2.5-Math-72B-Instruct` 32 次采样的实测通过率对题目动态分配合成预算，并在二阶段精炼中以 `pass_rate <= 0.3` 叠加 `solution_length >= 5,000` tokens 及奥赛来源锁定 2.2M 极难子集；同时也诚实记录了该方案在 32B 上出现退化、且易把平均输出长度推高 ~10% 的双刃剑效应。
- **落地做法**：打造抗饱和高难 Benchmark 或课程学习数据集时，用**参考强模型多次采样的经验通过率**（而非人工拍脑袋打的 Easy/Medium/Hard 标签）对题库精细分桶，将有限专家标注与多路合成算力精准投向通过率处于 $0.05\text{–}0.35$ 的“高信息量攻坚带”，并强制将“推理长度膨胀（Token Inflation）”纳入每次数据迭代的副指标监控。
- **适用边界与避坑**：单纯按 `solution_length >= 5,000` 筛选高难样本存在**奖励啰嗦（Verbosity Bias）**风险——可能把反复绕弯兜圈的低效解误当成高难深度解，进而在受时限约束的生产场景（如 AIMO-2 动态时间池）反噬有效吞吐；更稳妥的做法是结合问题难度分桶与**简洁正确解/线性合并**平衡长度与深度。

### 5.5 善用「同底座能力权重线性合并」作为数据配比之外的低成本行为调节旋钮

- **论文/一手锚点**：Table 10 证明，把同一起点微调出的 CoT Checkpoint 与 15K TIR Checkpoint 按 `0.3 : 0.7` 线性融合，不仅准确度超越任一单模型（69.1% vs 62.9%/66.8%），还把代码调用频次削减近 70%（2.73 → 0.85）、回复长度缩短 21%。
- **落地做法**：当我们拥有多份不同行为倾向的合成数据集（如“稳健纯推理”vs“高频工具调用”、“详尽探索”vs“紧凑直答”）时，不必反复从零网格搜索重训昂贵的全量混合比例；可以先在统一基准模型上分轨微调（或做轻量领域增量微调），再通过验证集网格搜索线性权重合并系数，精确调出帕累托最优的精度-时延-工具频次平衡点。
- **适用边界与避坑**：权重线性合并强依赖于**待合并模型共享同一预训练/中期起点且偏离幅度可控**（如论文中 TIR 仅在 CoT 基础上微调了 400 步）；若两分支训练步数过长、参数空间漂移过远，简单线性插值往往失效甚至导致能力崩塌。

## 原始资料与溯源

- **论文原文**：[arXiv:2504.16891 — AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset](https://arxiv.org/abs/2504.16891)（NVIDIA，2025-04）
- **开源代码与配方**：[NVIDIA-NeMo/Skills](https://github.com/NVIDIA-NeMo/Skills)（Apache-2.0，含 `recipes/openmathreasoning/` 全套生成/筛选/评测脚本）
- **开源数据集与模型**：[nvidia/OpenMathReasoning](https://huggingface.co/datasets/nvidia/OpenMathReasoning)（CC BY 4.0，含 `cot` 3,201,061 条、`tir` 1,718,466 条、`genselect` 565,620 条与 `additional_problems` 193,170 条） · `nvidia/OpenMath-Nemotron-{1.5B,7B,14B,14B-Kaggle,32B}`
- **知识库索引回链**：[`Material-Collection/21-data-synthesis.md`](../../Material-Collection/21-data-synthesis.md)
- **查阅与核验范围**：已直接精读 arXiv `2504.16891` HTML 全文（正文 §1–§8、Table 1–10 含 DOM `.ltx_phantom` 精确数字核验、Figure 1–4 及 Appendix A–F），并核验 `nvidia/OpenMathReasoning` Hugging Face 数据集卡片（含 540K vs 306K + 137K 证明题 Bug 勘误）及 `NVIDIA-NeMo/Skills` 源码配置（`recipes/openmathreasoning/pipeline/`、`check-contamination.yaml`、`math.yaml`）；所有数字、提示词结构与实验结论均严格锚定一手资料。
