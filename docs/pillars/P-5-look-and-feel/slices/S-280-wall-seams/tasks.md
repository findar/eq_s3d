# Tasks — S-280 Wall seams (roadmap step 280)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-280-wall-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Measure wall seams
  - Card: [cards/01-measure.md](cards/01-measure.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/transitions.py (a wall seam measure), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
