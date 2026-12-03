# 贡献指南（Contributing）

[English](./CONTRIBUTING.md) | **中文**

欢迎为 **AutoBench Knowledge Base** 贡献内容。无论是补充原始文献链接、撰写阅读笔记、记录实验经验，还是修正错误与改进文档，所有改动均通过 **Pull Request（PR）** 合并到 `main` 分支。

## 贡献方式

- **补充原始材料**：在 [`Material-Collection/`](./Material-Collection/README.zh.md) 中添加论文、Benchmark、仓库、博客或社媒链接（具体格式见该目录 README）。
- **补充阅读笔记**：根据材料对造题或评测的参考价值，在 [`builder-kb/notes/`](./builder-kb/notes/README.zh.md) 和/或 [`judge-kb/notes/`](./judge-kb/notes/README.zh.md) 新增对应视角的阅读笔记（英文 `.md` 为主，可按需附带同名 `.zh.md` 中文版）。
- **补充实验经验**：每次完成 Benchmark 构建或评测流程后，参考对应目录的 `experiences/TEMPLATE.zh.md`，按 `<benchmark>_YYYY-MM-DD_<uid4>.md`（如 `infra-bench_2026-12-10_a3f9.md`）新增一篇实验经验总结。
- **问题反馈与改进**：通过 Issue 提出错漏、断链或改进建议，或直接提 PR 修正。

## 提交 Pull Request

1. **Fork 仓库**：访问 [Prism-Shadow/AutoBench-Knowledge-Base](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base)，点击右上角 [Fork](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base/fork) 将仓库复制到自己的 GitHub 账号下。

2. **克隆到本地并关联上游仓库**：

```bash
git clone https://github.com/<your-username>/AutoBench-Knowledge-Base.git
cd AutoBench-Knowledge-Base
git remote add upstream https://github.com/Prism-Shadow/AutoBench-Knowledge-Base.git
```

> 若具备本仓库的直接写入权限，也可直接克隆主仓库并在新分支修改，跳过 Fork 步骤。

3. **创建新分支**：

```bash
git checkout -b feat/your-topic
```

4. **修改内容并同步上游最新代码**：

编辑完成后，先拉取上游最新 `main` 并变基，避免并行 PR 在自动生成索引上产生冲突：

```bash
git fetch upstream
git rebase upstream/main
```

5. **刷新索引、检查格式并提交**：

在仓库根目录运行脚本更新 `builder-kb/` 与 `judge-kb/` 下的索引与排行并执行检查（需要 Python 3 与 `pyyaml`）：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
git status
git add <本次修改与更新的文件>
git commit -m "简明描述本次更新内容"
git push -u origin feat/your-topic
```

6. **发起 Pull Request**：打开 [Prism-Shadow/AutoBench-Knowledge-Base/pulls](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base/pulls)，从你的分支 `feat/your-topic` 向主仓库 `main` 分支创建 Pull Request，简要说明本次新增或修改的内容即可。
