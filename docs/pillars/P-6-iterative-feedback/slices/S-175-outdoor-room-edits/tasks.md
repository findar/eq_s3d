# Tasks — S-175 Outdoor room edits (roadmap step 175)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-175-outdoor-room-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Under the hill
  - Card: [cards/01-hill.md](cards/01-hill.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py and generators/resize.py (the outdoor-dungeon room edits only), tests/test_edits_rooms.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
