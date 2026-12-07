# 2 — Build the ladder

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-308-Req-1](../requirements.md#s-308-req-1). Build each chosen ladder as the design's [How we'd build one](../../S-240-ladders/design.md#how-wed-build-one): no climb in the mesh, the lower floor to the foot, a ledge or a hatch at the top (a builder race leans to hatches), and an `OBJ_LADDER_<RACE>` model from `generators/ladder.py` placed as a ZON object (version 1, [LESSONS](../../../../../LESSONS.md)) with its slab, its top flush with the upper floor, leaning 5-20° on a ledge.

## Done when
- [x] The same builds: every ladder's model is in the `.eqg` and placed in the ZON, foot on the floor and top within stock's overshoot band (-0.7 to 1.3 u), numbers in the commit; the geometry and ladder tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [LESSONS](../../../../../LESSONS.md) (ZON version 1, radians yaw first); [P-2-103](../../../OPEN.md#p-2-103) (the lean field).

## Result
✔ d2e5853a · quick ✔ 4901 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
