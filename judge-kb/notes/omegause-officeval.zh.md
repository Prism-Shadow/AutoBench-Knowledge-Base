---
title: 'OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding'
short_name: OmegaUse-OfficeVal
year: 2026
authors: Baidu Inc. Agent Frontier Team (Jingbo Zhou, Yusai Zhao, Hua Wu et al.)
tags:
- Rubric 设计
- 确定性验证
- 开放域与交付物评审
category: 07-cowork-multi-turn-benchmark
one_liner: 以可用性硬熔断、对称返工负权、四分流人机消解与经济加权构建长程办公纯代码判分体系。
links:
  paper: https://arxiv.org/abs/2607.27155
  code: https://github.com/baidu-frontier-research/OmegaUse-OfficeVal
  blog: https://omegause-officeval.github.io/
  dataset: https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal
---

# OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding

[English](./omegause-officeval.md) | **中文**

> **核心提要**：百度 Agent Frontier 团队（2026-07）全开源的 100 题长程办公基准，覆盖 220 份多模态输入与 115 份最终交付物，每题绑定实测**人工工时 $H_t$**（均值 2.32 h）与**市场估价代理 $P_t$**（均值 \$6.86）。在评测机制上，该工作旗帜鲜明地放弃高成本主观人工评分与易随模型迭代漂移的 LLM-as-Judge，围绕**“用户修复负担（User's Repair Burden）”**核心思想，通过“专家修订 → 代码编译与 LLM 反思 → 四分流人工—代码分歧消解”迭代构建出 **219 条可用性硬门控 + 2,009 条带对称负向损坏惩罚的纯代码判分器**，并配套 ZIP 安全预检、子进程隔离与 94 静态 / 6 COM 双轨执行框架。实测表明：严苛回归惩罚下初级人类基线仅得 27.79，最优 LLM（GLM-5.2，17.91）仍有近 10 分硬鸿沟，且引入工时/市场价加权后榜首翻转为性价比领先的 Qwen3.7-Plus。

---

## 一、评测背景与核心判分哲学

办公类长程任务（文档排版、复杂报表核算、多页汇报制作、跨文件整理）的自动化评测长期面临三难困境：
1. **过程态评测绑死实现路径**：OSWorld、OSWorld 2.0 等计算机操作基准侧重检查 GUI 交互步序与桌面状态转移，难以兼容脚本、API 与混合工作流；而现实职场只关心“最终交上来的文件能不能直接用”。
2. **人工评审不可扩展、LLM-as-Judge 跨版本漂移**：GDPVal、RLI 等生产力基准以人工评审为核心，存在高成本、高延迟、评估者主观偏差和难复现瓶颈；若改用前沿模型充当 LLM-as-Judge，论文指出两大结构性隐患——其一，随着前沿模型快速演进，裁判模型选型极不稳定；其二，一旦未来更换裁判模型，历史榜单分数将彻底丧失横向可比性。
3. **传统正向清单对“破坏性修改”盲视**：在办公文件编辑场景中，常见的一类致命失败不是“漏做需求”，而是 Agent 为了改一处页眉或表格，顺手把整篇论文原有的封面样式、页码体系、表格边框或字体体系全部破坏，甚至把可编辑文字栅格化为图片。若只按正向要求累加得分，这类让用户返工成本飙升的“毒交付物”反而能骗取高分。

为此，OmegaUse-OfficeVal 确立了**全代码确定性、路径无关、以用户修复负担为中心**的交付物验证哲学，并用单题级经济锚点将交付质量直接映射为“覆盖的人类工时”与“捕获的市场价值”。

---

## 二、两阶段门控评分公式与四步判分器校准工艺

### 2.1 可用性硬熔断 × 正负向对称权重公式（Section 4.3 & Appendix D.1）

全库 100 题共沉淀 **219 条可用性检查项（Dimension 1，均 2.19 条/题）** 与 **2,009 条任务完成细则（Dimension 2，均 20.09 条/题）**，通过两阶段门控函数完成单题计分：

