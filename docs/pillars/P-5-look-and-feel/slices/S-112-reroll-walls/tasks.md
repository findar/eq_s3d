# Tasks — S-112 Reroll and walls (roadmap step 112)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-112-reroll-walls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Reroll first
  - Card: [cards/01-reroll.md](cards/01-reroll.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the warm and the reroll's floor only), generators/decor/room_view.py (the floor load only), their tests

- [ ] 2. Wall Props
  - Card: [cards/02-wall.md](cards/02-wall.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/builder.py (the move only), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-112-reroll-walls.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
