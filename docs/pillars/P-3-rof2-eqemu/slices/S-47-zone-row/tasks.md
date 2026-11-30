# Tasks — S-47 Zone row (roadmap step 47)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-47-zone-row/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Measure stock's zone rows
  - Card: [cards/01-measure.md](cards/01-measure.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/zone_row_survey.py (new), styles/ (a zone_row block), tests/test_zone_row_survey.py (new)

- [ ] 2. The export sets the zone row
  - Card: [cards/02-export.md](cards/02-export.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/sqlexport.py, tests/test_sqlexport.py

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-47-zone-row.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: in the client
  - Card: [cards/04-client.md](cards/04-client.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
