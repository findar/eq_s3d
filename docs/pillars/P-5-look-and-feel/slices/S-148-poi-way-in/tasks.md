# Tasks — S-148 POI way in (roadmap step 148)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-148-poi-way-in/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Way in
  - Card: [cards/01-way.md](cards/01-way.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/decor/placement.py (`_door_xy` and its callers only), tests/test_decor_placement.py

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
