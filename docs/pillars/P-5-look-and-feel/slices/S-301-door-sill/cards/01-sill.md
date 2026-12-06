# 1 — Lay a sill

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-301-Req-1](../requirements.md#s-301-req-1). Where a built corridor's floor grid doesn't meet its room's at a door, lay a narrow sill (a strip of a threshold stone, or the room's trim, about a tile deep) on the door line, flush with the floor, so the grid change sits on a laid edge as in stock built doorways. Survey a few stock built dungeons first for what lies there.

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2010, and dungeon seeds 1-10: every far door where the grid jumps has a sill, none where the grids meet (counts in the commit); the floor stays flush (the walk gate reaches what it did); `analyzer.floor_seams` classes unchanged; the geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 296's archive; step 247's design (stock doorways); [LESSONS](../../../../../LESSONS.md) (blend by material).

## Result
✔ 5aff93b4, aa7d63c5 · sills at 153 of 153 far doors where the grid jumps (all to-doors), 725 other doors unchanged; floor_seams and walk gate identical 30 of 30; 12 .eqg goldens and 3 geometry hashes recaptured · quick ✔ 4868 passed; related files 2168 passed; gate and full: lead batch
