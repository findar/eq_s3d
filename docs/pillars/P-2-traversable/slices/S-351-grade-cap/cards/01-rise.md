# 1 — Fix the rise

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-351-Req-1](../requirements.md#s-351-req-1). Reproduce the case (seed 0, city, n=19, flat, elevation off, mine_delve), find what gives two rooms 12.1 u apart over a 22 u run with elevation off (a level or district height, a stair, a relax that skips a loop edge), and fix it in the layout, not the test; pin the case as an `@example`.

## Done when
- [x] The case's rise before and after (in the commit); `test_elevation_grade_cap` with `--hypothesis-profile thorough` passes; the layout and property tests in full; the walk gate's first-try counts unchanged over graph moderate 12 seeds 1-40; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Lessons: "Bound elevation by the corridor run, and clamp loop edges too".

## Result
✔ a0c38612 · case rise 12.1 -> 9.6 u (cap 11.18); grade cap thorough 1 passed; first try 40/40 = 40/40; goldens and records unmoved; quick ✔ 5128 passed; gate ✔ 815 passed; full ✔ 7312 passed + 11 re-run alone (lead batch `df5af516`)
