# Tasks — S-350 Breach throat (roadmap step 350)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-350-breach-throat/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Close the throat
  - Card: [cards/01-throat.md](cards/01-throat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (`_door_throats` for a breach door), generators/wall_styles.py, generators/layout.py (only if the door moves to the floor's real edge), generators/geometry.py (only the brick wedges, P-5-201), their tests

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-350-breach-throat.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
