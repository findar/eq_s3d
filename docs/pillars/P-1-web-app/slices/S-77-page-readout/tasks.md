# Tasks — S-77 Page readout (roadmap step 77)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-77-page-readout/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The rule set in the readout
  - Card: [cards/01-readout.md](cards/01-readout.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/main.ts (`updatePanel` only), web tests

- [x] 2. Loading when hidden
  - Card: [cards/02-hidden.md](cards/02-hidden.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/main.ts (start-up only), web/src/scene.ts (start-up only), web tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-77-page-readout.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
