# Tasks — S-85 Room edits (roadmap step 85)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-85-room-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Add and remove rooms
  - Card: [cards/01-rooms.md](cards/01-rooms.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, generators/rebuild.py, ai/ (the edit words only), tests/test_edits*.py

- [ ] 2. No-op loops
  - Card: [cards/02-noop.md](cards/02-noop.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (`set_topology` only), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-85-room-edits.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
