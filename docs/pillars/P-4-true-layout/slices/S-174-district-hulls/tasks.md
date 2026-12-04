# Tasks — S-174 District hulls (roadmap step 174)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-174-district-hulls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Hulls and legend
  - Card: [cards/01-hulls.md](cards/01-hulls.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/mapgeom.py and generators/mapview.py (District regions and the legend's clear zone only), tests/test_mapview_layers.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
