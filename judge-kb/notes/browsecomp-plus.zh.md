---
title: 'BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents'
short_name: BrowseComp-Plus
year: 2026
authors: Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)
tags:
- 题目真实性与去泄漏
- Judge 校准与对齐
- 统计稳健性与防漂移
category: 12-knowledge-retrieval-benchmark
one_liner: 将 BrowseComp 锚定到 10 万篇人工核验固定语料，用开源 Judge 解耦推理与检索贡献。
links:
  paper: https://aclanthology.org/2026.acl-long.1023/
  code: https://github.com/texttron/BrowseComp-Plus
  blog: https://texttron.github.io/BrowseComp-Plus/
  dataset: https://huggingface.co/datasets/Tevatron/browsecomp-plus
---

# BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents

[English](./browsecomp-plus.md) | **中文**

> **核心提要**：ACL 2026 长文（滑铁卢大学、CSIRO、昆士兰大学、CMU 等）。针对实网搜索评测因网页动态漂移、检索期污染与黑盒搜索 API 导致的不公平和不可归因困局，BrowseComp-Plus 将 OpenAI BrowseComp（1,266 题）重铸为 **830 道经人工文本跨度（text span）核验的多跳深搜题 + 100,195 篇固定离线语料**。从评测科学（Judge）视角看，本工作提供了一套教科书级的**立体化、防漂移、强解耦评测样板**：（1）在端到端准确率之外，同步引入**闭卷无检索参数记忆基线（`None` Retriever）**排查训练期污染，引入 **Evidence Recall / Citation Recall / Cited Ratio** 解耦“蒙对、搜到与忠实引用”，引入 **RMS 校准误差（C.E.）与实测美元开销**刻画可靠性与成本效益；（2）完成闭源 `GPT-4.1 Judge`、开源固定权重 `Qwen3-32B Judge` 与 `Substring Match` 的全量 34 组对标，并基于防漂移考量将榜单官方判分器切换为固定开源权重 `Qwen3-32B`；（3）对全矩阵 Agent × Retriever 执行两两 **McNemar 显著性检验（$p \le 0.05$）**，并以 **Oracle 上界（93.49% + 人工复核余量）**作为语料可解性硬验收标准。

## 一、研究动机与评测失真诊断：为什么端到端黑盒榜单不可信

以原版 BrowseComp 为代表的深搜 Agent 基准直接把模型接入实时商业 Web Search API，虽测试了完整系统的瞬时表现，但在评估方法论上存在三重结构性失真：

1. **环境漂移与检索期污染（Search-time Data Contamination）**：开放互联网内容随时间增删改，基准难度持续漂移；同时答案本身极易被公开仓库泄露并被商业搜索引擎直接索引（论文引用 Han et al., 2025 指出，仅 HuggingFace 上 Humanity's Last Exam 就存在 3% 的检索期答案泄露）。
2. **变量纠缠导致不可归因（Confounded Agent vs. Retriever）**：黑盒 Web Search API 不公开排序算法且随时静默更新，测出来的单一准确率把“LLM 的多轮规划与推理能力”和“底层搜索引擎的召回排序质量”强行混为一谈。既不能保证不同时期评测的 Agent 公平可比，也无法回答 IR 社区关心的核心问题——“强 LLM 时代，更强的检索器到底还有多大价值？”
3. **单点短答案准确率遮蔽过程漏洞**：只看最终短答案对不对，无法区分“靠参数记忆背出答案”“靠随机蒙对”“搜到了正确网页却不会引用”与“扎扎实实按证据链推理并精准归因”。

为此，BrowseComp-Plus 将经典信息检索的 **Cranfield 范式**扩展至多轮 Agentic Deep Search：先通过“OpenAI o3 持答案反向证据挖掘（1,266 → 1,005）→ 14 名 IR 硕博 >400 小时强制 text span 标注与 ≥20 分钟人工补搜（1,005 → 830）→ GPT-4o 去代词子查询拆解 × SerpAPI 困难负例抓取”构建 **100,195 篇固定离线语料库**（每题均含 6.1 篇 `evidence_docs`、2.9 篇语义 `gold_docs`、76.28 篇困难负例，默认工具返回 `top_k=5 × 512 tokens`），再在此确定性沙箱上构建**五维立体评测与统计检验体系**。

## 二、五维立体评测框架、Judge 协议与防漂移工程

