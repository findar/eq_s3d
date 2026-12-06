# 1 — Read outdoor meshes

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-297-Req-1](../requirements.md#s-297-req-1). Let `analyzer.floor_seams` read an outdoor dungeon's built mesh (the outdoor backend in `generators/outdoor_dungeon.py`), so the same classes (door, cover, slope, off) come out for it; the host ground's own blend is not a floor seam.

## Done when
- [x] Outdoor dungeon seeds 1-5 (the sweep's `--outdoor` settings): seam counts by class per build (in the commit), any `off` seam named and either fixed or filed; a test on one outdoor build; the analyzer and floor seam tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 291's and step 294's archives.

## Result
✔ 0576758e · seeds 1-5: door 1 each, off 0; floor seam files 83 passed (full); quick ✔ 4864 passed; gate and full: lead batch; full ✔ 6674 passed (lead batch `90db38d5`)
