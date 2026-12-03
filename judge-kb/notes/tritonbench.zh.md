---
title: 'TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators'
short_name: TritonBench
year: 2025
authors: Jianling Li, Shangzhan Li, Zhenye Gao, Qi Shi, Yuxuan Li, Zefan Wang, Jiacheng Huang, Haojie Wang, Jianrong Wang, Xu Han, Zhiyuan Liu, Maosong Sun (清华大学; 天津大学; 哈尔滨工业大学; 香港科技大学(广州))
tags:
- 性能与抗饱和指标
- 确定性验证
- 可解性与判分器自检
category: 09-infra-benchmark
one_liner: Triton 算子双通道评测基准，提出多分支校验与 GPU 峰值效率，并揭示开源判分脚本教训。
links:
  paper: https://arxiv.org/abs/2502.14752
  code: https://github.com/thunlp/TritonBench
  dataset: https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a
---

# TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators

[English](./tritonbench.md) | **中文**

> **核心提要**：**TritonBench**（ACL 2025 Findings，清华、天大、哈工大与港科大（广州）联合提出）是首个面向 **Triton DSL GPU 算子生成**的性能感知评测基准，包含真实开源通道 **TritonBench-G**（184 题）与 PyTorch v2.6.0 对齐通道 **TritonBench-T**（166 题）。从评测与验证（Judge）视角看，它最具前瞻性的三大设计是：(1) 将功能验收拆分为**调用正确率（Call Acc）**与**多分支张量执行正确率（Exec Acc，G 通道均值 3.6 分支/题）**，并配以 16 小类→4 大类编译器/运行时错误归因体系；(2) 引入由 HPC 专家手工标注 Bytes/FLOPs 公式驱动的**硬件峰值利用率（GPU Efficiency）**及多尺度 `triton.testing.do_bench` 自适应稳态计时协议，打破了对“人类参考解耗时”的盲目迷信；(3) 率先对自身 184 个人类参考算子做**反向质量审计**，发现 19.6% 的人类参考解硬件利用率不足 10%。然而，通过对论文指标聚合逻辑与官方仓库 `EVAL/` 源码的深度审计，本笔记也揭示了三项关键判分陷阱：**幸存者偏差（仅在各自通过子集上平均 SpeedUp 导致 7B SFT 模型 1.56× 反超 GPT-o1 1.14×）**、**开源 `1_exe_acc.py` 依赖空 `stdout` 比对且未固定随机种子的工程漏洞**，以及缺乏独立进程/锁频/清 L2/反 PyTorch 回退校验与 24 个参考核内存越界缺陷——这些一手实证为设计下一代硬核 GPU 判分器提供了极为珍贵的正反两面教材。

---

## 一、研究背景与评测范式突破

### 1.1 传统代码评判为何在 GPU 算子场景失灵

以 HumanEval、MBPP 为代表的传统代码评测围绕单一指标 `Pass@k` 运转，仅需在 CPU 上传入若干标量测试样例并比对返回值即可完成验收。但在 vLLM、LightLLM、Liger-Kernel、Unsloth 等工业级推理框架高度依赖的 **Triton GPU 算子**（由 `@triton.jit` GPU 内核与 Python 封装 wrapper 组成）场景下，传统评判体系遭遇三重失效：

1. **正确性不等于可用性**：一个在 GPU 上语法合法、数值精确但访存完全未合并（uncoalesced）或线程块切分失当的 Triton 内核，运行耗时可能比原生 PyTorch 慢上一个数量级，在工业界毫无部署价值。
2. **标量单测与单路径测试盲区**：Triton 算子普遍接受多维 GPU 张量（不同形状、stride、dtype、对齐边界与可选超参），且内含多条控制流分支（如因果掩码开关、是否带偏置、是否就地更新）。传统单路径快乐测试极易放过分支逻辑错误或边界掩码越界。
3. **相对加速比受制于参考解质量**：若直接拿 GitHub 人类代码作参照计算 $\text{SpeedUp} = t_{ref}/t_{gen}$，一旦某道题的人类参考实现本身写得很差，平庸的生成代码也能获得虚高的加速比；反之，若参考实现高度优化，优秀生成代码反而得分偏低。

### 1.2 双通道基准概览与核心实测格局

