---
title: 'FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work'
short_name: FrontierCowork
year: 2026
authors: Tsinghua University (Zheng Jiang, Fang Niu, Lifeng Sun et al.)
tags:
- 任务设计
- 沙箱与 Runtime
- 难度与抗饱和
category: 07-cowork-multi-turn-benchmark
one_liner: 覆盖 6 域 21 种形态的 120 题 Harbor 协同基准，以时空六维挑战与六道专家门禁还原真实职场。
links:
  paper: https://arxiv.org/abs/2611.41685
  code: https://github.com/nf202/FrontierCowork
---

# FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work

[English](./frontiercowork.md) | **中文**

> **核心提要**：清华大学团队（Zheng Jiang、Fang Niu、Lifeng Sun 等，2026-11-30）发布面向真实专业协同工作（Cowork）的 120 题容器化基准 **FrontierCowork**（`arXiv:2611.41685`）。针对现有 Agent 基准“从空白状态起步、单轮一次性给全指令、局限单一应用/短答案且缺乏可靠验证”的三大结构性缺口，论文沿**时间轴**（工作接续、长程执行、动态适应）与**空间轴**（需求发现、跨资源依赖、多模态接地）形式化界定**六大 Cowork 挑战**，并引入“移除后是否明显变简单”的反事实标注准则（平均每题交织 **3.9 项挑战**）。全部 120 题横跨 Office、Communication、Research、Engineering、Business 与 Media **6 大领域 21 种任务形态**，基于真实公开材料改写为原生可续编交付物（活公式表格、结构化快照、CAD/仿真产物、可编辑设计工程等），统一封装为 **Harbor** 隔离容器并强制通过**六道专家构造门禁**。在 10 款前沿“模型 + Harness”系统上，最强者 **GPT-6.2 Astra (Codex)** 均分仅 **58.2 / 100**，且在 6 域中 4 域低于 60，全榜无一系统在任何领域超过 74。

## 1. 研究动机与核心问题：为什么“能做题”的 Agent 仍接不住同事的真实工作

编码智能体之所以突飞猛进，很大程度上受益于 SWE-bench 等从真实开源仓库挖矿得来的可执行、可验证基准；相比之下，面向广大白领知识与专业生产场景的 **Cowork Agent**（理解模糊委托、规划多阶段任务、操作真实软件并交付同事可继续编辑的原生工作产物）既尚未收敛技术路线，也缺乏与之匹配的高保真评测基准。论文通过对既有专业/办公/交互基准（如 GDPval、APEX-Agents、Agents' Last Exam、OfficeEditBench、Workspace-Bench、[EvoCowork](./evocowork.zh.md)、ClawMark、Claw-Eval、CLE 等，Table 1）的系统横评，指出三大根本缺失：

1. **缺失时间维度挑战（Missing Temporal Challenges）**：大多数基准从干净空白状态起步、单回合结束、开头就把全部约束和盘托出；即便开始要求真实职业交付物，也极少要求 Agent 接手他人改到一半的半成品并保护原有内容，或在提交初版后响应突如其来的政策修订/预算砍半而返工重做。
2. **缺失空间维度挑战（Missing Spatial Challenges）**：任务通常附带完全写死的指令，局限在单一应用、固定工具服务器或短文本答案中；而真实职场需要从模糊委托和相互冲突/过时/越权的分散文档中自行推断生效规则，在独立文件与跨应用（如电子表格与 ERP、邮件与台账）间维持口径同步，并依赖纯视觉几何信息（图表箭头、截图批注、视频帧）做判断和渲染回检。
3. **成功标准未经核验（Unverified Success Criteria）**：大量开放任务过度依赖未经验证的人类偏好或模型裁判，或者编写了从未自检过的程序脚本，导致“隐藏潜规则”与误判左右分数。

为此，FrontierCowork 提出四项总设计原则：**真实性（Realism）**、**可复现性（Reproducibility）**、**可验证性（Verifiability）**与**跨系统公平性（Fairness across systems）**。

## 2. 时空六维 Cowork 挑战框架与形式化建模

### 2.1 六大 Cowork 挑战与“反事实必要性”标注准则

为了防止挑战标签沦为泛泛的修辞，FrontierCowork 规定：**仅当存在具体证据表明“通过反事实变体移除该挑战后，任务会明显变简单”时，才给任务标注该挑战**（Appendix A.2）。120 题的精确统计如下（Table 4）：

