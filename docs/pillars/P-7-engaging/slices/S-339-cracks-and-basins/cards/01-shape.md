# 1 — Cracks, basins and the channel

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-339-Req-1](../requirements.md#s-339-req-1), [S-339-Req-2](../requirements.md#s-339-req-2), [S-339-Req-3](../requirements.md#s-339-req-3). Draw a fissure along a jagged path (kinks, a taper to each end, a fork now and then) with its rim held; keep it straight where the room's builder race is a giant (step 327's race scale) and the room is a forge. Shape a pool's outline by its District's build quality (the finish words steps 281 and 327 read: a well-built hall's basin regular, a rough warren's or ruin's an uneven dug pit). Find why lava_forge seed 2 room_6 has no channel under its bridge (did a later merge move the layout?) and fix the placement, or move 328.4's link to a seed that has one if the layout honestly moved.

## Done when
- [x] Fissures over lava_forge and mine_delve seeds 1-40: kinked vs straight counts (straight only in giant forges), in the commit; pool outlines by District finish over raced seeds 2001-2040; channels under bridges counted, the 328.4 link showing one; the walk gate reaches what it did; the lava, semantics and room layout tests in full; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 327 and 328 archives.

## Result
✔ 8f0691ee, fea4b266, 29785281, ed53c803 · quick ✔ 5051 passed (2 fixed after, green in the full run of the 109 pool and geometry files, 4613 passed); gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
