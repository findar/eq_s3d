# Archive — S-341 Climb and slick

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Survey (`scripts/climb_slick_survey.py`) and design: a climb is marked by its model alone, a slick floor by a region (`.s3d` `DRN__` `_S_`, `.eqg` `ASL`), 0-12 % of an icy zone's floor | `50c135b1` |

## Decisions

1. **Climb and slick is step 341** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Climb is a model mark, slick is a region; neither is on the surface** (task 1, [design](design.md)). Climb: `LADDERCALLBACK` (`.s3d`) or an `OBJ_LADDER` name (`.eqg`), as step 308 writes; no polygon flag, material or region. Slick: a `DRN__` region with flag letters `_S_` (`.s3d`) or an `ASL_` region (`.eqg`); builds write `ASL_<id>` ZON boxes over chosen ice floors (the `ice` RegionSpec already maps to `ASL`), the floor itself unchanged.

## Follow-ups

- The slide on a slick (`ASL`/`_S_`) region is unseen in our test client, stock (Velketor's ramps) or built: a human check for the build step ([design](design.md#build-step-outline-the-next-step)).
- The slick build step itself: `ASL_` boxes over ice ramps, ledges and some level ice floor in ice-tinted zones, 0-12 % of the floor ([design](design.md#build-step-outline-the-next-step)).
- The other `DRN__` flag letters (`_N_` 194 in Cabilis East and Cazic-Thule, `__1`, `__D`) are unexplained by any source read; the server's `awater` types them Ice.
