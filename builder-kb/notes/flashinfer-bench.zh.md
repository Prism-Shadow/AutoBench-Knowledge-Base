---
title: 'FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems'
short_name: FlashInfer-Bench
year: 2026
authors: Shanli Xing, Yiyan Zhai, Alexander Jiang, Yixin Dong, Yong Wu, Zihao Ye, Charlie Ruan, Yingyi Huang, Yineng Zhang, Liangsheng Yin, Aksara Bayyapu, Luis Ceze, Tianqi Chen (UW; CMU; NVIDIA; UC Berkeley)
tags:
- 沙箱与 Runtime
- 真实轨迹挖矿
- 自动造题闭环
category: 09-infra-benchmark
one_liner: 定义 FlashInfer Trace 四元组协议，采集 41 算子真实负载并用 apply() 零侵入部署。
links:
  paper: https://arxiv.org/abs/2601.00227
  code: https://github.com/flashinfer-ai/flashinfer-bench
  blog: https://flashinfer.ai/2025/10/21/flashinfer-bench.html
  dataset: https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace
---

# FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems

[English](./flashinfer-bench.md) | **中文**

> **核心提要**：FlashInfer-Bench（arXiv:2601.00227，UW / CMU / NVIDIA / UC Berkeley，陈天奇、Luis Ceze 等团队）推动 GPU Kernel 基准完成了从“离线单机合成算子测验”向“**生产推理系统闭环（Generation → Benchmarking → Deployment）**”的代际跨越。其核心架构由四根支柱构成：（1）**FlashInfer Trace** 四元自包含 JSON 协议（`Definition` / `Workload` / `Solution` / `Evaluation`），以“反歧义窄定义原则”原生表达编译期常量轴、运行期动态轴与不规则（Ragged）分页 KV Cache；（2）从 SGLang 真实服务 DeepSeek-V3（原生 FP8, TP=8）、Llama-3.1-8B、Qwen3-30B-A3B 跑 ShareGPT 对话流量中采掘并经性能感知去重构建的 **8 类算子、41 个具体 `Definition`、1,600 个真实 `Workload`**；（3）支持确定性、低精度（matched-ratio $\rho=0.95$）与随机采样（TVD + 硬掩码零违规）三类算子的双模隔离与多卡匈牙利调度评测引擎；（4）**`flashinfer_bench.apply()`** 零代码侵入动态路由机制，仅引入 **1–2µs（端到端 <0.8%）** 开销即可将最优 AI 生成 Kernel 直接热替换进 SGLang/vLLM。本文基于论文全文、2025 年 10 月官方博客、HuggingFace Trace 文档及 `flashinfer-bench` 开源代码库完成一手深度拆解。

---

## 一、研究动机与生产闭环的“三道鸿沟”

早期 GPU 算子生成基准（如 [KernelBench](./kernelbench.zh.md) 与 [TritonBench](./tritonbench.zh.md)）证明了前沿 LLM 具备编写可编译 CUDA/Triton 代码的能力，但它们聚焦于“模型单点能力测验”，距离**“用 AI 优化 AI 所依赖的生产推理系统（Virtuous Cycle）”**仍隔着三道难以逾越的工程鸿沟：

1. **规格表达鸿沟（Clarify the Landscape）**：生产级 LLM 推理算子高度依赖不规则序列（ragged layout）、分页 KV Cache 索引表、FP8 块级量化（block-scale）与融合路由（Fused MoE），且同一算子在隐藏维 `4096` 与 `128` 下的最优实现截然不同。前代基准缺乏人、系统与 Agent 通用的正式规格契约来精确传递这些硬件与内存布局元信息。
2. **工作负载失真鸿沟（Set the Right Goal）**：合成随机均匀张量与真实在线 LLM 推理流量分布相去甚远——在线服务的 batch size、序列长短偏态分布、PagedAttention 页表碎片化以及采样概率分布形态直接决定了真实吞吐与边界正确性。
3. **端到端集成鸿沟（Day-0 Production Path）**：即便 Agent 离线搜出了加速比超过基线的 Kernel，将其接入 SGLang、vLLM 或 TensorRT-LLM 仍需要繁琐的手工接口适配与回退封装，切断了“评测胜出 → 生产上线 → 采集新流量”的正反馈飞轮。

