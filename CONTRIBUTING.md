# Contributing

**English** | [中文](./CONTRIBUTING.zh.md)

Contributions to **AutoBench Knowledge Base** are welcome. Whether you are adding raw material links, writing reading notes, logging hands-on experiment experiences, or fixing broken links and typos, all changes are merged into `main` via **Pull Request (PR)**.

## Ways to Contribute

- **Add raw sources**: add papers, benchmarks, repositories, blogs, or social posts to [`Material-Collection/`](./Material-Collection/README.md) (see its README for table conventions).
- **Add reading notes**: add perspective-tailored notes in English to [`builder-kb/notes/`](./builder-kb/notes/README.md) and/or [`judge-kb/notes/`](./judge-kb/notes/README.md) covering the overview, core mechanisms, and actionable takeaways (optional `.zh.md` Chinese copy may be included alongside).
- **Add experience logs**: after finishing a benchmark construction or evaluation run, follow `experiences/TEMPLATE.md` and create `<benchmark>_YYYY-MM-DD_<uid4>.md` (e.g., `infra-bench_2026-12-10_a3f9.md`).
- **Report issues & fixes**: open an Issue for factual errors, dead links, or suggestions, or submit a PR directly.

## Submitting a Pull Request

1. **Fork the repository**: visit [Prism-Shadow/AutoBench-Knowledge-Base](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base) and click [Fork](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base/fork).

2. **Clone locally and add the upstream remote**:

```bash
git clone https://github.com/<your-username>/AutoBench-Knowledge-Base.git
cd AutoBench-Knowledge-Base
git remote add upstream https://github.com/Prism-Shadow/AutoBench-Knowledge-Base.git
```

> Contributors with direct write access may clone the main repository and create a feature branch directly.

3. **Create a feature branch**:

```bash
git checkout -b feat/your-topic
```

4. **Make your edits and sync with upstream `main`**:

Rebase onto the latest `upstream/main` before rebuilding indexes to avoid merge conflicts in auto-generated files:

```bash
git fetch upstream
git rebase upstream/main
```

5. **Rebuild indexes, run lint, and commit**:

Run both scripts from the repository root to refresh indexes and rankings under `builder-kb/` and `judge-kb/` and verify all checks pass (requires Python 3 and `pyyaml`):

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
git status
git add <modified-and-generated-files>
git commit -m "Brief description of your changes"
git push -u origin feat/your-topic
```

6. **Open a Pull Request**: go to [Prism-Shadow/AutoBench-Knowledge-Base/pulls](https://github.com/Prism-Shadow/AutoBench-Knowledge-Base/pulls) and open a PR from `feat/your-topic` into `main` with a concise summary of your update.
