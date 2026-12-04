# Tasks — S-176 Tree cost (roadmap step 176)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-176-tree-cost/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Trees
  - Card: [cards/01-trees.md](cards/01-trees.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (the parts named) and what only they call, its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
