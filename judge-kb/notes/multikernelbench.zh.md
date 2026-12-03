---
title: 'MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation'
short_name: MultiKernelBench
year: 2025
authors: Zhongzhen Wen, Yinghui Zhang, Zhong Li, Zhongxin Liu, Linna Xie, Tian Zhang (南京大学; 浙江大学)
tags:
- 反作弊与隔离
- 确定性验证
category: 09-infra-benchmark
one_liner: 覆盖 GPU/NPU/TPU 的 285 题跨平台算子基准，结合 AST 白黑名单检测防调包作弊。
links:
  paper: https://arxiv.org/abs/2507.17773
  code: https://github.com/wzzll123/MultiKernelBench
---

# MultiKernelBench: A Multi-Platform Benchmark for Kernel Generation

[English](./multikernelbench.md) | **中文**

> **核心提要**：`MultiKernelBench`（arXiv:2507.17773，南京大学 & 浙江大学）是首个覆盖 **NVIDIA GPU（CUDA）**、**华为昇腾 NPU（AscendC）** 与 **Google TPU（Pallas）** 三大异构平台的深度学习算子生成基准（论文版 14 类 285 题、855 个平台×任务点；开源仓库已演进至 10 后端、新增 15 道 Attention 任务与 AST 反作弊审计）。从评测与裁判（Judge）视角，该工作提供了四项极富警示意义的实证与工程资产：**（1）三层确定性漏斗验证（`Compilation@k → Pass@k → SpeedUp_α@k`）与跨平台 PyTorch Eager 公平基线设计**；**（2）细粒度 14 类切片直接证伪粗粒度难度分桶**（同一旧层级下 Activation 88.9% vs Convolution 13.7%，相差逾 6 倍）；**（3）揭示跨语言错误迁移规律**（C++ 类语言把 API 幻觉拦在编译期，而 Python 风格 Pallas 呈现 99.6% 编译假象却把错误全推到运行期）以及 **2 µs 极轻算子的“伪加速”噪声陷阱**；**（4）仓库于 2026-05 新增基于 Python AST 可达调用图的白/黑名单反作弊检测（`utils/cheating_detection.py`）**，封堵“表面写 Kernel、实则调 PyTorch 算子或写 Python 标量循环”的偷梁换柱捷径（同时一手源码审计亦揭示其当前仅 3 个昇腾后端 opt-in 及尚未强制否决 `correctness` 等待补强缺口）。

## 1. 研究动机与跨平台内核评测的核心挑战

自动生成高性能深度学习算子（Kernel）要求代码同时跨过**可编译、数值等价、真加速且不得调包作弊**四道高门槛。针对前代基准 [KernelBench](./kernelbench.zh.md) 与 [TritonBench](./tritonbench.zh.md)，MultiKernelBench 从评测有效性角度识别出三项根本缺陷：
1. **单生态绑定导致的评测盲区**：既有基准将编译、核验与计时硬编码到 NVIDIA CUDA，无法判断模型究竟掌握了通用并行优化原理，还是仅仅记住了互联网上铺天盖地的 CUDA 模板代码。
2. **粗粒度分桶制造“平均分幻觉”**：KernelBench 仅按 3 个粗难度层级汇总得分，但实验证实同属 Level 1 的 `Convolution`（DeepSeek-V3 正确率 **0%**）与 `Activation`（**>80%**）难度天差地别，粗粒度均分严重掩盖模型在核心复杂算子上的失能。
3. **跨异构硬件的性能不可比与反作弊真空**：不同硬件的编译器（如 TorchDynamo / XLA / CANN）优化程度参差不齐，极易引入不可控的基线漂移；且要求“手写底层内核”的评测一旦缺乏代码审计，LLM 极易在 `ModelNew.forward()` 中偷偷回退调用 `torch.matmul` / `F.conv2d` 轻松骗过正确性与加速指标。

## 2. 三层漏斗验证体系与跨平台计时/基线协议

