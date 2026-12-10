# Tasks — S-382 Low roof decor (roadmap step 382)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-382-low-roof-decor/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fit floor Props under low roofs
  - Card: [cards/01-fit.md](cards/01-fit.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (the floor Props' height fit, the boss's backdrop), generators/room_context.py (its docstring only), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-382-low-roof-decor.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
