# 1 — Place the great hall first; restore the lizardman and giant mixes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-408-Req-1](../requirements.md#s-408-req-1). When the plan draws a great hall, place it before the other rooms (centre of the area or its own district's centre), then place the rest round it. Find why step 401's `stair_floor` pulled lizardman and giant down (the medium upper room of a Level change) and bring their mixes back without dropping that fix.

## Done when
- [ ] Size mix (largest to smallest room, by mesh) per race before and after over seeds 1-20 (moderate, 12 rooms), with lizardman and giant within step 401's tolerance of stock; where the great hall sits (distance from the area's centre, its rank among room sizes) before and after; the gate's walk and quality checks over the same draws; quick tier green; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 401's archive (stair_floor, cap_halls); the race build profile settings (P-5-274); never loosen a check or swap a seed.

## Result
~ dropped 2026-12-10: measured, no change, nothing landed ([decision 3](../archive.md#decisions))
