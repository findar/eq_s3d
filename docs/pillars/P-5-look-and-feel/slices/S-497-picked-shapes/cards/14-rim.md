# 14 — A rim of cut stone round a drop

Index entry: [`tasks.md`](../tasks.md) task 14. After [task 12](12-platform.md); same branch as [task 15](15-steps-posts.md).

## Goal
[S-497-Req-8](../requirements.md#s-497-req-8). Where a floor is laid, a course of cut stone runs round every hole in it, so its near edge can be seen from anywhere in the room.

## What there is
A sunken floor, a basin or a pool is a hole cut in the room's paving, and a sunken floor's bed wears the same paving on the same grid (`_add_lava` in [`generators/mesh/liquids.py`](../../../../../../generators/mesh/liquids.py)). From across the room the slabs seem to run straight on over a drop of 5 to 8 u: only the far side shows. A pool's edge cuts the slabs wherever it falls. Judges marked one or the other in 10 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md), 2 of them at once.

A trial course was built in sixteen dungeons (fortress, temple, wizard's lair, tomb, seeds 1 to 4) and looked at in six places: the edge is plain at a glance, all sixteen pass the walk and have no gap. It holds 33 rims, one of them narrowed, none left out.

## Done when
- [ ] `_add_lava` lays the course: flush with the floor, 3 u wide at a human's size (times `semantics.texture_scale` for a race), cut to the rim's own shape with its corners mitred. It is the floor's own triangles, cut, so no floor is laid twice and nothing stands up to trip on.
- [ ] Its stones are whole along every side, as `generators/shapes/courses.py` (new in [task 10](10-block.md)) lays them for a platform's edge ([task 12](12-platform.md)); the material is `stone_of`'s ([task 11](11-rail.md)), and the plan adds it to the spec only where a room has such a hole. A saved zone that names none keeps its paving.
- [ ] Only where `stone_of` dresses the stone. A hole in rock, earth or ice keeps its raw edge, and so does a crack (`form == "fissure"`) in any floor.
- [ ] The course is narrower where a wall or another hole is near: the ring stays 0.3 u clear of the wall and stops half way to the next hole. Under 1.5 u it is left out.
- [ ] `tests/test_rims.py` (new), on plans of a fortress and a wizard's lair and on one hand-made room with a cut corner beside its hole: a course round every hole of a laid floor, in another picture than the floor's; floor area as before; no edge only one face uses but the ones there were; none round a crack or in a cave. It fails on master.
- [ ] The numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [ ] The walk gate passes on the twelve themes at seeds 1 and 2, and the fortress at seed 1 in particular (`room_14`, below).
- [ ] One `Behaviour:` commit, the corpus and pins recorded again; the body gives the triangles it adds. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Before and after pictures, looked at and described in the commit body: the fortress (seed 1451208788, `room_1` and the hall it is seen from) and the wizard's lair (211218259).

## Pitfalls
- **The ring must stay inside the room.** The first trial cut the floor 3 u out all round. In the fortress at seed 1, `room_14`, the hole's corner is 2.9 u from a cut corner of the room, so the cut ran past the wall, left corners along the wall's foot that the wall doesn't have, and the gate refused the room for an open seam. A mitred corner reaches further than the course is wide: measure from the rim to the wall (`_wall_distance` in [`generators/outline.py`](../../../../../../generators/outline.py)) and divide by the longest mitre.
- `_tri_less_rim` cuts a triangle by a convex rim; the pieces between the two rims are the triangle clipped to each side's own four-cornered strip. Both must put their new corners on a triangle's edges at the same places, or a seam opens.
- `_floor_z_at` and the sides' tops read the floor's triangles by place: they still have to find the floor at the rim.
- A footbridge and an island's steps land on the rim, and a forge's lavafall runs across the floor to it, a hair over the floor. Look at one of each.
- A platform's steps or a pillar may stand on the course. Leave them.

## Result
