---
title: "SWE-smith: Scaling Data for Software Engineering Agents"
short_name: SWE-smith
year: 2025
authors: Stanford University, Princeton University, Alibaba Qwen (John Yang, Kilian Lieret, Carlos E. Jimenez, Alexander Wettig, Kabir Khandpur, Yanzhe Zhang, Binyuan Hui, Ofir Press, Ludwig Schmidt, Diyi Yang)
tags:
  - 沙箱与 Runtime
  - 自动造题闭环
  - 任务设计
category: 21-data-synthesis
one_liner: 反转建环顺序构筑 128 仓统一快照与 50K 可执行 SWE 任务，低成本训出 40.2% SOTA。
links:
  paper: https://arxiv.org/abs/2504.21798
  code: https://github.com/SWE-bench/SWE-smith
  dataset: https://huggingface.co/datasets/SWE-bench/SWE-smith
  site: https://swesmith.com/
---

# SWE-smith: Scaling Data for Software Engineering Agents

[English](./swe-smith.md) | **中文**

> **核心提要**：Stanford、Princeton 与 Alibaba Qwen 联合发表于 **NeurIPS 2025 Datasets & Benchmarks Spotlight** 的软件工程数据合成里程碑工作。针对传统 SWE-bench 采集法“先找历史 PR、再逐题反配陈旧依赖环境”引发的人工昂贵（数百人工小时）、每题一镜像存储爆炸（[SWE-Gym](./swe-gym.zh.md) 2.4K 题即占 6 TB）与 PR 筛选产率极低（仅 2.46%）三重死结，SWE-smith 提出**“先建统一快照环境、后原地批量合成缺陷”反转范式**：借助 SWE-agent 半自动为 **128 个零重叠开源 Python 仓库**构建统一执行环境（仅 **125 枚 Docker 镜像 / 290.54 GB**，较同规模 SWE-bench 压缩约 **500×**），再用 **LM 生成（Modify/Rewrite）、AST 程序化变异（13 种零成本算子）、同文件/同模块 Bug 组合、LM 历史 PR 逆向镜像（PR Mirroring）**四大引擎原地造题，经 2 分钟单元测试 Fail-to-Pass（F2P）执行过滤产出 **50,137 个可执行任务**（论文全集，总费用仅 **\$1,360**、约 **20 人工小时**；开源仓库后续已扩至 12 门语言、HF 主库达 59,136 例 / 222 镜像）。仅从其中采集 **5,016 条** Claude 3.7 Sonnet 成功轨迹微调 `Qwen2.5-Coder-Instruct-32B` 得到的 **SWE-agent-LM-32B**，在**无推理时扩展、单次 Pass@1** 下即取得 **SWE-bench Verified 40.2%（+33.4 pp）与 Lite 30.7%**，刷新纯开源权重 SOTA。

## 一、研究动机与范式反转：打破 SWE 数据集规模与存储的“不可能三角”

开源软件工程（SWE）智能体训练数据长期受困于两极分化：直接爬取 GitHub 静态 PR（`SWE-bench-train` 19K、`SWE-fixer` 115K）缺乏可执行环境与测试反馈，模型只能模仿静态补丁或依赖脆弱字符串相似度；而沿用 SWE-bench 管线构建真实执行环境（[SWE-Gym](./swe-gym.zh.md) 2.4K / 11 仓、R2E-Gym 4.6K / 10 仓），又受制于“历史 PR 必须同时关联 Issue + 修改测试文件 + 逐历史版本手配依赖”的苛刻漏斗。

SWE-smith 将流程彻底反转——**先对仓库最新快照建好一份统一执行环境，再在同一环境内源源不断合成破坏现有单测的缺陷任务**：

