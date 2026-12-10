# Tasks — S-392 Dug mouths (roadmap step 392)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-392-dug-mouths/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Dig the mouth out of the wall
  - Card: [cards/01-mouth.md](cards/01-mouth.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (the corner cut by a door) and the corridor's mouth where it meets a room's wall in generators/geometry.py, their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-392-dug-mouths.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
