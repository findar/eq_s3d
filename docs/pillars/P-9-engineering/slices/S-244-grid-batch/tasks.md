# Tasks — S-244 Grid batch (roadmap step 244)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-244-grid-batch/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. One call for every room
  - Card: [cards/01-batch.md](cards/01-batch.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (a batched grid read only), analyzer/traverse.py (`check_features`' call only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
