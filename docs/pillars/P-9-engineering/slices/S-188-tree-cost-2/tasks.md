# Tasks — S-188 Tree cost 2 (roadmap step 188)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-188-tree-cost-2/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Trees 2
  - Card: [cards/01-trees.md](cards/01-trees.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (`_near_by_object`, `_band_pairs`, `_plan_near`, `_inside_solids`, the `skip` raster) and what only they call, its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
