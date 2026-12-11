# 1 — Head room read over the dais

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-410-Req-1](../requirements.md#s-410-req-1). Read the drop and lift over the dais's own cells (plus a player's reach), not a 16 u square round it that takes in the wall, so a low room's wall dais is kept when there is head room over it.

## Done when
- [x] Dais rate in low rooms (15-18 u) against taller rooms, by wall style, before and after over seeds 1-20 (moderate, 12 rooms, features normal); the least head room over any dais before and after; the gate's walk and quality checks; `pytest tests/test_features_sweep.py -k f9` passes unchanged; quick tier green; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 397's and 407's archives (`DAIS_LOW_H`, the dais yields to cuts and basins); never loosen a check or swap a seed.

## Result
✔ 440fd44b · quick ✔ 5366 passed; gate and full: lead batch; batch 60d39736 gate ✔ 855 passed, full ✔ 7602 passed