| 开源 SWE 训练数据集（Table 2） | 任务规模 | 覆盖仓库数 | 可执行环境 | 数据来源 | 环境镜像总存储 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| R2E (Jain et al., 2024) | 0.25K | 137 | ✅ | 合成 | 270 GB |
| R2E-Gym Subset (Jain et al., 2025) | 4.6K | 10 | ✅ | 合成 | 4 TB |
| SWE-bench-extra (Nebius, 2024) | 6.38K | 2K | ✅ | 真实 PR | 未计 |
| SWE-bench-train / SWE-fixer | 19K / 115K | 37 / 856 | ❌ | 真实 PR | — |
| [SWE-Gym](./swe-gym.zh.md) (Pan et al., 2024) | 2.4K | 11 | ✅ | 真实 PR | 6 TB |
| **SWE-smith（本文）** | **50.1K** | **128** | **✅** | **合成 + PR 镜像** | **295 GB（实测 290.54 GB）** |

在 `pallets/flask` 端到端实测对比中（Appendix C.2），反转范式的降本增效令人震撼：

| 对比维度（`pallets/flask` 个案） | 传统 SWE-bench 采集法 | SWE-smith 反转合成法（仅 LM Modify） | 效率倍差 |
| :--- | :---: | :---: | :---: |
| 原始 PR / 候选补丁数 → 有效任务数 | 2,434 PR → 107 初筛 → **11 题（0.45%）** | 402 候选 → **267 题（66.4%）** | 有效题量 **24.3×** |
| 人工配置与校验耗时 | **38 人工小时**（多版本依赖反配） | **10 分钟**（单快照环境配置） | 人力压缩 **228×** |
| 单有效任务均摊耗时与 API 成本 | **207.3 分钟 / 题** | **10.6 秒 / 题**（23m 造 + 14m 验）+ **\$0.00613** | 速度提升 **>1,100×** |
| 测试覆盖广度（**Bug Coverage**） | **7.25%**（仅打破 15 / 207 条测试） | **89.03%**（打破 422 / 474 条测试） | 覆盖面扩展 **12.3×** |

同时，由于 1 个 `(repo, commit)` 只需 **1 枚 Docker 镜像**而非每题 1 枚（5–6 GB），扩至 50K 题总存储仅 **290.54 GB**（SWE-bench 同规模需 **50–150 TB**，节省 **500×**）；任务实例 Schema 也得以大幅精简（Appendix A.1：仅需 `repo / instance_id / base_commit / patch / problem_statement / created_at / FAIL_TO_PASS / PASS_TO_PASS`，彻底省去跨版本映射所需的 `version`、`environment_setup_commit` 与 `hints_text`，其中逆转 `patch` 即参考解）。

## 二、统一环境构建与四大任务合成引擎全拆解

```text
[阶段 1: 去污染选仓与半自动建环 (PyPI Top 5,000, Nov 2024)]
  • 筛选: GitHub Stars ≥ 1,000, 开源宽松/非商用许可 (Table 6), 严剔 SWE-bench 12 评测仓
  • 建环: SWE-agent + Claude 3.5 Sonnet 自动读 CONTRIBUTING.md 安装并跑 pytest (限 150 步/$2; 均值 17 步/$0.72/<2 min)
  • 轻人工核验: 抽提安装/测试命令 (~7 min/仓) + 复用测试解析器 (~1 min/仓), 要求 ≥80% 既有单测通过
  • 产出: 128 Python 仓库 (舍弃 17 仓, 共 ~18–20 人工小时, $160), 固化为 125 枚 Docker 镜像 (290.54 GB)
                                          │
                                          ▼
[阶段 2: 四大仓库无关 Bug 合成引擎 → 100,074 个候选 .diff 补丁]
  ├── (1) LM Generation (o3-mini): AST 抽非测试函数/类 → LM Modify (故意插逻辑错) / LM Rewrite (遮实现按签名+docstring重写)
  ├── (2) Procedural AST (0 成本): 11 条复杂度/结构前置滤波 + 四大类 13 种受控概率 AST 变异算子
  ├── (3) Combine Bugs   (0 成本): 从已验真单函数池按“同文件 Alg.1”或“同模块目录树 depth=2 Alg.2”无复用聚合
  └── (4) PR Mirroring   (o3-mini): 抓取 2023+ 修改 ≤8 文件的真实 PR, 让推理模型在最新代码快照上逐文件重写反转 PR
                                          │
                                          ▼
[阶段 3: 确定性 F2P 执行验证漏斗 (2 分钟超时截断)]
  • 打补丁跑全套单测 (swesmith/harness/valid.py): 仅留打破 ≥1 条通过测试 (F2P ≥ 1) 且 <2 min 的补丁
  • 推送为镜像仓库分支 → 产出 50,137 个有效任务 (产率 50.1%; 均值 381 题/仓, 最多 pandas 2,277 题)
                                          │
                                          ▼
[阶段 4: 仿 SWE-bench Verified 风格 Issue 文本合成 ($0.0254/题)]
  • 输入: 1 条随机 Verified 范例 + Bug diff + F2P 列表 + 1 条随机 F2P 源码 + 报错日志 → 生成自然 GitHub Issue
```

