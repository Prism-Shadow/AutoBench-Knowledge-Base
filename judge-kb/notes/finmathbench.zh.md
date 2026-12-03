---
title: 'FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs'' Math Reasoning Capabilities in Finance'
short_name: FinMathBench
year: 2026
authors: Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu
tags:
- 可解性与判分器自检
- 确定性验证
- 题目真实性与去泄漏
category: 01-finance-benchmark
one_liner: 公式驱动金融数学造题引擎的 6 道生成期可解性硬门禁、反向变量诊断维度及源码审计揭示的校验漏洞。
links:
  paper: https://doi.org/10.1609/aaai.v40i37.40358
  code: https://github.com/ant-research/FinMathBench
---

# FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance

[English](./finmathbench.md) | **中文**

> **核心提要**：Ant Group（`ant-research`）发表于 AAAI-26（Vol. 40, Issue 37, pp. 30987–30995）的公式驱动金融数学基准构建系统。从 Judge 与数据质量治理视角看，FinMathBench 最具工程价值的部分并非其未开源的端到端模型打分脚本，而是其内嵌于 Java 数据生成器中的**“先确定性程序算真值、再由 LLM 包装题干、最后经 6 道硬性程序门禁回检可计算性与无歧义性”**的生成期自检架构，以及依托 `isNormalCal` 反向遮蔽变量、合法极端边界值与树状 DAG 深度构建的**三大防捷径诊断探针**。通过对 GitHub 源码（`Data-Generator/`）、148 条公式库及 90 条样例题的逐行审计，本文完整拆解其验证链条、精度规范与若干真实代码级检验漏洞。**证据边界说明**：仓库全量代码、Prompt 与 Excel 资源已完成一手源码级审计；因 AAAI-26 官网页受 Anubis 人机验证拦截，论文 946 题与 40 模型评测结论来源于 Crossref/OpenAlex 元数据及公开检索摘要核验。

---

## 一、研究背景与 FinMathBench 评测范式总览

金融数学基准在评测与验证层面长期面临两类棘手风险：**一是基准自身“题干与真值错配”**（LLM 或人工出题时漏条件、擅改单位或添加与参考答案冲突的舍入指令，导致判分器错杀正确解）；**二是“高分假象”**（模型靠背诵公开题库、顺着教材惯性套正向公式、或用常识先验覆盖题干数值拿分，掩盖了真实计算与代数推理的脆弱性）。

FinMathBench 提出两阶段公式驱动构造范式来同时攻克上述问题：

1. **阶段一：单公式 Mask-for-Solve 零误差真值生成（N1）**：
   - 基于人工整理的 148 条金融公式（横跨通用财务分析、保险、期货、宏观、银行、基金、证券、税收 8 科目，拆分为 139 条 L1 基础公式与 9 条 L2 列表迭代公式），先由 Java + Groovy `ScriptEngine`（`ExpRunner`）在参数值域与跨变量业务约束下前向随机采样并算出精确结果；
   - 再将公式中任意标记为 `solvable` 的变量（既包含常规等号左侧结果 `isNormalCal=true`，也大量包含等号右侧输入变量 `isNormalCal=false`——L1+L2 合计 424 个可解配置中 **277 个为反向求解**）遮蔽作为待求目标，最后交由 LLM（源码默认 `Mistral_MEDIUM_2508`）包装为夹带无关金融术语与 50% 概率 Markdown 表格的自然语言长题干。
2. **阶段二：层级树状 DAG 多公式链式合成（N2–N4）**：
   - 将通过自检的 N1 题目按变量槽位拼接为 2 公式链（N2）、3 公式双扇入星型图（N3）与 4 公式两层树状 DAG（N4：先合成中间子题 `subQ`，再连同另一子题馈入最终主公式），通过中间变量锚点 `x0 / x1 / x2` 串联并自动重算最终真值。
3. **AAAI-26 评测主结论与诊断价值**（据 Crossref/OpenAlex 与公开检索摘要核验）：
   - 全量 946 题（N1–N4）覆盖 40 个主流 LLM，系统对比纯文本推理（CoT）与代码执行推理（PoT）；
   - **复杂度断崖**：随着关联公式数量从 1 增至 4，GPT-4o 在 CoT 下准确率从 **72.9%** 暴跌至 **14.0%**；绝大多数模型在 PoT 下显著优于 CoT，印证纯文本直接算术是主要失分点；
   - **暴露三类隐蔽推理缺陷**：① 直接数值计算与中间精度保持脆弱；② 存在强烈的**常见变量统计偏置**（反向求输入参数时显著退化）；③ 遇到数学合法但处于极端边界的金融数值时，模型倾向于“自作聪明地修正”而非忠实执行题面条件。

