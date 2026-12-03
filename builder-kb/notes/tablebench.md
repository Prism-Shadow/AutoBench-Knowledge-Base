---
title: 'TableBench: A Comprehensive and Complex Benchmark for Table Question Answering'
short_name: TableBench
year: 2025
authors: Beihang University / M-A-P / Fudan University / BISTU — Xianjie Wu, Jian Yang, Linzheng Chai, Ge Zhang, Jiaheng Liu, Xeron Du, Di Liang, Daixin Shu, Xianfu Cheng, Tianzhen Sun, Tongliang Li, Zhoujun Li, Guanglin Niu
tags:
- Task Design
- Automated Synthesis Loops
- Ground Truth & Reference Solutions
category: 05-table-qa-benchmark
one_liner: Industrial-grade complex TableQA benchmark and 20K instruction suite spanning 4 categories, 18 subcategories, and 6.26-step reasoning via Self-Inspiration.
links:
  paper: https://arxiv.org/abs/2408.09174
  site: https://tablebench.github.io/
  dataset: https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench
  code: https://github.com/TableBench/TableBench
---

# TableBench: A Comprehensive and Complex Benchmark for Table Question Answering

**English** | [中文](./tablebench.zh.md)

> **Executive Summary**: Published at AAAI 2025 (arXiv:2408.09174, followed by a cleaned dataset and refined metric release in April 2025 and adopted in the Qwen2.5-Coder technical report) by Beihang University, M-A-P, Fudan University, and Beijing Information Science and Technology University (BISTU), TableBench is a complex table question-answering benchmark and instruction-tuning corpus. Addressing the disconnect between traditional academic TableQA suites (WTQ, SQA, TabFact, etc.)—which remain limited to shallow cell lookup—and real industrial data-analysis demands, TableBench isolates a single core axis, **"Reasoning Complexity of Questions."** From 6+ existing public pools, the authors curate **3,681 medium-scale, numerically dense tables** (spanning 20 topics, averaging 16.71 rows × 6.68 columns, with **65.74%** numerical cells) and construct a taxonomy covering **4 major categories and 18 subcategories: Fact Checking, Numerical Reasoning, Data Analysis, and Visualization**. Via a pipeline combining **"seed-based Self-Inspiration iterative generation + TCoT/SCoT/PoT three-paradigm self-consistency voting + 100% human final audit,"** the team produces **886 test items (TableBench, averaging 6.26 reasoning steps)** and **19,661 multi-paradigm training instructions (TableInstruct)**. Full-parameter fine-tuning of 7B–8B open-source backbones yields **TableLLM**, matching or surpassing GPT-3.5-Turbo on single-turn text reasoning. Across 34 models in the original paper, top closed model **GPT-4-Turbo (TCoT)** scored only **51.32** (vs. **85.91** for humans); by 2026, however, frontier multi-step table Agents on the official leaderboard have approached 84+, charting a complete capability ramp and partial saturation trajectory from single-turn LLMs to agentic paradigms.

---

## 1. Research Motivation: The Gulf Between Industrial Table Analysis and Academic TableQA

Existing TableQA benchmarks exhibit glaring capability gaps (Paper Table 2): WTQ, SQA, TabFact, and FeTaQA evaluate only basic fact checking; FinQA and AIT-QA narrow in on financial arithmetic; WikiSQL and Spider cover structured SQL querying; and even newer suites like BIRD and Text2Analysis omit visualization or foundational fact/numerical reasoning respectively. More critically, typical solution paths in prior datasets require only 1–3 shallow hops—far short of real business analysts inspecting financial statements, sports statistics, or experimental tables, who routinely execute 6+ step composite chains combining **multi-hop aggregation, correlation/regression trend forecasting, anomaly diagnosis, and chart coding**.

