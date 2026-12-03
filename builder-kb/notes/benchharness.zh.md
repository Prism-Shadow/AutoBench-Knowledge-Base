---
title: 'BenchHarness: Benchmark Everything Everywhere All at Once'
short_name: BenchHarness
year: 2026
authors: CUHK MMLab, CPII, CUHK-SZ, SLAI, SDU, Huawei (Shiyun Xiong, Dongming Wu, Peiwen Sun, Yuang Ai, Bokang Yang, Wencheng Han, Xiao-Hui Li, Xiangyu Yue)
tags:
- 自动造题闭环
- 任务设计
- 难度与抗饱和
category: 19-auto-benchmark
one_liner: 仿脑–小脑规划-执行与错题对照精炼自动造题框架，低成本将饱和老数据重铸为高难多模态基准。
links:
  paper: https://arxiv.org/abs/2606.06462
  code: https://github.com/Shiyun-x/Benchmark-Agent
  blog: https://benchmarkagent.github.io/
---

# BenchHarness: Benchmark Everything Everywhere All at Once

[English](./benchharness.md) | **中文**

> **核心提要**：BenchHarness（`arXiv:2606.06462`，2026 年 6 月 v1 原名 *Benchmark Agent*，2026 年 11 月 v2 正式定名 *BenchHarness* 并新增反馈精炼闭环）聚焦一个极具工程杠杆的核心问题：**给定自然语言评测需求与目标题量，如何自动化复用并确定性改造已有标注数据集，快速重铸出抗饱和、强区分度且高良率的定制多模态基准**。系统采用仿脑–小脑分层三段式架构——**Benchmark Planner（大脑）**负责子任务拆解、Dataset Card 双通道检索、真实样本抽检与全局配额求解（带强制上游回退）；**Benchmark Executor（小脑）**受代码级媒体契约与四阶段状态机约束，结合非 LLM 参数化确定性工具库完成单样本合成、定向外网取证与三步入库质检补货；**Guidance Agent（精炼环）**则在模型试跑后先验真错题标答、再与匹配正例对照提炼机制级构造指南，从原始样本池二次重铸。在 `General-Bench` 池上，BenchHarness 以 **0.2–0.3 分钟/题**（较人工 5–6 分钟提速 **20×–25×**）建成 **16 套跨模态基准共 3,200 题**（人工复核正确率 **98.2%**、证据对应 **99.1%**、任务对齐 **99.6%**）；配对实测显示，原本已饱和在 **80.0%–100.0%** 准确率的旧源样本经重铸后，同批模型得分下降 **5.8–72.7 pp**，模型对绝对分差扩大 **+2.9 至 +27.3 pp**，且终审通过率达 **76.7%**（较单 Agent 裸调工具的 **18.8%** 提升 **4.1 倍**）。

---

## 一、研究动机与版本演进：为什么“重铸已饱和旧数据”是抗饱和的关键杠杆

随着 LLM 与 MLLM 的高频迭代，静态基准的饱和速度越来越快（论文 Figure 2 直观展示了连续多代 Qwen 与 Qwen-VL 模型在经典基准上迅速逼近天花板，模型间区分度被压缩殆尽）。然而，从零采集原始素材、组织专家标注并建立质控极其耗时——论文 v1 实测显示，手工构造单道多模态推理题平均需要 **5–6 分钟**，难以跟上模型季度甚至月度级的演进节奏。

另一条极具性价比的技术路线是**复用并重铸已有的大规模标注数据集**，利用其经过校验的底层素材与事实元数据服务于全新评测目标。但现有自动化构造方案（如 AutoPaperBench、ConDABench、TimeSeriesExamAgent、AutoBencher、ArenaBencher 等）通常存在两大局限：① **强绑定特定任务类型或预先手工选定的数据源**，无法响应开放式自然语言评测需求；② **只自动化了局部环节**（例如仅改写题干或仅演化旧题），缺乏把“需求拆解 → 数据源发现与抽样验真 → 蓝图设计 → 确定性多模态变换 → 质检补货 → 错题反馈重铸”贯通起来的端到端可靠编排（Harness）。

