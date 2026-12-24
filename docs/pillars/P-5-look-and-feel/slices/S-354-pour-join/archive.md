# Archive — S-354 Pour join

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Join the pour: The pour and the column are one sheet of water | `384f04ce` |
| 2 | Acceptance section: Step 354 pour join | `7bbaccdd` |
| 3 | The look: dropped 2026-12-21: replaced by step 368 | — |

## Decisions

1. **Pour join is step 354**. Opened from open items whose files no step in flight owns.

2. **The pour is a closed tube from its lip's line to the column's whole top ring** (task 1). No cap on the top;
   every ring point takes the lip point beside it, so the far edge is the column's far side. A stream keeps
   `COLUMN_POUR` 0.5 (it curls from level); a seep's upright sheet bends out over `COLUMN_POUR_SEEP` 1.0 of the box's
   side (at 0.5 its far side flattened to 19.5 deg). Where the water line passes inside a seep's pour, the swim's
   surface is the pour's section there. Step 139's 160 plans: cap faces 624 -> 0, open edges 416 -> 0, far gap
   8.4 u -> 0 on all 52 columns; collidable faces and regions identical on all 161 builds.

## Follow-ups

- **A seep's pour holds the swim's surface inside it** (task 1): the water line (1 u under the upper floor) now
  lies inside every seep's longer pour, so the surface there is a lens-shaped section of the pour, drawn as a flat
  fan. Not looked at in 3D; if it reads as a disc through the sheet, drop it or draw it only from above.
