# Tasks — S-504 The light of a dungeon (roadmap step 504)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-504-dungeon-light/<n>`.

Tasks 1 and 3 are `Behaviour:` changes and record the whole corpus again, so neither lands beside another behaviour branch.

Expected merges into master: 2.

## Tasks

- [x] 1. The file lights a room as the page does
  - Card: [cards/01-file.md](cards/01-file.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `exporters/eq/`, `exporters/gltf/__init__.py` (`lights`, `LIGHT_PER_METRE`), `generators/to_scene.py`, `scene/__init__.py` (its table), `scene/types.py` (`Light`'s words), `core/zon.py` (its words), `analyzer/rof2check.py`, `generators/export.py` (the renaming), `scripts/parts.toml`, `tests/test_file_light.py` (new), docs/LESSONS.md ("File formats"); the tests that read a lamp or count an archive's files; the corpus, re-recorded

- [x] 2. Pick: which light
  - Card: [cards/02-pick.md](cards/02-pick.md)
  - Type: human · Size: S · Depends: —

- [ ] 3. The rooms' lamps as picked
  - Card: [cards/03-rooms.md](cards/03-rooms.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: `generators/semantics.py` (`_apply_regions_and_lights` and the new function), `generators/layout.py` (`_room_light_rgb`), `tests/test_room_light.py` (new), the tests that pin a room's light; the corpus, re-recorded

- [ ] 4. Look section
  - Card: [cards/04-look-section.md](cards/04-look-section.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/LOOKS.md

- [ ] 5. Look: rooms by their own light
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Size: S · Depends: 4

- [ ] 7. The page opens without markers
  - Card: [cards/07-page-start.md](cards/07-page-start.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `web/index.html`, `web/src/main.ts`, `tests/test_web_panel.py`, docs/acceptance/README.md

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 3, 5, 7
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, HANDOFF.md, docs/pillars/, docs/acceptance/, this slice
  - Where: MAIN checkout
