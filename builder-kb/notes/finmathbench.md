---
title: 'FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs'' Math Reasoning Capabilities in Finance'
short_name: FinMathBench
year: 2026
authors: Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu
tags:
- Ground Truth & Reference Solutions
- Automated Synthesis Loops
- Difficulty & Anti-Saturation
category: 01-finance-benchmark
one_liner: Ant Group's open-source formula-driven financial math generator combining 148 seed formulas, Mask-for-Solve inversion, and tree DAG composition for zero-error problems.
links:
  paper: https://doi.org/10.1609/aaai.v40i37.40358
  code: https://github.com/ant-research/FinMathBench
---

# FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance

**English** | [中文](./finmathbench.zh.md)

> **Executive Summary**: Published at AAAI-26 (Vol. 40, Issue 37, pp. 30987–30995) by Ant Group (`ant-research`) with an open-source core data generator, FinMathBench is a formula-driven framework for constructing financial mathematical reasoning benchmarks. It strictly decouples a **deterministic symbolic–numerical ground-truth engine (Java + Groovy)** from **LLM-based contextual narrative wrapping**: starting from 148 human-verified financial seed formulas (139 L1 scalar base formulas + 9 L2 list-iterative formulas spanning 8 financial sub-disciplines), it applies random parameter sampling, range/cross-variable constraint assertions, and **Mask-for-Solve** reverse masking to synthesize single-formula atomic questions (N1, covering 424 solvable variable slots, of which ~65% are reverse-solving slots). It then uses integer-type agreement, solvability, and range compatibility as graph edges to recursively compose 2-, 3-, and 4-formula chained problems (N2–N4) via a **hierarchical tree DAG**, automatically recomputing 8-decimal-place programmatic ground truths, while injecting irrelevant financial distractors, Markdown tables (50% probability), and unit scale perturbations from `元` (yuan) to `万元` (10,000 yuan) (50% probability). The full benchmark contains 946 questions and evaluates 40 LLMs; under CoT, GPT-4o's accuracy drops sharply from **72.9%** on 1-formula items to **14.0%** on 4-formula items. **Evidence Boundary**: This note presents a line-by-line first-hand audit of the entire GitHub Java codebase, 5 prompt templates, 3 formula Excel workbooks, and 90 sample problems; because the AAAI-26 publisher page is gated behind Anubis bot verification, paper-level evaluation numbers and findings are verified from official Crossref/OpenAlex metadata and publicly indexed abstracts.

---

## 1. Research Motivation & Core Problem Formulation

Traditional financial mathematical reasoning benchmarks (such as FinQA, ConvFinQA, and FinanceMath) largely follow a static pipeline of "manually extracting questions from financial reports or textbooks → manually authoring reference solutions," which exposes four structural bottlenecks in the LLM era:

1. **High annotation cost and arithmetic/convention errors**: Finance involves highly specialized calculations—compound discounting, futures mark-to-market settlement, actuarial chain-ladder development factors, and bond Macaulay duration. Manual authoring and verification are expensive, and multi-step nested problems are highly prone to labeling errors caused by inconsistent intermediate rounding conventions.
2. **Severe pretraining data contamination**: Once a static public benchmark is released, it rapidly leaks into subsequent models' pretraining corpora, enabling models to score via memorization rather than genuine mathematical modeling.
3. **Heavily skewed solving direction (forward-formula inertia)**: Textbooks and exams almost always ask for the canonical left-hand-side dependent variable (e.g., "given principal, interest rate, and term, compute simple interest"), while rarely asking models to invert right-hand-side input parameters (e.g., "given interest, principal, and interest rate, solve for the holding period," or "given Macaulay duration, back-solve for bond face value"). As a result, evaluations fail to distinguish true algebraic derivation from rote forward-template recall.
4. **Uncontrollable scaling of reasoning depth**: Existing benchmarks remain mostly limited to 1–2 basic arithmetic steps and cannot systematically escalate difficulty along controlled structural axes such as formula step count, variable fan-in, signal-to-noise ratio, and cross-modal table extraction.

