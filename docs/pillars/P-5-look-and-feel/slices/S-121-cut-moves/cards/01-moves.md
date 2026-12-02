# 1 — Stacked and Group moves

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-121-Req-1](../requirements.md#s-121-req-1). Move a stacked Prop with its base and a Group as a whole when one cuts floor, before dropping either.

## Done when
- [x] Props dropped before and after over seeds 1-40 of dungeon, temple, city and outdoor dungeon at dense decor; every build passes the gate; same seed same Props; goldens recaptured and listed.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.

## Result
✔ 101de7e8 · seeds 1-40 of dungeon, temple, city and outdoor dungeon at dense decor, before and after: 160 builds each, all pass the gate, 0 Props dropped for cutting floor, 0 moved, the same Props in all 160 (no golden changes); the Group move checked on a said cut (dense city seed 3, crate stack moved whole, same Props twice) · quick ✔ 4076 passed; decor bands, builds, cut drop and room tools (slow included) 280 passed; gate and full: lead batch; full ✔ 5806 passed (lead batch `352436d0`)
