# 10 — The vent as picked

Index entry: [`tasks.md`](../tasks.md) task 10. On [task 3](03-sides.md)'s branch, right after it: both edit `_add_lava`.

## Goal
[S-494-Req-5](../requirements.md#s-494-req-5), as picked in [task 9](09-pick-vent.md). Do the one that was picked; if it is c, this task is dropped.

## Done when
- [ ] **If a, low.** In [`generators/geometry.py`](../../../../../../generators/geometry.py) `VENT_RISE = 1 / 3` replaces `VENT_OVER_H` and `VENT_OVER_MAX`. In `_add_lava` ([`generators/mesh/liquids.py`](../../../../../../generators/mesh/liquids.py)) the vent's top is `pool.surface + VENT_RISE * (room.floor_z - pool.surface)`. The crater's lip and the face of rock under its lava go down with it. That face is passable (`FLAG_PASSABLE`): under the rim a solid one is a floor under lava, which `test_no_floor_under_a_lava_region_and_the_lava_is_passable` refuses.
- [ ] **If b, none.** `_add_vent`, its call, its name in `generators/geometry.py` and in `scripts/check_mesh.py`, and the numbers only it reads are gone. `vent_plan` stays: `generators/semantics.py` reads it.
- [ ] A new test in [`tests/test_lava_pools.py`](../../../../../../tests/test_lava_pools.py), on seeds 1, 6 and 11 of its `specs` fixture. It takes the faces over the lava at the vent's place (`vent_plan`) that are less than 3 over the floor; higher ones are the roof. For a, none is higher over the lava than a third of the way to the floor. For b, there are none. It fails before the change: seed 1's `lava_1` stands 15.06 over its lava, and the floor 12.56.
- [ ] The judged forge and mine (graph layout, 16 rooms, seeds 1787743069 and the mine's of [the look](../../../../../acceptance/RESULTS-2026-12-25-control.md)) keep 0 gaps by `analyzer.closed.closed_report`, and pass the walk gate.
- [ ] Before and after pictures from the three places of the sheet, looked at.
- [ ] One `Behaviour:` commit. Only cases that hold lava move: `tint_lava`, `dungeon_hewn`, `dungeon_levels`, `districts_abandoned`, `cp_dungeon`, `server_dungeon`.
- [ ] Quick tier: with the branch's last task.

## Pitfalls
- An island in the lava is set away from the vent (`generators/semantics.py` reads `vent_plan`). Leave that as it is, for a and for b: no island moves.

## Result
