# Tasks — S-339 Cracks and basins (roadmap step 339)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-339-cracks-and-basins/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cracks, basins and the channel
  - Card: [cards/01-shape.md](cards/01-shape.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/semantics.py (pool and fissure placement), generators/geometry.py (`_add_lava` and pool code only), generators/room_layouts.py, rules/rooms/layouts.toml, docs/acceptance/S-328-floor-features-build.md (its 328.4 link only), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-339-cracks-and-basins.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
