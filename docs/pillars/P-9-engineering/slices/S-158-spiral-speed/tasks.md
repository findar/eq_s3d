# Tasks — S-158 Spiral speed (roadmap step 158)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-158-spiral-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Spiral clears
  - Card: [cards/01-spiral.md](cards/01-spiral.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`spiral_clears` and what only it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