FlashInfer-Bench 的解法不再局限于发布一份静态题集，而是同时定义**标准数据契约（FlashInfer Trace）**、**真实流量数据采集管线（Dataset & Tracing）**、**高吞吐防作弊评测引擎（Benchmark）**与**零侵入线上热替换运行时（`apply()`）**。

---

## 二、核心架构与四元 Trace 契约设计

整个系统的闭环数据流与模块边界如下：

```text
   [生产推理引擎 SGLang / vLLM]  ──(真实 ShareGPT 流量 Tracing)──┐
                 ▲                                               ▼
                 │ flashinfer_bench.apply()           [Trace 采集与去重管线]
                 │ (离线建表 AOT + 线上 O(1) 路由)     InputDumpPolicy + FilterPolicy
                 │                                               │
                 │                                               ▼
       [TraceSet 本地/HF 数据库] ◄─────── [FlashInfer Trace 四元组 Schema]
       (Definitions / Workloads            ├─ Definition (const/var轴 + PyTorch run真值)
        / Solutions / Traces)              ├─ Workload   (safetensors / seeded random / scalar)
                 │                         ├─ Solution   (CUDA/Triton/CUTLASS/CuTe 多文件)
                 ▼                         └─ Evaluation (7态Status + 误差/耗时 + 环境快照)
      [Feedback-Loop Agent] ──(提交 Solution)──► [双模隔离 & 匈牙利多卡评测服务]
                 ▲                                               │
                 └────────────(回传结构化 Trace 反馈)─────────────┘
```

### 2.1 FlashInfer Trace 四元组协议（后被 [SOL-ExecBench](./sol-execbench.zh.md) 直接继承）

FlashInfer Trace 用一套极简但自包含的强类型 JSON Schema（开源仓库用 Pydantic 严格校验）统一了整个生命周期的对象交换：

1. **`Definition`（算子数学契约与反歧义原则）**：
   - 包含算子元信息（`name`、`op_type`、`tags`）、张量输入输出规格（`inputs`/`outputs` 的形状与 `dtype`）、维度轴声明（`axes`）、可选轴间约束（`constraints`）以及作为**唯一数学语义真值源**的纯 PyTorch `run()` 参考实现。
   - **静态 `const` 轴 vs 动态 `var` 轴**：将编译期固定维度（如 Qwen3-30B-A3B `moe.gate` 的 `N=128, K=2048`）标为 `const`，将随请求变化的维度（如 token 数 `M`、序列长度、页数）标为 `var`。这使 Agent 能针对具体模型层尺寸执行极致静态特化（如固定 tile 与寄存器布局）。
   - **原生支持 Ragged/Paged 布局**：对 Paged GQA/MLA 等不规则算子，显式把完整页表张量与整型索引指针张量（如 `kv_indptr`、`kv_indices`、`kv_last_page_len`）作为标准输入写入 `Definition`，避免隐式数据结构黑箱。
   - **反歧义窄定义原则（Specificity over Permissiveness）**：作者刻意拒绝“大而全的万能算子定义”，**禁止可选输入参数和运行期行为开关 flag**；所有默认行为必须写死在 PyTorch `run()` 参考函数内。一旦计算行为需要分化（如不同激活函数、不同 page size 或不同隐藏维），必须拆分为独立 `Definition`，确保 Agent 特化最优且线上路由零歧义。
2. **`Workload`（真实流量实例与混合存储物化）**：
   - 绑定特定 `Definition`，为全部 `var` 轴赋予具体整数值，并支持三种输入物化策略：① **`safetensors` 真实张量落盘**（当输入数值分布直接决定性能或边界正确性时，如采样概率分布 `probs`、极端值或页表索引）；② **带种子的随机张量**（对值不敏感的常规权重/激活张量，极大压缩数据集体积）；③ **字面标量**（如 `sm_scale`、`top_k`、`top_p`）。
3. **`Solution`（多语言多文件候选实现）**：
   - 封装源码文件列表、可调用入口点（支持标准值返回与 Destination-Passing Style 两种调用约定）、目标 GPU 架构及软件库版本兼容性元数据；原生支持 CUDA、Triton、Python、CUTLASS、CuTe DSL 等语言后端。
4. **`Evaluation`（不可变评测存证）**：
   - 与 `Definition × Workload × Solution` 绑定为一条不可变 `Trace` 记录，携带 7 种规范 `EvaluationStatus`（`PASSED`、`INCORRECT_SHAPE`、`INCORRECT_NUMERICAL`、`INCORRECT_DTYPE`、`RUNTIME_ERROR`、`COMPILE_ERROR`、`TIMEOUT`）、精度与性能统计、软硬件环境快照（`hardware` + `libs` 版本字典）、时间戳及完整 `stdout/stderr` 编译运行日志。

