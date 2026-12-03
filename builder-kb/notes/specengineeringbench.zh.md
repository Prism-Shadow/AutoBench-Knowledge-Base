---
title: 'SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers'
short_name: SpecEngineeringBench
year: 2026
authors: TokenWave AI, University of Tokyo et al. (Xingjian Wang, Shijian Wang, Minghao Liu, Jiaheng Liu, Ge Zhang et al.)
tags:
  - 任务设计
  - 真值与参考解
  - 难度与抗饱和
category: 06-code-benchmark
one_liner: 移除 Issue 线索仅给中性 PRD，在 78 个仓库的 531 个共存缺陷上评测自主造测与多缺陷定位。
links:
  paper: https://arxiv.org/abs/2611.32973
  code: https://github.com/TokenWave-AI/SpecEngineeringBench
  blog: https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
  dataset: https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
---

# SpecEngineeringBench: Evaluating Coding Agents as Autonomous Specification Engineers

[English](./specengineeringbench.md) | **中文**

> **核心提要**：TokenWave AI、东京大学等团队于 2026 年 11 月提出的自主规格工程（Autonomous Specification Engineering）基准，覆盖 **78 个真实开源 Python 仓库**、**16 个应用领域**的 **100 个实例**，每个实例在同一个未修复预发布快照中嵌入 **4–15 个共存真实缺陷**（总计 **531 个缺陷记录**，中位数 5 个缺陷、非文档源码中位数 80.4 kLOC）。其核心设计在于**彻底剥离 Issue 故障描述与目标文件/函数位置线索**，仅向 Agent 提供面向用户的中性产品需求文档（PRD）、未修复仓库快照和断网 Docker 运行时，并拆分为 **Task 1（需求驱动测试生成）** 与 **Task 2（缺陷发现与结构化报告）** 两大独立评测任务。对 7 个前沿 Coding Agent 的实测揭示了三项关键结论：（1）测试通过率（HP 均值 91.47%）与变更行覆盖率（CFG 均值 80.48%）和真实缺陷暴露率（F2P 均值 26.36%）严重脱钩，67.44% 的注册测试把当前有缺陷的代码实现当作真值源（Implementation-as-Oracle）；（2）定位召回率随粒度细化断崖下滑，跨文件多模块缺陷的完整定位率仅 **2.00%–7.84%**，且全实例找全所有共存缺陷的比例仅 **4.00%–11.00%**；（3）基于 PRD 自主编写测试相较仅运行仓库既有测试，可使文件/函数/Hunk 定位召回分别提升 **+4.99 / +2.77 / +2.69 个百分点**。

## 一、研究动机与核心问题：为什么现有测试基准都在“漏题”？

随着 Coding Agent 逐步接管大规模生产代码编写与重构，**验证实现是否忠实满足产品规格（Specification Conformance Verification）** 正成为自主软件工程的核心瓶颈。在真实的预发布质量把关（Pre-release QA / Specification Engineering）中，测试与规格工程师拿到的从来不是写好复现步骤与堆栈跟踪的 Issue 工单，而是高层次的产品需求文档和一个未经审查的代码库——他们必须独立把抽象需求映射到复杂代码结构，自主设计具备判别力的测试用例，并在存在多个未知共存缺陷的仓库中系统排查、定位根因与提交可复现证据。

论文通过系统梳理现有 11 个主流测试与修复基准（Table 1），指出它们普遍存在两类**结构性捷径**，导致“从需求到实现映射”和“主动发现未知缺陷”的能力长期未被真正测到：

| 基准类别 | 代表工作 | 探索范围 | 无 Issue 线索 | 无位置提示 | 要求造测 | 评分缺陷定位 | 单实例多 Bug | 要求可执行证据 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **定向测试生成** | TestEval / TestBench / TestGenEval / CLOVER | 指定函数、类或源文件 | 是 | 否 | 是 | 否 | 否 | 否 |
| **Issue 驱动复现与修复** | SWE-bench / SWT-Bench / TDD-Bench Verified / SWE-Cycle | 全仓库 | 否 | 否 | 除 SWE-bench 外为是 | 否 | 否 | 除 SWE-bench 外为是 |
| **主动缺陷发现与修复** | TestExplora / Active-SWE / SWE-sweep | 入口接口 / 审查文件 / 全仓库 | 是 | 仅 SWE-sweep | 除 SWE-sweep 外为是 | 仅 Active-SWE | 除 TestExplora 外为是 | 除 SWE-sweep 外为是 |
| **本文工作** | **SpecEngineeringBench** | **全仓库** | **是** | **是** | **是** | **是** | **是** | **是** |

1. **捷径一：预先指定审查范围（Assigned Investigation Scopes）**。无论是传统单测生成基准（TestEval、TestBench、TestGenEval、CLOVER），还是较新的主动发现基准（TestExplora 提供入口接口、Active-SWE 划定待审文件），本质上都帮 Agent 跳过了“阅读需求并定位到目标生产代码”这一最核心的探索环节，使任务退化为局部代码补全。
2. **捷径二：依赖 Issue 故障描述与单 Bug 假设**。SWT-Bench、TDD-Bench Verified 等基准直接给出包含异常症状、报错信息乃至调用栈的 Issue 文本，将“按规格审验系统”简化为“按病历复现已知单一故障”。即便 SWE-sweep 移除了位置线索并包含多 Bug，其只评补丁修复而不要求提交独立可执行测试证据和结构化根因定位。