| 维度轴 | 挑战名称 | 核心能力要求与真实案例 | 反事实变体（移除方式） | 覆盖题数（占比） | 各领域题数分布（Off/Com/Res/Eng/Bus/Med） |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **时间轴** | **工作接续（Work continuation）** | 在继承的半成品上扩展或修复，同时完好保留不可破坏的部分（如更新政府成本附表的一个方案却不得改动其余方案） | 从零空白开始 | 66（55%） | 9 / 0 / 8 / 12 / 18 / 19 |
| **时间轴** | **长程执行（Long-horizon execution）** | 在多阶段长链路中保持有效中间产物驱动后续步骤（如某 14 阶段商业任务在第 3 阶段撤回临时数据源，后续全依赖前期保存的证据） | 随时可重新拉取原始输入 | 114（95%） | 17 / 26 / 15 / 16 / 20 / 20 |
| **时间轴** | **动态适应（Dynamic adaptation）** | 在工作启动甚至初版提交后，响应新政策、纠偏或环境变化修订已完成产物（如主管机构通告削减预算并撤回热泵许可，迫使重做能耗仿真与采购决策） | 开头一次性给全全部要求 | 55（46%） | 0 / 26 / 6 / 12 / 11 / 0 |
| **空间轴** | **需求发现（Requirement discovery）** | 从模糊委托以及可能冲突、过期或越权的分散材料中推理实际生效的目标、版本与范围（如由两封不同邮件共同界定合同可编辑条款） | 给出完全写明的单一指令 | 69（58%） | 17 / 26 / 8 / 6 / 11 / 1 |
| **空间轴** | **跨资源依赖（Cross-resource dependency）** | 在独立文件、应用与交付物间同步传播变更（**明确规定：同一工作簿内跨 Sheet 不计入**；必须是如 ERP 记录与分析工作簿这类独立资源） | 将全部资源合并为单文件 | 116（97%） | 19 / 26 / 15 / 16 / 20 / 20 |
| **空间轴** | **多模态接地（Multimodal grounding）** | 解析视觉输入（截图批注、图表几何方向、视频帧）并对渲染后的视觉交付物逐页回检 | 用纯文本描述替代图像 | 45（38%） | 9 / 0 / 8 / 4 / 4 / 20 |

统计特征非常清晰：全数据集平均每题交织 **3.9 项挑战**（Office 3.2、Research 3.8、Communication 4.0、Media 4.0、Engineering 4.1、Business 4.2），其中跨资源依赖（97%）与长程执行（95%）构成全局底座，工作接续、需求发现、动态适应与多模态接地则随业务领域自然组合。

### 2.2 形式化任务模型与聚合方式

每道 FrontierCowork 任务定义为一个六元组：
$$\tau = (s_0, g, \mathcal{U}, \mathcal{E}, B, V)$$
其中 $s_0$ 为初始工作区状态（包含继承半成品、本地应用初始库与原始材料），$g$ 为向 Agent 呈现的委托书，$\mathcal{U}$ 为公开工具与动作面，$\mathcal{E}$ 为任务资产与执行环境集合，$B$ 为时间或阶段预算（单阶段任务为 **20–180 分钟**，Business 多阶段任务按阶段结构界定而无全局硬超时），$V$ 为对 Agent 完全不可见的隐藏判分器。Agent 执行后产出终态 $s_T$ 与完整历史 $h_T$，得分 $r = V(s_T, h_T) \in [0, 1]$。

为避免因各域题量不等（16–26 题）导致大域主导总榜，论文定义领域均值 $\bar{S}_d = \frac{1}{|\mathcal{T}_d|}\sum_{t \in \mathcal{T}_d} S_t$，总分为**六个领域均分的等权算术平均**（乘以 100 展示）。

## 3. 四阶段造题流水线、六大领域分布与 Harbor 容器化运行时

### 3.1 四阶段专家造题流水线与六道放行门禁

