# 1 — Height and finish by race

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-397-Req-1](../requirements.md#s-397-req-1), [S-397-Req-2](../requirements.md#s-397-req-2). Make the room height's centre a per-race value (rule data or a table beside `RACE_HEIGHT`, the band [2.5 H, 10 H] kept), so a size class moves a room around its race's centre; corridors keep their own height. Re-peak the `[races]` finish bells. Check what reads room height downstream (Level heights, stairs, ceilings, step 382's low-roof decor, stalactites under 75 % of the room's height) still holds, fixing root causes.

## Done when
- [x] Median room height in H by race, before and after, and each race's finish draw share (rough, hewn, built) before and after over seeds 1-20, in the commit; goblin and gnoll no longer draw the same zone for seeds 1 and 2; the gate's walk and quality checks over the same draws; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 394's design, "Profile values (step 395)"; [`docs/LESSONS.md`](../../../../../LESSONS.md) on ramps and grades (a lower room changes Level heights); never loosen a check or swap a seed.

## Result
✔ 193f79a2, 4fb4402b, 691b3c7f, 51fc1669 · quick ✔ 5245 passed; gate and full: lead batch; batch e00bbb39 gate ✔ 855 passed, full 7485 passed, 1 failed (w11 rough wall edge, fixed forward in d230cfca; re-run in the 400-401 batch); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
