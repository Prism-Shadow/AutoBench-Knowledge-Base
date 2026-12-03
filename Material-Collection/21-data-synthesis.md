# 21. Data & Environment Synthesis

See [Material-Collection/README.md](./README.md) for inclusion criteria and submission guidelines.

## Entries

| # | Benchmark / Work | Paper | Tech Blog | X / Social | Hugging Face | GitHub | Contributor | Notes |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents | https://arxiv.org/abs/2610.24960 | https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1 | - | - | https://github.com/HKUST-KnowComp/CoworkEnv | 周雷竣 | 群内前期分享汇总 |
| 2 | 什么是好的数据 Taste? (Allen @ DatumWell) | - | - | https://x.com/allen_datumwell/status/2123813175644782633 | - | - | 周雷竣 | 群内前期分享汇总 |
| 3 | Agent 环境合成收敛为 Recipe + Runtime 环境合成讨论 | - | https://xhslink.cn/o/1NiK7fJbNnM | - | - | - | 周雷竣 | 群内前期分享汇总（该小红书短链当前返回 HTTP 404，原文暂不可在线访问） |
| 4 | SWE-Gym: Training Software Engineering Agents and Verifiers with SWE-Gym | https://arxiv.org/abs/2412.21139 | - | - | https://huggingface.co/SWE-Gym | https://github.com/SWE-Gym/SWE-Gym | 周雷竣 | 群内前期分享汇总（ICML 2025） |
| 5 | EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training (Microsoft AgentOpt) | https://arxiv.org/abs/2611.41901 | https://microsoft.github.io/EnvOpt/ / https://www.xiaohongshu.com/explore/6b0fd7c50000000020037a40 | - | https://huggingface.co/papers/2611.41901 | https://github.com/microsoft/EnvOpt | 周雷竣 | 群内前期分享汇总（围绕可追踪目标与探针闭环合成可执行训练环境） |
| 6 | NeMo Data Designer: An Extensible Framework for Multimodal Synthetic Data Generation | https://arxiv.org/abs/2609.17699 | https://docs.nvidia.com/nemo/datadesigner/ | - | https://huggingface.co/datasets/nvidia/Nemotron-Personas-USA | https://github.com/NVIDIA-NeMo/DataDesigner / https://github.com/NVIDIA-NeMo/SDG-PGMs | 林润 | NVIDIA 多模态合成数据框架；论文报告发表于 2026 年。可下载的 Nemotron-Personas-USA 含 100 万条合成人物数据（CC BY 4.0）；Data Designer 与配套 SDG-PGMs 生成代码均为 Apache-2.0。 |
| 7 | Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning | https://arxiv.org/abs/2602.10090 | - | - | https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K | https://github.com/Snowflake-Labs/agent-world-model | 林润 | Snowflake AI Research 与 UNC Chapel Hill；ICML 2026。公开 1,000 个可执行、数据库驱动的合成 Agent 环境（CC BY 4.0），仓库含场景、任务、数据库与验证代码；代码仓库未声明许可证，故仅能确认代码可访问，不能据此断言代码许可。 |
| 8 | AIMO-2 Winning Solution: Building State-of-the-Art Mathematical Reasoning Models with OpenMathReasoning dataset | https://arxiv.org/abs/2504.16891 | - | - | https://huggingface.co/datasets/nvidia/OpenMathReasoning | https://github.com/NVIDIA-NeMo/Skills | 林润 | NVIDIA NeMo 团队的 AIMO-2 获奖方案。公开数据含 3.2M 条长推理、1.7M 条工具集成推理及 566K 条 GenSelect 样本；数据集为 CC BY 4.0，NeMo Skills 代码为 Apache-2.0。 |
| 9 | OpenThoughts: Data Recipes for Reasoning Models (OpenThoughts3) | https://arxiv.org/abs/2506.04178 | - | - | https://huggingface.co/datasets/open-thoughts/OpenThoughts3-1.2M | https://github.com/open-thoughts/open-thoughts | 林润 | Bespoke Labs 与 DataComp 社区合作；发布 1.2M 条数学、代码和科学推理数据，并以 1,000 多组受控实验研究数据构造配方。数据集与代码仓库均为 Apache-2.0。 |
| 10 | SWE-smith: Scaling Data for Software Engineering Agents | https://arxiv.org/abs/2504.21798 | https://swesmith.com/ | - | https://huggingface.co/datasets/SWE-bench/SWE-smith | https://github.com/SWE-bench/SWE-smith | 林润 | SWE-bench / SWE-agent 相关团队；NeurIPS 2025 Datasets & Benchmarks Spotlight。代码可从仓库获取，HF 发布可执行软件工程合成任务数据；论文报告覆盖 128 个 Python 仓库、约 50K 任务，代码与数据标注为 MIT。 |