---

## 二、核心验证机制：生成期 6 道确定性自检门禁（源码级拆解）

首先需明确开源边界：`github.com/ant-research/FinMathBench` 仅开源 **Java 造题与生成期校验引擎（`Data-Generator/`）**、公式库与 `paper_samples/`（90 条样例：N1 30 / N2 30 / N3 20 / N4 10），**并未开源** 946 题完整测试集或模型回答抽取/容差比对打分脚本。然而，其生成期内建的 **6 道确定性自检门禁**本身就是一部极高质量的“合成数值题 Verifier 工程参考手册”：

```text
[Gate 1: 静态符号完备性] Formula.check()
    └─ 校验全部 parameterList 与 result 符号均出现在英文表达式中
            │
            ▼
[Gate 2: Groovy 可执行性实跑] Formula.checkExp() + ExpRunner.evaluate()
    └─ 实跑 Groovy 表达式，拦截 ScriptException / NumberFormatException / null，置 expPass=true
            │
            ▼
[Gate 3: 值域、非零与跨变量约束断言] Formula.getParamInstanceByCode() (≤500 次采样)
    └─ 剔除零值与超界值；逐条执行 constraintList 布尔表达式；验证前向结果落入 result.withinRange 且非零
            │
            ▼
[Gate 4: LLM 叙事后置防篡改回检] Formula.getSampleV2() (≤3 次重试)
    ├─ ① ActualValue.judgeDisplayInQuestion(): 防"小数直拼%"错误，容忍精确×100百分数与千分位格式
    ├─ ② 金额单位保护: 强制所有"元"单位非遮蔽数值（或千分位格式）必须原样出现在题干中
    └─ ③ 精度冲突硬拦截: 题干含"保留"二字立即拒收，防止 LLM 擅加舍入指令与 8 位真值冲突
            │
            ▼
[Gate 5: 多公式替换防歧义校验] QuestionBuilderTask.synthesis()
    └─ 校验主问题待替换数值文本在题干中"恰好出现 1 次" (len1 - len2 == s.length()) + 槽位互异
            │
            ▼
[Gate 6: 合成后重算与约束复验] QuestionBuilderTask.synthesis()
    └─ 子题真值注入主公式 context → Groovy 重算 groundTruth → 复验 result 值域与全部 constraintList
```

### 2.1 Gate 1–3：公式级与参数级的数学可解性保障

- **严格开闭区间与跨变量业务断言**：`FormulaField.withinRange()` 统一使用 `BigDecimal` 精确比较 `minValue` / `maxValue` 与 `containLeft` / `containRight`，避免双精度浮点边界漂移。`constraintList` 以 Groovy 布尔脚本编码领域硬约束——在 L1 公式库中有 7 条（如等额本金 `t <= n`、固资成本 `SV < C0`、保险准备金 `RD <= TD`、再保险 `TA >= SR`、期货方向 `Direction == 1 || Direction == -1`），在 L2 公式库中有 5 条（如多数组等长、`props.sum() == 1`、以及跨期累计赔款单调性 `CP_k[i] <= CP_k_plus_1[i]`）。
- **防退化解设计**：采样器显式拒绝任何等于 `0` 的输入标量或前向结果（`"0".equals(regularDouble(...))`），同时在 `randomValueList()` 中以 `hasMet` 集合强制列表内元素互不相同，避免出现“乘 0 坍缩”或全等序列导致题目失去区分度、甚至在后续反向求解时触发除零无解。
- **统一数值精度契约**：全局真值精度硬编码为 `Config.ROUND_SIZE = 8`，使用 `BigDecimal(num.doubleValue()).setScale(8, RoundingMode.HALF_DOWN).toPlainString()` 并剥离小数末尾多余零（输入参数实例化阶段则用 4 位小数，防止题干数值过长同时保证中间运算稳定）。

### 2.2 Gate 4：针对 LLM“善意篡改”的三重文本回检

LLM 在把结构化条件改写为金融应用题时，最常犯三类导致**题干与程序真值脱节**的隐蔽错误，`Formula.getSampleV2()` 与 `ActualValue.judgeDisplayInQuestion()` 对此设计了极有针对性的确定性正则/子串拦截器：

