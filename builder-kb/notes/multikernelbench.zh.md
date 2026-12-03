---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (南京大学; 浙江大学)
tags:
- 难度与抗饱和
- 沙箱与 Runtime
category: 09-infra-benchmark
one_liner: 按 14 类细粒度算子与插件化后端架构构造异构硬件 Kernel 基准，暴露类间难度方差。
links:
  paper: https://arxiv.org/abs/2507.17773
  code: https://github.com/wzzll123/MultiKernelBench
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

[English](./multikernelbench.md) | **中文**

> **核心提要**：`MultiKernelBench`（arXiv:2507.17773，南京大学 & 浙江大学）直击前代内核生成基准（如 [KernelBench](./kernelbench.zh.md) 与 [TritonBench](./tritonbench.zh.md)）深度绑定 NVIDIA GPU 生态、难度分类过粗及算子谱系失衡三大短板。该工作系统梳理 PyTorch 原生 ATen 算子库，将 250 个基础任务重构并扩充为 **285 题、14 个细粒度功能类别**，在论文中率先统一评测 **NVIDIA GPU（CUDA）**、**华为昇腾 NPU（AscendC）** 与 **Google TPU（Pallas）** 三大异构硬件（共 855 个平台×任务评测点），并通过极简**插件化后端抽象层（`@register_backend`）**使开源仓库迅速平滑扩展至 10 种后端（新增 Triton、Intel SYCL、摩尔线程 MUSA、TileLang-Ascend、AscendC direct-launch `<<<>>>`、Triton-Ascend 与 Catlass）以及 15 道 Attention（MQA/GQA）任务与 AST 反作弊检测。跨 7 个主流 LLM（32B–685B）的系统实证揭示：同一粗粒度层级下不同功能算子难度相差逾 **6 倍**（CUDA 上 Activation 88.9% vs Convolution 13.7%），低资源异构硬件（AscendC / Pallas）在通用 `add` 示例下几乎崩盘，而引入**类感知（Category-Aware）One-shot** 后通过率相对飙升 **+100% 至 +380%**，同时暴露出高抽象编译器驱动 DSL（Pallas）比底层显式调度语言（AscendC）更易被大模型驾驭。

## 1. 研究动机与前代基准批判：从 NVIDIA 生态锁定到多平台异构现实

现代深度学习基础设施早已迈入多硬件异构时代，但不同 AI 加速器的底层微架构与编程范式迥异：
- **NVIDIA GPU（CUDA）**：数千个 ALU 并行执行配合专用 Tensor Core，开发者需显式控制 Grid/Block 线程层次与全局/共享/本地三级内存；
- **华为昇腾 NPU（AscendC）**：达芬奇异构架构集成**标量（Scalar，逻辑控制）、向量（Vector，逐元素运算）与矩阵立方体（Cube，矩阵乘）**三类独立计算单元，代码需通过显式 API 管理 SIMD Tiling、内存搬运队列与多单元同步；
- **Google TPU（Pallas）**：脉动阵列（Systolic Array）物理矩阵互联直连乘加单元，减少中间访存但对分支与标量操作不友好；Pallas 依托 JAX 生态提供 Python 级高层内核语法（`pallas_call`），将大量底层调度下放给编译器。

面对这一现实，作者对前代内核基准提出三项尖锐的诊断性批判：
1. **单厂商硬编码锁定**：[KernelBench](./kernelbench.zh.md) 与 [TritonBench](./tritonbench.zh.md) 将编译、设备管理、执行与计时硬编码到 NVIDIA CUDA 生态，无法衡量模型在昇腾 NPU 或 Google TPU 等异构平台上的真实泛化力，二次移植成本极高。
2. **粗粒度分桶掩盖巨大能力方差**：KernelBench 仅按 3 个粗粒度难度层级划分任务，导致高区分度能力盲区——实验表明 DeepSeek-V3 在同属 Level 1 的卷积（Convolution）上 CUDA 正确率为 **0%**，而在激活函数（Activation）上却超过 **80%**，笼统汇报 Level 1 总分完全掩盖了算子级短板。
3. **算子谱系残缺与分布失衡**：既有基准完全缺失优化器（Optimizer）、广播（Broadcast）、缩放（Resize）等关键生产算子，索引（Index）类也仅有 2 题。

