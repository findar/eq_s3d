# Tasks — S-475 The brief gives the stock game's fidelity (roadmap step 475)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-475-stock-fidelity/<n>`.

Expected merges into master: 1, the step branch `agent/s475`.

## Tasks

- [x] 1. Measure the stock textures' colours and detail size, and carry them in the brief
  - Card: [cards/01-fidelity.md](cards/01-fidelity.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `analyzer/style_builder.py`, `scripts/measure_fidelity.py` (new), `styles/dungeon.json`, `styles/cave.json`, `styles/city.json`, `styles/outdoor.json`, `generators/textures/brief.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_profile.py`, `tests/fixtures/brief/tomb/`

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
