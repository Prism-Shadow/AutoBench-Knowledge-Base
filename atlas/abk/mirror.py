#!/usr/bin/env python3
"""mirror: download each benchmark's paper, code and data into the lab mirror and keep a manifest.

../assets.yaml lists the links (source of truth, hand-edited); `build` validates it into
../assets.json. `fetch` downloads what it lists into <root>/store/ on the mirror host, one copy per
link, and appends one line per object to <root>/manifest.jsonl. `views` builds <root>/bench/<id>/
(symlinks into the store plus info.json). `status` pulls the manifest into ../mirror.json for abk.

Each kind is fetched where the network allows it (measured 2026-12-08):
  paper  arXiv is ~0.3 MB/s here and ~30 KB/s on the mirror host     -> fetch here, push
  code   github.com drops TLS from the mirror host                    -> clone here, push
  data   Hugging Face via hf-mirror.com is ~7 MB/s on the mirror host -> fetch there (tmux job)
Downloaded code and data are stored, never executed.

  mirror.py build
  mirror.py check [ids]                verify every ref still resolves
  mirror.py plan  [ids] [--kind paper,code,data]
  mirror.py fetch [ids] [--kind ...] [--max-gb N] [--force]
  mirror.py views | status
  mirror.py remote data|views ...      (runs on the mirror host)
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
UA = "abk-mirror (AutoBench Atlas lab mirror)"
KINDS = ("paper", "code", "data")
ACCESS = ("open", "partial", "gated", "private")
# Which ref schemes each field accepts.
SCHEMES = {"paper": ("arxiv", "url"), "code": ("github",), "data": ("hf", "github", "url")}
REF_RE = {
    "arxiv": re.compile(r"\d{4}\.\d{4,5}"),
    "github": re.compile(r"[\w.-]+/[\w.-]+"),
    "hf": re.compile(r"[\w.-]+/[\w.-]+"),
    "url": re.compile(r"https?://\S+"),
}
HOST_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._@:-]*$")
DEFAULT_MAX_GB = 20  # per data ref; bigger ones are recorded as deferred until someone approves them
CODE_MAX_GB = 3
RESERVE_GB = 1000  # the mirror disk is shared: never fill it below this much free space
# Hosts the mirror host cannot reach (2026-12-08); url: data on them is fetched here and pushed,
# capped because this machine has little free disk.
LOCAL_URL_HOSTS = ("github.com", "githubusercontent.com", "drive.google.com", "docs.google.com", "web.archive.org")
LOCAL_URL_MAX_GB = 5


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def die(msg, code=2):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def split_ref(ref):
    scheme, _, rest = ref.partition(":")
    return scheme, rest


def via_local(ref):
    scheme, rest = split_ref(ref)
    if scheme != "url":
        return scheme in ("arxiv", "github")
    host = urllib.parse.urlparse(rest).hostname or ""
    return any(host == h or host.endswith("." + h) for h in LOCAL_URL_HOSTS)


def valid_ref(scheme, rest):
    if scheme not in REF_RE or not REF_RE[scheme].fullmatch(rest):
        return False
    if scheme in ("github", "hf"):
        return all(seg not in (".", "..") and not seg.startswith("-") for seg in rest.split("/"))
    return True


def store_path(ref, field):
    """Store location of a ref, relative to the mirror root. A github ref maps to one checkout
    whether it is listed as code or data."""
    scheme, rest = split_ref(ref)
    if scheme in ("github", "hf") and not valid_ref(scheme, rest):
        raise ValueError(f"unsafe ref {ref!r}")
    if scheme == "arxiv":
        return f"store/paper/arxiv/{rest}.pdf"
    if scheme == "github":
        return f"store/code/github/{rest}"
    if scheme == "hf":
        return f"store/data/hf/{rest}"
    name = re.sub(r"[^\w.-]", "_", urllib.parse.urlparse(rest).path.rsplit("/", 1)[-1])[-80:] or "file"
    digest = hashlib.sha1(rest.encode()).hexdigest()[:10]
    return f"store/{'paper' if field == 'paper' else 'data'}/url/{digest}-{name}"


def http_json(url, tries=3):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404):
                return {"_error": f"HTTP {e.code}"}
            err = str(e)
        except Exception as e:  # noqa: BLE001 - network errors are retried, then reported
            err = str(e)
        time.sleep(2 * (i + 1))
    return {"_error": err}


# ---------------------------------------------------------------- registry

def load_registry():
    path = REPO / "assets.json"
    if not path.exists():
        die("assets.json not found; run `mirror.py build` first", 1)
    return json.loads(path.read_text(encoding="utf-8"))


def taxonomy_ids():
    def walk(node, out):
        if isinstance(node, dict):
            if node.get("type") == "benchmark" and "id" in node:
                out.add(node["id"])
            for v in node.values():
                walk(v, out)
        elif isinstance(node, list):
            for v in node:
                walk(v, out)
        return out
    tax = json.loads((REPO / "taxonomy.json").read_text(encoding="utf-8"))
    live = walk(tax.get("children", []), set())
    archived = {a["id"] for a in tax.get("archive", [])}
    return live, archived


def cmd_build(a):
    import yaml  # only the build step needs PyYAML, like ../build.py
    src = yaml.safe_load((REPO / "assets.yaml").read_text(encoding="utf-8"))
    live, archived = taxonomy_ids()
    errors, seen, entries = [], set(), []
    for e in src.get("assets") or []:
        i = e.get("id")
        where = f"assets[{i}]"
        if i not in live and i not in archived:
            errors.append(f"{where}: not a benchmark id in taxonomy.yaml")
        if i in seen:
            errors.append(f"{where}: duplicate id")
        seen.add(i)
        if e.get("access") not in ACCESS:
            errors.append(f"{where}: access must be one of {', '.join(ACCESS)}")
        for field in KINDS:
            refs = e.get(field) or []
            if not isinstance(refs, list):
                errors.append(f"{where}.{field}: must be a list")
                continue
            for ref in refs:
                scheme, rest = split_ref(str(ref))
                if scheme not in SCHEMES[field] or not valid_ref(scheme, rest):
                    errors.append(f"{where}.{field}: bad ref {ref!r} (allowed: "
                                  f"{', '.join(s + ':' for s in SCHEMES[field])})")
            if len(set(str(r) for r in refs)) != len(refs):
                errors.append(f"{where}.{field}: duplicate ref")
        unknown = set(e) - {"id", "access", "note", "home", "checked", *KINDS}
        if unknown:
            errors.append(f"{where}: unknown fields {sorted(unknown)}")
        entries.append({k: e[k] for k in ("id", *KINDS, "home", "access", "note", "checked") if e.get(k)})
    if errors:
        print("\n".join(errors), file=sys.stderr)
        die(f"{len(errors)} problems in assets.yaml", 1)
    missing = sorted((live | archived) - seen)
    out = {"meta": src.get("meta") or {}, "missing": missing, "assets": entries}
    text = json.dumps(out, ensure_ascii=False, indent=1) + "\n"
    (REPO / "assets.json").write_text(text, encoding="utf-8")
    refs = {r for e in entries for f in KINDS for r in e.get(f, [])}
    print(f"assets.json: {len(entries)} benchmarks, {len(refs)} distinct refs; "
          f"{len(missing)} benchmarks have no entry yet")


def select(reg, ids, kinds):
    """(ref, field, [benchmark ids]) for the requested benchmarks and kinds, one row per ref."""
    entries = reg["assets"]
    if ids:
        known = {e["id"] for e in entries}
        bad = [i for i in ids if i not in known]
        if bad:
            die(f"no assets entry for: {', '.join(bad)}")
        entries = [e for e in entries if e["id"] in ids]
    rows = {}
    for e in entries:
        for field in kinds:
            for ref in e.get(field, []):
                # A github ref listed as data is the same checkout as the code ref.
                f = "code" if split_ref(ref)[0] == "github" else field
                bids = rows.setdefault(ref, [f, []])[1]
                if e["id"] not in bids:
                    bids.append(e["id"])
    return [(ref, f, bids) for ref, (f, bids) in rows.items()]


# ---------------------------------------------------------------- metadata (sizes, versions)

def arxiv_meta(ids):
    """id -> {title, version} from the arXiv API, 100 ids per call."""
    out = {}
    ids = sorted(set(ids))
    for k in range(0, len(ids), 100):
        q = urllib.parse.urlencode({"id_list": ",".join(ids[k:k + 100]), "max_results": 100})
        with urllib.request.urlopen(urllib.request.Request("https://export.arxiv.org/api/query?" + q,
                                                           headers={"User-Agent": UA}), timeout=90) as r:
            xml = r.read().decode("utf-8")
        for entry in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
            m = re.search(r"<id>https?://arxiv\.org/abs/(\d{4}\.\d{4,5})(v\d+)?</id>", entry)
            t = re.search(r"<title>(.*?)</title>", entry, re.S)
            if m:
                out[m.group(1)] = {"title": " ".join(t.group(1).split()) if t else "", "version": m.group(2) or ""}
        time.sleep(3)  # arXiv API etiquette
    return out


def github_meta(repo, tries=3):
    for i in range(tries):
        p = subprocess.run(["gh", "api", f"repos/{repo}", "--jq",
                            "{size_kb: .size, branch: .default_branch, archived: .archived, full: .full_name}"],
                           capture_output=True, text=True)
        if not p.returncode:
            return json.loads(p.stdout)
        err = (p.stderr.strip().splitlines() or ["gh api failed"])[-1][:200]
        if "404" in err:
            break
        time.sleep(3 * (i + 1))
    return {"_error": err}


def hf_meta(repo, endpoint="https://huggingface.co"):
    d = http_json(f"{endpoint}/api/datasets/{repo}?blobs=true")
    if "_error" in d:
        return d
    files = d.get("siblings") or []
    return {"sha": d.get("sha"), "gated": d.get("gated") or False, "private": d.get("private", False),
            "bytes": sum(s.get("size") or 0 for s in files), "files": len(files)}


def gb(n):
    return f"{n / 1e9:.1f} GB" if n >= 1e8 else f"{n / 1e6:.1f} MB"


def cmd_plan(a):
    reg = load_registry()
    rows = select(reg, a.ids, a.kinds)
    done = remote_manifest(a, reg) if a.check_remote else {}
    ax = arxiv_meta([split_ref(r)[1] for r, _, _ in rows if r.startswith("arxiv:")])
    total = 0
    for ref, field, bids in rows:
        scheme, rest = split_ref(ref)
        info, size = "", 0
        if scheme == "arxiv":
            m = ax.get(rest)
            info = f"{m['version']} {m['title'][:60]}" if m else "NOT FOUND on arXiv"
        elif scheme == "github":
            m = github_meta(rest)
            size = (m.get("size_kb") or 0) * 1000
            info = m.get("_error") or f"{gb(size)} (history incl.)" + (" archived" if m.get("archived") else "")
        elif scheme == "hf":
            m = hf_meta(rest)
            size = m.get("bytes", 0)
            info = m.get("_error") or f"{gb(size)} {m['files']} files" + (f" gated={m['gated']}" if m["gated"] else "")
            if size > a.max_gb * 1e9 > 0:
                info += f"  > {a.max_gb} GB cap: would be deferred"
        else:
            info = "direct URL"
        total += size
        state = done.get(ref, {}).get("status", "")
        print(f"{field:<5} {ref:<48} {state:<9} {info}   [{', '.join(bids[:3])}{' …' if len(bids) > 3 else ''}]")
    print(f"{len(rows)} refs, known size {gb(total)}")


def cmd_check(a):
    """Every ref must still resolve: arXiv id exists, GitHub repo exists, HF dataset exists and is public.
    Exit 1 if any does not (links rot; run before a big fetch)."""
    reg = load_registry()
    rows = select(reg, a.ids, a.kinds)
    ax = arxiv_meta([split_ref(r)[1] for r, _, _ in rows if r.startswith("arxiv:")])
    bad = []
    for ref, field, bids in rows:
        scheme, rest = split_ref(ref)
        if scheme == "arxiv":
            problem = "" if rest in ax else "not found on arXiv"
        elif scheme == "github":
            m = github_meta(rest)
            problem = m.get("_error", "") or ("renamed to " + m["full"] if m["full"].lower() != rest.lower() else "")
        elif scheme == "hf":
            m = hf_meta(rest)
            problem = m.get("_error", "") or ("private" if m.get("private") else "")
        else:
            continue  # direct URLs are checked when fetched
        if problem:
            bad.append(f"{ref:<48} {problem}   [{', '.join(bids)}]")
    print("\n".join(bad) or f"all {len(rows)} refs resolve (url: refs not checked)")
    if bad:
        sys.exit(1)


# ---------------------------------------------------------------- mirror host access

def mirror_cfg(reg=None):
    meta = (reg or {}).get("meta", {}).get("mirror", {})
    host = os.environ.get("ABK_MIRROR_HOST") or meta.get("host") or ""
    root = os.environ.get("ABK_MIRROR_ROOT") or meta.get("root") or ""
    if not host or not root:
        die("mirror host/root not configured; set ABK_MIRROR_HOST and ABK_MIRROR_ROOT "
            "(or meta.mirror.host / meta.mirror.root in assets.yaml)", 1)
    if not HOST_RE.fullmatch(host):
        die(f"invalid mirror host {host!r}", 1)
    if any(c in root for c in "\r\n\0") or root.startswith("-"):
        die(f"invalid mirror root {root!r}", 1)
    return host, root


def ssh(host, script, stdin=None, check=True):
    p = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=30", "--", host, script],
                       input=stdin, capture_output=True, text=True)
    if check and p.returncode:
        die(f"ssh {host}: {p.stderr.strip()[-300:]}", 1)
    return p


def remote_manifest(a, reg=None):
    host, root = mirror_cfg(reg)
    p = ssh(host, f"cat {shlex.quote(root)}/manifest.jsonl 2>/dev/null || true")
    latest = {}
    for line in p.stdout.splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue  # a line cut by an interrupted write
        latest[r["ref"]] = r
    return latest


def record(host, root, rec):
    ssh(host, f"cat >> {shlex.quote(root)}/manifest.jsonl", stdin=json.dumps(rec, ensure_ascii=False) + "\n")


def push(host, root, local, rel):
    """Copy a file or directory to <root>/<rel> atomically: upload next to it, then rename."""
    dest = f"{root}/{rel}"
    tmp = f"{dest}.partial"
    ssh(host, f"mkdir -p {shlex.quote(os.path.dirname(dest))} && rm -rf {shlex.quote(tmp)}")
    src = str(local) + ("/" if Path(local).is_dir() else "")
    p = subprocess.run(["rsync", "-a", "-s", "--partial", "-e", "ssh -o BatchMode=yes", "--", src, f"{host}:{tmp}"],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"rsync: {p.stderr.strip()[-300:]}")
    ssh(host, f"rm -rf {shlex.quote(dest)} && mv {shlex.quote(tmp)} {shlex.quote(dest)}")


def dir_stats(path):
    n = files = 0
    for p in Path(path).rglob("*"):
        if p.is_file() and not p.is_symlink():
            n += p.stat().st_size
            files += 1
    return n, files


# ---------------------------------------------------------------- local fetchers (paper, code)

def fetch_paper(ref, work, max_gb=0):
    """A single file: an arXiv PDF, a report PDF, or a url: data file routed through this machine."""
    scheme, rest = split_ref(ref)
    url = f"https://arxiv.org/pdf/{rest}" if scheme == "arxiv" else rest
    out = Path(work) / ("paper.pdf" if scheme == "arxiv" else "download")
    cap = ["--max-filesize", str(int(max_gb * 1e9))] if max_gb else []
    p = subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-m", "3600",
                        "--proto", "=http,https", "--proto-redir", "=http,https",
                        "-A", UA, *cap, "-o", str(out), "--", url],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"curl: {p.stderr.strip()[-200:]}")
    head = out.read_bytes()[:5]
    if scheme == "arxiv" and head != b"%PDF-":
        raise RuntimeError("arXiv did not return a PDF (withdrawn, or no PDF for this id)")
    return out, {"bytes": out.stat().st_size, "files": 1, "pdf": head == b"%PDF-"}


def fetch_code(ref, work, max_gb):
    repo = split_ref(ref)[1]
    meta = github_meta(repo)
    if "_error" in meta:
        raise RuntimeError(f"github: {meta['_error']}")
    size = (meta.get("size_kb") or 0) * 1000
    if max_gb and size > max_gb * 1e9:
        return None, {"status": "deferred", "bytes": size, "error": f"repo is {gb(size)} > {max_gb} GB cap"}
    out = Path(work) / "repo"
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_LFS_SKIP_SMUDGE="1")
    p = subprocess.run(["git", "clone", "-q", "-c", "core.symlinks=false", "--depth", "1", "--single-branch",
                        f"https://github.com/{repo}.git", str(out)], capture_output=True, text=True, env=env)
    if p.returncode:
        raise RuntimeError(f"git clone: {p.stderr.strip()[-200:]}")
    rev = subprocess.run(["git", "-C", str(out), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    attrs = out / ".gitattributes"
    lfs = attrs.exists() and "filter=lfs" in attrs.read_text(encoding="utf-8", errors="ignore")
    n, files = dir_stats(out)
    info = {"bytes": n, "files": files, "rev": rev, "branch": meta.get("branch")}
    if lfs:
        info["note"] = "uses git-lfs; large files are pointers only"
    return out, info


def run_local(a, reg, rows):
    host, root = mirror_cfg(reg)
    done = remote_manifest(a, reg)
    def wanted(ref, field):
        status = done.get(ref, {}).get("status")
        if ref.startswith("hf:"):  # only as a fallback for what hf-mirror failed to serve
            return getattr(a, "hf_local", False) and (status == "failed" or a.force)
        return (field in ("paper", "code") or via_local(ref)) and (a.force or status != "ok")
    todo = [r for r in rows if wanted(r[0], r[1])]
    print(f"{len(todo)} refs to fetch here and push to {host}:{root}", file=sys.stderr)
    streak = 0
    for k, (ref, field, bids) in enumerate(todo, 1):
        rel = store_path(ref, field)
        rec = {"ref": ref, "kind": field, "path": rel, "at": now(), "benches": bids}
        work = tempfile.mkdtemp(prefix="abk-mirror-")
        try:
            if field == "code":
                local, info = fetch_code(ref, work, a.code_max_gb)
            elif ref.startswith("hf:"):
                cap = min(a.max_gb or LOCAL_URL_MAX_GB, LOCAL_URL_MAX_GB)
                info = fetch_hf(split_ref(ref)[1], Path(work) / "data", cap, reserve_gb=5)
                local = Path(work) / "data" if info["status"] == "ok" else None
                info["note"] = "fetched from huggingface.co on the orchestrating machine"
            else:
                local, info = fetch_paper(ref, work, LOCAL_URL_MAX_GB if field == "data" else 0)
                time.sleep(3 if ref.startswith("arxiv:") else 0)  # arXiv asks bulk clients to pace requests
            rec.update(info)
            if local is not None:
                push(host, root, local, rel)
                rec["status"] = "ok"
            elif not rec.get("status"):
                rec["status"] = "failed"
        except Exception as e:  # noqa: BLE001 - one failed ref must not stop the batch
            rec.update(status="failed", error=str(e)[:300])
        finally:
            shutil.rmtree(work, ignore_errors=True)  # this machine has little free disk
        record(host, root, rec)
        print(f"[{k}/{len(todo)}] {rec['status']:<8} {ref}  {gb(rec.get('bytes', 0))}  {rec.get('error', '')}",
              file=sys.stderr, flush=True)
        streak = streak + 1 if rec["status"] == "failed" else 0
        if streak >= 10:  # the network is down (e.g. this machine slept): stop rather than fail every ref left
            die(f"{streak} failures in a row; stopped. Run fetch again once the network is back.", 1)


# ---------------------------------------------------------------- remote side (data, views)

def remote_data(a):
    """Runs on the mirror host. Fetches hf: and url: data refs given on the command line."""
    root = Path(a.root)
    reg = json.loads((root / "assets.json").read_text(encoding="utf-8"))
    rows = {ref: (f, b) for ref, f, b in select(reg, a.ids, ("data",))}
    done = {}
    mf = root / "manifest.jsonl"
    if mf.exists():
        for line in mf.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done[r["ref"]] = r
            except ValueError:
                pass
    todo = [ref for ref in rows if split_ref(ref)[0] in ("hf", "url") and not via_local(ref)
            and (a.force or done.get(ref, {}).get("status") not in ("ok",) + (() if a.retry_deferred else ("deferred",)))]
    os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    for k, ref in enumerate(todo, 1):
        field, bids = rows[ref]
        rel = store_path(ref, "data")
        rec = {"ref": ref, "kind": "data", "path": rel, "at": now(), "benches": bids}
        try:
            if ref.startswith("hf:"):
                rec.update(fetch_hf(split_ref(ref)[1], root / rel, a.max_gb))
            else:
                rec.update(fetch_url(split_ref(ref)[1], root / rel))
        except Exception as e:  # noqa: BLE001
            rec.update(status="failed", error=str(e)[:300])
        with mf.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"[{k}/{len(todo)}] {rec['status']:<8} {ref}  {gb(rec.get('bytes', 0))}  {rec.get('error', '')}", flush=True)
        time.sleep(5)  # spread requests out; hf-mirror rate limits bursts per IP


def fetch_hf(repo, dest, max_gb, reserve_gb=RESERVE_GB):
    from huggingface_hub import HfApi, snapshot_download
    from huggingface_hub.errors import HfHubHTTPError
    for attempt in range(6):  # hf-mirror answers bursts with 429; back off instead of failing the ref
        try:
            info = HfApi().dataset_info(repo, files_metadata=True)
            break
        except HfHubHTTPError as e:
            if "429" not in str(e) or attempt == 5:
                raise
            time.sleep(60 * (attempt + 1))
    size = sum(s.size or 0 for s in info.siblings or [])
    base = {"bytes": size, "files": len(info.siblings or []), "rev": info.sha}
    from huggingface_hub import get_token
    from huggingface_hub.errors import GatedRepoError
    gated = dict(base, status="gated", error=f"gated ({info.gated}); needs a token whose account accepted the terms")
    if info.gated and not get_token():
        return gated
    if max_gb and size > max_gb * 1e9:
        return dict(base, status="deferred", error=f"{gb(size)} > {max_gb} GB cap")
    probe = dest.parent
    while not probe.exists():  # measure the disk the data will land on, not whatever "/" is
        probe = probe.parent
    free = shutil.disk_usage(probe).free
    if free - size < reserve_gb * 1e9:
        return dict(base, status="deferred", error=f"would leave {gb(free - size)} free on the shared disk")
    tmp = Path(str(dest) + ".partial")
    try:
        how, size = clone_hf(repo, tmp, max_gb)
        if how == "deferred":
            return dict(base, bytes=size, status="deferred", error=f"{gb(size)} > {max_gb} GB cap (counted after clone)")
        if how != "git":  # clone failed: per-file download (slower; rate limited on datasets with many files)
            tmp.mkdir(parents=True, exist_ok=True)  # kept across retries so hf_hub can resume
            snapshot_download(repo, repo_type="dataset", revision=info.sha, local_dir=str(tmp), max_workers=4)
    except GatedRepoError:
        shutil.rmtree(tmp, ignore_errors=True)
        return gated
    left = lfs_pointers(tmp)
    if left:
        return dict(base, status="failed", error=f"{len(left)} LFS files still pointers, e.g. {next(iter(left))}")
    if dest.exists():
        shutil.rmtree(dest)
    tmp.rename(dest)
    n, files = dir_stats(dest)
    return dict(base, status="ok", bytes=n, files=files, via=how)


def clone_hf(repo, tmp, max_gb):
    """Shallow git clone of the dataset repo without LFS content (one pack instead of one request per
    file, which hf-mirror rate limits), then fetch only the LFS files. Returns (how, bytes): how is
    "git", "" if the clone failed, or "deferred" if the cloned tree is over max_gb.

    The LFS files are read from the pointer stubs in the clone, not from the API listing: the API
    lists at most 100,000 files, so on bigger repos it misses files and undercounts the size."""
    import glob
    from huggingface_hub import constants, snapshot_download
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GIT_LFS_SKIP_SMUDGE="1", GIT_TERMINAL_PROMPT="0")
    p = subprocess.run(["git", "clone", "-q", "-c", "core.symlinks=false", "--depth", "1",
                        f"{constants.ENDPOINT}/datasets/{repo}", str(tmp)],
                       capture_output=True, text=True, env=env)
    if p.returncode:
        shutil.rmtree(tmp, ignore_errors=True)
        return "", 0
    shutil.rmtree(tmp / ".git", ignore_errors=True)  # the pack duplicates every file; the manifest keeps the sha
    lfs = lfs_pointers(tmp)
    size = dir_stats(tmp)[0] + sum(lfs.values())
    if max_gb and size > max_gb * 1e9:
        shutil.rmtree(tmp, ignore_errors=True)
        return "deferred", size
    if lfs:  # escaped: allow_patterns are fnmatch patterns and file names may contain [ ] * ?
        snapshot_download(repo, repo_type="dataset", local_dir=str(tmp), allow_patterns=[glob.escape(f) for f in lfs],
                          max_workers=4, force_download=True)
    return "git", size


def lfs_pointers(root):
    """Files that are still git-lfs pointer stubs, mapped to the size the real file will have."""
    out = {}
    for p in Path(root).rglob("*"):
        if p.is_file() and not p.is_symlink() and p.stat().st_size < 1024 and ".cache" not in p.parts:
            head = p.read_bytes()
            if head.startswith(b"version https://git-lfs.github.com/spec"):
                m = re.search(rb"^size (\d+)", head, re.M)
                out[p.relative_to(root).as_posix()] = int(m.group(1)) if m else 0
    return out


def fetch_url(url, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = str(dest) + ".partial"
    p = subprocess.run(["curl", "-sSL", "--fail", "--retry", "3", "-m", "3600",
                        "--proto", "=http,https", "--proto-redir", "=http,https",
                        "-C", "-", "-A", UA, "-o", tmp, "--", url],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"curl: {p.stderr.strip()[-200:]}")
    os.replace(tmp, dest)
    return {"status": "ok", "bytes": dest.stat().st_size, "files": 1}


def remote_views(a):
    """Runs on the mirror host. bench/<id>/{paper,code,data}/ hold relative symlinks into store/;
    bench/<id>/info.json is the registry entry plus the manifest record of each ref."""
    root = Path(a.root)
    reg = json.loads((root / "assets.json").read_text(encoding="utf-8"))
    latest = {}
    mf = root / "manifest.jsonl"
    for line in (mf.read_text(encoding="utf-8").splitlines() if mf.exists() else []):
        try:
            r = json.loads(line)
            latest[r["ref"]] = r
        except ValueError:
            pass
    root_resolved = root.resolve()
    store_root = (root_resolved / "store").resolve()
    bench = (root_resolved / "bench").resolve()
    rows = []
    for e in reg["assets"]:
        d = (bench / e["id"]).resolve()
        if not d.is_relative_to(bench) or d == bench:
            continue
        shutil.rmtree(d, ignore_errors=True)  # views are derived; rebuilding avoids stale links
        refs = {}
        for field in KINDS:
            for ref in e.get(field, []):
                rec = latest.get(ref, {"status": "pending"})
                refs[ref] = {k: rec.get(k) for k in ("status", "path", "bytes", "rev", "at", "error", "note") if rec.get(k)}
                raw_path = rec.get("path", "")
                target = (root_resolved / raw_path).resolve() if raw_path and not os.path.isabs(raw_path) else None
                if rec.get("status") == "ok" and target and target.is_relative_to(store_root) and target.exists():
                    link = d / field / os.path.basename(raw_path)
                    if split_ref(ref)[0] in ("github", "hf"):
                        link = d / field / split_ref(ref)[1].replace("/", "__")
                    link.parent.mkdir(parents=True, exist_ok=True)
                    if link.is_symlink():  # another views run got here first
                        link.unlink()
                    link.symlink_to(os.path.relpath(target, link.parent))
        d.mkdir(parents=True, exist_ok=True)
        (d / "info.json").write_text(json.dumps(dict(e, refs=refs), ensure_ascii=False, indent=1) + "\n",
                                     encoding="utf-8")
        ok = sum(1 for r in refs.values() if r["status"] == "ok")
        rows.append(f"| {e['id']} | {e['access']} | {ok}/{len(refs)} |")
    readme = ["# AutoBench Atlas mirror", "",
              f"Built by abk/mirror.py from assets.json; views rebuilt {now()}.", "",
              "- `store/paper/arxiv/<id>.pdf`, `store/code/github/<owner>/<repo>/` (shallow git checkout),",
              "  `store/data/hf/<owner>/<name>/` (snapshot at the revision in the manifest), `store/*/url/`.",
              "- `bench/<id>/` links into the store; `info.json` lists every ref with its fetch status.",
              "- `manifest.jsonl`: one line per fetch attempt; the last line for a ref is current.",
              "- Nothing here was executed when mirrored. Review code before running it.", "",
              "| benchmark | access | refs fetched |", "|---|---|---|", *rows]
    (root / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    print(f"views for {len(rows)} benchmarks")


# ---------------------------------------------------------------- local orchestration

def sync_tool(host, root):
    """Copy this script and the registry to the mirror host, so remote steps see the same links."""
    ssh(host, f"mkdir -p {shlex.quote(root)}/logs")
    for f in (Path(__file__), REPO / "assets.json"):
        p = subprocess.run(["rsync", "-a", "-s", "-e", "ssh -o BatchMode=yes", "--", str(f), f"{host}:{root}/{f.name}"],
                           capture_output=True, text=True)
        if p.returncode:
            die(f"rsync {f.name}: {p.stderr.strip()}", 1)


def cmd_fetch(a):
    reg = load_registry()
    host, root = mirror_cfg(reg)
    rows = select(reg, a.ids, a.kinds)
    sync_tool(host, root)
    if "data" in a.kinds and not a.hf_local:
        args = " ".join(shlex.quote(x) for x in a.ids)
        flags = f"--max-gb {a.max_gb}" + (" --force" if a.force else "") + (" --retry-deferred" if a.retry_deferred else "")
        log = f"logs/data-{time.strftime('%Y%m%d-%H%M%S')}.log"
        cmd = (f"cd {shlex.quote(root)} && .venv/bin/python mirror.py remote data --root {shlex.quote(root)} "
               f"{flags} {args} > {log} 2>&1; .venv/bin/python mirror.py remote views --root {shlex.quote(root)} >> {log} 2>&1")
        # tmux keeps long downloads alive if this machine disconnects.
        session = f"abk-data-{time.strftime('%H%M%S')}"
        ssh(host, f"tmux new-session -d -s {session} {shlex.quote(cmd)}")
        print(f"data: started tmux session {session} on {host}; log {root}/{log}", file=sys.stderr)
    if a.hf_local or any(via_local(ref) for ref, _, _ in rows):
        run_local(a, reg, rows)
        ssh(host, f"cd {shlex.quote(root)} && .venv/bin/python mirror.py remote views --root {shlex.quote(root)}")


def cmd_views(a):
    reg = load_registry()
    host, root = mirror_cfg(reg)
    sync_tool(host, root)
    print(ssh(host, f"cd {shlex.quote(root)} && .venv/bin/python mirror.py remote views --root {shlex.quote(root)}").stdout,
          end="")


def cmd_status(a):
    """Pull the manifest and write ../mirror.json: the current record of every ref, for abk."""
    reg = load_registry()
    host, root = mirror_cfg(reg)
    latest = remote_manifest(a, reg)
    refs = {ref: {k: r.get(k) for k in ("status", "bytes", "rev", "at", "error", "note") if r.get(k)}
            for ref, r in sorted(latest.items())}
    out = {"host": host, "root": root, "pulled": now(), "refs": refs}
    (REPO / "mirror.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    want = {r for e in reg["assets"] for f in KINDS for r in e.get(f, [])}
    by = {}
    for ref in want:
        s = refs.get(ref, {}).get("status", "pending")
        by.setdefault(s, []).append(ref)
    size = sum(r.get("bytes") or 0 for r in refs.values() if r.get("status") == "ok")
    print(f"mirror.json: {len(want)} refs; " + ", ".join(f"{k} {len(v)}" for k, v in sorted(by.items()))
          + f"; {gb(size)} stored")
    for s in ("failed", "deferred", "gated"):
        for ref in sorted(by.get(s, [])):
            print(f"  {s:<8} {ref}  {refs[ref].get('error', '')}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="mirror.py", description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build", help="validate ../assets.yaml into ../assets.json")
    for name in ("plan", "fetch", "check"):
        s = sub.add_parser(name)
        s.add_argument("ids", nargs="*", help="benchmark ids (default: all)")
        s.add_argument("--kind", default="paper,code,data", help="comma list of paper, code, data")
        s.add_argument("--max-gb", type=float, default=DEFAULT_MAX_GB, help="per data ref; 0 = no cap")
        s.add_argument("--code-max-gb", type=float, default=CODE_MAX_GB)
        s.add_argument("--force", action="store_true", help="fetch again even if the manifest says ok")
        s.add_argument("--retry-deferred", action="store_true", help="retry refs deferred by an earlier cap")
        s.add_argument("--check-remote", action="store_true", help="plan: show manifest status per ref")
        s.add_argument("--hf-local", action="store_true",
                       help="fetch: retry hf refs that failed on the mirror host from huggingface.co here, then push")
    sub.add_parser("views", help="rebuild bench/<id>/ views on the mirror host")
    sub.add_parser("status", help="pull the manifest into ../mirror.json")
    r = sub.add_parser("remote", help="runs on the mirror host")
    r.add_argument("what", choices=("data", "views"))
    r.add_argument("ids", nargs="*")
    r.add_argument("--root", required=True)
    r.add_argument("--max-gb", type=float, default=DEFAULT_MAX_GB)
    r.add_argument("--force", action="store_true")
    r.add_argument("--retry-deferred", action="store_true")
    a = p.parse_args(argv)
    if getattr(a, "kind", None):
        req = [k.strip() for k in a.kind.split(",") if k.strip()]
        bad = [k for k in req if k not in KINDS]
        if bad or not req:
            die(f"--kind must name some of {', '.join(KINDS)}" + (f" (unknown: {', '.join(bad)})" if bad else ""))
        a.kinds = tuple(k for k in KINDS if k in req)
    if a.cmd == "remote":
        (remote_data if a.what == "data" else remote_views)(a)
    else:
        {"build": cmd_build, "plan": cmd_plan, "fetch": cmd_fetch, "check": cmd_check, "views": cmd_views,
         "status": cmd_status}[a.cmd](a)


if __name__ == "__main__":
    main()
