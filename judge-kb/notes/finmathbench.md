---
title: 'FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs'' Math Reasoning Capabilities in Finance'
short_name: FinMathBench
year: 2026
authors: Ant Group (ant-research) — Yi He, Ping Wang, Shiqiang Xiong, Chao Chen, Haixiang Hu
tags:
- Solvability & Grader Self-Checks
- Deterministic Verification
- Task Authenticity & Anti-Leakage
category: 01-finance-benchmark
one_liner: Six generation-time solvability hard gates, reverse-variable diagnostic probes, and code-level verification bugs audited from FinMathBench's formula-driven generator.
links:
  paper: https://doi.org/10.1609/aaai.v40i37.40358
  code: https://github.com/ant-research/FinMathBench
---

# FinMathBench: A Formula-Driven Benchmark for Evaluating LLMs' Math Reasoning Capabilities in Finance

**English** | [中文](./finmathbench.zh.md)

> **Executive Summary**: Published at AAAI-26 (Vol. 40, Issue 37, pp. 30987–30995) by Ant Group (`ant-research`), FinMathBench is a formula-driven financial mathematical benchmark construction system. From a Judge and data-quality governance perspective, its highest engineering value lies not in its unreleased end-to-end model scoring scripts, but in the generation-time self-checking architecture embedded inside its Java data generator—**computing deterministic programmatic ground truth first, wrapping the problem via an LLM second, and enforcing six deterministic programmatic gates to back-check computability and unambiguity**—alongside **three anti-shortcut diagnostic probes** built on `isNormalCal` reverse-masked variables, valid extreme boundary values, and tree-DAG depth. Through a line-by-line audit of the GitHub codebase (`Data-Generator/`), 148-formula library, and 90 sample problems, this note unpacks its verification chain, precision contract, and five real code-level auditing gaps. **Evidence Boundary**: All repository code, prompts, and Excel resources were audited first-hand; because the AAAI-26 publisher page is gated by Anubis verification, the 946-item and 40-model evaluation findings are verified via Crossref/OpenAlex metadata and publicly indexed abstracts.

---

## 1. Research Background & Overview of the FinMathBench Evaluation Paradigm

Financial mathematical benchmarks face two persistent risks in evaluation and verification: **first, internal stem-to-ground-truth mismatch** (where LLM or human authors omit conditions, silently alter units, or add rounding instructions conflicting with the reference answer, causing graders to penalize valid solutions); **second, illusory high scores** (where models rely on memorizing public datasets, reflexively applying textbook forward formulas, or overriding stated numbers with common-sense priors, masking deep fragility in computation and algebraic reasoning).

FinMathBench addresses both failure modes through a two-stage formula-driven synthesis paradigm:

1. **Stage 1: Single-Formula Mask-for-Solve Zero-Error Ground-Truth Synthesis (N1)**:
   - Built on 148 manually curated financial formulas (spanning General Financial Analysis, Insurance, Futures, Macroeconomics, Banking, Funds, Securities, and Taxation—split into 139 L1 base scalar formulas and 9 L2 list-iterative formulas), Java + Groovy `ScriptEngine` (`ExpRunner`) first forward-samples random parameters within domain ranges and cross-variable business constraints to compute exact outputs.
   - Any variable marked `solvable`—covering both canonical left-hand-side outputs (`isNormalCal=true`) and right-hand-side inputs (`isNormalCal=false`, accounting for **277 reverse-solving slots out of 424 total solvable configurations** across L1+L2)—is then masked as the unknown target, and an LLM (defaulting to `Mistral_MEDIUM_2508` in source config) wraps the instance into a long natural-language stem containing irrelevant financial terminology and a 50%-probability Markdown table.
2. **Stage 2: Hierarchical Tree-DAG Multi-Formula Composition (N2–N4)**:
   - Validated N1 problems are stitched along compatible parameter slots into 2-formula chains (N2), 3-formula dual-fan-in stars (N3), and 4-formula two-tier tree DAGs (N4: composing an intermediate sub-question `subQ` and feeding it alongside another sub-question into the final root formula), linked via explicit variable anchors `x0 / x1 / x2` with automatic ground-truth recomputation.
