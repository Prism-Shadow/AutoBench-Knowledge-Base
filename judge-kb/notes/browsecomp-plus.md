---
title: 'BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents'
short_name: BrowseComp-Plus
year: 2026
authors: Zijian Chen, Xueguang Ma, Shengyao Zhuang, Jimmy Lin et al. (University of Waterloo, CSIRO, UQ, CMU)
tags:
- Task Authenticity & Anti-Leakage
- Judge Calibration & Alignment
- Statistical Robustness & Anti-Drift
category: 12-knowledge-retrieval-benchmark
one_liner: Anchors BrowseComp to a 100K human-verified fixed corpus and fixed open-weight LLM Judge to disentangle reasoning from retrieval.
links:
  paper: https://aclanthology.org/2026.acl-long.1023/
  code: https://github.com/texttron/BrowseComp-Plus
  blog: https://texttron.github.io/BrowseComp-Plus/
  dataset: https://huggingface.co/datasets/Tevatron/browsecomp-plus
---

# BrowseComp-Plus: A Fair and Disentangled Evaluation Benchmark for Deep Search Agents

**English** | [中文](./browsecomp-plus.zh.md)

> **Executive Summary**: ACL 2026 Long Paper (University of Waterloo, CSIRO, UQ, CMU). Tackling the unfairness and non-attributability of live-web search evaluation—driven by webpage drift, search-time contamination, and opaque search APIs—BrowseComp-Plus rebuilds OpenAI BrowseComp (1,266 queries) into **830 human text-span-verified multi-hop deep search queries paired with a fixed offline corpus of 100,195 documents**. From an evaluation-science (Judge) standpoint, this work offers a textbook blueprint for **multi-dimensional, drift-proof, disentangled evaluation**: (1) beyond headline accuracy, it integrates a **closed-book no-retrieval parametric baseline (`None` Retriever)** to expose training contamination, **Evidence Recall / Citation Recall / Cited Ratio** to separate guessing, finding, and faithful attribution, and **RMS Calibration Error (C.E.) + measured API USD cost** to capture reliability and efficiency; (2) it benchmarks proprietary `GPT-4.1 Judge`, fixed open-weight `Qwen3-32B Judge`, and `Substring Match` across all 34 runs, migrating the official leaderboard judge to fixed open-weight `Qwen3-32B` for drift immunity; and (3) it runs pairwise **McNemar significance testing ($p \le 0.05$)** across the entire Agent x Retriever matrix while enforcing an **Oracle upper-bound gate (93.49% + 100% manual audit of misses)** for corpus solvability sign-off.

## 1. Research Motivation & Distortion Diagnosis: Why End-to-End Black-Box Leaderboards Mislead

Deep search benchmarks like original BrowseComp plug agents straight into live commercial web search APIs. While convenient for measuring instantaneous end-to-end systems, this setup creates three methodological distortions:

1. **Environment Drift & Search-Time Data Contamination**: Open web pages mutate and disappear continuously, shifting task difficulty over time; simultaneously, benchmark answers leak into public hubs indexed by search engines (citing Han et al., 2025, the paper notes 3% search-time answer leakage for Humanity's Last Exam on HuggingFace alone).
2. **Confounded Agent vs. Retriever Variables**: Proprietary search APIs hide their ranking algorithms and update silently, fusing "LLM multi-turn planning and reasoning" with "backend search engine recall and ranking." Neither cross-time agent comparisons nor controlled answers to IR's central question—"how much does a stronger retriever still matter alongside frontier LLMs?"—are possible.
3. **Scalar Short-Answer Accuracy Hides Process Failures**: Grading only whether a short final answer matches cannot distinguish parametric memorization, lucky guessing, finding the right page without citing it, and genuinely deriving and attributing an answer along a verified evidence chain.

BrowseComp-Plus extends the classic IR **Cranfield paradigm** to multi-turn Agentic Deep Search: via "OpenAI o3 answer-conditioned reverse evidence mining (1,266 -> 1,005) -> >400 hours of mandatory text-span annotation & >=20-min manual supplemental search by 14 IR graduate/PhD annotators (1,005 -> 830) -> GPT-4o de-pronominalized sub-query decomposition x SerpAPI hard negatives," it builds a **100,195-document fixed offline corpus** (averaging 6.1 `evidence_docs`, 2.9 semantic `gold_docs`, and 76.28 hard negatives per query; default return `top_k=5 x 512 tokens`), and layers a **five-dimensional evaluation and statistical verification framework** on top.

## 2. Five-Dimensional Disentangled Evaluation Framework, Judge Protocol & Anti-Drift Engineering

```text
                    [BrowseComp-Plus 5-Axis Disentangled Evaluation Framework]
                                                │
    ┌───────────────────┬───────────────────────┼────────────────────┬────────────────────┐
    ▼                   ▼                       ▼                    ▼                    ▼
1. Final Answer      2. Contamination &     3. Process & Citation 4. Calibration &     5. Standalone TREC
   Grading              Solvability Audits     Attribution           Cost-Efficiency      Retrieval Track
· Main table:        · Closed-book None     · Evidence Recall     · RMS Calibration    · pyserini trec_eval
  GPT-4.1              baseline               (union of retrieved)  Error (p=2, β=100) · qrel_evidence.txt
· Anti-drift official· Oracle closed-loop   · Citation Recall     · # Search Calls     · qrel_golds.txt
  leaderboard judge: · 100x FineWeb           (inline [docid])    · Measured API USD   · Recall@{5,100,1000}
  fixed open-weight    scale stability      · Cited Ratio         · Pairwise McNemar   · nDCG@10
  Qwen3-32B (no-CoT) · Canary XOR obfusc.     = CitRec / Rec        test (p <= 0.05)   · RankLLM rerank
  all-34-run audit     against crawlers                                                   ablations
```

### 2.1 LLM-as-a-Judge Protocol & Anti-Drift Migration from Proprietary GPT-4.1 to Fixed Open-Weight Qwen3-32B

- **Structured 4-Field Judge Prompt (Figure 8 & `scripts_evaluation/evaluate_run.py`)**:
  Inheriting the BrowseComp judge format, the prompt instructs the judge over `[question]`, `[response]`, and `[correct_answer]` to output four strict fields: `extracted_final_answer` (`'None'` if absent), `reasoning` (**explicitly forbidding the judge from solving the problem itself, commenting on background, or arguing for alternative answers**—restricting commentary solely to whether semantic differences exist between extracted and gold answers), `correct` (binary `'yes'` / `'no'`, tolerating minor numerical rounding while rejecting ambiguity or non-equivalence), and `confidence` (extracted 0%–100%, defaulting to `100`). The open-source `evaluate_run.py` further clarifies semantic tolerance boundaries—accepting valid string variations as well as **more precise or detailed responses provided all extra details remain accurate**.
- **Core Anti-Drift Upgrade (`docs/llm_as_judge.md` & Appendix G Table 10)**:
  While original BrowseComp and the ACL main tables used proprietary `GPT-4.1` as Judge, community feedback stressed that silent API updates or deprecation threaten long-term benchmark reproducibility. The authors therefore **officially migrated the leaderboard and evaluation scripts to fixed open-weight `Qwen/Qwen3-32B`** (served via vLLM with `chat_template_kwargs={"enable_thinking": False}` to disable CoT overhead, paired with flexible regex handling Markdown bold/unbolded field headers) and ran a full three-way comparison across all **34** Agent x Retriever runs in **Table 10**:

| Representative Pair (Agent + Retriever) | Substring Match | GPT-4.1 Judge | Qwen3-32B Judge | Qwen3 − GPT-4.1 Delta |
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

**Fine-Grained Audit Insights from Table 10 & `evaluate_run.py`**:
1. **Strong Rank Preservation Alongside Mild Systematic Leniency**: Across all 34 pairs, `Qwen3-32B Judge` preserves relative rankings against `GPT-4.1 Judge` nearly identically with a mean absolute difference **< 1%**. Crucially for evaluation researchers, however, the discrepancy is **not zero-mean noise**—`Qwen3-32B` shows a consistent mild positive leniency bias (**+0.6% to +2.4%** higher than `GPT-4.1` across most strong runs). Cross-paper comparisons must therefore never mix `GPT-4.1` scores directly with `Qwen3-32B` scores!
2. **Bidirectional Error Correction Over Substring Match**: On strong models (`GPT-5` 65.18% vs. 70.12%), Substring Match suffers ~3–5% false negatives from missing format/alias equivalences; conversely, on `SearchR1-32B` (11.81% vs. 10.36%), Substring Match overshoots GPT-4.1 because short target strings accidentally appear as unrelated substrings inside verbose wrong responses (**false positives**).
3. **Source-Level Reproducibility Alert**: Auditing `scripts_evaluation/evaluate_run.py` reveals a default CLI argument of `--temperature 0.7` (rather than greedy `0.0`), injecting slight sampling variance into single-pass local judging; production reuse should explicitly override `--temperature 0.0` for strict determinism.

### 2.2 Process Evidence Recall, Citation Faithfulness & Calibration Error Metrics

- **Evidence Recall (Search-Process Coverage)**: Computes recall of human-labeled `evidence_docs` over `retrieved_docids`—the union of all document IDs surfaced across the agent's multi-turn retrieval trajectory.
- **Citation Recall & Cited Ratio (Disentangling Attribution Faithfulness)**: The agent prompt (Figure 7) mandates inline bracketed citations `[docid]` inside `Explanation`. `evaluate_run.py` extracts inline doc IDs via regex to compute **Citation Recall** (fraction of `evidence_docs` explicitly cited) and **Cited Ratio** (`Citation Recall / Evidence Recall`—the fraction of already-retrieved useful evidence that the agent correctly recognized and cited).
- **RMS Calibration Error (C.E.)**: Adopts the HLE / Hendrycks `calibration_tools.py` implementation (`calib_err(confidence, correct, p="2", beta=100)`, equal-mass binning $L_2$ calibration error requiring $\ge 100$ valid samples) to measure alignment between self-reported confidence and empirical accuracy.
- **Dual-Track Standalone TREC Metrics**: Ships `qrel_evidence.txt` and `qrel_golds.txt` (with `gold` defined semantically, rejecting raw substring matching) evaluated via `pyserini.eval.trec_eval` for `Recall@{5, 100, 1000}` and `nDCG@10`.

### 2.3 Solvability Gatekeeping, Defective-Item Triage & Statistical Significance

1. **Mandatory Text-Span Highlighting + 20-Min Search Floor + Cross-Review**: 14 IR research students (including 6 IR PhDs) completed a 1-hour internal dev-set pilot plus a 40-minute edge-case video walkthrough, investing **> 400 human hours**. Annotators could not simply click "approve"—they had to highlight exact supporting text spans inside parsed pages for every clue; when `o3` evidence fell short, they had to revise clues and manually search the web for at least 20 minutes before discarding. QC sampled 10 random items per annotator for group cross-review (mean agreement **> 80%**); any annotator exhibiting systematic misunderstanding was required to **rework their entire batch**.
2. **Empirical Audit of Three Defective Original BrowseComp Classes (Appendix A)**: Human screening removed 175 of 1,005 items (retaining 830, 82.6% pass rate), systematically exposing three defect modes invisible to automated scripts:

| Defect Class | Concrete Empirical Case (Appendix A) | Removed | Key Takeaway for Judge Auditing |
| :--- | :--- | :---: | :--- |
| **Factual Error / Homonym Confusion** | Query asked for a book by an author who returned to acting; tracing ground truth revealed the book author and actor were **two different people with the same name** | Several | Inspecting QA pairs alone misses logical fallacies; only mandatory span tracing per clue catches them reliably |
| **Implicit Dynamic External Tool Dependency** | Items repeatedly required computing Google Maps driving/walking distances between arbitrary locations; static pages cannot substitute for live geo-APIs | **42 items** | Static retrieval benchmarks must police capability boundaries to avoid conflating "missing external API" with "retrieval/reasoning failure" |
| **Incomplete Multi-Answer Set / Format Ambiguity** | Query asked for the author username of an online forum story, while ground truth recorded only 1 of 3 credited authors | **13 items** | Incomplete answer sets force exact match and LLM judges alike to inflict false negatives on valid alternative answers |

3. **Oracle Closed-Loop Solvability Audit (Section 5.3)**: Supplying all human-labeled positive docs directly to non-reasoning `GPT-4.1` achieves **93.49%** (vs. 14.58% with BM25); 100% manual audit of the remaining **6.51%** misses confirmed full self-contained solvability with zero missing links (all failures arose from `GPT-4.1` reasoning errors). Open `Qwen3-32B` similarly reaches **83.25%** under Oracle (with 50 misses / 6% solely from context-window overflow), cleanly decoupling "missing corpus evidence" from "weak multi-turn search orchestration."
4. **Statistical Significance, Cost Transparency & Anti-Leakage Obfuscation**:
   - **Pairwise Significance Matrix (Appendix F, Figure 11)**: Runs pairwise **McNemar's tests ($p \le 0.05$)** across all Agent x Retriever pairs, separating statistically reliable leads from noise;
   - **Open Release of Expensive Execution Traces**: Because single runs of `o3` (\$741–\$836) and `Opus 4` (\$1,842–\$2,044) are costly, releasing raw traces via `download_run_files.sh` allows zero-inference-cost reproduction of judge calibration and citation audits;
   - **Canary Obfuscation (`decrypt_dataset.py`)**: Queries, answers, and qrels on HuggingFace are obfuscated with a BrowseComp Canary GUID-derived SHA-256 key + XOR + Base64 to block casual web crawlers from ingesting them into pretraining corpora.

### 2.4 Metric Implementation Details from `evaluate_run.py`

Auditing `scripts_evaluation/evaluate_run.py` confirms three engineering details: (1) **Inline citation parsing** handles both single-doc `[20]` and multi-doc bracket lists while tracking `citation_coverage` (share of responses with citations), `avg_citations`, `Citation Precision`, and `Citation Recall`; (2) **Calibration error** directly reuses Hendrycks's `calib_err(confidence, correct, p="2", beta=100)`, issuing a warning and returning 0.0 when fewer than 100 valid samples exist; and (3) **Judge regex robustness** tolerates `**field:**`, `**field**:`, and unbolded `field:` Markdown variants so minor formatting shifts in open-weight judges do not cause parse zeroes.

## 3. Core Empirical Findings: Contamination, Retriever Gains & Attribution Decoupling

Across Tables 1–9, BrowseComp-Plus's disentangled design uncovers four diagnostic truths invisible inside black-box live evaluations:

| Evaluation Axis | Key Comparison Group | Quantified Empirical Evidence | Diagnostic Significance (Judge View) |
| :--- | :--- | :--- | :--- |
| **Parametric Memory / Contamination Check** (`None` Retriever) | `GPT-5` & `o3` vs. 8 other models | `GPT-5` closed-book **26.18%**, `o3` **19.52%**; all others only **0.48%–7.47%** (`Claude`, `Gemini 2.5 Flash`, `gpt-oss` all $\le 3.2\%$) | Paper explicitly warns `o3`/`GPT-5` may have seen original BrowseComp during training; omitting closed-book baselines overstates true search skill |
| **Disentangled Retriever Lift** (BM25 -> Qwen3-Embed-8B) | All 10 Agents | `GPT-5` 55.90% -> **70.12%** (\$400 -> \$361); `o3` 49.28% -> 63.49% (\$836 -> \$741); `Sonnet 4` 14.34% -> 36.75%; `Opus 4` 15.54% -> 36.14% (\$2,044 -> \$1,842); `gpt-oss-120B-high` 28.67% -> **42.89%** | Swapping retrievers more than doubles scores while **cutting search turns and dollar cost**; comparing agents without fixing the retriever is fundamentally unfair |
| **Retrieving ≠ Citing** (Recall vs. Citation Recall / Cited Ratio) | `gpt-oss-120B-high` vs. `Opus 4` (both on Qwen3-Embed-8B) | `gpt-oss-120B-high` beats `Opus 4` on Accuracy (42.89% vs. 36.14%) and Recall (52.63% vs. 50.84%), yet trails on Citation Recall (29.33% vs. **36.67%**) and Cited Ratio (55.73% vs. **72.13%**) | High accuracy does not imply faithful attribution; `GPT-5` hits 77.3%–79.0% Cited Ratio, while `gpt-oss-120B` and `o3` (57%–60%) fail to cite large shares of retrieved key evidence |
| **Second-Stage Tools & Effort Scaling** | Reranker / `get-doc` / `gpt-oss` effort | Top-20 `Qwen3-8B` rerank: `GPT-4.1` 35.42% -> **47.11%**, `gpt-oss-20B-high` 34.58% -> **40.24%**; `get-doc`: `GPT-4.1` 35.42% -> **43.61%**; `gpt-oss-20B` low -> high: 13.37% -> 34.58% (calls 1.87 -> 23.87, C.E. 36.34% -> 27.81%) | Better retrieval, full-text reading, and reasoning effort act in opposite directions on search budget, cost, and calibration—requiring separate axes |

Additionally, standalone TREC retriever benchmarking (Table 2) shows `BM25` Evidence R@5 at just 1.2%, `jina-colbert-v2` at 5.7%, and top dense `Qwen3-Embed-8B` at **14.5%** (Gold R@5 18.5%), leaping +20.5 to +24.0 pts under Top-100 `Qwen3-32B` / `ReasonRank-32B` listwise reranking; meanwhile the **100x FineWeb-edu scale-up to 9.77M documents (Tables 7–8)** confirms that even as unannotated web docs lower absolute dense-retriever scores, relative rankings across all retrievers and agents stay completely stable.

## 4. Methodological Boundaries & Unresolved Blind Spots

1. **Static Snapshots Do Not Evaluate Open Reports or Claim-Level Entailment**: While `Explanation` and inline `[docid]` tags are enforced, headline accuracy verifies only a short conclusive answer, and citation grading evaluates document-set recall rather than verifying sentence-by-sentence whether a cited document genuinely entails each claim.
2. **Residual Interaction Between Memorization and Search**: Even when the `None` closed-book baseline flags parametric memorization in `GPT-5` (26.18%) and `o3` (19.52%), once connected to a local retriever those models can leverage memorized answer terms to reverse-search supporting evidence—gaining hidden lifts in both `Recall` and `Accuracy` that static reconstruction of a legacy public benchmark cannot fully erase.
3. **Unlabeled False Negatives & `o3` Acquisition Bias**: Exhaustive labeling across 100K pages is impossible, depressing Evidence/Citation Recall when agents surface valid unlabeled pages; Stage 1 `o3` URL sourcing may also retain mild distributional bias.
4. **Mild Open-Judge Leniency & Non-Deterministic Default Temperature**: As audited above, `Qwen3-32B` runs +0.6%–+2.4% more lenient than `GPT-4.1` in Table 10, and `evaluate_run.py` defaults to `--temperature 0.7`, requiring explicit deterministic overrides and strict judge-version tagging in cross-org reproductions.

## Takeaways for Evaluation & Auditing (Judge)

### 1. Institutionalize "Proprietary Calibration + Fixed Open-Weight Lock-In" for Drift-Proof LLM Judging

- **Paper Anchor**: Confronting the drift and deprecation risk of proprietary `GPT-4.1` APIs, BrowseComp-Plus migrates official evaluation to fixed open-weight `Qwen3-32B` (non-thinking mode), validates rank fidelity and < 1% mean absolute discrepancy across all 34 runs in Table 10, and documents both false negatives (format variants) and false positives (incidental short-string hits) in naive Substring Match.
- **Actionable Practice**: Standardize four steps across our Judge infrastructure:
  1. **Never bind a long-term leaderboard to a live proprietary API judge**: use frontier proprietary models as development-time gold references, then calibrate at least one **commit-hash-pinned open-weight judge** across the full pilot matrix (reporting rank correlation, Cohen's Kappa, mean delta, and directional bias);
  2. **Enforce greedy deterministic decoding**: lock `temperature=0.0` for all open-weight judges (fixing `evaluate_run.py`'s `0.7` default), alongside pinned prompts and `chat_template` switches;
  3. **Hard-code "Do Not Solve the Question" into Judge System Instructions**: mirror Figure 8 by forcing `extracted_final_answer` extraction first and forbidding judges from deriving independent solutions or second-guessing ground truth;
  4. **Tag Judge Provenance on Every Number**: require `judge_model_id` and decoding settings beside every reported score and ban mixing scores across judge versions.
- **Boundaries & Pitfalls**: Even when mean discrepancy is < 1%, inspect for **directional systematic leniency** (like `Qwen3-32B`'s +1%–2% shift here) and **family self-preference**—e.g., audit human-labeled subsamples whenever a Qwen judge scores Qwen-family agents alongside non-Qwen peers.

### 2. Mandate a Tool-Free Closed-Book Baseline (`Parametric-Only Probe`) for Every Search and Tool Benchmark

- **Paper Anchor**: The quiet `None` rows in Table 1 act as the sharpest anti-contamination probe in the paper: against 8 models scoring 0.48%–7.47% closed-book, `o3` (19.52%) and `GPT-5` (26.18%) immediately sound the alarm on training-time contamination of original BrowseComp.
- **Actionable Practice**: Require a **tool-free, environment-free closed-book run** in Judge KB's **Task Authenticity & Anti-Leakage** audits for all RAG, codebase-debugging, deep-research, and tool-use benchmarks:
  - Set quantitative closed-book red-line alerts (e.g., > 10% closed-book accuracy on multi-hop web queries triggers contamination review);
  - Report net lift on an `uncontaminated_subset` (items missed closed-book by all mainstream models) and cross-check **Recall-vs-Accuracy anomalies** to catch "correct answer despite zero core evidence retrieved."
- **Boundaries & Pitfalls**: A low closed-book score does not guarantee zero leakage (partial entity memorization can still supercharge search queries); pair closed-book probes with Canary XOR obfuscation, fresh post-cutoff items, or counterfactual entity substitution.

### 3. Enforce "Oracle Solvability Gate + Mandatory Span Highlighting + 3-Item Defect Checklist" for Dataset QC

- **Paper Anchor**: BrowseComp-Plus distills 1,266 raw BrowseComp items into 830 verified items through three locks: (1) mandatory exact text-span highlighting per clue inside parsed pages; (2) catching homonym confusion, 42 implicit dynamic-tool items, and 13 incomplete multi-answer items; and (3) achieving **93.49%** non-reasoning `GPT-4.1` Oracle accuracy plus 100% manual review of the 6.51% misses.
- **Actionable Practice**: Formalize an **Oracle Solvability Gate** inside our Dataset Quality Judge:
  - Feed each item alongside its minimal sufficient ground-truth evidence/tool state to a reliable non-reasoning baseline model, requiring a high pass bar (e.g., $\ge 90\%$) plus **mandatory 100% human adjudication of all Oracle failures**—cheaply purging missing evidence, parser corruption, truncation losses, and bad ground truths in one sweep;
  - Mandate **"span-level grounding + random cross-review + full-batch rework on systematic error"** in human QC, backed by a standard triage checklist for homonym ambiguity, hidden external API dependencies, and incomplete multi-answer ground truths.
- **Boundaries & Pitfalls**: Oracle models can fail due to context overflow (as `Qwen3-32B`'s 6% context misses show); choose an Oracle model with ample context window and reliable instruction following so model truncation is never mistaken for item unsolvability.

### 4. Disentangle Process Recall from Citation Faithfulness (`Cited Ratio`) Beyond Headline Accuracy

- **Paper Anchor**: Table 1's `Recall`, `Citation Recall`, and `Cited Ratio` expose a striking divergence: `gpt-oss-120B-high` beats `Opus 4` on both Accuracy (42.89% vs. 36.14%) and Evidence Recall (52.63% vs. 50.84%), yet trails sharply on Citation Recall (29.33% vs. 36.67%) and Cited Ratio (55.73% vs. 72.13%).
- **Actionable Practice**: For all retrieval, multi-document reading, and tool-evidence benchmarks, replace single-number `Accuracy` with a **4-Axis Diagnostic Dashboard**:
  1. **Process Evidence Recall**: Did the agent actually surface the required facts?
  2. **Attribution Faithfulness (Citation Recall & Cited Ratio)**: Did it recognize and cite the useful evidence it saw?
  3. **Confidence Calibration (RMS C.E.)**: Does it lower confidence honestly when uncertain (`GPT-5` 9.11% vs. `GPT-4.1` 68.96%)?
  4. **Cost–Step Pareto Frontier (Accuracy vs. Search Calls / USD)**: Did it win through sharp planning or brute-forcing 25 turns?
- **Boundaries & Pitfalls**: Document-level `[docid]` recall can be gamed via **citation stuffing** (listing every retrieved doc at the end). Always co-monitor `Citation Precision` and `Avg # Citations` (as in the paper's arXiv Table 3), upgrading to claim-level entailment checks where needed.

### 5. Make Pairwise Statistical Significance Testing (McNemar's Test) Standard Leaderboard Practice

- **Paper Anchor**: Confronted with narrow 0.5%–1.5% spreads across 830 queries (e.g., `Sonnet 4` 36.75% vs. `Opus 4` 36.14%), BrowseComp-Plus runs pairwise **McNemar's tests ($p \le 0.05$)** across all Agent x Retriever combinations in Appendix F to separate real gains from sample noise.
- **Actionable Practice**: Equip Judge reporting scripts to compute **pairwise McNemar's tests** automatically on binary 0/1 evaluations (and paired Bootstrap CIs or Wilcoxon signed-rank tests on continuous/partial-credit metrics), displaying non-significant differences as tied tiers or significance matrices so teams do not burn training cycles chasing 0.5% noise.
- **Boundaries & Pitfalls**: Large all-pairs matrices inflate Type-I (false positive) error without correction; apply Holm-Bonferroni or Benjamini-Hochberg FDR adjustments to $p$-values in rigorous publication tables or automated evolutionary ratchets.

## References & Provenance

- **Source Collection Entry**: [12-knowledge-retrieval-benchmark.md](../../Material-Collection/12-knowledge-retrieval-benchmark.md) (Entry 1)
- **Published Paper (ACL 2026 Long Papers, pp. 22349–22370)**: <https://aclanthology.org/2026.acl-long.1023/> (full review of official PDF, Tables 1–10, Figures 1–11, and Appendices A–I; earlier preprint `arXiv:2508.06600`)
- **Official Code & Judge Implementation**: <https://github.com/texttron/BrowseComp-Plus> (verified `README.md`, `docs/llm_as_judge.md`, `scripts_evaluation/evaluate_run.py`, `scripts_build_index/decrypt_dataset.py`, and `search_agent/prompts.py`)
- **Project Page & Leaderboard**: <https://texttron.github.io/BrowseComp-Plus/>
- **Hugging Face Dataset**: <https://huggingface.co/datasets/Tevatron/browsecomp-plus>
- **Verification Notes**: All source-level details (`Qwen/Qwen3-32B` with thinking disabled, `--temperature 0.7` default, Hendrycks `calib_err(p="2", beta=100)`, regex citation parsing, Canary SHA-256+XOR decryption) were verified directly on the official GitHub `main` branch; all 34-run three-way Judge figures match ACL 2026 Appendix G Table 10.