### 2.1 四大 Bug 合成引擎与全量统计特征（Table 1, 10, 12, 14）

| 合成策略 | 覆盖仓数 | 候选补丁 | 有效任务数 | 产率 Yield % | 单候选成本 | 中位 F2P (IQR) | 中位改行 / 函数 / 文件 | 难度分 (1–9)* |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LM Modify**（故意插 Bug） | 108 | 31,950 | 17,887 | 56.0% | 0.38¢ | 4 (1–17)† | 3 / 1 / 1 | **3.304**（最易） |
| **LM Rewrite**（盲写重写） | 128 | 11,908 | 4,173 | 35.0% | 3.93¢ | 4 (1–17)† | 24 / 1 / 1 | **5.272**（较难） |
| **Procedural AST**（13 算子） | 121 | 38,857 | 15,641 | 40.2% | **0.00¢** | 7 (2–32) | 5 (7†) / 1 / 1 | **3.596**（偏易） |
| **Combine Bugs**（文件+模块） | 124 | 10,416 | 10,092 | **96.9%** | **0.00¢** | **15 (5–48)** | 11 (19†) / **2** / 1–2 | **5.720**（最难） |
| **PR Mirroring**（逆向 PR） | 108 | 6,934 | 2,344 | 33.8% | 5.53¢ | 3 (1–14) | 14 (20†) / **2** / 1–2 | **4.876**（逼近真实） |
| **全集汇总（Total）** | **128** | **100,074** | **50,137** | **50.1%** | **2.32¢** | **6** | **5** | **5.27–5.72** |

> *注：改动行中位数首值引自 Table 1，带 `†` 值引自 Table 12（LM 合并报 6 行 / F2P 4）；难度分由 1,699 条人工工时标注微调的 Qwen2.5-32B 按 easy=1/med=5/hard=9 评出（参照 SWE-bench **5.014**、Verified **3.960**、[SWE-Gym](./swe-gym.zh.md) **5.625**）。全集总构建成本仅 **\$1,360**（\$1,000 造 Bug + \$160 自动建环 + \$200 造 10K Issue）。*

四大引擎的关键实现细节值得 Builder 精读（Appendix B）：
1. **LM Modify vs LM Rewrite（`o3-mini-2025-01-31`）**：`LM Modify` 虽便宜高产，但人工抽检发现其**模式高度同质化**——开放式提示多只造出 `a=a; b=b → a=b; b=a` 等浅层赋值错，且 Prompt 必须严禁“写行内注释标注 Bug 位置”和“引入语法/未定义变量错”；相反，`LM Rewrite` 挖空目标函数实现、只给所在文件其余代码 + 签名 + Docstring 要求从头认真实现，模型自然犯下的边界与逻辑疏漏更逼真、难度更高（5.272，中位改 24 行）。
2. **Procedural AST 零成本 13 算子（Table 7, 8, 10）**：先用 11 条前置滤波筛选候选 AST（定义复杂度 = 条件块 + 循环 + 布尔算子 + 异常处理 + 比较算子数，借 `filter_min/max_complexity` 剔除简单 getter/setter 与过长巨函数），再按受控概率 `likelihood` 施加变异：

