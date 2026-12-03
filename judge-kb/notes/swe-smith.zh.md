---
title: "SWE-smith: Scaling Data for Software Engineering Agents"
short_name: SWE-smith
year: 2025
authors: Stanford University, Princeton University, Alibaba Qwen (John Yang, Kilian Lieret, Carlos E. Jimenez, Alexander Wettig, Kabir Khandpur, Yanzhe Zhang, Binyuan Hui, Ofir Press, Ludwig Schmidt, Diyi Yang)
tags:
  - 确定性验证
  - 反作弊与隔离
  - 可解性与判分器自检
category: 21-data-synthesis
one_liner: 剖析 50K 合成 SWE 任务执行验证漏斗、隐藏测试与防篡改边界、难度分级器与失败归因树。
links:
  paper: https://arxiv.org/abs/2504.21798
  code: https://github.com/SWE-bench/SWE-smith
  dataset: https://huggingface.co/datasets/SWE-bench/SWE-smith
  site: https://swesmith.com/
---

# SWE-smith: Scaling Data for Software Engineering Agents

[English](./swe-smith.md) | **中文**

> **核心提要**：Stanford、Princeton 与 Alibaba Qwen 发表于 **NeurIPS 2025 Datasets & Benchmarks Spotlight** 的软件工程数据合成框架，在 **128 个零重叠 Python 仓库**（125 枚统一 Docker 镜像 / 290.54 GB）上通过四大缺陷合成引擎与 2 分钟 Fail-to-Pass（F2P）确定性执行过滤产出了 **50,137 个可执行任务**，并训出单次 Pass@1 达 **SWE-bench Verified 40.2%** 的开源模型 `SWE-agent-LM-32B`。从 **评测验证、反作弊隔离与诊断裁判（Judge）** 视角审视，SWE-smith 贡献了四类硬核方法论与源码级审计发现：（1）**双快照执行差分验证漏斗与严苛判分状态机**（`valid.py` / `grading.py` / `eval.py`），以“缺项即失败 + 全量 F2P 与 P2P 双通过”防假阳性；（2）作者在 Appendix C.2 坦承**“合成训练集 ≠ 评测 Benchmark”红线**，同时我们在直接核验开源仓库 `swesmith/harness/utils.py` 源码时发现团队已后续补强**“两提交分支藏测 + 评前 `git checkout` 强制回滚模型篡改测试文件”**机制，并由此识别出 `.git` 祖先历史残余泄漏的关键审计点；（3）量化揭示**判据前泄的隐性毒性**（Prompt 暴露 F2P 测试令学生写复现脚本锐减 **66%**）与**语言过拟合盲区**（新基准 **SWE-bench Multilingual** 9 语言 300 题瞬间将 40.2% 的 32B 模型打回 **8.4%**）；（4）提出**零跨级误判的 32B 难度分级裁判**（75.3% 准确率）与**确定性 Agent 失败归因树**，实证**重复动作（$\ge 10$ 连发对应 89% 失败率）只是卡死症状而非根因**（强行用脚手架打断循环反令解决率从 40.2% 跌至 38.4%）。

## 一、研究背景与 Judge 视角核心命题：可执行合成任务能否直接升级为评测 Benchmark？

SWE-smith 将单元测试执行器（Execution-based Verification）的角色从“评判模型补丁对错”前移为“筛选合成缺陷是否有效”：在统一快照环境中批量注入候选缺陷，仅保留能稳定打破既有测试（F2P $\ge 1$）且不超时的补丁，从而以低成本（\$1,360）获得 50K 自带确定性 0/1 奖励与参考解（逆转 Bug patch）的软件工程任务。从 Judge 视角出发，核心问题在于：**这套验证与判分 Harness 的可靠性边界在哪里？为何作者明确反对直接拿它当评测集？从它的难度分级裁判、多语言探针和行为失败归因中，我们能提炼出哪些可复用的评测工程标准？**

## 二、执行验证状态机、判分源码剖析与评测反作弊边界

结合论文 Appendix A.1 / A.3 / C.2 与对 GitHub 源码 `swesmith/harness/{valid,grading,eval,utils}.py` 的逐行核验，SWE-smith 的验证与评测闭环由三层确定性防线构成：