```text
                        [BrowseComp-Plus 五维解耦评测体系]
                                         │
    ┌──────────────────┬─────────────────┼─────────────────┬──────────────────┐
    ▼                  ▼                 ▼                 ▼                  ▼
1. 终局答案判分    2. 污染与可解审计  3. 过程与引用归因  4. 校准与成本效率  5. 纯检索 TREC 双轨
· 主表: GPT-4.1    · 闭卷 None 基线   · Evidence Recall  · RMS Calibration  · pyserini trec_eval
· 榜单官方防漂移:  · Oracle 闭环校验    (检索轨迹并集)     Error (p=2, β=100) · qrel_evidence.txt
  固定开源         · 100× FineWeb     · Citation Recall  · # Search Calls   · qrel_golds.txt
  Qwen3-32B          规模稳健性检验     (行内 [docid])   · 实测 API 美元    · Recall@{5,100,1000}
  (非思考模式)     · Canary XOR 混淆  · Cited Ratio      · Pairwise McNemar · nDCG@10
  全量 34 组对标     防爬虫预训练污染   = CitRec / Rec     检验 (p <= 0.05) · RankLLM 重排消融
```

### 2.1 LLM-as-a-Judge 协议设计与从闭源 GPT-4.1 向固定开源 Qwen3-32B 的防漂移迁移

- **结构化四字段 Judge Prompt（Figure 8 & `scripts_evaluation/evaluate_run.py`）**：
  沿用 BrowseComp 判分范式，要求 Judge 对 `[question]`、`[response]`、`[correct_answer]` 输出四个严格字段：`extracted_final_answer`（若无明确最终答案填 `'None'`）、`reasoning`（**显式禁止 Judge 自行解题、禁止评论背景、禁止为标准答案以外的选项辩护**，仅聚焦抽取答案与标准答案是否存在实质语义差异）、`correct`（二元 `'yes'` / `'no'`，数值允许微小误差，拒绝歧义与不等价）、`confidence`（抽取 0%–100% 置信度，缺省填 `100`）。仓库开源版 `evaluate_run.py` 在此基础上进一步明晰了语义宽容边界——允许合法字符串变体以及**更精确或更详尽但附加细节均正确**的回答。
- **核心防漂移升级（`docs/llm_as_judge.md` & Appendix G Table 10）**：
  原版 BrowseComp 与本文 ACL 主表采用闭源 `GPT-4.1` 作为 Judge。但社区指出闭源 API 随时可能版本静默更新或彻底下线，会摧毁基准的长期可复现性。因此作者在官方评测脚本和榜单提交规范中**正式迁移至固定开源权重 `Qwen/Qwen3-32B`**（在 vLLM 中设置 `chat_template_kwargs={"enable_thinking": False}` 关闭思考链以提速，并用多格式正则兼容 Markdown 加粗/非加粗字段抽取），并在 **Table 10** 对全部 **34 组** Agent × Retriever 运行进行了 `Substring Match` vs `GPT-4.1 Judge` vs `Qwen3-32B Judge` 的三方全量对标：

| 代表组合（Agent + Retriever） | Substring Match | GPT-4.1 Judge | Qwen3-32B Judge | Qwen3 − GPT-4.1 差值 |
| :--- | ---: | ---: | ---: | ---: |
| `GPT-5` + Qwen3-Embed-8B | 65.18% | 70.12% | 71.69% | +1.57% |
| `GPT-5` + BM25 | 51.69% | 55.90% | 57.59% | +1.69% |
| `o3` + Qwen3-Embed-8B | 60.48% | 63.49% | 65.90% | +2.41% |
| `gpt-oss-120B-high` + Qwen3-Embed-8B | 40.24% | 42.89% | 44.10% | +1.21% |
| `Sonnet 4` + Qwen3-Embed-8B | 33.73% | 36.75% | 37.35% | +0.60% |
| `Opus 4` + Qwen3-Embed-8B | 33.13% | 36.14% | 36.75% | +0.61% |
| `GPT-4.1` + Qwen3-Embed-8B | 34.46% | 35.42% | 36.39% | +0.97% |
| `Gemini 2.5 Flash` + Qwen3-Embed-8B | 31.45% | 33.01% | 34.58% | +1.57% |
| `Qwen3-32B` + Qwen3-Embed-8B | 9.76% | 10.36% | 10.72% | +0.36% |
| `SearchR1-32B` + Qwen3-Embed-8B | 11.81% | 10.36% | 11.08% | +0.72% |

