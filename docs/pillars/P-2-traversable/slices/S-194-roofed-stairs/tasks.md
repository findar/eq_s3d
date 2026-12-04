# Tasks — S-194 Roofed stairs (roadmap step 194)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-194-roofed-stairs/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Per-stair roof
  - Card: [cards/01-roof.md](cards/01-roof.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/stair_well_survey.py, scripts/stair_survey.py (zone choice only), the stair profile they write under styles/, their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
