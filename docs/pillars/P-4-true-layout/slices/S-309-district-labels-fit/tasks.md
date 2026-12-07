# Tasks — S-309 District labels fit (roadmap step 309)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-309-district-labels-fit/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fit the last labels
  - Card: [cards/01-fit.md](cards/01-fit.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py (District label placement only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
