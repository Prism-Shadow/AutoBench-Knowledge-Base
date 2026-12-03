---
title: 'gBench: Performance and Capability Benchmarks for Open Models'
short_name: gBench
year: 2026
authors: Google DeepMind (Luciano Martins, Frank Li)
tags:
- 沙箱与 Runtime
- 行为探针与筛选
category: 19-auto-benchmark
one_liner: DeepMind 开放模型统一评测与压测基座，以进度中继、双 UID 无密沙箱与并行编排消除隐性失真。
links:
  code: https://github.com/google-deepmind/gbench
---

# gBench: Performance and Capability Benchmarks for Open Models

[English](./gbench.md) | **中文**

> **核心提要**：`gBench` 是 Google DeepMind 于 2026 年开源（Apache-2.0）的开放权重 LLM/VLM 一体化能力评测与服务压测工程基座。它通过统一的 OpenAI 兼容 `/v1` 接口打通了**四大支柱**——86 套规范学术与 Agent 评测套件（外加 2 套需显式点名的重型容器套件）、16 例确定性 Golden Set 部署冒烟集（内置 Chat-Template 孪生隔离对）、60 场景 GemmaClaw 多轮 Agent 质量套件以及带 P99 SLO 认证的开环服务压力测试。从数据集与 Benchmark 构建运行时的视角看，`gBench` 的核心工程价值不在于提出单一新题库，而在于系统性解决了大规模 Agent/多模态基准落地时最隐蔽的基础设施失真：用**进度驱动的 `EndpointRelay`** 取代会截断长解码的固定硬超时，用**双 UID 断网容器 + Unix Socket 宿主机密钥中继**根绝 Agent 窃密，用**全依赖快照锁定的本地 Docker 镜像与池化调度器**（`--preflight` / `--smoke` / `--parallel-suites` / `--shard`）将 84+ 套件的 783 分钟串行扫测工程化为可复现、可审计、可分布式扩展的生产级运行时。

## 一、研究动机与核心问题：为什么开放模型评测总是“测不准”

在 `docs/GOSPEL.md` 中，Google DeepMind 团队直指开放权重模型发版与上线前的一个结构性盲区：工程团队需要同时回答两个耦合的问题——**“在这套硬件与推理引擎配置下能跑多快？”**以及**“在这个并发与服务配置下，模型推理与工具调用是否依然正确？”**。但在实际研发中，这两件事长期被三道割裂所破坏：

1. **性能工具与能力脚本彼此独立**：吞吐/延迟工具（如 `vllm bench serve`）只报告 tokens/s 与 TTFT，学术评测脚手架只报告静态数据集准确率，两者使用不同的服务参数、上下文长度与解码模板，导致无法验证“高并发或新推理优化上线后是否破坏了推理正确性或工具调用”。
2. **评测脚本紧耦合单一推理后端**：多数基准硬编码特定 SDK 或本地 HuggingFace 推理，切换 vLLM、Ollama 或 Cloud Run 托管服务就得重写脚手架。
3. **资源档位、运行环境与隐性超时无人约束**：缺乏统一的 GPU 规格校验与负载形态定义，导致跨硬件分数不可比；更致命的是，在大规模 Agent 基准扫测中，底层客户端隐藏的 600 秒超时、Docker 默认仅 31 个子网的地址池耗尽、多套件端口冲突、推理服务端 Chat Template 静默损坏等基础设施故障，往往在没有任何告警的情况下被记作模型 **0 分**，严重污染评测结论。

`gBench` 的总体设计哲学是**“将脚手架（Scaffold）与运行时环境视作与模型权重同等重要的一等公民”**：所有支柱共用同一套 `/v1` 协议面、同一套 `(subject_id, scaffold_id)` 双哈希契约，以及同一套“基建出错绝不静默输出 0 分”的诚实工程纪律。

## 二、系统总览：统一 `/v1` 接口与四支柱架构

`gBench` 既可自动拉起、监控、清理本地 vLLM 服务，也可通过 `--remote-endpoint <URL>/v1` 对接任意外部 OpenAI 兼容端点（已验证 vLLM、Ollama 与 Cloud Run）。其总体分层架构如下：

```text
+===================================================================================+
|                      gBench CLI / Pool Orchestrator / Web UI                      |
|   --preflight (30s 预检)  |  --smoke (单样本探活)  |  --parallel-suites / --shard   |
+===================================================================================+
         |                          |                         |                |
         v                          v                         v                v
+-----------------+      +--------------------+     +------------------+  +-------------+
| Tier 1: 学术评测 |      | Tier 2: Golden Set |     | Tier 3: Agent QA |  | 服务性能压测 |
| 86(+2) 套基准    |      | 16 项确定性冒烟集   |     | GemmaClaw 60场景 |  | 吞吐/延迟/SLO|
| 6大能力支柱      |      | 含模板孪生隔离对    |     | 双UID断网容器     |  | 泊松开环扫测  |
+-----------------+      +--------------------+     +------------------+  +-------------+
         |                          |                         |                |
         +----------+---------------+------------+------------+                |
                    |                            |                             |
                    v                            v                             |
         +---------------------+     +-------------------------+               |
         |    EndpointRelay    |     |   Unix Socket Key Relay |               |
         | 进度时钟/形检/探针   |     | (Gemini/端点密钥驻留宿主)|               |
         +---------------------+     +-------------------------+               |
                    |                            |                             |
                    +-------------+--------------+-----------------------------+
                                  v
+===================================================================================+
|                    OpenAI-Compatible REST API (/v1)                               |
|  Mode A: 本地托管 vLLM（自动读 config.json 校验 GPU/TPU 档位与超时）                |
|  Mode B: 外部端点（--remote-endpoint，支持 GKE 多 Pod 轮询代理 async_proxy.py）     |
+===================================================================================+
```