> **论文两版演进脉络（v1 vs v2）**：
> - **`v1`（2026-06，*Benchmark Agent*）**：提出规划-执行两阶段多 Agent 框架，在 15 套基准上验证了可行性；引入 Grounding 阶段三维 **Score-and-Filter** 剪枝（对齐度、鲁棒性、信号保留度），并实测单题构造耗时 **0.2–0.3 分钟/题**（对比人工 Audio-based Reasoning 6 分钟/题、Art Reasoning 5 分钟/题，提速 **20×–25×**）。
> - **`v2`（2026-11，*BenchHarness*）**：统一面向 `General-Bench` 多模态语料池重建 **16 套跨模态基准 × 200 题 = 3,200 题**（7 套 Image–Text、5 套 Audio–Text、4 套 Image–Audio–Text），正式定型仿脑–小脑架构并新增核心模块 **Refinement with Feedback（基于模型错题与匹配正例对照的二次重铸环）**，补全跨 4 骨干模型对比与全组件消融实验。下文构造机制以 v2 与开源代码仓 `Shiyun-x/Benchmark-Agent` 为主轴，清晰标注 v1 补充数据。

---

## 二、仿脑–小脑三段式造题架构与工程实现细节

BenchHarness 将端到端基准构造拆解为高层次规划（Benchmark Planner）、低层次受控合成（Benchmark Executor）与反馈驱动再构造（Refinement with Feedback）三大闭环：

```text
用户自然语言评测目标 R + 目标题量（query JSON）
                        │
                        ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  模块一：Benchmark Planner（大脑 —— 需求编译、数据源验真与配额规划）           ║
║  ┌──────────────┐   ┌─────────────────────────────────┐   ┌──────────────┐  ║
║  │ Design Agent │──▶│ Grounding Agent                 │──▶│ Allocation   │  ║
║  │ Proposer     │   │ Preference → Search(BM25+TFIDF) │   │ Agent        │  ║
║  │ Revise/Discard   │ → Assess(抽真样本核验) → Plan   │   │ Alloc→Diagnose  ║
║  │ (1-3正交子任务)│◀──┤ (每子任务至少1个已验蓝图,上限5) │◀──┤ →Adjustment  │  ║
║  └──────────────┘   └─────────────────────────────────┘   └──────────────┘  ║
║       ▲ ─────────────── 强制上游回退（无可用数据源或容量不足即退回重设计）───────┘  ║
╚══════════════════════════════════════╤══════════════════════════════════════╝
                                       │ 输出可执行计划 B = {(s_i, {(d_ij, b_ij, q_ij)})}
                                       ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  模块二：Benchmark Executor（小脑 —— 四阶段受控合成 + 非LLM确定性工具库）      ║
║  对每个已分配原始样本（附代码级契约 + 子阶段磁盘缓存支持断点续跑）：              ║
║   ① Proposal（2-3种实质不同方案 + 按需定向 Web Search 取一手证据）            ║
║   ② Design  （单样本细案：素材改动、目标能力介入机制、强干扰项区分逻辑）        ║
║   ③ Generation（调用非LLM参数化确定性工具合成媒体 + 从成品反推金标；受阻触发Replan）║
║   ④ Quality Review（Initial Review → 单次 Repair → 独立 Final Review）       ║
║   ⑤ 自动补货（通过数 < 配额 q_ij 时，从未用原始样本池继续抽样补足）            ║
╚══════════════════════════════════════╤══════════════════════════════════════╝
                                       │ 导出初版基准 E^(0)
                                       ▼
╔═════════════════════════════════════════════════════════════════════════════╗
║  模块三：Refinement with Feedback（0-2 轮错题/正例对照驱动的二次重铸）         ║
║  反馈模型试跑 E^(t-1) ──▶ Guidance Agent 四步流水线：                         ║
║    Exploration(选匹配正例) → Case Review(先验真错题标答!) → Synthesis(提炼机制)║
║    → Guidance Review(构造最易变体 weakening_rewrite 反捷径自检；无据则弃权)    ║
║  输出子任务级指南 g_i^(t) ──▶ 交回 Executor 从【原始样本池】重新构题得 E^(t)   ║
╚═════════════════════════════════════════════════════════════════════════════╝
```

### 2.1 Benchmark Planner（大脑）：带强制回退的三 Agent 规划闭环

Planner 的核心输入是宽泛的自然语言需求 $R$（例如 *"I want to evaluate whether a model can understand a target speaker amid overlapping speech."*）与目标总题量，输出为结构化构造计划：

$$\mathcal{B} = \{(s_i, \mathcal{G}_i)\}_{i=1}^{N}, \quad \mathcal{G}_i = \{(d_{i,j}, b_{i,j}, q_{i,j})\}$$