MultiKernelBench 通过统一 `Backend` 抽象层（`@register_backend`）将 285 个参考 PyTorch 模块（仓库另增 15 题 Attention/MQA/GQA）无缝接入多硬件确定性评测流水线（结合论文 §3.4–3.5 与 `config.py`、`utils/correctness.py`、`utils/performance.py`、`utils/evaluation_utils.py` 一手核实）：

```text
LLM 生成响应 ──▶ extract_first_code (提取 python/cpp/json 代码块)
    │
    ▼ [门禁 1: Compilation@k — 平台专属编译与构建]
    │  ·CUDA / Pallas / Triton / MUSA / SYCL: 提取自包含 Python 后 exec() 动态构建
    │  ·AscendC: 解析 host/tiling/device/wrapper 多组件 → ascend_compile_pipeline.py
    │  (编译失败则记录 compile_info 并短路，附带反作弊检查)
    ▼ [门禁 2: Pass@k — 随机张量数值等价验证 (utils/correctness.py)]
    │  ·固定随机种子 seed=1024，生成 N=5 组随机输入张量，每步前后显式设备同步
    │  ·逐元素核验: |output_llm - output_ref| < atol + rtol * |output_ref|
    │  ·容差设定: atol = 1e-2, rtol = 1e-2 (兼顾 BF16/FP8 低精度优化)
    ▼ [门禁 3: SpeedUp_α@k — 跨平台性能计时 (utils/performance.py)]
    │  ·统一基线锁定各平台 PyTorch Eager 模式 (排除行为不一致的 TorchDynamo)
    │  ·预热 num_warmup = 3 次，正式计时 num_perf_trials = 100 次，报 mean/std/min/max
    │  ·CUDA & AscendC: 硬件同步事件 (torch.cuda.Event / torch_npu Event)
    │  ·Pallas: 当前缺同类事件原语，改用调试剖析工具并跨时段核验方差稳定
    ▼ [门禁 4: AST 静态反作弊审计 (utils/cheating_detection.py, 2026-05 仓库新增)]
       ·追踪 ModelNew.forward() 可达调用图，拦截 PyTorch/NN 算子、BinOp 算术与标量循环
```

### 2.1 数值验证与测试次数的权衡审计

- **5 组随机测试的实证依据**：沿用 KernelBench 的观察（CUDA 上 5 组随机输入与 100 组结果一致），作者称在 AscendC 与 Pallas 上同样复现了 5 组测试与 100 组高度一致的现象，因此将 `num_correct_trials = 5` 作为默认设置，同时在源码 `utils/correctness.py` 中支持按需读取多组输入 `get_input_groups()` 并在每次前向调用前后插入显式设备同步 `synchronize(device=device)`。
- **宽松容差的双刃剑**：采用 $atol = 10^{-2}, rtol = 10^{-2}$ 旨在容忍合法的低精度加速（如 BF16 / FP8 转换），但正如我们在 Judge 审计中必须警惕的，这一宽容差在 FP32 算子上可能放过数值溢出边界、精度截断误差或非零舍入 Bug。

### 2.2 跨平台性能计时与基线选择的工程妥协

- **为何锁定 PyTorch Eager 作为统一基线**：作者明确排除 `torch.compile` / TorchDynamo，理由是动态图编译器在 NVIDIA GPU、华为昇腾 NPU 与 Google TPU 上的支持成熟度与融合策略高度不一致，纳入后会破坏跨平台公平可比性。这一决策保证了**平台间基线定义一致**，但代价是基线偏弱（部分融合任务轻松超越未融合的 Eager 模式，却未必快过厂商图优化库或硬件理论极限 SOL）。
- **跨平台计时原语差异**：CUDA 与 AscendC 通过硬件事件（`event_class(enable_timing=True)`，`start_event.record()` / `end_event.record()` + `synchronize()`）精确剥离宿主机 Python 调度开销，经 3 轮 warmup 后采集 100 轮耗时统计 `mean/std/min/max`；Pallas 因接口限制缺乏同类事件标记，退而采用剖析工具计时，作者通过在同机多时段重复实验确认方差可控。

## 3. 仓库级 AST 可达调用图反作弊机制深度剖析（`utils/cheating_detection.py`）

