# Tasks — S-168 Room layout speed (roadmap step 168)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-168-room-layout-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Room layouts
  - Card: [cards/01-rooms.md](cards/01-rooms.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/room_layouts.py (`_by_wall`, `_path` and what only they call), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
