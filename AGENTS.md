# AGENTS.md

**English** | [中文](./AGENTS.zh.md)

## Repository Map

- **`builder-kb/`** — Knowledge base for benchmark construction, task design, environment synthesis, and filtering:
  - [`builder-kb/README.md`](builder-kb/README.md): Builder KB overview (links to `index/`, `ranking/`, `experiences/`, and `notes/`).
  - [`builder-kb/index/`](builder-kb/index/README.md): indexes of all Builder notes grouped by tag and by domain.
  - [`builder-kb/ranking/`](builder-kb/ranking/README.md): note citation counts aggregated from `experiences/`.
  - [`builder-kb/experiences/`](builder-kb/experiences/README.md): experience logs from benchmark construction runs.
  - [`builder-kb/notes/`](builder-kb/notes/README.md): directory storing deep reading notes from the benchmark-construction perspective.
- **`judge-kb/`** — Knowledge base for evaluation, verification, anti-cheating, rubric design, and judge calibration:
  - [`judge-kb/README.md`](judge-kb/README.md): Judge KB overview (links to `index/`, `ranking/`, `experiences/`, and `notes/`).
  - [`judge-kb/index/`](judge-kb/index/README.md): indexes of all Judge notes grouped by tag and by domain.
  - [`judge-kb/ranking/`](judge-kb/ranking/README.md): note citation counts aggregated from `experiences/`.
  - [`judge-kb/experiences/`](judge-kb/experiences/README.md): experience logs from evaluation and judge calibration runs.
  - [`judge-kb/notes/`](judge-kb/notes/README.md): directory storing deep reading notes from the evaluation and auditing perspective.
- **`Material-Collection/`** — Domain tables ([`Material-Collection/README.md`](Material-Collection/README.md)) listing raw source links (papers, code repos, datasets, blogs).
- **`atlas/`** — Machine-readable atlas of 189 benchmarks, 547 data pipelines, and the structured Judge-KB & Builder-KB intermediate representation (`kb_ir.yaml`, 64 deep-reading works with `bench_eval` audit tagging and `bench → audits` reverse index), queried with the read-only CLI `abk` ([`atlas/README.md`](atlas/README.md)):
  - Before building data or tasks for a benchmark, run `python3 atlas/abk/abk.py show <id>` for its card, links and audits, `python3 atlas/abk/abk.py pipes <id>` for pipelines that already produce data for it, `python3 atlas/abk/abk.py judge --bench <id>` / `abk judge --bench-eval any` for Judge-KB audit evidence and defenses, `python3 atlas/abk/abk.py builder --runtime harbor` for Builder-KB construction patterns, and `python3 atlas/abk/abk.py gaps` (or `gaps --unaudited`) for uncovered benchmarks.
  - [`atlas/abk/SKILL.md`](atlas/abk/SKILL.md): every command, filter and facet value; run `abk` with no command for the same overview.

## Maintenance Workflow

### 1. Ingesting New Materials from `Material-Collection/`

When adding a paper, benchmark, repository, or write-up to `Material-Collection/` (a cross-domain work may be listed in multiple domain tables; pick its primary table as `category` in notes):