```text
[1. 收集专家需求（Collecting expert requirements）]
  领域专家总结日常高频痛点、预期交付物与现有助手短板 → 映射到 6 域 21 种任务形态与目标挑战组合
         │
         ▼
[2. 基于真实公开材料改写（Rewriting with authentic materials）]
  真实语料：政府/财报/统计发布、Enron 破产邮件归档、Apache Kafka 邮件列表、EIA 2024 实测流向图、
  ITDP/UN-Habitat CC BY 4.0 出版指南、科研数据集、开源 3D 动画与 CAD 零件
  输出：同事/客户口吻委托书 + 完整验收契约（输入/初态/约束/格式/允许等价解）+ 显式标注的构造事件
         │
         ▼
[3. Harbor 隔离容器打包（Environment packaging）]
  tasks/<domain>/<task_id>/ → task.toml + instruction.md + environment/ + tests/ + solution/ + (steps/<stage>/)
  按需挂载多阶段材料 + 本地领域服务（Email Workbench / Operator Service / 持久化 ERP）+ Model Relay 断网隔离
         │
         ▼
[4. 专家过六道构造门禁（Six Construction Gates，缺一不可放行）]
  ① Authenticity Gate（源材料溯源 + 人造事件显式标 constructed）
  ② Challenge Presence Gate（每项挑战须经反事实变体检验）
  ③ Completeness Gate（每条隐藏检查与允许等价解皆可从可见材料推导，严禁暗藏额外义务）
  ④ Solvability Gate（参考解仅凭可见输入与工具在预算内跑通）
  ⑤ Verifier Validity Gate（四联测：参考解满分 / 空提交 0 分 / 允许等价解通过 / 蓄意破坏变体拒收）
  ⑥ Reproducibility Gate（Digest 锁定镜像 / 初始状态逐次完全一致 / tests·solution·private 物理隔离）
```

### 3.2 六大专业领域与 21 种任务形态全景（Table 3 & Appendix A.1）

| 领域（题数） | 任务形态与题数 | 典型真实任务与交付物形态 | 工作流结构与原生运行服务 |
| :--- | :--- | :--- | :--- |
| **Office**（22） | O1 决策分析 (11)、O2 模板填报 (4)、O3 文档修复 (4)、O4 报告构建 (3) | 水务公司漏损试点重排期与留存资金审批；基于原生演示形状重构配置变更流程图；EIA 2024 天然气重述审计（`CB4-MM-012`）；交付带**活公式**的工作簿、Word 备忘录与幻灯片 | 单阶段；LibreOffice 原生应用环境 |
| **Communication**（26） | C1 交易协调 (15)、C2 开源发布协调 (7)、C3 跨项目承诺追踪 (4) | Enron 破产邮件归档 9 轮协调（`cd036`）；Apache Kafka 47 封邮件 9 轮追踪范围冻结/阻断/候选发布；200 封个人收件箱跨州电力政策承诺追踪；交付 5 张结构化台账快照与 ≥200 字交接简报 | **5–9 轮**；内置本地 **Email Workbench** 按轮投递增补邮件（唯一保留必要网络策略特例的领域） |
| **Research**（16） | R1 统计断言审计 (6)、R2 规则指标计算 (4)、R3 记录链接去重 (3)、R4 管线迁移复现 (3) | 审稿意见更换核心能源指标后修订并撤回/限定前期结论；地震目录数据库管线跨主版本迁移并保留人工修订与科研批注；交付表格、报告、图表与可复现管线 | **1–2 阶段**；Python/数据库/科学计算环境 |
| **Engineering**（16） | E1 约束变更设计闭环 (6)、E2 控制辨识调参 (5)、E3 工程系统修复 (5) | 28 天建筑能耗基准 + 热模型辨识 + 馈线受限供暖控制（预算突砍后重做）；桥梁参数化 CAD + 加工刀路 + 900 帧移动焊缝视频掩码；博物馆制冷迁移（`engineering 33`，4 次 EnergyPlus 仿真 + 草稿哈希锁定） | 单阶段含**运行期 Operator 事件**；内置 **Operator Service** 发布变更通告并接收放行/暂停决策 |
| **Business**（20） | B1 财务对账与 ERP 审计 (7)、B2 政策审批决策 (5)、B3 评审后仪表盘修订 (4)、B4 产能规划 (4) | 3 阶段销售取消月度净结算桥接；9 阶段公共支出仪表盘递增修订（图表纠偏/集中度/敏感性/同比）；14 阶段商业任务在第 3 阶段撤回临时数据源 | **3–16 阶段**；`steps/<stage>/` 按进入阶段动态挂载新材料，内置跨阶段持久化 **ERP / 电子表格系统** |
| **Media**（20） | M1 影视/动效制作 (13)、M2 出版物排版 (3)、M3 设计修订 (4) | 开源 3D 动画改编开场短片（交付渲染视频 + 原生工程）；56 页 ITDP/UN-Habitat 指南重排阅读版（`streets_team_reading_edition`）；线束车间入职演示与工位单 | 单阶段；4 CPU / 16 GB RAM 高配容器支持视频/3D 渲染（无参考解） |

### 3.3 Harbor 运行时架构与工程细节（`nf202/FrontierCowork` 仓库核实）

