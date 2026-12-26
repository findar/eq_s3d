# Tasks — S-493 Roofs and floors match their walls (roadmap step 493)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-493-roofs-match-walls/<n>`.

Tasks 1, 5 and 6 are `Behaviour:` changes, one commit each, and task 7 is two; the corpus is re-recorded with each. Task 7 and [step 497's task 11](../S-497-picked-shapes/tasks.md) share a line of `generators/geometry.py` and `tests/test_stair_geometry.py`: whichever is ready first goes in first. [Step 489](../../../P-2-traversable/slices/S-489-closed-rooms/tasks.md) re-records it too: whichever is ready first goes in first, and the other merges master before it records.

Expected merges into master: 3: tasks 1 and 5 on one branch, then task 6, then task 7.

## Tasks

- [x] 1. A natural wall brings its own roof
  - Card: [cards/01-rule.md](cards/01-rule.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/wall_styles.py`, `generators/textures/recipes.py`, `generators/textures/packed.py`, `assets/textures/kenney-retro-fantasy/pack.toml`, `tests/test_wall_textures.py`, `tests/test_pack_textures.py`, `tests/test_texture_recipes.py`, `tests/test_theme_files.py`, `tests/test_texel_density.py`, `tests/test_texture_gallery.py`, `assets/textures/generated/`, `tests/test_covered_floors.py` (allowed by the lead on 2026-12-25); the corpus and pins, re-recorded

- [ ] 2. The look's section
  - Card: [cards/02-look.md](cards/02-look.md)
  - Type: agent · Size: S · Depends: 1, 5, 6, 7, S-500/15
  - Owns: docs/acceptance/LOOKS.md

- [ ] 3. Look: rock rooms under rock roofs
  - Card: [cards/03-human.md](cards/03-human.md)
  - Type: human · Size: S · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 5, 6, 7, 8
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout

- [x] 5. Laid stone lies flat
  - Card: [cards/05-flat.md](cards/05-flat.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/wall_styles.py`, `tests/test_wall_textures.py`; the corpus and pins, re-recorded

- [x] 6. A laid roof is set out from its walls
  - Card: [cards/06-roof-grid.md](cards/06-roof-grid.md)
  - Type: agent · Size: M · Depends: 5, S-489/2
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/covered.py`, `generators/mesh/floors.py`, `generators/mesh/rooms.py` (one call), `generators/geometry.py` (the method table's line for it), `styles/texture_sheet.json`, `generators/textures/sheet.py`, `generators/textures/painters/crafted.py` (the two panel sizes), `tests/test_covered_floors.py`, `tests/test_wall_uvs.py`, `tests/test_texture_sheet.py`; the corpus and pins, re-recorded

- [x] 7. A rock roof's picture keeps its size
  - Card: [cards/07-roof-picture.md](cards/07-roof-picture.md)
  - Type: agent · Size: M · Depends: 6
  - Held: allowed by the lead, in the gap before phase 5's step 5: `_add_spiral_stair` in `generators/mesh/stairs.py`, one call in `add_room` in `generators/mesh/rooms.py`, and what is new
  - Owns: `generators/shapes/relax.py` (new), `generators/mesh/floors.py` (one new function), `generators/mesh/rooms.py`, `generators/mesh/stairs.py`, `generators/geometry.py` (the method table's line for it), `scripts/parts.toml`, `tests/test_roof_picture.py` (new), `tests/test_stair_geometry.py`; the corpus and pins, re-recorded

- [ ] 8. A room's roof meets its passage's, and a smooth stair underside
  - Card: [cards/08-roof-heights.md](cards/08-roof-heights.md)
  - Type: agent · Size: M · Depends: 7, S-497/20, S-502/5
  - Held: allowed by the lead, in the gap before phase 5's step 5
  - Owns: `generators/semantics.py` (`_apply_shape` only), `generators/mesh/rooms.py` (`_wall_over_door` only), `generators/mesh/stairs.py` (`_add_spiral_stair` only), `tests/test_roof_picture.py`, `tests/test_stair_geometry.py`; the corpus and pins, re-recorded
