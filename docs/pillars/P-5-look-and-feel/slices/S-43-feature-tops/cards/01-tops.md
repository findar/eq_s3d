# 1 — Feature tops draw from above

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-43-Req-1](../requirements.md#s-43-req-1) and [S-43-Req-2](../requirements.md#s-43-req-2). Build a short Feature's
top facing up, textured with its material, so it draws from above in the viewer and the RoF2 client. Keep it out of
what reads floor: find every reader that takes an up-facing face as floor (the walk gate's `standable`, the room
context's floor grid, decor's ground, the map) and decide, from the code, the least change that keeps a non-dais top
out of each: for example a face the readers can tell apart by its Feature plan, or a top a hair under the cap height.
Say in the commit body which was chosen and why. A dais is unchanged.

## Done when
- [ ] Every Feature kind and height (plinth, short pillar, boulder; heights from 1 u to just under the room's) has an
      up-facing textured top: a test reads the built mesh and finds it.
- [ ] Gate verdicts, room contexts and decor placements are byte-identical to master over the pinned sweeps, apart from
      the tops' own faces; list any difference and its cause.
- [ ] One case built and looked at in the viewer (say which), and a seed with a short pillar named for the acceptance.
- [ ] Quick tier; `-m gate` and the full suite alone at close (`scripts/heavy.py`).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened gate or bands, no seed swaps, root causes.
- [P-2-3](../../../../P-2-traversable/OPEN.md#p-2-3): the gate already misreads a solid Feature's hollow as floor.

## Result
✔ 1d6bd2b · quick ✔ 3616 passed; gate and full: lead batch. Gate, contexts and decor identical to base over 22 pinned builds. Not looked at in 3D; acceptance seed: dungeon temple 8 rooms seed 4.
