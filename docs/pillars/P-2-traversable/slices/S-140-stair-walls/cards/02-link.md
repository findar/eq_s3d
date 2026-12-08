# 2 — Spiral test link

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-140-Req-1](../requirements.md#s-140-req-1). Find a seed on current master whose dungeon builds a spiral, and point 117.3's "Link to test" and room names at it.

## Done when
- [x] 117.3's link builds a spiral between the rooms it names (checked by a build on the branch, said in the commit message); `python scripts/check_links.py` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 00d67a7e · quick ✔ 4124 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