| AST 变异大类 | 13 种具体算子（括号内为 Table 10 实测有效产率 / 有效实例数） | 核心前置过滤条件 |
| :--- | :--- | :--- |
| **类结构（Class）** | 删类方法（`47.09%` / 1,180）、删父类继承（`33.05%` / 463）、打乱类方法序（`1.88%` / 47） | 类定义 + 最小复杂度 / 有基类 |
| **控制流（Control Flow）** | 反转 `if/else` 分支体（**`49.44%`** / 2,321）、随机打乱函数语句行序（`44.34%` / 4,015） | 含 `if-else` / 上下界复杂度 |
| **表达式（Expressions）** | 常量数值 $\pm 1$（`35.55%` / 257）、断操作链 $a+b+c\to a+b$（`30.12%` / 225）、换算子如 $+\to -$（`29.86%` / 450）、换操作数序（`22.56%` / 483） | 函数定义 + 含二元/布尔算子 + 最小复杂度 |
| **语句移除（Removal）** | 删赋值语句（**`48.65%`** / 2,661）、删循环 `for/while`（`44.22%` / 860）、删条件 `if`（`43.70%` / 2,311）、删 `try/with` 包装（`41.63%` / 368） | 函数定义 + 对应语法块 + 最小复杂度 |

3. **Combine Bug Patches（Alg.1 & Alg.2）**：仅组合已验真（F2P $\ge 1$）单函数补丁，并强制**每个原子 Bug 仅参与一次组合**防数据重复；**同文件组合**设 `num_bugs=[2,4], limit_per_file=3, max_combos=40`（产率 **97.43%**，5,865 题）；**同模块组合**基于“SWE-bench 多文件题 75% 位于同一子模块”规律，将路径字典折叠至 `depth=2`（如 `sklearn/feature_extraction`）且仅留跨 $\ge 2$ 文件组合（`num_bugs=[2,5], limit_per_module=10, max_combos=100`，产率 **96.16%**，4,227 题）。
4. **PR Mirroring（绕开旧依赖的真实 PR 复活）**：排查 100 个 `sqlfluff` PR 发现直接 `git apply --reverse` 大多因行号漂移失败，遂改用 `o3-mini` 按 PR diff 与当前最新文件**逐文件重写反转**（过滤 $>8$ 文件 PR，因 SWE-bench 史上从未解出 $>6$ 文件题）。在 **100 道 Django SWE-bench 真题**实测中成功恢复 **92/100**（84 题完全同 F2P、8 题子集），且解除了“必须关联 Issue（实际仅 30.2% 有原 Issue）”与“必须含测试改动”两重枷锁，预估仅需 **\$126.17** 与 1/10 人力即可复刻整个 SWE-bench。

## 三、下游训练表现、核心消融规律与泛化边界

依托 SWE-agent（三工具 ACI：`bash`、`str_replace_editor`、`submit`，上限 75 步 / \$2），团队用 `Claude 3.7 Sonnet` 在 8,686 道题（全集 17.3%）上采样 17,906 次得到 6,457 条成功轨迹（通过率 **36%**），施加 **Per-Instance Cap = 3** 去偏截断后精选 **5,016 条**（覆盖 123 仓，均长 58 轮 / 29 步；结构：PR Mirror 1,848 + LM Rewrite 1,532 + Procedural 1,495 + Combine 130 + LM Modify 11），并将闭源 Function Calling 格式统一转译为学生推理所用的 **XML `<thought>/<action>` 协议**（直接训原生格式失效），经 `torchtune` 全参微调（lr `5e-5`、3 epochs、32k 窗、保留最近 5 条工具输出）训出 **SWE-agent-LM-32B**（Table 3）：

