# Tasks — S-311 Whole tile rooms (roadmap step 311)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-311-whole-tile-rooms/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Size in whole tiles
  - Card: [cards/01-size.md](cards/01-size.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py, generators/layout.py (a built room's width and depth only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
