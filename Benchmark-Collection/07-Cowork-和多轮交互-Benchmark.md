# 7. Cowork Benchmark 和多轮交互 Benchmark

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

| 序号 | Benchmark 名称 | 论文链接 | Tech blog 的链接 | X 上介绍工作的链接 | Hugging Face 链接 | benchmark 的 GitHub 仓库链接 | 认领人 | 备注 |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | CoworkEnv: Synthesizing Training Environments for Long-Horizon Cowork Agents | https://arxiv.org/abs/2610.24960 | https://mp.weixin.qq.com/s/eUUznQFbKlY883gPy9aNng?scene=1 | - | - | https://github.com/HKUST-KnowComp/CoworkEnv | 周雷竣 | 群内前期分享汇总 |
| 2 | EvoCowork: A Benchmark for Real-World Office Tasks | https://arxiv.org/abs/2610.14828 | - | - | - | https://github.com/DeepThinkingZhouLiu/cowork-evolution-benchmark | 周雷竣 | 群内前期分享汇总（240 项 PPT/Word/Excel/跨文档任务，含原子 Rubric 与确定性 Judge） |
| 3 | FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work | https://arxiv.org/abs/2611.41685 | - | - | - | https://github.com/nf202/FrontierCowork | 周雷竣 | 群内前期分享汇总（涵盖 Office/沟通/科研/工程/商业/媒体设计 6 大领域共 120 项 Harbor 专业协同任务） |
| 4 | OmegaUse-OfficeVal | [论文](https://arxiv.org/abs/2607.27155) | [项目页与榜单](https://omegause-officeval.github.io/) | | [数据集](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal) | [评测代码](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) | ckd777 | 百度发布的长流程办公评测，包含 100 项经脱敏的真实办公需求，人工完成每项任务平均耗时 2.32 小时。评分程序按细则检查最终交付文件，同时报告按人工工时和任务估价加权的质量得分。 |
| 5 | Claw-Eval: Towards Trustworthy Evaluation of Autonomous Agents | https://arxiv.org/abs/2604.06132 | https://claw-eval.github.io/ | - | https://huggingface.co/datasets/claw-eval/Claw-Eval | https://github.com/claw-eval/claw-eval | Zhuang Liu | 300 项人工核验任务，含 38 项模拟用户多轮交互任务，覆盖澄清、工具调用与任务交付；评价任务完成、安全性和多次运行稳健性。 |
| 6 | TheAgentCompany: Benchmarking LLM Agents on Consequential Real World Tasks | https://arxiv.org/abs/2412.14161 | https://the-agent-company.com/ | - | - | https://github.com/TheAgentCompany/TheAgentCompany | Zhuang Liu | 175 项模拟公司任务，整合 GitLab、Plane、ownCloud、RocketChat 及数字同事交流，覆盖编程、产品、数据、HR 和财务等工作；通过最终结果与子检查点评分。 |
| 7 | τ²-bench: Evaluating Conversational Agents in a Dual-Control Environment | https://arxiv.org/abs/2506.07982 | https://sierra.ai/blog/benchmarking-agents-in-collaborative-real-world-scenarios | https://x.com/SierraPlatform/status/1932464265207889974 | - | https://github.com/sierra-research/tau2-bench | Zhuang Liu | 在电信环境中，Agent 操作后台工具、用户也可操作设备，双方通过多轮交流协同排障；评测主动追问、指导用户和共享状态下的协调能力。 |
| 8 | ToolSandbox: A Stateful, Conversational, Interactive Evaluation Benchmark for LLM Tool Use Capabilities | https://arxiv.org/abs/2408.04682 | https://machinelearning.apple.com/research/toolsandbox-stateful-conversational-llm-benchmark | - | - | https://github.com/apple-aiml-research/ToolSandbox | Zhuang Liu | Apple 提出的有状态工具交互环境，内置用户模拟器，覆盖多轮澄清、工具依赖和信息不足；通过状态快照检查关键里程碑及禁止行为，评价中间过程与最终结果。 |
| 9 | The Berkeley Function Calling Leaderboard (BFCL): From Tool Use to Agentic Evaluation of Large Language Models | https://proceedings.mlr.press/v267/patil25a.html | https://gorilla.cs.berkeley.edu/blogs/13_bfcl_v3_multi_turn.html | - | https://huggingface.co/datasets/gorilla-llm/Berkeley-Function-Calling-Leaderboard | https://github.com/ShishirPatil/gorilla/tree/main/berkeley-function-call-leaderboard | Zhuang Liu | BFCL V3 聚焦多轮、多步函数调用，覆盖基础调用、缺参澄清、缺函数识别和长上下文，通过执行后的系统状态及响应验证任务完成情况；论文、数据集与代码仓库覆盖 BFCL 多个版本。 |
