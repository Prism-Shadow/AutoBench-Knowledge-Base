---
title: 'FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents'
short_name: FreshStack
year: 2025
authors: Nandan Thakur, Jimmy Lin, Sam Havens, Michael Carbin, Omar Khattab, Andrew Drozdov (University of Waterloo, Databricks)
tags:
- 检索语料构建
- 真值与参考解
- 自动造题闭环
category: 12-knowledge-retrieval-benchmark
one_liner: 面向新兴技术域的自动 RAG 造题框架，用 GitHub 快照、AST 切片与融合池化压至约 270 美元。
links:
  paper: https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html
  code: https://github.com/fresh-stack/freshstack
  blog: https://fresh-stack.github.io/
  dataset: https://huggingface.co/datasets/freshstack/queries-oct-2024
---

# FreshStack: Building Realistic Benchmarks for Evaluating Retrieval on Technical Documents

[English](./freshstack.md) | **中文**

> **核心提要**：针对传统 IR/RAG 基准（BEIR、MS MARCO、Natural Questions、CodeSearchNet）“浅短搜索词、专为检索人为简化、静态陈旧与污染过拟合”三大顽疾，滑铁卢大学与 Databricks 团队在 NeurIPS 2025 Datasets & Benchmarks Track 提出 **FreshStack**——一套**可定期刷新、跨领域复用的全自动技术文档 RAG 基准构建框架**。它瞄准 2023 年后兴起或大版本迭代的 5 个小众技术生态（LangChain、YOLO v7/v8、Laravel 10/11、Angular 16–18、Godot4），从 Stack Overflow 抽取含高赞采纳答案的真实复杂长问题（672 题，平均题干 350–497 tokens 且半数以上混杂代码与报错日志）；通过共现标签定位 34 个关联 GitHub 仓库并在统一日期（2024-10-22）冻结快照，借助 Tree-sitter AST 与 `semchunk` 切出 **271,842 个 $\le 2048$-token 文档块**；再用 GPT-4o 拆解原子事实点（**Nuggets**，均 3.0–3.5 条/题），结合 **4 种异构检索器 × 5 种 Inference/Oracle 查询策略**构建防空洞候选池并执行二元支撑判定与全要点可支撑硬过滤。全 5 域自动构建总成本仅 **\$260–\$275**（较人工同等标注 **\$19,000–\$20,000** 降本约 70 倍），已被 HuggingFace **RTEB** 与 Databricks **KARLBench** 正式采纳。本文基于 NeurIPS 2025 Camera-Ready 全文、官方主页及 `freshstack` 开源代码完成一手精读。

---

## 一、研究动机：为什么传统 IR/RAG 基准正在失效？

尽管检索增强生成（RAG）已成为工业界缓解大模型幻觉、接入私有/实时知识的主流范式，但现有评测基准却存在三项结构性失真，导致“榜单高分”无法转化为真实开发场景中的可靠性：

1. **缺少真实开放长问题（Lack of Realistic Complex Queries）**：传统 QA 基准（Natural Questions、TriviaQA、HotpotQA、MS MARCO）多由短搜索框查询或众包抽取式短答构成。然而真实工程师向 RAG 提交的提问长达 **350–500 tokens**，混杂问题背景、多段源代码、版本迁移报错堆栈与隐式多跳约束——与短查询截然不同。
2. **“为 RAG 而造题”造成人为偏易（Artificially Easy）**：作者一针见血地指出——**“RAG 是一种方法，而不是问题本身（RAG represents an approach rather than a problem）”**。大量现有基准从给定文档反向生成问题，天然保证了“单篇文档即可命中答案”；而现实中是**先有棘手的真实社区疑难问题，再去跨多个关联代码库与文档库中拼凑分散的证据片段**。
3. **静态与泛化域引发污染、过拟合与陈旧化（Static & Unspecialized）**：通用静态基准（如 BEIR）发布不久即遭遇三重退化——预训练数据污染、榜单反复调参过拟合，以及技术版本迭代导致的答案过时。