**FinMathBench's core insight** is to completely remove mathematical ground-truth computation from the LLM and hand it to an executable code engine (Groovy `ScriptEngine`), restricting the LLM strictly to what it excels at: **realistic financial narrative wrapping and distractor injection**. Its design rests on two central paradigms:

- **Paradigm 1 (Mask-for-Solve Reverse Question Generation)**: For any formula $y = f(x_1, \dots, x_m)$, rather than attempting to solve equations after authoring a question (many financial formulas such as duration or compound growth inversion are analytically intractable or lack closed-form inverses), the engine **first forward-samples all input parameters $(x_1, \dots, x_m)$ within valid domain ranges and constraints, computes the exact result $y$, and then masks any variable marked `solvable` (either $y$ or any $x_i$) as the unknown target**. No matter how deeply nested or nonlinear the target variable is, this guarantees by construction that every question is solvable and has zero ground-truth error.
- **Paradigm 2 (Hierarchical Tree-DAG Composition)**: Validated single-formula problems (N1) are treated as computation graph nodes. By substituting upstream sub-problem outputs into downstream parameter slots and stitching text via explicit variable anchors, the system recursively builds multi-formula DAGs (N2–N4) with controlled depth and fan-in, achieving precise difficulty scaling along structural dimensions.

---

## 2. End-to-End Data Construction Architecture & Engineering Implementation (Source-Level Breakdown)

Based on a full audit of the `ant-research/FinMathBench` (`Data-Generator/`) source code and resource tables, the automated question-generation pipeline consists of four engineering stages:

```text
[Stage 0: Seed Formula Library] formula_seed.xlsx (148 manual formulas, 8 subjects)
         │  FormulaBaseBuilderTask (symbol completeness check + Groovy execution checkExp)
         ▼
[Stage 1: Standardized Formula Library] formula_base_l1.xlsx (139 L1) + formula_base_l2.xlsx (9 L2)
         │  getParamInstanceByCode (forward sampling + range/non-zero/Groovy constraints, ≤500 retries)
         │  + Mask-for-Solve over all solvable slots (424 total: 147 forward + 277 reverse)
         ▼
[Stage 2: Single-Formula N1 Synthesis] QuestionBuilderTask.buildN1 + Formula.getSampleV2
         │  ① mix_items.txt generates ≤10 irrelevant financial distractor terms
         │  ② system.txt + get_question.txt + one_shot.txt wrap natural-language stem (50% Markdown table)
         │  ③ Post-hoc hard checks (ratio % guard / raw currency retention / ban "保留" [rounding], ≤3 retries)
         │  ④ 50% probability "元→万元" (yuan → 10k yuan) scale shift (scaleDownBy10000)
         ▼
[Stage 3: Multi-Formula DAG Composition] buildN2 (2-formula) / buildN3 (3-formula) / buildN4 (4-formula 2-tier tree)
         │  Slot matching (integer match / solvable / non-% / range coverage / unique text occurrence)
         │  → Groovy ground-truth recomputation + constraint re-check → x0/x1/x2 anchor stitching + reuse cap (3/4/10)
         ▼
[Output Question Bank] question_n1..n4.xlsx (stems, 8-digit exact ground truth, formula chains & parameter snapshots)
```

### 2.1 Financial Seed Formula Library Structure & Dual-Tier Complexity Design (L1 vs. L2)

`FormulaBaseBuilderTask` ingests the manually curated `formula_seed.xlsx` (148 valid formula rows) and partitions it into two structured tiers, L1 and L2. All 148 formulas pass Groovy execution validation (`expPass=true`):

