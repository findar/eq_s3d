# 2 — Door models

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-84-Req-2](../requirements.md#s-84-req-2). Survey stock door models' footprints, catalogue them by theme and width, and pick the best fit for each gated opening.

## Done when
- [x] The catalogue's source zones and counts in the commit; a test that each theme's door fits its opening within 10%; `BBDOOR1` only where nothing fits.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 also edits `generators/sqlexport.py`: run them in order.

## Result
✔ b3751566 · quick ✔ 3914 passed; gate and full: lead batch
