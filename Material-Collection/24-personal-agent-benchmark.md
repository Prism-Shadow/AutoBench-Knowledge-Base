# 24. Personal Agent Benchmarks

See [Material-Collection/README.md](./README.md) for inclusion criteria and submission guidelines.

## Entries

| # | Benchmark / Work | Paper | Tech Blog | X / Social | Hugging Face | GitHub | Contributor | Notes |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | Personal Agent Bench | - | [官网](https://personalagentbench.com/) · [评测方法](https://personalagentbench.com/how-the-exam-works/) | - | [评测结果数据](https://huggingface.co/datasets/personalagentbench/personal-agent-bench) | [v2 代码](https://github.com/PersonalAgentBench/Personal-Agent-Benchmark) | ckd777 | Zentor 发布的个人助理评测，覆盖订位、取消订阅和账单争议等日常委托。v1 在有状态的模拟环境中评测各产品运行时的复刻版本，统一替换为同一个模型，按环境最终状态判定任务完成，并单独记录越权、重复和时机错误等行为。v2 离线回放真实网页的录制数据。 |
| 2 | PersonalAgentEval (PAE) | - | [项目主页](https://personalagenteval.com/) · [PALE](https://personalagenteval.com/PALE/) · [榜单](https://personalagenteval.com/leaderboard/) | [X 原帖](https://x.com/XiaominLi98/status/2128574099517784571) | - | [PALE](https://github.com/MatrAIx-ai/Personal-Agents-Last-Exam) | ckd777 | MatrAIx 发布的个人智能体评测。通过连续会话、动态模拟环境和具备个人历史与偏好的模拟用户，考察记忆维护、跨应用执行、主动性与授权边界。结合环境状态检查和评分细则，报告完整解决任务的比例。PALE 是其开源基准版本。 |