其中 $s_i$ 为可测子任务，$d_{i,j}$ 为选定原始数据集，$b_{i,j}$ 为数据集级变换蓝图，$q_{i,j}$ 为初始分配样本配额。三个子 Agent 协作并强制携带**上游回退链**：

1. **Design Agent（正交子任务拆解与 Schema 固化）**：
   - 将抽象目标编译为 **1–3 个**单样本输入-输出型正交子任务 $\mathcal{S} = \{s_i\}$，为每项明确 `id`、`name`、`description`、`answer_type`（优先 `choice`，其次 `binary`/`label`/`span`）、`modalities`、`sample_schema` 与 `keywords`；
   - 通过显式工具循环推进：`proposer(guidance)` 生成候选 → `process_proposed_subtasks(accepted_subtask_ids)` 决选 → `llm_revise_one_subtask` 局部修补缺陷 / `discard_subtask` 清理冗余 → `case_resolved` 冻结；
   - **关键防泄漏约束**（Appendix B.2.1）：明文禁止在多模态任务的输入 Schema 中加入会替代真实感知的冗余文本字段，并强制选择题选项内嵌于 `question` 文本。
2. **Grounding Agent（双通道检索 + 真实样本 `Assess` + 蓝图 `Plan`）**：
   - 遵循一条极重要的工程原则：**判断的是“源数据的改造潜力与可行性”而非原样质量**——原素材内容、标注与正确 QA 视为可信事实（旧错选项不视为可信），哪怕原任务模态或难度完全不匹配，只要通过预置工具可桥接即有价值。
   - 分为三步工具调用：
     - **`Search`（含 `Preference`）**：先由 `Preference` 结合子任务描述理想数据源的模态、标注结构与领域，再用 **BM25 + TF-IDF 余弦相似度**在本地 Dataset Card 索引库（由 `built_dataset_card.py` 预处理指向 `raw_meta.source_json`）的**双通道（原生任务描述 + 可用素材元数据）**上检索候选池 $\mathcal{D}_i$；
     - **`Assess`（真样本抽检）**：针对每个候选数据集的具体疑点，批量实际打开并检查代表性原始样本（防止只看 Dataset Card 简介出现“图文不符”误判）；
     - **`Plan`（数据集级蓝图起草）**：结合样本抽检结论与 Executor 工具能力规格，起草数据集级改造蓝图 $b_{i,j}$（留给 Executor 去做单样本实例化）；同时维护压缩的 `working_note` 决策历史，每个子任务最多保留 **5 个** `planned/ready` 蓝图以防检索发散（v1 阶段另配合对齐度、鲁棒性与信号保留度三维 Score-and-Filter 剪枝）。
   - **强制回退门禁**：只有当每个 $s_i \in \mathcal{S}$ 均至少拥有 1 个已验收的 $(d_{i,j}, b_{i,j})$ 时才流转下游；否则将具体缺口作为 `grounding_feedback` **退回 Design Agent 修订子任务定义**。
3. **Allocation Agent（配额求解与瓶颈诊断）**：
   - 运行 `attempt_allocation → diagnose_allocation → [set_subtask_allocation_order / set_subtask_dataset_allocation_order / refine_quota]` 小步微调循环（明文防止参数震荡），综合子任务优先级与数据集实际容量求解配额 $q_{i,j}$；若容量仍存在硬缺口，将诊断反馈回传上游重新设计或重新锚定。

### 2.2 Benchmark Executor（小脑）：四阶段受控状态机、非 LLM 确定性工具库与代码契约

拿到计划 $\mathcal{B}$ 后，Executor 逐条处理每个被分配的原始样本（蓝图 $b_{i,j}$ 作为初始方向，允许按样本实情灵活微调或替换），并把全部中间产物按子阶段落盘缓存（`cache/<query_id>/`）以支持大规模造题断点续跑：

1. **Proposal（多方向发散 + 定向外部取证）**：
   - 检查单条原始样本的内容、媒体与正确标注，提出 **2–3 种实质不同**的改造方向（每项须以 `source_refs` 锚定原始字段路径）；
   - 明文警示“堆砌更多事实、观点或更长选项并不等于真正的难度”；仅在具体构思需要外部事实支撑时触发定向 Web Search（优先权威一手来源），将检索到的关键事实与真实 URL 记入内部 `evidence` 供后续核查（不强制泄露给解题者）。
   - *论文实例（Figure 7，Animal Reasoning）*：原始样本仅为一张德国牧羊犬图片和品种标签；Executor 在 Proposal 阶段检索该犬种的历史工作角色（在无围栏农田边“巡守边界 tending”防止羊群踩踏作物），据此设计出区分“驱赶 driving / 引导 leading / 聚集 fetching / 巡边 tending”四种牧羊方式的场景应用题。