## 2. 四步系统化造题与 14 类 285 题算子谱系构建

为了构建功能语义清晰、覆盖全面且无偏置的算子任务体系，作者执行了一套高度规范化的**四步算子分类与补齐流程**（Section 3.3）：
1. **存量任务语义重分类**：将 KernelBench 既有 250 题剥离粗粒度难度标签，按计算模式（如规约、矩阵乘）及在深度学习流水线中的功能语义（如激活、归一化）重新归类；
2. **官方原生算子库缺口审计**：逐一排查 **PyTorch 原生 ATen CUDA Kernel 代码库**（`aten/src/ATen/native/cuda`），将无法落入既有类别的算子收集为新类候选；
3. **专家共识精炼边界**：由 **3 名各具 3 年内核开发经验的工程师**反复讨论并收敛功能类别定义，确保互斥性与完备性；
4. **稀疏低价值类别剪枝**：经 3 名专家共识剔除过简或对性能评测贡献极小的类别（例如纯比较类 Comparison 算子）。所有新增任务的参考实现均取自原生算子库并经过人工复核及编译执行验证。

最终论文版收敛为 **14 大功能类别、共 285 道独立算子任务**（相比 KernelBench 新增 **Broadcast 10 题、Resize 10 题、Optimizer 5 题**，并将 **Index 从 2 题扩充至 12 题**）：

| 功能类别 | 代表性算子 | 题数 | 来源状态 | 功能类别 | 代表性算子 | 题数 | 来源状态 |
|---|---|---:|---|---|---|---:|---|
| **Fusion** | `fused_matmul_bias` | 100 | 存量细分 | **Broadcast** | `bias_add` | 10 | **新增类别** |
| **Full Architecture** | `resnet18` | 50 | 存量细分 | **Resize** | `bilinear_resize` | 10 | **新增类别** |
| **Convolution** | `conv2d` | 34 | 存量细分 | **Normalization** | `batchnorm`, `layernorm` | 8 | 存量细分 |
| **Matrix Multiply** | `sgemm`, `bmm` | 17 | 存量细分 | **Loss** | `cross_entropy`, `mse` | 7 | 存量细分 |
| **Activation** | `relu`, `gelu` | 15 | 存量细分 | **Math** | `multiply` | 6 | 存量细分 |
| **Index** | `gather`, `scatter_update` | 12 | **2 → 12 扩充** | **Pooling** | `maxpool2d`, `avgpool2d` | 6 | 存量细分 |
| **Optimizer** | `adam_update`, `sgd_momentum` | 5 | **新增类别** | **Reduce** | `reduce_sum`, `reduce_max` | 5 | 存量细分 |

> **开源仓库持续演进（GitHub 源码核实）**：在论文 285 题、3 平台基础上，官方仓库于 2025–2026 年间持续活跃扩展——① 2025-10 新增第 15 类 **Attention 任务（15 题，含 MQA、GQA）**；② 后端目录已扩充至 **10 个后端实现文件**（CUDA、Triton、MUSA 摩尔线程 GPU、AscendC、AscendC direct-launch `<<<>>>`、TileLang-Ascend、Triton-Ascend、Catlass、Pallas TPU、Intel SYCL）；③ 2026-05 合并了基于 Python AST 的反作弊检测模块 `utils/cheating_detection.py` 及单题评测器 `eval_single_runner.py`。

## 3. 插件化后端抽象层与多语言编译执行契约

### 3.1 统一注册表与 6 接口后端抽象（`backends/backend_registry.py`）

MultiKernelBench 最具工程复用价值的设计，是将硬件设备、编译器、正确性核验与性能计时完全解耦出核心调度器，沉淀为统一的 `Backend` 基类与装饰器注册机制（`@register_backend(<name>)`）：