1. **比例小数与百分号防错机制（`ActualValue.java:86–162`）**：
   - 针对无单位比例参数（如年利率 `r = 0.0986`），LLM 极易犯“直接拼上百分号写成 `0.0986%`（缩小 100 倍）”的致命错误；但将其自然改写为等效的 `9.86%` 则是符合金融习惯的合法表述。
   - 代码精确区分了这两种情况：首先执行 `if (questionStr.contains(valueStr + "%")) return false;` **直接一票否决“原小数直拼 `%`”**；随后依次接受 4 种合法等价呈现：① 原始小数 `valueStr`（`0.0986`）、② 千分位格式 `NumberFormatter.formatNumber(valueStr)`、③ 乘 100 后的等价数 `numStr3`（`9.86`，允许题干写作 `9.86%`）、④ 乘 100 的千分位格式 `numStr4`，并记录实际命中题干的子串至 `inQuestion` 供后续 DAG 替换定位。
   - 对 `LIST` 类型参数（L2 复杂公式），则要求除被遮蔽下标 `ridx` 外，列表其余全部元素均须逐一通过存在性校验，且 `inQuestionList.size()` 必须严格等于列表长度，严防 LLM 偷懒省略列表项。
2. **金额数值完整留存检查（`Formula.java:896–920`）**：对所有 `unit == "元"` 的非遮蔽标量或列表元素，二次硬校验其原值或千分位格式完整出现在题干中，杜绝 LLM 私自“四舍五入”或擅自改写为“约 2465 万元”导致真值失效。
3. **防精度口径冲突硬拦截（`Formula.java:923`）**：`if (questionStr.contains("保留")) return null;`——只要 LLM 违背 `system.txt` 禁令私自在题干末尾加上“请保留两位小数”，立刻判废重试（最多 3 次），防止模型按题干保留 2 位却与 8 位标准真值产生判分冲突。

### 2.3 Gate 5–6：多公式合成后的防歧义替换与真值一致性复验

在 N2–N4 合成阶段，最危险的脏题风险是“文本替换错位”（例如某个小整数 `6` 既作为已知参数又出现在日期或表格干扰项中）或“子题结果代入主公式后触发业务约束违背”。`QuestionBuilderTask.synthesis()` 用两道门禁兜底：

- **精确唯一出现校验（Lines 120–134）**：将主参数在原文中记录的呈现串 `s` 执行 `q2.replace(s, "")`，校验 `len1 - len2 == s.length()`；若 `len1 == len2`（未找到）或 `len1 - len2 > s.length()`（出现 2 次及以上），直接跳过该配对，绝不盲目替换。
- **重算 + 全约束复验（Lines 158–178 & 279–286）**：将子题真值替换进主公式变量字典后重跑 `ExpRunner.evaluate`，不仅验证新结果落入 `result.withinRange`，还把 `question0.formula.constraintList` 全部重新执行一遍（例如保证替换后仍满足 `SV < C0` 或 `t <= n`），全通过才签发新 `groundTruth`。

---

## 三、深度源码审计：校验链路中暴露的 5 个真实漏洞与局限

从 Judge 审计视角逐行检查代码，我们发现即便工程化程度已经很高的 FinMathBench，依然存在几处隐蔽但极具教育意义的校验缺口：

| 漏洞编号 | 源码位置 | 实际代码行为 | 对题目可解性 / 评测公平性的具体影响 |
| :--- | :--- | :--- | :--- |
| **Bug 1** | `QuestionBuilderTask.java:109` | `// !subField.getUnit().equals(field.getUnit()) \|\|` 被注释 | 仅校验整型与数值范围，允许**不同物理量纲跨题硬接**（如 `元/点` 接入无量纲价格水平），导致 N2–N4 出现业务语义割裂的“纯代数拼盘题” |
| **Bug 2** | `Formula.java:940` | `if (len2 - len1 > actV.length() + 1)` 减法方向写反 | 因 `len2 <= len1`，该防重复替换守卫永远不触发；且替换成 `万元` 后未同步更新 `inQuestion`，导致 `万元` 槽位在后续 N2–N4 合成中隐性失活 |
| **Bug 3** | `ActualValue.java:93–118` | `numStr3` 仅检查 `questionStr.contains("9.86")`，未强校验其后必跟 `%` | 若 LLM 误把 `0.0986` 写成无百分号的 `9.86`（放大 100 倍），`flag3` 仍会误放行；且对 `valueStr` 未加数字边界校验（如 `6` 可能误匹配 `2026` 中的子串 `6`） |
| **Bug 4** | `QuestionBuilderTask.java:444` | `buildN3` 写成 `if (i == j \|\| i == k \|\| i == j)` | 漏判 `j == k`，理论上允许把同一道子题 `j` 同时替换进主问题的两个兼容槽位，产生重复子题干 |
| **Bug 5** | `Formula.java:264` & `one_shot_list.txt` | 无词边界替换使 `Math.exp` 变 `Ma期限h.exp`；`one_shot_list.txt` 输出段错贴标量例题 | 提示词输入给 LLM 的公式文本出现乱码（虽 LLM 多数能猜出是 `Math.exp`，但增加了题干表述出错风险） |

