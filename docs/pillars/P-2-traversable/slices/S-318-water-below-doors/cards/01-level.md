# 1 — Keep water below doors

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-318-Req-1](../requirements.md#s-318-req-1). Find seed 2031's room 4 (mine_delve,temple sequential, graph moderate 12) and every room whose water surface is above a floor it touches. Cap a room's water below every adjacent floor (doorway, corridor end, landing), or, where the water must stand higher, enter it by water (the corridor itself flooded to the same level) or from a ledge well above it.

## Done when
- [x] Graph and raced builds, seeds 1-10 and 2001-2040: rooms with water above an adjacent floor before and after (zero after), in the commit, with a test; the walk gate reaches what it did; the geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 125's and step 139's archives (water feeds and sources).

## Result
✔ 0aaec98c..26f55af9 (merged dda7b45b) · quick ✔ 4978 passed (1 fails on master too); f9 hewn mine_delve fails (archive Follow-ups); gate and full: lead batch
