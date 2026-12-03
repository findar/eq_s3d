# Tasks — S-149 Breach leftovers (roadmap step 149)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-149-breach-leftovers/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Leftovers
  - Card: [cards/01-leftovers.md](cards/01-leftovers.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the seat, breach and conflict passes only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
