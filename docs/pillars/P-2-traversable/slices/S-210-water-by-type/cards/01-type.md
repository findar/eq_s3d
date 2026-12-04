# 1 — Water by type

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-210-Req-1](../requirements.md#s-210-req-1). Keep each EQTZ area's type, read an area as water where the server does (its type, as zone-utilities' `awater` reads it, not only an `AWT` name), and re-run `stair_survey` where a water figure moves.

## Done when
- [x] Every EQTZ zone's water areas before and after, against the server's `.wtr` (step 206's comparison); the survey's water figures before and after; a test from one zone's numbers (no client or server map committed).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 206's archive has the comparison.

## Result
✔ 17d9bdc0 · water 105/119 -> 119/119 vs .wtr; elddar, steppes gain water, no shaft · quick ✔ 4246 passed; gate and full: lead batch; full ✔ 6006 passed (lead batch `da24eab6`)
