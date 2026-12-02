# Tasks — S-117 Stair shapes (roadmap step 117)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-117-stair-shapes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Real flights
  - Card: [cards/01-flights.md](cards/01-flights.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`stair_plan`, flight and landing layout only), its tests

- [ ] 2. Waterfall column
  - Card: [cards/02-waterfall.md](cards/02-waterfall.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/builder.py and generators/geometry.py (the `water_column` shape only), the water mesh it emits, their tests

- [ ] 3. Smooth ceilings
  - Card: [cards/03-ceiling.md](cards/03-ceiling.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/geometry.py (the spiral's and the Switchback's ceilings only), its tests

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-117-stair-shapes.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
