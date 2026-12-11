# Tasks — S-377 Light balance (roadmap step 377)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-377-light-balance/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Move the light out of the rooms
  - Card: [cards/01-balance.md](cards/01-balance.md)
  - Type: agent · Size: M · Depends: —
  - Owns: rules/decor/ (rooms.toml and the corridor rules), generators/placement.py (room and corridor Prop draws), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-377-light-balance.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
