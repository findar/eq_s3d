# 1 — Full-size daises against the room's wall

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-407-Req-1](../requirements.md#s-407-req-1). Lay the dais against the room's floor edge on its chosen side (the Outline's wall, read from the grid's floor cells) before trying insets and smaller scales, so a shaped room's dais keeps its asked share. Keep the far-from-doors side order, door clearance and the low-room rise (step 397's `DAIS_LOW_H`).

## Done when
- [ ] Dais footprint as a share of its room, and the room survey's raised share, before and after, by wall style over seeds 1-20 (moderate, 12 rooms, features normal); the gate's walk and quality checks over the same draws; `pytest tests/test_features_sweep.py -k f9` and `tests/test_walls_build.py -k w11` pass unchanged; goldens and `python scripts/record_rooms.py` re-recorded with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 397's and 404's archives (low rooms keep a lower dais; hewn raised floor); the room corpus budget (step 405); never loosen a check or swap a seed.

## Result
✔ e3e42bfe, 565f4863, e3a476df · quick ✔ 5365 passed; gate and full: lead batch; batch 5cfe2e0a gate ✔ 855 passed, full ✔ 7595 passed
