#!/usr/bin/env python3
"""Build bilingual (EN primary + ZH companion) Markdown indexes and citation leaderboards."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
MC_ROOT = REPO_ROOT / "Material-Collection"

LINK_LABELS_EN: list[tuple[str, str]] = [
    ("paper", "Paper"),
    ("code", "Code"),
    ("blog", "Blog"),
    ("site", "Website"),
    ("dataset", "Dataset"),
    ("social", "Social"),
]

LINK_LABELS_ZH: list[tuple[str, str]] = [
    ("paper", "论文"),
    ("code", "代码"),
    ("blog", "博客"),
    ("site", "官网"),
    ("dataset", "数据"),
    ("social", "原帖"),
]

CITE_SECTION_RE = re.compile(
    r"^#{2,3}\s+(?:\d+[.、]\s*)?(?:Cited Notes|References|引用文献)(?:\s*[（(][^）)]*[）)])?\s*$",
    re.M | re.I,
)
NEXT_H2_RE = re.compile(r"^##\s+", re.M)
NOTE_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\((?:\./)?\.\./notes/([a-zA-Z0-9._-]+\.md)(?:#[^)]*)?\)")
MC_TABLE_LINK_RE = re.compile(r"\[([^\]]+)\]\(\./([0-9]{2}-[^)]+)\.md\)")


def is_zh_file(name: str) -> bool:
    return name.endswith(".zh.md")


def base_slug(name: str) -> str:
    if name.endswith(".zh.md"):
        return name[:-len(".zh.md")]
    if name.endswith(".md"):
        return name[:-len(".md")]
    return name


def parse_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise ValueError(f"Missing YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        raise ValueError(f"Unclosed YAML frontmatter in {path.relative_to(REPO_ROOT)}")
    meta = yaml.safe_load(parts[0][4:])
    if not isinstance(meta, dict):
        raise ValueError(f"Invalid YAML frontmatter object in {path.relative_to(REPO_ROOT)}")
    return meta, parts[1]


def github_anchor(heading: str) -> str:
    """Compute GitHub-compatible Markdown heading anchor (matching github-slugger)."""
    slug = heading.strip().lower()
    slug = re.sub(r"[^\w\s-]", "", slug)
    return slug.replace(" ", "-")


def clean_inline(text: Any) -> str:
    return " ".join(str(text or "").split())


def escape_cell(text: Any) -> str:
    return clean_inline(text).replace("|", "\\|")


def load_mc_titles(readme_name: str) -> dict[str, str]:
    """Read authoritative category display titles from Material-Collection/README*.md."""
    p = MC_ROOT / readme_name
    titles: dict[str, str] = {}
    if not p.exists():
        return titles
    text = p.read_text(encoding="utf-8").replace("\r\n", "\n")
    for m in MC_TABLE_LINK_RE.finditer(text):
        label, stem = m.group(1).strip(), m.group(2).strip()
        titles[stem] = label
    return titles


def extract_cited_slugs(body: str) -> set[str]:
    """Extract unique base note slugs linked inside the bottom citation section."""
    m = CITE_SECTION_RE.search(body)
    if not m:
        return set()
    section = body[m.end():]
    nxt = NEXT_H2_RE.search(section)
    if nxt:
        section = section[:nxt.start()]
    cleaned = re.sub(r"```.*?```", "", section, flags=re.DOTALL)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    return {base_slug(match.group(1)) for match in NOTE_LINK_RE.finditer(cleaned)}


def format_links(links: dict[str, Any] | None, lang: str) -> str:
    if not links:
        return ""
    label_pairs = LINK_LABELS_EN if lang == "en" else LINK_LABELS_ZH
    parts = []
    for k, label in label_pairs:
        u = str(links.get(k) or "").strip()
        if u and u.startswith(("http://", "https://")):
            parts.append(f"[{label}]({u})")
    return " · ".join(parts)


def get_tags(meta: dict[str, Any], lang: str) -> list[str]:
    raw = meta.get("tags")
    if isinstance(raw, list):
        tags = [str(t).strip() for t in raw if str(t).strip()]
        if tags:
            return tags
    if isinstance(raw, str) and raw.strip():
        return [raw.strip()]
    return ["Uncategorized" if lang == "en" else "未分类"]


def get_category(meta: dict[str, Any]) -> str:
    return str(meta.get("category") or "other").strip()


def scan_kb(kb_dir: Path) -> dict[str, Any]:
    en_notes: dict[str, dict[str, Any]] = {}
    zh_notes: dict[str, dict[str, Any]] = {}
    for p in sorted((kb_dir / "notes").glob("*.md")):
        if p.name in ("README.md", "README.zh.md"):
            continue
        meta, _ = parse_frontmatter(p)
        slug = base_slug(p.name)
        meta["slug"] = slug
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        meta["filename"] = p.name
        if is_zh_file(p.name):
            meta["tags"] = get_tags(meta, "zh")
            zh_notes[slug] = meta
        else:
            meta["tags"] = get_tags(meta, "en")
            en_notes[slug] = meta

    en_exps: dict[str, dict[str, Any]] = {}
    zh_exps: dict[str, dict[str, Any]] = {}
    citations: dict[str, list[str]] = defaultdict(list)  # note_slug -> list[exp_slug]
    counted_exps = 0

    for p in sorted((kb_dir / "experiences").glob("*.md")):
        if p.name in ("README.md", "README.zh.md", "TEMPLATE.md", "TEMPLATE.zh.md"):
            continue
        meta, body = parse_frontmatter(p)
        slug = base_slug(p.name)
        meta["slug"] = slug
        meta["path"] = p.relative_to(REPO_ROOT).as_posix()
        meta["filename"] = p.name
        if is_zh_file(p.name):
            zh_exps[slug] = meta
        else:
            en_exps[slug] = meta
            if not p.name.startswith("kb-bootstrap_"):
                counted_exps += 1
                for note_slug in sorted(extract_cited_slugs(body)):
                    if note_slug in en_notes:
                        citations[note_slug].append(slug)

    for exp_slugs in citations.values():
        exp_slugs.sort(key=lambda s: (str(en_exps[s].get("date", "")), s), reverse=True)

    return {
        "en_notes": en_notes,
        "zh_notes": zh_notes,
        "en_exps": en_exps,
        "zh_exps": zh_exps,
        "citations": dict(citations),
        "counted_exps": counted_exps,
    }


def resolve_views(kb_data: dict[str, Any], lang: str) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]], list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Resolve localized note and experience entries (ZH falls back to EN with is_fallback=True)."""
    en_notes = kb_data["en_notes"]
    zh_notes = kb_data["zh_notes"]
    en_exps = kb_data["en_exps"]
    zh_exps = kb_data["zh_exps"]
    citations = kb_data["citations"]

    notes_list: list[dict[str, Any]] = []
    notes_by_slug: dict[str, dict[str, Any]] = {}
    for slug in sorted(en_notes.keys()):
        if lang == "zh" and slug in zh_notes:
            entry = dict(zh_notes[slug])
            entry["is_fallback"] = False
        else:
            entry = dict(en_notes[slug])
            entry["is_fallback"] = lang == "zh"
        entry["citation_count"] = len(citations.get(slug, []))
        notes_list.append(entry)
        notes_by_slug[slug] = entry

    exps_list: list[dict[str, Any]] = []
    exps_by_slug: dict[str, dict[str, Any]] = {}
    for slug in sorted(en_exps.keys()):
        if lang == "zh" and slug in zh_exps:
            entry = dict(zh_exps[slug])
            entry["is_fallback"] = False
        else:
            entry = dict(en_exps[slug])
            entry["is_fallback"] = lang == "zh"
        exps_list.append(entry)
        exps_by_slug[slug] = entry

    exps_list.sort(key=lambda x: (str(x.get("date", "")), x["slug"]), reverse=True)
    return notes_list, notes_by_slug, exps_list, exps_by_slug