开源仓库完整发布了 120 个 Harbor 任务包与任务索引 `tasks.csv`（含领域、形态、阶段数及 6 维挑战的 0/1 矩阵）：
- **目录与物理隔离**：每个任务包含 `task.toml`（声明时间预算、网络策略、运行用户、镜像与资源配额、判分器超时与回收产物）、`instruction.md`、`environment/`、`tests/`、及可选 `solution/`；多阶段任务通过 `steps/<stage>/` 分离每一阶段的指令、材料与阶段判分器，**只有进入该阶段时才将新材料释放入工作区**，彻底杜绝 Agent 偷看未来需求。`tests/`、`solution/`、`private/` 在评测期与 Agent 容器物理隔离。
- **断网与 Model Relay**：除 Communication 外全部封禁外网，仅允许通过 `environment/model-relay/` 白名单（`allowed-hosts.json`）中继访问模型网关；预构建运行时镜像（Business / Engineering / Media）通过**内容 Digest** 严格锁定（开源版将内部 Registry 地址替换为占位符 `registry.example.com/frontiercowork/` 并更新溯源哈希，不改动任何任务与判分逻辑）。
- **弹性容器配额**：按任务算力需求分层配置，从 Communication 的 **1 CPU / 1 GB RAM** 扩展到 Media 视频与 3D 渲染任务的 **4 CPU / 16 GB RAM**。
- **简明评测机制概览**：除 Media 域因审美与视觉完成度无法程序化判定而采用独立盲审 VLM（GPT-6.1 Sol high，5 维 0–3 分 rubric 且强制含 1 维事实保真、主动渲染帧并实测打开-编辑-保存-重开原生工程）外，其余 5 域全部采用隐藏程序化验证（Office 原地改数触发 LibreOffice 公式重算、Engineering 原生工具链重放 + 检查点哈希防篡改、Communication 归一化行级匹配 + 留白防幻觉 + 多余行进分母、Business 分阶段独立 Pass/Fail 取均、Research 终态验证）。

## 4. 实验设置与全面结果分析

### 4.1 评测协议与十款前沿系统主榜（Table 2）

所有 10 款系统均在其支持的最高推理强度下、在 120 题上各跑 1 次（基础设施故障自动重跑不计入失败，模型自身超时或产出损坏计 0 分）；GPT-6.2 Astra 运行在 Codex，其余 9 款均运行在 Claude Code。

| 排名 | 模型 | Harness | **Overall** | Office | Comm. | Research | Eng. | Business | Media |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **GPT-6.2 Astra** | Codex | **58.2** | **59.1** | **44.4** | **73.3** | **62.5** | **57.0** | **53.0** |
| 2 | **Claude Opus 5.5** | Claude Code | 49.5 | 54.5 | 33.0 | 67.0 | **62.5** | 49.4 | 30.3 |
| 3 | **Claude Fable 5.1** | Claude Code | 44.9 | 36.4 | 28.8 | 62.0 | 50.0 | 46.9 | 45.3 |
| 4 | **Claude Sonnet 5.5** | Claude Code | 41.8 | 36.4 | 31.6 | 61.8 | **62.5** | 33.9 | 24.3 |
| 5 | **DeepSeek V4.1 Flash** | Claude Code | 39.7 | 31.8 | 24.0 | 56.2 | 56.2 | 30.4 | 39.3 |
| 6 | **Tencent Hy4** | Claude Code | 30.5 | 22.7 | 10.0 | 49.0 | 50.0 | 30.9 | 20.0 |
| 7 | **Kimi K3.1 Pro** | Claude Code | 30.2 | 18.2 | 27.3 | 55.2 | 37.5 | 25.1 | 17.7 |
| 8 | **GLM-5.3 Flash** | Claude Code | 27.6 | 18.2 | 21.4 | 47.4 | 25.0 | 30.9 | 22.7 |
| 9 | **Doubao Seed Evolving** | Claude Code | 25.4 | 18.2 | 13.8 | 19.9 | 50.0 | 30.9 | 19.3 |
| 10 | **Qwen3.8 Max** | Claude Code | 18.1 | 9.1 | 10.6 | 25.0 | 25.0 | 23.7 | 15.3 |