| Representative TableQA Dataset | Fact Checking | Numerical Reasoning | Data Analysis | Visualization | Core Scope Limitation |
| :--- | :---: | :---: | :---: | :---: | :--- |
| WTQ / SQA / TabFact / FeTaQA | ✓ | ✗ | ✗ | ✗ | Confined to Wikipedia-table cell lookup and shallow verification |
| FinQA / AIT-QA | ✗ | ✓ | ✗ | ✗ | Focused on financial-domain arithmetic; lacks broad analysis & plotting |
| WikiSQL / Spider | ✓ | ✓ | ✗ | ✗ | Geared toward Text-to-SQL logical forms without higher-order analysis |
| BIRD (2023) | ✗ | ✓ | ✓ | ✗ | Incorporates business knowledge & DB queries, but omits visualization |
| Text2Analysis (2023) | ✗ | ✗ | ✓ | ✓ | Emphasizes analysis & plotting, but lacks basic checking & multi-hop arithmetic |
| **TableBench (2025)** | **✓** | **✓** | **✓** | **✓** | **Full 4-category × 18-subcategory coverage; avg. 6.26 reasoning steps** |

TableBench's thesis is disciplined and focused: **rather than engineering extreme "table structural complexity" (massive spreadsheets or tangled merged cells), it constrains tables to moderate scale ($\ge 8$ rows, $\ge 5$ columns, numerically dense) and directs its entire design budget toward the breadth and depth of "question reasoning complexity."** Alongside the **886-item TableBench** test set, the authors open-source the paired **19,661-item TableInstruct** SFT dataset and 5 fine-tuned **TableLLM** baselines, systematically benchmarking four reasoning paradigms: **DP (Direct Prompting), TCoT (Textual Chain-of-Thought), SCoT (Symbolic Chain-of-Thought), and PoT (Program-of-Thoughts)**.

---

## 2. Full 4-Category × 18-Subcategory Taxonomy & Data Statistics

Synthesizing Paper Table 1 with a first-hand item-by-item audit of the official Hugging Face test set `TableBench.jsonl` (all 886 records), the exact breakdown across all four task domains is detailed below:

| Top-Level Category (HF Count) | 18 Fine-Grained Subcategories (HF Count) | Typical Reasoning Requirements & Difficulty Traits |
| :--- | :--- | :--- |
| **Fact Checking**<br>(96 items, 10.8%) | Match-Based Fact Checking (46)<br>Multi-hop Fact Checking (50) | Cross-row/cross-column conditional filtering and multi-hop entity-relation verification, eliminating single-cell keyword matching |
| **Numerical Reasoning**<br>(397 items, 44.8%) | Arithmetic Calculation (50), Comparison (50), Aggregation (50), Ranking (50), Counting (50), Time-based Calculation (47), Multi-hop Numerical Reasoning (51), Domain-Specific (49) | Combines date/time deltas, grouped aggregation, ranking extrema, multi-step arithmetic, and financial/business domain formulas |
| **Data Analysis**<br>(343 items, 38.7%) | Descriptive Analysis (51), Anomaly Detection (47), Statistical Analysis (50), Correlation Analysis (50), Causal Analysis (45), Trend Forecasting (50), Impact Analysis (50) | Core advanced-analytics tier: requires variance/quantiles, Pearson correlation, linear regression extrapolation, outlier detection, and causal attribution |
| **Visualization**<br>(50 items, 5.6%) | Chart Generation (50)<br>*8 chart types: bar 24 / line 9 / pie 5 / radar 3 / scatter 3 / waterfall 3 / hbar 2 / area 1* | Extracts data from tables per natural-language specs and writes single-shot executable Matplotlib code rendering exact y-axis series for the requested chart type |

- **Underlying table profile (Table 1)**: 3,681 deduplicated tables drawn from WTQ, SQA, TabFact, FeTaQA, FinQA, AIT-QA, and related public pools across 20 domains (financial filings, competitive sports, scientific experiments, etc.); averaging **16.71 rows × 6.68 columns**, with **65.74% numerical cells**, mean question length **20.30 words**, mean gold answer length **8.52 words**, and **mean reasoning depth of 6.26 steps** (substantially deeper than prior datasets, peaking on Data Analysis and Visualization).
- **Representative instances (first-hand audit of HF `TableBench.jsonl`)**:
  - *Numerical Reasoning / Aggregation*: Given a historical tropical cyclone table, asks *"What is the average number of tropical cyclones per season?"* with the gold answer strictly normalized to a bare numerical value `"10.6"` (stripping verbose phrasing to minimize stylistic bias across LLMs).
  - *Visualization / ChartGeneration*: Requests a bar chart of monthly maximum temperatures from a climate table (`chart_type: "bar"`), storing ground truth directly as an executable reference array: `y_references = [[24, 30, 36, 36, 35, 40, 44, 43, 41, 36, 32, 26]]` for downstream code-injection verification.

