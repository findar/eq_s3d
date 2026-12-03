# Tasks — S-142 Seat heights (roadmap step 142)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-142-seat-heights/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Seat on heights
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruders`, `_seat_pending` and the breach pass's reach test only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
