# 1 — Far door and note

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-209-Req-1](../requirements.md#s-209-req-1). Where sliding a hall whole would take its far door off the far room's wall, slide the far door along that wall too (its leg bending as a Z where the hall keeps its stair fit), and name the bridge, not a door, where a bridge sets the clamp.

## Done when
- [x] Step 175's resize sweep: narrows clamped by a door before and after (step 207's 10), each change passing the gate; seed 6 room_4's note before and after; a test per case that fails on master.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 197 and 207's archives have the sweeps.

## Result
✔ 5f6013a8 · quick ✔ 4251 passed; gate and full: lead batch; full ✔ 6006 passed (lead batch `da24eab6`)
