# 1 — Seams on door lines

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-249-Req-1](../requirements.md#s-249-req-1). Measure where our material changes fall today (seam length on a door line, inside a room, partway down a corridor) over a few dungeons and cities, then move each change onto the door line (the opening's plane), walls at the jamb; geometry unchanged.

## Done when
- [x] Dungeon seeds 1-10 and city seeds 1-5 before and after: share of floor-seam length on a door line, named; every TER vertex position byte-identical, only material ids and texture entries move; the golden and texture tests in full.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 247's design.md and its survey script give the stock measure to compare with.

## Result
✔ 63beef1c · floor seam on a door line 0.675 → 0.944 (dungeon 1-10; cities none), geometry identical; quick ✔ 4597 passed; gate and full: lead batch; full ✔ 6379 passed (lead batch `1df01e3e`)
