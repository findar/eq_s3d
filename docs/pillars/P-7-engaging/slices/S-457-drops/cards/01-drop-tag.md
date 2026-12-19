# 1 — The `drop` tag in the rule sets

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-457-Req-1](../requirements.md#s-457-req-1). Add `drop` to the edge tags (`TAGS`), allowed in `tags` and `chance` on any edge but a `threshold`, `swim` or `bridge` one; the loader refuses it elsewhere ([design](../design.md#the-drop-tag)). Carry it to the layout with the other layer tags (`layout_engine` `edge_tags`). Give the shipped base sets and layers `drop` chances, and document the tag in `docs/TOPOLOGY_RULES.md` and `rules/topology/README.md`. The build doesn't use the tag yet (task 2), so no build changes: set the chances by the tagged share of links in a dry run, a little over 0.1, since task 2's fit refusals will take some back (task 2 retunes them).

## Done when
- [x] `python scripts/topology_rules.py check` clean.
- [x] `python -m pytest tests/test_topology_rules.py tests/test_theme_grammars.py -q` green, with a test that the loader refuses `drop` on a threshold edge and that the grown graph carries it.
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). A `chance` draws off the grow's own stream: the graph grows the same with or without the tag, so no golden should move. If one does, find out why before re-recording.
- Another agent may be reshaping `rules/`: fetch origin before starting and follow the format there.

## Result
✔ 39887896 · 120 passed, 1 skipped; quick ✔ 6062 passed; gate b079b678 ✔; full 7e57dead ✔ (fixes in agent/s457fix; the 45 left are the doorway-frames and wing-layers commits')
