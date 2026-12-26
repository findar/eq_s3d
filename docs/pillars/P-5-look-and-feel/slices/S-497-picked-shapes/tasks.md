# Tasks — S-497 Boulders, blocks, platforms, rails and corner trims, from a pick (roadmap step 497)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-497-picked-shapes/<n>`.

Tasks 1, 4 and 8 draw candidates and land no code. Tasks 3, 10, 11, 12 and 13 are `Behaviour:` changes, the corpus re-recorded. Task 13 shares a branch with [step 500's tasks 1 to 3](../S-500-misfits/tasks.md). The rail (task 11) comes before the block and the platform (10, then 12, on one branch), since it makes the rule for what a shape is cut from.

Expected merges into master: 6, the candidates and one a shape.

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

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 8. Five styles of block and platform, and five rails, to pick from
  - Card: [cards/08-blocks-rails.md](cards/08-blocks-rails.md)
  - Type: agent · Size: M · Depends: S-493/5
  - Owns: this slice's `candidates/`

- [x] 9. Pick a style and a rail
  - Card: [cards/09-pick-block-rail.md](cards/09-pick-block-rail.md)
  - Type: human · Size: S · Depends: 8

- [ ] 10. The picked block
  - Card: [cards/10-block.md](cards/10-block.md)
  - Type: agent · Size: M · Depends: 3, 9, 11, S-494/3, S-500/6
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/plinth.py` (new), `generators/shapes/courses.py` (new), `generators/shapes/tops.py`, `generators/mesh/features.py` (`_add_features` only), `generators/stonework.py`, `styles/texture_sheet.json`, `scripts/parts.toml`, `analyzer/traverse.py` (`build_walk_surface` only), `tests/test_plinths.py` (new), `tests/test_geometry_feature_tops.py`; the corpus and pins, re-recorded

- [ ] 11. The picked rail
  - Card: [cards/11-rail.md](cards/11-rail.md)
  - Type: agent · Size: M · Depends: 9, S-489/3, S-493/1
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/stonework.py` (new), `generators/mesh/bridges.py`, `generators/mesh/pits.py` (`_well_walls` only), `generators/mesh/passage/bridge.py` (the rail in `_add_bridge_span` only), `generators/mesh/passage/stair.py` (the call of `_well_walls`), `ai/expand.py`, `generators/edits.py` and `generators/resize.py` (one call each), `generators/mesh/context.py` (a field of `PassageContext`), `generators/mesh/passage/route.py` (`add_corridor` fills it), `generators/geometry.py` (the `RAIL_*` numbers, and the rail functions' lines on `MeshBuilder`), `styles/texture_sheet.json`, `scripts/parts.toml`, `scripts/check_mesh.py` (its `bridges` line), `tests/test_bridges.py`, `tests/test_rails.py` (new), `tests/test_stair_geometry.py`, `tests/test_closed.py` (the rail post's test only), `tests/test_wall_texel.py` (which faces it measures), `tests/fixtures/material_snapshot.json`, `tests/fixtures/brief/tomb/`; the corpus and pins, re-recorded

- [ ] 12. The picked platform
  - Card: [cards/12-platform.md](cards/12-platform.md)
  - Type: agent · Size: M · Depends: 10, S-494/3
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/shapes/platform.py` (new), `generators/shapes/courses.py`, `generators/shapes/tops.py`, `generators/mesh/features.py` (`_add_features`, `_add_dais_steps` only), `generators/stonework.py`, `styles/texture_sheet.json`, `scripts/parts.toml`, `tests/test_platforms.py` (new), `tests/test_feature_mesh.py`; the corpus and pins, re-recorded

- [x] 13. The wall of skulls goes
  - Card: [cards/13-no-skull-wall.md](cards/13-no-skull-wall.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/materials/materials.toml`, `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `generators/textures/sheet.py` (a docstring), `styles/texture_recipes.json`, `styles/texture_sheet.json`, `packs/painted_all/`, `assets/textures/generated/` (by its script), `tests/fixtures/brief/tomb/`, and the tests that name the wall; the corpus and pins, re-recorded
