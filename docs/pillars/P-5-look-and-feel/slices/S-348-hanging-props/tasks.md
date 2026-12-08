# Tasks — S-348 Hanging props (roadmap step 348)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-348-hanging-props/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Hang them right
  - Card: [cards/01-hang.md](cards/01-hang.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (ceiling placement and the Prop's up axis), generators/decor/ catalogue or rules/ data for which Props hang, their tests

- [ ] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-348-hanging-props.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
