# Tasks — S-424 Liquid test zone and liquid rules (roadmap step 424)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-424-liquid-test-zone/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`. Queued: [step 421](../S-421-painted-liquids/requirements.md) closed on 2026-12-25; it opens when [the first release](../../../../../GOALS.md#first-release)'s steps leave a worker free.

## Tasks

- [ ] 1. Liquids as rules
  - Card: [cards/01-rules.md](cards/01-rules.md)
  - Type: agent · Size: M · Depends: —
  - Waits: a worker free of the first release's steps
  - Owns: `rules/liquids/`, `generators/textures/painters/liquids.py` (the specs only), `generators/textures/recipes.py` (`LIQUID_LOOKS`), `generators/rule_schema.py` (the liquids schema), their tests

- [ ] 2. The liquid test zone
  - Card: [cards/02-zone.md](cards/02-zone.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `scripts/liquid_test_zone.py`, `tests/test_liquid_test_zone.py`, docs/acceptance/S-424-liquid-test-zone.md and its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look in the client
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
