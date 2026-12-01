# Tasks — S-88 Speed and tidy (roadmap step 88)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-88-speed-tidy/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Finger pass speed
  - Card: [cards/01-fingers.md](cards/01-fingers.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outline.py (the finger pass only), its tests

- [x] 2. Surveys and slow tests
  - Card: [cards/02-tidy.md](cards/02-tidy.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stair_survey.py, tests/test_corridor_clearance.py, tests/test_bridges.py

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
