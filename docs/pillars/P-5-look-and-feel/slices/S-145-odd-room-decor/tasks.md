# Tasks — S-145 Odd room decor (roadmap step 145)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-145-odd-room-decor/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Odd rooms
  - Card: [cards/01-odd.md](cards/01-odd.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/placement.py (the light set and POI dressing only), tests/test_decor_placement.py, a room fixture for each case

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
