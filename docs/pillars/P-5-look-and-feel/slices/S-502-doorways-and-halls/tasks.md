# Tasks — S-502 Doorways in rock, and halls with nothing in them (roadmap step 502)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-502-doorways-and-halls/<n>`.

Tasks 1, 4, 5 and 9 are `Behaviour:` changes, the corpus re-recorded; task 3 changes no build. Tasks 3, 4 and 5 go on one branch, in that order; task 1 stands alone; task 9 goes last on the branch of [S-500 task 15](../S-500-misfits/tasks.md) and [S-494 task 11](../S-494-stone-edges/tasks.md).

Expected merges into master: 3.

## Tasks

- [x] 1. No hall stands bare
  - Card: [cards/01-halls.md](cards/01-halls.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead, in the gap before phase 5's step 5: in `generators/room_layouts.py` the imports, `Placed`, `place`, `apply_features` and what is new
  - Owns: `generators/room_layouts.py`, `rules/rooms/layouts.toml` (one comment), docs/TOPOLOGY_RULES.md ("Room layouts" only), `tests/test_bare_floors.py` (new), `tests/test_door_width_ceiling.py`, `tests/test_pillar_height.py`, `tests/test_features_sweep.py`; the corpus, the room recordings and pins, re-recorded

- [x] 2. Pick the doorway's shape
  - Card: [cards/02-pick.md](cards/02-pick.md)
  - Type: human · Size: S · Depends: —

- [x] 3. A dark copy of a rock picture
  - Card: [cards/03-dark-copy.md](cards/03-dark-copy.md)
  - Type: agent · Size: M · Depends: S-501/1, S-503/1
  - Owns: `generators/textures/recipes.py` (`resolve` and what is new), `generators/builder.py` (`hidden_base`, `_draw_textures` only), `generators/textures/factory.py` (`pack_source` only), `generators/textures/sheet.py` (`parse_sheet` and what is new), `styles/texture_sheet.json`, `tests/test_dark_insides.py` (new)

- [x] 4. A rock passage is darker than its room
  - Card: [cards/04-dark-inside.md](cards/04-dark-inside.md)
  - Type: agent · Size: M · Depends: 3, S-489/3, S-494/1, S-497/11
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_add_bridge_span` in `generators/mesh/passage/bridge.py`, `_add_opening` in `generators/mesh/passage/opening.py`, `add_hidden_wall` in `generators/mesh/passage/hidden.py`, `_rail_look` in `generators/mesh/bridges.py`
  - Owns: `generators/wall_styles.py` (`_draw_rooms` and what is new), `generators/mesh/passage/bridge.py`, `generators/mesh/passage/opening.py`, `generators/mesh/passage/hidden.py`, `generators/mesh/bridges.py` (`_rail_look` only), `generators/transitions.py` (`_raster_walls` only), `generators/textures/brief.py` (`collect` and `widen` only), `generators/stonework.py` (the names `stone_of` and `rail_material` read), `scripts/material_snapshot.py`, `tests/test_dark_insides.py`, `tests/test_rails.py`, `tests/test_corridor_materials.py`, `tests/test_covered_floors.py`, `tests/test_texture_conformance.py`, `tests/test_transition_rules.py`, `tests/test_theme_colours.py`, `tests/test_texel_density.py`, `tests/test_pack_baseline.py`; the corpus and eleven pins, re-recorded

- [x] 5. The picked shape
  - Card: [cards/05-shape.md](cards/05-shape.md)
  - Type: agent · Size: M · Depends: 2, 4
  - Held: allowed by the lead, in the gap before phase 5's step 5: `add_corridor` in `generators/mesh/passage/route.py`, and the new file
  - Owns: `generators/mesh/passage/corners.py` (new), `generators/mesh/passage/route.py`, `scripts/parts.toml`, `scripts/check_passage.py`, `tests/test_passage_corners.py` (new), `tests/test_floor_joins.py`, `tests/test_hall_length.py` (`_look_459_3` only), `generators/resize.py` (`_affected` only); the corpus, the room recordings and two pins, re-recorded

- [ ] 6. The look's section
  - Card: [cards/06-look-section.md](cards/06-look-section.md)
  - Type: agent · Size: S · Depends: 1, 5, 9
  - Owns: docs/acceptance/LOOKS.md
  - Where: MAIN checkout

- [ ] 7. Look: a mine and a forge
  - Card: [cards/07-look.md](cards/07-look.md)
  - Type: human · Size: S · Depends: 6

- [x] 9. Nothing before a door, and something in every big room
  - Card: [cards/09-room-rules.md](cards/09-room-rules.md)
  - Type: agent · Size: M · Depends: 1, S-494/11, S-500/15
  - Held: allowed by the lead, in the gap before phase 5's step 5: in `generators/room_layouts.py` `RoomGrid`, `place`, `_bare_floor` to `_break_up`, `apply_features` and what is new
  - Owns: `generators/room_layouts.py`, `rules/rooms/layouts.toml` (one comment), docs/TOPOLOGY_RULES.md ("Room layouts" only), `tests/test_bare_floors.py`, `tests/test_features_sweep.py`, `tests/test_door_width_ceiling.py`, `tests/test_pillar_height.py`; the corpus, the room recordings and pins, re-recorded

- [x] 10. Water on a bridge, bare mouths and points of rock
  - Card: [cards/10-mouths.md](cards/10-mouths.md)
  - Type: agent · Size: M · Depends: 5, S-493/8, S-494/13
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_add_corridor_flood` in `generators/mesh/liquids.py`, `corridor_water_line` in `generators/geometry.py`, `generators/mesh/passage/` and `_surround_doors` in `generators/mesh/rooms.py`
  - Owns: those, `generators/transitions.py`, `generators/materials.py` (`apply_door_surrounds` and what is new), `generators/wall_styles.py` (`_apply_look` and what is new), `scripts/check_passage.py` (its list), `tests/test_passage_corners.py`, `tests/test_passage_mouths.py` (new), `tests/test_door_slips.py`; the corpus, the room recordings and pins, re-recorded

- [ ] 8. Close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 7, 9, 10
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