**对 Table 10 与 `evaluate_run.py` 的精细审计洞察**：
1. **排序高度保序但存在温和系统偏宽**：在全部 34 组对比中，`Qwen3-32B Judge` 与 `GPT-4.1 Judge` 的相对排序几乎完全一致，平均绝对差值 **< 1%**；不过值得 Judge 研究者警惕的是，该偏差并非零均值随机噪声，而是呈现出轻微但一致的正向偏置（`Qwen3-32B` 在绝大多数高分组比 `GPT-4.1` 偏宽松 **+0.6% 至 +2.4%**），因此跨论文横向引用分数时绝不能把 `GPT-4.1` 分数与 `Qwen3-32B` 分数直接混比！
2. **LLM Judge 对 Substring Match 的双向纠偏**：在强模型上（如 `GPT-5` 65.18% vs 70.12%），Substring Match 因无法识别格式/别名等价产生约 3–5% 的假阴性；而在 `SearchR1-32B` 上（11.81% vs 10.36%），Substring Match 反而比 GPT-4.1 偏高——因为短答案字符串恰好作为无关子串碰巧出现在错误长回复中导致**假阳性**。
3. **源码级复现细节警示**：审计 `scripts_evaluation/evaluate_run.py` 发现其默认参数 `--temperature` 设为 **`0.7`**（而非 `0.0` 贪心解码），这会给单次本地 Judge 引入轻微采样波动；工程复用时应显式覆写为 `--temperature 0.0` 实现严格确定性判分。

### 2.2 过程证据召回、引用忠实度与校准误差指标

- **Evidence Recall（搜索过程覆盖）**：取 Agent 在整个多轮检索交互中接触过的全部文档 ID 并集 `retrieved_docids`，计算其对人工标注 `evidence_docs` 的召回率。
- **Citation Recall 与 Cited Ratio（引用忠实度解耦）**：Agent Prompt（Figure 7）强制要求在 `Explanation` 中用行内方括号 `[docid]` 引用依据文档。`evaluate_run.py` 用正则抽取行内引用，计算 **Citation Recall**（实际引用的文档占 `evidence_docs` 的比例）以及 **Cited Ratio**（`Citation Recall / Evidence Recall`，即“已经被搜进上下文的有用证据中，Agent 最终成功识别并引用的比例”）。
- **RMS Calibration Error（C.E.）**：沿用 HLE 与 Hendrycks `calibration_tools.py` 实现（`calib_err(confidence, correct, p="2", beta=100)`，按等样本量分箱计算 $L_2$ 校准误差，要求有效样本数 $\ge 100$），衡量模型自报置信度与真实准确率的一致性。
- **纯检索器双轨 TREC 指标**：提供 `qrel_evidence.txt` 与 `qrel_golds.txt` 两份标准 TREC 相关性文件（其中 `gold` 按**语义含答案**定义，拒绝机械子串匹配），通过 `pyserini.eval.trec_eval` 计算 `Recall@{5, 100, 1000}` 与 `nDCG@10`。

### 2.3 题目可解性验收、原题排雷与统计显著性校验

1. **强制 Text Span 标注 + 20 分钟补搜门槛 + 交叉复审**：14 名 IR 研究组学生（含 6 名 IR 博士）经 1 小时内部开发集试标培训 + 40 分钟边界案例教学视频，总计投入 **> 400 人工小时**。标注员不能仅勾选“通过”，必须在解析后的网页正文中显式高亮支撑每条 Clue 的精确 text span；若 `o3` 初始结果不足，须修改线索并人工上网补搜至少 20 分钟才可判废。质控阶段从每人历史标注中随机抽 10 题在群内交叉复审（平均一致率 **> 80%**），一旦发现某标注员存在系统性理解偏差，**强制其返工重标全部历史样本**。
2. **三类原题缺陷排雷实证（Appendix A）**：1,005 题经人工精审淘汰 175 题（留存 830 题，通过率 82.6%），系统暴露了原版 BrowseComp 中难以靠自动脚本发现的三类典型废题：