为此，SpecEngineeringBench 提出一个根本问题：**仅给定中性功能规格（PRD）与未经审查的预发布仓库，Coding Agent 能否自主决定测什么、去哪查，并通过编写与执行测试同时发现、定位并证实仓库中共存的多个未知缺陷？**

## 二、任务形式化、多缺陷数据集构造与 Harbor 打包架构

### 2.1 四元组形式化与双任务解耦设计

SpecEngineeringBench 将每个评测实例形式化为四元组 $(r_i, d_i, e_i, \mathcal{B}_i)$：
- $r_i$：包含多个真实缺陷的**未修复仓库快照**（挂载于容器 `/workspace/repo`）；
- $d_i$：描述预期能力、边界条件与错误契约的**英文中性产品需求文档 PRD**（位于 `/workspace/prd.md`）；
- $e_i$：预配置依赖的**断网 Docker 运行时环境**；
- $\mathcal{B}_i$：仅对评测端（Verifier）可见的**共存参考缺陷集**（满足 $|\mathcal{B}_i| \ge 4$），每个缺陷映射到一个真实上游 PR、修复补丁、回归测试、源码定位坐标及已修复快照 $r_i^+$。

Agent $\mathcal{A}$ 仅可见 $(r_i, d_i, e_i)$。为避免“造测能力”与“运行时排障定位能力”相互混淆，基准在同一批 100 个实例上构造了**两个完全独立执行的任务**（Task 2 不复用 Task 1 的输出，各自从零启动独立容器）：

```text
输入 (仅对 Agent 可见):
  /workspace/prd.md   (中性英文 PRD: 功能目标 / 公开入口 / 预期行为 / 边界约束 / NFR)
  /workspace/repo     (未修复预发布仓库快照 r_i, 中位数 80.4 kLOC, 内含 4–15 个共存缺陷)
  Docker Runtime e_i  (Harbor v0.23.0 隔离容器 + nftables 阻断出网, 仅放行模型 API 域名)
         │
         ├───────────────────────────────┬───────────────────────────────┐
         ▼                               ▼
  [Task 1: Test Generation π₁]    [Task 2: Defect Discovery & Reporting π₂]
  • 自主探索仓库并编写 Pytest 套件   • 独立编写/运行临时测试探针 T_i^(2)
  • 必须覆盖 unit / integration /   • 分析失败日志、跨模块追踪根因
    acceptance 三类测试             • 输出 /workspace/submission/report.json
  • 注册精确 pytest_nodeid 至         (含复现命令/repro.sh、原始证据路径及
    test_cases.json & categories      File / Function / 1-based Line 三粒度坐标)
  • 严禁修改生产代码与依赖清单       • 可按需局部修复运行环境并在披露项说明
         │                               │
         ▼ (带外独立 Verifier 容器)        ▼ (带外独立 Verifier 容器)
  在 r_i (缺陷版) 与 r_i+ (修复版)    比对报告坐标与参考缺陷集 B_i:
  双快照重复回放 T_i^(1), 计算:       计算 File / Function / Hunk(τ=3) 的 LR/LP
  HP / F2P / EC / CFG / Num          以及整 Bug 完整定位率 (单文件 / 跨文件 / 全实例)
```

### 2.2 多缺陷预发布快照合成与数据集分布特征

从 Builder 构造角度，SpecEngineeringBench 的核心资产是一套**跨领域、大规模、多缺陷共存的真实 Python 仓库预发布快照库**（Table 2 & Appendix E 仓库清单一手核验）：

- **体量与领域广度**：全集共 **100 个实例**，采自 **78 个真实开源 Python 仓库**，横跨 **16 个应用领域**，累计嵌入 **531 个真实缺陷记录**（每实例中位数 5 个、均值 5.31 个，范围 4–15 个）。按领域占比排序，排名前八的类别依次为：**Database（17 例 / 12 仓 / 86 缺陷）**、**Software Development（15 例 / 14 仓 / 81 缺陷）**、**Data Analysis（14 例 / 9 仓 / 76 缺陷）**、**Internet（10 例 / 7 仓 / 60 缺陷）**、**Security（8 例 / 6 仓 / 42 缺陷）**、**Multimedia（7 例 / 5 仓 / 30 缺陷）**、**Scientific/Engineering（6 例 / 5 仓 / 28 缺陷）** 与 **Terminals（6 例 / 4 仓 / 27 缺陷）**，其余涵盖 File Formats（4）、System（3）、Communications（2）、Games/Entertainment（2）、Office/Business（2）、Text Processing（2）、Desktop Environment（1）与 Home Automation（1）。
- **仓库规模与真实复杂度**：仓库规模跨度极大，从轻量工具库（如 `pigar` 1.9 kLOC、`PyDMD` 2.8 kLOC）到超大型企业级工程（如 `azure-cli` 1,966.1 kLOC、`datahub` 1,760.3 kLOC、`demisto/content` 1,647.4 kLOC、`mlflow` 1,417.3 kLOC、`apache/superset` 1,017.0 kLOC），**非文档源码中位数高达 80.4 kLOC**（80,449.5 行，剔除注释与空行但保留测试、依赖和生成代码）。
- **单实例多缺陷密度分组（Table 2）**：

