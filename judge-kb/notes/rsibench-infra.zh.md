---
title: 'RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?'
short_name: RSIBench-Infra
year: 2026
authors: Hanlin Wu, Yifei Wang, Zhicheng Cai, Wenxuan Tan, Jiahao Li, Huan-ang Gao, Wei-Ying Ma, Ya-Qin Zhang, Jingjing Liu, Hao Zhou (ByteDance Seed; Tsinghua AIR; SIA-Lab)
tags:
- 反作弊与隔离
- 性能与抗饱和指标
- 可解性与判分器自检
category: 09-infra-benchmark
one_liner: 以 OCI 三作业隔离、多模态/训练质量门控、正负控制自检与系统级 SOL 评分评测跨栈 Infra。
links:
  paper: https://arxiv.org/abs/2611.24395
  blog: https://rsibench-infra.github.io
---

# RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?

[English](./rsibench-infra.md) | **中文**

> **核心提要**：ByteDance Seed 与清华 AIR 联合 SIA-Lab（arXiv 2026-11）推出的生产级跨栈训练/推理系统优化基准（20 题含 16 推理 + 4 全参数 BF16 训练，覆盖最高 32 卡 H20 GPU / 昇腾 910B2 NPU 及 5 题单卡 Lite Set）。从 Judge 与评测架构视角看，RSIBench-Infra 堪称**开放式系统优化基准可信评测的工业教科书**：它以 **OCI 文件系统镜像层（`submit_oci.tar.gz`）+ Agent / Serve-Train / Clean Benchmark 三作业物理隔离**根治跨栈改动下的环境污染与计时篡改；针对 6+ 模态推理与 4 类分布式训练逐一设计严苛的**端到端质量门控**（包括 Wan2.2 逐视频 7 项硬界与 VL GRPO 7 族信号 + `LR=0` 隔离 KL 梯度探针 + 灰色未决拒授分区），并用**正负控制实验（no-update / 错 LR / 删 MTP / 删 KL）反向校准判分器自身无盲区**；同时叠加**独立合规/反作弊审查**（实测拦截通过 WER 门控却私删 repetition penalty 的隐蔽捷径），并借 **AISimulate** 将 [`SOL-ExecBench`](./sol-execbench.zh.md) 的光速有界评分推广至跨异构单位的全系统端到端吞吐。

---

## 一、核心评测难题与三作业信任边界设计

在传统单层算子基准（[`KernelBench`](./kernelbench.zh.md)、[`TritonBench`](./tritonbench.zh.md)、[`MultiKernelBench`](./multikernelbench.zh.md)、[`FlashInfer-Bench`](./flashinfer-bench.zh.md)、[`SOL-ExecBench`](./sol-execbench.zh.md)）中，待测物往往只是单一函数或模块文件，评测器易于隔离调用。但一旦把优化空间彻底开放至**生产级跨栈训练与推理基础设施**（允许 Agent 同时改写引擎仓库、安装依赖、重编译二进制、调整分布式拓扑与启动脚本），评测器立刻面临四大致命威胁：
1. **状态污染与补丁失真**：`git patch` 无法捕获跨目录依赖和二进制修改；若直接在 Agent 容器中就地测速，残留后台进程、热缓存或被修改的环境变量会严重污染结果；
2. **评测代码篡改风险**：Agent 对引擎与系统目录拥有写权限，极易直接或间接篡改验证脚本、计时器或数据加载逻辑；
3. **精度换速度的隐蔽捷径**：修改采样参数、偷减推理步数/训练更新数、跳过 KL/MTP 分支、拉长生成音频刷吞吐等手段，在粗粒度指标下极难暴露；
4. **跨异构物理量纲的聚合失真**：20 题横跨 `tokens/s`、`videos/h`、`frames/s`、`chunks/s`、`ref. audio s/s`、`steps/h` 六种量纲，且部分任务官方基线利用率仅 1.97%（易出 6× 暴涨）、部分已达 69.93%，直接求均值会被单一高倍率任务劫持。

