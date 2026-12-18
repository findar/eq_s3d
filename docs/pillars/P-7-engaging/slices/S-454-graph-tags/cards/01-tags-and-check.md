# 1 — Tag names, the check at rewrite, the spread bands

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-454-Req-1](../requirements.md#s-454-req-1), [S-454-Req-3](../requirements.md#s-454-req-3). Add `swim`, `hidden`, `breach` and `way_in` to the edge tags (`graph.TAGS`), let a rule's `edges` carry them, have the loader refuse one where the design's table says it can't go (`swim` only on a vertical edge, `breach` only across a District boundary, `way_in` only off the entrance), and refuse at rewrite a rule whose result leaves the deep end, or a room a lock needs, reachable only through a `swim` or `hidden` edge, there and back. No shipped rule uses them yet, so no build changes. Measure today's rate of each (water columns per stair, hidden walls per zone, breaches per boundary edge, each entryway shape) per theme over seeds 1-40 with the survey script, and write the bands the later tasks hold into `tests/test_graph_tags.py` (skipped per tag until its task lands).

## Done when
- [x] `python -m pytest tests/test_graph_tags.py -q`: the loader refusals, and a hand-made rule whose `hidden` tag would cut the only way to the deep end refused at rewrite.
- [x] `python scripts/record_rooms.py --check` and `python scripts/record_worlds.py --check` unchanged; the topology goldens unchanged.
- [x] The survey's per-theme rates in the commit body and the bands in the test.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
✔ daafe689 · quick 5997 passed; gate and full ✔ batch `5f1c2d9b` + re-pins `f5038d3e`: every failure is origin's 6446e2dd ([P-5-398](../../../../P-5-look-and-feel/OPEN.md#p-5-398))
