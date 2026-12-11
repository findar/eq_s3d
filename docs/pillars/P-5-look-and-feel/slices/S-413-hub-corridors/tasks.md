# Tasks — S-413 Corridors round a hub hall (roadmap step 413)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-413-hub-corridors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Resolve clashes round the hall without dropping links
  - Card: [cards/01-clashes.md](cards/01-clashes.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/layout.py` (`_resolve_conflicts` and the corridor router it calls), `generators/topology/embed.py`, `tests/test_layout*.py` or the nearest conflict test file; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-413-hub-corridors.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
