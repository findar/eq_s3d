# 1 — Cheaper wide seat

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-190-Req-1](../requirements.md#s-190-req-1). Profile step 187's second look (time alone too, not only under the profiler) and cut its cost: judge stair shapes only for candidates that pass the cheap checks, cache what repeats, keeping every layout byte-identical.

## Done when
- [x] Step 187's zones short of a breach and the dramatic 24 set timed before and after, alone under the heavy lock; step 120's 1440-zone sweep 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 187's archive has the sweep and the timing.

## Result
✔ 9b41af7f · quick ✔ 4209 passed, test_district_races.py 20 passed; short 3.81 -> 1.47 s, d24 1.48 -> 0.99 s, 1440/1440 identical; gate and full: lead batch; full ✔ 5961 passed (lead batch `749ff71e`)