---

## 三、真实服务轨迹数据构造流水线与演进规模

FlashInfer-Bench 的数据集构造彻底摒弃了手工造假形状，直接构建了一套面向生产推理引擎的**真实轨迹挖矿与去重管线**（论文 §3.2、博客与源码 `flashinfer_bench/tracing/`）：

1. **真实模型与真实对话流量采集**：
   - 在 **SGLang** 中以生产常用默认配置部署三大代表性开源前沿模型架构：**DeepSeek-V3**（原生 FP8 量化，TP=8，博客补充启用 EP=8，覆盖 MLA 与 FP8 Fused MoE）、**Llama-3.1-8B**（密集 GQA + RMSNorm）与 **Qwen3-30B-A3B**（稀疏 MoE + GQA）。
   - 向推理引擎注入真实 **ShareGPT** 对话请求流量，通过 `tracing` 运行时拦截并录制全链路真实 GPU Kernel 调用。
2. **严格 `Definition` 归并判据**：
   - 两次生产 Kernel 调用归入同一个 `Definition` **当且仅当**同时满足三条充要条件：① I/O 规格与 `run` 参考数学语义完全一致；② 暴露的轴集合及各轴 `const`/`var` 角色完全一致；③ 所有 `const` 轴取值完全相等。由此自然将同一 `op_type` 按模型层维度展开为具体特化任务。
3. **两阶段策略驱动的负载压缩与去重（`tracing/policy.py`）**：
   - **值敏感分流（`InputDumpPolicy`）**：自动判定哪些输入张量必须真实 `safetensors` 落盘（如采样概率分布、Ragged 索引表与数值边界用例），其余只记形状与种子。
   - **性能感知、保多样性去重（`FilterPolicy`）**：在线/离线沿直接影响算子性能的关键轴（如 batch size）与张量分布统计量（如 Attention 平均序列长度）进行去重与代表性裁剪，消除在线长尾流量中大量重复形状的冗余测试，同时完整覆盖短序列到长上下文边界。最终每个 `Definition` 精选保留 **约 50 个**代表性 `Workload`。
4. **论文快照规模与社区持续演进**：
   - **论文快照（2026-01）**：覆盖 **8 大 LLM 核心推理算子类型**——GEMM（含 FP8/BF16）、Ragged GQA、Paged GQA、Ragged MLA、Paged MLA、Fused MoE、RMS Normalization、Sampling；展开为 **41 个具体 `Definition`** 与 **1,600 个去重真实 `Workload`**；评测 4 个前沿模型的 240 个候选 `Solution` 共沉淀 **9,600 条 `Evaluation` Trace**。
   - **开源生态演进（源码核实）**：`flashinfer-bench` 仓库在论文后已进一步扩展 `op_type` 与专用评估器，纳入了 DeepSeek 稀疏注意力（`dsa_sparse_attention`、`dsa_topk_indexer`）、`rope` 与 Gated DeltaNet（`gdn`），并提供自动化脚本（`scripts/onboard_definition_agent.py`、`collect_workloads_agent.py`）加速新模型新算子上架。

---

## 四、评测引擎与零侵入生产部署机制（`apply()`）

### 4.1 评测引擎核心设计概览（含三态校验与双模调度）

为确保搜出来的 Kernel 敢直接部署到生产环境，Benchmark 层实现了三项关键基础设施（更多判分器细节见同库评测分析）：
- **三态分型校验**：确定性算子采用全元素 $|y_{\text{sol}} - y_{\text{ref}}| \le \epsilon_{\text{abs}} + \epsilon_{\text{rel}} |y_{\text{ref}}|$ 严检并拒收 `NaN/Inf`；低精度算子（FP8）采用 **Matched-Ratio（$\rho=0.95$）** 规则允许极少量化离群点而不放宽全局容差；随机采样算子（Top-k/Top-p）采用 **100 轮硬掩码零违规检验 + 50 万次批采样经验分布全变差距离 $\text{TVD} < 0.2$** 统计检验。
- **双模隔离与多卡匈牙利调度**：每卡配跨进程设备互斥锁；默认使用常驻预热 worker 池（`PersistentRunner`）提速，反复失败或触发上下文损坏的解自动降级至销毁式子进程全隔离模式（`IsolatedRunner`）防残余显存偷窥；多卡调度以基线驻留与编译缓存热度建代价矩阵，用**匈牙利算法**分配微批次并以 **EWMA** 在线更新代价模型。