| 模型 | 脚手架 | 训练轨迹数 | SWE-bench Lite (Pass@1) | SWE-bench Verified (Pass@1) |
| :--- | :--- | :---: | :---: | :---: |
| GPT-4o / Claude 3.7 Sonnet（闭源参照） | SWE-agent | — | 18.3 / 48.0 | 23.0 / 58.2 |
| [SWE-Gym](./swe-gym.zh.md)-32B (Pan et al., 2024) | OpenHands | 491 | 15.3 | 20.6 |
| SWE-fixer-72B / R2E-Gym-32B / Qwen3-235B | 各自脚手架 | 110K / 3.3K / — | 24.7 / — / — | 32.8 / 34.4 / 34.4 |
| **SWE-agent-LM-7B（本文）** | SWE-agent | 2K | 11.7 | 15.2 |
| **SWE-agent-LM-32B（本文，无 Verifier）** | **SWE-agent** | **5,016** | **30.7** | **40.2（+33.4 pp）** |

> *同规模对照*：用相同 `Claude 3.5 Sonnet`（800）+ `GPT-4o`（200）仅采 **500 条**轨迹微调 32B，SWE-smith 达 **28.2% Verified**，分别超越 [SWE-Gym](./swe-gym.zh.md)（+8.2%）与 R2E-Gym（+0.7%）。

值得 Builder 关注的是 **5,016 条最终轨迹集的仓库与策略分布控制（Appendix F.3 Table 17–18）**：
- **高集中度仓库的长尾治理**：覆盖 **123 个仓库**（其中 91 仓 $\ge 10$ 条轨迹），头部大仓包括 `getmoto/moto`（378）、`pandas-dev/pandas`（320）、`conan-io/conan`（243）、`pydantic/pydantic`（209）、`iterative/dvc`（181）、`dask/dask`（139）与 `sqlfluff/sqlfluff`（122），显著较 [SWE-Gym](./swe-gym.zh.md)（`pandas` 单仓占近 1/3）更加均衡；
- **Per-Instance Cap = 3 去偏**：从 6,457 条总通过轨迹中限制单题最多入选 3 条，消除简单题反复通过的分布偏置；最终策略配比为 `PR Mirror`（1,848，36.8%）+ `LM Rewrite`（1,532，30.5%）+ `Procedural`（1,495，29.8%）+ `Combine`（130，2.6%）+ `LM Modify`（仅 11，0.2%），几乎完全清退了消融垫底的 `LM Modify`。

五组核心 Builder 消融（Section 4.1, Table 4–5, Fig. 4–5 & Appendix F.4）：

| 消融 A：策略质量（1K 题控量 507 轨迹训 7B，Table 4） | 通过轨迹数 | Verified (%) | 消融 B：Issue 合成（600 PR Mirror 控量 259 轨迹，Table 5） | 通过轨迹数 | Verified (%) |
| :--- | :---: | :---: | :--- | :---: | :---: |
| **PR Mirror（逆向真实 PR）** | 557 | **9.2 ± 1.7** | **Original（真实原 GitHub Issue）** | 319 | **7.8 ± 1.8** |
| **LM Rewrite（遮实现重写）** | 507 | **8.8 ± 1.7** | **LM（仿 Verified 风格合成 Issue）** | 328 | **7.7 ± 1.5** |
| **Procedural（零成本 AST 变异）** | 745 | **8.6 ± 1.8** | **F2P Test（直接喂测试源码+日志）** | 390 | 7.3 ± 1.9 |
| **LM Modify（开放式插 Bug）** | 802 | **5.7 ± 1.5** | **Fixed（7 档加权固定模板，Table 13）** | 259 | 6.4 ± 1.5 |

