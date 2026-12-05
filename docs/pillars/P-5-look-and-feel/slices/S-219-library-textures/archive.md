# Archive — S-219 Library textures

## What landed

| Tasks | What landed | Commits |
|---|---|---|
| 1-2 | `library` Texture_Mode from Kenney's CC0 Retro Textures Fantasy (`generators/textures/library.py`, credited): wilderness ground and liquids by default, every room surface with a pick under `EQ_S3D_TEXTURE_PROVIDER=library`; pixel art repeated unresampled and tinted half way to the material's colour | `38456a9e`, `8f2f67aa`, `9418c82c`, `826dc5a5` |
| 3 | The user, 2026-12-05: "the kenney textures should be default" (P-5-83 answered: dungeon and city too), with transitions between areas a long-term item | look |

## Decisions

1. **Library textures is step 219** (the user, 2026-12-01: "Keep working, never stop unless I say so"). Opened from open items whose files no step in flight owns.
2. **Where `library` draws** (task 1). By default it draws wilderness ground (`wild_*`) and liquids (`liquid_*`), the surfaces that were labelled Placeholders; a name with no pack texture (`wild_lava`) keeps its Placeholder. Dungeon and city surfaces keep their recipe default. `EQ_S3D_TEXTURE_PROVIDER=library` draws every surface that has a pick; one without (`city_ceiling`, the sky) gets what the default would draw (its recipe), not a Placeholder, so the override never makes a zone worse. `placeholder` still forces Placeholders everywhere.
3. **How it draws** (task 1). The PNG is repeated pixel for pixel to 256x256 (no resampling, so the pixel art stays sharp), then a per-channel gain moves its mean colour half way (`TINT = 0.5`, log space) toward the material's base colour, so a theme's palette carries (dry grass paler than plains, an ice keep's stone bluer) and every edge in the art survives. Room surfaces get their theme's texel density, like recipes.
4. **The picks live in code**, in `generators/textures/library.py` (`GROUND`, `LIQUIDS`, `THEMES`, `SURFACE_DEFAULTS`), next to the pack's credit, and match a set by its longest theme suffix as the recipe file does. A District variant (`_abandoned`, `_ruined`) swaps in the pack's `_damaged` texture where one exists.
5. **Owns widened to the build goldens** (task 1). Drawing wilderness ground from the library moves the bytes of every build with wilderness ground, so `tests/test_site_builds.py` (STEP9, STEP10), `tests/test_layout_engine.py` (`wilderness`, `outdoor_dungeon`, both with and without an install) and `tests/test_wilderness_water.py` (the water surface's GLB image) were recaptured or updated. Checked first: built with and without the library pick, wild 31337, od 3 and od 1001 differ only in their `wild_*.dds` entries; every TER, ZON, model and other texture is byte-identical.

### Material map (task 1)

Every Material_Name the generators make, and its pack texture (file stem in `assets/textures/kenney-retro-fantasy/`). `[<race>_]` is an optional dungeon race; a city's themed District rooms are `city_<key>_<surface>` and take the same row; a District variant (`<key>_abandoned`, `<key>_ruined`) takes its key's row (the `_damaged` texture where the pack has one: `floor_tiles_*_small`, `floor_wood_planks*`).

| Material | Surface class | Pack texture |
|---|---|---|
| `wild_plains`, `wild_drygrass` | ground | `floor_ground_grass` |
| `wild_dirt`, `wild_mud`, `wild_zoneline` | ground | `floor_ground_dirt` |
| `wild_rock`, `wild_cliff` | ground | `wall_rock` |
| `wild_rim` | ground | `wall_stone_depth` |
| `wild_water` (river bed) | ground | `floor_ground_sand` |
| `wild_lava` | ground | none: labelled Placeholder |
| `liquid_water` (wilderness water, flooded rooms) | liquid | `floor_ground_water` |
| `[<race>_]dungeon_floor` / `_wall` / `_ceiling` | room | `floor_stone_pattern` / `wall_stone` / `wall_rock` |
| `[<race>_]fortress_floor` / `_wall` | room | `floor_stone_pattern_small` / `wall_brick_stone_center` |
| `[<race>_]temple_floor` / `_wall` | room | `floor_tiles_tan_large` / `wall_brick_sand_center` |
| `[<race>_]tomb_floor` / `_wall` | room | `floor_stone` / `wall_brick_small_stone` |
| `[<race>_]wizard_lair_floor` / `_wall` | room | `floor_tiles_blue_small` / `wall_stone_depth` |
| `[<race>_]sunken_ruin_*`, `[<race>_]water_*` floor / wall | room | `floor_stone_sand_random_depth` / `wall_brick_stone_center_depth` |
| `[<race>_]ice_keep_*`, `[<race>_]ice_*` floor / wall | room | `floor_tiles_blue_large` / `wall_stone` |
| `[<race>_]lava_forge_*`, `[<race>_]lava_*` floor / wall | room | `floor_stone_pattern_depth` / `wall_rock` |
| `[<race>_]cave_floor` / `_wall` / `_ceiling` | room | `floor_ground_dirt` / `wall_rock` / `wall_rock` |
| `<set>_rock_floor` / `_wall` / `_ceiling` (the rock wall look) | room | `floor_ground_dirt` / `wall_rock` / `wall_rock` |
| `[<race>_]mine_delve_floor` / `_wall` | room | `floor_ground_dirt` / `wall_rock` |
| `[<race>_]war_city_floor` / `_wall` | room | `floor_stone_pattern_small_depth` / `wall_brick_stone_center` |
| `[<race>_]warren_floor` / `_wall` | room | `floor_ground_dirt` / `floor_ground_dirt` |
| `[<race>_]corrupted_sanctum_floor` / `_wall` | room | `floor_tiles_tan_small_damaged` / `wall_brick_sand_center_depth` |
| `city_floor` / `city_wall` | room | `floor_stone_sand_random` / `wall_brick_small_sand` |
| `city_ceiling`, `wilderness_ceiling` (sky) | room | none: keeps its recipe |
| `wilderness_floor` / `wilderness_wall` | room | `floor_ground_grass` / `wall_rock` |
| bare `floor` / `wall` / `ceiling`, any other `<set>_<surface>` | room | `floor_stone_pattern` / `wall_stone` / `wall_rock` |
| tree bark and leaf (`vegetation`), Structures (`sites`), Props (`decor`) | none | not drawn by `library`: their own paths |

## Follow-ups

- **Library as the dungeon and city default?** The user's call at the look ([acceptance 219.2, 219.3](../../../../acceptance/S-219-library-textures.md)): either keep the recipe painters as the default for room surfaces, or make `library` the default there (one line in `factory.get_provider`), keeping recipes for what the pack lacks (the sky).
- **A texture-mode control on the page.** The page can't choose a Texture_Mode; a dungeon or city drawn from the library needs the server started with `EQ_S3D_TEXTURE_PROVIDER=library`. A Controls field (or a URL key) passed to the build would let any look pick it.
- **Sharp pixels in the viewer.** The web preview samples textures with three.js's smooth (linear) filter, so a library texture softens up close; nearest-neighbour magnification for `library` materials (a GLB sampler or `web/src/scene.ts`) would keep the pixel-art look. The RoF2 client filters as it likes.
- **Lava has no pack texture.** `wild_lava` keeps its labelled Placeholder; a lava texture (another CC0 pack, or a painter) would close it.
- **Unused pack art.** Doors, windows, roofs, timber frames and trim sheets aren't used. Doors and windows could texture door models and Structures; roofs and timber the city's buildings.
- **Texture scale.** Library room surfaces take the theme's texel density, so a 64 px copy covers about 6 u in a dungeon and 3.5 u in a city (32 u on wilderness terrain). If bricks or tufts read too small or too big at the look, a per-mode density is the knob.
- **The manifest doesn't name the PNG.** The sidecar's Texture_Manifest says `library` but not which pack file; adding it (`generators/builder.py` `texture_manifest`) would trace every texture to its source.
- **Transitions between areas.** The user, 2026-12-05, at the look: "long term consider transitioning areas better": where one surface or theme meets another (a District beside its host, ground beside rock) the textures change at a hard seam.
