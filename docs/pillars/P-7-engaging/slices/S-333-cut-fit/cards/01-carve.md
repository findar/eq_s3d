# 1 — Carve first

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-333-Req-1](../requirements.md#s-333-req-1). Place a room's cut before its solids (pillar rings, plinths) so the solids keep off the cut, keeping the Spine clear and every way walkable; find why the guard post's pit never fits.

## Done when
- [x] Sunken floors and pits asked and placed over seeds 1-40 before and after (most placed after), the guard post's pit placed at least once, in the commit; the walk gate's first-try count unchanged; the room layout and feature tests in full; goldens and records recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 328's archive.

## Result
✔ 96a22f81 · sunken 48/246 → 175/275, pit 27/103 → 61/101, guard post 2 of 5; walk gate 144/144; quick ✔ 5040 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