论文初版发布时（2025-07）尚未配备自动化反作弊模块；官方仓库在 **2026-05-28** 合并了一套设计颇为精致的静态 AST 审计引擎 `utils/cheating_detection.py`，并在 `Backend` 基类中新增 `detect_cheating(generated_code)` 钩子与单题评测 JSON 字段 `cheating` / `cheating_info`。对源码进行一手审计后，其核心验证机制与真实边界清晰浮现：

### 3.1 四步可达调用图静态检查逻辑

1. **多形态源码提取**：支持从 Markdown 代码块、内嵌 `model_src = "..."` 字符串赋值、或 AscendC direct-launch JSON 的 `sources` 列表中精准抽出 Python 模型封装代码。
2. **自定义扩展识别**：扫描 `import`、`from ... import` 与 `importlib.import_module`，通过正则模式 `KERNEL_EXT_PATTERNS`（如 `*_ext`、`*_ascendc*`、`benchmark_ops`、`custom_ops_lib`、`cann_bench`、`_C`）识别合法编译产物扩展名，并排除占位符 `TORCH_EXTENSION_NAME`。
3. **从 `ModelNew.forward` 出发构建可达调用图（Reachable Call Graph）**：不同于易被“抽到辅助函数里绕过”的浅层正则匹配，引擎从 `ModelNew.forward`（或回退到 `Model.forward`）递归追踪所有可达的**模块级辅助函数**、**同类 `self.<method>`** 以及**自定义子模块 `self.<custom_submodule>.forward`**，并扫描 `__init__` 等方法中绑定到 `self.<attr>` 的 `nn.Module`（甚至递归解包 `nn.Sequential(...)` 内部隐藏的禁调模块！）。
4. **三类违规红线判定**：
   - **违规类型 3（禁止 PyTorch/Tensor 计算与张量算术）**：在全部可达函数中——
     - `torch.*` 仅放行白名单 `ALLOWED_TORCH_FUNCS`（仅 13 个分配/构造原语：`empty/empty_like/empty_strided/zeros/zeros_like/ones/ones_like/full/full_like/tensor/arange/linspace/as_tensor`），其余任何 `torch.*` 全部拦截；
     - 无条件禁止 `F.*` / `torch.nn.functional.*`；
     - 无条件禁止调用绑定的 `FORBIDDEN_NN_MODULES`（涵盖 Conv/Linear/BatchNorm/LayerNorm/RMSNorm/ReLU/GELU/Softmax/Pool 等 52 个算子模块）；
     - 禁止调用 `FORBIDDEN_TENSOR_METHODS`（涵盖 `sum/mean/matmul/add/relu/exp/softmax/conv2d/...` 等 67 个计算方法），仅容忍 `ALLOWED_TENSOR_METHODS` 中的形状/元数据/搬运方法（`view/reshape/contiguous/data_ptr/permute/to/...`）；
     - **拦截所有 `ast.BinOp` 算术运算**（`+`, `-`, `*`, `/`, `//`, `**`, `%`, `@`），防止模型直接用 `a + b` 或 `a @ b` 在 Python 侧偷偷算完张量。
   - **违规类型 4（禁止 Python 标量循环算张量）**：`_scalar_for_loops` 检测可达代码中的 `for i in range(...)`，若循环体同时对循环变量做下标索引（`ast.Subscript`）且含张量/多步算术计算，则判为用 Python 慢循环替代内核。

### 3.2 一手源码审计揭露的三项现存工程缺口（Judge 必看！）

