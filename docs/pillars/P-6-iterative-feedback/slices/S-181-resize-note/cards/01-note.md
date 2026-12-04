# 1 — The note

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-181-Req-1](../requirements.md#s-181-req-1). Compare the share applied to the share asked at the precision the note prints, so a resize within a rounding step of the ask reads as a full resize.

## Done when
- [x] Step 175's sweep: notes reading short before and after; a test that fails on master.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 175's archive has the sweep.

## Result
✔ 27a2dc67 · quick ✔ 4181 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