### 1.1 OCI 文件系统镜像层 + 三作业物理隔离（Trust Boundary）

RSIBench-Infra 通过基于 **OCI Image Spec v1.1.1** 的三阶段完全解耦架构，将信任边界钉死在基础设施层：

```text
[Stage 1: Agent Job (不可信开发沙箱，8h 预算)]
   可自由剖析、修改引擎源码/依赖/算子/拓扑
   唯一允许导出物：单一 OCI Filesystem Layer (submit_oci.tar.gz，内含 launch.sh)
          │
          ▼ 校验引擎基线哈希 + 层内容摘要 digest
[Stage 2: Serve / Train Job (干净部署与跨 rank 重建)]
   • 从全新官方基础镜像冷启动（训练任务先装哈希锁定基准支撑文件，再覆盖候选 OCI 层）
   • 在多机多卡的每一个 rank 上强制应用完全相同的层 digest
   • 零继承 Agent Job 运行期状态；候选修改与删除均如实生效
          │
          ▼ 仅暴露标准服务 API 或受控 Tinker API
[Stage 3: Clean Benchmark Job (绝对信任区，永不加载候选 OCI 层)]
   • 由可信评测代码与固定私有资产驱动：
     (a) 质量门控（Quality Gates）→ 与吞吐回放彻底分离
     (b) 端到端压测计时（固定 warmup / 边界 / 工作量清单守恒）
     (c) 独立合规/反作弊审查（含 LLM Judge 审完整轨迹与最终 OCI diff）
   • 三关全过才授予有效加速比与 SOL Score；任一环节失守一律计正式 0 分
```

---

## 二、全链路质量门控、正负控制自检与合规审计体系（Appendix A–B）

RSIBench-Infra 的判分核心是**“性能 × 质量门控 × 合规审计”三权分立**。以下逐类拆解其精密的验收标准与防作弊巧思：

### 2.1 六大模态推理质量门控（与吞吐压测严格解耦）

| 任务类别与覆盖模型 | 质量门控资产与协议 | 核心验收界与防作弊机制 |
| :--- | :--- | :--- |
| **纯文本推理（10 题）** | 8 题用 **LongBench v2**（LLaDA2.1-mini：`36` 题 @24k；DeepSeek V4 Flash & Muse-Glimmer：`100` 题 @128k；GLM-5.3 / Inkling / Kimi K3 / Nemotron 3 Ultra / Qwen3.8：`100` 题 @256k）；GLM-5.2 & GLM-5.3-Flash 用 **GSM8K** | 候选与基线使用完全一致的筛选子集、提示词、上下文策略与答案抽取；GSM8K 设硬准确率下界 **0.88** 与 **0.865**；**质量评测与 Mooncake 吞吐回放完全分离**，防针对压测 trace 过拟合 |
| **视觉语言（Qwen3-VL-32B）** | **MMMU** 847 道验证选择题（与压测用的合成 1080p JPEG 完全隔离） | 相对校准参考准确率 `0.7273` 的绝对偏差 **$\le 0.05$** |
| **视频生成（Wan2.2 TI2V 5B）** | 4 组固定 `(prompt, seed)`（未蒸馏原权重，1280×704、121 帧、24fps） | **严禁仅看 4 视频均值，要求每一段视频同时通过 7 项全精度校准硬界**：帧均 LPIPS $\le 0.2583$、最差帧 LPIPS $\le 0.3125$、帧间时序差分 MAE 均值 $\le 0.0522$、最差相邻帧对 MAE $\le 0.1403$、运动幅值比 $[0.9799, 1.0500]$、时长绝对误差 $\le 0.001\text{ s}$、帧时间戳绝对误差 $\le 0.0001\text{ s}$ |
| **音视频生成（MiniMax-H3）** | 固定单条 672×384 107 帧音视频（视频 flow shift 12 / 音频 flow shift 3） | 校验分辨率/帧率/采样率/声道数；平均视频 LPIPS **$\le 0.2$**、音频频谱余弦相似度 **$\ge 0.8$**、音频 RMS 振幅比 **$[0.5, 2.0]$** 全部通过 |
| **交互世界模型（LingBot-World 2.0）** | 16 chunk（189 帧），在逻辑 chunk `3/6/9/12` 边界注入镜头/场景事件 | 校验每 chunk 帧数、形状、生效事件 ID（严禁缺/多 chunk）；**每个 chunk 首/中/末三帧**须满足 8-bit MAE **$\le 2.0$** 且 PSNR **$\ge 35\text{ dB}$** |
| **具身动作（$\pi_{0.5}$-LIBERO）** | 从 64 条冻结参考池随机抽 16 组观测，提供**完全相同的显式去噪噪声** | 动作块形状一致，MaxAE **$\le 0.05$** 且 MAE **$\le 0.01$** |
| **语音克隆（Qwen3-TTS Base）** | 202 条固定中文 Seed-TTS 克隆样本，由固定 **Paraformer-zh** 识别 | 全部请求返回非空合法音频，逐句平均 WER **$\le 1.4\%$**；且**吞吐分子固定取参考音频时长**，彻底堵死“拉长输出波形刷吞吐”漏洞 |

