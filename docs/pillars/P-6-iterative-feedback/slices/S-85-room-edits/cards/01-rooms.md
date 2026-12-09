# 1 — Add and remove rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-85-Req-1](../requirements.md#s-85-req-1). Check which ops in P-6-1 still answer "not yet supported" (step 73 added `set_topology`), then make `add_room` and `remove_room` work: replan around the room at the version's seeds, refuse a removal that would cut the zone, and keep each District's `room_ids`, `entrance_room`, `climax_room` and `threshold_corridor` true.

## Done when
- [x] A test per op: applied, the zone passes the gate, undo restores the bytes, a removal that cuts the zone is refused; District links true after each.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 6891c7dd · quick ✔ 3922 passed; full ✔ 5666 passed (lead batch `6755bb7b`)
