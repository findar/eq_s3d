# 1 — Walls on shared edges

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-326-Req-1](../requirements.md#s-326-req-1). `_seam_joins` tests walls only across seams, so a wall standing on uncut ground doesn't stop the flood. Make a solid face that crosses a player's body over a shared edge block that join, as step 83's wall test does across seams, with no change for meshes without such walls.

## Done when
- [x] A test: a flat ground with an invisible wall standing on it (ground uncut beneath) floods only one side; every existing build floods what it did (reach counts over the step 83 builds before and after, in the commit); the traverse tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 83's archive (walls across seams); [S-324 design](../../S-324-zone-line-walls/design.md).

## Result
✔ f4c9b50f · quick ✔ 4944 passed (1 failing on master too); gate and full ✔ 7166 passed (lead batch `c6a48746`)
