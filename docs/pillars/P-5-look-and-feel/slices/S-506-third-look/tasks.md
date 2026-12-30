# Tasks — S-506 What the third blind look proved (roadmap step 506)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-506-third-look/<n>`.

Tasks 1 to 3 are `Behaviour:` changes, the corpus re-recorded; whoever lands second records again.

Expected merges into master: 3.

## Tasks

- [x] 1. Collapsed galleries show their collapse
  - Card: [cards/01-galleries.md](cards/01-galleries.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead: `generators/room_layouts.py`, `generators/room_features.py`, `generators/shapes/mound.py`, `generators/mesh/features.py`
  - Owns: those, `rules/rooms/layouts.toml`, their tests; the corpus, the room recordings and pins, re-recorded

- [x] 2. Level heads and whole jambs at tunnel mouths
  - Card: [cards/02-mouth-heads.md](cards/02-mouth-heads.md)
  - Type: agent · Size: M · Depends: S-505/11
  - Held: allowed by the lead: `generators/mesh/passage/`, `generators/mesh/rooms.py` and `generators/geometry.py` (the mouths)
  - Owns: those, `tests/test_rock_mouths.py`; the corpus, the room recordings and pins, re-recorded

- [x] 3. Step fronts without straw, no strip between two linings
  - Card: [cards/03-fronts-and-strips.md](cards/03-fronts-and-strips.md)
  - Type: agent · Size: S · Depends: 2
  - Held: allowed by the lead: `generators/mesh/` (where a stair's fronts and a door's lining are laid)
  - Owns: those, `styles/texture_sheet.json`, their tests; the corpus and pins, re-recorded

- [ ] 4. The fourth blind look, and the close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: M · Depends: 1, 2, 3
  - Owns: docs/acceptance/, OPEN.md, ROADMAP.md, HANDOFF.md, docs/pillars/
  - Where: MAIN checkout
