# Tasks — S-256 Door joins (roadmap step 256)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-256-door-joins/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Walls end at the plane
  - Card: [cards/01-walls.md](cards/01-walls.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (the corridor's end walls and ceiling only), its tests

- [x] 2. Slopes start at the plane
  - Card: [cards/02-slopes.md](cards/02-slopes.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/geometry.py (the ramp and rough corridor's slope start only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
