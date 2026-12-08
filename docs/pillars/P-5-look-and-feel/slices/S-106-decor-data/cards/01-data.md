# 1 — Tags and scale

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-106-Req-1](../requirements.md#s-106-req-1). Retag VSPBLOCK301 by what it is; find why GENMETCRATE700 reaches twice stock size and fix it at the cause.

## Done when
- [x] Decor bytes that move, by theme and seed (seeds 1-20), named; recaptured goldens listed; GENMETCRATE700's largest scale before and after.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ f032ae1f be8a5683 · quick ✔ 4042 passed; gate ✔ 815 passed; full ✔ 7317 passed (lead batch `90823c9a`; its 1 failure, `test_elevation_grade_cap`, was the master bug step 351 fixed, passed in lead batch `df5af516`). Retag moves 94 of 300 builds, with the scale 280; TOMB recaptured; GENMETCRATE700 0.5 → 0.25. Band fix ✔ d1f8c8c4 · quick ✔ 4042 passed; test_decor_bands ✔ 213 passed; dungeon furniture median 0.167 → 0.111
