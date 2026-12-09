# Tasks — S-351 Grade cap (roadmap step 351)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-351-grade-cap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fix the rise
  - Card: [cards/01-rise.md](cards/01-rise.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_assign_elevation`, `_relax_elevation`, or whatever sets a flat city's floor heights), tests/test_properties_layout.py (the failing case pinned as an `@example`), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
