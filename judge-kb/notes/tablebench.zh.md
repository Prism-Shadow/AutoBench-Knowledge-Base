---
title: 'TableBench: A Comprehensive and Complex Benchmark for Table Question Answering'
short_name: TableBench
year: 2025
authors: Beihang University / M-A-P / Fudan University / BISTU — Xianjie Wu, Jian Yang, Linzheng Chai, Ge Zhang, Jiaheng Liu, Xeron Du, Di Liang, Daixin Shu, Xianfu Cheng, Tianzhen Sun, Tongliang Li, Zhoujun Li, Guanglin Niu
tags:
- 确定性验证
- 可解性与判分器自检
- Judge 校准与对齐
category: 05-table-qa-benchmark
one_liner: 剖析TableBench两代判分演进，源码实证可视化百倍降权、去标点破坏数值与无沙箱执行漏洞。
links:
  paper: https://arxiv.org/abs/2408.09174
  site: https://tablebench.github.io/
  dataset: https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench
  code: https://github.com/TableBench/TableBench
---

# TableBench: A Comprehensive and Complex Benchmark for Table Question Answering

[English](./tablebench.md) | **中文**

> **核心提要**：北航、M-A-P、复旦等联合团队发表于 AAAI 2025（arXiv:2408.09174）的复杂表格问答基准，含 **886 道测试题（4 大类 18 子类，平均 6.26 推理步）**与 19,661 条训练指令。从 **Judge 与评测工程审计视角**看，TableBench 呈现了一部极具研究价值的“基准判分器演化活教材”：原 AAAI 2025 论文统一用 **ROUGE-L** 评测文本问答（并用 GPT-4 与人工评测做了 PCC = 0.981 / 0.995 的一致性校准）、用 Matplotlib `plt` 对象抽取 y 轴数值的 **Pass@1** 评测图表，同时引入了 **Parse@1** 与 **ECR@1** 诊断指令遵循与单次代码执行瓶颈；**2025 年 4 月 18 日**团队响应社区反馈，清洗测试集并升级为分任务 **Mix_Metric（EM / ±10% 容差 EM / ROUGE-L / Pass@1）**。然而，本文对开源仓库 `eval_tablebench_script.py`、`parse_tablebench_instruction_response_script.py` 与 `metrics/*.py` 的逐行源码审计，结合官方示例输出与 2026 榜单的精确反算，首次实证揭示出 **4 处高危工程 Bug**：包括 **Overall 总分将 Visualization 权重缩小 100 倍（且直接影响了 2026 官方榜单！）**、**`normalize_answer` 提前剥离小数点/负号/百分号/逗号令数值容差与百分比分支失效**、**Matplotlib 排序比对完全忽视 x 轴映射且无沙箱直跑 `exec()`** 等经典判分器陷阱。

---

## 一、TableBench 评测协议全景与两代判分体系演进

TableBench 覆盖 4 大能力域、18 子类共 **886 题**（HF 实测：Fact Checking 96 题、Numerical Reasoning 397 题、Data Analysis 343 题、Visualization 50 题），并在统一的标准化 Prompt 模板下对比四类推理范式：**DP（Direct Prompting）**、**TCoT（文本思维链）**、**SCoT（Python 符号模拟思维链）**与 **PoT（Python 可执行代码思维，严格单次执行无自纠错重试）**。

在判分器设计上，TableBench 经历了清晰的两代演进（对比原 AAAI 2025 论文与 2025 年 4 月 18 日 GitHub 开源新版）：