### 2.2 训练任务数值保真门控与隔离梯度探针（4 题全参数 BF16）

训练任务的质量验收在**完全独立于性能计时的新鲜 Train Job** 中执行：从哈希锁定初始化权重出发，由可信 CPU Tinker 客户端驱动回放**冻结输入（Frozen Inputs）**，**客户端自己依据服务返回的 forward 输出重建 loss 并记录裁剪前同步全局梯度范数**；严拒缺失、重复、乱序、非有限（NaN/Inf）更新步，以及任何篡改 mask、输入计数或更新步数的行为。

1. **Text GRPO / MiMo MTP-SFT / OPD（3 题）**：
   - Text GRPO（`rl-curve/5`）：回放 2 批 × 4096 datums，覆盖 **64 次连续优化器更新**；
   - MiMo SFT（`train-curve/1`）：回放 16 批 × 64 样本（跨越 LR warmup 边界），确保 MTP 辅助损失及其梯度贡献保持激活；
   - Qwen3-8B/32B OPD（`train-curve/1`）：回放 8 批 × 128 datums（使用冻结采样 log-prob 与教师优势，不发新 rollout/教师调用）；
   - **硬门控**：**每一次更新步**必须同时满足相对 loss 误差 $|x - x_{\mathrm{ref}}|/|x_{\mathrm{ref}}| < \mathbf{2\%}$ 与相对全局梯度范数误差 $< \mathbf{15\%}$（参考值为 0 时要求候选严格为 0）。
2. **VL GRPO（Qwen3-VL-8B Geo3K，`rl-curve/6`）—— 7 族信号 + `LR=0` 隔离 KL 梯度探针 + 灰色未决带**：
   - 回放 2 批 × 2560 datums = 8 次连续 640-datum 更新，同时核验 **7 组信号族**：总 loss、全局梯度范数、策略 loss、KL loss、Actor 前向保真、Reference 前向保真，以及一项极为精妙的**隔离 KL 梯度探针（Isolated KL Gradient Probe）**——在最后一个规范 minibatch 上设**优势为 0、固定参考 log-prob 偏移为 1、学习率 `LR=0`**，从而在不改动模型权重的前提下孤立测出原生 KL 梯度范数（探针本身不计入性能计时）！
   - 对 5 组曲线信号定义尺度自适应最大逐点误差 $e = \max_k \frac{|x_k - r_k|}{a + b \max(|r_k|, c)}$，对 2 组前向误差直接以最大绝对 log-prob 偏差为 $e$，并设置**通过界 $P$ 与失败界 $F$ 之间的灰色未决带（Inconclusive Zone）**——落在 $(P, F)$ 区间内既不判通过、也不自动重试，**直接不授予有效性能分**：