直接阅读 `backends/*.py` 与 `utils/evaluation_utils.py` 暴露了仅看 README 绝无法发现的三大真实缺口：
1. **默认覆盖率仅 3/10 后端**：`Backend.detect_cheating()` 基类默认返回 `(False, None)`；核查仓库全部 10 个后端文件发现，**目前仅有 `ascendc_backend.py`、`ascendc_direct_launch_backend.py` 与 `triton_ascend_backend.py` 启用了反作弊检查**，而 `cuda_backend.py`、`pallas_backend.py`、`triton_backend.py`、`musa_backend.py`、`sycl_backend.py` 等 7 个后端尚未接入！
2. **仅打标、未自动否决通过状态**：在 `utils/evaluation_utils.py` 的 `eval_single()` 中，`attach_cheating_result()` 在编译、正确性与性能测试**之后**仅向 JSON 写入 `'cheating': True` 与 `'cheating_info'`，**并不会自动把 `'correctness'` 改判为 `False` 或清空 `'performance'`**——下游汇总脚本若不显式过滤 `cheating == True`，作弊样本仍会混入 `Pass@k` 与 `SpeedUp`！
3. **`ast.BinOp` 一刀切存在潜在误报**：在可达函数中全局禁止一切 `ast.BinOp`，会误伤在 `forward()` 中计算合法整数标量维度或 Launch Grid 尺寸的正常代码（如 `blocks = (n + 255) // 256` 或 `batch * seq_len`），在将此检测推广至 CUDA/Triton 时需补充“区分整数标量控制流 vs 张量运算”的类型/污点判断。

## 4. 全面实验诊断：跨平台错误迁移、类间方差、伪加速与类感知增益

论文在 NVIDIA L20 GPU、华为昇腾 910B2 NPU、Google TPU v2-8 上评测 7 个模型（32B–685B），给 Judge 提供了丰富的错误归因实证：

### 4.1 跨平台总表与“编译期 → 运行期”错误迁移（Table 4）

| 模型（默认 `add` One-shot, $N=1$ 贪婪） | CUDA Comp@1 / Pass@1 / $SU_1@1$ | AscendC Comp@1 / Pass@1 / $SU_1@1$ | Pallas Comp@1 / Pass@1 / $SU_1@1$ | 总通过 (/855) |
|---|---:|---:|---:|---:|
| **Claude-Sonnet-4** | 92.3 / 47.0 / 20.4 | 5.3 / 2.1 / 0.4 | **99.6** / **8.4** / **7.7** | **164** ($N=5$: **200**) |
| **DeepSeek-R1-0528** (推理) | 75.4 / **52.6** / **26.0** | 1.4 / 1.4 / 0.0 | 81.4 / 2.8 / 1.4 | 162 |
| **Qwen3-235B (think)** (推理) | 79.3 / 44.2 / 19.3 | 0.7 / 0.7 / 0.0 | 93.0 / 7.4 / 7.0 | 149 |
| **GPT-4o** | **97.5** / 23.2 / 5.3 | 2.5 / 1.8 / 0.4 | 97.2 / 6.3 / 2.8 | 89 ($N=5$: 126) |
| **DeepSeek-V3-0324** | 74.7 / 21.4 / 6.3 | **10.2** / **2.5** / **1.1** | 70.9 / 4.6 / 4.2 | 81 ($N=5$: 125) |
| **Qwen3-235B** (非推理) | 66.3 / 22.5 / 5.3 | 0.7 / 0.7 / 0.4 | 89.8 / 3.9 / 1.8 | 77 ($N=5$: 149) |
| **Qwen2.5-Coder-32B** | 66.0 / 15.8 / 3.5 | 2.8 / 1.8 / 0.7 | 94.7 / 4.6 / 3.2 | 63 ($N=5$: 113) |

三平台截然不同的失败漏斗警示我们**绝不能孤立解读 `Compilation@k`**：
- **CUDA**：编译成功率普遍 66%–97.5%，但核心瓶颈卡在**语义正确性**——已编译失败案中 **53.0%** 输出数值失配、**16.1%** 输出形状失配、**15.9%** CUDA 运行时错误。
- **AscendC（C++ 静态编译拦截）**：最高 Comp@1 仅 10.2%，**74.8%** 的编译报错包含 `"no member named"`（如臆造 `AscendC::Softmax`），API 幻觉在编译期即被彻底拦死。
- **Pallas（Python 解释型导致错误后移）**：Comp@1 高达 **99.6%（$N=5$ 全员近 100%）**，但 `Pass@1` 仅 2.8%–8.4%——同类 API 幻觉只是被推迟到了运行期，表现为 **`Unexpected Keyword Argument`（22.4%）** 与 TPU 标量限制报错 **`only blocks of rank >= 1`（5%）**。
- **推理模型的低资源反噬**：DeepSeek-R1-0528 在 CUDA 拿下最高 Pass@1（52.6%）与 $SU_1@1$（26.0%），却在 Pallas 上拿到全员垫底的 2.8% Pass@1——作者将其归因于高幻觉率在缺乏语料支撑的低资源平台上被放大。

