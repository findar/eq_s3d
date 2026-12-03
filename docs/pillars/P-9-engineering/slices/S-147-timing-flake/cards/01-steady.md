# 1 — Steady timing

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-147-Req-1](../requirements.md#s-147-req-1). Measure the recipe textures' added cost the way steady timing tests here do (interleaved best of N against a baseline, or CPU time), keeping the 2 s budget.

## Done when
- [ ] The test's reading over 5 full runs' worth of load (or alone and under a loaded `-n auto` quick tier, 5 times each) before and after; the budget unchanged.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 95's archive (steady tests) has the pattern.

## Result