此外，在**评测闭环完整性**上还有三点关键局限：
1. **缺少开源判分器与容差规范**：仓库未公开论文评测 40 个 LLM 时如何从自由文本（CoT）或代码输出（PoT）中提取最终数值、以及对 8 位高精度 `groundTruth` 采用何种绝对/相对误差容差（$\epsilon_{\text{abs}}/\epsilon_{\text{rel}}$）和单位归一规则（例如题干问“是多少元”，模型答“2464.884万元”如何判定）。
2. **仅校验“数字出现”，未校验“语义保真”**：Gate 4 能确保给定数值原样出现在题干中，却无法靠确定性代码验证 LLM 是否在包装叙事时**把两个参数的含义写反**（例如把“买入成交价”写成了“卖出成交价”）、或把单利错写为复利、或在表格中引入与题干冲突的同名干扰项（例如 `question_n1.xlsx` 第 1 题的利率表中含 3 行不同期限产品，题干并未直接写明“客户买的是大额存单”，仅靠“到期期限为多年/金额远超 20 万起存额”隐含指向第 3 行——这种弱歧义需要语义级自检才能拦截）。
3. **无“反向唯一可解性”自动证明**：`solvable` 标记依赖人工录入 `formula_seed.xlsx`，缺乏 SymPy 符号求导/单调性自动验证。

---

## 四、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 4.1 建立合成数值题的“六道可计算性自检门禁”（数据体检标准）

FinMathBench 的生成期校验链可直接抽象为我们 Judge KB 对所有数学/金融/科学计算类合成数据集的**自动化准入审计清单**：
1. **符号—代码可执行性审计**：所有底层公式/计算程序必须有可执行参考实现并 100% 通过无异常实跑；
2. **数值退化与业务约束审计**：拦截 0 值坍缩、除零隐患及违背领域物理/财务不等式（如残值大于原值、概率和不为 1）的伪合法样本；
3. **数值—单位防篡改回检**：检查全部条件数值是否在题干中以合法等价形式精确出现，特别要引入 FinMathBench 式的**小数—百分号防错检测**（拦截 `0.0986%`），并进一步修补其 Bug 3——用**正则数字边界** `(?<![\d.,])val(?![\d.,])` 替代朴素 `String.contains()`，且对 `×100` 形式强制要求紧邻 `%` 或 `个百分点`；
4. **精度口径冲突拦截**：自动扫描题干中任何“保留 $k$ 位小数/四舍五入/约等于”指令，若与评测集统一真值精度及判分容差规则不匹配，立即标红拒收；
5. **多步合成替换唯一性与量纲守恒校验**：严禁注释关闭量纲一致性校验，且任何文本替换后必须重跑真值与全约束断言。
**避坑警示**：仅靠子串存在性校验（表面合规）不足以保证语义无错！对 LLM 包装后的题干，必须叠加一道“**独立强模型逆向提取校验（Round-Trip Verification）**”——让另一个盲测模型从题干中仅抽取结构化参数键值对与问题目标，若与原始 `ActualValue` JSON 不完全一致（或发现同名表格干扰项引起歧义），则直接打回。

### 4.2 将“非常规变量反解”与“合法极端值忠实度”纳入防捷径诊断维度

