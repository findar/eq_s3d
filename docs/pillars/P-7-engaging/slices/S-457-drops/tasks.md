# Tasks — S-457 Drops outside Districts (roadmap step 457)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-457-drops/<n>`. Tasks 1 to 4 run in a chain: 2 builds what 1 tags, 3 changes the reach rule
2 uses, 4 needs 3's rule. One look: whether a drop reads as a fall and one-way reads as meant.

## Tasks

- [x] 1. The `drop` tag in the rule sets
  - Card: [cards/01-drop-tag.md](cards/01-drop-tag.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/topology/` (`graph.py`, `rewrite.py`, `ruleset.py`), `generators/layout_engine.py` (the layer tags), `rules/topology/*.toml`, `rules/topology/layers/*.toml`, `rules/topology/README.md`, `docs/TOPOLOGY_RULES.md`, `tests/test_topology_*.py`
- [x] 2. A graph dungeon builds its drops
  - Card: [cards/02-build-drops.md](cards/02-build-drops.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/layout.py` (`_place_drops` and where `_drop_part` is set), `rules/topology/` (retuned chances), `tests/test_drops.py`, `tests/test_graph_drops.py` (new); goldens and room fixtures re-recorded
- [x] 3. One way past a point
  - Card: [cards/03-one-way.md](cards/03-one-way.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `analyzer/traverse.py` (the reach rule, `STRANDED`), `generators/layout.py` (`_strongly_connected`, `_place_drops`), `generators/builder.py` (the sidecar's `oneway`), `tests/test_drops.py`, `tests/test_graph_drops.py`, the traverse tests that assert `stranded`
- [x] 4. Whole one-way Districts
  - Card: [cards/04-whole-districts.md](cards/04-whole-districts.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/layout.py` (`_place_drops`, `_add_return`), `generators/districts.py`, `tests/test_drops.py`, `tests/test_graph_drops.py`
- [ ] 5. Look: a drop reads as a fall, one-way reads as meant
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Size: S · Depends: 4, 7 · Waiting on the user: [457.1 and 457.2](../../../../acceptance/LOOKS.md#step-457-drops)
- [ ] 7. A drop never climbs to its lip
  - Card: [cards/07-no-climb.md](cards/07-no-climb.md)
  - Type: agent · Size: M · Depends: 4
  - Owns: `generators/layout.py` (`_drop_fits`, `_place_drops`, the elevation passes), `tests/test_graph_drops.py`, `tests/test_drops.py`, `docs/acceptance/LOOKS.md` (step 457's section); goldens and room fixtures re-recorded
- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5, 7
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), docs/acceptance/LOOKS.md, this slice
