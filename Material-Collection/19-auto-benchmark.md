# 19. Auto-Benchmark Research

See [Material-Collection/README.md](./README.md) for inclusion criteria and submission guidelines.

## Entries

| # | Benchmark / Work | Paper | Tech Blog | X / Social | Hugging Face | GitHub | Contributor | Notes |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | AutoBenchmark: benchmark creation & the role of humans (Meta RAM) | https://arxiv.org/abs/2610.38882 | https://facebookresearch.github.io/RAM/blogs/autobench/ | - | - | https://github.com/facebookresearch/RAM | 周雷竣 | 群内前期分享汇总 |
| 2 | metabench: A Sparse Benchmark of Reasoning and Knowledge in LLMs | https://arxiv.org/abs/2407.12844 | - | - | https://huggingface.co/datasets/HCAI/metabench | https://github.com/adkipnis/metabench | 周雷竣 | 群内前期分享汇总（已按 ICLR 2025 论文修正官方 HF/GitHub 链接） |
| 3 | gbench (Google DeepMind) | - | - | - | - | https://github.com/google-deepmind/gbench | 周雷竣 | 群内前期分享汇总 |
| 4 | EnvAudit: Autonomously Finding and Fixing Reward Hacks in RL Environments | https://arxiv.org/abs/2606.16062 | https://envaudit.shreshthrajan.com | https://x.com/shreshthrajan/status/2125319665081532500 | - | - | 周雷竣 | 群内前期分享汇总 |
| 5 | 大bench时代生存指南：如何从 Agent 使用轨迹造出 Terminal-Bench 级别题目 | - | - | https://x.com/JamesZhu1102/status/2126350662892138733 | - | - | 周雷竣 | 群内前期分享汇总 |
| 6 | Soft-SVeRL: Self-Verified RL with Soft Rewards (Checklist Rewards) | https://arxiv.org/abs/2605.28561 | https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27 | https://x.com/Cohere_Labs/status/2125269188172464243 | - | - | 周雷竣 | 群内前期分享汇总 |
| 7 | BenchHarness: Benchmark Everything Everywhere All at Once | https://arxiv.org/abs/2606.06462 | https://benchmarkagent.github.io/ | - | - | https://github.com/Shiyun-x/Benchmark-Agent | 周雷竣 | 群内前期分享汇总 |
| 8 | EvalOpt: Evolving Evaluators for Open-Ended Tasks with Human Feedback (Microsoft AgentOpt) | https://arxiv.org/abs/2612.02431 | https://microsoft.github.io/EvalOpt/ | - | - | https://github.com/microsoft/EvalOpt | 周雷竣 | EnvOpt 同系列姊妹篇（基于人类偏好与分歧采样自动进化 Evaluator） |
| 9 | Benchmarks' Last Exam | https://arxiv.org/abs/2611.27622 | https://benchmarks-last-exam.com/ | - | - | https://github.com/ZekkiCat/Benchmarks-Last-Exam | 周雷竣 | 对 8 个前沿基准 749 题与 767 条公开模型评测进行任务级质量审计（C1–C5 缺陷分类与独立容器隔离验证），并附 86 基准寿命/半衰期分析、SkillsBench 隐藏评分规则拆解、TBS 覆盖稀疏性与 FrontierPhysics 评审机制专题报告。 |
| 10 | TraceDance: An Automated System for Building Agent Behavior Benchmarks from Real-World Agent Deployment Traces | https://arxiv.org/abs/2609.33295 | - | - | https://huggingface.co/papers/2609.33295 | https://github.com/ZhishanQ/TraceDance | 王殿云 | ICLR 2027 在审高分（均分 3.00）；从 25.2 万条真实线上部署轨迹自动挖掘智能体失败模式，在关键决策点单步切片构建 107 个可执行行为基准。 |
| 11 | SPADE: Self-Play in Adaptive Synthetic Executable Environments | https://arxiv.org/abs/2608.19197 | - | - | - | - | 王殿云 | arXiv 2026.08；通过“特权提示后悔值（Regret）”自博弈自动编写 OpenAI Gym 可执行状态机环境与校验器，形成可解且高难的 RSI 数据飞轮。 |
| 12 | SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents | https://openreview.net/forum?id=JtQbtZVoHo | - | - | - | - | 王殿云 | ICLR 2027 在审高分（均分 3.00）；利用开源仓库代码属性图（CPG）定位待测编程智能体薄弱子图，靶向合成带单元测试验证的任务集。 |
| 13 | VerifierBench: Benchmarking the Generation of Executable Verifiers for LLM Agents | https://arxiv.org/abs/2610.28679 | https://verifierbench.github.io/ | - | https://huggingface.co/datasets/Catherine1213/VerifierBench | - | 王殿云 | arXiv 2026.10；评测“自动生成可执行判分器”可靠性的元基准（覆盖 6 大基准 222 题，揭示 19 个模型自写验证器平衡准确率仅 10.6%–62.1% 的假阴性瓶颈）。 |
| 14 | Hardening Agent Benchmarks with Adversarial Hacker-Fixer Loops | https://arxiv.org/abs/2606.08960 | - | - | - | https://github.com/few-sh/harden-v0 | - | Builder / Judge：对抗探测、修复与合法解回归闭环；同时核验错误提交得分与修补后误拒。与 EnvAudit 为不同工作。 |
| 15 | Benchmark^2: Systematic Evaluation of LLM Benchmarks | https://arxiv.org/abs/2601.03986 | - | - | - | - | - | Judge：模型区分度、跨榜一致性与反常题目诊断；模型逆序作为复核信号，不直接作为坏题标签。 |
| 16 | When AI Benchmarks Plateau: A Systematic Study of Benchmark Saturation | https://arxiv.org/abs/2602.16763 | - | - | - | - | - | Judge：研究 60 个基准的前沿分数压缩；以分差和测量噪声评估饱和，避免只看最高分。 |
| 17 | JudgeBench: A Benchmark for Evaluating LLM-based Judges | https://arxiv.org/abs/2410.12784 | - | - | - | - | - | Judge：用正误明确的困难答案对及顺序交换检验裁判；属于裁判校准，不是整榜质量认证。 |
