# 1 — Walls end at the plane

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-256-Req-1](../requirements.md#s-256-req-1). End a corridor's walls and ceiling at its room's wall plane, as step 252 ended its floor, so nothing of the corridor shows inside the room past the jambs; the door stays closed round its frame (no gap between jamb and corridor wall).

## Done when
- [x] Dungeon seeds 1-10: no corridor wall or ceiling face inside a room's box past the wall plane (a check named in the commit), no new open edge at any door; the walk-gate and corridor tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on flush openings; step 252's archive.

## Result
✔ 0aab15e7 · quick ✔ 4636 passed; gate and full: lead batch; full ✔ 6419 passed (lead batch `971bdaef`)
