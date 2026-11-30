# Tasks — S-48 Names and labels (roadmap step 48)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-48-names/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. One plain-word rule; labels apart
  - Card: [cards/01-names.md](cards/01-names.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/mapview.py, server/app.py (the lists route only), web/src/api.ts, web/src/ (where names are shown), tests/test_mapview_layers.py, tests/test_properties_mapview.py, server tests for the lists route

- [ ] 2. Race homes as rule data
  - Card: [cards/02-race-homes.md](cards/02-race-homes.md)
  - Type: agent · Size: S · Depends: —
  - Owns: ai/expand.py, rules/topology/themes.toml, the loader that reads it, tests/test_planner.py

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-48-names.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
