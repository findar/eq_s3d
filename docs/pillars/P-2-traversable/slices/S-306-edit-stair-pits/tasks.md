# Tasks — S-306 Edit stair pits (roadmap step 306)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-306-edit-stair-pits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Flag edit stairs
  - Card: [cards/01-pits.md](cards/01-pits.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (the added stair's pit flag only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
