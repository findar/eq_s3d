# Tasks — S-305 Zone row sky (roadmap step 305)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-305-zone-row-sky/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Map the row
  - Card: [cards/01-row.md](cards/01-row.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/sqlexport.py (the zone row's fields only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
