# Tasks — S-71 Stair records (roadmap step 71)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-71-stair-records/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Connector records
  - Card: [cards/01-records.md](cards/01-records.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/builder.py (the connector record only), generators/mapview.py (the stair label only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
