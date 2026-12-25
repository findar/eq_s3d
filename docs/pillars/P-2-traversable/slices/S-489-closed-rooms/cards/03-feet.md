# 3 — Post feet, a wall's foot, and the top of a goblin's pit

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-489-Req-5](../requirements.md#s-489-req-5): the three kinds of gap left after [task 2](02-doorways.md) are closed. Each is traced and its fix is proven in memory ([`design.md`](../design.md#what-is-left-after-both-fixes)): with all three, 38 dungeons (the twelve zones, 24 on fresh seeds, the two filed sightings) have no gap and no place that sees out, where task 2's branch leaves 66.

## Done when
- [ ] **Post feet.** `_rail_posts` in `generators/mesh/bridges.py` gives each post an underside, two triangles.
- [ ] **A wall's foot.** A cut through a wall's outline never folds onto a diagonal's cut, however little the outline slopes. `_edge_cut` in `generators/geometry.py` can't tell the two apart by slope, so it is told: an edge one face uses is the outline, an edge two faces share is a diagonal, and each half of a cut outline edge is outline too. `_trim_door_ends` and `_cut_sill` work that out before they cut.
- [ ] **A goblin pit's top.** In `_add_pit_ramp` (`generators/mesh/pits.py`) the wall of a section with no lap over it goes up to the roof at both its ends, and the lip beside the high doorway has its outer end closed.
- [ ] Tests in `tests/test_closed.py`, each failing on the old code:
  - a hand-built rail along a well's edge: no open edge on a post;
  - a passage whose floor falls 0.003 u over 26 u between its door's sill and its end, and one with a drop of 7 u: every foot of its walls lies on its floor's edge to 0.01 u;
  - the goblin warren of [P-5-378](../../../../P-5-look-and-feel/OPEN.md#p-5-378), which task 2's test builds already: no gap anywhere, where task 2 holds its doorways only.
- [ ] The check of [task 1](01-check.md) finds no gap in any of the twelve zones, rebuilt as in [task 2](02-doorways.md), none sees out, and the walk gate passes on all twelve. So too for the war city that showed the lifted foot: `--dungeon-theme war_city --seed 1145845995 --rooms 16 --pack painted_all`, `corr_0`.
- [ ] The commit body says how many triangles each zone gains: two a post, which was 56 in a warren and 200 in a cave.
- [ ] One `Behaviour:` commit a fault. Re-recorded, listed and explained as in task 2. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock. Gate and full: lead batch.

## Pitfalls
- The folding is wanted where it was made for: two diagonals' cuts a hair apart (its docstring says why). Keep the test that holds it, or write it if none does.
- Running a post down past the slope was tried and does not close the posts that stand half over a well's edge: they are seen from below.
- `rail_clear` is the invisible barrier between posts, not a face to close against. The check leaves it out on a build and not on an archive read back, so judge the scene a build makes ([decision 2](../archive.md#decisions)).
- If a gap needs a change outside the functions named here, stop and say so.

## Result
