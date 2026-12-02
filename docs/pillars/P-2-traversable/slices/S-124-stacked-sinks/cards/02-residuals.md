# 2 — Gate residuals

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-124-Req-2](../requirements.md#s-124-req-2). Build each of P-2-4's three seeds on master; where one still fails, fix its root cause.

## Done when
- [x] Each seed's verdict on master, and after any fix; a regression test for each.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 981f9568 · quick ✔ 4077 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
