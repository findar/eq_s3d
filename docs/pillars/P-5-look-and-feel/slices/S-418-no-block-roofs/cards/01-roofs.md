# 1 — Remove the panel roofs

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-418-Req-1](../requirements.md#s-418-req-1). Take out step 409's panels (commits `94926a27`, `d60cc787`, `2082d167`): a varied race's Outline room falls as step 406 built it, and its Box room has a flat roof. Flat and domed races and unraced zones build byte-identical meshes to master. A test that pins the panels goes with them (the user rejected the look, so this is not loosening a check); a ceiling-spread figure that drops back is expected and goes in the commit.

## Done when
- [x] Froglok seeds 33 and 40 and sarnak seed 1 (12 rooms, moderate): no ceiling face narrower than 6 u hangs more than 2 u below its room's top, before and after, in the commit; ceiling spread by race before and after; walk and quality 200/200 on seeds 1-20 under heavy.py; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 406's and 409's archives; never loosen a walk or quality check, or swap a seed.

## Result
✔ 04aed7f7 · quick ✔ 5377 passed; gate and full: lead batch; batch f66b00fd gate ✔ 855 passed, full ✔ 7637 passed
