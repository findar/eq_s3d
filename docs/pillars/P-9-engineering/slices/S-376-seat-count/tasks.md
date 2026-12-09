# Tasks — S-376 Seat count (roadmap step 376)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-376-seat-count/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Count seats without pits
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the intruder seat's count and the pit draw it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