| 任务大类 / 细分类型 | 第一代（AAAI 2025 原论文） | 第二代（2025-04-18 开源 `Mix_Metric` 更新） | 配套过程诊断指标 |
| :--- | :--- | :--- | :--- |
| **Fact Checking** (96 题) | ROUGE-L（极简格式约束） | **Exact Match (EM)** | `Parse@1`（+ PoT `ECR@1`） |
| **Numerical Reasoning** (397 题) | ROUGE-L | **Exact Match (EM)**（动态按参考小数位四舍五入） | `Parse@1`（+ PoT `ECR@1`） |
| **Data Analysis — Impact Analysis** (50 题) | ROUGE-L | **Exact Match (EM)** | `Parse@1`（+ PoT `ECR@1`） |
| **Data Analysis — Correlation / Trend / Statistical** (150 题) | ROUGE-L | **EM_with_error_10**（允许 $\pm 10\%$ 相对数值误差） | `Parse@1`（+ PoT `ECR@1`） |
| **Data Analysis — Descriptive / Anomaly / Causal** (143 题) | ROUGE-L | **ROUGE-L**（面向开放式分析文本） | `Parse@1`（+ PoT `ECR@1`） |
| **Visualization — Chart Generation** (50 题) | **Pass@1**（执行代码抽取 `plt` y 轴值比对） | **Pass@1**（支持 8 种图型提取器，保留 2 位小数） | `Parse@1` + `ECR@1` |

**两项值得肯定的评测方法学亮点**：

1. **三轨指标一致性校准（原论文 Table 4）**：针对“用 ROUGE-L 评复杂数值/分析题是否失真”的质疑，作者在 8 个闭源前沿模型（TCoT 设定）上并行执行了自动指标（ROUGE-L）、**GPT-4 Eval** 与 **Human Eval**，计算系统级皮尔逊相关系数（PCC）：

| 模型（TCoT） | Auto Metric (ROUGE-L) | GPT-4 Eval | Human Eval |
| :--- | :---: | :---: | :---: |
| GPT-3.5-Turbo | 30.87 | 32.84 | 34.12 |
| Qwen-Max | 34.29 | 36.12 | 37.12 |
| Yi-Large | 38.56 | 43.12 | 41.23 |
| GLM-4 | 34.82 | 38.60 | 39.21 |
| DeepSeek-Coder-V2 | 44.92 | 44.92 | 46.13 |
| DeepSeek-Chat-V2 | 47.24 | 48.31 | 50.12 |
| GPT-4o | 50.53 | **54.18** | 53.19 |
| GPT-4-Turbo | **51.30** | 52.82 | **54.02** |
| **与 Auto Metric 的 PCC** | **1.000** | **0.981** | **0.995** |

   在严格输出格式与极简真值规范约束下，系统级排序一致性高达 0.995——但请注意，绝对分值仍系统性低估约 2–4 个百分点，且系统级 PCC 高并不保证**单题级精度无误**（这也是社区推动 2025 年升级 `Mix_Metric` 的根本原因）。

2. **解耦“格式遵循”“代码可执行”与“最终正确性”的三级诊断漏斗**：
   - `Parse@1`：能否按正则 `Final Answer: (.+)` 或 ```` ```python ... ``` ```` 一次解析出有效预测；
   - `ECR@1`（Execution Correctness Rate @1）：PoT 或可视化代码能否一次运行无异常（论文实测即便 GPT-4-Turbo 的单次可执行率也仅 **78.67%**）；
   - `EM / Mix_Metric / Pass@1`：最终答案正确率。
   借助 `Parse@1` vs Overall 二次曲线分析（Figure 5），作者敏锐捕捉到小模型上“DP 格式易遵循但天花板低、PoT/SCoT 格式门槛高但上限高”以及“StructLM 等专调模型因指令模板失配而吃格式亏”的评测现象。

---

## 二、开源判分与解析流水线源码级深度审计（4 处致命与高危 Bug）

对 `TableBench/TableBench` 仓库全量评测脚本进行逐行审计后，其两阶段运行链路如下：

