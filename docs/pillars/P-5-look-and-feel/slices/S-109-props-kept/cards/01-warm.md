# 1 — Pause the warm

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-109-Req-1](../requirements.md#s-109-req-1). Let an open run ahead of the warm, then resume it.

## Done when
- [x] Timings on a fresh server: open and reroll at once, right as a build is shown, before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 7d0eb597 · shown then opened at once: open 0.60 to 0.29 s, reroll ends at the same time after the show (2.07 to 2.37 s after the open) · quick ✔ 4042 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`)
