# AGENTS.md（中文版）

[English](./AGENTS.md) | **中文**

## 仓库内容概览

- **`builder-kb/`** — 造题、任务设计、环境合成与筛选相关的知识库：
  - [`builder-kb/README.zh.md`](builder-kb/README.zh.md)：Builder KB 总览（汇总 `index/`、`ranking/`、`experiences/` 与 `notes/` 入口）。
  - [`builder-kb/index/`](builder-kb/index/README.zh.md)：按标签与按调研方向整理的 Builder 笔记索引。
  - [`builder-kb/ranking/`](builder-kb/ranking/README.zh.md)：按 `experiences/` 引用次数统计的文献排行。
  - [`builder-kb/experiences/`](builder-kb/experiences/README.zh.md)：历次造题与环境构建的经验记录。
  - [`builder-kb/notes/`](builder-kb/notes/README.zh.md)：存放基准构建视角深度论文笔记的目录。
- **`judge-kb/`** — 评测、验证器、防作弊、Rubric 设计与裁判校准相关的知识库：
  - [`judge-kb/README.zh.md`](judge-kb/README.zh.md)：Judge KB 总览（汇总 `index/`、`ranking/`、`experiences/` 与 `notes/` 入口）。
  - [`judge-kb/index/`](judge-kb/index/README.zh.md)：按标签与按调研方向整理的 Judge 笔记索引。
  - [`judge-kb/ranking/`](judge-kb/ranking/README.zh.md)：按 `experiences/` 引用次数统计的文献排行。
  - [`judge-kb/experiences/`](judge-kb/experiences/README.zh.md)：历次评测、判分器排雷与裁判校准的经验记录。
  - [`judge-kb/notes/`](judge-kb/notes/README.zh.md)：存放评测与审计视角深度论文笔记的目录。
- **`Material-Collection/`** — 按领域整理的原始资料清单（[`Material-Collection/README.zh.md`](Material-Collection/README.zh.md)），收录论文、代码仓库、数据集与博客链接。
- **`atlas/`** — 189 个 benchmark、547 条数据管线以及 Judge-KB / Builder-KB 精读中间表示（`kb_ir.yaml`，覆盖 64 项精读工作、含 `bench_eval` 评估打标与 `bench → audits` 反向索引）的机器可读图谱，用只读 CLI `abk` 查询（[`atlas/README.zh.md`](atlas/README.zh.md)）：
  - 为某个 benchmark 造数据、造题或设计判分器之前，先运行 `python3 atlas/abk/abk.py show <id>` 看它的卡片、链接与审计记录，`python3 atlas/abk/abk.py pipes <id>` 看已有管线，`python3 atlas/abk/abk.py judge --bench <id>` / `abk judge --bench-eval any` 查 Judge-KB 审计证据与防作弊原语，`python3 atlas/abk/abk.py builder --runtime harbor` 查 Builder-KB 构建范式，`python3 atlas/abk/abk.py gaps`（或 `gaps --unaudited`）查管线空白与审计空白。
  - [`atlas/abk/SKILL.md`](atlas/abk/SKILL.md)：全部命令、过滤条件和分面取值；不带命令运行 `abk` 会给出同样的总览。

## 维护流程

### 1. `Material-Collection/` 新增材料后的入库

当 `Material-Collection/` 新增论文、Benchmark、仓库或经验帖后（同一篇跨领域工作可按需要列在多个方向表中，对应笔记的 `category` 选最主要的一个方向即可）：

