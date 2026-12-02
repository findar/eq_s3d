# Tasks — S-106 Decor data (roadmap step 106)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-106-decor-data/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Tags and scale
  - Card: [cards/01-data.md](cards/01-data.md)
  - Type: agent · Size: S · Depends: —
  - Owns: rules/decor/catalogue.json (the two entries only), the scale limit if it's in code (name it), their tests

- [ ] 2. Sky or ceiling
  - Card: [cards/02-sky.md](cards/02-sky.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the decor survey (name the file in the first commit), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-106-decor-data.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
