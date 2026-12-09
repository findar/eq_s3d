# Archive — S-248 Jittered ground

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Wilderness ground lines wander off the grid | `10c10b65` |
| 2 | Acceptance: [step 248](../../../../acceptance/S-248-jittered-ground.md) | `17659fec` |

## Decisions

1. **Jittered ground is step 248** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The jitter moves the line, not the amount** (task 1): each soft rule thresholds its value plus smooth value noise (2.5-quad features, gain 2, clipped) times 1.5 quads times the field's steepest change within 2 quads, over the plains quads that are not rock; dirt and mud keep their exact rule's quad count (the top quads by the jittered value), dry grass its height quantile, and rock stays exact.
3. **The noise is seeded from a CRC of the heights** (task 1): `ground_materials` takes no seed and `build.py` is outside the task's Owns; the heights are the seed's, so the same seed gives the same ground.

## Follow-ups

1. Region edges stay straight: a `cliff` (or other non-plains) region is a grid block, so its edge and the dirt band beside it still run along the grid; jittering region kinds is outside `ground_materials`' rules.
2. With library textures, grass and dry grass draw the same picture (`floor_ground_grass.png`), so their wandering line shows only as far as the two materials differ.
