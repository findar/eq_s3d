# Tasks — S-197 Both doors (roadmap step 197)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-197-both-doors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Slide both
  - Card: [cards/01-both.md](cards/01-both.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/resize.py (the door slide only), tests/test_resize.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
