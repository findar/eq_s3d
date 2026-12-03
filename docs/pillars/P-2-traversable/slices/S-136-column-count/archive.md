# Archive — S-136 Column count

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Where the layout planned a spiral, a water column's stairwell is just its dry shaft's footprint: columns 77 to 78 over step 125's 160 plans, 160/160 gate; step 139's 54 was a sweep that built the dungeon half twice | `5858d74e`, `f3437b08` |

## Decisions

1. **Column count is step 136** (the user, 2026-12-02: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A water column the layout planned as a spiral stands in its shaft** (task 1, P-2-58, `geometry._layout_stair`
   with `spirals` off). Where every Switchback stairwell overlaps the rooms or the route's own legs and a spiral fits
   (the layout planned the spiral), the column's stairwell is its dry shaft's footprint (`shafts.shaft_rect`, two
   lanes `SHAFT_LANES` deep), at the end and side that overlap least, and `_choose_shafts` asks that clear. Elsewhere
   the column keeps the planned Switchback. Cause of the loss: since step 126 a multi-turn spiral fits a 100 u climb,
   so the layout keeps routes whose tower would cut into a room (before, the stair blocked the route and the layout
   took a clear one), and the column asked for the tower's whole 51-54 u stairwell.
3. **The count is step 125's sweep** (task 1): dungeon and `dungeon_theme` cave, 30 rooms, seeds 1-40, moderate and
   dramatic, each built through `generate_validated` at its pinned seed (`max_attempts` 1), columns read from the
   built spec. Step 139's 54 is the same plans' dungeon half twice: its sweep asked `zone_type` "cave", which
   `ZonePlan.from_controls` folds to a plain dungeon (all 80 column lists identical to the dungeon's), so 54 = 2 x 27;
   by step 125's method master `f82fc277` has 77 (27 dungeon, 50 cave). Not a loss.

## Follow-ups

- **`_stairwell_clear` reuses `zlo`/`zhi`**: the loop over corridors rebinds them to each other corridor's band, so the
  column's own-legs check reads the band of the corridor before it in the list, not its own (`generators/layout.py`,
  outside this task's Owns). Checked only for the column it restored: dungeon moderate seed 30's corr_18 clears its own
  legs at its own band too.
- **Two of step 126's four losses are plan changes, not a column rule**: seed 32 (moderate and dramatic) draws
  room_1 -> room_2, the only way to room_2 in the plan step 126's stairs made, so it stays a stair (`ways`).
- **Cave dramatic seed 3's corr_3 has no column that fits**: its shaft's footprint clears room_3 but meets corr_11
  (room_9 -> room_3) through its whole height.
