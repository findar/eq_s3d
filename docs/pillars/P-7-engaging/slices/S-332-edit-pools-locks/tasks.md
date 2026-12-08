# Tasks — S-332 Edit pools and locks (roadmap step 332)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-332-edit-pools-locks/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Edits
  - Card: [cards/01-edits.md](cards/01-edits.md)
  - Type: agent · Size: M · Depends: —
  - Owns: ai/edits.py (`REGION_KINDS` and words), generators/edits.py (pools and `solvable`), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