def render_kb_readme(kb_type: str, kb_data: dict[str, Any], lang: str) -> str:
    notes, _, exp_notes, _ = resolve_views(kb_data, lang)
    is_judge = kb_type == "judge"
    title = "Judge KB" if is_judge else "Builder KB"

    by_tag: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        for tag in n["tags"]:
            by_tag[tag].append(n)

    ordered_tags = sorted(by_tag.keys(), key=lambda t: (-len(by_tag[t]), t))
    index_readme = "./index/README.md" if lang == "en" else "./index/README.zh.md"
    tag_pills = [f"[{t}]({index_readme}#{github_anchor(t)}) ({len(by_tag[t])})" for t in ordered_tags]

    if lang == "en":
        lang_bar = "**English** | [中文](./README.zh.md)"
        subtitle = (
            "Literature notes and experience logs for benchmark evaluation, verification, anti-cheating, and judge calibration."
            if is_judge
            else "Literature notes and experience logs for benchmark task design, environment synthesis, ground-truth construction, and filtering."
        )
        lines = [
            f"# {title}",
            "",
            lang_bar,
            "",
            subtitle,
            "",
            "## Contents",
            "",
            f"- **[`index/`](./index/README.md)** — Indexes for all {len(notes)} literature notes (by tag and by domain).",
            "- **[`ranking/`](./ranking/README.md)** — Note citation ranking aggregated from `experiences/`.",
            f"- **[`experiences/`](./experiences/README.md)** — {len(exp_notes)} experience log(s) ([TEMPLATE.md](./experiences/TEMPLATE.md)).",
            f"- **[`notes/`](./notes/README.md)** — Directory storing all {len(notes)} deep reading notes.",
            "",
            "## Recent Experiences",
            "",
        ]
        for e in exp_notes:
            exp_title = clean_inline(e.get("title") or e["filename"])
            lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./experiences/{e['filename']})")
        lines.extend([
            "",
            "## Note Tags",
            "",
            " · ".join(tag_pills),
            "",
        ])
    else:
        lang_bar = "[English](./README.md) | **中文**"
        subtitle = (
            "评测、核验、反作弊与 Judge 校准相关文献和实验经验。"
            if is_judge
            else "任务设计、环境合成、真值构造与筛选相关文献和实验经验。"
        )
        lines = [
            f"# {title}",
            "",
            lang_bar,
            "",
            subtitle,
            "",
            "## 目录内容",
            "",
            f"- **[`index/`](./index/README.zh.md)** — 全部 {len(notes)} 篇文献笔记的索引页（按标签与按调研方向）。",
            "- **[`ranking/`](./ranking/README.zh.md)** — 按 `experiences/` 引用次数统计的文献排行。",
            f"- **[`experiences/`](./experiences/README.zh.md)** — 共 {len(exp_notes)} 篇实验经验记录（模板见 [TEMPLATE.zh.md](./experiences/TEMPLATE.zh.md)）。",
            f"- **[`notes/`](./notes/README.zh.md)** — 存放全部 {len(notes)} 篇深度文献笔记的目录。",
            "",
            "## 近期实验经验",
            "",
        ]
        for e in exp_notes:
            exp_title = clean_inline(e.get("title") or e["filename"])
            badge = " `[EN]`" if e["is_fallback"] else ""
            lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./experiences/{e['filename']}){badge}")
        lines.extend([
            "",
            "## 笔记标签概览",
            "",
            " · ".join(tag_pills),
            "",
        ])

    return "\n".join(lines).rstrip() + "\n"


