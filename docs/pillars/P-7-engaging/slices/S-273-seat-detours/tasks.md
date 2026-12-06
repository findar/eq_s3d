# Tasks — S-273 Seat detours (roadmap step 273)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-273-seat-detours/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Count the detours
  - Card: [cards/01-detours.md](cards/01-detours.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`_spend` and the seat count only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
