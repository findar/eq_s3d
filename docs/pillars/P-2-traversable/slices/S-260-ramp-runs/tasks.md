# Tasks — S-260 Ramp runs (roadmap step 260)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-260-ramp-runs/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Caps read the built run
  - Card: [cards/01-runs.md](cards/01-runs.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_elevation_run` only), generators/edits.py (`_ramp_run` only), generators/resize.py (`_carry_run` only), their tests

- [x] 2. Bridge decks at the plane
  - Card: [cards/02-bridge.md](cards/02-bridge.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/geometry.py (the Bridge deck's slope only), its tests

- [x] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
