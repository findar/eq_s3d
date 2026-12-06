# Tasks — S-292 Room floor grid (roadmap step 292)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-292-room-floor-grid/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Grid from the walls
  - Card: [cards/01-grid.md](cards/01-grid.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (built floor UVs only), generators/covered.py (band rows only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