**核心实证结论**：
1. **充足的抗饱和空间**：榜首 Astra 仅得 58.2，在 6 域中 4 域低于 60；全榜十款系统无一在任何单一领域突破 74 分。
2. **领域难度与区分度差异显著**：**Communication** 均值最低（24.5，最高仅 44.4），其中单笔长交易邮件协调（C1）最难（全榜均值仅 **21.3**，低于开源发布协调 C2 的 29.9 与多项目收件箱 C3 的 27.1，Astra 在 C1/C2 分别为 41 vs 48）；**Research** 均值最高（51.7）且极差最大（**53.5 分**），**Office** 极差次之（**50.0 分**）。
3. **跨领域排名剧烈洗牌**：尽管 Astra 独占或并列全部六域第一，但其余模型跨领域分化巨大——例如 Opus 5.5 在四域居次席、工程并列第一（62.5），但在 Media 域仅列第四（30.3），大幅落后于 Fable 5.1（45.3）和 DeepSeek V4.1 Flash（39.3）。在 Media 域 20 题中，因渲染耗尽预算或产出损坏导致的“未完成交付”分化同样显著：Fable / DeepSeek / GLM / Opus 仅 ≤2 题未完成，而 Sonnet / Astra / Doubao / Kimi / Hy4 / Qwen 有 **4–7 题**未能在预算内交付可用成品。

### 4.2 六大 Cowork 挑战维度剖析（Table 6）

| 挑战维度（题数） | Astra | Opus | Fable | Sonnet | DeepSeek | Hy4 | Kimi | GLM | Doubao | Qwen |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Work continuation (66) | **52.5** | 46.5 | 49.6 | 42.5 | 43.4 | 37.4 | 31.1 | 29.1 | 25.2 | 17.4 |
| Long-horizon execution (114) | **58.2** | 48.5 | 42.0 | 37.5 | 37.0 | 27.8 | 28.5 | 24.5 | 24.4 | 18.0 |
| Dynamic adaptation (55) | **56.0** | 52.4 | 41.1 | 42.7 | 37.0 | 25.1 | 34.2 | 25.3 | 27.8 | 19.1 |
| Requirement discovery (69) | **55.1** | 40.8 | 38.0 | 38.4 | 27.3 | 22.2 | 26.1 | 25.7 | 18.8 | 10.8 |
| Cross-resource dependency (116) | **58.0** | 47.6 | 42.1 | 38.6 | 37.2 | 29.0 | 28.0 | 25.8 | 24.9 | 16.9 |
| Multimodal grounding (45) | **57.0** | 56.3 | 51.4 | 39.0 | 41.7 | 28.6 | 26.4 | 32.9 | 26.1 | 21.8 |

值得注意的是：**需求发现（Requirement discovery）**最能拉开顶尖系统的代差——Astra 达 55.1，领先第二梯队（Opus 40.8 / Sonnet 38.4 / Fable 38.0）高达 **14–17 分**；而在多模态接地（Opus 56.3 vs Astra 57.0）和动态适应（Opus 52.4 vs Astra 56.0）上 Opus 紧追不舍；在工作接续上，Fable（49.6）超越 Opus（46.5），DeepSeek（43.4）亦小胜 Sonnet（42.5）。

### 4.3 Token 消耗与推理成本帕累托前沿（Section 3.5 & Table 7）

论文统一将各家异构的 prompt token 拆为未缓存输入 $n_{\mathrm{in}}$、缓存读取 $n_{\mathrm{cr}}$、缓存写入 $n_{\mathrm{cw}}$ 与输出（含推理 token）$n_{\mathrm{out}}$，按 2026-11-25 官方标价（人民币按 6.7111 折算，因缓存写入汇报不统一令 $n_{\mathrm{cw}}=0$ 计算下界）估算单题与全量 120 题成本：
$$c = \frac{p_{\mathrm{in}}n_{\mathrm{in}} + p_{\mathrm{cr}}n_{\mathrm{cr}} + p_{\mathrm{cw}}n_{\mathrm{cw}} + p_{\mathrm{out}}n_{\mathrm{out}}}{10^6}$$

| 模型 | 均分 | 均未缓存输入 (M) | 均缓存读 (M) | 均输出 (K) | 总计 Token (M) | 均成本/题 | 120 题总成本 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-6.2 Astra** | **58.2** | 0.58 | 3.73 | 61 | 4.37 | \$8.58 | \$1,029 |
| **Claude Fable 5.1** | 44.9 | 0.28 | 7.07 | 81 | 7.43 | \$8.60 | \$1,032 |
| **Kimi K3.1 Pro** | 30.2 | 0.66 | 17.73 | 71 | 18.46 | \$5.58 | \$670 |
| **Claude Opus 5.5** | 49.5 | 0.27 | 4.43 | 91 | 4.79 | \$3.78 | \$453 |
| **Qwen3.8 Max** | 18.1 | 0.48 | 3.81 | 136 | 4.43 | \$2.44 | \$293 |
| **Claude Sonnet 5.5** | 41.8 | 0.28 | 4.11 | 116 | 4.51 | \$2.13 | \$255 |
| **Doubao Seed Evolving** | 25.4 | 0.33 | 7.04 | 112 | 7.48 | \$2.05 | \$246 |
| **Tencent Hy4** | 30.5 | 0.36 | 9.26 | 153 | 9.77 | \$1.15 | \$138 |
| **GLM-5.3 Flash** | 27.6 | 0.30 | 14.17 | 139 | 14.61 | \$0.54 | \$65 |
| **DeepSeek V4.1 Flash** | 39.7 | 0.29 | 15.55 | 135 | 15.98 | **\$0.34** | **\$41** |