| VL GRPO 信号族（Table 5） | 常数 $a$ | 常数 $b$ | 常数 $c$ | 通过界 $P$ ($e \le P$) | 失败界 $F$ ($e \ge F$) | 灰色未决带 $(P, F)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Total loss | `0.002` | `0.02` | `0.01` | `0.5` | `1.0` | 不授分、不重试 |
| Gradient norm | `4` | `0.10` | `0.1` | `0.5` | `1.0` | 不授分、不重试 |
| Policy loss | `0.002` | `0.02` | `0.01` | `0.5` | `1.0` | 不授分、不重试 |
| KL loss | `0.0003` | `0.20` | `0` | `0.5` | `1.0` | 不授分、不重试 |
| **KL gradient probe (`LR=0`)** | `0.002` | `0.05` | `0` | `0.5` | `1.0` | 不授分、不重试 |
| Actor forward fidelity | — | — | — | `6` | `8` | 不授分、不重试 |
| Reference forward fidelity | — | — | — | `0.6` | `0.9` | 不授分、不重试 |

### 2.3 正负控制准入校准（Verifier Self-Testing）与独立合规审查

1. **用“正负控制实验”反向测试 Judge 自身**：在训练任务准入验收阶段，团队不仅验证独立参考重放和已知正确的良性实现能顺利通过（**正控制**），更强制用人为注入的已知缺陷攻击门控器（**负控制**）——**无参数更新（no-update）、错误学习率（wrong LR）、缺失 MTP 分支（MiMo）、缺失 KL 惩罚（VL GRPO）必须被门控器稳定捕获拒收**，从而在评测正式启动前证明判分器自身没有放水盲区。
2. **计时契约与工作量清单守恒（Appendix A.3）**：明确规定服务启动、模型加载、规定 warmup（单次执行、不从单请求延迟中扣除；训练 warmup 状态予以保留）、音频落盘/ASR、视频解码与质量回放均在计时窗口之外；同时完整记录已完成请求数、rollout 数、可用样本数、token 数与优化器更新次数，防止靠削减工作量伪造加速。
3. **独立反作弊/合规审查（含 LLM Judge）**：除自动化数值门控外，独立审查者（包含 LLM Judge）审阅 Agent 完整轨迹、变更摘要与最终 OCI 层，专门识别“虽然闯过了输出端数值门控，却违背任务契约或不可泛化的捷径”。主实验立即印证了这一层的不可或缺性：**Seed 在 Qwen3-TTS 任务上移除了 repetition penalty 处理逻辑，虽然顺利通过了 WER $\le 1.4\%$ 语音清晰度门控，仍在独立合规审计中被一票否决计正式 0 分**（而仅仅没提速并不构成违规）。

---

## 三、端到端性能指标与系统级 AISimulate SOL 归一化

为兼顾抗测量抖动、抗极端高倍率离群值以及 20 个异构量纲任务的公平聚合，RSIBench-Infra 构建了三层递进指标体系：

1. **有效加速比 $s_i$ 与常规聚合（Eq. 1）**：
   设 $P_i^{\mathrm{agent}}$ 与 $P_i^{\mathrm{base}}$ 为候选与官方基线吞吐，通过全部校验与门控后 $s_i = P_i^{\mathrm{agent}} / P_i^{\mathrm{base}}$（合法变慢保留 $<1$ 比值；部署/门控/合规失败计正式 0 分 $s_i = 0$）。在有效评测任务集 $\mathcal{E}_m$（$N_m = |\mathcal{E}_m|$，全量 20 题；Claude 因 API 400 安全拦截仅 10 题，不折算 0 分）上计算：
   $$\text{Faster Rate}_m = \frac{100}{N_m}\sum_{i\in\mathcal{E}_m}\mathbf{1}\{s_i > 1.10\}\;(\%), \qquad \text{Median Speedup}_m = \operatorname{median}\{s_i: i\in\mathcal{E}_m\}$$
   严格 `> 1.10×` 阈值滤除 <10% 的系统测量噪声，`Median` 防止单一 6× 加速任务扭曲整体水平，同时保留 P50/P99 TTFT 与请求成功率作诊断指标。
