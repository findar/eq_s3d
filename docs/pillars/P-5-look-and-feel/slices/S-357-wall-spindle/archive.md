# Archive — S-357 Wall spindle

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Find and fix the spindle: A column buries both its ends and keeps off the walls, as a ceiling Prop does | `5869cf4b` |
| 2 | Acceptance section | `554b7220`, `3acb3ec6` |
| 3 | The look: dropped 2026-12-21: replaced by step 366 | — |

## Decisions

1. **Wall spindle is step 357**. Opened from open items whose files no step in flight owns.
2. **The spindle was SLCSTALAG404, a column** (task 1): a stone spindle pointed at both ends, stood on its bottom point
   by step 348's column fit, and fitted larger after its along-wall spot was picked at stock's size, 0.3 u into the
   wall. A column now buries both its ends as deep as stock sinks its foot (`_column_sink`, from `observed.over`), and
   a column or a ceiling Prop keeps its plan `HANG_WALL_GAP` (1 u) off every wall face at the size it takes
   (`Room.wall_gap`). No catalogue change: the cause was placement's.

## Follow-ups

- Stock sinks many floor stalagmites a few units into the floor (CDSTALAG 4.5-7 u, KDSTALAG 9-10 u at stock scale);
  placement buries only columns' feet. A non-column floor model still stands on its bottom.
- Burying a column's ends makes it fit fewer rooms: KDSTALAG200 and CDSTALAG101 need over 2x stock's scale for a 60 u
  cave, so they no longer stand there as columns; SLCSTALAG404 halved (76 to 38 on cave seeds 1-40).
- Columns and hanging Props along a wall show dark where no light reaches; lighting them wasn't part of this step.