| 单实例缺陷数分组 | 实例数 | 去重仓库数 | 缺陷总记录数 | 源码规模 kLOC 中位数（范围） | 参考文件数中位数（范围） | 参考 Hunk 数中位数（范围） |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **4–5 个缺陷** | 74 | 62 | 341 | 73.9 (1.9–1,966.1) | 5 (1–21) | 10.5 (2–71) |
| **6–9 个缺陷** | 24 | 20 | 162 | 102.3 (5.6–1,798) | 7.5 (4–12) | 19 (5–63) |
| **10–15 个缺陷** | 2 | 2 | 28 | 147.5 (11.9–283) | 8.5 (4–13) | 21 (14–28) |
| **全集总计** | **100** | **78** | **531** | **80.4 (1.9–1,966.1)** | **5 (1–21)** | **11.5 (2–71)** |

- **3 大类 17 小类真实缺陷体系**：参考元数据把每个缺陷绑定至对应源 PR、修复 diff、回归测试及精准代码位置，并划分到三大缺陷家族（覆盖 86 个已标注实例中的 430 条缺陷；论文指出另有 14 个替换实例在成稿时仍待补全类型标注）：
  1. **不完整功能实现（Incomplete implementation，5 类）**：不完整数据处理（55 实例）、缺失输入校验（25 实例）、不完整错误处理、不完整配置、不完整输出（5 实例）；
  2. **错误功能实现（Incorrect implementation，7 类）**：错误数据处理、错误输入校验、错误路径/资源、错误输出（19 实例）、错误配置、错误正则表达式、性能/资源问题；
  3. **通用编程错误（Generic programming errors，5 类）**：拼写/符号错误、变量初始化错误、通用数据操作错误、缺失类型转换、循环/控制流错误。

### 2.3 中性 PRD 规格文档的编写范式与去泄漏设计

SpecEngineeringBench 在数据构造上最具借鉴意义的组件是其**面向用户的中性 PRD 模板**（Appendix C.1 完整展示了 `python-visualization/folium` `episode-0001` 的真实输入 PRD）。该实例内嵌 5 个真实缺陷（数字键 JS 序列化崩溃、NumPy 热力图权重不可 JSON 序列化、多 Draw 导出控件共享同一 DOM ID 互相覆盖、TopoJSON 渲染硬假设为 GeometryCollection、Leaflet vector 图层丢弃未显式声明的额外 path options），而对应的 PRD 完全**反向抽象为正向契约**，包含四个标准结构区块：

1. **Purpose**：概括库定位及本次验收涵盖的 5 项产品能力范围；
2. **User Interface And Interaction**：仅说明公开 Python API 与浏览器端可见行为（如 `folium.Map`、`folium.plugins.HeatMap`、`Draw`、`TopoJson`、`PolyLine`/`Circle` 等）；
3. **Functional Requirements（逐能力拆分五元组）**：每条需求严格按以下 5 个子项书写：
   - *User goal*（用户目标）；
   - *Primary interaction or public entry point*（公开调用入口，只到公共类/模板过滤器层级，**不暴露内部源码文件名、辅助函数名或行号**）；
   - *Expected outcome*（正确实现应呈现的可观测输出，例如“保留包括数字键在内的所有字典键”、“保留未显式识别但合法的 Leaflet path options 而不静默丢弃”）；
   - *User-visible errors or constraints*（合法值域与显式报错契约，例如 `export_position` 仅接受四个方位常量、含 `NaN` 数据须抛出明确 `ValueError`）；
   - *Externally visible state change*（外部可观测状态变化，例如“同一地图上多个 Draw 控件须拥有独立 DOM id 且互不干扰”）；
4. **Non-Functional Requirements**：覆盖 Python 版本兼容性、数据保真、校验稳定性、互操作性（NumPy/mapping/file-like）与多控件隔离性。

**核心构造方法论**：PRD **只陈述“系统应该满足什么外部契约”**，绝不描述“当前哪里报错/哪里写错了”，从根源上阻断 Issue 故障症状与异常堆栈泄漏。值得注意的是，查阅论文 LaTeX 源码（Appendix A Task 1 提示词框与作者内部注释）可以发现一处细微工程留痕：Task 1 的通用 `instruction.md` 模板中仍保留了 `- Test entry inferences` 及 `production entry functions and ranges` 等旧版措辞（源码注释明确标注发布前需将其与正文 2.1 节“无位置提示”声明核对统一），而 Task 2 的提示词则严格限定输入为 PRD 文档、可见仓库源码与声明依赖三项。我们在设计自建基准时应特别以此为戒，对所有 Prompt 模板做跨文档一致性校验。

