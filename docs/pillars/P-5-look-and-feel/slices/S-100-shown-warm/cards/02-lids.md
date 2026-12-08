# 2 — Lids

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-100-Req-2](../requirements.md#s-100-req-2). Face a short pillar's and a plinth's lid up.

## Done when
- [x] A test that every lid's normal points up; gate verdicts over the temple builds unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 18535d99 · no mesh change (tops face up since step 43; archive decision 2), built-temple test · quick ✔ 4021 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
