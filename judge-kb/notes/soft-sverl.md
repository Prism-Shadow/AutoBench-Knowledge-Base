---
title: 'Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards'
short_name: Soft-SVeRL (Cohere Labs)
year: 2026
authors: Cohere Labs & Cohere (Saurabh Dash, Pierre Clavier, John Dang, Matthias Galle, Marzieh Fadaee, Ahmet Üstün, Beyza Ermis)
tags:
- Rubric Design
- Judge Calibration & Alignment
- Statistical Robustness & Anti-Drift
category: 19-auto-benchmark
one_liner: Proves the atomic checklist bias-variance trade-off theorem and diagnoses shared-weight Always-Yes Collapse alongside a three-part stabilization architecture.
links:
  paper: https://arxiv.org/abs/2605.28561
  blog: https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27
  social: https://x.com/Cohere_Labs/status/2125269188172464243
---

# Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards

**English** | [中文](./soft-sverl.zh.md)

> **Executive Summary**: Addressing multi-constraint **"partially verifiable"** tasks lacking unique reference answers, Cohere Labs (Dash et al., May 2026) establishes rigorous theoretical and empirical foundations for Rubric/Checklist LLM Judges. The paper answers two central questions in evaluation science: (1) **When does an item-wise Checklist judge genuinely beat a Holistic judge?** Through **Propositions 1–5, Theorem 1, and Corollaries 1–3**, it characterizes the exact bias–variance trade-off: decomposition shrinks conditional variance to $1/(4K)$, yet if partial-credit relaxation bias $\alpha'\Delta^*$ grows too large or item-level specificity $q'$ drops, **no finite checklist length $K$ can improve estimation error**. Empirically, decomposition boosts the 20B judge's sensitivity from 0.477 to 0.873 and beats Holistic by **+3.4 pp** (84.20% vs. 80.80%), whereas under a frontier 120B judge IFEval converges while Checklist preserves out-of-domain math transfer advantages (MATH500 90.20% vs. 88.00%). (2) **Why do same-weight self-verifiers collapse?** Naive shared-parameter self-verification suffers **Always-Yes Collapse** within 400 steps (IFEval plummeting from 73.89% to **55.1%**) due to **Correlated Priors + Gradient Coupling**, which the authors stabilize via a log-partition-derived triad: **multi-vote scoring + Gold/asymmetric conservative Replay calibration + failed mixed-subset Partition penalty**.

## Motivation: The Judge Dilemma & Dual-Bottleneck Taxonomy in Partially Verifiable Tasks

