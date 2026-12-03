---
title: "SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents"
short_name: SWE-Craft
year: 2026
authors: Anonymous (ICLR 2027 Submission 21480)
tags:
  - 自动造题闭环
  - 行为探针与筛选
  - 任务设计
category: 19-auto-benchmark
one_liner: 利用源码锚定代码属性图定位编程智能体薄弱点，按能力目标解耦规范、构建与验证合成多类型任务。
links:
  paper: https://openreview.net/forum?id=JtQbtZVoHo
---

# SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents

[English](./swe-craft.md) | **中文**

> **核心提要**：SWE-Craft（ICLR 2027 在审高分论文，OpenReview Submission 21480，均分 3.00）系统提出了**目标条件化软件工程任务合成（Target-Conditioned SWE Task Synthesis）**范式，直击现有合成管线（如 `SWE-smith` 随机代码扰动、`BugPilot` 副产物式破测）“能扩量却难控工程能力分布”的结构性痛点。其核心创新在于把**造题前置为“薄弱点诊断 → 代码属性图定位 → 规范驱动构建”闭环**：先通过模型辅助分析与人工综合对基座模型失败轨迹做弱项画像，定义包含大类、细分子类、行为焦点与结构推理跨度的四维**能力目标（Capability Target）**；再借助**源码锚定代码属性图（Source-Linked CPG）**沿函数调用、控制流、数据流与状态访问边跨函数、跨文件发现功能模块，由任务设计智能体输出同时约束**必需行为（Required Behaviors）**与**保持行为（Preserved Behaviors）**的显式规范，驱动 `bug-fixing`、`feature-addition` 与 `feature-enhancement` 三类可执行任务的独立构建与单元测试验证，并筛选高质量 `GLM-5.2` + OpenHands 教师轨迹用于 SFT。在源盲审 LLM 审计中，SWE-Craft 与共享任务画像的对齐分高达 **93.16/100**（远超 SWE-smith 的 **53.36** 与 BugPilot 的 **42.67**）；仅用 **1,500 条**轨迹微调 `Ling-3.0-flash-base`，即在 **SWE-bench Pro** 与 **SWE-bench Multilingual** 上分别取得 **46.88%** 与 **68.00%** Pass@1（较基座 +7.80 / +11.33 pp，超越 SWE-smith +2.74 / +3.55 pp、BugPilot +2.05 / +3.00 pp），并在难度匹配无靶向基线（44.92%）与无图搜索消融（45.55% / 66.11%）上保持稳定优势。

---

## 一、研究动机与问题形式化：从“随机扰动铺量”走向“能力靶向造题”

可执行软件工程（SWE）任务为评测与训练编程智能体提供了可控的闭环环境，但构建高含金量任务长期受困于两条路径的权衡：手工采编真实 GitHub PR 成本高昂且难以按需覆盖特定能力短板；而以 `SWE-smith`、`BugPilot` 为代表的自动化合成方案虽然能够低成本扩充题目规模，却缺乏对**所合成数据究竟承载了何种工程实践与推理模式**的精细控制：

- **随机/局部扰动管线（如 `SWE-smith`）**：通过对函数体施加语法或逻辑变异并检测既有测试是否失败来批量出题。这类任务天然偏向单函数局部改动，难以稳定构造跨模块状态传递、配置一致性或复杂错误传播场景，且合成出的缺陷往往带有“人工注入痕迹”。
- **副产物式故障诱发（如 `BugPilot`）**：指示智能体在仓库中尝试新增功能并收集其“意外破坏既有测试”的失败补丁作为故障任务。相比直接扰动更贴近真实开发流，但故障类型高度依赖智能体试错的偶然分布，无法按需定向补齐目标模型最缺的短板能力。

### 1.1 目标条件化任务合成与四维能力目标（Capability Target）

SWE-Craft 将任务生成重新形式化为**目标条件化合成（Target-Conditioned Synthesis）**：不再是“先随机制造代码破坏、事后再看撞出了什么题”，而是**在任何代码构建动作开始之前，先由显式能力目标（Capability Target）定义期望考察的模型行为与推理机制**。在实验中，能力目标来源于对基座模型（`Ling-3.0-flash-base`）真实运行轨迹的**模型辅助错误分析与人工综合（model-assisted analysis and human synthesis）**。