TritonBench 构造了互补的两条通道：**TritonBench-G**（从 GitHub >100 Stars 的 95 仓库经 LLM 过滤、人工重构补 wrapper、CodeBertScore 去重精炼的 **184 个真实算子**，81.0% 位于 `d3`–`d4` 高难档，热点集中于 Attention 20.0%、MatMul 10.9%、LayerNorm 6.5%、SoftMax 3.8%）与 **TritonBench-T**（按 The Stack v2 调用频率 45% 阈值分层抽取高频/低频 PyTorch GPU 算子各 40 个并合法组合融合而成的 **166 个 PyTorch v2.6.0 对齐算子**，难度分布平滑）。配套还构建了 8k 训练/RAG 语料（4,024 条 CodeBertScore 去重 GitHub 样本 + 4,133 条 Ninetoothed 编译器合成样本）。

在单卡 NVIDIA A100（`triton=3.1.0`, `torch>=2.5.1`）上，9 组模型（含未微调与 8k SFT 的 7B/6.7B 专有代码模型，及 GPT-4o、Claude-3.5-Sonnet、Qwen2.5-72B、DeepSeek-R1、GPT-o1）在 Zero-shot 与 BM25 One-shot 下的评测暴露出巨大能力缺口：

- **TritonBench-G**：未微调代码小模型全为 **0.00%**；前沿推理模型 **GPT-o1** 零样本/单样本 Exec Acc 仅 **14.23% / 23.91%**，**DeepSeek-R1** 为 **13.05% / 22.83%**，**Claude-3.5-Sonnet** 为 **9.79% / 19.57%**。
- **TritonBench-T**：**DeepSeek-R1** 零样本最高达 **53.01%**，One-shot 反跌至 **45.78%** 但凭借算子融合拿到 **1.91×** 最高相对加速比；**GPT-o1** 为 **32.53% / 43.37%**。

---

## 二、分层串行判分架构与性能计量协议（Judge 核心拆解）

TritonBench 的评判管线被设计为一个严格的**四级漏斗（静态相似 → 编译调用 → 多分支执行 → 硬件性能剖析）**，前一级淘汰的样本不进入后续高成本 GPU 基准测试。整体评测数据流与源码实现如下：

```text
LLM 生成代码 (.jsonl)
  │
  ├─▶ [Step 0 · 静态相似度（仅 G 通道，EVAL/evaluate_similarity.py）]
  │     CodeBLEU = 0.25·N-gram + 0.25·Weighted-N-gram + 0.25·AST-Syntax + 0.25·Dataflow
  │
  ├─▶ [Step 1 · 调用正确率（0_call_acc.py，多 GPU ProcessPoolExecutor 并行）]
  │     1) AST 抽取全部 import 与 FunctionDef（process_code）
  │     2) 拼接生成代码 + "#"*146 分隔符 + 对应黄金测试函数 test_*()
  │     3) subprocess 绑定单卡 CUDA_VISIBLE_DEVICES 执行；returncode == 0 计为 Call Pass
  │     4) 失败样本直接删除并记录 16 类编译器/运行时异常用于错误归因
  │
  ├─▶ [Step 2 · 执行正确率（1_exe_acc.py，仅针对 Call Pass 保留集）]
  │     设计语义：以 PyTorch 随机 GPU 张量覆盖全部控制流分支（≤4 分支，均值 3.6/题），
  │               将各分支结果存入 {"test_case_n": ...} 字典并与参考算子逐项核对
  │     ⚠️ 源码实查漏洞：开源版 compare_python_files 仅比较两子进程 stdout 字符串是否相等！
  │
  └─▶ [Step 3 · 性能与硬件峰值效率（perf_{G,T} + 2_efficiency.py，仅针对 Exec Pass 子集）]
        1) 逐算子运行 *_perf.py：按递增张量尺度（如 2^12 .. 2^27）扫描输入
        2) triton.testing.do_bench 测量中位执行耗时 ms（quantiles=[0.5,0.8,0.2]）
        3) HPC 专家公式计算每尺度实测吞吐 GB/s 与 TFLOPS（仅 G 通道）
        4) 汇总 SpeedUp = sum(ms_ref) / sum(ms_gen)
        5) 汇总 GPU Efficiency = max(max(GB/s)/2039, max(TFLOPS)/312) × 100%
        6) 异常门禁：G 通道剔除 eff ≥ 100% 或 SpeedUp ≥ 10×；T 通道剔除 ≥ 10× 或 ≤ 0.1×
```

### 2.1 四级判分指标的精确定义与代码级细节

