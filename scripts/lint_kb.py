#!/usr/bin/env python3
"""Structural lint for the bilingual (EN primary + optional ZH companion) AutoBench Dual Knowledge Base."""

from __future__ import annotations

import datetime
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import unquote

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_ROOT = REPO_ROOT / "Material-Collection"

MD_LINK_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
NOTE_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
EXP_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*_(\d{4}-\d{2}-\d{2})_[a-z0-9]{4}$")
VALID_LINK_KEYS = {"paper", "code", "blog", "site", "dataset", "social"}
ALLOWED_NOTE_KEYS = {"title", "short_name", "year", "authors", "tags", "category", "one_liner", "links"}
ALLOWED_EXP_KEYS = {"title", "date"}
SPECIAL_FILES = {"README.md", "README.zh.md", "TEMPLATE.md", "TEMPLATE.zh.md"}


def is_zh_file(name: str) -> bool:
    return name.endswith(".zh.md")


def base_slug(name: str) -> str:
    if name.endswith(".zh.md"):
        return name[:-len(".zh.md")]
    if name.endswith(".md"):
        return name[:-len(".md")]
    return name


def parse_frontmatter(path: Path) -> tuple[dict[str, Any] | None, str, str | None]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        return None, text, "missing leading '---'"
    parts = text.split("\n---\n", 1)
    if len(parts) != 2:
        return None, text, "unclosed frontmatter '---'"
    try:
        meta = yaml.safe_load(parts[0][4:])
    except Exception as exc:
        return None, text, f"YAML parse error: {exc}"
    if not isinstance(meta, dict):
        return None, text, "frontmatter is not a YAML mapping"
    return meta, parts[1], None


def lint_links(md_path: Path, errors: list[str]) -> set[Path]:
    text = md_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    cleaned = re.sub(r"<!--.*?-->", "", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"`[^`\n]+`", "", cleaned)
    resolved: set[Path] = set()
    rel_src = md_path.relative_to(REPO_ROOT)
    in_judge = rel_src.parts[0] == "judge-kb"
    in_builder = rel_src.parts[0] == "builder-kb"

    for match in MD_LINK_RE.finditer(cleaned):
        raw_target = match.group(1).strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_str = unquote(raw_target.split("#", 1)[0].strip())
        if not target_str:
            continue
        target = (md_path.parent / target_str).resolve()
        if not target.exists():
            errors.append(f"[BROKEN LINK] {rel_src} -> {raw_target}")
            continue
        try:
            rel_tgt = target.relative_to(REPO_ROOT)
        except ValueError:
            errors.append(f"[EXTERNAL RELATIVE LINK] {rel_src} -> {raw_target} resolves outside repo")
            continue
        resolved.add(target)
        if in_judge and rel_tgt.parts[0] == "builder-kb":
            errors.append(f"[CROSS-KB LEAK] {rel_src} links into builder-kb ({raw_target})")
        if in_builder and rel_tgt.parts[0] == "judge-kb":
            errors.append(f"[CROSS-KB LEAK] {rel_src} links into judge-kb ({raw_target})")
    return resolved


