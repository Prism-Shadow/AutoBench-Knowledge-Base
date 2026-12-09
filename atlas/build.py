#!/usr/bin/env python3
"""Validate taxonomy.yaml and render it to taxonomy.json, TREE.md, tree.html, canvas.html and tree.svg.
Then validate pipelines.yaml against it and render pipelines.json, PIPELINES.md and pipelines.html.

taxonomy.yaml and pipelines.yaml are the sources of truth; every other file is generated.
Benchmark tree: root -> domain -> subdomain -> benchmark (leaf).
Pipeline tree: the same skeleton plus an `infra` domain, with pipelines as leaves; each pipeline's
`mirrors` points at benchmark leaves, which gives the cross-tree links and the coverage gaps.
"""
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
STATUSES = {"frontier", "candidate", "active", "saturated"}
STATUS_RANK = {"frontier": 0, "saturated": 1, "candidate": 2, "active": 3}


def fail(msg):
    sys.exit(f"[taxonomy] {msg}")


def load():
    data = yaml.safe_load((HERE / "taxonomy.yaml").read_text(encoding="utf-8"))
    sources = {s["id"]: s for s in data["sources"]}
    seen_nodes, seen_bench = set(), {}

    def check_id(node_id, where):
        if not node_id or node_id in seen_nodes:
            fail(f"missing or duplicate node id '{node_id}' at {where}")
        seen_nodes.add(node_id)

    for d in data["domains"]:
        check_id(d.get("id"), "domain")
        for unknown in set(d.get("labels", {})) - set(sources):
            fail(f"domain {d['id']}: label source '{unknown}' not in sources")
        for s in d["subdomains"]:
            check_id(s.get("id"), d["id"])
            if not s.get("benchmarks"):
                fail(f"subdomain {s['id']} has no benchmarks")
            for b in s["benchmarks"]:
                bid = b.get("id")
                if not bid or bid in seen_bench:
                    fail(f"missing or duplicate benchmark id '{bid}' (also in {seen_bench.get(bid)})")
                seen_bench[bid] = s["id"]
                if b.get("status") not in STATUSES:
                    fail(f"benchmark {bid}: status must be one of {sorted(STATUSES)}")
                for src in b.get("cited_by", []):
                    if src not in sources:
                        fail(f"benchmark {bid}: cited_by '{src}' not in sources")
                for key in ("name", "desc"):
                    if not b.get(key):
                        fail(f"benchmark {bid}: missing {key}")
    # Retired benchmarks stay resolvable for history and old pipeline edges, but are not in the tree.
    for a in data.get("archive") or []:
        aid = a.get("id")
        if not aid or aid in seen_bench:
            fail(f"archive: missing id or '{aid}' clashes with another benchmark")
        seen_bench[aid] = "archive"
        for key in ("name", "desc", "status", "from", "why"):
            if not a.get(key):
                fail(f"archive {aid}: missing {key}")
    active = {b["id"] for d in data["domains"] for s in d["subdomains"] for b in s["benchmarks"]}
    for a in data.get("archive") or []:
        for key in ("succ", "mirror_to"):
            if a.get(key) and a[key] not in active:
                fail(f"archive {a['id']}: {key} '{a[key]}' is not a benchmark in the tree")
    return data


def to_tree(data):
    """Uniform node tree for programmatic use and the HTML viewer."""
    def leaf(b):
        out = {"type": "benchmark", **b}
        out.setdefault("cited_by", [])
        return out

    def ordered(benchmarks):
        # Mainstream first: by status, then by how many vendors cite it; stable otherwise.
        return sorted(benchmarks, key=lambda b: (STATUS_RANK[b["status"]], -len(b.get("cited_by", []))))

    return {
        "type": "root",
        "id": "root",
        "name": data["meta"]["title"],
        "meta": data["meta"],
        "sources": data["sources"],
        "archive": data.get("archive") or [],
        "children": [
            {
                "type": "domain",
                "id": d["id"],
                "name": d["name"],
                "name_en": d["name_en"],
                "desc": d.get("desc", ""),
                "labels": d.get("labels", {}),
                "children": [
                    {
                        "type": "subdomain",
                        "id": s["id"],
                        "name": s["name"],
                        "name_en": s["name_en"],
                        "children": [leaf(b) for b in ordered(s["benchmarks"])],
                    }
                    for s in d["subdomains"]
                ],
            }
            for d in data["domains"]
        ],
    }


