# 1 — Move the light out of the rooms

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-377-Req-1](../requirements.md#s-377-req-1), [S-377-Req-2](../requirements.md#s-377-req-2), [S-377-Req-3](../requirements.md#s-377-req-3). Lower room lights toward stock's room share (swap them for non-light room Props, so Props per room holds), and give corridors non-light Props and lights at stock's per-area rates. Build the rates from stock's survey (step 355's scripts `s355/corrstock.py`, `s355/corrours.py`), not by tuning to the band.

## Done when
- [x] Stock's and ours, before and after, in the commit: room light share, corridor lights and Props per 1000 u², total light share, Props per room, wall and floor mount, container and furniture (dungeon Normal, 81 seeds, all four salts); every band inside at every salt and `test_the_figures_sit_in_finding_1s_bands` passing, with no band or check loosened; the decor tests in full; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 355's archive and its lead notes: line weights change the mix, not the count; the boss flanks stay at 0.6; `bare` is stock's; the design check counts rooms only. The user's real-world shapes and low poly rules hold.

## Result
✔ 3521b373 · quick ✔ 5180 passed; gate and full: lead batch; batch 1842d90c gate ✔ 855 passed, full ✔ 7417 passed