```text
[Stage 1: parse_tablebench_instruction_response_script.py]
   ├─ 文本类 (DP/TCoT/SCoT): re.search(r"Final Answer: (.+)", pred)
   ├─ 代码类 (PoT): 取最后一个 ```python ... ``` 块 → pre_save_table_to_csv('table.csv')
   │                 → 进程内直接 @timeout(15) exec(c) 捕获 stdout → 抽 Final Answer
   └─ 图表类 (Vis): ① 先 exec(python_code) 测 ecr_1（未关闭 plt!）
                    ② 拼接 chart_eval_code 再 exec() 从 plt.gca() 抽 8 类图 y 轴 → 排序比对
                                │
                                ▼
[Stage 2: eval_tablebench_script.py + metrics/qa_metrics.py + metrics/custom_em_metric.py]
   ├─ QAMetric.prepsocess(): 对所有 references & predictions 先执行 normalize_answer() [去全部标点!]
   ├─ 依次调用 compute_em / compute_em_with_tolerance(2/5/10%) / ROUGE-L (返回 0–100 分制)
   └─ 按类别加权汇总 DataAnalysis.Mix_Metric 与 Overall.Mix_Metric [此处 VIZ 未乘 100!]
```

逐行核查暴露出 **4 处极其严重、均可复现验证的 Judge 代码缺陷**：

### 缺陷 1（致命、实证波及官方榜单）：`Overall.Mix_Metric` 将可视化得分缩小 100 倍
- **源码定位**：`eval_tablebench_script.py:362–389` 与 `metrics/qa_metrics.py:87–93`。
- **精确机理**：`metric_eval_engine.compute()` 返回的 `EM`、`EM_with_error_10`、`ROUGE-L` 均已乘 100（**0–100 量纲**）；但在第 385–386 行计算全集可视化得分时，代码写为 `overall_pass_1_score = overall_pass_1_predictions.count(True) / overall_pass_1_total`（**0–1 量纲，漏乘 100**！），随后直接与其他三项 0–100 指标按题量加权平均：
  $$\text{Overall} = \frac{S_{\text{EM}}\cdot N_{\text{EM}} + S_{\text{EM10}}\cdot N_{\text{EM10}} + S_{\text{ROUGE}}\cdot N_{\text{ROUGE}} + \mathbf{(S_{\text{Pass@1}}/100)}\cdot N_{\text{VIZ}}}{N_{\text{total}}}$$
- **双重铁证核验与精确反算表**：下表用仓库 `eval_examples` 与 2026 官方榜单前四名进行精确复算（按 `TableBench.jsonl` 题量：FC 96 / NR 397 / DA 343 / VIZ 50，总计 886 题；`eval_examples` 为 6 / 24 / 21 / 3，总计 54 题）：

| 验证来源与系统 | FC | NR | DA | VIZ (Pass@1) | **Bug 公式（VIZ 除 100）** | **官方公示 Overall** | **修正后真实 Overall** | 偏差 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 仓库示例 `o3-mini/DP` (54 题) | 83.33 | 87.50 | 26.17 | 33.33 | **58.34** | **58.34** | **60.18** | $-1.84$ |
| 2026 榜单 **AskRUI** (886 题) | 98.96 | 97.98 | 77.35 | 94.00 | **84.62** | **84.62** | **89.87** | **$-5.25$** |
| 2026 榜单 **WPS AI** (886 题) | 93.75 | 94.96 | 78.12 | 80.00 | **83.00** | **83.00** | **87.47** | **$-4.47$** |
| 2026 榜单 **JT-DA-Agent** (886 题) | 95.83 | 96.22 | 74.32 | 86.00 | **82.32** | **82.32** | **87.12** | **$-4.80$** |

  每一行均与官方公示数字精确吻合至小数点后两位！这意味着整个 2025–2026 官方排行榜实际上将全部 50 道可视化题的贡献压低了 100 倍（仅占 0.056% 权重），且前几名 Agent 的真实加权分其实早已反超人类基线（85.91）！

### 缺陷 2（致命）：`normalize_answer` 提前剥离标点，系统性摧毁数值 EM、负号、百分比与多值切分
- **源码定位**：`metrics/qa_metrics.py:25–41, 59–73` vs `metrics/custom_em_metric.py:8, 21, 37, 46, 58`。
- **精确机理**：`QAMetric.compute()` 在调用 `compute_em` 和 `compute_em_with_tolerance` **之前**，先在 `prepsocess()` 中对所有参考答案与预测文本执行 `normalize_answer()`，而其内部 `remove_punc` 粗暴删除了全部 `string.punctuation`（包含 `.`、`-`、`%`、`,`）！典型对抗输入追踪如下：

