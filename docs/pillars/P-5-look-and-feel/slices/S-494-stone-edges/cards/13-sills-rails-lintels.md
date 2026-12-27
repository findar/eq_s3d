# 13 — Sills, stair rails and twin doorways

Index entry: [`tasks.md`](../tasks.md) task 13.

## Goal
[S-494-Req-8](../requirements.md#s-494-req-8). A doorway has its threshold, a rail stands on its floor, and two doorways side by side each have a whole head.

## What there is
Found in twelve fresh dungeons on 26 December, each measured in the built zone:

1. **A threshold left out.** `_cut_sill` in [`generators/mesh/floors.py`](../../../../../../generators/mesh/floors.py) measures the straight run out of a door by every upward face of the passage, whatever its height or distance, so a far corner makes the run too short and the sill is skipped. `tomb` 1806349952, `room_13`'s door of `corr_9`: 3.07 u against `SILL_MIN` 4.
2. **A post over air.** `_well_rail` in [`generators/mesh/bridges.py`](../../../../../../generators/mesh/bridges.py) centres a stairwell's rail on the floor's edge, so half of each 0.8 u post hangs over the drop and its cut foot shows from below. `ice_keep` 1085328031, `corr_12`.
3. **Two heads run together.** `_surround_doors` in [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py) gives two close doorways heads of different heights in one plane, with a scrap between them. `corrupted_sanctum` 2137956492.

## Done when
- [x] The named door has its threshold, and a passage that really turns at once still has none.
- [x] Every post of a stairwell's rail stands whole on the floor, and the stair keeps the width the walk check asks.
- [x] Two doorways whose frames touch share one head height or keep wall between them; no scrap is left.
- [x] A test for each in `tests/test_door_slips.py`; each fails on master. The walk check passes on 36 dungeons, every theme at seeds 1 to 3.
- [x] Before and after pictures of the three places, looked at and described in the commit body.
- [x] One `Behaviour:` commit a fault, recorded once in the last.

## Pitfalls
- A door hard in a corner stays ([P-5-423](../../../OPEN.md#p-5-423)).

## Result

✔ `54f01af4` · quick tier "3 failed, 7086 passed, 7 xfailed, 10 warnings in 893.84s (0:14:53)"; mended after it: the strip of rail top a player could stand on (`54f01af4`, `test_rails.py` 2 of the 3) and a door test that read a plinth as a threshold (the third); those files then pass; gate and full: lead batch. Recorded in `90130e22`, and its two rail cases again in `54f01af4`.
