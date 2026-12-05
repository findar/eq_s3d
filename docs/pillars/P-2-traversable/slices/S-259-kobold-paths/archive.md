# Archive — S-259 Kobold paths

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Kobold paths is step 259** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The path widens into the shaft where the narrowing ebbs** (task 1): by as much as the pit's drawn mean width falls
   short of `PIT_BREATHE` 2.0 times the floor's walkable, the shaft kept at least `PIT_SHAFT_KEEP_H` 0.5 H; the wall and
   the square don't move, and the climb per radian stays the round draw's. Every digging race gets it (goblin and ogre
   pits widen less, as their draws sit further over the floor). Kobold widest/narrowest over 20 draws: 1.37-2.08 at
   one lap (was 1.16-1.61), 1.78-2.13 at 30 H. Goldens and room recordings unchanged (no golden build lays a pit).

## Follow-ups

- Step 259's breathing paths are not checked in 3D (a kobold pit, e.g. the step 218 acceptance links).
