# Tasks — S-411 Great hall as a hub (roadmap step 411)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-411-hub-hall/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. A hub rule for the great hall
  - Card: [cards/01-hub.md](cards/01-hub.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/topology/*.toml` (and `rules/topology/layers/`), `generators/topology/` (only if a rule needs an engine change), `docs/TOPOLOGY_RULES.md` (the worked example), `tests/test_topology*.py`; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-411-hub-hall.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