1. **CodeBLEU 静态相似度（仅 G 通道）**：将 N-gram、加权 N-gram、AST 语法匹配与数据流匹配四项赋予等权 `0.25`。论文将其定位于“辅助佐证信号”——实验表 3 显示其总体趋势与执行准确率正相关，但在 SFT 模型上会出现显著高估（如 `Qwen2.5-Coder-sft` 零样本 CodeBLEU 高达 29.98，远超 GPT-o1 的 16.58，但 Exec Acc 仅 4.89% 远低于 GPT-o1 的 14.23%），证明静态文本相似绝不能替代执行验证。
2. **调用正确率（Call Accuracy，`0_call_acc.py`）**：
   - 先用 Python `ast.parse` 遍历生成代码提取所有 `Import`/`ImportFrom` 与 `FunctionDef` 节点并通过 `ast.unparse` 重组（若 AST 解析失败则退回原始文本），过滤模型输出中的自然语言解释与特殊 token（`<|im_end|>`, `<|EOT|>`）；
   - 将重组代码与金标文件 `#*146` 之后的 `test_*()` 测试段拼接写入临时 `.py` 文件，按 GPU 列表轮询分配 `CUDA_VISIBLE_DEVICES` 经 `subprocess.run` 独立运行，仅以退出码 `returncode == 0` 判定能否顺利完成 Triton JIT 编译与内核发射。
3. **多分支张量执行正确率（Execution Accuracy，`1_exe_acc.py`）**：
   - 在测试构造层面（Appendix D `Test Code Prompt`），论文明确强制三项高质量单测规约：(a) 张量必须驻留 GPU；(b) **强制覆盖算子全部控制流分支**，同时限制分支数 $\le 4$ 以控时耗（实测 G 通道均值 **3.6 个分支/算子**）；(c) 禁止随意给参数表尾部带默认值参数（尤其是 `out` 缓冲）赋值，并将每个分支的输出统一打包进 `{"test_case_1": ..., "test_case_n": ...}` 字典以便系统核验。
4. **相对加速比（SpeedUp）与硬件峰值效率（GPU Efficiency，`2_efficiency.py` + `performance_utils.py`）**：
   - **多尺度张量扫参（Input Scaling Sweep）**：如 `adam_update_triton_perf.py` 所示，每个算子的性能脚本定义了一组尺寸指数递增的张量序列（例如 $2^{12}$ 到 $2^{27}$），避免在极小张量下被核函数发射开销（kernel launch overhead）主导而得出失真的硬件性能曲线。
   - **自适应稳态计时协议（`Performance_Metrics.get_do_bench_config`）**：在生成黄金参考指标时，脚本在最大尺寸输入上迭代 $t = 1, \dots, 10$，逐步拉长 `triton.testing.do_bench` 的 `warmup = 100 * t` ms 与 `rep = 1000 * t` ms（取中位数 `return_mode="median"`，`quantiles=[0.5, 0.8, 0.2]`），持续监控相邻两轮相对变化 $\frac{|ms_t - ms_{t-1}|}{|ms_{t-1}|} < 10^{-4}$ 是否连续稳定 3 次（`max_stable_count = 3`），多数算子因此执行数十万次以压低计时抖动。值得注意的是，在 `write_file.py` 评测*生成*算子时，为控制评估总时长，代码自动将该配置替换为固定 `warmup=100, rep=1000`。
   - **双指标公式与异常熔断**：
     - 跨尺度的相对加速比并非各尺度比值的简单平均，而是**总耗时比**：
       $$\text{SpeedUp}(gen) = \frac{\sum_{s \in \mathcal{S}} t_{ref}(s)}{\sum_{s \in \mathcal{S}} t_{gen}(s)}$$
       这一聚合方式天然赋予大尺寸张量更高权重（更贴近真实算力瓶颈）。
     - **GPU Efficiency（早期屋顶线硬件利用率锚定雏形）**：由 HPC 专家为 G 通道 184 个算子逐一编写理论访存字节数（`get_gbps`）与浮点运算量（`get_tflops`）解析函数，与 NVIDIA A100 SXM4 80GB 理论峰值（显存带宽 **2039 GB/s**、FP16/BF16 Tensor Core 稠密算力 **312 TFLOPS**）作比，取全扫参尺度与带宽/算力两维中的**峰值利用率**：
       $$\text{GPU Efficiency} = \max\left(\frac{\max_{s} \text{GB/s}(s)}{2039},\ \frac{\max_{s} \text{TFLOPS}(s)}{312}\right) \times 100\%$$
     - **反常数值熔断（`2_efficiency.py`）**：G 通道若检出 `efficiency >= 100%`（违背物理上限，往往意味着空跑或公式失配）或 `SpeedUp >= 10×`，直接断言失败并剔除该样本；T 通道则剔除 `SpeedUp >= 10×` 或 `<= 0.1×` 的极端离群点。

