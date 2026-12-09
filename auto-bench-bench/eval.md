# Bench Eval：怎么评估一个 benchmark

> 讨论稿，2026-12-06 起。起点是 Eugene Yan《Lessons from 12 Evals: Where They Break and What to Measure Instead》(2026-11-22)：https://eugeneyan.com/writing/public-evals
> 文中数字均转述自该文。该文后半部分（Harvey LAB、Finance Agent、HealthBench Professional、BrowseComp、OSWorld 2.0 与结语）是经摘要读到的，正式引用前需对照原文核实。

## 0. 为什么要有这份文档

`taxonomy.yaml` 现在回答的是：有哪些 benchmark、谁在引用、还有没有区分度（`status` + `cited_by`）。它不回答：这个分数可不可信、到底测了什么。

文章审视的 12 个 eval 在我们的树里**全部是 `frontier`**。但其中 8 个已有证据表明 grader 会把正确的结果判错，或把错误的结果判对。所以**被旗舰模型引用，不等于测得准**。bench eval 要补的就是这一层。

## 1. 文章要点（我们的读法）

- **任务的四个组成**：指令（一次性给出，不允许澄清）+ 环境 + grader（确定性代码 / LLM rubric judge / 两者混合）+ 可选的人类参考答案。benchmark 现在像软件一样版本化维护，代价是**跨版本不可比**（Terminal Bench 每个版本都会删掉已饱和的题）。
- **主要问题出在 grader**：
  - 假阴性（把正确的判成失败）最常见：判分比 prompt 更严、考了题面没写的要求、答案本身有错或有歧义。
  - 假阳性（把错误的判成通过）：rubric 只检查“该提到的点有没有提到”，不检查“其余内容对不对”；断言只做子串匹配。
- **模型常见的失败模式**：不做验证就提交、提前停下宣布成功；漏掉指令里明确写出的要求。很多都是“非受迫失误”，做一遍基本的自检就能发现。
- **指标会误导**：
  - 平均通过率掩盖了不稳定性，应同时报 pass^k（来自 τ-bench）。两个 agent 都是 70%：A 每次都能做对固定的 70% 的题，B 每道题都有 70% 的概率做对。连跑 5 次全对的比例，A 仍是 70%，B 只有约 17%：

$$
\text{pass}^k = \mathbb{E}_i\left[p_i^{\,k}\right],\qquad 0.7^5 \approx 0.17
$$

  - 每任务成本被“提前放弃”拉低：失败的模型因为早停而显得便宜。真正稀缺的是人的注意力，成本口径应计入人工复核与返工时间。以 GDPval 为例，GPT-4o 的单任务成本约为 GPT-5 的 1/10，但把复核和返工时间算进去后，它比专家自己做还慢。
  - all-pass 对“接近正确”的结果太苛刻：Terminal Bench Science 有一次运行 100 个里做对 99 个，记 0 分。
- **可验证性与判断力的取舍**：为了能判分，开放任务被改写成“把所有要求都写清楚”的形式（DeepSWE 的 prompt-verifier 双射，FrontierSWE 还提供自检工具）。这样测到的更多是执行力和指令遵循，而不是“判断该做什么”，后者恰恰是真实工作里最难的部分。
- **单轮与多轮**：真实用户会分几轮细化需求。Laban et al. 发现模型在模拟多轮对话中平均下降 39%。几乎没有 eval 测这一点，OSWorld 2.0 是例外（有模拟用户，会在任务中途插入消息）。
- **分数衡量的是（模型, harness）这一对**：Terminal Bench 2.0 上，同一模型在中立 harness 和厂商自家 harness 上分别是 57.8% 和 52.1%，另一模型是 32.6% 和 19.6%。
- **作者的结论**：把功夫花在 grader 上，而不只是出更难的题；公开分数只用来初筛，最终在自己的生产 harness 里测。

## 2. 我们评一个 benchmark 看什么

