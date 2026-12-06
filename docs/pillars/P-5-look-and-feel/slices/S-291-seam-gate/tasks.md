# Tasks — S-291 Seam gate (roadmap step 291)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-291-seam-gate/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Move and prove
  - Card: [cards/01-gate.md](cards/01-gate.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/ (a new floor seam module), tests/test_covered_floors.py (the check's move only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