每个能力目标可形式化表示为四元组 $c = (\tau_{\text{type}}, \tau_{\text{sub}}, \beta_{\text{focus}}, \sigma_{\text{scope}})$：

| 目标维度 | 符号 | 核心语义 | 论文实证示例 |
| :--- | :---: | :--- | :--- |
| **大类任务类型（Broad Task Type）** | $\tau_{\text{type}}$ | 规定软件工程变更的宏观形态 | `bug-fixing`（缺陷修复）、`feature-addition`（功能新增）、`feature-enhancement`（功能增强） |
| **细分子类（Finer Task Subtype）** | $\tau_{\text{sub}}$ | 锚定具体工程问题子类型 | 配置相关性缺陷（configuration-related bugs）、输入校验错误（input-validation errors） |
| **行为焦点（Behavioral Focus）** | $\beta_{\text{focus}}$ | 指定待锤炼的智能体操作或容错能力 | 错误恢复（error recovery）、配置一致性维护、结果/异常透传 |
| **结构推理跨度（Structural Reasoning Scope）** | $\sigma_{\text{scope}}$ | 限定求解必须跨越的代码依赖深度 | 跨执行路径推理（reasoning across execution paths）、跨函数/跨文件模块协作 |

围绕基座模型在 SWE-bench 轨迹中暴露的高频短板，论文在评估与反驳实验中重点剖析了两类结构化弱项子集：
1. **配置一致性（Configuration Consistency, CFG）**：跨越项目初始化、环境变量、工作目录状态及多模块配置解析/继承的一致性维护（SWE-bench Pro 对应评估子集 **387 题**）；
2. **结果与错误传播（Result/Error Propagation, RES）**：异常对象、返回值契约与错误上下文在多层调用栈及模块边界间的精确透传，防止静默吞错或未处理崩溃（SWE-bench Pro 对应评估子集 **341 题**）。

---

## 二、核心造题管线：源码锚定 CPG 探索与“规范–构建–验证”三段解耦

要让一个抽象的“能力目标”在陌生开源仓库中精准落地为结构自洽、前驱状态合理（predecessor plausible）、且带可靠单元测试的任务，单靠平面文本搜索（`Read` / `Grep` / `Glob` / `LSP` / `Bash`）远远不够——文本检索只能召回局部符号，智能体必须自行在上下文窗口里手工拼凑跨文件调用链与共享状态，极易漏掉隐蔽副作用或编造不存在的依赖。SWE-Craft 的端到端造题管线由四大耦合阶段构成：

```text
[阶段 0：弱项画像] Base Model 失败轨迹 ──(模型辅助分析 + 人工综合)──▶ 四维能力目标 c = (Type, Subtype, Focus, Scope)
                                                                                 │
                                                                                 ▼
[阶段 1：图引导设计] 开源仓库 ──▶ Source-Linked CPG (节点=程序构造; 边=调用/控制流/数据流/状态访问 + 源码行号锚点)
                                         │
                                         ▼ (Task Design Agent 沿边探索跨函数/跨文件功能模块 + 核验源码证据)
                             显式任务规范 Task Spec = { 目标行为 Required Behaviors + 保持行为 Preserved Behaviors }
                                         │
                 ┌───────────────────────┼───────────────────────┐ (按任务类型分流，构建与验证严格解耦)
                 ▼                       ▼                       ▼
[阶段 2：三轨独立构建与验证]
         Bug-Fixing 轨           Feature-Addition 轨      Feature-Enhancement 轨
   (构造合理故障前驱 + 测试)   (剥离/设计待增功能 + 测试)   (构造能力增强需求 + 测试)
                 └───────────────────────┼───────────────────────┘
                                         ▼ (单元测试执行验证 + 规范一致性核查)
[阶段 3：教师轨迹采样与筛选] 合格可执行任务 ──▶ GLM-5.2 + OpenHands SDK (v1.22.1) 求解 rollout
                                         │
                                         ▼ (求解成功校验 + 轨迹质量筛选 Quality Screening)
                             高质量监督轨迹集 (1,500 / 4,500 条) ──▶ Assistant-Only Loss SFT (Ling-3.0-flash / Qwen3-14B)
```

