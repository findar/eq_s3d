# Tasks — S-132 Adjacency speed (roadmap step 132)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-132-adjacency-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Adjacency and walk surface
  - Card: [cards/01-adjacency.md](cards/01-adjacency.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`_local_adjacency`, `build_walk_surface` and the seam test only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
