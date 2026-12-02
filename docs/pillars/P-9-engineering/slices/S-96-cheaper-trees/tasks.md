# Tasks — S-96 Cheaper trees (roadmap step 96)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-96-cheaper-trees/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cheaper trees
  - Card: [cards/01-trees.md](cards/01-trees.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (the tree checks only), generators/vegetation/, the GLB writer's tree node (name it in the first commit), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