### 2.1 源码锚定代码属性图（Source-Linked CPG）如何赋能跨模块定位

沿袭 Yamaguchi et al. (2014) 的代码属性图形式化，SWE-Craft 为目标仓库构建**源码锚定代码属性图（Source-Linked CPG）** $G = (V, E, \phi)$：
- **节点 $V$**：表征程序构造单元（函数、类、方法、语句块、配置/状态实体等）；
- **有向类型边 $E$**：显式编码四类关键程序结构关系——**函数调用（calls）**、**控制流（control flow）**、**数据流（data flow）**与**状态访问（state access）**；
- **源码定位映射 $\phi$**：将图中每条结构连接精确锚定回原始文件与代码位置。

与仅配备 `Read`、`Grep`、`Glob`、`LSP`、`Bash` 的平面搜索智能体（即消融实验中的 `No-Graph` 变体）相比，Source-Linked CPG 给**任务设计智能体（Task Design Agent）**带来两项不可替代的工程收益：
1. **跨文件功能模块发现**：通过追踪 `calls` 与 `shared-state` 边，设计智能体能从单个入口直接顺藤摸瓜锁定共同实现某一业务语义的跨函数、跨文件子图（Functional Module），而非局限于单文件字面匹配；
2. **源码证据即时交叉核验**：由于图关系直连源码坐标，设计智能体可随时回看支撑每条依赖关系的真实源码，校验自己对模块行为与副作用的推断，显著减少“拍脑袋设计不可实现或自相矛盾需求”的幻觉率。

### 2.2 显式任务规范：把“改什么”与“不能改坏什么”提前写死

任务设计智能体将 CPG 定位出的仓库真实子图与输入的能力目标 $c$ 进行匹配后，**并不直接动手改仓库代码**，而是先产出一份结构化的**任务规范（Task Specification）**：
- **必需行为（Required Behaviors）**：精确界定解题后系统在目标能力维度上必须满足的新增或修复行为，确保问题直击目标弱项（如跨层异常透传或配置同步）；
- **保持行为（Preserved Behaviors）**：显式列出周围模块及关联路径上必须维持不变的契约与边界条件，防止构造出的任务沦为“破坏性重写”，同时为后续回归测试划定保护边界。

这份任务规范随后作为唯一上游契约，驱动**相互独立的构建（Construction）与验证（Validation）阶段**，并覆盖 `bug-fixing`、`feature-addition` 与 `feature-enhancement` 三类任务形态（突破了既往合成管线几乎只造 Bug 修复题的单一局限）。在实现栈上，论文采用 **`GLM-5.2` 配合 `Claude Code`** 驱动任务合成全流程；待任务经可执行单元测试验证通过后，再使用 **`GLM-5.2` 驱动 `OpenHands SDK (v1.22.1)`** 在容器沙箱中真实执行查码、改码、跑测，收集多步交互轨迹，经过解对校验与**轨迹质量筛选（Quality Screening）**后，以 **assistant-only loss** 对学生模型做监督微调（SFT）。

---

## 三、质量审计、下游实证与同行评议检验

### 3.1 源盲审任务画像对齐与结构复杂度（Table 1 & Figure 3）

为了评估合成任务本身是否真正契合预定义能力画像且具备真实工程质感，论文设计了**源盲审 LLM 审计（Source-Blinded LLM Audit）**：隐藏任务来源方法标签，由 `GLM-5.2`（并在 Rebuttal 中引入独立跨家族模型 **`Kimi-K3`** 复核）依据共享任务画像，从**目标连贯性（Coherence）**、**前驱与场景合理性（Predecessor Plausibility）**、**行为跨度（Behavioral Scope）**、**因果耦合（Causal Coupling）**、**修复深度（Repair Depth）**、**测试对齐度（Test Alignment）**与**防泄漏（Leakage Avoidance）**等维度综合打分。

