# Tasks — S-53 Wilderness sites (roadmap step 53)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-53-sites/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. The altar, the barn and the survey
  - Card: [cards/01-altar-barn.md](cards/01-altar-barn.md)
  - Type: agent · Size: M · Depends: —
  - Owns: rules/sites/sites.toml, generators/sites/, scripts/site_survey.py, their tests

- [ ] 2. Dense gathers more
  - Card: [cards/02-dense.md](cards/02-dense.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: generators/sites/ (the density draw), rules/sites/sites.toml, their tests

- [ ] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: tests/ (re-recorded corpus and goldens this slice moves, each named), scripts/record_*.py output

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-53-sites.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
