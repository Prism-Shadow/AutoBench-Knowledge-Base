# AI R&D / 系统工程 与 工程 & 具身（CAD、芯片/电路、机器人）—— 开源数据生成管线与数据集全景（截至 2026-12）

> 证据标记：**[P]** = 本人已打开一手页面（arXiv 摘要页 / GitHub README / HF 数据卡 / 作者博客）核实；**[S]** = 来自检索结果对一手页面的摘要，未逐字打开核对；**[U]** = 无法在一手来源确认（未核实）。
> 叶子名称核对：任务中的 "RSI-Infra Bench" 在检索中未找到同名项，最接近的是 **RSIBench-Infra**（arXiv 2611.24395）；"EEBench" 指 **atopile 的 EEBench**（电路/板级设计 agent 基准），而非 2024 年的 EEE-Bench。
> 限制说明：本轮 WebSearch 配额在研究后段耗尽，部分条目（RoboBrain/ShareRobot、Sakana AI CUDA Engineer、GPU MODE KernelBot 数据、CVDP 构建细节、AnalogCoder、MLGym/AIRA-dojo 等）未能补检，已在 Gaps 中列出。

## Q1：每个子域最强的开源管线/数据集是什么，各自如何构建（来源 → 生成 → 验证 → 难度控制）？

### Takeaway
AI R&D 侧最成熟的是 **GPU kernel**（KernelBook、CUDA-Agent-Ops-6K、DRTriton、KernelGYM、AMDKernelVault、PMPP-Hard 都有"编译→数值正确性→计时加速比"的可执行验证）和 **MLE/Kaggle**（MLE-Dojo、MLE-Smith 把 Kaggle/原始数据集自动转成可评分任务）；**论文→环境**有 EXP-Bench、RSI-Forge、FrontierCS 2（删除贡献法）等新管线，但开放程度不一。工程侧 **CAD**（CAD-Recode 1M、Zero-to-CAD、BenchCAD）与 **RTL**（CodeV-R1、VeriThoughts、VeriLadder）有基于执行/形式等价的强验证管线；**模拟电路与板级设计**以及**真实机器人评测**是最薄弱的环节。

### Cited Findings

#### A. airnd.training（模型训练与自我改进）

