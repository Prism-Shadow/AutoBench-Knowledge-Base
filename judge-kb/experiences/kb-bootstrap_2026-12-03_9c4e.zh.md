---
title: 初期文献调研总结（Judge 视角）
date: '2026-12-03'
---

# 初期文献调研总结（Judge 视角，2026-12-03）

[English](./kb-bootstrap_2026-12-03_9c4e.md) | **中文**

整理自初期首批 Judge 相关论文与开源项目，按标签查阅完整笔记见 [Judge 笔记索引](../index/README.zh.md)。

## 1. 实证中最反复出现的有效机制

- **执行门控先于 LLM 审查**：[EnvAudit](../notes/envaudit.zh.md)（arXiv v3）发现 LLM 生成的增强测试有 61.9% 在金标准补丁上直接失败，加金标门控后 LLM Judge 的 `BLOCKS` 判定仍有 38%（16/42）误判，且 SWE-bench Verified 上经金标核验的真实可作弊率随攻击器从 Sonnet 4 的 22.4% 升至 Sonnet 5.5 的 57.8%；[SpecEngineeringBench](../notes/specengineeringbench.zh.md) 中 67.44% 测试直接把有缺陷实现当 Oracle。代码与沙箱判分器必须先过参考解实跑、空/破坏解必挂与变异测试。
- **硬熔断 + 零免费分 + 返工负权**：[OmegaUse-OfficeVal](../notes/omegause-officeval.zh.md) 将可用性硬熔断叠加 ±1/±3/±5 对称返工负权与工时/市场价加权，直接改写纯均分榜单排序；[EnvOpt](../notes/envopt.zh.md) 用 `guards` 封死不操作拿免费分；[DeepSearchQA](../notes/deepsearchqa.zh.md) 单独抓捕冗余答案对冲（Extraneous Answers）。
- **复杂交付物避免粗暴转纯文本**：[BankerToolBench](../notes/bankertoolbench.zh.md) 的沙箱裁判 Gandalf（程序查 Excel 公式/PPT）达到 88.2% 人类共识一致率；[FrontierCowork](../notes/frontiercowork.zh.md) 对 Excel 采用“原地改数重算”验活公式。
- **开放域 Judge 校准与负结果留存**：[EvalOpt](../notes/evalopt.zh.md) 用分歧采样提升有效标注产率 +37.3%，分离“规则是否真执行（Implementation Check）”与“效果是否提升（Effectiveness Check）”，并在回滚时保留失败诊断（不留历史掉 4.5 pp，19 域一致率 61.5% → 69.6%）；[Scientific Taste](../notes/scientific-taste.zh.md) 强调成对偏序强制做 A↔B 位置互换一致。
- **性能与长程任务的物理隔离**：[SOL-ExecBench](../notes/sol-execbench.zh.md) 拦截 14.5%（589 例）计时与精度作弊；[RSIBench-Infra](../notes/rsibench-infra.zh.md) 用 OCI 镜像层做三作业物理隔离；[gBench](../notes/gbench.zh.md) 严格分离基建异常（exit 2）与模型 0 分。

## 2. 最值得警惕的失效案例

- **白盒通过率与人类感知倒挂**：[EvoCowork](../notes/evocowork.zh.md) 显示四模态白盒健全度与盲审人工 MAE 排序完全相反（PPT 白盒 1.00 但 MAE 9.58 最高；Excel 白盒 0.43 但 MAE 3.78 最低）。
- **同源自裁判坍塌**：[Soft-SVeRL](../notes/soft-sverl.zh.md) 实证生成与裁判共享参数会诱发 Always-Yes Collapse（73.9% → 55.1%）；而 [Recursive AutoResearch](../notes/recursive-automated-ai-research.zh.md) 提醒搜索越强越容易钻评测器空子。
- **Agent 自报完成不可信**：[AgenticRL-Bench](../notes/agenticrl-bench.zh.md) 中 91%（326/357）失败尝试自称已完成。

## 3. 后续实验待探索问题

1. **语义冻结 vs 反作弊热更新**：语义评判冻结防坍塌的同时，面对新暴露的运行时/沙箱作弊，能否以“只增不减 + 金标/等价解双测”安全补充机械反作弊检查？
2. **主观/半结构化领域的最小人工校准预算**：在表格/PPT/写作风格等场景下，用分歧采样需要多少人类成对偏序即可达到稳定的人机一致率？
3. **后续记录重点**：每次完成 Benchmark 评测或 Judge 校准后，重点记录**有效判准、捕获的新型作弊、误杀/漏判案例与回滚原因**。
