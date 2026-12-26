# 8 — A room's roof meets its passage's, and a smooth stair underside

Index entry: [`tasks.md`](../tasks.md) task 8.

## Goal
[S-493-Req-8](../requirements.md#s-493-req-8). No sliver of wall shows across a roof, and brick runs evenly under a spiral stair.

## What there is
Judges marked both in twelve fresh dungeons on 26 December, and checkers measured them in the built zones:

1. **A strip across the roof.** A room's roof stands 0.3 to 0.75 u above the roof of the passage that opens off it, so a thin lit strip of wall crosses the ceiling. `_apply_shape` in [`generators/semantics.py`](../../../../../../generators/semantics.py) sets a room's height and nothing looks at its passages; `_wall_over_door` in [`generators/mesh/rooms.py`](../../../../../../generators/mesh/rooms.py) lays the strip. The `cave` 1783534785 has 7 such passage ends, the `warren` 327398529 has more.
2. **A sawtooth.** The underside `_add_spiral_stair` in [`generators/mesh/stairs.py`](../../../../../../generators/mesh/stairs.py) lays has faces that lean by turns (normal z -0.94, then -0.35), so brick courses kink at each step. Seen at once in the `temple` 1826652373.

## Done when
- [ ] No passage in twelve dungeons, one a theme, meets a room whose roof is over 0 and under 1 u higher: the two roofs are level, or the step is a real one. The walk check passes on all twelve.
- [ ] Under a spiral stair, two neighbouring faces of the underside turn by at most 25 degrees, and headroom under the stair is no less than before.
- [ ] A test for each in `tests/test_roof_picture.py` or `tests/test_stair_geometry.py`, on plans built with `build_mesh`; each fails on master.
- [ ] Before and after pictures of the three dungeons named above, looked at and described in the commit body.
- [ ] Two `Behaviour:` commits, recorded once in the last.

## Pitfalls
- A room's height feeds its door frames, lamps and walls' courses: move it where it is decided, not in the mesh.

## Result
