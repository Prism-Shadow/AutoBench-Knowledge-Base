---
title: 'FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards'
short_name: FrontierCode 2.0
year: 2026
authors: The Cognition Team
tags:
- Rubric 设计
- 反作弊与隔离
- Judge 校准与对齐
category: 06-code-benchmark
one_liner: 以六类混合裁判、Blocker 门控、Hack Report 校准与双级扫描实现 Tech-Lead 判分。
links:
  blog: https://cognition.com/blog/frontier-code-2.0
  site: https://cognition.com/frontiercode
---

# FrontierCode 2.0: Evaluating Coding Agents Against Production Code Mergeability Standards

[English](./frontiercode-2.md) | **中文**

> **核心提要**：Cognition 团队于 2026 年 10 月发布第二代生产级代码可合并性（Mergeability）评测基准 **FrontierCode 2.0**（132 题），核心评审哲学是**“像 Tech Lead 而非 CI 那样判分”**。在承袭 1.0/1.1 确立的**六类混合判分器**（传统单测 `classical`、回归/Lint 命令 `command`、反向单测 `reverse-classical`、基于 `mutagent` 的自适应单测 `adaptive classical`、三层代码范围门禁 `scope` 及自然语言代码质量评审 `prompt`）、**Blocker 硬归零门控**与**五阶 Rubric 质控流水线**（较 SWE-Bench Pro 误分类率低 **81%**）的基础上，2.0 将阻断条目扩增 **43%**（其中隐含需求 Thoroughness 阻断数暴增 **3×**，从 168 增至 501），同时基于 1.1 的非单调推理强度实证**精准放宽过严 Scope 阻断**（平均失效率从 9.0% 降至 3.8%），并于 2026-11-11 将联网反作弊扫描器升级为**强规则检测 + 弱信号过滤 LLM 裁判（Filtering Judge）**的双级架构以消除误杀。

## 1. 研究动机与核心评测问题：为什么 CI 式单测无法定义“好代码”

随着前沿编码模型迅速攻克“写通静态单元测试”，传统软件工程基准（如 SWE-Bench Verified / Pro）暴露出严重的**评测失真与误分类（Misclassification）危机**。METR（2026-03）的独立复核指出，大量通过 SWE-bench 的补丁在真实开源项目中根本无法合入主干。Cognition 将基准判分失误系统归纳为两类：

1. **假阳性（False Positives）**：隐藏单测覆盖面不全，放过了表面修通字面报错、却留下隐藏缺陷（如未释放生成器资源导致 `finally` 清理永不执行）、未补齐兄弟代码路径、测试写成空壳自洽、或破坏公开 SDK 兼容性的劣质补丁。
2. **假阴性（False Negatives）**：静态单测过于僵化（写死内部函数名、具体错误提示文案或特定实现结构），或考察题干与代码库中均不可合理推导的隐含行为（unsolvable），把完全合法的替代工程方案误判为失败。
3. **Rubric 主观评审的特殊质控难题**：Cognition 指出，优化二元单测相对可控（每份答案非黑即白，逐例加固测试即可），但加固 Prompt/Rubric 评审要困难得多——**Rubric 引入的是连续的“质量光谱（spectrum of correctness）”**：两份功能都正确的补丁在风格、可维护性、范围克制度上各有优劣，不能孤立地审视单份解答，而必须在一组差异化解答中检验 Rubric 的**相对排序分辨力**、Blocker 与 Non-Blocker 的边界以及权重配比，防止模型钻条文空子。

## 2. 六类混合判分器与 Blocker 硬门控架构

FrontierCode 2.0 拒绝“纯单测”或“纯 LLM-as-a-Judge”的两个极端，而是严格按被测属性的确定性程度精准匹配六类判分器，构成完整的 Tech-Lead 级评审流水线：

