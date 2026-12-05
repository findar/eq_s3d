# 1 — Scanline

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-230-Req-1](../requirements.md#s-230-req-1). Answer an Outline's containment for a regular grid by row spans (each Cell's edges crossing each row) instead of per point, and use it in `check_features`, keeping every verdict and every `contains` answer the same.

## Done when
- [ ] `check_features` over rough seeds 1-5 profiled alone before and after; the grid form against `contains` on every point of the 1200 rooms of seeds 1-40 (corners and edges included); step 221's 290 verdicts identical; the outline and walk-gate tests in full.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 215 and 221's archives have the benches and the identity checks.

## Result
