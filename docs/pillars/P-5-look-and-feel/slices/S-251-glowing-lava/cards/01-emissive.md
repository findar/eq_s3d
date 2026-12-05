# 1 — Emissive lava

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-251-Req-1](../requirements.md#s-251-req-1). Give the GLB's lava materials (`liquid_lava` and any `*_lava*` surface) an emissive factor and texture so three.js draws them lit in the dark; the `.eqg` unchanged.

## Done when
- [x] A lava_forge build's GLB has an emissive lava material and the `.eqg` bytes (less the footer) are unchanged; the GLB tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 224 added the GLB sampler the same way.

## Result
✔ fb662a1b · quick ✔ 4600 passed; gate and full: lead batch; full ✔ 6379 passed (lead batch `1df01e3e`)
