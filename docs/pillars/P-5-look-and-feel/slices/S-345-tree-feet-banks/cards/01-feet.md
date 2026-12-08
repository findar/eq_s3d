# 1 — Tree feet and banks

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-345-Req-1](../requirements.md#s-345-req-1), [S-345-Req-2](../requirements.md#s-345-req-2). At seeds 31337 and 224 find what lays the square under a tree (a quad's material set by the tree's cell, a blend weight not written there, the grove floor) and make it fade through the per-vertex blend as the ground does, ragged and off the grid. Steepen the river's banks (stock rivers: the Karanas, Misty Thicket, Rathe Mountains; read only) while a player can still walk out of the water (the walk gate's slope cap).

## Done when
- [x] Seeds 31337 and 224: trees standing on a hard-edged square before and after (none after); bank slope from the water line to the top (median and the steepest) before and after, under the walk gate's cap, in the commit; the walk gate reaches what it did; the wilderness and vegetation tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 334 first (it owns the ground blend in build.py); steps 248 and 268 archives.

## Result
✔ 4c2acccd · quick ✔ 5075 passed; gate and full: lead batch
