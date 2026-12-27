# 14 — A rim of cut stone round a drop

Index entry: [`tasks.md`](../tasks.md) task 14. After [task 12](12-platform.md); same branch as [task 15](15-steps-posts.md).

## Goal
[S-497-Req-8](../requirements.md#s-497-req-8). Where a floor is laid, a course of cut stone runs round every hole in it, so its near edge can be seen from anywhere in the room.

## What there is
A sunken floor, a basin or a pool is a hole cut in the room's paving, and a sunken floor's bed wears the same paving on the same grid (`_add_lava` in [`generators/mesh/liquids.py`](../../../../../../generators/mesh/liquids.py)). From across the room the slabs seem to run straight on over a drop of 4 to 7.5 u: only the far side shows. A pool's edge cuts the slabs wherever it falls. Judges marked one or the other in 10 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md), 2 of them at once.

A trial course was built in 31 dungeons of the twelve themes and looked at in six places: the edge is plain at a glance, all 31 pass the walk and have no gap. In the fortress, temple, wizard's lair and tomb at seeds 1 to 4 it holds 35 rims, one of them narrowed (to 1.8 u), none left out.

## Done when
- [x] `_add_lava` lays the course: flush with the floor, 3 u wide at a human's size, times `semantics.texture_scale(room_race(spec, room))` (the room's own race, which a District may set), cut to the rim's own shape with its corners mitred. It is the floor's own triangles, cut, so no floor is laid twice and nothing stands up to trip on.
- [x] Where the hole's edge turns by more than 45 degrees the two sides' stones stop square and one whole stone fills the corner; at a blunter turn a joint lies on the mitre. In the trial the stones were cut on the slant there and their joints ended in the middle of a stone, which a judge marked.
- [x] Its stones are whole along every side, as a platform's edge has them. `generators/shapes/courses.py` ([task 10](10-block.md)) knows a stone's size and how many go along a side: take those from it. Its band between two rings makes faces of its own: don't call that.
- [x] The material is `dressed_of`'s ([task 11](11-rail.md)). Where that answers nothing, a hole in rock, earth or ice ground, the edge stays raw, and so does a crack (`form == "fissure"`) in any floor.
- [x] The plan names the material, in the function task 11 calls after `apply_features`, and only where a room has such a hole: in a plan and in a resize the pools are seated by then. An edit that adds a pool (`_add_region` in [`generators/edits.py`](../../../../../../generators/edits.py)) names no stone, and neither does a city or a classic layout. There, and in a saved zone, the course is laid only if the zone names that stone already, as it does where a door is framed in it. Leave it so: `tests/test_edits.py` wants such an edit to add its liquid and nothing else.
- [x] The course is narrower where a wall or another hole is near: the ring stays 0.3 u clear of the wall and stops half way to the next hole. Under 1.5 u, times the same scale, it is left out.
- [x] `tests/test_rims.py` (new), on plans of a fortress, a wizard's lair and a sunken ruin (seed 2, `room_6`: a rim of 20 corners), and on one hand-made room with a cut corner beside its hole: a course round every hole of a laid floor, in another picture than the floor's; floor area as before; the walk gate finds no open seam in the room (`check_outline` in `analyzer/traverse.py`; a count of edges of your own misses the faces its 0.01 u rounding folds up); none round a crack or in a cave. It fails on master.
- [x] The numbers are in [`styles/texture_sheet.json`](../../../../../../styles/texture_sheet.json).
- [x] The walk gate passes on the twelve themes at seeds 1 and 2, and on the ones the first trial failed: sunken_ruin 5, 7 and 8, temple 5 and 7, corrupted_sanctum 7 and 12, war_city 11. One process, about four minutes, no lock: for each, `spec = plan_to_spec(ZonePlan(name='c', zone_type='dungeon', room_count=16, dungeon_theme=TH, layout='graph', verticality='moderate').validate(), seed=S)`, `r = ZoneBuilder(spec).build(output_dir=..., write_glb=False)`, `w = judge_walk(r, spec)` (`generators/pipeline.py`), then `w.passed and w.corridors_passed`.
- [x] One `Behaviour:` commit, the corpus and pins recorded again; the body gives the triangles it adds. The material snapshot may gain the course's stone, and only a slow test shows it: `python scripts/material_snapshot.py --check`, then without `--check` to record it. `python scripts/check_commits.py master..HEAD` is clean.
- [x] Before and after pictures, looked at and described in the commit body: the fortress (seed 1451208788, `room_1` and the hall it is seen from) and the wizard's lair (211218259).

## Pitfalls
- **The ring must stay inside the room.** The first trial cut the floor 3 u out all round. In the fortress at seed 1, `room_14`, the hole's corner is 2.9 u from a cut corner of the room, so the cut ran past the wall, left corners along the wall's foot that the wall doesn't have, and the gate refused the room for an open seam. A mitred corner reaches further than the course is wide: measure from the rim to the wall (`_wall_distance` in [`generators/outline.py`](../../../../../../generators/outline.py)) and divide by the longest mitre. A room with no Outline is a box: measure to its four sides. The test's hand-made room needs an Outline for its cut corner; `_hand` in `tests/test_floor_cuts.py` has none.
- **A rim of many corners finds every slip.** A sunken ruin's pool has up to 22, and there the trial first left open seams in nine dungeons. Lay every piece, however small: it skipped those under 1e-4 sq u, which leaves a slit. And cuts a hair apart make faces with two corners in one 0.01 u, which the gate forgives on the hole's own rim (`_on_rims`) but not on the course's outer edge: call `mb._drop_slivers(<the first polygon of this floor>)` once the floor and the course are laid. With both, all 31 pass.
- `_tri_less_rim` cuts a triangle by a convex rim; the pieces between the two rims are the triangle clipped to each side's own four-cornered strip. Both must put their new corners on a triangle's edges at the same places, or a seam opens.
- `_floor_z_at` and the sides' tops read the floor's triangles by place: they still have to find the floor at the rim.
- Islands, footbridges and lavafalls stand only in forges and mines, whose ground is earth: no course is laid there.
- A platform's steps or a pillar may stand on the course. Leave them.

## Result
✔ 3d48de22, recorded 457b6eab · quick ✔ `7115 passed, 7 xfailed, 10 warnings in 950.01s` on the recorded tree (`457b6eab`), nothing mended after it; gate and full: lead batch. Corpus, pins and snapshot recorded once for tasks 14 and 15.