3. **Headline AAAI-26 Evaluation Findings & Diagnostic Value** (verified from Crossref/OpenAlex and publicly indexed abstracts):
   - The full 946-item benchmark (N1–N4) evaluates 40 mainstream LLMs, systematically contrasting pure-text reasoning (CoT) against code-execution reasoning (PoT).
   - **Complexity Cliff**: As linked formula count rises from 1 to 4, GPT-4o's CoT accuracy collapses from **72.9%** to **14.0%**; nearly all models perform substantially better under PoT than CoT, confirming that direct text-based arithmetic is a primary source of failure.
   - **Three Hidden Reasoning Deficiencies Exposed**: (1) fragile direct numerical computation and intermediate precision control; (2) strong **canonical-variable statistical bias** (severe degradation when reverse-solving input parameters); and (3) a tendency to "over-correct" mathematically valid extreme financial numbers using pretraining priors instead of faithfully executing the given conditions.

---

## 2. Core Verification Mechanisms: Six Deterministic Generation-Time Self-Check Gates (Source-Level Breakdown)

First, an explicit open-source scope note: `github.com/ant-research/FinMathBench` releases only the **Java generator and generation-time verification engine (`Data-Generator/`)**, the formula workbooks, and `paper_samples/` (90 samples: N1 30 / N2 30 / N3 20 / N4 10). It does **not** release the full 946-item test set or the answer-extraction / tolerance-grading scorer scripts. Nevertheless, its **six built-in deterministic generation-time self-check gates** serve as a high-quality engineering blueprint for synthetic numerical problem verifiers:

```text
[Gate 1: Static Symbol Completeness] Formula.check()
    └─ Verifies every symbol in parameterList and result appears in the English expression
            │
            ▼
[Gate 2: Groovy Executability Dry-Run] Formula.checkExp() + ExpRunner.evaluate()
    └─ Executes Groovy expression, catches ScriptException / NumberFormatException / null, sets expPass=true
            │
            ▼
[Gate 3: Range, Non-Zero & Cross-Variable Constraint Assertions] Formula.getParamInstanceByCode() (≤500 trials)
    └─ Rejects zero or out-of-range values; executes all constraintList boolean scripts; verifies result.withinRange & non-zero
            │
            ▼
[Gate 4: Post-LLM Anti-Tampering Back-Checks] Formula.getSampleV2() (≤3 retries)
    ├─ ① ActualValue.judgeDisplayInQuestion(): Blocks "raw decimal + %" bugs, allows exact ×100 % & comma formats
    ├─ ② Currency Retention Guard: Requires all unmasked "元" (yuan) amounts (or comma forms) verbatim in the stem
    └─ ③ Precision-Conflict Hard Block: Immediately rejects any stem containing "保留" ("round to/retain") to protect 8-digit GT
            │
            ▼
[Gate 5: Multi-Formula Anti-Ambiguity Substitution Check] QuestionBuilderTask.synthesis()
    └─ Verifies target literal in root stem appears "exactly once" (len1 - len2 == s.length()) + distinct slots
            │
            ▼
[Gate 6: Post-Composition Recomputation & Constraint Re-Check] QuestionBuilderTask.synthesis()
    └─ Injects sub-problem GT into root context → Groovy recomputes groundTruth → re-checks result range & all constraintList
```

### 2.1 Gates 1–3: Formula-Level & Parameter-Level Mathematical Solvability Guarantees

- **Strict Open/Closed Intervals & Cross-Variable Business Assertions**: `FormulaField.withinRange()` uses `BigDecimal` consistently to evaluate `minValue` / `maxValue` alongside `containLeft` / `containRight`, eliminating floating-point boundary drift. `constraintList` encodes hard domain invariants as Groovy boolean scripts—7 in L1 (e.g., equal-principal loan `t <= n`, fixed-asset cost `SV < C0`, insurance reserve `RD <= TD`, reinsurance `TA >= SR`, futures direction `Direction == 1 || Direction == -1`) and 5 in L2 (e.g., equal array lengths, `props.sum() == 1`, and monotonic cumulative claims across development periods `CP_k[i] <= CP_k_plus_1[i]`).
- **Anti-Degeneracy Safeguards**: The sampler explicitly rejects any input scalar or forward output equal to `0` (`"0".equals(regularDouble(...))`), and `randomValueList()` uses a `hasMet` set to enforce pairwise distinct elements inside lists—preventing "multiply-by-zero collapse," trivial constant arrays, or division-by-zero unsolvability during reverse solving.
- **Unified Numerical Precision Contract**: Global ground-truth precision is hardcoded to `Config.ROUND_SIZE = 8`, computed via `BigDecimal(num.doubleValue()).setScale(8, RoundingMode.HALF_DOWN).toPlainString()` with trailing fractional zeros stripped (while input instantiation uses 4 decimal places to keep stem values concise without destabilizing intermediate arithmetic).

### 2.2 Gate 4: Three-Layer Textual Back-Checks Against "Well-Intentioned" LLM Tampering

