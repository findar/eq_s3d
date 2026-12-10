# 1 — Let the wall wander by a door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-388-Req-1](../requirements.md#s-388-req-1), [S-388-Req-2](../requirements.md#s-388-req-2). First fix the lava corner seam step 386 caused (`test_lava_pools::test_a_lava_rooms_floor_keeps_its_corners_where_the_walls_have_them`, seed 1 room_4: (139.536, 136.341) twice, one unrounded). Then shorten or taper the 18 u hold (`DOOR_RUN`) so the wall is straight only at the door's collar and wanders back in within a few units, without bringing lips back; low poly.

## Done when
- [ ] `python -m pytest tests/test_lava_pools.py -q` passes; doors with a lip beside them (of 1066, step 355's sweep) stay at 13 or fewer, and the share of each rough wall held straight before and after, in the commit; `test_walls_build` W11 and `test_features_sweep` F9 passing; the outline tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 386's archive and its sweep scripts in `F:\Dev Projects\eq_s3d-scratch\s386\`; [`docs/LESSONS.md`](../../../../../LESSONS.md).

## Result
