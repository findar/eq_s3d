# 1 — Grid from the walls

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-292-Req-1](../requirements.md#s-292-req-1). Lay a built room's floor UVs from its own wall corner, so a whole tile meets each wall, and let step 288's one-row band be exactly one tile deep. Natural floors keep the world grid (their blends need it).

## Done when
- [ ] Raced graph moderate 12 and 16, seeds 2001-2010: every covered band 20-40 u deep or exactly one tile (counts in the commit, against step 288's 22 of 35); a corridor's floor still meets its room's with no visible seam beyond the door line (`analyzer.floor_seams` unchanged classes); the walk gate reaches what it did; the geometry and covered tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 288's archive; [LESSONS](../../../../../LESSONS.md) (blend by material).

## Result