1. **第一阶段·可用性门控（Usability Rubric，$\mathcal{U}_t$）**：
   每条检查 $u \in \mathcal{U}_t$ 输出二值结果 $I_u \in \{0, 1\}$，强制核验文件格式是否合规（仅允许 `.docx`、`.xlsx`、`.xlsm`、`.pptx`、`.pdf`，明确拒收依赖平台转换组件、无法跨系统保真的旧版 `.doc/.xls/.ppt`）、文件能否正常打开、内容或版面是否严重损毁，以及是否保持可编辑与可修改性。**只要任意一条未通过即触发乘性零分熔断**，不再计算完成度：
   $$U_t = \prod_{u \in \mathcal{U}_t} I_u \in \{0, 1\}$$
2. **第二阶段·以用户修复负担为中心的完成度评分（Task Completion Rubric，$\mathcal{C}_t$）**：
   - **正向需求项（$w_c \in \{+1, +3, +5\}$）**：从题干明确需求派生，按人工完成的耗时与难度赋予三档离散正权（简单 `+1`、中等 `+3`、困难 `+5`）。
   - **负向损坏惩罚项（$w_c \in \{-1, -3, -5\}$）**：针对观察到或高概率出现的副作用失效模式（破坏原有排版、误改应保留正文、格式失配、遗漏章节、栅格化可编辑对象等），按**人类修复该损伤的难度**赋予完全对称的三档负权。
   - **零截断与正向归一化**：论文明确指出一个精妙的理论原因——**正向需求可从题干穷举，而负向破坏模式无法穷举**；因此先对原始累加分在 `0` 处截断防负分爆炸，再除以最大可得正向分 $S_t^+$ 归一化至 $[0, 1]$：
     $$S_t^{\mathrm{raw}} = \sum_{c \in \mathcal{C}_t} w_c I_c, \qquad S_t^{\mathrm{clip}} = \max(0, S_t^{\mathrm{raw}}), \qquad S_t^{+} = \sum_{c \in \mathcal{C}_t: w_c > 0} w_c$$
     $$\mathrm{Score}(t) = U_t \cdot \frac{S_t^{\mathrm{clip}}}{S_t^{+}}$$

### 2.2 四步迭代式“细则—代码”编译与人机分歧消解闭环（Appendix D.1–D.3）

要把口语化办公需求变成稳定对齐人类专家的 Python 判分脚本，绝非一次 Prompt 生成即可完成。论文构建了四步闭环校准工艺：

```text
Step 1: Rubric 编制与专家修订
   LLM 据任务/输入/目标初拟细则 ─► 领域专家深改（删主观不可测项、补关键要求、平衡正负权重）
        │
        ▼
Step 2: Coding Agent 编译 + LLM Reflection 自检
   Coding Agent 生成初版 Verifier ─► 回喂 [细则 + 代码] 让 LLM 反思潜在错配与遗漏
        │
        ▼
Step 3: 专家逐条审码 + 主观项可观测化重写
   专家核对每条规则逻辑（防假阳/假阴）─► 将不可靠的主观条款改写为具体可观测文件属性 ─► 重新生成代码
        │
        ▼
Step 4: 人工—代码分歧消解（Human-Code Discrepancy Resolution）
   专家对 Agent 真实产物逐条手工打分  vs.  代码 Verifier 逐条自动打分
        │  按单条 Rubric 粒度比对分歧，强制归入四类根因定向修复：
        ├── (1) 代码实现 Bug         ──► 修复 Verifier 代码逻辑
        ├── (2) 细则表述歧义         ──► 回退 Step 1 修订 Rubric
        ├── (3) 专家尺度漂移         ──► 统一校准人工评分标准
        └── (4) 多种合法等价实现路径 ──► 扩充 Verifier 兼容等价方案
        │
        └── 循环迭代直至代码评分与专家判断高度一致
```

### 2.3 开源评测引擎解剖：OOXML 回归防护、双轨 COM 隔离与提交安全基线

直接审阅官方开源仓库 [`baidu-frontier-research/OmegaUse-OfficeVal`](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal) 核心源码（`core/config.py`、`core/package_validator.py`、`docs/verifier-contract.md`、`docs/security.md`、`verifiers/officeval_002_verifier.py`）可见这套代码 Judge 的大量一手工业细节：