```text
  [dataset.py: 285+ 参考 PyTorch Module + 输入张量生成器]
                         │
                         ▼  prompt_generators/ (@register_prompt)
  [统一跨平台 Prompt 模板: 平台角色 + One-Shot 示例 (add / 同类示例) + 目标 PyTorch 模块]
                         │
                         ▼  generate_and_write.py (LLM 生成)
  [多语言输出契约适配]
   ├─ CUDA / Triton / MUSA / SYCL / Pallas: 自包含 Python 脚本 (cpp_extension / pallas_call)
   └─ AscendC: 多组件结构化输出 (host代码 + tiling配置 + device代码 + PyTorch封装)
                         │
                         ▼  evaluation.py / eval_single_runner.py (动态按名加载后端)
  ┌─────────────────────────────────────────────────────────────────────────┐
  │ Backend 插件接口 (@register_backend) — 新增 Triton 后端实测不足 20 行代码  │
  │  1. get_device() / get_hardware_name()   设备初始化与硬件元信息           │
  │  2. compile(generated_code, op)          动态 exec 编译或胶水工程构建     │
  │  3. correctness_execution(ref_src)       5 组随机输入对比 (atol=rtol=1e-2)│
  │  4. time_execution(eval_target)          硬件同步事件 / 剖析器测 100 轮    │
  │  5. detect_cheating(generated_code)      可选 AST 反作弊钩子 (仓库新增)   │
  │  6. cleanup()                            显存与临时构建产物回收           │
  └─────────────────────────────────────────────────────────────────────────┘
```

这一抽象在两个层面解决了跨平台工程难题：
- **多语言构建契约适配**：CUDA 与 Pallas 输出自包含 Python 代码（分别借 PyTorch `cpp_extension` 调 `nvcc` 及 JAX `pallas_call`），提取代码块后直接通过 Python `exec` 动态编译加载（CUDA 同时开启 device-side assertions 便于排错）；而传统 AscendC 缺乏 Python 原生即时绑定，框架专门约定多组件结构化输出（host、tiling、device、PyTorch wrapper），由胶水脚本 `utils/ascend_compile_pipeline.py` 自动组装 `ascend_op_projects` 工程目录并驱动编译（后续仓库还新增了支持 `<<<>>>` 直接启动语法的 `ascendc_direct_launch` 后端）。
- **零侵入极低扩展成本**：新增一种硬件或内核 DSL 无需改动核心评测引擎任何一行代码，作者实证接入 Triton 后端仅需 **不足 20 行代码**（社区贡献者亦借此独立提交了 Intel SYCL 后端）。

### 3.2 类感知单样本提示策略（Category-Aware One-Shot）

针对低资源硬件（AscendC / Pallas）预训练语料极度稀缺的问题，默认提示词采用通用 `add` 向量加法作为 One-shot 示例——这虽然能示范输出格式，却完全无法传递类别特有的硬件调度范式（例如华为昇腾 NPU 上普通逐元素算子走 Vector 单元，而矩阵乘必须调用 Cube 单元并采用完全不同的 Tiling 范式）。作者因此提出**类感知 One-Shot（`selected_shot`）**：从各平台官方文档与开源样例库中，为 **Activation、Loss、Matrix Multiply、Normalization、Reduce** 五类算子各精选一个简洁权威的同类代表实现替换 `add` 示例，零训练成本注入领域计算模式。

## 4. 全面实验结果、三平台错误解剖与类感知提示分析

### 4.1 实验硬件与模型矩阵

