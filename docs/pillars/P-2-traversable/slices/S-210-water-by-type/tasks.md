# Tasks — S-210 Water by type (roadmap step 210)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-210-water-by-type/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Water by type
  - Card: [cards/01-type.md](cards/01-type.md)
  - Type: agent · Size: S · Depends: —
  - Owns: core/terrain_dat.py (`DatArea` and `EqtzZone.regions` only), scripts/stair_survey.py (`water_shafts` only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
