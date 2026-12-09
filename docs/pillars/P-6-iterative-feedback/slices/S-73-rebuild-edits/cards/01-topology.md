# 1 — set_topology

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-73-Req-1](../requirements.md#s-73-req-1). Add a topology field to the plan and a loop control the layout reads; the edit replans from the version's seeds.

## Done when
- [x] A test per wording (more loops, fewer, linear): applied, the loop count moves the asked way, undo restores the bytes, a bad argument is refused.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 69 edits the room view route in `server/app.py`; touch only the edit functions.

## Result
✔ eeb8719 · quick ✔ 3851 passed; full ✔ 5226 passed (lead batch `e1e05dd6`)