| Financial Subject (`category`) | Prompt Business Domain (`domain`) | L1 Base Formulas | L2 Complex Formulas | Total |
| :--- | :--- | :---: | :---: | :---: |
| General Financial Analysis | General Financial Analysis | 44 | 0 | 44 |
| Insurance | Insurance Practice / Transactions | 22 | 5 | 27 |
| Futures Qualification | Futures Practice / Trading | 18 | 2 | 20 |
| Macroeconomics | Macroeconomics | 19 | 0 | 19 |
| Banking Qualification | Banking Practice / Transactions | 17 | 0 | 17 |
| Fund Qualification | Fund Practice / Trading | 10 | 1 | 11 |
| Securities Qualification | Securities Practice / Trading | 7 | 1 | 8 |
| Other | Taxation | 2 | 0 | 2 |
| **Total** | **8 Financial Sub-Disciplines** | **139** | **9** | **148** |

Source-code inspection reveals detailed data-modeling contracts across both formula tiers:

- **Field-Level Metadata Contract (`FormulaField.java`)**: Every input parameter and output field declares comprehensive mathematical and business metadata, including `symbol` (variable symbol), `unit` (measurement unit), `[minValue, maxValue]` with interval boundary flags (`containLeft`/`containRight`), `isInteger` (supplemented by an integer-unit whitelist `{"年", "元", "元/吨", "点", "手"}` — i.e., year, yuan, yuan/ton, point, lot), `solvable` (whether it may serve as a Mask-for-Solve target), `isNormalCal` (whether it is the standard/conventional target variable, used later to quantitatively diagnose variable-direction bias), plus sequence-specific fields: `isListType`, `listSizeMin/Max`, `sizeAs` (length alignment with another list or scalar), and `sumAs` (constraining the sum of list elements, e.g., probabilities summing to 1).
- **L1 (139 Scalar Formulas)**: Averaging **2.40 input parameters** per formula (range 1–7), L1 contains 472 fields in total, of which **396 are marked `solvable`**—comprising **138 standard forward targets (`isNormalCal=true`)** and **258 non-standard reverse targets (`isNormalCal=false`)**, nearly double the forward count. Seven L1 formulas carry explicit Groovy cross-variable business constraints, such as `t <= n` for equal-principal loan repayment, `SV < C0` for average annual fixed-asset cost, `RD <= TD` for unearned premium reserves, `TA >= SR` for surplus reinsurance, and `Direction == 1 || Direction == -1` for futures long/short direction.
- **L2 (9 List / Iterative Aggregation Formulas)**: Covering high-difficulty sequential calculations from real financial practice—**Maximum Drawdown** (Funds), **Macaulay Duration** (Securities), **Commodity & Equity-Index Futures Position P&L** (Futures), **Net Premium**, **Period-$k$ Simple / Weighted-Average Development Factors**, **Chain-Ladder Outstanding Claims Reserve**, and **Ultimate Cumulative Claims via Development Factors** (Insurance). These 9 formulas contain 42 fields (25 of type `LIST`; 28 `solvable` = 9 forward + 19 reverse), with 5 carrying complex Groovy constraints (such as equal array lengths `P_sell.size()==sell_settle.size()`, probability normalization `props.sum() == 1`, and a custom function asserting non-decreasing cumulative claims across development periods `CP_k[i] <= CP_k_plus_1[i]`). The codebase also reserves a topological sub-formula decomposer in `Formula.fromManualV2` driven by `JoinOperator` (`CS` cumulative sum, `CP` cumulative product, `MAX`, `MIN`), toggled via JVM flag `formula.L2.parse`.

### 2.2 Stage 1: Parameter Instantiation, Mask-for-Solve & Distractor-Resilient Narrative Wrapping (N1)

The single-formula synthesis task `QuestionBuilderTask.buildN1` executes the following core workflow:

1. **Topologically Ordered Forward Parameter Sampling (`Formula.getParamInstanceByCode`)**:
   - Parameters are first reordered by dependency: independent fields without `sizeAs`/`sumAs` dependencies are sampled first, followed by list fields depending on their length or total sum (inside `randomValueList`, a `hasMet` set enforces distinct list elements, and the final element is precisely balanced via `sum - prefix_sum`).
   - The sampling loop retries up to **500 times** (100 times in nested sub-formula mode), strictly rejecting any sample where a scalar equals `0`, any list element falls out of range, any `constraintList` Groovy boolean assertion fails, or forward execution via `ExpRunner.evaluate` produces an out-of-range or zero result.
   - **Dual-Tier Precision Control**: Input parameters are rounded to 4 decimal places when constructing `ActualValue`, whereas the forward-computed `resultValue` is stored at 8 decimal places (`Config.ROUND_SIZE = 8`, `BigDecimal` with `RoundingMode.HALF_DOWN` and trailing-zero stripping). This avoids awkward 15-digit floating-point tails in question inputs while maintaining high ground-truth accuracy.
2. **Exhaustive-Slot Mask-for-Solve**:
   - For every field marked `solvable=true` in a formula, the generator produces an independent question instance (deduplicated by primary key `uk` formatted as `<formulaName>##<maskedSymbol>`). If the masked field is a `LIST` (e.g., a commodity futures daily settlement price vector), `ActualValue.toQuestion()` randomly selects an index `rIdx`, replaces that entry with `"未知"` ("unknown"), and asks: *"What is the `(rIdx+1)`-th value of `<field>` [`<unit>`]?"*
   - This design fundamentally eliminates ground-truth bottlenecks in nonlinear inversion: for example, in `question_n2.xlsx`, even when reverse-masking **bond face value** inside the L2 **Macaulay Duration** formula (a ratio of discounted cash-flow sums across 19 periods), the system needs no algebraic or numerical root-finder—it simply retrieves the exact bond face value sampled in the forward pass as ground truth.
3. **Controlled Distractor Injection & Modality / Scale Perturbation (`Formula.getSampleV2`)**:
   - **Irrelevant Financial Concept Distractors**: The pipeline first invokes an LLM (defaulting to `Mistral_MEDIUM_2508` in source config) via `prompt/mix_items.txt` to generate financial terms unrelated to the target formula (taking the top 10, e.g., stock volatility, FX forwards, CDS, Basel III, LCR). `system.txt` explicitly instructs the model to **"add as much verbose distractor content as possible without affecting the final solving logic, and never hint that any information is a distractor."**
   - **50%-Probability Markdown Table Injection**: With `SECURE_RANDOM.nextDouble() > 0.5`, an additional directive is appended to `system.txt` requiring the model to embed an interest-rate table, yield schedule, or settlement table in Markdown format, forcing evaluated models to perform semi-structured table lookup, distractor-row filtering, and value extraction. Across the open-sourced `paper_samples/`, table coverage reaches **17/30 (56.7%)** in N1 and climbs to **29/30, 20/20, and 10/10** in multi-formula N2, N3, and N4 items.
   - **14 Strict Authoring Constraints (`system.txt`)**: Explicitly prohibits displaying the raw formula, parameter lists, rounding/precision instructions (e.g., "round to two decimal places"), arbitrary unit changes, or temporal contradictions; mandates explicitly stating **simple vs. compound interest** whenever interest/rates appear; requires stating durations directly rather than via year subtraction; and supplies `one_shot.txt` demonstrating how to weave a 5-parameter futures balance formula into a lengthy financial narrative packed with an irrelevant indicator summary table.
   - **50%-Probability Unit Scale Shift (`scaleDownBy10000`)**: After passing LLM post-hoc verification, unmasked integer scalars with unit `元` (yuan) are converted with 50% probability from `actV + "元"` to `(actV / 10000) + "万元"` (10,000 yuan). In `paper_samples/`, roughly half of the problems mix `万元` and `元`, directly probing cross-magnitude unit-conversion robustness.