### 1. 模型自动发现、硬件档位校验与上下文隔离

`gBench` 不维护静态模型白名单，而是直接解析 HuggingFace `config.json` 自动抽取总参数量（`total_params_b`）、MoE 拓扑（`num_local_experts`、`num_experts_per_tok`）、多模态标志（`vision_config`）与最大位置编码长度（`max_position_embeddings`），据此执行三项硬件运行时防护：

- **GPU 推荐档位与强制校验（`validate_gpu_config`）**：按 80 GB 数据中心卡（BF16/FP16 权重按 2.0 B/param 估算，FP8/INT8 1.0 B，INT4 0.5 B）划分基准档位：`<= 20B` 推荐 1 GPU（TP=1）、`20.1B–80B` 推荐 2 GPUs（TP=2）、`> 80B` 推荐 8 GPUs（TP=8）。本地运行必须显式传入 `--num-gpus`（仅允许 1/2/4/8/16）；偏离档位会告警，显存装不下或空闲 GPU（无计算进程且至少 80% 显存空闲）不足则直接拒绝执行；支持通过 `--gpus` 按索引或 UUID 绑定设备（设置 `CUDA_DEVICE_ORDER=PCI_BUS_ID`），并原生兼容 Cloud TPU（`TPU_ACCELERATOR_TYPE`）与 vLLM 外部平台插件（`vllm.platform_plugins`）。
- **随规模自适应的启动超时**：考虑大模型权重并行加载与 CUDA Graph 编译耗时，本地服务启动超时动态计算为：
  $$\text{TimeoutSeconds} = \max\Big(600,\ \min\big(3600,\ (300 + 10 \times \text{params\_b}) \times 3 \times (1.3 \text{ if MoE else } 1.0)\big)\Big)$$
  Cloud TPU 因需针对不同 batch shape 编译 XLA 程序，在此基础上再乘 3 倍（封顶 7,200 s）。
- **性能服务与能力服务的环境解耦**：性能压测服务固定 `max_model_len=4096`（或按 `--campaign` 精确配额）、显式关闭 Prefix Caching，且为每条请求注入单次运行随机盐（nonce）与每张图像独立编码，彻底消除缓存命中带来的吞吐虚高；而能力评测/质量/Golden Set 服务则开放模型原生上下文窗口（如 Gemma 4 的 128K/256K）、保持 Prefix Caching 开启，并默认传入 `--max-logprobs 100` 以满足 `mmlu`（`logprobs=100`）协议要求。

### 2. 三层能力评测体系与服务压测支柱

| 支柱 | 规模与入口 | 任务形态与运行时机制 |
| :--- | :--- | :--- |
| **Tier 1：学术与领域评测** | `--evals all` 含 **86 套**规范 Python 套件 + **2 套**重型显式点名套件（`ui_control_osworld`、`swe_lancer`） | 横跨 6 大能力支柱（通用知识与科学推理、数学与证明、编程与算法、长上下文与检索、工具调用与 Agent 工作流、多模态视觉与接地）；视觉题直接透传数据集原始字节（不做重编码）；支持 `--eval-plugins-dir` 动态插件与 `--eval-custom-jsonl` 零代码数据集。 |
| **Tier 2：Golden Set 冒烟集** | `--golden-only`，**16 项**确定性检查 | 覆盖代码执行（独立命名空间 `python_exec`）、数学、工具调用、纯 JSON、安全拒答、多模态视觉/音频（缺模态自动记 `not_applicable` 剔除分母）及 4 例 **Chat-Template 敏感孪生对**。 |
| **Tier 3：Agentic Quality** | `--quality-only`，锁定 GemmaClaw Commit（如 `d8bc6989` 对应 **60 场景**） | 测多轮工具调用、会话记忆检索与插件路由；在本地构建并缓存的 `gbench-quality` 断网 Docker 镜像中隔离执行；辅助模型、生图、Embedding 统一走宿主机 Gemini Relay，并在结果中记录 `gemini_calls`。 |
| **Serving & Stress 性能支柱** | `--campaign`（6 种生产负载）与 `--stress-test` 开环压测 | 6 种预定义负载：`chat-like`（ShareGPT V3）、`agentic`（8000/400）、`prefill-heavy`（8192/128）、`decode-heavy`（128/2048）、`mixed`（4096/1024）、`long-decode`（8192/8192）；开环泊松压测按 2 倍步进探测 `[pass, fail]` 区间，再用 ≥1,099 请求（实发约 1,400 请求）的 P99 SLO 认证队列认证最大可持续 QPS（精度 ±9%）。 |

