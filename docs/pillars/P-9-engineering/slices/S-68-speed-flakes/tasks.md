# Tasks — S-68 Speed and flakes (roadmap step 68)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-68-speed-flakes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Outdoor Draws and landings
  - Card: [cards/01-draws.md](cards/01-draws.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outdoor_dungeon.py (the Site retry only), generators/sites/ (envelopes only), their tests

- [ ] 2. Zone list and the version test
  - Card: [cards/02-flakes.md](cards/02-flakes.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/zonelist.py, tests/test_versions.py, their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
