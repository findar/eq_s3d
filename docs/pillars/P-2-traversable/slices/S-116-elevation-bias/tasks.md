# Tasks — S-116 Elevation bias (roadmap step 116)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-116-elevation-bias/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Keep the bias
  - Card: [cards/01-bias.md](cards/01-bias.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_assign_elevation` and `_relax_elevation` only), its tests

- [ ] 2. A three-layer stair
  - Card: [cards/02-stair.md](cards/02-stair.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_eqmap.py (a pinned build), the fixture it needs

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
