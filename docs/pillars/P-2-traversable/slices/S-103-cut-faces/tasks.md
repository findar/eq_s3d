# Tasks — S-103 Cut faces (roadmap step 103)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-103-cut-faces/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cut at the ceiling's edge
  - Card: [cards/01-cut.md](cards/01-cut.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`build_walk_surface` and `_low_headroom` only), its tests

- [x] 2. Dais probe
  - Card: [cards/02-dais.md](cards/02-dais.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`check_features`' dais check only), its tests

- [x] 3. Solid hollows
  - Card: [cards/03-hollow.md](cards/03-hollow.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (the walk surface's solid-plan skip only), its tests

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
