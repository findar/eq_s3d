# 1 — Room layouts

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-168-Req-1](../requirements.md#s-168-req-1). Profile `_by_wall` and `_path` on the 24-room dramatic set and vectorise or cache their repeated work, keeping every layout byte-identical.

## Done when
- [x] The 24-room dramatic set and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 154, 158 and 162's archives have the sweep and timing scripts.

## Result
✔ f6862692 · quick ✔ 4159 passed; gate and full: lead batch; full ✔ 5885 passed (lead batch `2f9e8aea`)
