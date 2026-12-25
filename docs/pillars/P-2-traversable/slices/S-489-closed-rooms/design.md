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

- The open underside of a stair-rail post where its foot hangs over the sloping parapet: 1 in the tomb, 9 in the wizard's lair, each under 0.5 u. On a build, where the check also leaves the invisible `rail_clear` panel out, 3 and 10.
- A slit 9.9 u long along the ledge of the fortress's `corr_13` (a 7.18 u drop), near (134.1, -231.7, -3.8).

## The gate

Task 4 puts the check in the build only after a sweep shows no false alarm: a refused good zone costs the user a rebuild. The gate itself takes 1 to 3 s a zone; the prototype takes 1 to 20 s with eight running side by side, most of it in caves. It is refused like an unwalkable zone, with its own check name, so [`generators/pipeline.py`](../../../../../generators/pipeline.py) logs and redraws it.