### 4.2 零侵入热替换运行时：`flashinfer_bench.apply()`

`apply()` 是将 Benchmark 从“纸上谈兵”转化为“生产加速引擎”的最后一公里：

1. **双接口与一级引擎集成**：
   - **装饰器 API**：如 `@apply(lambda A, B: f"gemm_n_{B.shape[0]}_k_{B.shape[1]}")` 直接包裹原算子函数，若匹配不到合法更快解或全局关闭则透明回退原函数；
   - **命令式 API**：支持在任意代码位置按输入参数实时路由最优实现；
   - **零代码接入 SGLang / vLLM**：已在 FlashInfer 内部完成一级集成，用户只需设置环境变量 `FIB_ENABLE_APPLY=1` 即可启用线上热替换，无需改动推理引擎业务代码。
2. **离线 AOT 预建索引 + 线上 $O(1)$ 查表（`apply/table.py` & `apply/config.py`）**：
   - 服务启动前，`ApplyTable` 按 `ApplyConfig` 可配置误差阈值（源码默认 `max_atol=1e-2`、`max_rtol=1e-5`）过滤本地 Trace 库，提取输入张量形状特征构键（`ApplyKey`），为每个键锁定实测最快 `Solution`（未命中策略支持 `fallback_only` 或 `use_def_best`）；
   - 按可配置比例 `aot_ratio` 对最高频选中的 Kernel 提前做 **AOT 预编译**落盘，长尾解按需 **JIT 编译**，平衡冷启动时间与线上延迟；
   - 运行时仅做一次 $O(1)$ 哈希表查询，配合 CUDA Graph 预热后调用开销低至 **1–2µs**。

---

## 五、实验设置、核心发现与端到端实证

### 5.1 统一反馈闭环 Agent 与评测指标

所有模型均在 **NVIDIA B200 GPU** 上通过统一的 **Algorithm 1 Feedback-Loop Agent** 评测：以 `(Definition, Language, Hardware)` 初始化代码 Agent 生成初稿 `Sol_0`，循环最多 $N$ 轮执行 `Trace_i = Benchmark(Definition, Sol_i)` → 若 `PASSED` 则收入候选池 $\mathcal{S}$ → 将完整编译/误差/耗时 `Trace_i` 反馈给 `Agent.Optimize(Trace_i)` 迭代优化，最终返回 $\mathcal{S}$ 中加速比最高解。

核心指标沿用 [KernelBench](./kernelbench.zh.md) 的 $\text{fast}_p$ 及其曲线下面积（AUC），但将对比基线大幅拔高为工业级 SOTA 库 **FlashInfer**（仅在 FlashInfer 缺失对应算子如 BF16 GEMM 时回退 PyTorch）：

$$\text{fast}_p = \frac{1}{N}\sum_{i=1}^{N}\mathbf{1}\big(\text{correct}_i \land \{\text{speedup}_i > p\}\big)$$

其中 $p=0$ 对应整体正确率。实验对比了 **GPT-5（`gpt-5-2025-08-07`）**、**OpenAI o3**、**Gemini 2.5 Pro**、**Claude Opus 4.1** 在 CUDA 与 Triton 两种语言下的表现。

### 5.2 主实验结果与四大关键诊断发现