1. **Determine KB placement**: assess whether the work is useful for benchmark construction (**Builder**) and/or evaluation (**Judge**). Create notes in both KBs if relevant to both, or only in the applicable KB.
2. **Write deep, perspective-tailored reading notes**:
   - Write notes in English as `<paper_name>.md` (lowercase letters, digits, hyphens, matching across both KBs); an optional Chinese copy `<paper_name>.zh.md` may be placed alongside it with matching `category` and `year`.
   - **Depth & structure** (not locked to a rigid heading count—organize sections naturally to follow the paper's full logic):
     - Begin with a concise executive summary blockquote, then give a **comprehensive, self-contained walkthrough of the paper/work** (motivation and problem formulation, end-to-end methodology/architecture/data or grading pipeline with concrete details and formulas, experimental setup, main results and ablations, error/failure analysis, and limitations).
     - Follow the paper walkthrough with a **dedicated, substantive takeaways section** tailored to the KB's perspective:
       - **Builder KB** (`builder-kb/notes/<paper_name>.md`): `## Takeaways for Benchmark & Dataset Construction (Builder)` — 4–6 concrete, actionable engineering implications for dataset/task/environment construction, ground truth, difficulty control, and pitfalls to avoid.
       - **Judge KB** (`judge-kb/notes/<paper_name>.md`): `## Takeaways for Evaluation & Auditing (Judge)` — 4–6 concrete, actionable engineering implications for dataset auditing, verifier/rubric design, anti-cheating, judge calibration, metrics, and pitfalls to avoid.
     - End with a concise `## References & Provenance` section linking primary URLs and `../../Material-Collection/<category>.md`.
     - **No screenshots or embedded images** (`![...]`) to keep the repository lightweight—use Markdown tables, LaTeX math, and `text` code-block diagrams instead.
   - When adding a `.zh.md` companion, place a language switch line right below `# <Title>` (`**English** | [中文](./<paper_name>.zh.md)` ↔ `[English](./<paper_name>.md) | **中文**`).
   - YAML frontmatter schema (strictly these 8 fields):
     ```yaml
     ---
     title: "Full Paper or Project Title"
     short_name: Short Name
     year: 2026
     authors: Authors or Organization
     tags:
       - Sandbox & Runtime
       - Behavioral Probing & Filtering
     category: 21-data-synthesis
     one_liner: Concise single-sentence summary (~12-24 words).
     links:
       paper: https://...
       code: https://...
       blog: https://...
       site: https://...
       dataset: https://...
       social: https://...
     ---
     ```
   - Field notes:
     - `tags`: assign 1–3 core tags. Check the tag bar at the top of the target KB's `index/README.md` first and reuse existing tags when they fit; create new concise tags in the note's language (English in `.md`, Chinese in `.zh.md`) when needed.
     - `category`: the primary `Material-Collection/` table filename without `.md` (must match between `.md` and `.zh.md`).
     - `links`: include only URLs that exist. Supported keys: `paper`, `code`, `blog`, `site`, `dataset`, `social`.
   - Escape literal currency `$` in prose/tables as `\$` (never inside backticks) so GitHub MathJax does not misparse prices as inline math.
3. **Strict KB isolation**: never add relative links between `builder-kb/` and `judge-kb/`.
4. **Rebuild indexes and run lint**: run the scripts below before committing.

### 2. Logging Experiment Experiences

- After a benchmark construction run, add `<benchmark>_YYYY-MM-DD_<uid4>.md` to `builder-kb/experiences/` (template: [`builder-kb/experiences/TEMPLATE.md`](builder-kb/experiences/TEMPLATE.md)).
- After an evaluation or judge calibration run, add `<benchmark>_YYYY-MM-DD_<uid4>.md` to `judge-kb/experiences/` (template: [`judge-kb/experiences/TEMPLATE.md`](judge-kb/experiences/TEMPLATE.md)).
- `<uid4>` is 4 random lowercase alphanumeric characters (e.g., `a3f9`) to avoid filename collisions across parallel or same-day runs. Frontmatter only takes `title` and `date`.
- Include a bottom `## 5. Cited Notes` (or `## Cited Notes` / `## References`) section listing each consulted note via relative link (e.g., `- [EnvOpt](../notes/envopt.md)`). Running `build_index.py` counts unique citations from English experience logs and updates `ranking/README.md` and `ranking/README.zh.md`.

### 3. Index Sync & Validation

Run before every commit:

```bash
python3 scripts/build_index.py
python3 scripts/lint_kb.py
```

When editing `atlas/` YAML files, also rebuild and run `abk` tests from the repository root:

```bash
python3 atlas/build.py
python3 atlas/abk/mirror.py build
python3 atlas/kb_align/align.py
python3 -m unittest discover -s atlas/abk/tests
```
