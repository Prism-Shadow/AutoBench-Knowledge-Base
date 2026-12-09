# Auto-Bench-Bench

[English](./README.md) | **中文**

一份机器可读的 LLM 与 agent benchmark 图谱：收录 benchmark 本身，以及能为它们产出数据的数据管线。附带一个可供 agent 调用的只读 CLI（`abk`），以及每个 benchmark 的论文、代码、数据登记表。`builder-kb/` 和 `judge-kb/` 对精选工作做精读；这个目录回答的是覆盖面上的问题：哪些 benchmark 仍然重要、哪些管线已经在为它们造数据、哪里还是空白。

2026-12-08 的快照：

| 部分 | 内容 |
|---|---|
| Benchmark 树 | 13 个领域、49 个子领域，共 189 个现役 benchmark；另有 20 个已归档的，并写明了后继。每个 benchmark 有状态（frontier、candidate、active、saturated），并记录 2026 下半年 9 家旗舰发布表中有哪些引用了它。 |
| 管线树 | 547 条数据管线，每条有 4 个分面（产物、来源、判分、开放度），通过 589 条 `mirrors` 边指向它们能为之造数据的 benchmark。56 个 benchmark 还没有任何管线，其中 24 个是 frontier。 |
| 资源登记表 | 209 个条目，597 个链接，指向论文（arXiv）、代码（GitHub）和数据（Hugging Face、直链）。每个链接都用来源方的 API 核实过。 |

## 快速开始

`abk` 只需要 Python 3.9+ 和标准库。

```bash
python3 auto-bench-bench/abk/abk.py
python3 auto-bench-bench/abk/abk.py show osworld swe-bench-verified
python3 auto-bench-bench/abk/abk.py pipes osworld --open full --verifier exec,state
python3 auto-bench-bench/abk/abk.py gaps --status frontier --min-cited 2
python3 auto-bench-bench/abk/abk.py find "computer use" --kind pipe --since 2026-07
python3 auto-bench-bench/abk/abk.py find --access open --status frontier
```

不带命令运行 `abk` 会给出总览，列出全部命令和分面取值。每条输出的第一行是标题，带 `as_of`；最后是 `next:`，给出可以原样运行的后续命令。加 `--json` 可得到结构化输出。给 agent 用的说明见 [`abk/SKILL.md`](./abk/SKILL.md)。

## 目录

| 路径 | 内容 |
|---|---|
| `taxonomy.yaml`、`pipelines.yaml` | 两棵树的源文件（手工编辑） |
| `build.py` | 校验两个 YAML，生成 `taxonomy.json`、`pipelines.json`、[`TREE.md`](./TREE.md)、[`PIPELINES.md`](./PIPELINES.md)、`tree.html`、`pipelines.html`、`canvas.html` 和 `tree.svg` |
| `assets.yaml` | 每个 benchmark 的论文、代码、数据链接；`python3 abk/mirror.py build` 校验后生成 `assets.json` |
| `abk/abk.py` | 只读 CLI |
| `abk/mirror.py` | 把登记的论文、代码、数据下载到实验室服务器，并维护清单 |
| `abk/DESIGN.md` | 设计、质疑、评测方案与试点结果 |
| `abk/tests/`、`abk/eval/` | 输出比对测试（`python3 -m unittest discover -s abk/tests`）和 E1 agent 评测 |
| [`eval.md`](./eval.md) | benchmark 质量指标草案 |
| [`kb_align/ALIGNMENT.md`](./kb_align/ALIGNMENT.md) | `builder-kb/`、`judge-kb/` 收录的工作与本图谱条目的对应关系 |
| `reports/`、`research_notes/` | `pipelines.yaml` 背后的调研笔记 |
| `showcase.html` | 阶段汇报页：`abk` 目前能展示什么、镜像状态、评测、下一步 |

修改 YAML 后运行 `python3 build.py`（需要 PyYAML），其余文件都由它生成。

## 现状与局限

- `abk` 只读，改动要通过 YAML 文件。
- `mirrors` 边还没有记录出处，`abk` 会如实显示"0/N edges cite a source"。
- E1 试点中，用 `abk` 的 agent 与用 Python 读 JSON 的 agent 准确率相同，但 token 是后者的 88%（扣除固定开销后为 58%），没有达到预先定下的 50% 门槛，见 `abk/DESIGN.md` 第 11 节。
- 实验室镜像（`abk/mirror.py`）仍在推进。超过 20 GB 的数据集和 gated 数据集，要有人批准后才下载。
