# 1 — Both ends and the map

Index entry: [`tasks.md`](../tasks.md) task 1.

## Goal
[S-340-Req-1](../requirements.md#s-340-req-1), [S-340-Req-2](../requirements.md#s-340-req-2), [S-340-Req-3](../requirements.md#s-340-req-3). Draw one-way panels in the map view with an arrow for the way through (the in-game map keeps the wall line). Build a one-way panel as the room's wall on both faces: passable going in, solid (collision on) on the far face; no see-through side. Put a hidden wall at both ends of a back-door corridor (a secret room keeps one, at its room). `solvable` and the walk gate still read every one-way panel as one way, never a trap.

## Done when
- [x] Graph moderate 12 seeds 1-40 and raced seeds 2001-2010: one-way panels and back doors with both ends hidden (counts), in the commit; every room still reachable and leavable (the walk gate and `solvable`); the layout, geometry, map and edits tests in full; the frontend builds; goldens recaptured with what moved named.
- [x] quick tier under `scripts/heavy.py` (gate and full: the lead's batch, AGENTS.md "Batched gate and full runs").

## Pitfalls
- [LESSONS](../../../../../LESSONS.md); bar raiser: no loosened checks or bands, no seed swaps, root causes.
- Step 329's archive and the S-325 design section 4.

## Result

✔ bafba310 · quick ✔ 5044 passed; gate ✔ 815 passed; full ✔ 7367 passed (lead batch `95e10a91`)
