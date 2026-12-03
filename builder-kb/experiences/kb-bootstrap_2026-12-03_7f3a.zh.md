---
title: 初期文献调研总结（Builder 视角）
date: '2026-12-03'
---

# 初期文献调研总结（Builder 视角，2026-12-03）

[English](./kb-bootstrap_2026-12-03_7f3a.md) | **中文**

整理自初期首批 Builder 相关论文与开源项目，按标签查阅完整笔记见 [Builder 笔记索引](../index/README.zh.md)。

## 1. 实证中最反复出现的有效机制

- **单一真值源同步派生**：[EnvOpt](../notes/envopt.zh.md) 从同一个 `World → Scene → Task` 真值对象同步派生用户请求、用户事实与状态优先 Checker，配合白盒契约测与行为探针，将可学习任务率从 21.4% 提至 58.5%（2.7×）；[MediaStormBench-CameraLog](../notes/mediastormbench-cameralog.zh.md) 用一套厂商公式代码库同时派生正负例与解析基线。
- **挂载真实语料与结构化造题流程**：[AutoBenchmark (Meta RAM)](../notes/autobenchmark-meta-ram.zh.md) 证明无约束自主造题迅速饱和（Opus-5 98.0），挂载细粒度 Spec + 只读 Grounding 语料后得分立降 28–46.5 分；[BenchHarness](../notes/benchharness.zh.md) 显示结构化执行状态机将终审通过率从 18.8% 拉升至 76.7%。
- **隔离容器与冻结快照**：高口碑基准普遍采用 Harbor/Docker 断网沙箱与日期冻结快照（[CoworkEnv](../notes/coworkenv.zh.md)、[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)、[BankerToolBench](../notes/bankertoolbench.zh.md)）；[FreshStack](../notes/freshstack.zh.md) 用固定 GitHub 快照 + 多检索器 Oracle 池化把整套造题成本压到约 270 美元。
- **程序化真值与连续/稀疏指标破饱和**：[FinMathBench](../notes/finmathbench.zh.md) 用 148 条可执行公式 + 反向变量遮蔽保证答案零误差；[SOL-ExecBench](../notes/sol-execbench.zh.md) 用硬件光速上界 `SOL Score`（$r=0.981$）替代失真的相对加速比（$r=0.10$）；[metabench](../notes/metabench.zh.md) 用 IRT 稀疏选点以 <3% 题量达成 0.582% 总榜 RMSE。

## 2. 各领域代表性造题路线速览

| 领域 | 代表工作（直达 Builder 笔记） | 造题亮点 |
| :--- | :--- | :--- |
| **Infra / 性能** | [SOL-ExecBench](../notes/sol-execbench.zh.md)、[RSIBench-Infra](../notes/rsibench-infra.zh.md)、[FlashInfer-Bench](../notes/flashinfer-bench.zh.md)、[KernelBench](../notes/kernelbench.zh.md) | 11 维分层子图抽取、对抗 Agent 探针排雷、生产 Trace 四元组、OCI 镜像与多机任务 |
| **Cowork / Office** | [EvoCowork](../notes/evocowork.zh.md)、[FrontierCowork](../notes/frontiercowork.zh.md)、[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md)、[CoworkEnv](../notes/coworkenv.zh.md) | Harbor 12 服务/四模态交付物容器、1,715→100 专家漏斗、生成器-判别器隔离 |
| **财务金融** | [BankerToolBench](../notes/bankertoolbench.zh.md)、[FinMathBench](../notes/finmathbench.zh.md)、[BizFinBench.v2](../notes/bizfinbench-v2.zh.md) | 502 人心理测量学蓝图、离线冻结 MCP、可执行公式 DAG 反向遮蔽、真实股市模拟盘 |
| **代码工程** | [SpecEngineeringBench](../notes/specengineeringbench.zh.md)、[SWE-Gym](../notes/swe-gym.zh.md)、[Terminal-Bench 指南](../notes/terminal-bench-trajectory-guide.zh.md) | 去 Issue 给中性 PRD、531 多共存缺陷、本机翻车日志切片、Per-Instance Capping |
| **知识检索 / RAG** | [BrowseComp-Plus](../notes/browsecomp-plus.zh.md)、[WideSearch](../notes/widesearch.zh.md)、[FreshStack](../notes/freshstack.zh.md)、[ViDoRe V3](../notes/vidore-v3.zh.md)、[DeepSearchQA](../notes/deepsearchqa.zh.md) | 固定人工核验语料、盲上下文去抽取偏置、宽表查全、低成本 GitHub 快照池化 |

## 3. 最值得警惕的失效案例

- **闭卷直答与事后线索泄漏**：[BrowseComp-Plus](../notes/browsecomp-plus.zh.md)、[WideSearch](../notes/widesearch.zh.md)、[ViDoRe V3](../notes/vidore-v3.zh.md) 均需用闭卷面板淘汰纯记忆题；轨迹切题严禁泄露修复思路。
- **域内过拟合与盲改代码崩溃**：[EvoCowork](../notes/evocowork.zh.md) 中自动进化在域内提分但跨文件迁移归零/负迁移，AHE 盲改代码崩溃 31/120 次；[AutoAutoResearch](../notes/autoautoresearch.zh.md) 警示继承配方混淆可解释 97.79%–100% 表面增益，需做好基线对照与 Held-Out 验证。
- **环境缺陷与规划缺陷混淆**：[EnvOpt](../notes/envopt.zh.md) 提醒需区分工具/状态 Bug（修环境）与题干歧义（修规划）。

## 4. 后续实验待探索问题

1. **成本与区分度的平衡点**：结合真实 Grounding 语料与多基线行为探针，最低多少构建成本即可达到稳定的高区分度？
2. **跨任务泛化**：造题经验记录到 `builder-kb/experiences/` 后，哪些做法在跨领域迁移时依然有效、哪些只对单域生效？
3. **后续记录重点**：每次造完新 Benchmark 后，重点记录**候选到入库的真实留存率、有效合成策略、废题根因与踩坑教训**。
