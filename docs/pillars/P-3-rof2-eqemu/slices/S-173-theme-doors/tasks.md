# Tasks — S-173 Theme doors (roadmap step 173)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-173-theme-doors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. A wide door per theme
  - Card: [cards/01-wide.md](cards/01-wide.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/doors.py (the door catalogue and choice only), rules data for doors if any, their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
