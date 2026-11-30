# Tasks — S-52 Terrain read and doc tidy (roadmap step 52)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-52-tidy/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Terrain read with numpy
  - Card: [cards/01-ter.md](cards/01-ter.md)
  - Type: agent · Size: M · Depends: —
  - Owns: core/ter.py, generators/outdoor_dungeon.py (`ter_surface` only), tests/test_ter*.py, a timing test if warranted, analyzer/traverse.py (the TER read in `build_walk_surface` only; widened by the lead 2026-11-30)

- [x] 2. Stale comments and ZG-Req-33
  - Card: [cards/02-docs.md](cards/02-docs.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_properties_layout.py (comments only), docs/umbrella/requirements.md, docs/ARCHITECTURE.md, docs/STYLE.md and docs/pillars/README.md (the ZG-Req-33 links only; widened by the lead 2026-11-30)

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
