# Tasks — S-286 Mixed seams (roadmap step 286)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-286-mixed-seams/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Sweep mixed plans
  - Card: [cards/01-sweep.md](cards/01-sweep.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests/test_transition_rules.py (a mixed-style sweep)

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
