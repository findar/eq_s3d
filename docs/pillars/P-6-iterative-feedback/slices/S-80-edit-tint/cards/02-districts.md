# 2 — District ids

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-80-Req-2](../requirements.md#s-80-req-2). After any op that changes rooms, rebuild each District's `room_ids` from the rooms.

## Done when
- [x] A test edits a districted zone's rooms and finds every District's ids true.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 204ee6c8 · quick ✔ 3869 passed; gate and full: lead batch