值得注意的是，2 套极具宿主侵入性的重型套件被刻意排除在 `--evals all` 之外、仅在显式点名时运行：`ui_control_osworld` 需要 `/dev/kvm` 嵌套虚拟化与 Ubuntu `qcow2` 镜像（常见 GPU 推理机通常不具备）；`swe_lancer` 不仅需拉取约 **1.3 TB** 任务镜像，其上游 harness 还会修改宿主机 `DOCKER-USER` iptables 规则。另有 `lmarena_web_agent`（待用规范 WebArena 替代）与 `cybergym`（已移除原文本替代版）被直接注销并仅挂于 Roadmap，严格贯彻“宁缺毋滥、绝不用伪替代品凑数”。

## 三、核心运行时与沙箱机制深度拆解

### 1. `EndpointRelay`：面向长程 Agent 的五重反失真中继层

在 SWE-bench（Live / Pro / Multilingual / Multi-SWE / Verified）、Terminal-Bench 2.1、SkillsBench、TAU-2/3、ToolBench、GAIA2、WildClawBench、Aider Polyglot、BFCL v4 Agentic 等 15+ 套外部 Agent 套件中，上游 Harness 往往无法安全直连目标 `/v1` 端点（需注入密钥、思考开关、Token 预算或拦截异常超时）。`gBench` 在 `swebench_common.py` 中实现了统一的 `EndpointRelay` 代理层，提供五项关键运行时保障：

1. **以“真实进展时钟”替代“盲目硬超时”**：
   - 传统 600 s 或 3600 s 固定 Socket 超时既会误杀超长思考/超长上下文回复（262,144 tokens 在 120 tok/s 下空载即需 2,185 s，多套件并发共享服务时需 1.4–2.4 倍），又无法及时发现服务端死锁。
   - `EndpointRelay` 将“进展（Progress）”定义为两种可观测信号之一：（a）流式响应中每条真实 `data:` 事件（**刻意排除** vLLM 的 `: keep-alive` 空 SSE 注释）；（b）当请求连续 `IDLE_TIMEOUT_S`（默认 300 s）无自身事件时，每隔 `PROGRESS_CONFIRM_S`（30 s）双读 vLLM 根路径 `/metrics`，按每个数据并行（DP）Rank 核查引擎推进量：
     - Token 计数器组合：`vllm:generation_tokens_total + vllm:prompt_tokens_total + vllm:iteration_tokens_total_sum + vllm:prefix_cache_queries_total`；
     - **KV-Cache 占用指标 `vllm:kv_cache_usage_perc`**：关键洞察在于 vLLM 仅在吐出第一个输出 Token 时才累加 `prompt_tokens_total`，因此超长 Prefill 期间所有 Token 计数器纹丝不动，但每个 Prefill Chunk 都会分配 KV Block 使 `kv_cache_usage_perc` 持续变化！
   - 只要至少一个引擎在推进、且**没有任何持有请求（`running + waiting > 0`）的 DP 引擎停滞**，中继即判定服务端健康（处于排队、Prefill 或抢占重算中）并再宽限 300 s；一旦全停或任一有载 DP 引擎卡死，约 330 s 即精准熔断连接并返回 HTTP 504（`stalled_no_tokens`，归因于端点故障而非模型错误）。
   - 同时仍设动态总时长安全顶帽：`request_total_s = max(TIMEOUT_S, base.request_timeout_s(budget) + 120)`（按最低 8 tok/s 估算，65K 预算约 9,512 s，无预算按 262K 窗口约 34,088 s），防无限挂起。
2. **拆除隐藏客户端超时天花板与提前断连审计（`client_close_ages`）**：
   - 自动记录所有客户端在中继完整回传前提前关闭连接的请求存活时长，分桶统计（`<60`, `60-300`, `300-590`, `590-610`, `610-1790`, `1790-1810`, `1810-3600`, `>=3600` 秒），并对落入已知客户端隐式超时窗口（600 s ±10 s、1800 s ±10 s、3660 s ±10 s）的断连触发 `client_timeouts_suspected` 告警。
   - 同步重写各 SWE/Agent 客户端配置：将客户端超时显式设为 `relay_limit + 60 s`（TAU-2/3 反向设置 `relay_limit = client_timeout + 120 s`）并关闭底层 SDK 隐式传输重试（`AGENT_CLIENT_RETRIES = 0`），彻底杜绝客户端偷偷丢弃长解码再重采样。
3. **默认字节透传与流式重组偏差警示**：
   - 除非显式开启 `GBENCH_RELAY_STREAM_UPSTREAM=1`，中继不对非流式请求擅自改流式重组——因为实测发现 vLLM 流式路径与非流式路径并不字节等价（详述于第四节实证）。
