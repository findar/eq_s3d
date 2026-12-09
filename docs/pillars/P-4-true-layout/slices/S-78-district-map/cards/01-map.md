# 1 — Stacked and wrapping Districts

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-78-Req-1](../requirements.md#s-78-req-1) and [S-78-Req-2](../requirements.md#s-78-req-2). Give `DistrictPiece` its height so the upper room owns a stacked spot; keep regions apart and labels off the legend.

## Done when
- [x] Tests: a stacked pair gives the upper District the spot; over districted seeds 1-40 no regions overlap and no label meets the legend (counts in the commit).
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 60c9536f · quick ✔ 3870 passed; full ✔ 5561 passed (lead batch `c4e06901`)