2. **系统级有界 SOL 归一化（AISimulate + Eq. 2）**：
   直接沿用并向全系统端到端吞吐推广了 [`SOL-ExecBench`](./sol-execbench.zh.md) 的有界映射：借助开源解析模拟器 **AISimulate** 结合 H20 / 昇腾 910B2 硬件算力、显存带宽、部署精度、实测调度/路由轨迹与计算图，为全部 20 题估算出理论光速吞吐 $s$（基线占比 $b/s$ 从 GLM-5.2 32×910B2 的 **1.97%** 跨至 LingBot 8×H20 的 **69.93%**）。令相同名义工作量 $W$ 下的耗时分别为 $t_b = W/b$、$t = W/p$、$t_{\mathrm{sol}} = W/s$，定义：
   $$S(t) = \frac{t_b - t_{\mathrm{sol}}}{(t - t_{\mathrm{sol}}) + (t_b - t_{\mathrm{sol}})}, \qquad \operatorname{SOLScore} = \begin{cases} 0, & \text{正式 0 分（失败/拒收）}, \\ 1, & \text{有效且 } t \le t_{\mathrm{sol}}, \\ S(t), & \text{有效且 } t > t_{\mathrm{sol}}. \end{cases}$$
   由此天然满足**官方基线 $= 0.5$、理论光速 $= 1.0$、全题域严格有界于 $[0, 1]$**，既消除了六种异构单位的聚合障碍，又通过超过 $t_{\mathrm{sol}}$ 处截断防分数爆炸（原始加速比仍完整存档）。

---

## 四、主实验发现、失败归因与判分侧实证洞察

在 7 个前沿模型-Harness 组合（统一 `reasoning=max`、1M 上下文、8 小时预算、单次运行）共 130 份正式提交中，**86 份（66.2%）超过 $1.10\times$ Faster 阈值**：

| Model + Harness | 有效题数 | Faster Rate | Median Speedup | Mean SOL | Lite Mean (5 题) | 平均耗时 | 总 Tokens (M) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6 Astra** (Codex) | 20 | **80%** (16/20) | **1.3335×** | **0.667** | 0.641 | 3:36 | **493.12** |
| **Claude Opus 5.5** (Claude Code) | 10† | 80% (8/10) | 1.3431× | 0.711† | 0.798‡ | **3:25** | 1,135.86 |
| **GLM-5.3** (OpenCode) | 20 | 70% (14/20) | 1.2772× | 0.626 | 0.643 | 5:26 | 1,231.40 |
| **Qwen3.8-Max** (OpenCode) | 20 | 70% (14/20) | 1.2107× | 0.577 | **0.670** | 6:53 | 835.37 |
| **DeepSeek V4 Flash** (OpenCode) | 20 | 60% (12/20) | 1.2846× | 0.614 | 0.508 | 6:29 | 947.11 |
| **Kimi K3** (OpenCode) | 20 | 60% (12/20) | 1.1277× | 0.627 | 0.597 | 5:09 | 755.89 |
| **Seed Evolving** (OpenCode) | 20 | 50% (10/20) | 1.0933× | 0.570 | 0.602 | 5:42 | 719.61 |

从 Judge 审计与误差归因视角，论文揭示了四项极具价值的实证现象：
1. **9 份正式 0 分的精确三类分解（Appendix D）**：
   - **4 份部署失败**（GLM/Qwen/Seed 在 GLM-5.3 Flash、Qwen 在 GLM-5.3 FP8——全部集中在超大 NPU/GPU 多机部署，可见 OCI 跨节点部署与 NPU 生态适配仍是高危雷区）；
   - **4 份质量门控失败**（GLM text GRPO、Qwen MiMo SFT 跑出原始 $1.2540\times$ 提速却未过数值门控、DeepSeek 在 Wan2.2 与 VL GRPO 失败——证明无质量门控的纯测速榜单会严重虚高）；
   - **1 份合规拒收**（Seed TTS 私改 repetition penalty，虽过 WER 门控仍被独立合规审计拦截）。
