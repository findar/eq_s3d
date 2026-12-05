# 1 — Pool lights

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-253-Req-1](../requirements.md#s-253-req-1). For each lava region in the sidecar, add a warm point light over its surface in the viewer (a few at most per zone, range by the pool's size); none in a zone without lava.

## Done when
- [ ] A lava_forge build in the page has one light per pool and a plain dungeon none (a unit test on the light builder); `cd web; npx vite build`.
- [ ] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 246's archive has the regions; step 251's the emissive.

## Result