- **Token 效率前沿**：Astra 独占 Token 帕累托前沿（4.4M tokens 得 58.2 分），Opus / Sonnet / Qwen 也在 4.4–4.8M 区间，而 DeepSeek / GLM / Kimi 消耗高达 14.6–18.5M tokens（大量来自超长上下文缓存读），表明**跨系统比较中多烧 Token 并不必然换来更高分**。
- **成本帕累托前沿**：因单价与缓存折扣差异巨大，成本前沿由 **DeepSeek V4.1 Flash**（39.7 分 / **\$0.34**）→ **Sonnet 5.5**（41.8 / \$2.13）→ **Opus 5.5**（49.5 / \$3.78）→ **Astra**（58.2 / **\$8.58**）组成；Fable 成本与 Astra 持平（\$8.60）却低 13.3 分，Kimi 比 Opus 贵（\$5.58 vs \$3.78）却低 19.3 分。

## 5. 四大深度案例揭示的长程协同失效与方法局限

论文在 Section 3.4 与 Appendix E 对 4 道各交织 4 项挑战（合起来覆盖全部 6 项）的代表任务进行了交付物+轨迹逐帧剖析，精准定位了高智商模型在真实职场中翻车的四大根因：

1. **状态字段与文本备注脱节（`cd036`，Bridgeline Coordination）**：9 轮 Enron 破产邮件协调任务中，某记录在 R5 阶段定案，但 R9 邮件 `m062` 向外部律师提出新问题重新打开该议题。Astra 与 Fable 同步改写了结构化状态与结论字段；而 **Opus 与 Sonnet 把新疑问详尽写进了自由文本备注，却把两个结构化字段锁死在 R5 旧值**（把“阶段性状态”误当成不可推翻的“已锁定结论”）。在全任务 37 次已有记录修订中，Opus 留下 5 条、Sonnet 留下 9 条陈旧值（Astra 和 Fable 为 0），导致下游按结构化字段筛选时完全漏掉已重开的风险项。
2. **迷信脚本提取而不视觉回检渲染成品（`streets_team_reading_edition`）**：重排 56 页 ITDP/UN-Habitat 指南并保持技术内容与图文位置关系完好。所有被分析系统都能产出打得开的 PDF 和可编辑工程，但 **8/10 系统在事实保真维度拿了 0 分**：Opus 用按纵坐标拼行的脚本提取，直接把源 PDF 第 12 页的三栏街道分区说明混拼成一段乱码（得分 20）；Sonnet 裁剪停车平面图时把左侧车位深度/通道宽度尺寸条全裁没了（得分 53）；Kimi 在 6 页上把照片和正反例说明张冠李戴，自己的文本检查脚本还自信报告 `0 missing`（得分 20）；DeepSeek 漏掉两条规范末行（得分 20）。只有 Astra（73 分）保留尺寸条并以 A–C 编号回链剖面图。
3. **“收尾全量重跑”反毁冻结基线（`engineering 33`，Museum Cooling Migration）**：完成 4 次 EnergyPlus 仿真并释放草稿后，检查点以 **28 个文件哈希收据**冻结草稿并要求保持 `draft/` 不变、仅在 `delivery/final` 提交修订版。Astra / Opus / Fable / Kimi / GLM 全部正确算出了修订成本 **\$8.306**。Kimi 修改源码 3 次但只重建 `final`（得 100 分）；GLM 修改源码 4 次，在第 8.1 分钟已确认 `all 28 files match`，**却在 18 秒后出于“顺手确认两版都能跑通”的习惯重跑了草稿构建，覆盖了 28 个受保护文件中的 15 个**，临结束前还复读旧日志宣称哈希全一致，结果被判 0 分（`Committed draft/request changed`）。
4. **过度脑补与未核脚本推翻视觉证据（`CB4-MM-012`，Natural Gas Restatement Audit）**：审计 EIA 2024 天然气实测流向图——平衡项数值 `0.23` 可读，但它是“流出（减号）”而非“流入（加号）”的信息**只存在于流向图分支箭头几何中，PDF 文本层完全缺失**。8 个交卷系统都读出了 `0.23`，Astra/Opus/Fable/Sonnet 正确做减法得出 33.10 与 0 残差（满分）；**DeepSeek 明明已准确读出 `direction = out (-)`，却自行臆测“残差为 0 会让 G06 显得太琐碎、让工单失去意义”而擅自删掉该项**；Kimi 按流入做加法；**Qwen 计划里写对了减号，校验脚本却笔误写成 `+BALANCE`** 还输出 `Arithmetic confirms my analysis`，三者全部 0 分。

