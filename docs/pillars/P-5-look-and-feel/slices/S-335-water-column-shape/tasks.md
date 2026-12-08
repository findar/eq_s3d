# Tasks — S-335 Water column shape (roadmap step 335)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-335-water-column-shape/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Shape the column
  - Card: [cards/01-shape.md](cards/01-shape.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/shafts.py (the column's drawn mesh only; `column_rect` and `shaft_region` keep the swim box), generators/textures/ if the fall needs its own animated material, their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-335-water-column-shape.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
