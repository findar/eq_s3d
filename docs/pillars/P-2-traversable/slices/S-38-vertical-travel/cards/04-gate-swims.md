# 4 — The walk gate swims

Index entry: [`tasks.md`](../tasks.md) task 4. [S-38-Req-3](../requirements.md#s-38-req-3).

## Goal
`analyzer/traverse.py` links floors joined through a water volume a player can swim (up, down or across), so a water
column is a way through, as it is in the client.

## Done when
- [x] Swim links: two walkable faces whose open water volume touches both (the player can surface and climb out at
      each end, within the step-up limit of the water's surface) are linked; dry-land rules unchanged.
- [x] Every existing build's verdict byte-identical (no zone has a shaft yet): gate sweeps unchanged in count.
- [x] Tests with a synthetic flooded shaft: linked when both ends can climb out, not linked when one can't.
- [x] Quick tier; `-m gate` alone.

## Pitfalls
- Water surfaces are `FLAG_PASSABLE` and neither floor nor wall ([`analyzer/traverse.py`](../../../../../../analyzer/traverse.py) ~510);
  read how flooded galleries (step 24) mark their water before inventing a new marker.

## Result
✔ 7aee4dd · quick 3396 passed · gate 750 passed (master 750) · 130 pinned builds, 0 swims, 0 verdict diffs
