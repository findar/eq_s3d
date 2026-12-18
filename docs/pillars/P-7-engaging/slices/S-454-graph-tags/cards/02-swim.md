# 2 — `swim`: from rules

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-454-Req-2](../requirements.md#s-454-req-2), [S-454-Req-3](../requirements.md#s-454-req-3). Move the `swim` draw out of `_choose_shafts` into the topology rules: rules (a stage rule per theme or layer, gated by `when` and scaled by the plan's control as the design says) tag edges `swim`, and the layout builds a tagged edge as a water column instead of its stair where it fits, plain with a sidecar note where it doesn't. `_choose_shafts` keeps its fit and solvability checks as the second guard and draws nothing itself. Set the rules' weights so each theme's rate lands in task 1's band.

## Done when
- [x] `python -m pytest tests/test_graph_tags.py -q`: `swim`'s spread band per theme over seeds 1-40, and no `swim` built on an untagged edge.
- [ ] The walk gate and quality over the 10 races, seeds 1-20: 200/200.
- [x] Goldens and `python scripts/record_rooms.py` re-recorded, what moved named in the commit; `record_worlds --check` clean or re-recorded with the cause.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
✔ 618cd88f · quick 6005 passed; walk 195/200, quality 200/200: the 5 walk failures are on master d167552e too and are the doorway surrounds' ([P-5-396](../../../../P-5-look-and-feel/OPEN.md#p-5-396)); gate and full ✔ batch `5f1c2d9b` + re-pins `f5038d3e`: every failure is origin's 6446e2dd ([P-5-398](../../../../P-5-look-and-feel/OPEN.md#p-5-398))
