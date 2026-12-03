---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- 统计稳健性与防漂移
- 反作弊与隔离
- 可解性与判分器自检
category: 19-auto-benchmark
one_liner: DeepMind 统一评测基座，以双哈希防漂移、Hard-Error 归因与模板孪生探针保障榜单可信。
links:
  code: https://github.com/google-deepmind/gbench
---

# gBench: Performance and Capability Benchmarks for Open Models

[English](./gbench.md) | **中文**

> **核心提要**：`gBench` 是 Google DeepMind 于 2026 年开源（Apache-2.0）的开放权重 LLM/VLM 能力评测与服务压测工程基座，通过统一 OpenAI 兼容 `/v1` 接口整合 86(+2) 套学术/Agent 基准、16 例 Golden Set 确定性冒烟集、60 场景 GemmaClaw Agent 质量套件与开环 SLO 服务压力测试。从评测审计与 Judge 设计视角看，`gBench` 堪称**“防静默失真与可比性治理”的教科书级工程范本**：它提出了严格解耦模型与脚手架的 **`(subject_id, scaffold_id)` 11 字段防漂移契约**，建立了结合声明式版本与 AST 指纹检查的 **`canonical_sync.py` CI 门禁**，在判分与错误归因上死守 **Hard-Error over Silent-Zero（绝不把基建错记为模型 0 分）** 与三态退出码契约，并首创**双边存在断言 + Chat-Template 敏感孪生对照对 + 运行时 Tokenizer 泄漏检测**，将“模型能力弱”与“推理服务端模板/超时/基础设施故障”从结构上彻底剥离。

## 一、研究动机与核心问题：为什么基准分数会“悄悄失去可比性”

`docs/GOSPEL.md` 与 `docs/scaffold-versioning.md` 一针见血地指出当前开源模型评测可信度的核心危机：**只有当模型与脚手架（Scaffold）的变更严格分离、且基础设施故障不被伪装成模型失败时，基准分数才具备解释力**。在真实工程实践中，榜单分数常常被四类“静默污染”彻底摧毁：

1. **脚手架静默漂移**：Prompt 模板、few-shot 数量、采样温度、思考模式开关、判分脚本、裁判模型级联、甚至一个未登记的环境变量悄悄变动后，两次评测分数差异既可能来自权重升级，也可能来自脚手架漂移，但事后完全无从追溯。
2. **基建故障静默记作 0 分**：Docker 子网池耗尽、第三方搜索 API 拒接、裁判模型触发安全截断、或端点serve了错误模型名返回 404 时，许多评测脚手架简单捕获异常记作 `score = 0`，把基础设施故障算在模型头上（`gBench` 披露过早期 `terminal_bench` 因 Docker 31 子网耗尽丢掉 69/89 道题却报出 6.74% 的惨痛事故）。
3. **推理服务端 Chat Template 静默损坏**：Jinja 对话模板在序列化多轮历史或 `tool_calls`/`tool` 回放时一旦写错，推理引擎**完全不会报错**，只会把模型训练期从未见过的畸形文本喂进去，让强权重悄无声息地掉分，被误诊为模型能力差。
4. **传输层与客户端隐式截断**：底层 SDK（如 `litellm 1.87`）暗藏 600 秒客户端超时并重试，或者代理擅自将非流式请求改为流式重组，都会在没有任何日志警示的情况下悄悄篡改被测模型实际输出的分布。

为系统性消灭上述污染，`gBench` 构建了一套覆盖“事前版本锁定 → 事中流量/模板/错误监测 → 事后诚实披露与统计认证”的全链路评测治理体系。

## 二、总体框架：统一 `/v1` 协议下的四支柱评测图景

`gBench` 经由标准 OpenAI `/v1` 接口（本地托管 vLLM 或 `--remote-endpoint`）驱动四大支柱，所有支柱共享统一的元数据存证（`metadata.json`、`summary.json`、`eval_summary.csv`）与退出码契约：