1. **真实 Verifier 案例解剖（`officeval_002`：学位论文页眉横线修改）**：
   - 题干仅两句话：“删除摘要之前所有页的页眉横线；摘要页及之后页眉横线粗细调整为与参考 PDF 一致。”
   - 其开源验证脚本 `officeval_002_verifier.py` 长达 **1,943 行零第三方依赖纯标准库 Python**（直接以 `zipfile` + `xml.etree.ElementTree` 解析 OOXML）：
     - 正向 5 项满分 13（含 `thinThickMediumGap` 双线样式与 `sz=18` 即 `2.25 pt` 精确校验、摘要前正确断开分节、分界点精准落位、奇偶页一致）；
     - **负向防误伤保护细化为 11 组共 55 条绝对基准回归检查**（中英文封面、声明页、摘要、目录与内容控件、各级标题、正文与参考文献/附录/致谢、图表题注、页面设置、页眉文字/页脚页码及通用破坏），直接锚定绝对常量（如可见字数 `12525 ± 1%`、4 张内嵌图精确厘米尺寸、4 张表行列形状、A4 页面及页边距 twips、必须保留的关键实体词）而无需在评判期再读原输入文档；
     - **深度等价性容错**（直接体现分歧消解第 4 类）：内置字体中英文同义映射（`SimSun ≡ 宋体`、`SimHei ≡ 黑体`）防不同语言版 Word 误判；针对首行缩进同时兼容 `w:firstLineChars` 字符单位与 `w:firstLine` 绝对 twips 单位（如 `480 twips = 0.85 cm`），确保 WPS 与 Word 另存导致的等价 XML 改写不被误扣分。
2. **统一契约与跨平台 94/6 双轨执行（`core/config.py`）**：
   - 全部 100 个脚本实现严格统一契约 `evaluate(directory: str) -> dict`（返回 `id / file_name / status / error / dim1_pass / dim1_reason / dim2_items / total_score / max_score`），严禁修改提交文件、严禁硬编码绝对路径或依赖全局状态，`stdout` 仅作诊断、返回值作为唯一权威结果。
   - **94 题跨平台纯静态解析**（其中 **12 题** `007, 010, 011, 014, 019, 022, 029, 032, 034, 037, 051, 059` 原先保留过 COM 分支，现列入 `COM_FORCED_NORMAL_VERIFIER_IDS` 并在所有平台强制传入 `OFFICEVAL_COM_ENABLED=0` 走静态解析）。
   - 仅 **6 题**（`001, 021, 023, 024, 025, 039`）列入 `COM_REQUIRED_VERIFIER_IDS`，因其判定必须依赖 Word 真实排版回流或渲染墨迹（`001` 真实页数与渲染墨迹分布、`021` 渲染整页空白与按页定位、`023` 重分页后实际页码与表格跨页、`024` 图片上下按真实分页计空白行数、`025` 表格真实回流跨页精确等值、`039` `Repaginate` 后 `ComputeStatistics` 与 `Information` 双口径页数及断点位置）。这 6 题在 Windows 上独占 **1 个串行 COM 槽位**（`MAX_COM_WORKERS = 1`），配独立实例与 `finally` 进程清理，对 `RPC_E_CALL_REJECTED` / `RPC_E_SERVERCALL_RETRYLATER` 等瞬态 COM 异常执行最多 3 次、间隔 2.0 s 的受控重试；在 Linux/macOS 的 `auto` 模式下则显式标记 `skipped` 跳过。
