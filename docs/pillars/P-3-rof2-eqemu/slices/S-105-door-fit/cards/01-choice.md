# 1 — Door choice by shape

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-105-Req-1](../requirements.md#s-105-req-1). Rank door models by how well their width and height both fit the doorway; set `size` so the door spans the width and stands no taller than the opening, and say what's left for the doorway's shape.

## Done when
- [x] Over the 12 themes and every race, the largest `size` and the door-to-opening height ratio, before and after; a test for the giant's 66-wide doorway.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- P-5-55 (the doorway's own 5:6 shape) is geometry; measure it here and file what a square doorway would change rather than changing corridor heights.

## Result

✔ a16060b9 · quick ✔ 4041 passed; gate and full: lead batch. Largest size 824 -> 660; fortress giant KNDOOR102 660 -> CDDOOR102 330; height ratio 1.03-1.20 -> 1.03-1.27.