---

## 3. Human–AI Collaborative Synthesis Pipeline & TableInstruct / TableLLM Construction

TableBench implements a semi-automated data-construction loop combining **"human seed anchoring + LLM Self-Inspiration expansion + three-paradigm cross-voting + 100% human verification"** to avoid contamination from paraphrasing old benchmark items:

```text
[Stage 1: Numerically Dense Table Curation]
   Public pools (WTQ / SQA / TabFact / FeTaQA / FinQA / AIT-QA, etc.)
   ──► Filters: Rows >= 8, Cols >= 5, high numeric cell ratio, 20 topics ──► 3,681 curated tables
                │
                ▼
[Stage 2: Self-Inspiration Iterative Question Generation]
   Human experts craft 1 Seed question + strict operational definition per subcategory
   ──► Guide GPT-4 Agent to generate <=5 constraint-compliant new questions per round
   ──► Humans vet novel reasoning patterns & feed back into seed pool until 50 top items/subcat ──► TableBench Test (886)
   ──► Remaining expanded items pass 30% human spot-check + separate GPT-4 Verifier Agent ────────► TableInstruct Pool (19,661)
                │
                ▼
[Stage 3: Three-Paradigm Self-Consistency Voting & Human Gold Annotation]
   Run 3 heterogeneous paradigm Agents in parallel: TCoT / SCoT / PoT
   ├─ Consensus across all 3 ──► Human review & concise-format standardization (de-biasing wording)
   └─ Disagreement (hard items) ──► Sample 30% for from-scratch human annotation back into training (prevents dropping hard items)
   *Hard Guarantee*: 100% of all 886 TableBench test answers and reasoning chains undergo full human gold annotation and item-by-item verification.
```

**Formal definitions of the three core reasoning paradigms (used in both evaluation and TableInstruct synthesis)**:

1. **Textual Chain-of-Thought (TCoT)**: Pure natural-language step-by-step reasoning culminating in the final answer:
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \{r_1, r_2, \dots, r_k, \mathcal{A}\}$$
2. **Symbolic Chain-of-Thought (SCoT)**: Without invoking a real interpreter, alternates three symbolic steps—"analyze next action $r_{a_i}$ → write Python symbolic code $r_{p_i}$ → **mentally simulate** execution output $r_{s_i}$ in text":
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \{(r_{a_1}, r_{p_1}, r_{s_1}), \dots, (r_{a_k}, r_{p_k}, r_{s_k}), \mathcal{A}\}$$
3. **Program-of-Thoughts (PoT)**: Emits a complete executable Python program $\mathcal{P}$ run once in an external interpreter (single-shot execution, no error-retry loop) to produce the final answer:
   $$\mathcal{M}(\mathcal{T}, \mathcal{Q}, \mathcal{E}) \rightarrow \mathcal{P} \rightarrow \mathcal{A}$$

**TableLLM multi-paradigm joint fine-tuning & data efficiency**: Mixing TCoT, SCoT, and PoT instructions into the 19,661-item TableInstruct corpus, the authors optimize a multi-task negative log-likelihood objective $\mathcal{L}_{\text{all}} = -\sum_{n=1}^{N} \mathbb{E}_{(q^{R_n}, a^{R_n})\sim D^{R_n}}[\log P(a^{R_n}\mid q^{R_n}; \mathcal{M})]$ via full-parameter SFT across five 7B–8B open backbones (Adam, initial learning rate $2\times 10^{-5}$, cosine decay, 3 epochs, batch size 512, max length 4096). Data-efficiency ablations (Figure 6) show that **60% of the corpus retains over 90%** of full-dataset performance, and **Llama3-8B needs fewer than 4,000 samples** to beat unfinetuned Qwen1.5-70B—validating the high information density of multi-paradigm synthetic instructions.

---

## 4. Experimental Results, Paradigm Comparisons & 2024→2026 Leaderboard Evolution

The original AAAI 2025 paper (Table 3) evaluates 34 models using **ROUGE-L** (text tasks) + **Pass@1** (chart generation), strictly enforcing **single-shot execution without self-repair** for all code-based paradigms:

