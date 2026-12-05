# 1 — Free the four

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-220-Req-1](../requirements.md#s-220-req-1). For each of the 4 clamped narrows, name what stops it and free those a hall rebuild can follow (a Z ramp whose middle leg grows, a U tower that moves its far wall, a bridge rebuilt along its new span), keeping every other resize the same.

## Done when
- [x] Step 175's 312 resizes before and after: narrows stopped by a door, at the full 20%, every changed resize through the gate and named; the rest identical; `tests/test_resize.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 213 made the search quick: keep it within a few seconds a resize.

## Result
✔ 85b86320 · test_resize 33 passed; quick ✔ 4271 passed; gate and full: lead batch; full ✔ 6082 passed (lead batch `33bbeb0b`)
