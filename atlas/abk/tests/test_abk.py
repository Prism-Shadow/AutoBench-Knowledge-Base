"""Tests for abk on a frozen copy of the data (tests/data/).

  python3 -m unittest discover -s abk/tests            # run
  ABK_UPDATE_GOLDEN=1 python3 -m unittest discover -s abk/tests   # rewrite golden/*.txt after an
                                                                  # intended output change; review the diff
"""
import io
import json
import os
import re
import shlex
import sys
import unittest
from collections import defaultdict
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
GOLDEN = HERE / "golden"
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "eval"))
# ABK_DATA rather than --data, so paging commands echoed into golden files carry no machine path.
os.environ.update(ABK_PROG="abk", ABK_TODAY="2026-12-08", ABK_DATA=str(DATA))
os.environ.pop("ABK_NO_HINTS", None)

import abk  # noqa: E402
import e1  # noqa: E402


def run(*args):
    """abk in-process against the frozen data: (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        try:
            code = abk.main(list(args))
        except SystemExit as e:  # argparse usage errors and --help exit through SystemExit
            code = e.code
    return code, out.getvalue(), err.getvalue()


# name -> (argv, expected exit code). Covers every command, both output modes and the error paths.
CASES = {
    "overview": ([], 0),
    "show_osworld": (["show", "osworld"], 0),
    "show_gap_bench": (["show", "agents-last-exam"], 0),
    "show_archived_bench": (["show", "swe-bench-verified"], 0),
    "show_archived_pipe": (["show", "openmathreasoning"], 0),
    "show_pipe": (["show", "mai-gym"], 0),
    "show_pipe_detail": (["show", "mai-gym", "--detail"], 0),
    "show_pipe_no_edges": (["show", "metabench-irt"], 0),
    "show_multi": (["show", "osworld", "hle", "harbor"], 0),
    "show_by_name": (["show", "SWE-bench Pro"], 0),
    "show_ambiguous_name": (["show", "Humanity's Last Exam (HLE)"], 0),
    "show_node_sub": (["show", "work.data"], 0),
    "show_node_domain": (["show", "longctx"], 0),
    "show_source": (["show", "anthropic"], 0),
    "show_unknown": (["show", "osworld-v"], 3),
    "show_partial_unknown": (["show", "osworld", "nope-nope"], 3),
    "pipes_filtered": (["pipes", "osworld", "--open", "full", "--verifier", "exec,state"], 0),
    "pipes_default": (["pipes", "osworld"], 0),
    "pipes_since": (["pipes", "osworld", "--since", "2026-07", "--sort", "date"], 0),
    "pipes_multi": (["pipes", "lvbench", "videomme"], 0),
    "pipes_archived": (["pipes", "swe-bench-verified", "--limit", "5"], 0),
    "pipes_gap": (["pipes", "agents-last-exam"], 0),
    "pipes_empty_filter": (["pipes", "osworld", "--artifact", "gen"], 0),
    "pipes_bad_value": (["pipes", "osworld", "--verifier", "execution"], 2),
    "pipes_on_pipeline": (["pipes", "mai-gym"], 3),
    "gaps": (["gaps"], 0),
    "gaps_frontier_cited": (["gaps", "--status", "frontier", "--min-cited", "2"], 0),
    "gaps_domain_open": (["gaps", "agents", "--open", "full"], 0),
    "gaps_orphans": (["gaps", "--orphans", "--limit", "5"], 0),
    "gaps_unknown_node": (["gaps", "nowhere"], 3),
    "gaps_domain_flag": (["gaps", "--domain", "multimodal", "--status", "frontier"], 0),  # agents guessed this form
    "find_subdomain_alias": (["find", "--subdomain", "coding.web", "--kind", "pipe", "--artifact", "env"], 0),
    "find_text": (["find", "tau bench"], 0),
    "find_filter": (["find", "--domain", "coding", "--status", "frontier"], 0),
    "find_pipe_since": (["find", "computer use", "--kind", "pipe", "--since", "2026-07", "--open", "full"], 0),
    "find_cjk": (["find", "金融", "--limit", "5"], 0),
    "find_archived": (["find", "swe verified"], 0),
    "find_none": (["find", "zzzqqq"], 0),
    "find_detail": (["find", "harbor", "--kind", "pipe", "--detail"], 0),
    "find_conflict": (["find", "--status", "frontier", "--open", "full"], 2),
    "find_bad_since": (["find", "--since", "2026-13"], 2),
    "tree": (["tree"], 0),
    "tree_domain": (["tree", "work"], 0),
    "tree_sub_short": (["tree", "computer"], 0),
    "json_pipes": (["pipes", "osworld", "--json", "--limit", "2"], 0),
    "json_show": (["show", "osworld", "--json"], 0),
    "json_error": (["show", "zzz", "--json"], 3),
    "budget": (["gaps", "--budget", "300"], 0),
    "bad_command": (["shwo", "x"], 2),
    # assets.json (frozen copy) and mirror.json (hand-made fixture covering ok / deferred / gated / failed)
    "show_assets_mixed": (["show", "videomme"], 0),
    "show_assets_none_fetched": (["show", "gpqa-diamond"], 0),
    "find_access": (["find", "--access", "private", "--status", "frontier", "--limit", "5"], 0),
    "gaps_access": (["gaps", "--access", "open", "--limit", "5"], 0),
    "find_bad_access": (["find", "--access", "opn"], 2),
    "json_show_assets": (["show", "videomme", "--json"], 0),
}


class Golden(unittest.TestCase):
    def test_golden(self):
        update = os.environ.get("ABK_UPDATE_GOLDEN") == "1"
        GOLDEN.mkdir(exist_ok=True)
        for name, (argv, want) in CASES.items():
            with self.subTest(name):
                code, out, err = run(*argv)
                self.assertEqual(code, want, f"exit code for {argv}\n{out}{err}")
                got = f"$ abk {shlex.join(argv)}\n# exit {code}\n{out}" + (f"# stderr\n{err}" if err else "")
                path = GOLDEN / f"{name}.txt"
                if update or not path.exists():
                    path.write_text(got, encoding="utf-8")
                self.assertEqual(got, path.read_text(encoding="utf-8"), f"golden/{name}.txt differs")


class Contracts(unittest.TestCase):
    def ok_cases(self):
        return [(n, a) for n, (a, want) in CASES.items() if want == 0 and "--json" not in a]

    def test_title_has_as_of(self):
        for name, argv in self.ok_cases():
            with self.subTest(name):
                out = run(*argv)[1]
                self.assertIn("as_of 2026-12-08", out.splitlines()[0])

    def test_default_budget(self):
        for name, argv in self.ok_cases():
            with self.subTest(name):
                out = run(*argv)[1]
                self.assertLessEqual(abk.est_tokens(out), abk.DEFAULT_BUDGET + 40, name)

    def test_budget_flag_is_respected(self):
        for budget in (150, 300, 800):
            for argv in (["gaps"], ["find", "--kind", "pipe", "--limit", "0"], ["tree"], ["pipes", "tau-bench"]):
                with self.subTest(budget=budget, argv=argv):
                    full = run(*argv, "--budget", "0")[1]
                    out = run(*argv, "--budget", str(budget))[1]
                    if abk.est_tokens(full) <= budget:  # nothing to cut: identical apart from the flag echo
                        self.assertEqual(re.sub(r"--budget \d+", "", out), re.sub(r"--budget \d+", "", full))
                        continue
                    self.assertIn("more: abk", out)
                    rows = [ln for ln in out.splitlines() if ln.startswith("  ") and not ln.startswith("  …")]
                    if len(rows) > 2:  # one item always survives; beyond that the cap holds
                        self.assertLessEqual(abk.est_tokens(out), budget)

    def test_next_hints_run_as_is(self):
        """DESIGN.md 5.1: every `next:` command and every '… N more:' command must run unchanged."""
        seen = set()
        for name, argv in self.ok_cases():
            out = run(*argv)[1]
            cmds = []
            for line in out.splitlines():
                if line.startswith("next: "):
                    cmds += line[len("next: "):].split(" | ")
                m = re.search(r"… \d+ more: (abk .*)$", line)
                if m:
                    cmds.append(m.group(1))
                m = re.search(r": (abk (?:gaps|find|pipes) [^|]*)$", line)
                if m and "more:" not in line:
                    cmds.append(m.group(1))
            for cmd in cmds:
                if cmd in seen:
                    continue
                seen.add(cmd)
                with self.subTest(source=name, cmd=cmd):
                    parts = shlex.split(cmd)
                    self.assertEqual(parts[0], "abk")
                    code, hout, herr = run(*parts[1:])
                    self.assertEqual(code, 0, f"{cmd}\n{herr}")
                    self.assertTrue(hout.strip())
        self.assertGreater(len(seen), 40)

    def test_json_envelope(self):
        keys = {"schema", "as_of", "cmd", "data", "total", "shown", "offset", "truncated", "next", "warnings"}
        for argv in (["show", "osworld"], ["pipes", "osworld"], ["gaps"], ["find", "harbor"], ["tree"], ["tree", "work"],
                     []):
            with self.subTest(argv=argv):
                code, out, _ = run(*argv, "--json")
                env = json.loads(out)
                self.assertEqual(set(env), keys)
                self.assertEqual(env["schema"], abk.SCHEMA)
                if isinstance(env["data"], list):
                    self.assertEqual(env["shown"], len(env["data"]))

    def test_json_paging_is_lossless(self):
        ids = []
        offset = 0
        while True:
            env = json.loads(run("pipes", "tau-bench", "--json", "--limit", "7", "--offset", str(offset))[1])
            ids += [d["id"] for d in env["data"]]
            if not env["truncated"]:
                break
            offset += env["shown"]
        full = json.loads(run("pipes", "tau-bench", "--json", "--limit", "0", "--budget", "0")[1])
        self.assertEqual(ids, [d["id"] for d in full["data"]])
        self.assertEqual(len(ids), full["total"])

    def test_errors_go_to_stderr(self):
        for argv in (["show", "osworld-v"], ["pipes", "osworld", "--open", "nope"], ["tree", "nowhere"]):
            with self.subTest(argv=argv):
                code, out, err = run(*argv)
                self.assertNotEqual(code, 0)
                self.assertEqual(out, "")
                self.assertTrue(err.startswith("error: "))

    def test_archived_retired_subdomain_hints(self):
        """Archived entries from retired subdomains (e.g. language.basic) must not crash or emit dead hints."""
        for argv in (["pipes", "drop"], ["show", "hellaswag-pro"]):
            with self.subTest(argv=argv):
                code, out, err = run(*argv, "--json")
                self.assertEqual(code, 0, err)
                env = json.loads(out)
                for cmd in env["next"]:
                    parts = shlex.split(cmd)
                    self.assertEqual(parts[0], "abk")
                    hcode, hout, herr = run(*parts[1:])
                    self.assertEqual(hcode, 0, f"{cmd}\n{herr}")
                    self.assertTrue(hout.strip())

    def test_unknown_id_suggestions(self):
        err = run("show", "osworld-v")[2]
        self.assertIn("did you mean: osworld", err)
        err = run("pipes", "osworld", "--verifier", "execution")[2]
        self.assertIn("exec, state, formal, match, sim, rubric, human, pref", err)
        self.assertIn("did you mean exec?", err)

    def test_resolution(self):
        for token, want in (("OSWorld", "osworld"), ("SWE-bench Pro", "swe-bench-pro"), ("Tau-Bench", "tau-bench"),
                            ("swe bench pro", "swe-bench-pro"), ("WebDev Arena", "code-arena-webdev")):
            with self.subTest(token=token):
                matches, _ = abk.KB(DATA).resolve(token)
                self.assertEqual([m["id"] for m in matches], [want])
        matches, how = abk.KB(DATA).resolve("Humanity's Last Exam (HLE)")
        self.assertEqual(([m["id"] for m in matches], how), (["hle", "hle-construction"], "name"))

    def test_no_hints_ablation(self):
        os.environ["ABK_NO_HINTS"] = "1"
        try:
            out = run("pipes", "osworld")[1]
        finally:
            del os.environ["ABK_NO_HINTS"]
        self.assertNotIn("\nnext:", out)
        self.assertNotIn("\n! ", out)
        self.assertIn("more: abk", out)  # paging is part of the data, not a hint

    def test_stale_data_warning(self):
        os.environ["ABK_TODAY"] = "2027-03-01"
        try:
            out = run("show", "osworld")[1]
        finally:
            os.environ["ABK_TODAY"] = "2026-12-08"
        self.assertIn("! data as_of 2026-12-08 is 83 days old", out)

    def test_year_only_dates_are_reported(self):
        out = run("pipes", "swe-bench-pro", "--since", "2026-07", "--limit", "0")[1]
        self.assertIn("dated only by year 2026 were excluded", out)
        self.assertIn("swe-gen", out.split("excluded")[1])

    def test_filters_imply_kind(self):
        out = run("find", "--artifact", "env", "--limit", "3")[1]
        self.assertTrue(all("/" in ln for ln in out.splitlines()[1:4]))  # pipeline rows carry facet4
        code, _, err = run("find", "--kind", "bench", "--open", "full")
        self.assertEqual(code, 2)


class DataIndependent(unittest.TestCase):
    """abk's index against counts computed straight from the raw JSON (and DESIGN.md's figures)."""

    def setUp(self):
        self.kb, self.raw = abk.KB(DATA), e1.Raw(DATA)

    def test_counts_match_design(self):
        kb = self.kb
        self.assertEqual((len(kb.bench), len(kb.pipe)), (189, 547))
        self.assertEqual(sum(len(x["edges"]) for x in kb.pipe.values()), 589)
        self.assertEqual(sum(len(x["aedges"]) for x in kb.pipe.values()), 99)
        self.assertEqual(sum(1 for b in kb.bench if not kb.users.get(b)), 56)
        self.assertEqual(sum(1 for x in kb.pipe.values() if not x["edges"] and x["aedges"]), 32)
        top = sorted(((len(v), k) for k, v in kb.users.items()), reverse=True)[:5]
        self.assertEqual({k: n for n, k in top},
                         {"tau-bench": 35, "bfcl": 35, "osworld": 31, "swe-bench-pro": 29, "browsecomp": 22})

    def test_reverse_index(self):
        for b in self.raw.bench:
            self.assertEqual(set(self.kb.users.get(b, [])), self.raw.mirrors_of(b), b)
        for a in self.raw.archive:
            self.assertEqual(set(self.kb.ausers.get(a, [])), self.raw.amirrors_of(a), a)

    def test_alignment_reader_matches_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML not installed")
        doc = yaml.safe_load((DATA / "kb_align" / "alignment.yaml").read_text(encoding="utf-8"))
        want = defaultdict(list)
        for w in doc["works"]:
            if w.get("check"):
                for ref in ([w["landed"]] if w.get("landed") else []) + (w.get("ours") or []):
                    want[ref.split(":", 1)[1]].append(w["check"])
        self.assertEqual(dict(self.kb.checks), dict(want))
        self.assertGreater(len(want), 5)


class E1(unittest.TestCase):
    def test_dev_questions_reachable_in_three_calls(self):
        """M1 acceptance: every E1 dev question is answerable within 3 abk calls."""
        qs = [q for q in e1.build(e1.Raw(DATA)) if q["split"] == "dev"]
        self.assertEqual(len(qs), 20)
        out = io.StringIO()
        with redirect_stdout(out):
            bad = e1.check(qs)
        self.assertEqual(bad, 0, out.getvalue())

    def test_grader(self):
        qs = [{"qid": "q", "type": "gap", "gold": ["a", "b"]}]
        rep = e1.grade(qs, [{"qid": "q", "answer": ["a", "zz"], "condition": "C"}], known={"a", "b"})
        self.assertEqual(rep[0]["f1"], 0.5)
        self.assertEqual(rep[0]["halluc_id_rate"], 0.5)


class KbIr(unittest.TestCase):
    LIVE = HERE.parent.parent

    def run_live(self, *args):
        return run(*args, "--data", str(self.LIVE))

    def test_judge_filters_and_json(self):
        code, out, err = self.run_live("judge", "--bench-eval", "third_party_audit,meta_benchmark", "--budget", "0", "--json")
        self.assertEqual(code, 0, err)
        env = json.loads(out)
        ids = {x["id"] for x in env["data"]}
        self.assertIn("benchmarks-last-exam", ids)
        self.assertIn("envaudit", ids)
        self.assertIn("verifierbench", ids)
        self.assertEqual(env["total"], 9)

        # Convenience alias 'any' excludes bench_eval == 'none'
        code, out, err = self.run_live("judge", "--bench-eval", "any", "--limit", "0", "--budget", "0", "--json")
        self.assertEqual(code, 0, err)
        env_any = json.loads(out)
        self.assertEqual(env_any["total"], 50)
        self.assertEqual(env_any["shown"], 50)
        self.assertTrue(all(x["judge"]["bench_eval"] != "none" for x in env_any["data"]))

        # Invalid facet value -> exit 2
        code, _, err = self.run_live("judge", "--bench-eval", "bogus")
        self.assertEqual(code, 2)
        self.assertIn("invalid --bench-eval", err)

    def test_judge_by_bench_and_show_audits(self):
        code, out, err = self.run_live("judge", "--bench", "terminal-bench", "--detail", "--json")
        self.assertEqual(code, 0, err)
        env = json.loads(out)
        ids = {x["id"] for x in env["data"]}
        self.assertTrue({"benchmarks-last-exam", "envaudit", "verifierbench"}.issubset(ids))

        code, out, err = self.run_live("show", "terminal-bench", "--json")
        self.assertEqual(code, 0, err)
        card = json.loads(out)["data"][0]
        self.assertGreaterEqual(len(card.get("audits") or []), 3)

    def test_builder_filters(self):
        code, out, err = self.run_live("builder", "--runtime", "harbor", "--detail", "--json")
        self.assertEqual(code, 0, err)
        env = json.loads(out)
        ids = {x["id"] for x in env["data"]}
        self.assertIn("coworkenv", ids)
        self.assertIn("frontiercowork", ids)
        self.assertIn("recipe-runtime-env-synthesis", ids)

    def test_gaps_unaudited(self):
        code, out, err = self.run_live("gaps", "--unaudited", "--status", "frontier", "--limit", "5", "--json")
        self.assertEqual(code, 0, err)
        env = json.loads(out)
        self.assertGreater(env["total"], 100)
        self.assertTrue(all(x.get("audited") is False for x in env["data"]))

    def test_kb_ir_in_sync_with_notes(self):
        ir = json.loads((self.LIVE / "kb_ir.json").read_text(encoding="utf-8"))
        repo = self.LIVE.parent
        j_disk = {p.stem for p in (repo / "judge-kb" / "notes").glob("*.md")
                  if p.name != "README.md" and not p.name.endswith(".zh.md")}
        b_disk = {p.stem for p in (repo / "builder-kb" / "notes").glob("*.md")
                  if p.name != "README.md" and not p.name.endswith(".zh.md")}
        j_ir = {w["id"] for w in ir["works"] if "judge" in w}
        b_ir = {w["id"] for w in ir["works"] if "builder" in w}
        self.assertEqual(j_ir, j_disk)
        self.assertEqual(b_ir, b_disk)


if __name__ == "__main__":
    unittest.main()
