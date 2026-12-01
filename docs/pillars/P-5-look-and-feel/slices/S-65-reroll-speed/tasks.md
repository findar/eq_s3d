# Tasks — S-65 Reroll speed (roadmap step 65)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-65-reroll-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Quick cut check
  - Card: [cards/01-speed.md](cards/01-speed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py, generators/decor/room_view.py, tests/test_room_tools.py, footprint tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
