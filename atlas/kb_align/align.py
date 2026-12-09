"""Validate kb_align/alignment.yaml against both sources and render kb_align/ALIGNMENT.md.

Inputs: kb_align/their_works.json (extracted from Prism-Shadow/AutoBench-Knowledge-Base),
taxonomy.yaml, pipelines.yaml, kb_align/alignment.yaml. Run from the repo root:
    python3 atlas/kb_align/align.py
Exits non-zero, writing nothing, if any check fails.
"""
import json
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "kb_align"
VERDICTS = ("frontier", "candidate", "keep", "drop")
LABEL = {"frontier": "前沿", "candidate": "前沿候选", "keep": "保留", "drop": "删除"}
KINDS = ("bench", "pipe", "method", "system", "essay")
NEW_SUBDOMAINS = {"work.data"}


def load():
    tax = yaml.safe_load((ROOT / "taxonomy.yaml").read_text(encoding="utf-8"))
    pip = yaml.safe_load((ROOT / "pipelines.yaml").read_text(encoding="utf-8"))
    their = json.loads((HERE / "their_works.json").read_text(encoding="utf-8"))
    ali = yaml.safe_load((HERE / "alignment.yaml").read_text(encoding="utf-8"))
    return tax, pip, their, ali


def check(tax, pip, their, ali):
    errs = []
    bench = {b["id"]: (sd["id"], b) for d in tax["domains"] for sd in d["subdomains"] for b in sd["benchmarks"]}
    pipe = {x["id"]: (g["subdomain"], x) for g in pip["groups"] for x in g["pipelines"]}
    bench_arch = {a["id"]: (a["from"], a) for a in tax.get("archive") or []}
    pipe_arch = {x["id"]: (x["from"], x) for x in pip.get("archive") or []}
    known = {"bench": {**bench, **bench_arch}, "pipe": {**pipe, **pipe_arch}}
    active = {"bench": bench, "pipe": pipe}
    subs = {sd["id"] for d in tax["domains"] for sd in d["subdomains"]} | {s["id"] for s in pip["infra"]["subdomains"]}
    keys = [w["key"] for w in their["works"]]
    seen = Counter(str(w["key"]) for w in ali["works"])
    for k in keys:
        if seen[k] != 1:
            errs.append(f"their work {k!r} covered {seen[k]} times")
    for k in seen:
        if k not in keys:
            errs.append(f"alignment key {k!r} is not one of their works")
    for w in ali["works"]:
        k = w["key"]
        if w.get("verdict") not in VERDICTS:
            errs.append(f"{k}: bad verdict {w.get('verdict')!r}")
        if w.get("kind") not in KINDS:
            errs.append(f"{k}: bad kind {w.get('kind')!r}")
        for ref in w.get("ours", []):
            t, _, i = ref.partition(":")
            if i not in known.get(t, {}):
                errs.append(f"{k}: unknown ours ref {ref}")
            elif w["verdict"] == "drop" and i in active[t]:
                errs.append(f"{k}: dropped, but {ref} is still in the tree")
        new = not w.get("ours") and w["verdict"] != "drop"
        if new and not w.get("place"):
            errs.append(f"{k}: new entry without place")
        if w.get("place") and w["place"] not in subs | NEW_SUBDOMAINS:
            errs.append(f"{k}: unknown place {w['place']}")
        if w.get("landed"):
            t, _, i = w["landed"].partition(":")
            if i not in active.get(t, {}) or active[t][i][1].get("via") != "abkb":
                errs.append(f"{k}: landed {w['landed']} is not an abkb entry in the tree")
            elif w.get("place") and active[t][i][0] != w["place"]:
                errs.append(f"{k}: landed in {active[t][i][0]}, place says {w['place']}")
        elif new and w["kind"] in ("bench", "pipe", "method"):
            errs.append(f"{k}: new {w['kind']} has not landed in either tree")
        if w["verdict"] == "frontier" and not any(
            r.startswith("bench:") and r[6:] in bench and bench[r[6:]][1]["status"] == "frontier" for r in w.get("ours", [])
        ):
            errs.append(f"{k}: frontier verdict needs a frontier benchmark in ours")
        for ref in str(w.get("succ", "")).split(","):
            ref = ref.strip()
            if ref.startswith(("bench:", "pipe:")):
                t, _, i = ref.partition(":")
                if i not in active[t]:
                    errs.append(f"{k}: successor {ref} is not in the tree")
    for a in ali["ours_archive"]:
        if a["id"] not in bench_arch:
            errs.append(f"archive: {a['id']} is not in taxonomy.yaml's archive")
        elif bench_arch[a["id"]][1]["status"] != a["status"]:
            errs.append(f"archive: {a['id']} status is {bench_arch[a['id']][1]['status']}, not {a['status']}")
        if a["succ"] and a["succ"] not in bench:
            errs.append(f"archive: {a['id']} successor {a['succ']} is not in the tree")
    if set(bench_arch) != {a["id"] for a in ali["ours_archive"]}:
        errs.append("taxonomy.yaml's archive and ours_archive disagree")
    return errs, bench, pipe


