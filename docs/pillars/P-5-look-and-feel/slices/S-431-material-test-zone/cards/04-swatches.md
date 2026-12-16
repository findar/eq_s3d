# 4 — Gallery swatches you can judge

Index entry: [`tasks.md`](../tasks.md) task 4.

## Goal
The lead, looking at `/?gallery=material_test`: each tile showed a whole 80 u room from far above at a slant, small and dark, the texture barely visible, and the cut corridor stubs drew as long spikes. Make the gallery a texture-judging view ([S-431-Req-1](../requirements.md#s-431-req-1)): per material, a face-on, evenly lit close-up at real scale (a wall panel 2 player heights tall, a floor and a ceiling patch, a doorway frame from its corridor) beside a player-height marker, big enough to read the texture's detail and tiling, with no corridor stubs. Keep the whole-zone link.

## Done when
- [x] `python -m pytest tests/test_material_test_zone.py -q -n 0`: a swatch per material, each turned face on (a proper rotation), clipped with its UVs kept (real scale), and the gallery has a face tile per material.
- [x] Seen in the page on a local server (screenshot): swatches large, crisp, evenly lit, orange one-player bar, frames face on, no spikes.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch).

## Pitfalls
- [LESSONS](../../../../../LESSONS.md). The swatch is cut from the built GLB, not redrawn, so it shows the texture exactly as the zone draws it.

## Result
✔ 994b6be1 · quick ✔ 5610 passed; gate and full: lead batch; batch gate ✔ 855 passed (`727298d0`), full ✔ 7847 passed (`97fdeee4`)