def render_md(tree):
    meta, srcs = tree["meta"], {s["id"]: s for s in tree["sources"]}
    n_bench = sum(len(s["children"]) for d in tree["children"] for s in d["children"])
    n_sub = sum(len(d["children"]) for d in tree["children"])
    lines = [
        f"# {meta['title']}",
        "",
        f"> 生成自 `taxonomy.yaml`（勿手改本文件），更新于 {meta['updated']}。"
        f" {len(tree['children'])} 个 domain / {n_sub} 个子类 / {n_bench} 个 benchmark。",
        "",
        "状态：`frontier` = 出现在 2026 下半年旗舰模型（指令/agent 版）发布评测表且仍有区分度；"
        "`saturated` = 仍被引用但头部模型接近上限；`candidate` = 2025-12 以后发布、尚未进入所读旗舰表的新评测，收录观察；"
        "`active` = 仍在维护或常用，但未进入所读旗舰表（或只见于基座表）。已退场的 benchmark 移入文末「已归档」。"
        "“引用来源”只列实际在该厂商发布表中出现的条目。同一子类内按状态、引用厂商数排序。",
        "",
        "## 总览",
        "",
        "```",
        tree["name"],
    ]
    for i, d in enumerate(tree["children"]):
        last_d = i == len(tree["children"]) - 1
        lines.append(f"{'└──' if last_d else '├──'} {d['name']} ({d['name_en']})")
        for j, s in enumerate(d["children"]):
            last_s = j == len(d["children"]) - 1
            pad = "    " if last_d else "│   "
            names = ", ".join(b["name"] for b in s["children"])
            lines.append(f"{pad}{'└──' if last_s else '├──'} {s['name']}: {names}")
    lines += ["```", ""]

    for d in tree["children"]:
        lines += [f"## {d['name']} · {d['name_en']}", ""]
        if d["desc"]:
            lines += [d["desc"], ""]
        if d["labels"]:
            refs = "；".join(f"{srcs[k]['short']}: {v}" for k, v in d["labels"].items())
            lines += [f"厂商原始分组：{refs}", ""]
        for s in d["children"]:
            lines += [
                f"### {s['name']} · {s['name_en']}",
                "",
                "| Benchmark | 说明 | 状态 | 引用来源 |",
                "|---|---|---|---|",
            ]
            for b in s["children"]:
                name = f"[{b['name']}]({b['url']})" if b.get("url") else b["name"]
                cited = ", ".join(srcs[c]["short"] for c in b["cited_by"]) or "—"
                desc = b["desc"].replace("|", "\\|")
                lines.append(f"| {name} | {desc} | {b['status']} | {cited} |")
            lines.append("")

    if tree["archive"]:
        subs = {s["id"]: s["name"] for d in tree["children"] for s in d["children"]}
        names = {b["id"]: b["name"] for d in tree["children"] for s in d["children"] for b in s["children"]}
        lines += [
            f"## 已归档（{len(tree['archive'])}）",
            "",
            "已退场或已饱和且不再被列出的 benchmark，保留以便追溯和解析旧的管线对标边。",
            "",
            "| Benchmark | 原子类 | 原状态 | 后继 | 归档理由 |",
            "|---|---|---|---|---|",
        ]
        for a in tree["archive"]:
            succ = names.get(a.get("succ"), "—")
            lines.append(f"| {a['name']} | {subs.get(a['from'], a['from'])} | {a['status']} | {succ} | {a['why']} |")
        lines.append("")

    lines += ["## 来源", ""]
    for s in tree["sources"]:
        url = f" — {s['url']}" if s.get("url") else ""
        lines.append(f"- **{s['short']}**：{s['name']}{url}")
    return "\n".join(lines) + "\n"


PIPELINE_REQUIRED = ("id", "name", "date", "url", "desc", "artifact", "source", "verifier", "open")
OPEN_RANK = {"full": 0, "data": 1, "code": 2, "gated": 3, "paper": 4}


def load_pipelines(tax):
    """Validate pipelines.yaml against the benchmark taxonomy it hangs off."""
    data = yaml.safe_load((HERE / "pipelines.yaml").read_text(encoding="utf-8"))
    subdomains = {s["id"] for d in tax["domains"] for s in d["subdomains"]}
    benchmarks = {b["id"] for d in tax["domains"] for s in d["subdomains"] for b in s["benchmarks"]}
    archived = {a["id"] for a in tax.get("archive") or []}
    infra = data["infra"]
    infra_subs = {s["id"] for s in infra["subdomains"]}
    if infra["id"] in {d["id"] for d in tax["domains"]} or infra_subs & subdomains:
        fail("pipelines: infra domain or subdomain ids clash with taxonomy ids")
    facets = data["facets"]
    if set(facets) != {"artifact", "source", "verifier", "open"} or set(facets["open"]["values"]) != set(OPEN_RANK):
        fail("pipelines: facets must define artifact, source, verifier and the open values " + ", ".join(OPEN_RANK))
    seen = {}
    for g in data["groups"]:
        sid = g.get("subdomain")
        if sid not in subdomains | infra_subs:
            fail(f"pipelines: unknown subdomain '{sid}'")
        for p in g.get("pipelines") or []:
            pid = p.get("id")
            if not pid or pid in seen:
                fail(f"pipelines: missing or duplicate id '{pid}' (also in {seen.get(pid)})")
            seen[pid] = sid
            for key in PIPELINE_REQUIRED:
                if not p.get(key):
                    fail(f"pipeline {pid}: missing {key}")
            if not re.fullmatch(r"\d{4}(-\d{2})?", str(p["date"])):
                fail(f"pipeline {pid}: date must be YYYY or YYYY-MM, got '{p['date']}'")
            for key, facet in facets.items():
                if p[key] not in facet["values"]:
                    fail(f"pipeline {pid}: {key} '{p[key]}' not in {sorted(facet['values'])}")
            for m in p.get("mirrors") or []:
                if m not in benchmarks:
                    fail(f"pipeline {pid}: mirrors '{m}' is not a benchmark id in taxonomy.yaml")
            for m in p.get("mirrors_archived") or []:
                if m not in archived:
                    fail(f"pipeline {pid}: mirrors_archived '{m}' is not in taxonomy.yaml's archive")
    for p in data.get("archive") or []:
        pid = p.get("id")
        if not pid or pid in seen:
            fail(f"pipelines archive: missing id or '{pid}' clashes with another pipeline")
        seen[pid] = "archive"
        for key in ("name", "from", "why"):
            if not p.get(key):
                fail(f"pipelines archive {pid}: missing {key}")
    for p in data.get("archive") or []:
        if p.get("succ") and seen.get(p["succ"]) in (None, "archive"):
            fail(f"pipelines archive {p['id']}: succ '{p['succ']}' is not a pipeline in the tree")
    return data


