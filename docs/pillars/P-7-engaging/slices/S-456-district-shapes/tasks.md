# Tasks — S-456 Districts that keep their loops (roadmap step 456)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-456-district-shapes/<n>`. Tasks 1 to 3 all edit `generators/districts.py`, so they run in a
chain. One look: whether the relationships read as different places, which no count can say.

## Tasks

- [x] 1. The cut that keeps loops, and its test
  - Card: [cards/01-keep-loops.md](cards/01-keep-loops.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/districts.py` (`partition_districts`), `tests/test_districts.py`, `tests/test_district_shapes.py` (new); goldens and room fixtures re-recorded
- [x] 2. The relationship shapes the cut
  - Card: [cards/02-relationship-cut.md](cards/02-relationship-cut.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/districts.py`, `generators/layout.py` (the Districts block in `_layout_pass`), `generators/layout_engine.py` (`climax_groups`), `tests/test_district_shapes.py`, `tests/test_districts.py`; goldens and room fixtures re-recorded
- [x] 3. An abandoned District collapses
  - Card: [cards/03-collapse.md](cards/03-collapse.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: `generators/districts.py`, `generators/layout.py` (the Districts block in `_layout_pass`), `generators/builder.py` (`district_sidecar`), `generators/zone_spec.py` (`DistrictSpec.collapsed`), `tests/test_district_shapes.py`; goldens and room fixtures re-recorded
- [ ] 4. Look: the relationships read as different places
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Size: S · Depends: 3, 6 · Waiting on the user: [456.1 and 456.2](../../../../acceptance/LOOKS.md#step-456-districts-that-keep-their-loops)
- [x] 6. The relationship shows on the map
  - Card: [cards/06-relationship-shows.md](cards/06-relationship-shows.md)
  - Type: agent · Size: M · Depends: 3
  - Owns: `generators/districts.py`, `generators/layout.py` (the Districts block in `_layout_pass`, the placement's pull), `generators/topology/embed.py` (only a pull toward the parent District), `generators/layout_engine.py` (the reshaping call, `EngineResult.district_cut`, `climax_groups`; approved by the lead), the test files whose pinned seeds it moves, `tests/test_district_shapes.py`, `tests/test_districts.py`, this slice's `design.md`, `docs/acceptance/LOOKS.md` (step 456's section); goldens and room fixtures re-recorded
- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 6
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), docs/acceptance/LOOKS.md, this slice
