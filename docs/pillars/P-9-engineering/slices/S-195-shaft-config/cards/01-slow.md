# 1 — The slow config

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-195-Req-1](../requirements.md#s-195-req-1). Time `outdoor_dungeon-30-0` seed by seed; split its seeds across workers as step 183 shares them, and name the slow seeds' cause.

## Done when
- [x] Per-seed times named; the file alone with `-n auto` timed before and after (three runs); the same assertions.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 183's archive has the split.

## Result
✔ d2c07459 · quick ✔ 4209 passed; gate and full: lead batch; full ✔ 5961 passed (lead batch `749ff71e`)
