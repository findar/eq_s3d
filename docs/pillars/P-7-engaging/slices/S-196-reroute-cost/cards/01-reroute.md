# 1 — Reroute

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-196-Req-1](../requirements.md#s-196-req-1). Plan `_reroute_stair`'s routes lazily in its sort order where the order doesn't need the plans (or cheaply where it does), stopping at its pick as step 190 did for `_shape`, keeping every layout byte-identical.

## Done when
- [x] Step 187's 31 zones short of a breach and the dramatic 24 set timed alone before and after under the heavy lock; step 120's 1440-zone sweep 1440 of 1440 identical (spec hash); `tests/test_district_races.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 190's archive has the timing and the sweep.

## Result
✔ 6e50b1d4 · quick ✔ 4222 passed, test_district_races 20 passed, 1440 of 1440 identical; gate and full: lead batch; full ✔ 5970 passed (lead batch `41bfb667`)