4. **单轮跟进冒烟拦截（`smoke_replies=N`）**：
   - 在 `--smoke` 模式下，中继以会话首条 User 消息生成 `conversation_fingerprint`，放行该会话前 $N$（默认 1）次完整的 2xx 模型回复；当 Agent 解析回复、执行完工具/Shell 动作并带着**增长后的消息列表**发来下一轮请求时，中继直接拦截返回 HTTP 400 `GBENCH_SMOKE_STOP`（不发往模型也不计入上游错误），同时标记 `follow_up_arrived = true`（计入 `smoke_second_requests`）。如果下一轮消息列表没有增长（例如单纯重试），则计入 `stopped_without_growth`。借此可在几分钟内跑通 17+ 套重型 Agent 的真实端到端工具执行回路，无需耗时数小时跑完完整 Episode。
5. **非阻断式请求形态审计（`shape_check`）与自动补齐 `max_tokens`**：
   - 在请求发出前逐条审计 `temperature`、`chat_template_kwargs.enable_thinking` 与 `max_tokens` 是否匹配实验设定并记录违例样本；对于上游脚手架默认不传 `max_tokens` 的 17 套 Agent（`AGENT_MAX_TOKENS_SUITES`），中继默认自动补齐运行的 `--max-output-tokens`（防单个异常回复跑满 262K 窗口耗费半小时），同时在结果中如实登记 `max_tokens_from_run` 及 `leaderboard_comparable_reason`。

### 2. 纵深密钥隔离与最小权限容器安全模型

针对包含任意代码执行（`exec`）或 Shell 工具的 Agent 基准，`gBench` 展示了极为严谨的**无密钥泄漏（Zero-Key-Reach）沙箱工程**：

```text
+-----------------------------------------------------------------------+
|  Host (gBench 进程 — 唯一持有 GEMINI_API_KEY / VLLM_API_KEY / Token)  |
|   └─ Unix Domain Socket Relay (0711 目录, 校验 x-gbench-relay-token)   |
|       ├─ 仅放行 4 个指定 Gemini 模型 × 4 个指定方法 (POST, 限 64 MiB)  |
|       └─ 仅放行模型端点 POST /chat/completions, /completions, GET /models|
+----------------------------------^------------------------------------+
                                   | 只读挂载 /run/gbench-relay:ro
+==================================|====================================+
| Docker Container (gbench-quality): --network none --read-only         |
|  --cap-drop ALL --cap-add SETUID/SETGID --security-opt no-new-privs   |
|  --pids-limit 8192 --tmpfs /tmp,/home/qa (仅 lo 环回, 无外网/无元数据) |
|                                                                       |
|  [UID 10002: gbrelay]                     [UID 10001: qa]             |
|   quality_relay_forwarder.py   <--127.0.0.1:18431--  GemmaClaw Suite  |
|   (从 stdin pipe 接 token, 绝不落盘/不进env)       + 被测模型 Exec 工具 |
|   (qa 无法读取其 /proc/pid/environ|mem|maps|fd)   (无任何真实密钥)     |
+=======================================================================+
```

- **双 UID 进程隔离（`docs/quality.md`）**：容器以 `--network none`（彻底阻断外网与 `169.254.169.254` / `metadata.google.internal` 云元数据服务）和 `--read-only` 根文件系统启动；入口脚本以 root（仅保留 `SETUID`/`SETGID`）从 `stdin` 管道首行读入一次性 Relay Token（绝不出现在命令行参数、环境变量或文件中），用 `uid 10002 (gbrelay)` 拉起本地转发器监听 `127.0.0.1:18431`，再用 `uid 10001 (qa)` 启动评测套件与模型工具（切换用户即丢弃全部 Capabilities，配合 `no-new-privileges` 不可提权）。`tests/test_quality_isolation.py` 从容器内实测验证：`qa` 用户既读不到 `gbrelay` 的内存、环境变量与文件描述符，也无法向 `/opt/gemmaclaw` 或 `/usr` 写入（`EROFS`）。
- **构建期与宿主机侧防泄漏**：构建镜像前对 `git archive` 全量扫描是否夹带 Gemini 或端点密钥；宿主机侧 `git` 命令强制 `-c core.hooksPath=/dev/null -c core.fsmonitor=false` 禁用恶意仓库钩子，并剥离数十类常见云/LLM 凭据环境变量；容器结束后仅用 `docker cp` 将指定路径的常规 JSON 文件（跳过符号链接与 >64 MiB 文件）读入内存解析，**绝不在宿主机落盘或执行容器内任何产物**。
- **工具容器与凭据服务容器分离（`mcp_atlas`、`mcp_bench`）**：对于需要第三方 API Key 的 MCP 服务器（如 `mcp_atlas` 的 35/36 个本地 MCP 服务、`mcp_bench` 的 28 个真实 MCP 服务，开跑前强制 28/28 连通且工具列表可读），所有外部服务凭据严格注入独立的 **Credentialed-Servers 容器**（无 Shell、无代码执行、无文件读写工具），与被测模型运行 Shell/代码工具的容器物理隔离；裁判所用 Gemini Key 同样永不进入任何容器。

### 3. 可复现镜像构建、Docker 网络池治理与大规模并发编排

