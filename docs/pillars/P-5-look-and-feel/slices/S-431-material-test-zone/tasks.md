# Tasks — S-431 Material test zone (roadmap step 431)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-431-material-test-zone/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Material test zone
  - Card: [cards/01-zone.md](cards/01-zone.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `scripts/material_test_zone.py` (new), a small module under `generators/` for the zone's plan if it needs one (name it in the commit), its tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-431-material-test-zone.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2, 4

- [x] 4. Gallery swatches you can judge
  - Card: [cards/04-swatches.md](cards/04-swatches.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/material_zone.py`, `scripts/material_test_zone.py` (the gallery tiles), `web/src/gallery.ts` (a face-on tile), `tests/test_material_test_zone.py`, the tile wording in docs/acceptance/S-431-material-test-zone.md

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
