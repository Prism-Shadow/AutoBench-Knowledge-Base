# 5. 表格问答 Benchmark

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
| 1 | TableBench | [arXiv](https://arxiv.org/abs/2408.09174) | [项目主页与榜单](https://tablebench.github.io/) | — | [数据集](https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench) | [代码](https://github.com/TableBench/TableBench) | 潘长在 | 被阿里 [Qwen2.5-Coder 技术报告](https://arxiv.org/html/2409.12186#S7.SS6)用于表格理解评测。 |
| 2 | SpreadsheetBench 2 | [arXiv](https://arxiv.org/abs/2606.29955) | — | — | [数据集](https://huggingface.co/datasets/KAKA22/SpreadsheetBench-v2) | [代码](https://github.com/RUCKBReasoning/SpreadsheetBench-2) | 潘长在 | 被 [Kimi K3 发布评测](https://www.kimi.com/en/blog/kimi-k3)采用。 |
| 3 | TableAgent-Bench | [ICML 2026 正式论文](https://proceedings.mlr.press/v306/huang26cf.html) | — | — | — | [代码与公开样本](https://github.com/201983290498/TableAgentBench) | 潘长在 | 发表于 ICML 2026，补充多轮交互式表格问答评测。 |
| 4 | MiMoTable | [arXiv](https://arxiv.org/abs/2412.11711) | — | — | — | [代码与数据](https://github.com/jasonNLP/MiMoTable) | 潘长在 | 腾讯混元团队发布。 |
| 5 | Finch (FinWorkBench) | [ACL 2026 Findings](https://aclanthology.org/2026.findings-acl.523/) / [arXiv](https://arxiv.org/abs/2512.13168) | — | — | [数据集](https://huggingface.co/datasets/FinWorkBench/Finch) | [代码](https://github.com/FinWorkBench/Finch) | 李东芫 | Microsoft 与 Hugging Face 等联合发布（ACL 2026 Findings），用于评测 GPT-5.1 / Claude 4.5 / Gemini 3 / Qwen3 Max 等前沿模型；真实企业财务会计工作空间（Enron、世界银行、投行报表，172 个长程工作流），覆盖跨电子表格、邮件、PDF 与图表的长程企业 Agent 工作流。 |
| 6 | HiTab | [ACL 2022](https://aclanthology.org/2022.acl-long.78/) / [arXiv](https://arxiv.org/abs/2108.06712) | — | — | [数据集镜像](https://huggingface.co/datasets/kasnerz/hitab) | [代码与数据](https://github.com/microsoft/HiTab) | 李东芫 | Microsoft Research（微软亚洲研究院）与上海交大发布（ACL 2022），层级表理解高引用经典基准；政府统计报告与百科跨 28 领域（3,597 张层级表、10,672 条公开 QA），覆盖多层嵌套表头、合并单元格与数值聚合推理工作流。 |
| 7 | T²-RAGBench | [EACL 2026](https://aclanthology.org/2026.eacl-long.8/) / [arXiv](https://arxiv.org/abs/2506.12071) | — | — | [数据集](https://huggingface.co/datasets/G4KMU/t2-ragbench) | [代码](https://github.com/uhh-hcds/g4kmu-paper) | 李东芫 | 汉堡大学等发布（EACL 2026），HF 直接公开；7,318 份真实金融财报 PDF、23,088 条去上下文独立 QA 与证据标注，覆盖端到端文本 + 表格混合 RAG 召回与跨表文数值推理工作流。 |
| 8 | DABstep | [arXiv](https://arxiv.org/abs/2506.23719) | [Hugging Face 官方 Blog](https://huggingface.co/blog/dabstep) | — | [数据集](https://huggingface.co/datasets/adyen/DABstep) · [官方榜单](https://huggingface.co/spaces/adyen/DABstep) | — | 李东芫 | Hugging Face 与 Adyen 联合发布并维护官方榜单，被 Google DS-STAR 等主流 Data Agent 评测采用；真实金融支付与风控数据（CSV/JSON + Markdown 业务手册，450+ 题），覆盖非结构化业务规则文档 RAG 与多表 Python 代码沙箱多步数据分析 Agent 工作流。 |
| 9 | OTT-QA | [arXiv (ICLR 2021)](https://arxiv.org/abs/2010.10439) | [项目主页](https://ott-qa.github.io/) | — | [TARGET 语料封装版](https://huggingface.co/target-benchmark) | [代码与数据](https://github.com/wenhuchen/OTT-QA) | 李东芫 | UCSB 与 Google Research 学者发布（ICLR 2021），开放域 Table+Text RAG 高引用经典工作；百科全领域 40 万+ 表格与 500 万+ 段落开放语料，覆盖大规模候选库表级召回与跨表文多跳检索问答工作流。 |