FinMathBench 通过 `isNormalCal` 字段与全区间随机采样，成功暴露出前沿大模型在金融数学上的两大隐藏脆弱点：**变量方向偏置**与**极端数值先验覆盖**。在我们的 Judge 体系评估一个计算推理 Benchmark 的质量（或诊断被测模型真实能力）时，不应只报一个总分 Accuracy，而应强制拆解三个诊断切片：
- **正向常规题 vs 反向遮蔽题的准确率落差（$\Delta_{\text{reverse}} = \text{Acc}_{\text{normal}} - \text{Acc}_{\text{reverse}}$）**：若一个基准全是正向常规题，它很可能测不出一模型是否真正掌握公式的代数结构；
- **常态数值区 vs 合法极端边界区的准确率落差（$\Delta_{\text{extreme}}$）**：专门度量模型是“忠实按题干条件推理”，还是靠预训练先验“猜常规答案”；
- **无工具 CoT vs 代码解释器 PoT 的差值**：把“建模/信息抽取错误”与“纯浮点心算错误”解耦归因。
**适用边界**：极端值采样必须严格限定在数学和业务均合法的区间内（且题干语义明确），否则会滑向违背常识的“反事实脑筋急转弯”，引起评测效度争议。

### 4.3 面向高精度计算题的“单位归一 + 相对/绝对复合容差”判分器规范

FinMathBench 将真值精确至 8 位小数且在题干中混用 `元`/`万元`、`小数`/`%`，这对下游 Judge 的答案比对提出了极严苛的要求：绝不能使用朴素字符串精确匹配（EM），否则会把 `2464.884万元` vs `24648840元`、`0.0986` vs `9.86%` 或仅在小数第 6 位因浮点运算顺序产生的 `1e-7` 误差全部误判为错。我们在设计数值类 Judge 时应固化三层确定性判分管线：
1. **结构化解析与单位归一**：先将模型最终答案与题干要求的目标单位对齐（支持 `元/万元/亿元`、千分位逗号、分数与百分号自动标准化），再校验单位是否符合提问显式要求；
2. **复合数值容差校验**：对归一化后的数值采用 $|y_{\text{pred}} - y_{\text{gt}}| \le \epsilon_{\text{abs}} + \epsilon_{\text{rel}} \cdot |y_{\text{gt}}|$（例如针对 8 位高精度题设 $\epsilon_{\text{rel}} = 10^{-4}$ 至 $10^{-3}$ 并根据中间步数分层报告敏感度曲线，避免因单步中间四舍五入口径造成大规模假阴性）；
3. **CoT 与 PoT 双轨评测**：对 PoT 直接沙箱运行提取精确 `float`/`Decimal`；对 CoT 用正则优先抽取 `\boxed{}`/结构化 JSON，仅在格式异常时回退轻量级抽取器（绝不让 LLM Judge 直接心算判分）。

### 4.4 对“多跳拼接题”增设语义连贯性与逻辑自洽性审计

源码审计发现 FinMathBench 的 N2–N4 合成题在关闭单位校验后，会出现把毫不相干的期货、保险与宏观汇率硬用 `x0 / x1 / x2` 和 `......` 拼接在一起的题目。对于 Judge KB 审查多跳合成数据集的质量，这是一个极佳的反面教材：我们在审核多步合成基准时，除验证数学真值正确外，还应引入**语义连贯性（Coherence）与物理量纲一致性（Dimensional Consistency）**两项审计指标，明确区分“纯粹考验代数链式计算的符号拼盘题”与“真实业务场景下的端到端复杂决策题”，避免拿前者错误外推模型在真实金融投研场景中的表现。

### 4.5 审计开源宣称与实际交付资产的“能力边界”

FinMathBench 的仓库结构提醒我们在构建或评审任何外部 Benchmark 时，必须执行**“代码—数据—判分器三件套完备性核查”**：当开源仓库只发布了数据生成器与 10% 样例题、缺失全量静态测试集和官方打分代码时，不同团队自行复现出的题库（受底层生成 LLM 版本与随机种子影响）与容差阈值将导致横向榜单分数不可比。因此，我们自建 Benchmark 对外发布或内部复测时，必须同时冻结：① 带哈希校验的测试题版本快照；② 确定性开源 Scorer 及其单元测试；③ 显式记录容差、单位归一与抽取规则的版本号。

---

## 五、原始资料与溯源

- 原始收集表条目：[01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md)（序号 2）
- 开源代码、Prompt 与公式/样例资源（全量源码级一手审计）：<https://github.com/ant-research/FinMathBench>
- 正式论文（AAAI-26, Vol. 40, Issue 37, pp. 30987–30995；Crossref/OpenAlex 元数据及公开检索摘要核验，原文出版页受 Anubis 验证未直接拉取 PDF）：<https://doi.org/10.1609/aaai.v40i37.40358>