**Real N1 Reverse-Masked Example Breakdown (from `paper_samples/question_n1.xlsx`, Item 1)**:
> The formula is `interest = principal * annual_interest_rate * term` (`利息 = 本金 * 年利率 * 期限`). While the standard target is interest, this item sets `normal=false` and reverse-masks the **term** (ground truth: `6` years). The stem opens with lengthy irrelevant commentary on equity volatility, futures leverage, and FX rates, specifies a principal of `2464.884万元` (scaled via `元→万元`, i.e., 24,648,840 yuan) and simple interest of `14,582,253.744元` (comma-formatted), and hides the key annual interest rate `9.86%` in the third row ("large-denomination CD over one year") of a 3-row Markdown rate table alongside two distractor rates (`3.25%`, `4.58%`) and irrelevant columns (SHIBOR, treasury reverse repo, CSI 300 PE). A solver must simultaneously perform noise filtering, table-row matching, unit conversion ($2464.884 \times 10^4 = 24,648,840$), and reverse division ($14582253.744 / (24648840 \times 0.0986) = 6$).

### 2.3 Stage 2: Hierarchical Tree-DAG Multi-Formula Composition (N2 / N3 / N4)

`QuestionBuilderTask.synthesis(finQ, questionList)` is the core composition engine of the repository, assembling generated N1 problems into tree-structured DAGs of escalating topology:

```text
[N2: 2-Formula Chain]    [N3: 3-Formula Star Fan-In]    [N4: 4-Formula 2-Tier Tree DAG]
   q1 (solves x0)         q1 (solves x0) q2 (solves x1)    q1 (solves x0)
        │                       \         /                    │
        ▼                        ▼       ▼                     ▼
   q0 (final target)          q0 (final target)         subQ(q2, solves x1)  q4 (solves x2)
                                                                \            /
                                                                 ▼          ▼
                                                              q3 (final target)
```

Its exact composition contract and anti-bias sampling mechanisms include:

1. **Root-Question Direction Lock**: The final root question `question0` **must** ask for its formula's forward output field (`toAsk0.symbol == question0.formula.result.symbol`) so that `ExpRunner.evaluate` can recompute the new ground truth along the forward expression after substitution. However, upstream sub-questions `q1..qk` are completely free to be reverse-masked problems (for example, `question_n2.xlsx` Item 1 reverse-solves bond face value `x0` from Macaulay Duration and feeds `x0` into the velocity-of-money formula).
2. **Slot Compatibility Checks & Conflict-Free Cartesian Assignment**:
   - The engine enumerates all pairs between each sub-question's ground truth `subValue` and every unmasked known parameter `actualValue` of the root question, requiring six conditions simultaneously: (1) `subField.unit` is non-empty; (2) root parameter `field.unit` is not `"%"`; (3) `isInteger` flags match; (4) both fields are `solvable=true`; (5) `subValue ∈ [field.minValue, field.maxValue]`; and (6) the root parameter's rendered text `inQuestion` appears **exactly once** in the root question string (preventing accidental replacement of unrelated numbers).
   - When multiple sub-questions exist (N3 or the second tier of N4), `MapCartesianProduct.generateProduct` enumerates assignments and picks the first mapping that assigns every sub-question to a **distinct root parameter slot**.
3. **Ground-Truth Recomputation & Constraint Re-Verification**: All sub-question ground truths overwrite the corresponding entries in the root question's Groovy `context`; `ExpRunner.evaluate` recomputes `q2ReCalResult`, which is re-verified to fall inside `question0.result`'s valid range and satisfy every constraint in `question0.formula.constraintList`. Any failure immediately discards the candidate.
4. **Intermediate Variable Anchor Stitching**: After the final full-width question mark `？` of each sub-question, the engine appends `(将该值记为x0)` ("denote this value as x0", automatically incrementing to avoid existing `xN` collisions), replaces the corresponding literal number in the root question with `x0（x0需要通过其他步骤求解得到）` ("x0 (x0 must be solved through other steps)"), appends `(该问题为最终求解内容)` ("this question is the final target to solve") at the end of the root question, and concatenates segments with `\n......\n......\n`. As formula count increases, average sample length scales linearly from **430 characters** (N1) to **1,031** (N2), **1,545** (N3), and **2,243 characters** (N4).
5. **Preventing Base-Question Monopoly (`counter` Reuse Quota)**: The code tracks how often each N1 base problem participates in composition, capping reuse at **3, 4, and 10 times** in `buildN2`, `buildN3`, and `buildN4` respectively (with `skipFlag` pruning the nested four-way loop in N4), followed by a full `Collections.shuffle` and truncation to `maxCount`. This stops a handful of wide-range generic formulas from dominating the multi-step set.

