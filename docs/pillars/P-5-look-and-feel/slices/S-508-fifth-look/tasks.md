# Tasks — S-508 What the fifth blind look proved (roadmap step 508)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "Tests". Trailer
`Task: S-508-fifth-look/<n>`.

Tasks 2 to 5 are `Behaviour:` changes, the corpus re-recorded; whoever lands second records again.

Expected merges into master: 5.

## Tasks

- [ ] 1. Planted faults in a small look
  - Card: [cards/01-planted.md](cards/01-planted.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `scripts/blind_look.py`, `tests/test_blind_look.py`, `docs/acceptance/BLIND.md`

- [ ] 2. Rock pictures the size of a real dungeon's
  - Card: [cards/02-rock-size.md](cards/02-rock-size.md)
  - Type: agent · Size: M · Depends: —
  - Held: allowed by the lead: `generators/geometry.py` (a picture's size)
  - Owns: that, `generators/builder.py`, `generators/materials.py`, `styles/texture_sheet.json`, `rules/themes/`, their tests; the corpus and pins, re-recorded
  - Waits: the owner's pick of the size, from a sheet

- [ ] 3. Pictures whole round a pillar, no gravel on a step front
  - Card: [cards/03-pillars-and-steps.md](cards/03-pillars-and-steps.md)
  - Type: agent · Size: S · Depends: —
  - Held: allowed by the lead: `generators/mesh/features.py`
  - Owns: that, `styles/texture_sheet.json`, their tests; the corpus and pins, re-recorded

- [ ] 4. No empty rock room over 4,000 square units
  - Card: [cards/04-smaller-rooms.md](cards/04-smaller-rooms.md)
  - Type: agent · Size: S · Depends: 3
  - Held: allowed by the lead: `generators/room_layouts.py`
  - Owns: that, `tests/test_rock_rooms.py`; the corpus, the room recordings and pins, re-recorded

- [ ] 5. Tunnels that are no square box
  - Card: [cards/05-tunnels.md](cards/05-tunnels.md)
  - Type: agent · Size: M · Depends: 2, 3
  - Held: allowed by the lead: `generators/mesh/passage/`, `generators/geometry.py`
  - Owns: those, their tests; the corpus and pins, re-recorded
  - Waits: the owner's pick of the shape, from a sheet

- [ ] 6. The sixth blind look, and the close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: M · Depends: 1, 2, 3, 4, 5
  - Owns: docs/acceptance/, OPEN.md, ROADMAP.md, HANDOFF.md, docs/pillars/
  - Where: MAIN checkout