def to_pipeline_tree(tree, data):
    """Pipeline tree on the benchmark tree's skeleton; every taxonomy subdomain also lists its
    benchmarks with the pipelines that mirror them, so coverage and gaps need no second lookup."""
    groups = {}
    for g in data["groups"]:
        groups.setdefault(g["subdomain"], []).extend(g.get("pipelines") or [])
    mirrored_by = {}
    for ps in groups.values():
        for p in ps:
            for m in p.get("mirrors") or []:
                mirrored_by.setdefault(m, []).append(p["id"])

    def leaf(p):
        return {"type": "pipeline", **p, "date": str(p["date"]), "mirrors": p.get("mirrors") or [],
                "mirrors_archived": p.get("mirrors_archived") or []}

    def ordered(ps):
        # Open first, then the ones that reach more benchmarks, newest first within a tie.
        ps = sorted(ps, key=lambda p: str(p["date"]), reverse=True)
        return sorted(ps, key=lambda p: (OPEN_RANK[p["open"]], -len(p.get("mirrors") or [])))

    def subdomain(s, benchmarks=None):
        node = {
            "type": "subdomain",
            "id": s["id"],
            "name": s["name"],
            "name_en": s["name_en"],
            "children": [leaf(p) for p in ordered(groups.get(s["id"], []))],
        }
        if benchmarks is not None:
            node["benchmarks"] = [
                {"id": b["id"], "name": b["name"], "status": b["status"], "pipelines": mirrored_by.get(b["id"], [])}
                for b in benchmarks
            ]
        return node

    infra = data["infra"]
    domains = [{
        "type": "domain",
        "id": infra["id"],
        "name": infra["name"],
        "name_en": infra["name_en"],
        "desc": infra.get("desc", ""),
        "children": [subdomain(s) for s in infra["subdomains"]],
    }]
    domains += [
        {
            "type": "domain",
            "id": d["id"],
            "name": d["name"],
            "name_en": d["name_en"],
            "desc": d["desc"],
            "children": [subdomain(s, s["children"]) for s in d["children"]],
        }
        for d in tree["children"]
    ]
    return {
        "type": "root",
        "id": "root",
        "name": data["meta"]["title"],
        "meta": data["meta"],
        "facets": data["facets"],
        "bench_archive": {a["id"]: a["name"] for a in tree["archive"]},
        "archive": data.get("archive") or [],
        "children": domains,
    }


def render_pipelines_md(ptree):
    meta, facets = ptree["meta"], ptree["facets"]
    leaves = [p for d in ptree["children"] for s in d["children"] for p in s["children"]]
    benches = [b for d in ptree["children"] for s in d["children"] for b in s.get("benchmarks", [])]
    names = {b["id"]: b["name"] for b in benches}
    opened = {p["id"] for p in leaves if p["open"] != "paper"}
    covered = [b for b in benches if b["pipelines"]]
    covered_open = [b for b in covered if set(b["pipelines"]) & opened]
    n_sub = sum(len(d["children"]) for d in ptree["children"])
    by_open = "、".join(
        f"{facets['open']['values'][k]} {sum(p['open'] == k for p in leaves)}" for k in facets["open"]["values"]
    )
    lines = [
        f"# {meta['title']}",
        "",
        f"> 生成自 `pipelines.yaml`（勿手改本文件），更新于 {meta['updated']}。"
        f" {len(ptree['children'])} 个 domain / {n_sub} 个子类 / {len(leaves)} 条管线（{by_open}）。"
        f" 详细论证见 `{meta['report']}`。",
        "",
        "骨架与 benchmark 树（`TREE.md`）相同：同一套 domain 与子类 id，另加「跨域基础设施」。"
        "每条管线用 `mirrors` 指向它能复刻、刷新或有训练增益的 benchmark。"
        f"{len(benches)} 个 benchmark 中 {len(covered)} 个至少有一条对应管线，"
        f"其中 {len(covered_open)} 个有公开（非仅论文）的管线；其余 {len(benches) - len(covered)} 个是缺口。",
        "",
        "标签：" + "；".join(
            f"{f['label']} " + "、".join(f"`{k}` {v}" for k, v in f["values"].items()) for f in facets.values()
        ),
        "",
        "## 总览",
        "",
        "```",
        ptree["name"],
    ]
    for i, d in enumerate(ptree["children"]):
        last_d = i == len(ptree["children"]) - 1
        lines.append(f"{'└──' if last_d else '├──'} {d['name']} ({d['name_en']})")
        for j, s in enumerate(d["children"]):
            last_s = j == len(d["children"]) - 1
            pad = "    " if last_d else "│   "
            items = ", ".join(p["name"] for p in s["children"]) or "（暂无）"
            lines.append(f"{pad}{'└──' if last_s else '├──'} {s['name']}: {items}")
    lines += ["```", ""]

    def cell(s):
        return str(s).replace("|", "\\|").replace("\n", " ")

    for d in ptree["children"]:
        lines += [f"## {d['name']} · {d['name_en']}", ""]
        if d["desc"]:
            lines += [d["desc"], ""]
        for s in d["children"]:
            lines += [f"### {s['name']} · {s['name_en']}", ""]
            if s["children"]:
                lines += ["| 管线 | 说明 | 产物 · 来源 · 判分 | 开放 | 对应 benchmark |", "|---|---|---|---|---|"]
                for p in s["children"]:
                    who = " · ".join(x for x in (p.get("org"), p["date"]) if x)
                    detail = "".join(
                        f"<br>{label}：{cell(p[k])}"
                        for k, label in (("scale", "规模"), ("gate", "门禁"), ("knob", "难度"), ("evidence", "证据"), ("caveat", "注意"))
                        if p.get(k)
                    )
                    fx = " · ".join(facets[k]["values"][p[k]] for k in ("artifact", "source", "verifier"))
                    mir = ", ".join(names[m] for m in p["mirrors"]) or "—"
                    if p["mirrors_archived"]:
                        mir += "<br>原对标（已归档）：" + ", ".join(ptree["bench_archive"][m] for m in p["mirrors_archived"])
                    lines.append(
                        f"| [{cell(p['name'])}]({p['url']})<br>{cell(who)} | {cell(p['desc'])}{detail} | {fx} "
                        f"| {facets['open']['values'][p['open']]} | {cell(mir)} |"
                    )
                lines.append("")
            else:
                lines += ["暂无收录的管线。", ""]
            gaps = [b["name"] for b in s.get("benchmarks", []) if not b["pipelines"]]
            if gaps:
                lines += [f"缺口（无对应管线的 benchmark）：{', '.join(gaps)}", ""]
    if ptree["archive"]:
        lines += [f"## 已归档管线（{len(ptree['archive'])}）", "", "| 管线 | 原子类 | 后继 | 归档理由 |", "|---|---|---|---|"]
        for p in ptree["archive"]:
            label = f"[{cell(p['name'])}]({p['url']})" if p.get("url") else cell(p["name"])
            lines.append(f"| {label} | {p['from']} | {p.get('succ') or '—'} | {cell(p['why'])} |")
        lines.append("")
    return "\n".join(lines) + "\n"


