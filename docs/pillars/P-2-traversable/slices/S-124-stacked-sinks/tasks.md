# Tasks — S-124 Stacked sinks (roadmap step 124)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-124-stacked-sinks/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Stacked sinks
  - Card: [cards/01-stacked.md](cards/01-stacked.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_assign_stacked_elevation` only), its tests

- [x] 2. Gate residuals
  - Card: [cards/02-residuals.md](cards/02-residuals.md)
  - Type: agent · Size: S · Depends: —
  - Owns: tests (a regression for each named seed), the code a residual's root cause is in (name it in the commit)

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