def render_ranking_md(kb_type: str, kb_data: dict[str, Any], lang: str) -> str:
    _, notes_by_slug, _, exps_by_slug = resolve_views(kb_data, lang)
    is_judge = kb_type == "judge"
    label = "Judge KB" if is_judge else "Builder KB"
    citations: dict[str, list[str]] = kb_data["citations"]
    counted_exps: int = kb_data["counted_exps"]

    ranked = sorted(
        [(slug, exp_slugs) for slug, exp_slugs in citations.items() if exp_slugs],
        key=lambda item: (-len(item[1]), str(notes_by_slug[item[0]].get("short_name") or "").lower()),
    )

    if lang == "en":
        lines = [
            f"# {label} · Citation Ranking",
            "",
            "**English** | [中文](./README.zh.md)",
            "",
            f"Automatically ranked by unique citations in the bottom `## Cited Notes` section of experience logs under `experiences/` (each log counts at most once per note; initial literature surveys `kb-bootstrap_*` are excluded). Back to [{label}](../README.md).",
            "",
        ]
        if not ranked:
            example = "- [EvalOpt](../notes/evalopt.md)" if is_judge else "- [EnvOpt](../notes/envopt.md)"
            lines.extend([
                "No citations recorded yet.",
                "",
                f"When logging a new run under `experiences/`, list consulted notes under `## 5. Cited Notes` (e.g., `{example}`), then run `python3 scripts/build_index.py` to update this leaderboard.",
                "",
            ])
            return "\n".join(lines)

        lines.extend([
            f"Aggregated across **{counted_exps}** experience logs citing **{len(ranked)}** notes:",
            "",
            "| Rank | Note | Tags | Citations | Cited By |",
            "| :---: | :--- | :--- | :---: | :--- |",
        ])
        for idx, (slug, exp_slugs) in enumerate(ranked, 1):
            note = notes_by_slug[slug]
            short_name = escape_cell(note.get("short_name") or note.get("title") or slug)
            tag_str = escape_cell(", ".join(note.get("tags") or []))
            exp_links = ", ".join(
                f"[{escape_cell(exps_by_slug[es].get('title') or es)} (`{exps_by_slug[es].get('date', '')}`)](../experiences/{exps_by_slug[es]['filename']})"
                for es in exp_slugs
            )
            lines.append(f"| {idx} | **[{short_name}](../notes/{note['filename']})** | {tag_str} | {len(exp_slugs)} | {exp_links} |")
    else:
        lines = [
            f"# {label} · 文献引用排行",
            "",
            "[English](./README.md) | **中文**",
            "",
            f"按 `experiences/` 底部引用文献列表自动统计，同一篇经验记录对同一篇文献计 1 次（初期文献调研综述 `kb-bootstrap_*` 不计入）。返回 [{label}](../README.zh.md)。",
            "",
        ]
        if not ranked:
            example = "- [EvalOpt](../notes/evalopt.md)" if is_judge else "- [EnvOpt](../notes/envopt.md)"
            lines.extend([
                "暂无引用记录。",
                "",
                f"在 `experiences/` 新增实验经验时，在文末 `## 5. Cited Notes` 下列出本次参考的笔记链接（如 `{example}`），运行 `python3 scripts/build_index.py` 即可自动生成并更新排行。",
                "",
            ])
            return "\n".join(lines)

        lines.extend([
            f"已统计 **{counted_exps}** 篇经验记录，共引用 **{len(ranked)}** 篇文献：",
            "",
            "| 排名 | 文献 | 标签 | 引用次数 | 引用来源 |",
            "| :---: | :--- | :--- | :---: | :--- |",
        ])
        for idx, (slug, exp_slugs) in enumerate(ranked, 1):
            note = notes_by_slug[slug]
            short_name = escape_cell(note.get("short_name") or note.get("title") or slug)
            badge = " `[EN]`" if note["is_fallback"] else ""
            tag_str = escape_cell("、".join(note.get("tags") or []))
            exp_links = "、".join(
                f"[{escape_cell(exps_by_slug[es].get('title') or es)} (`{exps_by_slug[es].get('date', '')}`)](../experiences/{exps_by_slug[es]['filename']})"
                + (" `[EN]`" if exps_by_slug[es]["is_fallback"] else "")
                for es in exp_slugs
            )
            lines.append(f"| {idx} | **[{short_name}](../notes/{note['filename']})**{badge} | {tag_str} | {len(exp_slugs)} | {exp_links} |")

    lines.append("")
    return "\n".join(lines)


