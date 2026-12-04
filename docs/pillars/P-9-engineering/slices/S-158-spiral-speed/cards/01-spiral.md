# 1 — Spiral clears

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-158-Req-1](../requirements.md#s-158-req-1). Profile the 24-room dramatic set, then vectorise `spiral_clears`' per-point loops with numpy, keeping every answer.

## Done when
- [x] The 24-room dramatic set and step 120's 1440-zone sweep timed before and after, alone under the heavy lock; 1440 of 1440 layouts identical (spec hash).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 154's archive has the sweep and timing scripts.

## Result
✔ 52e578c8 · 1440 of 1440 identical; sweep 270 -> 230 s · quick ✔ 4152 passed; gate and full: lead batch; full ✔ 5874 passed (lead batch `095e9248`)