为让 86 套异构基准在多机、长时间扫测中稳定复现，`gBench` 在镜像与编排层打磨了四套关键基础设施：

1. **全链路快照级镜像钉死（`docs/evals/docker-sandboxes.md`）**：所有本地镜像均基于 `@sha256:...` 摘要钉死基础镜像；核心 SWE/Agent 镜像（`gbench-mini-swe-agent-v2`、`gbench-swe-bench-pro-v2`、`gbench-wildclawbench`、`gbench-skillsbench`、`gbench-swebench-v5` 等）不仅使用约束文件或 `uv.lock` 锁死 Python 包，甚至将 Ubuntu/Debian 系统包锁死至精确快照时间点（如 `20260925T120000Z`）、将 npm/uv 依赖解析截断至精确时间戳（如 `NPM_CONFIG_BEFORE=2026-09-26T00:10:00Z`、`--exclude-newer 2026-10-10T19:31:32Z`），并将完整包清单固化在镜像内 `/opt/gbench/dpkg-versions.txt` 以便跨天比对。
2. **Docker 子网池耗尽防护（`--calibrate`）**：Docker 默认 `default-address-pools` 仅提供 **31 个子网**（且包含常与内网冲突的 `192.168.0.0/16`）。在并发启动 `terminal_bench` / `swe_bench_pro` / `swe_lancer`（每个试次创建一个 Compose 网络）时，极易耗尽子网池。`gBench` 披露的惨痛案例是：此前一次 `--sandboxes 32` 的 `terminal_bench` 运行因此静默丢失 **69/89 道题**，最终报出毫无意义的 **6.74%**。如今 `gbench --calibrate` 在开跑前自动核查 `Docker networks: N free of M`，若 `--sandboxes` 大于可用子网数则直接拒绝运行，并给出无冲突 `/14` 切 `/24`（1,024 子网）的 `daemon.json` 配置方案。
3. **三段式扫测工作流（`--preflight` → `--smoke` → `--parallel-suites N`）**：
   - `--preflight`：不发任何模型请求、不构建镜像，按资源家族串行化（避免 BFCL 与 BFCL-v4-agentic 并发写同一探针文件竞态失败）、跨家族多线程并发，约 **31 秒**完成 84 套前置条件核查（磁盘 ≥100 GB、Docker 守护进程、宿主机与容器桥接网络连通 `/v1/models`、本地镜像与外部 Key 校验）。
   - `--smoke`：在 `--preflight` 之后为每套拉起单样本子进程，通过透明录制代理 `smoke_tap.jsonl` 执行 8 阶段有序判定（`pre-check` → `hang`/`deadline` → `result` → `harness` → `reply` → `request shape` → `tool execution` → `scoring`），强制将 `accuracy` 置 `null` 并标 `smoke: true` 防误当成绩。
   - `--parallel-suites N`：每个套件独立子进程隔离（不共享工作目录、环境变量与崩溃域），按历史墙钟时长 `pool_durations.json` 执行**最长任务优先（LPT）调度**，叠加 **14 个资源冲突家族上限**（例如 `swe` 最多 2 并发防 Docker Socket 与磁盘过载、`gaia_ports` 限 1 防 `18789–18795` 端口冲突、`code_judge` 限 1 防 CPU 计时干扰、`long_context` 限 2 防 128K Prompt 挤爆 KV Cache、`search` 按 $k=\min(\text{selected}, N, 4)$ 自动切分 `GBENCH_SEARCH_MAX_RPS / k`）以及基于 vLLM `/metrics` 的**准入闸门**（`running + waiting < 48` 才放行下一套件）。
4. **确定性分布式切分与合并（`--shard I/N` & `--merge`）**：支持两类多机扩展——（a）“一客户端对多 Pod”：`vllm-gke.yaml` + `scripts/async_proxy.py` 轮询多个 GKE vLLM Pod（显式设 `--max-connections 0` 解除 aiohttp 默认 100 并发上限并提高进程文件描述符限制）；（b）“多节点分片再合并”：`--shard I/N` 对确定性有序样本列表做轮转切分，每条 Trace 附带 `global_idx` 与 `sample_key`，并靠独立时间戳目录 + `.gbench-run.lock` 排他锁防共享目录写脏；`--merge` 严查分片完整无重叠、校验 `scaffold_id` / Commit / `--eval-limit` 一致，对宏指标/语料指标套件（如 `lcb`、`coco_caption`、`tau2`、`terminal_bench` 等 24 套）调用专用 `merge_shards` 重算，缺片或冲突硬报退出码 2 且绝不落盘半成品。

## 四、实证工程验证、反直觉发现与系统边界

`gBench` 定位为工程基座仓库而非模型榜单论文，因此其文档中呈现的实证并非模型排名，而是用真实大规模扫测与对照实验直接检验反失真机制的有效性：