3. **面向不可信提交的纵深安全防线（`core/package_validator.py` & `docs/security.md`）**：
   - **解压前静态安检**：一次性报告全部 Fatal/Warning，拦截损坏/加密 ZIP、绝对路径与 `../` 目录穿越（Zip Slip）、散落顶层文件与非法目录、Windows 保留设备名（`CON/PRN/AUX/NUL/COM1..9/LPT1..9`），并实施硬上限——单包 ≤ **2 GB**、单文件 ≤ **500 MiB**、总成员 ≤ **20,000**、解压总计 ≤ **5 GB**、压缩比 ≤ **100.0×**（防 ZIP 炸弹）。
   - **解压后复核与进程/输出隔离**：解压后再以 `real.relative_to(ws_resolved)` 二次拦截符号链接逃逸；每个 Verifier 在独立子进程运行（默认超时 **600 s**，总并发 `MAX_WORKERS = 4`），单个崩溃或超时仅产生编号级系统结果而不中断批次；JSON/CSV 报告原子落盘，且对 CSV 单元格做**电子表格公式注入转义**。

---

## 三、任务背景与核心实验实证

### 3.1 数据集与双经济锚点概览
基准经 **1,715 → 595 → 282 → 100** 四级专家筛选漏斗与脱敏重建（3/3 全票终审）构建，覆盖 220 份多模态输入（Image 77 / DOCX 63 / PPTX 31 / XLSX 25 / PDF 14 / Video&Audio 10）与 115 份输出（DOCX 48 / PPTX 40 / XLSX 24 / PDF 3），横跨教育考试(25%)、商业运营(20%)、其他(18%)、学术论文(14%)、工程技术(10%)、行政事务(9%)、金融数据(4%)。每题经 20 名面试筛选标注员按 Algorithm 1 质量门控激励机制实测无 LLM 辅助工时 $H_t$（均值 **2.32 h**、中位 2.03 h、区间 0.08–8.35 h），并结合 ~20% 真实外包报价与 ~80% 三专家 $A/B \ge 2$ 异常裁剪估价确定 $P_t$（均值 **\$6.86**、中位 \$5.11、区间 \$0.88–\$29.20）。

### 3.2 三维加权榜单与排名反转（Table 3 & Appendix F）

除总分 $\mathrm{Score} = \sum_{t \in \mathcal{T}} \mathrm{Score}(t)$ 外，基准同步定义工时加权分 $\mathrm{Score}_{\mathrm{time}} = \sum_{t \in \mathcal{T}} H_t \cdot \mathrm{Score}(t)$ 与价格加权分 $\mathrm{Score}_{\mathrm{price}} = \sum_{t \in \mathcal{T}} P_t \cdot \mathrm{Score}(t)$。在统一程序化 Docker 沙箱（Ubuntu 24.04.1、LibreOffice 24.2、单题 14,400 s 超时，无 GUI）下的核心结果如下：

| 模型 / 基线 | 总分 $\mathrm{Score}$ ↑ | 工时加权分 $\mathrm{Score}_{\mathrm{time}}$ ↑ | 价格加权分 $\mathrm{Score}_{\mathrm{price}}$ ↑ | 单题成本 (USD) ↓ | 单题耗时 (h) ↓ | 零分率 | >50 分占比 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human（每题 ≥2 人最高分）** | **27.79** | **54.45** | **144.61** | \$6.8560 | 2.324 | **29%** | **21%** |
| **GLM-5.2** | **17.91** | 30.13 | 93.51 | \$1.4823 | 0.521 | — | **14%** |
| **Qwen3.7-Plus** | 17.51 | **34.73** | **106.50** | **\$0.2152** | 0.193 | **38%** | — |
| **Kimi K2.6** | 17.00 | 31.29 | 95.96 | \$0.7719 | 0.389 | — | — |
| **DeepSeek-V4-Pro** | 14.48 | 27.14 | 79.33 | \$0.6111 | **0.184** | 50% | — |
| **MiniMax M3** | 13.82 | 30.81 | 76.97 | \$1.7572 | 2.275 | 51% | — |

