# Tasks — S-93 Outdoor edits (roadmap step 93)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-93-outdoor-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Outdoor dungeon edits
  - Card: [cards/01-outdoor.md](cards/01-outdoor.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, generators/outdoor_dungeon.py (passing the plan's topology only), their tests

- [ ] 2. Depths and drop labels
  - Card: [cards/02-depths.md](cards/02-depths.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (`remove_room` only), its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-93-outdoor-edits.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
