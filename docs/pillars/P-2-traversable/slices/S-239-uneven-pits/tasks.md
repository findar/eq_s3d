# Tasks — S-239 Uneven pits (roadmap step 239)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-239-uneven-pits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Oval and width
  - Card: [cards/01-uneven.md](cards/01-uneven.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the pit ramp builder only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
