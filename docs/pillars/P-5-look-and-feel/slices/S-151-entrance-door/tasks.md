# Tasks — S-151 Entrance door (roadmap step 151)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-151-entrance-door/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Door depth
  - Card: [cards/01-depth.md](cards/01-depth.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/decor/ (the RoomContext's doors and `_door_xy` only), the place the RoomContext is built, tests/test_decor_placement.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