```text
[层 1: 双快照执行差分验证漏斗 (swesmith/harness/valid.py + grading.py::get_valid_report)]
  Clean 基线快照跑单测 ──▶ postgold_sm (基准测试状态图)
  打 Bug 补丁跑单测    ──▶ pregold_sm  (单次严格限 2 分钟超时, 拦截死循环/慢变异; 100,074 → 50,137, 产率 50.1%)
  仅对 postgold_sm ∩ pregold_sm 交集逐项差分:
    • pre=FAILED ∧ post=PASSED ──▶ FAIL_TO_PASS (目标修复集, 强制要求 |F2P| ≥ 1)
    • pre=PASSED ∧ post=PASSED ──▶ PASS_TO_PASS (回归守卫集, 防修旧坏新)
    • pre=FAILED ∧ post=FAILED ──▶ FAIL_TO_FAIL | pre=PASSED ∧ post=FAILED ──▶ PASS_TO_FAIL
                                          │
                                          ▼
[层 2: 仓库实装双提交藏测与测试防篡改回滚 (swesmith/harness/utils.py::run_patch_in_container)]
  镜像任务分支含两提交: Commit 1 (Bug 态, 含测试) ──▶ Commit 2 (移除 F2P 测试文件, Agent 推理所见 HEAD)
  评测时容器执行序:
    1. git checkout {instance_id} → git checkout HEAD~1 (把隐藏 F2P 测试文件恢复进工作区!)
    2. git apply 模型补丁 (当 --is_gold 时用 git apply --reverse 执行金标可解性自检!)
    3. git checkout -- {f2p_files + p2p_files} (强行重置所有测试文件, 碾碎模型偷改测试/删断言作弊!)
                                          │
                                          ▼
[层 3: 哨兵完整性核验与严苛全通过裁决 (swesmith/harness/grading.py::get_eval_report)]
  • 拦截异常: 命中 APPLY_PATCH_FAIL / TESTS_TIMEOUT 或 TEST_OUTPUT_START..END 缺失/倒序一律判 resolved=False
  • 严苛裁决 (ResolvedStatus.FULL): 必须 ∀t ∈ F2P: passed(t) ∧ ∀t ∈ P2P: passed(t) (PASSED 或 XFAIL)
  • 缺项即失败: test_failed() 将 case not in eval_sm 等同于 FAILED/ERROR, 阻断 import 崩塌或跳过收集的假阳性
```

### 2.1 执行验证漏斗边界与 `grading.py` 防假阳性机制

1. **测试覆盖率是确定性验证漏斗的天花板（Table 10–11）**：全集 100,074 个候选补丁的总体 F2P 产率为 **50.1%**（50,137 题），但跨仓库分化显著——10 仓产率 $0\text{–}25\%$、31 仓 $25\text{–}50\%$、60 仓 $50\text{–}75\%$、27 仓 $75\text{–}100\%$。低覆盖仓库会产生大量语法与逻辑皆已破坏但测试全绿的“静默缺陷”；在算子侧，`Combine` 因只聚合已验真单函数补丁产率高达 **96.9%**，而 `Class Shuffle Funcs` 仅 **1.88%**（类方法声明次序罕见破坏运行时行为）。
2. **金标自检与 `f2p_only` 权衡**：`eval.py` 原生提供 `--predictions_path gold` 入口，自动把每个任务的 Bug patch 逆向应用（`--reverse`）以校验金标在容器内的 100% 可解性；同时支持 `--f2p_only` 仅筛选 F2P 所在测试文件加速验证，但正式评测必须关掉该开关、完整校验全部 P2P 测试以防“破坏他处功能换取单测通过”。

### 2.2 “合成训练集 ≠ 评测 Benchmark”：四重脆弱点与源码级反作弊审计（Appendix A.1, C.2, D & `utils.py`）

论文 Appendix C.2 直言 SWE-smith 产出实例**尚不适于直接充当公开评测基准**；结合论文与源码核查，四类核心评测防线缺口一目了然：