1. **策略胜负分明**：零成本 `Procedural`（8.6%）与 `LM Rewrite`（8.8%）几乎追平昂贵的 `PR Mirror`（9.2%），而看似直观的 `LM Modify` 断崖掉至 5.7%；
2. **Issue 合成隐性退化**：`Fixed` 模板让唯一动作数骤降 **31%**（379 vs 550）；直接喂 `F2P Test` 虽推高教师解出数（390），却让学生在 Verified 500 题上编写复现脚本的次数从 **379 暴跌至 127（锐减 66%）**；
3. **难度脱钩效应**：Claude 3.7 在 Easy/Med/Hard 通过率为 **58.6% / 41.0% / 17.0%**，但从成功轨迹中按难度均分 2/4/6/8 配出的 500 条 SFT 子集下游成绩持平（**12.4% / 10.8% / 13.6% / 12.2%**）；
4. **仓库多样性对数扩展 & 单仓特化**：固定 700 条轨迹，将覆盖仓数从 `4 → 25 → 50 → 100` 带来清晰的**对数级提升**（Fig. 5）；反过来，在 `SymPy`（2022 前快照）用 AST 合成 1,276 题并采 700 条轨迹做单仓微调，令 7B 在 22 道未来 SymPy 真题上从 **13.6% → 21.2%**、32B 从 **33.3% → 42.4%**，而通用损失轻微；
5. **跨语言迁移短板**：在本文新推的 **SWE-bench Multilingual（300 题 / 9 语言 / 42 仓）** 上，纯 Python 训出的 32B 仅得 **8.4%**（基座 6.5%，Claude 3.7 为 **43.0%**），抽查甚至发现其在非 Python 仓写 Python 语法！受此推动，开源仓库现已升级支持 **12 门语言 Profile**（`swesmith/profiles/{c,cpp,csharp,golang,java,javascript,php,python,ruby,rust,typescript}.py`）与 **250+ 环境**（HF 现推荐按语言拆分的 `SWE-bench/SWE-smith-[lang]`）。

## 四、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 4.1 全面推广“先建统一快照环境、后原地多策略合成”反转建环范式

- **论文/一手锚点**：将“每题配历史环境”翻转为“125 枚统一最新快照镜像（290.54 GB）+ 原地合成 50.1K 题”，在 Flask 上把单题采集从 207.3 分钟压至 10.6 秒、存储降 500×、单仓人工缩至 ~8 分钟。
- **落地做法**：构建任何代码、CLI、数据库或长程办公 Agent 底座（参见 [CoworkEnv](./coworkenv.zh.md) / [EnvOpt](./envopt.zh.md)）时，先用“**建环 Agent（上限 150 步）+ 轻人工核验（$\ge 80\%$ 基线单测通过）**”为每个高价值目标仓库固化黄金基底镜像，再在单一快照上并行挂载多种合成引擎，将建环成本摊薄到分/题级。
- **适用边界与避坑**：单快照架构最适合大规模训练合成；若需做 PR 镜像还原远古真实 Bug，因代码演进导致行号/接口漂移，可为超大活跃仓按年度切 2–3 个时间快照在存储与保真间折中。

### 4.2 造题引擎优选“盲写重写 + 复杂度门控 AST + 模块组合 + PR 镜像”，避坑开放式“插 Bug”

- **论文/一手锚点**：Table 4 显示 `PR Mirror (9.2%) ≈ LM Rewrite (8.8%) ≈ Procedural (8.6%) >> LM Modify (5.7%)`，人工抽检证实开放式 `LM Modify` 易坍缩为简单变量互换；同时 13 种 AST 算子与 `depth=2` 同模块组合（对齐 75% 跨文件真题分布）均为零 API 成本且产率高达 40%–97%。
- **落地做法**：设计自动造题闭环时，优先采用**免费 AST 变异（配复杂度上下界过滤）+ 遮蔽实现按规约重写（Spec Rewrite）+ 模块级无复用组合 + 真实 PR 逆向镜像**四联配比（参考 32B 最终配比：PR Mirror 37% + Rewrite 31% + Procedural 30% + Combine 3%，剔除低质 LM Modify），并按 Bug Coverage 指标动态补齐薄弱模块。
- **适用边界与避坑**：AST 变异依赖目标语言解析链与仓库既有单测覆盖率（Table 11 有 10 仓产率 <25%）；多语言扩展应以 `tree-sitter` 统一抽象跨语言变异算子，并在选仓期预筛低覆盖率仓库。

### 4.3 严守 Issue 合成“测试源码隔离”原则，避免驯化出不写复现脚本的残缺 Agent