### 2.2 基准自身参考解的质量反向体检（Benchmark Self-Audit）

TritonBench 在评测模型之前做了一项极具示范价值的**参考真值体检（§3.3）**：直接用上述 GPU Efficiency 指标给 TritonBench-G 全部 **184 个人类参考算子**打分。结果显示：

- 184 个人类参考算子的平均 GPU Efficiency 仅为 **43.0%**；
- 高达 **19.6%** 由专业 Triton 程序员编写并发布在 >100 Star GitHub 仓库里的参考算子，在 A100 上的峰值硬件利用率竟 **低于 10%**！

这一实证直接证明：在系统性能优化基准中，“人类参考实现”既非理论最优，内部质量方差也极大。若只汇报相对参考解的 `SpeedUp`，评测信号就会严重受到参考解低效噪声的扭曲；唯有引入面向物理硬件上限的绝对锚定指标（如 GPU Efficiency 或后续 [SOL-ExecBench](./sol-execbench.zh.md) 的 Speed-of-Light 屋顶线），才能建立客观可比的标尺。

### 2.3 16 类细粒度错误归因体系（Appendix C）

为诊断模型究竟卡在“不会写 DSL 语法”还是“写错 GPU 并行逻辑”，作者收集了 Call 与 Execution 阶段所有由编译器与运行时抛出的异常，归纳为 **16 种原子错误 → 4 大类别**：

| 一级错误类别 | 包含的 16 种原子错误类型 | 核心诊断指向 |
| :--- | :--- | :--- |
| **Syntax** | `SyntaxError`, `IndentationError` | 基础代码格式、截断或受检索片段拼接干扰 |
| **Attr&Type** | `AttributeError`, `TypeError`, `NotImplementedError` | Triton API 版本失配（如 `tl.*` 方法幻觉）与张量/标量类型错配 |
| **Name&Ref** | `NameError`, `KeyError`, `IndexError`, `ModuleNotFoundError`, `ImportError` | 未定义符号引用、外部私有模块导入幻觉、网格/维度越界 |
| **Run&Logc** | `ValueError`, `ZeroDivisionError`, `RuntimeError`, `RecursionError`, `AssertionError`, `CompilationError`, `ResultsError` | Triton JIT 编译语义错误、CUDA 运行时崩溃以及与参考解输出不一致（`ResultsError`） |

---

## 三、主实验结果与错误谱的深度评测解读

### 3.1 核心主表对比（TritonBench-G vs. TritonBench-T，Zero-shot / One-shot）

| 模型 | G: CodeBLEU | G: Call / Exec Acc (%) | G: SpeedUp / GPU Eff | T: Call / Exec Acc (%) | T: SpeedUp (×) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Qwen2.5-Coder (7B) | 9.19 / 14.54 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00 / 0.00 |
| DeepSeek-Coder (6.7B) | 9.38 / 14.52 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 0.00, 0.00 | 0.00, 0.00 / 1.81, 1.81 | 0.00 / 0.94 |
| Qwen2.5-Coder-sft (7B) | **29.98** / 25.96 | 4.89, 4.89 / 10.87, 10.87 | **1.56**, **51.71%** / **1.22**, **46.70%** | 17.47, 17.47 / 16.27, 15.67 | **0.98** / 0.92 |
| DeepSeek-Coder-sft (6.7B) | 25.52 / **30.34** | 9.78, 9.87\* / 11.96, 11.96 | 1.03, 47.68% / 1.11, 42.26% | 19.28, 19.28 / 18.67, 16.26 | 0.91 / 0.85 |
| GPT-4o | 9.87 / 20.67 | 10.87, 10.33 / 17.93, 16.84 | 0.97, 48.80% / 1.19, **53.33%** | 36.75, 36.75 / 32.53, 32.53 | 0.98 / 0.94 |
| Claude-3.5-Sonnet | 12.46 / 22.48 | 10.33, 9.79 / 20.11, 19.57 | 0.90, **59.31%** / **1.54**, 49.32% | 29.52, 29.52 / 37.95, 33.70 | 0.93 / 0.89 |
| Qwen2.5-72B | 14.86 / 26.25 | 11.41, 10.87 / 16.85, 16.31 | 0.96, 23.28% / 1.19, 49.40% | 30.12, 30.12 / 22.89, 16.30 | 1.07 / 0.92 |
| DeepSeek-R1 (685B) | **19.96** / 22.64 | 13.59, 13.05 / 22.83, 22.83 | **1.11**, 44.83% / 1.22, 46.70% | **53.01**, **53.01** / **45.78**, **45.78** | 1.03 / **1.91** |
| GPT-o1 | 16.58 / **29.70** | **15.22**, **14.23** / **23.91**, **23.91** | 0.92, 54.25% / 1.14, 46.37% | 32.53, 32.53 / 43.37, 43.37 | **1.21** / 1.10 |

