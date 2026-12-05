# Tasks — S-232 Seat under levels (roadmap step 232)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-232-seat-under-levels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Seat by height
  - Card: [cards/01-seat.md](cards/01-seat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_seat_clear` and `_seat_intruder`'s choice only), its tests

- [ ] 2. Sound links
  - Card: [cards/02-sound.md](cards/02-sound.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/layout.py (`_links_sound` only), its tests

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
