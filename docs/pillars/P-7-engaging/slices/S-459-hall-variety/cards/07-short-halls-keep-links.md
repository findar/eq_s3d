# 7 — Short halls keep their links and the way in

Index entry: [`tasks.md`](../tasks.md) task 7.

## Goal
[S-459-Req-3](../requirements.md#s-459-req-3). Since task 1, a theme whose hall is well under 1 packs its rooms so tight that Job B drops graph links and the entrance finds no way in:

- the temple sweep's mean Edge_Fidelity is 0.9506, under its bar of 0.9516 (`test_topology_embed`, measured 0.9816; 0.993 with the temple's hall put back to 1). At hall 0.5 the mean is 0.958, but one layout keeps only 64% of its links. The worst at 0.4 are 20 rooms seed 3 (0.77) and 25 rooms seed 0 (0.82).
- warren zones with no entryway: 11 of 40 at hall 0.35 (seeds 3, 5, 6, 13, 14, 16, 18, 19, 27, 32, 37), 4 of 40 at hall 1, against a band of at most 0.242 (`test_graph_tags::test_way_in_shares_per_theme_hold[warren]`). The entrance's three links take three of its walls, and the free one meets a corridor on the gate's `CONFLICT_CELL` grid (`layout._entry_clashes`). Running the entrance's own links at the plain run (spring `runs`) changed nothing (still 11).

Find why a short run loses links (which step drops them: the routes, a clash, a crossing) and fix it in the placement or the routing, so short halls keep the links and the way in a plain run keeps. Keep each theme's hall value and the shorter median halls task 1 measured (archive Notes). Don't raise a theme's hall to pass.

## Done when
- [ ] `python -m pytest "tests/test_topology_embed.py::test_edge_fidelity_over_the_sweep" -q` green with the bar unchanged; the commit body gives the temple mean and min before and after.
- [ ] `python scripts/heavy.py run -- python -m pytest "tests/test_graph_tags.py::test_way_in_shares_per_theme_hold" -q -m gate` green with the bands unchanged.
- [ ] The median hall door to door at seeds 1-16, 30 rooms, moderate, stays within 0.3 H of task 1's for every changed theme (commit body).
- [ ] quick tier.

## Pitfalls
- [LESSONS](../../../../../LESSONS.md): "Same-axis room pairs need a Z-route", "Bound elevation by the corridor run".
- The cave stays at hall 1 (archive decision 4).
- Goldens and pinned seeds that move are task 8's, not this task's.

## Result
✔ 01f9d8fa · quick ✔ 6128 passed; gate and full: lead batch 4a7a88be ✔ (gate 933 passed; full only the known failures)
