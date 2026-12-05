# Tasks — S-227 Near seats (roadmap step 227)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-227-near-seats/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Seat by floors
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruder`'s reach and choice only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