def main() -> int:
    errors: list[str] = []

    counts = {
        ("builder", "note", "en"): 0,
        ("builder", "note", "zh"): 0,
        ("builder", "exp", "en"): 0,
        ("builder", "exp", "zh"): 0,
        ("judge", "note", "en"): 0,
        ("judge", "note", "zh"): 0,
        ("judge", "exp", "en"): 0,
        ("judge", "exp", "zh"): 0,
    }
    unique_works: set[str] = set()
    en_content_files: list[Path] = []
    zh_content_files: list[Path] = []

    scan_specs = [
        ("note", "builder", REPO_ROOT / "builder-kb" / "notes"),
        ("exp", "builder", REPO_ROOT / "builder-kb" / "experiences"),
        ("note", "judge", REPO_ROOT / "judge-kb" / "notes"),
        ("exp", "judge", REPO_ROOT / "judge-kb" / "experiences"),
    ]

    for kind, kb, base in scan_specs:
        if not base.exists():
            errors.append(f"[MISSING DIR] {base.relative_to(REPO_ROOT)}")
            continue
        for sub in sorted(base.iterdir()):
            if sub.is_dir():
                errors.append(f"[UNEXPECTED SUBDIR] {sub.relative_to(REPO_ROOT)}: subdirectories are not indexed")

        en_metas: dict[str, dict[str, Any]] = {}
        zh_metas: dict[str, tuple[Path, dict[str, Any]]] = {}

        for md_path in sorted(base.glob("*.md")):
            if md_path.name in SPECIAL_FILES:
                continue
            rel = md_path.relative_to(REPO_ROOT)
            zh = is_zh_file(md_path.name)
            lang = "zh" if zh else "en"
            slug = base_slug(md_path.name)

            if zh:
                zh_content_files.append(md_path)
            else:
                en_content_files.append(md_path)

            meta, _, err = parse_frontmatter(md_path)
            if err or meta is None:
                errors.append(f"[FRONTMATTER] {rel}: {err}")
                continue

            counts[(kb, kind, lang)] += 1
            if zh:
                zh_metas[slug] = (md_path, meta)
            else:
                en_metas[slug] = meta

            if kind == "note":
                if not zh:
                    unique_works.add(slug)

                if not NOTE_SLUG_RE.match(slug) or slug.endswith(".zh") or ".." in slug:
                    errors.append(f"[NAMING] {rel}: note filename must be <slug>.md or <slug>.zh.md (lowercase letters, digits, hyphens, dots)")

                unknown_keys = set(meta.keys()) - ALLOWED_NOTE_KEYS
                if unknown_keys:
                    errors.append(f"[SCHEMA] {rel}: unknown frontmatter keys {sorted(unknown_keys)}")

                for req in ("title", "short_name", "authors", "category", "one_liner"):
                    val = meta.get(req)
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"[SCHEMA] {rel}: missing non-empty '{req}'")

                year = meta.get("year")
                if not re.match(r"^\d{4}$", str(year or "").strip()):
                    errors.append(f"[SCHEMA] {rel}: missing/invalid 4-digit 'year'")

                tags = meta.get("tags")
                if not isinstance(tags, list) or not tags or not all(isinstance(t, str) and t.strip() for t in tags):
                    errors.append(f"[SCHEMA] {rel}: 'tags' must be a non-empty list of strings")
                elif len({t.strip().lower() for t in tags}) != len(tags):
                    errors.append(f"[SCHEMA] {rel}: duplicate entries in 'tags'")

                cat = str(meta.get("category") or "").strip()
                if cat and not (RAW_ROOT / f"{cat}.md").exists():
                    errors.append(f"[CATEGORY] {rel}: Material-Collection/{cat}.md does not exist")

                links = meta.get("links")
                if links is not None:
                    if not isinstance(links, dict):
                        errors.append(f"[SCHEMA] {rel}: 'links' must be a mapping")
                    else:
                        for lk, lv in links.items():
                            if lk not in VALID_LINK_KEYS:
                                errors.append(f"[SCHEMA] {rel}: unsupported links key '{lk}' (allowed: {', '.join(sorted(VALID_LINK_KEYS))})")
                            if not isinstance(lv, str) or not lv.strip().startswith(("http://", "https://")):
                                errors.append(f"[SCHEMA] {rel}: invalid URL in links.{lk}")

            else:
                unknown_keys = set(meta.keys()) - ALLOWED_EXP_KEYS
                if unknown_keys:
                    errors.append(f"[SCHEMA] {rel}: unknown frontmatter keys {sorted(unknown_keys)}")

                m = EXP_SLUG_RE.match(slug)
                if not m:
                    errors.append(f"[NAMING] {rel}: must match <benchmark>_YYYY-MM-DD_<uid4>.md (or .zh.md)")

                for req in ("title", "date"):
                    if not str(meta.get(req) or "").strip():
                        errors.append(f"[SCHEMA] {rel}: missing required key '{req}'")

                date_val = str(meta.get("date") or "").strip()
                try:
                    datetime.date.fromisoformat(date_val)
                except ValueError:
                    errors.append(f"[FORMAT] {rel}: date must be a valid calendar YYYY-MM-DD")
                else:
                    if m and m.group(1) != date_val:
                        errors.append(f"[DATE MISMATCH] {rel}: filename date ({m.group(1)}) != frontmatter date ({date_val})")

        # Ensure every .zh.md has an English primary .md and consistent core metadata
        for slug, (zh_path, zh_meta) in zh_metas.items():
            rel = zh_path.relative_to(REPO_ROOT)
            if slug not in en_metas:
                errors.append(f"[ORPHAN ZH] {rel}: missing primary English file {slug}.md")
                continue
            en_meta = en_metas[slug]
            if kind == "note":
                if str(zh_meta.get("category") or "").strip() != str(en_meta.get("category") or "").strip():
                    errors.append(f"[PARITY] {rel}: category differs from {slug}.md")
                if str(zh_meta.get("year") or "").strip() != str(en_meta.get("year") or "").strip():
                    errors.append(f"[PARITY] {rel}: year differs from {slug}.md")
            else:
                if str(zh_meta.get("date") or "").strip() != str(en_meta.get("date") or "").strip():
                    errors.append(f"[PARITY] {rel}: date differs from {slug}.md")

    # Check required generated index & ranking files exist
    for kb_folder in ("builder-kb", "judge-kb"):
        for req_rel in (
            "README.md",
            "README.zh.md",
            "index/README.md",
            "index/README.zh.md",
            "ranking/README.md",
            "ranking/README.zh.md",
            "notes/README.md",
            "notes/README.zh.md",
            "experiences/README.md",
            "experiences/README.zh.md",
        ):
            rfile = REPO_ROOT / kb_folder / req_rel
            if not rfile.exists():
                errors.append(f"[MISSING FILE] {rfile.relative_to(REPO_ROOT)}")

    # Link & orphan checks across all Markdown files
    en_index_targets: set[Path] = set()
    zh_index_targets: set[Path] = set()
    mc_en_targets: set[Path] = set()
    mc_zh_targets: set[Path] = set()

    docs = [
        REPO_ROOT / name
        for name in ("README.md", "README.zh.md", "CONTRIBUTING.md", "CONTRIBUTING.zh.md", "AGENTS.md", "AGENTS.zh.md")
    ]
    for folder in ("Material-Collection", "builder-kb", "judge-kb"):
        p = REPO_ROOT / folder
        if p.exists():
            docs.extend(sorted(p.rglob("*.md")))

    for doc in docs:
        if not doc.exists() or doc.name in ("TEMPLATE.md", "TEMPLATE.zh.md"):
            continue
        targets = lint_links(doc, errors)
        if doc.name == "README.md":
            en_index_targets.update(targets)
            if doc.parent == RAW_ROOT:
                mc_en_targets.update(targets)
        elif doc.name == "README.zh.md":
            zh_index_targets.update(targets)
            if doc.parent == RAW_ROOT:
                mc_zh_targets.update(targets)

    for cf in en_content_files:
        if cf.resolve() not in en_index_targets:
            errors.append(f"[ORPHAN] {cf.relative_to(REPO_ROOT)} not linked from any README.md")

    for cf in zh_content_files:
        if cf.resolve() not in zh_index_targets:
            errors.append(f"[ORPHAN] {cf.relative_to(REPO_ROOT)} not linked from any README.zh.md")

    if RAW_ROOT.exists():
        for raw_md in sorted(RAW_ROOT.glob("[0-9][0-9]-*.md")):
            if raw_md.resolve() not in mc_en_targets:
                errors.append(f"[ORPHAN] {raw_md.relative_to(REPO_ROOT)} not linked from Material-Collection/README.md")
            if raw_md.resolve() not in mc_zh_targets:
                errors.append(f"[ORPHAN] {raw_md.relative_to(REPO_ROOT)} not linked from Material-Collection/README.zh.md")

    print("=== AutoBench Dual-KB Lint Report ===")
    print(f"Unique Works in KBs:  {len(unique_works)}")
    print(
        f"Builder KB:           {counts[('builder', 'note', 'en')]} EN / {counts[('builder', 'note', 'zh')]} ZH notes"
        f" | {counts[('builder', 'exp', 'en')]} EN / {counts[('builder', 'exp', 'zh')]} ZH experiences"
    )
    print(
        f"Judge KB:             {counts[('judge', 'note', 'en')]} EN / {counts[('judge', 'note', 'zh')]} ZH notes"
        f" | {counts[('judge', 'exp', 'en')]} EN / {counts[('judge', 'exp', 'zh')]} ZH experiences"
    )
    print(f"Errors:               {len(errors)}")
    for e in errors:
        print("  ERR: ", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
