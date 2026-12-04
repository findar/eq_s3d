# Tasks — S-182 Flat steps (roadmap step 182)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-182-flat-steps/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Drop flat steps
  - Card: [cards/01-flat.md](cards/01-flat.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stair_survey.py, its test

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
