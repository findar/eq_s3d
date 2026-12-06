# Tasks — S-299 Seat count low (roadmap step 299)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-299-seat-count-low/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Count what is laid
  - Card: [cards/01-count.md](cards/01-count.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the seat count only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
