# 2 — Slopes start at the plane

Index entry: [`tasks.md`](../tasks.md) task 2.

## Goal
[S-256-Req-1](../requirements.md#s-256-req-1). Start a ramp's or rough corridor's slope at the wall plane, not the door point 2 u inside, so the corridor's floor meets the room's floor at the plane with no step above or below; re-check the route's run-out against the grade cap.

## Done when
- [x] Dungeon seeds 1-10 (dungeon 2 corr 3 and dungeon 7 corr 3 named): every corridor floor within 0.05 u of its room's floor at the wall plane; grades under the cap; the walk-gate and corridor tests in full; goldens recaptured with what moved named; `python scripts/heavy.py run -- python -m pytest tests/ -q -m gate` once.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- [docs/LESSONS.md](../../../../../LESSONS.md) on subdivided ramps.

## Result
✔ 0ede4854 · quick ✔ 4646 passed; gate ✔ 815 passed; full: lead batch; full ✔ 6419 passed (lead batch `971bdaef`)