从评测科学视角看，主实验与消融揭示了四项极关键的实证规律：
1. **无权均分与经济价值加权发生显著排序翻转**：GLM-5.2 总分第一（17.91），但按工时和市场价加权后落后于 **Qwen3.7-Plus（34.73 / 106.50）**；且 Qwen3.7-Plus 成本仅 \$0.2152/题、零分率最低（38%）。这说明不同模型在不同复杂度/价值区间的误差分布差异巨大，单一等权均值会掩盖高价值长程任务上的失分。
2. **严苛门控下的人类基准校准信号**：初级人类取每题最优提交仍仅得 **27.79**（29% 为 0 分、仅 21% 超过 50 分），直接暴露了乘性可用性熔断与密集负向回归罚分的强大杀伤力；同时随着 $H_t$ 增大（Figure 8），人类与所有 LLM 得分均单调下滑且 LLM 降幅更剧烈。
3. **评测目标改变直接翻转 Agent 范式优劣（Section 5.4）**：使用 K2.6 底座测试 CoAct-1 三变体，在偏过程/交互态的 **OSWorld 办公子集**上排名为 `Hybrid (77.58) > CUA-Only (68.90) > Coding-Only (55.62)`；而在严格交付物验收的 **OmegaUse-OfficeVal** 上彻底翻转为 `Coding-Only (14.41) > Hybrid (13.77) ≫ CUA-Only (0.78)`——说明以最终文件质量为判准的长程评测对 GUI 累积漂移极度敏感。
4. **细分失分热点（Appendix G）**：程序化友好、目标客观的 Excel、Extract 与 Annotate 得分较高；而涉及视觉布局审美与全局原貌保真的 PPT、混合多文件、金融数据、Beautify 及开放指令则是全面短板。

---

## 四、评测体系的局限与校准缺口

1. **未公开最终人机一致率定量指标**：论文详述了四分流人机分歧消解流程，但未给出收敛后代码判分器与人类专家评分之间的 MAE、相关性或项级一致性（如 Cohen's $\kappa$ / Krippendorff's $\alpha$），外部研究者无法直接量化残余判分噪声，也难以判断人类仅得 27.79 分中有多少来自“真实交付瑕疵”、多少来自“代码规则过严导致的假阴性”。
2. **负向回归检查的“局部过严”风险**：以 `officeval_002` 为例，当用户只要求修改页眉横线时，脚本用 55 条精确 XML 常量守卫整篇论文未触碰区域，这极大提升了防破坏精度；但若任务允许一定程度的样式重排或不同办公软件（LibreOffice vs MS Word vs WPS）重新保存时发生无害的默认 XML 属性归一（如字数统计边界、轻微段间距换算差异），纯硬编码绝对值判分仍可能产生跨工具误杀。
3. **6 题 COM 依赖导致的跨平台评分缺口**：Linux 与 macOS 上无法执行需要 Word 渲染回流的 6 个 Verifier，在 `auto` 模式下直接跳过；这意味着不同评测方若分别在 Linux 容器和 Windows+Office 环境中评测同一批提交，其默认汇总口径并不一致（94 题 vs 100 题），必须显式声明评测模式并对齐分母。
4. **主观美学与高层语义维度的代码表达天花板**：尽管专家通过将主观项改写为可观测属性大幅扩大了代码可测覆盖面，但在 `Beautify`（美化排版）或 PPT 视觉层级等任务上，纯静态 XML 属性检查仍难以完全捕捉人类对视觉舒适度、图表信息传达清晰度与设计美感的综合判断。

---

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 5.1 采用“可用性硬熔断 × 对称返工负权”重构交付物判分函数
对于文档、代码库、表格、演示稿等**富状态交付物（Stateful Artifacts）**，传统“逐项加分” Rubric 存在致命漏洞——模型改坏原有关键内容却照样靠满足新需求拿 70% 分数。OmegaUse-OfficeVal 的公式 $\mathrm{Score}(t) = U_t \cdot \frac{\max(0, \sum w_c I_c)}{\sum_{w_c>0} w_c}$ 给出了极简而优雅的数学范式：
- **具体做法**：在我们的 Judge 框架中，将交付物验收强制拆为三层：
  1. **硬门控 $U_t$（乘性零分熔断）**：格式白名单、文件完整可解析、未损坏核心结构、保持可编辑性（拒绝“截图贴图冒充可编辑图表/文字”）；
  2. **正向达成权（$+1/+3/+5$）**：直接映射题干显式需求的完成度与人工耗时；
  3. **对称返工负权（$-1/-3/-5$）**：专门惩罚误改保留区、破坏既有版式、引入错乱或多余垃圾内容等**增加人类接收方修复负担**的副作用，并在 0 处截断防负分污染聚合均值。
