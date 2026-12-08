# 2 — Move, then drop

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-109-Req-2](../requirements.md#s-109-req-2). Try a Prop that cuts floor at the next spot its rule allows before dropping it.

## Done when
- [x] Props dropped per build before and after over seeds 1-40 of dungeon, cave and temple; every build passes the gate; same seed same Props.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 3f495e83 · seeds 1-40 of dungeon, cave, temple: 0 cut before and after, all 120 pass the gate, same Props; pinned outdoor dungeon cut 1 to moved 1 · quick ✔ 4042 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