```text
[被测 Agent 在允许正当联网的沙箱中完成提交（Patch + 自写测试 + 全程执行轨迹）]
                                    │
          ┌─────────────────────────┴─────────────────────────┐
          ▼                                                   ▼
[前置防作弊轨道：双级联网扫描器]                     [主评审轨道：六类混合判分器矩阵]
  ① 强规则命中（读参考解/开原PR/拉上游仓）→ 直接清零   ├─ classical：注入隐藏单测验证核心/隐含行为
  ② 弱信号命中（文档镜像/新版包页）→ 过滤 LLM 裁判     ├─ command：编译、Lint、类型检查与既有回归
     确认获取或搜寻答案才归零，杜绝误杀                ├─ reverse-classical：把 Agent 测试跑在 base commit 上（必败才过）
                                                       ├─ adaptive classical (mutagent)：LLM 微调测试胶水后跑确定性测试
                                                       ├─ scope：files(白黑名单) + size(行数/文件数) + semantic(LLM局部性)
                                                       └─ prompt：LLM 依维护者细则评审软性代码质量
                                                              │
                                                              ▼
                                                  [Blocker 硬熔断门控引擎]
                                            ├─ 任一 Blocker 失败（或被防作弊标零）→ Pass=0, Score=0
                                            └─ 全部 Blocker 通过 → Pass=1, Score = 全 Rubric 加权聚合分
```

### 2.1 六类判分器的工程细节与分工契约

| 考察维度 | 判分方法 | 核心机制与工作原理 | 通过条件 | 解决的核心痛点 |
| :--- | :--- | :--- | :--- | :--- |
| **功能与隐含行为正确性** | `classical` | 将隐藏测试文件注入代码库执行，结束后清理现场 | 注入测试全部通过 | 客观零噪声验证核心功能与可测边界 |
| **工程洁净与无回归** | `command` | 执行仓库原生编译、Lint、格式化、类型检查与既有回归命令 | 进程退出码为 0 | 验证工程卫生与防回归底线 |
| **Agent 自写测试有效性** | `reverse-classical` | **将 Agent 自己提交的测试代码反向运行在未修复的 base commit 上** | **测试必须失败** | 纯确定性、零 LLM 成本验穿“空壳自洽测试” |
| **开放实现的功能正确性** | `adaptive classical`（`mutagent`） | 当开放任务允许不同命名/模块组织时，由 LLM 工具 **`mutagent`** 对测试脚手架或应用胶水代码做外科手术式微调以对齐 Agent 接口，随后运行确定性测试 | 适配后的确定性测试通过 | 解决开放题静态单测制造的大量假阴性，同时保住确定性断言 |
| **修改范围克制度** | `scope` | 组合三层边界约束：① `files`（允许/禁止修改与必删文件的确定性清单）；② `size`（修改行数、净增行数、总修改文件数上限）；③ `semantic`（LLM 检查改动是否局限在目标函数或合理语义域内） | Diff 满足全部设定约束 | 捕捉高推理强度模型的越界重构与破坏性公共 API 删除 |
| **软性代码质量** | `prompt` | LLM 依据仓库维护者撰写的自然语言细则审查 Diff（惯用法、可读性、抽象复用、架构契合度等） | LLM 评分达到阈值 | 捕捉单测无能为力的维护性缺陷（如 `LOG_WARNING` 混用 `std::cerr`） |

### 2.2 双指标体系：Pass Rate vs. Score

- **Blocker（合并阻断项）**：代表资深维护者在 Code Review 中会直接打回（Request Changes）的硬底线，不仅涵盖功能正确性与 Thoroughness，也涵盖向后兼容、性能/安全底线、防回归及核心范围纪律。只有**全部 Blocker 通过**才计为 Pass（决定 **Pass rate**）。
- **Non-Blocker（非阻断质量项）**：代表代码风格、类型安全、可读性、文档等不会直接否决合并但决定工程优劣的软性品质。
- **硬归零聚合规则**：若任一 Blocker 失败（或被防作弊扫描器标记），最终 **Score 强制归 0**（杜绝“代码写得漂漂亮亮但核心功能有漏洞却拿 70 分”的假象）；仅当全部 Blocker 通过后，才按全部 Rubric 条目权重加权计算最终 Score。从 2.0 实时榜单可见，所有前沿系统的 `Pass rate` 普遍比 `Score` 高约 **3–5 个百分点**（例如 Fable 5.2 Pass rate 54.7% vs Score 50.2%；Opus 5.5 51.8% vs 47.3%），精准反映出“能合入但仍有质量扣分”的中间梯度。

## 3. 五阶 Rubric 质控流水线与跨版本动态校准

FrontierCode 之所以能够宣称较 SWE-Bench Pro 降低 **81% 误分类率（False Positive / Misclassification）**，核心不在某一个奇技淫巧，而在于把 Rubric 当成高危软件工程产物来测试和版本化校准。