- **Tier 1 学术与领域评测（`--evals`）**：`--evals all` 包含 **86 套**与上游严格对齐的规范 Python 套件（横跨通用知识与科学推理、数学与证明、编程与算法、长上下文与检索、工具调用与 Agent 工作流、多模态视觉与接地 6 大支柱），外加 2 套重型显式点名套件（`ui_control_osworld` 需 `/dev/kvm`、`swe_lancer` 改宿主机 `DOCKER-USER` iptables 且需 ~1.3 TB 镜像）；支持 `--eval-plugins-dir` 动态插件与 `--eval-custom-jsonl` 零代码数据集。
- **Tier 2 Golden Set 确定性冒烟集（`--golden-only`）**：16 例覆盖代码、数学、工具调用、纯 JSON、安全拒答、多模态视觉/音频与 Chat-Template 的确定性检查，专测部署与序列化健康度。
- **Tier 3 Agentic Quality（`--quality-only`）**：锁定特定 Commit（如 `d8bc6989` / `gemmaclaw-v2026.8.3`，60 场景）的 GemmaClaw 多轮工具/记忆/插件路由套件，在双 UID 断网容器内运行，通过宿主机 Unix Socket Relay 访问模型端点与 Gemini 辅助模型。
- **Serving & Stress 性能支柱（`--campaign` / `--stress-test`）**：测 TTFT / TPOT / ITL / 吞吐与多轮变异系数重复性（默认 `--max-cv-percent 5.0`），并用开环泊松扫测 + P99 SLO 认证队列（≥1,099 请求，实发约 1,400 请求，精度 ±9%）认证最大可持续 QPS。

## 三、核心评测治理、判分与防漂移机制深度解析

### 1. `(subject_id, scaffold_id)` 11 字段防漂移契约与 CI 门禁

`docs/scaffold-versioning.md` 定义了 `gBench` 最核心的可比性理论：把一次实验的全部控制变量划分为 **Subject 轴（2 字段）** 与 **Scaffold 轴（9 字段）**，分别独立哈希为 `subject_id` 与 `scaffold_id`：

```text
实验条件 = (Subject 轴, Scaffold 轴)
  ├── subject_id  <-- model_checkpoint, quantization          [测谁：模型身份与格式]
  └── scaffold_id <-- prompt_version, schema_version,         [怎么测：一切脚手架条件]
                      scoring_version, tool_permissions,
                      attempts, decode, dataset_snapshot,
                      serving_environment, load_shape

合法对比矩阵：
  [subject_id 变, scaffold_id 稳]  ==>  合法：同条件横向模型/量化对比
  [subject_id 稳, scaffold_id 变]  ==>  合法：单模型控制变量消融实验
  [subject_id 变, scaffold_id 变]  ==>  非法：结构上不可比，禁止拼接结论
```

之所以拆为双 ID 而非单一组合哈希，是因为单哈希会导致量化扫测（同一脚手架下测多个权重）每次都生成不同 ID，根本无法表达“脚手架保持不变”。在此基础上，`gBench` 落地了五项极高工程水准的防漂移细则：