**FreshStack 的核心破局思路**：不把精力耗费在人工打磨一套一次性静态题库上，而是打造一套**端到端低成本（< \$300）、零手工改写、可按季度滚新的自动基准工厂**，把“真实开发者问答社区（Stack Overflow 采纳解）”与“规范多仓库技术源码快照（GitHub）”结构化桥接起来。

---

## 二、五阶段全自动基准构建流水线（论文 + 源码级拆解）

FreshStack 的端到端数据生产链路（论文 §3–§4 及 `freshstack` 开源代码）完全通用，可无缝迁移至任意“社区问答 + 规范技术文档/代码库”场景：

```text
[Stage 1: 新兴域筛选与 QA 抽取] Stack Overflow XML 归档 (2024-10, 提问窗口 2023.01–2024.06)
    └─ 2023+ 新标签/大版本、≥50 帖、强制含 Accepted Answer → 5 大领域 1,149 条初始候选问答
                │
                ▼
[Stage 2: 共现标签驱动的多仓库快照与 AST 切片] (2024-10-22 统一 git clone 34 个仓库)
    ├─ top_k_co_occuring_tags.py (默认 top-25) 识别生态关联库 → 人工确认 GitHub URL
    └─ CodeFileChunker (Tree-sitter AST + 贪心合并防碎片) / TextFileChunker (semchunk)
       / IpynbFileChunker (nbconvert + 魔术命令注释化) → ≤2048 tokens, 271,842 块
                │
                ▼
[Stage 3: Grading-Notes 风格原子事实拆解] GPT-4o (temp=0.1)
    └─ 从 (SO Question + Accepted Answer) 抽取可解析原子 Nuggets (均 3.0–3.5 条/题)
                │
                ▼
[Stage 4: Inference × Oracle 多策略四模型融合建池] (消除 Sampling Holes 与家族偏置)
    ├─ 4 异构检索器: BM25 + BGE-Gemma2(9B) + E5-Mistral(7B) + Voyage-large-2(16K)
    ├─ Min-Max 归一化求和融合 (top-100) × 5 种查询构造 (原题/子问/闭卷HyDE/SO答案/Nuggets)
    └─ 各取融合 Top-20 合并形成高覆盖文档判断池 (平均 ~50 候选文档/题)
                │
                ▼
[Stage 5: 批量 CoT 支撑标注与两级可解性硬过滤] GPT-4o (单次调用 n+k, k≤20)
    ├─ Step 1: 剔除全题零支撑文档的查询 (−11.8%)
    └─ Step 2: 激进剔除"含任意 1 条无支撑 Nugget"的查询 (−34.2%) → 留存 672 道高信噪比真题
```

### 2.1 Stage 1：新兴小众域选择与“宁缺毋滥”QA 抽取

- **选域标准**：在 2024 年 10 月版 Stack Overflow XML 归档（CC BY-SA 4.0，每季度更新）中，仅筛选 **2023 年后新建或发布大版本、且帖子数 $\ge 50$**（遵循 TREC 评测最小低方差查询数惯例）的技术标签。按活跃度从高到低挑选 5 个互补的编程生态域，所有问题均提问于 **2023 年 1 月至 2024 年 6 月**。
- **质量门禁**：`examples/scraping/parse_and_extract_queries.py` 流式解析 XML，**只保留拥有题主采纳答案（`AcceptedAnswerId`）的高赞问答**，舍量保质。

