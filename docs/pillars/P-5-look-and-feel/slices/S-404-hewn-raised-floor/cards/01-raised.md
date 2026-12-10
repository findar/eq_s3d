# 1 — Hewn rooms raise floor like stock

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-404-Req-1](../requirements.md#s-404-req-1). Find which of stock's hewn raised floors we lack: read the room survey's raised rooms in the hewn stock zones (step 103's survey; [`scripts/room_feature_survey.py`](../../../../../../scripts/room_feature_survey.py)), whether they're broad steps, daises or floor that rises across the room. Then make ours the same way: a taller bump within the 4.9 u band, a broader dais, or both. Keep rough and built as they are.

## Done when
- [x] Raised share for hewn plain and hewn mine_delve, before and after, over seeds 2-40 against stock's 0.15 to 0.65, in the commit; `pytest tests/test_features_sweep.py -k f9` and `pytest tests/test_walls_build.py -k w11` pass, unchanged.
- [x] The gate's walk and quality checks over the same draws; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 402's batch (`F:\Dev Projects\eq_s3d-scratch\s402b\`: seed 10's clover lair, the floor bump draws, the 2-40 sweep); [`docs/LESSONS.md`](../../../../../LESSONS.md) on ramps and climbing (a raised floor's edge is a step the agent must climb, at most about 3 u); never loosen a check or swap a seed.

## Result
✔ a73814ff · quick ✔ 5346 passed; f9 and w11 pass; gate and full: lead batch; batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