| 评测安全与真实性维度 | 论文版实态与实证证据 | 开源仓库演进与残留作弊风险核验 |
| :--- | :--- | :--- |
| **1. 隐藏测试缺失与测试篡改** | Appendix A.1 无 `test_patch`，全部 F2P 测试在推理期完全可读可跑，Agent 可直接偷看断言或改测试过关 | 最新 `utils.py` 已补强两提交分支（Commit 2 删 F2P 文件；评测先 `HEAD~1` 恢复测试，再 `git checkout -- {test_files}` 回滚篡改）；**但若未物理销毁 `.git` 历史，推理容器内执行 `git log` / `git show HEAD~1` 仍可透视隐藏测试与逆向金标 Bug Commit！**（与 [SWE-Gym](./swe-gym.zh.md) `SWE-bench #465` 同源高危漏洞） |
| **2. Prompt 判据前泄毒性** | Table 5（600 PR Mirror 消融）：直接把 1 条 F2P 测试源码+日志写进 Issue，教师通过数虽升至 `390`（vs LM Issue `328`），却令学生在 Verified 500 题上**写复现脚本次数暴跌 66%（379 → 127）**、解决率跌至 `7.3%` | 实证了评测判据前泄不仅破坏当次评测公平，更会在训练闭环中系统性废掉 Agent 自主构建复现环境的底层能力 |
| **3. 题面歧义、剧透与时间漂移** | LM 合成 Issue 未经 SWE-bench Verified 级人工去歧义/去剧透审查；PR Mirror 虽在 100 道 Django 真题恢复 **92/100**（84 同 F2P），但旧 Issue 行号可能与最新代码库失步 | 直接拿未审题面打榜会引入高噪声与不可解伪错题；升级为 Benchmark 前必须叠加人工/强 Judge 歧义与剧透双筛 |
| **4. 单语言盲区与污染隔离** | 严剔 SWE-bench 12 仓确保仓库零重叠；但新构 **SWE-bench Multilingual**（300 题 / 9 语言 / 42 仓）瞬间让 Python Verified **40.2%** 的 32B 模型暴跌至 **8.4%**（基座 6.5%，Claude 3.7 **43.0%**） | 单一 Python 基准会严重高估多语言泛化力——抽查显示微调 32B 在非 Python 仓甚至写出 Python 语法 |

下表汇总本文新推出的 **SWE-bench Multilingual（300 题 / 9 语言 / 42 仓，Appendix F.2 Table 15 & F.4）** 构成与跨语言崩溃实测——全集由单作者按 SWE-bench 流程采集并经 **3 位作者人工去歧义**，平均改 48 行、中位 F2P 为 1，完全兼容 SWE-bench 评测栈：

| 语言分组（9 语言共 300 题） | 代表开源仓库（共 42 仓） | 题数 | 跨语言评测表现对比（SWE-agent Pass@1） |
| :--- | :--- | :---: | :--- |
| **C / C++**（6 仓） | `redis/redis` (12), `fmtlib/fmt` (11), `jqlang/jq` (9), `micropython`, `valkey`, `nlohmann/json` | 42 | **Claude 3.7 Sonnet**：**43.0%** |
| **Go**（5 仓） | `caddyserver/caddy` (14), `prometheus` (8), `gin` (8), `hugo` (7), `terraform` (5) | 42 | **`SWE-agent-LM-32B`（Python 精调）**：**8.4%** |
| **PHP / Java / JS & TS** | `laravel` (13), `lombok` (17), `lucene` (9), `preact` (17), `axios` (6), `babel` (5), `vuejs/core` (5) | 43 / 43 / 43 | `Qwen2.5-Coder-32B-Instruct`（基座）：**6.5%** |
| **Ruby / Rust**（13 仓） | `rubocop` (16), `fluentd` (12), `tokio` (9), `bat` (8), `axum` (7), `ruff` (7), `ripgrep` (2) | 44 / 43 | **诊断**：纯 Python SFT 仅提升 +1.9 pp，且出现跨语言语法污染 |

此外，**Table 5（Issue 判据前泄定量消融，600 道 PR Mirror 控量 259 条成功轨迹训 7B）** 直接揭示了测试信息前泄对 Agent 行为能力的破坏机理：

| Issue 信息暴露形式 | 教师通过数（/600） | Verified Pass@1 (%) | 关键行为探针与 Judge 解读 |
| :--- | :---: | :---: | :--- |
| **Original（真实 GitHub Issue）** | 319 | **7.8 ± 1.8** | 真实基准参照 |
| **LM（仿 Verified 风格合成）** | 328 | **7.7 ± 1.5** | Verified 500 题中 **379 次**主动写复现脚本；动作多样性最高（550 唯一动作） |
| **F2P Test（直接喂单测源码+日志）** | **390（虚高）** | 7.3 ± 1.9 | **判据前泄反伤**：主动写复现脚本骤降至 **127 次（锐减 66%！）** |
| **Fixed（7 档加权固定模板）** | 259 | 6.4 ± 1.5 | 轨迹高度同质，唯一动作数缩水 **31%**（379 vs 550） |