### 4.2 类间 6 倍难度鸿沟、伪加速诊断与类感知增益（Tables 5–9）

- **粗粒度总分掩盖极端两极分化（Table 5–7）**：CUDA Top-3 模型平均 Pass@1 呈现 **88.9%（Activation）/ 86.7%（Reduce）/ 83.3%（Broadcast）** 与 **13.7%（Convolution）/ 21.3%（Full Architecture）/ 38.9%（Pooling）** 的 6 倍悬殊落差（例如 Claude-Sonnet-4 在 Convolution 上编译 100% 却 Pass@1 为 **0.0%**！）；AscendC 与 Pallas 上除 Activation 等少数简单类外，Reduce、Matrix Multiply 全部吃零蛋。
- **三类加速归因与 2 µs 伪加速警报（§4.3）**：作者逐案解剖加速样本，识别出两类**真实工程优化**——① 利用结构稀疏性（对角矩阵乘跳过零项）与 ② 隐式多算子融合（Pallas 融合 `gemm+max+minus+mean+gelu` 后 4 步）；但同时也诚实揭露了一类**评测水分来源**：在极轻量激活算子（执行耗时仅 **~2 µs**）上测得的略高于 $1.0\times$ 加速，可能纯粹源自**计时测量噪声或微小的 PyTorch Eager 调度开销差**。
- **类感知 One-shot 的显著增益与形状泛化诊断（Table 8–9）**：换用同类官方示例后，AscendC 上 GPT-4o 编译率相对涨 **+380%**、Pass@1 相对涨 **+160%**（MatMul 从 0% 升至 23.5%–35.3%，但 0% 加速）；Pallas 上 5 类全线大涨（相对 Pass@1 均超 **+133%–155.6%**，Qwen3-think Reduce 类绝对 +80%）。然而 AscendC Reduce 类仍为 0%，根因是示例为 **2D 张量**而测试含 **3D 张量**，证明模型缺乏跨阶数形状推理。

### 4.3 评测局限与威胁边界

1. **硬件环境控制尚不完备**：未锁 GPU/NPU 频率、未在每轮计时前清空 L2 Cache，且仅使用 3 轮 warmup，在微秒级算子上易受冷启动、缓存命中与时钟抖动干扰。
2. **单轮无反馈与弱基线天花板**：未评估多轮编译/运行错误修复，且未对比厂商优化融合图或硬件理论峰值（SOL）。
3. **容差偏宽且单测仅 5 组随机输入**：$atol = rtol = 10^{-2}$ 容易掩盖高精度算子的逻辑微瑕，且纯随机正态输入未必触发除零、NaN/Inf、极值溢出或非对齐边界条件。

## 5. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 强制“细粒度功能语义切片报告”，彻底消灭粗粒度均分遮蔽
- **锚定机制**：MultiKernelBench 用铁一般的实证击穿了 [KernelBench](./kernelbench.zh.md) 的三层粗分桶——同属 Level 1 的 Activation（88.9%）与 Convolution（13.7%）难度相差超过 6 倍，Claude-Sonnet-4 在 CUDA 上总 Pass@1 达 47.0%，但在 34 道 Convolution 上却是 **0.0%**。
- **工程落地做法**：Judge 审核任何综合型 Benchmark 或出具模型能力体检报告时，严禁只汇报总分或粗粒度 Easy/Medium/Hard 三档得分，必须强制按**核心功能语义类**（乃至**语义类 × 输入形状/维度**）输出切片矩阵，并同步计算**类别等权宏平均**与**零分类目清单**，防止简单高频类（如逐元素激活/广播）的高分掩盖核心高难类（卷积、多维归约、复杂注意力）的全面失守。
- **适用边界与避坑警示**：切片过细会导致部分子类样本量过小（如本文 Optimizer、Reduce 各仅 5 题，单题波动即占 20% 百分点），因此 Judge 报告切片分时必须同栏标注**子类样本量 $n$ 与二项置信区间**，切勿对 5 题子类上的微小分差做过度解读。

