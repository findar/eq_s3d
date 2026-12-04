# Archive — S-156 Far end

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | `far_end` takes its way in from the shallowest doors, the mean of every door only where none has a depth | `33af2f1e` |

## Decisions

1. **Far end is step 156** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **`far_end` aims away from the shallowest doors** (task 1): `_door_xy()` with no POI takes the middle of
   the reached floor of the doors with the least `Door.depth` (the union on a tie), and the mean of every
   door's where no door has a depth. The POI path (S-151) is unchanged, its depth tie still the nearest door.

## Follow-ups

- **No recorded room shows the change in a placed Prop.** In the fixture corpus `far_end` fires only for the
  forge rooms' `forge_set` group, and in lava_forge_giant_built room_3 (the one whose way in moved) the group
  finds no spot before or after; the cave layer's gem, lair and dragon_lair lines and the camp Site's line
  never fire there. Unchecked in 3D.
- **The POI way-in depth tie** (cave_graph room_4, corrupted_sanctum_sarnak room_7, warren_kobold_rough room_4)
  still falls back to the nearest door; this step left it, as the card asked only for `far_end`.
