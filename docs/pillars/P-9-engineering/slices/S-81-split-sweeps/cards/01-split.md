# 1 — Split the sweeps

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-81-Req-1](../requirements.md#s-81-req-1). Parametrize each sweep per case, the same cases and checks.

## Done when
- [x] The longest case's time in the commit (under 60 s); the case count equal to the old sweep's.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 75ae464a · quick ✔ 3878 passed; gate and full: lead batch; full ✔ 5561 passed (lead batch `c4e06901`)
