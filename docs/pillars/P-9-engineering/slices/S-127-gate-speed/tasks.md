# Tasks — S-127 Gate speed (roadmap step 127)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-127-gate-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Corridor continuity
  - Card: [cards/01-connector.md](cards/01-connector.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`check_connector` and its readers only), its tests

- [x] 2. Trees
  - Card: [cards/02-trees.md](cards/02-trees.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/footprints.py (clips and `_inside_solids` only), core/ter.py (`column` reads only), generators/vegetation/placement.py (`_place` only), their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
