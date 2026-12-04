# 1 — Drop flat steps

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-182-Req-1](../requirements.md#s-182-req-1). Drop steps whose upper tread isn't above the lower one before the chain walk, as `stair_well_survey` does, and guard the walk against a cycle.

## Done when
- [x] The survey over its `--eqg` default zones and thenest: finishes, the stairs found before and after on the zones that finished before (unchanged); a test that loops on master.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 177's archive names the filter.

## Result
✔ 700c606f · quick ✔ 4181 passed; gate and full: lead batch; full ✔ 5912 passed (lead batch `b33cb97f`)
