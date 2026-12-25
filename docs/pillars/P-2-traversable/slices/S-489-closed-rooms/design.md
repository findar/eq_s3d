# Design — S-489 Closed rooms

Index entry: [`tasks.md`](tasks.md). Requirements: [`requirements.md`](requirements.md).

Everything here was measured on 2026-12-24 on master `901adad1`, on twelve dungeons (graph layout, 16 rooms, one a theme, seeds drawn at random, the painted pack).

## What was found

| Theme | Doorway gaps | With both fixes |
|---|---|---|
| mine_delve | 7 | 0 |
| warren | 6 | 0 |
| cave | 5 | 0 |
| lava_forge | 4 | 0 |
| corrupted_sanctum, sunken_ruin | 3 each | 0 |
| temple | 2 | 0 |
| tomb, war_city, wizard_lair | 1 each | 0 |
| fortress, ice_keep | 0 | 0 |

All twelve pass the walk gate before and after.

## Why the walk gate misses it

- [`analyzer/traverse.py`](../../../../../analyzer/traverse.py) `_open_seam` excuses any open edge on a wall's plane within a door's width, at any height, and `check_outline` adds the generator's own list of mouth strips to what it excuses. So the gate trusts the generator exactly where the generator is wrong.
- A plain rectangular room has no outline and gets no check of its walls or roof at all.

## The check

It asks what a player sees, not whether edges match up:

1. **Rims.** Every stretch of every edge must meet another edge along it, or lie on another face. What is left is a rim.
2. **Hidden rims go.** A rough passage's floor and roof run on behind its walls on purpose. A rim is hidden when, going in from it along its own face, the back of a wall is met within 9 u.
3. **A rim is a gap when it is seen.** From up to 12 of the nearest places a player can stand, a look just past the rim (0.3 u) meets nothing, or only the back of a face. At 0.06 u it is a hairline crack: counted, not a gap.
4. **A ball of looks.** From one place in every room and corridor, 160 looks spread evenly all meet a face turned to the player. This finds what has no rim of its own: a missing wall, a wall facing out. A thin wall drawn on both sides counts as facing the player.

A place a player can stand is over a floor the walk gate reached, 5.5 u up, where twelve level looks all meet a face turned to them at least 1.5 u away.

| Number | Value | Why |
|---|---|---|
| two edges are one | within 0.02 u | the mesh is rounded to 0.01 u |
| a point lies on a face | within 0.04 u | twice that |
| the shortest rim | 0.15 u | shorter can't be seen |
| behind a wall | 9 u | the deepest a rough passage runs on is under 8 u |
| a look past a rim | 0.3 u; a crack 0.06 u | |
| the eye | 5.5 u | the gate's player is 6 u tall |

Left out: materials that are never drawn or are see-through ([`scene/types.py`](../../../../../scene/types.py) `HIDDEN`, `SEE_THROUGH`), and liquids.

A working prototype is in `F:\Dev Projects\eq_s3d-scratch\evaldraw\`: `closed2.py` (the check), `run2.py` (where to stand, and the runner), and its answers on 24 saved builds in `ref_base.txt` and `ref_fixed.txt`. Task 1 ports it; the folder is deleted when this step closes.

## The two doorway faults

**A. One corner of one roof face.** [`generators/mesh/passage/rough.py`](../../../../../generators/mesh/passage/rough.py) `_add_rough_leg`, the branch for a leg that runs along y, lays its roof as `(a0, p1, h1), (b1, p1, h1), (b0, p0, h0), (a0, p0, h0)`. The first corner belongs to the far end, so it is `a1`, as the floor's line above it has it. Where a passage widens into its mouth, the mouth at the leg's far end (a room's south wall) loses a triangle of its roof. It has been so since `411f3bdb` (2026-12-09, [step 392](../../../P-5-look-and-feel/PLAN.md#slices)).

**B. The wall over a door, where the roof crosses the door's top.** [`generators/mesh/rooms.py`](../../../../../generators/mesh/rooms.py), at the end of `add_outline_room`, lays a wall piece over a door only when the roof is above the door's top at both ends. A sloping roof can be above it at one end and below it at the other: the whole piece is then skipped, and the room or the corridor sees past it. Where the roof is above the door's top, the missing triangle faces the room; where it is below, the corridor looks over the room's roof and the missing piece faces the corridor. The fix that closed every case, put before the existing `if hi_a <= lo_a or hi_b <= lo_b: continue`:

```python
da, db = hi_a - lo_a, hi_b - lo_b
if min(da, db) <= 0 and top is not None and max(abs(da), abs(db)) > 1e-6:
    # The roof crosses the door's top: a triangle each side of the crossing.
    t = da / (da - db) if da * db < 0 else (0.0 if da == 0 else 1.0)
    m = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, lo_a + (lo_b - lo_a) * t)
    A0, A1, B0, B1 = (a[0], a[1], lo_a), (a[0], a[1], hi_a), (b[0], b[1], lo_b), (b[0], b[1], hi_b)
    uv = lambda q: (-(along + math.hypot(q[0] - a[0], q[1] - a[1])) * scale, -q[2] * scale)
    back = (-normal[0], -normal[1], 0.0)
    parts = ([([A0, A1, m], da), ([m, B1, B0], db)] if da * db < 0
             else [([A0, A1, B1, B0], da + db)] if da * db > 0
             else [([A0, A1, B0], da)] if db == 0 else [([A0, B1, B0], db)])
    for corners, d in parts:        # d > 0 faces the room, d < 0 the corridor
        mb._add_face(corners, [uv(q) for q in corners], normal if d > 0 else back, wall_mat)
    continue