def render_experiences_readme(kb_type: str, kb_data: dict[str, Any], lang: str) -> str:
    _, _, exp_notes, _ = resolve_views(kb_data, lang)
    is_builder = kb_type == "builder"

    if lang == "en":
        title = "Builder KB · Experiment Experiences" if is_builder else "Judge KB · Experiment Experiences"
        intro = (
            "Log a new experience note here after each benchmark construction run, capturing effective strategies, environment pitfalls, and reusable lessons."
            if is_builder
            else "Log a new experience note here after each benchmark evaluation or judge calibration run, capturing effective grading rules, reward hacks caught, and calibration lessons."
        )
        lines = [
            f"# {title}",
            "",
            "**English** | [中文](./README.zh.md)",
            "",
            intro,
            "",
            "- **Naming**: `<benchmark>_YYYY-MM-DD_<uid4>.md` (`<uid4>` is 4 random lowercase alphanumeric chars, e.g., `infra-bench_2026-12-10_a3f9.md`)",
            "- **Template**: [TEMPLATE.md](./TEMPLATE.md) (entries under `## 5. Cited Notes` automatically feed [ranking/](../ranking/README.md); initial survey `kb-bootstrap_*` is excluded)",
            "- **Rebuild index**: run `python3 scripts/build_index.py` from the repository root",
            "",
            "## Logs",
            "",
        ]
        for e in exp_notes:
            exp_title = clean_inline(e.get("title") or e["filename"])
            lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./{e['filename']})")
    else:
        title = "Builder KB · 实验经验" if is_builder else "Judge KB · 实验经验"
        intro = (
            "每次完成一次 Benchmark 构建流程后，都在本目录新增一篇经验总结，记录本次有效策略、废题与环境踩坑及可复用要点。"
            if is_builder
            else "每次完成一次 Benchmark 评测或 Judge 校准流程后，都在本目录新增一篇经验总结，记录本次有效判准、拦截的作弊/误判案例及校准教训。"
        )
        lines = [
            f"# {title}",
            "",
            "[English](./README.md) | **中文**",
            "",
            intro,
            "",
            "- **命名规范**：`<benchmark>_YYYY-MM-DD_<uid4>.md`（`<uid4>` 为 4 位随机小写字母或数字，如 `infra-bench_2026-12-10_a3f9.md`）",
            "- **撰写模板**：[TEMPLATE.zh.md](./TEMPLATE.zh.md)（文末引用文献会自动计入 [ranking/](../ranking/README.zh.md)；初期调研综述 `kb-bootstrap_*` 不计入引用排行）",
            "- **更新索引**：新增后在仓库根目录运行 `python3 scripts/build_index.py`",
            "",
            "## 经验列表",
            "",
        ]
        for e in exp_notes:
            exp_title = clean_inline(e.get("title") or e["filename"])
            badge = " `[EN]`" if e["is_fallback"] else ""
            lines.append(f"- `{e.get('date', '')}` · [{exp_title}](./{e['filename']}){badge}")

    lines.append("")
    return "\n".join(lines)