| 合成方法 | 共享画像对齐分（0–100） | 相对 SWE-Craft 差距 | Figure 3 / Table 1 质性特征对比 |
| :--- | :---: | :---: | :--- |
| **SWE-Craft（本文）** | **93.16** | — | 连贯性、合理性、测试对齐度全面领先；防泄漏与 BugPilot 持平；补丁修改跨度更广、教师求解步数与修复努力度更高 |
| **SWE-smith** | 53.36 | −39.80（原文报 39.79） | 局部扰动特征明显，难以贴合跨模块能力画像，补丁影响面较窄 |
| **BugPilot** | 42.67 | −50.49 | 依赖功能试错副产物，任务形态与预设能力目标偏离最大，但防泄漏表现较好 |

### 3.2 下游 SFT 性能、无图消融与弱项靶向验证（Table 2 & Rebuttal）

论文以 `Ling-3.0-flash-base` 为学生基座，在统一 **1,500 条**高质量教师轨迹预算下比较不同数据合成方法在 **SWE-bench Pro**（长程复杂企业级仓）与 **SWE-bench Multilingual（ML）**（多语言仓库）上的 Pass@1 表现；并结合 OpenReview 审稿反馈补充了**难度匹配无靶向基线**、**无图搜索消融（`No-Graph`）**及 **CFG / RES 专项弱项子集**拆解：

| 训练数据合成方法（均微调 `Ling-3.0-flash-base`） | SWE-bench Pro Pass@1 (%) | SWE-bench ML Pass@1 (%) | Pro 相对基座增益 | ML 相对基座增益 |
| :--- | :---: | :---: | :---: | :---: |
| **Base model（微调前基座）** | $39.08 \pm 0.62$ | $56.67 \pm 1.73$ | — | — |
| **SWE-smith（1,500 轨迹）** | $44.14 \pm 0.83$ | $64.45 \pm 0.69$ | +5.06 pp | +7.78 pp |
| **BugPilot（1,500 轨迹）** | $44.83 \pm 0.21$ | $65.00 \pm 0.33$ | +5.75 pp | +8.33 pp |
| **Difficulty-Comparable Untargeted（难度匹配无靶向，Rebuttal）** | 44.92 | — | +5.84 pp | — |
| **SWE-Craft（No-Graph：`Read/Grep/Glob/LSP/Bash`）** | 45.55 | 66.11 | +6.47 pp | +9.44 pp |
| **SWE-Craft（Full：CPG 图引导，1,500 轨迹）** | **46.88** | **68.00** | **+7.80 pp** | **+11.33 pp** |

针对审稿人（Reviewer 3Na4、2zeZ）关于“增益是否仅仅来自题目更难、而非真正修补了目标弱项”的核心质疑，作者在 Rebuttal 中给出了两个靶向弱项子集的逐项对照：

| SWE-bench Pro 靶向弱项子集 | 题数 | Base Model | SWE-smith | Difficulty-Matched | **SWE-Craft（Full）** | 相对难度匹配基线净增 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **CFG（配置一致性）** | 387 | 34.45% | 38.07% | 38.76% | **41.77%** | **+3.01 pp** |
| **RES（结果/错误传播）** | 341 | 34.02% | 39.20% | 39.88% | **41.74%** | **+1.86 pp** |

上述数据清晰剥离了三层因果贡献：
1. **靶向弱项胜过单纯拉难**：即使把无靶向任务的难度拉齐到与 SWE-Craft 可比（`Difficulty-Matched` 44.92%），仍落后 SWE-Craft（46.88%）**1.96 pp**，且在 CFG 与 RES 两大弱项切片上差距进一步拉大至 **+3.01 pp** 与 **+1.86 pp**；
2. **显式图结构胜过强工具链搜索**：即便给 `No-Graph` 变体配齐 `Read/Grep/Glob/LSP/Bash` 全套现代代码检索工具，引入 Source-Linked CPG 仍能带来 **+1.33 pp（Pro）** 与 **+1.89 pp（ML）** 的稳健提升；
3. **跨架构与规模泛化**：Rebuttal 证实将训练轨迹扩增至 **4,500 条**以及切换至稠密架构 **`Qwen3-14B`** 后，SWE-Craft 的领先优势依然保持。

### 3.3 同行评议争议与局限边界（ICLR 2027 OpenReview）

