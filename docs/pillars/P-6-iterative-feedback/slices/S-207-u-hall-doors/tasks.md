# Tasks — S-207 U hall doors (roadmap step 207)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-207-u-hall-doors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Bent halls
  - Card: [cards/01-bent.md](cards/01-bent.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/resize.py (the door slide only), tests/test_resize.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