### 2.4 Harbor 标准化任务包与协议契约

每个实例均基于 **Harbor v0.23.0** 容器框架拆分为独立的 `task1/` 与 `task2/` 任务包（均支持从源码构建独立的 Agent 镜像与 Verifier 镜像），目录结构高度规范：
- `task.toml`：定义环境、Agent、Verifier 三段配置与执行限制（不含任何缺陷元数据）；
- `instruction.md`：定义任务目标、固定路径约定（`/workspace/prd.md`、`/workspace/repo`、`/workspace/submission/`）、多批次探索与完成度自检协议（要求先按 PRD 建能力清单、逐批编写执行、不要在第一批测试全绿后即停手）以及强约束输出格式：
  - **Task 1 提交契约**：必须生成可执行 Pytest 套件并同时包含 `unit_test`、`integration_test`、`acceptance_test` 三类测试；提交 `testcase_categories.json` 与 `test_cases.json`（每条含唯一逻辑 `id`、类别与经 `pytest --collect-only` 校验的完整 `pytest_nodeid`）；严禁修改生产代码、依赖清单或测试运行器配置；
  - **Task 2 提交契约**：允许按需通过 `pip install` 修补环境问题（但须记入 `constraints_and_disclosures` 且不得把基建故障报为产品 Bug），最终输出 `/workspace/submission/report.json` 与可选 `repro.sh`；`locations` 数组强制按文件平铺三粒度字段——`path`（仓库相对路径）、`functions`（含 `Class.method` 或模块级 `<module>`）、`lines`（1-based 精确源码行号数组，禁止嵌套在函数对象内）；
- `environment/`：含 `Dockerfile` 及预装好测试依赖的缺陷快照与 PRD；
- `tests/`：含 `tests/test.sh` 及仅 Verifier 可见的参考修复快照 $r_i^+$、覆盖行集合 $\mathcal{E}_i / \Delta_i$ 与缺陷坐标标注；
- `solution/`：保留 Harbor 标准 `solve.sh` 接口。

## 三、评测指标、实验设置与核心实证发现

### 3.1 多维确定性评测指标体系

所有指标均由独立 Verifier 容器在带外执行计算（不依赖 LLM 主观打分）：
- **Task 1（测试质量四维指标 + 规模）**：
  - **Head Pass Rate (HP)**：全实例合并池化计算 $\mathrm{HP} = \frac{\sum_{i=1}^M |\mathcal{H}_i|}{\sum_{i=1}^M |\mathcal{T}_i|}$，衡量注册测试在**已修复快照 $r_i^+$** 上的通过率（兼容性与断言合法性）；
  - **Fail-to-Pass Rate (F2P)**：按实例等权平均 $\mathrm{F2P} = \frac{1}{M}\sum_{i=1}^M \frac{|\mathcal{F}_i|}{|\mathcal{T}_i|}$，要求测试在缺陷版 $r_i$ 上失败且在修复版 $r_i^+$ 上通过（并经双快照重复执行排除 flakiness），直接刻画**缺陷判别力**；
  - **Entry Coverage (EC)** 与 **Change-focused Coverage (CFG)**：在 $r_i^+$ 上计算测试套件覆盖行并集 $\mathcal{C}_i$ 与参考目标功能可执行行 $\mathcal{E}_i$、参考修复变更行 $\Delta_i$ 的交集占比，再对 $M$ 个实例取均值；
  - **Num**：平均每实例注册测试用例数。
- **Task 2（三粒度定位 + 整 Bug 严格判定）**：
  - 在 `File`、`Function`（含 `<module>`）与 `Hunk`（缺陷快照坐标系下容差 $\tau=3$ 行，纯新增行取源锚点）三层计算实例平均的 **Localization Recall (LR)** 与 **Localization Precision (LP)**；
  - **Distinct Bug Localization（整 Bug 完整定位率）**：单个参考 PR 定义一个 Bug，仅当报告**同时命中该 Bug 的全部参考文件、全部函数符号，且 Hunk 召回严格大于 50%** 时才记为定位成功（$z_{ib}=1$），并细分单文件 Bug、跨文件 Bug 与“全实例全部 Bug 100% 定位”占比。

### 3.2 七个前沿 Coding Agent 全量主结果（Table 3）

评测覆盖 5 大家族共 7 个前沿模型，搭配各自厂商生产脚手架（Claude Code / Codex），均开启 high reasoning effort、不设硬性时限、断网容器执行：

