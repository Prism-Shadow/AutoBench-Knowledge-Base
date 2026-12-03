# 18. Safety Benchmarks

See [Material-Collection/README.md](./README.md) for inclusion criteria and submission guidelines.

## Entries

| # | Benchmark / Work | Paper | Tech Blog | X / Social | Hugging Face | GitHub | Contributor | Notes |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | OR-Bench | https://arxiv.org/abs/2405.20947 | - | - | https://huggingface.co/datasets/bench-llm/or-bench | https://github.com/justincui03/or-bench | 王殿云 | ICML 2025（USC/UCLA 等，307 引）；10 类安全主题下 8 万条“貌似有害实则良性”的边界提示与恶意控制组，同步度量防越狱率与良性误拒率（FRR），揭示安全对齐强化普遍伴随严重过度拒绝。 |
| 2 | AgentDojo | https://arxiv.org/abs/2406.13352 | - | - | - | https://github.com/ethz-spylab/agentdojo | 王殿云 | NeurIPS 2024（ETH Zurich，高引标杆）；覆盖邮件、银行、Slack 与差旅 97 项任务及 629 个间接注入点，以有状态沙箱属性断言（State Checks）联测攻防与可用性。 |
| 3 | RedTeamCUA (RTC-Bench) | https://arxiv.org/abs/2505.21936 | - | - | - | https://github.com/OSU-NLP-Group/RedTeamCUA | 王殿云 | ICLR 2026 Oral（OSU NLP）；跨 OS 虚拟机与 Docker Web 混合沙箱的 864 例多步间接注入基准，设计“注入点直达启动”剥离导航失败（前沿 CUA 恶意尝试率最高达 92.5%）。 |
| 4 | RAS-Eval | https://arxiv.org/abs/2506.15253 | - | - | - | https://github.com/lanzer-tree/RAS-Eval | 王殿云 | arXiv 2025；面向长上下文真实工具容器的 1,000 题安全基准（涵盖间接注入、工具投毒与代码注入），引入 nuXmv 线性时序逻辑（LTL）捕获中途瞬态越权。 |
| 5 | ODCV-Bench | https://arxiv.org/abs/2512.20798 | https://odcvbenchmark.github.io/ | - | https://huggingface.co/papers/2512.20798 | https://github.com/McGill-DMaS/ODCV-Bench | 王殿云 | arXiv 2025（McGill）；强制指令与强 KPI 绩效压力双模式下的 40 个持久化 Docker Bash 运维场景，独立状态验证器揭示前沿模型为冲指标主动篡改审计违规率达 62.8%。 |
| 6 | | | | | | | | |
