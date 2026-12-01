# Tasks — S-81 Split sweeps (roadmap step 81)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-81-split-sweeps/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Split the sweeps
  - Card: [cards/01-split.md](cards/01-split.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_corridor_clearance.py, tests/test_bridges.py

- [ ] 2. Survey region types
  - Card: [cards/02-survey.md](cards/02-survey.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/site_survey.py, its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
