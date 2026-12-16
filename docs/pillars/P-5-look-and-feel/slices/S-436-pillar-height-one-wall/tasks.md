# Tasks — S-436 Pillar height and one wall (roadmap step 436)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-436-pillar-height-one-wall/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Pillared rooms stand taller
  - Card: [cards/01-pillar-height.md](cards/01-pillar-height.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the room height code (find it first: likely `generators/wall_styles.py` or the room's ceiling pick), the rule data that sets heights, their tests; goldens and room fixtures re-recorded

- [ ] 2. One dungeon, one wall
  - Card: [cards/02-one-wall.md](cards/02-one-wall.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the wall material pick (find it first: likely `generators/textures/library.py` or the room's look), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-436-pillar-height-one-wall.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