1. **诚实覆盖披露（`covers` / `unpinned`）**：`unpinned` 字段完全由 `covers` 自动派生而非人工维护，且 `scaffold_id` 严格只哈希 `covers` 中列出的字段——**结构上杜绝了“号称锁定 9 项实际只锁 6 项”的虚假安全感**。例如 Golden Set 诚实报告锁定 8/9（`load_shape` 为 `unpinned`），所有 Subject 诚实报告锁定 0/2（仅哈希模型 ID 与服务格式，尚未解析底层权重文件 SHA）。
2. **反环境变量遗漏单测**：在 `evals` 支柱中，所有 `gBench` 源码、vendored 代码及 Docker 入口脚本读取的 `GBENCH_*` 环境变量，必须强制登记在 `RUN_SHAPING_*`（进入 `scaffold_id` 与 `--skip-existing` 复用校验，弃用别名统一映射为规范名）或 `NON_RUN_SHAPING_ENV`（明确注明 `infra`/`credential`/`diagnostic`/`internal`/`removed` 原因），否则**单元测试直接红灯**。新增任何旋钮都在提交 PR 当下被迫做出“是否影响测量”的显式决策。
3. **解决“内容哈希抖动 vs 手动版本号遗忘”的终极范式（`canonical_sync.py` 与 `GOLDEN_SCORING_FP`）**：
   - 直接把整个 Python 源文件做哈希会因无关重构/注释改动频繁打断历史对比序列；只靠人工更新版本号又极易被遗忘。
   - `gBench` 采用**“声明式版本驱动 ID + AST 指纹门禁强制审核”**的混合机制：
     - 对 86 套学术评测，`scaffold_id` 仅纳入 `CANONICAL_SYNC` 与共享模块 `SHARED_SYNC`（通过 `DEPENDS_ON` 传递依赖，改一次 `base.py` 自动联动所有依赖套件）中显式声明的四项锚点（`synced` 日期、`revision` 上游 Commit/版本、`dataset`、`checksum`）；
     - 同时在 `canonical_sync.py` 末尾自动生成 `CODE_FP`（对剥离 Docstring/注释后的 Python AST、私有导入模块、数据目录及对应 Dockerfiles/约束文件计算的跨 Python 版本确定性 SHA256）与 `FP_ANCHORS`；
     - CI 门禁（`.github/workflows/canonical-sync-gate.yml` 运行 `--check-bump --base <git ref>`）强制要求：**任何引起 `CODE_FP` 变动的代码修改，必须要么更新声明式锚点（从而推进 `scaffold_id`），要么在 `VERDICT_PRESERVING` 中显式登记新指纹与“不影响判分”的理由**，否则禁止合并！Golden Set 亦同理：`SCORING_VERSION`（当前 v5）人工晋升驱动 ID，`GOLDEN_SCORING_FP` 单测在判分函数变动时强制提醒复核。
4. **追加式变更日志与无依赖策略门禁**：修改 Golden Set 用例必须同步升级 `meta.version` 并在只许追加（append-only）的 `meta.changelog` 中写明理由（`meta.changelog` 本身被排除在哈希外防循环依赖）；CI 门禁 `scripts/check_golden_changelog.py` 与 `gbench/canonical.py` 刻意放在 `gbench.core` 之外、**零第三方依赖（纯 stdlib）**，并共用同一套 `canonical_json`（排序键、整数转浮点归一化），使得纯缩进格式化绝不会误报。文档中点明了一条极具洞察的工程铁律：**“一个会因缺依赖或格式微调就报红的策略门禁，最终一定会被团队关掉。”**
5. **严禁自动追新分支（Manual Promotion Only）**：GemmaClaw 默认锁死具体 Commit SHA（如 `d8bc6989`），严禁将 `"main"` 等浮动分支名作为默认锚点（否则同一字符串下周已指向新代码），且刻意**不写自动升级脚本**——每一次裁判或基准版本晋升都必须是一次有 Code Review 留痕的人工决策。

### 2. Hard-Error over Silent-Zero、时间窗归因与 `leaderboard_comparable`

在判分与结果报告层，`gBench` 建立了一套近乎严苛的诚实契约（`docs/results.md`、`docs/quality.md`、`docs/eval-suites.md`）：

