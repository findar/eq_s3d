# Tasks — S-67 Map names (roadmap step 67)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-67-map-names/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Labels and plain words
  - Card: [cards/01-labels.md](cards/01-labels.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py, web/src/api.ts (plain words only), server/app.py (only to serve names), their tests

- [x] 2. Hulls and failed traces
  - Card: [cards/02-hulls.md](cards/02-hulls.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/mapview.py, generators/mapgeom.py, their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: docs/acceptance/S-67-map-names.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
