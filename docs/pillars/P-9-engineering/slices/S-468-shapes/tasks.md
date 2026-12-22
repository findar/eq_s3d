# Tasks — S-468 Shapes (roadmap step 468)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-468-shapes/<n>`.

Expected merges into master: 2, the step branch `agent/s468` (tasks 1 to 12) and task 13; at 4 the phase stops and reports. Into the step branch: 11, one per move task (task 1 is committed on it). Every move edits `geometry.py`, but only its own module's lines ([`design.md`](design.md#running-the-tasks-side-by-side)), and a module moves only after the modules it imports, so the tasks run in six waves, each forked from the step branch once the one before is merged into it: 2, 3 and 4 side by side; then 5 and 6; then 7 and 8; then 9; then 10; then 11 and 12.

## Tasks

- [x] 1. The package, its part map lines and the check
  - Card: [cards/01-package.md](cards/01-package.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/shapes/` (new), `generators/geometry.py` (its placeholder import lines only), `scripts/parts.toml`, `scripts/check_shapes.py` (new), `scripts/check_mesh.py`

- [x] 2. The route planners move to `shapes/routes.py`
  - Card: [cards/02-routes.md](cards/02-routes.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/shapes/routes.py`, `generators/geometry.py` (the routes lines)

- [x] 3. Feature tops move to `shapes/tops.py`
  - Card: [cards/03-tops.md](cards/03-tops.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/shapes/tops.py`, `generators/geometry.py` (the tops lines)

- [x] 4. Three shared measures move to `shapes/measures.py`
  - Card: [cards/04-measures.md](cards/04-measures.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/shapes/measures.py`, `analyzer/traverse.py` (the `BODY_RADIUS` line), `generators/topology/embed.py` (the `SLAB` line), `generators/shafts.py` (the `SHAFT_LANES` line)

- [x] 5. A stair's flights and wells move to `shapes/flights.py`
  - Card: [cards/05-flights.md](cards/05-flights.md)
  - Type: agent · Size: M · Depends: 1, 4
  - Owns: `generators/shapes/flights.py`, `generators/geometry.py` (the flights lines), `scripts/parts.toml`, `tests/test_stair_geometry.py` and `scripts/well_drop_survey.py` (their `SAFE_FALL` patches)

- [x] 6. Door openings move to `shapes/doors.py`
  - Card: [cards/06-doors.md](cards/06-doors.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: `generators/shapes/doors.py`, `generators/geometry.py` (the doors lines)

- [x] 7. Spirals move to `shapes/spirals.py`
  - Card: [cards/07-spirals.md](cards/07-spirals.md)
  - Type: agent · Size: S · Depends: 5
  - Owns: `generators/shapes/spirals.py`, `generators/geometry.py` (the spirals lines)

- [x] 8. Bridges move to `shapes/bridges.py`
  - Card: [cards/08-bridges.md](cards/08-bridges.md)
  - Type: agent · Size: S · Depends: 2, 4, 5, 6
  - Owns: `generators/shapes/bridges.py`, `generators/geometry.py` (the bridges lines)

- [x] 9. Pit and dug ramps move to `shapes/pits.py`
  - Card: [cards/09-pits.md](cards/09-pits.md)
  - Type: agent · Size: S · Depends: 5, 7
  - Owns: `generators/shapes/pits.py`, `generators/geometry.py` (the pits lines)

- [x] 10. The stair planner moves to `shapes/stairs.py`
  - Card: [cards/10-stairs.md](cards/10-stairs.md)
  - Type: agent · Size: M · Depends: 2, 4, 5, 7, 9
  - Owns: `generators/shapes/stairs.py`, `generators/geometry.py` (the stairs lines), `tests/test_stair_geometry.py`, `tests/test_well_drop_survey.py` and `scripts/well_drop_survey.py` (their patches)

- [x] 11. One passage classifier in `shapes/passages.py`; the Sidecar and the maps read it
  - Card: [cards/11-passages.md](cards/11-passages.md)
  - Type: agent · Size: M · Depends: 6, 10
  - Owns: `generators/shapes/passages.py`, `generators/builder.py` (`STAIR_SHAPES`, `stair_shape`, `connector_record`), `generators/shafts.py` (`shaft_fits`), `generators/eqmap.py` (its imports and `stair_marks`), `scripts/parts.toml` (the `eqmap` lines)

- [x] 12. The gate, routing and the SQL export import from `shapes`
  - Card: [cards/12-rewire.md](cards/12-rewire.md)
  - Type: agent · Size: M · Depends: 2, 3, 6, 8, 10
  - Owns: `analyzer/traverse.py` (its imports and the one `MeshBuilder._waypoint_zs` call), `generators/routing.py` and `generators/sqlexport.py` (their in-body imports and calls), `scripts/parts.toml` (the `routing` and `sqlexport` lines)

- [ ] 13. A fresh session checks the step
  - Card: [cards/13-step-check.md](cards/13-step-check.md)
  - Type: agent · Size: S · Depends: 11, 12
  - Owns: this slice's `archive.md`

- [ ] 14. Close
  - Card: [cards/14-close.md](cards/14-close.md)
  - Type: agent · Size: S · Depends: 13
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