| Model Category & Representative Model | Fact Checking<br>(TCoT / SCoT / PoT) | Num-Reasoning<br>(TCoT / SCoT / PoT) | Data Analysis<br>(TCoT / SCoT / PoT) | Visualization<br>(TCoT / SCoT / PoT) | **Overall**<br>(TCoT / SCoT / PoT) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Human Performance** | 94.3 | 87.1 | 82.1 | 86.3 | **85.91** |
| **GPT-4-Turbo** (paper best) | 75.92 / **77.62** / 70.08 | 53.01 / 44.31 / 49.31 | **41.03** / 36.52 / 34.63 | **62.00** / 32.00 / 48.00 | **51.32** / 44.26 / 45.69 |
| **GPT-4o** | 72.63 / 71.01 / 62.31 | **54.46** / 42.20 / 47.83 | 38.90 / 34.65 / 30.03 | 56.00 / 38.00 / **54.00** | **50.39** / 42.22 / 42.92 |
| DeepSeek-Chat-V2 | 72.41 / 69.89 / 57.48 | 50.07 / 38.96 / 45.96 | 38.07 / 34.44 / 30.37 | 40.00 / 24.00 / 46.00 | **47.22** / 39.63 / 41.07 |
| DeepSeek-Coder-V2 | 73.90 / 70.17 / 63.00 | 47.22 / 38.24 / 47.26 | 33.09 / 31.82 / 31.56 | 40.00 / 26.00 / 44.00 | **44.26** / 38.57 / 42.75 |
| GPT-3.5-Turbo | 59.95 / 75.68 / 60.92 | 23.45 / 23.16 / 42.09 | 34.40 / 32.54 / 30.25 | 10.00 / 4.00 / 38.00 | 30.85 / 31.41 / **39.34** |
| Llama3.1-70B (best open) | 76.32 / 77.65 / 59.05 | 44.89 / 38.93 / 34.04 | 35.88 / 33.87 / 23.15 | 26.00 / 6.00 / 34.00 | **43.85** / 39.22 / 32.52 |
| Qwen2-72B | 72.50 / 71.13 / 56.37 | 36.97 / 31.81 / 41.33 | 32.20 / 31.85 / 22.36 | 20.00 / 14.00 / 12.00 | **38.13** / 35.14 / 33.91 |
| Qwen2-7B (before SFT) | 57.70 / 57.52 / 0.00 | 16.09 / 16.65 / 0.76 | 24.02 / 21.50 / 0.38 | 0.00 / 4.00 / 2.00 | 22.77 / 22.26 / 0.60 |
| **TableLLM (Qwen2-7B)** | 71.05 / 62.34 / 10.59 | 37.25 / 19.95 / 10.34 | 32.60 / 31.95 / 18.76 | 24.00 / 20.00 / 26.00 | **38.32** / 29.09 / 14.54 |
| TableLLM (Llama3.1-8B) | 68.15 / 65.17 / 25.67 | 30.51 / 17.86 / 28.64 | 33.47 / 30.20 / 19.77 | 24.00 / 18.00 / 44.00 | **35.29** / 27.70 / 25.76 |

**Four key experimental insights & 2025–2026 trajectory**:
1. **Single-shot PoT is bottlenecked by Execution Correctness Rate (ECR@1)**: Despite PoT's huge ceiling on computation and plotting, strict single-shot execution without debugging leaves even **GPT-4-Turbo at just 78.67% ECR@1**, while smaller models (e.g., Qwen2-7B / CodeQwen1.5-7B) collapse near 0 due to syntax and format errors. Consequently, interpreter-free **TCoT tops overall performance across almost every large model**, whereas SCoT lags TCoT due to mental-simulation drift.
2. **Quadratic relationship between instruction following (Parse@1) and ceiling (Figure 5)**: On 7B–13B models, Direct Prompting (DP) frequently outperforms structured CoT templates simply because DP is easy to parse (high Parse@1); on the right side of the curve, however, DP hits a low ceiling while TCoT/PoT unlock far greater headroom once models clear the parsing threshold.
3. **April 2025 benchmark overhaul & 2025–2026 near-saturation**: On April 18, 2025, the team cleaned test-set errors and upgraded pure ROUGE-L to task-specific `Mix_Metric` (EM for FC/NR; mixed EM / ±10% tolerance EM / ROUGE-L across DA subcategories). Tracking the official leaderboard longitudinally illustrates the leap from single-turn LLMs to multi-turn code Agents and resulting partial saturation:

