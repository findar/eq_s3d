# 1 — Find and fix the strip

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-435-Req-1](../requirements.md#s-435-req-1). Rebuild seed 2009 room_1 with the link in [step 393's acceptance](../../../../P-7-engaging/slices/S-393-hall-lengths/tasks.md), find the narrow faces whose texel scale differs from the wall's (texels per unit along u and v), and say which code made them. Fix the root cause (world-aligned UVs at the material's scale), then scan seeds for other faces off scale.

## Done when
- [x] A test over seeds 1-40 (several races and themes) finds no wall face whose texel scale differs from its material's by more than 5%, before and after counts in the commit body; seed 2009 room_1 clean; walk 200/200 on seeds 1-20 under `scripts/heavy.py`; `record_rooms --check` clean.
- [x] quick tier under `scripts/heavy.py` (gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch), AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Steps 432 and 433 own `generators/layout_engine.py`, `generators/quality.py`, `rules/topology/`, `rules/shapes/` and `generators/shape_templates.py`; keep to the UV code.

## Result
✔ 70079deb · quick ✔ 5619 passed; gate ✔ 855, full ✔ 8095 passed at a88fdd54 (lead batch) (seeds 1-40 x 10 plans: 88 off / 12794 seams -> 0 / 0; walk 200/200)