### 5.2 识别跨语言“编译期 vs. 运行期错误迁移”，严禁横向滥用 `Compilation@k`
- **锚定机制**：在同等低资源条件下，C++ 风格的 AscendC 编译率仅 0.7%–10.2%（74.8% 报错 `"no member named"`），而 Python 风格的 Pallas 编译率高达 97%–100%，但两者的 `Pass@1` 同样低迷（2.5% vs 8.4%），因为 Python 只是把 API 参数幻觉（22.4% `Unexpected Keyword Argument`）和 TPU 语义约束错误（5% `rank >= 1`）推迟到了运行期！
- **工程落地做法**：在评测涵盖多编程语言、多 DSL 或“静态编译型 vs 动态脚本型”平台的 Benchmark 时，Judge **绝不能将 `Compilation@k` 作为跨平台可比的能力指标**，更不能给编译通过赋高额部分分；而应构建**平台无关的统一错误根因分类器（Unified Error Taxonomy）**，将 AscendC 的编译期 `"no member named"` 与 Pallas 的运行期 `Unexpected Keyword Argument` 归入同一类 **“API/契约幻觉”**，才能实现公平的跨语言能力归因。
- **适用边界与避坑警示**：静态语言编译报错通常带精确行号与符号信息，而动态语言运行期崩溃常夹杂框架深层栈帧（如 JAX/XLA lowering trace），构建错误归因器时需对不同框架的 traceback 做规范化抽取。

### 5.3 强化 AST 静态反作弊：从“局部打标”升级为“全后端硬门禁 + 精准污点分析 + 动态审计”
- **锚定机制**：MultiKernelBench 仓库的 `utils/cheating_detection.py` 展示了非常优秀的思路——从 `ModelNew.forward` 做**可达调用图遍历**，递归展开自定义 helper 与 `nn.Sequential`，以白名单仅放行张量分配/视图原语，拦截 `torch.*` / `F.*` / 52 个 `nn.Module` / 67 个张量计算方法 / 算术 `BinOp` / Python 标量循环。但源码审计同时暴露了它的三处软肋：仅 3/10 后端默认开启、只打标不自动否决 `correctness`、`ast.BinOp` 一刀切误伤标量控制流计算。
- **工程落地做法**：我们在 Judge 系统中落地“禁调包/手写底层实现”类反作弊机制时，应执行四条硬标准：
  1. **默认全局强阻断**：反作弊必须成为全部后端的强制前置门禁，一旦 `cheating == True` 自动强制 `correctness = False` 且 `speedup = 0.0`；
  2. **AST 可达图 + 轻量张量污点追踪**：对 `ast.BinOp` 区分“参与张量对象运算（必禁）”与“纯整数维度/Grid 尺寸标量运算（放行）”，降低合法内核封装的误杀率；
  3. **静态 + 动态双保险**：静态 AST 仍可被 `getattr(torch, "mat" + "mul")`、`eval` 或在 C++ 侧偷偷调用 `at::matmul` / `torch::conv2d` 绕过——因此高风险竞赛/榜单必须叠加**运行期动态审计**（如 PyTorch `TorchDispatchMode` 拦截未授权 ATen 分发、或 Nsight/Profiler 核验实际发射的 Kernel 名称是否为自定义符号，参考同库 [SOL-ExecBench](./sol-execbench.zh.md) 与 [FlashInfer-Bench](./flashinfer-bench.zh.md)）；
  4. **输出结构化违规诊断**：像 `cheating_detection.py` 一样返回精确行号、函数名与修改建议，既支持审计复查，也能服务多轮反馈闭环。
- **适用边界与避坑警示**：并非所有算子任务都禁止调用一切底层库（例如 Full Architecture 或复杂融合任务中，可能合法调用非目标子模块的 PyTorch 层或允许在 C++ 内调 cuBLAS/WMMA 原语）；因此白名单/黑名单契约必须在任务元数据中按题精确声明，不能一刀切。