- **适用边界与避坑**：负向检查项切忌无节制堆叠。若对 1 条正向指令叠加 50 条零容忍负向微瑕扣分，很容易造成“做对 90% 主任务，却因工具另存引入 3 处无害格式偏移被扣回 0 分”。上线前必须用**人类合格交付物 + 跨软件（Word/LibreOffice/WPS）重存样本**做回归测试，确认负向项的假阳性率处于可接受区间。

### 5.2 把主观 Rubric 编译为高对齐代码 Verifier 的“四分流人机消解 SOP”
放弃容易漂移的 LLM-as-Judge 转向确定性代码判分（呼应同库 [`EvoCowork`](./evocowork.zh.md) 与 [`FrontierCowork`](./frontiercowork.zh.md) 的确定性验证趋势）时，最大的工程挑战不是“写出脚本”，而是“让脚本真正判对且不误杀合法替代解”。
- **具体做法**：将 OmegaUse-OfficeVal 的 **LLM 初拟 → 专家修订 → Coding Agent 生成与 Reflection 反思 → 逐条人机分歧四分流消解**固化为我们的 Verifier 生产 SOP，尤其要强制执行**用真实多模型产物驱动分歧暴露**，并按四类根因分账处理：
  - 代码 Bug → 改脚本；细则歧义 → 改 Rubric；人工尺度不统一 → 校准标注指南；**等价合法实现未覆盖 → 扩充等价容错层**（如 `officeval_002` 的中英字体同义表、twips 与字符缩进互认）。
  - 同时，**补齐本论文缺失的验收门槛**：强制记录并公开最终收敛轮次的人机项级一致性（如 Cohen's $\kappa$、宏平均 F1）及分歧样本留档，作为 Verifier 上线准入的量化通行证。
- **适用边界与避坑**：并非所有交付物维度都适合强行硬编码。当某些视觉美观度或内容说服力条款被强行压成硬编码启发式（如“标题字数必须在 8–15 字之间”）时，反而会诱发死板误判（Goodhart 失真）。对于真正高阶的开放语义/视觉审美维，可采取**“确定性代码判结构/数据/防破坏底线 + 轻量固定版本 VLM/LLM 辅助审视觉美学”**的混合分层 Judge，而非一刀切。

### 5.3 建立“静态解析优先 + 渲染/COM 显式隔离”的跨平台 Verifier 治理规范
`core/config.py` 对 100 题的精密划分（94 静态含 12 题强制静态降级 + 6 题显式 COM 白名单）展示了工业级评测维护的务实智慧：
- **具体做法**：
  1. 在 `Verifier Contract` 中明文规定“**默认走无状态、零外部重依赖的静态解析（如 OOXML/AST/CSV 解析）**”，仅当判定语义本质依赖排版引擎回流（如真实分页数、跨页表格拆分、渲染墨迹溢出）时，才准许进入显式声明的渲染/自动化通道；
  2. 为非静态渲染通道配置独立串行并发池、瞬态 RPC 重试、独立实例启动与 `finally` 强制进程回收；
  3. 当评测环境缺失对应渲染依赖（如 Linux CI 缺少 Windows Office COM）时，必须将其结果显式标记为 `skipped` 并与正常 `0` 分严格隔离，禁止静默降级或按 0 分混算。
- **适用边界与避坑**：LibreOffice 与 Microsoft Office 在复杂中文排版、字体回退和分页断点上存在天然差异。若 Agent 在 Linux+LibreOffice 沙箱中解题并自检通过，却在 Windows+MS Word COM 下被判跨页超标，就会产生**“求解环境 vs 评测渲染引擎失配（Solver–Judge Engine Mismatch）”**。评测架构必须要么统一求解与判分的渲染引擎，要么在分页/空白行数类检查中给予跨引擎容差。

