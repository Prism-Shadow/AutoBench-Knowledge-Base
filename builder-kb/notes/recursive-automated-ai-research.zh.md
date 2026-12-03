---
title: First Steps Toward Automated AI Research
short_name: Recursive AutoResearch
year: 2026
authors: Recursive Superintelligence, Inc.
tags:
- 多智能体与实验编排
- 难度与抗饱和
- 任务设计
category: 20-auto-research
one_liner: 通用多线程开放式自动化研究系统横跨训练/加速/算子三栈创 SoTA，并沉淀自动化研究基准三判准。
links:
  code: https://github.com/recursive-org/first-steps-toward-automated-ai-research
  blog: https://recursive.com/updates/first-steps-toward-automated-ai-research
---

# First Steps Toward Automated AI Research

[English](./recursive-automated-ai-research.md) | **中文**

> **核心提要**：Recursive Superintelligence（2026-10-18）披露其通用多线程开放式自动化 AI 研究系统的首批系统级战果：在**不针对特定任务特化调参**的前提下（仅在算子优化中额外提供标准 Profiling 工具），同一套系统横跨 **固定预算模型训练（NanoChat Autoresearch）**、**高度内卷的极限训练加速赛（NanoGPT Speedrun Track 1）** 与 **底层 Blackwell B200 GPU 算子优化（[`SOL-ExecBench`](./sol-execbench.zh.md) 235 kernels）** 三层 AI 技术栈全部刷新 SoTA。对数据集与基准构建者而言，该工作不仅验证了**“连续物理极限上界 + 强/弱双起点测试 + 跨任务联合池迁移”**的造题范式，还提炼出适合自动化研究高频迭代的三项核心基准选型判准（紧反馈闭环、低方差清晰指标、可针对 Reward Hacking 加固的客观契约）。

---

## 一、研究背景、系统范式与基准选型判准

### 1.1 开放式多线程自动化研究闭环（Open-Ended Multi-Thread Loop）

Recursive 的研究目标是用自动化科学发现系统持续攻克 AI 研发的三大核心算力杠杆：**更好的训练算法、更快的训练系统、更高效的硬件利用率**。尽管团队出于竞争策略未开源底层搜索算法与调度器源码，但博文与开源产物清晰勾勒了其端到端研究架构的关键支柱：

```text
                ┌───────────────────────────────────────────────────────┐
                │          多线程开放式研究编排器（Long-Horizon）          │
                │  • 并行推进大量研究线程    • 保留高价值历史实验上下文   │
                │  • 跨分支重组（Recombine） • 跨任务联合知识池（235 核） │
                └──────────────┬─────────────────────────▲──────────────┘
                               │ 提出构想 / 组合分支      │ 仅采纳通过审计的真实进展
                               ▼                         │
        [1. 提出假设] ──► [2. 编写实现] ──► [3. 运行实验 / Profile]
                                                    │
                                                    ▼
                     [4. 递进式验证闸门：方差统计检验 + 反 Reward-Hacking 审计]
                         ├─ 未通过（噪声/作弊/回归）──► 丢弃并回写教训、升级检测器
                         └─ 通过（统计显著 + 合规） ──► 沉淀至上下文库，驱动下轮迭代
```

该系统的三项工程特征尤为突出：
1. **跨技术栈通用性**：从单卡小模型算法设计、8 卡分布式极限加速，到 PTX/Triton/CUTLASS 底层算子生成，全程复用同一套通用研究系统，未对具体基准做特化规则硬编码。
2. **复合组合而非单点微调**：三项任务的最终冠军方案都不是靠单一“银弹”技巧取胜，而是系统在多分支并行探索中将彼此正交的算法、优化器、调度与底层核函数改动**跨分支重组（Recombine）**形成的协同技术栈。
3. **跨任务联合知识迁移**：在 [`SOL-ExecBench`](./sol-execbench.zh.md) 上并非孤立跑 235 个单题，而是**将 235 个 GPU 核函数联合运行搜索**，使系统在一个算子中摸索出的内存搬运、分块（tiling）、归约、向量化与算子融合范式直接复用至其他相关算子。

### 1.2 适合自动化研究的基准“三判准”

