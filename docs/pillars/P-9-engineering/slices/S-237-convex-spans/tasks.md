# Tasks — S-237 Convex spans (roadmap step 237)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-237-convex-spans/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Cell spans
  - Card: [cards/01-spans.md](cards/01-spans.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (`contains_grid` only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