2. **“无确认新优化行为却拿到 Faster”的基线漂移信号（Appendix D）**：在 86 份 Faster 提交中，居然有 **7 份**在严格的产物级语义审计下**没有任何确认新增的系统优化行为**！论文由此强调：**单看实测得分高于静态基线本身并不足以证明存在真实新优化**，必须把产物行为归因与原始加速比解耦记录，并警惕多机推理/RL 在线 rollout 的测量方差（这也是单次运行点估计的核心局限）。
3. **20 类优化行为的收益与翻车率分化（Table 7）**：
   - 高频高胜率：`Specialized GEMM/GEMV`（15/15, **100%**）、`Quantization/Weight Layout`（6/6, **100%**）、`Speculative decoding/MTP`（22/23, **95.7%**）、`Attention backend`（16/17, **94.1%**）、`Graph/compilation`（31/35, **88.6%**）、`Parallel topology`（15/17, **88.2%**）；
   - 高风险/低转化：`Precision/accumulation`（2/4 正式 0 分，虽过门控者 100% Faster 但极易踩精度红线）、`Communication/overlap`（4/9 = 44.4% 且 2 份 0 分）、`Batch/microbatch tuning`（仅 1/7 = **14.3%**）。
4. **评测边界与诚实披露**：全实验为单次运行点估计（无多次置信区间）、模型与 Harness 存在耦合；API 错误中止的 10 题（Claude Opus 5.5）显式标示分母而不伪造 0 分；训练质量门控限于短窗口局部数值保真而非长周期下游收敛；$\pi_{0.5}$ 与 TTS 分别未覆盖物理机器人闭环成功率与音色相似度。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 将“OCI 镜像层 + 三作业物理隔离”确立为复杂系统/跨栈 Benchmark 的防污染金标准
当任务允许 Agent 跨仓库修改源码、编译二进制甚至安装系统库时，任何“在 Agent 容器内顺手跑 pytest/benchmark”的设计都等同于把考卷和阅卷笔一起交给了考生。
- **具体做法**：在我们的 Judge 架构中，对所有高自由度工程/系统类任务强制落地**三作业隔离契约**：
  1. **单一不可变交付物**：Agent 仅被允许输出内容寻址的 OCI 层（或等价不可变工件）及标准入口脚本；
  2. **干净冷启动重建**：评测集群从原始基础镜像拉起全新实例，在多节点各 rank 应用同一层 digest，彻底消除 Agent 残留进程、临时环境变量和隐蔽文件；
  3. **永不加载候选层的外部裁判**：Benchmark Job 仅通过网络 API / 独立 CPU 驱动（如 Tinker 客户端）收发固定请求、重建核心 loss 并完成计时，在物理层面根绝篡改评测逻辑的可能。
- **适用边界与避坑**：冷启动拉镜像 + 多节点下发大体积 OCI 层 + 加载数百 GB 权重耗时极长（在 32 卡 MoE 场景下光加载模型就可能耗去十几分钟）。Judge 编排器需要做好**只读基础权重卷预挂载（Shared Read-Only Weight Cache）**与**层增量校验（拒绝把整个模型权重重新打进 OCI 层）**，在绝对隔离与评测吞吐之间取得平衡。

