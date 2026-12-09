# Tasks — S-362 Plan speed (roadmap step 362)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-362-plan-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Faster plan to spec
  - Card: [cards/01-speed.md](cards/01-speed.md)
  - Type: agent · Size: M · Depends: —
  - Owns: ai/planner.py, ai/expand.py, generators/layout.py (only the stage profiled as slow), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
