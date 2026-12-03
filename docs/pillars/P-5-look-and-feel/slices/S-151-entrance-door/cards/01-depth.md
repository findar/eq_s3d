# 1 — Door depth

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-151-Req-1](../requirements.md#s-151-req-1). Give each door in a RoomContext the graph depth (toward the entrance) of the room it leads to, and take a POI's way in from the shallowest door, nearest breaking ties.

## Done when
- [x] temple_altar_on_spine and one more two-door room: the way in and the Flank's side before and after; `test_decor_placement.py` passes; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 148's archive has the fixture and its decision.

## Result
✔ a938b821 · quick ✔ 4129 passed; gate and full: lead batch; full ✔ 5859 passed (lead batch `a5b57c39`)
