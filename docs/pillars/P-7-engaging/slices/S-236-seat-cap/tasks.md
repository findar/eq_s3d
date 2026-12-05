# Tasks — S-236 Seat cap (roadmap step 236)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-236-seat-cap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Count by cap
  - Card: [cards/01-cap.md](cards/01-cap.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_intruder`'s reach count only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
