# Tasks — S-160 Depth numbers (roadmap step 160)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-160-depth-numbers/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Depth numbers apart
  - Card: [cards/01-depth.md](cards/01-depth.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py (label placement only), tests/test_properties_mapview.py (the depth-number frame property only), tests/test_mapview_layers.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
