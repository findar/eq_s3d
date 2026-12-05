# 2 — Sound links

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-232-Req-2](../requirements.md#s-232-req-2). Compare the passes' graph after a floor move with the graph before it (not only a pending flag), so any new change undoes the move.

## Done when
- [x] A test where the state before already has a change pending; step 120's sweep and step 231's 540 zones unchanged or named; `tests/test_intrusion.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Run after task 1.

## Result
✔ 9d19405d · quick ✔ 4370 passed; gate and full: lead batch; full ✔ 6098 passed (lead batch `6dfe1554`)
