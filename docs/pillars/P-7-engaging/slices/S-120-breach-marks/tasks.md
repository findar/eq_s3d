# Tasks — S-120 Breach marks (roadmap step 120)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-120-breach-marks/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. A breach survives
  - Card: [cards/01-breach.md](cards/01-breach.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_add_breaches` and its call after `_resolve_conflicts` only), its tests

- [x] 2. Return marks
  - Card: [cards/02-mark.md](cards/02-mark.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/eqmap.py and generators/mapview.py (the Threshold and return labels only), their tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
