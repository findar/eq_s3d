# Tasks — S-72 Outdoor sizes (roadmap step 72)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-72-outdoor-sizes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Zone size order
  - Card: [cards/01-order.md](cards/01-order.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/wilderness/matrix.py, its tests

- [ ] 2. The farmstead point
  - Card: [cards/02-point.md](cards/02-point.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/sites/points.py, its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-72-outdoor-sizes.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
