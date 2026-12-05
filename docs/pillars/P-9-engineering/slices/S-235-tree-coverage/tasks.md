# Tasks — S-235 Tree coverage (roadmap step 235)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-235-tree-coverage/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cheaper coverage
  - Card: [cards/01-coverage.md](cards/01-coverage.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/footprints.py (coverage and `measure_opening`'s cache only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
