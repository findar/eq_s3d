# Archive — S-348 Hanging props

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Ceiling models stock hangs turned over hang points-down (25 pointing up to 0); columns reach the ceiling (65 short to 0) | `d98b141b`, `24dffb3e` |
| 2 | Acceptance: [step 348](../../../../acceptance/S-348-hanging-props.md) | `0f98cefd` |

## Decisions

1. **Hanging props is step 348** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Which way a ceiling model hangs, and which floor models are columns, is measured on stock** (task 1):
   `prop_catalogue.py hang` writes `hang` (a ceiling model's hanging placements and the share stock turns upside
   down) and `column` (a stalactite or pillar floor model's upright placements and the share reaching the
   ceiling). Placement turns a model over (`roll` half a turn) at a share of 0.5 or more (`FLIP_SHARE`) and fits a
   column to the ceiling at 0.5 or more (`COLUMN_SHARE`), its top `COLUMN_EMBED` 1 u in, at 0.5 to 2 times stock's
   scale (`COLUMN_SCALE`), else it stands nowhere there.
3. **Owns widened** (task 1): `scripts/decor_survey.py` (`Placed.tilt`) and `scripts/prop_catalogue.py` (the
   `hang` subcommand) write the catalogue data; `generators/builder.py` and `generators/decor/room_view.py` carry
   a Prop's `roll` into the ZON, the GLB, the room view and the floor-cut check.

## Follow-ups

- A turned-over Prop is written with the ZON roll; not yet seen in the RoF2 client (a ladder's lean is the only
  roll checked there).
- SLCSTALAG404 is a column on one stock placement (n=1) and now stands in many cave rooms; worth a look.
