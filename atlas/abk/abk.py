#!/usr/bin/env python3
"""abk: read-only, agent-facing CLI over AutoBench Atlas's benchmark and data-pipeline trees.

Reads the two JSON files build.py already produces (../taxonomy.json, ../pipelines.json), builds the
benchmark -> pipeline reverse index in memory, and answers task-shaped queries: show, pipes, gaps,
find, tree. Text output is compact, deterministic and token-budgeted; --json returns the same data
in a stable envelope. Rationale: DESIGN.md. Agent guide: SKILL.md. Standard library only.
"""
import argparse
import datetime
import difflib
import json
import os
import re
import shlex
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

SCHEMA = "abk/1"
HERE = Path(__file__).resolve().parent
DEFAULT_LIMIT, DEFAULT_BUDGET, STALE_DAYS = 20, 2000, 30
EXIT_OK, EXIT_ERROR, EXIT_USAGE, EXIT_UNKNOWN = 0, 1, 2, 3
FACETS = ("artifact", "source", "verifier", "open")
# Gap and list order puts benchmarks that still discriminate first; saturated ones last.
STATUS_RANK = {"frontier": 0, "candidate": 1, "active": 2, "saturated": 3, "legacy": 4}
OPEN_RANK = {"full": 0, "data": 1, "code": 2, "gated": 3, "paper": 4}
STOPWORDS = {"a", "an", "the", "of", "for", "and", "or", "to", "in", "on", "with", "by", "that", "which"}
TRANSLIT = {"τ": "tau", "²": "2", "³": "3"}


class AbkError(Exception):
    def __init__(self, code, msg, extra=()):
        super().__init__(msg)
        self.code, self.msg, self.extra = code, msg, list(extra)


# ---------------------------------------------------------------- text helpers

def fold(s):
    """Lowercase, transliterate and strip accents so 'τ²-Bench', 'tau2 bench' and 'Tau2-bench' meet."""
    s = "".join(TRANSLIT.get(ch, ch) for ch in str(s))
    s = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in s if not unicodedata.combining(ch)).lower()


def squash(s):
    """fold() minus every separator: the key for punctuation- and space-insensitive matching."""
    return re.sub(r"[^0-9a-z㐀-鿿]+", "", fold(s))