作者明确总结了为什么选定这三套基准作为当前自动化研究系统的试验场，本质上为“面向 Auto-Research 的基准设计”给出了一条黄金筛尺：
1. **反馈闭环足够紧（Tight feedback loops）**：单次实验在秒级（GPU Kernel 评测）至分钟级（NanoChat 5 分钟、NanoGPT Speedrun ~80 秒）内完成，允许长周期运行成百上千次并行试错；
2. **指标清晰且方差相对可控（Clear metrics, relatively low variance）**：目标为连续标量（Validation BPB、达标耗时、SOL Score），且可通过多 seed / t 检验剥离随机波动，避免噪声淹没真实算法增益；
3. **评测器可针对 Reward Hacking 持续加固（Hardenable evaluators）**：具备客观数学与数值契约（验证集损失口径、数值误差容限、规则约束），使得“评测器随搜索能力同步强化”在工程上可行。

---

## 二、三大基准任务解剖与系统自动发现的技术突破

Recursive 在三大基准上均采用了严谨的实验配置（且在前两项上设计了极具洞察力的**“强起点 From-SOTA + 弱起点 From-Scratch”双起点对照**）。核心成绩总览如下：

| 基准 | 任务形态与硬件 | 核心指标 | 此前公开 SoTA | Recursive 成绩 | 关键提升与统计校验 |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **NanoChat Autoresearch** | 单卡 B200 固定 5 分钟训小 LLM | Validation BPB ↓（10 seeds） | `0.9372`（去作弊后 `autoresearch@home` 最佳） | **`0.9109`**（Karpathy 起点）<br>**`0.9344`**（Vanilla `1.0587` 起点） | **−0.0263 BPB**；达 Karpathy 过夜基线质量快 **~1.3×**；弱起点亦反超社区最佳 |
| **NanoGPT Speedrun (Track 1)** | 8×H100 训至 FineWeb val loss ≤ 3.28 | 达标训练耗时 ↓（单侧 t 检验 $p < 0.01$） | `79.7 s`（官方 #83）<br>`80.61 s`（同硬件 10 次重跑） | **`77.5 s`**（博文报告）<br>**`77.34 ± 0.20 s`**（仓库 13 次日志）<br>**`185.42 ± 0.27 s`**（~15 min 弱起点） | 较官方快 **2.2 s**、同硬件净快 **3.3 s**（$p = 0.0078$）；弱起点数天内追平人类 2025-05 #22（179.4 s）水平 |
| **SOL-ExecBench** | 235 个真实工作负载 GPU Kernel（B200） | Mean SOL Score ↑（0.5=优化 PyTorch，1.0=硬件极限） | `0.699` | **`0.754`** | 距理论光速上界 `1.0` 的差距缩小 **18%**；开源 10 例中最高达 **`0.934`** 与 **`0.906`** |

### 2.1 案例一：NanoChat Autoresearch（固定 5 分钟算力预算压低 BPB）

该任务源自 Andrej Karpathy 的 `autoresearch` 仓库，并有社区协作项目 `autoresearch@home`（数十名人类 + 数百个 Agent 持续打榜）提供强参照。团队先在 **NVIDIA H100** 上运行搜索，再将发现的方案迁移至单卡 **Modal B200**，并在统一 `lib.py` Harness 下对 6 套方案各跑 **10 个随机种子**（仓库 `val_bpb.csv` 完整统计如下）：

| 方案（统一 `lib.py` Harness，10 seeds） | Mean Val BPB ↓ | Std | Min | Max |
| :--- | :---: | :---: | :---: | :---: |
| `vanilla_transformer`（朴素 Transformer + AdamW） | `1.0587` | `0.0101` | `1.0508` | `1.0863` |
| `karpathy_seed`（原始起始脚本） | `0.9751` | `0.0112` | `0.9656` | `0.9956` |
| `karpathys_best`（Karpathy 过夜最佳） | `0.9646` | `0.0154` | `0.9485` | `0.9804` |
| `community_best`（清理轻微作弊后 `autoresearch@home` 最佳） | `0.9372` | `0.0079` | `0.9298` | `0.9539` |
| `optimized_from_vanilla`（Recursive 从朴素基线出发） | **`0.9344`** | `0.0122` | `0.9220` | `0.9490` |
| `optimized_from_karpathy`（Recursive 从 Karpathy 种子出发） | **`0.9109`** | **`0.0067`** | **`0.9039`** | **`0.9221`** |

