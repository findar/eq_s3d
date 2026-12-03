# Tasks — S-140 Stair walls (roadmap step 140)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-140-stair-walls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Divider and lane width
  - Card: [cards/01-divider.md](cards/01-divider.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`stair_layout`'s lanes and the Switchback and tower builders' divider only), generators/layout.py (the stairwell box's size only, if the lanes widen), their tests

- [ ] 2. Spiral test link
  - Card: [cards/02-link.md](cards/02-link.md)
  - Type: agent · Size: S · Depends: —
  - Owns: docs/acceptance/S-117-stair-shapes.md (117.3's link and room names only)

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-140-stair-walls.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
