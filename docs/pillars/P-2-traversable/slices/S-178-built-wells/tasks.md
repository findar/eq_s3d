# Tasks — S-178 Built wells (roadmap step 178)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-178-built-wells/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Rails and open wells
  - Card: [cards/01-wells.md](cards/01-wells.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`stair_walls`, `DIVIDER_H`, `stair_layout` and what only they call), the gate's fall check across abutting lanes if it needs one, their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
