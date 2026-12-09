"""Offline tests for abk/mirror.py: registry validation, store layout, routing and views.

Run: python3 -m unittest discover -s abk/tests
"""
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mirror  # noqa: E402

DATA = Path(__file__).resolve().parent / "data"


def build(yaml_text):
    """Run `mirror.py build` against a temp repo holding the frozen taxonomy; (exit code, stderr, assets.json)."""
    tmp = Path(tempfile.mkdtemp())
    try:
        shutil.copy(DATA / "taxonomy.json", tmp / "taxonomy.json")
        (tmp / "assets.yaml").write_text(yaml_text, encoding="utf-8")
        old, mirror.REPO = mirror.REPO, tmp
        err, out = StringIO(), StringIO()
        code = 0
        try:
            with redirect_stderr(err), redirect_stdout(out):
                mirror.cmd_build(None)
        except SystemExit as e:
            code = e.code
        finally:
            mirror.REPO = old
        result = json.loads((tmp / "assets.json").read_text(encoding="utf-8")) if (tmp / "assets.json").exists() else None
        return code, err.getvalue(), result
    finally:
        shutil.rmtree(tmp)


GOOD = """meta: {mirror: {host: h, root: /r}}
assets:
- id: osworld
  paper: [arxiv:2404.07972]
  code: [github:xlang-ai/OSWorld]
  data: [github:xlang-ai/OSWorld, hf:xlangai/osworld_v2_tasks]
  access: open
- id: swe-bench-verified
  data: [url:https://example.org/x.zip]
  access: open
"""


class Build(unittest.TestCase):
    def test_good_registry(self):
        code, err, out = build(GOOD)
        self.assertEqual(code, 0, err)
        self.assertEqual([e["id"] for e in out["assets"]], ["osworld", "swe-bench-verified"])  # archived ids allowed
        self.assertIn("agents-last-exam", out["missing"])
        self.assertEqual(out["meta"]["mirror"]["root"], "/r")

    def test_errors_are_reported_and_nothing_written(self):
        bad = GOOD.replace("arxiv:2404.07972", "arxiv:2404.07972v2").replace("access: open\n- id: swe",
                                                                               "access: maybe\n- id: swe")
        bad += "- id: no-such-bench\n  access: open\n- id: osworld\n  code: [hf:a/b]\n  access: open\n"
        code, err, out = build(bad)
        self.assertEqual(code, 1)
        self.assertIsNone(out)
        for needle in ("bad ref 'arxiv:2404.07972v2'", "access must be one of", "not a benchmark id",
                       "duplicate id", "code: bad ref 'hf:a/b'"):
            self.assertIn(needle, err)


class Layout(unittest.TestCase):
    def test_store_paths(self):
        self.assertEqual(mirror.store_path("arxiv:2404.07972", "paper"), "store/paper/arxiv/2404.07972.pdf")
        self.assertEqual(mirror.store_path("github:a/b", "data"), "store/code/github/a/b")  # one checkout
        self.assertEqual(mirror.store_path("hf:a/b", "data"), "store/data/hf/a/b")
        p = mirror.store_path("url:https://x.org/d/file.tar.gz?dl=1", "data")
        self.assertRegex(p, r"^store/data/url/[0-9a-f]{10}-file\.tar\.gz$")

    def test_routing(self):
        local = ["arxiv:1", "github:a/b", "url:https://github.com/a/b/releases/download/v1/x.zip",
                 "url:https://raw.githubusercontent.com/a/b/main/x.json",
                 "url:https://web.archive.org/web/2022/https://x.org/d.zip"]
        remote = ["hf:a/b", "url:https://zenodo.org/records/1/files/x.zip"]
        self.assertTrue(all(mirror.via_local(r) for r in local))
        self.assertFalse(any(mirror.via_local(r) for r in remote))

    def test_select_merges_github_code_and_data(self):
        reg = {"assets": [{"id": "x", "code": ["github:a/b"], "data": ["github:a/b", "hf:c/d"], "access": "open"},
                          {"id": "y", "data": ["hf:c/d"], "access": "open"}]}
        rows = {ref: (f, b) for ref, f, b in mirror.select(reg, [], mirror.KINDS)}
        self.assertEqual(rows["github:a/b"], ("code", ["x"]))
        self.assertEqual(rows["hf:c/d"], ("data", ["x", "y"]))

    def test_mirror_cfg_requires_explicit_target(self):
        saved = {k: os.environ.pop(k, None) for k in ("ABK_MIRROR_HOST", "ABK_MIRROR_ROOT")}
        try:
            err = StringIO()
            with redirect_stderr(err), self.assertRaises(SystemExit) as cm:
                mirror.mirror_cfg({})
            self.assertEqual(cm.exception.code, 1)
            self.assertIn("ABK_MIRROR_HOST", err.getvalue())
            self.assertEqual(mirror.mirror_cfg({"meta": {"mirror": {"host": "h", "root": "/r"}}}), ("h", "/r"))
            with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as cm:
                mirror.mirror_cfg({"meta": {"mirror": {"host": "-oProxyCommand=id", "root": "/r"}}})
            self.assertEqual(cm.exception.code, 1)
            os.environ["ABK_MIRROR_HOST"] = "env-host"
            os.environ["ABK_MIRROR_ROOT"] = "/env-root"
            self.assertEqual(mirror.mirror_cfg({}), ("env-host", "/env-root"))
        finally:
            for k, v in saved.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

    def test_traversal_refs_and_unknown_kind_rejected(self):
        for bad_ref in ("github:../escape", "github:a/..", "hf:a/-flag"):
            self.assertFalse(mirror.valid_ref(*mirror.split_ref(bad_ref)))
            with self.assertRaises(ValueError):
                mirror.store_path(bad_ref, "code")
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as cm:
            mirror.main(["plan", "--kind", "paper,typo"])
        self.assertEqual(cm.exception.code, 2)