论文在三类真实异构加速卡上评测了 **7 个代表性 LLM（32B–685B，含推理与非推理模型）**：
- **硬件矩阵**：NVIDIA L20 GPU（Ada Lovelace，59.35 FP16 TFLOPS，48 GB HBM）、华为昇腾 910B2 NPU（达芬奇架构，400 FP16 TFLOPS，64 GB HBM）、Google TPU v2-8（180 FP16 TFLOPS，64 GB HBM）。
- **评测配置**：三层指标——`Compilation@k`、`Pass@k`（5 组随机输入，$atol = rtol = 10^{-2}$）与 `SpeedUp_1@k`（相对各平台 **PyTorch Eager** 基线达到 $\ge 1\times$ 加速，排除跨平台行为不一致的 TorchDynamo；代码配置 `num_warmup=3, num_perf_trials=100`）。支持贪婪解码（$k=1, T=0$）与随机采样（$k=5, T=0.2, p=0.95$；推理模型因推理成本高仅测 $k=1$）。

### 4.2 RQ1 跨平台主结果与三平台错误谱系（Table 4）

| 模型（默认 `add` One-shot） | CUDA Comp@1 / Pass@1 / $SU_1@1$ | AscendC Comp@1 / Pass@1 / $SU_1@1$ | Pallas Comp@1 / Pass@1 / $SU_1@1$ | Greedy 总通过 (/855) | Sampling $N=5$ 总通过 (/855) |
|---|---:|---:|---:|---:|---:|
| **Claude-Sonnet-4** | 92.3 / 47.0 / 20.4 | 5.3 / 2.1 / 0.4 | **99.6** / **8.4** / **7.7** | **164** | **200** (CUDA 55.8 / Asc 3.9 / Pal 10.5) |
| **DeepSeek-R1-0528** (推理) | 75.4 / **52.6** / **26.0** | 1.4 / 1.4 / 0.0 | 81.4 / 2.8 / 1.4 | 162 | – |
| **Qwen3-235B (think)** (推理) | 79.3 / 44.2 / 19.3 | 0.7 / 0.7 / 0.0 | 93.0 / 7.4 / 7.0 | 149 | – |
| **GPT-4o** | **97.5** / 23.2 / 5.3 | 2.5 / 1.8 / 0.4 | 97.2 / 6.3 / 2.8 | 89 | 126 (CUDA 32.3 / Asc 2.1 / Pal 9.8) |
| **DeepSeek-V3-0324** | 74.7 / 21.4 / 6.3 | **10.2** / **2.5** / **1.1** | 70.9 / 4.6 / 4.2 | 81 | 125 (CUDA 35.1 / Asc 2.8 / Pal 6.0) |
| **Qwen3-235B** (非推理) | 66.3 / 22.5 / 5.3 | 0.7 / 0.7 / 0.4 | 89.8 / 3.9 / 1.8 | 77 | 149 (CUDA 43.9 / Asc 2.1 / Pal 6.3) |
| **Qwen2.5-Coder-32B** | 66.0 / 15.8 / 3.5 | 2.8 / 1.8 / 0.7 | 94.7 / 4.6 / 3.2 | 63 | 113 (CUDA 31.9 / Asc 2.5 / Pal 5.3) |

核心实证发现：
1. **高抗饱和难度与强烈平台依赖**：最强模型 `Claude-Sonnet-4` 跨三平台 855 个评测点在贪婪解码下仅通过 **164 题（19.2%）**，即使 5 次采样也仅过 **200 题（23.4%）**；在低资源 AscendC 与 Pallas 上全员惨淡（AscendC 最高 Pass@1 仅 2.5%，Pallas 仅 8.4%），直接映射预训练代码语料的覆盖悬殊。
2. **推理模型呈现鲜明“高资源领跑、低资源塌方”现象**：`DeepSeek-R1-0528` 夺得 CUDA 最高 Pass@1（**52.6%**）与 $SU_1@1$（**26.0%**），却在 AscendC（1.4% / 0.0%）和 Pallas（2.8% / 1.4%，全员垫底）全面崩盘——作者归因于其较高幻觉倾向在低资源 API 知识匮乏场景下被剧烈放大；同参数量的 `Qwen3-235B (think)`（总过 149 题）则显著压制非思考模式（77 题），验证了推理增强与参数规模（对比 32B 垫底的 63 题）的双重正向作用。
3. **三大平台截然不同的错误解剖**：
   - **CUDA（语法已熟，语义卡死）**：编译成功率极高（GPT-4o 97.5%），但已编译失败案例中 **53.0%** 为输出数值失配、**16.1%** 为输出形状失配、**15.9%** 为 CUDA 运行时错误；
   - **AscendC（编译即雪崩）**：最高 Comp@1 仅 10.2%（DeepSeek-V3），高达 **74.8%** 的编译报错包含 `"no member named"`（例如凭空臆造不存在的 `AscendC::Softmax`），彻底暴露模型对 SIMD、内存队列与 Tiling API 的失明；
   - **Pallas（编译高分假象，错误全后移至运行期）**：因采用 Python 语法，Comp@1 高达 **99.6%（Sampling 达 100%）**，但运行期高频爆出 **`Unexpected Keyword Argument`（22.4%，API 参数幻觉）** 以及 **TPU lowering 不支持标量（`"only blocks of rank >= 1"`，占 5%）**。