| 实证场景与日期 | 实验设置 | 暴露的隐性失真 / 关键发现 | 工程修复与量化效果 |
| :--- | :--- | :--- | :--- |
| **84 套全量冒烟扫测**（2026-10-09/10） | `--eval-limit 5`，先串行再手工分 3 路 | ① 串行耗时 **783 min**，7 个硬失败中有 5 个是缺 Key/镜像却跑到队尾才崩；② 手工 3 路被 `swe_bench_live` 阻塞 3 h 29 min，`gaia`/`gaia2`/`wildclawbench` 撞端口 `18789–18795`；③ `swe_agent` 底层 `litellm 1.87` 暗藏 **600 s** 客户端超时并重试 3 次，静默截断并重采样至少 **12 次**合法长解码；④ `skillsbench` 在 `--thinking` 下 `thinking_applied: false`。 | 推出 `--preflight`（31 s 扫清前置故障）、14 家族上限池调度器与 `EndpointRelay`；拆掉隐式 600 s 顶帽并监控 `client_close_ages`。 |
| **84 套端到端 `--smoke` 重放**（2026-10-11） | `--parallel-suites 8`（`smoke-10-11-031629`），Gemma-4-26B-A4B-it | 总套件累计耗时 269 min，墙钟 **42.4 min**（预检 37 s + 池 41.8 min）；瓶颈暴露出无密钥端点未启用中继，导致 `terminal_bench` 跑满 5 试次 × 17–32 轮耗时 2,285 s、`aider_polyglot` 无 `max_tokens` 跑满 262,144 上下文耗时 1,860 s。 | 取消中继的密钥门控（无密钥也强制启用中继）；修复后 `terminal_bench` 冒烟从 38 min 降至 **3.9 min**，调度器重放证实 12 并发为最优拐点（预期池耗时压至 **22.2 min**，并发峰值 ≤44 低于 48 闸门）。 |
| **超长 Prefill 进展误判实验**（2026-10-11） | vLLM 0.26.1rc1，`gemma-4-26B-A4B-it`（DP=2，T=0） | 182K 与 254K-token Prefill 期间，vLLM 所有 Token 计数器分别静止 **7.3 s** 与 **12.5 s**；缩窗实测（2 s 空闲 / 3 s 确认）将健康服务端误杀为 504 `stalled_no_tokens`。 | 引入 `vllm:kv_cache_usage_perc`（每 0.5 s 随分块 Prefill 变动），254K 请求在缩窗下从失败转为 **2/2 返回 200**。 |
| **流式重组等价性对照**（2026-10-11） | 13 组对照请求，同模型 T=0 对比原生非流式与流式重组 | 13 组虽然生成完全相同的 Token ID，但仍有 **2 组输出语义/格式不一致**：① 工具调用前带正文时，流式保留尾部 `"\n\n"` 而非流式裁掉；② `tool_choice="required"` + thinking 时，流式返回 `finish_reason="stop"` 而非流式返回 `"tool_calls"`。 | 将 `GBENCH_RELAY_STREAM_UPSTREAM` 设为默认关闭，坚持字节级透传，防止中继悄悄改变 Agent 看到的响应语义。 |
| **Docker 子网耗尽事故** | `terminal_bench` `--sandboxes 32` 默认 Docker 守护进程 | 默认 31 个子网耗尽导致 **69/89 道题**死于空轨迹 `RuntimeError`，早期统计直接记为 **6.74%** 的伪低分。 | 升级为 `completed_with_errors` 剥离分母 + `--calibrate` 开跑前硬拦。 |

**明确的系统局限与边界**：
1. **黑盒远程端点的不可穿透性**：经由 `--remote-endpoint` 测外部 API 时，`serving_environment` 只能哈希 Endpoint URL，无法锁定服务端真实的量化精度、引擎小版本或隐式软 Token 预算；同时 `subject_id` 仅哈希模型 ID 与格式，不解析底层权重文件的 SHA256。
2. **部分 Agent 套件对闭源依赖的 Gemini 替代**：如 `bfcl`/`mcp_atlas` 的搜索、`tau3` 的稠密嵌入与 `quality` 的辅助模型改走 Gemini API（虽忠实标为 `leaderboard_comparable = false`），若需严格复现原榜仍需接入上游原服务。
3. **非流式请求在多套件共享服务下的单点挂起盲区**：在 `--parallel-suites` / `--smoke` 场景中，当服务器持续为其他套件生成 Token 时，引擎级 `/metrics` 计数器仍在推进，因此单个非流式请求若在内部静默挂起，进展时钟无法将其与正常排队区分，只能交由外层总时长安全顶帽或 `GBENCH_SMOKE_DEADLINE_S` 兜底。
4. **强制终止后的嵌套 Compose 残留**：若 SIGTERM/超时中断了在容器内通过 Docker Socket 启动二级 `docker compose` 的 Harness（如 Harbor），二级容器与网络可能未及清理而残留，池管理器仅能告警提示清理命令。

## 五、对我们构建数据集与 Benchmark 的启发（Builder 视角）

### 1. 构建“三层过滤前的零成本验活漏斗”：把 `--preflight` 与 `smoke_replies=1` 嵌入造题流水线

