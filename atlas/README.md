# AutoBench Atlas

**English** | [中文](./README.zh.md)

A machine-readable atlas of LLM and agent benchmarks and of the data pipelines that can produce data for them, with a read-only CLI (`abk`) that agents can call, and a registry of each benchmark's paper, code and data. Where `builder-kb/` and `judge-kb/` hold deep notes on selected works, this directory answers the wide questions: which benchmarks still matter, which pipelines already target them, and where the gaps are.

Snapshot of 2026-12-08:

| Part | Content |
|---|---|
| Benchmark tree | 189 live benchmarks in 13 domains and 49 subdomains, plus 20 archived ones with their successors. Each has a status (frontier, candidate, active, saturated) and the late-2026 flagship launch tables (9 labs) that cite it. |
| Pipeline tree | 547 data pipelines, each with four facets (artifact, source, verifier, openness), linked to the benchmarks they produce data for by 589 `mirrors` edges. 56 benchmarks have no pipeline yet, 24 of them frontier. |
| Asset registry | 209 entries and 597 links to papers (arXiv), code (GitHub) and data (Hugging Face, direct URLs). Every link was checked against its source API. |
| KB Intermediate Representation (`kb_ir.yaml`) | Structured Judge-KB (63) & Builder-KB (63) IR covering 64 deep-reading works, with explicit `bench_eval` audit tagging (50 works; 50/189 live benchmarks audited, 23/137 frontier) and `bench → audits` reverse index. |

## Quick start

`abk` needs only Python 3.9+ and the standard library.

```bash
python3 atlas/abk/abk.py
python3 atlas/abk/abk.py show osworld swe-bench-verified
python3 atlas/abk/abk.py pipes osworld --open full --verifier exec,state
python3 atlas/abk/abk.py gaps --status frontier --min-cited 2
python3 atlas/abk/abk.py find "computer use" --kind pipe --since 2026-07
python3 atlas/abk/abk.py find --access open --status frontier
python3 atlas/abk/abk.py judge --bench-eval third_party_audit,meta_benchmark
python3 atlas/abk/abk.py builder --runtime harbor
python3 atlas/abk/abk.py gaps --unaudited --status frontier --min-cited 3
```

Running `abk` with no command prints an overview with every command and facet value. Every output starts with a title line that carries `as_of` and ends with `next:` commands that run as they are. Add `--json` for structured output. The agent-facing reference is [`abk/SKILL.md`](./abk/SKILL.md).

## Layout

| Path | What it is |
|---|---|
| `taxonomy.yaml`, `pipelines.yaml`, `kb_ir.yaml` | Sources of truth for the two trees and the Judge/Builder KB intermediate representation (hand-edited) |
| `build.py` | Validates all YAML files (including 1:1 sync with `judge-kb/notes/` & `builder-kb/notes/`) and renders `taxonomy.json`, `pipelines.json`, `kb_ir.json`, [`TREE.md`](./TREE.md), [`PIPELINES.md`](./PIPELINES.md), [`KB_IR.md`](./KB_IR.md), `tree.html`, `pipelines.html`, `canvas.html` and `tree.svg` |
| `assets.yaml` | Paper, code and data links per benchmark; `python3 atlas/abk/mirror.py build` validates it into `assets.json` |
| `abk/abk.py` | The read-only CLI |
| `abk/mirror.py` | Downloads the registered papers, code and data to a lab server and keeps a manifest |
| `abk/DESIGN.md` | Design, critique, evaluation plan and pilot results (Chinese) |
| `abk/tests/`, `abk/eval/` | Golden-output tests (`python3 -m unittest discover -s atlas/abk/tests`) and the E1 agent evaluation |
| [`eval.md`](./eval.md) | Draft metrics for benchmark quality (Chinese) |
| [`kb_align/ALIGNMENT.md`](./kb_align/ALIGNMENT.md) | How the works in `builder-kb/` and `judge-kb/` map onto this atlas |
| `reports/`, `research_notes/` | Survey notes behind `pipelines.yaml` (Chinese) |

Edit the YAML files, then run `python3 atlas/build.py` (needs PyYAML) from the repository root; the other files are generated.

## Status and limits

- `abk` is read-only. Changes go through the YAML files.
- The `mirrors` edges do not record provenance yet; `abk` prints this as "0/N edges cite a source".
- In the E1 pilot, agents using `abk` were as accurate as agents reading the JSON with Python, but used 88% of their tokens (58% after fixed overhead), short of the pre-registered 50% gate. See `abk/DESIGN.md` §11.
- The lab mirror (`abk/mirror.py`) is a work in progress. Datasets over 20 GB and gated datasets are not downloaded until someone approves them.
