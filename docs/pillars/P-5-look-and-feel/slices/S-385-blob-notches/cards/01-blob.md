# 1 — Keep the blob's shape

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-385-Req-1](../requirements.md#s-385-req-1). Apply step 355's and 383's clearance rule to the voronoi style: its cut edges shrink back to stay 1 u clear of a door's floor instead of filling to a Box, low poly.

## Done when
- [x] Shaped rooms drawn as a Box (of 490, step 355's sweep; none after), doors with a strip and lips by a door (no new ones), in the commit; `test_walls_build` W11 and `test_features_sweep` F9 passing; the outline tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 355's and 383's archives (`FACET_CLEAR`, the grid corner rule, `s383/` scripts).

## Result
✔ 0c5c63f8, 92da69bf · quick ✔ 5212 passed; gate and full: lead batch. Plain Boxes 2 → 0, strips 0 → 0, lips by a door 188 → 116 (84 lose one, 12 gain one); W11 hewn axis 0.662, F9 raised 0.098.; batch 6f36c1cf gate ✔ 855 passed, full ✔ 7465 passed (1 fixed forward in 2a09a427)