2. **Design（样本级细案）**：
   - 选定一个最有潜力的方向，把“素材改造”与“问答逻辑”联合规划（本阶段禁止再次搜索）：明确哪些原始前提保留、哪些交由解题者自行推断、哪条证据交互链决定唯一结论；对多选题须提前定义**正确项与强迷惑干扰项的实质排他边界**，而将最终措辞与标签留给 Generation。
3. **Generation（非 LLM 参数化确定性工具合成 + `Replan` 恢复）**：
   - **纯确定性非 LLM 变换工具库（Appendix B.1 & v1 Appendix A.3）**：所有感知素材改造均由显式参数化的非 LLM 程序算子完成，杜绝生成式模型引入不可控语义幻觉并保证 100% 可追溯复现：
     - *Text-to-Speech (TTS)*：支持语言、语速、音量、音高可控，并锁定同一说话人跨轮音色一致（仓库通过 `synthesize_audio.py` 接入 MiniMax 音色配置独立渲染音频作业 `evaluation_with_audio_settings.json → evaluation_ready.json`）；
     - *Speech Segment Mixing*：按精确起止时间戳、停顿与分轨增益执行多段语音顺序拼接或**重叠混音（overlapping speech）**；
     - *Environmental Noise Injection*：按低/中/高三档强度注入指定环境背景噪声；
     - *Background Music Mixing*：在保持前景语音时长不变的前提下，以指定语信比混入带**英文人声歌词与伴奏**的音乐（基于本地 `JamendoLyrics` 语料库），制造极强的语义干扰；
     - *Image Degradation*：提供 1–5 级可控图像退化（空间模糊、光度畸变、压缩伪影、遮挡、噪声）及尺寸调整；
     - *Speech-to-Text (STT)* 与文件/数据结构确定性程序处理。
   - **自底向上反推金标 & `Replan` 兜底**：Generation 返回成品前必须从**完成后的新题干与素材重新推导验证金标答案**（绝不盲目沿用原数据集旧标签）；若生成期遇到前提缺失或约束冲突受阻，触发 **`Replan`** 模板在不发新搜索的前提下基于已有源素材重构可行设计。
4. **Quality Review & 自动补货**：
   - 依次流经 `Initial Review`（输出具体缺陷定位、成因、可执行改法与可观测验收条件）→ `Repair`（单次整题重写并重算金标，禁止敷衍删句留下隐蔽捷径）→ 独立 `Final Review`（仅放行最多 4 处 $\le 80$ 字符的安全局部文本微修，大缺陷直接拒收）。若通过题数未达配额 $q_{i,j}$，自动从未使用的源样本池追加轮次补货。
5. **开源代码级工程护栏（核验自 `Shiyun-x/Benchmark-Agent` 源码）**：
   - `generation_contracts.py`：与具体模型客户端解耦的确定性内容/媒体契约，提供 SHA-256 指纹、JSON dot-path 规范化与多轨音频/对话作业规范检查；
   - `argument_repair.py`：独立 Schema 修复器，在“**严禁改动逐字语音文本、说话人身份、段序、时间轴、声学设置与题干答案**”的调用方硬不变量下修复工具参数外层格式错误；
   - `verification.py`：内置模态验证器 `MODAL_VALIDATORS` 与基于 `stable_seed` 的选项规范化洗牌，消除选项位置偏置；
   - `rule_ledger.py`：针对特定符号逻辑类需求（如 Query 40）提供的可选无模型精确规则账本推理引擎，保证严密符号演算零幻觉。

### 2.3 Refinement with Feedback（v2 核心创新）：错题/正例对照驱动的二次重铸

完成初版基准 $\mathcal{E}^{(0)}$ 后，BenchHarness 支持 **0–2 轮**反馈精炼（主实验图文用 `Qwen3.8-27B`、含音频用 `Qwen3.8-Omni-Flash` 试跑；16 套基准中 2 套用 0 轮、9 套用 1 轮、5 套用 2 轮）。其核心引擎 **Guidance Agent** 通过严格的四步科学归因杜绝“盲目加难”与“放大坏题”：