> \*注：原表 Table 3 中 `DeepSeek-Coder-sft` 零样本 Call Acc 印为 `9.78`、Exec Acc 印为 `9.87`（疑似笔误，如实保留并标注）。

### 3.2 四项评测维度核心洞察

1. **条件性能指标的幸存者偏差（Selection Bias）完全扭曲了横向排序**：表 3 中最扎眼的现象是 `Qwen2.5-Coder-sft`（仅通过 **4.89%** 即约 9 道极简单算子）在 G 通道零样本拿到全场第一的 **1.56× SpeedUp** 与 **51.71% GPU Eff**，而通过率近 3 倍于它的 `GPT-o1`（14.23%）SpeedUp 仅 0.92×；同样地，零样本 `Claude-3.5-Sonnet` 的 GPU Eff 高达 59.31%，到 One-shot 通过题翻倍至 19.57% 后 GPU Eff 反降至 49.32%。论文 §5.2 坦承这是因为“只在各自通过的子集上求平均”，弱模型只通过了简单题从而在性能均值上占尽便宜。
2. **Call Acc 与 Exec Acc 高度贴近的双重解读**：在两通道绝大多数模型上，Call Acc 与 Exec Acc 差值不足 1 个百分点（在 G 通道 One-shot 下 GPT-o1 与 DeepSeek-R1 甚至完全相等：23.91% vs 23.91%、22.83% vs 22.83%；在 T 通道零样本下所有模型两者均完全相等）。论文将其解读为“一旦成功通过 Triton 编译和调用，极少发生数值结果失配”；但结合下文源码审计，也需要审慎核查测试断言严格度是否足够。
3. **One-shot 检索对错误谱的结构性移位（Tables 5 & 6）**：
   - 在 G 通道上，从 Zero-shot 切至 One-shot，DeepSeek-R1 的 `Run&Logc` 从 **39.34% 骤降至 21.85%**（GPT-o1 从 **23.03% 降至 11.81%**），但与此同时 `Name&Ref` 分别飙升至 **35.76%** 与 **43.06%**，`Syntax` 分别翻数倍至 **9.27%** 与 **20.83%**。
   - 在 T 通道上，跨源检索（GitHub 库检索用于 PyTorch 题）同样压低 `Run&Logc`（DeepSeek-R1：53.61% → 42.45%；GPT-o1：42.11% → 27.27%），却推高 `Name&Ref`（14.43% → 20.75%；7.52% → 22.22%），最终拉低了 DeepSeek-R1（-7.23%）、Qwen2.5-72B（-13.82%）等多数模型的总准确率。
4. **融合算子的真实速度红利**：在 T 通道上，DeepSeek-R1 One-shot 获得 **1.91×** 平均加速比，主要来自将多个顺序执行的 PyTorch 算子融合成单个 Triton kernel，直接省去中间张量往返 HBM 显存的读写开销。

---

## 四、深度判分器审计：开源脚本缺陷、安全漏洞与评测盲区

通过对 `thunlp/TritonBench` 官方仓库代码及社区 Issue 的一手审计，我们发现 TritonBench 作为该领域开创性基准，在**判分器工程严谨性与反作弊防线**上存在五个必须警惕的硬伤：

1. **开源 `1_exe_acc.py` 的空 `stdout` 假通过缺陷（已由仓库源码与 Issue #7 交叉核实）**：
   - 官方 `EVAL/eval_G/1_exe_acc.py` 与 `eval_T/1_exe_acc.py` 的核心核验函数 `compare_python_files(file1, file2)` 分别用子进程运行生成脚本与参考脚本，然后直接返回 `output1 == output2`（比较两进程的 `stdout` 文本）。
   - 然而，实际查看 `data/TritonBench_G_v1/adam_update_triton.py`、`add_example.py` 及 `data/TritonBench_T_v1/add.py` 的测试尾段可见：测试代码仅执行 `result_gold = test_*()`，**并未调用 `print()` 打印结果，且所有 `torch.randn(...)` 均未固定随机种子**！这意味着如果直接运行开源版 `1_exe_acc.py`，两个不打印任何输出的脚本会因 `"" == ""` 恒返回 `True`（甚至 `eval_T/0_call_acc.py` 第 9 行还残留硬编码路径 `py_folder = "data/TritonBench_G_v1/"`，`1_exe_acc.py` 第 93/100 行存在 `if py_files == 0:` 将列表与整数比较的 bug）。这也提醒所有复用者：论文内部跑实验的版本与开源清理上传的评测脚本之间可能存在漂移，**绝对不可盲信开源 Eval Harness 而不做单测自检**。
