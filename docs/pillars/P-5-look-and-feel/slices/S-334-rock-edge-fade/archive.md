# Archive — S-334 Rock edge fade

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Ground fades into a scenic cliff's and the rim's rock (`ROCK_REGIONS`); the rock's edge wanders off the grid and stands on dirt (`rock_edge`); hard meetings under 75 degrees 98 to 0 (seed 31337) | `8df67921`, `beb777d0` |
| 2 | Acceptance (334.1 passed 2026-12-08; the whole look passed 2026-12-15) | `05d5c634` |

## Decisions

1. **Rock edge fade is step 334**. Opened from open items whose files no step in flight owns.
2. **What drew the line** (task 1, seed 31337 as the server builds it): not the rim wall but the scenic cliff region against it, a 20 to 30 degree mound whose `wild_cliff` is a region material, so it never blended and its outline stepped along the grid's cells (98 hard meetings under 75 degrees, 77 stepping; seed 224: 80). Every other hard soft-to-rock meeting was already a wall over 83 degrees.
3. **The cliff and rim regions are rock layers in the blend** (task 1, `ROCK_REGIONS`, `blend_order`): ranked after the path and before the ground's layers, so ground beside them fades into their rock unless either quad is a wall (step 272's cut, kept). Water, river bed and lava keep their hard line. Stock: South Karana and North Karana run grass onto rock through `drockgrass` faces at 11 to 49 degrees; their hard rock lines are at walls (median 90 degrees).
4. **The rock's edge wanders and stands on dirt** (task 1, `rock_edge`, salts 10 and 11): the soft-to-rock line moves up to `EDGE_WANDER` quads off the grid (step 248's warp), never across a wall; `wall_foot` then takes rock as well as walls, so grass fades into dirt and dirt into rock, and no quad shows grass, dirt and rock at once (three-layer quads seed 224: 41 before, 40 after; 31337: 22 to 19).
5. **A fading copy reads its grid vertex as laid** (task 1, `build_wilderness_ter`): a wall's copy folded into a grid vertex first used to lend a later fading copy of that vertex its wall UV; found when a quad fading into cliff met a wall corner (seed 224).
6. **Widened Owns** (task 1): the wild and outdoor dungeon goldens in `tests/test_site_builds.py`, `tests/test_layout_engine.py` and `tests/test_material_names.py` (the TER alone moved; with `rock_edge` and `ROCK_REGIONS` switched off, the old bytes), as step 321's decision 6.

## Follow-ups

- **A wall's hard line turns with the wall's cells.** The cut at a wall (over 75 degrees) sits on the wall quads' bottom edge, the crease; where a wall turns a corner on the grid, that line turns with it (8 stepping meetings per rim, its corners). A diagonal wall would step all along; that is the rim's shape (`generators/wilderness/bowl.py`), not its paint ([P-5-181](../../OPEN.md#p-5-181)).
- **The rock edge is too steep and even.** Where a mountain wall meets the ground (334.2, seed 224) it rises too
  steeply and as one even surface the whole way; stock breaks it with a toe, a scree slope or broken ground. Parked
  as less critical than the rooms work ([P-5-231](../../OPEN.md#p-5-231)).
