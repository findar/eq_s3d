# 2 — Retire the drop seam gap

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-91-Req-2](../requirements.md#s-91-req-2). Remove the 4 u gap now that the gate tests walls at seams.

## Done when
- [x] Drop builds over seeds 1-40 pass the gate (count); a test that a drop corridor beside its lower room has no way back through the wall.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 6aa0b0c0 · quick ✔ 4015 passed (merged with master cb4d1443 at 1c8e7f89); gate and full: lead batch; full ✔ 5710 passed (lead batch `8d5d5847`)
