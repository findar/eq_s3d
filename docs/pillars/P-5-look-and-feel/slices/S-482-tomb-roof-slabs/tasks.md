# Tasks — S-482 A tomb's ceiling of roof slabs (roadmap step 482)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-482-tomb-roof-slabs/<n>`.

Expected merges into master: 1, the step branch `agent/s482slabs`.

## Tasks

- [x] 1. A size for the vault's running bond
  - Card: [cards/01-block.md](cards/01-block.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/textures/painters/crafted.py`, `generators/textures/structure.py`, `styles/texture_recipes.json`, `tests/test_texture_structure.py`

- [x] 2. The tomb's ceiling of roof slabs
  - Card: [cards/02-tomb.md](cards/02-tomb.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/themes/tomb.toml`, `tests/fixtures/equiv/`, `tests/fixtures/material_snapshot.json`, `tests/fixtures/brief/tomb/`, `tests/test_graph_drops.py`, `docs/acceptance/LOOKS.md`

- [ ] 3. Look: a tomb's ceiling from below
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Size: S · Depends: 2
  - Owns: —

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, this slice
  - Where: MAIN checkout
