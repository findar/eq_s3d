# Tasks — S-201 Reachable stairs (roadmap step 201)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-201-reachable-stairs/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Reach
  - Card: [cards/01-reach.md](cards/01-reach.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/stair_well_survey.py (a reachability test), styles/dungeon.json (`stair_wells` only), their test

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
