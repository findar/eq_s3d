# Tasks — S-215 Batched contains (roadmap step 215)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-215-batched-contains/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. One call
  - Card: [cards/01-batch.md](cards/01-batch.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (`Outline.contains` and a batched form), analyzer/traverse.py (the room pass and `check_features`' centroid reads only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
