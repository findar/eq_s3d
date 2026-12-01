# Tasks — S-69 First reroll (roadmap step 69)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-69-first-reroll/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Stage from a spec
  - Card: [cards/01-stage.md](cards/01-stage.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stage.py, tests/test_room_tools.py

- [x] 2. Warm the floor
  - Card: [cards/02-warm.md](cards/02-warm.md)
  - Type: agent · Size: S · Depends: —
  - Owns: server/app.py (the room view route only), analyzer/footprints.py, their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
