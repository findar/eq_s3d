# 1 — Cap the tier

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-279-Req-1](../requirements.md#s-279-req-1). Measure first every breach the longer-stair tier lays (raced graph moderate 12 and 16, seeds 2001-2030: route length against climb); then cap the tier's route against its climb (as a real flight of stairs runs, with a landing per flight), and apply step 276's saved patch (`s276_wip.patch` in the lead's scratchpad, the seat counting its own Threshold) to see if it now gains breaches at sane lengths.

## Done when
- [x] The measurement in the commit (each tier breach's route and climb, before and after); no stair breach over the cap; breaches laid over raced graph moderate 12 and 16 seeds 2001-2030 named before and after, every lost one named with its route; `test_district_races` goblin lengths hold; the layout, breach and district race tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 276's archive; step 203's archive; the user on stairs at real flight lengths ([docs/LESSONS.md](../../../../../LESSONS.md)).

## Result
✔ 883e7221 · quick ✔ 4734 passed; related files in full 1720 passed; gate and full: lead batch; full ✔ 6543 passed (lead batch `65a1bb50`)
