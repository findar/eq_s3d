# Tasks — S-507 What the fourth blind look proved (roadmap step 507)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-507-fourth-look/<n>`.

Tasks 1 and 2 are `Behaviour:` changes, the corpus re-recorded; whoever lands second records again.

Expected merges into master: 2.

## Tasks

- [-] 1. Large rock rooms hold rock, not blocks
  - Card: [cards/01-rock-not-blocks.md](cards/01-rock-not-blocks.md)
  - Type: agent · Size: M · Depends: S-506/1
  - Held: allowed by the lead: `generators/room_layouts.py`, `generators/room_features.py`
  - Owns: those, `rules/rooms/layouts.toml`, `generators/decor/placement.py` (only what stands on a block that goes), their tests; the corpus, the room recordings and pins, re-recorded

- [x] 2. Mouths in line and in proportion
  - Card: [cards/02-mouths-in-line.md](cards/02-mouths-in-line.md)
  - Type: agent · Size: M · Depends: S-506/2
  - Held: allowed by the lead: `generators/mesh/passage/`, `generators/mesh/rooms.py` and `generators/geometry.py` (the mouths)
  - Owns: those, `tests/test_rock_mouths.py`; the corpus, the room recordings and pins, re-recorded

- [ ] 3. The fifth blind look, and the close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: docs/acceptance/, OPEN.md, ROADMAP.md, HANDOFF.md, docs/pillars/
  - Where: MAIN checkout
