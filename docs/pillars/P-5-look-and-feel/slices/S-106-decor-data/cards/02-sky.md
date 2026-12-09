# 2 — Sky or ceiling

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-106-Req-2](../requirements.md#s-106-req-2). Read open sky only where the zone has none over it, not from the tallest room.

## Done when
- [x] City seed 11 keeps its climax; over city, temple and dungeon seeds 1-20, climaxes dropped before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ c8766c85 · quick ✔ 4042 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`). Climax read covered, seeds 1-20: city 1 → 20, temple 3 → 20, dungeon 8 → 20
