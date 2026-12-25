# 3 — Post feet, a wall's foot, a goblin's pit and a pit's ramp

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-489-Req-5](../requirements.md#s-489-req-5): the four kinds of gap left after [task 2](02-doorways.md) are closed. Each is traced ([`design.md`](../design.md#what-is-left-after-both-fixes)). The first three fixes are proven in memory: with them, 38 dungeons (the twelve zones, 24 on fresh seeds, the two filed sightings) have no gap and no place that sees out, where task 2's branch leaves 66.

A sweep of 60 dungeons with a race and 169 without, on 2026-12-25, found six more kinds. Five went into the same commit:

- **Two doors close together.** In a passage so short that its two widened mouths are neighbours, the second mouth set the first one's raised head back down (`_add_rough_leg`, `_add_winding_leg`).
- **A winding passage's bend.** The roof is creased there, and a wobbled wall's top ran under the crease: that end of it now goes up to meet it (`_add_winding_leg`).
- **A torn doorway's teeth.** A face round the hole was turned toward its middle, which is wrong on a tooth that leans: it is turned by the outline's own way round (`_add_broken_piece`).
- **A slit over a torn doorway,** 0.1 u wide, is closed over (`add_breach_break`).
- **A lava vent's crater** has rock under its lava (`_add_vent`).

The sixth is left on purpose, a one-way drop's ledge. So are two seen once each: a bridge's shaft 1 u inside the next door's widened mouth (tomb, seed 2, 30 rooms), and a step of 0.12 u in the room's wall right beside a widened mouth, which leaves a slit (tomb, goblin, seed 724). [Task 4](04-gate.md) refuses such a dungeon, 8 of 199 in the last sweep, and the next seed is taken ([decision 5](../archive.md#decisions)).

## Done when
- [x] **Post feet.** `_rail_posts` in `generators/mesh/bridges.py` gives each post an underside, two triangles.
- [x] **A wall's foot.** A cut through a wall's outline never folds onto a diagonal's cut, however little the outline slopes. `_edge_cut` in `generators/geometry.py` can't tell the two apart by slope, so it is told: an edge one face uses is the outline, an edge two faces share is a diagonal, and each half of a cut outline edge is outline too. `_trim_door_ends` and `_cut_sill` work that out before they cut.
- [x] **A goblin pit's top.** In `_add_pit_ramp` (`generators/mesh/pits.py`) the wall of a section with no lap over it goes up to the roof at both its ends, and the lip beside the high doorway has its outer end closed.
- [x] **A pit's ramp out has a side.** `_add_cut_ramp` in `generators/mesh/features.py` lays the side by one order of corners, so in four of its eight places (`steps_side` SW, NE, WN and ES) the side faces into the ramp and is not drawn from the pit: the ramp is a thin sheet with the bed showing under it. Turn the corners round by the `ccw` the function already works out for the top. Its material stays as it is ([step 494's task 3](../../../../P-5-look-and-feel/slices/S-494-stone-edges/cards/03-sides.md) changes that).
- [x] Tests in `tests/test_closed.py`, each failing on the old code:
  - a hand-built rail along a well's edge: no open edge on a post;
  - a passage whose floor falls 0.003 u over 26 u between its door's sill and its end, and one with a drop of 7 u: every foot of its walls lies on its floor's edge to 0.01 u;
  - the goblin warren of [P-5-378](../../../../P-5-look-and-feel/OPEN.md#p-5-378), which task 2's test builds already: no gap anywhere, where task 2 holds its doorways only.
- [x] A test in `tests/test_floor_cuts.py`, on its hand-made room, over all eight places of a ramp: every face of its side is turned to the pit's middle, and its top is turned up. It fails on the old code for four of them.
- [x] The tomb whose `room_6` sees out through such a ramp (`--dungeon-theme tomb --seed 5 --rooms 16 --size medium --decor none --pack painted_all`) has no gap and no place that sees out.
- [x] The check of [task 1](01-check.md) finds no gap in any of the twelve zones, rebuilt as in [task 2](02-doorways.md), none sees out, and the walk gate passes on all twelve. So too for the war city that showed the lifted foot: `--dungeon-theme war_city --seed 1145845995 --rooms 16 --pack painted_all`, `corr_0`.
- [x] The commit body says how many triangles each zone gains: two a post, which was 56 in a warren and 200 in a cave.
- [x] One `Behaviour:` commit for all four, so the corpus is checked once. The body lists each case and pin it moves, and which of the four moved it. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Quick tier under the lock. Gate and full: lead batch.

## Pitfalls
- The folding is wanted where it was made for: two diagonals' cuts a hair apart (its docstring says why). Keep the test that holds it, or write it if none does.
- Running a post down past the slope was tried and does not close the posts that stand half over a well's edge: they are seen from below.
- `rail_clear` is the invisible barrier between posts, not a face to close against. The check leaves it out on a build and not on an archive read back, so judge the scene a build makes ([decision 2](../archive.md#decisions)).
- If a gap needs a change outside the functions named here, stop and say so.

## Result
✔ a1ff101d, 97bfe1a8 · quick ✔ 6384 passed, 7 xfailed; gate and full: lead batch. The twelve zones, the tomb and the war city have no gap and none sees out. Of six further kinds the lead added, five are closed; a drop's ledge is left and refused (archive decision 5).