def render(tax, pip, their, ali, bench, pipe):
    meta = {w["key"]: w for w in their["works"]}
    rows = their["rows"]
    W = ali["works"]
    by = Counter(w["verdict"] for w in W)
    kinds = Counter(w["kind"] for w in W)
    matched = [w for w in W if w.get("ours")]
    new = [w for w in W if not w.get("ours") and w["verdict"] != "drop"]
    new_bench = [w for w in W if str(w.get("landed", "")).startswith("bench:")]
    new_pipe = [w for w in W if str(w.get("landed", "")).startswith("pipe:")]
    unplaced = [w for w in new if not w.get("landed")]
    kept_ours = [b for b, (_, x) in bench.items() if x.get("via") != "abkb"]
    assert len(kept_ours) + len(new_bench) == len(bench)
    moved = [(pid, sub, x) for pid, (sub, x) in pipe.items() if x.get("mirrors_archived")]
    orphans = [(pid, sub, x["mirrors_archived"]) for pid, sub, x in moved if not x.get("mirrors")]
    swe = [pid for pid, _, x in moved if {"swe-bench-verified", "swe-bench-multilingual"} & set(x["mirrors_archived"])]

    def date(w):
        s2 = meta[w["key"]]["s2"]
        return (s2 or {}).get("date") or ""

    def cites(w):
        s2 = meta[w["key"]]["s2"]
        return "" if not s2 else str(s2["citations"])

    def link(w):
        u = meta[w["key"]]["urls"]
        papers = [x for x in u if any(h in x for h in ("arxiv.org", "aclanthology", "openreview", "proceedings", "doi.org"))]
        return (papers or u or [""])[0]

    def table(ws, cols):
        out = ["| " + " | ".join(c for c, _ in cols) + " |", "|" + "---|" * len(cols)]
        for w in ws:
            out.append("| " + " | ".join(str(f(w)).replace("|", "/") for _, f in cols) + " |")
        return out

    name = lambda w: f"[{w['name']}]({link(w)})" if link(w) else w["name"]
    ours = lambda w: ", ".join(f"`{r}`" for r in w.get("ours", [])) or (
        "—" if w["verdict"] == "drop" else f"新增 `{w['landed']}`" if w.get("landed") else "新（未落树）")
    tables = lambda w: ",".join(meta[w["key"]]["tables"])
    L = []
    L += [
        "# 他们的知识库与我们两棵树的对齐",
        "",
        f"> 来源：[Prism-Shadow/AutoBench-Knowledge-Base]({their['source']})（main，2026-12-07 推送），"
        f"抓取于 {their['fetched']}。由 `python3 atlas/kb_align/align.py` 从 `atlas/kb_align/alignment.yaml` 生成，勿手改。",
        "",
        "## 结论",
        "",
        f"- 他们共 **{len(rows)} 条非空表格行**，去重后 **{len(W)} 个独立作品**；"
        f"{sum(1 for w in their['works'] if w['note'])} 个有精读笔记。"
        f"类型：评测 {kinds['bench']}、管线 {kinds['pipe']}、方法 {kinds['method']}、科研系统 {kinds['system']}、帖子 {kinds['essay']}。",
        f"- 与我们已有条目对上 **{len(matched)}** 个，我们没有的 **{len(W) - len(matched)}** 个。",
        f"- 判定：前沿 **{by['frontier']}**、前沿候选 **{by['candidate']}**、保留 **{by['keep']}**、删除 **{by['drop']}**。",
        f"- 同一规则用到我们自己的树：归档 **{len(ali['ours_archive'])}** 个 benchmark（legacy 17 个 + 不再被引用的 saturated 3 个），"
        f"GPQA Diamond 仍被 5 家列出，保留并标饱和。",
        f"- **已落到两棵树（2026-12-08）**：`taxonomy.yaml` 现有 **{len(bench)}** 个 benchmark"
        f"（我们保留 {len(kept_ours)} + 新增 {len(new_bench)}，标 `via: abkb`），归档的 {len(ali['ours_archive'])} 个移到文件末尾 `archive`；"
        f"`pipelines.yaml` 新增 {len(new_pipe)} 条管线 / 方法，归档 {len(pip.get('archive') or [])} 条。"
        f"{len(unplaced)} 个科研系统（{'、'.join(w['name'] for w in unplaced)}）两棵树都放不下，留在本文件等新 KB 的 system 类型。",
        f"- 管线对标边：{len(moved)} 条管线指向归档 benchmark 的边移入 `mirrors_archived`；只有 SWE-bench Verified / Multilingual 的边"
        f"（{len(swe)} 条管线）同时改挂到 SWE-bench Pro，因为任务格式相同；其余边不改挂，旧 benchmark 上的增益不能当作后继上的增益。"
        f"现在 **{len(orphans)} 条**管线只剩归档边（见文末）。",
        "",
        "## 判定规则",
        "",
        "- **前沿**：我们的树标为 frontier，即出现在 2026 下半年旗舰模型发布评测表中。",
        "- **前沿候选**：2025-12 及以后发布的评测，尚未进入旗舰表；收录并观察。",
        "- **保留**：仍有价值。包括仍在维护或广泛使用的评测、谱系源头或仍为参照的管线、构造 / 审计 / 打分方法。",
        "- **删除**：满足其一：(1) 饱和或已被旗舰表弃用，且 KB 里已保留更新更难的同方向后继；"
        "(2) 一手来源不可访问或不是实质性工作。删除只是移出活跃集，每条都记了后继，进归档清单，不会无痕消失。",
        "",
        "说明：判定以我们 2026-12 整理的 9 家旗舰发布表为准；前沿候选的区分度大多只有论文自述，标了 `check` 的条目需要人工确认。",
        "",
    ]
    order = [("frontier", "前沿：已在我们树中、旗舰表在用"), ("candidate", "前沿候选：新评测，尚未进旗舰表"),
             ("keep", "保留"), ("drop", "删除")]
    for v, title in order:
        ws = sorted((w for w in W if w["verdict"] == v), key=lambda w: (w["kind"], date(w) or "9"), reverse=False)
        L += [f"## {title}（{len(ws)}）", ""]
        cols = [("作品", name), ("类型", lambda w: w["kind"]), ("日期", date), ("引用", cites),
                ("他们的位置", tables), ("我们的条目", ours), ("落位", lambda w: w.get("place", ""))]
        if v == "drop":
            cols = cols[:5] + [("我们的条目", ours), ("后继", lambda w: w.get("succ", ""))]
        cols.append(("理由", lambda w: w["why"] + (f" **待核：**{w['check']}" if w.get("check") else "")))
        L += table(ws, cols) + [""]
    L += [f"## 我们树中按同一规则归档的 benchmark（{len(ali['ours_archive'])}）", ""]
    L += table(ali["ours_archive"], [("id", lambda a: f"`{a['id']}`"), ("原状态", lambda a: a["status"]),
                                     ("后继", lambda a: a["succ"] and f"`{a['succ']}`"), ("理由", lambda a: a["why"])]) + [""]
    L += [f"## 只剩归档边的管线（{len(orphans)}）", "",
          "这些管线没有删：旧边保留在 `mirrors_archived`，页面上显示为「原对标（已归档）」。"
          "HellaSwag 系的对抗过滤与 GoldenSwag 质检随原子类「阅读理解与常识」一起归档后移到 `infra.autobench`。"
          "要给它们补上现役对标，需要找到在后继 benchmark 上报告过结果的证据。", ""]
    L += table(sorted(orphans, key=lambda o: (o[1], o[0])), [("管线", lambda o: f"`{o[0]}`"), ("子域", lambda o: o[1]),
                                                           ("原对标（已归档）", lambda o: ", ".join(o[2]))]) + [""]
    return "\n".join(L)


def main():
    tax, pip, their, ali = load()
    errs, bench, pipe = check(tax, pip, their, ali)
    if errs:
        print("\n".join(errs), file=sys.stderr)
        return 1
    (HERE / "ALIGNMENT.md").write_text(render(tax, pip, their, ali, bench, pipe) + "\n", encoding="utf-8")
    print(f"ok: {len(ali['works'])} works aligned, {len(ali['ours_archive'])} of ours archived -> kb_align/ALIGNMENT.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