OpenReview 匿名评审（3 位审稿人：`Fq8k` 4 分 Clear Accept [Conf 4]、`3Na4` 3 分 Weak Accept、`2zeZ` 2 分 Weak Reject，均分 **3.00**，三位 Soundness 均为 2）精准点出了该范式在工程落地中必须正视的边界：
- **弱项诊断仍含人工综合环节**：能力目标源于“模型辅助分析 + 人工综合”，尚未实现完全端到端无人干预的自动弱点聚类与闭环演化；
- **CPG 构建与多语言维护成本**：构建包含控制流、数据流与状态访问边的源码锚定 CPG 在非主流语言或高度动态反射/宏展开仓库上存在静态分析盲区，容易漏边或构建失败；
- **管线复杂度与表述密度高**：Reviewer 2zeZ 指出从图提取到任务规范再到三轨构建验证的链路较重，工程复现与调试门槛明显高于轻量级变异管线。

---

## 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 用“失败轨迹诊断 + 四维能力目标”取代漫灌式合成，专打高价值薄弱子域
- **论文/一手锚点**：SWE-Craft 先从基座模型轨迹诊断出 CFG（387 题）与 RES（341 题）等高频弱项，再用四维能力目标指导造题，在 SWE-bench Pro 上比同等难度的无靶向基线高出 **1.96 pp**，在 CFG 子集上更是净超 **+3.01 pp**。
- **落地做法**：在构建自研评测集或后训练数据闭环时，先跑一轮前沿模型基线失败样本聚类，把错因结构化为 `(任务大类, 工程子域, 行为焦点, 跨模块推理深度)` 能力矩阵，为每个薄弱格点配发明确配额，而非按仓库热度均匀撒网。
- **适用边界与避坑**：切忌直接拿公开评测集（如 SWE-bench 测试集）的错题细节反推合成规则导致变相过拟合或数据泄漏；弱项诊断应基于内部开发集或真实线上部署轨迹（参考同类工作中的轨迹挖矿思路），且需保留一定比例的通用探索配额防止能力窄化。

### 2. 把 Source-Linked CPG 封装为造题 Agent 的结构导航底座，破解单文件浅层题魔咒
- **论文/一手锚点**：即便无图基线已配备 `Read/Grep/Glob/LSP/Bash`，加入源码锚定 CPG（调用/控制流/数据流/状态访问边直连源码位置）仍带来 **+1.33 pp（Pro）** 与 **+1.89 pp（ML）** 的下游跃升，且任务画像对齐度从 53.36 飙升至 93.16。
- **落地做法**：为仓库级造题管线预构建轻量化多语言结构索引（Tree-sitter AST + 跨文件符号/调用/状态读写图，所有边附带 `file:start_line-end_line` 源码锚点），向 Task Design Agent 暴露 `query_call_subgraph`、`trace_state_writers`、`find_error_propagation_chain` 等图查询工具，强制要求每个候选任务锚定至少跨 2 个以上功能模块或文件的真实依赖子图。
- **适用边界与避坑**：动态语言（Python 猴子补丁、依赖注入、JS 动态属性）的静态图可能断链，必须遵循 SWE-Craft 的 **Source-Linked** 原则——图查询只做候选导航，设计智能体必须在生成规范前强制读取真实源码逐条核验依赖，禁止“只看图不看码”。

### 3. 引入“任务规范（Required + Preserved）”中间层，解耦设计、构建与测试三方角色
- **论文/一手锚点**：SWE-Craft 要求任务设计智能体先输出同时声明**必需行为**与**保持行为**的 Task Specification，再交由独立的构建与验证流程处理 `bug-fixing`、`feature-addition` 与 `feature-enhancement` 三类任务。
- **落地做法**：在自动造题流水线中强制设立结构化 `task_spec.json` 中间工件，要求显式拆分 `required_behaviors`（待测新行为）、`preserved_behaviors`（不得破坏的既有不变量）与 `predecessor_state_rationale`（为何当前仓库初始态合乎真实开发前驱），再由无共享上下文的独立 Builder Agent 与 Verifier Agent 分别消费该规范生成初始仓库补丁与验收测试，并把任务谱系从纯 Bug 修复拓展到功能新增与存量功能增强。
- **适用边界与避坑**：`preserved_behaviors` 若写得过于细碎（如锁死内部私有函数签名或特定文件修改路径），会诱发严重的过严误杀（参见同期研究 [`verifierbench.zh.md`](./verifierbench.zh.md) 与 [`benchmarks-last-exam.zh.md`](./benchmarks-last-exam.zh.md) 揭示的隐含约束缺陷）；规范应严格约束**外部可观测行为与接口契约**，而非限定唯一实现路径。