| 原始参考答案 (`ref`) | 原始模型输出 (`pred`) | 语义真伪 | 经 `normalize_answer()` 毁损后 | 下游 `compute_em` / `EM_10` 实测判定 |
| :--- | :--- | :---: | :--- | :--- |
| `"3.14"` | `"3.140"` | **正确** | `"314"` vs `"3140"` | **误杀为错**（差 10 倍，连 ±10% 容差都不过！） |
| `"-5.2"` | `"5.2"` | **错误（反号）** | `"52"` vs `"52"` | **误判为对**（负号被删，符号错误完全失察） |
| `"12.5%"` | `"0.125"` | **正确** | `"125"` vs `"0125"` | **分支死代码**（`%` 已删，`r.endswith('%')` 永不触发） |
| `"Alice, Bob"` | `"Alice, Charlie"` | **半对 (0.5)** | `"alice bob"` vs `"alice charlie"` | **全判为错 (0.0)**（`,` 已删，`split(',')` 失效） |

### 缺陷 3（高危）：可视化 Verifier 忽视 x 轴语义、重复绘图未清场且 stdout 易误杀
- **源码定位**：`parse_tablebench_instruction_response_script.py:67–181` & `metrics/chart_metric_utils.py:4–138`。
- **精确机理**：
  1. **纯排序 y 轴比对（Reward Hacking 漏洞）**：`compare(list1, list2)` 先对扁平化后的 y 值做 `list1.sort(); list2.sort()`，完全不检查 x 轴类别映射顺序、散点图 x 坐标、图例对应关系、标题与坐标轴标签——把 1 月和 12 月柱子完全画反、或把散点图 x 坐标全画成 0 仍能得 `Pass@1 = True`；
  2. **双次执行未清理全局 `plt` 状态**：`parse_chart_code_then_exec` 第 152 行先 `execute(python_code)` 测 `ecr_1`，**未调用 `plt.close('all')`** 就在第 165 行再次 `execute(chart_eval_code)`（其内部又跑了一遍 `python_code`！）。若生成代码没显式新建 `plt.figure()`，两次绘图会叠加在同一张 `plt.gca()` 上，使 `y_predictions` 长度翻倍直接判错；
  3. **脆弱的 stdout 布尔解析**：第 177 行要求整个标准输出 `output_value.strip()` 严格等于 `'True'`，一旦模型生成代码里顺手写了 `print(df.head())` 就会因输出多行被误判为空串（`Parse@1 = False`、`Pass@1 = False`）。

### 缺陷 4（安全隐患）：宿主机进程内裸跑 `exec()`，零沙箱隔离
- **源码定位**：`parse_tablebench_instruction_response_script.py:12–15`。
- **精确机理**：仅用 `wrapt_timeout_decorator` 做了 15 秒超时限制就在主评测进程直接 `exec(c)` 执行任意 LLM 生成代码，且直接把临时表写入当前工作目录固定文件名 `table.csv`。既无法并发评测（多进程争抢 `table.csv`），又存在模型生成恶意或误删文件命令破坏宿主机与篡改评测脚本的严重安全风险。

---

## 三、2024→2026 饱和度与能力诊断启示

将原论文（2024）、2025 年强化推理模型榜单与 2026 年 Agent 榜单纵向串联，可见 TableBench 呈现出极具代表性的**能力解耦与局部饱和轨迹**：
- **单轮 LLM 阶段（2024→2025）**：GPT-4-Turbo TCoT（51.32）→ o4-mini-high DP（61.69），仍距人类 85.91 差约 24 分，核心瓶颈在复杂计算心算误差与单次 PoT 代码出错无法自修；
- **多轮代码 Agent 阶段（2026）**：一旦允许 Agent 在代码沙箱中多轮试错与自检，**Fact Checking（94%–98.96%）与 Numerical Reasoning（90%–97.98%）迅速触顶饱和**，Visualization 也冲上 80%–94%（且若修正 Bug 1 的 100 倍权重错误，榜首 AskRUI 实际总分已达 **89.87**，反超人类 85.91）；唯有需要开放业务洞察与统计建模的 **Data Analysis（74%–78%）** 依然保留区分度。

