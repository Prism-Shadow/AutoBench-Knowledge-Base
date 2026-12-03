# 15. Math / Physics Benchmark

- **数量要求**：2 – 5 篇
- **截止时间**：12月3日
- **提交方式**：通过提交 PR 的方式合到本仓库来进行提交
- **Benchmark 的质量和论文要求**（满足其一即可）：
  - 高引用、高影响力
  - 知名团队、大厂发布的 benchmark
  - LLM tech report 里常用的评测 benchmark
- **提交内容**（以下至少有一项）：
  1. 论文链接
  2. Tech blog 的链接
  3. X 上介绍工作的链接
  4. Hugging Face 链接
  5. benchmark 的 GitHub 仓库链接

## 提交列表

| 序号  | Benchmark 名称          | 论文链接                                           | Tech blog 的链接                                                                                     | X 上介绍工作的链接 | Hugging Face 链接                                                           | benchmark 的 GitHub 仓库链接                                                                              | 认领人 | 备注                                                                           |
| :-: | :-------------------- | :--------------------------------------------- | :------------------------------------------------------------------------------------------------ | :--------- | :------------------------------------------------------------------------ | :--------------------------------------------------------------------------------------------------- | :-: | :--------------------------------------------------------------------------- |
|  1  | IMO-Bench             | [论文](https://arxiv.org/abs/2511.01846)         | [项目页](https://imobench.github.io/)                                                                | -          | -                                                                         | [题库与评分代码](https://github.com/google-deepmind/superhuman/tree/main/imobench)                          | ussumer | Google DeepMind 于 2025 年公开，用于评估 Gemini Deep Think 的奥赛数学能力。400 道短答题检查最终答案，60 道证明题按 IMO 的 0–7 分制评分，另有 1,000 份人工批改样本评估评分器。LeanProofBench 提供 60 道题的 Lean 4 形式化版本。[项目与榜单](https://imobench.github.io/) · **引用** [41](https://openalex.org/W4416440274)（论文） · **810 Star**（superhuman 共用仓库） |
|  2  | FrontierMath（含 Erdős） | [论文](https://arxiv.org/abs/2411.04872)         | [项目页](https://epoch.ai/frontiermath) · [Erdős 赛道](https://epoch.ai/benchmarks/frontiermath-erdos) | -          | -                                                                         | -                                                                                                    | ussumer | Epoch AI 于 2024 年联合数学家发布。Tiers 1–4 用原创题和可自动验证的答案评估高等数学推理，仅公开部分样题。Erdős 赛道另收录 68 道开放问题，以 Lean 4 检查提交的证明，成绩与分层题库分别报告。[Tier 4 榜单](https://epoch.ai/benchmarks/frontiermath-tier-4) · [Erdős 榜单](https://epoch.ai/benchmarks/frontiermath-erdos) · **引用** [433](https://openalex.org/W4404397121)（原版论文） |
|  3  | MathArena             | [论文](https://arxiv.org/abs/2505.23281)         | [赛事与榜单](https://matharena.ai/)                                                                    | -          | [赛事数据集](https://huggingface.co/collections/MathArena/matharena-benchmark) | [评测代码](https://github.com/eth-sri/matharena)                                                         | ussumer | 苏黎世联邦理工学院 SRI Lab 于 2025 年推出。平台在比赛结束后用新题评测，按赛事和年份公布模型输出与成绩。AIME 等短答题核对最终答案，USAMO 等证明题按解答步骤给分，可查看具体失分位置。[赛事榜单](https://matharena.ai/) · [USAMO 模型解答](https://huggingface.co/datasets/MathArena/usamo_2025_outputs) · **引用** [358](https://openalex.org/W4416610439)（论文） · **300 Star** |
|  4  | CritPt v2             | [基准论文](https://arxiv.org/abs/2509.26574)       | [项目页](https://critpt.com/)                                                                        | -          | [数据集](https://huggingface.co/datasets/CritPt-Benchmark/CritPt)            | [评测代码](https://github.com/CritPt-Benchmark/CritPt)                                                   | ussumer | 50 余位物理研究者于 2025 年推出原版，覆盖 12 个现代物理领域。模型解答研究级计算题，隐藏评分服务检验数值、符号表达式或 Python 函数。2026 年 v2 修订了 70 道测试题中的 47 道，Artificial Analysis 单列新版成绩。[v2 榜单](https://artificialanalysis.ai/evaluations/critpt-v2) · **引用** [44](https://openalex.org/W4415339886)（原版论文） · **100 Star** |
|  5  | SeePhys / SeePhys Pro | [SeePhys 论文](https://arxiv.org/abs/2505.19099) | [项目页](https://seephys.github.io/)                                                                 | -          | [数据集](https://huggingface.co/datasets/SeePhys/SeePhys)                    | [SeePhys](https://github.com/AI4Phys/SeePhys) · [SeePhys Pro](https://github.com/AI4Phys/SeePhy-Pro) | ussumer | AI4Phys 团队于 2025 年公开。2,000 道开放式物理题覆盖 7 个领域，约四分之三需要从图中读取几何关系、实验设置或曲线信息才能作答。SeePhys Pro 用模态切换和仅文本训练对照，检验模型能否利用图中信息。[作者项目页](https://seephys.github.io/) · [Pro 实验](https://github.com/AI4Phys/SeePhy-Pro) · **引用** [64](https://openalex.org/W4416045912)（原版论文） · **54 Star**（原版仓库） |
