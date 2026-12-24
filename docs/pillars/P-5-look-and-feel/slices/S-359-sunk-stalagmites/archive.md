# Archive — S-359 Sunk stalagmites

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Sink like stock: Measure how deep stock sinks each floor model's foot; Sink floor Props as stock does; columns back off walls and bury only their points | `d289701f`, `2e0fd115` |
| 2 | Acceptance section | `f415586d` |
| 3 | The look: dropped 2026-12-21: replaced by step 366 | — |

## Decisions

1. **Sunk stalagmites is step 359**. Opened from open items whose files no step in flight owns.
2. **A floor Prop sinks by stock's own foot depth** (task 1): `decor_survey --write-sunk` measures `observed.foot`
   (p10/p50/p90, model units) over each model's upright floor placements in stock, and placement sinks a floor Prop by
   its p50 where that is at least `FOOT_MIN` (1 u) at its scale, never past `FOOT_SHARE` (half) of its height. Only in
   a room: a Site's open-ground screen judged its models standing on their bottom, and a model you walk into keeps
   its floor. A sunk Prop's plan must not reach into a wall (`wall_gap >= 0`).
3. **A column buries only its points where stock's depth doesn't fit** (task 1): `prop_catalogue.py points` measures
   how far each end of a column model tapers to a point (`column.points`; SLCSTALAG404 4.84 u at both ends, the
   KD/CD stalagmites 0: blunt). Stock's own top-into-ceiling depth was measured too and dropped: one stock placement
   (SLCSTALAG404's, 28.7 u) is no guide. The fallback keeps step 348's `COLUMN_SCALE` (0.5-2x stock), not stock's
   largest scale, so it doesn't cut columns further.
4. **Most of step 357's lost columns were wall spots, not buried ends** (task 1): 35 of step 348's 45 along-wall
   columns stood within 1 u of a wall because their spot was picked at stock's size and the column grew there. A
   column on a wall spot now moves straight out by the depth it gains (`_column_off_wall`), its back
   `HANG_WALL_GAP` off the wall.

## Follow-ups

- A Site (outdoor) still stands every Prop on its bottom: the open-ground screen (`prop_catalogue.py screen`) judged
  its models that way, so sinking them there needs the screen redone at the sunk height.
- Columns are back to 64 of step 348's 82 over cave seeds 1-40 (along a wall 30 of 45, behind a boss 34 of 37); why
  the other 18 spots still don't take one wasn't traced.
- 44 ordinary floor rocks and rubble (HAVRUBBLE301 41) read inside a cave wall by the room's wall faces, as before this
  step; only columns, ceiling Props and sunk Props keep off the walls.