- **论文锚点**：`gBench` 的 84 套全量扫测实证揭示，大规模评测中绝大多数崩溃都发生在基础设施与契约层（缺镜像、撞端口、环境变量失效、工具格式没接通），串行跑 783 分钟才在队尾暴露 0 分钟可查的故障；其解法是 31 秒零 LLM 调用的 `--preflight` + 基于 `EndpointRelay` 的单轮 `smoke_replies=1` 探针（确认 `follow_up_arrived`，将 38 分钟的 `terminal_bench` 压到 3.9 分钟）。
- **我们的落地做法**：当我们在 AutoBench 中自动合成一批新任务或新沙箱环境时，在投入昂贵的全量 rollout 筛选难度之前，应当强制跑两道廉价门禁：
  1. *静态与环境预检（Preflight）*：并发检查容器镜像、端口占用、可用 Docker 子网数、只读/可写挂载权限、必要数据文件与校验脚本可执行性；
  2. *1-Turn Action Loop 探活（Smoke Probe）*：架设轻量中继代理，仅让廉价参考模型完成第 1 轮输出并执行工具调用，一旦捕获第 2 轮消息列表长度有效增长（证明模型输出被正确解析、沙箱动作真正执行且观测成功回传）即立即返回自定义截断码结束 Episode。
- **适用边界与避坑警示**：正如 `docs/relay.md` 警示的，若某些 Agent 框架每轮重建整个 Prompt 而非追加对话历史（导致首条 User 消息发生变化），基于首条 User 消息哈希的 `conversation_fingerprint` 会失效，需改用显式 `X-Session-ID` 请求头；此外冒烟只验通路不验难度与可解性，冒烟结果必须强打 `smoke: true` 且禁止写入正式题库质量指标或复用缓存。

### 2. 对一切带代码/Shell 工具的合成环境，实行“双 UID 断网容器 + 宿主机凭据中继”

- **论文锚点**：`gBench` 的 `gbench-quality`（`--network none` + `--read-only` + `uid 10001 qa` / `uid 10002 gbrelay` 进程隔离 + stdin 传 Token + 严格路径/模型白名单转发）以及 `mcp_atlas`/`mcp_bench` 的“凭据服务容器与模型代码容器分离”，从架构根部封死了 Agent 通过读 `/proc`、环境变量或云元数据窃取外部 API Key 的路径。
- **我们的落地做法**：构建需要调用搜索 API、模拟用户 LLM、数据库或第三方 SaaS 的合成环境时，**绝对不要**把任何真实 API Key、代理密码或云凭据通过 `docker run -e` 注入模型可见容器。标准模板应为：（1）模型沙箱容器默认 `--network none`（或仅挂载单向 Unix Socket / 隔离桥接）；（2）所有真实密钥仅驻留在宿主机中继进程或独立无 Shell/无文件工具的凭据服务容器中；（3）沙箱产出的所有文件一律只作数据解析、不信任符号链接、限制单文件大小，绝不在宿主机执行。
- **适用边界与避坑警示**：并非所有依赖外部互联网的 Web Research 基准都能直接 `--network none`；此时必须配套 `container_guard` 类似的云元数据封禁核验（阻断 `169.254.169.254` 与宿主内网段），并通过白名单 HTTP 代理控制出网域名，同时在构建镜像前扫描仓库夹带密钥并禁用 `git hooks`。

### 3. 用“进展时钟 + 隐藏客户端超时审计”保护长程/高思考预算任务的数据采集完整性

- **论文锚点**：`gBench` 实测抓出 `litellm 1.87` 暗藏 600 s 客户端超时在不知情下丢弃并重采样 12+ 次合法长解码，又发现 254K Prefill 期间 Token 计数静止 12.5 s 会导致纯 Token 计数探针误杀健康服务端，最终用 `SSE data:` + `/metrics`（叠加 `kv_cache_usage_perc`）+ `client_close_ages` 直方图根治。
- **我们的落地做法**：无论是用前沿推理模型生成参考轨迹/种子题目，还是在造题后的难度标定阶段跑长程 Agent（如 64K+ 输出或 128K+ 棕地仓库上下文），必须在推理网关层：（1）显式覆写所有底层 SDK（OpenAI / LiteLLM / httpx）的默认连接与读取超时并关闭静默重试；（2）用“活跃进展心跳”（流式字节、推理引擎 KV 占用或沙箱 CPU/IO/日志活性）替代一刀切的 5 分钟/10 分钟短超时；（3）统计每次请求提前断连的存活时间直方图，自动捕获“在 600 s / 1800 s 处密集尖峰”的隐藏超时间谍。
- **适用边界与避坑警示**：当多个造题/评测作业共享同一推理服务时，服务器级 `/metrics` 只能证明“服务器没死”，不能证明“某条非流式长请求没卡死”；因此长程合成任务应优先排查底层推理引擎的流式与非流式语义一致性，确认无差异后再开启流式进展监控，并保留动态放大的兜底安全顶帽。

### 4. 将“环境镜像快照钉死”与“资源家族池化编排”视作基准发布的一等交付物

