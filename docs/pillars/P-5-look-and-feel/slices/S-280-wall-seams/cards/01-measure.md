# 1 — Measure wall seams

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-280-Req-1](../requirements.md#s-280-req-1). Raster each wall plane at a door (as step 249 rasters floors) and measure where its texture changes against the door's line; run it over dungeon, cave and warren graph seeds 1-10 at 12 rooms and report how far each wall seam sits from its door; if any sits off the door line, fix where the wall's texture is picked.

## Done when
- [x] The measure (a test on a hand-made two-room case with the seam on the door and one off it); the sweep in the commit (wall seams per build and their distance from the door line); any fix named with before and after; the transitions and geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 249's archive (the floor raster).

## Result
✔ 7950e2c0 · quick ✔ 4735 passed; related files in full 169 passed; gate and full: lead batch; full ✔ 6543 passed (lead batch `65a1bb50`)