- **绝不输出伪 0 分（Withheld / Infra-Required）**：凡基建缺失、Docker 镜像未备、API Key 无效、或某次运行所有场景均遭 Harness 错误污染而无剩余可评样本时，一律硬报错 `infra_required` 或将 `pass_rate` / `accuracy` 记为 `null`（CLI 打印 `withheld`），**绝不退化为 0 分或启用低保真替代指标**（已直接下架早期的文本替代版 `cybergym`）。
- **三态退出码优先级**：严格区分 `0`（全部支柱成功）、`1`（**模型裁决失败**，即 Golden Set 有未通过用例）、`2`（**Harness/基建故障**，含 `INFRA REQUIRED`、`ERROR`、`TIMEOUT`、端点不可达、显存/GPU 拒跑、分片不完整）。明确规定 **`2` 优先级高于 `1`**——绝不让基建崩溃背着“模型失败”的锅。
- **精细化 HTTP 状态分流与时间窗错误归因（`docs/quality.md`）**：
  - 在 Relay 层明确切分“模型错”与“基建错”：模型端点的 `400`/`422`（超长或非法请求）归为模型侧；但套件自身发出的 `401`/`403`/`408`/`429`/`5xx` 以及非 `400/422` 的 `4xx`（例如端点以不同模型名部署导致的 `404`）、Gemini 辅助模型的 `4xx/5xx`、`SAFETY`/`RECITATION`/`NO_IMAGE` 无答案回复、`MAX_TOKENS` 截断、流中断、Worker 框架崩溃一律记作 `harness_errors`。
  - **±1 秒时间窗精准剔除**：由于每个 GemmaClaw 场景在独立 Worker 中运行并记录 `[startedAt, finishedAt]`，Relay 将每次 Harness 错误的时间戳与所有场景窗口（左右各扩 1 秒）比对，把命中错误窗口的场景无论通过与否一律移入 `harness_error_scenarios` 并**从总分母剔除**；若出现无法落入任何单一场景窗口的 `unattributed_harness_errors`，则直接**整次运行 `withheld`**（宁可不报分，也不报可能已被污染的分数）。
- **显式可比性标注（`leaderboard_comparable`）**：凡出现子集采样（`--eval-limit`）、单分片运行、自裁判、替代搜索/嵌入/辅助模型（如用 Gemini Google Search 替代 BFCL 的 SerpAPI/DuckDuckGo 或替代 MCP-Atlas 的 4 个搜索服务、用 `gemini-embedding-001` 替代 TAU-3 的 `text-embedding-3-large`）、中继代填 `max_tokens` 或存在 Harness 错误，结果一律自动标记 `leaderboard_comparable: false` 并在 `leaderboard_comparable_reason` 数组中逐条列明原因。

### 3. 双边存在断言、Chat-Template 孪生诊断对与离线模板校验

在确定性规则判分与部署诊断方面，`docs/golden-set.md` 与 `tools/template_checks/README.md` 提供了三层极具巧思的判分与自检机制：

1. **双边存在断言与标点/边界归一化**：
   - Golden Set 的字符串匹配（`contains_all`、`refusal`）强制采用**双边断言**：既必须命中 `expected_outputs`，又必须**不包含** `expected_not_contains`（防止模型通过复述题面或吐出免责声明夹带答案蒙混过关）；
   - `SCORING_VERSION` v5 统一将弯引号/变体撇号（`U+2018`、`U+2019`、`U+02BC`、`U+FF07`）归一化为 ASCII `'`，解决“模型写 `can’t` 而规则查 `can't` 导致拒答漏检或禁词逃逸”的经典坑；
   - 自定义 JSONL 评测（`custom_jsonl`）严控 `eval_type`（非法值直接停机，绝不静默回退到 `contains`）：`contains` 强制整词边界匹配（防 `4` 误命中 `14`），`numeric` 采用 `1e-4` 容差并将带逗号数字按千分位（`299,792,458`）与列表（`85,90,100`）双路径解析。
2. **Chat-Template 敏感孪生对照对（隔离“模板坏了”与“模型弱了”）**：
   - 专门设计 2 组、共 4 条对照用例：`template_tool_response`（含 `assistant.tool_calls` 与 `tool` 回放并通过 `tool_call_id` 关联）与 `template_multi_turn`（5 轮交替对话解析“第二个仓库”），各自配对一条语义完全等价、但打包在单个纯文本 User 轮次中的对照题 `*_twin`（由单测 `test_template_subset_is_paired` 强制保证二者断言完全一致且孪生题保持单轮无工具无媒体）：

| 敏感题（多轮 / Tool 回放） | 孪生对照题（单轮纯文本） | 精准归因诊断 |
| :---: | :---: | :--- |
| PASS | PASS | 服务端对话模板序列化健康 |
| **FAIL** | **PASS** | 模型具备读取并解答能力，**故障定位于服务端 Chat Template 序列化丢失/错位** |
| FAIL | FAIL | 模型本身无法回答该题，不归咎于对话模板 |

