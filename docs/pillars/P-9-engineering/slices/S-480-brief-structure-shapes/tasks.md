# Tasks — S-480 Structure for bone walls and two trims (roadmap step 480)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-480-brief-structure-shapes/<n>`.

Expected merges into master: 1, the step branch `agent/s480brief`.

## Tasks

- [x] 1. Split the painters' shape code, the same bytes
  - Card: [cards/01-split.md](cards/01-split.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `generators/textures/painters/crafted.py`

- [x] 2. Structure for bone walls and two trims
  - Card: [cards/02-shapes.md](cards/02-shapes.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/textures/structure.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_structure.py`, `tests/fixtures/brief/tomb/`

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
