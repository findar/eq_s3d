# Generated textures

Every texture the generator paints, as the game gets it (256 x 256). Written by
[`scripts/texture_gallery.py`](../../../scripts/texture_gallery.py); after changing a
texture, its rules or its colours, run `python scripts/texture_gallery.py` and commit the result
(`tests/test_texture_gallery.py` fails until you do). The same pictures, grouped,
are on the [texture gallery page](https://findar.github.io/eq_s3d/textures.html).

Each file is a lossless WebP; the liquids are animated, so open one in a browser
to see it move.

## Room surfaces, stock pictures

Every texture set's floor, wall and ceiling in the Textures mode 'library': the Kenney picture the set picks (generators/textures/library.py THEMES), tinted the set's colour (generators/semantics.py palettes). A set that names no picture for a surface uses the shared dungeon_<surface>. A city and a wilderness draw these by default, a dungeon only when asked for Library.

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="rooms/cave_abandoned_floor.webp" width="96" alt="cave_abandoned_floor"> | `cave_abandoned_floor` | cave_abandoned (abandoned District of cave) | Kenney picture floor_ground_dirt, tinted rgb(60, 61, 62) |
| <img src="rooms/cave_abandoned_wall.webp" width="96" alt="cave_abandoned_wall"> | `cave_abandoned_wall` | cave_abandoned (abandoned District of cave) | Kenney picture wall_rock, tinted rgb(73, 73, 75) |
| <img src="rooms/cave_ceiling.webp" width="96" alt="cave_ceiling"> | `cave_ceiling` | cave (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/cave_floor.webp" width="96" alt="cave_floor"> | `cave_floor` | cave (dungeon theme) | Kenney picture floor_ground_dirt, tinted rgb(70, 72, 74) |
| <img src="rooms/cave_ruined_floor.webp" width="96" alt="cave_ruined_floor"> | `cave_ruined_floor` | cave_ruined (ruined District of cave) | Kenney picture floor_ground_dirt, tinted rgb(50, 50, 51) |
| <img src="rooms/cave_ruined_wall.webp" width="96" alt="cave_ruined_wall"> | `cave_ruined_wall` | cave_ruined (ruined District of cave) | Kenney picture wall_rock, tinted rgb(60, 61, 61) |
| <img src="rooms/cave_wall.webp" width="96" alt="cave_wall"> | `cave_wall` | cave (dungeon theme) | Kenney picture wall_rock, tinted rgb(84, 86, 90) |
| <img src="rooms/city_ceiling.webp" width="96" alt="city_ceiling"> | `city_ceiling` | city (set) | recipe sky (by set), in rgb(120, 140, 170) |
| <img src="rooms/city_floor.webp" width="96" alt="city_floor"> | `city_floor` | city (set) | Kenney picture floor_stone_sand_random, tinted rgb(130, 125, 118) |
| <img src="rooms/city_wall.webp" width="96" alt="city_wall"> | `city_wall` | city (set) | Kenney picture wall_brick_small_sand, tinted rgb(150, 140, 125) |
| <img src="rooms/corrupted_sanctum_abandoned_floor.webp" width="96" alt="corrupted_sanctum_abandoned_floor"> | `corrupted_sanctum_abandoned_floor` | corrupted_sanctum_abandoned (abandoned District of corrupted_sanctum) | Kenney picture floor_tiles_tan_small_damaged, tinted rgb(52, 50, 49) |
| <img src="rooms/corrupted_sanctum_abandoned_wall.webp" width="96" alt="corrupted_sanctum_abandoned_wall"> | `corrupted_sanctum_abandoned_wall` | corrupted_sanctum_abandoned (abandoned District of corrupted_sanctum) | Kenney picture wall_brick_sand_center_depth, tinted rgb(93, 91, 89) |
| <img src="rooms/corrupted_sanctum_ceiling.webp" width="96" alt="corrupted_sanctum_ceiling"> | `corrupted_sanctum_ceiling` | corrupted_sanctum (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/corrupted_sanctum_floor.webp" width="96" alt="corrupted_sanctum_floor"> | `corrupted_sanctum_floor` | corrupted_sanctum (dungeon theme) | Kenney picture floor_tiles_tan_small_damaged, tinted rgb(63, 58, 56) |
| <img src="rooms/corrupted_sanctum_ruined_floor.webp" width="96" alt="corrupted_sanctum_ruined_floor"> | `corrupted_sanctum_ruined_floor` | corrupted_sanctum_ruined (ruined District of corrupted_sanctum) | Kenney picture floor_tiles_tan_small_damaged, tinted rgb(42, 41, 41) |
| <img src="rooms/corrupted_sanctum_ruined_wall.webp" width="96" alt="corrupted_sanctum_ruined_wall"> | `corrupted_sanctum_ruined_wall` | corrupted_sanctum_ruined (ruined District of corrupted_sanctum) | Kenney picture wall_brick_sand_center_depth, tinted rgb(76, 75, 74) |
| <img src="rooms/corrupted_sanctum_wall.webp" width="96" alt="corrupted_sanctum_wall"> | `corrupted_sanctum_wall` | corrupted_sanctum (dungeon theme) | Kenney picture wall_brick_sand_center_depth, tinted rgb(112, 107, 103) |
| <img src="rooms/craft_beam_wall.webp" width="96" alt="craft_beam_wall"> | `craft_beam_wall` | craft_beam (set) | recipe timber (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_black_marble_floor.webp" width="96" alt="craft_black_marble_floor"> | `craft_black_marble_floor` | craft_black_marble (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_bronze_verdigris_wall.webp" width="96" alt="craft_bronze_verdigris_wall"> | `craft_bronze_verdigris_wall` | craft_bronze_verdigris (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_deck_floor.webp" width="96" alt="craft_deck_floor"> | `craft_deck_floor` | craft_deck (set) | recipe timber (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_door_architrave_wall.webp" width="96" alt="craft_door_architrave_wall"> | `craft_door_architrave_wall` | craft_door_architrave (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_casing_wall.webp" width="96" alt="craft_door_casing_wall"> | `craft_door_casing_wall` | craft_door_casing (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_gauged_wall.webp" width="96" alt="craft_door_gauged_wall"> | `craft_door_gauged_wall` | craft_door_gauged (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_gilt_wall.webp" width="96" alt="craft_door_gilt_wall"> | `craft_door_gilt_wall` | craft_door_gilt (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_iron_wall.webp" width="96" alt="craft_door_iron_wall"> | `craft_door_iron_wall` | craft_door_iron (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_rustic_wall.webp" width="96" alt="craft_door_rustic_wall"> | `craft_door_rustic_wall` | craft_door_rustic (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_stucco_wall.webp" width="96" alt="craft_door_stucco_wall"> | `craft_door_stucco_wall` | craft_door_stucco (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_door_surround_wall.webp" width="96" alt="craft_door_surround_wall"> | `craft_door_surround_wall` | craft_door_surround (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_gem_wall.webp" width="96" alt="craft_gem_wall"> | `craft_gem_wall` | craft_gem (set) | recipe gem (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_gold_band_wall.webp" width="96" alt="craft_gold_band_wall"> | `craft_gold_band_wall` | craft_gold_band (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_gold_veined_white_floor.webp" width="96" alt="craft_gold_veined_white_floor"> | `craft_gold_veined_white_floor` | craft_gold_veined_white (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_iron_grate_floor.webp" width="96" alt="craft_iron_grate_floor"> | `craft_iron_grate_floor` | craft_iron_grate (set) | recipe metal (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_iron_rust_wall.webp" width="96" alt="craft_iron_rust_wall"> | `craft_iron_rust_wall` | craft_iron_rust (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_malachite_floor.webp" width="96" alt="craft_malachite_floor"> | `craft_malachite_floor` | craft_malachite (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_ossuary_cemented_wall.webp" width="96" alt="craft_ossuary_cemented_wall"> | `craft_ossuary_cemented_wall` | craft_ossuary_cemented (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_ossuary_footing_wall.webp" width="96" alt="craft_ossuary_footing_wall"> | `craft_ossuary_footing_wall` | craft_ossuary_footing (set) | recipe brick (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_ossuary_shelves_wall.webp" width="96" alt="craft_ossuary_shelves_wall"> | `craft_ossuary_shelves_wall` | craft_ossuary_shelves (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_ossuary_wall.webp" width="96" alt="craft_ossuary_wall"> | `craft_ossuary_wall` | craft_ossuary (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_pale_grey_marble_floor.webp" width="96" alt="craft_pale_grey_marble_floor"> | `craft_pale_grey_marble_floor` | craft_pale_grey_marble (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_relief_figures_wall.webp" width="96" alt="craft_relief_figures_wall"> | `craft_relief_figures_wall` | craft_relief_figures (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_relief_glyph_wall.webp" width="96" alt="craft_relief_glyph_wall"> | `craft_relief_glyph_wall` | craft_relief_glyph (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_relief_leaf_wall.webp" width="96" alt="craft_relief_leaf_wall"> | `craft_relief_leaf_wall` | craft_relief_leaf (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_relief_niches_wall.webp" width="96" alt="craft_relief_niches_wall"> | `craft_relief_niches_wall` | craft_relief_niches (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_relief_serpent_wall.webp" width="96" alt="craft_relief_serpent_wall"> | `craft_relief_serpent_wall` | craft_relief_serpent (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_sandstone_floor.webp" width="96" alt="craft_sandstone_floor"> | `craft_sandstone_floor` | craft_sandstone (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_serpentine_floor.webp" width="96" alt="craft_serpentine_floor"> | `craft_serpentine_floor` | craft_serpentine (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_statuary_white_floor.webp" width="96" alt="craft_statuary_white_floor"> | `craft_statuary_white_floor` | craft_statuary_white (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms/craft_trim_dentil_wall.webp" width="96" alt="craft_trim_dentil_wall"> | `craft_trim_dentil_wall` | craft_trim_dentil (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_trim_moulding_wall.webp" width="96" alt="craft_trim_moulding_wall"> | `craft_trim_moulding_wall` | craft_trim_moulding (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_trim_rope_wall.webp" width="96" alt="craft_trim_rope_wall"> | `craft_trim_rope_wall` | craft_trim_rope (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_trim_sill_wall.webp" width="96" alt="craft_trim_sill_wall"> | `craft_trim_sill_wall` | craft_trim_sill (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_trim_skulls_wall.webp" width="96" alt="craft_trim_skulls_wall"> | `craft_trim_skulls_wall` | craft_trim_skulls (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_trim_strap_wall.webp" width="96" alt="craft_trim_strap_wall"> | `craft_trim_strap_wall` | craft_trim_strap (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms/craft_vault_coffered_ceiling.webp" width="96" alt="craft_vault_coffered_ceiling"> | `craft_vault_coffered_ceiling` | craft_vault_coffered (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms/craft_vault_corbel_ceiling.webp" width="96" alt="craft_vault_corbel_ceiling"> | `craft_vault_corbel_ceiling` | craft_vault_corbel (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms/craft_vault_herringbone_ceiling.webp" width="96" alt="craft_vault_herringbone_ceiling"> | `craft_vault_herringbone_ceiling` | craft_vault_herringbone (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms/craft_vault_rib_ceiling.webp" width="96" alt="craft_vault_rib_ceiling"> | `craft_vault_rib_ceiling` | craft_vault_rib (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms/craft_vault_running_ceiling.webp" width="96" alt="craft_vault_running_ceiling"> | `craft_vault_running_ceiling` | craft_vault_running (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms/dungeon_ceiling.webp" width="96" alt="dungeon_ceiling"> | `dungeon_ceiling` | dungeon; any set with no ceiling of its own | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/dungeon_floor.webp" width="96" alt="dungeon_floor"> | `dungeon_floor` | dungeon; any set with no floor of its own | Kenney picture floor_stone_pattern, tinted rgb(95, 88, 80) |
| <img src="rooms/dungeon_wall.webp" width="96" alt="dungeon_wall"> | `dungeon_wall` | dungeon; any set with no wall of its own | Kenney picture wall_stone, tinted rgb(110, 100, 92) |
| <img src="rooms/fortress_abandoned_floor.webp" width="96" alt="fortress_abandoned_floor"> | `fortress_abandoned_floor` | fortress_abandoned (abandoned District of fortress) | Kenney picture floor_stone_pattern_small, tinted rgb(78, 75, 71) |
| <img src="rooms/fortress_abandoned_wall.webp" width="96" alt="fortress_abandoned_wall"> | `fortress_abandoned_wall` | fortress_abandoned (abandoned District of fortress) | Kenney picture wall_brick_stone_center, tinted rgb(91, 88, 84) |
| <img src="rooms/fortress_ceiling.webp" width="96" alt="fortress_ceiling"> | `fortress_ceiling` | fortress (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/fortress_floor.webp" width="96" alt="fortress_floor"> | `fortress_floor` | fortress (dungeon theme) | Kenney picture floor_stone_pattern_small, tinted rgb(95, 88, 80) |
| <img src="rooms/fortress_ruined_floor.webp" width="96" alt="fortress_ruined_floor"> | `fortress_ruined_floor` | fortress_ruined (ruined District of fortress) | Kenney picture floor_stone_pattern_small, tinted rgb(63, 61, 60) |
| <img src="rooms/fortress_ruined_wall.webp" width="96" alt="fortress_ruined_wall"> | `fortress_ruined_wall` | fortress_ruined (ruined District of fortress) | Kenney picture wall_brick_stone_center, tinted rgb(74, 72, 71) |
| <img src="rooms/fortress_wall.webp" width="96" alt="fortress_wall"> | `fortress_wall` | fortress (dungeon theme) | Kenney picture wall_brick_stone_center, tinted rgb(112, 103, 94) |
| <img src="rooms/ice_ceiling.webp" width="96" alt="ice_ceiling"> | `ice_ceiling` | ice (elemental tint) | Kenney picture wall_stone, tinted rgb(60, 56, 52) |
| <img src="rooms/ice_floor.webp" width="96" alt="ice_floor"> | `ice_floor` | ice (elemental tint) | Kenney picture floor_tiles_blue_large, tinted rgb(150, 165, 180) |
| <img src="rooms/ice_keep_abandoned_floor.webp" width="96" alt="ice_keep_abandoned_floor"> | `ice_keep_abandoned_floor` | ice_keep_abandoned (abandoned District of ice_keep) | Kenney picture floor_tiles_blue_large, tinted rgb(134, 140, 147) |
| <img src="rooms/ice_keep_abandoned_rock_floor.webp" width="96" alt="ice_keep_abandoned_rock_floor"> | `ice_keep_abandoned_rock_floor` | ice_keep_abandoned_rock (set) | Kenney picture floor_ground_dirt, tinted rgb(95, 88, 80) |
| <img src="rooms/ice_keep_abandoned_wall.webp" width="96" alt="ice_keep_abandoned_wall"> | `ice_keep_abandoned_wall` | ice_keep_abandoned (abandoned District of ice_keep) | Kenney picture wall_stone, tinted rgb(143, 149, 158) |
| <img src="rooms/ice_keep_ceiling.webp" width="96" alt="ice_keep_ceiling"> | `ice_keep_ceiling` | ice_keep (dungeon theme) | Kenney picture wall_stone, tinted rgb(60, 56, 52) |
| <img src="rooms/ice_keep_floor.webp" width="96" alt="ice_keep_floor"> | `ice_keep_floor` | ice_keep (dungeon theme) | Kenney picture floor_tiles_blue_large, tinted rgb(150, 165, 180) |
| <img src="rooms/ice_keep_rock_floor.webp" width="96" alt="ice_keep_rock_floor"> | `ice_keep_rock_floor` | ice_keep_rock (set) | Kenney picture floor_ground_dirt, tinted rgb(95, 88, 80) |
| <img src="rooms/ice_keep_ruined_floor.webp" width="96" alt="ice_keep_ruined_floor"> | `ice_keep_ruined_floor` | ice_keep_ruined (ruined District of ice_keep) | Kenney picture floor_tiles_blue_large, tinted rgb(113, 115, 118) |
| <img src="rooms/ice_keep_ruined_rock_floor.webp" width="96" alt="ice_keep_ruined_rock_floor"> | `ice_keep_ruined_rock_floor` | ice_keep_ruined_rock (set) | Kenney picture floor_ground_dirt, tinted rgb(95, 88, 80) |
| <img src="rooms/ice_keep_ruined_wall.webp" width="96" alt="ice_keep_ruined_wall"> | `ice_keep_ruined_wall` | ice_keep_ruined (ruined District of ice_keep) | Kenney picture wall_stone, tinted rgb(121, 123, 127) |
| <img src="rooms/ice_keep_wall.webp" width="96" alt="ice_keep_wall"> | `ice_keep_wall` | ice_keep (dungeon theme) | Kenney picture wall_stone, tinted rgb(160, 175, 195) |
| <img src="rooms/ice_rock_floor.webp" width="96" alt="ice_rock_floor"> | `ice_rock_floor` | ice_rock (set) | Kenney picture floor_ground_dirt, tinted rgb(95, 88, 80) |
| <img src="rooms/ice_wall.webp" width="96" alt="ice_wall"> | `ice_wall` | ice (elemental tint) | Kenney picture wall_stone, tinted rgb(160, 175, 195) |
| <img src="rooms/lava_floor.webp" width="96" alt="lava_floor"> | `lava_floor` | lava (elemental tint) | Kenney picture floor_stone_pattern_depth, tinted rgb(62, 49, 42) |
| <img src="rooms/lava_forge_abandoned_floor.webp" width="96" alt="lava_forge_abandoned_floor"> | `lava_forge_abandoned_floor` | lava_forge_abandoned (abandoned District of lava_forge) | Kenney picture floor_stone_pattern_depth, tinted rgb(48, 42, 40) |
| <img src="rooms/lava_forge_abandoned_wall.webp" width="96" alt="lava_forge_abandoned_wall"> | `lava_forge_abandoned_wall` | lava_forge_abandoned (abandoned District of lava_forge) | Kenney picture wall_rock, tinted rgb(81, 71, 67) |
| <img src="rooms/lava_forge_floor.webp" width="96" alt="lava_forge_floor"> | `lava_forge_floor` | lava_forge (dungeon theme) | Kenney picture floor_stone_pattern_depth, tinted rgb(62, 49, 42) |
| <img src="rooms/lava_forge_ruined_floor.webp" width="96" alt="lava_forge_ruined_floor"> | `lava_forge_ruined_floor` | lava_forge_ruined (ruined District of lava_forge) | Kenney picture floor_stone_pattern_depth, tinted rgb(38, 35, 34) |
| <img src="rooms/lava_forge_ruined_wall.webp" width="96" alt="lava_forge_ruined_wall"> | `lava_forge_ruined_wall` | lava_forge_ruined (ruined District of lava_forge) | Kenney picture wall_rock, tinted rgb(63, 59, 58) |
| <img src="rooms/lava_forge_wall.webp" width="96" alt="lava_forge_wall"> | `lava_forge_wall` | lava_forge (dungeon theme) | Kenney picture wall_rock, tinted rgb(104, 82, 72) |
| <img src="rooms/lava_wall.webp" width="96" alt="lava_wall"> | `lava_wall` | lava (elemental tint) | Kenney picture wall_rock, tinted rgb(104, 82, 72) |
| <img src="rooms/mine_delve_abandoned_floor.webp" width="96" alt="mine_delve_abandoned_floor"> | `mine_delve_abandoned_floor` | mine_delve_abandoned (abandoned District of mine_delve) | Kenney picture floor_ground_dirt, tinted rgb(48, 46, 45) |
| <img src="rooms/mine_delve_abandoned_wall.webp" width="96" alt="mine_delve_abandoned_wall"> | `mine_delve_abandoned_wall` | mine_delve_abandoned (abandoned District of mine_delve) | Kenney picture wall_rock, tinted rgb(56, 56, 57) |
| <img src="rooms/mine_delve_ceiling.webp" width="96" alt="mine_delve_ceiling"> | `mine_delve_ceiling` | mine_delve (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/mine_delve_floor.webp" width="96" alt="mine_delve_floor"> | `mine_delve_floor` | mine_delve (dungeon theme) | Kenney picture floor_ground_dirt, tinted rgb(58, 54, 51) |
| <img src="rooms/mine_delve_ruined_floor.webp" width="96" alt="mine_delve_ruined_floor"> | `mine_delve_ruined_floor` | mine_delve_ruined (ruined District of mine_delve) | Kenney picture floor_ground_dirt, tinted rgb(39, 38, 37) |
| <img src="rooms/mine_delve_ruined_wall.webp" width="96" alt="mine_delve_ruined_wall"> | `mine_delve_ruined_wall` | mine_delve_ruined (ruined District of mine_delve) | Kenney picture wall_rock, tinted rgb(46, 46, 47) |
| <img src="rooms/mine_delve_wall.webp" width="96" alt="mine_delve_wall"> | `mine_delve_wall` | mine_delve (dungeon theme) | Kenney picture wall_rock, tinted rgb(66, 66, 67) |
| <img src="rooms/rock_ceiling.webp" width="96" alt="rock_ceiling"> | `rock_ceiling` | rock (set) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/rock_floor.webp" width="96" alt="rock_floor"> | `rock_floor` | rock (set) | Kenney picture floor_ground_dirt, tinted rgb(95, 88, 80) |
| <img src="rooms/rock_wall.webp" width="96" alt="rock_wall"> | `rock_wall` | rock (set) | Kenney picture wall_rock, tinted rgb(110, 100, 92) |
| <img src="rooms/sunken_ruin_abandoned_floor.webp" width="96" alt="sunken_ruin_abandoned_floor"> | `sunken_ruin_abandoned_floor` | sunken_ruin_abandoned (abandoned District of sunken_ruin) | Kenney picture floor_stone_sand_random_depth, tinted rgb(38, 43, 41) |
| <img src="rooms/sunken_ruin_abandoned_wall.webp" width="96" alt="sunken_ruin_abandoned_wall"> | `sunken_ruin_abandoned_wall` | sunken_ruin_abandoned (abandoned District of sunken_ruin) | Kenney picture wall_brick_stone_center_depth, tinted rgb(75, 80, 78) |
| <img src="rooms/sunken_ruin_ceiling.webp" width="96" alt="sunken_ruin_ceiling"> | `sunken_ruin_ceiling` | sunken_ruin (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/sunken_ruin_floor.webp" width="96" alt="sunken_ruin_floor"> | `sunken_ruin_floor` | sunken_ruin (dungeon theme) | Kenney picture floor_stone_sand_random_depth, tinted rgb(42, 53, 49) |
| <img src="rooms/sunken_ruin_ruined_floor.webp" width="96" alt="sunken_ruin_ruined_floor"> | `sunken_ruin_ruined_floor` | sunken_ruin_ruined (ruined District of sunken_ruin) | Kenney picture floor_stone_sand_random_depth, tinted rgb(33, 34, 34) |
| <img src="rooms/sunken_ruin_ruined_wall.webp" width="96" alt="sunken_ruin_ruined_wall"> | `sunken_ruin_ruined_wall` | sunken_ruin_ruined (ruined District of sunken_ruin) | Kenney picture wall_brick_stone_center_depth, tinted rgb(63, 65, 64) |
| <img src="rooms/sunken_ruin_wall.webp" width="96" alt="sunken_ruin_wall"> | `sunken_ruin_wall` | sunken_ruin (dungeon theme) | Kenney picture wall_brick_stone_center_depth, tinted rgb(86, 96, 92) |
| <img src="rooms/temple_abandoned_floor.webp" width="96" alt="temple_abandoned_floor"> | `temple_abandoned_floor` | temple_abandoned (abandoned District of temple) | Kenney picture floor_tiles_tan_large, tinted rgb(86, 79, 68) |
| <img src="rooms/temple_abandoned_wall.webp" width="96" alt="temple_abandoned_wall"> | `temple_abandoned_wall` | temple_abandoned (abandoned District of temple) | Kenney picture wall_brick_sand_center, tinted rgb(108, 102, 93) |
| <img src="rooms/temple_ceiling.webp" width="96" alt="temple_ceiling"> | `temple_ceiling` | temple (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/temple_floor.webp" width="96" alt="temple_floor"> | `temple_floor` | temple (dungeon theme) | Kenney picture floor_tiles_tan_large, tinted rgb(112, 94, 68) |
| <img src="rooms/temple_ruined_floor.webp" width="96" alt="temple_ruined_floor"> | `temple_ruined_floor` | temple_ruined (ruined District of temple) | Kenney picture floor_tiles_tan_large, tinted rgb(68, 64, 60) |
| <img src="rooms/temple_ruined_wall.webp" width="96" alt="temple_ruined_wall"> | `temple_ruined_wall` | temple_ruined (ruined District of temple) | Kenney picture wall_brick_sand_center, tinted rgb(86, 84, 80) |
| <img src="rooms/temple_wall.webp" width="96" alt="temple_wall"> | `temple_wall` | temple (dungeon theme) | Kenney picture wall_brick_sand_center, tinted rgb(135, 122, 100) |
| <img src="rooms/tomb_abandoned_floor.webp" width="96" alt="tomb_abandoned_floor"> | `tomb_abandoned_floor` | tomb_abandoned (abandoned District of tomb) | Kenney picture floor_stone, tinted rgb(71, 70, 68) |
| <img src="rooms/tomb_abandoned_wall.webp" width="96" alt="tomb_abandoned_wall"> | `tomb_abandoned_wall` | tomb_abandoned (abandoned District of tomb) | Kenney picture wall_brick_small_stone, tinted rgb(83, 82, 80) |
| <img src="rooms/tomb_ceiling.webp" width="96" alt="tomb_ceiling"> | `tomb_ceiling` | tomb (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/tomb_floor.webp" width="96" alt="tomb_floor"> | `tomb_floor` | tomb (dungeon theme) | Kenney picture floor_stone, tinted rgb(85, 82, 78) |
| <img src="rooms/tomb_ruined_floor.webp" width="96" alt="tomb_ruined_floor"> | `tomb_ruined_floor` | tomb_ruined (ruined District of tomb) | Kenney picture floor_stone, tinted rgb(58, 57, 57) |
| <img src="rooms/tomb_ruined_wall.webp" width="96" alt="tomb_ruined_wall"> | `tomb_ruined_wall` | tomb_ruined (ruined District of tomb) | Kenney picture wall_brick_small_stone, tinted rgb(68, 67, 66) |
| <img src="rooms/tomb_wall.webp" width="96" alt="tomb_wall"> | `tomb_wall` | tomb (dungeon theme) | Kenney picture wall_brick_small_stone, tinted rgb(100, 96, 92) |
| <img src="rooms/war_city_abandoned_floor.webp" width="96" alt="war_city_abandoned_floor"> | `war_city_abandoned_floor` | war_city_abandoned (abandoned District of war_city) | Kenney picture floor_stone_pattern_small_depth, tinted rgb(68, 66, 65) |
| <img src="rooms/war_city_abandoned_wall.webp" width="96" alt="war_city_abandoned_wall"> | `war_city_abandoned_wall` | war_city_abandoned (abandoned District of war_city) | Kenney picture wall_brick_stone_center, tinted rgb(77, 69, 62) |
| <img src="rooms/war_city_ceiling.webp" width="96" alt="war_city_ceiling"> | `war_city_ceiling` | war_city (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/war_city_floor.webp" width="96" alt="war_city_floor"> | `war_city_floor` | war_city (dungeon theme) | Kenney picture floor_stone_pattern_small_depth, tinted rgb(82, 78, 74) |
| <img src="rooms/war_city_ruined_floor.webp" width="96" alt="war_city_ruined_floor"> | `war_city_ruined_floor` | war_city_ruined (ruined District of war_city) | Kenney picture floor_stone_pattern_small_depth, tinted rgb(55, 55, 54) |
| <img src="rooms/war_city_ruined_wall.webp" width="96" alt="war_city_ruined_wall"> | `war_city_ruined_wall` | war_city_ruined (ruined District of war_city) | Kenney picture wall_brick_stone_center, tinted rgb(60, 57, 54) |
| <img src="rooms/war_city_wall.webp" width="96" alt="war_city_wall"> | `war_city_wall` | war_city (dungeon theme) | Kenney picture wall_brick_stone_center, tinted rgb(100, 80, 65) |
| <img src="rooms/warren_abandoned_floor.webp" width="96" alt="warren_abandoned_floor"> | `warren_abandoned_floor` | warren_abandoned (abandoned District of warren) | Kenney picture floor_ground_dirt, tinted rgb(70, 62, 54) |
| <img src="rooms/warren_abandoned_wall.webp" width="96" alt="warren_abandoned_wall"> | `warren_abandoned_wall` | warren_abandoned (abandoned District of warren) | Kenney picture floor_ground_dirt, tinted rgb(85, 73, 63) |
| <img src="rooms/warren_ceiling.webp" width="96" alt="warren_ceiling"> | `warren_ceiling` | warren (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/warren_floor.webp" width="96" alt="warren_floor"> | `warren_floor` | warren (dungeon theme) | Kenney picture floor_ground_dirt, tinted rgb(92, 72, 55) |
| <img src="rooms/warren_ruined_floor.webp" width="96" alt="warren_ruined_floor"> | `warren_ruined_floor` | warren_ruined (ruined District of warren) | Kenney picture floor_ground_dirt, tinted rgb(54, 51, 48) |
| <img src="rooms/warren_ruined_wall.webp" width="96" alt="warren_ruined_wall"> | `warren_ruined_wall` | warren_ruined (ruined District of warren) | Kenney picture floor_ground_dirt, tinted rgb(66, 61, 57) |
| <img src="rooms/warren_wall.webp" width="96" alt="warren_wall"> | `warren_wall` | warren (dungeon theme) | Kenney picture floor_ground_dirt, tinted rgb(114, 85, 62) |
| <img src="rooms/water_ceiling.webp" width="96" alt="water_ceiling"> | `water_ceiling` | water (elemental tint) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/water_floor.webp" width="96" alt="water_floor"> | `water_floor` | water (elemental tint) | Kenney picture floor_stone_sand_random_depth, tinted rgb(42, 53, 49) |
| <img src="rooms/water_wall.webp" width="96" alt="water_wall"> | `water_wall` | water (elemental tint) | Kenney picture wall_brick_stone_center_depth, tinted rgb(86, 96, 92) |
| <img src="rooms/wilderness_floor.webp" width="96" alt="wilderness_floor"> | `wilderness_floor` | wilderness (set) | Kenney picture floor_ground_grass, tinted rgb(90, 110, 70) |
| <img src="rooms/wilderness_wall.webp" width="96" alt="wilderness_wall"> | `wilderness_wall` | wilderness (set) | Kenney picture wall_rock, tinted rgb(120, 115, 100) |
| <img src="rooms/wizard_lair_abandoned_floor.webp" width="96" alt="wizard_lair_abandoned_floor"> | `wizard_lair_abandoned_floor` | wizard_lair_abandoned (abandoned District of wizard_lair) | Kenney picture floor_tiles_blue_small_damaged, tinted rgb(66, 65, 68) |
| <img src="rooms/wizard_lair_abandoned_wall.webp" width="96" alt="wizard_lair_abandoned_wall"> | `wizard_lair_abandoned_wall` | wizard_lair_abandoned (abandoned District of wizard_lair) | Kenney picture wall_stone_depth, tinted rgb(78, 76, 82) |
| <img src="rooms/wizard_lair_ceiling.webp" width="96" alt="wizard_lair_ceiling"> | `wizard_lair_ceiling` | wizard_lair (dungeon theme) | Kenney picture wall_rock, tinted rgb(60, 56, 52) |
| <img src="rooms/wizard_lair_floor.webp" width="96" alt="wizard_lair_floor"> | `wizard_lair_floor` | wizard_lair (dungeon theme) | Kenney picture floor_tiles_blue_small, tinted rgb(78, 74, 82) |
| <img src="rooms/wizard_lair_ruined_floor.webp" width="96" alt="wizard_lair_ruined_floor"> | `wizard_lair_ruined_floor` | wizard_lair_ruined (ruined District of wizard_lair) | Kenney picture floor_tiles_blue_small_damaged, tinted rgb(55, 54, 55) |
| <img src="rooms/wizard_lair_ruined_wall.webp" width="96" alt="wizard_lair_ruined_wall"> | `wizard_lair_ruined_wall` | wizard_lair_ruined (ruined District of wizard_lair) | Kenney picture wall_stone_depth, tinted rgb(65, 64, 66) |
| <img src="rooms/wizard_lair_wall.webp" width="96" alt="wizard_lair_wall"> | `wizard_lair_wall` | wizard_lair (dungeon theme) | Kenney picture wall_stone_depth, tinted rgb(92, 86, 100) |

## Room surfaces, our own generated pictures

The same surfaces in the Textures mode 'procedural': painted by their recipe (styles/texture_recipes.json). A default dungeon draws these wherever the accepted art pack has no picture; the pack's own pictures are on the Art packs page.

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="rooms-painted/cave_abandoned_floor.webp" width="96" alt="cave_abandoned_floor"> | `cave_abandoned_floor` | cave_abandoned (abandoned District of cave) | recipe cave_rock (by theme), in rgb(60, 61, 62) |
| <img src="rooms-painted/cave_abandoned_wall.webp" width="96" alt="cave_abandoned_wall"> | `cave_abandoned_wall` | cave_abandoned (abandoned District of cave) | recipe cave_rock (by theme), in rgb(73, 73, 75) |
| <img src="rooms-painted/cave_ceiling.webp" width="96" alt="cave_ceiling"> | `cave_ceiling` | cave (dungeon theme) | recipe cave_rock (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/cave_floor.webp" width="96" alt="cave_floor"> | `cave_floor` | cave (dungeon theme) | recipe cave_rock (by theme), in rgb(70, 72, 74) |
| <img src="rooms-painted/cave_ruined_floor.webp" width="96" alt="cave_ruined_floor"> | `cave_ruined_floor` | cave_ruined (ruined District of cave) | recipe cave_rock (by theme), in rgb(50, 50, 51) |
| <img src="rooms-painted/cave_ruined_wall.webp" width="96" alt="cave_ruined_wall"> | `cave_ruined_wall` | cave_ruined (ruined District of cave) | recipe cave_rock (by theme), in rgb(60, 61, 61) |
| <img src="rooms-painted/cave_wall.webp" width="96" alt="cave_wall"> | `cave_wall` | cave (dungeon theme) | recipe cave_rock (by theme), in rgb(84, 86, 90) |
| <img src="rooms-painted/city_ceiling.webp" width="96" alt="city_ceiling"> | `city_ceiling` | city (set) | recipe sky (by set), in rgb(120, 140, 170) |
| <img src="rooms-painted/city_floor.webp" width="96" alt="city_floor"> | `city_floor` | city (set) | recipe cobble (by set), in rgb(130, 125, 118) |
| <img src="rooms-painted/city_wall.webp" width="96" alt="city_wall"> | `city_wall` | city (set) | recipe plaster (by set), in rgb(150, 140, 125) |
| <img src="rooms-painted/corrupted_sanctum_abandoned_floor.webp" width="96" alt="corrupted_sanctum_abandoned_floor"> | `corrupted_sanctum_abandoned_floor` | corrupted_sanctum_abandoned (abandoned District of corrupted_sanctum) | recipe polished (by theme), in rgb(52, 50, 49) |
| <img src="rooms-painted/corrupted_sanctum_abandoned_wall.webp" width="96" alt="corrupted_sanctum_abandoned_wall"> | `corrupted_sanctum_abandoned_wall` | corrupted_sanctum_abandoned (abandoned District of corrupted_sanctum) | recipe dressed_stone (by theme), in rgb(93, 91, 89) |
| <img src="rooms-painted/corrupted_sanctum_ceiling.webp" width="96" alt="corrupted_sanctum_ceiling"> | `corrupted_sanctum_ceiling` | corrupted_sanctum (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/corrupted_sanctum_floor.webp" width="96" alt="corrupted_sanctum_floor"> | `corrupted_sanctum_floor` | corrupted_sanctum (dungeon theme) | recipe polished (by theme), in rgb(63, 58, 56) |
| <img src="rooms-painted/corrupted_sanctum_ruined_floor.webp" width="96" alt="corrupted_sanctum_ruined_floor"> | `corrupted_sanctum_ruined_floor` | corrupted_sanctum_ruined (ruined District of corrupted_sanctum) | recipe polished (by theme), in rgb(42, 41, 41) |
| <img src="rooms-painted/corrupted_sanctum_ruined_wall.webp" width="96" alt="corrupted_sanctum_ruined_wall"> | `corrupted_sanctum_ruined_wall` | corrupted_sanctum_ruined (ruined District of corrupted_sanctum) | recipe dressed_stone (by theme), in rgb(76, 75, 74) |
| <img src="rooms-painted/corrupted_sanctum_wall.webp" width="96" alt="corrupted_sanctum_wall"> | `corrupted_sanctum_wall` | corrupted_sanctum (dungeon theme) | recipe dressed_stone (by theme), in rgb(112, 107, 103) |
| <img src="rooms-painted/craft_beam_wall.webp" width="96" alt="craft_beam_wall"> | `craft_beam_wall` | craft_beam (set) | recipe timber (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_black_marble_floor.webp" width="96" alt="craft_black_marble_floor"> | `craft_black_marble_floor` | craft_black_marble (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_bronze_verdigris_wall.webp" width="96" alt="craft_bronze_verdigris_wall"> | `craft_bronze_verdigris_wall` | craft_bronze_verdigris (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_deck_floor.webp" width="96" alt="craft_deck_floor"> | `craft_deck_floor` | craft_deck (set) | recipe timber (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_door_architrave_wall.webp" width="96" alt="craft_door_architrave_wall"> | `craft_door_architrave_wall` | craft_door_architrave (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_casing_wall.webp" width="96" alt="craft_door_casing_wall"> | `craft_door_casing_wall` | craft_door_casing (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_gauged_wall.webp" width="96" alt="craft_door_gauged_wall"> | `craft_door_gauged_wall` | craft_door_gauged (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_gilt_wall.webp" width="96" alt="craft_door_gilt_wall"> | `craft_door_gilt_wall` | craft_door_gilt (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_iron_wall.webp" width="96" alt="craft_door_iron_wall"> | `craft_door_iron_wall` | craft_door_iron (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_rustic_wall.webp" width="96" alt="craft_door_rustic_wall"> | `craft_door_rustic_wall` | craft_door_rustic (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_stucco_wall.webp" width="96" alt="craft_door_stucco_wall"> | `craft_door_stucco_wall` | craft_door_stucco (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_door_surround_wall.webp" width="96" alt="craft_door_surround_wall"> | `craft_door_surround_wall` | craft_door_surround (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_gem_wall.webp" width="96" alt="craft_gem_wall"> | `craft_gem_wall` | craft_gem (set) | recipe gem (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_gold_band_wall.webp" width="96" alt="craft_gold_band_wall"> | `craft_gold_band_wall` | craft_gold_band (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_gold_veined_white_floor.webp" width="96" alt="craft_gold_veined_white_floor"> | `craft_gold_veined_white_floor` | craft_gold_veined_white (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_iron_grate_floor.webp" width="96" alt="craft_iron_grate_floor"> | `craft_iron_grate_floor` | craft_iron_grate (set) | recipe metal (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_iron_rust_wall.webp" width="96" alt="craft_iron_rust_wall"> | `craft_iron_rust_wall` | craft_iron_rust (set) | recipe metal (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_malachite_floor.webp" width="96" alt="craft_malachite_floor"> | `craft_malachite_floor` | craft_malachite (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_ossuary_cemented_wall.webp" width="96" alt="craft_ossuary_cemented_wall"> | `craft_ossuary_cemented_wall` | craft_ossuary_cemented (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_ossuary_footing_wall.webp" width="96" alt="craft_ossuary_footing_wall"> | `craft_ossuary_footing_wall` | craft_ossuary_footing (set) | recipe brick (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_ossuary_shelves_wall.webp" width="96" alt="craft_ossuary_shelves_wall"> | `craft_ossuary_shelves_wall` | craft_ossuary_shelves (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_ossuary_wall.webp" width="96" alt="craft_ossuary_wall"> | `craft_ossuary_wall` | craft_ossuary (set) | recipe bones (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_pale_grey_marble_floor.webp" width="96" alt="craft_pale_grey_marble_floor"> | `craft_pale_grey_marble_floor` | craft_pale_grey_marble (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_relief_figures_wall.webp" width="96" alt="craft_relief_figures_wall"> | `craft_relief_figures_wall` | craft_relief_figures (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_relief_glyph_wall.webp" width="96" alt="craft_relief_glyph_wall"> | `craft_relief_glyph_wall` | craft_relief_glyph (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_relief_leaf_wall.webp" width="96" alt="craft_relief_leaf_wall"> | `craft_relief_leaf_wall` | craft_relief_leaf (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_relief_niches_wall.webp" width="96" alt="craft_relief_niches_wall"> | `craft_relief_niches_wall` | craft_relief_niches (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_relief_serpent_wall.webp" width="96" alt="craft_relief_serpent_wall"> | `craft_relief_serpent_wall` | craft_relief_serpent (set) | recipe relief (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_sandstone_floor.webp" width="96" alt="craft_sandstone_floor"> | `craft_sandstone_floor` | craft_sandstone (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_serpentine_floor.webp" width="96" alt="craft_serpentine_floor"> | `craft_serpentine_floor` | craft_serpentine (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_statuary_white_floor.webp" width="96" alt="craft_statuary_white_floor"> | `craft_statuary_white_floor` | craft_statuary_white (set) | recipe polished (by set), in rgb(95, 88, 80) |
| <img src="rooms-painted/craft_trim_dentil_wall.webp" width="96" alt="craft_trim_dentil_wall"> | `craft_trim_dentil_wall` | craft_trim_dentil (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_trim_moulding_wall.webp" width="96" alt="craft_trim_moulding_wall"> | `craft_trim_moulding_wall` | craft_trim_moulding (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_trim_rope_wall.webp" width="96" alt="craft_trim_rope_wall"> | `craft_trim_rope_wall` | craft_trim_rope (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_trim_sill_wall.webp" width="96" alt="craft_trim_sill_wall"> | `craft_trim_sill_wall` | craft_trim_sill (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_trim_skulls_wall.webp" width="96" alt="craft_trim_skulls_wall"> | `craft_trim_skulls_wall` | craft_trim_skulls (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_trim_strap_wall.webp" width="96" alt="craft_trim_strap_wall"> | `craft_trim_strap_wall` | craft_trim_strap (set) | recipe trim (by set), in rgb(110, 100, 92) |
| <img src="rooms-painted/craft_vault_coffered_ceiling.webp" width="96" alt="craft_vault_coffered_ceiling"> | `craft_vault_coffered_ceiling` | craft_vault_coffered (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms-painted/craft_vault_corbel_ceiling.webp" width="96" alt="craft_vault_corbel_ceiling"> | `craft_vault_corbel_ceiling` | craft_vault_corbel (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms-painted/craft_vault_herringbone_ceiling.webp" width="96" alt="craft_vault_herringbone_ceiling"> | `craft_vault_herringbone_ceiling` | craft_vault_herringbone (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms-painted/craft_vault_rib_ceiling.webp" width="96" alt="craft_vault_rib_ceiling"> | `craft_vault_rib_ceiling` | craft_vault_rib (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms-painted/craft_vault_running_ceiling.webp" width="96" alt="craft_vault_running_ceiling"> | `craft_vault_running_ceiling` | craft_vault_running (set) | recipe vault (by set), in rgb(60, 56, 52) |
| <img src="rooms-painted/dungeon_ceiling.webp" width="96" alt="dungeon_ceiling"> | `dungeon_ceiling` | dungeon; any set with no ceiling of its own | recipe cave_rock (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/dungeon_floor.webp" width="96" alt="dungeon_floor"> | `dungeon_floor` | dungeon; any set with no floor of its own | recipe flagstone (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/dungeon_wall.webp" width="96" alt="dungeon_wall"> | `dungeon_wall` | dungeon; any set with no wall of its own | recipe dressed_stone (by theme), in rgb(110, 100, 92) |
| <img src="rooms-painted/fortress_abandoned_floor.webp" width="96" alt="fortress_abandoned_floor"> | `fortress_abandoned_floor` | fortress_abandoned (abandoned District of fortress) | recipe flagstone (by theme), in rgb(78, 75, 71) |
| <img src="rooms-painted/fortress_abandoned_wall.webp" width="96" alt="fortress_abandoned_wall"> | `fortress_abandoned_wall` | fortress_abandoned (abandoned District of fortress) | recipe dressed_stone (by theme), in rgb(91, 88, 84) |
| <img src="rooms-painted/fortress_ceiling.webp" width="96" alt="fortress_ceiling"> | `fortress_ceiling` | fortress (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/fortress_floor.webp" width="96" alt="fortress_floor"> | `fortress_floor` | fortress (dungeon theme) | recipe flagstone (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/fortress_ruined_floor.webp" width="96" alt="fortress_ruined_floor"> | `fortress_ruined_floor` | fortress_ruined (ruined District of fortress) | recipe flagstone (by theme), in rgb(63, 61, 60) |
| <img src="rooms-painted/fortress_ruined_wall.webp" width="96" alt="fortress_ruined_wall"> | `fortress_ruined_wall` | fortress_ruined (ruined District of fortress) | recipe dressed_stone (by theme), in rgb(74, 72, 71) |
| <img src="rooms-painted/fortress_wall.webp" width="96" alt="fortress_wall"> | `fortress_wall` | fortress (dungeon theme) | recipe dressed_stone (by theme), in rgb(112, 103, 94) |
| <img src="rooms-painted/ice_ceiling.webp" width="96" alt="ice_ceiling"> | `ice_ceiling` | ice (elemental tint) | recipe ice (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/ice_floor.webp" width="96" alt="ice_floor"> | `ice_floor` | ice (elemental tint) | recipe flagstone (by theme), in rgb(150, 165, 180) |
| <img src="rooms-painted/ice_keep_abandoned_floor.webp" width="96" alt="ice_keep_abandoned_floor"> | `ice_keep_abandoned_floor` | ice_keep_abandoned (abandoned District of ice_keep) | recipe flagstone (by theme), in rgb(134, 140, 147) |
| <img src="rooms-painted/ice_keep_abandoned_rock_floor.webp" width="96" alt="ice_keep_abandoned_rock_floor"> | `ice_keep_abandoned_rock_floor` | ice_keep_abandoned_rock (set) | recipe ice (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/ice_keep_abandoned_wall.webp" width="96" alt="ice_keep_abandoned_wall"> | `ice_keep_abandoned_wall` | ice_keep_abandoned (abandoned District of ice_keep) | recipe ice (by theme), in rgb(143, 149, 158) |
| <img src="rooms-painted/ice_keep_ceiling.webp" width="96" alt="ice_keep_ceiling"> | `ice_keep_ceiling` | ice_keep (dungeon theme) | recipe ice (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/ice_keep_floor.webp" width="96" alt="ice_keep_floor"> | `ice_keep_floor` | ice_keep (dungeon theme) | recipe flagstone (by theme), in rgb(150, 165, 180) |
| <img src="rooms-painted/ice_keep_rock_floor.webp" width="96" alt="ice_keep_rock_floor"> | `ice_keep_rock_floor` | ice_keep_rock (set) | recipe ice (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/ice_keep_ruined_floor.webp" width="96" alt="ice_keep_ruined_floor"> | `ice_keep_ruined_floor` | ice_keep_ruined (ruined District of ice_keep) | recipe flagstone (by theme), in rgb(113, 115, 118) |
| <img src="rooms-painted/ice_keep_ruined_rock_floor.webp" width="96" alt="ice_keep_ruined_rock_floor"> | `ice_keep_ruined_rock_floor` | ice_keep_ruined_rock (set) | recipe ice (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/ice_keep_ruined_wall.webp" width="96" alt="ice_keep_ruined_wall"> | `ice_keep_ruined_wall` | ice_keep_ruined (ruined District of ice_keep) | recipe ice (by theme), in rgb(121, 123, 127) |
| <img src="rooms-painted/ice_keep_wall.webp" width="96" alt="ice_keep_wall"> | `ice_keep_wall` | ice_keep (dungeon theme) | recipe ice (by theme), in rgb(160, 175, 195) |
| <img src="rooms-painted/ice_rock_floor.webp" width="96" alt="ice_rock_floor"> | `ice_rock_floor` | ice_rock (set) | recipe ice (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/ice_wall.webp" width="96" alt="ice_wall"> | `ice_wall` | ice (elemental tint) | recipe ice (by theme), in rgb(160, 175, 195) |
| <img src="rooms-painted/lava_floor.webp" width="96" alt="lava_floor"> | `lava_floor` | lava (elemental tint) | recipe earth (by theme), in rgb(62, 49, 42) |
| <img src="rooms-painted/lava_forge_abandoned_floor.webp" width="96" alt="lava_forge_abandoned_floor"> | `lava_forge_abandoned_floor` | lava_forge_abandoned (abandoned District of lava_forge) | recipe earth (by theme), in rgb(48, 42, 40) |
| <img src="rooms-painted/lava_forge_abandoned_wall.webp" width="96" alt="lava_forge_abandoned_wall"> | `lava_forge_abandoned_wall` | lava_forge_abandoned (abandoned District of lava_forge) | recipe cave_rock (by theme), in rgb(81, 71, 67) |
| <img src="rooms-painted/lava_forge_floor.webp" width="96" alt="lava_forge_floor"> | `lava_forge_floor` | lava_forge (dungeon theme) | recipe earth (by theme), in rgb(62, 49, 42) |
| <img src="rooms-painted/lava_forge_ruined_floor.webp" width="96" alt="lava_forge_ruined_floor"> | `lava_forge_ruined_floor` | lava_forge_ruined (ruined District of lava_forge) | recipe earth (by theme), in rgb(38, 35, 34) |
| <img src="rooms-painted/lava_forge_ruined_wall.webp" width="96" alt="lava_forge_ruined_wall"> | `lava_forge_ruined_wall` | lava_forge_ruined (ruined District of lava_forge) | recipe cave_rock (by theme), in rgb(63, 59, 58) |
| <img src="rooms-painted/lava_forge_wall.webp" width="96" alt="lava_forge_wall"> | `lava_forge_wall` | lava_forge (dungeon theme) | recipe cave_rock (by theme), in rgb(104, 82, 72) |
| <img src="rooms-painted/lava_wall.webp" width="96" alt="lava_wall"> | `lava_wall` | lava (elemental tint) | recipe cave_rock (by theme), in rgb(104, 82, 72) |
| <img src="rooms-painted/mine_delve_abandoned_floor.webp" width="96" alt="mine_delve_abandoned_floor"> | `mine_delve_abandoned_floor` | mine_delve_abandoned (abandoned District of mine_delve) | recipe earth (by theme), in rgb(48, 46, 45) |
| <img src="rooms-painted/mine_delve_abandoned_wall.webp" width="96" alt="mine_delve_abandoned_wall"> | `mine_delve_abandoned_wall` | mine_delve_abandoned (abandoned District of mine_delve) | recipe cave_rock (by theme), in rgb(56, 56, 57) |
| <img src="rooms-painted/mine_delve_ceiling.webp" width="96" alt="mine_delve_ceiling"> | `mine_delve_ceiling` | mine_delve (dungeon theme) | recipe cave_rock (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/mine_delve_floor.webp" width="96" alt="mine_delve_floor"> | `mine_delve_floor` | mine_delve (dungeon theme) | recipe earth (by theme), in rgb(58, 54, 51) |
| <img src="rooms-painted/mine_delve_ruined_floor.webp" width="96" alt="mine_delve_ruined_floor"> | `mine_delve_ruined_floor` | mine_delve_ruined (ruined District of mine_delve) | recipe earth (by theme), in rgb(39, 38, 37) |
| <img src="rooms-painted/mine_delve_ruined_wall.webp" width="96" alt="mine_delve_ruined_wall"> | `mine_delve_ruined_wall` | mine_delve_ruined (ruined District of mine_delve) | recipe cave_rock (by theme), in rgb(46, 46, 47) |
| <img src="rooms-painted/mine_delve_wall.webp" width="96" alt="mine_delve_wall"> | `mine_delve_wall` | mine_delve (dungeon theme) | recipe cave_rock (by theme), in rgb(66, 66, 67) |
| <img src="rooms-painted/rock_ceiling.webp" width="96" alt="rock_ceiling"> | `rock_ceiling` | rock (set) | recipe cave_rock (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/rock_floor.webp" width="96" alt="rock_floor"> | `rock_floor` | rock (set) | recipe cave_rock (by theme), in rgb(95, 88, 80) |
| <img src="rooms-painted/rock_wall.webp" width="96" alt="rock_wall"> | `rock_wall` | rock (set) | recipe cave_rock (by theme), in rgb(110, 100, 92) |
| <img src="rooms-painted/sunken_ruin_abandoned_floor.webp" width="96" alt="sunken_ruin_abandoned_floor"> | `sunken_ruin_abandoned_floor` | sunken_ruin_abandoned (abandoned District of sunken_ruin) | recipe flagstone (by theme), in rgb(38, 43, 41) |
| <img src="rooms-painted/sunken_ruin_abandoned_wall.webp" width="96" alt="sunken_ruin_abandoned_wall"> | `sunken_ruin_abandoned_wall` | sunken_ruin_abandoned (abandoned District of sunken_ruin) | recipe dressed_stone (by theme), in rgb(75, 80, 78) |
| <img src="rooms-painted/sunken_ruin_ceiling.webp" width="96" alt="sunken_ruin_ceiling"> | `sunken_ruin_ceiling` | sunken_ruin (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/sunken_ruin_floor.webp" width="96" alt="sunken_ruin_floor"> | `sunken_ruin_floor` | sunken_ruin (dungeon theme) | recipe flagstone (by theme), in rgb(42, 53, 49) |
| <img src="rooms-painted/sunken_ruin_ruined_floor.webp" width="96" alt="sunken_ruin_ruined_floor"> | `sunken_ruin_ruined_floor` | sunken_ruin_ruined (ruined District of sunken_ruin) | recipe flagstone (by theme), in rgb(33, 34, 34) |
| <img src="rooms-painted/sunken_ruin_ruined_wall.webp" width="96" alt="sunken_ruin_ruined_wall"> | `sunken_ruin_ruined_wall` | sunken_ruin_ruined (ruined District of sunken_ruin) | recipe dressed_stone (by theme), in rgb(63, 65, 64) |
| <img src="rooms-painted/sunken_ruin_wall.webp" width="96" alt="sunken_ruin_wall"> | `sunken_ruin_wall` | sunken_ruin (dungeon theme) | recipe dressed_stone (by theme), in rgb(86, 96, 92) |
| <img src="rooms-painted/temple_abandoned_floor.webp" width="96" alt="temple_abandoned_floor"> | `temple_abandoned_floor` | temple_abandoned (abandoned District of temple) | recipe polished (by theme), in rgb(86, 79, 68) |
| <img src="rooms-painted/temple_abandoned_wall.webp" width="96" alt="temple_abandoned_wall"> | `temple_abandoned_wall` | temple_abandoned (abandoned District of temple) | recipe dressed_stone (by theme), in rgb(108, 102, 93) |
| <img src="rooms-painted/temple_ceiling.webp" width="96" alt="temple_ceiling"> | `temple_ceiling` | temple (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/temple_floor.webp" width="96" alt="temple_floor"> | `temple_floor` | temple (dungeon theme) | recipe polished (by theme), in rgb(112, 94, 68) |
| <img src="rooms-painted/temple_ruined_floor.webp" width="96" alt="temple_ruined_floor"> | `temple_ruined_floor` | temple_ruined (ruined District of temple) | recipe polished (by theme), in rgb(68, 64, 60) |
| <img src="rooms-painted/temple_ruined_wall.webp" width="96" alt="temple_ruined_wall"> | `temple_ruined_wall` | temple_ruined (ruined District of temple) | recipe dressed_stone (by theme), in rgb(86, 84, 80) |
| <img src="rooms-painted/temple_wall.webp" width="96" alt="temple_wall"> | `temple_wall` | temple (dungeon theme) | recipe dressed_stone (by theme), in rgb(135, 122, 100) |
| <img src="rooms-painted/tomb_abandoned_floor.webp" width="96" alt="tomb_abandoned_floor"> | `tomb_abandoned_floor` | tomb_abandoned (abandoned District of tomb) | recipe polished (by theme), in rgb(71, 70, 68) |
| <img src="rooms-painted/tomb_abandoned_wall.webp" width="96" alt="tomb_abandoned_wall"> | `tomb_abandoned_wall` | tomb_abandoned (abandoned District of tomb) | recipe dressed_stone (by theme), in rgb(83, 82, 80) |
| <img src="rooms-painted/tomb_ceiling.webp" width="96" alt="tomb_ceiling"> | `tomb_ceiling` | tomb (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/tomb_floor.webp" width="96" alt="tomb_floor"> | `tomb_floor` | tomb (dungeon theme) | recipe polished (by theme), in rgb(85, 82, 78) |
| <img src="rooms-painted/tomb_ruined_floor.webp" width="96" alt="tomb_ruined_floor"> | `tomb_ruined_floor` | tomb_ruined (ruined District of tomb) | recipe polished (by theme), in rgb(58, 57, 57) |
| <img src="rooms-painted/tomb_ruined_wall.webp" width="96" alt="tomb_ruined_wall"> | `tomb_ruined_wall` | tomb_ruined (ruined District of tomb) | recipe dressed_stone (by theme), in rgb(68, 67, 66) |
| <img src="rooms-painted/tomb_wall.webp" width="96" alt="tomb_wall"> | `tomb_wall` | tomb (dungeon theme) | recipe dressed_stone (by theme), in rgb(100, 96, 92) |
| <img src="rooms-painted/war_city_abandoned_floor.webp" width="96" alt="war_city_abandoned_floor"> | `war_city_abandoned_floor` | war_city_abandoned (abandoned District of war_city) | recipe cobble (by theme), in rgb(68, 66, 65) |
| <img src="rooms-painted/war_city_abandoned_wall.webp" width="96" alt="war_city_abandoned_wall"> | `war_city_abandoned_wall` | war_city_abandoned (abandoned District of war_city) | recipe metal (by theme), in rgb(77, 69, 62) |
| <img src="rooms-painted/war_city_ceiling.webp" width="96" alt="war_city_ceiling"> | `war_city_ceiling` | war_city (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/war_city_floor.webp" width="96" alt="war_city_floor"> | `war_city_floor` | war_city (dungeon theme) | recipe cobble (by theme), in rgb(82, 78, 74) |
| <img src="rooms-painted/war_city_ruined_floor.webp" width="96" alt="war_city_ruined_floor"> | `war_city_ruined_floor` | war_city_ruined (ruined District of war_city) | recipe cobble (by theme), in rgb(55, 55, 54) |
| <img src="rooms-painted/war_city_ruined_wall.webp" width="96" alt="war_city_ruined_wall"> | `war_city_ruined_wall` | war_city_ruined (ruined District of war_city) | recipe metal (by theme), in rgb(60, 57, 54) |
| <img src="rooms-painted/war_city_wall.webp" width="96" alt="war_city_wall"> | `war_city_wall` | war_city (dungeon theme) | recipe metal (by theme), in rgb(100, 80, 65) |
| <img src="rooms-painted/warren_abandoned_floor.webp" width="96" alt="warren_abandoned_floor"> | `warren_abandoned_floor` | warren_abandoned (abandoned District of warren) | recipe earth (by theme), in rgb(70, 62, 54) |
| <img src="rooms-painted/warren_abandoned_wall.webp" width="96" alt="warren_abandoned_wall"> | `warren_abandoned_wall` | warren_abandoned (abandoned District of warren) | recipe earth (by theme), in rgb(85, 73, 63) |
| <img src="rooms-painted/warren_ceiling.webp" width="96" alt="warren_ceiling"> | `warren_ceiling` | warren (dungeon theme) | recipe earth (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/warren_floor.webp" width="96" alt="warren_floor"> | `warren_floor` | warren (dungeon theme) | recipe earth (by theme), in rgb(92, 72, 55) |
| <img src="rooms-painted/warren_ruined_floor.webp" width="96" alt="warren_ruined_floor"> | `warren_ruined_floor` | warren_ruined (ruined District of warren) | recipe earth (by theme), in rgb(54, 51, 48) |
| <img src="rooms-painted/warren_ruined_wall.webp" width="96" alt="warren_ruined_wall"> | `warren_ruined_wall` | warren_ruined (ruined District of warren) | recipe earth (by theme), in rgb(66, 61, 57) |
| <img src="rooms-painted/warren_wall.webp" width="96" alt="warren_wall"> | `warren_wall` | warren (dungeon theme) | recipe earth (by theme), in rgb(114, 85, 62) |
| <img src="rooms-painted/water_ceiling.webp" width="96" alt="water_ceiling"> | `water_ceiling` | water (elemental tint) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/water_floor.webp" width="96" alt="water_floor"> | `water_floor` | water (elemental tint) | recipe flagstone (by theme), in rgb(42, 53, 49) |
| <img src="rooms-painted/water_wall.webp" width="96" alt="water_wall"> | `water_wall` | water (elemental tint) | recipe dressed_stone (by theme), in rgb(86, 96, 92) |
| <img src="rooms-painted/wilderness_floor.webp" width="96" alt="wilderness_floor"> | `wilderness_floor` | wilderness (set) | recipe flagstone (by fallback), in rgb(90, 110, 70) |
| <img src="rooms-painted/wilderness_wall.webp" width="96" alt="wilderness_wall"> | `wilderness_wall` | wilderness (set) | recipe dressed_stone (by fallback), in rgb(120, 115, 100) |
| <img src="rooms-painted/wizard_lair_abandoned_floor.webp" width="96" alt="wizard_lair_abandoned_floor"> | `wizard_lair_abandoned_floor` | wizard_lair_abandoned (abandoned District of wizard_lair) | recipe polished (by theme), in rgb(66, 65, 68) |
| <img src="rooms-painted/wizard_lair_abandoned_wall.webp" width="96" alt="wizard_lair_abandoned_wall"> | `wizard_lair_abandoned_wall` | wizard_lair_abandoned (abandoned District of wizard_lair) | recipe brick (by theme), in rgb(78, 76, 82) |
| <img src="rooms-painted/wizard_lair_ceiling.webp" width="96" alt="wizard_lair_ceiling"> | `wizard_lair_ceiling` | wizard_lair (dungeon theme) | recipe vault (by theme), in rgb(60, 56, 52) |
| <img src="rooms-painted/wizard_lair_floor.webp" width="96" alt="wizard_lair_floor"> | `wizard_lair_floor` | wizard_lair (dungeon theme) | recipe polished (by theme), in rgb(78, 74, 82) |
| <img src="rooms-painted/wizard_lair_ruined_floor.webp" width="96" alt="wizard_lair_ruined_floor"> | `wizard_lair_ruined_floor` | wizard_lair_ruined (ruined District of wizard_lair) | recipe polished (by theme), in rgb(55, 54, 55) |
| <img src="rooms-painted/wizard_lair_ruined_wall.webp" width="96" alt="wizard_lair_ruined_wall"> | `wizard_lair_ruined_wall` | wizard_lair_ruined (ruined District of wizard_lair) | recipe brick (by theme), in rgb(65, 64, 66) |
| <img src="rooms-painted/wizard_lair_wall.webp" width="96" alt="wizard_lair_wall"> | `wizard_lair_wall` | wizard_lair (dungeon theme) | recipe brick (by theme), in rgb(92, 86, 100) |

## Doorway frames

The pictures a doorway's frame stands in (rules/doors/themes.toml [doorways]): a stock picture, of which a default dungeon draws the accepted art pack's where it has one, or for a cut frame blocks in the colour of the wall it stands in.

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="doorways/doorway_dungeon_wall.webp" width="96" alt="doorway_dungeon_wall"> | `doorway_dungeon_wall` | doorway_cut (doorway) | blocks in the colour of dungeon_wall |
| <img src="doorways/doorway_floor_stone_sand_trimsheet_wall.webp" width="96" alt="doorway_floor_stone_sand_trimsheet_wall"> | `doorway_floor_stone_sand_trimsheet_wall` | doorway_floor_stone_sand_trimsheet (doorway) | Kenney picture floor_stone_sand_trimsheet, its own colour |
| <img src="doorways/doorway_floor_stone_trimsheet_wall.webp" width="96" alt="doorway_floor_stone_trimsheet_wall"> | `doorway_floor_stone_trimsheet_wall` | doorway_floor_stone_trimsheet (doorway) | Kenney picture floor_stone_trimsheet, its own colour |
| <img src="doorways/doorway_wall_wood_trimsheet_wall.webp" width="96" alt="doorway_wall_wood_trimsheet_wall"> | `doorway_wall_wood_trimsheet_wall` | doorway_wall_wood_trimsheet (doorway) | Kenney picture wall_wood_trimsheet, its own colour |

## Liquids

Lava and every painted liquid, pool and fall, as their animated loop (generators/textures/painters/liquids.py; which zone uses which: generators/liquid_looks.py). The checkerboard shows where a liquid is see-through.

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="liquids/liquid_acid.webp" width="96" alt="liquid_acid"> | `liquid_acid` | mine_delve slime | liquid painter, pool, 8 frames at 130 ms |
| <img src="liquids/liquid_acid_fall.webp" width="96" alt="liquid_acid_fall"> | `liquid_acid_fall` | falls (water columns) of: mine_delve slime | liquid painter, fall, 8 frames at 110 ms |
| <img src="liquids/liquid_blood.webp" width="96" alt="liquid_blood"> | `liquid_blood` | corrupted_sanctum slime | liquid painter, pool, 8 frames at 280 ms |
| <img src="liquids/liquid_blood_fall.webp" width="96" alt="liquid_blood_fall"> | `liquid_blood_fall` | falls (water columns) of: corrupted_sanctum slime | liquid painter, fall, 8 frames at 260 ms |
| <img src="liquids/liquid_bog_mud.webp" width="96" alt="liquid_bog_mud"> | `liquid_bog_mud` | warren slime | liquid painter, pool, 8 frames at 320 ms |
| <img src="liquids/liquid_bog_mud_fall.webp" width="96" alt="liquid_bog_mud_fall"> | `liquid_bog_mud_fall` | falls (water columns) of: warren slime | liquid painter, fall, 8 frames at 350 ms |
| <img src="liquids/liquid_dark_water.webp" width="96" alt="liquid_dark_water"> | `liquid_dark_water` | war_city water, water in any other dungeon | liquid painter, pool, 8 frames at 260 ms |
| <img src="liquids/liquid_dark_water_fall.webp" width="96" alt="liquid_dark_water_fall"> | `liquid_dark_water_fall` | falls (water columns) of: war_city water, water in any other dungeon | liquid painter, fall, 8 frames at 120 ms |
| <img src="liquids/liquid_dye_vat.webp" width="96" alt="liquid_dye_vat"> | `liquid_dye_vat` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 160 ms |
| <img src="liquids/liquid_dye_vat_fall.webp" width="96" alt="liquid_dye_vat_fall"> | `liquid_dye_vat_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 130 ms |
| <img src="liquids/liquid_dye_vat_indigo.webp" width="96" alt="liquid_dye_vat_indigo"> | `liquid_dye_vat_indigo` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 160 ms |
| <img src="liquids/liquid_dye_vat_indigo_fall.webp" width="96" alt="liquid_dye_vat_indigo_fall"> | `liquid_dye_vat_indigo_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 130 ms |
| <img src="liquids/liquid_dye_vat_saffron.webp" width="96" alt="liquid_dye_vat_saffron"> | `liquid_dye_vat_saffron` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 160 ms |
| <img src="liquids/liquid_dye_vat_saffron_fall.webp" width="96" alt="liquid_dye_vat_saffron_fall"> | `liquid_dye_vat_saffron_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 130 ms |
| <img src="liquids/liquid_ectoplasm.webp" width="96" alt="liquid_ectoplasm"> | `liquid_ectoplasm` | tomb water | liquid painter, pool, 8 frames at 210 ms, see-through |
| <img src="liquids/liquid_ectoplasm_fall.webp" width="96" alt="liquid_ectoplasm_fall"> | `liquid_ectoplasm_fall` | falls (water columns) of: tomb water | liquid painter, fall, 8 frames at 200 ms, see-through |
| <img src="liquids/liquid_fountain_water.webp" width="96" alt="liquid_fountain_water"> | `liquid_fountain_water` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 180 ms, see-through |
| <img src="liquids/liquid_fountain_water_fall.webp" width="96" alt="liquid_fountain_water_fall"> | `liquid_fountain_water_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 110 ms, see-through |
| <img src="liquids/liquid_holy_water.webp" width="96" alt="liquid_holy_water"> | `liquid_holy_water` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 200 ms, see-through |
| <img src="liquids/liquid_holy_water_fall.webp" width="96" alt="liquid_holy_water_fall"> | `liquid_holy_water_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 120 ms, see-through |
| <img src="liquids/liquid_hot_spring.webp" width="96" alt="liquid_hot_spring"> | `liquid_hot_spring` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 170 ms, see-through |
| <img src="liquids/liquid_hot_spring_fall.webp" width="96" alt="liquid_hot_spring_fall"> | `liquid_hot_spring_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 110 ms, see-through |
| <img src="liquids/liquid_icy_water.webp" width="96" alt="liquid_icy_water"> | `liquid_icy_water` | ice_keep water | liquid painter, pool, 8 frames at 320 ms, see-through |
| <img src="liquids/liquid_icy_water_fall.webp" width="96" alt="liquid_icy_water_fall"> | `liquid_icy_water_fall` | falls (water columns) of: ice_keep water | liquid painter, fall, 8 frames at 180 ms, see-through |
| <img src="liquids/liquid_lake_water.webp" width="96" alt="liquid_lake_water"> | `liquid_lake_water` | temple water, wilderness and outdoor dungeon water | liquid painter, pool, 8 frames at 180 ms, see-through |
| <img src="liquids/liquid_lake_water_fall.webp" width="96" alt="liquid_lake_water_fall"> | `liquid_lake_water_fall` | falls (water columns) of: temple water, wilderness and outdoor dungeon water | liquid painter, fall, 8 frames at 90 ms, see-through |
| <img src="liquids/liquid_lava.webp" width="96" alt="liquid_lava"> | `liquid_lava` | every lava pool, fissure and flow (rule key: lava) | liquid painter, pool, 16 frames at 220 ms |
| <img src="liquids/liquid_lava_fall.webp" width="96" alt="liquid_lava_fall"> | `liquid_lava_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 16 frames at 150 ms |
| <img src="liquids/liquid_mana.webp" width="96" alt="liquid_mana"> | `liquid_mana` | wizard_lair water | liquid painter, pool, 8 frames at 150 ms, see-through |
| <img src="liquids/liquid_mana_fall.webp" width="96" alt="liquid_mana_fall"> | `liquid_mana_fall` | falls (water columns) of: wizard_lair water | liquid painter, fall, 8 frames at 125 ms, see-through |
| <img src="liquids/liquid_mithril.webp" width="96" alt="liquid_mithril"> | `liquid_mithril` | lava_forge water | liquid painter, pool, 8 frames at 280 ms |
| <img src="liquids/liquid_mithril_fall.webp" width="96" alt="liquid_mithril_fall"> | `liquid_mithril_fall` | falls (water columns) of: lava_forge water | liquid painter, fall, 8 frames at 170 ms |
| <img src="liquids/liquid_moonwell.webp" width="96" alt="liquid_moonwell"> | `liquid_moonwell` | painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, pool, 8 frames at 220 ms, see-through |
| <img src="liquids/liquid_moonwell_fall.webp" width="96" alt="liquid_moonwell_fall"> | `liquid_moonwell_fall` | falls (water columns) of: painted, no zone picks it yet (generators/liquid_looks.py) | liquid painter, fall, 8 frames at 150 ms, see-through |
| <img src="liquids/liquid_sea_water.webp" width="96" alt="liquid_sea_water"> | `liquid_sea_water` | sunken_ruin water | liquid painter, pool, 8 frames at 200 ms, see-through |
| <img src="liquids/liquid_sea_water_fall.webp" width="96" alt="liquid_sea_water_fall"> | `liquid_sea_water_fall` | falls (water columns) of: sunken_ruin water | liquid painter, fall, 8 frames at 90 ms, see-through |
| <img src="liquids/liquid_sewer_water.webp" width="96" alt="liquid_sewer_water"> | `liquid_sewer_water` | every city's water | liquid painter, pool, 8 frames at 200 ms |
| <img src="liquids/liquid_sewer_water_fall.webp" width="96" alt="liquid_sewer_water_fall"> | `liquid_sewer_water_fall` | falls (water columns) of: every city's water | liquid painter, fall, 8 frames at 130 ms |
| <img src="liquids/liquid_slime.webp" width="96" alt="liquid_slime"> | `liquid_slime` | slime in any other dungeon | liquid painter, pool, 8 frames at 240 ms |
| <img src="liquids/liquid_slime_fall.webp" width="96" alt="liquid_slime_fall"> | `liquid_slime_fall` | falls (water columns) of: slime in any other dungeon | liquid painter, fall, 8 frames at 220 ms |
| <img src="liquids/liquid_swamp_water.webp" width="96" alt="liquid_swamp_water"> | `liquid_swamp_water` | warren water | liquid painter, pool, 8 frames at 240 ms, see-through |
| <img src="liquids/liquid_swamp_water_fall.webp" width="96" alt="liquid_swamp_water_fall"> | `liquid_swamp_water_fall` | falls (water columns) of: warren water | liquid painter, fall, 8 frames at 100 ms, see-through |
| <img src="liquids/liquid_tar.webp" width="96" alt="liquid_tar"> | `liquid_tar` | lava_forge slime | liquid painter, pool, 8 frames at 420 ms |
| <img src="liquids/liquid_tar_fall.webp" width="96" alt="liquid_tar_fall"> | `liquid_tar_fall` | falls (water columns) of: lava_forge slime | liquid painter, fall, 8 frames at 450 ms |
| <img src="liquids/liquid_venom.webp" width="96" alt="liquid_venom"> | `liquid_venom` | cave slime | liquid painter, pool, 8 frames at 250 ms |
| <img src="liquids/liquid_venom_fall.webp" width="96" alt="liquid_venom_fall"> | `liquid_venom_fall` | falls (water columns) of: cave slime | liquid painter, fall, 8 frames at 240 ms |
| <img src="liquids/liquid_void.webp" width="96" alt="liquid_void"> | `liquid_void` | corrupted_sanctum water | liquid painter, pool, 8 frames at 180 ms |
| <img src="liquids/liquid_void_fall.webp" width="96" alt="liquid_void_fall"> | `liquid_void_fall` | falls (water columns) of: corrupted_sanctum water | liquid painter, fall, 8 frames at 160 ms |
| <img src="liquids/wild_lava.webp" width="96" alt="wild_lava"> | `wild_lava` | a wilderness's lava ground (styles/biomes.json) | lava painter, pool, 8 frames at 200 ms |

## Wilderness ground

Each biome's ground and region materials (styles/biomes.json).

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="wilderness/wild_cliff.webp" width="96" alt="wild_cliff"> | `wild_cliff` | plains cliff | Kenney picture wall_rock, tinted rgb(118, 106, 92) |
| <img src="wilderness/wild_dirt.webp" width="96" alt="wild_dirt"> | `wild_dirt` | plains dirt | Kenney picture floor_ground_dirt, tinted rgb(122, 100, 72) |
| <img src="wilderness/wild_drygrass.webp" width="96" alt="wild_drygrass"> | `wild_drygrass` | plains dry | Kenney picture floor_ground_grass, tinted rgb(146, 140, 84) |
| <img src="wilderness/wild_mud.webp" width="96" alt="wild_mud"> | `wild_mud` | plains mud | Kenney picture floor_ground_dirt, tinted rgb(88, 78, 60) |
| <img src="wilderness/wild_plains.webp" width="96" alt="wild_plains"> | `wild_plains` | plains grass | Kenney picture floor_ground_grass, tinted rgb(104, 132, 70) |
| <img src="wilderness/wild_rim.webp" width="96" alt="wild_rim"> | `wild_rim` | plains mountain_rim | Kenney picture wall_rock, tinted rgb(128, 120, 112) |
| <img src="wilderness/wild_rock.webp" width="96" alt="wild_rock"> | `wild_rock` | plains rock | Kenney picture wall_rock, tinted rgb(124, 116, 104) |
| <img src="wilderness/wild_water.webp" width="96" alt="wild_water"> | `wild_water` | plains water, plains river | Kenney picture floor_ground_sand, tinted rgb(58, 92, 138) |
| <img src="wilderness/wild_zoneline.webp" width="96" alt="wild_zoneline"> | `wild_zoneline` | plains zoneline_gap | Kenney picture floor_ground_dirt, tinted rgb(196, 182, 128) |

## Structures

The materials outdoor Sites are built of (generators/textures/sites.py).

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="structures/site_canvas.webp" width="96" alt="site_canvas"> | `site_canvas` | timber_thatch tent, hide_canvas roof, hide_canvas tent | painted, 4 per tile |
| <img src="structures/site_crude_timber.webp" width="96" alt="site_crude_timber"> | `site_crude_timber` | crude_timber wall, crude_timber wood, hide wood | painted, 10 per tile |
| <img src="structures/site_hide.webp" width="96" alt="site_hide"> | `site_hide` | crude_timber roof, crude_timber tent, hide wall, hide roof, hide tent, hide_canvas wall | painted, 3 per tile |
| <img src="structures/site_stone.webp" width="96" alt="site_stone"> | `site_stone` | timber_thatch stone, crude_timber stone, hide stone, hide_canvas stone | painted, 5 per tile |
| <img src="structures/site_thatch.webp" width="96" alt="site_thatch"> | `site_thatch` | timber_thatch roof | painted, 8 per tile |
| <img src="structures/site_timber.webp" width="96" alt="site_timber"> | `site_timber` | timber_thatch wall, timber_thatch wood, hide_canvas wood | painted, 12 per tile |

## Door and ladder wood

Each dungeon theme's wood for doors and ladders (generators/ladder.py LADDER_WOOD).

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="wood/wood_cave.webp" width="96" alt="wood_cave"> | `wood_cave` | cave doors and ladders | the Site crude_timber |
| <img src="wood/wood_corrupted_sanctum.webp" width="96" alt="wood_corrupted_sanctum"> | `wood_corrupted_sanctum` | corrupted_sanctum doors and ladders | planks in rgb(78, 62, 54) |
| <img src="wood/wood_default.webp" width="96" alt="wood_default"> | `wood_default` | doors and ladders with no theme (a city) | the Site timber |
| <img src="wood/wood_fortress.webp" width="96" alt="wood_fortress"> | `wood_fortress` | fortress doors and ladders | planks in rgb(104, 78, 54) |
| <img src="wood/wood_ice_keep.webp" width="96" alt="wood_ice_keep"> | `wood_ice_keep` | ice_keep doors and ladders | planks in rgb(128, 120, 112) |
| <img src="wood/wood_lava_forge.webp" width="96" alt="wood_lava_forge"> | `wood_lava_forge` | lava_forge doors and ladders | planks in rgb(70, 54, 44) |
| <img src="wood/wood_mine_delve.webp" width="96" alt="wood_mine_delve"> | `wood_mine_delve` | mine_delve doors and ladders | the Site crude_timber |
| <img src="wood/wood_sunken_ruin.webp" width="96" alt="wood_sunken_ruin"> | `wood_sunken_ruin` | sunken_ruin doors and ladders | planks in rgb(76, 78, 64) |
| <img src="wood/wood_temple.webp" width="96" alt="wood_temple"> | `wood_temple` | temple doors and ladders | planks in rgb(128, 98, 66) |
| <img src="wood/wood_tomb.webp" width="96" alt="wood_tomb"> | `wood_tomb` | tomb doors and ladders | planks in rgb(84, 72, 60) |
| <img src="wood/wood_war_city.webp" width="96" alt="wood_war_city"> | `wood_war_city` | war_city doors and ladders | planks in rgb(100, 76, 52) |
| <img src="wood/wood_warren.webp" width="96" alt="wood_warren"> | `wood_warren` | warren doors and ladders | the Site crude_timber |
| <img src="wood/wood_wizard_lair.webp" width="96" alt="wood_wizard_lair"> | `wood_wizard_lair` | wizard_lair doors and ladders | planks in rgb(86, 66, 62) |

## Trees

Each vegetation kit's bark and leaf card (styles/vegetation.json), painted in the EverQuest manner by generators/textures/painters/foliage.py.

| Picture | Material | Used by | How it's drawn |
|---|---|---|---|
| <img src="trees/veg_birch_bark.webp" width="96" alt="veg_birch_bark"> | `veg_birch_bark` | winter_taiga broadleaf | painted smooth bark in rgb(204, 200, 190) |
| <img src="trees/veg_birch_leaf.webp" width="96" alt="veg_birch_leaf"> | `veg_birch_leaf` | winter_taiga broadleaf | painted broadleaf leaf in rgb(150, 150, 70), cut out by its alpha |
| <img src="trees/veg_broadleaf_bark.webp" width="96" alt="veg_broadleaf_bark"> | `veg_broadleaf_bark` | plains_grassland broadleaf | painted furrowed bark in rgb(92, 74, 52) |
| <img src="trees/veg_broadleaf_leaf.webp" width="96" alt="veg_broadleaf_leaf"> | `veg_broadleaf_leaf` | plains_grassland broadleaf | painted broadleaf leaf in rgb(86, 118, 54), cut out by its alpha |
| <img src="trees/veg_charred_snag_bark.webp" width="96" alt="veg_charred_snag_bark"> | `veg_charred_snag_bark` | burnt_woods dead | painted charred bark in rgb(58, 50, 46) |
| <img src="trees/veg_charred_snag_leaf.webp" width="96" alt="veg_charred_snag_leaf"> | `veg_charred_snag_leaf` | burnt_woods dead | painted dead leaf in rgb(60, 52, 46), cut out by its alpha |
| <img src="trees/veg_conifer_bark.webp" width="96" alt="veg_conifer_bark"> | `veg_conifer_bark` | plains_grassland conifer | painted plated bark in rgb(84, 66, 50) |
| <img src="trees/veg_conifer_leaf.webp" width="96" alt="veg_conifer_leaf"> | `veg_conifer_leaf` | plains_grassland conifer | painted conifer leaf in rgb(52, 88, 58), cut out by its alpha |
| <img src="trees/veg_dry_scrub_bark.webp" width="96" alt="veg_dry_scrub_bark"> | `veg_dry_scrub_bark` | burnt_woods bush | painted smooth bark in rgb(90, 74, 56) |
| <img src="trees/veg_dry_scrub_leaf.webp" width="96" alt="veg_dry_scrub_leaf"> | `veg_dry_scrub_leaf` | burnt_woods bush | painted bush leaf in rgb(128, 116, 64), cut out by its alpha |
| <img src="trees/veg_fern_bush_bark.webp" width="96" alt="veg_fern_bush_bark"> | `veg_fern_bush_bark` | deep_forest bush | painted smooth bark in rgb(80, 66, 50) |
| <img src="trees/veg_fern_bush_leaf.webp" width="96" alt="veg_fern_bush_leaf"> | `veg_fern_bush_leaf` | deep_forest bush | painted bush leaf in rgb(78, 116, 52), cut out by its alpha |
| <img src="trees/veg_flower_bush_bark.webp" width="96" alt="veg_flower_bush_bark"> | `veg_flower_bush_bark` | jungle bush | painted smooth bark in rgb(80, 66, 50) |
| <img src="trees/veg_flower_bush_leaf.webp" width="96" alt="veg_flower_bush_leaf"> | `veg_flower_bush_leaf` | jungle bush | painted bush leaf in rgb(60, 108, 46), cut out by its alpha |
| <img src="trees/veg_forest_pine_bark.webp" width="96" alt="veg_forest_pine_bark"> | `veg_forest_pine_bark` | deep_forest conifer | painted plated bark in rgb(112, 70, 50) |
| <img src="trees/veg_forest_pine_leaf.webp" width="96" alt="veg_forest_pine_leaf"> | `veg_forest_pine_leaf` | deep_forest conifer | painted conifer leaf in rgb(44, 76, 52), cut out by its alpha |
| <img src="trees/veg_frost_snag_bark.webp" width="96" alt="veg_frost_snag_bark"> | `veg_frost_snag_bark` | winter_taiga dead | painted dead bark in rgb(150, 144, 134) |
| <img src="trees/veg_frost_snag_leaf.webp" width="96" alt="veg_frost_snag_leaf"> | `veg_frost_snag_leaf` | winter_taiga dead | painted dead leaf in rgb(150, 150, 140), cut out by its alpha |
| <img src="trees/veg_giant_oak_bark.webp" width="96" alt="veg_giant_oak_bark"> | `veg_giant_oak_bark` | deep_forest broadleaf | painted furrowed bark in rgb(78, 62, 46) |
| <img src="trees/veg_giant_oak_leaf.webp" width="96" alt="veg_giant_oak_leaf"> | `veg_giant_oak_leaf` | deep_forest broadleaf | painted broadleaf leaf in rgb(70, 104, 46), cut out by its alpha |
| <img src="trees/veg_jungle_palm_bark.webp" width="96" alt="veg_jungle_palm_bark"> | `veg_jungle_palm_bark` | jungle palm | painted palm bark in rgb(132, 110, 78) |
| <img src="trees/veg_jungle_palm_leaf.webp" width="96" alt="veg_jungle_palm_leaf"> | `veg_jungle_palm_leaf` | jungle palm | painted palm leaf in rgb(92, 132, 50), cut out by its alpha |
| <img src="trees/veg_kapok_bark.webp" width="96" alt="veg_kapok_bark"> | `veg_kapok_bark` | jungle broadleaf | painted smooth bark in rgb(110, 98, 80) |
| <img src="trees/veg_kapok_leaf.webp" width="96" alt="veg_kapok_leaf"> | `veg_kapok_leaf` | jungle broadleaf | painted broadleaf leaf in rgb(50, 96, 40), cut out by its alpha |
| <img src="trees/veg_marsh_bush_bark.webp" width="96" alt="veg_marsh_bush_bark"> | `veg_marsh_bush_bark` | swamp_marsh bush | painted smooth bark in rgb(76, 66, 50) |
| <img src="trees/veg_marsh_bush_leaf.webp" width="96" alt="veg_marsh_bush_leaf"> | `veg_marsh_bush_leaf` | swamp_marsh bush | painted bush leaf in rgb(88, 108, 50), cut out by its alpha |
| <img src="trees/veg_sapling_bark.webp" width="96" alt="veg_sapling_bark"> | `veg_sapling_bark` | plains_grassland broadleaf | painted smooth bark in rgb(96, 80, 58) |
| <img src="trees/veg_sapling_leaf.webp" width="96" alt="veg_sapling_leaf"> | `veg_sapling_leaf` | plains_grassland broadleaf | painted broadleaf leaf in rgb(104, 132, 62), cut out by its alpha |
| <img src="trees/veg_snow_pine_bark.webp" width="96" alt="veg_snow_pine_bark"> | `veg_snow_pine_bark` | winter_taiga conifer | painted plated bark in rgb(96, 70, 54) |
| <img src="trees/veg_snow_pine_leaf.webp" width="96" alt="veg_snow_pine_leaf"> | `veg_snow_pine_leaf` | winter_taiga conifer | painted conifer leaf in rgb(46, 80, 62), cut out by its alpha |
| <img src="trees/veg_swamp_snag_bark.webp" width="96" alt="veg_swamp_snag_bark"> | `veg_swamp_snag_bark` | swamp_marsh dead | painted dead bark in rgb(104, 98, 86) |
| <img src="trees/veg_swamp_snag_leaf.webp" width="96" alt="veg_swamp_snag_leaf"> | `veg_swamp_snag_leaf` | swamp_marsh dead | painted dead leaf in rgb(96, 110, 70), cut out by its alpha |
| <img src="trees/veg_swamp_willow_bark.webp" width="96" alt="veg_swamp_willow_bark"> | `veg_swamp_willow_bark` | swamp_marsh willow | painted mossy bark in rgb(82, 72, 56) |
| <img src="trees/veg_swamp_willow_leaf.webp" width="96" alt="veg_swamp_willow_leaf"> | `veg_swamp_willow_leaf` | swamp_marsh willow | painted willow leaf in rgb(104, 126, 58), cut out by its alpha |
