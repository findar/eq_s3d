# Tasks — S-79 Floor fingers (roadmap step 79)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-79-floor-fingers/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Outline fingers
  - Card: [cards/01-fingers.md](cards/01-fingers.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py, its tests, goldens it moves

- [ ] 2. Swims in continuity
  - Card: [cards/02-swims.md](cards/02-swims.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`corridor_continuity` only), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-79-floor-fingers.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