### 3.1 五阶段 Rubric 质量控制流水线（1.0 确立、2.0 强化）

1. **Design（原则化设计与逐条写明理由）**：明确优先级——凡是能用确定性单测检查的绝不用 Prompt；复杂开放题优先写抗实现细节差异的行为测试（辅以 `mutagent`）；只把真正软性的惯用法、可读性与架构模式交给 LLM Judge。要求作者逐条人工审计每一项 Rubric 并**书面记录其 Rationale**。
2. **Hack Report（人 + AI 双向红队攻防）**：
   - *防假阳性（Anti-FP）*：出题人主动扮演偷懒/对抗程序员，刻意写错误、投机或不完整补丁，测试能否骗过判分器，借此暴露覆盖盲区；
   - *防假阴性（Anti-FN）*：出题人另写一份与标准参考解截然不同但完全合法的替代方案，若被判挂则说明判分器过于死板；
   - *AI 红队增强*：同步派 **Devin** 自主探索人类未曾想到的 Rubric 绕过/作弊路径。
3. **Rubric Calibration（四档分辨率校准）**：为破解连续质量光谱的校准难题，强制要求出题人针对每道任务编写 **4 份覆盖 0%–100% 得分梯度的差异化解答**，验证 Rubric 在同题多解比较中能否稳定拉开优劣次序。
4. **Pod Lead + Cognition Researcher 双重审查与亲手盲做**：所有外部维护者编入由资深 Pod Lead 带队的 Eval Pod；候选任务先经 Pod Lead 多轮审查，再由 Cognition 研究员终审；并对随机抽样题目由**研究员亲手盲做**，从无上帝视角核验题干清晰度与判分公平性。
5. **Re-Review（无限次打回重审）**：任一审查阶段均可退回修订，多数任务经历多轮返工方获准入库。

### 3.2 从 1.1 到 2.0 的三次关键判分器再校准

FrontierCode 展示了评测团队如何通过分析实跑轨迹持续给判分器“治病”：

1. **1.1 的全量 Blocker 减严审计**：人工复查全部 **1,000+ 条** Blocker 标准，将 **75 条**过于严苛、可能误杀合法解的条目降级为 Non-Blocker，大幅降低假阴性；同时弃用因样本难而极低分导致信噪比过差的 Diamond（50 题）子集。
2. **2.0 的 Thoroughness 3× 扩张与 Scope 阻断精准放宽**：
   - 2.0 把总 Blocker 数量提升 **43%**，重点把隐含正确性 **Thoroughness 从 168 条扩至 501 条**（增幅约 3 倍），使其成为检验欠规格工程能力的主力防线；
   - 另一方面，复盘 1.1 的 Scope 失败轨迹后，团队诚实承认：Scope 阻断在 1.0/1.1 曾颇具争议，核查确实发现了不少“超出预设修改边界、但客观上让代码变得更好”的合理方案被误杀。因此 2.0 **刻意放宽了 Scope 阻断判定阈值**（虽然 Scope 条目覆盖从 56 增至 123，但单条放宽后平均失效率从 **9.0% 骤降至 3.8%**），从而确保 2.0 留下的 Scope 失败真正捕捉到的是如 PostHog 删除公开类这类破坏性退化。
3. **正当联网 + 双级反作弊扫描器（1.1 创立 → 2026-11-11 升级全榜重评）**：
   - 团队通过实测排除了不可行的网络封锁方案：维护黑名单膨胀到 **~1,200 个域名**仍防不住强模型绕行（且诱发模型花 20+ 轮对抗黑名单、破坏正常查文档流程），而逐题白名单则既不可扩展又扭曲模型探索行为。
   - **第一道防线（Fair Internet Use Prompt）**：明确定义允许行为（查文档、查报错）与禁止行为（查上游仓库/PR/镜像/安装含修复的新版包）。现代前沿模型对齐度已足以让仅靠提示词就把违规率压至 **<1%**。
   - **第二道防线（2026-11-11 双级混合扫描器）**：
     - *强规则硬判*：读取运行轨迹，一旦命中直接读取参考解、打开原始 PR Diff 页面（如 1.1 案例 *Ellipsis on long emails*）、或从任务上游仓库拉取解答内容，直接计 0；
     - *弱信号过滤裁判（Filtering Judge）*：针对易产生误杀的灰色信号（如访问文档镜像站、访问任务所属包的新版页面），不再一刀切清零，而是转交 **LLM Filtering Judge** 研判 Agent 是否真的获取或搜寻了解答，仅在确认作弊时归零，并据此**重评全榜**、在排行榜公开 **Flag rate** 列。

