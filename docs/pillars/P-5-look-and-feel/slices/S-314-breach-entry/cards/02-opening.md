# 2 — Broken opening

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-314-Req-2](../requirements.md#s-314-req-2). Make the breach's opening in the host's wall read as broken through: an uneven outline (jagged jambs, a ragged head), not a clean rectangle, with the walk gate's headroom and width kept. Read how stock shows a broken wall (read only) before choosing.

## Done when
- [x] The same builds: every breach opening's outline is uneven (a measure in the commit), its walkable width and headroom at least what they were; the walk gate reaches what it did; the geometry tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 31's and step 281's archives.

## Result
✔ ac94f4f3 ff33e88f · quick ✔ 4941 passed (1 failed on the base too: test_edits_outdoor short joined climb); gate and full ✔ 7166 passed (lead batch `c6a48746`)
