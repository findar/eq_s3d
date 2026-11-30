# Tasks — S-55 Door models (roadmap step 55)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-55-door-models/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Catalogue stock doors
  - Card: [cards/01-catalogue.md](cards/01-catalogue.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/ (a door survey script), rules/ (a new door catalogue file), its tests

- [ ] 2. Doors pick a model that fits
  - Card: [cards/02-snap.md](cards/02-snap.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/doors.py, generators/sqlexport.py (the door rows only), generators/builder.py (only the lines that pack the door models; the lead, 2026-11-30, approving option A), generators/export.py (its `export_sql` call), their tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-55-door-models.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: in the client
  - Card: [cards/04-client.md](cards/04-client.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
