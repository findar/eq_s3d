# Tasks — S-265 Inside bends (roadmap step 265)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-265-inside-bends/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Cap the inner edge
  - Card: [cards/01-inner.md](cards/01-inner.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_set_entries` and the winding legs' cap only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