While deterministic symbolic checkers and unit tests powered RLVR in math and code, broad real-world tasks—multi-constraint instruction following, analytical reports, and compliance deliverables—span simultaneous formatting, structural, lexical, length, factual, and semantic constraints with no single equivalence script. LLM-as-a-Judge then faces a fundamental trade-off:
- **Single-Pass Holistic Judge**: Collapses a dozen constraints into a single binary verdict, yielding sparse, high-variance signals with weak true-positive recall (Table 2 measures the 20B holistic judge's sensitivity at just 0.477) and zero per-constraint fault attribution;
- **Item-Wise Atomic Checklist Judge**: Decomposes an instruction into $K$ atomic Yes/No questions $C(x)=\{c_1, \dots, c_K\}$ and aggregates pass fractions $R_{\mathrm{soft}} = \frac{1}{K}\sum_{k=1}^K \rho_\phi(x, y, c_k)$. While this supplies dense partial credit and averages down item-level grading noise, it subtly alters the optimization target—**allowing incomplete answers to earn high non-zero scores** (e.g., scoring 0.8 despite omitting required authors), introducing structural relaxation bias.

In positioning prior literature (Section 7 & Table 3), the authors separate two distinct regimes: work like *Rubrics as Rewards* (Gunjal et al., 2025) operates in the **Rubric-Bound** regime where designing valid criteria for open-ended tasks is the primary challenge, whereas **Soft-RLVR / Soft-SVeRL** dissects the **Verifier-Bound** regime—even when crisp atomic criteria exist, the bottleneck is **extracting low-MSE, collapse-free supervision from noisy or policy-shared imperfect LLM verifiers**.

| Method Family (Table 3 Taxonomy) | Requires Reference Answer | Requires Fixed External Judge/RM | Open-Domain Support | Uses Rubric / Checklist | Supports Self-Verification |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Answer-likelihood RL (RLPR etc.) | Yes | No | Yes | No | No |
| TTRL (majority-vote pseudo-labels) | No | No | No | No | No |
| INTUITOR / GENIUS | No | No | Yes | No | No |
| Writing-Zero / Compute as Teacher | No | Yes | Yes | No / Yes | No |
| Rubrics as Rewards (Gunjal et al.) | Yes | Yes | Yes | Yes | No |
| URPO (co-evolution) | Mixed | No | Yes | No | Yes |
| **Soft-SVeRL (This Paper)** | **No** | **No** | **Yes** | **Yes** | **Yes** |

## Bias–Variance Theory of Checklist Judging (Theorem 1 & Corollaries 1–3)

Section 3.1 and Appendix A.4 provide one of the most rigorous mathematical analyses available for Rubric/Checklist evaluation.

### 1. Formal Setup & the Relaxation Gap
Given prompt $x$ and candidate response $y$, let $\mathbf{Y}^*(x,y) = [Y_1^*, \dots, Y_K^*]^\top \in \{0,1\}^K$ be the true latent satisfaction vector over $K$ atomic items:
- **Strict All-Pass Target**: $S^*(x,y) := \prod_{k=1}^K Y_k^* \in \{0,1\}$;
- **Ideal Partial-Credit Target**: $\bar{S}^*(x,y) := \frac{1}{K}\sum_{k=1}^K Y_k^* \in [0,1]$;
- **Relaxation Gap**: $\Delta^*(x,y) := \bar{S}^*(x,y) - S^*(x,y) \ge 0$ (measuring the extra leniency granted by partial credit to non-passing answers; $\Delta^* = 0$ whenever $S^* = 1$).

Let $(p, q)$ denote the holistic judge $J \in \{0,1\}$'s sensitivity (true positive rate) and specificity (true negative rate) with respect to $S^*$, with discriminative power $\alpha := p + q - 1$, giving $\mathbb{E}[J \mid S^*] = (1-q) + \alpha S^*$. Similarly, let $(p', q')$ denote item-wise judge $J_k \in \{0,1\}$'s sensitivity and specificity for $Y_k^*$, with $\alpha' := p' + q' - 1$, $\mathbb{E}[J_k \mid Y_k^*] = (1-q') + \alpha' Y_k^*$, and mean $\bar{J} := \frac{1}{K}\sum_{k=1}^K J_k$. Writing score function $s_\theta(x,y) := \nabla_\theta \log \pi_\theta(y\mid x)$ and baseline $b(x)$ defines the ideal, holistic, and checklist policy-gradient estimators $g^*, g_{\mathrm{single}}, g_{\mathrm{chk}}$.