- **论文/一手锚点**：Table 5 证实向 Issue 直接喂 F2P 测试源码与日志虽拉高教师通过率（390），却令学生在真实无隐藏单测基准上写复现脚本的次数暴跌 **66%**（379 → 127）；固定模板则令动作多样性锐减 31%；唯独仿 Verified 风格的自然 LM Issue 追平真实原 Issue（7.7% vs 7.8%）。
- **落地做法**：为合成任务反写题面时，**绝不可直接粘贴评测单测源码、断言细节或精确内部行号**；须以真实高质量缺陷报告作 Few-shot 锚点，用黑盒用户视角交代“期望行为、异常现象与最小复现线索”，迫使轨迹数据覆盖“定位 → 复现 → 修复 → 回归”全链路。
- **适用边界与避坑**：LM 合成 Issue 仍存在欠定义或无意剧透隐患；若意图将合成题转为正式评测 Benchmark，必须追加 SWE-bench Verified 级的歧义与剧透审查（而非仅靠 F2P 通过即上线）。

### 4.4 规划“多仓多语言通用线 + 单仓私库特化线”双轨资产，破除单语言迁移幻觉

- **论文/一手锚点**：仓库数从 4 扩至 100 呈现稳健对数增益（Fig. 5），单仓 SymPy 700 轨迹特化令 32B 飙升 +9.1 pp（33.3% → 42.4%，Fig. 4）；但纯 Python 训练集在 9 语言 SWE-bench Multilingual 仅得 8.4%，几乎零迁移。
- **落地做法**：（1）**通用能力底座**优先拉宽仓库数与多语言覆盖配额（宁要 100 仓×50 题，不要 5 仓×1,000 题），按目标语言同步铺设多语言容器 Profile；（2）**企业私仓专家模型**直接对私有核心仓主干一键建环 + AST/Rewrite 批量造题，低成本定制私仓特化 Agent。
- **适用边界与避坑**：轨迹汇总期务必设置 **Per-Instance Cap（如 Cap=3）** 与单仓配额封顶，防止如 `moto`（378）、`pandas`（320）等超大仓垄断梯度。

### 4.5 把“轨迹协议解耦转译 + 训练/推理上下文窗一致化”做成数据后处理硬规范

- **论文/一手锚点**：Appendix F.1 指出闭源教师的原生 Function Calling 轨迹无法直接用于微调开源 XML 推理学生，必须做协议转换；同时学生推理期仅保留最近 5 条工具输出以稳住 32k 窗口。
- **落地做法**：轨迹落盘采用**模型无关的 Canonical Action-Observation IR**，在打包 SFT 数据集时由统一渲染器按目标学生的精确模板（含空命令回执语与历史截断窗口）生成训练文本，并跑端到端解析回放单测确保 100% 字节一致。
- **适用边界与避坑**：若训练与推理期的历史观测截断策略错配，长程多轮交互中极易诱发模型遗忘已读文件、陷入连续 `str_replace_editor view` 死循环（Section 4.2 实测超 25% 轨迹出现 $\ge 10$ 步重复）。

## 五、原始资料与溯源

- 原始收集表：[21-data-synthesis.md](../../Material-Collection/21-data-synthesis.md)（序号 10）
- 论文（NeurIPS 2025 D&B Spotlight / arXiv:2504.21798）：https://arxiv.org/abs/2504.21798
- 官方项目主页与文档：https://swesmith.com/
- 官方开源代码库（MIT）：https://github.com/SWE-bench/SWE-smith
- Hugging Face 任务数据集（MIT）：https://huggingface.co/datasets/SWE-bench/SWE-smith
- 核验范围：已完整研读 arXiv `2504.21798` 全文 HTML（含正文 Section 1–6、Table 1–5 与 Appendix A–G、Table 6–18 及 Algorithm 1–2 全部技术细节），核验官方主页 `swesmith.com`、GitHub 仓库 `README.md` 与 `swesmith/{profiles,bug_gen,issue_gen,harness}` 源码目录，并直接查询 Hugging Face `datasets-server` 核实了开源数据集向 59,136 例 / 222 镜像及 12 门语言 Profile 的最新演进状态。
