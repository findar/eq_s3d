# Tasks — S-84 Zone row and doors (roadmap step 84)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-84-zone-row-doors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The zone row
  - Card: [cards/01-row.md](cards/01-row.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/sqlexport.py (the zone row only), its tests

- [x] 2. Door models
  - Card: [cards/02-doors.md](cards/02-doors.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/sqlexport.py (the door rows only), a new rules/doors.toml, a survey script in scripts/, their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-84-zone-row-doors.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
