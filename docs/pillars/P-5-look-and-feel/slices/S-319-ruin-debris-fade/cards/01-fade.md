# 1 — Fade the debris

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-319-Req-1](../requirements.md#s-319-req-1). Draw a ruin band's debris as a density falling off with distance from the doorway (heaviest at the door, thinning to none), with a ragged edge, not an even band with a sharp line. Start from raced seed 2005 (mine_delve,temple sequential, graph moderate 12).

## Done when
- [x] Seed 2005 and the ruin bands over seeds 2001-2040: debris density by distance from the door (a curve in the commit), no straight band edge; the covered tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 281's archive; [blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate) (debris is a cause, so it may soften a built floor).

## Result
✔ 552e80e3 · quick ✔ 4938 passed (1 failed on the base too: test_edits_outdoor short joined climb); gate and full ✔ 7166 passed (lead batch `c6a48746`)
