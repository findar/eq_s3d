# Tasks — S-403 Frame gap (roadmap step 403)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-403-frame-gap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. One plane at every door
  - Card: [cards/01-plane.md](cards/01-plane.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/outline.py` (its rounding), `generators/transitions.py`, `generators/geometry.py` (the corridor's end floor cut), `tests/test_outline*.py`, a regression in `tests/test_floor_joins.py` or the nearest door-seam test file; goldens and room fixtures re-recorded

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
