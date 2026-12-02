# 1 — Diagonal necks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-97-Req-1](../requirements.md#s-97-req-1). Read the free-cell grid so a diagonal neck at least a body wide joins, and a gap under a body wide still doesn't.

## Done when
- [x] Tests: step 91's s313486578 pocket (6.1 u neck) joins; a diagonal neck under 4 u stays walled off; gate verdicts over the four step 91 settings, seeds 1-40, before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ fe957442 · quick ✔ 4022 passed; gate and full: lead batch; full ✔ 5732 passed (lead batch `a205053b`)
