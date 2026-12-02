# Tasks — S-122 Build speed (roadmap step 122)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-122-build-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Trees
  - Card: [cards/01-trees.md](cards/01-trees.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (`_band_pairs` and `_inside_solids` only), generators/vegetation/placement.py, their tests

- [x] 2. Rough 30 rooms
  - Card: [cards/02-rough.md](cards/02-rough.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (the seam test only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