---

## 3. Experimental Setup, Core Results & Three Systemic Failure Modes

> **Verification Boundary**: Because the AAAI-26 publisher page enforces Anubis bot verification, the full PDF tables were not directly retrieved. All metrics and findings below are strictly verified from Crossref/OpenAlex official abstract metadata and publicly indexed AAAI-26 records, with zero unverified extrapolation.

1. **Benchmark Scale & Evaluation Protocol**:
   - The full FinMathBench dataset comprises **946 problems** spanning **4 complexity tiers** (1-Formula / N1 through 4-Formula / N4).
   - The authors evaluate **40 mainstream LLMs** (spanning frontier closed-source and open-source reasoning and general-purpose models) under two core reasoning paradigms: **Chain-of-Thought (CoT, pure-text step-by-step reasoning and mental arithmetic)** vs. **Program-of-Thought (PoT, generating Python code executed by an external interpreter)**.
2. **Multi-Formula Complexity Cliff**:
   - As the number of linked formulas in the DAG rises from 1 to 4, accuracy plummets across all evaluated LLMs. As a headline benchmark, **GPT-4o** under CoT drops from **72.9%** on 1-formula problems to **14.0%** on 4-formula problems (nearly a 59 percentage-point collapse), demonstrating that tree-structured multi-step value propagation and long-context distractor resistance overwhelm current models' working memory and error tolerance.
3. **CoT vs. PoT Exposes Arithmetic Execution Bottlenecks**:
   - The vast majority of tested LLMs perform substantially better under PoT than CoT, proving that offloading numerical execution to an external interpreter directly circumvents LLMs' inherent weakness in multi-digit decimal multiplication/division, repeated exponentiation (e.g., 19-period compound discounting), and intermediate precision preservation.
4. **Three Systemic Weaknesses in LLM Financial Mathematical Reasoning**:
   - **Weak direct numerical calculation**: Faced with 4–8 digit random real-world financial magnitudes (e.g., `2464.884万元` and `14,582,253.744元`), text-only calculation frequently suffers from significant-digit truncation and carry errors.
   - **Statistical bias toward canonical target variables**: Because training corpora overwhelmingly pose financial formulas in their standard dependent-variable direction (`isNormalCal=true`), masking right-hand-side inputs via Mask-for-Solve (`isNormalCal=false`) causes models to misidentify the target or reflexively apply the forward formula.
   - **Erroneously "correcting" valid extreme financial values**: Uniform sampling across valid domain bounds produces realistic-but-rare extreme figures (e.g., a 12.72% corporate bond yield, a 9.86% CD rate, or tens of millions of yuan in a single transaction fee). Driven by pretraining priors, models frequently "hallucinate corrections" into typical ranges (e.g., reading `9.86%` as `0.986%` or ignoring scale), causing faithfulness collapse.

---

## 4. Deep Source-Code Audit: Real Engineering Pitfalls & Scope Boundaries

A line-by-line audit of the open-source `Data-Generator` and `paper_samples/` uncovered several concrete engineering defects beyond the paper's self-reported limitations—offering valuable warnings for benchmark builders:

1. **Cross-Formula Unit-Consistency Check Commented Out (`QuestionBuilderTask.java:109`)**:
   - Line 109 explicitly comments out `// !subField.getUnit().equals(field.getUnit()) ||`, requiring only that the sub-problem unit be non-empty, the root slot unit not be `"%"`, and integer/range attributes match. Consequently, some N2–N4 problems become **purely algebraic cross-domain splices across mismatched physical dimensions**—for instance, `question_n4.xlsx` Item 1 feeds "equity-index futures contract multiplier (`元/点`, yuan/point)," "insurance cumulative claims (`元`, yuan)," and "continuous-compounding future value (`元`, yuan)" directly into the macroeconomic "real exchange rate" formula. Although algebraically self-consistent and solvable, the business narrative lacks domain coherence.
2. **Three Hidden Code Bugs (Directly Impacting Coverage and Stem Quality)**:
   - **Inverted subtraction sign & desynchronized index in `元→万元` guard (`Formula.java:940`)**: The code writes `if (len2 - len1 > actV.length() + 1)`. Since `len2 <= len1`, the difference is always non-positive, meaning the duplicate-occurrence guard never triggers. More subtly, after scaling to `万元`, the code never updates `actualValue.inQuestion`, causing those scaled parameters to be silently skipped in subsequent N2–N4 `synthesis()` because the original string can no longer be found in the stem.
   - **Typo in `buildN3` deduplication condition (`QuestionBuilderTask.java:444`)**: Written as `if (i == j || i == k || i == j)`, omitting `j == k`. Whenever a root question has two compatible slots, the same sub-question can be spliced in twice.
   - **Word-boundary-free string replacement corrupting formula descriptions (`Formula.java:264`)**: `textZhcn.replace(symbol, name)` lacks regex word boundaries (`\b`), causing `Math.exp` in the continuous-compounding formula inside `formula_base_l1.xlsx` to be corrupted into `Ma期限h.exp` because the single-letter variable `t` (`期限`, term) matches inside `Math` (still visibly present in `textZhcn` of `question_n4.xlsx` Item 1).
   - **Copy-paste mismatch in one-shot template**: The `<输出>` ("<Output>") section of `one_shot_list.txt` accidentally copies the scalar balance example from `one_shot.txt`, and `getSampleV2` hardcodes loading only `one_shot.txt`.
3. **Domain & Evaluation Scope Boundaries**:
   - The dataset consists purely of single-turn Chinese text + Markdown table QA, without multi-file real financial-report PDF parsing or external tool/database queries (cf. sibling notes [BankerToolBench](./bankertoolbench.md) and [BizFinBench.v2](./bizfinbench-v2.md)).
   - The open-source repository ships only the Java data generator, 148-formula library, and 90 sample problems (N1: 30 / N2: 30 / N3: 20 / N4: 10), omitting the full 946-item benchmark and evaluation harness.

---

## Takeaways for Benchmark & Dataset Construction (Builder)

### 1. Strictly Decouple the Symbolic–Numerical Ground-Truth Engine from the LLM Narrative Layer

FinMathBench's most transferable architectural principle is: **never let an LLM compute ground truth, and never force rigid rule templates to write natural language**. For any domain with formalizable quantitative laws—finance, engineering, scientific computing, operations research—first build an executable domain model library in Python/SymPy/Groovy (complete with explicit parameter schemas, open/closed value intervals, and cross-variable `constraintList` assertions), generate parameters and high-precision ground truth in code, and restrict the LLM purely to acting as a "business-context loom." **Pitfall warning**: Pair the LLM wrapping layer with strong deterministic post-hoc back-checks just as FinMathBench does, and never use boundary-less global string replacement (always use AST-level or `\b` token-level substitution to prevent silent data corruption like `Math.exp → Ma期限h.exp`).

### 2. Break Forward-Solving Priors with Mask-for-Solve to Multiply High-Discrimination Items at Low Cost

