#!/usr/bin/env python3
"""E1 (DESIGN.md 7.1): questions whose gold answers are computed from a frozen copy of the data.

Gold answers come from the raw JSON through the small functions below, never through abk.py, so the
eval checks abk's retrieval instead of agreeing with itself. Every question also carries a reference
path of at most 3 abk calls; `check` runs those paths and confirms each gold id appears in the output
(the M1 acceptance criterion for the dev split).

  python3 abk/eval/e1.py questions --split dev        # JSONL without gold, for the agent under test
  python3 abk/eval/e1.py gold --split dev             # JSONL with gold and reference paths
  python3 abk/eval/e1.py check                        # reference paths reach every gold id
  python3 abk/eval/e1.py grade answers.jsonl          # set F1 and hallucinated-id rate per question

An answers file has one JSON object per line: {"qid": "...", "answer": ["id", ...]}; extra keys
(tokens, calls, seconds, errors, condition, model, run) are averaged per condition when present.
"""
import argparse
import io
import json
import random
import re
import sys
from collections import defaultdict
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "tests" / "data"  # frozen copy; the eval must not move when the live data does


class Raw:
    """The two trees, read directly: just enough structure to compute gold answers."""

    def __init__(self, data_dir=DATA):
        tax = json.loads((data_dir / "taxonomy.json").read_text(encoding="utf-8"))
        pip = json.loads((data_dir / "pipelines.json").read_text(encoding="utf-8"))
        self.bench, self.pipe, self.sub_of, self.domain_of = {}, {}, {}, {}
        for d in tax["children"]:
            for s in d["children"]:
                for b in s["children"]:
                    self.bench[b["id"]] = b
                    self.sub_of[b["id"]], self.domain_of[b["id"]] = s["id"], d["id"]
        for d in pip["children"]:
            for s in d["children"]:
                for x in s["children"]:
                    self.pipe[x["id"]] = x
                    self.sub_of[x["id"]], self.domain_of[x["id"]] = s["id"], d["id"]
        self.archive = {a["id"]: a for a in tax["archive"]}
        self.parchive = {a["id"]: a for a in pip["archive"]}
        self.sources = [s["id"] for s in tax["sources"]]
        self.nodes = set(self.sub_of.values()) | set(self.domain_of.values())

    def known_ids(self):
        return set(self.bench) | set(self.pipe) | set(self.archive) | set(self.parchive) | set(self.sources) | self.nodes

    def mirrors_of(self, bid):
        return {p for p, x in self.pipe.items() if bid in x["mirrors"]}

    def amirrors_of(self, aid):
        return {p for p, x in self.pipe.items() if aid in x["mirrors_archived"]}


def month_on_or_after(date, since):
    """True only for month-precise dates; a bare year is ambiguous and never counted as gold."""
    return len(date) == 7 and date >= since