| 领域（Topic） | 技术方向 | 留存题数 `#Q` | 文档块数 `#Docs` | 关联仓库 `#GH` | 均 Nuggets/题 | 题干均长（tok） | 答案均长（tok） | 题干含代码率 | 答案含代码率 | 均正例文档/Nugget | 均正例文档/题 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LangChain** | 机器学习（ML） | 203 | 49,514 | 10 | 3.1 | 473.4 | 233.8 | 83.3% | 62.1% | 5.7 | 10.9 |
| **YOLO v7 & v8** | 计算机视觉（CV） | 57 | 27,207 | 5 | 3.5 | 497.1 | 191.7 | 70.2% | 71.9% | 3.9 | 7.4 |
| **Laravel 10 & 11** | 后端开发（PHP） | 184 | 52,351 | 9 | 3.0 | 474.4 | 155.5 | 43.5% | 51.1% | 3.2 | 6.0 |
| **Angular 16–18** | 前端开发（TS） | 129 | 117,288 | 4 | 3.2 | 463.3 | 215.1 | 69.8% | 57.4% | 4.4 | 8.7 |
| **Godot4** | 游戏开发 | 99 | 25,482 | 6 | 3.3 | 350.4 | 263.0 | 52.5% | 52.5% | 2.9 | 5.9 |
| **总计 / 区间** | **5 大互补编程域** | **672** | **271,842** | **34** | **3.0–3.5** | **350–497** | **156–263** | **43.5–83.3%** | **51.1–71.9%** | **2.9–5.7** | **5.9–10.9** |

值得特别注意的是 FreshStack 独特的**“长问短答”分布**（Table 1 & Figure 4）：与传统基准截然相反，开发者提问平均长度（350–497 GPT-4o tokens）是采纳答案（156–263 tokens）的 **1.3–3.0 倍**，因为用户必须粘贴大段业务代码、配置与报错日志，而精准定位修复往往只需十来行关键代码。

### 2.2 Stage 2：共现标签驱动的多仓库语料组装与 AST 感知切片

真实技术问答常常跨越单一官方仓库边界——例如解决 LangChain 报错可能需要查阅 ChromaDB 的迁移文档或 `openai-python` 源码。FreshStack 的语料构建包含三项极其扎实的工程细节：

1. **共现标签发现生态边界（`top_k_co_occuring_tags.py`）**：统计每个领域帖子中最频繁共现的 Top-$k$（默认 25）标签，过滤掉 `python` 这类过泛标签后，锁定核心生态关联仓库并经人工核验 URL（如 LangChain 纳入 `langchain`、`langchainjs`、`chroma`、`openai-python`、`openai-cookbook`、`llama_index`、`transformers`、Azure OpenAI 示例共 10 仓；Laravel 纳入 `laravel/framework`、`livewire` 与 `php/php-src`、`php/doc-en` 共 9 仓；Angular 纳入 `angular` 与 `microsoft/TypeScript` 共 4 仓；34 个仓库及协议详见 Table 8）。所有仓库于 **2024 年 10 月 22 日**统一 `git clone` 冻结。
2. **三类文件专用切片引擎（`freshstack/chunking/chunker.py`，上限 2,048 tokens / `tiktoken cl100k_base`）**：
   - **`CodeFileChunker`**：结合 `pygments` 识别语言并用 `tree_sitter` 解析 AST 语法树，自顶向下递归切分超过 `max_tokens` 的节点（单叶超长时回退 `TextFileChunker`）；切完后执行**相邻块贪心合并**（当 `prev.tokens + cur.tokens < max_tokens - 50` 且重编码不超限时合并），源码注释点出了极关键的检索洞察——*“避免产生病理性过小碎片，否则检索器会对其产生不合理的长度偏好”*。
   - **`TextFileChunker`**：封装 `semchunk` 做语义边界切分，并**预先扣除 `file_path + "\n\n"` 占用的 token 预算**，保证将路径头拼入内容后严守 2,048 token 上限。
   - **`IpynbFileChunker`**：用 `nbconvert.ScriptExporter` 导出 Jupyter Notebook（排除 raw cells），剥离内嵌图片/多媒体，把 `%pip`、`!pip` 等 IPython 魔术命令转为注释以防 `tree-sitter` Python 语法解析报错，再交给 `CodeFileChunker` 切片并还原 `.ipynb` 文档 ID。
