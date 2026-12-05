# 1 — Nearest pixels

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-224-Req-1](../requirements.md#s-224-req-1). Give `library` materials a nearest-neighbour magnification sampler in the GLB (mipmaps kept for distance) and make the viewer honour it; name the pack PNG in each library entry of the Texture_Manifest.

## Done when
- [x] A wilderness GLB's `wild_*` samplers read nearest and its other materials unchanged; the manifest names each library PNG; the export and texture tests; `cd web; npx vite build`; golden changes named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 219's archive has the mapping. Step 223 edits web/src's Controls at the same time; touch only texture filtering.

## Result
✔ 0b5d7b0b · quick ✔ 4344 passed (test_version_reports_loaded_build failed in the run when a commit moved HEAD mid-run; passes alone); gate and full: lead batch. No golden changes.
