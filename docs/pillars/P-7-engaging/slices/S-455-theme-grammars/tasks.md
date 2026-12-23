# Tasks — S-455 A grammar per theme (roadmap step 455)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-455-theme-grammars/<n>`. Tasks 2 to 4 share `rules/topology/themes.toml` and the band test,
so they run in a chain. One look: whether each graph reads as its motif, which no band can say.

## Tasks

- [x] 1. The band test, the dry-run measures, the topology words
  - Card: [cards/01-bands.md](cards/01-bands.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `tests/test_theme_grammars.py` (new), `scripts/topology_rules.py` (`dry-run`'s measures), `tests/test_topology_rules_script.py`, `ai/rule_planner.py` (`_TOPOLOGY_SETS`), `tests/test_planner.py`

- [x] 2. The tomb grammar
  - Card: [cards/02-tomb.md](cards/02-tomb.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `rules/topology/tomb.toml` (new), `rules/topology/themes.toml` (the `tomb` row), `rules/topology/layers/treasury.toml` (`fits`), `tests/test_theme_grammars.py`, `tests/test_graph_tags.py` (the tomb rows); goldens and room fixtures re-recorded

- [x] 3. The mine delve grammar
  - Card: [cards/03-delve.md](cards/03-delve.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `rules/topology/delve.toml` (new), `rules/topology/themes.toml` (the `mine_delve` row), `rules/topology/layers/workings.toml` and `layers/drowned.toml` (`fits`), `tests/test_theme_grammars.py`, `tests/test_graph_tags.py` (the mine delve rows); goldens and room fixtures re-recorded

- [x] 4. The fortress grammar
  - Card: [cards/04-fortress.md](cards/04-fortress.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `rules/topology/fortress.toml` (new), `rules/topology/themes.toml` (the `fortress` row), `rules/topology/layers/garrison.toml` and `layers/cell_block.toml` (`fits`), `rules/tags/tags.toml` (`courtyard`), `rules/rooms/purposes.toml` (the courtyard entry), `tests/test_theme_grammars.py`, `tests/test_graph_tags.py` (the fortress rows); goldens and room fixtures re-recorded

- [x] 5. The authoring guide
  - Card: [cards/05-guide.md](cards/05-guide.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: `docs/TOPOLOGY_RULES.md`, `rules/topology/README.md`

- [x] 9. A tomb's way down and its vault
  - Card: [cards/09-tomb-way-down.md](cards/09-tomb-way-down.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `rules/topology/tomb.toml`, `generators/topology/`, `generators/layout_engine.py`, the Level and elevation passes in `generators/layout.py`, `tests/test_theme_grammars.py`, the 455.1 text and Reference in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [x] 10. A fortress you can walk round, its throne above the courtyard
  - Card: [cards/10-fortress-round.md](cards/10-fortress-round.md)
  - Type: agent · Size: M · Depends: 9
  - Owns: `rules/topology/fortress.toml`, `rules/topology/layers/garrison.toml`, `generators/topology/`, `generators/layout_engine.py`, the Level pass in `generators/layout.py`, `tests/test_theme_grammars.py`, the 455.3 and 440.3 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [ ] 6. Look: each graph reads as its motif
  - Card: [cards/06-look.md](cards/06-look.md)
  - Type: human · Size: S · Depends: 4, 8, 9, 10 · Waiting on the user: [455.1 and 455.3](../../../../acceptance/LOOKS.md#step-455-each-theme-its-own-layout)

- [x] 8. A fortress's courtyard is big
  - Card: [cards/08-big-courtyard.md](cards/08-big-courtyard.md)
  - Type: agent · Size: M · Depends: 4
  - Owns: `rules/topology/fortress.toml`, `generators/topology/` (the fortress set's sizes; `embed.py`'s `crown_hall`), `generators/layout_engine.py` (the draw passes), `generators/layout.py` (the outline and tile cut, only after S-457 task 7 has merged), `generators/semantics.py` (size by role), `tests/test_theme_grammars.py`, `docs/acceptance/LOOKS.md` (step 455's section); goldens and room fixtures re-recorded

- [ ] 7. Close
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 6, 8
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), docs/acceptance/LOOKS.md, this slice
  - Where: MAIN checkout
