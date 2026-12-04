# 1 — Say it

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-192-Req-1](../requirements.md#s-192-req-1). When a replan re-cuts a loop on another pair, add a version warning naming both pairs, shown as other edit warnings are.

## Done when
- [x] Step 184's five zones under a `rooms_seed` rebuild: the warnings before and after; a test that fails on master.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 184's archive has the sweep.

## Result
✔ 70cf4b41 · quick ✔ 4210 passed; gate and full: lead batch; full ✔ 5961 passed (lead batch `749ff71e`)