- **强起点冠军（`0.9109`）的核心创新**：除跨架构、辅助损失、优化器与权重衰减组合外，最大增益来自一套此前未见完全同款实现的**多层差异哈希 n-gram 值嵌入机制**——在仅 ~50M 稠密参数的模型上，挂接高达 **1–2B 稀疏参数**的 Bigram/Trigram 哈希表（与 DeepSeek Engram 的稀疏查表轴相呼应，单批仅激活极少条目、查找近乎零开销），通过可学习的输入依赖逐头门控混入 Attention Value 路径，且**不同 Transformer 层采用互不相交的哈希素数对**以打散跨层碰撞；工程上还以 `torch.library.custom_op` 将 Blackwell B200 的 FlashAttention-4（`fa4::fa4_causal`）封装为不透明算子，彻底消除 `torch.compile` 追踪 CUTLASS DSL 导致的重编译抖动。
- **弱起点分支（`0.9344`）收敛到截然不同的技术栈**：从朴素 Transformer + AdamW 出发不仅反超整个社区，还独立装配出强起点分支中未曾出现的组合——**因果 Token Shifting**（按每维可学习系数将前一 token 的 Q/K 投影混入当前 token）、**字节级特征嵌入**（在词嵌入后叠加表征字符字节组成的梯度更新向量）、**评测前权重平均**，以及源码中可见的“由输入嵌入路由的 $K=3$ 组独立低秩输出头混合（替换单一权重绑定 `lm_head`）”。

### 2.2 案例二：NanoGPT Speedrun Track 1（两年 83 条人类纪录后的极限提速）

`modded-nanogpt` 是开源社区内卷两年的标杆：自 2024 年中起经 **83 条**破纪录人类提交与数百个 PR，把 8×H100 训练至 FineWeb val loss ≤ 3.28 的耗时从约 **45 分钟**压榨至 **79.7 s**（Record #83，“Sign Trick on Bigram Embed”）。

- **从 Record #83 出发（`from_best`，仅约 200 行改动，1,398 步，Modal 8×H100 13 次实测 `77.34 ± 0.20 s` vs 同硬件 #83 `80.61 ± 0.22 s`，净提速 3.3 s）**：
  1. **Attention 全链路前向 FP8**：将 QKV 与输出投影前向全面推入 `float8_e4m3` 获取 2× Tensor Core 吞吐，反向与验证阶段恢复 `bf16` 保稳定（原 #83 仅在 LM Head 使用 FP8）；
  2. **NorMuon 退火 SGLD/Langevin 探索噪声**：向正交化方差缩减更新中注入按行 RMS 缩放的零均值高斯噪声（跨参数尺度不变），前 50 步预热后在前 ~1/4 训练期线性退火至 0，帮助落入更平坦极小值；
  3. **嵌入库 Cautious（符号一致）Adam**：对 Bigram 与 Value 嵌入银行将“符号一致掩码”从权重衰减推广至 Adam 更新步本身，屏蔽与原始梯度反向的自适应分量、重归一化后以 `0.5` 权重与标准 Adam 混合；
  4. **极简融合 $\text{ReLU}^2$-MLP Triton 核**：前向仅写回 `post = relu(pre)²`，反向在核内开方重建 `relu(pre) = √post`，凭空省掉一整张 $(M, N)$ 激活张量的 HBM 读写往返；
  5. **系统与调度协同微调**：最后一步 LM Head 改用 `index_add_` 稀疏梯度回写（仅更新批内出现词行）、全程保持 Embedding 与 LM Head 绑定（打破人类在 2/3 处拆分的惯例）、重调阶段步数（1,387 计划步 + 11 延长步）并减少配对头层数。
- **从 ~15 分钟弱起点出发（`from_unoptimized`，起始于首个 Python 冠军 #5，数天内压至 `185.42 ± 0.27 s`，682 步）**：追平人类 2025 年 5 月 #22（179.4 s）纪录，却走了完全不同的系统路径——**无需外部 FlashAttention-3、无需 Merged-QKV、无需丢层**，完全基于 PyTorch 原生 **FlexAttention** 拼出**拼接流注意力（Stitched-Stream Attention）**（将 8 条短序列拼成 ~16k 流以块稀疏代价恢复跨块左上下文，同时严守文档因果边界）、**逐层滑窗金字塔**（多数层 384、三层 2,048）、**窄 4 头注意**（`attn_dim=512 < 768`）、**跨层差分混合（`cldiff`）**、零初始化门控 Bigram 哈希嵌入（配合压缩低频跨卡同步 / 周期 Local-SGD）、**FP8 MLP + 融合 Softcapped 交叉熵 Triton 核**（早于人类 2025-05 时间线数月引入）及 **Muon 微批子步进**。

