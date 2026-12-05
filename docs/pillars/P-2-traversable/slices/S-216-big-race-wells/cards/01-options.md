# 1 — Well options

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-216-Req-1](../requirements.md#s-216-req-1). A finding, no geometry change: measure each race's open-well drop and what sets it (flight rise, lane count, landing height), and what would bring a big race's well under 9.5 u (a shorter flight, a mid-landing in the well, a lower drop at the open side only), each option's cost in stair length and look against stock; name the one to build.

## Done when
- [x] Each race's well drop and open share before, and under each option, over step 193's race set; the stair length each option adds; a recommendation with its numbers; the script's test.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 193's archive has the race set and the safe fall.

## Result
✔ 9f428577 · quick ✔ 4267 passed; gate and full: lead batch; full ✔ 6010 passed (lead batch `3b1e7d2b`)
