# 1 — Cut where it crosses

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-263-Req-1](../requirements.md#s-263-req-1). Cut each door from the corridor as built (its strip where it crosses the wall plane, its built heading), not the planned one, and keep the outline room's throat on that door, so every door fits and step 256's trim applies to all.

## Done when
- [x] Cave and warren graph seeds 1-10 and warren dragon seed 139951793: every door within 0.05 u of its corridor's edges at the plane, `fits` true for all, no corridor face inside a room; the floor-joins, outline and walk-gate tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 256's archive (the throat failure when this was tried).

## Result
✔ 8edd646d · quick ✔ 4649 passed; gate and full: lead batch; full ✔ 6442 passed (lead batch `fdf1d52b`)
