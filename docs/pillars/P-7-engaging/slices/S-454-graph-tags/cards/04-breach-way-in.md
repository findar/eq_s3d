# 4 — `way_in`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-454-Req-2](../requirements.md#s-454-req-2), [S-454-Req-3](../requirements.md#s-454-req-3). `way_in`: the entryway's shape comes from the rule, and `_add_entryway` builds it instead of drawing it. Task 1 made `way_in` an edge tag off the entrance; the design puts shape weights (`way_in = { z = 1, l = 1 }`) on the entrance node. Pick one form, say why in an archive decision, and keep the loader check task 1 wrote in step with it. `breach` is not in this step (archive decision 5): its band test stays skipped, its reason naming that decision. Weights set so each theme stays in task 1's bands.

## Done when
- [ ] `python -m pytest tests/test_graph_tags.py -q`: `way_in`'s bands per theme, nothing built untagged, every band test running but `breach`'s.
- [ ] The walk gate and quality over the 10 races, seeds 1-20: 200/200.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded, what moved named in the commit.
- [ ] `rules/topology/README.md` lists the tags and where each may go.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
