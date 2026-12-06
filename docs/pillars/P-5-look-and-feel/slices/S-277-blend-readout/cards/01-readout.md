# 1 — Show the blend

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-277-Req-1](../requirements.md#s-277-req-1). Where the page lists the build's textures, show a blend entry as its two textures ("grass to dirt") with its mode, reading the manifest's `blend` field; other entries as today.

## Done when
- [x] A blend wilderness's readout names both textures of each blend (a unit test on the readout); `cd web; npx vite build`; the web tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 272's archive (the manifest's `blend` field).

## Result
✔ 87af50d8 · web tests 94 passed; quick ✔ 4720 passed; gate and full: lead batch; full ✔ 6504 passed (lead batch `621796e9`)