| Evaluation Era & Representative System | Evaluation Mode | Fact Checking | Num-Reasoning | Data Analysis | Visualization | **Official Overall** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Human Performance** (original paper) | Human Experts | 94.30 | 87.10 | 82.10 | 86.30 | **85.91** |
| GPT-4-Turbo (2024 paper best) | Single-turn TCoT (ROUGE-L) | 75.92 | 53.01 | 41.03 | 62.00 | **51.32** |
| DeepSeek-R1 / GPT-5 (2025 leaderboard) | Single-turn DP (Mix_Metric) | — | — | — | — | **56.31 / 59.94** |
| o4-mini-high (2025 best single model) | Single-turn DP (Mix_Metric) | — | — | — | — | **61.69** |
| ByteDance Lark Base Data Analysis Agent | 2026 Multi-step Agent | 88.54 | 88.41 | **77.98** | 76.00 | **79.44** |
| WPS AI (Kingsoft Office) | 2026 Multi-step Agent | 93.75 | 94.96 | **78.12** | 80.00 | **83.00** |
| AskRUI (Dipeak, 2026 leader) | 2026 Multi-step Agent | **98.96** | **97.98** | 77.35 | **94.00** | **84.62** |

   Once multi-step code execution and self-debugging Agents became standard, FC (94%–99%) and NR (95%–98%) on medium single tables effectively saturated, leaving meaningful headroom (~10%) mainly in Data Analysis (~74%–78%).
4. **Explicit scope limitations**: The paper notes two structural boundaries—it omits ultra-wide tables, multi-table joins, and cross-sheet formula dependencies (**table structural complexity**, precisely the frontier tackled by [SpreadsheetBench 2](./spreadsheetbench-2.md)), as well as **image-formatted tables**; moreover, reusing legacy open tables (WTQ/FinQA, etc.) carries latent risk that underlying headers and figures already reside in LLM pretraining corpora.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 5.1 Scope v1 Around a Single Complexity Axis, While Pre-Planning Orthogonal Axis-2 Expansion
- **Paper / First-Hand Anchor**: TableBench deliberately held table size moderate ($\ge 8$ rows $\times 5$ cols) to drive "question reasoning complexity" from 1–2 steps up to 6.26 steps (4 categories, 18 subcategories). This worked brilliantly in 2024, yet by 2026 code-sandbox Agents rapidly saturated FC (99%) and NR (98%) on clean medium single tables.
- **Actionable Implementation**: First-generation benchmarks can follow TableBench by fixing a clean moderate input format to push **capability taxonomy breadth and reasoning depth** to the limit—while reserving orthogonal v2 scaling axes from day one (e.g., **multi-table joins, million-row sampling, dirty/hierarchical headers, multi-turn follow-ups**) so tool breakthroughs do not obsolete the entire suite at once.
- **Scope Boundary & Pitfalls**: Avoid reusing verbatim numerical values from classic public tables like WTQ/FinQA without perturbation—even with brand-new questions, prior table memorization lowers true table-parsing difficulty; apply distribution-preserving numerical resampling or ingest freshly released filings instead.

### 5.2 "Seed-Based Self-Inspiration + Human Pattern Feedback" Is a High-Leverage Recipe for Long-Tail Taxonomy Expansion
- **Paper / First-Hand Anchor**: Rather than prompting GPT-4 to bulk-dump 1,000 repetitive items, TableBench authored 1 rigorous Seed + operational definition per subcategory, capped generation at 5 items per round, and manually fed **genuinely novel reasoning patterns** back into the seed pool to snowball toward 50 representative test items per subcategory.
- **Actionable Implementation**: For any multi-subcategory domain benchmark (financial analysis, log triage, scientific data processing), run a **"small-batch synthesis → pattern clustering & dedup → human curation of novel patterns into seeds → anti-repetition next-round sampling"** loop so human expertise focuses on defining new capability boundaries rather than writing repetitive stems.
- **Scope Boundary & Pitfalls**: Without explicit diversity enforcement during seed feedback, LLMs quickly loop on the same few operators (repeated mean/max queries); fingerprint each round's candidate operators or AST templates to guarantee all 50 seeds genuinely cover long-tail operations.

