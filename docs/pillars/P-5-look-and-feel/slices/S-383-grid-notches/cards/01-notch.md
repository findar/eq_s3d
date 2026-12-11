# 1 — Keep the grid's notches

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-383-Req-1](../requirements.md#s-383-req-1). For the 32 grid rooms that fill to a Box, keep the notches clear of door collars (as step 355's fix kept facet corners: shrink a collar's take, move a notch, or let a corridor-tall passage stand in for the strip), without bringing back a strip or a lip.

## Done when
- [x] Shaped rooms that draw as a Box (of 490, step 355's sweep) before and after, doors with a strip and lips by a door before and after (no new ones), in the commit; the hewn and grid stock-measure tests (`test_walls_build` W11, `test_features_sweep` F9) passing; the outline tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 355's archive and its fix-forward (`FACET_CLEAR`, collars cut no Cells); the user's 350.2: a link must not change a room's box.

## Result
✔ fef6c4b5, 0cbfef43 · quick ✔ 5200 passed; gate and full: lead batch. Plain Boxes 32 → 2 (both voronoi), strips 0 → 0, lips by a door 188 → 188 (same doors); W11 hewn axis 0.662, F9 raised 0.098; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