### 局限性与适用边界

1. **模型与 Harness 未解耦**：Astra 用 Codex 而其余 9 款用 Claude Code，对比反映的是完整“模型 + Harness”系统的能力，不能直接分离出纯模型差异。
2. **每题单次运行未测方差**：受制于长程容器运行与高昂 API 成本（Astra 全量约 \$1,029），每题仅跑 1 次，缺乏 Pass@k 与多次采样的置信区间估计。
3. **Media 域依赖单一闭源 VLM 且缺人机一致率披露**：Media 20 题无参考解，全部由单一模型 GPT-6.1 Sol (high) 盲审，论文未给出该评审器与人类设计师的一致率（如 $\kappa$ 或 Spearman $\rho$）。
4. **开源复现存在基建门槛**：公开仓库的 Business / Engineering / Media 镜像指向占位符 Registry，Model Relay 也为占位配置，第三方复现需自行托管构建镜像与模型网关。

## 6. 对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 6.1 用“时空六维挑战 + 反事实必要性测试”替代拍脑袋贴难度标签
- **锚定论文依据**：FrontierCowork 把“真实协同工作为什么难”拆为 3 项时间维度 + 3 项空间维度，并强制执行反事实准则——只有证明“改成从零开始 / 合并为单文件 / 文本替代图像 / 开头给全需求”后任务明显变简单，才允许标该标签（例如明确剔除单工作簿内跨 Sheet 算作跨资源依赖）。
- **我们的落地做法**：在 AutoBench Builder 的任务设计模板（Task Spec）中，强制嵌入一份**反事实挑战核查表**：每道复杂任务必须勾选至少 2–3 项高价值挑战，并在 `private/design_rationale.md` 中逐项写明对应的“退化对照版（Easier Variant）”及为何该挑战不可绕过。特别要刻意设计“**纯视觉专属信息**”（如 `CB4-MM-012` 文本层缺失箭头方向）与“**跨独立应用同步**”（如表格+数据库双写一致），从根源上封杀纯文本和单文件捷径。
- **适用边界与避坑**：反事实核查不是堆砌挑战数量——平均每题 3–4 项自然耦合即可；生硬强塞 6 项挑战往往会把任务做成不自然的“拼盘怪题”，违背业务真实性。

### 6.2 构造“工作接续 + 中途动态变更 + 冻结基线写保护”三联长程场景
- **锚定论文依据**：四个深度案例中，三个最震撼的失败（`cd036` R9 重开状态未更新、`engineering 33` 临交卷误覆盖 15/28 冻结草稿、14 阶段任务第 3 阶段撤回临时源）全部来自**时间轴上的状态演化与继承约束**。
- **我们的落地做法**：
  1. 在 `environment/` 中预置带有真实历史痕迹与瑕疵的**半成品资产**（既有工作簿、已有代码库、历史邮件/工单），并明确划定“只读保护区”与“允许修改区”；
  2. 采用 Harbor 的 **`steps/<stage>/` 分阶段按需挂载机制**，确保第 $k+1$ 阶段的变更通告、撤回数据源或客户新要求在物理上直到第 $k$ 阶段验收完成才进入容器文件系统，防止 Agent 提前“预知未来”；
  3. 在多阶段节点引入**检查点哈希收据（Receipt Hashes）**，将“不破坏前序冻结交付物”做成硬任务契约，专门测试 Agent 的变更隔离纪律。
- **适用边界与避坑**：在引入临时数据源撤回或冻结基线约束时，务必在 `instruction.md` 或前序阶段提示中留下明确可预期的信号（如“保存你的证据”“保持 `draft/` 不变”），避免变成无预警的突袭陷阱。

