# 3 — `hidden`: from rules

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-454-Req-2](../requirements.md#s-454-req-2), [S-454-Req-3](../requirements.md#s-454-req-3). Move the `hidden` draw out of `_place_hidden_walls` into the topology rules: rules (a stage rule per theme or layer, gated by `when` and scaled by the plan's control as the design says) tag edges `hidden`, and the layout builds a tagged edge as its hidden wall (secret, shortcut, climax, link or drop, from its place) where it fits, plain with a sidecar note where it doesn't. `_place_hidden_walls` keeps its fit and solvability checks as the second guard and draws nothing itself. Set the rules' weights so each theme's rate lands in task 1's band.

## Done when
- [ ] `python -m pytest tests/test_graph_tags.py -q`: `hidden`'s spread band per theme over seeds 1-40, and no `hidden` built on an untagged edge.
- [ ] The walk gate and quality over the 10 races, seeds 1-20: 200/200.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded, what moved named in the commit; `record_worlds --check` clean or re-recorded with the cause.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
✔ c099e69a · test_graph_tags 58 passed (hidden bands few and many, all 12 themes); quick 5998 passed, its 9 failures fail identically on master 4f46a2b5 (three goldens, walls_mixed, material_names, features_controls); walk 195/200, quality 200/200 at none, every spec master's, the five (froglok 18, lizardman 7, 13, 16, sarnak 2) master's surround seams ([P-5-396](../../../../P-5-look-and-feel/OPEN.md#p-5-396)); gate and full ✔ batch `5f1c2d9b` + re-pins `f5038d3e`: every failure is origin's 6446e2dd ([P-5-398](../../../../P-5-look-and-feel/OPEN.md#p-5-398))