1. **Exploration（挑选匹配正例控制组）**：按子任务统计与目录为典型错题挑选素材类型、目标与范围最接近的**答对控制样本**，用以界定对照边界。
2. **Case Review（先验真错题标答！）**：逐条仅依据解题者可见输入检查错题参考答案与证据——**任何标答存疑或缺失关键媒体的样本标记为 `questionable`/`unverifiable`，严禁用于提炼加难规律**；仅在确认无误的真错题上解剖诱惑干扰线索与决定性证据关系，在正例上记录已被模型攻克的区分或可能捷径。
3. **Synthesis（机制级聚类而非主题聚类）**：按“失效的证据关系 + 干扰项为何可信”聚类提炼可迁移的英文子任务构造指南 $g_i^{(t)}$，写明诱惑线索、决定性区分与原始素材中的可观测触发条件，并严格把个案 ID 隔离在分析字段外。
4. **Guidance Review（`weakening_rewrite` 反捷径自检与弃权门控）**：
   - 对每一条候选指南，强制构造**满足该指南措辞的最简单问题（`weakening_rewrite`）**——如果这道简单题能轻松避开所观察到的难点，就必须收紧适用条件、显式排除简单变体或直接删除该方向；
   - 若审核后没有留下足够被验真的错题支撑，显式返回 `readiness = insufficient_evidence`、`mechanisms = []`、`guidance = ""`，宁缺毋滥。
5. **从原始样本池重新构题**：最关键的防过拟合设计在于——**Executor 只拿到原始未改造样本池与 $g_i^{(t)}$，完全看不到上一轮旧错题或分析日志**，从头重走 Proposal → Design → Generation → Quality Review 生成 $\mathcal{E}^{(t)}$ 并用同一模型重测。

---

## 三、16 套跨模态基准全景、实验结果与深度消融

### 3.1 16 套跨模态基准设计与配对破饱和实测

基于默认骨干 `GPT-6.1-Sol` 与 `General-Bench` 源池，BenchHarness 构造了 **16 套基准 × 200 题 = 3,200 题**：
- **Image–Text（7 套）**：Visual Answerability、Textual Misdirection、Narrative Causality、Diagnostic Evidence、Artwork Reasoning、Geographic Reasoning、Animal Reasoning；
- **Audio–Text（5 套）**：Target-Speaker Tracking（参考声纹 + 重叠语音）、Speaker Attribution（连续背景音乐下跨非相邻轮次绑定说话人条件修正）、Audio Misdirection、Audio Answerability、Lyric Interference（带英文演唱歌词背景音乐下追踪口语修正与否定规则）；
- **Image–Audio–Text（4 套）**：Visual Coverage（多视角照片 + 语音询问确定存在/缺失/无法判定）、Visual Detail QA、Scene Misdirection（语音与文字**双重联手给出极具迷惑性的错误解读**，迫使模型依据真实照片推翻误导，MiniCPM-o 4.5 与 Qwen3-Omni-30B-A3B 在该项上仅得 **1.5%**！）、Art-Historical Reasoning。

**核心质量、难度与区分度实证（v2 Tables 1–3 & Figures 4–6）**：
1. **极高产出良率与人机一致度**：16 套基准双审稿人严格并集审查（每套 50 题，任一人判 Fail 即 Fail）达 **99.1%** 证据对应（9/16 满分）、**99.6%** 任务对齐（7/16 满分）；全量 200 题人工终裁正确率均值为 **98.2%**（范围 96.0%–100.0%）；双异构 LLM 裁判（`GPT-6.1-Sol` + `Seed-2.1-Turbo`）四维均值 **98.3–99.9**，且在低分尾部与人工高度吻合。
2. **重铸已饱和源样本（6 套含原生准确率的配对实验）**：同一批模型在原始源样本上准确率已饱和至 **80.0%–100.0%**，经 BenchHarness 变换重铸后得分大幅下探 **5.8–72.7 pp**，模型对之间的绝对分差扩大 **+2.9 至 +27.3 pp**。
3. **跨规模、跨代际严格单调尺缩**：
   - 7 套 Image–Text 基准上，9 个开源模型中 **8 个均分低于 65%**（仅 `DeepSeek-V4.1-Flash` 突破），而 `Qwen3-VL-8B → 32B`、`Qwen3.5-9B → 27B` 在**全部 7 套基准**上严格单调提升；闭源旗舰同样拉出清晰阶梯（如 `GPT-6.1-Sol` 在 7 套上全线压制 `GPT-5.6-Sol`，`Gemini-3.8-Flash` 全线压制 `3.6-Flash`）；
   - 9 套含音频基准上，5 个开源 Omni 模型均分**全部低于 65%**（最高 `Qwen3.8-Omni-Flash` 62.9%），且 4 个 Qwen Omni 模型（`Qwen3-Omni-30B-A3B < 3.5-Omni-Flash < 3.5-Omni-Plus < 3.8-Omni-Flash`）在**全部 9 套基准上的相对排名 100% 保持一致**。

