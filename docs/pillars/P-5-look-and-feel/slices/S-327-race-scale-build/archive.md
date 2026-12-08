# Archive — S-327 Race scale build

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1 | Textures scaled to the builder race: `texture_scale` (giant 2.65, dragon 2.56, ogre and sarnak 1.36, troll 1.24, others 1), race-named District sets where the scale differs, densities x the race scale, big-motif library picks from 1.4x, built rooms in whole scaled tiles, a mixed corridor at the smaller race's scale; the transition seam reader samples a triangle's third edge and skips a cell behind another's face | `3e462f8e`, `5033789b` |
| 2 | Acceptance: [step 327](../../../../acceptance/S-327-race-scale-build.md) | `5cd73876` |
| lead | A facing pair of wall lights stands on one line (`_pairs_mirror` compared yaws only; a tilted forge kept a pair 6.67 u off its line and an odd torch) | `a476c35c` |

## Decisions

1. **Race scale build is step 327** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **The race scale also sizes a built room's whole tiles** (task 1): `covered.laid_tile` reads
   `builder.material_density` (the theme's density x the set's race scale), so a giant room is whole
   74.5 u tiles (S-311). A widening of Owns by one function in `generators/covered.py`; without it a
   giant room's far wall would cut a tile. This is what moves the raced room records and goldens.
3. **A race word goes in a material's name only where that race scales otherwise than the
   zone's** (task 1, the lead's review): a District's materials (`_apply_district_materials`) and a
   corridor's variant (`semantics.race_material`) take the zone's name when their race's
   `texture_scale` equals the zone race's. The first cut named every District by its own race,
   so a goblin+kobold zone (geometry unchanged) renamed `warren_*` to `kobold_warren_*`, and the
   name seeds the floor's variety: its bytes moved. Now goblin+kobold and un-raced District zones
   build the same specs as master (seeds 2001, 2008, graph 16), and the goblin warren beside giants
   keeps `warren_*`.
4. **A `_damaged` picture with no big form keeps its own** (task 1): `floor_tiles_tan_small_damaged`
   (the corrupted sanctum) has no large damaged tile in the pack; a giant's sanctum keeps it, at the
   race's density.
5. **Two latent bugs the new room sizes showed, fixed at the root** (task 1; Owns widened):
   `generators/mapview.py` placed District labels inside the map's unrounded width, so on a
   290.104 px map one stood at 290.1 past the drawn 290 px edge (graph 30 intrusion seed 2002);
   it now places them in the width the svg writes. `generators/decor/placement.py` `_wall_set`
   took a shaped room's inner jog as the far end wall, so a pair stood 53 u and 20 u from the
   middle (the re-recorded mine_delve_ogre_rough room_3); a pair must now face or mirror
   (`_pairs_mirror`), else the next pattern is tried. `generators/geometry.py` `_cover_floor`
   cut a covered floor on a line 0.0002 u off a corner the layout rounds to 0.001 u, leaving
   slivers and an open seam (raced graph 16 seed 2005 room_3, the gate reading the build with
   covers otherwise than without); a corner within `COVER_CUT_EPS` (0.002 u) of the line is on it.
6. **Layout-pinned tests re-pinned where the giants' new room sizes moved their case** (task 1),
   each by the procedure its docstring names, the invariant unchanged: `test_bridges` seed 62 to
   18 (first from 0 with a slot over a door without the rule and a Bridge left with it);
   `test_mapview_layers` refused drop seed 2256 to 2862 (the only seed 2000-3200 where
   `_add_return` lays one), the threshold return `corr_10` to `corr_12`, seed 2936's returns to
   `corr_3` alone; `test_intrusion` pits seed 2004 back to 2016 (the case as first found), the
   longer stair to room_10-room_11 (224.8 u within 134.0 + 204.0 u), and pinned link counts
   where the seat's count still equals what is built (2027 [3, 3], 2034 and 2019 [2, 3]). The
   lead's rule says no seed swaps: these are listed for the lead to judge (the lead, at review:
   "The re-pins are fine: they follow a real layout move, and each keeps its check").
7. **The wall-seam measure's two misreads at Bridge shafts, fixed in `generators/transitions.py`**
   (task 1, the lead's review; Owns widened). Raced graph 16 seeds 2006 and 2008 (giant fortress,
   goblin warren and a third District; the giants' resized rooms moved every District's layout,
   seed 2008's mine_delve rooms included) put Bridge shaft seams 33 u and 8.8 u off their door
   lines. Seed 2006: `_raster_walls` sampled a triangle on an s-t grid that meets its third edge
   only where s + t lands on 1, so a shaft end piece's outer edge (each of its triangles' long
   side) was rastered in patches and the cells it missed read the shaft's side wall against
   room_3's rough wall unbacked; the third edge is now sampled too. Seed 2008: the shaft's side
   wall slopes up to room_15's wall plane, so for its last half cell it stands above the end
   piece and a face-neighbour cell behind room_15's wall, which faces away into the room; a
   face-neighbour pair where either cell lies behind the other's face (`_behind`) is no seam, as
   they are never seen together. The shaft geometry itself is closed and needed no change.

## Follow-ups

1. **A raced city's sets carry no race word** (task 1): `texture_set` names a city's sets `city_<key>`,
   so a giant city's UVs scale (by `spec.dungeon_race`) but `library.pick`, which reads the name, keeps
   the small-motif pictures. Naming city sets by race would fix it and moves every raced city's names.
2. **A breach band in a giant room is one giant tile** (task 1): bands are whole tiles
   (`covered.BAND_TILES`), so in a giant fortress a door band is one 74.5 u tile, past
   `BAND_RANGE` (20-40 u), which the band test allows as "one tile". Needs the user's eye at task 3.
3. **A giant District's ceiling keeps the zone's scale** (task 1): the shared ceiling takes the zone's
   race (S-315 design); a giant District in a goblin zone has goblin-scaled ceiling rock.
