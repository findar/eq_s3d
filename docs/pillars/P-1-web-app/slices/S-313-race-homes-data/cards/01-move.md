# 1 — Move the table

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-313-Req-1](../requirements.md#s-313-req-1). Move `RACE_HOME_THEME` to a `[races]` table in `rules/topology/themes.toml`, read once, so a new race's home is set without a code change; every race keeps the home it has today.

## Done when
- [x] Every race's home before and after is the same (a test); the planner and expand tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 46's archive.

## Result
✔ already landed in step 48 (7a2599eb), no code change · test_planner 222 passed · quick ✔ 4888 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
