# 1 — Break the repeat

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-317-Req-1](../requirements.md#s-317-req-1). Make the recipe floor textures (tile, flagstone, covered and rubble floors) less easy to spot as a repeat: more per-tile variation (wear, stain, chips, colour and size jitter drawn per tile from the seed), a larger repeat, or variant textures, measured by a repeat score (for example the autocorrelation peak over a tiled 3x3) before and after. Read how stock breaks its repeats (read only) first.

## Done when
- [x] The repeat score per floor recipe before and after (in the commit), every texture still tiling seamlessly (a test); the texture tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 3's archive (recipes); `generators/textures/recipes.py`.

## Result
✔ 91074799, 3c34a6b4 · quick ✔ 4895 passed (4884 + the 11 recaptured goldens, rerun green); changed-module files in full 412 passed; gate and full ✔ 7166 passed (lead batch `c6a48746`)
