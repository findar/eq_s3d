# Tasks — S-473 The brief gives each texture's structure (roadmap step 473)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-473-brief-structure/<n>`.

Expected merges into master: 1, the step branch `agent/s473`.

## Tasks

- [x] 1. The brief writes `structure/` and `structure_file`
  - Card: [cards/01-structure.md](cards/01-structure.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/textures/structure.py` (new), `generators/textures/brief.py`, `docs/BRIEF_FORMAT.md`, `tests/test_texture_structure.py` (new), `tests/test_theme_brief.py`, `tests/fixtures/brief/tomb/`

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
