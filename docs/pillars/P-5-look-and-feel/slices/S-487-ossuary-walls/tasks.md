# Tasks — S-487 An ossuary's bone walls, shelves and cornice (roadmap step 487)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-487-ossuary-walls/<n>`.

Expected merges into master: 3, the step branch `agent/s487bones`, then `agent/s487sill` and `agent/s487skulls`.

## Tasks

- [x] 1. A real skull and tight bone ends on the three bone walls
  - Card: [cards/01-walls.md](cards/01-walls.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/textures/painters/crafted.py`, `styles/texture_recipes.json`, `tests/test_crafted_painters.py`, `tests/test_texture_structure.py`, `tests/fixtures/`, `tests/test_graph_drops.py`, `tests/test_decor_builds.py`, `assets/textures/generated/`

- [x] 2. Shelves with one upright, and their structure
  - Card: [cards/02-shelves.md](cards/02-shelves.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `docs/BRIEF_FORMAT.md`, `styles/texture_recipes.json`, `tests/test_crafted_painters.py`, `tests/test_texture_structure.py`, `tests/fixtures/`, `tests/test_graph_drops.py`, `tests/test_decor_builds.py`, `assets/textures/generated/`

- [x] 3. A stone cornice of rope and carved skulls
  - Card: [cards/03-cornice.md](cards/03-cornice.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `rules/materials/materials.toml`, `styles/texture_recipes.json`, `styles/texture_sheet.json`, `docs/BRIEF_FORMAT.md`, `tests/test_crafted_painters.py`, `tests/test_texture_structure.py`, `tests/fixtures/`, `tests/test_graph_drops.py`, `tests/test_decor_builds.py`, `assets/textures/generated/`, `docs/acceptance/LOOKS.md`

- [ ] 4. Look: an ossuary's walls, shelves and cornice
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Size: S · Depends: 3, 6, 7, 8
  - Owns: —

- [x] 6. A sill of long slabs, two bricks to a slab
  - Card: [cards/06-sill.md](cards/06-sill.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `generators/textures/matched.py`, `generators/builder.py`, `generators/mesh/rooms.py` (`_band_walls` only, allowed by the lead 2026-12-24), `styles/texture_sheet.json`, `tests/test_texture_structure.py`, `tests/test_texture_sheet.py`, `tests/test_tag_materials.py`, `tests/fixtures/`, `tests/test_graph_drops.py`, `tests/test_decor_builds.py`, `assets/textures/generated/`, `docs/acceptance/LOOKS.md`

- [-] 7. Skulls sized to the player
  - Card: [cards/07-skull-size.md](cards/07-skull-size.md)
  - Type: agent · Size: M · Depends: 6
  - Owns: `generators/textures/painters/crafted.py`, `generators/textures/sheet.py`, `styles/texture_sheet.json`, `tests/test_texture_structure.py`, `tests/test_texture_sheet.py`, `tests/test_crafted_painters.py`, `tests/test_decor_builds.py`, `tests/fixtures/`, `assets/textures/generated/`, `docs/acceptance/LOOKS.md`

- [ ] 8. The stone band runs whole round the room
  - Card: [cards/08-band.md](cards/08-band.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/mesh/rooms.py` (the band's functions only, allowed by the lead 2026-12-24), `tests/test_wall_bands.py`, `tests/fixtures/`, `tests/test_graph_drops.py`, `tests/test_decor_builds.py`, `docs/acceptance/LOOKS.md`

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 6, 7, 8
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