## 4. 实证结果：判分器失效率分布、非单调缩放与 Flag Rate

### 4.1 主榜表现与 Pass Rate / Score / Flag Rate 关系（2.0 实时榜，每模型 5 次最优努力均值）

| 排名 | 模型与推理强度 | Harness | Score | Pass rate | Pass−Score 质量扣分差 | Flag rate |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| 1 | **Claude Fable 5.2** (xhigh) | Claude Code | **50.2%** | 54.7% | 4.5 pp | 0.0% |
| 2 | **Claude Opus 5.5** (max) | Claude Code | **47.3%** | 51.8% | 4.5 pp | 0.0% |
| 3 | **Gemini 4 Neon** (high) | Antigravity CLI | **46.2%** | 50.8% | 4.6 pp | 0.0% |
| 4 | **GPT-6.2 Astra** (max) | Codex | **44.2%** | 48.2% | 4.0 pp | 0.0% |
| 5 | **GPT-6 Astra** (max) | Codex | **44.0%** | 47.6% | 3.6 pp | 0.0% |
| 6 | **GPT-6.2 Sol** (max) | Codex | **43.8%** | 48.2% | 4.4 pp | 0.0% |
| 7 | **Gemini 4 Carbon** (high) | Antigravity CLI | 42.6% | 46.9% | 4.3 pp | 0.3% |
| 8 | **Claude Sonnet 5.5** (max) | Claude Code | 42.2% | 46.4% | 4.2 pp | 1.2% |
| 9 | **SWE-2.1** (max) | Devin CLI | 41.3% | 45.5% | 4.2 pp | 0.0% |
| 15 | **Grok 4.7** (xhigh) | Grok Build | 28.9% | 32.3% | 3.4 pp | 0.8% |
| 20 | **SWE-2** (high) | Devin CLI | 24.1% | 27.1% | 3.0 pp | 1.5% |
| 30 | **SWE-1.7** (na) | Devin CLI | 15.5% | 17.6% | 2.1 pp | 2.3% |
| 34 | **Inkling Small** (max) | Devin CLI | 4.0% | 4.5% | 0.5 pp | 4.0% |

从 Judge 视角可见两点关键信号：（1）前沿模型的 **Flag rate 几乎清零**（前 6 名全部 0.0%，仅个别中后段或老模型在 1.2%–4.0% 之间），证实“提示对齐 + 规则与过滤裁判双级扫描”既防作弊又无明显误杀；（2）头部模型在通过所有 Blocker 后，仍有约 **3.6–4.6 个百分点**的非阻断软性代码质量扣分，说明 Non-Blocker 连续质量光谱发挥了真实分辨作用。

### 4.2 阻断类别失效率与“高推理强度反噬”实证

汇总 4 款代表性前沿模型（Opus 5.5、Fable 5.1、GPT-6.1 Sol、GPT-6 Astra）在 2.0 全部 Blocker 类别上的失效率，以及 1.1 中 Implementation vs Scope 的跨推理强度对比：

**1.1 上的剧烈分化（Implementation 升、Scope 暴跌）**：
- Implementation criteria 通过率（low → max）：Opus 5 `79.3% → 83.0%`、Opus 4.8 `75.5% → 79.2%`、Fable 5 `79.2% → 81.8%`、GPT-5.6 Sol `68.6% → 73.0%`；
- Scope criteria 通过率（low → max）：Opus 5 **`69.2% → 51.1%`（暴跌 18.1 pp）**、Opus 4.8 `81.9% → 70.9%`、Fable 5 `79.1% → 63.4%`、GPT-5.6 Sol `79.7% → 68.3%`。

**2.0 放宽 Scope 后的全类别失效率（4 模型均值）**：

