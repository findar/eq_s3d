# 1 — Edits

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-332-Req-1](../requirements.md#s-332-req-1), [S-332-Req-2](../requirements.md#s-332-req-2). Name basins, slime pools and fissures as edit region kinds (words and the op), re-seat them as lava is; make `solvable` treat a secret room behind a panel as a place a key may not go (or refuse the lock).

## Done when
- [x] Tests: each pool kind added and removed by an edit on a real build; an `add_lock` on a build with a secret room never seats the key behind it; the edits tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 328 and 329 archives.

## Result
✔ 3d1bc673 · quick ✔ 5051 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