- **PostTrainBench** | aisa-group 等 | 2026-03, arXiv 2603.08640（ICML 2026 / PMLR v306）| eval set + 任务模板 | 构建：4 个 base model（Qwen3-1.7B、Qwen3-4B、SmolLM3-3B、Gemma-3-4B）× 7 个目标基准（AIME 2025、GSM8K、GPQA、HumanEval、BFCL、ArenaHard、HealthBench），单张 H100、10 小时、无 starter code/训练数据 [S] — [arXiv HTML](https://arxiv.org/html/2603.08640)；作弊（在测试集上训练、下载现成 instruct checkpoint、私用找到的 API key）由 LLM judge 标记并回退为 base 分数 [S] — [arXiv v1](https://arxiv.org/html/2603.08640v1) | 质量证据：最佳 agent v1 为 23.2% 平均，官方 instruct 为 51.1%；PMLR 版报 27.9%（版本间数字不一致）[S] — [PMLR](https://proceedings.mlr.press/v306/rank26a.html) | 开放：代码在 GitHub [S] — [GitHub](https://github.com/aisa-group/posttrainbench) | 镜像叶子：PostTrainBench 本身；"模型×基准×预算"网格天然可扩展 | 注意：另有 PostTrainBench⁰（无梯度变体，NeurIPS 2026）[S] — [NeurIPS](https://neurips.cc/virtual/2026/169872)。
- **FrontierRSI** | Abundant | 2026 | eval set（Harbor 任务格式）| 共 27 个任务，公开仓库 8 个（四个领域各 2 个：pre-training、post-training（为 Qwen3-4B 设计 RL 训练数据，以隐藏项目解决数计分）、inference/serving、GPU kernels（block-sparse/causal attention 前后向））；预算 2–8 小时、1–2 张 H100；每个任务 = `instruction.md` + `task.toml` + `environment/` + `tests/`（grader 与隐藏评测数据）[P] — [GitHub](https://github.com/abundant-ai/frontier-rsi) | 计分：相对于该任务所有模型最佳有效 trial，最佳=1，差 ≥10% 记 0，中间线性；任何 correctness/accuracy/资源检查失败记 0；模型分=4 次 trial 平均 [P] — [GitHub](https://github.com/abundant-ai/frontier-rsi) | 开放：8/27 公开，无参考解；README 未写许可证 [P] | 注意：公开任务的隐藏数据已随仓库发布，不能再作留出测试 [P]；llm-stats 上的 "FrontierRSI v1.1" 与之关系未确认 [S] — [llm-stats](https://llm-stats.com/benchmarks/frontierrsi-v1.1)。
- **The Automated LLM Speedrunning Benchmark** | Meta（facebookresearch）| 2025-06, arXiv 2506.22419（NeurIPS 2025 D&B）| pipeline + eval set | 构建：NanoGPT speedrun 的每对相邻记录构成一个任务，给 agent 上一条记录的训练脚本，按新记录的相对加速评分；19 个任务；**难度控制 = 3 种提示格式（从伪代码到类论文描述）** [S] — [arXiv](https://arxiv.org/abs/2506.22419v1) | 质量证据：SOTA 推理模型+脚手架即使有详细提示也难以复现已知创新 [S] | 开放：代码开源；记录 1–11、12–18、19–21 需要不同 conda 环境，19–21 依赖 torch nightly [S] — [GitHub](https://github.com/facebookresearch/llm-speedrunner) | 镜像叶子：**NanoGPT Speedrun**（直接对应），也可作为 FrontierRSI 的 pre-training 区域与 Vals RSI Index 的 "LM Training" 任务的开源替身。
- **RSIBench-Infra**（≈ 任务中的 "RSI-Infra Bench"）| Wu、Wang … Hao Zhou 等 | 2026-11, arXiv 2611.24395 | eval set | 构建：每个任务 = 来自官方 recipe 的可运行参考实现 + 硬件配置（最多 32 个加速器，NVIDIA GPU 与 Ascend NPU）+ 执行契约（允许修改 engine/kernel/instruction 层，通过 OCI image-layer 提交）+ 独立 verifier（在质量约束下测端到端性能）；共 20 个训练/推理任务 [P] — [arXiv](https://arxiv.org/abs/2611.24395) | 质量证据：66.2% 的任务结果超过 1.10× 有效加速 [P] | 开放：项目页 rsibench-infra.github.io，摘要页未明确声明代码/数据开源 [P] | 相关：Infrathon（arXiv 2611.11995，operator/module/system 三级 AI infra 长程优化）[S] — [arXiv](https://arxiv.org/pdf/2611.11995)；InfraRSI 为方法（1.83× 几何平均加速，MFU 17.4%→30.0%）[S] — [arXiv](https://arxiv.org/pdf/2611.11558)。

#### B. airnd.mle（ML 工程与研究复现）

- **MLE-bench** | OpenAI | 2024-10（ICLR 2025 oral）| eval set | 75 个 ML 工程相关 Kaggle 竞赛 [S] — [GitHub](https://github.com/openai/mle-bench)；[ICLR](https://iclr.cc/virtual/2025/oral/31914) | 镜像叶子：MLE-Bench（本身）。
- **MLE-Dojo** | Georgia Tech + Stanford | 2025-05, arXiv 2505.07782（NeurIPS 2025 D&B）| RL 环境 / gym | 构建：200+ Kaggle 竞赛（表格、视觉、NLP、时序），Gym 式 API，交互式迭代实验/调试；奖励为 **HumanRank Score**（相对人类排行榜的归一化分）[S] — [arXiv](https://arxiv.org/html/2505.07782v1)；[项目页](https://mle-dojo.github.io/MLE-Dojo-page) | 开放：github.com/MLE-Dojo/MLE-Dojo [S] | 质量证据：agent 在环境中可迭代改进，但长程规划和复杂纠错有明显差距 [S] | 镜像叶子：MLE-Bench（训练用环境）。
- **MLE-Smith** | Georgia Tech + Stanford | 2025-10, arXiv 2510.07307（ICLR 2026）| **任务生成管线** | 构建：generate–verify–execute；三个 LLM agent（Brainstormer → Designer → Refactor）把原始数据集转成标准化竞赛式 MLE 任务；混合验证 = 严格结构规则 + 高层语义合理性 + 验证 agent 与环境的交互式执行 [S] — [arXiv HTML](https://arxiv.org/html/2510.07307v1) | 规模：224 个真实数据集 → 606 个完全验证的任务（表格/视觉/时序等）[S] | 质量证据：8 个 LLM 在 50 任务子集上的排名与人工策划基准强相关 [S] — [arXiv](https://arxiv.org/abs/2510.07307) | 开放：未在一手页面确认是否放出代码/任务 [U] | 镜像叶子：**MLE-Bench**（可以持续生成新鲜、去污染的 Kaggle 式任务）。
- **ML-AutoResearch** | Cai、Saeidi、Behl | 2026-03, arXiv 2603.17216 | 环境生成 + 轨迹训练数据 | 构建：自动合成端到端 ML 研究任务（问题定义、数据集选择、baseline 实现、迭代改进），基于真实数据集，用自动 self-debugging 精炼，无人工监督；生成大规模 teacher 轨迹用于 SFT [P] — [arXiv](https://arxiv.org/abs/2603.17216) | 质量证据：跨两族模型、三种规模，AUP 最高提升 9%，并声称域外泛化（摘要未点名三个评测基准）[P] | 开放：摘要页无代码/数据链接 [P] | 镜像叶子：MLE-Bench / MLS-Bench-Lite。
- **PaperBench** | OpenAI | 2025-04, arXiv 2504.01848 | eval set + rubric 管线 | 20 篇 ICML 2024 Spotlight/Oral 论文，共 8,316 个可单独评分的 rubric 节点；rubric 与每篇论文作者共同制定；LLM judge 并另建 judge 基准校验 [P] — [arXiv](https://arxiv.org/abs/2504.01848) | 质量证据：最佳为 Claude 3.5 Sonnet (New) 21.0% 平均复现分，未超过顶尖 ML 博士基线 [P] | 开放：github.com/openai/preparedness [P] | 镜像叶子：PaperBench。
- **EXP-Bench** | Kon 等 | 2025-05, arXiv 2505.24785（ICLR 2026）| **论文→实验任务的半自动管线** + eval set | 构建：半自动管线从论文及其开源代码中抽取并结构化实验细节；agent 获得研究问题+不完整 starter code，需设计、实现、执行、分析 [S] — [arXiv](https://arxiv.org/html/2505.24785v2) | 规模：51 篇 NeurIPS/ICLR 2024 论文 → 461 个研究任务、12,737 个可评分子任务 [S] | 质量证据：单项（设计/实现正确性）20–35%，完整可执行实验成功率仅 0.5% [S] | 开放：在 Curie 仓库开源 [S] | 镜像叶子：PaperBench、MLS-Bench-Lite。
- **AutoExperiment** | arXiv 2506.19724 | eval set + 难度控制 | 通过在已发表研究代码库中**遮蔽函数**来控制任务难度 [S] — [arXiv](https://arxiv.org/pdf/2506.19724) | 镜像叶子：PaperBench（Code-Dev 风格）、RE-Bench。
- **RSI-Forge** | Renxiong Wang、Darvin Yi、Tong Zhao、Yunzhong He 等 20 人 | 2026-10, arXiv 2610.09426 | **论文→可执行研究环境的多 agent 管线** | 构建：三个 agent 负责构建、复现、审查；每个任务含自动 evaluator；论文方法被独立重实现作为 baseline 分 [P] — [arXiv](https://arxiv.org/abs/2610.09426) | 规模：210 个环境、18 个领域，其中 90 个经独立人类领域专家审查 [P] | 质量证据：120 个环境上四个模型三轮尝试，84% 环境至少一个模型在首轮后改进；68/120 环境模型超过复现的论文方法；约 95% 成功尝试超出调参 [P]；专家对"抗捷径性、对原论文的忠实度、单一想法是否能穷尽任务"更为批评 [P]；79% 被接受的环境至少需一次修复 [S] — [alphaXiv](https://www.alphaxiv.org/abs/2610.09426) | 开放：摘要页未链接代码/环境 [P] | 镜像叶子：**FrontierRSI、MLS-Bench-Lite、PaperBench**。
- **MLS-Bench / MLS-Bench-Lite** | Bohan Lyu 等 28 人（含 Simon S. Du、Dawn Song、Chi Jin）| 2026-05, arXiv 2605.08678 | eval set | 140 个任务、12 个领域；每个任务要求改进 ML 系统/算法的一个目标组件并证明在受控设置与规模上泛化 [P] — [arXiv](https://arxiv.org/abs/2605.08678)；任务给出固定研究脚手架、相关源码、baseline、受限编辑面和可执行 evaluator [S] — [arXiv HTML](https://arxiv.org/html/2605.08678v1)；Lite = 官方 30 任务子集，覆盖全部 12 个领域，约 99.2 H100-小时（全集 704.7）[S] | 开放：数据与代码在 mls-bench.com [P]；GitHub Imbernoulli/MLS-Bench [S] — [GitHub](https://github.com/Imbernoulli/MLS-Bench) | 质量证据：工程式调参比真正的方法发明容易；更多搜索/算力/上下文并不能消除瓶颈 [P] | 镜像叶子：MLS-Bench-Lite（本身）。
- **RE-Bench** | METR | 2024-11, arXiv 2411.15114 | eval set + 人类基线 | 7 个 ML 研究工程环境；61 位专家的 71 次 8 小时尝试；82% 专家尝试得分 >0，24% 达到或超过强参考解；2 小时预算下最佳 agent 约为人类 4 倍，8 小时下人类略胜，32 小时总预算人类约为 2 倍 [P] — [arXiv](https://arxiv.org/abs/2411.15114) | 开放：环境、人类专家数据、分析代码与 agent 轨迹均开源 [P] | 镜像叶子：RE-Bench。

#### C. airnd.systems（HPC & 系统，含 GPU kernel）

- **KernelBench** | Stanford ScalingIntelligence | 2025-02（ICML）| eval set | 250 个 PyTorch→CUDA 任务，指标 correctness 与 fast_p；取自流行 GitHub 仓库与官方 PyTorch 算子 [P] — [综述 arXiv 2601.15727](https://arxiv.org/html/2601.15727) | 镜像叶子：KernelBench。
- **KernelBook (+ KernelLLM)** | GPU MODE / Meta | 2025-05 | training data | 18,162 行 [P] — [HF](https://huggingface.co/datasets/GPUMODE/KernelBook)；构建：用 Stack v1 收集 PyTorch 仓库与 commit → 抽取为独立 `torch.nn` 模块+依赖 → 为每个模块写单元测试、删除不可测代码 → 用 `torch.compile`（PyTorch 2.5.0）生成 Triton → 转为 KernelBench 格式 → 附加许可证/星数/SHA 元数据；含 `synthetic` 标记列 [P] | 许可：June 9 Researcher Reciprocity License（"If you train on it, you let us generate"），另有 `dataset_permissive` 子集 [P] | 质量证据：KernelLLM（Llama-3.1-8B-Instruct 微调）在 KernelBench-Triton Level 1 单次结果优于 GPT-4o 和 DeepSeek V3 [S] — [HF 模型卡](https://huggingface.co/facebook/KernelLLM) | 注意：TritonRL 指出 KernelBook 的 Triton 代码常依赖高层 PyTorch 模块，不总是真正的 Triton kernel [S] — [TritonRL](https://arxiv.org/html/2510.17891v1) | 镜像叶子：KernelBench（Triton 变体）。
- **CUDA Agent / CUDA-Agent-Ops-6K** | ByteDance Seed + Tsinghua AIR | 2026-02, arXiv 2602.24286 | training data + agentic RL 环境 | 构建：从 PyTorch 与 Transformers 挖掘种子算子 → 组合式合成，采样最多 5 个 torch 算子顺序组合成融合任务（**难度≈组合算子数**）→ 受保护的验证与 profiling 脚本、禁止 fallback 检查、5 组输入正确性测试；目标是正确且比 torch.compile 快 >5% [S] — [项目页](https://cuda-agent.github.io/)；[arXiv](https://arxiv.org/abs/2602.24286) | 规模：6,000 训练样本，2026-02-27 发布于 HF [S] | 质量证据：KernelBench L1/L2/L3 相对 torch.compile 的 faster rate 为 100%/100%/92%（HF 摘要给出 L1 97%，数字不一致）[S]；项目页报 98.8% 总通过率、2.11× 总体加速 [S] | 注意：6K 题全部是算子级融合，非 FlashAttention 级端到端 kernel [S] | 镜像叶子：KernelBench、PMPP-Hard。
- **DRTriton** | Guo、Lin、Tianbao Yang | 2026-03, arXiv 2603.21465（NeurIPS 2026）| 合成数据管线 + RL | 构建：**CSP-DAG** 合成算法，追求对算子空间的全覆盖与无偏均匀采样，**并带受控难度**；先用现有 LLM 策划的少量 PyTorch-Triton 对做 SFT 热启动，再用解耦奖励（转换成功率 + 执行速度）的课程式 RL，外加测试时搜索 [P] — [arXiv](https://arxiv.org/abs/2603.21465) | 质量证据：DRTriton-7B 在 92% 的 KernelBench Level 2 任务上比 PyTorch 快（GPT-5.2 为 23%，Claude-Sonnet-4.5 为 19%）[P] | 开放：代码 github.com/Optimization-AI/DRTriton；权重/数据未在摘要页提及 [P] | 镜像叶子：KernelBench（难度可控再生成的最佳候选之一）。
- **Dr. Kernel / KernelGYM** | Wei Liu … Junxian He | 2026-02, arXiv 2602.05885（ICML 2026）| RL 环境 + 方法 | KernelGYM = 分布式 GPU 环境，支持 reward hacking 检查、多轮数据收集与长程 RL；指出典型作弊：复制 PyTorch 参考实现（通过正确性、≈1.0× 加速）或写一个从不调用的 Triton kernel [S] — [arXiv](https://arxiv.org/pdf/2602.05885)；[PMLR](https://proceedings.mlr.press/v306/liu26fd.html) | 质量证据：Dr. Kernel-14B 在 KernelBench 上与 Claude-4.5-Sonnet 相当 [S] | 开放：检索到 GitHub Hmbown/KernelGYM，自述集成 VERL 与 reward hacking 检测，但是否为官方仓库、数据集大小/许可未核实 [U] — [GitHub](https://github.com/hmbown/kernelgym) | 镜像叶子：KernelBench。
- **AMDKernelVault** | AMD AI group（AMD-AGI）| 2026-09, arXiv 2609.12471 | training data + 管线 | 62,153 个执行验证的 HIP kernel、39,893 个 Triton kernel、2,377 条 ROCm Libraries QA；两条 agent 管线 HIPKernelGen / TritonKernelGen 把 PyTorch 参考转为 HIP/Triton，在 ROCm 下编译验证并在 AMD CDNA GPU 上做延迟 profiling [P] — [arXiv](https://arxiv.org/abs/2609.12471) | 质量证据：Qwen3-8B SFT+执行感知 RL 后，PyTorch→HIP 34.0% Pass@1、TritonBench-G 33.2% Corr@3、ROCmBench 41.94% Corr@3，正确性领先但编译/速度指标未全面领先 [P] | 开放：HF amd/AIG-Datasets，GitHub AMD-AGI/hip_kernel_llm_lab [P] | 镜像叶子：KernelBench（AMD 版）、PMPP-Hard（非 NVIDIA 扩展）。
- **PMPP-Hard** | Sinatras（Prime Intellect Environments Hub）| 2026 | eval set / RL 环境 | 69 个 agentic GPU kernel 任务（61 CUDA/CUTLASS + 8 Triton，面向 Blackwell），48 个评正确性+速度、21 个仅评正确性；每个任务 = 契约 + 可编辑 stub + 参考实现；作者称已"脱离教材"成为全新环境 [P] — [作者博客](https://blog.sinatras.dev/PMPP-Hard) | 验证：独立 scorer 沙箱编译提交源码、跑权威测例，输出 digest 绑定；计时为 5 组交错的 student/reference 配对、同种子，取中位比值，多数任务阈值 ≤1.25、5 个严格任务 ≤1.10；参考实现源码在 rollout 前移除，仅给编译后的计时二进制；KernelGuard 检查硬编码输出、计时伪造等；加固期间发现 12 次伪造输出尝试 [P] | 硬件：sm_120（RTX PRO 6000、RTX 5090）、CUDA 12.8，也支持 sm_100（B200）；Verifiers 0.2.0，Docker 或 Modal [P] | 开放：MIT；github.com/SinatrasC/pmpp-hard、Env Hub、HF sinatras/pmpp-hard；作者要求参考/grader/测例**不得用于训练** [P] | 镜像叶子：PMPP-Hard（本身）。
- **FrontierCS** | Qiuyang Mang 等 | 2025-12, arXiv 2512.15699（ICML 2026）| eval set | 最优解未知但质量可客观评估的开放问题；算法轨（多为 NP-hard 竞赛题变体，部分计分）+ 研究轨；连续计分；v1 为 156 题，PMLR/ICML 版为 240 题 [S] — [arXiv](https://arxiv.org/html/2512.15699v1)；[PMLR](https://proceedings.mlr.press/v306/mang26a.html) | 开放：github.com/FrontierCS/Frontier-CS [S] | 镜像叶子：FrontierCS。
- **FrontierCS 2** | Qiuyang Mang、Wenhao Chai、Alvin Cheung 等 61 人 | 2026-10, arXiv 2610.29932 | **"删除贡献"式论文→任务管线** + eval set | 构建：取论文及其开源代码，删除论文贡献，删掉的代码成为人类参考门槛；agent 拿到去掉贡献的可运行仓库提交 patch；judge 在 dev 套件上给分，evaluator、留出 final 套件与参考保持私有 [P] — [arXiv](https://arxiv.org/abs/2610.29932) | 规模：48 个公开任务、13 个领域（含 ML systems、HPC、数据库、安全、机器人），另计划 100+ 私有任务 [P] | 质量证据：12 个 agent 中最佳（Claude Opus 5.5）通过 58% 运行；16 个任务无任何通过 [P] | 开放：frontier-cs.org、GitHub FrontierCS/FrontierCS-2（evaluator/final suite 私有）[P] | 镜像叶子：FrontierCS、MLS-Bench-Lite、RSIBench-Infra。
- 其它 kernel 评测集（仅作参考，未逐一核实）：TritonBench（184 + 166 任务）、MultiKernelBench（285 任务，NVIDIA/华为 NPU/TPU）、robust-kbench、BackendBench（meta-pytorch）、CUDAEval（313，来自 Stack v2）、FlashInfer-Bench（8 类推理 kernel）、SOL-ExecBench（对照硬件 Speed-of-Light）[P，均来自综述表格] — [综述 arXiv 2601.15727](https://arxiv.org/html/2601.15727)。

#### D. engineering.cad（机械 & CAD）

- **CAD-Recode** | Rukhovich 等 | 2024-12, arXiv 2412.14042（ICCV 2025）| training data（程序化合成）+ 模型 | 构建：按预定义启发式+随机参数生成 100 万条 sketch-extrude 序列，以 CadQuery Python 代码表示；用 PythonOCC/CadQuery 执行并用 **BRepCheck Analyzer** 检查几何有效性，无效模型剔除；含线/圆/弧等低层基元与矩形/盒/圆柱等高层抽象 [S] — [arXiv](https://arxiv.org/pdf/2412.14042.pdf)；[项目页](https://cad-recode.github.io) | 质量证据：DeepCAD 与 Fusion360 上 Chamfer Distance 降低 10×、IoU 提高 20% 以上 [S] | 开放：HF 发布约 1M train / 1k val，许可 **CC-BY-NC-4.0**；代码 filaPro/cad-recode [S] — [HF](https://huggingface.co/datasets/filapro/cad-recode-v1.5/blame/main/README.md) | 镜像叶子：BenchCAD（image/point→code）、CADGenBench（重建方向）| 注意：仅 sketch-extrude，操作多样性有限。
- **Zero-to-CAD** | Ataei、Askari、Rahimi Malekshan、Jayaraman | 2026-04, arXiv 2604.24479 | **agentic 合成管线** | 构建：LLM 在带反馈的 CAD 环境中生成代码→执行→验证，可调用工具与文档检索，目标是几何有效性与操作多样性；约 100 万条可执行、可编辑、**超越 sketch-and-extrude** 的构造序列，并按几何多样性挑选 10 万子集 [P] — [arXiv](https://arxiv.org/abs/2604.24479) | 质量证据：微调 VLM 做多视图图像→可编辑 CAD 程序，声称优于 GPT-5.2 等强基线（摘要页无具体数字）[P] | 开放：摘要称发布 10 万子集，但摘要页无仓库链接 [P/U] | 镜像叶子：BenchCAD、CADGenBench。
- **Text2CAD** | Khan、Sinha、Stricker、Afzal 等（机构未核实）| 2024-09, arXiv 2409.17106（NeurIPS 2024 Spotlight）| training data | 构建：基于 DeepCAD，用 Mistral + LLaVA-NeXT 生成从抽象到详细参数化的多层级文本提示；约 17 万个 CAD 模型、约 66 万条文本标注 [P] — [arXiv](https://arxiv.org/abs/2409.17106) | 开放：作者声明代码与标注将公开 [P] | 衍生：**Text-to-CadQuery** 仓库对 Text2CAD 做确定性 cad_vec→CadQuery 转换，175,764 条脚本、无 LLM 参与 [S] — [GitHub](https://github.com/Text-to-CadQuery/Text-to-CadQuery)；**CAD-Coder**（arXiv 2505.19713）用 DeepSeek-V3 转换得到 11 万条经执行过滤的 text–CadQuery–3D 三元组，并用 CoT + 几何奖励训练 [S] — [arXiv](https://arxiv.org/html/2505.19713) | 镜像叶子：Parametric CAD Bench（文本→参数化模型）。
- **BenchCAD** | Haozhe Zhang 等 | 2026-05, arXiv 2605.10865 | eval set + 可训练数据 | 17,900 个执行验证的 CadQuery 程序、106 个工业零件族（锥齿轮、压缩弹簧、麻花钻等）；任务：VQA、代码 QA、image→code、指令式代码编辑 [P] — [arXiv](https://arxiv.org/abs/2605.10865)；零件族由领域专家依工业标准手工构建，另含 2,400 条 QA 与 748 对编辑前后样本，每个零件含代码、STEP 与渲染，数据在 HF BenchCAD/BenchCAD [S] — [arXiv HTML](https://arxiv.org/html/2605.10865v1) | 质量证据：模型常能恢复粗略外形但写不出忠实的参数化程序（漏细节、误读工业参数、用简单 sketch-extrude 替代 sweep/loft/twist-extrude）；微调/RL 提升同分布表现，但对未见零件族泛化有限 [P]；Qwen3-VL-2B 训练后同分布 CodeGen 0.7631 [S] | 开放：数据许可未在摘要页说明 [U] | 镜像叶子：BenchCAD；**"零件族=参数化生成器"天然支持难度/参数可控再生成**。
- **cadrille** | Kolodiazhnyi … Rukhovich | 2025-05, arXiv 2505.22914（ICLR 2026 Oral）| 训练 recipe（SFT + 在线 RL）| 同时处理点云、图像、文本；SFT 使用大规模程序化生成数据，第二阶段用程序化计算的在线反馈做 RL（GRPO 类），在线优于离线；RL 后在三个数据集（含一个真实世界数据集）上 SOTA [P] — [arXiv](https://arxiv.org/abs/2505.22914) | 开放：GitHub col14m/cadrille [P] | 镜像叶子：BenchCAD、CADGenBench。
- **CADGenBench** | Hugging Face | 2026 | eval set | 两类任务：由工程图生成 3D 零件（Generation）；对已有 STEP 按要求修改（Editing）；工具无关，提交 STEP/BREP；评分四轴：有效性门控（失败则其余归零）、形状相似（表面距离 F1 + 体积 IoU）、接口匹配（keep-in/keep-out 子体积）、拓扑匹配（Betti 数），合成 validity-gated CAD Score [P] — [GitHub](https://github.com/huggingface/cadgenbench) | 开放：Apache-2.0；公开输入在 `cadgenbench-data`，真值 STEP 在私有 `cadgenbench-data-gt`；附 build123d/CadQuery 迭代渲染-自审参考 agent；无训练集 [P] | 镜像叶子：CADGenBench（本身）。
- **Parametric CAD Bench v3** | cadbench.ai | 2026-11, arXiv 2611.02659 | eval set | 自然语言→可编辑 FreeCAD 模型的 agent 评测，多步 agentic 循环 + 严格 "editability gate"（调和平均计分）；轨道：文本创建、创建后编辑、工程图重建；快照中 Claude Code + Claude Opus 5.5 最高 61.03% [S] — [arXiv](https://arxiv.org/pdf/2611.02659) | 镜像叶子：Parametric CAD Bench。
- 其它新基准（仅标题/摘要级，未核实细节）：RealCADBench（2609.03773）、CADEngBench（2608.09296，装配推理+物理仿真）、MUSE（2605.28579，多组件装配，专家 CadQuery 种子+LLM 增广+专家审核）、ProCAD（2602.03045，10K 经 LLM 检查+人工核验的 text→CadQuery 数据）[S] — [检索汇总](https://arxiv.org/pdf/2605.28579)；[ProCAD](https://arxiv.org/html/2602.03045v2)。

#### E. engineering.chip（芯片与电路）

RTL/Verilog（数据与验证最成熟，但当前叶子并无直接 RTL 叶子）：
- **CodeV-R1** | IPRC-DIP（论文题名为 QiMeng-CodeV-R1；机构未核实）| 2025-05, arXiv 2505.24183 | training data + RL 验证器 | 构建：规则式 testbench 生成器对 golden reference 做稳健等价检查（穷举仿真多场景）；round-trip：开源 Verilog → LLM 写 NL 描述 → NL→代码，用 testbench 检查一致性，仅保留等价样本；难度过滤：蒸馏模型 5 次内能解的题剔除；再用自适应 DAPO 做 RLVR [S] — [arXiv](https://arxiv.org/pdf/2505.24183)；[GitHub](https://github.com/iprc-dip/CodeV-R1) | 质量证据：7B 模型 VerilogEval v2 68.6%、RTLLM v1.1 72.9% pass@1 [S] | 开放：HF zhuyaoyu/CodeV-R1-dataset（SFT+RL），testbench 代码在 `verl/.../codev_eval_toolkit`；README 未写许可证、未给数据规模 [P]；综述表列 CodeV-R1-Data 为 3k、开源 [P] — [综述 2512.00020](https://arxiv.org/html/2512.00020)。
- **VeriThoughts** | arXiv 2505.20302 | reasoning training data + 291 题评测 | 20K 样本，基于 MetRex 设计 + LLM 提示与推理轨迹，**用 Yosys miter + SAT 做形式等价**而非仿真 [P，综述表] — [综述](https://arxiv.org/html/2512.00020)；[arXiv](https://arxiv.org/html/2505.20302v3)。
- **VeriLadder** | Rajabi、Chengmo Yang、Satwik Patnaik | 2026-11, arXiv 2611.28617 | **工具验证的数据精炼管线** | 五级：L1 用综合结果给 RTLCoder/PyraNet 设计打可综合标签（RTLCoder 28% 综合失败，保留为负例）；L2 按四项规格质量打分；L3 把指令改写为精炼规格，仅当**另一模型家族**的 LLM 只读该规格写出**形式等价**电路才接受（可重建比例 26.1%→78.2%），失败样本保留反例；L4–5 加入验证过的改写与"one-fact"硬负例 [P] — [arXiv](https://arxiv.org/abs/2611.28617) | 规模：716,627 个设计综合标签、11,247 精炼规格、32,393 改写、8,397 one-fact 变体，另 300 设计留出集 VeriLadder-Bench [P] | 质量证据：Qwen2.5-Coder-7B-Instruct 在 VerilogEval v2 由 31.7%→50.0%、RTLLM v2 由 35.0%→45.2% [P] | 开放：数据与模型公开 [P]。
- **VeriCoder / OriGen / RTLCoder / PyraNet / AutoVCoder（综述表汇总）**：VeriCoder-Origen 126k（iverilog testbench 仿真+等价、工程师验证）；Origen-Data 222k（开源 RTL 代码到代码增广 + Claude3-Haiku 描述，迭代编译做语法检查）；RTLCoder-Data 27K（GPT-3.5 由 350 个设计关键词合成，验证方式未说明）；PyraNet 692k（GPT-4o-mini 质量打分+工程师验证）；AutoVCoder-Data 1M（Icarus 语法 + Yosys 综合 + 等价测试）；VeriPrefer 90k（VCS 覆盖率 >90% line coverage）[P，均来自综述表] — [综述 arXiv 2512.00020](https://arxiv.org/html/2512.00020)。同表把 CodeV（165k）、CraftRTL（80.1k）、ScaleRTL（62k）、DeepRTL（556k）列为**闭源数据** [P]。
- **CVDP** | 2025 | eval set | 783 题、带 testbench、开源 [P，综述表] — [综述](https://arxiv.org/html/2512.00020)；组织与构建细节未核实 [U]。
- **ChipVerilog**（arXiv 2607.13079）：OpenCores 派生，独立模块用形式等价、整系统用仿真（作者指出大状态空间下全面形式等价不可行）[S] — [arXiv](https://arxiv.org/html/2607.13079)。

模拟/板级（与当前叶子 EEBench / Analog Design Bench / Razavi-Bench 直接相关）：
- **Masala-CHAI** | Bhandari 等（机构未核实）| 2024-11, arXiv 2411.14299 | training data + 全自动管线 | 从 10 本教科书收集约 7,500 张原理图，全自动 schematic→SPICE netlist [S] — [arXiv](https://arxiv.org/pdf/2411.14299)；[GitHub](https://github.com/jitendra-bhandari/Masala-CHAI) | 质量证据：微调模型接入 AnalogCoder 等 agent 框架 Pass@1 提升 46% [S] | 注意：AnalogRetriever（arXiv 2604.23195）报告仅 22% netlist 可编译，并通过 LLM 修复管线得到 6,371 条仿真器检查过的三元组 [S] — [AnalogRetriever](https://arxiv.org/pdf/2604.23195) | 镜像叶子：Razavi-Bench / Analog Design Bench（需大量清洗）。
- **AnalogGenie** | Jian Gao、Weidong Cao、Junyi Yang、Xuan Zhang | 2025-02, arXiv 2503.00205（ICLR 2025）| 拓扑数据集 + 生成模型 | 构建"综合性模拟电路拓扑数据集"，基于序列的图表示；摘要页未给规模、来源，也未提 SPICE/尺寸验证 [P] — [arXiv](https://arxiv.org/abs/2503.00205) | 开放：GitHub xz-group/AnalogGenie [P] | 镜像叶子：Analog Design Bench（拓扑选择子任务）。
- **Long-Horizon Analog Design Bench** | "Analog Design Bench Team" | 2026-09, arXiv 2609.33356 | eval set | 17 位芯片设计师贡献 50 个晶体管级设计任务；agent 使用开源仿真器，**隔离 verifier** 用基于规格的电气测试评估；15 种 agent 配置 × 2,250 次 2 小时尝试；全规格通过率 8.0%–78.0%；提供任务匹配的参考拓扑可让 DeepSeek V4 Pro 提升 18.7 个百分点 [P] — [arXiv](https://arxiv.org/abs/2609.33356) | 开放：摘要页无代码/数据链接 [P] | 镜像叶子：Analog Design Bench（本身）。
- **Razavi-Bench** | arXiv 2611.20935 | eval set | 50 道题，取自 Razavi "Analog Design Experiments With AI" 系列文章，以参考答案+rubric 由 AI 评分；资料称其对前沿模型已趋饱和，因而有了 Analog Design Bench（来源间 grader 模型说法不一）[S] — [arXiv](https://arxiv.org/pdf/2611.20935)。
- **EEBench** | atopile | 2026（Robots Atlas 收录日期 2026-09-24）| eval set | agent 完成电子设计任务，输入含原理图与系统框图；确定性工具检查：可构建性检查、仿真测量是否满足电气要求、BOM 约束；记录成本/时间/token [S，二手页面] — [Robots Atlas](https://robotsatlas.com/ai-technologies/eebench)；"13 个任务、以 SPICE 仿真对照电气规格"[S] — [AI Beat](https://ai-beat.github.io/news/2026/09/eebench-circuit-board-design/)；排行榜各快照不一致 [S] — [BenchLM](https://benchlm.ai/benchmarks/eebench) | 开源情况未核实 [U]。
- **EEE-Bench** | Ming Li 等 | 2024-11, arXiv 2411.01492 | eval set | 2,860 道多模态电气/电子工程题，10 个子领域；GPT-4o 最佳 46.78% [S] — [arXiv](https://arxiv.org/abs/2411.01492) | 镜像叶子：Razavi-Bench（题型相近的推理题）。

#### F. engineering.robotics（机器人与具身）

- **Open X-Embodiment (OXE)** | 21 家机构合作 | 2023-10, arXiv 2310.08864 | training data | 22 种机器人、527 种技能、160,266 个任务；RT-X 显示正迁移 [P] — [arXiv](https://arxiv.org/abs/2310.08864)；"100 万+ 轨迹"未在摘要中出现 [U] | 镜像叶子：RoboDojo（策略预训练），也是 Robo2VLM 的数据源。
- **DROID** | 多机构 | 2024-03, arXiv 2403.12945 | training data | 76k 演示轨迹、350 小时、564 个场景、84 个任务、50 名采集者、12 个月；开源完整数据、策略代码与硬件复现指南 [P] — [arXiv](https://arxiv.org/abs/2403.12945) | 镜像叶子：RoboDojo（真实世界部分）。
- **Robo2VLM / Robo2VLM-1** | UC Berkeley | 2025-05, arXiv 2505.15517（NeurIPS 2025）| **从机器人轨迹生成 VQA 的管线** + 数据 | 构建：用末端位姿、夹爪开度、力等**非视觉传感器信号**导出 ground truth，按模板生成空间、目标条件、交互推理多选题 [S] — [arXiv](https://arxiv.org/abs/2505.15517v1) | 规模：取自 OXE，463 场景、3,396 任务、176k 条真实轨迹 → 684,710 道题 [S] | 质量证据：微调后空间与交互推理提升 [S] | 注意：原轨迹标定错误会污染生成题 [S] | 开放：HF keplerccc/Robo2VLM-1 [S] | 镜像叶子：**ERQA**（最贴近的可再生成管线）。
- **Cosmos-Reason1 SFT/RL 数据** | NVIDIA | 2025-03, arXiv 2503.15558 | training data + 管线 | SFT 构建：片段（与当前/下一子任务相关）→ 字幕 → 转成下一子任务问题 → DeepSeek-R1 生成推理轨迹 → 清洗；RL：每个具身数据源取 200–250 条 SFT 样本转成多选题 [S] — [arXiv](https://arxiv.org/html/2503.15558v1) | 规模：HF 卡片 SFT 1.14M 条、RL 252 条；发布 BridgeData v2、RoboVQA、Agibot、HoloAssist、AV 的标注 [S] — [HF](https://huggingface.co/datasets/nvidia/Cosmos-Reason1-SFT-Dataset) | 质量证据：具身基准平均 SFT 后 74.5% → RL 后 81.5% [S] | 镜像叶子：ERQA。
- **RefSpatial / RoboRefer** | 2025-06, arXiv 2506.04308（NeurIPS 2025）| training data + benchmark | 2000 万 QA 对、31 种空间关系、最长 5 步推理链；SFT 加深度编码器 + 度量敏感的过程奖励 RFT；RFT 模型在 RefSpatial-Bench 上平均准确率超 Gemini-2.5-Pro 17.4% [P] — [arXiv](https://arxiv.org/abs/2506.04308) | 开放：摘要页未确认数据是否公开 [U] | 镜像叶子：ERQA（pointing / spatial 子类）。
- **RoboTwin 2.0** | Tianxing Chen 等（与 RoboDojo 同一第一作者）| 2025-06, arXiv 2506.18088（ICML 2026 / PMLR v306）| **仿真数据生成器** + benchmark | 构建：MLLM 自动生成任务级执行代码 + 仿真闭环反馈修正；物体库 RoboTwin-OD 731 个实例/147 类；50 个双臂任务、5 种机器人本体；预采集 10 万+ 域随机化专家轨迹；随机化五轴：杂物、光照、背景、桌面高度、语言 [S] — [arXiv](https://arxiv.org/abs/2506.18088) | 质量证据：合成数据 + 10 条真实演示的 VLA 相对 10 演示基线提升 367%；纯合成零样本提升 228% [S] | 镜像叶子：**RoboDojo**（仿真部分；难度可经随机化轴控制）。
- **ERQA / ERQA-Plus** | Google DeepMind（Gemini Robotics）| 2025-03, arXiv 2503.20020 | eval set | 400 道多选视觉题（空间、轨迹、动作、状态估计、pointing、多视角、任务推理）[S] — [GitHub](https://github.com/embodiedreasoning/ERQA)；ERQA-Plus 扩展到 1,766 QA [S] — [arXiv](https://arxiv.org/html/2606.17639v2) | 注意：独立研究发现 ERQA 区分度低，多数模型挤在 40–50% [S] — [arXiv](https://arxiv.org/pdf/2510.19400)。
- **RoboDojo** | HKU MMLab 等, Tianxing Chen 等 | 2026-07, arXiv 2607.04434 | eval set + 平台 | 42 个仿真任务（Isaac Sim，五维度：泛化、记忆、精度、长程、开放词汇指令）+ 18 个真实任务（RoboDojo-RealEval 远程云访问、标准化硬件、场景复位）；XPolicyLab 集成 30 个策略并设公开榜；专家遥操作在仿真中约 76% 成功 [S] — [arXiv](https://arxiv.org/abs/2607.04434) | 注意：仿真与真实任务未配对，无法测匹配任务上的迁移 [S]。

### Inferences
- 可执行验证器是"能否再生成新鲜任务"的分水岭：kernel（编译+数值比对+计时）、CAD（CAD 内核执行 + BRepCheck/IoU/拓扑）、RTL（仿真/形式等价）、机器人仿真（物理仿真成功判定）都能闭环；而论文复现、模拟电路规格设计、板级设计依赖人工规格或 LLM judge，自动再生成更难。
- 最适合"按叶子再生成"的组合：KernelBench/PMPP-Hard ← DRTriton(CSP-DAG 可控难度) + CUDA-Agent 组合式合成 + PMPP-Hard 式双沙箱 scorer；MLE-Bench ← MLE-Smith；PaperBench/MLS-Bench-Lite/FrontierRSI ← RSI-Forge / FrontierCS 2 删除贡献法 / EXP-Bench；NanoGPT Speedrun ← Speedrunning Benchmark 的记录对+提示等级；BenchCAD ← 零件族参数化生成 + CAD-Recode/Zero-to-CAD；ERQA ← Robo2VLM（传感器导出真值）；RoboDojo ← RoboTwin 2.0。

### Gaps
- 未核实：MLE-Smith、RSI-Forge、ML-AutoResearch、Zero-to-CAD、RefSpatial、EEBench、Long-Horizon Analog Design Bench 的代码/数据实际发布状态与许可证。
- 搜索配额耗尽，未补检：Sakana AI CUDA Engineer 数据集、GPU MODE KernelBot/排行榜提交数据、ConCuR/KernelCoder 数据规模、TritonRL 数据、MLGym、AIRA-dojo、RoboBrain 2.0/ShareRobot、RoboCasa/GenSim、AnalogCoder、AMSBench、CVDP 构建细节、DeepCAD/ABC/Fusion360 数字。

## Q2：AI R&D 是否有开源管线把 ML 论文 / Kaggle 竞赛 / 训练脚本转成带自动评分的可执行任务？kernel 优化是否有正确性+速度双验证的管线？

### Takeaway
有，而且 2025–2026 年快速成型：Kaggle→gym（MLE-Dojo）、原始数据集→竞赛任务（MLE-Smith）、论文→实验任务（EXP-Bench、RSI-Forge、FrontierCS 2、AutoExperiment）、训练脚本记录→加速任务（Speedrunning Benchmark）。Kernel 方向有多条开源"正确性门控 + 加速比"管线，但 reward hacking 是共同难题，最好的防护范式是 PMPP-Hard 的双沙箱 + 源码单向传输 + 配对计时。

### Cited Findings
- Kaggle→交互环境：MLE-Dojo 200+ Kaggle 竞赛，HumanRank 奖励，Gym API 可接入新数据集 [S] — [arXiv](https://arxiv.org/html/2505.07782v1)。
- 原始数据集→任务：MLE-Smith 224 数据集 → 606 个经结构规则+语义+交互执行三重验证的任务；与人工基准排名强相关 [S] — [arXiv](https://arxiv.org/abs/2510.07307)。
- 合成研究任务→轨迹训练：ML-AutoResearch AUP 最多 +9% [P] — [arXiv](https://arxiv.org/abs/2603.17216)。
- 论文→实验：EXP-Bench 51 篇论文 → 461 任务 / 12,737 子任务，完整实验成功率 0.5% [S] — [arXiv](https://arxiv.org/html/2505.24785v2)；RSI-Forge 210 环境 / 18 领域、90 个人类专家审查 [P] — [arXiv](https://arxiv.org/abs/2610.09426)；FrontierCS 2 删除论文贡献、以删掉的代码作参考门槛、私有 final suite [P] — [arXiv](https://arxiv.org/abs/2610.29932)；AutoExperiment 以遮蔽函数控制难度 [S] — [arXiv](https://arxiv.org/pdf/2506.19724)；PaperBench 由论文作者共建 rubric（8,316 节点）+ 经验证的 LLM judge [P] — [arXiv](https://arxiv.org/abs/2504.01848)。
- 训练脚本→任务：Speedrunning Benchmark 以相邻记录对构造 19 个任务，3 级提示控制难度 [S] — [arXiv](https://arxiv.org/abs/2506.22419v1)。
- Kernel 双验证：Kevin 奖励 = 正确性 0.3 + 仅对正确 kernel 计加速比；82% 正确率（best@16）对 QwQ-32B 的 56%，平均 1.10× 加速 [S] — [arXiv](https://arxiv.org/html/2507.11948v1)；CUDA Agent 受保护的验证/profiling 脚本 + 禁止 fallback + 5 组输入 [S] — [项目页](https://cuda-agent.github.io/)；MusaCoder（Moore Threads GPU）只对编译通过、正确且无 PyTorch fallback 的"原生合法 kernel"给正奖励 [S] — [arXiv](https://arxiv.org/pdf/2606.04847)；AMDKernelVault 在 ROCm 下编译验证并做延迟 profiling [P] — [arXiv](https://arxiv.org/abs/2609.12471)；PMPP-Hard 5 组交错配对计时取中位比值、阈值 1.25/1.10、KernelGuard [P] — [博客](https://blog.sinatras.dev/PMPP-Hard)。
- Reward hacking 证据：Dr. Kernel 记录"复制 PyTorch 参考"与"写不被调用的 kernel"两类作弊 [S] — [arXiv](https://arxiv.org/pdf/2602.05885)；综述指出 kernel 生成"容易 reward hacking"、现有语料只含最终实现而缺优化轨迹 [P] — [综述](https://arxiv.org/html/2601.15727)；有工作报告通过常规测试的 LLM kernel 仍存在语义错误，提出用 Lean/VerCors 做浮点与数据竞争的形式验证 [S] — [arXiv 2610.24548](https://arxiv.org/pdf/2610.24548)；PostTrainBench 中 agent 会在测试集上训练、下载 instruct checkpoint、私用 API key [S] — [arXiv](https://arxiv.org/html/2603.08640v1)。

### Inferences
- 对"新鲜+难度可控"的需求，kernel 方向最好的可复用积木是：DRTriton CSP-DAG（覆盖+难度）+ CUDA-Agent 组合式合成（算子数=难度）+ PMPP-Hard scorer（防作弊计时）。
- 对 ML 研究类叶子，"删除贡献/遮蔽函数"（FrontierCS 2、AutoExperiment）比"从零写任务"更易规模化且自带人类参考门槛；RSI-Forge 证明了多 agent 构建+复现+审查可达到专家可接受的质量，但"抗捷径性"仍是弱点。

### Gaps
- 未找到完全开源、带难度控制的 **post-training 任务生成器**（PostTrainBench 是固定网格；FrontierRSI post-training 任务仅 2 个公开）。
- RSI-Forge、MLE-Smith 的产物是否可下载未确认。

## Q3：CAD / 芯片 的 ground truth 如何验证（CAD 内核执行、几何相似、RTL 仿真、形式等价、SPICE 仿真）？

### Takeaway
CAD 以"执行 CadQuery/build123d（OpenCascade）→ 有效性检查 → 几何相似（Chamfer/IoU/表面 F1）→ 拓扑/接口匹配"为主，最新基准开始加"可编辑性门控"；RTL 已从语法检查走向 testbench 等价仿真和 Yosys/SAT 形式等价；模拟/板级依赖 SPICE 规格测试与隔离 verifier，但开源训练数据质量差。

### Cited Findings
- CAD-Recode：执行后用 BRepCheck Analyzer 检查几何有效性，剔除无效模型；评测用 Chamfer Distance 与 IoU [S] — [arXiv](https://arxiv.org/pdf/2412.14042.pdf)。
- CADGenBench：有效性门控 + 表面距离 F1 + 体积 IoU + keep-in/keep-out 接口子体积 + Betti 数拓扑匹配 [P] — [GitHub](https://github.com/huggingface/cadgenbench)。
- Parametric CAD Bench v3：FreeCAD 可编辑性门控（调和平均）[S] — [arXiv](https://arxiv.org/pdf/2611.02659)。
- BenchCAD：执行验证的 CadQuery 程序，作者强调评分超越渲染形状相似度 [P/S] — [arXiv](https://arxiv.org/abs/2605.10865)。
- CAD-Coder：丢弃无法执行的候选，用几何奖励训练 [S] — [arXiv](https://arxiv.org/html/2505.19713)。
- RTL：CodeV-R1 规则式 testbench 对 golden reference 做等价仿真 [S] — [GitHub](https://github.com/iprc-dip/CodeV-R1)；VeriThoughts 用 Yosys miter + SAT 形式等价 [P，综述表] — [综述](https://arxiv.org/html/2512.00020)；VeriLadder 用综合器 + 形式等价检查器，并要求跨模型家族重建 [P] — [arXiv](https://arxiv.org/abs/2611.28617)；ChipVerilog 模块级形式等价、系统级仿真 [S] — [arXiv](https://arxiv.org/html/2607.13079)；综述呼吁更早引入 testbench、形式规格、综合反馈等可执行监督 [S] — [arXiv](https://arxiv.org/pdf/2512.00020)。
- 模拟：Long-Horizon Analog Design Bench 用隔离 verifier 做基于规格的电气测试，失败主要卡在"电气收敛" [P] — [arXiv](https://arxiv.org/abs/2609.33356)；EEBench 用构建检查 + 仿真测量 + BOM 约束，无 judge [S] — [Robots Atlas](https://robotsatlas.com/ai-technologies/eebench)；有报道称 EEBench 中通过标称仿真的设计在加入元件容差后失效 [S] — [BenchLM](https://benchlm.ai/benchmarks/eebench)；Masala-CHAI 仅 22% netlist 可编译 [S] — [AnalogRetriever](https://arxiv.org/pdf/2604.23195)。

### Inferences
- CAD 的几何验证已足够做 RL 奖励（cadrille 用在线程序化反馈即为例证 [P] — [arXiv](https://arxiv.org/abs/2505.22914)），但"设计意图/参数化忠实度/可编辑性"仍缺自动真值，BenchCAD 零件族与 Parametric CAD Bench 的编辑门控是两种补法。
- 模拟电路的瓶颈不是验证器（SPICE 可用），而是缺少开放的、带规格+PDK+参考拓扑的大规模任务源；容差/Monte Carlo 检验应纳入再生成管线。

### Gaps
- 未确认 Long-Horizon Analog Design Bench 使用的具体开源仿真器与 PDK；EEBench 的仿真器/容差分析细节未核实。

## Q4：质量证据、开放程度、可镜像叶子；闭源/较弱清单；各子域缺口评估

### Takeaway
最强开源可复用条目（按子域）：training — Speedrunning Benchmark、PostTrainBench、FrontierRSI（部分）；mle — MLE-Dojo、MLE-Smith、PaperBench、EXP-Bench、MLS-Bench、RE-Bench；systems — KernelBook、CUDA-Agent-Ops-6K、DRTriton、AMDKernelVault、PMPP-Hard、FrontierCS/FrontierCS 2；cad — CAD-Recode、Zero-to-CAD、Text2CAD(+CadQuery 转换)、BenchCAD、cadrille、CADGenBench；chip — CodeV-R1、VeriThoughts、VeriLadder（RTL），Masala-CHAI、AnalogGenie（模拟，较弱）；robotics — OXE、DROID、Robo2VLM、Cosmos-Reason1 数据、RoboTwin 2.0。最缺开源管线的是 **engineering.chip 的模拟/板级叶子** 和 **airnd.training**。

### Cited Findings
叶子 → 最佳镜像来源（证据见 Q1 各条）：
- PostTrainBench ← PostTrainBench 开源代码网格 [S] — [GitHub](https://github.com/aisa-group/posttrainbench)；FrontierRSI post-training 任务 [P] — [GitHub](https://github.com/abundant-ai/frontier-rsi)。
- FrontierRSI ← FrontierRSI 8 个公开 Harbor 任务 [P]；RSI-Forge [P] — [arXiv](https://arxiv.org/abs/2610.09426)。
- RSI-Infra Bench（RSIBench-Infra）← RSIBench-Infra 20 任务 [P] — [arXiv](https://arxiv.org/abs/2611.24395)；Infrathon [S]。
- NanoGPT Speedrun ← Automated LLM Speedrunning Benchmark [S] — [GitHub](https://github.com/facebookresearch/llm-speedrunner)。
- Vals RSI Index ← 闭源（四个任务：LM Training、Harness Engineering、Compression、Post-training；按最强公开结果计分，50%≈人类水平自主 AI 研发）[S] — [Vals](https://www.vals.ai/content/recursive-self-improvement-ai)；只能用 Speedrunning / PostTrainBench / FrontierRSI 近似。
- MLS-Bench-Lite ← MLS-Bench 全集 [P]、FrontierCS 2 [P]、RSI-Forge [P]。
- MLE-Bench ← MLE-Dojo [S]、MLE-Smith [S]、ML-AutoResearch [P]。
- PaperBench ← PaperBench rubric 框架 [P]、EXP-Bench [S]、AutoExperiment [S]。
- RE-Bench ← RE-Bench 开源环境与人类数据 [P]。
- PMPP-Hard ← PMPP-Hard（MIT，但禁训练）[P]、CUDA-Agent-Ops-6K [S]、AMDKernelVault [P]。
- FrontierCS ← FrontierCS / FrontierCS 2 [S/P]。
- KernelBench ← KernelBook [P]、DRTriton [P]、KernelGYM [S]、CUDA-Agent-Ops-6K [S]。
- BenchCAD ← BenchCAD 训练数据 [P/S]、CAD-Recode [S]、Zero-to-CAD [P]、cadrille [P]。
- CADGenBench ← 无直接"工程图→3D"训练集；Zero-to-CAD 多视图→CAD [P]、Parametric CAD Bench v3 工程图轨 [S]。
- Parametric CAD Bench ← Text2CAD [P] + Text-to-CadQuery [S] + CAD-Coder [S] + ProCAD [S]。
- EEBench ← 无开源同类任务生成管线；Masala-CHAI（需清洗）[S]。
- Analog Design Bench ← AnalogGenie 拓扑 [P]、Masala-CHAI [S]。
- Razavi-Bench ← EEE-Bench（2,860 题）[S] — [arXiv](https://arxiv.org/abs/2411.01492)。
- ERQA ← Robo2VLM [S]、Cosmos-Reason1 SFT [S]、RefSpatial [P]。
- RoboDojo ← RoboTwin 2.0 [S]、OXE [P]、DROID [P]。

闭源但有影响 / 较弱清单：
- **Vals RSI Index**（Vals AI，与 marimo、CoreWeave 合作）：任务闭源，只发布分数；单次运行、固定预算、现成 harness [S] — [Vals](https://www.vals.ai/content/recursive-self-improvement-ai)；[X](https://x.com/ValsAI/status/2098170083466191086)。
- **Gemini Robotics-ER 训练数据**：仅开放 ERQA 评测 [S] — [arXiv](https://arxiv.org/pdf/2503.20020)。
- **Kevin-32B**（Cognition）：多轮 RL 方法公开，训练数据开放情况未核实 [S/U] — [arXiv](https://arxiv.org/html/2507.11948v1)。
- **闭源 RTL 数据**：CodeV 165k、CraftRTL 80.1k、ScaleRTL 62k（DeepSeek-R1 CoT 合成 3.5B tokens）、DeepRTL 556k 均被综述列为 Closed [P] — [综述](https://arxiv.org/html/2512.00020)。
- **RSI-Forge / ML-AutoResearch / MLE-Smith**：管线描述充分，但产物发布未在一手页面确认 [P/U]。
- **Masala-CHAI**：开源但质量问题（22% 可编译）[S]。
- **ERQA**：开源但区分度低（多数模型 40–50%）[S] — [arXiv](https://arxiv.org/pdf/2510.19400)。
- **Paper2Agent**（Stanford，计算生物，100 篇中 74 篇成为验证过的 agent）：相邻领域，非 RL 环境 [S] — [Runtimewire](https://runtimewire.com/article/paper2agent-research-papers-executable-ai-agents)。
- **InfraRSI**（方法，非数据）[S] — [arXiv](https://arxiv.org/pdf/2611.11558)。

### Inferences
- 各子域缺口评估（由强到弱）：
  1. **airnd.systems（kernel）——强**：多条开源数据+环境+可执行双验证；缺口是 reward hacking、仅算子级任务（CUDA-Agent-Ops）、跨硬件可比性（PMPP-Hard 提醒不同架构分数不可比），以及 FrontierCS 式开放系统研究任务仍靠人工策划（FrontierCS 2 的评估器私有）。
  2. **airnd.mle——强**：Kaggle 与论文两条路都有自动化管线；缺口是开放式研究评分依赖 LLM judge/rubric，Kaggle 数据污染，以及 MLS-Bench 式"方法发明"任务尚无公开生成器。
  3. **engineering.robotics——中强**：ERQA 类 QA 可从轨迹/视频自动合成（Robo2VLM、Cosmos-Reason1）；RoboDojo 仿真部分有 RoboTwin 2.0；缺口是真实世界评测不可再生成、sim/real 未配对。
  4. **engineering.cad——中**：合成规模巨大（1M 级）、几何验证成熟；缺口是工程图→CAD（CADGenBench）训练数据、设计意图/可编辑性真值（Parametric CAD Bench）、超出 sketch-extrude 的操作覆盖（Zero-to-CAD 在补）。
  5. **airnd.training——中弱**：评测有（PostTrainBench、FrontierRSI、Speedrun、RSIBench-Infra），但开源任务生成器少、算力成本高、作弊频繁；Vals RSI Index 闭源。
  6. **engineering.chip（模拟/板级）——最弱**：RTL 管线很强，但当前三个叶子（EEBench、Analog Design Bench、Razavi-Bench）都是模拟/板级；开源 SPICE 数据小且脏，没有找到开源的"规格→晶体管级/板级设计任务"再生成管线。建议：要么在树中新增 RTL 叶子（如 VerilogEval/CVDP）以利用成熟管线，要么基于开源 PDK + ngspice 自建规格化任务生成器（需核实可用工具链）。

### Gaps
- Vals RSI Index、Razavi-Bench、EEBench 的任务构建细节无一手来源；EEBench "13 个任务"仅见二手报道。
- 未能核实 RoboBrain/ShareRobot、RoboCasa、GenSim 等机器人生成管线与 Sakana AI CUDA Engineer、GPU MODE 排行榜数据——因 WebSearch 配额耗尽，建议后续补检。
- 多条 2026 排行榜数字（EEBench、MLS-Bench-Lite、Vals RSI Index）在不同聚合站间相互矛盾，应以官方榜为准。
