# Tasks — S-500 Covers, frames, peaks and colours that don't fit (roadmap step 500)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-500-misfits/<n>`.

Tasks 1, 2 and 3 are small and share one branch: three `Behaviour:` commits, each with the corpus re-recorded, and one quick tier at the end. Tasks 6 and 11 share another, `Behaviour:` too. Task 15 goes first on a third, before [S-494 task 11](../S-494-stone-edges/tasks.md) and [S-502 task 9](../S-502-doorways-and-halls/tasks.md).

Expected merges into master: 8: tasks 1 to 3; the sheets; the picked floors; the frames; from the art pipeline the rock (task 10) and the quieter walls (task 14); task 15; and the last pictures (task 17).

## Tasks

- [x] 1. A collapsed gallery keeps a clean floor
  - Card: [cards/01-covers.md](cards/01-covers.md)
  - Type: agent · Size: S · Depends: S-493/5
  - Owns: `generators/covered.py`, `tests/test_covered_floors.py`; the corpus and pins, re-recorded

- [x] 2. A frame stands at the room that wants the door
  - Card: [cards/02-frame-end.md](cards/02-frame-end.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/transitions.py` (`draw_transition` only), `tests/test_transition_rules.py`; the corpus, goldens and pins, re-recorded

- [x] 3. No lone peak in a rock floor or roof
  - Card: [cards/03-peak.md](cards/03-peak.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/outline.py` (`add_relief`, one new function and two constants), `tests/test_relief.py`; the corpus and pins, re-recorded

- [x] 4. Four sheets of five colours
  - Card: [cards/04-sheets.md](cards/04-sheets.md)
  - Type: agent · Size: M · Depends: S-493/5
  - Owns: this slice's `candidates/` (new)

- [x] 5. Pick the colours
  - Card: [cards/05-pick.md](cards/05-pick.md)
  - Type: human · Size: S · Depends: 4

- [x] 6. The picked floors, and a temple's water
  - Card: [cards/06-colours.md](cards/06-colours.md)
  - Type: agent · Size: M · Depends: 5, 14, S-501/1
  - Owns: `generators/textures/procedural.py` (`recipe_rgb` and one new function), `generators/textures/recipes.py` (`parse_recipes` only), `generators/wall_styles.py` (`DUG_GROUND` only), `analyzer/look_faults.py` (`LAID_FLOORS` only), `generators/textures/painters/stone.py` (`flagstone` only), `generators/textures/painters/natural.py` (`ice` only), `rules/themes/temple.toml`, `rules/themes/sunken_ruin.toml`, `rules/themes/lava_forge.toml`, `rules/_templates/themes.toml`, `styles/texture_recipes.json`, `packs/painted_all/` (five pictures out), `tests/test_theme_colours.py` (new), `tests/test_texture_conformance.py`, `tests/test_texture_recipes.py`, `tests/test_liquid_looks.py`, `tests/test_pack_textures.py`, `tests/test_pack_setting.py`, `tests/fixtures/material_snapshot.json`; the texture gallery, the corpus and pins, made again

- [~] 7. The picked colours, painted
  - Card: [cards/07-pictures.md](cards/07-pictures.md)
  - Type: agent · Size: S · Depends: 6, 10
  - Owns: `packs/painted_all/`
  - Where: the art pipeline's session; the lead merges

- [~] 9. Set stones no longer stand for rock
  - Card: [cards/09-own-rock.md](cards/09-own-rock.md)
  - Type: agent · Size: S · Depends: S-501/1
  - Owns: `packs/painted_all/`, `tests/test_pack_ledger.py`, `tests/test_pack_textures.py`; the corpus and pins, re-recorded

- [x] 10. Rock without a mark, and joints without blue
  - Card: [cards/10-rock.md](cards/10-rock.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `packs/painted_all/`, `tests/test_pack_textures.py`
  - Where: the art pipeline's session; the lead merges

- [x] 11. A stone frame is cut from its wall
  - Card: [cards/11-cut-frame.md](cards/11-cut-frame.md)
  - Type: agent · Size: M · Depends: 2, 5, 6
  - Owns: `rules/doors/themes.toml`, `generators/transitions.py` (`finish_transitions`, `load_doorways`, `_doorways_file`, `doorway_material` only), `generators/textures/recipes.py` (`resolve` only), `generators/textures/factory.py`, `generators/textures/matched.py` (one new function), `generators/textures/brief.py` (`widen`, `collect` only), `generators/material_zone.py` (doorways only), `scripts/texture_gallery.py`, `styles/texture_sheet.json` (the doorway sheet's "what" only), `packs/painted_all/` (one picture out), `tests/test_transition_rules.py`, `tests/test_theme_colours.py`, `tests/test_material_test_zone.py`, `rules/_templates/doors.toml`, `tests/fixtures/brief/tomb/`, `tests/fixtures/material_snapshot.json`, and any other test that names a stone doorway picture; the texture gallery, the corpus and pins, made again

- [x] 12. Two sheets: the ice keep's ice, and how strong a stone wall is
  - Card: [cards/12-quiet-sheets.md](cards/12-quiet-sheets.md)
  - Type: agent · Size: S · Depends: —
  - Owns: nothing here: its sheets go to the main checkout's `output/`
  - Where: the art pipeline's session

- [x] 13. Pick the ice, and the strength
  - Card: [cards/13-quiet-pick.md](cards/13-quiet-pick.md)
  - Type: human · Size: S · Depends: 12

- [x] 14. The picks, in the pack
  - Card: [cards/14-quiet-pack.md](cards/14-quiet-pack.md)
  - Type: agent · Size: M · Depends: 10, 13, S-501/1
  - Owns: `packs/painted_all/`, `styles/texture_sheet.json` (the style guide's words only), `tests/test_pack_textures.py`, `tests/test_pack_ledger.py`; the corpus and pins, re-recorded
  - Where: the art pipeline's session; the lead merges

- [x] 15. Rock floors, pools and rubble that fit their rooms
  - Card: [cards/15-floors-pools-rubble.md](cards/15-floors-pools-rubble.md)
  - Type: agent · Size: M · Depends: 6, S-496/3
  - Held: allowed by the lead, in the gap before phase 5's step 5: `apply_features` in `generators/room_layouts.py`, `_add_features` in `generators/mesh/features.py`
  - Owns: `generators/wall_styles.py` (`_roof_walls` only), `generators/liquid_looks.py` (`liquid_repeat`, `fall_material` only), `generators/builder.py` (`assign_texel_densities` only), `generators/textures/sheet.py` (`parse_sheet` and what is new), `styles/texture_sheet.json`, `generators/room_layouts.py`, `generators/mesh/features.py`, `ai/themes.py` (the one setting), `rules/_templates/themes.toml`, `rules/themes/` (the tomb's, the ice keep's, the wizard's lair's and the war city's), `generators/textures/packed.py` (`_find_as` only), `packs/__init__.py` (the `repeat` line only), `tests/test_wall_textures.py`, `tests/test_theme_files.py`, `tests/test_pack_textures.py`, `tests/test_pack_liquids.py`, `tests/test_liquid_looks.py`, `tests/test_boulders.py`, `tests/test_texture_sheet.py`, `rules/materials/materials.toml`, `generators/materials.py` (two messages), docs/TOPOLOGY_RULES.md ("Material roles" only), `tests/test_tag_materials.py`, `tests/fixtures/material_snapshot.json`; the corpus, the room recordings and pins, re-recorded

- [x] 16. Lava that comes out of the rock
  - Card: [cards/16-lava-cause.md](cards/16-lava-cause.md)
  - Type: agent · Size: M · Depends: S-493/7
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_add_lavafall` and a crack's sheet in `generators/mesh/liquids.py`, the `LAVAFALL_*` numbers in `generators/geometry.py`, and what is new
  - Owns: `generators/shapes/lavafall.py` (new), `generators/mesh/liquids.py`, `generators/geometry.py` (the `LAVAFALL_*` numbers), `generators/semantics.py` (the `LAVAFALL_*` numbers), `scripts/parts.toml`, `tests/test_lava_set.py`, `tests/test_floor_pools.py`; the corpus and pins, re-recorded

- [-] 17. The last floors and the water, painted
  - Card: [cards/17-last-pictures.md](cards/17-last-pictures.md)
  - Type: agent · Size: M · Depends: 14, 15
  - Owns: `packs/painted_all/`
  - Where: the art pipeline's session; the lead merges and records

- [ ] 18. Pick the last floors, and accept what is mended
  - Card: [cards/18-last-picks.md](cards/18-last-picks.md)
  - Type: human · Size: S · Depends: —

- [ ] 8. Close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
