# 1 — Drifts by cause

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-343-Req-1](../requirements.md#s-343-req-1), [S-343-Req-2](../requirements.md#s-343-req-2). Replace the drift noise with a cause field in world space: distance to the walked lines between a room's doors (heavy on them), nearness to walls and corners (piles), a low-frequency domain-warped noise for lobes (no high-frequency mottle); sample the same field on every level of a stair tower and on stair flights. Measure the blob count and edge length per room before and after.

## Done when
- [ ] Seed 2031 and raced seeds 2001-2040: dirt share per landing and per flight of every stair tower (none bare after unless the field says so), small-blob count per room before and after, in the commit; the covered tests in full; goldens recaptured with what moved named.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 338's archive (blend grid, `_fade_faces`).

## Result

✔ 867d45d5 · quick ✔ 5106 passed; gate and full: lead batch (seed 2031 tower: 21 of 27 levels bare → every level 0.45-0.62; small patches 16 → 5 mine/temple, 16 → 13 warren/temple)
