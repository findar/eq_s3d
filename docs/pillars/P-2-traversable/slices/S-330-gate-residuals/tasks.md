# Tasks — S-330 Gate residuals (roadmap step 330)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-330-gate-residuals/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Fix both
  - Card: [cards/01-fix.md](cards/01-fix.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/geometry.py, generators/semantics.py, analyzer/traverse.py (only where the cause is), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
