# 2 — Seams through walls

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-83-Req-2](../requirements.md#s-83-req-2). Join two floors across a seam only when no wall face stands between them.

## Done when
- [x] A test with a floor hugging a room's outside wall finds no join through it; gate verdicts over the same seeds before and after in the commit.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 47b0bebc, 9008f11e · quick ✔ 3910 passed; gate and full: lead batch; full ✔ 5666 passed (lead batch `6755bb7b`)
