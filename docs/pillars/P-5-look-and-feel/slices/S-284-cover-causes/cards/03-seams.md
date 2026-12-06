# 3 — Seam check

Index entry: [`tasks.md`](../tasks.md) task 3.

## Goal
[S-284-Req-1](../requirements.md#s-284-req-1). A check over a build's floors: every built-to-natural floor seam is on a door line or a slope break, or on a covered material at a cause (step 278's design, follow-up 5); run it over dungeon, cave and warren graph seeds 1-10 and raced graph seeds 2001-2010.

## Done when
- [x] The check passes on every seed named (counts of seams by kind in the commit); a hand-made seam in a room's middle fails it (a test); the covered floor tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 280's wall seam measure (the raster); step 278's design.

## Result
✔ 52fcfa8a · quick ✔ 4836 passed; related files in full 235 passed; gate and full: lead batch; full ✔ 6641 passed (lead batch `2b68979b`)
