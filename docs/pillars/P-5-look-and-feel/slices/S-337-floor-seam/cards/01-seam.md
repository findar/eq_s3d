# 1 — Hide the seam

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-337-Req-1](../requirements.md#s-337-req-1). At seed 2031 find the line between rooms 5 and 2: a different material or variant each side, a UV phase break (each floor's UV origin its own), a tile cut mid-tile at the boundary, or a height step. Fix the cause: one material keeps one world-space UV phase across every floor it covers, and a change of floor (where one is meant) falls on a tile joint ([blend by material](../../../../../LESSONS.md#design-calls-already-settled-dont-relitigate): built floors cut hard, but on a joint).

## Done when
- [x] Seed 2031 and graph moderate 12 seeds 1-10: per pair of joined floors of one material, the UV phase gap before and after (0 after), in the commit; the texture and geometry tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 292, 296 and 317 archives (room and corridor floor grids).

## Result
✔ `972fbdc4`, `c4c8259b` · quick ✔ 5040 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
