# 3 — Pit and pool sides

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-494-Req-3](../requirements.md#s-494-req-3), by [the design](../design.md#3-the-sides-of-a-pit).

## Done when
- [ ] In `_add_lava`, a side takes the room's wall material, or its `wall_base` where it has one, and the run goes on round the rim, starting at its sharpest corner. Use `mesh/rooms._loop_runs`, or share its arithmetic; don't write it twice.
- [ ] What else stands in the pit takes the same material: the vent's cone and lip (pass it to `_add_vent` as `rock_mat`; it is the floor's today), and the sides of an island and its footbridge (the room's wall today, which is bones in an ossuary). Their tops stay floor.
- [ ] **A sunken floor's steps meet its rim.** The steps' fronts are laid by the world, the rim's run is not, so the riser under the rim and the ones below it show two pictures side by side: 11.2 u apart in the temple's `room_3`, 3.7 u in the tomb's `room_14`. Move the whole run of such a rim by one amount, so that the edge the steps stand against is laid by the world too. `LavaPool` doesn't say where the steps are: look the Feature up in `room.features` by the pool's `stem`, for its `steps_side`.
- [ ] The steps themselves (`_add_sunken_steps`) take the room's `wall_base` where it has one, as the sides do, or an ossuary's steps are skulls between brick sides.
- [ ] **A pit's ramp out has a side.** `_add_cut_ramp` lays the side by one order of corners, so in four of its eight places (`steps_side` SW, NE, WN and ES) it faces into the ramp and is not drawn from the pit: the ramp is a thin sheet with the bed showing under it (3 of 13 dungeons; the tomb at seed 5, `room_6`). Turn the corners round by the `ccw` the function already works out for the top. The side takes the same material as the pit's.
- [ ] A crack's pieces that open into each other (`kin`) still leave no side between them.
- [ ] New tests: in [`tests/test_lava_pools.py`](../../../../../../tests/test_lava_pools.py), on the forge plans its `specs` fixture already draws, and in [`tests/test_floor_cuts.py`](../../../../../../tests/test_floor_cuts.py), on its hand-made room. The picture is broken at one corner of a rim at most, and no upright face under the floor wears a floor's picture. Both fail on master. A third, in `tests/test_floor_cuts.py`: at a sunken floor the top step's front and the rim's side behind it have the same picture at the same place along, whatever the rim's shape.
- [ ] A test over all eight places: every face of the ramp's side is turned to the pit's middle, and its top is turned up. It fails on master for four of them.
- [ ] `lining.py` by [the measuring kit](../design.md#6-measuring) over the twelve random zones: no upright face of a cut in a floor picture, from 389 breaks at 1,397 joints. What is left (it also counts faces that are no pit) is named.
- [ ] Before and after pictures of a mine's pit, a lava forge's pool and a tomb's sunken floor, looked at, and described in the commit body.
- [ ] The twelve random zones, built with the change by [the measuring kit](../design.md#6-measuring), all pass the walk gate.
- [ ] One `Behaviour:` commit with the corpus and pins re-recorded: only the cases `python scripts/heavy.py run -- python scripts/equiv.py check` names, listed in the body with why each changed. `python scripts/check_commits.py master..HEAD` is clean.
- [ ] Quick tier under the lock: `python scripts/heavy.py run -- python -m pytest tests/ -q -m "not slow and not gate" --hypothesis-profile quick`. Gate and full: lead batch.

## Pitfalls
- A wall's picture has its own scale: use the side material's `_uv_scale`, not the floor's.
- The height of a side's picture stays the world's, so its courses are level with the walls'.
- Platforms that stand on a floor, and their steps, are [step 497's](../../S-497-picked-shapes/cards/12-platform.md): leave them.
- Lava lights its sides in the viewer. Judge the pictures by the wall beside them.

## Result