### 3.2 跨骨干普适性与组件消融（v2 Tables 4–5）

在 3 套跨模态代表基准（Artwork Reasoning、Audio Answerability、Scene Misdirection，各 200 题）上开展了两组关键归因实验：

1. **Direct Generation（单 Agent 写 Python 搜卡 + 调同套工具库）vs BenchHarness（4 种开源/闭源骨干）**：
   - 全 4 种骨干接入 BenchHarness 后全面提升：Task Alignment 均值从 **78.2 跃升至 92.1（+13.9）**，Answer Validity 从 **91.2 升至 95.8（+4.6）**，且所有骨干（含 `DeepSeek-V4.1-Flash`、`Qwen3.5-397B-A17B`、`Gemini-3.8-Flash`）在全部 4 个质量维度上均达 **$\ge 85.4$**（典型如 `Qwen3.5-397B-A17B` 在 Audio Answerability 上 Format Quality 从 85.4→100.0、Evidence Corr. 从 81.7→98.4、Task Align. 从 73.3→94.8）。这有力证明**造题质量的核心驱动力是系统化的 Harness 编排，而非绑定某一个最贵闭源模型**。
2. **固定 `GPT-6.1-Sol` 骨干的逐组件消融（三套代表基准明细与均值）**：

| 消融设置 | 3 基准 Task Align. 均值（明细） | 3 基准 Answer Valid. 均值 | Final Review 终审通过率均值（Artwork / Audio / Scene） | 核心构造归因 |
| :--- | :---: | :---: | :---: | :--- |
| **Full BenchHarness** | **99.6**（99.2 / 99.5 / 100.0） | **98.9** | **76.7%**（72.0 / 87.0 / 71.0） | 规划、抽检、受控执行与错题精炼协同，质量与良率双优 |
| w/o Refinement（0 轮反馈） | 99.6（99.6 / 99.7 / 99.6） | 99.5 | **67.7%**（62.5 / 79.5 / 61.0） | 错题对照精炼不仅定向提难，还把终审良率再抬升 **+9.0 pp** |
| w/o Grounding（BM25+TFIDF 裸检索） | 93.8（95.8 / 91.6 / 94.0） | 94.6 | **53.2%**（26.5 / 80.5 / 52.5） | 跳过 `Preference/Assess/Plan` 使 Artwork 终审良率雪崩至 **26.5%**（均值掉 23.5 pp） |
| w/o Design（单任务不拆解） | 83.9（95.8 / 87.1 / 68.8） | 93.6 | **41.0%**（47.5 / 32.0 / 43.5） | 复合三模态需求未拆正交子任务，Scene Misdirection 对齐跌至 **68.8** |
| **w/o Executor（轻 Agent 调同套工具）** | **90.1**（94.2 / 95.9 / 80.3） | **95.4** | **18.8%**（15.5 / 23.0 / 18.0） | **最大产率瓶颈**：哪怕保留同样蓝图与工具库，去掉四阶段受控执行使良率暴跌超 4 倍（>81% 被终审拦下） |

### 3.3 局限与适用边界

1. **数据源与工具箱覆盖上限**：BenchHarness 的核心范式是“改造已有标注素材”，若目标垂域缺乏可索引的 Dataset Card 基础池，或所需题型超出预置工具算子（例如需要全新交互式仿真物理引擎或私有企业数据库），系统无法凭空造题。
2. **任务形态局限于静态多选/QA**：目前聚焦单轮输入-输出的感知与推理题，尚未拓展至 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.zh.md) 或 [EnvAudit](./envaudit.zh.md) 所处理的长程容器沙箱与多步状态交互型 Agent 任务。
3. **单一反馈家族的过拟合隐患与音频代理模态盲区**：精炼阶段仅用 `Qwen3.8-27B` / `Qwen3.8-Omni-Flash` 试跑，若迭代轮数增加需引入外部 Held-Out 模型监控泛化；且音频精炼与审查读取的是转写文本与合成参数而非真实波形（被测模型听原生音频），无法完全捕获声学掩蔽失真，因此作者明确建议保留轻量人工终审。

