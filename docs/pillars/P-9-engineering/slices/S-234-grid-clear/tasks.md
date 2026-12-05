# Tasks — S-234 Grid clear (roadmap step 234)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-234-grid-clear/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cheaper clear
  - Card: [cards/01-clear.md](cards/01-clear.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`_clear_at` on the grid only), generators/outline.py (`contains_grid` only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