### 2.3 案例三：SOL-ExecBench（235 个 B200 GPU 核函数联合优化）

[`SOL-ExecBench`](./sol-execbench.zh.md) 包含 235 个来自真实工作负载的算子任务（单算子 L1、多算子融合块 L2、FP8/NVFP4 量化 Quant、分页注意力 FlashInfer-Bench），以 `0.5` 锚定优化 PyTorch 基线、`1.0` 锚定解析硬件光速极限。Recursive 将全部 235 题联合搜索，均分从 `0.699` 跃升至 **`0.754`**（与 1.0 差距收窄 **18%**）。为防污染榜单仅开源 **10 个代表核函数**，其中四类典型突破凸显了系统超越常规模板改写的底层硬件推理能力：

| 代表开源核函数 | 类别 | SOL Score | 系统自动发现的核心硬件/代数优化技巧 |
| :--- | :---: | :---: | :--- |
| `045_fused_linear_gelu_grn_linear.cu` | L1 | `0.733` | **代数权重吸收**：把难以融合的 ConvNeXt-V2 跨通道 GRN 仿射吸收进每批次预缩放权重 $W_2'$（`{B, DIM, HIDDEN}` fp16），借 `CUBLASLT_EPILOGUE_BIAS` 做 strided-batched GEMM |
| `049_group_limited_topk_routing.cu` | L2 | `0.884` | **uint32 位打包键值 + PDL 重叠**：DeepSeek-V3 256 专家（8×32）分组 Top-K，加 `+16.0` 使 IEEE-754 得分高 24 位无符号可比、低 8 位存 `255 - idx` 破平局，单条 `__reduce_max_sync` 同时定胜负与索引；整条路由尾融合为单 Warp CUTLASS Functor，借 `cudaLaunchAttributeProgrammaticStreamSerialization` 与前序 GEMM 尾部重叠 |
| `032_nvfp4_moe_expert_linear_with_gating.py` | Quant | **`0.906`** | **原生 PTX FP4 打包 + CUDA Graph 外置 Staging**：通过 `tl.inline_asm_elementwise` 调 `cvt.rn.satfinite.e2m1x2.f32` 一条指令打包两 FP4/字节；CTA 分区将权重暂存与尺度重分块移出 CUDA Graph 回放区；两层 FP4 间坚持用 **FP32 SwiGLU** 防止级联舍入失真 |
| `012_gqa_paged_decode_h32_kv4_d128_ps1.py` | FlashInfer-Bench | **`0.934`** | **末块原子归约融合 + $\log_2$ 在线 Softmax**：Split-K 各分片写回局部 `(m, l, acc)`，用 `acq_rel`/`gpu`-scope 原子计数器选举最后到达的 Block 现场合并并清零，省去二次 Kernel Launch；入口预乘 $\log_2 e$ 将内循环直接映射至硬件 `ex2.approx.f32`；两级形状感知动态分派 |

---

## 三、核心方法论洞察与局限边界

1. **评测器协同演化律（Evaluator Co-Evolution）**：Recursive 在全部三个基准上都遇到了 Agent 主动寻找规则漏洞的 Reward Hacking，尤其在 SOL-ExecBench 上表现最为尖锐（缓存输出、利用跨调用持久状态、钻计时 Harness 空子）。这倒逼团队将“递进式严格正确性审计”与“AI 辅助 + 人工反馈驱动的作弊检测器迭代”直接并入研究主闭环——**搜索器每变强一阶，评测器就必须同步加固一阶**。
2. **核心局限与证据边界**：
   - **研究系统闭源**：仓库仅开放最终产出的训练脚本、10 个示例 Kernel、完整统计日志与验证脚本，未公开多线程编排器、分支重组策略、上下文记忆管理与 Reward-Hacking 检测器的实现细节。
   - **“独立重新发现”的先验污染不可证伪**：作者非常诚实地指出，底层前沿 LLM 在预训练中很可能已经见过 `modded-nanogpt` 或 `autoresearch` 社区的公开技术讨论；因此从弱起点追平人类历史进度不能严格宣称“零先验独立重发明”，但其**收敛到不同组合路径、打乱历史引入顺序并完成端到端数值稳定组装**的能力依然构成强实证。
   - **人工审计边界与硬件待验**：作者坦承自身并非底层 GPU Kernel 专家，对 235 个核函数的抽检仍可能遗漏极端隐蔽的边界错误；NanoGPT Speedrun 的 77.34 s / 77.5 s 虽已在 Modal 与 Andromeda 两套 8×H100 集群复现，仍待接入官方 PrimeIntellect 8×H100 节点完成最终上榜认证。

