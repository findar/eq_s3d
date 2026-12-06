# 2 — Preview the blend

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-268-Req-1](../requirements.md#s-268-req-1). Carry a blend material's second texture and the per-vertex weight into the GLB (a second texture and a vertex attribute), and mix them in the viewer's material (a small `onBeforeCompile` or node change), so the preview fades as the client would; other materials unchanged.

## Done when
- [x] A blend wilderness's GLB holds both textures and the weight (a test reading it back); the page draws the fade (a unit test on the material builder); `cd web; npx vite build`; the export and GLB tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 251's emissive lava (the last material change in the GLB).

## Result
✔ d33e9ad7 · quick ✔ 4706 passed; gate and full: lead batch; full ✔ 6478 passed (lead batch `43fb4add`)
