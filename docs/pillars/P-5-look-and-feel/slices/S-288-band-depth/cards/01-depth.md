# 1 — Fit the band

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-288-Req-1](../requirements.md#s-288-req-1). Keep a band's depth near stock's (about 20-40 u): two whole-tile rows where tiles are small, one row at the heavier cover where two rows would run past it; whole tiles always.

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2010: every band 20-40 u deep or one tile where a tile is deeper (depths by tile size in the commit), door row at the heavier cover; the walk gate reaches what it did; the covered floor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 284's archive (decision 4).

## Result
✔ a0859f00 · 28.1 u bands one row, 15.0-42.4 u (was 42.4-70.0); 22 of 35 in 20-40 u, the rest at the grid line nearest 29 u (the grid is the world's; accepted by the lead, archive decision 3) · quick ✔ 4851 passed; related 81 passed; gate and full: lead batch; full ✔ 6665 passed (lead batch `375f5ffe`)
