# 1 — Size in whole tiles

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-311-Req-1](../requirements.md#s-311-req-1). Size built (tiled-floor) rooms to whole tiles across, so a band on each of two opposite walls is whole, or find a narrower fix in `covered.py`; measure how stock's built rooms meet both walls (read only) before choosing.

## Done when
- [x] Step 292's band count over raced graph moderate 12, seeds 2001-2010 (fortress floors) before and after: opposite-wall bands that are whole tiles; the walk gate reaches what it did; the covered and layout tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 292's archive; step 296's archive (corridor grids follow the room).

## Result
✔ f64a9d33 d65cad8f aeb6e28e 2a27dd08 2cde9b8a · quick ✔ 4890 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
