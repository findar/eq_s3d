# 1 — Dry grass picture

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-257-Req-1](../requirements.md#s-257-req-1). Give dry grass its own look under the library provider: another vendored picture already in the library if one fits, else the grass picture recoloured (drier hue, less saturation, a lighter value) at load; credit any new vendored art as the project's rules say.

## Done when
- [x] A library-textured wilderness: grass and drygrass textures differ by a mean colour distance named in the commit (now about the tint's); the texture and library tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 241's archive (library first).

## Result
✔ d3d3a80d + goldens · quick ✔ 4627 passed; gate and full: lead batch; full ✔ 6419 passed (lead batch `971bdaef`)
