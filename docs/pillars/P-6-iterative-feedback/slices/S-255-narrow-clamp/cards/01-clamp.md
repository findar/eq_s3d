# 1 — Clamp to the pool

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-255-Req-1](../requirements.md#s-255-req-1). When a narrow would leave no place for a room's lava pool, step back to the largest share at which the pool still seats, and name the clamp in the edit's note, as other clamps do; refuse only when no share does.

## Done when
- [x] Lava_forge seed 1 room_4 narrowed 25 %: clamped, the note names it, the pool inside the room, the gate passes; `tests/test_resize.py` and the edit tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 250's archive.

## Result
✔ e8726efe · resize + edit tests 309 passed (slow included); quick ✔ 4611 passed; gate and full: lead batch; full ✔ 6396 passed (lead batch `4d64990e`)
