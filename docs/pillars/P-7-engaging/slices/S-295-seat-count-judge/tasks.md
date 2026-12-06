# Tasks — S-295 Seat count judge (roadmap step 295)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-295-seat-count-judge/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Count with the judge
  - Card: [cards/01-judge.md](cards/01-judge.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (the seat count and `_judged_links` only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