| 脏题类别 | 典型实证案例（Appendix A） | 剔除规模 | 对 Judge 审计的核心启示 |
| :--- | :--- | :---: | :--- |
| **事实错误 / 同名实体混淆** | 题干要求找出“后来重返演艺圈的作者所著书名”，人工沿标准答案溯源发现，写书作者与重返演艺圈的演员实为**同名同姓的两个不同人** | 若干 | 单看 QA 对无法发现逻辑谬误，唯有强制回溯并高亮每条 Clue 的原文 span 才能彻底排雷 |
| **隐性依赖动态外部工具** | 题目反复要求查询任意两地之间的 Google Maps 驾驶/步行距离，静态抓拍页面无法合法替代动态地理 API | **42 题** | 静态检索基准必须划清环境能力边界，严防把“缺少专用 API”混算成“模型检索推理失败” |
| **多解未收全 / 格式歧义** | 题目询问某互联网论坛故事的作者用户名，标准答案仅收录了三位合法署名作者用户名中的 1 个 | **13 题** | 若答案集合不完备，任何严格匹配或 Judge 都会把答出另外两位合法作者的模型判为假阴性 |

3. **Oracle 闭环可解性审计（Section 5.3）**：将人工标注的全部正例文档直接喂给**非推理模型** `GPT-4.1`，准确率达 **93.49%**（远高于配 BM25 的 14.58%）；作者对余下 **6.51%** 错题逐条人工全量复核，确证证据链 100% 自洽完备、失误全源于 `GPT-4.1` 自身推理失误。开源 `Qwen3-32B` 在同等 Oracle 下也达 **83.25%**（其中 50 题/6% 仅因正例超上下文窗口），由此把“语料缺证据”与“模型不会多轮交错检索”彻底切分。
4. **统计显著性、成本透明化与防泄漏混淆**：
   - **配对显著性矩阵（Appendix F, Figure 11）**：对全部 Agent × Retriever 组合执行两两 **McNemar's test（$p \le 0.05$）**，清晰界定哪些领先具有统计显著性；
   - **完整执行轨迹开源**：鉴于 `o3`（\$741–\$836）与 `Opus 4`（\$1,842–\$2,044）单次全量跑批极其昂贵，官方通过 `download_run_files.sh` 释放全部昂贵基线原始轨迹，使社区可零推理成本直接复现 Judge 校准与引用分析；
   - **Canary 加密防污染（`decrypt_dataset.py`）**：HuggingFace 公开的查询、答案与相关性标注采用 BrowseComp Canary GUID 派生 SHA-256 密钥 + XOR + Base64 混淆存储，防爬虫直接吞入下游模型预训练语料。

### 2.4 官方源码 `evaluate_run.py` 的指标实现细节

直接审计仓库 `scripts_evaluation/evaluate_run.py` 可确认三项落地细节：（1）**行内引用解析**同时支持单文档 `[20]` 与多文档方括号列表解析，并区分 `citation_coverage`（含引用回复占比）、`avg_citations`、`Citation Precision` 与 `Citation Recall`；（2）**校准误差计算**直接复用 Hendrycks `calib_err(confidence, correct, p="2", beta=100)`，当有效样本不足 100 条时发出警告并置 0.0；（3）**Judge 输出正则容错**兼容 `**field:**`、`**field**:` 与无加粗 `field:` 三种 Markdown 变体，避免因开源模型排版微小差异导致解析归零。

## 三、核心实验发现：从评测视角看“污染、检索增益与引用脱节”

综合 Table 1–9，BrowseComp-Plus 的解耦设计揭示了四项只有拆开黑盒才能看到的深层评估结论：