```

It is proven but not tidy; the task writes it as a small named function. `F:\Dev Projects\eq_s3d-scratch\evaldraw\fixed.py` applies both fixes in memory and builds the twelve zones.

## What is left after both fixes

All three were traced on 2026-12-25, over the twelve zones, 24 dungeons on fresh seeds and the two filed sightings. `F:\Dev Projects\eq_s3d-scratch\leadcheck\prove_all.py` applies the three fixes in memory; with them the 38 have no gap at all.

**A. Post feet: 61 gaps.** `_rail_posts` draws a post's four sides and no underside. A post that stands half over a well's edge, or on a slope, is open below, on every storey of a stair.

**B. A wall's foot lifted off its floor: 2 gaps,** up to 0.22 u high and 26 u long: the fortress's `corr_13` near (134.1, -231.7, -3.8) and a war city's `corr_0` near (370.7, 40.6, -283.5). Walls and floors are cut on a door's plane and again on its sill's line. So that no sliver is left between two nearly equal cuts, `_edge_cut` folds one diagonal's cut onto another's within 0.25 u. It takes an edge for a diagonal when its ends differ in height by more than 0.000001 u. A foot that falls 0.003 u over a passage, or lies on a ramp, passes for one: its cut folds onto the diagonal's just above, and the foot rises off the floor.

**C. The top of a goblin's pit: 3 gaps in one warren,** each up to 15 u high, at `corr_3`, `corr_7` and `corr_9`. A pit's wall stops under the lap above it. Past the end of the last lap there is none, so the wall must reach the roof; but the section that starts where the last lap ends takes its near end's height from that lap, and a triangle up to the roof stays open. Beside it, the lip along the high doorway's edge is open at its outer end.

**D. The side of a pit's ramp.** `_add_cut_ramp` in [`generators/mesh/features.py`](../../../../../generators/mesh/features.py) turns the ramp's top round by the way its lane runs (`ccw`) and its side not at all. In four of the eight places a ramp can stand (SW, NE, WN, ES) the side faces into the ramp, so from the pit it isn't drawn: the ramp is a sheet with nothing under it, and in the tomb at seed 5 a player in `room_6` looks out below it.

## A doorway half walled up

Found on 2026-12-25 by the lead's check of task 2, in a mine delve nobody had built (seed 1765348383, 20 rooms, flat): in `room_1`'s east doorway 6 of 18 u are walled up. The wall is drawn from the room's side only, so from `corr_7` a player looks through it, sees nothing, and bumps into it.

`_snap_to_doors` in [`generators/outline.py`](../../../../../generators/outline.py) moves a Throat's side that lies 0.01 to 0.02 u from a door's end onto that end, so no hairline Cell is left between two lines (step 415). It doesn't ask whether the side lies on its own door's end already. Two doors in facing walls whose ends are 0.014 u apart therefore change places: each Throat lies on the other door's line. The room's wall is cut on the Throat's line, and `add_outline_room` opens an edge only when it lies in the doorway to 0.01 u. The piece up to the next corner is 0.014 u out, so it stays a wall.

The same fault made the walk gate refuse an ice keep of 16 rooms (seed 1168188658, medium, "open seam" in `room_1`), where the two doors are 0.017 u apart.

The fix, tried in memory on both: a side that lies on any door's end, to `SNAP`, stays where it is. Both dungeons pass the walk gate with no gap and no place that sees out. The gnoll room of step 415 is not touched by it: the side it moves is a Throat's inner end, which lies on no door.

How often: of 480 dungeons drawn on 2026-12-25 (twelve themes, seeds 1 to 40, 16 rooms), 22 have a piece of wall in a doorway, mostly half of it, and in 20 a player sees out through it. That fix mends 18 of the 22.

The other four have a second cause. A sliver the weld drops beside a door's end leaves a notch in the room's wall. `_wall_notches` closes it by making the two corners of its mouth one, and keeps the first of the two unless the other lies on more sides of the Bridges' slots. When the first is the neighbour's corner, the wall ends 0.02 to 0.06 u past the door's end, and again the edge doesn't lie in the doorway. The door's end is the Throat's corner, so on a tie the corner to keep is the one on the most sides of the Core and the Throats (`keep_still`).

With both, in memory, all the dungeons found (32, with ten more whose doors lie a hair apart) pass the walk gate, no doorway holds a wall and nothing sees out.

## The gate

Task 4 puts the check in the build only after a sweep shows no false alarm: a refused good zone costs the user a rebuild. The gate itself takes 1 to 3 s a zone; the prototype takes 1 to 20 s with eight running side by side, most of it in caves. It is refused like an unwalkable zone, with its own check name, so [`generators/pipeline.py`](../../../../../generators/pipeline.py) logs and redraws it.
