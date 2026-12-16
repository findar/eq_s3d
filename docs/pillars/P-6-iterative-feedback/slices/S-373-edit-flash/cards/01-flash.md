# 1 — Flash and fade the edit tint

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-373-Req-1](../requirements.md#s-373-req-1), [S-373-Req-2](../requirements.md#s-373-req-2). Fade the highlight group's opacity from full to none over about 2 s after an accepted edit (an animation in the render loop), then clear it; a way to see it again (the notes' room names flash it on click). Draw a corridor's tint only on its floor strips with depth test on, so it never shows through a wall; drop the doorway slabs (seed 80 classic, 80.1's edit).

## Done when
- [x] Seed 80 classic (80.1's edit) and plain seed 1 (`make room 0 bigger`): screenshots at 0 s, 1 s and 3 s after Apply in the commit (full, fading, gone); no tint through a wall; `cd web; npx vite build` and the web tests pass.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 80's tint (`drawTint`, the edit sidecar's strips); step 370 also edits `scene.ts` (merge master first).

## Result
✔ ac33f985 · quick ✔ 5157 passed; gate and full: lead batch; full ✔ 7367 passed (lead batch `95e10a91`)