# Helvetica advance widths (1/1000 em) for ASCII 32..126. Arial is metric-compatible, so chip sizes
# computed here hold wherever the SVG falls back to Arial; CJK glyphs are a full em in any CJK font.
ASCII_WIDTHS = [
    278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556,
    556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667,
    611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667,
    667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500,
    222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584,
]


def text_width(s, size, bold=False):
    w = 0.0
    for ch in s:
        o = ord(ch)
        if 32 <= o < 127:
            w += ASCII_WIDTHS[o - 32] / 1000
        elif o >= 0x2E80:
            w += 1.0
        else:
            w += 0.6
    return w * size * (1.06 if bold else 1.0)


def render_svg(tree):
    """Left-to-right tree poster: root -> domain -> subdomain -> rows of benchmark chips."""
    from html import escape

    font = "Helvetica,Arial,'PingFang SC','Hiragino Sans GB','Microsoft YaHei',sans-serif"
    ink, muted, rule, em, claret = "#0b0f0d", "#5b6660", "#b9c4be", "#00a86b", "#b0244f"
    chip_style = {  # fill, border, dot fill, dot stroke, dash; status also differs by dot fill vs ring
        "frontier": ("#e6f6ef", em, em, em, ""),
        "saturated": ("#fbe8ee", claret, claret, claret, ""),
        "candidate": ("#ffffff", em, "#ffffff", em, ' stroke-dasharray="3 2"'),
        "active": ("#ffffff", "#8a948f", "#ffffff", ink, ""),
    }
    srcs = {s["id"]: s["short"] for s in tree["sources"]}
    domains = tree["children"]
    n_bench = sum(len(s["children"]) for d in domains for s in d["children"])
    n_sub = sum(len(d["children"]) for d in domains)

    def chip_width(b):
        n = len(b["cited_by"])
        return 18 + text_width(b["name"], 12) + (text_width(str(n), 10.5) + 7 if n else 0) + 9

    root_w = 168
    dom_w = max(text_width(d["name"], 15, bold=True) + 52 for d in domains)
    sub_w = max(text_width(s["name"], 13) + 44 for d in domains for s in d["children"])
    x_dom = 40 + root_w + 56
    x_sub = x_dom + dom_w + 48
    x_chip = x_sub + sub_w + 34
    chip_area = 940
    width = int(x_chip + chip_area + 40)
    line_h, top = 28, 168

    # Layout pass: chips wrap into lines; parents sit at the centre of their children.
    y, layout = top, []
    for d in domains:
        subs = []
        for s in d["children"]:
            lines, cur, x = [], [], x_chip
            for b in s["children"]:
                w = chip_width(b)
                if cur and x + w > x_chip + chip_area:
                    lines.append(cur)
                    cur, x = [], x_chip
                cur.append((b, x, w))
                x += w + 6
            lines.append(cur)
            first = y + line_h / 2
            last = first + (len(lines) - 1) * line_h
            subs.append({"node": s, "lines": lines, "y0": y, "cy": (first + last) / 2})
            y += len(lines) * line_h + 8
        layout.append({"node": d, "subs": subs, "cy": (subs[0]["cy"] + subs[-1]["cy"]) / 2})
        y += 18
    height = int(y + 22)
    root_cy = (layout[0]["cy"] + layout[-1]["cy"]) / 2

    def link(x1, y1, x2, y2):
        mx = (x1 + x2) / 2
        return f'<path d="M{x1:.1f} {y1:.1f}C{mx:.1f} {y1:.1f} {mx:.1f} {y2:.1f} {x2:.1f} {y2:.1f}"/>'

    links, nodes = [], []
    for dl in layout:
        links.append(link(40 + root_w, root_cy, x_dom, dl["cy"]))
        for sl in dl["subs"]:
            links.append(link(x_dom + dom_w, dl["cy"], x_sub, sl["cy"]))
            bx = x_chip - 14
            links.append(f'<path d="M{x_sub + sub_w:.1f} {sl["cy"]:.1f}H{bx:.1f}"/>')
            ys = [sl["y0"] + line_h / 2 + i * line_h for i in range(len(sl["lines"]))]
            if len(ys) > 1:
                links.append(f'<path d="M{bx:.1f} {ys[0]:.1f}V{ys[-1]:.1f}"/>')
            links += [f'<path d="M{bx:.1f} {ly:.1f}H{x_chip - 3:.1f}"/>' for ly in ys]

    nodes.append(
        f'<rect x="40" y="{root_cy - 30:.1f}" width="{root_w}" height="60" rx="8" fill="{em}"/>'
        f'<text x="{40 + root_w / 2}" y="{root_cy - 5:.1f}" text-anchor="middle" fill="#fff" font-size="17" font-weight="800">LLM Benchmark</text>'
        f'<text x="{40 + root_w / 2}" y="{root_cy + 16:.1f}" text-anchor="middle" fill="#fff" font-size="12">{n_bench} 个 benchmark</text>'
    )
    for dl in layout:
        d, cy = dl["node"], dl["cy"]
        n = sum(len(s["children"]) for s in d["children"])
        nodes.append(
            f'<g><title>{escape(d["name_en"])}</title>'
            f'<rect x="{x_dom}" y="{cy - 17:.1f}" width="{dom_w:.0f}" height="34" rx="6" fill="{ink}"/>'
            f'<text x="{x_dom + 14}" y="{cy + 5.5:.1f}" fill="#fff" font-size="15" font-weight="700">{escape(d["name"])}</text>'
            f'<text x="{x_dom + dom_w - 12:.1f}" y="{cy + 4.5:.1f}" text-anchor="end" fill="#9fdcc2" font-size="12">{n}</text></g>'
        )
        for sl in dl["subs"]:
            s, scy = sl["node"], sl["cy"]
            nodes.append(
                f'<g><title>{escape(s["name_en"])}</title>'
                f'<rect x="{x_sub}" y="{scy - 13:.1f}" width="{sub_w:.0f}" height="26" rx="5" fill="#fff" stroke="#c8d2cc"/>'
                f'<text x="{x_sub + 11}" y="{scy + 4.5:.1f}" fill="{ink}" font-size="13">{escape(s["name"])}</text>'
                f'<text x="{x_sub + sub_w - 10:.1f}" y="{scy + 4:.1f}" text-anchor="end" fill="{muted}" font-size="11">{len(s["children"])}</text></g>'
            )
            for i, line in enumerate(sl["lines"]):
                ly = sl["y0"] + line_h / 2 + i * line_h
                for b, x, w in line:
                    fill, border, dot, dot_stroke, dash = chip_style[b["status"]]
                    n = len(b["cited_by"])
                    tip = f'{b["name"]}（{b["status"]}）：{b["desc"]}'
                    if n:
                        tip += "。见于 " + "、".join(srcs[c] for c in b["cited_by"])
                    text_fill = ink
                    count = (
                        f'<text x="{x + w - 9:.1f}" y="{ly + 4:.1f}" text-anchor="end" fill="{muted}" font-size="10.5">{n}</text>'
                        if n else ""
                    )
                    nodes.append(
                        f'<g><title>{escape(tip)}</title>'
                        f'<rect x="{x:.1f}" y="{ly - 11:.1f}" width="{w:.1f}" height="22" rx="4" fill="{fill}" stroke="{border}"{dash}/>'
                        f'<circle cx="{x + 9.5:.1f}" cy="{ly:.1f}" r="3.6" fill="{dot}" stroke="{dot_stroke}" stroke-width="1.4"/>'
                        f'<text x="{x + 18:.1f}" y="{ly + 4.3:.1f}" fill="{text_fill}" font-size="12">{escape(b["name"])}</text>'
                        f"{count}</g>"
                    )

    legend, lx = [], 40
    for status, label in [("frontier", "frontier 旗舰发布表在用"), ("saturated", "saturated 已饱和"),
                          ("candidate", "candidate 新评测待观察"), ("active", "active 在用但未进旗舰表")]:
        fill, border, dot, dot_stroke, dash = chip_style[status]
        w = 18 + text_width(label, 12) + 9
        legend.append(
            f'<rect x="{lx}" y="104" width="{w:.1f}" height="22" rx="4" fill="{fill}" stroke="{border}"{dash}/>'
            f'<circle cx="{lx + 9.5}" cy="115" r="3.6" fill="{dot}" stroke="{dot_stroke}" stroke-width="1.4"/>'
            f'<text x="{lx + 18}" y="119.3" fill="{ink}" font-size="12">{label}</text>'
        )
        lx += w + 10
    legend.append(f'<text x="{lx + 6:.1f}" y="119.3" fill="{muted}" font-size="12">右侧数字 = 列出该 benchmark 的厂商数（共 {len(srcs)} 家）</text>')

    meta = tree["meta"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" font-family="{font}">\n'
        f'<rect width="{width}" height="{height}" fill="#fff"/>\n'
        f'<text x="40" y="58" fill="{ink}" font-size="30" font-weight="800">{escape(tree["name"])}</text>\n'
        f'<text x="40" y="86" fill="{muted}" font-size="14">{len(domains)} 个 domain · {n_sub} 个子类 · {n_bench} 个 benchmark'
        f' · 分类依据 {len(srcs)} 家厂商 2026 下半年旗舰发布评测表 · 更新于 {escape(str(meta["updated"]))}</text>\n'
        + "".join(legend)
        + f'\n<g fill="none" stroke="{rule}" stroke-width="1.5">' + "".join(links) + "</g>\n"
        + "\n".join(nodes)
        + "\n</svg>\n"
    )


