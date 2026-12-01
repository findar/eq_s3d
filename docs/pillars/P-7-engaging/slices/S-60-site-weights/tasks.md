# Tasks — S-60 Site weights (roadmap step 60)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-60-site-weights/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Weights from the survey
  - Card: [cards/01-weights.md](cards/01-weights.md)
  - Type: agent · Size: M · Depends: —
  - Owns: rules/sites/sites.toml (weights), scripts/site_survey.py, generators/sites/ (the kind draw), their tests

- [ ] 2. Room for big recipes outdoors
  - Card: [cards/02-outdoor.md](cards/02-outdoor.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/sites/ (point fitting), generators/outdoor_dungeon.py (its Site points only), their tests

- [ ] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: tests/ (goldens and corpus this slice moves, each named: tests/test_site_builds.py, tests/test_layout_engine.py,
    tests/fixtures/rooms/, tests/fixtures/worlds/, tests/test_site_placement.py, tests/test_attach_ground.py); widened by the
    lead 2026-11-30: scripts/record_worlds.py (the outdoor_hill seed line only)

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-60-site-weights.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