---

## 四、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 4.1 判分器上线前必须执行“合成金丝雀单测（Canary Unit Tests）”，杜绝静默量纲与预处理冲突
- **论文/一手锚点**：TableBench 两处最致命的 Bug——`Overall` 中漏乘 100 的量纲错配（`eval_tablebench_script.py:385`）与 `normalize_answer` 提前删光 `.` / `-` / `%` / `,` 令下游 `custom_em_metric.py` 形同虚设——本质上都是**缺少判分器自身单元测试**导致的静默腐化，甚至在社区广泛使用和官方榜单持续运营一年后仍未被察觉。
- **落地做法**：为我们自建与引入的每一套 Judge 建立强制 CI **判分器自检测试集（Scorer Canary Suite）**：
  1. **量纲守恒测试**：构造全对（全 100%）与单子类 0%/100% 极端模拟样本，断言 `Overall` 严格等于各子类按权重组合的解析值且落在 `[0, 100]` 闭区间；
  2. **数值边界对抗单测**：强制覆盖负号反转（`-5.2` vs `5.2` 必判错）、小数位等价（`3.14` vs `3.140` 必判对）、百分比等价（`12.5%` vs `0.125` 必判对）、多值顺序/逗号切分（`A, B` vs `A B`）及零值相对误差除零边界；
  3. **类型感知预处理隔离**：彻底废止全局盲目 `remove_punc`，按任务类型先完成多值切分与正则数值/百分比解析，再仅对纯文本实体字段做小写与冠词归一化。
- **适用边界与避坑**：每次修改 Judge 指标版本（如从 ROUGE-L 升级至 Mix_Metric）都必须递增 `scorer_version` 并在旧模型结果上重算全量基线，严禁把新旧指标版本的分数混排在同一张榜单上。

### 4.2 区分“系统级 PCC 一致性”与“单题级判分保真度”，谨慎使用 ROUGE-L 评测分析题
- **论文/一手锚点**：原论文 Table 4 证明 ROUGE-L 与人工评测的系统级 PCC 高达 **0.995**，但社区实践中发现它无法区分“数值算错一位”与“换个说法表达正确”，最终倒逼团队在 2025 年 4 月重构为 `Mix_Metric`（并在 Data Analysis 三类开放题仍无奈留用 ROUGE-L）。
- **落地做法**：Judge 校准绝不能只看 8–10 个模型间的**系统级相关性（System-level PCC/Spearman）**，必须同步报告**样本级一致性（Instance-level Cohen's $\kappa$ / F1 / 假阳性率 / 假阴性率）**。对于表观开放实则含关键结论的数据分析题（如 Anomaly Detection、Causal Analysis），应淘汰 ROUGE-L，改用“**结构化要点提取 + 确定性数值断言 + 轻量校准 LLM Checklist**”混合评审（可对比同库 [SpreadsheetBench 2](./spreadsheetbench-2.zh.md) 的原子化 Rubric 校准方案）。
- **适用边界与避坑**：当参考答案本身只有一句话而无结构化要点拆解时，硬套 LLM Judge 也会受措辞长度偏置影响；必须同步在 Prompt 中明确扣分边界并用人工双盲抽检校准。

### 4.3 图表与可视化代码的确定性验证：必须检查“(x, y) 成对映射 + 图型语义”，而非扁平排序 y 值
- **论文/一手锚点**：`metrics/chart_metric_utils.py` 抽取出 8 类 Matplotlib 图表的 y 轴数值，但 `compare()` 通过对 y 值排序丢弃了全部 x 轴对应关系与视觉语义，且二次运行未清 `plt` 全局画布。
- **落地做法**：构建图表代码确定性 Verifier 时：① 每次执行前必须在独立子进程（或 `plt.close('all')` + 隔离命名空间）中运行，并用显式结构化通道（如写入独立结果 JSON 文件而非捕获脆弱的 `stdout`）传递断言结果；② 抽取验证对象升级为 **`(chart_type, [(x_label/x_val, y_val, series_name), ...])` 键值对集合**，校验数据系列映射而非无序 y 列表；③ 对复杂排版、图例可读性与美观度，则叠加以渲染 PNG 为输入的 VLM Checklist 二级校验。
- **适用边界与避坑**：Matplotlib API 写法极其多样（`plt.bar`、`df.plot(kind='bar')`、`seaborn.barplot`、`ax.barh` 在底层生成的 `patches` / `collections` 结构各异），单靠硬编码 `plt.gca().patches` 容易错杀合法库调用（如 Seaborn/Plotly），应明确限定绘图库或在渲染后结合视觉与 DOM/SVG 双重核验。

