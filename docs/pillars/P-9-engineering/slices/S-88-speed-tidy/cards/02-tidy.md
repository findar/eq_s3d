# 2 — Surveys and slow tests

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-88-Req-2](../requirements.md#s-88-req-2). Make `water_regions` call `site_survey.regions_of` and fix its docstrings; split the two slow tests per case.

## Done when
- [x] Stair survey counts unchanged over the 42 dungeons; the longest of those tests' cases in the commit (under 15 s), same cases and checks.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 7207df6e · quick ✔ 3902 passed; gate and full: lead batch; full ✔ 5666 passed (lead batch `6755bb7b`)
