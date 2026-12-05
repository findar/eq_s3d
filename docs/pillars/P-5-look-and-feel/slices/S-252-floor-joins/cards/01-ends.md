# 1 — Corridor end floors

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-252-Req-1](../requirements.md#s-252-req-1). End a corridor's floor at the room's wall plane (or split the overlap so no two faces share a plane and area), keeping the opening flush and walkable as the gate reads it.

## Done when
- [x] Dungeon seeds 1-10: no coplanar overlapping floor faces at any door (a check named in the commit), dungeon seed 9's stair landing among them; the walk-gate and corridor tests in full; `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` once.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on flush openings.

## Result
✔ 9952e754 · quick ✔ 4621 passed; gate ✔ 815 passed; full: lead batch; full ✔ 6396 passed (lead batch `4d64990e`)
