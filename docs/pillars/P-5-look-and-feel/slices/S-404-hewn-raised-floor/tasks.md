# Tasks — S-404 Hewn raised floor (roadmap step 404)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-404-hewn-raised-floor/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Hewn rooms raise floor like stock
  - Card: [cards/01-raised.md](cards/01-raised.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/walls/hewn.toml` (its floor relief), `generators/outline.py` (`add_relief`) or `generators/room_features.py` (a dais's footprint), `tests/test_features_sweep.py` (cases only, never `RAISED`, `TOLERANCE` or the seeds); goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-404-hewn-raised-floor.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
