# 2 — Lava bed joins

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-252-Req-1](../requirements.md#s-252-req-1). Join a lava pit's bed to its sides edge to edge (shared vertices along the bottom rim), no T-junctions.

## Done when
- [x] Lava_forge seeds 1-20: every bed edge shared with a side face; `tests/test_lava_pools.py` in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 246's archive.

## Result
✔ 6e789b88 · quick ✔ 4621 passed; gate ✔ 815 passed; full: lead batch; full ✔ 6396 passed (lead batch `4d64990e`)