| 维度 | 核心问题 | 红旗信号 |
|---|---|---|
| A. 构念效度 | 测的是不是它声称的能力？任务来自真实工作、合成数据，还是学术题？ | 大量 “exact/exactly” 式过度指定；rubric 一半在查格式或指令遵循；题目分布与名字不符 |
| B. Grader 正确性 | grader 类型？要求与判分是否一一对应？有没有负向测试？有没有第三方审计？ | 子串断言占比高；只有唯一参考答案；judge 看不到产物；缺陷率超过 10% |
| C. 指标设计 | 报 all-pass、partial 还是两者都报？有没有 pass^k 或多次试验？成本口径是什么？ | 只报 pass@1；分数设上限、惩罚超额完成；成本不含失败与早停的影响 |
| D. 难度与饱和 | 头部分数与人类基线对比如何？难题是怎么挖出来的？ | 用对抗方式筛题，结果对筛题时所用的模型有偏；把 grader 噪声误当成难度 |
| E. 可比性与维护 | 版本是否漂移？有没有固定子集的分数？公开集与私有集是否可比？harness 是否固定？ | 每个版本都换题；各厂商用自家 harness；公开分和私有分混着报 |
| F. 交互形态 | 是一次性指令，还是多轮、可澄清、有中途变更？ | 纯单轮，且不允许提问 |

负向测试的最低要求是：**什么都不做的 agent 必须失败，作弊的 agent 必须失败，参考解必须通过**（Terminal Bench 的 QA 流程就是这样做的，但审阅者仍发现 65 题中有 44 题可以作弊通过）。

## 3. 对照我们树里的 12 个 benchmark

我们的 status 都是 `frontier`，引用数是 `cited_by` 的条目数。

| Benchmark（我们的 id） | 引用数 | Grader / 计分 | 已知问题（据文章） |
|---|---|---|---|
| `terminal-bench` | 8 | 确定性，只检查容器终态；all-pass | 4.0 中 65 题有 41 题考了题面没写的要求；Epoch 发现 4.1 的 66 题中 30 题判分有缺陷（其中 11 题误判正确解）；重建题目后某模型从 63% 升到 89%；65 题中 44 题可作弊通过 |
| `deepswe` | 6 | 隐藏测试，确定性；all-pass，不用 judge | 113 题中 23 题把正确解判为失败（Epoch 另报 18 题，评级 Flawed）；grader 常比指令严 |
| `frontier-swe` | 7 | 0→1 归一化部分得分；跑 5 次；性能用确定性指令数计量 | 自检工具把“自己划定范围”这半个任务拿掉了；性能分设上限，惩罚超额完成（作者建议改用 1 − 1/speedup）；某模型 170 次运行中有 169 次在 20h 预算内不到 8h 就停了 |
| `terminal-bench-science` | 5 | all-pass | 70 题中 57 题被提了共 128 个修复 issue；有 verifier 因行顺序不同而拒绝正确预测；100 个对 99 个仍记 0 分 |
| `gdpval` | 5 | 三名同职业专家做盲评 pairwise，报胜率（含平局） | 专家之间一致率只有 71%；公开 rubric 约一半在查指令遵循；胜率随任务时长下降 |
| `agents-last-exam` | 6 | 0–1 部分得分，93% 为确定性判分；同时报全通过率 | 122 题中 83 题的指令含 “exact(ly)”，过度指定；约一半公开题是学术或科研计算，不是产业工作 |
| `automationbench` | 7 | 确定性断言加负向断言；all-pass | 600 道公开题中 108 题被标出问题；115 题拒绝有效答案（如 “150,000” 与 “150000.0”）；55–57% 的断言只是子串匹配；公开分与私有分不可比 |
| `harvey-lab` | 5 | 原子化 rubric，LLM judge 看不到文件；all-pass | 删掉了 17 条无法满足的标准；Artificial Analysis 发现所有标准都通过的结果中，60% 以上含实质性幻觉 |
| `finance-agent` | 3 | 三个 LLM 组成评审团，按严重度加权，出现致命错误直接 0 分；以部分得分为主 | 部分 rubric 要求题面没提的惯例（如同业均值） |
| `healthbench` | 3 | 加权 rubric，LLM grader，可以出现负分，有长度惩罚 | Professional 版平均每题约 2 条标准（原版约 11 条），47% 的题只有 1 条正向标准；固定 2000 字符的目标与医生实际 600–3800 字符的长度不符 |
| `browsecomp` | 1 | 单一参考答案，LLM 判分，二值 | 标注员不同意参考答案的有 367 题中的 50 题（14%）；BrowseComp-Plus 抽查 200 题，其中 10 题有误 |
| `osworld` | 5 | 平均每题 27 条标准，以代码检查为主（judge 只占 11.5%）；二值为主，另报部分分 | 外部审阅发现 108 题中 23 题会误判有效解；31–43% 的轨迹可能存在状态不一致。优点是少数测多轮交互的 benchmark 之一 |