3. **跨仓库防重名 ID 规范（`util.py:merge_corpus`）**：跳过图片/视频/音频/`.bin`/`.csv` 等非文本文件，所有文档块以 `repo/filepath_startByte_endByte` 命名，并将 `file_path` 置顶拼入块正文，避免跨仓库 `LICENSE`、`requirements.txt` 冲突同时为检索器提供宝贵的路径语义线索。

### 2.3 Stage 3–5：原子事实拆解、Oracle 融合池化与可解性漏斗

1. **Grading-Notes 风格 Nugget 生成**：调用 GPT-4o（`temperature=0.1`）以 Databricks Grading Notes 风格提示词将采纳答案拆解为简短、客观、无歧义的原子事实点。以 Table 9 的 LangChain 真题（ID `78256389`）为例：用户贴出 20 行代码与 ChromaDB 0.4.16 接口变更报错 `Expected EmbeddingFunction._call_ to have signature...`，GPT-4o 将采纳答案精准拆为 5 条原子要点（① 签名不匹配根因；② 用 `HuggingFaceEmbeddings` 替代 `SentenceTransformerEmbeddings`；③ 从 `langchain_community.embeddings` 导入；④ 初始化模型名 `"sentence-transformers/all-MiniLM-L6-v2"`；⑤ 传入 `Chroma.from_documents`），随后检索到的真实模板文件 `langchain/templates/intel-rag-xeon/ingest.py_0_1486` 被精准标注为支撑 Nugget #2、#4、#5。
2. **Inference × Oracle 异构四模型融合池化（防 Sampling Holes）**：
   - 组合 4 个风格互补的检索器：**BM25**（Pyserini 词法）、**BGE-multilingual-Gemma2 (9B)**（8K ctx）、**E5-Mistral-7B-instruct**、**Voyage-large-2**（16K ctx）；
   - 通过 `util.py:fusion(method="normalized_sum")` 对每模型 Top-100 得分做 Min-Max 归一化后求和：
     $$s'_m(d) = \frac{s_m(d) - \min s_m}{\max s_m - \min s_m + 10^{-8}}, \qquad S_{\text{fusion}}(d) = \sum_{m=1}^{4} s'_m(d)$$
   - 在 **5 种查询改写设定**下分别取融合 Top-20 合并建池：**Inference 侧**包含①原始 SO 问题、②GPT-4o 问题拆解子问（Sub-Questions）、③GPT-4o 闭卷生成假想答案（HyDE 风格）；**Oracle 侧**合法利用已知真值，包含④直接用 SO 采纳答案检索、⑤用拼接后的 GPT-4o Nuggets 检索。
3. **批量 CoT 支撑判定与两级激进过滤**：
   - 单次 GPT-4o 调用联合判定某题全部 Nuggets 与至多 $k=20$ 篇候选文档的二元支撑关系（复杂度降为 $n+k$ 而非 $n \times k$）；
   - **两级可解性硬门禁**：先剔除全题无任何正例支撑文档的问题（平均删 **11.8%**）；再**激进剔除包含哪怕 1 条零支撑 Nugget 的问题**（平均删 **34.2%**），从 1,149 条候选浓缩为 672 条——保证留存题目的**每一个原子要点**在冻结 GitHub 语料中均有明确书面证据。
4. **70 倍降本账本（NeurIPS 2025 §4.2）**：
   - **GPT-4o 自动构造总计 \$260–\$275**：Nugget 生成（$O((\alpha_i+\alpha_o)n)$）仅 **\$10–\$15**（\$2–\$3/域）+ Nugget-level Support（$O((\beta_i+\beta_o)n \cdot m)$）仅 **\$250–\$260**（\$40–\$75/域）；
   - **等效人工标注需 \$19,000–\$20,000**：1,149 题写 Nuggets 需 50–60 小时 + 57,450 个查询—文档对（按 50 篇/题、1 分钟/对）需 950–1,000 小时，按 \$20/h 计近 **2 万美元**。极低成本让“每季度滚新淘汰旧域”在经济上首次可行。

