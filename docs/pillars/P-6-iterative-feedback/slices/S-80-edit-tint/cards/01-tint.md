# 1 — Tint shape

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-80-Req-1](../requirements.md#s-80-req-1). Tint the room's own floor outline and the corridors an edit changed.

## Done when
- [x] Tests: a classic and a city edit tint their room's outline and its corridors; `cd web; npx vite build` clean.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 77 edits `web/src/main.ts` and the start-up of `web/src/scene.ts`; touch only the tint.

## Result
✔ b0f4dab9 (step 50; no change here, archive decision 2) · quick ✔ 3869 passed; gate and full: lead batch
