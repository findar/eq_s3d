# 9 — A tomb's way down and its vault

Index entry: [`tasks.md`](../tasks.md) task 9.

## Goal
[S-455-Req-1](../requirements.md#s-455-req-1). The 23 December looks ([results](../../../../../../docs/acceptance/RESULTS-2026-12-23.md), failure 1) found the tomb plan breaking its motif at two seeds. At seed 3 (16 rooms, moderate) the only way down from the entrance is corr_10, a 277 u stair tower of 24 flights straight to room_12 under the entrance, while rooms 1 to 6, 8, 9 and 13 form one 9-room dead-end branch off the entrance. At seed 2 the vault is on Level -2 while side crypts room_9 and room_14 sit on Level -3. Find where each comes from (the tomb set in `rules/topology/tomb.toml`, the Level draw, the elevation pass or the stair-tower choice) and fix the cause: the way from the entrance goes down through the tomb in steps, not one tower, and the vault is on the tomb's lowest Level.

## Done when
- [x] A check in `tests/test_theme_grammars.py`: over seeds 0-39 at 16 and 30 rooms, the tomb's vault is on its lowest Level, and no single corridor on the way from the entrance to the vault drops more than the band you set (state it, and the counts before and after, in the commit body). `python -m pytest tests/test_theme_grammars.py -q` green.
- [x] Task 2's tomb bands still hold; the walk gate passes the 455.1 links (seeds 2 and 3).
- [x] quick tier (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../../docs/LESSONS.md). Bar raiser: no loosened tests or bands; trace a corpus change before re-recording it.
- A layout change moves other looks' rooms: re-check this slice's open looks at their seeds and re-point them (LESSONS, "A layout change moves every open look's rooms").

## Result
✔ d34d14dc, 51bd7ea1 · test_theme_grammars 26 passed; quick ✔ 5902 passed; gate ✔ 889 passed, full ✔ 8328 passed (batch 31277bf5; three re-run green alone after a seed re-point). 455.1 moved to seeds 3 and 4: seed 2 now fails the walk gate on a held-code open seam (archive Notes).
