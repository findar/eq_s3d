# Tasks — S-505 Bare rock that reads as a cave (roadmap step 505)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-505-rock-rooms/<n>`.

Tasks 1, 4 and 7 are `Behaviour:` changes, the corpus re-recorded, one after the other. Tasks 2 and 5 draw candidates and merge nothing.

Expected merges into master: 3.

## Tasks

- [x] 1. A rock room is never a box
  - Card: [cards/01-no-box.md](cards/01-no-box.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/wall_styles.py`, `tests/test_rock_rooms.py` (new), docs/TOPOLOGY_RULES.md (the lines on a room's walls); the corpus, the room recordings and pins, re-recorded, and tests that hold the old shape

- [x] 2. Tunnel mouths to pick from
  - Card: [cards/02-mouth-sheet.md](cards/02-mouth-sheet.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead: `generators/geometry.py` and `generators/mesh/passage/`, on a trial branch that is not merged
  - Owns: a trial branch; nothing on master

- [x] 3. Pick the mouth
  - Card: [cards/03-pick-mouth.md](cards/03-pick-mouth.md)
  - Type: human · Size: S · Depends: 2

- [x] 4. The picked mouth
  - Card: [cards/04-mouth.md](cards/04-mouth.md)
  - Type: agent · Size: M · Depends: 1, 3
  - Held: allowed by the lead: `generators/geometry.py` (`room_mouths`, `mouth_strips`), `generators/mesh/rooms.py` and `generators/mesh/passage/`
  - Owns: those, `generators/outline.py` (the collar round a door), `tests/test_rock_mouths.py` (new); the corpus, the room recordings and pins, re-recorded, and tests that hold the old shape

- [x] 5. Pits, steps and boulders to pick from
  - Card: [cards/05-floor-sheet.md](cards/05-floor-sheet.md)
  - Type: agent · Size: M · Depends: 1
  - Held: allowed by the lead: `generators/room_features.py`, `generators/mesh/pits.py`, `generators/mesh/liquids.py`, `generators/shapes/boulder.py`, on a trial branch that is not merged
  - Owns: a trial branch; nothing on master

- [x] 6. Pick them
  - Card: [cards/06-pick-floor.md](cards/06-pick-floor.md)
  - Type: human · Size: S · Depends: 5

- [x] 7. Mounds for platforms, no boulders
  - Card: [cards/07-floor.md](cards/07-floor.md)
  - Type: agent · Size: M · Depends: 6
  - Held: allowed by the lead: `generators/room_features.py`, `generators/room_layouts.py`, `generators/shapes/` (a new file, `boulder.py`), `generators/mesh/features.py`
  - Owns: those, `rules/rooms/layouts.toml`, `analyzer/traverse.py` and `generators/decor/placement.py` (where they read a platform), `tests/test_rock_floors.py` (new); the corpus, the room recordings and pins, re-recorded, and tests that hold the old shape

- [x] 9. The new mouths hold in every dungeon
  - Card: [cards/09-mouth-faults.md](cards/09-mouth-faults.md)
  - Type: agent · Size: M · Depends: 4
  - Held: allowed by the lead: the files of task 4
  - Owns: `generators/mesh/passage/`, `generators/mesh/rooms.py`, `generators/geometry.py` (the mouths), `tests/test_rock_mouths.py`; the corpus, the room recordings and pins, re-recorded

- [x] 10. Hewn ceilings vary as the real ones do
  - Card: [cards/10-hewn-ceilings.md](cards/10-hewn-ceilings.md)
  - Type: agent · Size: S · Depends: 7, 9
  - Held: allowed by the lead: `generators/mesh/rooms.py`, where a roof is laid
  - Owns: `rules/walls/hewn.toml`, `generators/wall_styles.py`, `generators/outline.py` and `generators/mesh/rooms.py` (the roof only), their tests; the corpus, the room recordings and pins, re-recorded

- [x] 11. A pinned seed builds
  - Card: [cards/11-pinned-seeds.md](cards/11-pinned-seeds.md)
  - Type: agent · Size: M · Depends: 7, 9, 10
  - Held: allowed by the lead: `generators/mesh/`, `generators/geometry.py`, where a cause sits
  - Owns: the file each cause sits in (name it in the commit), its test; the corpus, the room recordings and pins, re-recorded

- [ ] 8. The third blind look, and the close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: M · Depends: 1, 4, 7, 9, 10
  - Owns: docs/acceptance/, OPEN.md, ROADMAP.md, HANDOFF.md, docs/pillars/
  - Where: MAIN checkout