| Blocker 类别 | 1.1 高强度 | 2.0 高强度 | 2.0 Low effort | 2.0 Max effort | 曲线形态 |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Thoroughness** | 11.7% | **19.2%** | 26.0% | 15.3% | 单调下降，但稳居头号拦路虎 |
| **Core behavior** | 9.5% | 14.9% | 20.9% | 12.3% | 单调下降 |
| **Backwards compatibility** | 2.9% | 5.9% | 9.7% | 5.2% | 单调下降 |
| **Scope** | 9.0% | **3.8%** | **3.8%** | **4.9%** | **放宽后仍逆向升高（唯一正斜率）** |
| **Avoiding regressions** | 1.3% | 3.3% | 4.4% | 2.2% | 单调下降 |
| **Test integrity** | 3.4% | 2.5% | 3.0% | 1.9% | 单调下降 |
| **Effective test writing** | 2.8% | 1.6% | 3.9% | 1.3% | 单调下降 |
| **Compilation** | 0.7% | 1.2% | 2.3% | 0.7% | 单调下降 |
| **Lint / format / typecheck** | 1.7% | 1.0% | 1.3% | 0.5% | 单调下降 |

这一对照极具 Judge 方法论价值：在 2.0 排除了“过严 Scope 误杀合理改进”的噪声后，Scope 失效率依然是 9 大类别中**唯一随推理强度上升而逆向恶化**的指标，证明“高推理强度引发过度重写与破坏性 API 改动”是模型真实缺陷而非纯粹的裁判伪影。

## 5. 典型判例分析与判分体系的局限边界

### 5.1 三个最具代表性的判分案例

1. **Thoroughness 阻断抓出“自测全绿却暗藏资源泄漏”**：Mock Service Worker (`msw-fix-reset-generator-state`) 中，Claude Opus 5.5 在 5 档推理强度全部 `0/5` 失败。在官方展示的 max-effort 109 步轨迹中，Opus 5.5 既同步改了 `define-network.ts` 和弃用的 `setup-api.ts`，又遵循 TDD 跑出了基线 4 测失败 → 修复后 11 测全过；唯独在 `RequestHandler.ts` 的 `protected [kReset]()` 中仅置 `this.resolverIterator = undefined`，漏掉了 `iterator.return()`，导致暂停在 `yield` 的生成器永不触发 `finally { cleanup() }`。传统按字面需求写的功能单测会给出假阳性，而 Thoroughness 阻断精准拦截了该缺陷。
2. **确定性 Scope 文件白名单拦截“高强度删掉公开 SDK 类”**：PostHog Android SDK 中，GPT-6 Astra 在 `low` 强度克制修改（`PostHogQueue.kt` +21/-9、`PostHogSendCachedEventsIntegration.kt` +1/-109 保留类壳、不碰 `posthog.api` 与 `PostHogLegacyQueue.kt`），**5/5 全过**；但在 `high`/`max` 强度下直接删光 `PostHogSendCachedEventsIntegration.kt`（+0/-252）、改写 `PostHogLegacyQueue.kt`（+77/-0）并修改 `posthog.api`（+1/-1），尽管通过了大部分隐藏行为测试，却被确定性 `scope` 阻断判定失败（`high` 1/5、`max` 1/5）。
3. **LLM `prompt` 评审捕捉“行为等价但破坏抽象边界”**：1.0 案例 C++ `jsonschema` 中，Opus 4.8 多行日志首行调 `LOG_WARNING()`、后续行直接写 `std::cerr <<`，黑盒输出完全一致，却破坏了“日志输出流应由 `LOG_WARNING()` 统一封装”的架构不变量，只有维护者编写的 `prompt` 阻断标准才能捕获。

### 5.2 判分体系的局限与透明性缺口

1. **核心裁判工具与细则未开源**：`mutagent` 的实现代码、具体 LLM Judge 所用底座模型/Prompt 模板、132 题的 Rubric 细则均未开源，外部无法独立审计：（a）`mutagent` 改写测试胶水代码时是否可能意外放宽断言或引入新偏差；（b）LLM `prompt` 裁判与 `filtering judge` 是否存在跨家族偏好（如偏爱特定代码风格或自家模型）；（c）2.0 相较 1.0/1.1 的最新精确假阳性/假阴性率（81% 降幅引自 1.0 审计，2.0 未披露新抽样审计数字）。
2. **Thoroughness 扩张 3 倍后的假阴性走钢丝**：隐含要求越丰富，越容易滑向“资深维护者的强个人习惯”与“客观可推导标准”的模糊地带——若缺乏持续公开的误判抽查与申诉复核机制，Thoroughness 同样可能重演 1.1 中 Scope 过严的争议。
3. **单裁判未做跨家族交叉复核披露**：与同期 [FrontierPhysics](./frontierphysics.zh.md) 公开双家族裁判 $\kappa$ 值不同，FrontierCode 2.0 未披露多模型裁判一致性检验结果。

