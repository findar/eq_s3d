# Tasks — S-414 Clashing pairs moved together (roadmap step 414)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-414-pair-moves/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Move both corridors of a clash, raced and unraced
  - Card: [cards/01-pairs.md](cards/01-pairs.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/layout.py` (`_resolve_conflicts`, `_shift_ways`, `_detour_ways` and the stair router they call), `tests/test_corridor_clearance.py` or the nearest conflict test file; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-414-pair-moves.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
