# Tasks — S-111 Altars and refusal (roadmap step 111)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-111-altars-refusal/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Shrine altars
  - Card: [cards/01-altar.md](cards/01-altar.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/room_layouts.py (on-dais Features' POIs only), its tests

- [ ] 2. Pin the refusal
  - Card: [cards/02-refusal.md](cards/02-refusal.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_outdoor_dungeon_host.py

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