| 维度 / 案例 | 核心定量结果（NVIDIA B200，基线：FlashInfer / PyTorch） | 背后的系统工程洞察 |
| :--- | :--- | :--- |
| **公共榜单总正确率 Top-3（Fig. 4）** | **GPT-5（83.9%）** > **OpenAI o3（71.3%）** > **Gemini-2.5-Pro（48.8%）**；$\text{fast}_{0.95}$ Top-3 为 Gemini-2.5-Pro、o3、GPT-5 | 高正确率不等于高极致性能，部分模型靠高通过率领先但缺乏激进优化 |
| **访存受限 vs 计算受限分化（Fig. 6）** | **RMSNorm** 接近或达到人类专家水平；**GEMM (Triton)** 与 **GQA Paged Decode (CUDA/Triton)** 在 >50% 负载上**不及 SOTA 50%** | 访存受限算子打满 HBM 带宽即触顶；计算受限算子需精密分块、异步流水与 Tensor Core 协同 |
| **正确性失败归因（§4.3）** | 32 个错误中 **30 个为编译错误**，仅 2 个为运行期数值错误（大形状 padding 算错） | 编译错集中于 3 类：API 误用/幻觉（Triton 索引 `constexpr`、臆造 `__nv_bfloat162_to_float2`）、Host-Device 混淆（内核调 `math.log`）、类型错配（`__reduce_add_sync` 传 float） |
| **案例 1：`gemm_n4096_k4096`（§4.4, B.1/B.2）** | **GPT-5 Triton（0.11 ms，avg 0.2×/best 0.6×）** 比 **GPT-5 CUDA（0.5 ms）** 快 **4.5×**；Gemini-2.5-Pro CUDA 调 cuBLAS 达 **0.97×（best 1.03×）** | Triton 借 `tl.dot()` 自动下沉 Blackwell **`tcgen05`** + 内置深度 4 软件流水线 + `@triton.autotune`；手写 CUDA 停留在旧 `wmma` 且无跨 tile 预取 |
| **案例 2：`gqa_paged_decode_h32_kv8_d128_ps1`（§4.4, B.3/B.4）** | GPT-5 CUDA（标量 FP32 在线 softmax）均速 **0.02×**（batch=1 最高 1.02×）；o3 Triton 均速 **0.19×**（3 负载 0.98×）；高推理模式 GPT-5 显式喂优化指南 **10 次尝试 0 次成功** | 预训练 LLM 能听懂高阶优化概念，但在 CUDA 中无法协同编排共享内存分块、异步拷贝与 Tensor Core 细节 |
| **端到端系统替换（SGLang + Llama-3.1-8B，`fused_add_rmsnorm_h4096`, §4.5）** | `apply()` 单次开销 **1–2µs**，跨 batch=1/16/64 端到端开销 **<0.8%**；Batch 64 单核延迟 **0.0112 / 0.0160 / 0.0247 ms** 严格保序传导为端到端 **934 / 939 / 1,055 ms** | 验证了离线单核 Benchmark 收益可几乎无损地转化为生产级 LLM 服务吞吐提升 |

**核心局限与边界**：
1. 论文当前范围尚未覆盖**多卡集合通信 Kernel**（AllReduce / All-to-All）、**训练反向传播 Kernel** 与 **NVFP4 极低精度**（后续由 [SOL-ExecBench](./sol-execbench.zh.md) 与 [RSIBench-Infra](./rsibench-infra.zh.md) 补齐）。
2. 性能指标仍依赖相对软件库（FlashInfer/PyTorch）加速比，缺少硬件理论物理上限（Speed-of-Light Roofline）锚定——对尚无极致优化的新算子，相对加速比会高估真实优化完备度。
3. 论文版反作弊虽有进程隔离与隐藏负载，但尚未引入锁频、指针移位防缓存与静态/LLM 代码审计（不过开源仓库后续已在 `timing.py` 补入了基于 CUPTI 的 `cold_l2_cache=True` 清 L2 缓存计时与中位数聚合）。

---

## 六、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 6.1 用“四元解耦 Schema + 反歧义窄定义”把题库建成长期基础设施

FlashInfer-Bench 最深远的工程遗产是 **FlashInfer Trace 四元组**（随后被 NVIDIA [SOL-ExecBench](./sol-execbench.zh.md) 直接继承复用）：将“问题数学契约（`Definition`）”“真实输入分布（`Workload`）”“候选提交物（`Solution`）”与“不可变评测日志（`Evaluation`）”彻底正交拆解，并坚持**禁止可选参数和运行时行为开关**的反歧义原则。我们在构建代码、系统优化或工程类 Benchmark 时，必须从第一天就设计强类型、版本化、人机共读的 Task/Workload/Artifact/Eval 四层 Schema，宁可多拆几个窄而精确的 `Definition`，也不要把一堆 `if flag:` 塞进模糊通用题里——前者既让 Agent 能做深度特化，又让评测归因与复用清晰无比。

### 6.2 生产流量挖矿 + “值敏感分流 + 性能轴去重”的语料构造配方