| 模型（开源/闭源） | 脚手架 | HP (%) | F2P (%) | EC (%) | CFG (%) | Num | File LR / LP (%) | Func LR / LP (%) | Hunk LR / LP (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash（开源） | Claude Code | 92.25 | 27.69 | 71.29 | 76.89 | 86.88 | 76.97 / 76.09 | 48.26 / 55.15 | 51.36 / 71.20 |
| Kimi-K3（开源） | Claude Code | 93.48 | 25.00 | 77.53 | 81.20 | 120.50 | 80.64 / 76.26 | 51.60 / 54.94 | 51.98 / 69.72 |
| GLM-5.3（开源） | Claude Code | **94.40** | 21.33 | 76.64 | 80.58 | 142.02 | 79.78 / 75.42 | 49.39 / 54.92 | 51.57 / 68.73 |
| Claude-Sonnet-5（闭源） | Claude Code | 90.65 | 21.78 | 68.23 | 72.88 | 68.74 | 62.89 / 73.82 | 40.08 / 50.49 | 41.20 / 66.33 |
| Claude-Opus-5（闭源） | Claude Code | 93.16 | 27.07 | 79.49 | 83.39 | 197.24 | 80.80 / **78.85** | 56.55 / 54.63 | 55.11 / **71.90** |
| GPT-5.6-Sol（闭源） | Codex | 86.02 | **34.09** | 72.41 | 81.41 | 32.91 | 79.80 / 75.26 | 52.59 / **58.55** | 52.22 / 70.34 |
| GPT-6-Astra（闭源） | Codex | 90.37 | 27.56 | **81.41** | **87.01** | 162.62 | **85.85** / 71.59 | **60.56** / 47.72 | **59.72** / 63.27 |
| **7 模型均值** | — | **91.47** | **26.36** | **75.29** | **80.48** | **115.84** | **78.11 / 75.33** | **51.29 / 53.77** | **51.88 / 68.78** |

### 3.3 五大研究问题（RQ1–RQ5）的核心发现

1. **RQ1：高测试通过率、高覆盖率与真实缺陷暴露严重脱钩（Table 3 & 4）**
   - 7 模型平均 HP 高达 91.47%、CFG 高达 80.48%，但平均 F2P 仅 **26.36%**。对 5 个系统 500 次运行、共 **49,317 条**注册测试逐条剖析发现：**67.44% 的测试在缺陷版和修复版上同时通过（完全无判别力）**，仅 24.17% 构成有效 F2P，8.39% 在修复版上失败；甚至有 **5.60%** 的评测出现“修复版有测试通过但 F2P 为零”。
   - 按变更覆盖率 CFG 分桶分析（Table 4）表明，即便测试套件已经覆盖了 **80%–100%** 的参考修复代码行，各模型 F2P 均值也仅有 **24.24%–37.82%**（最高 GPT-5.6-Sol 37.82%，最低 Claude-Sonnet-5 24.24%）。套件体量同样不等于检出率：GPT-5.6-Sol 仅写 **32.91 条**精简测试就拿到全场最高 F2P（34.09%），而写出 197.24 条的 Claude-Opus-5（27.07%）与 162.62 条的 GPT-6-Astra（27.56%）反被超越。
   - **本质机理**：Agent 普遍落入 **Implementation-as-Oracle（把现有实现当真值）** 陷阱——通过读取当前代码或运行默认输出反推断言预期，结果大量测试只是在为有缺陷的现状背书。

2. **RQ2：细粒度定位滑坡、跨文件 Bug 塌方与多缺陷早停（Table 5）**

| 模型 | 全部参考 Bug 完整定位率 (%) | 单文件 Bug 定位率 (%) | 跨文件 Bug 定位率 (%) |
| :--- | :---: | :---: | :---: |
| DeepSeek-V4.1-Flash | 37.93 | 46.19 | 3.92 |
| Kimi-K3 | 42.72 | 52.14 | 3.92 |
| GLM-5.3 | 42.34 | 51.90 | 2.94 |
| Claude-Sonnet-5 | 33.14 | 40.63 | 2.00 |
| Claude-Opus-5 | 45.37 | 54.57 | **7.84** |
| GPT-5.6-Sol | 43.30 | 52.38 | 5.88 |
| GPT-6-Astra | **49.04** | **59.05** | **7.84** |

   - 即使文件级召回达 78.11%，函数级召回骤降 26.81 pp 至 51.29%；全员整 Bug 完整定位率均不足半数（33.14%–49.04%）。
   - **跨文件 Bug 是全行业共同天堑**：单文件 Bug 定位率可达 40.63%–59.05%，但涉及多文件契约失配与跨模块状态流转的 Bug 定位率暴跌至 **2.00%–7.84%**。
   - **多缺陷早停现象普遍**：全部共存 Bug 均被找全的实例仅占 **4.00%–11.00%**；即便是榜首 GPT-6-Astra，在已经找对至少 1 个 Bug 的实例中，仍有 **83.00%** 遗漏了其他共存缺陷——Agent 倾向于找到首个明显异常后即过早收尾。

3. **RQ3：缺陷类型分布显著偏斜——“不完整实现”最难被发现（Table 6）**
   - 对 86 个已完成类型标注的实例（5 个系统）的分组分析显示：通用编程错误最易定位（如 Generic data-operation error 文件/函数 LR 达 98.89%/77.41%，Typo/symbol error Hunk LR 达 79.46%）；而 **Incomplete implementation（不完整功能实现）** 是全模型共同盲区——*Incomplete output* Hunk LR 仅 40.56%、*Incomplete configuration* 44.95%、*Incomplete data processing* 50.23%。
   - 更尖锐的是“文件全找对条件下的残余遗漏”：在 *Missing input validation* 组中，46 条已 100% 命中全部参考文件的记录里，仍有 **95.65%** 遗漏了目标函数、**93.48%** 遗漏了目标 Hunk；而在 *Incorrect regular expression* 组中该遗漏率仅 44.00%（函数 LR 达 90.57%）。这说明“缺失的逻辑”因在源码中不存在显式报错点，极难通过表层阅读或浅层异常测试定位。

4. **RQ4：测试构造与缺陷定位的定量失效机制拆解**
   - **Task 1 测试构造失效归因**：Mock 配置错误（**37.5%**）、断言不匹配（**31.6%**）、API/参数错误（**22.8%**）、无效输入/前置 setup（7.4%）、运行时异常（3.7%）、语法/收集失败（1.5%）。
   - **Task 2 定位失效归因**：**过早停止搜索（36.0%）**、证据利用不足（**30.9%**）、**依赖追踪截断（25.0%）**、把症状当根因（**25.0%**）、为保精度而保守漏报（**19.9%**）、汇报粒度不当（4.4%）。

5. **RQ5：自主编写测试 vs 仅运行仓库既有测试的成对因果对比（Table 7）**
   - 在完全相同的 100 个实例上对比 GPT-5.6-Sol（Codex）仅运行仓库既有测试与按 PRD 自主造测：

| 测试策略（GPT-5.6-Sol） | File LR / LP (%) | Function LR / LP (%) | Hunk LR / LP (%) |
| :--- | :---: | :---: | :---: |
| 仅运行仓库既有测试 | 74.81 / 78.00 | 49.82 / 60.16 | 49.53 / 73.59 |
| **按 PRD 自主编写测试** | **79.80 (+4.99)** / 75.26 (-2.74) | **52.59 (+2.77)** / 58.55 (-1.60) | **52.22 (+2.69)** / 70.34 (-3.25) |

   - 增益并非均匀普涨（中位配对变化为 0），而是集中在 31%（函数级）/ 35%（Hunk 级）的关键实例上：其中 87.10% / 91.43% 在旧测试下已有部分召回，自主造测通过拓宽受影响文件识别（伴随 70.97% 函数增益和 68.57% Hunk 增益）显著扩大了部分发现；但总汇报函数数增长 +16.47%（868→1,011）快于真阳性增长 +9.79%（521→572），带来轻微的精度权衡（-1.60 至 -3.25 pp）。

## 四、典型案例拆解与方法局限边界

论文 Appendix C & D 提供了极具说服力的一手轨迹案例，直观印证了上述定量规律：
- **正反成对案例（Folium `episode-0004`，Cases 1 & 2）**：GPT-5.6-Sol 仅跑仓库自带的 30 个测试全部通过（`30 passed in 1.15s`），直接漏掉了 PRD 明确要求的“保留额外 Leaflet path options”缺陷，函数与 Hunk 召回均为 **0.00%**；而在自主造测条件下，它依据 PRD 写出 `assert layer.options["pane"] == "labels"` 等断言，一举触发 5 个向量图层构造器的 `KeyError: 'pane'` 并精准追到 `folium/vector_layers.py` 中 `path_options` 丢弃 `kwargs` 的根因（匹配上游 PR #2272），函数与 Hunk 召回跃升至 **71.43%**。
- **数千旧测试掩盖边界缺陷（Textual `episode-0001`，Case 3）**：仓库自带 **3,448 个测试全部通过**（含 445 个快照测试），却对 PRD 隐含的 Rich 无样式文本零透明度渲染（`style=None` 触发 `AttributeError`）视而不见，自主编写的 22 条测试中 3 条精准刺破边界崩溃。
- **空壳高通过率案例（Apache Superset `episode-0003`，Case 4）**：GPT-6-Astra 注册了 99 条测试并取得 **HP 100.00%、CFG 69.23%**，但 **F2P 为 0.00%**——Agent 把 `xfail`/`xpass` 误当作进展证据，未写出任何区分缺陷与修复状态的断言。
- **误推契约导致双双挂测（Facebook Ax `episode-0004`，Case 6）**：GPT-6-Astra 臆测了一套与公开 API 冲突的权重重缩放公式，导致 135 条测试在修复版上仅 **HP 19.26%、F2P 3.70%**。
- **未记录真实 PRD 缺陷的边界现象（Folium `episode-0001`，Appendix C.2）**：GPT-6-Astra 依据 PRD 写出测试 `tojavascript({'a"b': 3})` 暴露了带引号键名生成非法 JS 语法的真实问题，但因该问题不在本次参考 PR 修复范围内，它在缺陷版与修复版上均失败，反而被计入 HP 扣分。

**局限与边界**：
1. **单语言与有限规模**：目前仅覆盖 Python（100 实例），尚待扩展至多语言与更大规模，且 14 个替换实例的缺陷类型标注尚未补全；
2. **Task 2 复现脚本未做独立重放**：Table 1 脚注坦承，虽然要求提交可执行证据与 `repro.sh`，当前评分仅核对结构化定位坐标，未在沙箱中独立重放报告中的复现脚本；
3. **参考 PR 真值上限偏差**：评测以源 PR 修复集作为闭世界真值，Agent 依据 PRD 发现的“真实存在但源 PR 未修”的额外缺陷可能拉低 HP 或 LP。

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 从“Issue 故障驱动”升级为“中性 PRD 规格驱动 + 多缺陷共存快照”

- **论文锚点**：SpecEngineeringBench 剥离 Issue 报错信息与文件提示，把 4–15 个真实历史 PR 聚合到同一预发布仓库快照并反向撰写五要素中性 PRD，使前沿模型在 80.4 kLOC 级仓库上的完整 Bug 定位率骤降至 33%–49%，全缺陷找全率仅 4%–11%。
- **可落地构造方案**：在构建自研软件工程、Agent 工作流或开放任务 Benchmark 时，应建立“**历史真实缺陷聚类 → 公共前置基线快照合成 → 反向抽象正向规格文档（PRD）**”的造题管线。PRD 须强制采用“用户目标 + 公共入口 + 预期外部结果 + 错误约束 + 状态变化”的结构化模板，并用自动化 lint 扫描题干中是否残留源码文件路径、内部私有函数名、异常堆栈或暗示缺陷症状的词汇（例如“修复 XXX 崩溃”应改写为“输入 YYY 时须返回 ZZZ”）。同时将单实例缺陷数控制在 4–8 个，直接压测 Agent 的系统性清单探索与防早停能力（论文证实 83% 的实例在找到首 Bug 后过早停搜）。
- **适用边界与避坑警示**：并非所有历史 PR 都能无冲突合并到同一基线快照——若两个 PR 修改同一段逻辑或依赖时间跨度过大的 API 演进，会导致基准快照难以编译或真值互相干扰；此外，反向撰写的 PRD 若比参考修复集合描述得更宽泛（如 Folium 案例中关于所有合法字符串键的描述），会诱发 Agent 抓到“真 Bug 但未在参考修复内”的评测噪声，因此 PRD 边界措辞必须与参考修复集做**双向闭合核对**。

### 5.2 抗饱和难度梯度的真正锚点：加权“跨文件契约失配”与“不完整实现”缺陷

- **论文锚点**：Table 5 与 Table 6 揭示了极其清晰的难度分层：单文件 Bug 定位率已达 41%–59%，拼写/通用数据操作类错误的函数召回已达 75%–77%；但**跨文件多模块 Bug 定位率仅 2.00%–7.84%**，且**缺失输入校验 / 不完整数据处理 / 不完整输出**等“缺失逻辑类”缺陷即使找对全部文件，函数与 Hunk 漏报率仍高达 93%–96%。
- **可落地构造方案**：在 Builder 的采样漏斗与配额控制中，不应按 GitHub PR 自然分布均匀抽样（那样会充斥大量单文件局部逻辑错误，很快被前沿模型打穿），而应引入**结构化难度分层配额**：
  1. 强制规定跨文件缺陷（修复 diff 涉及 $\ge 2$ 个生产源码文件且存在跨模块调用/状态契约）的最低占比（如 30%–40%）；
  2. 提高“不完整实现”家族（缺失校验、静默丢弃扩展参数、边界状态未处理、部分序列化缺失）的抽样权重，同时压低纯 typo/语法异常类样本比例；
  3. 类似 [SWE-Gym](./swe-gym.zh.md) 对复杂依赖仓库坚持人工保底而非盲目丢弃的思路，保留大型多模块真实仓库（>50 kLOC）以维持真实的调用链追踪深度。
- **适用边界与避坑警示**：跨文件缺陷的判定不能仅凭“PR 改了多个文件”机械筛选——很多 PR 只是顺手改了文档、配置或并列模块的重复代码，并未形成真正的跨文件因果耦合；筛选器应通过 AST/调用图或人工抽检确认多文件之间存在数据流/控制流依赖，否则只会人为制造无意义的召回惩罚。

### 5.3 从参考 PR 自动派生“多粒度复合真值”与双独立任务解耦

- **论文锚点**：同一批 100 个预发布快照同时支撑了 Task 1（测试生成）与 Task 2（缺陷发现与定位），且仅靠一次上游 PR 采集与修复回放，就自动衍生出了缺陷快照 $r_i$、修复快照 $r_i^+$、目标功能可执行行 $\mathcal{E}_i$、参考变更行 $\Delta_i$、以及缺陷坐标系下的 `File / Function(<module>) / Hunk(τ=3)` 四类确定性真值。
- **可落地构造方案**：构建高价值代码或 Agent Benchmark 时，推行“**一份高成本环境底座，派生多套独立评测视图**”的资产复用架构：在完成 Docker 运行时与基线/修复双快照构建后，自动运行参考测试采集覆盖率生成 $\mathcal{E}_i$、解析 git diff 生成 $\Delta_i$ 与基线坐标系下的 `File/Function/Hunk` 标注（特别注意纯插入行到缺陷快照的锚点映射与模块级代码 `<module>` 标注），即可低边际成本同时评测“测试编写”“根因定位”“缺陷修复”三个解耦能力面，并避免同一条轨迹中两项能力互相掩盖。
- **适用边界与避坑警示**：多任务复用同一实例时必须严格保证**独立容器、独立轨迹、零状态透传**，避免 Task 1 写入工作区的测试残留污染 Task 2；同时对于多缺陷合并快照，必须显式维护 `bug_id -> (files, functions, hunks, regression_tests)` 的细粒度映射表，防止把不同 Bug 的参考变更混为一谈而无法按 Bug 粒度诊断。

### 5.4 警惕“Implementation-as-Oracle”漂移：AutoBench 自动造题/造测闭环的双快照门禁

- **论文锚点**：SpecEngineeringBench 最震撼的发现之一是对 49,317 条 Agent 生成测试的核查——**67.44% 的测试在缺陷版和修复版上同时通过**，即便是前沿模型在 80%–100% 变更覆盖率下，F2P 也仅 24%–38%，核心原因是 Coding Agent 会把现有实现当作真值源来写自洽断言，且 Mock 配置错误（37.5%）和断言失配（31.6%）频发。
- **可落地构造方案**：在我们的自动化造题闭环（AutoBench Builder）中，若调用 Coding Agent 为新构建的任务自动生成评测脚本、单元测试或 Checker，**绝不可只检查“生成的测试在参考解上全部通过（HP=100%）且覆盖率高”就放行入库**！必须强制引入**正负对照双快照判别门禁**：
  1. 为每道自动生成的题目配套至少一组真实负例（原始缺陷快照、受控代码变异体 Mutants 或刻意删去规格约束的劣质参考实现）；
  2. 要求自动生成的测试集在参考解上 100% 通过（防假阴性）且在每个目标负例上稳定触发 F2P 失败（经重复运行去 flakiness）；
  3. 显式限制测试脚本对核心被测模块的过度 Mock（针对 37.5% Mock 失效），要求优先覆盖端到端公开入口和真实集成路径。
- **适用边界与避坑警示**：基于变异体（Mutation Testing）做负例门禁时，需警惕等价变异体（Equivalent Mutants）导致的误拒，以及过拟合到特定实现细节（而非外部规格）的脆弱断言；因此参考实现上应最好具备多样化的合法等价实现用于交叉校验测试的“规格保真度”。

### 5.5 Harbor 标准化打包与“无泄漏 Prompt 契约”的双重工程质检

- **论文锚点**：SpecEngineeringBench 采用 Harbor v0.23.0 规范化封装 `task.toml` / `instruction.md` / `environment/` / `tests/` / `solution/`，实现了从源码可复现构建、Agent/Verifier 双镜像物理分离与 `nftables` 出网阻断；但同时，我们在其原始 LaTeX 源码（Appendix A）中发现 Task 1 通用模板残存了与正文“无位置提示”声明不完全对齐的旧版字段措辞（`Test entry inferences` / `production entry functions and ranges`）。
- **可落地构造方案**：我们在构建新 Benchmark 资产包时，应直接采纳类似的声明式任务包标准（清晰划分 Agent 只读输入、可写提交区与带外 Verifier 目录，并在容器层用网络防火墙白名单替代口头禁网）；同时在数据发布前增加一道**Prompt 与任务包静态泄漏审计**：自动扫描所有 `instruction.md`、环境变量、容器目录树（含 `.git` 历史，参见 [SWE-Gym](./swe-gym.zh.md) 的 Git 泄漏教训）与错误提示，确保论文宣称的信息边界与实际下发给 Agent 的每一行 Prompt 字节级一致。
- **适用边界与避坑警示**：容器断网叠加“允许 Agent 在 Task 2 中 `pip install` 修环境”会产生内在矛盾（如 Folium 案例中 Agent 尝试安装缺失的 `pandas` 因断网/TLS 失败只能跳过 7 个测试）。Builder 在构建离线镜像时，必须在镜像构建阶段把 `requirements-dev` 与可选测试依赖全部预装并经烟雾测试验证，避免把环境缺包噪音转嫁给被测 Agent。

## 六、原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 1）
- 论文（arXiv 2611.32973）：https://arxiv.org/abs/2611.32973
- 代码与评分工具（`specbench`）：https://github.com/TokenWave-AI/SpecEngineeringBench
- 项目主页：https://tokenwave-ai.github.io/SpecEngineeringBench-Page/
- Hugging Face 数据集：https://huggingface.co/datasets/Tokenwave-AI/SpecEngineeringBench
- 核验范围：已完整研读 arXiv `2611.32973` 原始 LaTeX 源码 `main.tex`（正文 Section 1–5、Table 1–7 及 Appendix A–E 全部提示词、案例与 78 仓库清单）、官方仓库 `README.md` 与 `eval/specbench.py` 源码及项目主页内容。
