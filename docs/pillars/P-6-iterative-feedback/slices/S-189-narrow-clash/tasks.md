# Tasks — S-189 Narrow clash (roadmap step 189)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-189-narrow-clash/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Slide the door
  - Card: [cards/01-slide.md](cards/01-slide.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/resize.py (the hall-door move only), tests/test_resize.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
