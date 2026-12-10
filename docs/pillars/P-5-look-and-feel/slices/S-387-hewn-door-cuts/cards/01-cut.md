# 1 — Cut hewn corners clear of doors

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-387-Req-1](../requirements.md#s-387-req-1). Where a hewn room's corner cut meets a door's collar, cut it at 45 degrees (as steps 383 and 385 do for grid and voronoi corners) so it can't slant in beside the door; keep hewn rooms' faceted look and stock bands everywhere else, low poly.

## Done when
- [x] Doors with a lip beside them (of 1066, step 355's sweep; the 13 named in step 386's archive, none or name each left), strips (none), and rooms drawn as a Box (none) before and after, in the commit; `test_walls_build` W11 and `test_features_sweep` F9 passing with hewn axis and raised in band; the outline tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 355's, 383's, 385's and 386's archives (`FACET_CLEAR`, `DOOR_RUN`, `_lip_beside`, the `s386/` sweep scripts in the scratch folder).

## Result
✔ 4b2f0343 · quick ✔ 5236 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
