# 1 — Find and fix the spindle

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-357-Req-1](../requirements.md#s-357-req-1). At cave seed 17 (decor normal) find what the spindle is (a hanging model turned over by step 348 against a wall, a column scaled into the wall, or geometry) and fix the cause: a hanging prop keeps its whole footprint under open ceiling, clear of walls.

## Done when
- [x] Cave and fortress seeds 1-40 (decor normal): hanging and column props within 1 u of a wall before and after (none after), in the commit; the decor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 348's archive (hanging turned over, columns scaled).

## Result
✔ 5869cf4b · quick ✔ 5135 passed; decor files 302 passed (goldens unchanged, none recaptured); gate ✔ 815 passed; full ✔ 7333 passed (lead batch `2db70742`)