class Lfs(unittest.TestCase):
    def test_pointer_stubs_and_their_sizes(self):
        root = Path(tempfile.mkdtemp())
        try:
            ptr = "version https://git-lfs.github.com/spec/v1\noid sha256:%s\nsize 123456789\n" % ("0" * 64)
            (root / "d [1]").mkdir()
            (root / "d [1]/big.bin").write_text(ptr, encoding="utf-8")
            (root / "small.txt").write_text("version 2\n", encoding="utf-8")  # not a pointer
            (root / ".cache").mkdir()
            (root / ".cache/x.lock").write_text(ptr, encoding="utf-8")  # hf_hub bookkeeping is ignored
            self.assertEqual(mirror.lfs_pointers(root), {"d [1]/big.bin": 123456789})
        finally:
            shutil.rmtree(root)


class Views(unittest.TestCase):
    def test_views_link_only_fetched_refs(self):
        root = Path(tempfile.mkdtemp())
        try:
            reg = {"assets": [{"id": "osworld", "paper": ["arxiv:2404.07972"], "code": ["github:a/b"],
                               "data": ["github:a/b", "hf:c/d", "url:https://x.org/escape"], "access": "open"}]}
            (root / "assets.json").write_text(json.dumps(reg), encoding="utf-8")
            outside = root / "outside.txt"
            outside.write_text("secret", encoding="utf-8")
            pdf = root / "store/paper/arxiv/2404.07972.pdf"
            pdf.parent.mkdir(parents=True)
            pdf.write_bytes(b"%PDF-1.4")
            (root / "store/code/github/a/b").mkdir(parents=True)
            recs = [{"ref": "arxiv:2404.07972", "status": "failed", "path": str(pdf.relative_to(root))},
                    {"ref": "arxiv:2404.07972", "status": "ok", "path": str(pdf.relative_to(root)), "bytes": 8},
                    {"ref": "github:a/b", "status": "ok", "path": "store/code/github/a/b"},
                    {"ref": "hf:c/d", "status": "deferred", "path": "store/data/hf/c/d", "error": "too big"},
                    {"ref": "url:https://x.org/escape", "status": "ok", "path": "outside.txt"}]
            (root / "manifest.jsonl").write_text("".join(json.dumps(r) + "\n" for r in recs) + '{"cut', encoding="utf-8")
            with redirect_stdout(StringIO()):
                mirror.remote_views(SimpleNamespace(root=str(root)))
            v = root / "bench/osworld"
            self.assertEqual((v / "paper/2404.07972.pdf").read_bytes(), b"%PDF-1.4")  # last record wins
            self.assertTrue(os.path.islink(v / "code/a__b") and os.path.islink(v / "data/a__b"))
            self.assertFalse((v / "data/c__d").exists())
            self.assertFalse((v / "data/outside.txt").exists())  # path outside store/ must never be linked
            self.assertFalse(os.path.isabs(os.readlink(v / "code/a__b")))  # tree can move
            info = json.loads((v / "info.json").read_text(encoding="utf-8"))
            self.assertEqual(info["refs"]["hf:c/d"]["status"], "deferred")
            self.assertIn("| osworld | open | 3/4 |", (root / "README.md").read_text(encoding="utf-8"))
        finally:
            shutil.rmtree(root)


if __name__ == "__main__":
    unittest.main()