### 5.4 引入“工时/经济价值加权指标”防榜单失真与作弊性刷分
GLM-5.2 总分第一（17.91）却在工时加权分（30.13 vs 34.73）与价格加权分（93.51 vs 106.50）上双双输给 Qwen3.7-Plus，为所有综合型 Benchmark 提供了强有力的统计学警示。
- **具体做法**：在我们的 Judge 指标聚合层，除等权均值外，应常态化输出三组互补视图：
  1. **难度/工时/业务价值加权分**（防止模型在短平快简单题上狂刷高分、掩盖长程高价值题大面积失守）；
  2. **分桶稳健性画像**（零分率、部分进展桶、高分达成率），区分“偶尔爆发但经常翻车”与“低零分率稳健推进”；
  3. **质量—耗时—推理成本三维帕累托前沿**（剔除靠堆砌数十倍 Token/时长换取 0.5 分微弱增幅的低 ROI 刷榜方案）。
- **适用边界与避坑**：加权分对头部高权重极端样本（如单题耗时 8.35 h 或估价 \$29.20 的重题）高度敏感；如果某道高权重大题的 Verifier 存在哪怕轻微假阴性，就会成倍放大榜单方差。因此，**权重越高的题目，其 Verifier 越需要更严格的专家双盲审计与正负控制测试**。

### 5.5 将“提交物反恶意安检 + 隔离执行”设为第三方评测服务的必选基础设施
办公文档本质上是嵌套 ZIP + XML + 宏/外部引用的高风险不可信二进制载体，公开评测榜单一旦开放第三方 ZIP 上传，便直接暴露在供应链攻击面之下。
- **具体做法**：直接吸收 OmegaUse-OfficeVal `package_validator.py` 与 `security.md` 的防御清单作为 Judge 基础设施标准件：
  - 解压前静态拦截：损坏/加密包、绝对路径与 `../` Zip Slip、单包/单文件/总解压体积上限、成员数上限、压缩比阈值防 ZIP 炸弹、Windows 保留设备名清洗；
  - 解压后路径逃逸二次校验（防符号链接穿透）+ 禁用不可信宏/旧版二进制格式 + 独立子进程单题超时隔离；
  - 报告输出原子落盘 + CSV 单元格公式注入转义（防止恶意提交文件名在评审员用 Excel 打开汇总表时触发 `=CMD|...` 攻击）。
- **适用边界与避坑**：子进程超时与资源隔离仅防误崩溃和常见资源耗尽，不足以抵御针对解析库（如 `lxml`/PDF 解析器/Office COM）的 0-day 内存破坏漏洞；面向公网开放的评测流水线必须叠加**一次性无网络容器 / 非管理员专用最小权限账户 / 文件系统配额**构成纵深防御。

---

## 六、原始资料与溯源

- **论文**：[arXiv:2607.27155 — OmegaUse-OfficeVal: Benchmarking LLM Agents on Long-Horizon Office-Suite Tasks with Economic Grounding](https://arxiv.org/abs/2607.27155)
- **项目主页与榜单**：[omegause-officeval.github.io](https://omegause-officeval.github.io/)
- **开源评测框架与 Verifiers**：[GitHub — baidu-frontier-research/OmegaUse-OfficeVal](https://github.com/baidu-frontier-research/OmegaUse-OfficeVal)（Apache-2.0）
- **数据集**：[Hugging Face — baidu-frontier-research/OmegaUse-OfficeVal](https://huggingface.co/datasets/baidu-frontier-research/OmegaUse-OfficeVal)
- **原始收集表溯源**：[`Material-Collection/07-cowork-multi-turn-benchmark.md`](../../Material-Collection/07-cowork-multi-turn-benchmark.md)（序号 4）
- **查阅核验范围**：已完整精读 arXiv:2607.27155 全文及附录 A–G、开源仓库 README、安全与契约文档（`docs/verifier-contract.md`、`docs/security.md`）、核心调度与安检源码（`core/config.py`、`core/package_validator.py`、`core/verifier_registry.py`）以及代表性 Rubric 与纯 OOXML 验证脚本（`data/rubrics-en/officeval_002.json`、`verifiers/officeval_002_verifier.py`）。
