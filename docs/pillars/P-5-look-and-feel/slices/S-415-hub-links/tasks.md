# Tasks — S-415 Every hub hall a hub (roadmap step 415)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-415-hub-links/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Grow the hall where the rule found no room
  - Card: [cards/01-hub.md](cards/01-hub.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/topology/` (the hub rules), `generators/topology/ruleset.py`, `generators/topology/rewrite.py`, the room-size draw for the great hall only, `tests/test_topology*.py`; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-415-hub-links.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
