# Archive — S-407 Dais size

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Dais size is step 407** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **A dais asks a quarter of the room's floor, not its Box, laid against the floor's own edge** (task 1, `e3e42bfe`): `_dais_spots` finds boxes for the dais and its steps on clear cells whose back edge meets the floor edge (`DAIS_BACKED` 0: a curved wall meets it at its corners), nearest the wall first; size comes before side (each scale tries every side, far from the doors first), so a dais may now take a nearer wall at full size rather than the farthest one shrunk. Runs of 0.6, 0.8 and 0.45 of the floor's extent and a square one, all spots together. Task 1's Owns widened to `tests/test_covered_floors.py` (`565f4863`): its closed-floor check counted a dais's top and treads as room floor.

## Follow-ups

- **Pinned scenarios a full-size dais changes (lead's call; not loosened, no seed swapped):** `test_floor_cuts` `tomb-8` (2 tests: room_4's ritual chamber dais now takes the floor its sunken floor used, so the zone draws no cut), `test_floor_pools::test_a_built_basin_sits_square_in_its_room` (temple seed 7 room_4: a full basin no longer fits beside the full S-wall dais, so S-371's fallback puts the dais on the W wall and the basin stays on the old axis), `test_decor_builds::test_banners_show_in_the_glb_in_front_of_their_wall` (outdoor_dungeon seed 4: room_4 now stands a dais where it dropped one, and the build hangs no banner).
- **Rough daises stay small** (median 0.16 of the floor, 7 of 35 at 0.2 or more): a rough room's wandering walls hold no full-size box a wall's margin (1 H) in; a dais laid flush to its wall, or a footprint that follows the wall, would keep more.
- **Low rooms lose their dais against a wall**: `_local_drop` and `_local_lift` read 16 u round the box, so a dais by a wall reads the wall's own ceiling fall; in 15-18 u rooms most wall spots fail step 397's headroom.
- **The room survey reads less than a dais covers** (hewn: median 0.10 raised in dais rooms against a 0.19 footprint; a few daises read 0).
