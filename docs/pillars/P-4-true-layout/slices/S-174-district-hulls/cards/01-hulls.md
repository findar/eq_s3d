# 1 — Hulls and legend

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-174-Req-1](../requirements.md#s-174-req-1). Check both halves on master (steps 67, 78, 152 and 164 changed District regions and labels); fix what still happens, or name the commit that fixed it.

## Done when
- [x] A sweep over step 45's District scan: overlapping regions and labels under the legend before and after; a test that fails on master for each half still open.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 67, 152 and 164's archives have the region and label sweeps.

## Result
✔ already fixed (`44b63554`, `a8efa1e8`), no code change · quick ✔ 4168 passed; gate and full: lead batch; full ✔ 5897 passed (lead batch `08ba3824`)
