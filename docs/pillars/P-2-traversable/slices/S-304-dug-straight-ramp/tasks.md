# Tasks — S-304 Dug straight ramp (roadmap step 304)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-304-dug-straight-ramp/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Dig the ramp
  - Card: [cards/01-ramp.md](cards/01-ramp.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (a digging race's short-climb corridor only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
