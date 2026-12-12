# Tasks — S-416 Unraced clashes moved, not dropped (roadmap step 416)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-416-unraced-clashes/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Turn the moves on for unraced zones
  - Card: [cards/01-unraced.md](cards/01-unraced.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/layout.py` (`_resolve_conflicts` and its move helpers), the tests and fixtures that pin unraced clashes (the 22 named in commit `fdd79eba`, `tests/fixtures/rooms/fortress_classic.json`); goldens re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-416-unraced-clashes.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
