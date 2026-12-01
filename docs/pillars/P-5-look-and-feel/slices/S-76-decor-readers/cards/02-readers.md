# 2 — Walk-surface readers

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-76-Req-2](../requirements.md#s-76-req-2). Find every caller that builds a walk surface for a generated zone without `spec=` and pass it, or make it refuse a generated zone without one.

## Done when
- [x] A list of callers in the commit; a test that a Feature top is not floor through each changed caller; stock-zone surveys unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 82a7e036 · quick ✔ 3873 passed; gate and full: lead batch; full ✔ 5561 passed (lead batch `c4e06901`)