---

## 三、核心实验结果与关键发现（Tables 2, 4, 5, 7）

评测采用三项 Nugget 感知检索指标——**`α-nDCG@10`**（多样性排序，对重复覆盖同一 Nugget 的文档施以 $(1-\alpha)$ 惩罚，`pyndeval` 默认 $\alpha=0.5$）、**`Coverage@20`**（Top-20 并集覆盖全部 Nuggets 的平均比例）、**`Recall@50`**——以及端到端 RAG 严格召回指标 **`A_strict`**（对回答逐 Nugget 判三档，仅 `support` 计 1）。

### 3.1 池化方法对比：Oracle Nuggets 领先，词法 BM25 不可替代（Table 2）

| 池化策略（部分代表结果） | LangChain (`αN@10 / C@20 / R@50`) | YOLO v7&8 | Laravel 10&11 | Angular 16–18 | Godot4 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Inference: Sub-Questions Fusion | `0.322 / 0.708 / 0.475` | `0.305 / 0.665 / 0.489` | `0.478 / 0.763 / 0.662` | `0.428 / 0.817 / 0.584` | `0.290 / 0.598 / 0.526` |
| Inference: Closed-Book HyDE Fusion | `0.275 / 0.630 / 0.432` | `0.356 / 0.686 / 0.578` | `0.420 / 0.738 / 0.641` | `0.290 / 0.582 / 0.470` | `0.288 / 0.538 / 0.492` |
| **Oracle: SO Nuggets (单模型 BM25)** | **`0.467`** `/ 0.739 / 0.445` | **`0.519`** `/ 0.796 / 0.657` | **`0.540`** `/ 0.840 / 0.654` | **`0.485`** `/ 0.787 / 0.536` | **`0.428`** `/ 0.680 / 0.489` |
| Oracle: SO Answer Fusion | `0.484 / 0.821 / 0.619` | `0.546 / 0.854 / 0.788` | `0.564 / 0.892 / 0.820` | `0.470 / 0.805 / 0.695` | `0.449 / 0.741 / 0.683` |
| **Oracle: SO Nuggets Fusion** | **`0.519 / 0.881 / 0.655`** | **`0.601 / 0.876 / 0.825`** | **`0.566`** `/ 0.888 / 0.818` | **`0.544 / 0.881 / 0.756`** | **`0.476 / 0.814 / 0.719`** |

- **BM25 在 Oracle 建池中的惊人优势**：在 Oracle Nuggets 单模型对比中，传统词法 **BM25 在全部 5/5 个领域的 `α-nDCG@10` 上均显著碾压所有 7B–9B 及闭源稠密检索器**（如 LangChain 0.467 vs BGE 0.308 / E5 0.323 / Voyage 0.419）。原因在于技术文档的精确 API 类名、参数名与报错字符在词法匹配上优势巨大，证明构造技术域证据池绝不可剔除词法检索器。
- **查询改写策略分化**：无标准答案的 Inference 设定中，**GPT-4o Sub-Questions**（将长复杂问题拆解为子问）在 4/5 域优于 Closed-Book HyDE（仅 YOLO 除外）。

### 3.2 正式检索、Reranker 倒退与新模型榜单（Tables 4 & 7）

仅用原始 Stack Overflow 问题执行零样本检索，核心结果揭示三大反直觉现象：

