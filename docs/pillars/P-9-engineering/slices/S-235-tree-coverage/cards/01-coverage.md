# 1 — Cheaper coverage

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-235-Req-1](../requirements.md#s-235-req-1). Cut coverage (a per-row span per triangle instead of per-pixel tests) and cache `measure_opening` by model content, keeping every case the same.

## Done when
- [x] `check_footprints` at huge dense seeds 1-5 timed alone before and after; step 222's 46 cases identical (its hashes); the footprint and tree tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 222's archive has the bench, the cases and the hashes.

## Result
✔ a3fbec6e · quick ✔ 4369 passed; gate and full: lead batch; full ✔ 6098 passed (lead batch `6dfe1554`)