2. **参考算子与测试固件的 24 处内存越界与数据竞争（已由仓库 Issue #10–#15 核实）**：
   - 外部研究者用 NVIDIA Compute Sanitizer 与 Triton-Sanitizer 扫描 `data/TritonBench_G_v1` 标准测试，确认 **24 个黄金参考算子存在真实非法显存访问**（如 `token_attn_mistral.py`、`chunk_gla_fwd.py`、`layer_norm_triton.py`、`matmul_triton2.py` 等），另有多例注意力/KV Cache 测试固件因不同 batch 共用相同 `b_start_loc` / `DestLoc` 触发 GPU 并行写竞态。在未开 Sanitizer 的默认环境下，越界读写常表现为“偶发不崩溃但静默污染显存”，会直接破坏判分确定性。
3. **缺乏反作弊与反 PyTorch 回退校验**：
   - 评测器并未用静态 AST 检查或运行时 CUDA kernel trace（如 CUPTI/Nsight/PyTorch Profiler）确认被测函数确实发射了 `@triton.jit` 编译产物，而非在 wrapper 里偷梁换柱直接调用 `torch.nn.functional.*` 或 `torch.matmul`；同时 `0_call_acc.py` 仅拼接并运行代码，缺乏沙箱隔离与防篡改测试上下文的机制（对比 [KernelBench](./kernelbench.zh.md) 与 [SOL-ExecBench](./sol-execbench.zh.md) 的严格进程隔离与反作弊检验）。
4. **计时协议存在硬件环境与非对称配置漂移**：
   - `perf_G/performance_utils.py` 为参考解跑自适应收敛循环（`warmup` 最高 1000 ms，`rep` 最高 10000 ms 至相对变化 $<10^{-4}$ 连续 3 次），但 `write_file.py` 评测生成代码时硬编码改写为固定 `warmup=100, rep=1000`，形成参考解与生成解的非对称计时协议；同时未锁定 GPU 时钟频率（clock locking）、未在每次测量前清空 L2 Cache、且 `2_efficiency.py` 硬编码 A100 80GB SXM 峰值（`2039 GB/s` 与 `312 TFLOPS`），无法无缝迁移至 H100/B200 或 A100 PCIe。
5. **条件聚合指标缺乏全集对齐口径**：
   - SpeedUp 与 GPU Efficiency 仅在各模型各自通过的算子子集上取算术平均，且 `2_efficiency.py` 遇到 `eff >= 100` 或 `SpeedUp >= 10` 时直接 `continue` 跳过而非记为异常失败，使得跨模型横向性能对比缺乏统一分母。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 用“全集联合指标（如 `fast_p` / 未通过赋零）”彻底根除性能评测的幸存者偏差

- **论文锚点**：TritonBench Table 3 中，`Qwen2.5-Coder-sft`（仅通过 4.89% 简单题）在通过子集上的平均 SpeedUp（1.56×）与 GPU Efficiency（51.71%）全面反超通过率近 3 倍的 `GPT-o1`（0.92× / 54.25%），论文作者自己也明确归因于简单题幸存者偏差。
- **落地做法**：Judge 在审核或设计任何“正确性 + 性能”联合评测基准时，**严禁仅在各模型各自通过的私有子集上汇总性能均值作为主榜单指标**。必须强制执行以下三项之一或组合上报：
  1. **全集赋零聚合**：将未通过功能验证或触发异常熔断的题目性能记为 0（如全集期望效率 $\frac{1}{N}\sum_{i=1}^N \mathbb{I}[\text{pass}_i]\cdot \text{Eff}_i$），或采用 [KernelBench](./kernelbench.zh.md) 的 `fast_p`（正确且加速比 $\ge p$ 的全集占比）及 [SOL-ExecBench](./sol-execbench.zh.md) 的 SOL Score；
  2. **公共交集配对比较（Matched-Subset Comparison）**：横向对比模型 A 与 B 的优化功力时，仅在两者**共同通过的题集**上计算几何平均加速比并报告交集大小 $|S_A \cap S_B|$；
  3. **按难度分桶汇报**：将 `d1`–`d5` 的通过率与性能解耦展示，防止弱模型靠 `d1`/`d2` 拉高表观效率。
