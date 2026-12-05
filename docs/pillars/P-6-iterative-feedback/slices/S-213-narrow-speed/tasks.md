# Tasks — S-213 Narrow speed (roadmap step 213)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-213-narrow-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Quicker search
  - Card: [cards/01-search.md](cards/01-search.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/resize.py (the slide search only), tests/test_resize.py

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
