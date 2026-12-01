# Tasks — S-62 District looks (roadmap step 62)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-62-district-looks/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Light across a Threshold
  - Card: [cards/01-light.md](cards/01-light.md)
  - Type: agent · Size: S · Depends: —
  - Owns: where District light is chosen (generators/semantics.py), rules/ (light data, rules/lights/districts.toml), their tests; generators/layout.py at the one call after `part.thresholds` is recomputed (widened by the lead)

- [x] 2. The crystal grotto
  - Card: [cards/02-grotto.md](cards/02-grotto.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/districts.py, generators/semantics.py (the boss and grotto choice), their tests

- [ ] 3. Gate and goldens
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: tests/ (goldens and corpus this slice moves, each named)

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-62-district-looks.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
