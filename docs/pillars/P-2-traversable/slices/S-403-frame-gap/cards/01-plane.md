# 1 — One plane at every door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-403-Req-1](../requirements.md#s-403-req-1). Find where the door's wall plane is computed for each of the three (room outline, Transition, corridor end) and make them take one value, from the room's rounded outline, rather than rounding each on its own. Keep the exact-plane floor joins step 401 broke: they are the check that the fix is right. Pin the four seeds (kobold 14, ogre 9, froglok 18 home theme, and ogre 9 corr_8's gap) as a regression.

## Done when
- [x] The home-theme draws over seeds 1-20 (every race, moderate, 12 rooms; step 397's measure) pass the walk gate with no "no floor through the frame" reject, before and after counts in the commit; the regression passes and failed before.
- [x] `python scripts/record_rooms.py --check` and the goldens: unchanged, or each move named with why.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 401's archive (the failed corridor-cut rounding, about 50 floor-join tests); [`docs/LESSONS.md`](../../../../../LESSONS.md) on corridors meeting openings flush; never loosen a check or swap a seed.

## Result
✔ 3ad7a73b, 1896f9c9, e4689db6 · walk rejects 3 of 200 to 0 of 200 · quick ✔ 5346 passed; gate and full: lead batch; batch 6bfe19c0 gate ✔ 855 passed, full 7573 passed, 3 failed (f9 hewn plain and hewn mine_delve: P-5-307, step 404; tomb golden recaptured in ecabc05a); batch fde1f553 gate ✔ 855 passed, full ✔ 7576 passed
