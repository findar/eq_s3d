# Tasks — S-38 Vertical travel (roadmap step 38)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-38-vertical-travel/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what
lists it in `Depends`.

## Tasks

- [x] 1. Stock's vertical travel, measured
  - Card: [cards/01-stock-survey.md](cards/01-stock-survey.md)
  - Type: agent · Size: S · Depends: —
  - Owns: scripts/stair_survey.py (new), styles/ (a `vertical` block, if the survey adds one), tests/test_stair_survey.py
  - Reqs: 1, 2, 3

- [x] 2. A long climb rests at landings
  - Card: [cards/02-landings.md](cards/02-landings.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/geometry.py (`StairPlan`, `stair_plan`, `_layout_stair` and the flight builders), tests/test_geometry*.py, tests/test_stair*.py, goldens it changes; widened by the lead: generators/layout.py `_clash_3d`, tests/test_bridges.py, tests/test_decor_cut_drop.py and its fixture tests/fixtures/decor_cut_floor_spec.json
  - Reqs: 1, 4

- [x] 3. A spiral stair for a big climb
  - Card: [cards/03-spiral.md](cards/03-spiral.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: generators/geometry.py (a spiral stair shape and its choice), tests/test_geometry*.py, tests/test_stair*.py
  - Reqs: 2, 4

- [x] 4. The walk gate swims
  - Card: [cards/04-gate-swims.md](cards/04-gate-swims.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: analyzer/traverse.py (swim links through water volumes), tests/test_traverse*.py
  - Reqs: 3

- [x] 5. A water column between Levels
  - Card: [cards/05-water-column.md](cards/05-water-column.md)
  - Type: agent · Size: M · Depends: 3, 4
  - Owns: generators/shafts.py (new), the one call site that places it (named in the first commit), tests/test_shafts.py; widened by the lead: generators/zone_spec.py `CorridorSpec.shaft`, generators/geometry.py `_add_planned_stair` (and the corridor call that reaches it), analyzer/traverse.py (the shaft skip only), generators/layout.py's stair choice (`_choose_shafts`, not `_layout_record`)
  - Reqs: 3, 4

- [x] 6. Gate, bands and time
  - Card: [cards/06-gate.md](cards/06-gate.md)
  - Type: agent · Size: S · Depends: 2, 3, 5
  - Owns: fixes only where a failure is new (stop and report first)
  - Reqs: 4

- [x] 7. Acceptance section
  - Card: [cards/07-acceptance.md](cards/07-acceptance.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: docs/acceptance/S-38-vertical-travel.md, its row in docs/acceptance/README.md

- [ ] 8. HUMAN: look
  - Card: [cards/08-look.md](cards/08-look.md)
  - Type: human · Depends: 7

- [ ] 9. Close step 38
  - Card: [cards/09-close.md](cards/09-close.md)
  - Type: agent · Size: S · Depends: 8 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-2, P-5, P-7 PLAN, DESIGN and OPEN), this slice
