# 2 — Host sizes and the unbacked gap

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-86-Req-2](../requirements.md#s-86-req-2). Give human Small and Medium hosts different zone sizes without reopening step 42's gap, and give an unbacked approach the backed gap.

## Done when
- [x] Step 72's size-order test still passes; a test that human Small and Medium differ; a test of an unbacked approach's gap.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 173e3124, c47d7c8a (found fixed by step 66 task 2) · quick ✔ 3910 passed; full ✔ 5666 passed (lead batch `6755bb7b`)