When rewriting structured specifications into financial word problems, LLMs routinely introduce three subtle mutations that **decouple the stem from programmatic ground truth**. `Formula.getSampleV2()` and `ActualValue.judgeDisplayInQuestion()` enforce targeted deterministic substring/format guards against them:

1. **Decimal-to-Percentage Error Guard (`ActualValue.java:86–162`)**:
   - For dimensionless ratio parameters (such as annual interest rate `r = 0.0986`), LLMs frequently commit the fatal mistake of blindly appending `%` to write `0.0986%` (shrinking the value 100×), whereas rewriting it as the equivalent `9.86%` is natural financial convention.
   - The code distinguishes these two cases cleanly: first, `if (questionStr.contains(valueStr + "%")) return false;` **immediately vetoes "raw decimal directly suffixed with `%`"**; next, it sequentially accepts four valid equivalent renderings: (1) raw decimal `valueStr` (`0.0986`), (2) comma-formatted `NumberFormatter.formatNumber(valueStr)`, (3) ×100 scaled value `numStr3` (`9.86`, permitting `9.86%`), and (4) comma-formatted ×100 `numStr4`, recording the exact matched substring in `inQuestion` for downstream DAG substitution.
   - For `LIST` parameters (L2 complex formulas), every list element except the masked index `ridx` must individually pass presence validation, and `inQuestionList.size()` must strictly equal the list length, blocking lazy LLM truncation of array entries.
2. **Verbatim Currency Retention Check (`Formula.java:896–920`)**: For all unmasked scalars or list items with `unit == "元"` (yuan), a secondary hard check requires the exact number (or comma-formatted equivalent) to appear intact in the stem, preventing the LLM from silently rounding or paraphrasing it as "approximately 24.65 million yuan."
3. **Precision-Convention Conflict Block (`Formula.java:923`)**: `if (questionStr.contains("保留")) return null;`—the moment an LLM violates `system.txt` and appends rounding instructions containing `保留` ("retain / round to [N decimal places]"), the output is immediately discarded and retried (up to 3 times), preventing models that obey a 2-decimal stem instruction from colliding with the 8-decimal ground truth.

### 2.3 Gates 5–6: Ambiguity-Free Multi-Formula Substitution & Post-Composition Ground-Truth Re-Verification

In N2–N4 composition, the highest dirty-data hazards are "misaligned text substitution" (e.g., a small integer `6` appearing both as a parameter and inside a date or distractor table) and "post-substitution business-constraint violations." `QuestionBuilderTask.synthesis()` enforces two safety gates:

- **Exact Single-Occurrence Verification (Lines 120–134)**: Executing `q2.replace(s, "")` on the root parameter's recorded display string `s`, the code requires `len1 - len2 == s.length()`; if `len1 == len2` (missing) or `len1 - len2 > s.length()` (occurring two or more times), the candidate pair is skipped rather than blindly substituted.
- **Recomputation + Full Constraint Re-Validation (Lines 158–178 & 279–286)**: After injecting sub-problem ground truths into the root formula's variable context and re-running `ExpRunner.evaluate`, the engine verifies not only that the recomputed value lies within `result.withinRange`, but also re-executes every assertion in `question0.formula.constraintList` (ensuring conditions like `SV < C0` or `t <= n` still hold) before issuing the final `groundTruth`.

---

## 3. Deep Source-Code Audit: Five Real Verification Bugs & Evaluation Loop Limitations

Auditing the source line by line from a Judge governance perspective reveals that even a strongly engineered pipeline like FinMathBench contains five instructive verification gaps:

| Bug ID | Source Location | Actual Code Behavior | Concrete Impact on Solvability / Evaluation Fairness |
| :--- | :--- | :--- | :--- |
| **Bug 1** | `QuestionBuilderTask.java:109` | `// !subField.getUnit().equals(field.getUnit()) \|\|` commented out | Checks only integer flag and numeric range, permitting **mismatched physical dimensions to be spliced across formulas** (e.g., `元/点` [yuan/point] plugged into a dimensionless price level), creating domain-incoherent "pure algebraic mashups" in N2–N4. |
| **Bug 2** | `Formula.java:940` | `if (len2 - len1 > actV.length() + 1)` has inverted subtraction | Since `len2 <= len1`, the duplicate-replacement guard never fires; moreover, converting to `万元` (10,000 yuan) does not update `inQuestion`, silently deactivating those slots in downstream N2–N4 composition. |
| **Bug 3** | `ActualValue.java:93–118` | `numStr3` checks only `questionStr.contains("9.86")` without requiring trailing `%` | If an LLM mistakenly writes `0.0986` as bare `9.86` without `%` (100× inflation), `flag3` still passes; likewise, `valueStr` lacks numeric boundary checks (e.g., `6` falsely matches substring `6` inside `2026`). |
| **Bug 4** | `QuestionBuilderTask.java:444` | `buildN3` writes `if (i == j \|\| i == k \|\| i == j)` | Omits `j == k`, theoretically permitting the same sub-question `j` to fill two compatible slots of the same root question, producing duplicated sub-stems. |
| **Bug 5** | `Formula.java:264` & `one_shot_list.txt` | Boundary-less replacement turns `Math.exp` into `Ma期限h.exp` (`期限` = term); `one_shot_list.txt` output copies scalar example | Feeds garbled formula text into the LLM prompt (although strong LLMs usually guess `Math.exp`, it elevates stem-authoring error risk). |

