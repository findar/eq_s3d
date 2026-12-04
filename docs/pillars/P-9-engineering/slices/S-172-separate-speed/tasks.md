# Tasks — S-172 Separate speed (roadmap step 172)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-172-separate-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Separate rooms
  - Card: [cards/01-separate.md](cards/01-separate.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_separate_rooms`, `_room_gap` and what only they call), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