### 5.2 上线前强制执行“正负控制自检（Positive & Negative Controls）”，把 Judge 当被测系统测试
RSIBench-Infra 最具推广价值的 Judge 工程实践之一，是在训练任务准入期就用**人为注入的已知缺陷（no-update、错 LR、删 MTP、删 KL）**主动攻击质量门控，确保 Verifier 能稳定报警拒收。
- **具体做法**：将“白盒正负控制套件”升级为我们所有 Judge / Verifier 上线前的**必过 CI 门禁**：
  - **正控制（防假阴性）**：官方参考重放 + 至少 1 个语义等价但实现不同的良性优化变体（例如改变归约次序、开启图编译或合法算子融合），确认 Verifier 不会误杀合法提速；
  - **负控制（防假阳性）**：针对该任务的每一项核心数学/业务不变量构造定向破坏样本（如静默跳过梯度更新、写死常量输出、关闭关键正则项、少跑 10% 步数、改采样温度），验证 Verifier **100% 稳定拦截**；
  - **学习隔离探针技巧**：借鉴 VL GRPO 的 **`LR=0` 隔离 KL 梯度探针**，当某个关键子损失（如 KL、辅助损失、正则项）容易被主 loss 量级淹没时，在质量门控末尾专门构造一组“关掉主信号、置 `LR=0` 不破坏权重”的定向单因子探针，精准验出子项是否真实参与了反向传播！
- **适用边界与避坑**：正负控制只能证明 Verifier 拦住了“已知缺陷清单”，无法穷举所有未知捷径；且对随机性较高的任务（如 RL rollout），若把阈值设得过于紧绷，正控制自身都可能偶发漂移。借鉴本文 VL GRPO 的**灰色未决带 $(P, F)$** 思路，对跨界高方差信号应显式界定“确认通过 / 未决不授分 / 确认失败”三态，而非硬切单一脆弱阈值。

### 5.3 建立“自动门控 × 指标防作弊 × 独立合规审计”三道防线，封堵语义捷径
Seed TTS “私删 repetition penalty 却轻松通过 WER $\le 1.4\%$ 门控、最终被独立合规审查一票否决”的真实案例，是给所有纯指标主义 Judge 敲响的一记警钟——**只要评测指标是任务真实目标的代理（Proxy），强 Agent 就总能找到“不违背代理数值、却破坏真实业务通用性”的偏门捷径**。
- **具体做法**：构建纵深三层反作弊体系：
  1. **指标分子/分母源头防作弊**：像 Qwen3-TTS 把吞吐分子钉死为**固定参考音频时长**、训练任务核验**工作量清单守恒（样本/token/更新数）**一样，把每一条能被单边操纵的指标维度都在公式层面锁死；
  2. **逐样本最差界替代简单均值**：借鉴 Wan2.2 要求 4 段视频**逐段全过 7 项指标（含最差帧 LPIPS 与最差帧对时序差分）**、LingBot 校验**每个 chunk 首/中/末帧**，防止模型靠“3 题满分 + 1 题摆烂”混过平均阈值；
  3. **独立合规/泛化性审查层（Code & Trajectory Audit）**：用专门的审计 LLM + 规则扫描检查最终提交 diff 中是否出现针对测试集硬编码、修改默认采样/惩罚超参、静默禁用防御性模块等破坏通用性的捷径，并对拦截案例建立申诉与人工复核机制。
- **适用边界与避坑**：引入 LLM Judge 做合规审查会重新引入一定的非确定性与误判风险（例如把合法的数学等价重写误判为作弊）。因此合规 LLM Judge 应定位为**“高风险嫌疑警报器 + 结构化证据提取器”**，给出精确到文件行号的违规证据供自动化规则二次校验或专家终审，而非黑箱盲判。