3. **运行时动态提取模板泄漏词表 + 离线 Jinja 一致性测试**：
   - 为捕获反向故障（模板未能消费定界符而把脚手架吐进可见回复），`SCORING_VERSION` v3/v4 在运行期直接读取被测模型自身 Tokenizer 的全部特殊 Token 与模板内出现的新增 Token（`forbid_chat_template_tokens`），外加自定义 `--chat-template` 中形如 `<|...|>` 或含下划线 `<start_of_turn>` 的字面定界符（`template_literal_delimiters`），自动排除纯空白/单字符/纯字母数字下划线（防误杀正常答案），并在结果 `chat_template_leak_check` 留痕；**若 Tokenizer 加载失败或提取为空，直接报 Harness 错误，绝不跳过放行**。
   - 针对“在线孪生对只能报坏、不能定位哪一行坏”的局限，仓库另在 `tools/template_checks/test_chat_template_gemma4.py` 提供无 GPU 离线校验：在沙箱 Jinja 环境中渲染 `chat_template.jinja` 并与训练期序列化库 `google-deepmind/dialog` 逐项比对（覆盖 Turn 包裹、合并、工具声明/调用/回放、Thinking 通道、多模态占位符与续写）。48 项检查中 29 项必过、19 项标注 **`xfail(strict=True)`**（标记已发布模板的已知缺口——一旦新模板修复缺口即报 XPASS 强制更新标记，彻底防止“过期预期失败标记悄悄撒谎”）。

### 4. `EndpointRelay` 测量卫生与统计稳健性（压测与重复性）

从 Judge 审计“评测流水线本身是否诚实”的角度，`gBench` 在流量与统计层还补上了几处极易被忽视的漏洞：

- **流量层审计（`docs/relay.md`）**：除进度心跳（含 `vllm:kv_cache_usage_perc`）外，中继逐条记录 `shape_check`（检测发往端点的 `temperature`、`enable_thinking`、`max_tokens` 是否偷偷偏离配置）、统计 `client_close_ages` 捕捉 600 s/1800 s/3660 s 隐藏客户端断连，并以实证警示“不要为了看流式进度就擅自把非流式请求改成流式重组”（vLLM 0.26.1rc1 13 组对照中 2 组输出出现正文尾换行和 `finish_reason` 语义分歧）。
- **统计稳健性与防虚假精度（`docs/performance.md`、`gbench/analysis/perf_sweep.py`）**：
  - 重复性门禁计算多轮迭代的变异系数 $\text{CV} = (\text{Std}/\text{Mean})\times 100\%$（默认 `<= 5%` 有效、`5%–10%` 偏高告警、`> 10%` 判定无效）；遇到真实动态长度数据集（`chat-like`/`custom`/`hf`）时自动把重复性判据从 `requests/s` 切换为 `output tokens/s`，避免因样本长度波动造成误报。
  - 开环压力扫测坚决**不在 `[pass, fail]` 区间内做线性插值**，以多轮重复的下中位数（lower median）作为主指标；当各轮重复结果之差小于单个 2× 步长网格时显式标记 `spread_below_step = true` 并拒绝报出 CV/CI（**拒绝虚假精度**）；通过前后双采样 `drained()`（同时核查引擎队列归零与 `request_success`/`prompt_tokens` 静止）与 `foreign_requests()` 检测第三方外来流量干扰，防止共享推理机上的“脏测结果”混入报告。

## 四、实证案例、暴露的真实失真与方法局限

`gBench` 文档通过多组真实工程审计量化展示了上述机制抓出的典型测量失真：