KB_IR_JUDGE_FACETS = ("mechanism", "grading_target", "audit_focus", "rigor")
KB_IR_BUILDER_FACETS = ("paradigm", "anti_sat", "runtime")
KB_IR_ALL_FACETS = ("bench_eval",) + KB_IR_JUDGE_FACETS + KB_IR_BUILDER_FACETS
BENCH_EVAL_RANK = {"third_party_audit": 0, "meta_benchmark": 1, "source_code_audit": 2, "self_audit": 3, "none": 4}


def load_kb_ir(tax, pip_data):
    """Validate kb_ir.yaml against taxonomy.yaml, pipelines.yaml, and judge-kb/ + builder-kb/ notes."""
    ir_path = HERE / "kb_ir.yaml"
    if not ir_path.is_file():
        return None
    data = yaml.safe_load(ir_path.read_text(encoding="utf-8"))
    facets = data.get("facets") or {}
    if set(facets) != set(KB_IR_ALL_FACETS):
        fail(f"kb_ir: facets must define {sorted(KB_IR_ALL_FACETS)}, got {sorted(facets)}")

    benches = {b["id"] for d in tax["domains"] for s in d["subdomains"] for b in s["benchmarks"]}
    abenches = {a["id"] for a in (tax.get("archive") or [])}
    all_benches = benches | abenches
    pipes = {p["id"] for g in pip_data["groups"] for p in (g.get("pipelines") or [])}
    apipes = {a["id"] for a in (pip_data.get("archive") or [])}
    all_pipes = pipes | apipes

    repo_root = HERE.parent
    seen = set()
    j_slugs_ir, b_slugs_ir = set(), set()

    for w in data.get("works") or []:
        wid = w.get("id")
        if not wid or wid in seen:
            fail(f"kb_ir: missing or duplicate work id '{wid}'")
        seen.add(wid)
        for key in ("name", "year", "category"):
            if not w.get(key):
                fail(f"kb_ir {wid}: missing {key}")
        if "judge" not in w and "builder" not in w:
            fail(f"kb_ir {wid}: must have at least one of 'judge' or 'builder'")
        for ref in w.get("atlas_refs") or []:
            kind, _, rid = str(ref).partition(":")
            if kind == "bench" and rid not in all_benches:
                fail(f"kb_ir {wid}: unknown bench atlas_ref '{rid}'")
            elif kind == "pipe" and rid not in all_pipes:
                fail(f"kb_ir {wid}: unknown pipe atlas_ref '{rid}'")
            elif kind not in ("bench", "pipe"):
                fail(f"kb_ir {wid}: invalid atlas_ref '{ref}' (expected bench:<id> or pipe:<id>)")

        if "judge" in w:
            j = w["judge"]
            j_slugs_ir.add(wid)
            note_rel = j.get("note")
            if not note_rel or not (repo_root / note_rel).is_file():
                fail(f"kb_ir {wid}: judge.note '{note_rel}' does not exist")
            if j.get("bench_eval") not in facets["bench_eval"]["values"]:
                fail(f"kb_ir {wid}: invalid judge.bench_eval '{j.get('bench_eval')}'")
            for fkey in KB_IR_JUDGE_FACETS:
                vals = j.get(fkey) or []
                if not vals:
                    fail(f"kb_ir {wid}: judge.{fkey} must be non-empty")
                for v in vals:
                    if v not in facets[fkey]["values"]:
                        fail(f"kb_ir {wid}: invalid judge.{fkey} value '{v}'")
            for a in j.get("audited_benches") or []:
                if a.get("id") not in all_benches:
                    fail(f"kb_ir {wid}: unknown audited_benches id '{a.get('id')}'")
                if not a.get("finding"):
                    fail(f"kb_ir {wid}: audited_benches '{a.get('id')}' missing finding")
            if not j.get("evidence"):
                fail(f"kb_ir {wid}: missing judge.evidence")

        if "builder" in w:
            b = w["builder"]
            b_slugs_ir.add(wid)
            note_rel = b.get("note")
            if not note_rel or not (repo_root / note_rel).is_file():
                fail(f"kb_ir {wid}: builder.note '{note_rel}' does not exist")
            for fkey in KB_IR_BUILDER_FACETS:
                vals = b.get(fkey) or []
                if not vals:
                    fail(f"kb_ir {wid}: builder.{fkey} must be non-empty")
                for v in vals:
                    if v not in facets[fkey]["values"]:
                        fail(f"kb_ir {wid}: invalid builder.{fkey} value '{v}'")
            if not b.get("evidence"):
                fail(f"kb_ir {wid}: missing builder.evidence")

    # Enforce 1:1 coverage with judge-kb/notes/ and builder-kb/notes/
    j_dir = repo_root / "judge-kb" / "notes"
    b_dir = repo_root / "builder-kb" / "notes"
    if j_dir.is_dir():
        j_disk = {p.stem for p in j_dir.glob("*.md") if p.name != "README.md" and not p.name.endswith(".zh.md")}
        if j_disk != j_slugs_ir:
            fail(f"kb_ir: judge-kb/notes mismatch (missing={sorted(j_disk - j_slugs_ir)}, extra={sorted(j_slugs_ir - j_disk)})")
    if b_dir.is_dir():
        b_disk = {p.stem for p in b_dir.glob("*.md") if p.name != "README.md" and not p.name.endswith(".zh.md")}
        if b_disk != b_slugs_ir:
            fail(f"kb_ir: builder-kb/notes mismatch (missing={sorted(b_disk - b_slugs_ir)}, extra={sorted(b_slugs_ir - b_disk)})")
    return data