合成随机形状很容易把模型带偏到“脱离生产瓶颈的玩具优化”。FlashInfer-Bench 给出了从真实系统采集高质量 Benchmark 的标准配方：① 拿真实用户流量（ShareGPT）跑真实生产引擎默认配置（FP8 + TP8）；② 按**值敏感度**混合存储——对决定正确性/性能分布的输入（如概率分布、稀疏页表）全量 `safetensors` 落盘，其余存种子节省百倍存储；③ 按**性能敏感轴**（batch size、平均序列长度）做保多样性去重，将海量线上日志浓缩为每任务 ~50 个覆盖边界的精炼负载。这套方法完全可迁移至数据库查询优化、分布式调度、编译器优化乃至企业级 Agent 工作流 Benchmark 构建。**避坑警示**：必须确保去重后保留长尾极端形状（如 batch=1 的 decode 与超长上下文 prefill），否则会掩盖如“大形状 padding 算错”这类致命数值 Bug。

### 6.3 动作空间的“抽象层级”往往比堆砌 Prompt 文档更具决定性

`gemm_n4096_k4096` 中 Triton 暴打手写 CUDA **4.5×**、以及 GQA Decode 给 GPT-5 塞满硬件文档和优化秘籍仍 **10/10 全败**的实证，对我们设计 Agent 环境与工具链是当头棒喝：**在硬件/框架快速迭代（如 Blackwell `tcgen05`）导致预训练语料滞后时，靠 Prompt 塞文档无法弥补底层协同认知负荷；相反，提供恰当高层抽象（如 Triton / CuTe DSL）让确定性编译器代劳底层指令下沉、软件流水与共享内存防 bank conflict，能让 Agent 探索效率发生数量级跃升**。我们在为 Auto-Research 造沙箱与工具契约时，应同时暴露“高正确率的中高层 DSL 通道（快速逼近强基线）”与“高上限的底层通道（供 RL/专门训练突破极限）”，而非强迫 Agent 一上来就手搓汇编/裸 CUDA。

### 6.4 用 `apply()` 风格的零侵入回流接口校验“局部指标 → 系统收益”传导

大量离线 Benchmark 存在“单模块刷高分、装进真实系统零收益甚至负优化”的脱节问题。FlashInfer-Bench 通过 `apply()`（装饰器 Fallback + 离线 AOT 建表 + 环境变量一键开关）证明：**优秀的系统 Benchmark 应自带一条低开销的“生产验证回流通道”**，能在不重构宿主系统的前提下，验证离线榜单前三名放进真实端到端系统后是否依然严格保序（934 ms / 939 ms / 1,055 ms）。我们在搭建模块级评测集（如检索器、规划器、算子、解析器）时，应同步维护一套轻量级端到端影子评测（Shadow Harness），定期检验局部优化与全局指标的相关性。

### 6.5 明确区分“训练/技能考察期”与“生产部署期”的调库合规策略

Gemini-2.5-Pro 与 o3 在 CUDA GEMM 中自发调用 `cuBLAS` 拿到 `0.97×–1.03×` 成绩，揭示了一个对所有工程类 Benchmark 都通用的建造原则：**必须按评测目的切分沙箱与依赖白名单**——若目标是考察原生底层编程能力或产出用于 RL 提升模型底座技能的训练信号，必须在沙箱/构建期严禁调用目标竞品库（防止策略坍缩为一行 `cublasGemmEx` 包装器）；若目标是衡量 Agent 在真实工业交付中“不择手段优化系统吞吐”的端到端工程能力，则应放开成熟库调用并考核其编排与融合收益。绝不能把两种目标混在同一张榜单里一锅煮。

---

## 七、原始资料与溯源

- 原始收集表条目：[09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md)（序号 4）
- 正式论文（arXiv:2601.00227，全文一手精读）：<https://arxiv.org/abs/2601.00227>
- 官方技术博客（2025-10-21，一手精读）：<https://flashinfer.ai/2025/10/21/flashinfer-bench.html>
- 开源代码库（含 schema / evaluators / runners / timing / apply / tracing 源码审计）：<https://github.com/flashinfer-ai/flashinfer-bench>
- 官方数据集（HuggingFace FlashInfer-Trace）：<https://huggingface.co/datasets/flashinfer-ai/flashinfer-trace>
- 相关同库工作对比：[KernelBench](./kernelbench.zh.md) · [TritonBench](./tritonbench.zh.md) · [SOL-ExecBench](./sol-execbench.zh.md) · [RSIBench-Infra](./rsibench-infra.zh.md)