- **适用边界与避坑**：全集赋零指标在整体通过率极低（如 <5%）时容易被正确率主导、掩盖优化差异，因此最佳工程实践是**主榜看全集联合指标（防幸存者偏差），诊断表配交集几何平均（看纯优化能力）**。

### 5.2 建立“物理硬件上限锚定 + 参考解反向体检”的双重标尺

- **论文锚点**：TritonBench 借助 HPC 专家标注的 Bytes/FLOPs 公式计算 A100 理论峰值利用率（GPU Efficiency），先反查自身 184 个人类参考算子，惊人地暴露出平均利用率仅 43.0%、**19.6% 人类参考解利用率不足 10%**。
- **落地做法**：Judge 在验收任意性能优化类基准（GPU kernel、SQL 查询优化、编译器 Pass、分布式通信）时，应强制要求提交一份**“参考真值体检报告”**：
  1. 用硬件理论屋顶线（Roofline：HBM 带宽峰值与计算峰值）或工业级最优库（如 cuBLAS/cuDNN/FlashAttention）给基准自带的全部参考解评分，暴露低质参考解比例；
  2. 将主性能标尺从“相对某份参差不齐的人类代码加速比”升级为“**距离硬件物理极限（SOL / GPU Efficiency）的达成率**”；
  3. 硬件峰值参数必须从运行时设备查询（如 `torch.cuda.get_device_properties` + 校准 microbenchmark）动态读取，绝不在评测代码里硬编码单卡常数（如 `2039` / `312`）。
- **适用边界与避坑**：手写每个算子的理论 Bytes/FLOPs 解析式人力成本高且遇到动态稀疏/条件分支算子容易算偏（如 `adam_update_triton_perf.py` 中 `FLOPS = 2 * p.numel()` 仅是简化估计），在更复杂算子上应结合硬件性能计数器（NCU / Roofline Profiler）或自动访存下界推导来校核。

### 5.3 实施“判分器自检（Meta-Testing / 突变测试）”防止 Eval Harness 静默假通过

- **论文锚点**：审计官方 `EVAL/eval_{G,T}/1_exe_acc.py` 暴露出 `stdout == stdout` 空字符串恒等匹配、测试代码缺少 `print` 且随机张量未设 seed、路径硬编码写错通道等多处致命工程缺陷；社区 Sanitizer 审计又检出 24 个参考核内存越界与多例测试数据竞争。
- **落地做法**：任何 Judge 评测流水线在发布或投入自动化评测前，必须通过**四类强制自检（Harness Self-Check / Mutation Testing）**：
  1. **Gold vs. Gold 确定性自检**：固定随机种子两次运行黄金参考实现，断言输出张量在严格容差下 100% 复现且非空；
  2. **负例突变注入测试（Negative / Sabotage Tests）**：向判分器喂入五类刻意构造的坏解——(a) 空函数/直接 `pass`、(b) 返回全零/全 NaN/错形状张量、(c) 仅通过前 2 个分支但第 3 分支返回错误值、(d) 偷调 PyTorch 原生算子绕过自定义 kernel、(e) 存在越界读写的 kernel——**断言判分器对上述五类坏解的通过率必须严格为 0%**！任何能靠“不打印 `stdout`”混过的漏洞都会在 (a) 项瞬间暴露；
  3. **多分支字典数值容差校验**：在隔离进程中运行参考解与被测解（共享同一份预先生成并落盘或固定种子的输入张量），对 `test_case_1..k` 逐键验证 dtype、shape、非 NaN/Inf 及 `torch.allclose(rtol, atol)`；
  4. **Sanitizer 抽检/全检**：对通过功能验收的 GPU kernel 叠加 `compute-sanitizer` 检查非法内存访问与竞态，阻断静默显存损坏。
- **适用边界与避坑**：`compute-sanitizer` 会显著放大 GPU 运行耗时（常达 5–20×），在评测阶段应**仅在正确性验证环节于小/中尺度输入上开启**，严禁在 `do_bench` 计时环节开启。

### 5.4 构建“反作弊 + 硬件确定性计时”的硬隔离 GPU 沙箱协议

