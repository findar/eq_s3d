# Tasks — S-470 An explicit build context (roadmap step 470)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-470-build-context/<n>`.

Expected merges into master: 1, the step branch `agent/s470` (tasks 1 to 6); the fresh check (task 7) commits only this slice's `archive.md`, on master in the MAIN checkout, so it adds no merge. At 2 the phase stops and reports. Into the step branch: 4, one per task 2 to 5 (tasks 1 and 6 are committed on it). Task 1 runs first; then tasks 2, 3, 4 and 5 run side by side, each forked from the step branch, as they touch disjoint lines of every shared file ([`design.md`](design.md#running-the-tasks-side-by-side)); at most three at once, task 5 with 2 and 3 and task 4 when one is in; then task 6.

## Tasks

- [x] 1. The context module, the check and the builder's `ctx`
  - Card: [cards/01-context.md](cards/01-context.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/mesh/context.py` (new), `generators/geometry.py` (its import line after the `from .mesh import ...` lines, and `MeshBuilder.__init__`), `scripts/parts.toml` (one line), `scripts/check_context.py` (new)

- [x] 2. The build's hand-offs on `mb.ctx`
  - Card: [cards/02-handoffs.md](cards/02-handoffs.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/mesh/rooms.py` (the `_reveals` and `_plane_runs` lines), `generators/mesh/openings.py` (`_wrap_reveals`, `_close_mouth`, `_add_breach_rim`, `add_breach_break`: their `_reveals`, `_plane_runs` and `_breach_rims` lines)

- [x] 3. The memos on `mb.ctx`
  - Card: [cards/03-memos.md](cards/03-memos.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/mesh/corridors.py` (`_junctions`), `generators/mesh/openings.py` (`_room_mouths`, `_room_flares`), `generators/mesh/floors.py` (`_floor_grids`, `_covers_of`, `_cover_hall`)

- [x] 4. A planned stair's falls and the well gauge on `mb.ctx`
  - Card: [cards/04-stairs.md](cards/04-stairs.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/geometry.py` (`_shaft_water`'s `_fall_of` lines), `generators/shafts.py` (the `_fall_of` line), `generators/mesh/stairs.py` (`_stair_piece`'s `_well_rec` lines, `_add_planned_stair`'s well lines), `generators/shapes/flights.py` (`well_gaps`' gauge lines), `scripts/well_drop_survey.py` (its `well_gaps`' gauge lines)

- [x] 5. The passage context, passed down the funnel
  - Card: [cards/05-passage.md](cards/05-passage.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `generators/geometry.py` (`add_corridor`, `_emit_route`, `_add_leg`, `_leg_mouthed`), `generators/mesh/corridors.py` (its top import, `_add_straight_leg`, `_add_rough_leg`, `_add_winding_leg`), `generators/mesh/openings.py` (its top import, `_door_runout`, `_door_at`), `generators/mesh/bridges.py` (its top import, `_add_bridge_leg`, `_add_bridge_span`), `generators/mesh/stairs.py` (its top import, `_add_planned_stair`'s signature and its two `_add_straight_leg` calls)

- [ ] 6. The old names go
  - Card: [cards/06-aliases.md](cards/06-aliases.md)
  - Type: agent · Size: S · Depends: 2, 3, 4, 5
  - Owns: `generators/geometry.py` (`MeshBuilder.__init__`)

- [ ] 7. A fresh session checks the step
  - Card: [cards/07-step-check.md](cards/07-step-check.md)
  - Type: agent · Size: S · Depends: 6
  - Owns: this slice's `archive.md`
  - Where: MAIN checkout

- [ ] 8. Close
  - Card: [cards/08-close.md](cards/08-close.md)
  - Type: agent · Size: S · Depends: 7
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