| 检索器 / 系统（原始 SO 问题） | LangChain (`αN@10 / C@20 / R@50`) | YOLO v7&8 | Laravel 10&11 | Angular 16–18 | Godot4 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| BM25 | `0.230 / 0.475 / 0.261` | `0.137 / 0.342 / 0.337` | `0.319 / 0.602 / 0.441` | `0.259 / 0.551 / 0.340` | `0.144 / 0.268 / 0.200` |
| BM25 + Voyage `rerank-2` | `0.322 / 0.587 / 0.294` | `0.337 / 0.590 / 0.424` | `0.414 / 0.729 / 0.509` | `0.346 / 0.647 / 0.385` | `0.251 / 0.407 / 0.244` |
| BGE-Gemma2 (9B) | `0.216 / 0.548 / 0.337` | `0.258 / 0.547 / 0.430` | `0.348 / 0.699 / 0.574` | `0.323 / 0.571 / 0.378` | `0.199 / 0.479 / 0.419` |
| Voyage-large-2 | `0.246 / 0.528 / 0.309` | `0.270 / 0.570 / 0.453` | `0.345 / 0.701 / 0.543` | `0.304 / 0.625 / 0.427` | `0.282 / 0.522 / 0.458` |
| **Fusion (4 models)** | `0.337 / 0.700 / 0.477` | `0.304 / 0.627 / 0.534` | **`0.426 / 0.748 / 0.646`** | **`0.385 / 0.719 / 0.532`** | `0.265 / 0.550 / 0.505` |
| **Fusion + Voyage `rerank-2`** | **`0.397 / 0.729 / 0.501`** | **`0.416 / 0.733 / 0.592`** | `0.319 / 0.671 / 0.614` (↓) | `0.318 / 0.641 / 0.488` (↓) | **`0.340 / 0.627 / 0.545`** |
| *后续新模型*：**Qwen3-Embedding-8B** (Table 7) | `0.331 / 0.694 / 0.423` | **`0.393 / 0.728 / 0.567`** | `0.421 / 0.748 / 0.615` | `0.373 / 0.700 / 0.502` | **`0.307 / 0.576 / 0.521`** |
| *后续新模型*：`CodeRankEmbed` (Table 7) | `0.099 / 0.271 / 0.128` | `0.075 / 0.215 / 0.128` | `0.108 / 0.324 / 0.225` | `0.146 / 0.363 / 0.167` | `0.091 / 0.224 / 0.160` |
| **Oracle 上界（SO Nuggets Fusion）** | `0.519 / 0.881 / 0.655` | `0.601 / 0.876 / 0.825` | `0.566 / 0.888 / 0.818` | `0.544 / 0.881 / 0.756` | `0.476 / 0.814 / 0.719` |

1. **巨大抗饱和 Headroom**：所有现成单模型、融合乃至重排系统在 5 个域上均大幅落后于 Oracle 上界（`α-nDCG@10` 差距高达 0.12–0.19），证明真实长技术问答检索远未饱和。
2. **4 模型融合显著胜出，但新架构大底座单模型正在追赶**：4 模型融合几乎全面碾压其任一成员；而在 NeurIPS 2025 Appendix Table 7 补充评测的 17 款新模型中，**Qwen3-Embedding-8B** 甚至单挑反超 4 模型融合于 YOLO 与 Godot4 两域；相反，专注狭义代码对的专用小模型 **`CodeRankEmbed`** 全场垫底（`0.075–0.146`），暴露其难以驾驭长篇“自然语言+堆栈+代码”混合提问。
3. **重排器失效边界**：**Voyage `rerank-2`**（16K 上下文重排 Top-100）在叠加于弱一阶 BM25 时全 5 域大涨，但在叠加于强稠密模型及 4 模型融合之上时，虽在 Python 主导的 LangChain、YOLO、Godot4 上显著涨点，却在 **Laravel（PHP）与 Angular（TypeScript）两域全面倒退**（Fusion `αN@10` 分别暴跌 `−0.107` 与 `−0.067`），凸显商用神经重排器在非 Python 强一阶检索分布上的脆弱性。

### 3.3 端到端 RAG 生成与时间污染实证（Table 5）