### 5.3 Pair "Multi-Paradigm Consensus Voting" with "Mandatory Human Recovery of Disagreement Buckets" to Preserve Hard Items
- **Paper / First-Hand Anchor**: When building ground truths for TableInstruct (19,661) and TableBench (886), the authors ran TCoT, SCoT, and PoT Agents in parallel—saving annotation effort on unanimous items while **sampling 30% of disagreement items for from-scratch human labeling back into training** rather than discarding them, and enforcing 100% human verification across all 886 test items.
- **Actionable Implementation**: Whenever using multi-model consensus filtering for semi-automated ground-truth production, actively guard against **"consensus survivorship bias"**—trivial items models already ace reach consensus easily, while high-discrimination frontier items sit in the disagreement bucket. Route the **Disagreement Bucket** to the top of the human annotation queue to harvest items that separate frontier models.
- **Scope Boundary & Pitfalls**: Never adopt model majority vote directly as test-set ground truth (models share systemic hallucinations and arithmetic blind spots); maintain a strict rule of 100% independent human + executable-code verification on test sets, reserving consensus + spot-checks for training splits.

### 5.4 Co-Release "Test Benchmark + Isolated Multi-Paradigm Instruction Set" to Verify Learnability
- **Paper / First-Hand Anchor**: Co-releasing the 886-item test set alongside the 19,661-item same-distribution but strictly isolated TableInstruct set showed that 60% of the data preserves 90%+ SFT gains and <4,000 samples lift an 8B model past a 70B generalist backbone.
- **Actionable Implementation**: When standing up a new internal domain benchmark, run the same synthesis pipeline at a 1:10–1:20 ratio to produce a **strictly leak-isolated (table/entity hash-partitioned) train/dev companion set** spanning multiple reasoning tracks (text CoT + code PoT). Beyond accelerating downstream model training, this verifies at construction time that the target capabilities are systematically learnable rather than unlearnable label noise.
- **Scope Boundary & Pitfalls**: Always split Train/Test at the **table level** (Table ID and content fingerprint), never solely at the question level—sharing an underlying table across train and test leaks implicit structural memorization and must be blocked by automated cross-split dedup assertions.

### 5.5 Standardize Concise Answer Schemas and Executable Ground-Truth Assertions at Authoring Time
- **Paper / First-Hand Anchor**: TableBench enforces minimal canonical answer formatting (e.g., `"10.6"` instead of prose paragraphs) and stores executable Python arrays (`y_references = [...]`) directly as ground truth for all 50 visualization items.
- **Actionable Implementation**: Builders must never defer scoring design until post-release; annotate every subcategory at authoring time with an explicit **answer data-type schema (exact entity, number + unit + precision, numeric array, executable chart assertion object, or open-analysis checklist)** so downstream deterministic graders operate unambiguously.
- **Scope Boundary & Pitfalls**: Compressing genuinely open-ended analytical questions (e.g., Causal Analysis or Anomaly Detection) into brief phrases strips essential reasoning evidence; pair such subcategories at build time with atomic Checklists/Rubrics (as in [SpreadsheetBench 2](./spreadsheetbench-2.md)) rather than a single short reference string.

---

## References & Provenance

- Source collection entry: [05-table-qa-benchmark.md](../../Material-Collection/05-table-qa-benchmark.md) (Entry 1)
- Full paper (first-hand reading of AAAI 2025 / arXiv:2408.09174 HTML): <https://arxiv.org/abs/2408.09174>
- Project website & 2025–2026 official leaderboard (first-hand verification): <https://tablebench.github.io/>
- Open-source repository (first-hand inspection of directory tree, README, and core parsing/scoring scripts): <https://github.com/TableBench/TableBench>
- Public dataset (first-hand audit of all 886 samples, 18 subcategories, and 8 chart types in Hugging Face `TableBench.jsonl`): <https://huggingface.co/datasets/Multilingual-Multimodal-NLP/TableBench>