def build(raw, seed=20261208):
    rng = random.Random(seed)
    qs = []

    def split_pick(cands, n=2):
        cands = sorted(cands)
        rng.shuffle(cands)
        return cands[:n], cands[n:2 * n]

    def add(qtype, template, picks, make):
        for split, items in zip(("dev", "heldout"), picks):
            for i, item in enumerate(items):
                q, gold, ref = make(item)
                qs.append({"qid": f"{split}-{template}-{i + 1}", "split": split, "type": qtype, "question": q,
                           "gold": sorted(gold), "ref": ref})

    frontier = [b for b, x in raw.bench.items() if x["status"] == "frontier"]
    covered = [b for b in raw.bench if raw.mirrors_of(b)]

    # lookup
    add("lookup", "cited-by", split_pick([b for b in frontier if len(raw.bench[b]["cited_by"]) >= 3]),
        lambda b: (f"Which of the nine flagship launch tables cite the benchmark '{raw.bench[b]['name']}'? "
                   "Answer with source ids.", raw.bench[b]["cited_by"], [["show", b]]))
    add("lookup", "mirrors", split_pick([p for p, x in raw.pipe.items() if 2 <= len(x["mirrors"]) <= 5]),
        lambda p: (f"Which live benchmarks can the data pipeline '{raw.pipe[p]['name']}' produce data for? "
                   "Answer with benchmark ids.", raw.pipe[p]["mirrors"], [["show", p]]))

    # filter
    def open_exec(b):
        gold = {p for p in raw.mirrors_of(b) if raw.pipe[p]["open"] == "full"
                and raw.pipe[p]["verifier"] in ("exec", "state")}
        return (f"Which pipelines can produce data for '{raw.bench[b]['name']}', are fully open (data and code), "
                "and are graded by execution or final-state checks? Answer with pipeline ids.", gold,
                [["pipes", b, "--open", "full", "--verifier", "exec,state"]])
    add("filter", "open-exec", split_pick([b for b in covered if 2 <= len(open_exec(b)[1]) <= 12]), open_exec)

    def frontier_in(dn):
        d, n = dn
        gold = {b for b in frontier if raw.domain_of[b] == d and len(raw.bench[b]["cited_by"]) >= n}
        return (f"Which frontier benchmarks in the '{d}' domain are cited by at least {n} of the nine launch "
                "tables? Answer with benchmark ids.", gold,
                [["find", "--domain", d, "--status", "frontier", "--min-cited", str(n), "--limit", "0"]])
    doms = sorted({raw.domain_of[b] for b in frontier})
    add("filter", "frontier-domain",
        split_pick([(d, 2) for d in doms if 2 <= len(frontier_in((d, 2))[1]) <= 15]), frontier_in)

    # relation
    def successor(a):
        return (f"The benchmark '{raw.archive[a]['name']}' was retired. Which benchmark replaced it? "
                "Answer with one benchmark id.", [raw.archive[a]["succ"]], [["show", a]])
    add("relation", "successor", split_pick([a for a, x in raw.archive.items() if x.get("succ")]), successor)

    def both(pair):
        b1, b2 = pair
        gold = raw.mirrors_of(b1) & raw.mirrors_of(b2)
        return (f"Which pipelines produce data for both '{raw.bench[b1]['name']}' and '{raw.bench[b2]['name']}'? "
                "Answer with pipeline ids.", gold, [["pipes", b1, b2, "--limit", "0"]])
    pairs = sorted({tuple(sorted((m1, m2))) for x in raw.pipe.values() for m1 in x["mirrors"] for m2 in x["mirrors"]
                    if m1 < m2})
    add("relation", "both", split_pick([p for p in pairs if 2 <= len(both(p)[1]) <= 6
                                        and len(raw.mirrors_of(p[0]) | raw.mirrors_of(p[1])) <= 25]), both)

    # gap
    def domain_gaps(d):
        gold = {b for b in frontier if raw.domain_of[b] == d and not raw.mirrors_of(b)}
        return (f"Which frontier benchmarks in the '{d}' domain have no data pipeline recorded? "
                "Answer with benchmark ids.", gold, [["gaps", d, "--status", "frontier", "--limit", "0"]])
    add("gap", "domain-gaps", split_pick([d for d in doms if 2 <= len(domain_gaps(d)[1]) <= 12]), domain_gaps)

    def no_full(d):
        gold = {b for b in raw.bench if raw.domain_of[b] == d
                and not any(raw.pipe[p]["open"] == "full" for p in raw.mirrors_of(b))}
        return (f"Which benchmarks in the '{d}' domain have no fully open (data and code) pipeline? "
                "Answer with benchmark ids.", gold, [["gaps", d, "--open", "full", "--limit", "0"]])
    add("gap", "no-full", split_pick([d for d in doms if 2 <= len(no_full(d)[1]) <= 12]), no_full)

    # freshness
    def fresh_for(b):
        gold = {p for p in raw.mirrors_of(b) if month_on_or_after(raw.pipe[p]["date"], "2026-07")}
        return (f"Which pipelines dated 2026-07 or later produce data for '{raw.bench[b]['name']}'? "
                "Answer with pipeline ids.", gold, [["pipes", b, "--since", "2026-07", "--limit", "0"]])
    add("freshness", "fresh-bench", split_pick([b for b in covered if 2 <= len(fresh_for(b)[1]) <= 10]), fresh_for)

    def fresh_env(s):
        gold = {p for p, x in raw.pipe.items() if raw.sub_of[p] == s and x["artifact"] == "env"
                and month_on_or_after(x["date"], "2026-09")}
        return (f"Which executable-environment pipelines (artifact env) placed under the '{s}' subdomain are dated "
                "2026-09 or later? Answer with pipeline ids.", gold,
                [["find", "--sub", s, "--kind", "pipe", "--artifact", "env", "--since", "2026-09", "--limit", "0"]])
    subs = sorted({raw.sub_of[p] for p in raw.pipe})
    add("freshness", "fresh-env", split_pick([s for s in subs if 2 <= len(fresh_env(s)[1]) <= 12]), fresh_env)
    return qs


