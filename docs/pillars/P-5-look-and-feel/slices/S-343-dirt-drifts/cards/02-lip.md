# 2 — Lip and fall

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-343-Req-3](../requirements.md#s-343-req-3). A laid tile floor that ends against a natural floor gets a lip (0.25 to 0.5 u up, a bevelled tile edge, walkable: under the agent's step); a spill over tiles falls as an exponential from the door (stark, then quickly gone); find what bands it now (the 6 u blend grid's linear steps) and refine the grid where the weight changes fast, so no band shows.

## Done when
- [ ] Seed 2005 room_3 and raced seeds 2001-2010: the largest weight step between neighbouring vertices before and after, lips placed (count, height), in the commit; the walk gate reaches what it did; the geometry and traverse tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Task 1 first (shared files).

## Result

✔ dfcca0c6, 0fc4d3c8, b19575e2 · quick ✔ 5106 passed; gate and full: lead batch (spill step 0.30 → 0.10 at seed 2005, 0.41 → 0.11 at 2009; lip 0.35 u)