def to_kb_ir(data, tree):
    """Build kb_ir.json with reverse indexes from benchmark ids to audits and KB notes."""
    live_benches = {b["id"]: b for d in tree["children"] for s in d["children"] for b in s["children"]}
    arch_benches = {a["id"]: a for a in tree.get("archive") or []}

    bench_to_audits = {}
    bench_to_notes = {}
    eval_counts = {k: 0 for k in data["facets"]["bench_eval"]["values"]}

    for w in data["works"]:
        j = w.get("judge")
        b = w.get("builder")
        if j:
            eval_counts[j["bench_eval"]] = eval_counts.get(j["bench_eval"], 0) + 1
            for a in j.get("audited_benches") or []:
                bench_to_audits.setdefault(a["id"], []).append({
                    "work_id": w["id"],
                    "work_name": w["name"],
                    "year": w["year"],
                    "bench_eval": j["bench_eval"],
                    "finding": a["finding"],
                    "note": j["note"],
                })
        # Map atlas_refs bench:<id> to KB notes
        linked_benches = []
        for ref in w.get("atlas_refs") or []:
            if ref.startswith("bench:"):
                linked_benches.append(ref.split(":", 1)[1])
        for bid in linked_benches:
            bench_to_notes.setdefault(bid, []).append({
                "work_id": w["id"],
                "work_name": w["name"],
                "judge_note": j["note"] if j else None,
                "builder_note": b["note"] if b else None,
                "bench_eval": j["bench_eval"] if j else None,
            })

    # Sort audits per benchmark by bench_eval rigor rank, then newest year
    for bid, items in bench_to_audits.items():
        items.sort(key=lambda x: (BENCH_EVAL_RANK.get(x["bench_eval"], 9), -int(x["year"]), x["work_id"]))

    audited_live = sorted(bid for bid in bench_to_audits if bid in live_benches)
    audited_arch = sorted(bid for bid in bench_to_audits if bid in arch_benches)
    frontier_ids = {bid for bid, bn in live_benches.items() if bn["status"] == "frontier"}
    frontier_audited = sorted(bid for bid in audited_live if bid in frontier_ids)

    return {
        "meta": data["meta"],
        "facets": data["facets"],
        "summary": {
            "total_works": len(data["works"]),
            "judge_works": sum("judge" in w for w in data["works"]),
            "builder_works": sum("builder" in w for w in data["works"]),
            "works_with_bench_eval": sum("judge" in w and w["judge"]["bench_eval"] != "none" for w in data["works"]),
            "bench_eval_counts": eval_counts,
            "audited_live_benches": len(audited_live),
            "audited_archived_benches": len(audited_arch),
            "live_benches_total": len(live_benches),
            "frontier_audited": len(frontier_audited),
            "frontier_total": len(frontier_ids),
            "kb_linked_live_benches": sum(bid in live_benches for bid in bench_to_notes),
        },
        "bench_to_audits": dict(sorted(bench_to_audits.items())),
        "bench_to_notes": dict(sorted(bench_to_notes.items())),
        "works": data["works"],
    }