对比知识截止于 **2023 年 10 月**的 `GPT-4o` 系列与截止于 **2024 年 6 月**的 `GPT-4.1` 系列（喂入 Top-20 拼接上下文）：
- 除 YOLO 外，喂入 Oracle Nuggets Fusion 上下文的 RAG 答案在 $A_{\text{strict}}$ 上显著击败闭卷与普通检索（如 LangChain `GPT-4o` 从闭卷 `0.524` 升至 Oracle `0.618`，Angular `GPT-4.1-mini` 从 `0.604` 升至 `0.717`）；
- **直接观测到时间窗口污染**：由于全部测试题均发布于 `2023.01–2024.06`，知识截止至 `2024.06` 的 `GPT-4.1`（甚至 `GPT-4.1-mini`）在**完全不检索的闭卷设定下**就全面跳升超越 `GPT-4o`（如 YOLO 闭卷 `GPT-4.1-mini` 达 `0.663` vs `GPT-4o` `0.591`，Godot4 `0.616` vs `0.518`）。这一实证直接证明：任何公开社区数据源一旦停止滚新，就会随新模型知识截止日推进迅速污染。

---

## 四、局限与边界

1. **自动标注残余误差与单域单人校准**：GPT-4o 支撑标注在 60 题 LangChain 人工复核中仍存在 **16.6% 非相关误判率**，且校准仅由第一作者一人在单域完成，跨 5 域与多标注者一致性（IAA）尚未量化；此外依赖闭源 GPT-4o 版本演进会影响全流程字节级复现。
2. **激进过滤导致“最难长尾题”折损**：删除含任意零支撑 Nugget 的题目（剔除 34.2%）虽确保了语料内 100% 可解，但也可能错杀当前池化检索器恰好没捞到文档的**极难长尾问题**（作者在脚注 8 坦言未来检索器变强后应回补这些题目）。
3. **开源仓库存在部分许可证混杂与静态快照时效漂移**：34 个 GitHub 仓库混含 MIT、Apache-2.0、AGPL-3.0、GPL-3.0 与 PHP 协议；且高迭代开源项目文档变化极快（团队后续在 EMNLP 2026 Findings 论文 `arXiv:2603.04532` 中专门量化了 LangChain 技术文档的时间漂移效应）。

---

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 5.1 “真实疑难问答 × 关联规范文档快照”是破解“为 RAG 造题偏易”的通用范式

FreshStack 最具穿透力的设计哲学是拒绝从文档反向出题，而是**让真实世界的痛点社区（Stack Overflow / GitHub Issues / 内部工单 / 金融研报问答）提供“真问题与真答案”，再用共现标签/依赖图定位多源规范文档库并冻结日期快照**，在两者之间做证据对齐。我们在建造知识检索、企业研发助手或深度研究类 Benchmark（可对照同库 [BrowseComp-Plus](./browsecomp-plus.zh.md) 与 [DeepSearchQA](./deepsearchqa.zh.md)）时，应把“**问题独立于语料库产生**”设为硬标准，从源头保证多文档跨仓检索的真实难度与长尾分布。

### 5.2 代码—文档混合语料的 AST 感知切片与“防碎片合并”工程配方

FreshStack 开源的 `chunker.py` 是构建技术类检索语料极佳的工程蓝本：① 针对代码、Markdown 文档与 Jupyter Notebook 分别走 **Tree-sitter AST 切分**、`semchunk` 语义切分与 `nbconvert` 清洗（含魔术命令注释化）；② **必做相邻小块贪心合并**，杜绝出现几行 `import` 或函数头之类的病理性碎片扭曲检索打分；③ **必把 `repo/filepath` 置顶拼入每个 chunk 并预先扣除 token 预算**——既消除了跨仓同名文件碰撞，又把目录结构这一高密度语义信号免费喂给了所有检索器。**避坑警示**：面对大型 Monorepo（如 Angular 的 11.7 万块），切片前必须建立清晰的二进制/生成物/lockfile 过滤清单，否则海量自动生成文件会稀释真实文档信噪比。

