# 1 — Outdoor dungeon edits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-93-Req-1](../requirements.md#s-93-req-1). Pass the plan's topology into the outdoor layout and let the room ops run on an outdoor dungeon's rooms; wilderness keeps refusing (it has no rooms).

## Done when
- [x] Tests on an outdoor dungeon: each op applied, the gate passes, undo restores the bytes; a wilderness refuses with a reason.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 94 edits `_plan_entrance_at` in `generators/outdoor_dungeon.py`: touch only the topology pass-through.

## Result
✔ 3a3abcc2 · quick ✔ 3986 passed; gate and full: lead batch
