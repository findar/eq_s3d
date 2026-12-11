# 1 — Door width by race

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-406-Req-1](../requirements.md#s-406-req-1). Make a raced room's doorway its race's width; a corridor stays 3 H and its mouth (step 392's splay) widens or narrows to the doorway flush. Keep step 391's corner margins and step 401's door places.

## Done when
- [ ] Median doorway width in H by race, before and after, against stock's, over seeds 1-20 (moderate, 12 rooms, home theme), on the built mesh by step 394's measure; the gate's walk and quality checks over the same draws; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 394's design (field 6) and step 395's values; steps 391's and 392's archives (door places, mouths); the room corpus budget (step 405); never loosen a check or swap a seed.

## Result
✔ 273a00b8, c99ab176 · quick ✔ 5362 passed; gate and full: lead batch; batch 6bd5145c gate ✔ 855 passed, full ✔ 7592 passed