1. **隐藏客户端超时污染（2026-10-10，84 套件 `--eval-limit 5`）**：SWE-agent 底层 `litellm 1.87` 静默执行 600 s 超时并触发 OpenAI SDK 3 次重试，中继记录至少 **12 次**合法长解码在 600 s 被客户端强行切断丢弃重采，且原评测报告中毫无痕迹。
2. **无密钥端点漏挂中继引发的超窗失真（2026-10-11 `--smoke`）**：因早期仅在端点带 Key 时启动中继，导致 `aider_polyglot` 无 `max_tokens` 约束单条回复跑满 262,144 上下文（1,738 s）并在早期宽松形检下误报 PASS；全面强制挂载中继并收紧 `request shape` 规则后彻底堵住漏洞。
3. **流式重组语义漂移实证（2026-10-11，vLLM 0.26.1rc1，`gemma-4-26B-A4B-it`，T=0）**：13 组完全一致的请求虽产出 100% 相同的 Token ID，但流式重组版在“工具调用前正文尾换行”与“`tool_choice=required` 的 `finish_reason`（`stop` vs `tool_calls`）”两处偏离原生非流式输出——这足以改变下游 Agent 解析器的状态转移分支，因而被定性为不可比操作。
4. **Docker 子网池耗尽制造伪低分**：默认 31 子网耗尽导致 `terminal_bench` 69/89 题空轨迹崩溃却报出 6.74% 的虚假能力地板。

**诚实披露的方法边界与局限**：
1. **Chat-Template 孪生隔离属结构性论证而非定量注入实验**：`docs/golden-set.md` 明确坦承，尚未在真实模型权重上故意注入多种损坏模板来定量标定孪生对的误报率/漏报率，其有效性依赖孪生题维持单轮纯文本极简形态的逻辑假设。
2. **远程端点黑盒与权重哈希缺口**：面对 `--remote-endpoint`，`serving_environment` 只能哈希端点地址而无法审计服务端量化/引擎版本；`subject_id` 亦不校验权重文件 SHA，同一模型 ID 若被云端静默热更，`subject_id` 不会告警。
3. **外部辅助/搜索模型替换的对齐折中**：`bfcl`、`mcp_atlas`、`tau3` 与 `quality` 为统一接入 Gemini API 而替换了上游 SerpAPI/OpenAI 组件，虽然忠实标示 `leaderboard_comparable = false`，但跨社区直接对标原榜分数仍需复原上游原依赖。

## 五、对我们评测数据集与 Judge 设计的启发（Judge 视角）

### 1. 将“双哈希契约 + AST 指纹门禁”引入 Judge 版本治理，杜绝判分器静默漂移

- **论文锚点**：`gBench` 用 `(subject_id, scaffold_id)` 严守“仅固定 `scaffold_id` 移动 `subject_id` 方可横向比模型”，并用 `canonical_sync.py` 的“声明式版本驱动 ID + AST `CODE_FP` / `VERDICT_PRESERVING` CI 门禁 + 环境变量全量登记单测”完美平衡了防抖动与防遗漏。
- **我们的落地做法**：在 AutoBench 的 Judge 平台中，每一份评测分数都必须附带一个机器生成的 **`judge_scaffold_id`**，至少哈希：判分脚本/Rubric 声明版本、裁判模型级联及温度、解码与最大输出预算、数据集内容哈希与所有生效的 `RUN_SHAPING` 环境变量。在仓库 CI 中部署零依赖（纯 stdlib）的 AST 指纹检查与 `meta.changelog` 门禁：凡改动判分逻辑、提取正则或 Rubric 提示词，PR 必须显式表态“升级判分版本（切断旧榜直接拼接）”或“声明 `VERDICT_PRESERVING` 并经人工复核”；严禁在判分脚本里写死浮动分支名或自动拉取最新裁判模板。
- **适用边界与避坑警示**：不要把整个仓库的 Git Commit SHA 直接塞进 `judge_scaffold_id`（`docs/scaffold-versioning.md` 明确警示这会导致无关改文档也使全量历史失效，从而让 ID 失去信息量）；同时必须像 `gBench` 那样把所有未锁定的盲区（如远程闭源 API 的黑盒后端版本）显式写入 `unpinned` 与 `leaderboard_comparable_reason`，做到“覆盖范围绝对诚实”。

### 2. 建立硬性“三态裁决与时间窗污染剔除”：严禁任何基建错污染模型/题目得分