1. **判断归属视角**：评估该材料对造题（Builder）、评价（Judge）是否有参考价值；若两侧都有价值，则在两个 KB 下分别建笔记，若只对一侧有用，则只放对应一侧。
2. **撰写深度、视角化的阅读笔记**：
   - 文件名统一用小写字母、数字与短横线（如 `frontiercode-2.md`），英文 `.md` 为主，可按需在同一目录附同名 `.zh.md` 中文版（保持 `category` 与 `year` 一致）。
   - **深度与结构**（不拘泥于固定节数，按论文本身逻辑自然分节）：
     - 先给一段高信息密度的核心提要，再完整讲透论文/工作的逻辑与工程细节（研究动机与问题定义、端到端方法/系统架构/数据或判分流程、公式与具体案例、实验配置与主结果/消融表、误差分析与局限边界）。
     - 在论文完整总结之后，单设**面向我们自身任务的深度启发章节**：
       - Builder 侧（`builder-kb/notes/<paper_name>.md`）：`## 对我们构建数据集与 Benchmark 的启发（Builder 视角）`（英文：`## Takeaways for Benchmark & Dataset Construction (Builder)`），围绕 4–6 个具体可落地的造题、造环境、真值与筛选要点展开，并指出避坑边界。
       - Judge 侧（`judge-kb/notes/<paper_name>.md`）：`## 对我们评测数据集与 Judge 设计的启发（Judge 视角）`（英文：`## Takeaways for Evaluation & Auditing (Judge)`），围绕 4–6 个具体可落地的验证器、Rubric、防作弊、校准与指标要点展开，并指出避坑边界。
     - 结尾附 `## 原始资料与溯源`（英文：`## References & Provenance`），列出一手链接并回链 `../../Material-Collection/<category>.md`。
     - **不放方法图/结果图截图**（避免 `![...]` 图片导致仓库膨胀），用 Markdown 表格、LaTeX 公式与 `text` 纯文本图表达流程与数据。
   - 同时提供 `.zh.md` 时，在 `# 标题` 下方附一行语言切换条（`**English** | [中文](./<paper_name>.zh.md)` ↔ `[English](./<paper_name>.md) | **中文**`）。
   - 笔记头部 YAML 格式如下（严格 8 个字段）：
     ```yaml
     ---
     title: "论文或项目完整标题"
     short_name: 简称
     year: 2026
     authors: 作者或机构
     tags:
       - 沙箱与 Runtime
       - 行为探针与筛选
     category: 21-data-synthesis
     one_liner: 一句话简介（中文约 30–55 字，英文约 12–24 词）。
     links:
       paper: https://...
       code: https://...
       blog: https://...
       site: https://...
       dataset: https://...
       social: https://...
     ---
     ```
   - 字段说明：
     - `tags`：每篇填 1–3 个最核心的场景标签。先看对应 KB `index/README.zh.md` 顶部的标签导航，匹配就复用已有标签，没有合适的可自由新建本语种短词（英文 `.md` 用英文标签，中文 `.zh.md` 用中文标签）。
     - `category`：填对应的单个主方向文件名（不含 `.md`，需存在于 `Material-Collection/`，且 `.md` 与 `.zh.md` 必须一致）。
     - `links`：只写存在的链接，支持的键名为 `paper`、`code`、`blog`、`site`、`dataset`、`social`。
   - 正文和表格中的货币符号 `$` 请转义为 `\$`（行内反引号内无需转义），避免 GitHub MathJax 误解析。
3. **两库独立维护**：`builder-kb/` 与 `judge-kb/` 之间不互相做相对路径引用。
4. **更新索引并检查**：运行下方脚本更新索引与排行。

### 2. 完成一次 Benchmark 构建或评测后记录实验经验

- 每次完成一次 Benchmark 构建流程后，在 `builder-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`builder-kb/experiences/TEMPLATE.zh.md`](builder-kb/experiences/TEMPLATE.zh.md)）。
- 每次完成一次 Benchmark 评测或 Judge 校准流程后，在 `judge-kb/experiences/` 新增 `<benchmark>_YYYY-MM-DD_<uid4>.md`（模板见 [`judge-kb/experiences/TEMPLATE.zh.md`](judge-kb/experiences/TEMPLATE.zh.md)）。
- `<uid4>` 为 4 位随机小写字母或数字（如 `a3f9`），避免同日或并行提交发生文件名冲突；头部只需填 `title` 和 `date`，正文如实记录有效做法与失败踩坑。
- 在经验文档末尾保留 `## 5. Cited Notes`（或 `## 引用文献`），逐行以相对链接列出本次实际参考或采纳的笔记（如 `- [EnvOpt](../notes/envopt.md)`），运行 `build_index.py` 后会自动统计并更新 `ranking/` 下的排行页。

### 3. 索引同步与检查

所有改动提交前执行：

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```

若修改了 `atlas/` 下的 YAML 文件，请一并在仓库根目录重建产物并跑通 `abk` 单测：

```bash
python3 atlas/build.py
python3 atlas/abk/mirror.py build
python3 atlas/kb_align/align.py
python3 -m unittest discover -s atlas/abk/tests
```
