# Tasks — S-233 Railed stock (roadmap step 233)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-233-railed-stock/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Measure then build
  - Card: [cards/01-railed.md](cards/01-railed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/well_drop_survey.py (stock railed wells only), generators/geometry.py (a railed well's open stretches only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
