# 1 — Hold the wall by a door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-386-Req-1](../requirements.md#s-386-req-1). Hold still the wall points just past each door's floor during the wander (as step 385 holds its corner cuts), for every style that wanders, so the wall leaves the door straight; keep the wander everywhere else, low poly.

## Done when
- [x] Doors with a lip beside them (of 1066, step 355's sweep; none or name each left), strips (none), and rooms drawn as a Box (none) before and after, in the commit; `test_walls_build` W11 and `test_features_sweep` F9 passing; the outline tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 355's, 383's and 385's archives (`FACET_CLEAR`, the wander pins, `s385/` scripts).

## Result
✔ 2a45a3d9, 145dbca9 · lips 116 → 13 (all hewn facet cuts, named in archive), strips 0, Boxes 0; quick ✔ 5226 passed; 16 files in full 667 passed; gate and full: lead batch; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
