# Tasks — S-203 Breach stair bound (roadmap step 203)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-203-breach-stair-bound/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Built bound
  - Card: [cards/01-bound.md](cards/01-bound.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the breach pass's stair bound only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
