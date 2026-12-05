# 1 — Wandering edges

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-248-Req-1](../requirements.md#s-248-req-1). Offset the value each ground rule thresholds by smooth value noise a few quads across (vectorised, no per-cell loop), so a boundary wanders over 2-4 quads; the slope rule for rock stays exact where the face is steep; same seed, same ground. Show first that only ground material assignments (and their texture entries) change, then recapture the goldens.

## Done when
- [x] Wilderness seeds 224 and 31337 before and after: the share of each material within 2 % of before, the boundary's run along one grid axis (straight steps of 3+ quads) down and named; only TER material ids and texture entries differ; the wilderness and golden tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design.md "Fallback"; [docs/LESSONS.md](../../../../../LESSONS.md) on per-cell loops.

## Result
✔ 10c10b65 · quick ✔ 4597 passed; wilderness and golden files in full 377 passed; gate and full: lead batch; full ✔ 6379 passed (lead batch `1df01e3e`)