## 三、难度标定裁判、执行过滤实证与确定性行为失败归因框架

### 3.1 零跨级误判的 32B 学习型难度裁判（Appendix E & Table 14）

团队基于 OpenAI 在构建 SWE-bench Verified 时标注的 **1,699 条三人多数/中位人工工时标签**（原 4 档：`<15m` 24.5%、`15m–1h` 53.5%、`1–4h` 19.4%、`4h+` 2.8%，合并后两档为 3 档 `easy / med / hard`，80/20 分层切分，输入 `problem_statement + solution_patch`），用 Unsloth LoRA 微调 `Qwen2.5-32B-Instruct` 打造难度分级 Judge：
- **内部序数校准**：测试集准确率 **75.3%**，且**所有误判均仅偏差 1 档（零跨级误判——从未将 `<15m` 误判为 `1h+`，反之亦然）**；
- **外部通过率单调性校准（Section 4.1）**：抽样 1,000 题/档由 Claude 3.7 实测，解决率严格单调陡降：**Easy 58.6% → Medium 41.0% → Hard 17.0%**；但按难度均分 2/4/6/8 配比的 500 条 SFT 子集下游成绩却基本持平（**12.4% / 10.8% / 13.6% / 12.2%**），揭示“难度标尺极适于衡量基准抗饱和度，却不线性等同于 SFT 训练收益”。

