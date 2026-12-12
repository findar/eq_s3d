# 1 — Find and fix the leak

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-425-Req-1](../requirements.md#s-425-req-1). Rebuild seed 1835 (dungeon, 11 rooms) with locks 0 and 1 and diff the specs (rooms, corridors, shafts, regions) to find the first field that differs, then trace why the lock reaches it: an RNG draw taken only when there are locks, a gate that moves a room or a corridor, or an order that depends on the lock. Fix the root cause so the geometry stream never sees the locks.

## Done when
- [x] The first differing field and its cause in the commit; `pytest tests/test_properties_build.py -n 0` passes with `@example(s=1835, zone_type="dungeon", n=11, locks=1)` added; `--hypothesis-profile thorough` on `test_locks_do_not_touch_geometry` passes; walk 200/200 on seeds 1-20.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Root cause only: do not loosen the byte-equality assertion or skip the seed.

## Result
✔ 53d3dde6 · quick ✔ 5561 passed; gate and full: lead batch; batch 0698ed93 gate ✔ 855 passed, full ✔ 7794 passed
