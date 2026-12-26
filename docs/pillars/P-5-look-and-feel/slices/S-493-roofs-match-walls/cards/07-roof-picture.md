# 7 — A rock roof's picture keeps its size

Index entry: [`tasks.md`](../tasks.md) task 7. Takes [P-5-422](../../../OPEN.md#p-5-422).

## Goal
[S-493-Req-6](../requirements.md#s-493-req-6) and [7](../requirements.md#s-493-req-7).

## What there is
- **Rock roofs.** A room's roof wears its picture laid from straight above (`add_outline_room`, [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py)), so where the roof slopes the picture is drawn out along the slope into streaks and swirls. In eight dungeons 0.3 to 1.4 of 100 parts of the rock roof are drawn out by more than half again, and 2 to 8 by more than a fifth. Judges marked it in 16 of [144 pictures](../../../../../acceptance/RESULTS-2026-12-26-faults.md), 15 of them in rooms. The shares count passages too, whose roofs `add_corridor` lays: those are not part of this task, since a passage's roof relaxed by itself makes the picture jump where it meets a room's.
- **Spiral stairs.** Each wedge's lid is one bent quad in the roof's picture, laid from above (`_add_spiral_stair`, [`generators/mesh/stairs.py`](../../../../../../generators/mesh/stairs.py)): half of it tilts 15 to 21 degrees and the other half 69. A judge saw the folds and the bent stars at once.

## Done when
- [x] **Rock roofs.** After a room's mesh is laid, beside the call of `_lay_roof_grid`, the picture of each joined piece of natural roof is relaxed: every triangle keeps its size as nearly as it can, no triangle is cut from its neighbour, and the piece stays where it was over the plan. Natural means that the ceiling's recipe is of a family in `recipes.NATURAL`, not merely that `covered.roof_grid` is None: that is None for a city's sky and for a material with no recipe too. The faces are the ones `_lay_roof_grid` takes (`_faces_down`, from the room's first polygon on). The method is as-rigid-as-possible, eight rounds, one sparse solve; a trial version is in the worker's brief. It is one function in a small new file, `generators/shapes/relax.py`, handed arrays of corners and picture places and handing places back; it knows nothing of rooms or materials.
- [x] Laid roofs (`covered.roof_grid`), and a roof with no slope, keep the bytes they have.
- [x] Over the twelve themes at seed 1 no more than 0.1 of 100 parts of the rock roofs of a dungeon's rooms is drawn out by more than half again, nor 1 by more than a fifth (a trial inside `add_room` on 2026-12-26, after [step 496's task 3](../../S-496-theme-materials/tasks.md) laid four themes out anew: 0.02 and 0.75 at worst at seed 1, 0.09 and 0.77 over every seed tried). The fortress, the temple, the wizard's lair and the iron city have no rock roof there. `tests/test_roof_picture.py` (new) holds it on one plan of a warren and one of a mine, and fails on master.
- [x] **Spiral stairs.** The lid wears the wall's stone, not the roof's. Its picture starts from the plan, as today, and is relaxed as one piece from the foot to the top by the same function. Its shape doesn't change. A test on a spiral in [`tests/test_stair_geometry.py`](../../../../../../tests/test_stair_geometry.py): no triangle's picture is cut from its neighbour's, and none is drawn out by more than a fifth. It fails on master on the material and on the stretch (up to 2.8 times beside the newel); the joins hold there already. Tried on the fortress's `corr_12` and looked at from five places: the bricks lie straight and even. Courses that turn with the stair were tried too, and kink at every wedge.
- [x] No corner of the mesh moves in either: the corpus differs in the picture's places, and a spiral's lid in its material. The commit body says so with the counts.
- [x] The same build gives the same bytes twice, and with one thread or many: no `np.linalg.svd` and no `@` on big arrays (a triangle's turn comes from `atan2` in closed form), and the places are rounded to 0.0001 of a picture. `scipy.sparse.linalg.splu` is allowed: it calls BLAS, but its answer moves by under 1e-11 between processors, which the rounding hides.
- [x] The commit body gives the time it adds to a sixteen-room dungeon: at most 0.3 s. In the trial 0.02 to 0.14 s.
- [ ] Two `Behaviour:` commits, the corpus and pins recorded again with each; `python scripts/check_commits.py master..HEAD` is clean. One quick tier under the lock; gate and full: lead batch.
- [x] Before and after pictures, looked at and described in the commit bodies: a mine (seed 3, `room_15`: 12 of 100 parts of its roof drawn out by more than half again), a tomb (seed 1844082772, `room_12`), a warren (seed 1, `room_8`) and the fortress's spiral (seed 1451208788, `corr_12`).

## Pitfalls
- A seed here means the plan `plan_to_spec(ZonePlan(name='c', zone_type='dungeon', room_count=16, dungeon_theme=<theme>, layout='graph', verticality='moderate').validate(), seed=<seed>)`. The command line checks its plan and may draw another, so build a picture's zone with `ZoneBuilder(spec).build(...)`. If a layout has moved since, look for a place of the same kind and correct the card.
- The trial is a measuring script over a finished zone, not a patch: take the method, not the code. Work one room at a time, on that room's ceiling material only; scale the corners by the material's own scale (`mb._uv_scale`) before the call, so sizes are in pictures; round at the end.
- The hold that keeps a piece in place must be weak (0.0001 of a picture's pull), or the streaks stay.
- Corners are joined by place, rounded to 0.01 u. Two pieces that only touch at a point are two pieces. A triangle with two corners joined that way is left out of the sum and of the test's measure: rooms' roofs have none at seed 1, a spiral's lid has one.
- The picture may be mirrored on a roof: keep the turning sense each triangle has.
- The browser builds zones too and is several times slower: hence the time limit.
- `scripts/parts.toml` lists what each new module may import.

## Result

✔ c6a18135, a9d4b7e1 · recorded 0d4f9185, 5c2f49b5 · quick 6876 passed, 2 pins mended after it and passing alone; gate and full: lead batch