| 评测维度 | 关键对比组 | 核心量化实证 | Judge 视角的诊断意义 |
| :--- | :--- | :--- | :--- |
| **参数记忆 / 污染排查** (`None` Retriever) | `GPT-5` & `o3` vs 其余 8 款模型 | `GPT-5` 闭卷 **26.18%**、`o3` **19.52%**；其余全部仅 **0.48%–7.47%**（`Claude`/`Gemini 2.5 Flash`/`gpt-oss` 均 $\le 3.2\%$） | 论文直指 `o3`/`GPT-5` 可能已在预训练/后训练见过原版 BrowseComp；无闭卷对照会高估其真实深搜能力 |
| **检索器解耦增益** (BM25 → Qwen3-Embed-8B) | 全系 10 款 Agent | `GPT-5` 55.90%→**70.12%**（\$400→\$361）；`o3` 49.28%→63.49%（\$836→\$741）；`Sonnet 4` 14.34%→36.75%；`Opus 4` 15.54%→36.14%（\$2,044→\$1,842）；`gpt-oss-120B-high` 28.67%→**42.89%** | 换检索器可让同模型翻倍以上且**同步降搜索轮次与美元开销**；不固定检索器对比 Agent 毫无公平性可言 |
| **搜到 ≠ 会引用** (Recall vs Citation Recall / Cited Ratio) | `gpt-oss-120B-high` vs `Opus 4`（均配 Qwen3-Embed-8B） | `gpt-oss-120B-high` 准确率更高（42.89% vs 36.14%）、Recall 略高（52.63% vs 50.84%），但 Citation Recall 更低（29.33% vs **36.67%**），Cited Ratio 仅 55.73% vs **72.13%** | 准确率高不代表证据归因忠实；`GPT-5` Cited Ratio 77.3%–79.0%，`gpt-oss-120B` 与 `o3`（57%–60%）则大量漏引已搜到的关键文档 |
| **二阶段工具与推理预算缩放** | Reranker / `get-doc` / `gpt-oss` effort | Top-20 `Qwen3-8B` 重排：`GPT-4.1` 35.42%→**47.11%**，`gpt-oss-20B-high` 34.58%→**40.24%**；`get-doc`：`GPT-4.1` 35.42%→**43.61%**；`gpt-oss-20B` low→high：13.37%→34.58%（搜索 1.87→23.87，C.E. 36.34%→27.81%） | 检索增强、全文阅读、推理努力三者对准确率、成本和校准误差的作用方向截然不同，必须拆维衡量 |

此外，纯检索器 TREC 评测（Table 2）揭示：在复杂推理查询上，`BM25` Evidence R@5 仅 1.2%，`jina-colbert-v2` 仅 5.7%，最强稠密 `Qwen3-Embed-8B` 也仅 **14.5%**（Gold R@5 18.5%），叠加 Top-100 `Qwen3-32B` / `ReasonRank-32B` 重排后可大涨 +20.5 至 +24.0 个百分点；而在 **FineWeb-edu 977 万篇文档百倍扩容测试（Tables 7–8）** 中，尽管未标注文档拉低了稠密检索器绝对分数，所有检索器与 Agent 的相对排序完全稳定。

## 四、评测体系的方法边界与未解盲区

1. **静态快照无法评判开放式长报告与时变事实**：虽然强制输出了 `Explanation` 与行内 `[docid]`，但主准确率仍仅核验简短确定答案（Exact Answer），行内引用也只评估了文档级集合召回，并未逐句检验“引用文档是否真正蕴含该句声明（Claim-level Entailment）”。
2. **闭卷记忆与实搜能力的交互污染难以彻底剥离**：即便有了 `None` 闭卷基线暴露 `GPT-5`（26.18%）和 `o3`（19.52%）的参数记忆，当这些模型接入本地检索器时，仍可能凭借预训练记忆直奔答案关键词反向搜索（“先知答案再搜证据”），从而在 `Recall` 与 `Accuracy` 上均获得隐性红利——静态复刻既有公开题库（BrowseComp）无法根除这一历史污染。
3. **未标注假阴性（FN）与 `o3` 采集偏置**：100K 语料无法穷举标注全部网页，部分检索器或 Agent 找到未标注有效证据时，Evidence/Citation Recall 会出现系统性低估；初始候选 URL 由 `o3` 生成亦存在轻微来源分布偏置。
4. **开源 Judge 的轻微宽松偏差与默认温度**：如前所述，`Qwen3-32B` 在 Table 10 中系统性比 `GPT-4.1` 偏宽 +0.6%–+2.4%，且默认代码温度为 `0.7`，跨机构复现时需统一锁定确定性解码参数并注明 Judge 版本。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 1. 建立“闭源标定 + 固定开源权重锁定”的防漂移 Judge 准入协议

