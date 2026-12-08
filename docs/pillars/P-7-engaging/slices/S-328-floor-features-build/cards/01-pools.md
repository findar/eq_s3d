# 1 — Pools of every kind

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-328-Req-1](../requirements.md#s-328-req-1). Grow `place_lava` into a place for any pool kind (lava, water, slime) with per-kind shape and depth tables; the glowing fissure (a thin rim); the sunk water pool, the flush basin and the slime pool at the S-320 design's rates and room types; `lava_pools` and `lava_slots` read every kind; edits and `_dress_rooms` re-seat every kind.

## Done when
- [x] Pools by kind and theme over graph moderate 12 seeds 1-40 (each theme in the design's table at least once), in the commit; the walk gate reaches what it did; every pool's rim is held (a test); the lava, semantics, geometry and edits tests in full; goldens and room records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [S-320 design](../../S-320-floor-features/design.md); step 246's archive (lava pools); step 318's archive (water pools, the `_weld` key).

## Result
✔ 83d6c704 · quick ✔ 4998 passed; touched files in full 847 passed; gate and full ✔ 7223 passed (lead batch `7956c972`)
