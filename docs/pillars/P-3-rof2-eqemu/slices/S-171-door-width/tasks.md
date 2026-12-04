# Tasks — S-171 Door width (roadmap step 171)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-171-door-width/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Rank by width
  - Card: [cards/01-width.md](cards/01-width.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/sqlexport.py and generators/doors.py (the door choice only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