def est_tokens(text):
    # DESIGN.md 3.4's estimate: ASCII chars / 4 + one token per other char. Conservative for CJK.
    n_ascii = sum(1 for ch in text if ord(ch) < 128)
    return -(-n_ascii // 4) + (len(text) - n_ascii)


def trunc(s, n):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[: n - 1] + "…"


def csv(values):
    return ",".join(values)


def date_key(d):
    # Year-only dates sort after every month of that year in descending order (least precise last).
    return d if len(d) == 7 else d + "-00"


def counts_str(counter, order=None, by_order=False):
    """'traj 17 env 9 ...': most frequent first, or in `order` when by_order (e.g. status rank)."""
    rank = order or {}
    key = (lambda kv: (rank.get(kv[0], 99), kv[0])) if by_order else (lambda kv: (-kv[1], rank.get(kv[0], 99), kv[0]))
    return " ".join(f"{k} {v}" for k, v in sorted(counter.items(), key=key))


# ---------------------------------------------------------------- data

def parse_alignment_checks(path):
    """Open questions ('check') from kb_align/alignment.yaml, keyed by our entity id.

    A targeted line reader, not a YAML parser: the file is a flat list of `- key:` records whose
    landed / ours / check fields are one-line scalars or flow lists. tests/ compares the result with
    PyYAML when it is installed, so a format change shows up as a failing test, not silent drift.
    """
    out = defaultdict(list)
    if not path.is_file():
        return out
    rec = None

    def flush(r):
        if r and r.get("check"):
            for ref in r.get("refs", []):
                kind, _, rid = ref.partition(":")
                if kind in ("bench", "pipe") and rid:
                    out[rid].append(r["check"])

    def scalar(v):
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        return v

    section = None
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        top = re.match(r"^([A-Za-z_][\w-]*):", line)
        if top:  # a top-level key (works:, ours_archive:) ends the current record
            flush(rec)
            rec, section = None, top.group(1)
            continue
        if line.startswith("- "):
            flush(rec)
            rec = {"refs": []} if section == "works" else None
        m = re.match(r"^(?:- |  )(landed|ours|check):\s*(.*)$", line)
        if not m or rec is None:
            continue
        field, value = m.groups()
        if field == "check":
            rec["check"] = scalar(value)
        elif field == "landed":
            rec["refs"].append(scalar(value))
        else:
            rec["refs"].extend(scalar(x) for x in value.strip().strip("[]").split(",") if x.strip())
    flush(rec)
    return out


class KB:
    def __init__(self, data_dir):
        data_dir = Path(data_dir)
        files = [data_dir / "taxonomy.json", data_dir / "pipelines.json"]
        missing = [str(f) for f in files if not f.is_file()]
        if missing:
            raise AbkError(EXIT_ERROR, f"data file not found: {', '.join(missing)}",
                           ["hint: pass --data DIR or set ABK_DATA to the folder with taxonomy.json and pipelines.json"])
        tax, pip = (json.loads(f.read_text(encoding="utf-8")) for f in files)
        self.as_of_tax, self.as_of_pipe = tax["meta"]["updated"], pip["meta"]["updated"]
        self.as_of = min(self.as_of_tax, self.as_of_pipe)
        self.sources = {s["id"]: s for s in tax["sources"]}
        self.facets = {k: pip["facets"][k]["values"] for k in FACETS}
        self.domains, self.subs = {}, {}
        self.bench, self.pipe, self.abench, self.apipe = {}, {}, {}, {}
        for d in tax["children"]:
            self.domains[d["id"]] = {"id": d["id"], "name": d["name"], "name_en": d["name_en"],
                                     "desc": d.get("desc", ""), "subs": [], "kind": "domain"}
            for s in d["children"]:
                self.domains[d["id"]]["subs"].append(s["id"])
                self.subs[s["id"]] = {"id": s["id"], "name": s["name"], "name_en": s["name_en"], "domain": d["id"],
                                      "benches": [], "pipes": [], "kind": "subdomain"}
                for b in s["children"]:
                    self.bench[b["id"]] = dict(b, kind="bench", sub=s["id"], domain=d["id"])
                    self.subs[s["id"]]["benches"].append(b["id"])
        tax_domains = list(self.domains)
        for d in pip["children"]:
            if d["id"] not in self.domains:  # `infra`: pipelines only, listed after the shared skeleton
                self.domains[d["id"]] = {"id": d["id"], "name": d["name"], "name_en": d["name_en"],
                                         "desc": d.get("desc", ""), "subs": [], "kind": "domain"}
            for s in d["children"]:
                if s["id"] not in self.subs:
                    self.domains[d["id"]]["subs"].append(s["id"])
                    self.subs[s["id"]] = {"id": s["id"], "name": s["name"], "name_en": s["name_en"],
                                          "domain": d["id"], "benches": [], "pipes": [], "kind": "subdomain"}
                for x in s["children"]:
                    self.pipe[x["id"]] = self._pipe(x, s["id"], d["id"])
                    self.subs[s["id"]]["pipes"].append(x["id"])
        self.domain_order = tax_domains + [d for d in self.domains if d not in tax_domains]
        for a in tax.get("archive") or []:
            self.abench[a["id"]] = dict(a, kind="bench", archived=True, sub=a["from"], domain=a["from"].split(".")[0],
                                        cited_by=a.get("cited_by") or [])
        for a in pip.get("archive") or []:
            self.apipe[a["id"]] = self._pipe(a, a["from"], a["from"].split(".")[0], archived=True)
        # Reverse index. Live edges point at live benchmarks; mirrors_archived at retired ones.
        self.users, self.ausers = defaultdict(list), defaultdict(list)
        for x in self.pipe.values():
            for e in x["edges"]:
                self.users[e["id"]].append(x["id"])
            for e in x["aedges"]:
                self.ausers[e["id"]].append(x["id"])
        self.replaces = defaultdict(list)
        for a in self.abench.values():
            if a.get("succ"):
                self.replaces[a["succ"]].append(a["id"])
        self.checks = parse_alignment_checks(data_dir / "kb_align" / "alignment.yaml")
        self.statuses = sorted({b["status"] for b in self.bench.values()}, key=lambda s: STATUS_RANK.get(s, 9))
        self.astatuses = sorted({b["status"] for b in self.abench.values()} - set(self.statuses))
        self.vias = sorted({e["via"] for e in list(self.bench.values()) + list(self.pipe.values()) if e.get("via")})
        self._names = None
        self._load_assets(data_dir)
        self._load_kb_ir(data_dir)

    def _load_assets(self, data_dir):
        """Optional: assets.json (paper/code/data links, built by mirror.py from assets.yaml) and
        mirror.json (fetch state pulled from the mirror host). Without them cards just omit those lines."""
        self.assets, self.mirror, self.mirror_loc, self.mirror_pulled = {}, None, "", ""
        f = data_dir / "assets.json"
        if f.is_file():
            self.assets = {e["id"]: e for e in json.loads(f.read_text(encoding="utf-8"))["assets"]}
        f = data_dir / "mirror.json"
        if f.is_file():
            m = json.loads(f.read_text(encoding="utf-8"))
            self.mirror, self.mirror_loc, self.mirror_pulled = m["refs"], f"{m['host']}:{m['root']}", m["pulled"][:10]

    def _load_kb_ir(self, data_dir):
        """Optional: kb_ir.json (Judge-KB & Builder-KB intermediate representation built by build.py)."""
        self.kb_ir, self.kb_works, self.kb_facets, self.kb_summary = None, {}, {}, {}
        self.bench_audits, self.bench_notes = {}, {}
        f = data_dir / "kb_ir.json"
        if f.is_file():
            raw = json.loads(f.read_text(encoding="utf-8"))
            self.kb_ir = raw
            self.kb_facets = raw.get("facets") or {}
            self.kb_summary = raw.get("summary") or {}
            self.kb_works = {w["id"]: w for w in raw.get("works") or []}
            self.bench_audits = raw.get("bench_to_audits") or {}
            self.bench_notes = raw.get("bench_to_notes") or {}

    @staticmethod
    def _pipe(x, sub, domain, archived=False):
        def edge(m):  # v1 edges are bare ids; v2 (DESIGN.md 4.3a) allows {id, how, src}
            return {"id": m, "how": None, "src": None} if isinstance(m, str) else \
                {"id": m["id"], "how": m.get("how"), "src": m.get("src")}
        rec = dict(x, kind="pipe", sub=sub, domain=domain, date=str(x.get("date", "")),
                   edges=[edge(m) for m in x.get("mirrors") or []],
                   aedges=[edge(m) for m in x.get("mirrors_archived") or []])
        if archived:
            rec["archived"] = True
        for k in FACETS:
            rec.setdefault(k, "?")
        return rec

    # -- lookups

    def entity(self, eid):
        return self.bench.get(eid) or self.pipe.get(eid) or self.abench.get(eid) or self.apipe.get(eid)

    def entities(self, archived=True):
        out = list(self.bench.values()) + list(self.pipe.values())
        return out + list(self.abench.values()) + list(self.apipe.values()) if archived else out

    def name_index(self):
        """squashed id / name / alias -> [(tier, id)]; tier 0 = id, 1 = alias or name."""
        if self._names is None:
            idx = defaultdict(list)
            for e in self.entities():
                idx[squash(e["id"])].append((0, e["id"]))
                for n in [e.get("name", "")] + list(e.get("aliases") or []):
                    if squash(n):
                        idx[squash(n)].append((1, e["id"]))
            self._names = idx
        return self._names

    def resolve(self, token, kinds=("bench", "pipe")):
        """Entities a token names. Exact id first; then case/punctuation-insensitive id; then name or
        alias. Returns (matches, how) where how is 'id', 'squashed' or 'name'."""
        e = self.entity(token)
        if e and e["kind"] in kinds:
            return [e], "id"
        hits = [(t, i) for t, i in self.name_index().get(squash(token), []) if self.entity(i)["kind"] in kinds]
        for tier, how in ((0, "squashed"), (1, "name")):
            ids = sorted({i for t, i in hits if t == tier}, key=lambda i: (self.entity(i).get("archived", False), i))
            if ids:
                return [self.entity(i) for i in ids], how
        return [], None

    def suggest(self, token, kinds=("bench", "pipe"), n=3):
        pool = {}
        for e in self.entities():
            if e["kind"] in kinds:
                pool[e["id"]] = e["id"]
                pool.setdefault(fold(e.get("name", "")), e["id"])
        hits = difflib.get_close_matches(fold(token), list(pool), n=n * 3, cutoff=0.6)
        out = []
        for h in hits:
            if pool[h] not in out:
                out.append(pool[h])
        q = squash(token)
        if len(out) < n and len(q) >= 3:  # containment catches prefixes difflib scores low
            for e in self.entities():
                if e["kind"] in kinds and q in squash(e["id"]) and e["id"] not in out:
                    out.append(e["id"])
        return out[:n]

    def resolve_node(self, token):
        """Domain or subdomain id; also a unique subdomain suffix ('computer') or English name."""
        if token in self.domains or token in self.subs:
            return token
        t = fold(token).strip()
        cands = [s for s in self.subs if s.split(".", 1)[-1] == t] or \
                [n for n in list(self.domains) + list(self.subs)
                 if squash(t) in (squash((self.domains.get(n) or self.subs.get(n))["name_en"]),
                                  squash((self.domains.get(n) or self.subs.get(n))["name"]))]
        if len(cands) == 1:
            return cands[0]
        ids = list(self.domains) + list(self.subs)
        close = cands or difflib.get_close_matches(t, ids, n=3, cutoff=0.5)
        raise AbkError(EXIT_UNKNOWN, f"no domain or subdomain '{token}'",
                       [f"did you mean: {' | '.join(close)}" if close else f"see: {_prog()} tree"])

    def node_benches(self, node):
        if node is None:
            return list(self.bench)
        if node in self.subs:
            return list(self.subs[node]["benches"])
        return [b for s in self.domains[node]["subs"] for b in self.subs[s]["benches"]]

    def node_pipes(self, node):
        if node is None:
            return list(self.pipe)
        if node in self.subs:
            return list(self.subs[node]["pipes"])
        return [p for s in self.domains[node]["subs"] for p in self.subs[s]["pipes"]]

    def cited(self, b):
        return f"{len(b.get('cited_by') or [])}/{len(self.sources)}"


# ---------------------------------------------------------------- filters

class Filters:
    """Parsed, validated filter flags. Comma means OR within a flag; flags combine with AND."""
    BENCH_ONLY = ("status", "cited_by", "min_cited", "access")
    PIPE_ONLY = ("artifact", "source", "verifier", "open", "since")

    def __init__(self, kb, args):
        self.kb, self.v = kb, {}
        allowed = {k: list(kb.facets[k]) for k in FACETS}
        allowed["status"] = kb.statuses + kb.astatuses
        allowed["cited_by"] = list(kb.sources)
        allowed["via"] = kb.vias
        allowed["access"] = ["open", "partial", "gated", "private", "none"]  # none = no assets entry yet
        for key, values in allowed.items():
            raw = getattr(args, key, None)
            if raw:
                self.v[key] = self._choices(key, raw, values)
        if getattr(args, "min_cited", None) is not None:
            self.v["min_cited"] = args.min_cited
        since = getattr(args, "since", None)
        if since:
            if not re.fullmatch(r"\d{4}(-(0[1-9]|1[0-2]))?", since):
                raise AbkError(EXIT_USAGE, f"--since must be YYYY or YYYY-MM, got '{since}'")
            self.v["since"] = since
        for key in ("domain", "sub"):
            raw = getattr(args, key, None)
            if raw:
                try:
                    nodes = [kb.resolve_node(t.strip()) for t in raw.split(",") if t.strip()]
                except AbkError as e:
                    raise AbkError(EXIT_USAGE, f"--{key}: {e.msg}", e.extra)
                bad = [n for n in nodes if (key == "domain") != (n in kb.domains)]
                if bad:
                    want = "domain" if key == "domain" else "subdomain"
                    raise AbkError(EXIT_USAGE, f"--{key} wants a {want} id; '{bad[0]}' is not one",
                                   [f"hint: use --{'sub' if key == 'domain' else 'domain'} {bad[0]}"])
                self.v[key] = nodes
        self.year_only_skipped = set()

    @staticmethod
    def _choices(key, raw, allowed):
        vals = [x.strip().lower() for x in raw.split(",") if x.strip()]
        for x in vals:
            if x not in allowed:
                close = difflib.get_close_matches(x, allowed, n=1, cutoff=0.5)
                hint = f" (did you mean {close[0]}?)" if close else ""
                raise AbkError(EXIT_USAGE, f"--{key.replace('_', '-')} must be one of {', '.join(allowed)}; "
                                           f"got '{x}'{hint}")
        return vals

    def pipe_keys(self):
        return [k for k in self.PIPE_ONLY if k in self.v]

    def flags(self, keys=None):
        """The active flags as CLI args, in a fixed order (for titles and hints)."""
        out = []
        for k in ("domain", "sub", "status", "cited_by", "min_cited", "access", "via") + self.PIPE_ONLY:
            if k in self.v and (keys is None or k in keys):
                v = self.v[k]
                out += [f"--{k.replace('_', '-')}", csv(v) if isinstance(v, list) else str(v)]
        return out

    def since_ok(self, x):
        s, d = self.v["since"], x["date"]
        if len(s) == 4 or len(d) == 7:
            return d[:len(s)] >= s if len(d) >= len(s) else d >= s[:4]
        if d > s[:4]:
            return True
        if d == s[:4]:  # 'YYYY' against 'YYYY-MM': month unknown, so excluded and reported
            self.year_only_skipped.add(x["id"])
        return False

    def node_ok(self, e):
        if "sub" in self.v and e["sub"] not in self.v["sub"]:
            return False
        return "domain" not in self.v or e["domain"] in self.v["domain"]

    def pipe_ok(self, x, skip=()):
        for k in FACETS:
            if k in self.v and k not in skip and x[k] not in self.v[k]:
                return False
        if "since" in self.v and "since" not in skip and not self.since_ok(x):
            return False
        return True

    def bench_ok(self, b):
        if "status" in self.v and b["status"] not in self.v["status"]:
            return False
        if "cited_by" in self.v and not set(self.v["cited_by"]) & set(b.get("cited_by") or []):
            return False
        if "access" in self.v and ((self.kb.assets.get(b["id"]) or {}).get("access") or "none") not in self.v["access"]:
            return False
        return "min_cited" not in self.v or len(b.get("cited_by") or []) >= self.v["min_cited"]

    def common_ok(self, e):
        if not self.node_ok(e):
            return False
        return "via" not in self.v or e.get("via") in self.v["via"]


def sort_pipes(xs, how="open"):
    xs = sorted(xs, key=lambda x: x["id"])
    if how == "name":
        return sorted(xs, key=lambda x: fold(x["name"]))
    xs = sorted(xs, key=lambda x: date_key(x["date"]), reverse=True)
    return xs if how == "date" else sorted(xs, key=lambda x: OPEN_RANK.get(x["open"], 9))


def sort_benches(bs):
    return sorted(bs, key=lambda b: (STATUS_RANK.get(b["status"], 9), -len(b.get("cited_by") or []), b["id"]))


# ---------------------------------------------------------------- output

class Out:
    """One command's result: title, list items (each = text lines + JSON object), notes, hints.
    The renderer owns paging, the token budget and the text/JSON choice."""

    def __init__(self, title="", paged=True):
        self.title, self.paged = title, paged
        self.pre, self.items, self.post, self.warnings, self.next = [], [], [], [], []
        self.data = None  # set for non-list outputs (overview)
        self.status = EXIT_OK
        self.errors = []

    def item(self, lines, obj):
        self.items.append((lines if isinstance(lines, list) else [lines], obj))

    def hint(self, *args):
        args = [str(a) for a in args]
        if args not in self.next:
            self.next.append(args)

    def warn(self, msg):
        if msg not in self.warnings:
            self.warnings.append(msg)


class Ctx:
    def __init__(self, kb, args, argv):
        self.kb, self.args, self.argv = kb, args, argv
        self.today = _today()
        self.prog = _prog()
        self.hints_on = os.environ.get("ABK_NO_HINTS", "") in ("", "0")

    def cmd(self, args):
        return " ".join([self.prog] + [shlex.quote(a) for a in args])

    def as_of(self):
        return f"as_of {self.kb.as_of}"


def _today():
    env = os.environ.get("ABK_TODAY")
    try:
        return datetime.date.fromisoformat(env) if env else datetime.date.today()
    except ValueError:
        return datetime.date.today()


def _prog():
    """How to spell abk in `next:` hints so they run as-is from the caller's shell."""
    env = os.environ.get("ABK_PROG")
    if env:
        return env
    a0 = sys.argv[0] or "abk"
    if os.path.basename(a0) == "abk" or not a0.endswith(".py"):
        return "abk"
    return a0 if os.access(a0, os.X_OK) else f"python3 {a0}"


def with_offset(argv, off):
    out, skip = [], False
    for a in argv:
        if skip:
            skip = False
        elif a == "--offset":
            skip = True
        elif not a.startswith("--offset="):
            out.append(a)
    return out + ["--offset", str(off)]


def render(ctx, out):
    a = ctx.args
    total = len(out.items)
    start = min(a.offset, total)
    end = total if (not out.paged or not a.limit) else min(total, start + a.limit)
    shown = out.items[start:end]
    warnings = out.warnings if ctx.hints_on else []
    stale = (ctx.today - datetime.date.fromisoformat(ctx.kb.as_of)).days
    if stale > STALE_DAYS and ctx.hints_on:
        warnings = warnings + [f"data as_of {ctx.kb.as_of} is {stale} days old; newer benchmarks and pipelines are missing"]
    hints = [ctx.cmd(h) for h in out.next[:3]] if ctx.hints_on else []

    def more(n_shown):
        left = total - start - n_shown
        return (left, ctx.cmd(with_offset(ctx.argv, start + n_shown))) if left > 0 else (0, None)

    def text(items):
        left, more_cmd = more(len(items))
        lines = [out.title] if out.title else []
        lines += out.pre
        for i, (ls, _) in enumerate(items):
            if i and len(ls) > 1 and not ls[0].startswith("  "):
                lines.append("")  # blank line between multi-line cards
            lines += ls
        if more_cmd:
            lines.append(f"  … {left} more: {more_cmd}")
        lines += out.post
        lines += [f"! {w}" for w in warnings]
        if hints:
            lines.append("next: " + " | ".join(hints))
        return "\n".join(lines)

    def envelope(items):
        left, more_cmd = more(len(items))
        return {"schema": SCHEMA, "as_of": ctx.kb.as_of, "cmd": " ".join(ctx.argv),
                "data": out.data if out.data is not None else [o for _, o in items],
                "total": total, "shown": len(items), "offset": start, "truncated": bool(more_cmd),
                "next": ([more_cmd] if more_cmd else []) + hints, "warnings": warnings}

    def dump(items):
        if not a.json:
            return text(items) + "\n"
        env = envelope(items)
        data = env.pop("data")
        if isinstance(data, list):  # one item per line: greppable, and cheaper than indented JSON
            body = "[" + ",\n  ".join(json.dumps(d, ensure_ascii=False) for d in data) + "]"
        else:
            body = json.dumps(data, ensure_ascii=False)
        return json.dumps(env, ensure_ascii=False)[:-1] + ',\n "data": ' + body + "}\n"

    body = dump(shown)
    if a.budget and est_tokens(body) > a.budget and len(shown) > 1:
        lo, hi = 1, len(shown) - 1  # largest prefix that fits; always keep at least one item
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if est_tokens(dump(shown[:mid])) <= a.budget:
                lo = mid
            else:
                hi = mid - 1
        body = dump(shown[:lo])
    return body


# ---------------------------------------------------------------- row formats

def id_width(ids, cap=28):
    return min(max([len(i) for i in ids] or [8]), cap)


def facet4(x):
    return f"{x['artifact']}/{x['source']}/{x['verifier']}/{x['open']}"


def facet_width(xs):
    return max([len(facet4(x)) for x in xs] or [20])


def pipe_row(kb, x, w, sub=False, tail="", fw=24):
    cols = [f"{x['id']:<{w}}", f"{x['date']:<7}", f"{facet4(x):<{fw}}"]
    if sub:
        cols.append(f"{x['sub']:<22}")
    return "  " + " ".join(cols) + " " + trunc(x["name"], 40) + tail


def bench_row(kb, b, w, sub=True, tail=""):
    cols = [f"{b['id']:<{w}}", f"{b['status']:<9}", f"{kb.cited(b):<4}"]
    if sub:
        cols.append(f"{b['sub']:<22}")
    return "  " + " ".join(cols) + " " + trunc(b["name"], 40) + tail


def size_str(n):
    return f"{n / 1e9:.1f} GB" if n >= 1e8 else f"{n / 1e6:.1f} MB"


def asset_refs(e):
    return list(dict.fromkeys(r for k in ("paper", "code", "data") for r in e.get(k) or []))


def asset_lines(kb, bid):
    """Card lines for a benchmark's paper / code / data links and their mirror state."""
    if not kb.assets:
        return [], None
    e = kb.assets.get(bid)
    if not e:
        return ["  assets: no entry in assets.yaml yet"], {"access": None}
    parts = [f"{k} {' '.join(e[k])}" for k in ("paper", "code", "data") if e.get(k)]
    lines = [f"  assets [{e['access']}]: " + (" · ".join(parts) or "no downloadable links found")]
    if e.get("note"):
        lines.append(f"    note: {' '.join(e['note'].split())}")
    obj = {k: e[k] for k in ("paper", "code", "data", "home", "access", "note") if e.get(k)}
    if kb.mirror is not None and parts:
        refs = asset_refs(e)
        rec = {r: kb.mirror.get(r, {"status": "pending"}) for r in refs}
        size = sum(x.get("bytes") or 0 for x in rec.values() if x["status"] == "ok")
        st = counts_str(Counter(x["status"] for x in rec.values()))
        lines.append(f"  mirror: {kb.mirror_loc}/bench/{bid}  ({st}; {size_str(size)}; as of {kb.mirror_pulled})")
        for r, x in rec.items():
            if x["status"] in ("failed", "deferred", "gated"):
                lines.append(f"    {x['status']}: {r}  {x.get('error', '')}".rstrip())
        obj["mirror"] = {"path": f"{kb.mirror_loc}/bench/{bid}", "refs": rec}
    return lines, obj


def bench_obj(kb, b, detail=False):
    o = {"kind": "bench", "id": b["id"], "name": b["name"], "status": b["status"],
         "cited_by": b.get("cited_by") or [], "sub": b["sub"], "pipelines": len(kb.users.get(b["id"], []))}
    if b.get("archived"):
        o.update(archived=True, succ=b.get("succ"))
    if detail:
        o.update({k: b[k] for k in ("desc", "url", "version", "aliases", "via") if b.get(k)})
    return o


def pipe_obj(kb, x, detail=False):
    o = {"kind": "pipe", "id": x["id"], "name": x["name"], "date": x["date"],
         **{k: x[k] for k in FACETS}, "sub": x["sub"], "mirrors": [e["id"] for e in x["edges"]]}
    if x["aedges"]:
        o["mirrors_archived"] = [e["id"] for e in x["aedges"]]
    if x.get("archived"):
        o.update(archived=True, succ=x.get("succ"))
    if detail:
        o.update({k: x[k] for k in ("desc", "org", "url", "scale", "gate", "knob", "evidence", "caveat", "via")
                  if x.get(k)})
    return o


def neighbour_pipes(kb, b):
    """Hint for a gap: pipelines placed in the same subdomain, or the domain when the subdomain has none."""
    sub = kb.subs.get(b["sub"])
    if sub and sub["pipes"]:
        return ("find", "--sub", b["sub"], "--kind", "pipe")
    if b["domain"] in kb.domains:
        return ("find", "--domain", b["domain"], "--kind", "pipe")
    return None


def detail_lines(e, keys=("desc",)):
    return [f"      {k}: {' '.join(str(e[k]).split())}" if k != "desc" else f"      {' '.join(str(e[k]).split())}"
            for k in keys if e.get(k)]


# ---------------------------------------------------------------- commands

def cmd_overview(ctx):
    kb = ctx.kb
    st = Counter(b["status"] for b in kb.bench.values())
    n_edges = sum(len(x["edges"]) for x in kb.pipe.values())
    gaps = [b for b in kb.bench if not kb.users.get(b)]
    out = Out(f"abk  AutoBench Atlas knowledge CLI (read-only)  {ctx.as_of()}", paged=False)
    out.pre = [
        f"  {len(kb.bench)} benchmarks ({counts_str(st, STATUS_RANK, by_order=True)}) · {len(kb.pipe)} pipelines · "
        f"{n_edges} pipeline→benchmark edges · {len(gaps)} benchmarks without pipelines · "
        f"archived {len(kb.abench)} benchmarks, {len(kb.apipe)} pipelines",
        *overview_assets(kb),
        *overview_kb_ir(kb),
        "  commands:",
        "    show <id>...            cards for benchmarks, pipelines, archived entries, domains or subdomains",
        "    pipes <bench-id>...     pipelines that can produce data for a benchmark; filter by facets, --since",
        "    gaps [node]             benchmarks with no (matching) pipeline (or --unaudited), most cited first",
        "    find [text] [filters]   search ids, names, aliases, descriptions; or filter only",
        "    tree [node]             domain → subdomain → leaves with counts",
        "    judge [text] [filters]  query Judge-KB IR: benchmark audits (--bench-eval), mechanisms, defenses",
        "    builder [text] [filters] query Builder-KB IR: construction paradigms, anti-saturation, runtimes",
        "  status: frontier = in a late-2026 flagship launch table and still discriminating; candidate = new"
        " (2025-12+), watched; active = maintained but not in launch tables; saturated",
        f"  cited_by (launch tables): {' '.join(kb.sources)}",
    ]
    for k in FACETS:
        out.pre.append(f"  {k}: " + " ".join(f"{v}={lbl.replace(' / ', '/')}" for v, lbl in kb.facets[k].items()))
    out.pre.append("  options: --json --detail --limit N (0 = all) --offset N --budget TOKENS; comma = OR, flags AND")
    out.data = {"benchmarks": len(kb.bench), "status": dict(st), "pipelines": len(kb.pipe), "edges": n_edges,
                "gaps": len(gaps), "archived": {"benchmarks": len(kb.abench), "pipelines": len(kb.apipe)},
                "sources": {k: v.get("short") for k, v in kb.sources.items()}, "facets": kb.facets,
                "domains": [d for d in kb.domain_order]}
    if kb.kb_ir is not None:
        out.data["kb_ir"] = kb.kb_summary
    out.hint("tree")
    out.hint("gaps", "--status", "frontier")
    out.hint("find", "osworld")
    return out


def overview_kb_ir(kb):
    if not kb.kb_ir:
        return []
    s = kb.kb_summary
    ec = s.get("bench_eval_counts") or {}
    return [
        f"  kb_ir: {s['total_works']} deep-reading works ({s['judge_works']} judge, {s['builder_works']} builder) · "
        f"{s['works_with_bench_eval']} with bench_eval "
        f"(third_party {ec.get('third_party_audit', 0)} source_code {ec.get('source_code_audit', 0)} "
        f"meta {ec.get('meta_benchmark', 0)} self {ec.get('self_audit', 0)}) · "
        f"{s['audited_live_benches']}/{s['live_benches_total']} live benchmarks audited "
        f"(frontier {s['frontier_audited']}/{s['frontier_total']})"
    ]


def overview_assets(kb):
    if not kb.assets:
        return []
    live = [kb.assets[b] for b in kb.bench if b in kb.assets]
    acc = Counter(e["access"] for e in live)
    line = (f"  assets: {len(live)}/{len(kb.bench)} benchmarks have a paper/code/data entry "
            f"({counts_str(acc, {k: i for i, k in enumerate(('open', 'partial', 'gated', 'private'))}, by_order=True)})")
    if kb.mirror is not None:
        refs = {r for e in kb.assets.values() for r in asset_refs(e)}
        ok = [r for r in refs if kb.mirror.get(r, {}).get("status") == "ok"]
        size = sum(kb.mirror[r].get("bytes") or 0 for r in ok)
        line += f" · mirror {kb.mirror_loc}: {len(ok)}/{len(refs)} links stored, {size_str(size)}"
    return [line]


# -- show

def bench_card(ctx, b, out):
    kb, detail = ctx.kb, ctx.args.detail
    users = [kb.pipe[p] for p in kb.users.get(b["id"], [])]
    lines = [f"{b['id']}  {b['name']}  [bench · {b['status']} · {b['sub']}]  {ctx.as_of()}",
             f"  {' '.join(b['desc'].split())}"]
    if b.get("version"):
        lines.append(f"  version: {b['version']}")
    if b.get("aliases"):
        lines.append(f"  aliases: {', '.join(b['aliases'])}")
    cb = b.get("cited_by") or []
    lines.append(f"  cited_by: {' '.join(cb)} ({kb.cited(b)} launch tables)" if cb
                 else f"  cited_by: none ({kb.cited(b)} launch tables)")
    home = (kb.assets.get(b["id"]) or {}).get("home")
    lines.append(f"  url: {b['url']}" if b.get("url") else f"  url: {home} (from assets.yaml)" if home
                 else "  url: none recorded (only confirmed links are stored)")
    alines, aobj = asset_lines(kb, b["id"])
    lines += alines
    if kb.replaces.get(b["id"]):
        lines.append(f"  replaces (archived): {', '.join(kb.replaces[b['id']])}")
    if detail:
        d, s = kb.domains[b["domain"]], kb.subs[b["sub"]]
        lines.append(f"  path: {d['id']} ({d['name_en']}) › {s['id']} ({s['name_en']})")
        if b.get("via"):
            lines.append(f"  via: {b['via']} (merged from Prism-Shadow/AutoBench-Knowledge-Base, see kb_align/)")
    obj = bench_obj(kb, b, detail=True)
    if aobj is not None:
        obj["assets"] = aobj
    if users:
        sourced = sum(1 for x in users for e in x["edges"] if e["id"] == b["id"] and e["src"])
        lines.append(f"  pipelines: {len(users)} ({sourced}/{len(users)} edges cite a source)")
        for k in ("artifact", "verifier", "open"):
            lines.append(f"    {k}: {counts_str(Counter(x[k] for x in users), OPEN_RANK if k == 'open' else None)}")
        top = sort_pipes(users)[:3]
        lines.append("  top 3 (open, then newest):" if len(users) > 3 else "  all (open, then newest):")
        w = id_width([x["id"] for x in top], 24)
        lines += ["  " + pipe_row(kb, x, w, fw=facet_width(top)) for x in top]
        obj["facet_counts"] = {k: dict(Counter(x[k] for x in users)) for k in ("artifact", "verifier", "open")}
        obj["top"] = [x["id"] for x in top]
        obj["edges_sourced"] = sourced
        full = [x for x in users if x["open"] == "full"]
        out.hint("pipes", b["id"], *(["--open", "full"] if full and len(users) > 3 else []))
    else:
        lines.append("  pipelines: 0 (gap: none found so far, not proven absent; no search ledger yet)")
        hint = neighbour_pipes(kb, b)
        if hint:
            out.hint(*hint)
        if b["domain"] in kb.domains:
            out.hint("gaps", b["domain"])
    for c in kb.checks.get(b["id"], []):
        lines.append(f"  ! open question (kb_align): {c}")
    bnotes = kb.bench_notes.get(b["id"]) or []
    baudits = kb.bench_audits.get(b["id"]) or []
    if bnotes:
        parts = []
        for n in bnotes:
            paths = [p for p in (n.get("judge_note"), n.get("builder_note")) if p]
            parts.append(" · ".join(paths))
        lines.append(f"  kb_notes: {'; '.join(parts)}")
        obj["kb_notes"] = bnotes
    if baudits:
        lines.append(f"  audits ({len(baudits)}):")
        for au in baudits[:4]:
            lines.append(f"    [{au['bench_eval']}] {au['work_id']}: {trunc(au['finding'], 120)}")
        if len(baudits) > 4:
            lines.append(f"    … {len(baudits) - 4} more: abk judge --bench {b['id']}")
        obj["audits"] = baudits
        out.hint("judge", "--bench", b["id"])
    out.hint("find", "--sub", b["sub"], "--status", "frontier")
    return lines, obj


def pipe_card(ctx, x, out):
    kb, detail = ctx.kb, ctx.args.detail
    lines = [f"{x['id']}  {x['name']}  [pipe · {facet4(x)} · {x['sub']}]  {x['date']}  {ctx.as_of()}",
             f"  {' '.join(x['desc'].split())}"]
    who = " · ".join(v for v in (x.get("org"), x.get("url")) if v)
    if who:
        lines.append(f"  {who}")

    def bench_ref(bid):
        b = kb.bench.get(bid) or kb.abench.get(bid)
        if not b:
            return bid
        if b.get("archived"):
            return f"{bid} (archived" + (f" → {b['succ']})" if b.get("succ") else ")")
        return f"{bid} ({b['status']} {kb.cited(b)})"

    if x["edges"]:
        n_src = sum(1 for e in x["edges"] if e["src"])
        lines.append(f"  mirrors: {', '.join(bench_ref(e['id']) for e in x['edges'])}"
                     f"  [{n_src}/{len(x['edges'])} edges cite a source]")
    elif not x["aedges"]:
        lines.append("  mirrors: none (not tied to a specific benchmark"
                     + ("; cross-domain infrastructure)" if x["domain"] == "infra" else ")"))
    if x["aedges"]:
        lines.append(f"  mirrors (archived benchmarks): {', '.join(bench_ref(e['id']) for e in x['aedges'])}")
    if detail:
        lines.append("  facets: " + " · ".join(f"{k} {x[k]} ({kb.facets[k].get(x[k], '?')})" for k in FACETS))
        for k in ("scale", "gate", "knob", "evidence"):
            if x.get(k):
                lines.append(f"  {k}: {' '.join(str(x[k]).split())}")
        if x.get("via"):
            lines.append(f"  via: {x['via']} (merged from Prism-Shadow/AutoBench-Knowledge-Base, see kb_align/)")
    if x.get("caveat"):
        lines.append(f"  ! caveat: {' '.join(x['caveat'].split())}")
    for c in kb.checks.get(x["id"], []):
        lines.append(f"  ! open question (kb_align): {c}")
    live = [e["id"] for e in x["edges"] if e["id"] in kb.bench]
    if live:
        out.hint("pipes", live[0], "--artifact", x["artifact"])
    if x["sub"] in kb.subs:
        out.hint("find", "--sub", x["sub"], "--kind", "pipe")
    elif x["domain"] in kb.domains:
        out.hint("find", "--domain", x["domain"], "--kind", "pipe")
    return lines, pipe_obj(kb, x, detail=True)


def archived_bench_card(ctx, a, out):
    kb = ctx.kb
    lines = [f"{a['id']}  {a['name']}  [archived bench · was {a['status']} · from {a['from']}]  {ctx.as_of()}",
             f"  {' '.join(a['desc'].split())}",
             f"  retired: {a['why']}"]
    if a.get("succ"):
        s = kb.bench.get(a["succ"])
        lines.append(f"  successor: {a['succ']}" + (f" ({s['name']}, {s['status']} {kb.cited(s)})" if s else ""))
        out.hint("show", a["succ"])
    if a.get("mirror_to"):
        lines.append(f"  edges re-hung to: {a['mirror_to']} (same task format)")
    alines, aobj = asset_lines(kb, a["id"])
    lines += alines
    former = [kb.pipe[p] for p in kb.ausers.get(a["id"], [])]
    obj = bench_obj(kb, a, detail=True)
    if aobj is not None:
        obj["assets"] = aobj
    obj.update(why=a["why"], former_pipelines=[x["id"] for x in former])
    if former:
        now = Counter(e["id"] for x in former for e in x["edges"])
        lines.append(f"  former pipelines: {len(former)}; they now mirror: {counts_str(now) or 'nothing live'}")
        rows = sort_pipes(former)[:5]
        w = id_width([x["id"] for x in rows], 24)
        lines += ["  " + pipe_row(kb, x, w, fw=facet_width(rows),
                                  tail=f"  → now: {', '.join(e['id'] for e in x['edges']) or '—'}")
                  for x in rows]
        if len(former) > 5:
            lines.append(f"    … {len(former) - 5} more: {ctx.cmd(['pipes', a['id']])}")
        obj["now_mirror"] = dict(now)
        out.hint("pipes", a["id"])
    return lines, obj


def archived_pipe_card(ctx, a, out):
    lines, obj = pipe_card(ctx, a, out)
    lines[0] = lines[0].replace("[pipe ·", "[archived pipe ·", 1)
    lines.insert(2, f"  retired: {a['why']}")
    if a.get("succ"):
        lines.insert(3, f"  successor: {a['succ']}")
        out.next.insert(0, ["show", a["succ"]])
    obj["why"] = a["why"]
    return lines, obj


def node_card(ctx, node, out):
    lines, obj = tree_node_lines(ctx, node, depth=2 if node in ctx.kb.domains else 1, rows_inline=True)
    lines[0] = lines[0].replace("tree ", "", 1)
    out.hint("tree", node)
    out.hint("gaps", node)
    return lines, obj


def source_card(ctx, sid, out):
    kb, s = ctx.kb, ctx.kb.sources[sid]
    bs = [b for b in kb.bench.values() if sid in (b.get("cited_by") or [])]
    lines = [f"{sid}  {s.get('short', sid)}  [launch-table source]  {ctx.as_of()}", f"  {s['name']}"]
    if s.get("url"):
        lines.append(f"  url: {s['url']}")
    lines.append(f"  cites {len(bs)} benchmarks in the tree "
                 f"({counts_str(Counter(b['status'] for b in bs), STATUS_RANK, by_order=True)})")
    out.hint("find", "--cited-by", sid)
    return lines, {"kind": "source", "id": sid, **s, "cites": len(bs)}


def cmd_show(ctx):
    kb, out = ctx.kb, Out(paged=False)
    for token in ctx.args.ids:
        if token in kb.domains or token in kb.subs:
            out.item(*node_card(ctx, token, out))
            continue
        if token in kb.sources and not kb.entity(token):
            out.item(*source_card(ctx, token, out))
            continue
        matches, how = kb.resolve(token)
        if not matches:
            close = kb.suggest(token)
            out.errors.append((f"no benchmark or pipeline '{token}'",
                               [f"did you mean: {' | '.join(close)}"] if close else
                               [f"try: {_prog()} find {shlex.quote(token)}"]))
            continue
        if how != "id":
            if len(matches) > 1:
                out.warn(f"'{token}' matches {len(matches)} entries by {'id' if how == 'squashed' else 'name'}: "
                         f"{', '.join(m['id'] for m in matches)}; showing all")
            else:
                out.warn(f"resolved '{token}' to {matches[0]['id']}")
        for e in matches[:3]:
            if e.get("archived"):
                card = archived_bench_card if e["kind"] == "bench" else archived_pipe_card
            else:
                card = bench_card if e["kind"] == "bench" else pipe_card
            out.item(*card(ctx, e, out))
    if out.errors:
        out.status = EXIT_UNKNOWN
    return out


# -- pipes

def cmd_pipes(ctx):
    kb, a = ctx.kb, ctx.args
    f = Filters(kb, a)
    targets, users = [], []
    for token in a.bench:
        matches, how = kb.resolve(token, kinds=("bench",))
        if not matches:
            x = kb.pipe.get(token) or kb.apipe.get(token)
            if x:  # a pipeline id: point at its card and at the benchmarks it mirrors
                mirrors = [e["id"] for e in x["edges"]]
                raise AbkError(EXIT_UNKNOWN, f"'{token}' is a pipeline; pipes takes benchmark ids",
                               [f"its benchmarks: {' | '.join(mirrors)}" if mirrors else "it mirrors no benchmark",
                                f"card: {_prog()} show {token}"])
            close = kb.suggest(token, kinds=("bench",))
            raise AbkError(EXIT_UNKNOWN, f"no benchmark '{token}'",
                           [f"did you mean: {' | '.join(close)}"] if close else
                           [f"try: {_prog()} find {shlex.quote(token)}"])
        if len(matches) > 1:
            raise AbkError(EXIT_UNKNOWN, f"'{token}' names several benchmarks: {', '.join(m['id'] for m in matches)}")
        b = matches[0]
        targets.append((b, how, token))
        src = kb.ausers if b.get("archived") else kb.users
        for p in src.get(b["id"], []):
            if p not in users:
                users.append(p)
    users = [kb.pipe[p] for p in users]
    ids = [b["id"] for b, _, _ in targets]
    out = Out()
    for b, how, token in targets:
        if how != "id":
            out.warn(f"resolved '{token}' to {b['id']}")
        if b.get("archived"):
            out.warn(f"{b['id']} is archived" + (f"; successor {b['succ']}" if b.get("succ") else "")
                     + "; listing pipelines that mirrored it")
            if b.get("succ"):
                out.hint("pipes", b["succ"], *f.flags())
    matched = sort_pipes([x for x in users if f.pipe_ok(x)], a.sort)
    flags = f.flags()
    multi = len(targets) > 1
    if not users:
        out.title = f"pipes {' '.join(ids)}  0 pipelines (gap)  {ctx.as_of()}"
        b = targets[0][0]
        out.post.append("  no pipeline mirrors this benchmark yet (none found so far; no search ledger yet)")
        hint = neighbour_pipes(kb, b)
        if hint:
            out.hint(*hint)
        if b["domain"] in kb.domains:
            out.hint("gaps", b["domain"])
        return out
    sort_label = {"open": "open, then newest", "date": "newest first", "name": "name"}[a.sort]
    out.title = (f"pipes {' '.join(ids)}  {len(matched)} of {len(users)} match"
                 + (" " + " ".join(flags) if flags else "") + f"  sort: {sort_label}  {ctx.as_of()}")
    w, fw = id_width([x["id"] for x in matched]), facet_width(matched)
    target_ids = set(ids)
    for x in matched:
        tail = ""
        if multi:
            hit = {e["id"] for e in x["edges"] + x["aedges"]}
            tail = "  → " + ",".join(i for i in ids if i in hit)
        elif targets[0][0].get("archived"):
            tail = f"  → now: {', '.join(e['id'] for e in x['edges']) or '—'}"
        lines = [pipe_row(kb, x, w, tail=tail, fw=fw)]
        if a.detail:
            lines += detail_lines(x, ("desc", "caveat"))
        out.item(lines, pipe_obj(kb, x, a.detail))
    # Show what each filter costs, so the agent can relax precisely instead of guessing.
    relax = []
    for k in f.pipe_keys():
        n = sum(1 for x in users if f.pipe_ok(x, skip=(k,)))
        if n > len(matched):
            relax.append((k, n))
    if relax:
        out.post.append("  without " + " · ".join(f"--{k}: {n}" for k, n in relax))
    if f.year_only_skipped:
        out.warn(f"{len(f.year_only_skipped)} pipelines dated only by year {f.v['since'][:4]} were excluded "
                 f"(month unknown): {', '.join(sorted(f.year_only_skipped))}")
    n_src = sum(1 for x in users for e in x["edges"] if e["id"] in target_ids and e["src"])
    if n_src == 0:
        out.warn("no edge cites a source yet; 'mirrors' is curated per pipeline, not verified per edge")
    if matched:
        out.hint("show", *[x["id"] for x in matched[:3]])
    if relax:
        k = max(relax, key=lambda kn: kn[1])[0]
        out.hint("pipes", *ids, *f.flags([q for q in f.v if q != k]))
    elif not flags and len(users) > 5:
        out.hint("pipes", *ids, "--open", "full")
    return out


# -- gaps

def cmd_gaps(ctx):
    kb, a = ctx.kb, ctx.args
    f = Filters(kb, a)
    node = kb.resolve_node(a.node) if a.node else None
    scope = node or ""
    if a.orphans:
        return gaps_orphans(ctx, f, node)
    if getattr(a, "unaudited", False):
        return gaps_unaudited(ctx, f, node)
    pipe_filter = f.pipe_keys()
    benches = [kb.bench[b] for b in kb.node_benches(node)]
    benches = [b for b in benches if f.bench_ok(b) and f.common_ok(b)]

    def matching(b):
        return [p for p in kb.users.get(b["id"], []) if f.pipe_ok(kb.pipe[p])]

    none_at_all = [b for b in benches if not kb.users.get(b["id"])]
    gaps = sort_benches([b for b in benches if not matching(b)])
    st = counts_str(Counter(b["status"] for b in gaps), STATUS_RANK, by_order=True)
    pf = " ".join(f.flags(pipe_filter))
    bf = " ".join(f.flags([k for k in f.v if k not in pipe_filter]))
    head = " ".join(x for x in ("gaps", scope, bf) if x)
    if pipe_filter:
        desc = (f"{len(gaps)} of {len(benches)} benchmarks have no pipeline matching {pf} ({st}); "
                f"{len(none_at_all)} have none at all")
    else:
        desc = f"{len(gaps)} of {len(benches)} benchmarks have no pipeline ({st or 'none'})"
    out = Out(f"{head}  {desc}  sort: status, most cited  {ctx.as_of()}")
    rows = gaps
    w = id_width([b["id"] for b in rows])
    for b in rows:
        n = len(kb.users.get(b["id"], []))
        tail = f"  ({n} non-matching pipeline{'s' if n != 1 else ''})" if pipe_filter and n else ""
        lines = [bench_row(kb, b, w, sub=True, tail=tail)]
        if a.detail:
            lines += detail_lines(b, ("desc", "url"))
        out.item(lines, dict(bench_obj(kb, b, a.detail), matching=0))
    if node is None and not f.v:
        orphans = [x for x in kb.pipe.values() if not x["edges"] and x["aedges"]]
        out.post.append(f"  {len(orphans)} pipelines mirror only archived benchmarks: "
                        f"{ctx.cmd(['gaps', '--orphans'])}")
    if f.year_only_skipped:
        out.warn(f"{len(f.year_only_skipped)} pipelines dated only by year {f.v['since'][:4]} did not count "
                 f"(month unknown): {', '.join(sorted(f.year_only_skipped))}")
    out.warn("no search ledger yet, so a gap means 'none found so far', not 'none exists'")
    n_checks = sum(1 for b in benches if kb.checks.get(b["id"]))
    if n_checks:
        out.warn(f"{n_checks} benchmark{'s' if n_checks != 1 else ''} in scope carry open kb_align questions "
                 "(shown on their abk show cards)")
    if gaps:
        out.hint("show", *[b["id"] for b in gaps[:3]])
        if node is None and "domain" not in f.v and "sub" not in f.v:
            out.hint("gaps", gaps[0]["domain"], *f.flags())
        hint = neighbour_pipes(kb, gaps[0])
        if hint:
            out.hint(*hint)
    return out


def gaps_unaudited(ctx, f, node):
    kb, a = ctx.kb, ctx.args
    if not kb.kb_ir:
        raise AbkError(EXIT_ERROR, "kb_ir.json not found in data directory",
                       ["hint: run `python3 atlas/build.py` to build kb_ir.json"])
    if f.pipe_keys():
        raise AbkError(EXIT_USAGE, "--unaudited cannot be combined with pipeline filters")
    benches = [kb.bench[b] for b in kb.node_benches(node)]
    benches = [b for b in benches if f.bench_ok(b) and f.common_ok(b)]
    unaudited = sort_benches([b for b in benches if not kb.bench_audits.get(b["id"])])
    st = counts_str(Counter(b["status"] for b in unaudited), STATUS_RANK, by_order=True)
    bf = " ".join(f.flags())
    head = " ".join(x for x in ("gaps --unaudited", node or "", bf) if x)
    out = Out(f"{head}  {len(unaudited)} of {len(benches)} benchmarks have no audit in kb_ir ({st or 'none'})  "
              f"sort: status, most cited  {ctx.as_of()}")
    w = id_width([b["id"] for b in unaudited])
    for b in unaudited:
        lines = [bench_row(kb, b, w, sub=True)]
        if a.detail:
            lines += detail_lines(b, ("desc", "url"))
        out.item(lines, dict(bench_obj(kb, b, a.detail), audited=False))
    if unaudited:
        out.hint("show", *[b["id"] for b in unaudited[:3]])
        out.hint("judge", "--bench-eval", "third_party_audit,meta_benchmark")
    return out


# -- judge & builder KB IR

BENCH_EVAL_RANK = {"third_party_audit": 0, "meta_benchmark": 1, "source_code_audit": 2, "self_audit": 3, "none": 4}


def _ir_choices(kb, key, raw, allow_any=False):
    allowed = list((kb.kb_facets.get(key) or {}).get("values") or [])
    vals = [x.strip().lower() for x in raw.split(",") if x.strip()]
    out = []
    for x in vals:
        if allow_any and x == "any":
            out.extend(v for v in allowed if v != "none")
        elif x not in allowed:
            raise AbkError(EXIT_USAGE, f"invalid --{key.replace('_', '-')} '{x}'",
                           [f"choose from: {' '.join(allowed)}" + (" (or 'any')" if allow_any else "")])
        else:
            out.append(x)
    return list(dict.fromkeys(out))


def _resolve_ir_bench(kb, token):
    hits, _ = kb.resolve(token, kinds=("bench",))
    if not hits:
        sugg = kb.suggest(token, kinds=("bench",))
        raise AbkError(EXIT_UNKNOWN, f"no benchmark '{token}'",
                       [f"did you mean: {' | '.join(sugg)}" if sugg else f"see: {_prog()} find {token}"])
    return {h["id"] for h in hits}


def _match_terms(terms, blob):
    if not terms:
        return True
    fb = fold(blob)
    return all(fold(t) in fb for t in terms)


def cmd_judge(ctx):
    kb, a = ctx.kb, ctx.args
    if not kb.kb_ir:
        raise AbkError(EXIT_ERROR, "kb_ir.json not found in data directory",
                       ["hint: run `python3 atlas/build.py` to build kb_ir.json"])
    be_vals = _ir_choices(kb, "bench_eval", a.bench_eval, allow_any=True) if a.bench_eval else None
    mech_vals = _ir_choices(kb, "mechanism", a.mechanism) if a.mechanism else None
    tgt_vals = _ir_choices(kb, "grading_target", a.target) if a.target else None
    foc_vals = _ir_choices(kb, "audit_focus", a.focus) if a.focus else None
    rig_vals = _ir_choices(kb, "rigor", a.rigor) if a.rigor else None
    bench_ids = _resolve_ir_bench(kb, a.bench) if a.bench else None
    terms = [t for tok in (a.text or []) for t in tok.split() if t]

    matched = []
    for w in kb.kb_works.values():
        j = w.get("judge")
        if not j:
            continue
        if be_vals and j["bench_eval"] not in be_vals:
            continue
        if mech_vals and not (set(j["mechanism"]) & set(mech_vals)):
            continue
        if tgt_vals and not (set(j["grading_target"]) & set(tgt_vals)):
            continue
        if foc_vals and not (set(j["audit_focus"]) & set(foc_vals)):
            continue
        if rig_vals and not (set(j["rigor"]) & set(rig_vals)):
            continue
        if bench_ids:
            linked = {x["id"] for x in j.get("audited_benches") or []}
            linked |= {r.split(":", 1)[1] for r in (w.get("atlas_refs") or []) if r.startswith("bench:")}
            if not (linked & bench_ids):
                continue
        blob = " ".join([
            w["id"], w["name"], w["category"], j["bench_eval"], j.get("evidence", ""),
            " ".join(j.get("defenses") or []), " ".join(j.get("failure_modes") or []),
            " ".join(f"{x['id']} {x['finding']}" for x in j.get("audited_benches") or []),
        ])
        if not _match_terms(terms, blob):
            continue
        matched.append(w)

    matched.sort(key=lambda w: (BENCH_EVAL_RANK.get(w["judge"]["bench_eval"], 9), -int(w["year"]), w["id"]))
    ec = Counter(w["judge"]["bench_eval"] for w in matched)
    summary_ec = counts_str(ec, BENCH_EVAL_RANK, by_order=True)
    title_parts = ["judge"]
    if terms:
        title_parts.append(" ".join(terms))
    out = Out(f"{' '.join(title_parts)}  {len(matched)} of {kb.kb_summary['judge_works']} judge-kb works"
              + (f" ({summary_ec})" if summary_ec else "") + f"  sort: bench_eval, newest  {ctx.as_of()}")
    wid = id_width([w["id"] for w in matched], 28)
    for w in matched:
        j = w["judge"]
        nb = len(j.get("audited_benches") or [])
        au_tag = f"  audits:{nb}" if nb else ""
        row = f"  {w['id']:<{wid}}  {j['bench_eval']:<17}  {'/'.join(j['mechanism'][:2]):<20}  {w['name']}{au_tag}"
        lines = [row]
        if a.detail:
            lines.append(f"      note: {j['note']}")
            lines.append(f"      focus: {', '.join(j['audit_focus'])} · target: {', '.join(j['grading_target'])} · rigor: {', '.join(j['rigor'])}")
            if j.get("defenses"):
                lines.append(f"      defenses: {', '.join(j['defenses'])}")
            if j.get("failure_modes"):
                lines.append(f"      failure_modes: {', '.join(j['failure_modes'])}")
            lines.append(f"      evidence: {j['evidence']}")
            for ab in j.get("audited_benches") or []:
                lines.append(f"      audited [{ab['id']}]: {ab['finding']}")
        obj = {"id": w["id"], "name": w["name"], "year": w["year"], "category": w["category"],
               "atlas_refs": w.get("atlas_refs") or [], "judge": j}
        out.item(lines, obj)
    if matched and not a.detail:
        out.hint("judge", matched[0]["id"], "--detail")
    if not a.bench_eval:
        out.hint("judge", "--bench-eval", "third_party_audit,meta_benchmark")
    if not a.bench:
        out.hint("gaps", "--unaudited", "--status", "frontier")
    return out


def cmd_builder(ctx):
    kb, a = ctx.kb, ctx.args
    if not kb.kb_ir:
        raise AbkError(EXIT_ERROR, "kb_ir.json not found in data directory",
                       ["hint: run `python3 atlas/build.py` to build kb_ir.json"])
    par_vals = _ir_choices(kb, "paradigm", a.paradigm) if a.paradigm else None
    sat_vals = _ir_choices(kb, "anti_sat", a.anti_sat) if a.anti_sat else None
    rt_vals = _ir_choices(kb, "runtime", a.runtime) if a.runtime else None
    bench_ids = _resolve_ir_bench(kb, a.bench) if a.bench else None
    terms = [t for tok in (a.text or []) for t in tok.split() if t]

    matched = []
    for w in kb.kb_works.values():
        b = w.get("builder")
        if not b:
            continue
        if par_vals and not (set(b["paradigm"]) & set(par_vals)):
            continue
        if sat_vals and not (set(b["anti_sat"]) & set(sat_vals)):
            continue
        if rt_vals and not (set(b["runtime"]) & set(rt_vals)):
            continue
        if bench_ids:
            linked = {r.split(":", 1)[1] for r in (w.get("atlas_refs") or []) if r.startswith("bench:")}
            if not (linked & bench_ids):
                continue
        blob = " ".join([
            w["id"], w["name"], w["category"], b.get("evidence", ""),
            " ".join(b.get("primitives") or []), " ".join(b["paradigm"]), " ".join(b["anti_sat"]), " ".join(b["runtime"]),
        ])
        if not _match_terms(terms, blob):
            continue
        matched.append(w)

    matched.sort(key=lambda w: (-int(w["year"]), w["id"]))
    title_parts = ["builder"]
    if terms:
        title_parts.append(" ".join(terms))
    out = Out(f"{' '.join(title_parts)}  {len(matched)} of {kb.kb_summary['builder_works']} builder-kb works  "
              f"sort: newest  {ctx.as_of()}")
    wid = id_width([w["id"] for w in matched], 28)
    for w in matched:
        b = w["builder"]
        row = f"  {w['id']:<{wid}}  {'/'.join(b['paradigm'][:2]):<22}  {'/'.join(b['runtime'][:2]):<18}  {w['name']}"
        lines = [row]
        if a.detail:
            lines.append(f"      note: {b['note']}")
            lines.append(f"      anti_sat: {', '.join(b['anti_sat'])} · runtime: {', '.join(b['runtime'])}")
            if b.get("primitives"):
                lines.append(f"      primitives: {', '.join(b['primitives'])}")
            lines.append(f"      evidence: {b['evidence']}")
        obj = {"id": w["id"], "name": w["name"], "year": w["year"], "category": w["category"],
               "atlas_refs": w.get("atlas_refs") or [], "builder": b}
        out.item(lines, obj)
    if matched and not a.detail:
        out.hint("builder", matched[0]["id"], "--detail")
    if not a.runtime:
        out.hint("builder", "--runtime", "harbor")
    return out


def gaps_orphans(ctx, f, node):
    kb = ctx.kb
    xs = [kb.pipe[p] for p in kb.node_pipes(node)]
    xs = sort_pipes([x for x in xs if not x["edges"] and x["aedges"] and f.pipe_ok(x) and f.common_ok(x)], "date")
    out = Out(f"gaps --orphans{' ' + node if node else ''}  {len(xs)} pipelines mirror only archived benchmarks "
              f"(candidates for re-targeting)  sort: newest first  {ctx.as_of()}")
    w = id_width([x["id"] for x in xs])
    for x in xs:
        out.item(pipe_row(kb, x, w, fw=facet_width(xs), tail=f"  → archived: {', '.join(e['id'] for e in x['aedges'])}"),
                 pipe_obj(kb, x, ctx.args.detail))
    if xs:
        out.hint("show", *[x["id"] for x in xs[:3]])
    return out


# -- find

def score_entity(e, terms, kb):
    """Per term, the best field weight: id/alias/name exact 3, id/alias/name substring 2,
    other text 1. Returns (sum, all_terms_matched)."""
    strong = [e["id"]] + list(e.get("aliases") or []) + [e.get("name", "")]
    sub = kb.subs.get(e["sub"]) or {}
    dom = kb.domains.get(e["domain"]) or {}
    weak = [e.get(k, "") for k in ("desc", "org", "scale", "version")] + \
           [sub.get("name", ""), sub.get("name_en", ""), dom.get("name_en", ""), e["sub"]]
    strong_f, strong_s = [fold(x) for x in strong], [squash(x) for x in strong]
    weak_f = [fold(str(x)) for x in weak if x]
    total, all_hit = 0, True
    for t in terms:
        ts = squash(t)
        variants = {t} | ({t[:-1]} if len(t) > 3 and t.endswith("s") else set())
        best = 0
        if ts and ts in strong_s:
            best = 3
        elif any(v in s for v in variants for s in strong_f) or (len(ts) >= 3 and any(ts in s for s in strong_s)):
            best = 2
        elif any(v in s for v in variants for s in weak_f):
            best = 1
        total += best
        all_hit = all_hit and best > 0
    return total, all_hit


def cmd_find(ctx):
    kb, a = ctx.kb, ctx.args
    f = Filters(kb, a)
    text = " ".join(a.text).strip()
    bench_f = [k for k in Filters.BENCH_ONLY if k in f.v]
    pipe_f = f.pipe_keys()
    if bench_f and pipe_f:
        raise AbkError(EXIT_USAGE, f"--{bench_f[0].replace('_', '-')} filters benchmarks but --{pipe_f[0]} filters "
                                   "pipelines; use one kind per query",
                       [f"hint: for pipelines of matching benchmarks use: {_prog()} pipes <bench-id> [facet filters]"])
    kind = a.kind or ("bench" if bench_f else "pipe" if pipe_f else None)
    if a.kind == "bench" and pipe_f:
        raise AbkError(EXIT_USAGE, f"--{pipe_f[0]} applies to pipelines; benchmarks have no {pipe_f[0]}")
    if a.kind == "pipe" and bench_f:
        raise AbkError(EXIT_USAGE, f"--{bench_f[0].replace('_', '-')} applies to benchmarks only")
    kinds = (kind,) if kind else ("bench", "pipe")
    terms = [t for t in fold(text).split() if t not in STOPWORDS] if text else []
    pool = [e for e in kb.entities(archived=True) if e["kind"] in kinds]

    def keep(e):
        if not f.common_ok(e):
            return False
        if e["kind"] == "bench":
            return f.bench_ok(e)
        return f.pipe_ok(e)

    scored, partial = [], []
    for e in pool:
        if e.get("archived") and not (a.archived or terms):
            continue
        s, all_hit = score_entity(e, terms, kb) if terms else (0, True)
        if terms and not s:
            continue
        if not keep(e):
            continue
        if s and squash(text) in {squash(e["id"]), squash(e.get("name", ""))} | {squash(x) for x in e.get("aliases") or []}:
            s += 10  # the whole query names this entity
        (scored if all_hit else partial).append((s, e))
    fallback = bool(terms) and not scored and partial
    if fallback:
        scored = partial

    def natural(e):
        if e["kind"] == "bench":
            return (0, STATUS_RANK.get(e["status"], 9), -len(e.get("cited_by") or []), "")  # bench first
        if a.sort == "open":
            return (1, OPEN_RANK.get(e["open"], 9), 0, "")
        return (1, 0, -int(date_key(e["date"]).replace("-", "") or 0), "")

    def key(se):
        s, e = se
        if a.sort == "name":
            return (fold(e["name"]), e["id"])
        return (-s, bool(e.get("archived")), natural(e), e["id"])

    scored.sort(key=key)
    tie = {"bench": "status, most cited", "pipe": "most open, then newest" if a.sort == "open" else "newest"}
    if a.sort == "name":
        sort_label = "name"
    else:
        sort_label = ("score, then " if terms else "") + (
            tie[kind] if kind else f"benchmarks first ({tie['bench']}), then pipelines ({tie['pipe']})")
    flags = f.flags()
    q = f'"{text}" ' if text else ""
    kind_flag = f"--kind {kind} " if a.kind else ""
    out = Out(f"find {q}{kind_flag}{' '.join(flags)}".rstrip() + f"  {len(scored)} matches  sort: {sort_label}  "
              f"{ctx.as_of()}")
    w = id_width([e["id"] for _, e in scored])
    fw = facet_width([e for _, e in scored if e["kind"] == "pipe"])
    for _, e in scored:
        if e["kind"] == "bench":
            if e.get("archived"):
                lines = [f"  {e['id']:<{w}} archived  → {e.get('succ') or '—':<12} {e['sub']:<22} {trunc(e['name'], 40)}"]
            else:
                lines = [bench_row(kb, e, w, tail=f"  pipes {len(kb.users.get(e['id'], []))}")]
            obj = bench_obj(kb, e, a.detail)
        else:
            lines = [pipe_row(kb, e, w, sub=True, fw=fw, tail="  (archived)" if e.get("archived") else "")]
            obj = pipe_obj(kb, e, a.detail)
        if a.detail:
            lines += detail_lines(e, ("desc",))
        out.item(lines, obj)
    if fallback:
        out.warn(f"no entry matches every term of \"{text}\"; showing partial matches")
    if f.year_only_skipped:
        out.warn(f"{len(f.year_only_skipped)} pipelines dated only by year {f.v['since'][:4]} were excluded "
                 f"(month unknown): {', '.join(sorted(f.year_only_skipped))}")
    if not scored:
        close = kb.suggest(text, kinds=kinds) if text else []
        if close:
            out.post.append(f"  did you mean: {' | '.join(close)}")
            out.hint("show", *close)
        elif f.v:
            out.post.append("  no entry passes all filters; drop one to widen")
    else:
        out.hint("show", *[e["id"] for _, e in scored[:3]])
    return out


# -- tree

def node_counts(kb, node):
    bs = kb.node_benches(node)
    return len(bs), len(kb.node_pipes(node)), sum(1 for b in bs if not kb.users.get(b))


def tree_node_lines(ctx, node, depth, rows_inline=False):
    """Lines and JSON for one domain or subdomain. Domains: one line per subdomain, plus the leaf ids
    when depth >= 2 ('*' marks a gap). Subdomains: one row per benchmark."""
    kb = ctx.kb
    nb, np_, ng = node_counts(kb, node)
    if node in kb.domains:
        d = kb.domains[node]
        lines = [f"tree {node}  {d['name_en']}  bench {nb} · pipes {np_} · gaps {ng}  {ctx.as_of()}"]
        obj = {"kind": "domain", "id": node, "name": d["name"], "name_en": d["name_en"],
               "benchmarks": nb, "pipelines": np_, "gaps": ng, "children": []}
        for s in d["subs"]:
            sb, sp, sg = node_counts(kb, s)
            lines.append(f"  {s:<24} {trunc(kb.subs[s]['name_en'], 34):<34} bench {sb:<3} pipes {sp:<3} gaps {sg}")
            if depth >= 2 and kb.subs[s]["benches"]:
                ids = [b + ("*" if not kb.users.get(b) else "") for b in kb.subs[s]["benches"]]
                lines.append("    " + " ".join(ids))
            obj["children"].append({"id": s, "name_en": kb.subs[s]["name_en"], "benchmarks": sb, "pipelines": sp,
                                    "gaps": sg, "leaves": kb.subs[s]["benches"]})
        if depth >= 2 and ng:
            lines.append("  (* = no pipeline yet)")
        return lines, obj
    s = kb.subs[node]
    lines = [f"tree {node}  {s['name_en']}  [{s['domain']}]  bench {nb} · pipes {np_} placed here · gaps {ng}  "
             f"{ctx.as_of()}"]
    bs = [kb.bench[b] for b in s["benches"]]
    w = id_width([b["id"] for b in bs])
    rows = [bench_row(kb, b, w, sub=False, tail=f"  pipes {len(kb.users.get(b['id'], []))}") for b in bs]
    if rows_inline:
        lines += rows
    obj = {"kind": "subdomain", "id": node, "name": s["name"], "name_en": s["name_en"], "domain": s["domain"],
           "benchmarks": nb, "pipelines": np_, "gaps": ng, "leaves": s["benches"]}
    return (lines, obj) if rows_inline else (lines, obj, rows, bs)


def cmd_tree(ctx):
    kb, a = ctx.kb, ctx.args
    node = kb.resolve_node(a.node) if a.node else None
    if node is None:
        depth = a.depth if a.depth is not None else 2
        nb, ng = len(kb.bench), sum(1 for b in kb.bench if not kb.users.get(b))
        out = Out(f"tree  {len(kb.domains)} domains · {len(kb.subs)} subdomains · {nb} benchmarks · "
                  f"{len(kb.pipe)} pipelines · {ng} gaps" + ("  (per subdomain: bench/pipes/gaps)" if depth >= 2 else "")
                  + f"  {ctx.as_of()}")
        for d in kb.domain_order:
            db, dp, dg = node_counts(kb, d)
            lines = [f"  {d:<12} {trunc(kb.domains[d]['name_en'], 40):<40} bench {db:<3} pipes {dp:<3} gaps {dg}"]
            if depth >= 2:
                parts = []
                for s in kb.domains[d]["subs"]:
                    sb, sp, sg = node_counts(kb, s)
                    parts.append(f"{s.split('.', 1)[1]} {sb}/{sp}/{sg}")
                lines.append("    " + " · ".join(parts))
            out.item(lines, {"kind": "domain", "id": d, "name_en": kb.domains[d]["name_en"], "benchmarks": db,
                             "pipelines": dp, "gaps": dg, "subs": kb.domains[d]["subs"]})
        out.hint("tree", kb.domain_order[0])
        out.hint("gaps", "--status", "frontier")
        return out
    if node in kb.domains:
        lines, obj = tree_node_lines(ctx, node, a.depth if a.depth is not None else 2)
        out = Out(lines[0], paged=False)
        out.item(lines[1:], obj)
        first = kb.domains[node]["subs"][0]
        out.hint("tree", first)
        out.hint("gaps", node)
        return out
    lines, obj, rows, bs = tree_node_lines(ctx, node, 1)
    out = Out(lines[0])
    for r, b in zip(rows, bs):
        out.item([r] + (detail_lines(b, ("desc",)) if a.detail else []), bench_obj(kb, b, a.detail))
    out.post.append(f"  pipelines placed here: {ctx.cmd(['find', '--sub', node, '--kind', 'pipe'])}")
    if bs:
        out.hint("show", *[b["id"] for b in sort_benches(bs)[:3]])
    out.hint("gaps", node)
    return out


# ---------------------------------------------------------------- CLI

EPILOG = """examples:
  abk show osworld swe-bench-verified       cards (several ids in one call)
  abk pipes osworld --open full --verifier exec,state
  abk gaps --status frontier --min-cited 2
  abk gaps agents --open full               benchmarks with no fully open pipeline
  abk find "computer use" --kind pipe --since 2026-07
  abk find --domain coding --status frontier
  abk tree work.data

Every output starts with a title line (with as_of) and ends with `next:` commands that run as-is.
Exit codes: 0 ok (empty results too), 1 data not found, 2 bad flag or value, 3 unknown id."""


class Parser(argparse.ArgumentParser):
    def error(self, message):
        # Python <=3.12 quotes choice names in argparse errors; 3.13+ omits quotes.
        message = re.sub(r"\(choose from ([^)]+)\)",
                         lambda m: "(choose from " + m.group(1).replace("'", "") + ")", message)
        self.exit(EXIT_USAGE, f"error: {message}\nusage: {self.format_usage().split(':', 1)[1].strip()}\n"
                              f"hint: {self.prog} --help\n")


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    g = common.add_argument_group("output")
    g.add_argument("--json", action="store_true", help="JSON envelope: schema, as_of, cmd, data, total, shown, "
                                                       "truncated, next, warnings")
    g.add_argument("--detail", action="store_true", help="expand long fields (desc in lists; scale, gate, evidence)")
    g.add_argument("--limit", type=int, default=DEFAULT_LIMIT, metavar="N", help="max rows; 0 = all (default 20)")
    g.add_argument("--offset", type=int, default=0, metavar="N", help="skip N rows (for paging)")
    g.add_argument("--budget", type=int, default=DEFAULT_BUDGET, metavar="TOKENS",
                   help="approximate token cap; rows beyond it are cut with a resume command; 0 = none (default 2000)")
    g.add_argument("--data", metavar="DIR", help="folder with taxonomy.json and pipelines.json (default: atlas/, "
                                                 "or $ABK_DATA)")

    def bench_filters(p):
        g = p.add_argument_group("benchmark filters")
        g.add_argument("--status", metavar="S[,S]", help="frontier | candidate | active | saturated")
        g.add_argument("--cited-by", metavar="SRC[,SRC]", help="cited by any of these launch tables (e.g. openai)")
        g.add_argument("--min-cited", type=int, metavar="N", help="cited by at least N launch tables")
        g.add_argument("--access", metavar="A[,A]", help="open, partial, gated, private, or none (no assets entry); "
                                                         "from assets.yaml")

    def pipe_filters(p):
        g = p.add_argument_group("pipeline filters")
        g.add_argument("--artifact", metavar="V[,V]", help="env | traj | rl | eval | gen | tool")
        g.add_argument("--source", metavar="V[,V]", help="mined | synth | evolved | reverse | human | procedural")
        g.add_argument("--verifier", metavar="V[,V]", help="exec | state | formal | match | sim | rubric | human | pref")
        g.add_argument("--open", metavar="V[,V]", help="full | data | code | gated | paper")
        g.add_argument("--since", metavar="YYYY[-MM]", help="pipelines dated on or after this month")

    def node_filters(p):
        g = p.add_argument_group("scope filters")
        g.add_argument("--domain", metavar="ID[,ID]", help="domain id, e.g. coding")
        g.add_argument("--sub", "--subdomain", dest="sub", metavar="ID[,ID]",
                       help="subdomain id, e.g. agents.computer (or just 'computer')")
        g.add_argument("--via", metavar="V", help="provenance, e.g. abkb (merged from AutoBench-Knowledge-Base)")

    fmt = argparse.RawDescriptionHelpFormatter
    p = Parser(prog="abk", description="Read-only knowledge CLI over AutoBench Atlas: 189 benchmarks, 547 data "
                                       "pipelines and the edges between them. Run with no command for an overview.",
               epilog=EPILOG, formatter_class=fmt)
    p.add_argument("--version", action="version", version=f"abk {SCHEMA}")
    sp = p.add_subparsers(dest="cmd", metavar="{show,pipes,gaps,find,tree,judge,builder}", parser_class=Parser)

    s = sp.add_parser("show", parents=[common], help="cards for one or more ids", formatter_class=fmt,
                      description="Cards for benchmarks, pipelines, archived entries, domains, subdomains or "
                                  "launch-table sources. Ids are matched exactly, then case- and punctuation-"
                                  "insensitively, then by name or alias.",
                      epilog="example: abk show osworld mai-gym swe-bench-verified")
    s.add_argument("ids", nargs="+", metavar="id")

    s = sp.add_parser("pipes", parents=[common], help="pipelines that can produce data for a benchmark",
                      formatter_class=fmt, description="Reverse lookup: pipelines whose `mirrors` include the "
                      "benchmark(s). An archived benchmark lists the pipelines that used to mirror it.",
                      epilog="example: abk pipes osworld --open full --verifier exec,state --since 2026-01")
    s.add_argument("bench", nargs="+", metavar="bench-id")
    pipe_filters(s)
    s.add_argument("--sort", choices=("open", "date", "name"), default="open",
                   help="open = most open first, then newest (default); date = newest first")

    s = sp.add_parser("gaps", parents=[common], help="benchmarks without (matching) pipelines",
                      formatter_class=fmt, description="Benchmarks with no pipeline. With pipeline filters, "
                      "benchmarks with no pipeline matching them (e.g. --open full: no fully open pipeline).",
                      epilog="examples: abk gaps --status frontier | abk gaps work --open full,data | "
                             "abk gaps --orphans")
    s.add_argument("node", nargs="?", metavar="node", help="domain or subdomain id (same as --domain / --sub)")
    bench_filters(s)
    pipe_filters(s)
    node_filters(s)
    s.add_argument("--orphans", action="store_true", help="list pipelines whose only edges point at archived "
                                                          "benchmarks instead")
    s.add_argument("--unaudited", action="store_true", help="list benchmarks with no audit in kb_ir.json instead")

    s = sp.add_parser("find", parents=[common], help="search and filter both trees", formatter_class=fmt,
                      description="Search ids, names, aliases and (weakly) descriptions, org, scale and subdomain "
                      "names. Every term must match (falls back to partial matches with a warning). Without "
                      "text it is a pure filter. Benchmark-only and pipeline-only filters imply --kind.",
                      epilog='examples: abk find "tau bench" | abk find --domain coding --status frontier | '
                             'abk find --kind pipe --artifact env --open full --since 2026-07')
    s.add_argument("text", nargs="*")
    s.add_argument("--kind", choices=("bench", "pipe"))
    s.add_argument("--archived", action="store_true", help="include archived entries in pure-filter queries "
                                                           "(text queries include them already)")
    s.add_argument("--sort", choices=("date", "open", "name"), default="date",
                   help="tie-break for pipelines: date = newest (default) or open = most open")
    bench_filters(s)
    pipe_filters(s)
    node_filters(s)

    s = sp.add_parser("tree", parents=[common], help="browse domain → subdomain → leaves", formatter_class=fmt,
                      description="Root: every domain with its subdomains' counts. Domain: subdomains and leaf "
                                  "ids. Subdomain: one row per benchmark.", epilog="examples: abk tree | abk tree agents | "
                                                                                  "abk tree agents.computer")
    s.add_argument("node", nargs="?", metavar="node")
    s.add_argument("--depth", type=int, metavar="N", help="1 = node lines only; 2 = with subdomains / leaves")

    s = sp.add_parser("judge", parents=[common], help="query Judge-KB IR (audits, mechanisms, defenses)",
                      formatter_class=fmt,
                      description="Query Judge-KB structured intermediate representation (atlas/kb_ir.json): "
                                  "filter by benchmark-evaluation type (--bench-eval), mechanism, grading target, "
                                  "audit focus, rigor, audited benchmark id, or free text.",
                      epilog="examples: abk judge --bench-eval third_party_audit,meta_benchmark | "
                             "abk judge --focus reward_hacking --detail | abk judge --bench terminal-bench")
    s.add_argument("text", nargs="*")
    s.add_argument("--bench-eval", metavar="V[,V]",
                   help="third_party_audit | source_code_audit | meta_benchmark | self_audit | none | any")
    s.add_argument("--mechanism", metavar="V[,V]",
                   help="exec_test | state_diff | formal_check | rule_match | rubric_llm | panel_llm | agent_judge | learned_orm | human_blind | hybrid")
    s.add_argument("--target", metavar="V[,V]",
                   help="final_answer | code_patch | env_state | deliverable_file | trajectory | verifier_itself")
    s.add_argument("--focus", metavar="V[,V]",
                   help="solvability | false_negative | false_positive | reward_hacking | contamination | judge_bias | harness_drift | metric_saturation")
    s.add_argument("--rigor", metavar="V[,V]",
                   help="oracle_mutation | negative_control | human_agreement | cross_family_panel | blind_eval | code_level_audit")
    s.add_argument("--bench", metavar="ID", help="filter works auditing or linked to a specific benchmark id")

    s = sp.add_parser("builder", parents=[common], help="query Builder-KB IR (paradigms, anti-saturation, runtimes)",
                      formatter_class=fmt,
                      description="Query Builder-KB structured intermediate representation (atlas/kb_ir.json): "
                                  "filter by construction paradigm, anti-saturation technique, runtime, benchmark id, or free text.",
                      epilog="examples: abk builder --runtime harbor | abk builder --anti-sat env_shift --detail")
    s.add_argument("text", nargs="*")
    s.add_argument("--paradigm", metavar="V[,V]",
                   help="mined | expert_curated | synth_loop | procedural | self_play | corpus_snapshot | harness_infra")
    s.add_argument("--anti-sat", metavar="V[,V]",
                   help="env_shift | perturbation | behavior_probe | difficulty_ladder | cutoff_fresh | irt_selection | none")
    s.add_argument("--runtime", metavar="V[,V]",
                   help="harbor | docker_sandbox | gpu_kernel | mcp_tool | static_corpus | multi_agent")
    s.add_argument("--bench", metavar="ID", help="filter works linked to a specific benchmark id")
    return p


COMMANDS = {
    "show": cmd_show, "pipes": cmd_pipes, "gaps": cmd_gaps, "find": cmd_find, "tree": cmd_tree,
    "judge": cmd_judge, "builder": cmd_builder,
}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = build_parser()
    if argv and argv[0] == "help":
        argv = argv[1:] + ["--help"]
    args = overview_args(argv) or parser.parse_args(argv)
    as_json = getattr(args, "json", False)
    try:
        if args.limit < 0 or args.offset < 0 or args.budget < 0:
            raise AbkError(EXIT_USAGE, "--limit, --offset and --budget must be >= 0")
        data_dir = args.data or os.environ.get("ABK_DATA") or HERE.parent
        ctx = Ctx(KB(data_dir), args, argv)
        out = cmd_overview(ctx) if args.cmd is None else COMMANDS[args.cmd](ctx)
    except AbkError as e:
        _error(e.msg, e.extra, as_json, e.code)
        return e.code
    if out.items or out.title or out.data is not None:
        sys.stdout.write(render(ctx, out))
    for msg, extra in out.errors:
        _error(msg, extra, as_json, out.status)
    return out.status


def overview_args(argv):
    """Bare `abk` (optionally with --json / --data DIR / --budget N) is the one-call overview."""
    ns = argparse.Namespace(cmd=None, json=False, detail=False, limit=0, offset=0, budget=DEFAULT_BUDGET, data=None)
    i = 0
    while i < len(argv):
        if argv[i] == "--json":
            ns.json = True
        elif argv[i] in ("--data", "--budget") and i + 1 < len(argv):
            setattr(ns, argv[i][2:], argv[i + 1] if argv[i] == "--data" else _int(argv[i + 1]))
            i += 1
        else:
            return None
        i += 1
    return ns if ns.budget is not None else None


def _int(v):
    try:
        return int(v)
    except ValueError:
        return None


def _error(msg, extra, as_json, code):
    if as_json:
        sys.stderr.write(json.dumps({"schema": SCHEMA, "error": msg, "code": code, "hints": extra},
                                    ensure_ascii=False) + "\n")
    else:
        sys.stderr.write("\n".join([f"error: {msg}"] + extra) + "\n")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # `abk ... | head` closed the pipe; not an error
        sys.stderr.close()
        sys.exit(EXIT_OK)
