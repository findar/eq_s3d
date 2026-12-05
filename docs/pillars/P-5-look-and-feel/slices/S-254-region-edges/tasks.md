# Tasks — S-254 Region edges (roadmap step 254)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-254-region-edges/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Wandering regions
  - Card: [cards/01-regions.md](cards/01-regions.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the module that rasterises the Design_Matrix's cells to the heightfield (name it in the first commit), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
