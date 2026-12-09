---
name: abk
description: Queries the AutoBench Atlas knowledge base of LLM benchmarks (status, which late-2026 flagship launch tables cite them, what replaced retired ones) and of the data pipelines (environments, trajectories, RL task sets, generators) that can produce training data for them. Use when choosing evals, finding open training data or environments for a benchmark, or finding benchmarks that still lack pipelines.
---

# abk

Read-only CLI over 189 benchmarks, 547 data pipelines and 589 pipeline→benchmark edges. Every output prints `as_of` (the data date). Run `abk` with no arguments for a one-screen overview with all value vocabularies.

Run it as `abk ...` if it is on PATH, otherwise as `python3 <folder of this file>/abk.py ...`. The `next:` hints repeat whichever form you used, so they run as-is. To shorten repeated calls, define a function, `abk() { python3 <folder of this file>/abk.py "$@"; }`; do not store the command in a variable (`A="python3 …"; $A show x` fails in zsh).

## Pick the command by task

| Task | Command |
|---|---|
| Card for ids: benchmark, pipeline, archived entry, domain, subdomain or launch-table source. Several ids per call. | `abk show osworld swe-bench-verified mai-gym` |
| Pipelines that can produce data for a benchmark | `abk pipes osworld --open full --verifier exec,state` |
| Pipelines that serve two benchmarks (rows end with `→ <which>`) | `abk pipes lvbench videomme` |
| Benchmarks with no pipeline | `abk gaps --status frontier --min-cited 2` |
| Benchmarks with no *usable* pipeline | `abk gaps agents --open full,data` |
| Search by words (ids, names, aliases; weakly descriptions and subdomain names) | `abk find "computer use" --kind pipe --since 2026-07` |
| Filter without words | `abk find --domain coding --status frontier` |
| Benchmarks whose paper, code and data are all public | `abk find --access open --status frontier` |
| Browse the tree with counts | `abk tree`, `abk tree work`, `abk tree agents.computer` |
| Judge-KB IR: works with benchmark audits / evaluations | `abk judge --bench-eval third_party_audit,meta_benchmark` |
| Judge-KB IR: audits & defenses for one benchmark | `abk judge --bench terminal-bench --detail` |
| Judge-KB IR: filter by anti-cheating / grading focus | `abk judge --focus reward_hacking --target env_state` |
| Builder-KB IR: filter by construction paradigm / runtime | `abk builder --runtime harbor --detail` |
| Benchmarks with no audit in `kb_ir.json` yet | `abk gaps --unaudited --status frontier --min-cited 3` |

## Vocabulary

- status: `frontier` (in a late-2026 flagship launch table, still discriminating), `candidate` (new since 2025-12, watched), `active` (maintained, not in launch tables), `saturated`. Archived entries are retired, with a successor.
- cited_by: launch tables `anthropic openai google xai minimax kimi deepseek glm qwen`; cards show `5/9`.
- artifact: `env` executable environment, `traj` trajectories/SFT, `rl` verifiable task set, `eval` eval set, `gen` procedural generator, `tool` framework/format.
- source: `mined synth evolved reverse human procedural`. verifier: `exec state formal match sim rubric human pref`.
- open: `full` data+code, `data`, `code`, `gated`, `paper` (paper only). This is a pipeline facet.
- access (benchmarks, from `assets.yaml`): `open` paper+code+data public, `partial`, `gated`, `private`, `none` (no entry yet).
- `bench_eval` (Judge-KB IR, from `kb_ir.yaml`): `third_party_audit`, `source_code_audit`, `meta_benchmark`, `self_audit`, `none` (or `any` = all except `none`).
- Judge-KB facets: `mechanism`, `target` (`grading_target`), `focus` (`audit_focus`), `rigor`. Builder-KB facets: `paradigm`, `anti_sat`, `runtime`.

## Reading the output

- Line 1 is the title: the entity (`id  name  [kind · status · subdomain]`) or the query echo, match count and sort order, then `as_of`.
- Benchmark rows: `id  status  cited/9  subdomain  name`. Pipeline rows: `id  date  artifact/source/verifier/open  name`.
- Lines starting `! ` are warnings. `… N more: <cmd>` is the next page. `next:` lists commands that run as-is.
- Benchmark cards have `assets [access]: paper arxiv:… · code github:… · data hf:…` and, when the lab mirror has been synced, `mirror: <host>:<path>/bench/<id>` with how many of those links are stored there. Data marked `deferred` (too large) or `gated` was not downloaded.
- `--json` returns `{schema, as_of, cmd, total, shown, offset, truncated, next, warnings, data}`; use it only when piping to code.
- Exit codes: 0 ok (empty results too), 2 bad flag or value (the error lists allowed values), 3 unknown id (the error lists the closest ids), 1 data files not found.

## Habits that save calls

- Put several ids in one `show`; ids also resolve from names (`"SWE-bench Pro"`, `OSWorld`).
- Filter in the command instead of reading long lists. Comma means OR within a flag; flags combine with AND. Benchmark filters (`--status --cited-by --min-cited --access`) and pipeline filters (`--artifact --source --verifier --open --since`) imply the kind.
- `pipes` prints how many rows each filter removed (`without --verifier: 8`), so you can relax exactly one.
- Add `--limit 0` when you need the whole set; output is still capped near 2,000 tokens and ends with a `more:` command if cut.
- `--detail` adds descriptions to list rows and scale, gate, knob and evidence to cards.

## Trust and limits

- 0 pipelines means none found so far, not none exists: there is no search ledger yet.
- `mirrors` edges are curated per pipeline; no edge cites a source yet (cards say `0/N edges cite a source`). Treat them as leads to verify.
- `! caveat` and `! open question (kb_align)` lines on cards are known doubts about that entry; pass them on.
- `--since YYYY-MM` excludes pipelines dated only by year in that year and names them in a warning.
- `cited_by` records presence in a launch table, not scores, versions or harnesses; vendor scores are not comparable.
- Descriptions (`desc`, caveats) are in Chinese.

## Do not

- Do not edit `taxonomy.yaml`, `pipelines.yaml` or the generated JSON/HTML/MD files. To add or fix an entry, tell the user what to change and why, with a source link.