| 数据集 / 合成策略（Table 14，按 easy=1/med=5/hard=9 计均分） | 评估样本数 | 综合难度均分 | Easy (`<15m`) | Med (`15m–1h`) | Hard (`1h+`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `SWE-bench`（Full / Lite / Verified） | 2,294 / 300 / 500 | **5.014** / 3.893 / 3.960 | 438 / 93 / 173 | 1,408 / 197 / 284 | 446 / 10 / 43 |
| `SWE-bench Multimodal` / [SWE-Gym](./swe-gym.zh.md)（Full / Lite） | 510 / 2,438 / 230 | **6.036** / **5.625** / 3.890 | 55 / 288 / 67 | 265 / 1,456 / 156 | 186 / 664 / 4 |
| `SWE-smith`：**LM Modify** / **Procedural** | 各 1,000 | **3.304** / **3.596** | 441 / 374 | 542 / 603 | 17 / 23 |
| `SWE-smith`：**PR Mirror** / **LM Rewrite** / **Combine** | 各 1,000 | **4.876** / **5.272** / **5.720** | 206 / 68 / 52 | 619 / 796 / 716 | 175 / 136 / 232 |

### 3.2 执行过滤 RFT 验证与 Bug Coverage 结构健康度（Appendix C.2 & F.4）

- **执行过滤（RFT）稳健完胜随机轨迹（Fig. 23）**：在 $n \in \{100, 200, 400, 800, 1600\}$ 五档训练量下（各在 Verified 跑 3 轮取 Pass@1 均值），仅保留通过单元测试的成功轨迹全线显著超越无过滤随机轨迹，证明交互式 SWE 任务必须依靠执行真值去噪；搭配 `Per-Instance Cap = 3`（6,457 → 5,016）与 6 轮独立 Pass@1/Pass@k 评估（Fig. 22）确保主榜统计稳健；
- **Bug Coverage（测试面覆盖率）**：定义为全集至少被一道任务打破的唯一单测占比（Flask 上 SWE-bench 仅 **7.25%** [15/207] vs SWE-smith **89.03%** [422/474]），是诊断代码基准是否局限于窄模块的锐利结构指标。

### 3.3 确定性 Agent 行为遥测与三级失败归因决策树（Section 4.2 & Appendix F.5）

SWE-smith 提出一套**零 LLM 裁判开销的确定性行为与失败诊断流水线**：
1. **Base Command 规约与重复动作探针（Appendix F.5.2）**：将任意 bash 命令经 3 步归一化（去前置环境变量 → 对 `&&`/`;` 链取末命令 → 去参数留主/两词子命令），统计最长连续重复基命令长度。实测显示：**超过 25%** 的 `SWE-agent-LM-32B` 轨迹包含长度 $\ge 10$ 的连续重复（Claude 3.7 仅 **<4%**），其中 **73%** 是反复 `str_replace_editor view` 翻文件而非 `grep/find`，**且长度 $\ge 10$ 的重复对应高达 89% 的最终失败概率**！
2. **三级确定性失败归因树（Fig. 26）**：

```text
未解决轨迹 (Unresolved Run)
  ├── [分支 1] 环境错误 / 格式解析失败 / 超最大上下文 ──────▶ error / context
  ├── [分支 2] 达 75 步或 $2 上限强制截断 (占 32B 失败 53%!)
  │     ├── 未改任何既有源码文件:
  │     │     ├── 未跑过测试命令 ───────────────────────────▶ stuck at localization (首要死因!)
  │     │     └── 跑过 python/pytest 等测试命令 ────────────▶ stuck at reproduction
  │     └── 已改源码文件:
  │           ├── 未覆盖金标 patch 全部修改文件 ────────────▶ incorrect localization (stuck)
  │           └── 已覆盖金标 patch 全部修改文件 ────────────▶ incorrect edit (stuck)
  └── [分支 3] 模型主动调用 submit 自然终止 (32B 自然提交准确率达 60%, 逼近 Claude 3.7 的 63%!)
        ├── 未覆盖金标 patch 全部修改文件 ──────────────────▶ incorrect localization
        └── 已覆盖金标 patch 全部修改文件 ──────────────────▶ incorrect edit
```

3. **反直觉脚手架干预证伪（Appendix F.5.4）**：为抑制重复，团队在连发 4 次 `view`（或 6 次他命令）时向观测注入改用 `find/grep` 警告，连发 6/8 次则最多重采样 10 次并升温打断——结果重复次数大幅压低（Fig. 27），**Verified 解决率却从 40.2% 反降至 38.4%（192/500）**！这说明重复动作是模型在难题/OOD 场景下**定位无解的外在症状，而非可靠启发式补丁治愈的根因**。
4. **“均值成本/步数”统计陷阱（Appendix F.5.1）**：因 53% 失败均由 75 步 / \$2 强行截断，裸报平均步数或单题均费强绑定于上限设定（极具误导性），须改报基于单次 75 步全跑反推的**分步长上限累积解决曲线（Resolved vs Step Limit，Fig. 25）**——在共同解出题上 32B 均步（**24.8**）甚至略优于 Claude 3.7（**25.6**），低步数预算下展现更高效率。

## 四、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 4.1 严守“训练沙箱 ≠ 评测 Benchmark”红线，落地四重容器级反作弊硬审计

- **论文/一手锚点**：Appendix C.2 坦诚指出论文版缺隐藏测试不能评测；源码 `utils.py` 虽补加了 `Commit 2 删测试 → 评测 HEAD~1 恢复 → git checkout -- {test_files}` 回滚，但容器若留 `.git` 历史仍存在类似 [SWE-Gym](./swe-gym.zh.md) `SWE-bench #465` 的历史穿越隐患。
- **落地做法**：任何合成任务升级为正式评测集前须通过四项自动化门控：（1）**物理带外藏测**——严禁只用上层 Git commit“软删”隐藏测试，必须从推理容器文件系统与 `.git` 对象库物理抹除隐藏测试与金标历史（`git gc --prune=now` 或单提交孤立仓库），测试补丁仅评测期由宿主机只读注入；（2）**评前测试文件强重置**——复刻 `utils.py` 回滚所有既有测试文件，防改弱断言或 `pytest.skip`；（3）**哨兵 + 缺项即失败**——复刻 `grading.py` 强制校验起止哨兵与全量 F2P+P2P 名单；（4）**金标可解性全量自检**（复刻 `--predictions_path gold`）。
- **适用边界与避坑**：`f2p_only` 快速模式仅能用于内部研发初筛，正式发榜或 RL 奖励严禁关闭完整 P2P 回归校验。

### 4.2 为合成题面增设“欠定义 + 测试/解法前泄”双轨审查 Judge

- **论文/一手锚点**：Table 5 实证题面暴露 F2P 源码+日志使学生复现能力暴跌 **66%**（379 → 127），且作者承认合成 Issue 未做 Verified 级欠定义与剧透过滤。
- **落地做法**：在评测入库流水线部署两项独立题面质检 Judge：（1）**无测试可解性审查**——仅凭题面与代码库，检验强模型/专家能否唯一确定行为规约、排除欠定义题；（2）**前泄审计**——扫描题面是否暴露内部私有函数名、精准修复行号或粘贴了评测断言源码（参见 [EnvAudit](./envaudit.zh.md)）。
- **适用边界与避坑**：需精准区分“用户黑盒复现现象（应保留，符合真实 Issue）”与“白盒单元测试实现/修复位置剧透（须拦截）”，切忌一刀切删光复现示例导致题面退化为无信息空壳。

### 4.3 以“零跨级序数误差 + 外部通过率单调性”双向校准难度分类 Judge

- **论文/一手锚点**：Appendix E 的 32B LoRA 难度裁判在 1,699 条人工工时标注上做到 **75.3% 准确率 + 0% 跨级误判**，并在 Claude 3.7 上通过 **58.6% → 41.0% → 17.0%** 严格单调外验，精准识别 `LM Modify`（3.304）偏浅。
- **落地做法**：验收任何难度标定 Judge 时不看单一总准确率，强制汇报：（1）**跨级误判率（Extreme Misclassification = 0%）**与加权 Kappa；（2）至少两档探针模型的分桶通过率单调曲线；（3）用校准后的裁判持续监测基准难度构成，防止抗饱和基准被廉价简单题稀释。
- **适用边界与避坑**：难度裁判极适于评测集分层配额，但切忌据此在 SFT 训练集中盲目剔除易/中题（Section 4.1 证实纯高难训练子集未必优于均衡配比）。

### 4.4 标配“确定性失败归因树 + 分上限解决曲线”，识破症状抑制型脚手架伪优化

- **论文/一手锚点**：Section 4.2 & Appendix F.5 用 Base Command 规约、三级失败树（53% 失败为截断、自然提交准确率 60%、$\ge 10$ 连重复失败率 89%）精准锁定定位卡死主因，且 F.5.4 证伪了“强打断重复循环反令解决率 40.2% → 38.4%”。
- **落地做法**：升级多轮 Agent 评测报告规范：（1）**废止裸“平均步数/均费”横评**，统一绘制**分步长/分预算上限的累积解决曲线**并分列“自然提交准确率”与“预算截断率”；（2）落地零成本 Base Command 规约与三级确定性失败树；（3）验收任何脚手架防循环补丁时，必须同时检验行为指标下降与最终 Pass@1 实涨，杜绝治标伤本的“症状抑制型优化”。
- **适用边界与避坑**：按金标修改文件集判定 `incorrect localization` 在存在等价替代修复方案的开放问题上会有少量误归因，对关键榜单分歧样本宜辅以人工抽检。

### 4.5 增设“多语言防过拟合哨兵集 + 测试覆盖广度（Bug Coverage）”双结构审计

- **论文/一手锚点**：Python Verified 40.2% 的 32B 在 **SWE-bench Multilingual（9 语言 300 题）** 暴跌至 **8.4%**；Flask 上的 **Bug Coverage（7.25% vs 89.03%）** 暴露出真实 PR 基准覆盖面极窄的结构偏差。
- **落地做法**：在代码/Agent 评测体系中固化两项结构健康探针：（1）维护 200–300 题体量的**轻量多语言/跨工具链哨兵集**，专测单语言过拟合与脚手架硬编码依赖；（2）对所有仓库级基准强制披露 **Bug Coverage 与模块覆盖熵**，预警题库是否扎堆于极少数热门文件。
- **适用边界与避坑**：多语言评测容器（C/C++/Rust 编译链、JS/Java 巨型依赖）的存储与超时特性与 Python 迥异，判分 Harness 须按语言独立标定编译超时与错误解析器，避免基础设施超时误伤拉低真实分数。

## 五、原始资料与溯源

- 原始收集表：[21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md)（序号 10）
- 论文（NeurIPS 2025 D&B Spotlight / arXiv:2504.21798）：https://arxiv.org/abs/2504.21798
- 官方项目主页与文档：https://swesmith.com/
- 官方开源代码库与判分/验证 Harness（MIT）：https://github.com/SWE-bench/SWE-smith
- Hugging Face 任务数据集（MIT）：https://huggingface.co/datasets/SWE-bench/SWE-smith
- 核验范围：已完整研读 arXiv `2504.21798` 全文 HTML（含正文 Section 1–6、Table 1–5 及 Appendix A–G、Table 6–18，重点核查了 Appendix A.1/A.3/C.2 评测边界、Appendix D Issue 泄漏实验、Appendix E 32B 难度裁判与 Appendix F.2/F.4/F.5 SWE-bench Multilingual 及行为失败归因），并直接拉取核验了 GitHub 源码 `swesmith/harness/{valid.py,grading.py,eval.py,utils.py}` 的 F2P/P2P 状态机、两提交分支藏测与 `git checkout -- {test_files}` 防篡改回滚实现，以及 Hugging Face `datasets-server` 实盘元数据。
