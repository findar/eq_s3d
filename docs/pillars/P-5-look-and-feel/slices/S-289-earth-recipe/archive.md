# Archive — S-289 Earth recipe

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | An `earth` recipe family (mottle, grain, small pebbles, no facets), graded into the band; `COVER_RECIPES['dirt']` is `earth_floor` | `ac18e77d`, `8fb94758` |

## Decisions

1. **Earth recipe is step 289** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.

2. **Covered dirt is the `earth` family** (task 1, `ac18e77d`): packed dirt (soft mottle, fine grain and grit,
   sparse pebbles with a contact shadow, no facets), graded like every family with no exemption;
   `COVER_RECIPES['dirt']` is `earth_floor`, an exact `earth` set floor entry. The task's Owns widened to
   `painters/natural.py` (where the families register) and `styles/texture_recipes.json` (the recipe material
   `COVER_RECIPES` names resolves there). Graded on the dirt colour (92, 78, 60): dungeon lum 0.266, std 0.047,
   saturation 0.401, edge 0.029; city 0.306, 0.054, 0.359, 0.033; all inside the p10-p90 band.

## Follow-ups

- The earth texture is checked as a picture only, not in a recipe-mode build in 3D.
