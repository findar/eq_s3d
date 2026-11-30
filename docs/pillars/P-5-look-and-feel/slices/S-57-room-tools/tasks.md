# Tasks — S-57 Room tools (roadmap step 57)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-57-room-tools/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. A room staged as built
  - Card: [cards/01-stage.md](cards/01-stage.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/stage.py, scripts/decor_room.py, server/app.py (the room view route only), their tests

- [ ] 2. Schematic stand-ins and a side view
  - Card: [cards/02-tools.md](cards/02-tools.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/topology_rules.py, analyzer/inspect.py, their tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-57-room-tools.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