---

## 四、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 4.1 优先建设“Dataset Card 资产库 + 参数化确定性工具箱”，以老数据重铸替代盲目从零采标
- **论文锚点**：BenchHarness 证明，无需每次从零花 5–6 分钟/题重新采标；只要建立标准化本地 Dataset Card 索引与一组非 LLM 确定性变换工具（重叠语音混音、带人声歌词背景音乐、1–5 级可控图像退化、跨模态误导注入），就能在 **0.2–0.3 分钟/题**内把饱和度 80%–100% 的旧数据重铸成压分 5.8–72.7 pp、拉大区分度且保持单调尺缩的新基准。
- **落地做法**：在我们自建 Benchmark 工厂中，把历史上已饱和的公开数据集和内部老语料全部抽象为统一的 **Dataset Card 目录**（记录模态、字段 Schema、样本量、可信标注项、原始文件路径），并沉淀一套**与 LLM 解耦的纯确定性扰动/合成算子库**（音频混音、视觉退化、表格/文档噪声、跨文件矛盾注入、代码仓库变体生成）；接到新评测需求时，优先尝试“老素材 + 确定性变换 + 定向权威检索”的组合重铸路径。
- **适用边界与避坑**：老数据重铸极度依赖原标注的事实可信度，切记落实 BenchHarness Grounding Prompt 中的纪律——**只把原素材内容、标注与正确 QA 视作可信事实，绝不把原题的错误干扰项当成真事实引用**；且对于完全缺乏现成素材底座的全新场景（如新 UI 交互、新科研实验环境），仍须老老实实走环境采集或仿真建设路线。

### 4.2 在规划阶段强制“正交子任务拆解 + 真实样本 `Assess` 抽检 + 无落地即回退”三道硬闸
- **论文锚点**：组件消融给出了最直观的量化教训——去掉 `Design` 拆解会让复杂三模态需求（Scene Misdirection）的任务对齐直接掉到 **68.8**、良率掉 35.7 pp；去掉 `Grounding` 的真样本 `Assess` 与蓝图规划改用 BM25+TF-IDF 裸检索，会让 Artwork Reasoning 的终审良率从 **72.0% 雪崩至 26.5%**！
- **落地做法**：自动造题系统的 Planner 严禁“拿到用户一句话就直接检索 Top-K 数据集开造”，必须拆成三步带回退的状态机：① 先把复合需求拆解为 1–3 个单目标正交子任务与严格 `sample_schema`（防冗余文本泄漏多模态感知）；② 检索出候选 Dataset Card 后，**必须执行批量真样本 `Assess` 抽检**（亲眼看 3–5 条真实数据长什么样、缺什么字段）再起草数据集级蓝图；③ 只要某子任务找不到已验真的蓝图或容量不足，**强制退回上游修订子任务或重配额**，绝不硬凑烂源。
- **适用边界与避坑**：`Assess` 与多轮上游回退会增加规划期 Token 消耗，应效仿 BenchHarness 给 Grounding 设硬上限（如每个子任务最多保留 5 个 planned/ready 蓝图、限定 Allocation 调整轮次防参数震荡），把规划成本锁在总成本的极小比例内。

### 4.3 用“四阶段受控 Executor 状态机 + 代码级不变量契约”取代单 Agent 自由发挥
- **论文锚点**：BenchHarness 最惊人的消融结论是 `w/o Executor`——即使保留完全相同的数据源、蓝图、工具库与终审门控，一旦把四阶段受控执行换成单 Agent 自由调用工具，终审通过率立刻从 **76.7% 暴跌至 18.8%**（超 81% 算力打水漂）；相反，一旦套上结构化 Harness，连开源 397B 或轻量闭源骨干也能打出 $\ge 85.4$ 的高质量分。
- **落地做法**：在工程上彻底放弃“一个大 System Prompt 让单个 Agent 一气呵成写题”的做法，将单样本合成拆为职责隔离的四步流水线：**多方向 Proposal（按需查一手外部证据并留存 URL）→ 冻结搜网的 Design（显式设计强干扰项排他逻辑）→ 受契约约束的 Generation（从成品反推金标 + 受阻走 `Replan`）→ Initial Review / 单次 Repair / 独立 Final Review + 自动补货**；同时把确定性约束写成 Python 代码护栏（`generation_contracts` 指纹与路径检验、`argument_repair` 严守不改内容只修 Schema、全阶段落盘缓存断点续跑、稳定种子洗牌选项）。
- **适用边界与避坑**：过长的串行状态机对延迟和工程维护有一定成本；在迭代初期务必为每阶段保存 JSON 缓存，以便局部调试某一环节（例如只改 Repair 提示词）时无需重跑昂贵的检索与媒体合成。

