# Tasks — S-454 Graph tags from rules (roadmap step 454)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-454-graph-tags/<n>`. No look: the tags move today's draws into rules at today's rates, which
the spread tests prove; nothing new to judge by eye.

## Tasks

- [x] 1. Tag names, the check at rewrite, the spread bands
  - Card: [cards/01-tags-and-check.md](cards/01-tags-and-check.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/topology/graph.py`, `generators/topology/rewrite.py`, `generators/topology/ruleset.py`, `rules/_templates/topology.toml`, `rules/topology/README.md`, `scripts/rule_feature_survey.py`, `tests/test_graph_tags.py` (new), `tests/test_topology_*.py`

- [x] 2. `swim`: water columns from rules
  - Card: [cards/02-swim.md](cards/02-swim.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/layout.py` (`_choose_shafts`), `generators/shafts.py`, `rules/topology/` (`*.toml`, `layers/*.toml`), `tests/test_graph_tags.py`, the shaft tests; goldens and room fixtures re-recorded

- [x] 3. `hidden`: hidden walls from rules
  - Card: [cards/03-hidden.md](cards/03-hidden.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/layout.py` (`_place_hidden_walls`), `rules/topology/`, `tests/test_graph_tags.py`, the hidden-wall tests; goldens and room fixtures re-recorded

- [x] 4. `way_in`
  - Card: [cards/04-breach-way-in.md](cards/04-breach-way-in.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/layout.py` (`_add_entryway`, and `_choose_shafts` and `_place_hidden_walls` for engines with no rule graph), `rules/topology/`, `tests/test_graph_tags.py`, the entryway tests; goldens and room fixtures re-recorded

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
