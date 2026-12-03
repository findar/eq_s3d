# Tasks — S-157 Walk surface speed (roadmap step 157)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-157-walk-surface-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Walk surface
  - Card: [cards/01-surface.md](cards/01-surface.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`build_walk_surface` and what only it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
