# 4 — `way_in`

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
[S-454-Req-2](../requirements.md#s-454-req-2), [S-454-Req-3](../requirements.md#s-454-req-3). `way_in`: the entryway's shape comes from the rule, and `_add_entryway` builds it instead of drawing it. Task 1 made `way_in` an edge tag off the entrance; the design puts shape weights (`way_in = { z = 1, l = 1 }`) on the entrance node. Pick one form, say why in an archive decision, and keep the loader check task 1 wrote in step with it. `breach` is not in this step (archive decision 5): its band test stays skipped, its reason naming that decision. Weights set so each theme stays in task 1's bands. Also: an engine that grows no rule graph (a city, a dungeon on the classic layout) tags no edges, so since tasks 2 and 3 it builds no water column and no hidden wall whatever the controls say; such an engine keeps the draws it had before this step (`_choose_shafts` and `_place_hidden_walls` draw for it as on master `d167552e`), so its builds are byte-for-byte as before.

## Done when
- [ ] `python -m pytest tests/test_graph_tags.py -q`: `way_in`'s bands per theme, nothing built untagged, every band test running but `breach`'s.
- [ ] The walk gate and quality over the 10 races, seeds 1-20: 200/200.
- [ ] Goldens and `python scripts/record_rooms.py` re-recorded, what moved named in the commit.
- [ ] A city and a classic-layout dungeon at Hidden walls `many` build hidden walls and water columns, and their builds match master `d167552e`'s (a test).
- [ ] `rules/topology/README.md` lists the tags and where each may go.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). Bar raiser: no loosened checks or bands, no seed swaps without proof (the old seed lost its case; the new one is the first from it that has it), root causes.
- The [design](../../S-372-rule-features/design.md#3-the-graph-layer-edge-tags-and-the-solvability-check) is the spec; its open questions are answered ([step 372 archive](../../S-372-rule-features/archive.md#decisions)).
- A misfit only removes a tag, never adds one: the layout's own checks stay as a second guard.

## Result
✔ 8af58b71 · test_graph_tags 76 passed, 1 skipped (breach, decision 5); way_in bands all 12 themes, no build moved (200 walk specs at none and at many, 40 graph dungeons, hash as master's); city and classic specs match d167552e (24 checked, 4 pinned); quick 6012 passed, 2 failed, the known test_features_controls [normal] and [dense] ([P-5-398](../../../../P-5-look-and-feel/OPEN.md#p-5-398)); record_rooms --check all same; walk 195/200, quality 200/200 at none and at many, every failing spec master's (P-5-396 surround seams); gate and full ✔ batch `5f1c2d9b` + re-pins `f5038d3e`: every failure is origin's 6446e2dd ([P-5-398](../../../../P-5-look-and-feel/OPEN.md#p-5-398))