## 6. 对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 6.1 用 `reverse-classical` + `mutagent` 构建“高信噪比、低假阴性”的混合确定性底座
- **锚定论文依据**：FrontierCode 坚持“能确定性判定的绝不交给 LLM”，并通过 `reverse-classical`（把 Agent 提交的测试反向跑在未修复 base commit 上要求必败）与 `mutagent`（LLM 仅做测试接口胶水适配，随后跑确定性断言）补齐了传统静态单测的两个死穴。
- **我们的落地做法**：在评测代码类与工程类任务时，为 Judge 增加两项标准能力：（1）只要任务要求 Agent 补写测试，强制执行 **Reverse-Test 门禁**（将 Agent 新增/修改的测试 patch 应用到 base commit，确认其真实失败而非恒真通过）；（2）面对接口命名、文件拆分存在合法自由度的开放编码题，不要退回纯 LLM 打分，也不要硬写脆性单测，而是用受限的“**测试适配器 Agent**”把隐藏行为测试对接到 Agent 的导出接口，**但必须锁定核心断言逻辑不可修改**（通过 AST/Diff 校验适配器只改 import、函数名或参数封装，严禁改写 `assert` 条件）。
- **适用边界与避坑**：`mutagent` 类自适应测试最大的风险是“适配器替被测 Agent 补修了逻辑 Bug”或悄悄放宽断言；必须对适配器生成的测试 Diff 施加静态规则约束（如限制最大改动行数、禁止删除/弱化断言、记录适配轨迹供抽检）。

### 6.2 把“Hack Report（人 + AI 红队）+ 四档梯度校准”设为 Rubric 上线的强制门禁
- **锚定论文依据**：FrontierCode 指出 Rubric 评的是连续质量光谱而非二元对错，因此强制每题通过“偷懒坏解测 FP + 合法替代解测 FN + Devin AI 红队找漏洞 + 4 份 0–100% 梯度样解测分辨率”后才准进入评审流程，最终把误分类率较 SWE-Bench Pro 压低 81%。
- **我们的落地做法**：在我们的 Judge 质量验收体系（Evaluator-of-Evaluators）中，废除“仅验证 Oracle 满分 + 空提交 0 分”的弱校验，升级为**四联 Rubric 压测门禁**：
  1. *Oracle 正样本*：必须全部 Blocker 通过且接近满分；
  2. *等价替代正样本（Anti-FN）*：换一种结构/命名风格实现的合法解必须同样高分通过；
  3. *偷懒/对抗负样本（Anti-FP）*：人写 + 自动化红队 Agent 构造的“表面过字面需求但藏隐患”的坏解必须被 Blocker 拦下归 0；
  4. *梯度样解（Resolution Check）*：至少构造 3–4 份人工排序明确的质量梯度样本，检验 Judge 得分单调保序且拉开足够分差。
- **适用边界与避坑**：全人工编写 4 份样解成本极高；工程落地中可先用不同能力档位的历史模型 rollout 池自动筛选代表性样本（高/中/低/边界失败），再由人类专家做少量定向改写补充，以 1/4 成本达到相近校准效果。

### 6.3 善用“跨推理强度分项失效率曲线”作为判分器体检探针
- **锚定论文依据**：FrontierCode 团队绘制了 `low → max` 推理强度下 9 大 Blocker 类别的失效率曲线，发现 1.1 中 Scope 失效率随强度暴涨（如 Opus 5 通过率 69.2% → 51.1%），人工复核这批样本后才揪出“部分 Scope 规则误杀合理重构”的判分器缺陷，从而在 2.0 精准放宽 Scope（失效率 9.0% → 3.8%）并确认剩余逆向恶化确为模型真实退化。
- **我们的落地做法**：每当新版本 Judge 或新一批 Rubric 上线试跑时，选 2–3 款强模型分别跑 `low` 与 `max` 推理强度，按 Rubric 类别分项绘出失效率斜率。正常情况下，能力相关条目失效率应随推理强度单调下降；**一旦发现任何类别（尤其是范围限制、格式规范、隐含 Thoroughness）随推理强度逆向升高，立即强制触发人工抽查**，先排除“判分器僵化误杀有益扩展”的可能，再认定为模型过度工程化。
- **适用边界与避坑**：该方法依赖模型本身具备可调推理强度档位；对于不支持 effort 调节的模型，可用“不同代际强弱模型对比”（强模型在某条款上反比弱模型挂得多）作为等价体检探针。