### 5.3 建池必须遵循“Oracle 反捞 + 词法/稠密异构融合”，绝不可丢弃 BM25

在构造大型封闭语料的证据真值池时，单靠问题正向检索必然留下大面积“判断池空洞（Sampling Holes）”。FreshStack 用实证给出两条铁律：① **建池期应合法启用 Oracle 检索**（用采纳答案与拆解后的原子 Nuggets 反捞支撑文档，其 `Coverage@20` 比纯问题检索高出 15–25 个百分点）；② **融合池必须包含 BM25 词法检索器**——因为它在 5/5 技术域的 Oracle `α-nDCG@10` 上击败所有 7B–9B 稠密模型，能捞出大量含精确函数签名、报错码与配置键的关键证据。**避坑警示**：当更强的新一代检索器（如 Qwen3-8B 或 ColBERT 晚期交互模型）陆续涌现时，旧判断池仍会出现新的未标注正例，因此在 Builder 运维中必须周期性监测 `Hole@k`（详见 `metrics.py`）并增量补标池外高排文档。

### 5.4 用“全 Nugget 可支撑门禁”净化题库，同时建立“暂存回补池”

FreshStack 通过两级过滤（删零支撑题 11.8% + 删含任一未支撑 Nugget 题 34.2%）有效杜绝了依赖外部隐性常识、在封闭语料中根本查不到的“不可解废题”。我们在自建封闭语料 RAG 基准时应当落地同样的**全要点证据闭合门禁**。但为了规避其“可能误杀超难长尾题”的副作用，建议改进为**两级分池机制**：将因当前池化未捞出文档而被过滤的 34% 题目不直接丢弃，而是放入 `Pending-Hard` 候选池；每当出现更强的检索器或跨语料扩充时重新跑一轮 Oracle 回捞，将其中的真难可解题定期“解冻晋级”为高难子集。

### 5.5 压低单批造题成本至 \$300 量级，把静态题库升级为 Living Benchmark

Table 5 中 `GPT-4.1`（截止 2024-06）在闭卷下轻松反超 `GPT-4o`（截止 2023-10）的铁证表明，任何依托公开互联网的静态基准，其无污染保质期通常不足 12 个月。FreshStack 的真正突破在于把 5 域全流程自动化成本压缩到 **\$260–\$275**（约合人工标注的 1/70），从而使**“按季度/半年自动拉取最新数据转储 → 淘汰旧域 → 吸纳新发布框架与版本 → 重建冻结快照”**的常青评测（Living Benchmark）流水线在工程和预算上真正可持续。我们在设计 AutoBench 基础设施时，应将**单批自动化构建成本（USD/100 题）**和**端到端刷新周期（天）**纳入核心 KPI，而非追求一次性手工堆砌超大静态集。

---

## 六、原始资料与溯源

- 原始调研汇总条目：[12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md)（序号 4，FreshStack）
- 正式论文（NeurIPS 2025 Datasets & Benchmarks Track Camera-Ready PDF 全文一手精读）：<https://proceedings.neurips.cc/paper_files/paper/2025/hash/e6b5bcc872666d37c469e5c5ba723669-Abstract-Datasets_and_Benchmarks_Track.html>（预印本：`arXiv:2504.13128`）
- 项目主页、最新动态与实时榜单：<https://fresh-stack.github.io/> · <https://fresh-stack.github.io/#leaderboard>
- 开源代码库（含 `chunker.py`、`metrics.py`、`util.py`、`parse_and_extract_queries.py` 源码审计）：<https://github.com/fresh-stack/freshstack>
- HuggingFace 官方数据集：<https://huggingface.co/datasets/freshstack/queries-oct-2024> · <https://huggingface.co/datasets/freshstack/corpus-oct-2024>
- 相关同库工作对比：[BrowseComp-Plus](./browsecomp-plus.zh.md) · [DeepSearchQA](./deepsearchqa.zh.md) · [ViDoRe v3](./vidore-v3.zh.md)