def render_kb_ir_md(ir, tree):
    """Render human-readable KB_IR.md summarizing benchmark audits, Judge-KB and Builder-KB facets."""
    meta, s, facets = ir["meta"], ir["summary"], ir["facets"]
    live = {b["id"]: b for d in tree["children"] for s_ in d["children"] for b in s_["children"]}
    arch = {a["id"]: a for a in tree.get("archive") or []}
    ec = s["bench_eval_counts"]

    lines = [
        f"# {meta['title']}",
        "",
        f"> 生成自 `kb_ir.yaml`（勿手改本文件），更新于 {meta['updated']}。"
        f" 共 **{s['total_works']}** 项精读工作（Judge-KB {s['judge_works']} / Builder-KB {s['builder_works']}），"
        f"其中 **{s['works_with_bench_eval']}** 项包含对 Benchmark 的评估/审计，"
        f"覆盖 **{s['audited_live_benches']}/{s['live_benches_total']}** 个现役 benchmark"
        f"（含 **{s['frontier_audited']}/{s['frontier_total']}** 个 frontier）及 **{s['audited_archived_benches']}** 个归档 benchmark。",
        "",
        "## Benchmark 评估/审计分布 (`bench_eval`)",
        "",
        "| 类型 | 说明 | 数量 |",
        "|---|---|---:|",
    ]
    for k, lbl in facets["bench_eval"]["values"].items():
        lines.append(f"| `{k}` | {lbl} | {ec.get(k, 0)} |")

    lines += [
        "",
        "## Benchmark → 审计证据反向索引",
        "",
        "| Benchmark | 状态 | 审计来源 (`bench_eval`) | 核心发现 |",
        "|---|---|---|---|",
    ]
    for bid, audits in ir["bench_to_audits"].items():
        bobj = live.get(bid) or arch.get(bid)
        bname = bobj["name"] if bobj else bid
        bstatus = bobj["status"] if bid in live else "archived"
        for a in audits:
            finding = a["finding"].replace("|", "\\|")
            lines.append(f"| `{bid}` ({bname}) | {bstatus} | `{a['work_id']}` (`{a['bench_eval']}`) | {finding} |")

    lines += [
        "",
        "## Judge-KB 分面与防御原语索引（63）",
        "",
        "| 工作 | `bench_eval` | 判分机制 | 审计维度 | 核心证据 |",
        "|---|---|---|---|---|",
    ]
    for w in sorted((x for x in ir["works"] if "judge" in x), key=lambda x: (BENCH_EVAL_RANK.get(x["judge"]["bench_eval"], 9), x["id"])):
        j = w["judge"]
        mech = ", ".join(j["mechanism"])
        foc = ", ".join(j["audit_focus"])
        ev = j["evidence"].replace("|", "\\|")
        lines.append(f"| [{w['name']}](../{j['note']}) | `{j['bench_eval']}` | `{mech}` | `{foc}` | {ev} |")

    lines += [
        "",
        "## Builder-KB 构建范式与抗饱和索引（63）",
        "",
        "| 工作 | 构建范式 | 抗饱和手段 | 运行时 | 核心证据 |",
        "|---|---|---|---|---|",
    ]
    for w in sorted((x for x in ir["works"] if "builder" in x), key=lambda x: x["id"]):
        b = w["builder"]
        par = ", ".join(b["paradigm"])
        anti = ", ".join(b["anti_sat"])
        rt = ", ".join(b["runtime"])
        ev = b["evidence"].replace("|", "\\|")
        lines.append(f"| [{w['name']}](../{b['note']}) | `{par}` | `{anti}` | `{rt}` | {ev} |")

    return "\n".join(lines) + "\n"