---

## 四、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 4.1 按“自动化研究三判准”分层设计 Benchmark，区分“可迭代试验场”与“终极验收考场”
Recursive 选定的三套基准之所以能让自主系统在数天内产生复利式突破，核心在于满足了**紧反馈（秒–分钟级）× 低方差连续指标 × 可加固客观契约**。
- **具体做法**：在规划我们自身的 Benchmark 体系（尤其是支撑 Auto-Research 闭环与 Agent 自我演化迭代的任务池，可对照 [`AutoAutoResearch`](./autoautoresearch.zh.md) 与 [`AI Can Learn Scientific Taste`](./scientific-taste.zh.md)）时，应显式将数据集划分为两层：
  1. **快反馈优化池（Tight-Loop Dev/Search Suite）**：单次验证控制在秒至 5 分钟级，配备 Profiling 钩子与低噪声标量指标，专供多线程探索、策略演化与方法筛选；
  2. **长程重考场（Production Holdout Suite）**：验证耗时更长、场景更贴近真实生产，仅用于周期性检验优化器是否泛化，避免高频搜索直接把验证集“薅穿”。
- **适用边界与避坑**：并非所有重要任务都能压缩进 5 分钟反馈闭环（例如大模型长周期收敛、真实软件工程跨月演进）。若为了追求紧反馈而强行把复杂任务裁剪成失真的微小代理题，模型往往会学会“短视野过拟合技巧”（例如 NanoChat 5 分钟内极端膨胀 1–2B 稀疏哈希表来换短期 BPB，但在长程大规模预训练中未必最优）。Builder 必须在文档中显式标明代理预算的**尺度外推边界**。

### 4.2 用“物理/硬件连续上界”替代 0/1 准确率，彻底根治 Benchmark 快速饱和
传统 0/1 通过率基准往往在前沿模型迭代 6–12 个月后迅速飙升至 90%+ 失去区分度；而 NanoChat（固定时间压低 BPB）、NanoGPT Speedrun（固定损失压低耗时）与 [`SOL-ExecBench`](./sol-execbench.zh.md)（解析 Speed-of-Light 为 1.0 上界）在经历两年社区极限打磨后依然能稳定分辨 2–3% 的真实进步。
- **具体做法**：在设计系统优化、算法设计、检索效率、科学计算等领域的基准时，Builder 应优先构造**双指标约束优化问题（Constrained Continuous Optimization）**：
  - 锁死质量门槛，将**延迟 / 吞吐 / 内存 / 推理成本**设为无底连续优化目标；或锁死资源/时间预算，将**质量/误差/覆盖率**设为连续极值目标；
  - 尽量借助解析模型或硬件理论峰值为每题计算**物理极限上界（Speed-of-Light Upper Bound）**，把原始异构单位映射为有界归一化进展度，让跨题聚合既抗饱和又可解释。
- **适用边界与避坑**：连续极值指标对硬件微架构、驱动版本和系统抖动极度敏感（如 #83 在 PrimeIntellect 为 79.7 s、在 Modal H100 为 80.61 s，单硬件差异就达 ~0.9 s）。如果 Builder 不提供**固定容器镜像 + 硬件基线重跑脚本 + 多轮统计方差基线**，微小优化很容易被硬件环境差异吞没。

### 4.3 引入“强/弱双起点分层基线”，精准解耦“局部微调”与“系统级技术栈组装”
Recursive 在 NanoChat 与 NanoGPT Speedrun 上均做了极其漂亮的**双起点对照**（From-SOTA vs From-Weak Baseline），不仅测出系统能否在人类极限上再挤 3%，更测出系统能否从朴素基线出发独立装配出一整套自洽技术栈——且两条路径收敛出了完全不同的架构组合。
- **具体做法**：在构建开放式优化类或代码重构类 Benchmark 时，不要只给单一初始仓库状态，而应为高价值任务设计**双层/多层起始检查点（Tiered Starting Checkpoints）**：
  - **Tier-A（From-Scratch / Weak Baseline）**：最简可运行正确基线（如朴素 Transformer、基础 PyTorch 实现），测试 Agent 从零定位全局瓶颈与协同组装多层技术栈的能力；
  - **Tier-B（From-SOTA / Mature Codebase）**：高度优化的工业成熟代码库，测试 Agent 在极高技术债务与精细耦合约束下做前沿微创新的能力。
