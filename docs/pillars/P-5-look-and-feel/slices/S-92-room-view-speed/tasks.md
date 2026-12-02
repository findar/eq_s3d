# Tasks — S-92 Room view speed (roadmap step 92)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-92-room-view-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Open and reroll
  - Card: [cards/01-speed.md](cards/01-speed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: server/app.py (the room view route only), the stock-model loader it uses (`generators/decor/room_view.py`), their tests

- [x] 2. Map writer spec
  - Card: [cards/02-map.md](cards/02-map.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/pipeline.py (`_write_map_artifacts` only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
