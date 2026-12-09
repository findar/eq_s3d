# Tasks — S-78 District map (roadmap step 78)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-78-district-map/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Stacked and wrapping Districts
  - Card: [cards/01-map.md](cards/01-map.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapgeom.py, generators/mapview.py (the legend placement only), their tests

- [x] 2. Seed 403's extra band
  - Card: [cards/02-band.md](cards/02-band.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (elevation only), its tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-78-district-map.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