def main():
    # Validate all sources before writing anything: canvas.html embeds both trees.
    tax = load()
    tree = to_tree(tax)
    pip_data = load_pipelines(tax)
    ptree = to_pipeline_tree(tree, pip_data)
    kb_data = load_kb_ir(tax, pip_data)
    kb_ir = to_kb_ir(kb_data, tree) if kb_data is not None else None

    payload = json.dumps(tree, ensure_ascii=False).replace("</", "<\\/")
    ppayload = json.dumps(ptree, ensure_ascii=False).replace("</", "<\\/")

    (HERE / "taxonomy.json").write_text(
        json.dumps(tree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (HERE / "TREE.md").write_text(render_md(tree), encoding="utf-8")
    (HERE / "pipelines.json").write_text(
        json.dumps(ptree, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (HERE / "PIPELINES.md").write_text(render_pipelines_md(ptree), encoding="utf-8")
    pages = (
        ("viewer.template.html", "tree.html", payload),
        ("canvas.template.html", "canvas.html", payload),
        ("pipelines.template.html", "pipelines.html", ppayload),
    )
    for template, out, data in pages:
        page = (HERE / template).read_text(encoding="utf-8")
        page = page.replace("/*__DATA__*/null", data).replace("/*__PIPELINES__*/null", ppayload)
        (HERE / out).write_text(page, encoding="utf-8")
    (HERE / "tree.svg").write_text(render_svg(tree), encoding="utf-8")

    if kb_ir is not None:
        (HERE / "kb_ir.json").write_text(
            json.dumps(kb_ir, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (HERE / "KB_IR.md").write_text(render_kb_ir_md(kb_ir, tree), encoding="utf-8")

    n = sum(len(s["children"]) for d in tree["children"] for s in d["children"])
    leaves = [p for d in ptree["children"] for s in d["children"] for p in s["children"]]
    benches = [b for d in ptree["children"] for s in d["children"] for b in s.get("benchmarks", [])]
    covered = sum(bool(b["pipelines"]) for b in benches)
    print(f"ok: {len(tree['children'])} domains, {n} benchmarks -> taxonomy.json, TREE.md, tree.html, canvas.html, tree.svg")
    print(f"ok: {len(leaves)} pipelines, {covered}/{len(benches)} benchmarks mirrored -> pipelines.json, PIPELINES.md, pipelines.html, canvas.html")
    if kb_ir is not None:
        s = kb_ir["summary"]
        print(
            f"ok: {s['total_works']} KB works ({s['judge_works']} judge, {s['builder_works']} builder), "
            f"{s['works_with_bench_eval']} with bench_eval, "
            f"{s['audited_live_benches']}/{s['live_benches_total']} live benchmarks audited -> kb_ir.json, KB_IR.md"
        )


if __name__ == "__main__":
    main()