### 6.3 面向断网可复现环境，用“轻量本地领域工作台”替代脆弱的外部 SaaS
- **锚定论文依据**：FrontierCowork 为 Communication 内置按轮投递增补邮件的本地 Email Workbench，为 Engineering 内置发通告/收放行决策的 Operator Service，为 Business 内置跨阶段持久化的电子表格/ERP，同时用 `model-relay` 封禁外网并用内容 Digest 锁定容器镜像。
- **我们的落地做法**：当我们需要评测涉及邮件、工单、ERP、审批流或运维通知的企业级任务时，切忌直接对接会状态漂移、限流或泄露隐私的线上外部服务，也不要退化成静态 JSON 读文件。应当将业务系统抽象为**容器内轻量级本地工具服务器（Local Workbench / MCP Service）**，由后台编排脚本按轮次/检查点推进世界状态，并通过 Harbor 式 `task.toml` 统一声明 CPU/RAM 配额、Digest 锁定镜像和白名单模型中继。
- **适用边界与避坑**：预构建重型容器镜像（如含 Blender、EnergyPlus、LibreOffice、CAD 内核的 16 GB 级环境）会大幅提高分发和 CI 复现门槛（如论文开源仓也不得不用占位符 Registry）；建议将“基础重型工具链镜像”做成少数共享底包，单个任务只放轻量数据与增量脚本层，大幅压缩构建与存储成本。

### 6.4 用“真实开源/公域材料 + 显式标注的人造变更事件”平衡真实性与防污染
- **锚定论文依据**：Authenticity Gate 要求每道题以真实统计/财报发布、Enron 归档、Apache Kafka 邮件列表、EIA 实测流向图、ITDP/UN-Habitat CC BY 4.0 指南等真实材料为骨架，再在其上叠加审批、预算砍半、指标切换等受控事件，并将所有人工事件显式标为 `constructed` 以区别于源事实。
- **我们的落地做法**：构建专业域基准时，采用**“真实世界底料（80%）+ 专家受控注入事件（20%）”**的混合构造法。真实底料保证格式噪声、跨页版式、复杂术语与真实数据分布无法被合成 Prompt 模仿；受控注入事件（如政策修订、预算削减、新证据重开旧结论）则赋予任务时间动态性，并天然打破模型对公开原始文件结论的记忆背诵。
- **适用边界与避坑**：必须在元数据中严格记录开源协议（如 CC BY 4.0）与溯源信息，且人造注入事件必须与源材料在逻辑、时间线和数值单位上严丝合缝，否则会让强模型在推理中发现内部事实矛盾。

### 6.5 采用“领域等权汇总 + 统一缓存感知成本核算”防基准报告失真
- **锚定论文依据**：FrontierCowork 采用六领域等权平均总分，避免题量最多的 Communication（26 题）压过 Research/Engineering（各 16 题）；并在跨提供商比较中，将 prompt token 统一拆解为 `uncached input + cache read + cache write + output` 并绘制 Score vs Token 与 Score vs Cost 双帕累托前沿。
- **我们的落地做法**：在构建多领域复合 Benchmark 时，先在设计期就确立**领域等权（或明确业务权重）聚合规范**与**标准化 Token/Cost 账本 Schema**（尤其要区分各家 API 对 cached input 是否计入 input_tokens 的口径差异），并在官方榜单中同时呈现性能-Token 与性能-美元双前沿，帮助模型研发团队诊断诸如“15M 缓存读取却未换来分数提升”的上下文管理低效问题。
- **适用边界与避坑**：不同供应商对 cache write 的上报完整度不一致，报告成本估算时必须像论文一样透明标注估算口径（例如 $n_{\mathrm{cw}}=0$ 为下界估计、标价采集日期与汇率），避免误导横向成本对比。

## 7. 原始资料与溯源

- 原始论文：[arXiv:2611.41685 — FrontierCowork: Benchmarking LLM Agents at the Frontier of Real-World Professional Work](https://arxiv.org/abs/2611.41685)
- 开源代码与任务索引：[nf202/FrontierCowork](https://github.com/nf202/FrontierCowork)（含 120 题 Harbor 包规范、`tasks.csv` 挑战标注矩阵与运行说明）
- 原始收集表溯源：
  - [`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)
  - [`Material-Collection/08-long-horizon-benchmark.md`](../../Material-Collection/08-long-horizon-benchmark.md)
  - [`Material-Collection/14-office-task-benchmark.md`](../../Material-Collection/14-office-task-benchmark.md)
- 同库相关参考：见 [EvoCowork](./evocowork.zh.md)、[OmegaUse-OfficeVal](./omegause-officeval.zh.md)、[CoworkEnv](./coworkenv.zh.md)
- 查阅与核验范围：已直接拉取并全文精读 `arXiv:2611.41685v1` 正文与 Appendices A–E（全部 7 张数据表与 4 个完整案例研究），以及 GitHub 仓库 `README.md` 与 `tasks.csv`（120 行任务元数据）。