几点观察：

1. **status 和可信度是两条正交的轴。** 12 个 frontier 里至少 8 个有 grader 缺陷证据。建议不要改 `status` 的定义，而是另加一个质量维度（见第 4 节）。
2. **引用数和质量无关。** Terminal-Bench 被 8 家引用，引用数全树最高，但已知缺陷率也最高。
3. **树里有几处与文章不一致，待核实后更新**：
   - `harvey-lab` 的 desc 写的是“1200+ 公开任务”，文章称 v1.3.0（2026-10）的公开集已有 2010 题。
   - `healthbench` 把 Professional 版和原版合成了一个叶子，两者 rubric 密度相差约 5 倍，可以考虑拆开，或至少在 desc 里注明。

## 4. 可以落进 taxonomy 的字段（提案，未实施）

在叶子节点上加一个可选的 `eval` 块，并由 `build.py` 校验其中的枚举值：

```yaml
eval:
  grader: deterministic | llm-judge | human | mixed
  scoring: all-pass | partial | both | pairwise | elo
  interaction: single-shot | multi-turn
  harness: fixed | any | vendor-own
  trials: pass@1 | pass^k | n-trials
  audits:              # third-party audits; each entry carries a source and numbers
    - by: Epoch AI
      finding: 4.1 的 66 题中 30 题判分有缺陷，其中 11 题误判正确解
      url: ...
```

`audits` 只收能查到来源的条目，和 `cited_by` 一样遵循“查过才写，不推断”的原则。

## 5. 对 Auto-Bench-Bench 本身的想法与开放问题

1. **有效天花板。** 若 grader 的假阴性率为 f，那么实际能拿到的满分是 1 − f。判断 `saturated` 应以有效天花板为准，而不是 100%。Terminal Bench 重建题目后分数从 63% 升到 89%，说明一部分“难度”其实是 grader 噪声。
2. **厂商表里的数字不能横向比较。** harness、版本、子集都不同（Terminal-Bench 2.x 与 4.x、AutomationBench 公开集与私有集、GDPval 与 GDPval-AA）。现在 `cited_by` 只记“引用了没有”。如果以后要收录分数，必须同时记下（版本, harness, 试验次数）。
3. **可以自动化的审计**（对应项目名里的 “Auto”）：
   - 负向测试：分别跑一遍什么都不做的 agent 和作弊 agent，两者都应该全部失败。
   - 共同失败分析：多个前沿模型都挂在同一个检查项上时，优先人工复核这个检查项。
   - 断言静态分析：统计子串断言、只匹配一两位数字的断言所占比例。
   - 指令与判分对照：用 LLM 比对 prompt 和 verifier，标出“考了但没写”的要求。
   - 对通过的轨迹做 reward hacking 审计。
4. **稳定性。** 公开分数基本只报 pass@1。如果有资源，可以在固定 harness 下跑 k 次，报 pass^k。
5. **覆盖缺口。** 现有 frontier 集合几乎没有覆盖这三类能力：多轮交互与主动澄清、人工复核成本、“决定做什么”的判断力。这些空白本身就可以在 taxonomy 里标出来。
