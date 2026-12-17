# Tasks — S-439 Wing budget and boss types (roadmap step 439)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-439-wing-budget-boss-types/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Wings take their own room budget
  - Card: [cards/01-wing-budget.md](cards/01-wing-budget.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the wing layers' share of a stage's rooms: `generators/topology/` (the stage and layer budget), `rules/topology/themes.toml` and `rules/topology/layers/`, their tests; goldens and room fixtures re-recorded

- [x] 2. The loader refuses a boss type off the deep room
  - Card: [cards/02-boss-type-check.md](cards/02-boss-type-check.md)
  - Type: agent · Size: S · Depends: —
  - Owns: the [[purpose]] checks in `generators/rule_schema.py` (or wherever `rules/rooms/purposes.toml` is loaded), `rules/rooms/purposes.toml` if an entry breaks the new check, a test

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: its section in docs/acceptance/LOOKS.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