### 4.4 将“代码执行隔离”与“三级过程指标（Parse@1 / ECR@1 / Pass@1）”固化为通用 Harness 规范
- **论文/一手锚点**：TableBench 将 `Parse@1`、`ECR@1` 与最终任务分并列汇报，精准定位了 PoT 失败根因（GPT-4-Turbo 单次执行率仅 78.67%）；但开源脚本在宿主机直接 `exec()` 并共用 `table.csv` 留下了严重安全与并发漏洞。
- **落地做法**：任何涉及模型生成代码（PoT、图表、数据处理脚本）的评测 Harness 都必须满足两条硬红线：① **零信任沙箱化执行**（无网 Docker 容器 / 只读挂载数据文件 / 独立临时工作目录 / CPU、内存与时间硬限额），彻底告别宿主机 `exec()`；② **分层错误漏斗上报**：把最终得分自动拆解为 `Format Parse Rate → Code Exec Rate → Conditional Accuracy (给定可执行时的正确率)`，清晰区分模型是“不会写无 bug 代码”还是“数据分析逻辑本身错误”。
- **适用边界与避坑**：在允许 Agent 多轮调试的评测模式下，除 `ECR@1` 外还需增设**有效步骤率（Effective Step Ratio）**与**修复后最终通过率**，防止模型靠无限试错掩盖极低的单步代码质量。

### 4.5 持续监控子任务饱和度与“模型态 vs Agent 态”评测分轨
- **论文/一手锚点**：2026 年 TableBench 官网榜单清晰呈现了单轮 LLM（最高 61.69）与多轮工具 Agent（最高 84.62，修正 Bug 后已达 89.87）的巨大分野，同时 FC 与 NR 两个大类已在 Agent 轨道触顶饱和。
- **落地做法**：在 Judge 榜单治理中，严禁把“单轮纯文本推理模型”与“多轮代码解释器 Agent”混排比较，必须强制分轨立榜并标注工具权限与最大交互轮数；当某大类 Top-3 模型连续突破 92%–95% 时，自动在榜单上标记 `Saturated` 警示并建议切换至更高结构复杂度基准（如多工作表端到端工作流评测）。
- **适用边界与避坑**：切忌仅凭总分未到 100% 就认为基准未饱和——如 TableBench 那样，如果总分里有一类高权重题（DA）仍用偏低估的 ROUGE-L、另一类（VIZ）还被 Bug 缩小了 100 倍，表观 84.62 分背后可能其实已经全面超越了人类基线！

---

## 五、原始资料与溯源

- 原始收集表条目：[05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md)（序号 1）
- 论文全文（AAAI 2025 / arXiv:2408.09174 HTML 全文一手通读）：<https://arxiv.org/abs/2408.09174>
- 项目主页与 2025–2026 官方排行榜（含 AskRUI / WPS AI / o4-mini-high 等最新榜单数据一手核验与加权公式反算）：<https://tablebench.github.io/>
- 开源代码库（`eval_tablebench_script.py`、`parse_tablebench_instruction_response_script.py`、`metrics/qa_metrics.py`、`metrics/custom_em_metric.py`、`metrics/chart_metric_utils.py` 及 `eval_examples/` 逐行源码级一手审计）：<https://github.com/TableBench/TableBench>
- 公开数据集（Hugging Face `TableBench.jsonl` 全量 886 题类别分布与真值格式一手核查）：<https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench>