### 4.3 RQ2 类别间 6 倍难度方差与三类加速归因（Tables 5–7）

- **同一旧层级下的悬殊难度差**：CUDA 上 Top-3 模型平均 Pass@1 在 **Activation（88.9%）**、**Reduce（86.7%）** 与 **Broadcast（83.3%）** 高歌猛进，但在 **Convolution 仅 13.7%**（Claude-Sonnet-4 编译 100% 但 Pass@1 为 **0.0%**！）、**Full Architecture 仅 21.3%**、**Pooling 仅 38.9%**。而在 AscendC 与 Pallas 上，除 Activation（平均 35.6% / 62.2%）与 Broadcast（6.7% / 36.7%）外，CUDA 上很强的 **Reduce 与 Matrix Multiply 全员归零（0.0%）**。
- **真实加速的三类来源**：① **超轻激活算子（~2 µs）**：可能源于计时噪声或削减框架调度开销；② **利用数据结构稀疏性**：例如对角矩阵乘（Diagonal MatMul）中模型自动跳过零元素计算；③ **隐式多算子融合**：例如在 `gemm + max + minus + mean + gelu` 链中，LLM 生成的 Pallas 内核自动融合后 4 步，显著降低显存带宽与 Kernel 启动开销。

### 4.4 RQ3 类感知 One-shot 提分与 DSL 层级红利（Tables 8–9）

在 5 个代表类别上将 `add` 示例替换为同类别官方示例后：
- **AscendC（Table 8）**：**GPT-4o** 编译率相对暴涨 **+380.0%**、Pass@1 相对升 **+160.0%**、$SU_1@1$ 相对升 **+200.0%**；**Claude-Sonnet-4** Pass@1 相对升 **+133.3%**、$SU_1@1$ 升 **+300.0%**；**Matrix Multiply** 从全员 0% 跃升至 **23.5%–35.3%**（虽仍 0% 加速）。但 **Normalization 与 Reduce 依然全员 0%**——失败诊断直指**形状泛化瓶颈**：Reduce 示例给的是 **2D 张量**，而测试任务包含 **3D 张量**，模型照抄 2D 索引逻辑全部写错。
- **Pallas（Table 9）**：**全部 5 个类别全面普涨**，Top-3 模型相对 Pass@1 均飙升 **+133.3% 至 +155.6%**（`Qwen3-235B think` 在 Reduce 类绝对暴涨 **+80.0%**、MatMul +41.2%、Loss +42.9%）。相比 AscendC，Pallas 语法更短且把底层硬件优化交给编译器，因此少量类别示例就能解锁跨类别的泛化红利。

### 4.5 局限与适用边界