- **论文锚点**：`gBench` 推行 Hard-Error over Silent-Zero（宁可 `withheld`/`infra_required` 绝不伪 0 分）、退出码 `2`（Harness 错）压倒 `1`（模型错）、HTTP `400/422` 与 `404/429/5xx` 归因分流，以及 GemmaClaw 套件中针对 Relay/Forwarder 故障的 **±1 秒时间窗剔除与未归因故障全盘扣留**机制。
- **我们的落地做法**：在评估新数据集质量（如计算题目通过率、区分度）或给模型出榜时，Judge 层必须将结果从二值（Pass/Fail）升级为**三态（Pass / Fail / Infra-Withheld）**：
  1. 凡裁判 API 限流/安全拒答/截断（`MAX_TOKENS`）、沙箱子网/磁盘不足、环境构建失败、外部工具服务挂掉，一律标记 `infra_error` 移出分母，绝不记 0 分；
  2. 对异步/长程多步任务，按事件时间戳将中继或外部服务抖动精确映射至受影响的样本/试次；若故障无法归因到具体样本且超阈值，整批指标必须 `withheld` 并报警重跑；
  3. 当我们在自动筛选难题（寻找 Pass@1 极低的高难度题）时，这一步尤为关键——否则 Judge 会把“因基建崩溃或工具超时导致全员 0 分的坏题”误当作“超级难题”放进黄金题库！
- **适用边界与避坑警示**：必须警惕“过度归因到基建错”带来的反向漏洞——例如模型故意生成超长上下文或非法 JSON 触发服务端 `400`/`422`、或在沙箱内自己写死循环导致执行超时，这些属于模型能力失败而非基建错，必须像 `gBench` 那样按错误码与错误源做精细白名单切分。

### 3. 在正式评测前加装“低成本孪生诊断探针 + 运行时模板泄漏自检”，先排雷再打分

- **论文锚点**：`gBench` Golden Set 通过“多轮/工具调用 vs 单轮纯文本孪生对”隔离推理服务端 Chat Template 故障，在运行期从被测模型 Tokenizer 动态提取定界符查模板泄漏，并用无 GPU 的 `xfail(strict=True)` 离线模板单测在发版前卡点。
- **我们的落地做法**：每当我们要评估一个新开源模型（尤其采用自定义推理框架或新量化格式）在多轮 Agent / 工具调用 / 思维链基准上的表现前，Judge 流水线应自动执行一套耗时不到 1 分钟的 **Deployment Sanity Check**：（1）跑 2–4 对“带工具回放/多轮上下文 vs 单轮等价纯文本”的孪生题，一旦出现敏感题挂、孪生题过即直接熔断报警，拒绝出榜；（2）动态扫描模型可见输出中是否泄漏其 Tokenizer 特殊 Token 或推理通道定界符；（3）将 `--reasoning-parser` 缺失导致思维链混入最终答案的情况显式拦截（`docs/distributed-gbench.md` 特别提醒这是 `--thinking` 评测的头号杀手）。
- **适用边界与避坑警示**：孪生对需要靠单元测试长期冻结结构等价性（防日后修改拉大两侧难度差）；对于纯闭源黑盒 API 无法加载本地 Tokenizer 的情形，无法做动态特殊 Token 提取，可退化为常见家族定界符正则集合加人工抽检。

### 4. 用“双边存在断言 + 标点/边界归一化 + 拒绝非法回退”加固确定性规则裁判

- **论文锚点**：`gBench` Golden Set 与 `custom_jsonl` 展示了确定性规则裁判最容易踩的四类真实深坑：只查正例不查禁词导致“废话夹带/自我否定蒙混过关”、弯引号 `U+2019` 绕过 `can't` 拒答/禁词检测、子串匹配让 `4` 误命中 `14`、数字千分位逗号与列表逗号歧义，以及未知 `eval_type` 静默回退到宽松匹配。
- **我们的落地做法**：审校或自动生成数据集的确定性 Verifier 时，应将其固化为 Judge 静态审计清单：（1）字符串规则尽量写成双边形式（`must_contain` + `must_not_contain`），尤其在安全拒答、多选题和短答案题中；（2）在进入匹配前统一做 Unicode 标点/弯引号与空白归一化，数字/关键词匹配默认启用词边界与千分位兼容解析；（3）任何判分配置字段拼写错误或缺失真值必须立刻硬报错，禁止静默降级为模糊匹配。
- **适用边界与避坑警示**：双边禁词表切忌过度膨胀（否则易造成合法解释性回复的假阴性，如模型先排除错误选项 B 再选 A 却因包含 B 触发禁词）；因此禁词表只应用于“明确互斥的幻觉、模板泄漏串或违禁代码片段”，且应配对少量已知正反例做单测验证。

