# Tasks — S-193 Safe wells (roadmap step 193)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-193-safe-wells/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Safe drops
  - Card: [cards/01-safe.md](cards/01-safe.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py (`well_pick` and what only it calls), the gate's drop check if it needs a damage limit, their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