1. **容差偏宽松且极轻算子存在伪加速风险**：$atol = rtol = 10^{-2}$ 为兼容 BF16/FP8 而设，但对 FP32 细微数值精度缺陷不够严格；且在 2 µs 级激活算子上作者亲自指出存在计时噪声导致的伪加速。
2. **静态单轮评测与 Eager 基线天花板**：论文版仅测 $k=1/5$ 单轮生成，未纳入多轮编译/运行错误反馈修复；且基线锁定在 PyTorch Eager，尚未对照各平台的厂商优化融合图（如 CANN/XLA、`torch.compile`）或硬件理论速度上限（SOL，参考同库 [SOL-ExecBench](./sol-execbench.zh.md)）。
3. **类感知示例依赖人工挑选且缺乏形状感知**：仅验证了 5 个具备清晰样例的类别，尚未自动化按算子+张量阶数检索示例。

## 5. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 “存量重分类 → 底层权威库缺口审计 → 专家精炼 → 低价值剪枝”四步造题法
- **锚定机制**：MultiKernelBench 没有凭空拍脑袋出题，也不是简单照搬 KernelBench，而是系统扫描 PyTorch 原生 ATen CUDA 算子库查漏补缺，补齐 Broadcast / Resize / Optimizer 并把 Index 从 2 题扩到 12 题，同时由 3 名资深工程师剪除纯比较等低价值类。
- **工程落地做法**：在 AutoBench 构建任何垂直工程/基础设施基准（数据库引擎、编译器 Pass、分布式通信原语、机器人控制原语）时，先锁定该领域的**工业级权威标准库或规范全集**（如同这里的 ATen），把现有公开任务映射到标准库谱系上做“覆盖度热力图”，精准定位空白高频算子与稀疏失衡类，再通过规则/专家裁撤无区分度的极简任务。
- **适用边界与避坑警示**：直接从权威库机械搬运任务容易产生大量同构变体或低价值边角算子，必须引入第 4 步（影响度剪枝）并记录每类任务的输入形状、数据规模与真实工作负载分布，避免出现“2 µs 超轻算子占大头、性能计时全被框架开销淹没”的失衡。

### 5.2 插件化执行沙箱（`@register_backend`）是跨环境 Benchmark 的工程底座
- **锚定机制**：通过极简 6 接口 `Backend` 基类 + 动态注册表，MultiKernelBench 把硬件初始化、编译、核验、计时、反作弊与清理彻底从调度逻辑中抽离，使得后续仅凭不足 20 行代码即可接入 Triton，并让社区顺利扩展出 10 种异构语言/硬件后端。
- **工程落地做法**：我们在设计 AutoBench 自动化沙箱与 Runtime 时，应将**任务描述与真值参考（Platform-Agnostic Spec）**与**目标执行后端（Backend Adapter）**严格解耦，并针对不同目标生态预先区分两类代码构建契约——**单文件自包含脚本型**（如 CUDA/Python/Pallas）与**多文件工程拼装型**（如 AscendC 的 host/tiling/device/wrapper 胶水构建管道）。
- **适用边界与避坑警示**：插件抽象虽然降低了接入成本，但不同后端的**隔离强度、计时原语和反作弊钩子极易出现参差不齐**（实证源码可见：10 个后端中目前仅 3 个昇腾后端开启了 `detect_cheating`，且 Pallas 缺少硬件同步事件计时）。Builder 在定义 `Backend` 基类契约时，应把关键安全与质量钩子（如超时强杀、内存隔离、反作弊检查、时钟同步策略）设为显式能力声明或强制契约，而非静默默认 `return False`。

### 5.3 将“输入张量阶数/形状（Rank & Shape）”提升为显式任务与难度轴
- **锚定机制**：RQ3 暴露出一个极具价值的造题与提示洞察——在 AscendC Reduce 类中，仅因为 One-shot 示例采用 **2D 张量**而测试集含 **3D 张量**，导致三大最强模型 Pass@1 全部惨吃 0%。这说明在张量与系统编程中，**数据维度、边界对齐与非规整形状**本身就是独立于算子名的核心难度维度。
- **工程落地做法**：构建算子、数值计算或表格/数据结构基准时，不应只按“算子名/算法名”分桶，而应建立 **功能语义 × 输入维度/规模/边界形态（如非 2 的幂、高维张量、长尾 Batch、稀疏结构）** 的二维任务生成矩阵；尤其对新硬件或低资源 DSL，需配套覆盖多维度与非对齐形状的测试用例集，防止模型只会死套 2D 规整模板。
- **适用边界与避坑警示**：过高维或极端尺寸的输入在异构硬件上可能触及片上缓存（SRAM/UB）上限而需要完全不同的多级 Tiling 算法，Builder 生成参考任务时必须先在全部目标硬件上实测参考实现不会 OOM 或触发硬件不支持的 Rank 限制（如 TPU Pallas 明确不支持 0-D 标量 `rank < 1`）。

