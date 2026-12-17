# 4 — `breach` and `way_in`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-454-Req-2](../requirements.md#s-454-req-2), [S-454-Req-3](../requirements.md#s-454-req-3). `breach`: a District-boundary edge is a breach because a rule tagged it, the Threshold never (today every boundary edge but the Threshold is one; the rule that writes Districts tags them, so the rate holds). `way_in`: the entryway's shape (`way_in = { z = 1, l = 1 }` on the entrance node, per the design) comes from the rule, and `_add_entryway` builds it instead of drawing it. Weights set so each theme stays in task 1's bands.

## Done when
- [ ] `python -m pytest tests/test_graph_tags.py -q`: both tags' bands per theme, nothing built untagged, every test of the file now running (no skips).
- [ ] The walk gate and quality over the 10 races, seeds 1-20: 200/200.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded, what moved named in the commit.
- [ ] `rules/topology/README.md` lists the four tags and where each may go.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