- **论文锚点**：BrowseComp-Plus 直面了 `GPT-4.1` 作为闭源 API Judge 可能静默漂移或退市的长期风险，将官方评测迁移至固定权重 `Qwen3-32B`（关闭 thinking 模式），并用全量 34 组实验的 Table 10 证明两者排序一致、平均差值 < 1%，同时揭露了简单 Substring Match 兼具假阴性（格式变体）与假阳性（短答案偶发命中）的双重缺陷。
- **我们的落地做法**：建设我们的 Judge 基础设施时，将以下四步设为标准流程：
  1. **绝不把长期榜单绑定在闭源在线 API Judge 上**：闭源强模型只作研发期“金标准参照”，正式发布前必须完成至少一款**固定 Commit Hash 的开源 Judge 权重**的全量对标（汇报相关系数、Cohen's Kappa、平均偏差与方向性偏置）；
  2. **强制贪心确定性解码**：开源 Judge 一律锁定 `temperature=0.0`（修补本文 `evaluate_run.py` 默认 `0.7` 的隐患），并固定 Prompt 模板与 `chat_template` 开关；
  3. **把“禁止 Judge 自行解题”写入系统约束**：仿照 Figure 8 明确要求 Judge 先抽取 `extracted_final_answer`，禁止对题面背景发散或替模型辩护，防止强推理 Judge 推翻标准答案；
  4. **标注 Judge 版本血统**：任何榜单数字旁强制附带 `judge_model_id` 与解码配置，禁止跨 Judge 版本直接拼接比较。
- **边界与避坑**：开源 Judge 与闭源 Judge 即使平均差值 < 1%，也要核查是否存在**单向系统偏宽**（如本文 `Qwen3-32B` 普遍高 1%–2%）或**家族自偏置（Self-Preference）**——例如用 Qwen3-32B 评判 Qwen 系模型与其他模型时，需额外做人工抽检核查偏置是否对称。

### 2. 把“无工具闭卷基线（Parametric-Only Baseline）”列为所有工具/检索 Benchmark 的强制审计项

- **论文锚点**：Table 1 中不起眼的 `None` 行堪称全篇最具杀伤力的防污染探针——在 8 款模型闭卷仅 0.48%–7.47% 的对照下，`o3`（19.52%）与 `GPT-5`（26.18%）的异常高分立刻拉响了原版 BrowseComp 存在训练期污染的警报。
- **我们的落地做法**：在 Judge KB 对任何检索增强、代码库排错、联网研究或工具调用 Benchmark 进行**题目真实性与去泄漏审计**时，强制要求提供**无环境/无工具闭卷测试结果**：
  - 设定闭卷警戒红线（如多跳实网题闭卷准确率 > 10% 即触发污染核查）；
  - 对闭卷能答对的题目单独切分出 `uncontaminated_subset`（全系主流模型闭卷均错的子集）汇报净增量分数，并结合 **Recall-Accuracy 联合检查**排查“未搜到任何核心证据却答对答案”的隐性作弊样本。
- **边界与避坑**：闭卷测试低分并不代表完全无污染（模型可能只记住部分实体线索，仍足以在搜索中开挂）；因此闭卷基线必须与加密发布（Canary XOR）、新近动态题目或合成反事实实体替换结合使用。

### 3. 用“Oracle 闭环可解性审计 + 强制 Span 标注 + 原题排雷三清单”把关题目质量

- **论文锚点**：BrowseComp-Plus 通过三道关口把原版 BrowseComp 的 1,266 题筛成高质量 830 题：（1）人工强制在解析正文标出每条 Clue 的精确 text span（而非点一下确认）；（2）揪出同名实体混淆、42 题隐性动态工具依赖、13 题多解不唯一；（3）用非推理模型 `GPT-4.1` 跑 Oracle 取得 **93.49%**，并对剩余 **6.51%** 错题人工 100% 复核确证无缺链。
- **我们的落地做法**：在构建我们的数据集质量评审器（Dataset Quality Judge）时，将 **Oracle Solvability Gate** 固化为上线的硬性验收标准：
  - 将题目及对应最小充分真值证据/工具状态直接供给一个可靠的非推理基线模型求解，要求通过率达到预设高门槛（如 $\ge 90\%$），并**强制人工全量复审所有 Oracle 失败样本**——这能以极低成本一次性扫清缺证据、解析乱码、截断丢答案与答案本身有误的废题；
  - 人工质检规范强制执行“**Span 级落点 + 抽样交叉复审 + 系统错误全量返工**”机制，并把“实体同名歧义 / 隐性外部 API 依赖 / 合法多解未收全”列为标准排雷清单。
- **边界与避坑**：Oracle 模型本身可能因上下文超长而失误（如本文 `Qwen3-32B` Oracle 83.25% 中有 6% 是上下文溢出所致），因此选作 Oracle 验收的模型必须具备充裕上下文窗口与稳定指令遵循能力，避免把模型窗口限制误判成题目不可解。

