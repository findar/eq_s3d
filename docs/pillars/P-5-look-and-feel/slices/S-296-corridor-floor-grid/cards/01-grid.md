# 1 — Grid from the door

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-296-Req-1](../requirements.md#s-296-req-1). Lay a built corridor's floor UVs so that, where it meets a room of the same floor material, its tiles continue the room's grid across the door line (pick one end's room when the two ends differ). Natural floors keep the world grid.

## Done when
- [x] Raced graph moderate 12 and 16, seeds 2001-2010, and dungeon seeds 1-10: at every door where a built corridor and its room share a floor material, the tile grid lines meet across the door line (count in the commit); step 292's band depths unchanged; `analyzer.floor_seams` classes unchanged; the walk gate reaches what it did; the geometry and covered tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 292's archive; [LESSONS](../../../../../LESSONS.md) (blend by material).

## Result
✔ 84507ac5, e9bcda68 · grids meet at 136 of 262 shared-material doors (was 0), the other 126 all a corridor's to-door where both rooms share its material (lead decision: one grid a corridor, as the Goal says; accepted 2026-12-06); floor_seams and walk gate identical 30 of 30; 12 .eqg goldens recaptured · quick ✔ 4864 passed; related files 2285 passed; gate and full: lead batch; full ✔ 6674 passed (lead batch `90db38d5`)
