# Tasks — S-185 Text zones (roadmap step 185)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-185-text-zones/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Read EQTZ
  - Card: [cards/01-eqtz.md](cards/01-eqtz.md)
  - Type: agent · Size: M · Depends: —
  - Owns: core/zon.py (the `EQTZ` text format), a `.dat` terrain reader if one is needed under core/, scripts/stair_well_survey.py and scripts/stair_survey.py (zone loading only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