- **论文锚点**：TritonBench 暴露了参考解（自适应 `warmup/rep`）与生成解（硬编码 `100/1000`）计时不对等、未清 L2 缓存、未锁 GPU 频点、缺少防 PyTorch fallback 校验等早期基准通病；但其“多尺度递增张量扫参 + 相对变化 `<1e-4` 连续 3 次收敛检测 + 物理上限熔断（`eff >= 100%` 拒收）”是非常优秀的设计基因。
- **落地做法**：结合 TritonBench 的正向机制与缺陷教训，下一代 GPU 判分器应固化五条计时与反作弊铁律：
  1. **对称稳态计时**：参考解与被测解使用完全相同的 `do_bench` 参数与输入张量序列，并在每次测量迭代前执行 **L2 Cache 清空**（如分配大于 L2 容量的缓冲做 `zero_()`，避免小张量常驻 L2 造成虚高带宽）；
  2. **锁频与隔离**：评估机锁定 GPU 核心/显存频率防止睿频热降频，禁止多任务共享同一张 GPU 并发计时；
  3. **真实 Kernel 发射核验**：通过 AST 禁令 + 运行时 Profiler / CUDA Launch Hook 确认生成代码真实调用了编译后的目标 DSL kernel，杜绝 wrapper 内直接调用 `torch.*` 作弊；
  4. **物理越界即告警而非静默跳过**：当实测利用率超过 100% 或加速比异常飙升（如 >10×）时，必须作为高优先级**作弊/计时漏洞警报**人工复查并判失败，而不能在均值计算中悄悄 `continue` 吞掉。
- **适用边界与避坑**：对包含 `torch.compile` 或调用部分辅助张量变换的融合算子，反 PyTorch fallback 校验应允许合法的 shape/contiguous/empty 分配操作，仅阻断核心计算被宿主库直接替代，避免误杀合规实现。

### 5.5 利用“分层错误谱归因”做检索/Agent 干预的细粒度诊断

- **论文锚点**：TritonBench 通过 16 类编译/运行错误聚合为 4 大类，精准揭示了 One-shot 检索在降低 `Run&Logc` 的同时会推高 `Name&Ref` 与 `Syntax` 错误，从而解释了为何跨源 RAG 反而让 DeepSeek-R1 在 T 通道掉点 7.23%。
- **落地做法**：Judge 不应只吐出冷冰冰的 `0/1` 汇总分，而应为每次评测输出**结构化错误谱报告（Error Taxonomy Profile）**——将失败按“解析/语法层 → API/类型契约层 → 符号/依赖引用层 → 编译/运行时/数值逻辑层 → 内存安全/性能不达标层”逐级归因。在对比 Prompt 改动、RAG 策略或 Agent 反思迭代时，通过监控各层错误占比的迁移方向，可以一眼识别出“治好逻辑错却引入符号污染”的负向副作用。
- **适用边界与避坑**：仅统计首个抛出的异常容易被前置语法错误遮蔽后置逻辑问题（例如 GPT-o1 24% 语法错误会压低其表观 `Run&Logc` 占比），因此在做跨模型错误谱对比时，应以**全部题目为分母报告绝对错误率**，而非仅以“失败题目为分母”报告条件占比。

---

## 六、原始资料与溯源

- 原始收集表条目：[09-infra-benchmark.md](../../Material-Collection/09-infra-benchmark.md)（序号 2）
- 论文全文（ACL 2025 Findings）：[TritonBench: Benchmarking Large Language Model Capabilities for Generating Triton Operators (arXiv:2502.14752)](https://arxiv.org/abs/2502.14752)
- 官方代码仓库与评测脚本：[thunlp/TritonBench](https://github.com/thunlp/TritonBench)（核验脚本：`EVAL/eval_{G,T}/{0_call_acc,1_exe_acc,2_efficiency}.py`、`performance_metrics/perf_G/performance_utils.py`、`perf_G/run_bench/write_file.py`）
- 官方数据集集合：[HuggingFace TritonBench Collection](https://huggingface.co/collections/LiShangZ/tritonbench-67c0016bc8a8654cfd612a1a)
- 核验范围说明：本次精读完整核验了 arXiv HTML 全文（正文 §1–§7、Tables 1–6、Appendix A–D 全部 Prompt 与错误分类定义）、官方仓库全部核心评测与计时源码及 GitHub 公开审计 Issue（#7 `1_exe_acc.py` 空 `stdout` 缺陷与 #10–#15 内存越界/数据竞争核验报告）。
