# Tasks — S-46 CLI and planner follow-ups (roadmap step 46)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-46-cli-planner/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. CLI flags for every control
  - Card: [cards/01-cli.md](cards/01-cli.md)
  - Type: agent · Size: M · Depends: —
  - Owns: main.py, tests/test_cli*.py (new)

- [ ] 2. A race with no theme
  - Card: [cards/02-race.md](cards/02-race.md)
  - Type: agent · Size: M · Depends: —
  - Owns: ai/rule_planner.py, ai/expand.py, generators/zone_spec.py (from_controls only), web/index.html (the Theme select's text only), tests/test_planner.py

- [ ] 3. Cave words and the outdoor dungeon
  - Card: [cards/03-cave-words.md](cards/03-cave-words.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: ai/rule_planner.py, tests/test_planner.py

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-46-cli-planner.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