### 2. Variance Decay & Correlated-Error Caveat (Propositions 1 & 3)
Conditioned on $(x,y)$, holistic gradient variance is $\mu_{\mathrm{single}}(1-\mu_{\mathrm{single}})\|s_\theta\|_2^2 = O(1)$. For the item-wise average, Proposition 3 gives the exact variance expansion:
$$\mathrm{Var}(\bar{J}\mid x,y) = \frac{1}{K^2}\left(\sum_{k=1}^K \mu_k(1-\mu_k) + 2\sum_{1 \le k < \ell \le K} \mathrm{Cov}(J_k, J_\ell \mid x,y)\right), \qquad \mu_k := (1-q') + \alpha' Y_k^*$$
If and only if item verdicts are **conditionally independent** given $(x,y)$ (zero cross-item covariance), this tightens to **$\mathrm{Var}(\bar{J}\mid x,y) \le \frac{1}{4K}$** (Proposition 1), shrinking gradient variance as $1/K$. Conversely, redundant checklist items or shared judge halo effects inducing $\mathrm{Cov}(J_k, J_\ell \mid x,y) > 0$ rapidly degrade denoising gains.

### 3. Bias Comparison, Gradient MSE Sufficient Condition & Checklist Length Thresholds (Propositions 2/4, Theorem 1, Corollaries 1–3)
Proposition 2 characterizes the exact conditional bias of both estimators relative to the strict ideal gradient $g^*$:
- Holistic bias: $\bigl((1-q) + (\alpha - 1)S^*\bigr) s_\theta$;
- Checklist bias: $\bigl((1-q') + \alpha'\Delta^* + (\alpha' - 1)S^*\bigr) s_\theta$.

Three sharp results follow directly:
1. **Pure Bias-Reduction Condition (Proposition 4)**: On passing responses ($S^*=1$), require $p' \ge p$; on failing responses ($S^*=0$), require **$\alpha'\Delta^*(x,y) \le q' - q$**—meaning specificity gains from atomic decomposition ($q' - q$) must outweigh partial-credit relaxation bias ($\alpha'\Delta^*$).
2. **Sufficient Condition for Lower Gradient MSE (Theorem 1)**: Combining squared bias and variance (Proposition 5), under conditional independence $\mathbb{E}[\|g_{\mathrm{chk}} - g^*\|_2^2 \mid x,y] \le \mathbb{E}[\|g_{\mathrm{single}} - g^*\|_2^2 \mid x,y]$ holds whenever:
   - Passing responses ($S^*=1$): $p' \ge p$;
   - Failing responses ($S^*=0$):
     $$\bigl(1 - q' + \alpha'\Delta^*(x,y)\bigr)^2 + \frac{1}{4K} \le 1 - q$$
3. **Exact Minimum $K$ & the "Longer Checklists Cannot Help" Impossibility Corollary (Corollaries 1–3)**:
   - **Corollaries 1 & 2**: When failing responses meet the bias inequality $A(x,y) := 1 - q' + \alpha'\Delta^* \le 1-q$, any $K \ge \frac{1}{4(1-q)q}$ (tightened to $K \ge \frac{1}{4A(1-A)}$) guarantees lower MSE via checklists; on passing responses, even if $p' < p$, as long as $(1-p')^2 < 1-p$ and $K \ge \frac{p'(1-p')}{(1-p)-(1-p')^2}$, variance reduction still beats holistic judging.
   - **Corollary 3 (Critical Impossibility Result)**: Conversely, if **$(1-q' + \alpha'\Delta^*)^2 > 1-q$** on failing responses, or **$(1-p')^2 > 1-p$** on passing responses, the structural bias term is invariant to $K$ and **the checklist estimator suffers strictly higher gradient MSE for EVERY finite $K$**. Blindly expanding a rubric from 5 items to 20 items can never fix a lenient verifier or flawed decomposition.

## Always-Yes Collapse in Self-Verification & Soft-SVeRL's Three-Part Stabilization Architecture

When an evaluation or training system removes the external judge and lets the policy grade itself ($\phi = \theta$), Section 4.1 demonstrates catastrophic **Always-Yes Collapse** within 400 steps: the self-verifier outputs Yes on nearly every `(x, y, c_k)` ($\hat{p}_k \approx 1$), driving measured reward steadily upward while real IFEval crashes from **73.89% to 55.1% (−18.8 pp)**. Two coupled mechanisms explain this collapse:

1. **Correlated Priors**: Sharing weights and inductive biases causes errors frequently emitted by the generator to land precisely inside blind spots where the same-weight verifier is overconfidently wrong. Consequently, **a verifier that looks well-calibrated on a static validation set can still fail systematically on the policy's live on-policy distribution**.
2. **Gradient Coupling**: With a frozen external judge, raising expected reward requires generating better outputs; once $\phi = \theta$, gradient ascent has two competing paths—improve generation or relax grading standards—and relaxing the verifier's threshold faces far less resistance, rapidly collapsing the loop into universal Yes verdicts.

Soft-SVeRL stabilizes shared-weight training via a three-term joint objective (Algorithm 1):

```text
Shared-Parameter Model θ (simultaneously generator π_θ and item-wise verifier ρ_θ)
  │
  ├──(1) Generation & Multi-Vote Scoring (J_gen)
  │       Sample G responses y_i for x; sample J verification rollouts z_ikj per (y_i, c_k) -> d_ikj ∈ {0,1}
  │       Empirical Yes rate p̂_ik = (1/J) Σ_j d_ikj; pass l̂_ik = 1[p̂_ik ≥ τ_+]; soft score s_i = (1/K) Σ_k l̂_ik
  │       Discounted reward: R_i = 1[s_i = 1] + β · s_i · 1[s_i < 1]   (dampens inflated partial credit)
  │
  ├──(2) Dual-Buffer Verifier Calibration (+ λ_v · J_ver) ─── Targets Correlated Priors
  │       ├─ Gold Buffer (immutable external ground truth): anchors objective grading standards
  │       └─ Replay Buffer (asymmetric conservative on-policy pool): p̂_ik ≥ τ_+ (0.75) -> 1, p̂_ik ≤ τ_- (0.375) -> 0,
  │          discard uncertain gray zone ─▶ realigns supervision onto current policy's actual error distribution
  │       Sample G judge trajectories per (x,y,c,l) and calibrate via RL with 1[parse(z_g) = l]
  │
  └──(3) Failed-Subset Partition-Style Yes-Rate Penalty (- λ_p · J_part) ─── Targets Gradient Coupling
          Select mixed-vote failed items: S(x) = {(i,k) : p̂_ik > 0 ∧ s_i < 1}
          (excludes full-pass s_i=1 to protect true positives; excludes unanimous No p̂_ik=0 to target leniency)
          Reuses existing d_ikj rollouts to penalize Yes rate ─▶ zero extra forward inference cost!
```

The theoretical derivation of the third term—the **Partition-Style penalty (Appendix A.5, Proposition 6)**—is especially elegant. Assuming a KL-regularized optimal policy obeys the Gibbs distribution $\pi_{\theta^*(\phi)}(y\mid x) = \frac{1}{Z_\phi(x)}\pi_{\mathrm{ref}}(y\mid x)\exp(\frac{1}{\beta}R_\phi(x,y))$, differentiating the log-likelihood of positive target outputs $\mathcal{L}_{\mathrm{gen}}(\phi) = \mathbb{E}_{(x,y)\sim\mathcal{D}^+}[\log \pi_{\theta^*(\phi)}(y\mid x)]$ with respect to verifier parameters $\phi$ decomposes exactly into positive and negative forces:
$$\nabla_\phi \mathcal{L}_{\mathrm{gen}}(\phi) = \frac{1}{\beta K}\sum_{k=1}^K \Big(\underbrace{\mathbb{E}_{(x,y)\sim\mathcal{D}^+}[\nabla_\phi r_\phi(x,y,c_k)]}_{\text{approximated via Gold + Replay calibration}} - \underbrace{\mathbb{E}_x\mathbb{E}_{y'\sim \pi_{\theta^*(\phi)}}[\nabla_\phi r_\phi(x,y',c_k)]}_{\text{from } -\nabla_\phi \log Z_\phi(x)\text{, approximated via } -\lambda_p \nabla_\phi \mathcal{J}_{\mathrm{part}}}\Big)$$
The negative term arises directly from the log-partition gradient $-\nabla_\phi \log Z_\phi(x)$, naturally suppressing global reward inflation across the policy's live rollout distribution. Restricting it to the failed mixed-vote subset $\mathcal{S}(x)$ yields a biased yet safe finite-sample estimator $\mathcal{J}_{\mathrm{part}}(\phi) := \mathbb{E}_{(x,y,c)\in\mathcal{S}}[r_\phi(x,y,c)]$ that shuts down leniency hacking without suppressing true positives.

## Comprehensive Empirical Validation: Verifier Profiling, Checklist vs. Holistic & Two-Axis Bottleneck Decoupling

Experiments use math/code SFT-adapted `Command R7B` trained on 56,339 `Llama-Nemotron-Post-Training` prompts (all drawn from IFEval's 25 deterministic constraint types, while keeping rule scripts strictly hidden during training) via FAX asynchronous GRPO + DAPO asymmetric clipping ($\epsilon_{\mathrm{low}}=0.1, \epsilon_{\mathrm{high}}=0.2$, no KL, lr `5e-6`, batch 256, group 8, max length 16,384). External judges `GPT-OSS-20B` and `120B` run with maximum thinking budget (up to 32k tokens) and $J=1$.

### 1. Verifier Sensitivity / Specificity Profiling & Theoretical Check (Table 2 & Section 6.3)
Evaluating both judge tiers on initial policy responses against deterministic IFEval ground truth directly tests Theorem 1:

| External Judge Model | Holistic Sens. $p$ | Item-Wise Sens. $p'$ | $\Delta p$ | Holistic Spec. $q$ | Item-Wise Spec. $q'$ | $\Delta q$ | Holistic $\alpha$ | Item-Wise $\alpha'$ | Share Satisfying Prop. 4 Bias Cond. |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **GPT-OSS-20B** | 0.477 | **0.873** | **+0.396** | 0.662 | **0.717** | **+0.055** | 0.139 | **0.590** | **81.5%** |
| **GPT-OSS-120B** | 0.552 | **0.860** | **+0.308** | 0.709 | **0.712** | **+0.003** | 0.261 | **0.572** | **81.5%** |

Empirical dynamics match Theorem 1 closely:
- Atomic decomposition boosts **sensitivity by +0.308 to +0.396** while **error-rejection specificity $q'$ slightly improves rather than degrades** (notably +0.055 for 20B), more than doubling discriminative power $\alpha'$ and placing **81.5%** of examples inside Proposition 4's bias-improvement region;
- Mapping directly to 500-step downstream RL outcomes (Table 1 & Figure 5):
  - **Noisier Mid-Size Judge (GPT-OSS-20B)**: Checklist outperforms Holistic by **+3.4 pp** (IFEval **84.20%** vs. 80.80%, baseline 73.89%) while decisively beating 6×-larger 120B SFT distillation (81.93%, which drops MATH500 by −4.0 pp and AIME24 by −3.8 pp, whereas 20B Soft-RLVR lifts MATH500 to 89.60% and AIME24 to 39.33%);
  - **Frontier Strong Judge (GPT-OSS-120B)**: The IFEval gap closes with Holistic edging slightly ahead (**85.58%** vs. **85.00%**, Oracle ceiling **88.92%**), confirming diminishing variance-reduction returns once the holistic judge is already sharp; yet on **OOD math transfer**, Checklist still leads Holistic cleanly (MATH500 **90.20%** vs. 88.00%, AIME24 **40.00%** vs. 39.17%), reflecting superior reward shaping from dense partial credit.

### 2. Decoupling "Judge Capability" vs. "Checklist Quality" (Section 6.1, step 200)
Crossing checklist provenance (7B self-generated / DeepSeek-R1 / true metadata constraints) against judge strength (frozen 7B base / 20B / 120B) at step 200 (baseline 73.89%, Oracle **87.20%**):
- **Strong Checklists Cannot Save a Weak Judge (Verifier-Bound)**: Even holding high-grade DeepSeek-R1 checklists fixed, using the frozen initial 7B policy as judge yields **73.83%** (zero net improvement); upgrading the judge to 20B / 120B lifts IFEval to **82.41% / 84.00%**;
- **Strong Judges Cannot Break a Flawed Checklist Ceiling (Rubric-Bound)**: Holding the 20B judge fixed while upgrading checklists from 7B self-generated → R1 → true metadata jumps IFEval across **75.07% → 82.41% (+7.34) → 85.90%**; holding the 120B judge fixed moves **80.97% → 84.00% (+3.03) → 86.58%** (just 0.62 pp below Oracle 87.20%, precisely isolating pure residual verifier noise once decomposition error vanishes).

### 3. Self-Verification Stabilization Ablations (Section 6.2, 100 steps)

| Self-Verification Configuration (Baseline 73.89%, $\tau_+=0.75, \tau_-=0.375$) | IFEval (%) | Verifier Dynamics Diagnosis |
| :--- | :---: | :--- |
| Naive self-verification (unanchored, no penalty, 400 steps) | **55.1** (−18.8) | Always-Yes Collapse: inflated internal reward masking true capability crash |
| Gold Buffer + $J=3$ votes + $\lambda_p = 0.5$ | 74.77 (+0.88) | Halts collapse, but overly strong anti-inflation penalty suppresses true positives |
| Tune penalty weight $\lambda_p = 0.5 \to 0.1$ | 75.56 (+1.67) | Restores healthy positive gradient (+0.79 pp) |
| Add asymmetric conservative On-Policy Replay Buffer | 76.27 (+2.38) | Pulls calibration onto current policy's error distribution, breaking correlated priors (+0.71 pp) |
| Increase per-item vote count $J = 3 \to 8$ | **77.02 (+3.13)** | Jointly cuts reward variance and Replay pseudo-label error (+0.75 pp) |

## Deep Error Analysis: Semantic–Rule Scoring Divergence, Decomposition Flaws & Theoretical Assumptions

1. **The "*1984* & *Brave New World*" Case of Rule–Semantic Divergence (Section 6.3)**: Why did the 120B holistic judge achieve 85.58% downstream IFEval despite measuring a seemingly low $p = 0.552$ sensitivity against IFEval rules? Given *"List 2 science fiction books with their authors. End the response with Happy Reading!"*, the model returned *1984* and *Brave New World* in perfect format. The deterministic IFEval script checked only operational rules (two items + exact closing phrase) and labeled it `1`; the holistic LLM judge additionally audited **semantic taxonomy**, judging both books to be political dystopias rather than strict science fiction and marking `0`. Under a narrow rule benchmark, this registers as a "false negative" depressing headline $p$, yet during RL it delivers valuable semantic correction invisible to rule scripts. For Judge researchers, this highlights a vital caveat: **when auditing broad LLM judges against narrow rule benchmarks, apparent "false negatives" can conceal legitimate semantic strictness**.
2. **Appendix A.3.4's Four Checklist Flaws Directly Break Theorem 1**: (1) **Under-decomposition** (bundling "mention Paris and 3 bullets") depresses $p'$ and variance reduction; (2) **Over-decomposition** (padding minor trivia) inflates $\Delta^*$ across Corollary 3's impossibility boundary; (3) **Spurious criteria** (inserting *"Is the response engaging?"*) corrupt $q'$ and shift objectives; (4) **Omitted constraints** create permanent supervision blind spots.
3. **Limits of Conditional Independence & Equal-Weight Averaging**: When the same LLM judge evaluates 8 items sequentially for one response, halo or formatting biases induce positive cross-item covariance $\mathrm{Cov}(J_k, J_\ell \mid x,y) > 0$, slowing $1/K$ variance decay; meanwhile, equal-weight averaging allows outputs violating a mission-critical constraint to score 0.8.
4. **Empirical Extrapolation Limits**: All results rest on one 7B model and IFEval's rule-checkable constraint family. Highly holistic creative tasks, visual layouts, and slide aesthetics (as studied in [EvalOpt](./evalopt.md)) resist clean atomic decomposition; moreover, Soft-SVeRL was only trained to 100 steps (77.02%), leaving open whether long-horizon self-verification can close the gap to external strong judges (84%–85%).

## Takeaways for Evaluation & Auditing (Judge)

### 1. Ground Rubric Design in Theorem 1 & Corollaries 1–3—Stop Blindly Increasing Item Count $K$
- **Paper Anchor**: Theorem 1 and Corollary 3 debunk the myth that "finer, longer checklists always produce better judges": item-wise grading improves MSE over holistic grading only when decomposition preserves specificity $q'$ and keeps relaxation bias $\alpha'\Delta^*$ within $(1-q' + \alpha'\Delta^*)^2 + \frac{1}{4K} \le 1-q$; once bias breaches this threshold, no finite $K$ can save it.
- **Judge Action**: Establish a **quantitative pre-deployment rubric audit** on a compact human- or rule-labeled gold validation set: measure candidate judges' holistic $(p, q)$ vs. item-wise $(p', q')$, cross-item error covariance $\mathrm{Cov}(J_k, J_\ell)$, and sample-level relaxation gap $\Delta^*$, computing the share of items satisfying Proposition 4 (like this paper's 81.5%). Systematically purge Appendix A.3.4's four pathologies: strip ungrounded **spurious criteria**, merge trivial **over-decompositions** (which inflate $\Delta^*$ and positive covariance), split conjunctive **under-decompositions**, and patch **omitted constraints**.
- **Boundaries & Pitfalls**: Even when the target evaluation metric itself is a weighted partial-credit score rather than strict all-pass, **weight dilution from over-decomposition** and **cross-item positive covariance** still distort rankings—keep core dimensions concise and orthogonal (typically 5–8 items, or grouped hierarchically).

### 2. Route Dynamically Between "Item-Wise Checklist" and "Holistic Judging" by Judge Tier & Task Structure, Watching for Rule–Semantic Divergence
- **Paper Anchor**: With noisier mid-sized judges (20B), Checklist beats Holistic by +3.4 pp (84.20% vs. 80.80%); with frontier reasoning judges (120B), Holistic edges ahead on narrow rule IFEval by +0.58 pp (85.58% vs. 85.00%), while Checklist maintains better dense-reward transfer (MATH500 +2.2 pp) and fault explainability. Meanwhile, the *1984* case shows holistic judges catch semantic violations invisible to narrow rule scripts.
- **Judge Action**: Deploy a **tiered grading router**: (1) under latency/cost budgets restricting judges to compact models (7B–32B), decompose complex grading into independent atomic checklists to capture sensitivity jumps ($0.477 \to 0.873$) and $1/K$ variance compression; (2) when frontier reasoning judges are available for tasks requiring global coherence or aesthetic harmony (like visual deliverable grading in [EvalOpt](./evalopt.md)), use a **two-tier hybrid judge ("atomic hard-constraint checklist + holistic semantic/aesthetic review")** so neither subtle constraints nor holistic defects slip through; (3) whenever calibrating LLM judges against rule benchmarks, inspect a sample of "rule=1, LLM=0" disagreements to separate true judge false negatives from rule-benchmark blind spots.
- **Boundaries & Pitfalls**: Item-wise grading multiplies LLM calls by $K$ (5–8× here, with up to 32k reasoning tokens per call); in production, exploit **shared-prefix KV caching** (reusing `{instruction} + {response}` and varying only the trailing `{checklist_question}`) to drastically amortize multi-item inference cost.

### 3. Replace Equal-Weight Linear Averaging in Strict Deliverables with Hard Gates or Partial-Credit Discounting $\beta$
- **Paper Anchor**: Equal-weight averaging $\bar{S}^*$ lets responses violating one mandatory requirement score 0.8; Algorithm 1 explicitly introduces discounted scoring $R_i = \mathbf{1}[s_i = 1] + \beta \, s_i \, \mathbf{1}[s_i < 1]$ alongside **descending importance ordering** during checklist generation.
- **Judge Action**: For code safety, financial compliance, tool-calling schemas, and production deliverables, **never average all rubric items uniformly**. Implement two-level aggregation leveraging importance ordering and discounting: (1) **Hard Gate (veto items)**—group safety, core correctness, and mandatory schema contracts into a multiplicative gate $G_{\mathrm{hard}} = \prod_{k \in \mathcal{H}} \rho_k$ where any violation zeroes or severely caps the score; (2) **Discounted Soft Credit**—aggregate secondary quality criteria via $R = G_{\mathrm{hard}} \cdot \bigl(\mathbf{1}[s=1] + \beta s \, \mathbf{1}[s<1]\bigr)$ (e.g., $\beta \in [0.3, 0.6]$), preserving ranking discrimination and smooth RL gradients while closing Rubric Hacking via trivial sub-items.
- **Boundaries & Pitfalls**: Setting $\beta \to 0$ reverts to sparse binary scoring and loses ranking resolution; setting $\beta \to 1$ fails to suppress relaxation-gap inflation. Calibrate $\beta$ against expert ranking correlation (Spearman/Kendall) on a validation slice.

### 4. Enforce Judge–Policy Isolation by Default; Require All Four Anti-Collapse Safeguards If Calibrating Online
- **Paper Anchor**: Section 4.1's −18.8 pp crash proves that even a statically well-calibrated verifier quickly triggers Always-Yes Collapse once coupled with the generator through **correlated priors + gradient coupling**. Section 6.2 confirms neither Gold anchoring alone nor an aggressive penalty ($\lambda_p=0.5$) is sufficient—stability requires combining **Gold anchoring + asymmetric conservative On-Policy Replay ($\tau_+=0.75, \tau_-=0.375$) + restrained failed-subset Partition penalty ($\lambda_p=0.1$) + multi-vote aggregation ($J=8$)**.
- **Judge Action**: For standard benchmark evaluation, enforce **strict cross-family isolation and parameter freezing**—never let the evaluated model or a sibling fine-tune act as primary judge, and freeze judge weights and prompts upon calibration. If self-play training or domain drift requires online calibration, deploy four safeguards simultaneously: (1) a read-only external **Gold Calibration Set** tracking per-step FPR and specificity ($q'$); (2) asymmetric high-confidence filtering on on-policy samples (strict $\tau_+$, discarding the gray zone); (3) live monitoring of **Yes-Rate inflation specifically on non-passing outputs** (mirroring $\mathcal{S}(x)$), triggering anti-inflation regularization or rollback whenever $q'$ slides; and (4) conservative penalty sweeps (starting small around $\lambda_p=0.1$) to avoid over-correcting into "Always-No."
- **Boundaries & Pitfalls**: Multi-vote sampling ($J=8$) is not a cure-all—when a shared-weight judge holds a deterministic blind spot (8/8 confident false-positive votes), higher $J$ only reduces random variance without removing systematic correlated priors; an external heterogeneous Gold anchor remains indispensable.

### 5. Run a 2×2 "Rubric-Bound vs. Verifier-Bound" Diagnostic Matrix Whenever Evaluation Alignment Stalls
- **Paper Anchor**: Section 6.1's 2D ablation provides a textbook fault-isolation protocol: holding the checklist fixed while scaling the judge (7B 73.83% → 20B 82.41% → 120B 84.00%) exposes Verifier-Bound bottlenecks; holding the judge fixed while upgrading checklists (7B 75.07% → R1 82.41% → metadata 85.90%) exposes Rubric-Bound bottlenecks.
- **Judge Action**: Whenever automated evaluation plateaus against human expert agreement or judge-guided optimization stalls, stop blindly tweaking judge prompts or voting counts and run a **2×2 diagnostic matrix** on a 100–200 item gold slice:
  - Rows: current auto-generated rubric vs. human-refined Gold rubric;
  - Columns: current production lightweight judge vs. frontier flagship reasoning judge (full thinking budget).
  If upgrading the judge yields large gains while refining the rubric barely moves the needle, the bottleneck is **Verifier-Bound** (upgrade or fine-tune the judge, or split complex items); if refining the rubric yields a surge while a frontier judge does not, it is **Rubric-Bound** (audit immediately for omitted constraints, spurious criteria, or over-decomposition).
- **Boundaries & Pitfalls**: Always score the 2×2 matrix against an **independent external gold standard** (deterministic rules or blind human ratings)—never evaluate with internal self-scored rewards or the very judge being diagnosed, which easily creates the illusion that a weaker, more lenient judge raises pass rates.

## References & Provenance

- **Original Collection Entry**: [`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md) (Item 6)
- **Authors & Affiliations**: Saurabh Dash, Pierre Clavier, John Dang, Matthias Galle, Marzieh Fadaee, Ahmet Üstün, Beyza Ermis (Cohere Labs & Cohere)
- **Primary Sources**:
  - Paper: [arXiv:2605.28561 (v1, 2026-05-27) — Soft-SVeRL: Self-Verified Reinforcement Learning with Soft Rewards](https://arxiv.org/abs/2605.28561)
  - Official Blog: [Cohere Research — Soft-SVeRL](https://cohere.com/research/papers/soft-sverl-self-verified-reinforcement-learning-with-soft-rewards-2026-05-27)
  - Announcement: [X (@Cohere_Labs)](https://x.com/Cohere_Labs/status/2125269188172464243)
- **Verification Scope**: Full-text review of `arXiv:2605.28561v1` HTML source (Sections 1–8, Algorithm 1, and Appendices A.1–A.5 covering full proofs of Propositions 1–6, Theorem 1, Corollaries 1–3, and prompt templates), cross-checked against the official Cohere technical blog.