def render_kb_index_readme(
    kb_type: str, kb_data: dict[str, Any], lang: str, mc_titles: dict[str, str]
) -> str:
    notes, _, _, _ = resolve_views(kb_data, lang)
    label = "Judge KB" if kb_type == "judge" else "Builder KB"

    by_tag: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_cat: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for n in notes:
        for tag in n["tags"]:
            by_tag[tag].append(n)
        by_cat[get_category(n)].append(n)

    ordered_tags = sorted(by_tag.keys(), key=lambda t: (-len(by_tag[t]), t))
    nav_parts = [f"[{t}](#{github_anchor(t)}) ({len(by_tag[t])})" for t in ordered_tags]

    if lang == "en":
        lines = [
            f"# {label} · Note Index",
            "",
            "**English** | [中文](./README.zh.md)",
            "",
            f"{len(notes)} notes in total. Jump to [By Tag](#by-tag) · [By Domain](#by-domain) | Back to [{label}](../README.md) · [Citation Ranking](../ranking/README.md).",
            "",
            "## By Tag",
            "",
            "**Tags**: " + " · ".join(nav_parts),
            "",
        ]
    else:
        lines = [
            f"# {label} · 文献笔记索引",
            "",
            "[English](./README.md) | **中文**",
            "",
            f"共 {len(notes)} 篇笔记。跳转至 [按标签索引](#按标签索引) · [按调研方向索引](#按调研方向索引) | 返回 [{label}](../README.zh.md) · [引用排行](../ranking/README.zh.md)。",
            "",
            "## 按标签索引",
            "",
            "**标签导航**：" + " · ".join(nav_parts),
            "",
        ]

    for tag in ordered_tags:
        matched = sorted(
            by_tag[tag],
            key=lambda x: (-int(x.get("citation_count", 0)), str(x.get("short_name") or x.get("title") or x["slug"]).lower()),
        )
        lines.append(f"### {tag}")
        lines.append("")
        for n in matched:
            short_name = clean_inline(n.get("short_name") or n.get("title") or n["slug"])
            one_liner = clean_inline(n.get("one_liner"))
            ext = format_links(n.get("links"), lang)
            c = int(n.get("citation_count", 0))
            if lang == "en":
                ext_part = f" ({ext})" if ext else ""
                cite_part = f" `[cited {c}x]`" if c > 0 else ""
                lines.append(f"- **[{short_name}](../notes/{n['filename']})**{ext_part}{cite_part} — {one_liner}")
            else:
                ext_part = f"（{ext}）" if ext else ""
                badge = " `[EN]`" if n["is_fallback"] else ""
                cite_part = f" `[被引 {c} 次]`" if c > 0 else ""
                lines.append(f"- **[{short_name}](../notes/{n['filename']})**{badge}{ext_part}{cite_part} — {one_liner}")
        lines.append("")

    if lang == "en":
        lines.extend(["---", "", "## By Domain", ""])
    else:
        lines.extend(["---", "", "## 按调研方向索引", ""])

    for cat in sorted(by_cat.keys()):
        items = sorted(by_cat[cat], key=lambda x: str(x.get("short_name") or x.get("title") or x["slug"]).lower())
        cat_md = f"../../Material-Collection/{cat}.md"
        cat_label = mc_titles.get(cat, cat)
        prefix = cat.split("-", 1)[0]
        heading_text = f"{prefix}. {cat_label}" if cat_label != cat and prefix.isdigit() else cat_label
        lines.append(f"### [{heading_text}]({cat_md})")
        lines.append("")
        for n in items:
            short_name = clean_inline(n.get("short_name") or n.get("title") or n["slug"])
            one_liner = clean_inline(n.get("one_liner"))
            ext = format_links(n.get("links"), lang)
            if lang == "en":
                ext_part = f" ({ext})" if ext else ""
                lines.append(f"- **[{short_name}](../notes/{n['filename']})**{ext_part} — {one_liner}")
            else:
                ext_part = f"（{ext}）" if ext else ""
                badge = " `[EN]`" if n["is_fallback"] else ""
                lines.append(f"- **[{short_name}](../notes/{n['filename']})**{badge}{ext_part} — {one_liner}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_kb_notes_readme(kb_type: str, kb_data: dict[str, Any], lang: str) -> str:
    notes, _, _, _ = resolve_views(kb_data, lang)
    is_judge = kb_type == "judge"
    label = "Judge KB" if is_judge else "Builder KB"

    if lang == "en":
        perspective = (
            "evaluation, verification, rubric design, anti-cheating, and judge calibration"
            if is_judge
            else "benchmark construction, task design, environment synthesis, ground truth, and filtering"
        )
        lines = [
            f"# {label} · Notes",
            "",
            "**English** | [中文](./README.zh.md)",
            "",
            f"This directory stores deep reading notes ({len(notes)} works) written from the {perspective} perspective.",
            "",
            f"- **Browse by tag or domain**: [`../index/`](../index/README.md)",
            f"- **Citation ranking**: [`../ranking/`](../ranking/README.md)",
            f"- **Back to KB overview**: [{label}](../README.md)",
            "",
        ]
    else:
        perspective = (
            "评测、验证器、Rubric 设计、防作弊与裁判校准"
            if is_judge
            else "基准构建、任务设计、环境合成、真值构造与筛选"
        )
        lines = [
            f"# {label} · 文献笔记目录",
            "",
            "[English](./README.md) | **中文**",
            "",
            f"本目录用于存放从{perspective}视角撰写的深度论文与项目笔记（当前共 {len(notes)} 篇）。",
            "",
            f"- **按标签或调研方向查阅索引**：[`../index/`](../index/README.zh.md)",
            f"- **查看文献引用排行**：[`../ranking/`](../ranking/README.zh.md)",
            f"- **返回知识库总览**：[{label}](../README.zh.md)",
            "",
        ]

    return "\n".join(lines)


def write_kb_views(kb_type: str, kb_dir: Path, kb_data: dict[str, Any], mc_en: dict[str, str], mc_zh: dict[str, str]) -> None:
    (kb_dir / "README.md").write_text(render_kb_readme(kb_type, kb_data, "en"), encoding="utf-8")
    (kb_dir / "README.zh.md").write_text(render_kb_readme(kb_type, kb_data, "zh"), encoding="utf-8")
    index_dir = kb_dir / "index"
    index_dir.mkdir(parents=True, exist_ok=True)
    (index_dir / "README.md").write_text(render_kb_index_readme(kb_type, kb_data, "en", mc_en), encoding="utf-8")
    (index_dir / "README.zh.md").write_text(render_kb_index_readme(kb_type, kb_data, "zh", mc_zh), encoding="utf-8")
    ranking_dir = kb_dir / "ranking"
    ranking_dir.mkdir(parents=True, exist_ok=True)
    (ranking_dir / "README.md").write_text(render_ranking_md(kb_type, kb_data, "en"), encoding="utf-8")
    (ranking_dir / "README.zh.md").write_text(render_ranking_md(kb_type, kb_data, "zh"), encoding="utf-8")
    (kb_dir / "experiences" / "README.md").write_text(render_experiences_readme(kb_type, kb_data, "en"), encoding="utf-8")
    (kb_dir / "experiences" / "README.zh.md").write_text(render_experiences_readme(kb_type, kb_data, "zh"), encoding="utf-8")
    (kb_dir / "notes" / "README.md").write_text(render_kb_notes_readme(kb_type, kb_data, "en"), encoding="utf-8")
    (kb_dir / "notes" / "README.zh.md").write_text(render_kb_notes_readme(kb_type, kb_data, "zh"), encoding="utf-8")


def main() -> None:
    mc_en = load_mc_titles("README.md")
    mc_zh = load_mc_titles("README.zh.md")

    builder_data = scan_kb(REPO_ROOT / "builder-kb")
    judge_data = scan_kb(REPO_ROOT / "judge-kb")

    write_kb_views("builder", REPO_ROOT / "builder-kb", builder_data, mc_en, mc_zh)
    write_kb_views("judge", REPO_ROOT / "judge-kb", judge_data, mc_en, mc_zh)

    print(
        f"Updated bilingual Markdown indexes & rankings: "
        f"builder-kb ({len(builder_data['en_notes'])} EN / {len(builder_data['zh_notes'])} ZH notes, "
        f"{len(builder_data['en_exps'])} EN / {len(builder_data['zh_exps'])} ZH experiences), "
        f"judge-kb ({len(judge_data['en_notes'])} EN / {len(judge_data['zh_notes'])} ZH notes, "
        f"{len(judge_data['en_exps'])} EN / {len(judge_data['zh_exps'])} ZH experiences)."
    )


if __name__ == "__main__":
    main()
