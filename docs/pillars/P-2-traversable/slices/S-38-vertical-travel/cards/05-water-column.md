# 5 — A water column between Levels

Index entry: [`tasks.md`](../tasks.md) task 5. [S-38-Req-3](../requirements.md#s-38-req-3), [S-38-Req-4](../requirements.md#s-38-req-4).

## Goal
Some vertical links are a flooded shaft swum up or down instead of a stair, at a share argued from task 1 (or a
conservative one if stock has none to measure), never the only way to the climax unless a stair also reaches it.

## Done when
- [ ] `generators/shafts.py` builds a flooded shaft between two Levels' rooms (walls, water volume, a climb-out lip at
      each end), and one call site places it in place of a stair corridor; rule and share in the commit body.
- [ ] The gate (task 4) passes every zone with a shaft; solvability unchanged (the climax still reachable).
- [ ] Byte changes only where a shaft is placed; quick tier; `-m gate` and the full suite alone at close.

## Pitfalls
- The SQL export and the `.zone.json` sidecar may need the water region; check how step 24's flooded galleries export
  theirs, and stop and report if it needs a file outside Owns.

## Result
✔ 63c847d4 · quick ✔ 3581 passed; gate and full: lead batch
