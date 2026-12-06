# 1 — Settle the residual

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-270-Req-1](../requirements.md#s-270-req-1). Put a Z route's whole rise on a leg that can carry it (or snap a residual under the tolerance to zero), so no face exceeds 0.5 from rounding; rooms already consistent don't move.

## Done when
- [x] Dungeon, cave and warren graph seeds 1-10 at 12 and 20 rooms, moderate and dramatic: no corridor floor face over 0.5 (step 265's check); seed 7 corr_19 named; the layout and walk-gate tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on relaxing elevation.

## Result
✔ 2657cdd5 · quick ✔ 4691 passed; gate and full: lead batch; full ✔ 6478 passed (lead batch `43fb4add`)