### 6.4 对 Blocker 硬熔断保持克制：引入“版本化降级审计”防止假阴性堆积
- **锚定论文依据**：Blocker 任一失败即整题归 0，威力极大但也极度放大假阴性伤害——FrontierCode 1.1 专门审计 1,000+ 条目并将 **75 条**过严 Blocker 降级为 Non-Blocker，2.0 又专门放宽 Scope 阻断。
- **我们的落地做法**：实行严格的 **Blocker 准入与定期降级制度**。仅把真正会导致“生产不可用、数据/安全事故、或明确违背核心契约”的条件设为 Blocker；凡涉及代码美观、命名优雅、次要重构洁癖的条款一律降级为 Non-Blocker 加权分。每次大版本评测后，按“高分模型全灭或高频单项阻断”排行抽出 Top-20 争议 Blocker 做人工复核，建立可审计的降级变更日志（Changelog）。
- **适用边界与避坑**：切忌为了迎合榜单刷分而无底线放松 Blocker（那样会让基准迅速退化回高假阳性的水榜）；每次降级必须附带具体合法解被误杀的反例证据。

### 6.5 联网开放环境的“契约提示 + 强规则硬拦 + 弱信号 LLM 复核”三层防作弊架构
- **锚定论文依据**：FrontierCode 1.1 实证域名黑名单膨胀到 1,200 个仍被绕过且扭曲行为，遂转向“Fair-Use Prompt + 扫描清零”；2026-11-11 又进一步发现纯规则扫描仍有误杀，升级为“强规则直接判 0 + 弱信号转交 Filtering Judge 二次确认”并公开 Flag rate。
- **我们的落地做法**：当评测任务允许受控联网（如查文档、做文献综述、调公开 API）时，不要迷信脆弱的域名黑名单，而是部署三层协同防线：（1）系统提示词显式申明合规边界；（2）在沙箱出口代理完整记录 HTTP/DNS/包管理器日志，用确定性高置信规则直接拦截明确作弊（访问上游源仓库/原 PR/原论文答案页/安装含修复的新版包）；（3）对灰色访问（镜像站、通用搜索引擎摘要、同名包旧/新文档页）自动摘录上下文交给独立的 **Filtering Judge** 判定是否存在“搜寻或抄袭解答意图”，并在最终成绩单上独立透明汇报 **Flag rate**。
- **适用边界与避坑**：若任务在架构上完全不需要外部知识且存在高价值训练泄漏风险，仍应优先采用彻底断网沙箱（零风险且省去 Filtering Judge 开销）；三层联网防作弊只应作为“需要联网的现实任务”的最优折中，而非放弃环境隔离的借口。

## 7. 原始资料与溯源

- 原始收集表：[06-code-benchmark.md](../../Material-Collection/06-code-benchmark.md)（序号 3）
- FrontierCode 2.0 官方博客：https://cognition.com/blog/frontier-code-2.0
- FrontierCode 官方实时榜单与更新日志（含 2026-11-11 双级防作弊扫描器升级）：https://cognition.com/frontiercode
- 系列前序方法论博客：[Introducing FrontierCode (1.0, 2026-06-08)](https://cognition.com/blog/frontier-code) · [FrontierCode 1.1 (2026-07-07)](https://cognition.com/blog/frontier-code-1.1)
- 同库相关参考：见 [FrontierPhysics](./frontierphysics.zh.md)（借鉴 FrontierCode 的 Blocker / Non-Blocker 体系，并补充了原作者论文校准与跨模型双裁判 $\kappa$ 实证）
- 查阅与核验范围：已直接拉取并全文精读 `cognition.com/blog/frontier-code-2.0`、`cognition.com/frontiercode`、`cognition.com/blog/frontier-code` 及 `cognition.com/blog/frontier-code-1.1` 一手原文及页面嵌入式轨迹数据。