Beyond code bugs, three structural gaps affect the **completeness of the evaluation loop**:

1. **No open-source scorer or tolerance specification**: The repository does not disclose how the 40-LLM study extracts final numerical answers from free-form CoT text or PoT code outputs, what absolute/relative error tolerances ($\epsilon_{\text{abs}}/\epsilon_{\text{rel}}$) apply against the 8-decimal `groundTruth`, or how unit normalization works (e.g., if the stem asks "how many `元` [yuan]" and a model answers "`2464.884万元`").
2. **Checks "digit presence" without "semantic fidelity"**: Gate 4 guarantees that given numbers appear verbatim in the stem, yet deterministic string checks cannot detect whether the LLM **swapped the meanings of two parameters** during narrative wrapping (e.g., swapping buy price and sell price), misstated simple vs. compound interest, or introduced an ambiguous distractor row in a table (for example, `question_n1.xlsx` Item 1 lists three CD/deposit products in its rate table without explicitly naming "large-denomination CD" in the prose, relying on multi-year term and >200k-yuan principal to implicitly select row 3—a subtle ambiguity only semantic self-checks can catch).
3. **No automated proof of unique reverse solvability**: `solvable` flags are manually entered in `formula_seed.xlsx` rather than formally verified via SymPy symbolic differentiation or monotonicity checks.

---

## Takeaways for Evaluation & Auditing (Judge)

### 1. Standardize Six Computability Self-Check Gates as Admission Audits for Synthetic Numerical Datasets

FinMathBench's generation-time check chain can be directly formalized as our Judge KB's **automated admission audit checklist** for all synthetic math, finance, and scientific-computing datasets:

1. **Symbolic–Code Executability Audit**: Every underlying formula or reference computation must have an executable implementation that passes 100% exception-free dry runs.
2. **Numerical Degeneracy & Business-Constraint Audit**: Block zero-value collapse, division-by-zero hazards, and pseudo-valid samples that violate domain physical/financial inequalities (e.g., salvage value exceeding original cost, probabilities not summing to 1).
3. **Value–Unit Anti-Tampering Back-Check**: Verify that every condition value appears in the stem in a valid equivalent form, specifically enforcing FinMathBench-style **decimal-to-percentage guards** (blocking `0.0986%`) while patching Bug 3—replacing naive `String.contains()` with **regex numeric boundaries** `(?<![\d.,])val(?![\d.,])` and requiring `×100` renderings to be immediately followed by `%` or "percentage points."
4. **Precision-Convention Conflict Intercept**: Automatically scan stems for any rounding instructions ("round to $k$ decimal places / approximate / nearest integer") and reject any item whose stem instruction conflicts with the dataset's ground-truth precision and grader tolerance.
5. **Multi-Step Substitution Uniqueness & Dimensional Conservation Audit**: Never permit commented-out unit checks, and require full ground-truth recomputation plus constraint re-assertion after every text substitution.

**Pitfall warning**: Substring presence checks (surface compliance) alone cannot guarantee semantic correctness. Every LLM-wrapped stem should add an **independent strong-model Round-Trip Verification pass**—tasking a blind extractor model to recover only structured parameter key–value pairs and the question target from the stem, and rejecting any item whose recovered JSON disagrees with the original `ActualValue` snapshot (or exhibits table-row ambiguity).

### 2. Incorporate Reverse-Variable Solving and Valid-Extreme Faithfulness as Anti-Shortcut Diagnostic Slices

Through `isNormalCal` tagging and full-interval random sampling, FinMathBench exposes two hidden vulnerabilities in frontier LLMs: **variable-direction bias** and **prior-driven overwriting of extreme numbers**. When auditing a quantitative reasoning benchmark—or diagnosing a model's genuine reasoning capability—our Judge framework should never report only a single headline Accuracy; it should mandate three diagnostic slices:

