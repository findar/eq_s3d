# 1 — Quicker search

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-213-Req-1](../requirements.md#s-213-req-1). Profile the slowest resizes of step 175's sweep, then cut the slide search's cost (try cheap checks before building, reuse what a try already built, stop where no slide can do better) keeping every resize's result and note the same.

## Done when
- [x] Step 175's 312 resizes timed alone before and after (the slowest ten named, 8 rooms seed 6 room_1 among them); every result and note identical; `tests/test_resize.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 209's archive has the sweep.

## Result
✔ 3f339707 · 312 resizes identical, 185.8 s to 127.9 s (8 6 room_1 42.3 s to 1.9 s); test_resize 31 passed; quick ✔ 4265 passed; gate and full: lead batch; full ✔ 6010 passed (lead batch `3b1e7d2b`)