- **论文锚点**：`gBench` 不只锁死 Python `constraints.txt` / `uv.lock`，还将基础镜像锁至 `@sha256`、系统 `apt` 锁至时间快照、依赖解析锁至 `NPM_CONFIG_BEFORE` / `--exclude-newer`，并用 14 组资源冲突家族上限 + `--calibrate` 子网核查避免大规模并发相互踩踏（如 69/89 题死于子网耗尽）。
- **我们的落地做法**：AutoBench 发布或内部沉淀任何容器化数据集时，不能只交付一个裸 `Dockerfile`（`apt-get install` 和 `pip install` 三个月后必然漂移或构建失败）。应在构建阶段即固化基础镜像 Digest、包锁文件与内置版本清单（`/opt/env-versions.txt`），同时为每个任务/套件声明其**资源冲突画像**（是否独占端口、是否开 Docker Compose 子网、是否吃满 CPU 影响计时、是否占用超长 KV Cache、是否共享外部限流 API），交给统一池调度器按 LPT 与家族上限编排。
- **适用边界与避坑警示**：纯快照锁定会在上游镜像源归档失效或安全补丁强制更新时出现构建断层，因此需要定期在 CI 中演练冷构建并将构建好的只读制品镜像推至私有 Registry 按不可变标签（`<commit>-<digest>`）缓存，绝不使用 `latest` 浮动标签。

### 5. 为数据采集与评测流水线建立“原生抗写脏与无损分片合并契约”

- **论文锚点**：`gBench` 通过独立时间戳目录 + `.gbench-run.lock` 排他锁防止集群节点覆盖写脏，用 `global_idx` + `sample_key` 实现确定性轮转分片（`--shard I/N`），并在 `--merge` 时强校验全片配置一致性与不重叠性，缺片直接拒绝写出。
- **我们的落地做法**：当我们把大规模自动造题、轨迹过滤或参考解验证拆分到多台机器并行执行时，从第一天就应强制约定：（1）每条任务具备确定性全局索引与内容稳定主键；（2）各 Worker 只写独立分片目录并携带完整运行配置指纹（模型、解码、环境镜像哈希、脚本版本）；（3）合并器在落盘前执行原子校验——若发现配置漂移、分片缺失或样本重复即硬失败退出，彻底消灭“拼凑了半旧半新两批异构配置却浑然不觉”的数据集暗伤。
- **适用边界与避坑警示**：分片合并不能简单做行拼接——对于依赖跨样本配对统计、语料级指标或分层配额均衡的造题/筛选流程，必须像 `gBench` 的 24 个专用 `merge_shards` 那样在全量并集上重新计算聚合统计量与配额过滤。

## 六、原始资料与溯源

- 官方开源仓库：[google-deepmind/gbench](https://github.com/google-deepmind/gbench)（Apache-2.0，2026）
- 核验的一手核心架构文档与源码：
  - [`README.md`](https://github.com/google-deepmind/gbench/blob/main/README.md) · [`docs/GOSPEL.md`](https://github.com/google-deepmind/gbench/blob/main/docs/GOSPEL.md)
  - [`docs/relay.md`](https://github.com/google-deepmind/gbench/blob/main/docs/relay.md)（`EndpointRelay` 进展时钟、实测数据与五项能力）
  - [`docs/quality.md`](https://github.com/google-deepmind/gbench/blob/main/docs/quality.md)（GemmaClaw 双 UID 断网容器、Unix Socket 密钥中继与错误归因）
  - [`docs/smoke.md`](https://github.com/google-deepmind/gbench/blob/main/docs/smoke.md)（`--preflight` / `--smoke` / `--parallel-suites` 池调度与 2026-10-11 实测重放）
  - [`docs/evals/docker-sandboxes.md`](https://github.com/google-deepmind/gbench/blob/main/docs/evals/docker-sandboxes.md)（Docker 31 子网上限事故、`--calibrate` 与镜像快照钉死清单）
  - [`docs/distributed-gbench.md`](https://github.com/google-deepmind/gbench/blob/main/docs/distributed-gbench.md) · [`docs/performance.md`](https://github.com/google-deepmind/gbench/blob/main/docs/performance.md) · [`docs/eval-suites.md`](https://github.com/google-deepmind/gbench/blob/main/docs/eval-suites.md) · [`docs/results.md`](https://github.com/google-deepmind/gbench/blob/main/docs/results.md)
  - [`docs/scaffold-versioning.md`](https://github.com/google-deepmind/gbench/blob/main/docs/scaffold-versioning.md) · [`docs/golden-set.md`](https://github.com/google-deepmind/gbench/blob/main/docs/golden-set.md) · [`tools/template_checks/README.md`](https://github.com/google-deepmind/gbench/blob/main/tools/template_checks/README.md) · [`gbench/analysis/perf_sweep.py`](https://github.com/google-deepmind/gbench/blob/main/gbench/analysis/perf_sweep.py)
- 原始收集表溯源：[`Material-Collection/19-auto-benchmark.md`](../../Material-Collection/19-auto-benchmark.md)
- 查阅范围说明：全文直接拉取并核验上述所有一手 Markdown 文档与核心 Python 模块源码，文中所有时间、样本数、超时阈值与实证案例均来自仓库一手记录。
