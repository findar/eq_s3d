# Archive — S-285 Covered modes

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | In recipe mode a covered floor paints its floor's recipe with its ground's recipe (`COVER_RECIPES`) over it through the library's seeded mask; the manifest's `covered` field names both pictures | `b5581bb3`, `5eeef096`, `2b68979b` |

## Decisions

1. **Covered modes is step 285** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **A covered floor's recipe is its floor's and its ground's** (task 1, `b5581bb3`): recipe mode paints the floor's
   recipe exactly as the plain floor (same seed, colour, grade) with the ground's over it through the library's
   `covered` mask at `cover_share`. `recipes.COVER_RECIPES` names the grounds' recipes: dirt `cave_floor`, rubble
   `rock_wall`, painted in `library.COVER_COLOURS`, graded by the floor's theme. A hand-built `floor` keeps its noise.
3. **The manifest's `covered` field is built then ground** (task 1): the pack PNGs in library mode, the recipe
   materials in recipe mode (with the floor's `texture_family`), else the floor material and ground name.

## Follow-ups

- In recipe mode the dirt is the cave floor's faceted rock tinted brown, not packed earth: no recipe family paints
  earth (a `dirt` family would). Not looked at in 3D.