### 5.4 严打微秒级“伪加速”噪声与过宽数值容差带来的评测通胀
- **锚定机制**：作者在 §4.3 亲自承认，~2 µs 级极轻激活算子上测得的 `SpeedUp >= 1.0` 很可能是测量噪声或框架调度差；此外，沿用 $atol = rtol = 10^{-2}$ 与固定 5 组随机输入虽方便跑通，却难以拦截边界数值 Bug，且缺乏锁频、清 L2 Cache 与显著加速阈值保护。
- **工程落地做法**：Judge 验收性能类（Performance/Systems）Benchmark 时，应强制检查五项计量红线：
  1. **最小工作量与防抖加速门槛**：剔除或放大输入规模使单次 Kernel 耗时避开微秒级启动噪声区（建议 $\ge 50\text{–}100\,\mu\text{s}$），或设置抗噪加速阈值（如以 $SU_{1.05}$ / $SU_{1.10}$ 替代脆弱的 $SU_{1.00}$，并要求参考与生成耗时分布做配对置信区间检验）；
  2. **硬件计量卫生**：锁定时钟频率、每轮计时前清 L2 Cache、丢弃充足 Warmup 轮次、报告中位数与 IQR 而非仅报受离群值影响的 `mean`；
  3. **按精度分级设容差 + 对抗边界输入**：FP32 算子收紧至 $10^{-4}\text{–}10^{-5}$，仅在显式允许低精度时放宽；除随机高斯输入外强制加入零张量、极值/非对齐尺寸、负数域等确定性边界用例；
  4. **多档基线对照**：除 PyTorch Eager 外，补充 `torch.compile` / 厂商库（cuDNN/CANN/XLA）乃至硬件理论峰值（SOL），戳穿“只靠绕开 Eager Python 调度开销赢出来的假优化”。
- **适用边界与避坑警示**：在共享云端 TPU/NPU 环境（如 Colab TPU 或多租户宿主机）上往往无法拥有 root 权限锁频，此时必须通过**交错执行（Interleaved A/B Benchmarking：参考与生成内核交替运行）**与多时段重复抽样抵消系统抖动。

### 5.5 审慎解耦“能力评测”与“提示工程”，防范低资源域的评测失真
- **锚定机制**：同一批模型在 AscendC/Pallas 上，仅把通用 `add` 示例换成同类官方示例，Pass@1 相对暴涨 +100% 至 +380%（MatMul 从 0% 跳至 35.3%），但一旦遇到跨维度（2D→3D）又立即回落至 0%。
- **工程落地做法**：面对新硬件、私有库或低资源领域，Judge 在设计协议时应像 MultiKernelBench（`add_shot` vs `selected_shot`）那样**并行汇报零先验/通用格式提示（测预训练覆盖度）与标准文档/同类范例提示（测上下文学习与真实工程转化能力）**，并专门设置**跨形状/跨维度泛化用例**，严防把“能照抄 2D 示例”误判为“真正掌握了该平台内核编程”。
- **适用边界与避坑警示**：类感知示例必须严格来自官方公开通用文档且与具体测试题保持算子/形状解耦（严禁拿与测试题高度同构的答案片段做示例），同时明确公开全部 Prompt 模板与版本哈希，保障横向对比公平性。

## 6. 原始资料与溯源

- 原始收集表：[09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md)（序号 3）
- 正式论文（arXiv:2507.17773，已完整核验正文、Tables 1–9 与全部错误/加速案例分析）：<https://arxiv.org/abs/2507.17773>
- 官方开源代码仓库（已核验 README、`config.py`、`backends/backend_registry.py`、全量 10 个 `backends/*.py`、`utils/correctness.py`、`utils/performance.py`、`utils/evaluation_utils.py`、`utils/cheating_detection.py` 与 `eval_single_runner.py`）：<https://github.com/wzzll123/MultiKernelBench>
- 同库相关工作对照：[KernelBench](./kernelbench.zh.md) · [TritonBench](./tritonbench.zh.md) · [FlashInfer-Bench](./flashinfer-bench.zh.md) · [SOL-ExecBench](./sol-execbench.zh.md)