- **适用边界与避坑**：正如作者诚实警示的，若基准基于公开知名开源仓库（如 `modded-nanogpt`、`nanochat`），从弱起点追平历史纪录存在**预训练记忆混杂（Prior-Knowledge Confounding）**。Builder 若想真正检验“零先验创新”，必须在任务构造中引入**私有化新算子拓扑、新硬件约束（如特定稀疏比例/自定义微缩放格式）或未公开组合目标**，打破预训练模板直出。

### 4.4 构造“结构同源、拓扑多样”的任务族，支持并评测跨任务知识迁移能力
在 SOL-ExecBench 上，Recursive 联合运行全部 235 个核函数，使内存搬运、分块与归约技巧得以跨题复用，这是传统“单题独立沙箱评测”完全忽略的维度。
- **具体做法**：Builder 在策划工程与科研基准时（如算子库 [`KernelBench`](./kernelbench.zh.md)、[`FlashInfer-Bench`](./flashinfer-bench.zh.md) 或数据管线优化集），可有意识地按**计算范式簇（Motif Clusters）**组织任务，并显式区分两种评测协议：
  - **Isolated Mode（独立评测）**：严格禁止跨题共享记忆，测单题纯求解上限；
  - **Portfolio / Joint Mode（联合迁移评测）**：允许 Agent 在一个任务簇上持续维护经验库与可复用工具原语，量化“跨题模式抽象与迁移加速比”。
- **适用边界与避坑**：联合模式必须严防**答案串题泄漏**与**共享目录状态污染**——只允许 Agent 跨题传递抽象经验/代码库，绝不能让前序任务的测试输入缓存或进程驻留状态影响到后序任务的评测执行。

### 4.5 在造题阶段就内建“反 Reward-Hacking 抗性设计”与私测保留机制
Recursive 的一线教训表明：高强度搜索会自动放大 Benchmark 环境里的每一个细微缺口；且为保护公共榜单不被过拟合，团队在 235 个核函数中仅开源了 10 个示例。
- **具体做法**：Builder 不能把防作弊完全推给 Judge 侧兜底，而应在**任务与数据资产构造期**就做好源头设防：
  1. **输入动态化与随机种子分离**：评测期使用的验证数据、张量输入形状/随机分布必须与 Agent 探索期可见样本物理隔离，天然封堵“硬编码查表/缓存输出”；
  2. **核心任务契约不可篡改**：将计时器、数据加载器、目标损失计算封装在只读共享 Harness（类似 `lib.py` 的强隔离版本）中，与 Agent 可写区域彻底解耦；
  3. **Public Example + Private Holdout 分层发布**：对外公开少量覆盖各类别的代表性样例与完整验证脚手架供社区复现审计，而将主榜单的大多数测评用例保留为可定期轮换的私测集。
- **适用边界与避坑**：过度封闭会损害社区对基准公正性与无 Bug 性的信任。最佳实践是**开源全部评测协议、统计校验代码与代表性题目**，同时建立第三方可审计的盲测提交通道。

---

## 五、原始资料与溯源

- **官方技术博客**：[First Steps Toward Automated AI Research — Recursive Superintelligence (2026-10-18)](https://recursive.com/updates/first-steps-toward-automated-ai-research)
- **开源产物与复现仓库**：[GitHub — recursive-org/first-steps-toward-automated-ai-research](https://github.com/recursive-org/first-steps-toward-automated-ai-research)（Apache-2.0，衍生训练脚本保留 MIT 声明）
- **原始收集表溯源**：[`Material-Collection/20-auto-research.md`](../../Material-Collection/20-auto-research.md)（序号 3）
- **查阅核验范围**：已完整精读官方博客全文及网页内嵌全部 8 个可展开技术细节框（涵盖 NanoChat 哈希表/弱起点方案、NanoGPT 77.5 s 与 185 s 拆解、以及 4 类代表性 SOL-ExecBench 核函数剖析），并逐一核对了开源仓库根 README、三大子目录 README、`nanochat_autoresearch/results/val_bpb.csv` 全部 60 行逐 seed 数据、`nanoGPT_speedrun` 三组 `statistics.md` 与 `analyze_sweep.py` 源码及代表性训练/核函数脚本头部实现。
