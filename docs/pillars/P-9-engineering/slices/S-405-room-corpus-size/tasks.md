# Tasks — S-405 Room corpus size (roadmap step 405)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-405-room-corpus-size/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Compact height grids
  - Card: [cards/01-grids.md](cards/01-grids.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/room_context.py` (`_heights_out`, `_heights_in`, `VERSION`), `scripts/record_rooms.py`, `tests/test_room_context.py` (cases only, never `CORPUS_MB`), `tests/fixtures/rooms/` re-recorded

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
