# 2 — No-op loops

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-85-Req-2](../requirements.md#s-85-req-2). When `set_topology` can't change the loop count, answer with a reason and make no version.

## Done when
- [x] A test on a 5-room zone: "more loops" makes no version and says why.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 also edits `generators/edits.py`: run them in order.

## Result
✔ be76f393 · quick ✔ 3922 passed; full ✔ 5666 passed (lead batch `6755bb7b`)
