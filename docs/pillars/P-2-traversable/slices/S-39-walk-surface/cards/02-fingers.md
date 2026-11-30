# 2 — No thin dead-end floor fingers

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
`generators/outline.py` drops or fills dead-end floor fingers narrower than `LINK_MIN` (4 u) when the outline grows (e.g. voronoi rough halls: outdoor_cave room_4, 18 of 145 wall faces with no floor beside them). No walkable floor is lost.

## Done when
- [x] Measured before/after over rough-room zones (dungeon, cave, outdoor dungeon; seeds 1-20): fingers under `LINK_MIN`, walkable area, wall faces with no floor beside them; table in the commit body.
- [x] Every rough zone's bytes move (expected): goldens recaptured and reviewed; gate sweeps at base count or better.
- [x] Quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md); bar raiser: no loosened gate or bands, no seed swaps, root causes.

## Result
✔ 34597c4 · 4689 passed