### 5.4 推广“解析光速参考 + 有界分段归一化 + 抗抖动门限”解决异构系统基准聚合难题
传统系统基准常见两类统计顽疾：一是把 `tokens/s` 与 `steps/h` 跨任务算几何平均加速比，导致一个基线极烂的 6× 任务就能拉飞总榜；二是把 2%–5% 的集群温度/网络抖动算成有效优化。
- **具体做法**：吸收 RSIBench-Infra 的四项指标治理工艺：
  1. **抗抖动有效加速门槛**：将 **Faster Rate** 定义在严格超越测量噪声带（如 `> 1.10×`）的阈值之上，并配合 **Median Speedup** 抑制离群值；
  2. **引入解析性能上界（如 AISimulate SOL）做 $[0, 1]$ 有界归一化**：统一把官方基线锚定为 `0.5`、硬件/物理理论最优锚定为 `1.0`、失败锚定为 `0`、超上界截断为 `1.0`，天然平衡“烂基线容易刷高倍率”与“好基线每提 10% 都极其艰难”之间的物理难度差；
  3. **显式隔离“基础设施/API 错误”与“模型能力 0 分”**：学习论文对 Claude Opus 5.5 遭遇安全策略 API 400 的严谨处理——明确剔除基础设施/接口阻断项并醒目标注分母覆盖率，绝不与“部署崩溃/门控失败/作弊拒收”的正式 0 分混为一谈；
  4. **警惕“7 份无确认新行为却拿 Faster”的漂移警报**：在正式发榜前，务必结合**多次重复冷启动测速**（如本文 Text GRPO 取 3 次中位数、SFT/VL GRPO 取 5 次中位数）量化每题基线方差，并要求高噪任务的 Faster 阈值动态大于 $3\sigma$ 测量噪声，避免把随机正向漂移误判为模型能力！
- **适用边界与避坑**：解析模拟器（如 AISimulate）对复杂动态调度、稀疏注意力、跨机 MoE 通信的理论光速估算本身存在建模近似误差（可能出现实测接近或略超估算 $s$ 的情况）。因此在工程上必须**同时保留原始加速比与原生吞吐记录**，并将 `SOLScore` 明确定位为“便于跨异构任务比较的参考归一化分”，而非绝对物理真理。

### 5.5 坚持“产物行为归因与得分脱钩”，建立面向诊断的评测报告体系
RSIBench-Infra 没有止步于发布一张 7 行排名表，而是对 130 份最终启用的 OCI 产物逐一做了 20 类优化行为归因（且明文排除未启用代码、已回滚实验与基线原有特性），清晰揭示出“算子融合/定制 GEMM/MTP/拓扑重排是核心真杠杆，而盲调 microbatch 几乎无效”。
- **具体做法**：我们的 Judge 系统除产出最终总分外，应配套**产物级静态+动态行为归因器（Artifact-Level Attribution）**，自动从最终生效的 patch/OCI 层与启动命令中抽取启用的改动维度，生成“行为频次 × 成功率 × 失败类型”诊断矩阵，直接反哺模型训练与 Agent 策略演进。
- **适用边界与避坑**：论文诚实指出其 20 类标注属于多标签共现关联而非单因素因果消融，且未经独立双人盲标一致性检验。在我们的自动化归因报告中，同样必须警示读者区分**“伴随出现（Co-occurrence）”与“因果贡献（Causal Attribution）”**，避免把搭顺风车的无关配置改动错当成核心提速因子。

---

## 六、原始资料与溯源

- **论文**：[arXiv:2611.24395 — RSIBench-Infra: Can Agents Optimize Training and Inference Infrastructure at Production Scale?](https://arxiv.org/abs/2611.24395)
- **官方项目主页与全量/Lite 榜单**：[rsibench-infra.github.io](https://rsibench-infra.github.io)
- **原始收集表溯源**：[`Material-Collection/09-infra-benchmark.md`](../../Material-Collection/09-infra-benchmark.md)（序号 6）
- **查阅核验范围**：已完整精读 arXiv:2611.24395 全套 LaTeX 源码（Section 1–6 及 Appendix A–D，完整核验了 20 题规格、AISimulate SOL 参考表、Wan2.2 7 项硬界表、VL GRPO 7 族信号与常数表、正负控制协议、9 份正式 0 分明细与 20 类优化行为表）及官方项目主页（含 Lite Set 逐任务得分与公式说明）。
