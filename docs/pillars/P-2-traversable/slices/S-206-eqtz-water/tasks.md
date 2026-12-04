# Tasks — S-206 EQTZ water (roadmap step 206)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-206-eqtz-water/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Water against the server
  - Card: [cards/01-water.md](cards/01-water.md)
  - Type: agent · Size: S · Depends: —
  - Owns: core/terrain_dat.py (`EqtzZone.regions` only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
