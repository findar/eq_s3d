# Tasks — S-497 Boulders, blocks, platforms, rails and corner trims, from a pick (roadmap step 497)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-497-picked-shapes/<n>`.

Tasks 1, 4, 8 and 16 draw candidates and land no code. Tasks 3, 10 to 15 and 18 to 20 are `Behaviour:` changes, the corpus re-recorded. Task 13 shares a branch with [step 500's tasks 1 to 3](../S-500-misfits/tasks.md). The rail (task 11) comes before the rest, since it makes the rule for what a shape is cut from. Then the block, the platform and the pillar on one branch (10, 12, 19), and the rim round a drop and the step fronts on the next (14, 15). The first starts once [step 500's task 15](../S-500-misfits/tasks.md) and [step 494's task 11](../S-494-stone-edges/tasks.md) are in: they edit `_add_features` too. [Step 502's tasks 3 to 5](../S-502-doorways-and-halls/tasks.md) share `generators/stonework.py`, `generators/textures/sheet.py` and `generators/mesh/passage/route.py` with both: one branch of the three at a time. The frames along a passage (20) share no function with tasks 10 and 12, so the two branches may run side by side; the frames land before tasks 14 and 15 start, which edit `add_corridor` and `generators/transitions.py` too.

Expected merges into master: 10: the candidates three times, the boulder twice (the second time on step 493's branch), the wall of skulls, the rail, the branch of tasks 10, 12 and 19, that of 14 and 15, and the frames along a passage.

## Tasks

- [x] 1. Five boulders to pick from
  - Card: [cards/01-boulders.md](cards/01-boulders.md)
  - Type: agent · Size: S · Depends: S-498/1
  - Owns: this slice's `candidates/` (new)

- [x] 2. Pick a boulder
  - Card: [cards/02-pick-boulder.md](cards/02-pick-boulder.md)
  - Type: human · Size: S · Depends: 1

- [x] 3. The picked boulder
  - Card: [cards/03-boulder.md](cards/03-boulder.md)
  - Type: agent · Size: M · Depends: 2
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/boulder.py` (new), `generators/shapes/tops.py`, `generators/mesh/features.py`, `generators/room_features.py`, `analyzer/traverse.py` (`build_walk_surface` only), this slice's `candidates/boulders.py` (deleted), `scripts/parts.toml`, `tests/test_boulders.py` (new), `tests/test_geometry_feature_tops.py`; the corpus and pins, re-recorded

- [x] 4. Five corner trims to pick from
  - Card: [cards/04-trims.md](cards/04-trims.md)
  - Type: agent · Size: S · Depends: S-498/1
  - Owns: this slice's `candidates/`

- [x] 5. Pick a trim
  - Card: [cards/05-pick-trim.md](cards/05-pick-trim.md)
  - Type: human · Size: S · Depends: 4

- [~] 6. The picked trim
  - Card: [cards/06-trim.md](cards/06-trim.md)
  - Type: agent · Size: M · Depends: 5, S-494/4
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/rooms.py`, `styles/texture_sheet.json`, `tests/test_wall_bands.py`; the corpus and pins, re-recorded

- [x] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 8. Five styles of block and platform, and five rails, to pick from
  - Card: [cards/08-blocks-rails.md](cards/08-blocks-rails.md)
  - Type: agent · Size: M · Depends: S-493/5
  - Owns: this slice's `candidates/`

- [x] 9. Pick a style and a rail
  - Card: [cards/09-pick-block-rail.md](cards/09-pick-block-rail.md)
  - Type: human · Size: S · Depends: 8

- [x] 10. The picked block
  - Card: [cards/10-block.md](cards/10-block.md)
  - Type: agent · Size: M · Depends: 3, 9, 11, S-494/3, S-494/11, S-500/6
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/plinth.py` (new), `generators/shapes/courses.py` (new), `generators/shapes/tops.py`, `generators/mesh/features.py` (`_add_features` only), `generators/stonework.py`, `styles/texture_sheet.json`, `scripts/parts.toml`, `analyzer/traverse.py` (`build_walk_surface` only), `tests/test_plinths.py` (new), `tests/test_geometry_feature_tops.py`; the corpus and pins, re-recorded

- [x] 11. The picked rail
  - Card: [cards/11-rail.md](cards/11-rail.md)
  - Type: agent · Size: M · Depends: 9, S-489/3, S-493/1
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/stonework.py` (new), `generators/mesh/bridges.py`, `generators/mesh/pits.py` (`_well_walls` only), `generators/mesh/passage/bridge.py` (the rail in `_add_bridge_span` only), `generators/mesh/passage/stair.py` (the call of `_well_walls`), `ai/expand.py`, `generators/edits.py` and `generators/resize.py` (one call each), `generators/mesh/context.py` (a field of `PassageContext`), `generators/mesh/passage/route.py` (`add_corridor` fills it), `generators/geometry.py` (the `RAIL_*` numbers, and the rail functions' lines on `MeshBuilder`), `styles/texture_sheet.json`, `scripts/parts.toml`, `scripts/check_mesh.py` (its `bridges` line), `tests/test_bridges.py`, `tests/test_rails.py` (new), `tests/test_stair_geometry.py`, `tests/test_closed.py` (the rail post's test only), `tests/test_wall_texel.py` (which faces it measures), `tests/fixtures/material_snapshot.json`, `tests/fixtures/brief/tomb/`, `analyzer/floor_seams.py`, `tests/test_pack_textures.py`, `tests/pbt_helpers.py` and `tests/test_properties_build.py` (what the rails change there); the corpus and pins, re-recorded

- [x] 12. The picked platform
  - Card: [cards/12-platform.md](cards/12-platform.md)
  - Type: agent · Size: M · Depends: 10, S-494/3
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/platform.py` (new), `generators/shapes/courses.py`, `generators/shapes/tops.py`, `generators/mesh/features.py` (`_add_features`, `_add_dais_steps` only), `generators/stonework.py`, `styles/texture_sheet.json`, `scripts/parts.toml`, `tests/test_platforms.py` (new), `tests/test_feature_mesh.py`; the corpus and pins, re-recorded

- [x] 13. The wall of skulls goes
  - Card: [cards/13-no-skull-wall.md](cards/13-no-skull-wall.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/materials/materials.toml`, `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `generators/textures/sheet.py` (a docstring), `styles/texture_recipes.json`, `styles/texture_sheet.json`, `packs/painted_all/`, `assets/textures/generated/` (by its script), `tests/fixtures/brief/tomb/`, and the tests that name the wall; the corpus and pins, re-recorded

- [x] 14. A rim of cut stone round a drop
  - Card: [cards/14-rim.md](cards/14-rim.md)
  - Type: agent · Size: M · Depends: 12, S-494/10
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_add_lava` in `generators/mesh/liquids.py` and what is new
  - Owns: `generators/mesh/liquids.py`, `generators/shapes/courses.py`, `generators/stonework.py`, `styles/texture_sheet.json`, `generators/textures/sheet.py` (what is new), `tests/test_rims.py` (new), `tests/test_lava_pools.py`, `tests/test_floor_cuts.py`, `tests/fixtures/material_snapshot.json`; the corpus and pins, re-recorded

- [x] 15. Steps of cut stone, and frames that run along their bars
  - Card: [cards/15-steps-posts.md](cards/15-steps-posts.md)
  - Type: agent · Size: M · Depends: 14, S-493/7, S-496/3, S-500/11
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_stair_riser`, `_stair_flight`, `_tower_lanes`, `_switchback_lanes` and `_add_spiral_stair` in `generators/mesh/stairs.py`, the calls in `_add_planned_stair` in `generators/mesh/passage/stair.py`, the steps in `generators/mesh/passage/straight.py`, `_add_sunken_steps` in `generators/mesh/features.py`, `_add_opening` in `generators/mesh/passage/opening.py`
  - Owns: those five files, `generators/mesh/context.py` (a field of `PassageContext`), `generators/mesh/passage/route.py` (`add_corridor` fills it), `generators/shapes/courses.py`, `generators/stonework.py`, `generators/transitions.py` (`doorway_material`, `_doorways_file` only), `rules/doors/themes.toml` (`[doorways]` only), `styles/texture_sheet.json`, `tests/test_step_fronts.py` (new), `tests/test_transition_rules.py`, `tests/test_floor_cuts.py`, `tests/test_wall_texel.py` (which faces it measures), `tests/fixtures/material_snapshot.json`, `tests/fixtures/brief/tomb/`, `generators/material_zone.py`, `tests/test_material_test_zone.py`, `tests/test_rails.py`, `assets/textures/generated/`; the corpus and pins, re-recorded

- [x] 16. Five pillars, and five ways to break up a long passage
  - Card: [cards/16-pillar-passage-sheets.md](cards/16-pillar-passage-sheets.md)
  - Type: agent · Size: M · Depends: 8, S-500/11
  - Owns: this slice's `candidates/`

- [x] 17. Pick a pillar and a passage
  - Card: [cards/17-pick-pillar-passage.md](cards/17-pick-pillar-passage.md)
  - Type: human · Size: S · Depends: 16

- [x] 18. A boulder with a blunt top, and one picture over it
  - Card: [cards/18-blunt-boulder.md](cards/18-blunt-boulder.md)
  - Type: agent · Size: S · Depends: 3, S-493/7, S-500/16
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/boulder.py`, `generators/mesh/features.py` (`_add_boulder`, `_picture_place` only), `tests/test_boulders.py`; the corpus and pins, re-recorded

- [x] 19. The picked pillar
  - Card: [cards/19-pillar.md](cards/19-pillar.md)
  - Type: agent · Size: M · Depends: 10, 12, 17
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/pillars.py` (new), `generators/shapes/courses.py`, `generators/shapes/tops.py`, `generators/outline.py` (what is new), `generators/mesh/features.py` (`_add_features`, and what is new), `generators/stonework.py`, `generators/textures/matched.py` and `generators/textures/factory.py` (what is new), `generators/mapgeom.py` (`with_solids` only), `analyzer/traverse.py` (`_feature_solids`, `build_walk_surface`, `_clear_at`, `_clear_points` only), `styles/texture_sheet.json`, `scripts/parts.toml`, `scripts/check_mesh.py` (its lists), `tests/test_pillars.py` (new), `tests/test_wall_texel.py`, `tests/pbt_helpers.py`; the corpus and pins, re-recorded

- [x] 20. Frames along a long passage
  - Card: [cards/20-passage-frames.md](cards/20-passage-frames.md)
  - Type: agent · Size: M · Depends: 11, 17
  - Held: allowed by the lead, in the gap before phase 5's step 5: `add_corridor` in `generators/mesh/passage/route.py`, a field of `PassageContext` in `generators/mesh/context.py`, `_add_rough_leg` and `_add_winding_leg` beside it, the alias in `generators/geometry.py`, and what is new
  - Owns: `generators/shapes/passage_frames.py` (new), `generators/mesh/passage/frames.py` (new), those five files, `generators/zone_spec.py` (`CorridorSpec`, `_corridor_dict`), `generators/materials.py` (what is new), `generators/wall_styles.py` (`_draw_rooms`, `_drop_unused` only), `generators/room_context.py` (`corridor_contexts` only), `generators/transitions.py` (`_doorways` only), `styles/texture_sheet.json`, `scripts/parts.toml`, `scripts/check_mesh.py` and `scripts/check_passage.py` (their lists), `tests/test_passage_frames.py` (new), `tests/pbt_helpers.py`, `tests/test_wall_texel.py`, `tests/test_texel_density.py`, `tests/test_wall_textures.py`, `tests/test_pack_textures.py`, `tests/fixtures/material_snapshot.json`; the corpus and pins, re-recorded

- [x] 21. A platform's cap that stands, and its small slips
  - Card: [cards/21-platform-slips.md](cards/21-platform-slips.md)
  - Type: agent · Size: M · Depends: 10, 12, 15, 19, S-502/10
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/platform.py`, `generators/shapes/plinth.py`, `generators/shapes/courses.py`, `generators/shapes/pillars.py`, `generators/mesh/features.py`, `styles/texture_sheet.json`, `tests/test_platforms.py`, `tests/test_plinths.py`, `tests/test_pillars.py`; the corpus, the room recordings and pins, re-recorded

- [x] 22. The wall beside a stair is laid level
  - Card: [cards/22-stair-wall.md](cards/22-stair-wall.md)
  - Type: agent · Size: S · Depends: 11, 21, S-505/1
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/mesh/bridges.py`, `tests/test_rails.py`; the corpus, the room recordings and pins, re-recorded