### 4. 解耦过程证据召回与引用忠实度（Cited Ratio），终结“只看最终答案”的粗放评分

- **论文锚点**：Table 1 的 `Recall`、`Citation Recall` 与 `Cited Ratio` 揭示了一个极其反直觉的事实：`gpt-oss-120B-high` 的最终准确率（42.89%）与搜索召回（52.63%）双双击败 `Opus 4`（36.14% / 50.84%），但在引用归因上却大幅落后（Citation Recall 29.33% vs 36.67%，Cited Ratio 仅 55.73% vs 72.13%）。
- **我们的落地做法**：对所有涉及检索、多文档阅读或工具取证的评测任务，Judge 不应只汇报单一 `Accuracy`，而应建立**四联解耦诊断仪表盘**：
  1. **过程证据召回（Search/Tool Recall）**：有没有真正接触到关键信息？
  2. **引用忠实度（Citation Recall & Cited Ratio）**：接触到之后有没有正确识别并显式归因？
  3. **置信度校准（RMS Calibration Error）**：不知道的时候是否诚实低置信，而不是盲目自信（如本文 `GPT-4.1` C.E. 68.96% vs `GPT-5` 9.11%）？
  4. **成本-步数帕累托前沿（Accuracy vs. Search Calls / USD Cost）**：是靠蛮力堆 25 轮工具调用换来的分数，还是靠精准规划少步高效达成？
- **边界与避坑**：文档级 `[docid]` 召回仍可能被“把所有搜到的文档全塞进末尾引用列表”刷高（Citation Stuffing）。因此务必像本文 arXiv Table 3 那样**同时监控 Citation Precision 与 Avg # Citations**，必要时引入句级声明核验（Claim-level Attribution）防滥引刷分。

### 5. 将配对统计显著性检验（McNemar's Test）纳入常态化榜单汇报

- **论文锚点**：面对 830 题上动辄 0.5%–1.5% 的细微分数差（例如 `Sonnet 4` 36.75% vs `Opus 4` 36.14%），BrowseComp-Plus 在 Appendix F 对全部 Agent × Retriever 组合执行了两两 **McNemar 配对检验（$p \le 0.05$）**，明确区分哪些领先具有统计显著性、哪些纯属样本波动。
- **我们的落地做法**：对于所有二元 0/1 判分（正确/错误）的评测集，Judge 报告脚本应自动计算系统间的**配对 McNemar 检验**（对于连续/部分分指标则用配对 Bootstrap 置信区间或 Wilcoxon 符号秩检验），并在榜单上对无显著差异的模型以“并列梯队”或显著性矩阵呈现，防止团队在 0.5% 的噪声波动上浪费训练迭代或错误淘汰好方案。
- **边界与避坑**：当两两比较矩阵维度较大（如几十个模型组合）时，未校正的多重比较会提高第一类错误（假阳性显著）概率；在严格科研对比或自动化进化棘轮选优决策中，应对 $p$ 值施加 Holm-Bonferroni 或 Benjamini-Hochberg FDR 校正。

## 六、原始资料与溯源

- **原始调研汇总条目**：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 1）
- **正式论文（ACL 2026 Long Papers, pp. 22349–22370）**：<https://aclanthology.org/2026.acl-long.1023/>（完整下载研读正式版 PDF 全文、Table 1–10、Figure 1–11 与 Appendix A–I；早期预印本为 `arXiv:2508.06600`）
- **官方代码与 Judge 实现**：<https://github.com/texttron/BrowseComp-Plus>（深度核验 `README.md`、`docs/llm_as_judge.md`、`scripts_evaluation/evaluate_run.py`、`scripts_build_index/decrypt_dataset.py` 与 `search_agent/prompts.py`）
- **项目主页与榜单**：<https://texttron.github.io/BrowseComp-Plus/>
- **Hugging Face 数据集**：<https://huggingface.co/datasets/Tevatron/browsecomp-plus>
- **核验备注**：本文所述源码级细节（`Qwen/Qwen3-32B` 关闭 thinking、`--temperature 0.7` 默认值、Hendrycks `calib_err(p="2", beta=100)`、正则引用抽取及 Canary SHA-256+XOR 解密）均直接核验自官方 GitHub `main` 分支源码；全量 34 组三方 Judge 对比严格对齐 ACL 2026 Appendix G Table 10。
