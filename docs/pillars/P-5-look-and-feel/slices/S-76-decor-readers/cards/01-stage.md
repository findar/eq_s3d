# 1 — decor_stage matches the build

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-76-Req-1](../requirements.md#s-76-req-1). Use the build's per-room decor seeds and run its cut drops (`drop_cutting_props`); first check whether step 69's spec chain already covers it.

## Done when
- [x] On the pinned cutting build, `decor_stage` places the same Props and drops the same one (a test).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 22dbac71 · quick ✔ 3873 passed; gate and full: lead batch; full ✔ 5561 passed (lead batch `c4e06901`)