- **Forward-canonical vs. reverse-masked accuracy gap ($\Delta_{\text{reverse}} = \text{Acc}_{\text{normal}} - \text{Acc}_{\text{reverse}}$)**: A benchmark composed solely of forward canonical items cannot verify whether a model truly understands a formula's algebraic structure.
- **Typical-range vs. valid-extreme-boundary accuracy gap ($\Delta_{\text{extreme}}$)**: Directly quantifies whether the model faithfully reasons from given premises or guesses typical values from pretraining priors.
- **Tool-free CoT vs. code-interpreter PoT gap**: Cleanly attributes failures between "modeling / information-extraction errors" and "pure floating-point mental arithmetic errors."

**Scope boundary**: Extreme-value sampling must remain strictly within mathematically and commercially valid bounds (with unambiguous stem wording); otherwise it degenerates into counterfactual "gotcha riddles" that undermine construct validity.

### 3. Enforce a "Unit Normalization + Composite Relative/Absolute Tolerance" Scorer Specification for High-Precision Math

FinMathBench stores 8-decimal ground truths while mixing `元`/`万元` (yuan / 10k yuan) and decimals/`%` inside stems. This makes naive exact-string matching (EM) untenable—it would falsely fail `2464.884万元` vs. `24648840元`, `0.0986` vs. `9.86%`, or a `1e-7` floating-point ordering difference at the 6th decimal place. Our numerical Judges should standardize a three-layer deterministic scoring pipeline:

1. **Structured Parsing & Unit Normalization**: Align the model's final answer to the target unit requested by the stem (supporting automatic normalization across currency scales like `元`/`万元`/`亿元` [yuan / 10k / 100M yuan], comma separators, fractions, and percentages), then verify compliance with any explicitly requested output unit.
2. **Composite Numerical Tolerance**: Evaluate normalized values via $|y_{\text{pred}} - y_{\text{gt}}| \le \epsilon_{\text{abs}} + \epsilon_{\text{rel}} \cdot |y_{\text{gt}}|$ (e.g., setting $\epsilon_{\text{rel}} = 10^{-4}$ to $10^{-3}$ for 8-digit precision items and reporting sensitivity curves stratified by step count to prevent mass false negatives from intermediate rounding conventions).
3. **Dual-Track CoT & PoT Grading**: For PoT, execute in a sandbox and extract exact `float`/`Decimal` values directly; for CoT, prioritize deterministic regex extraction from `\boxed{}` or structured JSON, falling back to a lightweight extractor only on formatting anomalies (never allowing an LLM Judge to perform mental arithmetic for grading).

### 4. Audit Semantic Coherence & Logical Consistency on Multi-Hop Stitched Problems

The source audit revealed that disabling unit validation turns FinMathBench's N2–N4 items into mechanical splices of unrelated futures, insurance, and macroeconomic exchange-rate snippets glued together by `x0 / x1 / x2` and `......`. For Judge KB reviews of multi-hop synthetic datasets, this provides a textbook cautionary case: beyond validating mathematical ground-truth accuracy, audits should score **Semantic Coherence** and **Dimensional Consistency**, explicitly separating "pure symbolic chain-calculation mashups" from "realistic end-to-end domain decision tasks" so leaderboard scores on the former are never misextrapolated to real-world financial research capability.

### 5. Audit the "Artifact Completeness Boundary" Between Published Claims and Open-Source Deliverables

FinMathBench's repository layout underscores the necessity of a **"Code–Data–Scorer Triad Completeness Check"** whenever auditing or adopting an external benchmark: when a repository ships only a generator and a 10% sample slice while withholding the full static test set and official grader, different teams regenerating questions (under differing generator LLM versions and random seeds) or choosing ad-hoc tolerance thresholds will produce non-comparable leaderboard numbers. Accordingly, any benchmark we publish or maintain internally must simultaneously freeze: (1) hash-verified test-set snapshots, (2) a deterministic open-source scorer with unit tests, and (3) explicit versioned specifications for tolerances, unit normalization, and extraction rules.

---

## References & Provenance

- Source collection entry: [01-finance-benchmark.md](../../Material-Collection/01-finance-benchmark.md) (Entry 2)
- Open-source code, prompts, and formula/sample resources (full first-hand source-level audit): <https://github.com/ant-research/FinMathBench>
- Published paper (AAAI-26, Vol. 40, Issue 37, pp. 30987–30995; verified via Crossref/OpenAlex metadata and publicly indexed abstracts; publisher page gated by Anubis verification): <https://doi.org/10.1609/aaai.v40i37.40358>
