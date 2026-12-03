# 1 — Steady timing

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-147-Req-1](../requirements.md#s-147-req-1). Measure the recipe textures' added cost the way steady timing tests here do (interleaved best of N against a baseline, or CPU time), keeping the 2 s budget.

## Done when
- [x] The test's reading over 5 full runs' worth of load (or alone and under a loaded `-n auto` quick tier, 5 times each) before and after; the budget unchanged.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 95's archive (steady tests) has the pattern.

## Result
✔ 6db073d2 · quick ✔ 4127 passed; gate and full: lead batch. Added cost alone 0.43-0.45 s wall to 0.42-0.44 s CPU; beside a quick tier 0.85-1.32 s wall to 0.70-0.77 s CPU; budget 2 s; full ✔ 5845 passed (lead batch `943f9eea`)
