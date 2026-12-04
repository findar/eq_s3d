# Tasks — S-162 Seat speed (roadmap step 162)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-162-seat-speed/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Seat
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruder` and what only it calls), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