From just 148 seed formulas, exhaustive iteration over all `solvable` slots automatically yields **424 distinct problem skeletons** (65% reverse-solving targets), while explicitly recording `isNormalCal` enables quantitative attribution of "textbook-direction bias." When building quantitative reasoning or tool-use benchmarks, we should standardize **inverse-reasoning synthesis (forward-simulate world state first, then mask any valid upstream input as the target)**—avoiding complex inverse-equation solving while immediately exposing models that rely on memorized forward templates. **Scope boundary**: Applicable only when the formula is injective (unique solution) with respect to the masked variable over its domain; for even powers, trigonometric functions, or piecewise `max/min` expressions with multiple solutions, the schema must explicitly mark `solvable=false` (FinMathBench prevents multi-solution ambiguity by manually curating `canCal`).

### 3. Parametric Tree-DAG Composition Is a General, Low-Cost Anti-Saturation Engine

Rather than hand-crafting intricate multi-step problems from scratch, first polish a high-signal-to-noise library of atomic capability items (N1), then define strict **type–dimension–range slot contracts** to compose N2, N3, N4, and deeper topologies along controllable depth and fan-in axes, paired with `counter` reuse caps to prevent distributional collapse. **Key improvement (avoiding FinMathBench's pitfall)**: In cross-item DAG composition, **never disable unit or dimensional consistency checks just to raise match rates** (avoiding the Line 109 compromise). A stronger design introduces a standardized financial/physical dimensional ontology (e.g., `currency_yuan`, `dimensionless_ratio`, `time_year`) followed by a second-stage LLM **Coherent Narrative Unification** pass that upgrades `\n......\n` mechanical concatenation into a cohesive multi-step dossier centered on a single company or transaction.

### 4. Operationalize Distractor Engineering, Modality/Scale Perturbation & Valid Extremes as Explicit Difficulty Knobs

FinMathBench proves that without changing the underlying mathematics, four orthogonal difficulty knobs dramatically widen model separation: (1) LLM-generated irrelevant in-domain long-tail terms woven into verbose prose; (2) 50% probability of burying key parameters inside Markdown tables with distractor rows; (3) 50% probability of intra-dimensional scale shifts (`元↔万元`, decimals ↔ percentages); and (4) uniform random sampling across full valid domain ranges rather than human-friendly "clean integers and mild rates." Our Builder pipelines should expose **signal-to-noise ratio, structured-table proportion, unit-mixing rate, and numerical extremity** as explicit configurable hyperparameters to calibrate test-set discrimination on demand. **Pitfall warning**: Every text-level post-processing mutation (such as `元→万元` scaling) must synchronously update structured metadata (such as the `inQuestion` locator string), or downstream multi-step composition and automated provenance chains will silently break.

### 5. Build Parametric Benchmark Generators to Power Contamination-Free Auto-Research Refresh Cycles

Any static 946-question test set will eventually be absorbed into pretraining data, but FinMathBench's open-source `Data-Generator` functions as a **Parametric Benchmark Generator**: simply rotating the random seed, temporal context, and distractor vocabulary produces a fresh, contamination-free evaluation set with an identical mathematical difficulty distribution within minutes. Inside an Auto-Research loop, integrating symbolic ground-truth generators into periodic evaluation enables both real-time exam regeneration to deter leaderboard gaming and targeted sample amplification for diagnosed weak sub-domains (e.g., actuarial chain-ladder reserves, reverse solving, deep DAGs). **Boundary caveat**: Dynamic regeneration eliminates surface-text and numerical memorization, but if the underlying formula library remains frozen at 148 formulas, models can still memorize all 148 skeletons; pair it with a semi-automated formula-expansion pipeline that continually ingests new regulations, derivatives pricing models, and industry research formulas.

---

## References & Provenance

- Source collection entry: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 2)
- Open-source code, prompts, and formula/sample resources (full first-hand source-level verification): <https://github.com/ant-research/FinMathBench>
- Published paper (AAAI-26, Vol. 40, Issue 37, pp. 30987–30995; verified via Crossref/OpenAlex metadata and publicly indexed abstracts; publisher page gated by Anubis verification): <https://doi.org/10.1609/aaai.v40i37.40358>
