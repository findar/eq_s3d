# Tasks — S-190 Wide seat cost (roadmap step 190)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-190-wide-seat-cost/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Cheaper wide seat
  - Card: [cards/01-cost.md](cards/01-cost.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the seat's second look and the stair shapes it judges only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