### 5. 对评测流水线本身执行“传输层与统计层审计”：防隐藏超时、流式偏差与外来负载污染

- **论文锚点**：`gBench` 通过 `EndpointRelay` 抓出 `litellm` 600 s 隐藏客户端断连（`client_close_ages`）和 vLLM 流式重组 2 类语义偏差；在性能与重复性统计中引入 `CV` 门禁、`spread_below_step` 拒绝虚假精度，以及 `foreign_requests()` 检测共享推理机上的外来干扰流量。
- **我们的落地做法**：Judge 不仅要审模型和题目，还要**审评测运行记录（Run Audit）**：（1）对任何长程 Agent 或高思考预算评测，强制拉取代理层断连时长分布与 `shape_check` 报告，若发现 600 s / 1800 s 断连尖峰或 `temperature`/`enable_thinking`/`max_tokens` 违例率非零，直接标红为“受污染运行”；（2）严禁评测网关在未验证字节等价性的情况下擅自改写流式/非流式传输模式；（3）涉及时延、吞吐或带时间预算的评测，必须检查采样区间是否存在并发争抢或外来流量，并在网格分辨率不足以支撑误差棒时诚实报告区间而非伪造置信区间。
- **适用边界与避坑警示**：完整流量审计要求所有模型请求经过统一代理或录制 Tap，对于极少数内置硬编码端点、绕过代理直连外部服务的第三方 Agent 框架，需在 preflight/smoke 阶段通过校验 `tap` 命中请求数是否为 0 来及时发现“旁路逃逸”。

## 六、原始资料与溯源

- 官方开源仓库：[google-deepmind/gbench](https://github.com/google-deepmind/gbench)（Apache-2.0，2026）
- 核验的一手核心架构文档与源码：
  - [`README.md`](https://github.com/google-deepmind/gbench/blob/main/README.md) · [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md)（11 字段双哈希契约、`canonical_sync.py` AST 门禁与追加式变更日志）
  - [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md) · [`tools/template_checks/README.md`](https://github.com/google-deepmind/gbench/blob/main/tools/template_checks/README.md)（双边存在断言、Chat-Template 孪生隔离对、运行时 Tokenizer 泄漏检与 `xfail(strict=True)` 离线模板单测）
  - [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md) · [`docs/quality.md`](https://github.com/google-deepmind/gbench/blob/main/docs/quality.md)（三态退出码、±1 s 时间窗错误归因、`withheld` 扣留与 `leaderboard_comparable`）
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md) · [`docs/smoke.md`](https://github.com/google-deepmind/gbench/blob/main/docs/smoke.md) · [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md)
  - [`docs/performance.md`](https://github.com/google-deepmind/gbench/blob/main/docs/performance.md) · [`docs/distributed-gbench.md`](https://github.com/google-deepmind/gbench/blob/main/docs/distributed-gbench.md) · [`docs/evals/docker-sandboxes.md`](https://github.com/google-deepmind/gbench/blob/main/docs/evals/docker-sandboxes.md) · [`gbench/analysis/perf_sweep.py`](https://github.com/google-deepmind/gbench/blob/main/gbench/analysis/perf_sweep.py)
- 原始收集表溯源：[`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- 查阅范围说明：全文直接拉取并核验上述所有一手 Markdown 文档与核心 Python 模块源码，文中所有契约字段、版本号演进（`SCORING_VERSION` v2–v5）、实测对照表与局限边界均严格忠实于仓库一手记录。