### 4.4 用“先验真错题 + 匹配正例对照 + `weakening_rewrite` 自检 + 原始池重造”做防过拟合加难闭环
- **论文锚点**：v2 的 Refinement with Feedback 不仅定向拉升了难度，还让终审通过率再升 **+9.0 pp**（67.7% → 76.7%）。它避免“越迭代题越烂”的四大法宝值得全盘借鉴：① 绝不拿未经标答验真的错题总结规律；② 用结构相近的答对控制组反证真实失效机制；③ 用 **`weakening_rewrite` 对抗自检**拷问每条指南“按这句话能写出的最简单题是否会绕过难点”，无充分证据宁返回 `insufficient_evidence` 也不硬编规则；④ **把指南交回 Executor 从原始样本池重新构题**，绝不直接拿旧错题打补丁。
- **适用边界与避坑**：如果全程只用一个模型家族（如 Qwen3.8）做反馈试跑且连续迭代多轮，仍可能暗中定向针对该家族的特定短板过拟合；我们在实际落地中应配置**至少 2 个异构家族的反馈模型**并留出 **Held-Out 第三方模型**监控每轮重铸是否保持跨家族单调尺缩与区分度提升。

### 4.5 突破“静态多选”边界：把 BenchHarness 规划–执行编排迁移到动态任务与原生媒体闭环
- **论文锚点**：BenchHarness 自身坦言其当前局限于静态 QA/多选题且音频精炼停留在转写文本层，但在多模态资产编排与断点缓存上已高度模块化。
- **落地做法**：当我们要把自动造题扩展到工具调用、代码仓修复或长程办公交付物时，可以复用 BenchHarness 的 **Planner（需求拆解 + 源资产卡抽检 + 配额求解）+ 受控 Executor 状态机 + 确定性工具库** 骨架，将下游的“文本/媒体合成算子”替换为“环境与测试夹具合成算子”（参考 [AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.zh.md) 的可执行代码沙箱），并在多模态工具合成完毕后强制增加**原生渲染产物抽检**（如用多模态 Omni 模型直接听渲染后的混音 WAV 核查前景语音可懂度，而非仅读合成参数 JSON）。
- **适用边界与避坑**：一旦从静态 QA 走向可执行沙箱，单纯的“单次文本 Repair”不足以修好环境级 Bug，必须把 [EnvAudit](./envaudit.zh.md) 或 [Benchmarks' Last Exam](./benchmarks-last-exam.zh.md) 中的容器隔离、参考解可执行验证与负样本测试纳入 Executor 的硬性入库门禁。

---

## 五、原始资料与溯源

- **原始收集表**：[19-auto-benchmark.md](../../Material-Collection/19-auto-benchmark.md)（序号 7）
- **论文原文（v1: 2026-06-04 *Benchmark Agent*；v2: 2026-11-25 *BenchHarness*）**：https://arxiv.org/abs/2606.06462
- **官方代码仓库**：https://github.com/Shiyun-x/Benchmark-Agent
- **项目主页与样例演示**：https://benchmarkagent.github.io/
- **相关同库对照笔记**：[AutoBenchmark (Meta RAM)](./autobenchmark-meta-ram.zh.md) · [EnvAudit](./envaudit.zh.md) · [Benchmarks' Last Exam](./benchmarks-last-exam.zh.md)
- **查阅核验范围**：已完整精读 `arXiv:2606.06462v2` 全文 HTML（Section 1–5、Table 1–5、Appendix A–F 含全部 16 套基准需求/子任务表、Planner/Executor/Guidance 完整 Prompt 模板与 16 例失败样本）及 `arXiv:2606.06462v1` 关键章节（Score-and-Filter、Table 5 耗时对比、Appendix A.2 正交指标定义），并核验 `Shiyun-x/Benchmark-Agent` 仓库 README 及 `generation_contracts.py`、`argument_repair.py`、`rule_ledger.py`、`verification.py` 等核心模块源码。
