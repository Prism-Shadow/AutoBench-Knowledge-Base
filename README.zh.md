# AutoBench Knowledge Base

[English](./README.md) | **中文**

AutoBench 的造题与评测知识库，由两个独立的深度知识库（**Builder KB**、**Judge KB**）、面向 Agent 的结构化图谱（**Atlas**，`atlas/`）和原始调研目录（**Material Collection**）组成。

## 目录结构

```text
AutoBench-Knowledge-Base/
├── builder-kb/                    # 造题知识库
│   ├── README.md                  # 造题知识库总览
│   ├── index/                     # 文献笔记索引（按标签与调研方向）
│   ├── ranking/                   # 文献引用排行（按 experience 引用次数统计）
│   ├── experiences/               # 历次造题经验记录
│   └── notes/                     # 文献阅读笔记目录
├── judge-kb/                      # 评测知识库
│   ├── README.md                  # 评测知识库总览
│   ├── index/                     # 文献笔记索引（按标签与调研方向）
│   ├── ranking/                   # 文献引用排行（按 experience 引用次数统计）
│   ├── experiences/               # 历次评测经验记录
│   └── notes/                     # 文献阅读笔记目录
├── Material-Collection/           # 原始资料链接汇总（论文、仓库、博客等）
├── atlas/                         # Benchmark 与数据管线图谱、abk CLI、资源登记表
├── scripts/
│   ├── build_index.py             # 自动更新各级 README 索引与引用排行
│   └── lint_kb.py                 # 检查链接和格式规范
├── CONTRIBUTING.md                # 贡献指南与 PR 提交流程
└── AGENTS.md                      # 供 Agent 使用的查阅与维护说明
```

快速入口：[`builder-kb/`](./builder-kb/README.zh.md) · [`judge-kb/`](./judge-kb/README.zh.md) · [`Material-Collection/`](./Material-Collection/README.zh.md) · [`atlas/`](./atlas/README.zh.md)

## 索引结构

`builder-kb/` 和 `judge-kb/` 下的各级索引与排行页均由 [`scripts/build_index.py`](./scripts/build_index.py) 自动生成（根目录与 `Material-Collection/README.md` 手动维护），点开目录就能顺着层级找到对应的经验和笔记：

```text
README.zh.md（仓库入口）
  │
  ├──► builder-kb/README.zh.md（造题知识库总览）
  │      ├──► index/README.zh.md        （按标签与调研方向索引）──► ../notes/<paper_name>.zh.md
  │      ├──► ranking/README.zh.md      （按 experience 引用次数统计的文献排行）
  │      ├──► experiences/README.zh.md  ──► <benchmark>_YYYY-MM-DD_<uid4>.zh.md
  │      └──► notes/README.zh.md        （文献笔记目录说明）
  │
  ├──► judge-kb/README.zh.md（评测知识库总览）
  │      ├──► index/README.zh.md        （按标签与调研方向索引）──► ../notes/<paper_name>.zh.md
  │      ├──► ranking/README.zh.md      （按 experience 引用次数统计的文献排行）
  │      ├──► experiences/README.zh.md  ──► <benchmark>_YYYY-MM-DD_<uid4>.zh.md
  │      └──► notes/README.zh.md        （文献笔记目录说明）
  │
  ├──► Material-Collection/README.zh.md ──► 01-*.md .. 23-*.md
  │
  └──► atlas/README.zh.md（AutoBench Atlas 图谱与 abk CLI）
         ├──► TREE.md / PIPELINES.md / assets.yaml  （广度图谱与资源登记表）
         ├──► abk/SKILL.md                          （Agent 查询手册）
         └──► kb_align/ALIGNMENT.md                 （与 Builder/Judge KB 对齐关系）
```

## 更新与贡献

仓库所有更新（包括补充原始材料、阅读笔记与实验经验）均通过 **Pull Request** 合并到 `main`，完整的 Fork 与提交流程见 [`CONTRIBUTING.zh.md`](./CONTRIBUTING.zh.md)。

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.zh.md) 对应方向的清单中添加链接。
- **补充阅读笔记**：按内容用途在 `builder-kb/notes/` 和/或 `judge-kb/notes/` 新增对应视角的笔记。
- **补充实验经验**：每次完成 Benchmark 构建或评测流程后，参考对应目录的 `experiences/TEMPLATE.zh.md`，按日期和 4 位 UID 命名新增一篇经验（如 `infra-bench_2026-12-10_a3f9.md`）。

提交 PR 前，在仓库根目录运行以下命令更新各级索引并检查格式与链接：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```
