# Tasks — S-432 Deep climax, descent, branching (roadmap step 432)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-432-deep-climax/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. The climax at the deep end
  - Card: [cards/01-climax.md](cards/01-climax.md)
  - Type: agent · Size: M · Depends: — (lands with 2 and 7 in one merge, so master stays green)
  - Owns: the climax pick in `generators/layout_engine.py` (`deep_to_far_end`), `generators/layout.py` or the rule sets in `rules/topology/` (say which in the commit), pacing roles, `generators/quality.py` (climax depth over deepest, with a stock-informed band), their tests; goldens and room fixtures re-recorded

- [ ] 2. The way goes down
  - Card: [cards/02-descent.md](cards/02-descent.md)
  - Type: agent · Size: M · Depends: — (lands with 1 and 7)
  - Owns: `rules/topology/classic_eq.toml`, `rules/topology/warren.toml` and the graph rule sets (the vertical rules on the main path stage), classic's elevation by depth band in `generators/layout.py` only if needed, their tests; goldens re-recorded

- [ ] 3. `branching` makes branches
  - Card: [cards/03-branching.md](cards/03-branching.md)
  - Type: agent · Size: M · Depends: 7
  - Owns: `layout.shape_topology` in `generators/layout.py`, the branch weights in `generators/layout_engine.py` or a branching rule set in `rules/topology/`, the "fewer loops" step in `generators/edits.py`, the planner's topology words (`ai/rule_planner.py`, `ai/schema.py`), their tests

- [ ] 7. Re-pin the layout-pinned tests
  - Card: [cards/07-repin.md](cards/07-repin.md)
  - Type: agent · Size: L (one commit per test file group) · Depends: 1, 2, step 430 merged
  - Owns: the tests that pin a seed's layout and fail under tasks 1 and 2 (about 59 in the quick tier, listed in the card), the slow ones the same way, goldens and room fixtures

- [ ] 9. Walk faults the new layouts reach
  - Card: [cards/09-walk-faults.md](cards/09-walk-faults.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: the geometry code the three faults come from (`generators/geometry.py`, `generators/outline.py`, `generators/routing.py`; name them in the commit), their tests

- [ ] 10. A resize moves an unrelated corridor's ceiling
  - Card: [cards/10-resize-ceiling.md](cards/10-resize-ceiling.md)
  - Type: agent · Size: M · Depends: 1, 2
  - Owns: the corridor ceiling code the fault comes from (`generators/geometry.py` or `generators/routing.py`; name it in the commit), the resize path in `generators/edits.py` only if the cause is there, `tests/test_resize.py`'s graph16_s2 case

- [ ] 8. The climax stays deepest through Job B
  - Card: [cards/08-job-b.md](cards/08-job-b.md)
  - Type: agent · Size: M · Depends: 7
  - Owns: a climax re-pick after Job B's conflict and corridor passes in `generators/layout.py`, `generators/pacing.py` if the roles live there, their tests

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 7, 8
  - Owns: docs/acceptance/S-432-deep-climax.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 7, 8
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