### 4. 在造题筛选漏斗中同时控制“难度匹配”与“前驱合理性”，拒绝人造怪题
- **论文/一手锚点**：SWE-Craft 在源盲审中重点核查 **Coherence**、**Predecessor Plausibility（前驱合理性）**、**Causal Coupling** 与 **Repair Depth**，并指出传统随机变异（SWE-smith）易制造缺乏开发动机的“人造怪题”。
- **落地做法**：将“前驱合理性检查”纳入自动造题入库门禁——尤其在做 `feature-addition`（反向删功能）或 `bug-fixing`（注入缺陷）时，检查退化后的初始仓库是否仍是一个逻辑自洽、无残留死引用/孤立文档/泄漏注释的合理历史快照，并统计补丁跨度、跨文件数与教师解题有效步数，剔除“一行秒杀题”与“无上下文硬猜题”。
- **适用边界与避坑**：切忌单纯追求“低通过率 = 高难度”而堆砌诡异边界条件；审稿人与实证均表明，真正提升智能体泛化能力的是**高因果耦合、高工程合理性的真实跨模块复杂度**，而非难在歧义或信息缺失。

### 5. 对教师合成轨迹实施二次质量筛选，不把“侥幸 PASS”的脏轨迹喂进训练或标杆参考解
- **论文/一手锚点**：SWE-Craft 收集 `GLM-5.2 + OpenHands SDK` 执行轨迹后，专门经过**质量筛选（Quality Screening）**才作为 `assistant-only loss` 的 SFT 监督信号，仅靠 1,500 条高质量轨迹即大幅拉开基线。
- **落地做法**：无论是生成基准参考解还是 SFT 蒸馏数据，都应对通过单元测试的候选轨迹再加一道结构化质检——过滤靠反复暴力试错凑巧过测、修改测试配置/绕过断言、留下冗余脏改或推理链自相矛盾的轨迹，并保留工具调用干净、定位—修改—回归验证闭环完整的黄金轨迹。
- **适用边界与避坑**：过度筛选会导致样本偏向过易题目（幸存者偏差），建议在分层难度桶内做相对质量排序与截断，确保高难长程任务依然保有充足代表性。

---

## 原始资料与溯源

- **论文页面（OpenReview）**：[SWE-Craft: Graph-Guided Task Synthesis for Weak Spots in Coding Agents (ICLR 2027 Submission 21480)](https://openreview.net/forum?id=JtQbtZVoHo)
- **知识库索引来源**：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)
- **一手核验范围与证据边界说明**：截至 2026-12-03，直接通过命令行请求 `https://openreview.net/pdf?id=JtQbtZVoHo` 与 `https://api2.openreview.net/notes?forum=JtQbtZVoHo` 返回 HTTP 403 `ChallengeRequiredError`（反爬挑战门禁，按研究规范严禁绕过）。本笔记中所有论文摘要原文、方法定义（四维能力目标、Source-Linked CPG 节点与边类型、三类任务解耦流程、GLM-5.2 + Claude Code + OpenHands SDK v1.22.1 栈）、实验主表（Table 2 `Ling-3.0-flash-base` 含标准差数据、No-Graph 消融、源盲审 93.16 vs 53.36 vs 42.67、Figure 3 维度结论）、三份匿名审稿评分（Fq8k=4、3Na4=3、2zeZ=2）及作者 Rebuttal 新增实证（Difficulty-Matched 44.92%、CFG 387 题与 RES 341 题明细、Qwen3-14B / 4,500 轨迹 / Kimi-K3 复核）均严格核验自公开搜索引擎索引的 OpenReview 官方论坛与 PDF 文本记录；未直接获取的 Table 1 原始分项明细与附录完整 Prompt 模板均未作任何揣测补全。