### 5.4 中高层抽象 DSL 显著放大 Agent 与闭环演化的优化杠杆
- **锚定机制**：在完全相同的类感知 One-shot 干预下，底层显式硬件调度语言 AscendC 仍有两类保持 0%，而把底层调度交由编译器处理的 Pallas 在全部 5 类全面普涨（+133% 至 +156%，Reduce 绝对 +80%），且能自然写出多算子融合加速。
- **工程落地做法**：在搭建 Auto-Research / AI Infra 自动优化闭环（如代码/算子自演化）时，Builder 设计给 Agent 操作的**行动空间与目标接口**不应一味把最琐碎的底层内存队列与手工同步全部暴露给 LLM，而应优先提供**约束清晰、语义紧凑的中高层 DSL 或结构化 IR（如 Pallas / Triton / TileLang）**，让 LLM 专注算法切分、融合与稀疏利用，把机械的底层指令发射下放给确定性编译器。
- **适用边界与避坑警示**：高抽象 DSL 虽然大幅拉升了 `Pass@k` 下限，但在逼近硬件峰值算力（SOL）的极限优化阶段可能受限于编译器表达力；因此面向顶尖系统能力评测的基准仍需并行保留“底层原语（CUDA/AscendC）”与“高层 DSL（Triton/Pallas/TileLang）”两条轨道，以完整刻画模型的系统编程光谱。

### 5.5 从“单轮静态生成”演进为“多轮诊断反馈 + 生产级强基线”
- **锚定机制**：本文 RQ1 的错误解剖揭示了三平台极具针对性的反馈信号（CUDA 数值/形状误差、AscendC 编译期 API 报错、Pallas 运行期参数与 Rank 异常），而论文目前仅停留在单轮无反馈与 PyTorch Eager 基线。
- **工程落地做法**：下一代算子与系统基准构建应原生内建两项升级：① **多轮可控反馈环境**（限定最多 $T$ 轮编译/单测/Profiler 反馈，区分“一次性背诵 API”和“基于报错文档自主调试修复”的能力）；② **多档性能基线锚定**（同时记录 PyTorch Eager、编译融合图 `torch.compile`/XLA/CANN 与硬件理论峰值 SOL，形成从“能跑通”到“超 Eager”再到“逼近硬件极限”的防饱和阶梯）。
- **适用边界与避坑警示**：提供多轮运行期反馈时必须在独立子进程/容器沙箱内执行每轮生成代码，防止非法显存访问（CUDA illegal memory access）污染主评测进程或恶意代码篡改基准计时环境。

## 6. 原始资料与溯源

- 原始收集表：[09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md)（序号 3）
- 正式论文（arXiv:2507.17773，已完整核验正文、Tables 1–9 与全部实验分析）：<https://arxiv.org/abs/2507.17773>
- 官方开源代码仓库（已核验 README、`config.py`、`backends/backend_registry.py`、全量 10 个 `backends/*.py`、`utils/correctness.py`、`utils/performance.py`、`utils/evaluation_utils.py`、`utils/cheating_detection.py` 与 `eval_single_runner.py`）：<https://github.com/wzzll123/MultiKernelBench>
- 同库相关工作对照：[KernelBench](./kernelbench.zh.md) · [TritonBench](./tritonbench.zh.md) · [FlashInfer-Bench](./flashinfer-bench.zh.md) · [SOL-ExecBench](./sol-execbench.zh.md)
