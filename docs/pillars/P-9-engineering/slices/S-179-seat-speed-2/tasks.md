# Tasks — S-179 Seat speed 2 (roadmap step 179)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-179-seat-speed-2/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Seat intruders
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruder`, `_seat_intruders` and what only they call), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
