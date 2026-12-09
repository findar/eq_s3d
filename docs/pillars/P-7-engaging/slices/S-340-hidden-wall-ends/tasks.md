# Tasks — S-340 Hidden wall ends (roadmap step 340)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-340-hidden-wall-ends/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Both ends and the map
  - Card: [cards/01-ends.md](cards/01-ends.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_place_hidden_walls`, `gate_oneway`), generators/geometry.py (the panel slab only), generators/mapview.py, generators/eqmap.py, web/src/ (the map layer), generators/edits.py (`solvable`), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-340-hidden-wall-ends.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
