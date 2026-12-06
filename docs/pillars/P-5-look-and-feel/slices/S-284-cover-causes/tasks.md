# Tasks — S-284 Cover causes (roadmap step 284)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-284-cover-causes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Collapse patches
  - Card: [cards/01-collapse.md](cards/01-collapse.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/covered.py (a collapse patch), its tests

- [ ] 2. Two rows
  - Card: [cards/02-rows.md](cards/02-rows.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/covered.py and generators/textures/library.py (a second cover amount per band), their tests

- [ ] 3. Seam check
  - Card: [cards/03-seams.md](cards/03-seams.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: tests/test_covered_floors.py (a seam check over builds)

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
