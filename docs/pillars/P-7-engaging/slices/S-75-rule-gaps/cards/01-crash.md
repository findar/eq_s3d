# 1 — The placement crash

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-75-Req-1](../requirements.md#s-75-req-1). Find where the retry's value becomes infinite for dragon 30-room seeds 15 and 17 and fix that cause.

## Done when
- [x] Both seeds build through the gate (a test pins them); outdoor plans that never hit the retry byte-identical (count in the commit).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 931a79a (S-66 task 1, before this slice; pinned seeds 15 and 17 re-run green) · quick ✔ 3880 passed; gate and full: lead batch; full ✔ 5561 passed (lead batch `c4e06901`)
