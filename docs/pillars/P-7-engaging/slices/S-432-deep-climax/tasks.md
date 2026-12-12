# Tasks — S-432 Deep climax, descent, branching (roadmap step 432)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-432-deep-climax/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. The climax at the deep end
  - Card: [cards/01-climax.md](cards/01-climax.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the climax pick in `generators/layout.py` or the rule sets in `rules/topology/` (say which in the commit), pacing roles, `generators/quality.py` (climax depth over deepest, with a stock-informed band), their tests; goldens and room fixtures re-recorded

- [ ] 2. The way goes down
  - Card: [cards/02-descent.md](cards/02-descent.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/topology/classic_eq.toml`, `rules/topology/warren.toml` and the graph rule sets (the vertical rules on the main path stage), classic's elevation by depth band in `generators/layout.py` only if needed, their tests; goldens re-recorded

- [ ] 3. `branching` makes branches
  - Card: [cards/03-branching.md](cards/03-branching.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `layout.shape_topology` in `generators/layout.py`, the planner's topology words (`ai/rule_planner.py`), their tests

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-432-deep-climax.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
