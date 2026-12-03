# Tasks — S-133 Race-less seats (roadmap step 133)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-133-raceless-seats/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Race-less seats
  - Card: [cards/01-seats.md](cards/01-seats.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruders` and its call only), generators/routing.py (`split_path`, widened by the lead), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