# ---------------------------------------------------------------- reference paths

def run_abk(args):
    sys.path.insert(0, str(HERE.parent))
    import abk  # noqa: E402  (imported lazily so `questions` and `grade` work without it)
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = abk.main(list(args) + ["--data", str(DATA)])
    return code, out.getvalue() + err.getvalue()


def check(qs):
    bad = 0
    for q in qs:
        if len(q["ref"]) > 3:
            print(f"FAIL {q['qid']}: reference path has {len(q['ref'])} calls")
            bad += 1
            continue
        text = "\n".join(run_abk(cmd)[1] for cmd in q["ref"])
        tokens = set(re.findall(r"[A-Za-z0-9][A-Za-z0-9._\-]*", text))
        missing = [g for g in q["gold"] if g not in tokens]
        if missing:
            print(f"FAIL {q['qid']}: {missing} not in output of {q['ref']}")
            bad += 1
    print(f"{len(qs) - bad}/{len(qs)} questions reachable in <= 3 calls")
    return bad


# ---------------------------------------------------------------- grading

def f1(pred, gold):
    pred, gold = set(pred), set(gold)
    if not pred and not gold:
        return 1.0
    tp = len(pred & gold)
    if not tp:
        return 0.0
    p, r = tp / len(pred), tp / len(gold)
    return 2 * p * r / (p + r)


def grade(qs, answers, known):
    by_q = {q["qid"]: q for q in qs}
    groups = defaultdict(list)
    for a in answers:
        q = by_q.get(a["qid"])
        if not q:
            continue
        pred = [str(x).strip() for x in a.get("answer") or []]
        row = {"f1": f1(pred, q["gold"]), "pred": len(pred), "halluc": sum(1 for x in pred if x not in known),
               "type": q["type"]}
        for k in ("tokens", "calls", "seconds", "errors"):
            if k in a:
                row[k] = a[k]
        groups[(a.get("condition", "-"), a.get("model", "-"))].append(row)
    report = []
    for (cond, model), rows in sorted(groups.items()):
        n_pred = sum(r["pred"] for r in rows)
        line = {"condition": cond, "model": model, "runs": len(rows),
                "f1": round(sum(r["f1"] for r in rows) / len(rows), 3),
                "halluc_id_rate": round(sum(r["halluc"] for r in rows) / n_pred, 4) if n_pred else 0.0}
        for t in sorted({r["type"] for r in rows}):
            rs = [r for r in rows if r["type"] == t]
            line[f"f1_{t}"] = round(sum(r["f1"] for r in rs) / len(rs), 3)
        for k in ("tokens", "calls", "seconds", "errors"):
            vals = [r[k] for r in rows if k in r]
            if vals:
                line[k] = round(sum(vals) / len(vals), 1)
        report.append(line)
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sp = p.add_subparsers(dest="cmd", required=True)
    for name in ("questions", "gold"):
        s = sp.add_parser(name)
        s.add_argument("--split", choices=("dev", "heldout", "all"), default="dev")
    s = sp.add_parser("check")
    s.add_argument("--split", choices=("dev", "heldout", "all"), default="all")
    s = sp.add_parser("grade")
    s.add_argument("answers")
    s.add_argument("--split", choices=("dev", "heldout", "all"), default="all")
    a = p.parse_args(argv)
    raw = Raw()
    qs = [q for q in build(raw) if a.split in ("all", q["split"])]
    if a.cmd == "questions":
        for q in qs:
            print(json.dumps({k: q[k] for k in ("qid", "type", "question")}, ensure_ascii=False))
    elif a.cmd == "gold":
        for q in qs:
            print(json.dumps(q, ensure_ascii=False))
    elif a.cmd == "check":
        return 1 if check(qs) else 0
    else:
        answers = [json.loads(line) for line in Path(a.answers).read_text(encoding="utf-8").splitlines() if line.strip()]
        for line in grade(qs, answers, raw.known_ids()):
            print(json.dumps(line, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
