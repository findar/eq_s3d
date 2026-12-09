# 2 — Race homes as rule data

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
The rule-data half of [S-70-Req-2](../requirements.md#s-70-req-2). Move `RACE_HOME_THEME` into a `[races]` table in `rules/topology/themes.toml`.

## Done when
- [x] Every race plans the same home before and after (a test over the table); a new race in the file needs no code.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 7a2599e (landed in step 48, S-48-names/2; verified here, no new code) · quick ✔ 3845 passed; full ✔ 5226 passed (lead batch `e1e05dd6`)
