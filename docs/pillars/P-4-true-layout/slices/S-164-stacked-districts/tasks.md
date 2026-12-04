# Tasks — S-164 Stacked Districts (roadmap step 164)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-164-stacked-districts/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Upper owner
  - Card: [cards/01-upper.md](cards/01-upper.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/mapgeom.py (`DistrictPiece` and region ownership only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
