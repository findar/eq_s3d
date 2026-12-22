# Tasks — S-467 Mesh families (roadmap step 467)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards" and "The re-architecture". Trailer
`Task: S-467-mesh-families/<n>`.

Expected merges into master: 2, the step branch `agent/s467` (tasks 1 to 10) and task 11; at 4 the phase stops and reports. Into the step branch: 9, one per family task (task 1 is committed on it). Tasks 2 to 10 each edit `geometry.py`, but only their own family's lines ([`design.md`](design.md#running-the-tasks-side-by-side)), so a wave's three run side by side: 2 to 4, then 5 to 7, then 8 to 10, each wave forked from the step branch once the one before is merged into it.

## Tasks

- [x] 1. The package, its part map lines and the method check
  - Card: [cards/01-package.md](cards/01-package.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/mesh/` (new), `generators/geometry.py` (its import lines only), `scripts/parts.toml`, `scripts/check_mesh.py` (new)

- [x] 2. Pits and wells move to `mesh/pits.py`
  - Card: [cards/02-pits.md](cards/02-pits.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/mesh/pits.py`, `generators/geometry.py` (the pits family's lines)

- [x] 3. Bridges and rails move to `mesh/bridges.py`
  - Card: [cards/03-bridges.md](cards/03-bridges.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/mesh/bridges.py`, `generators/geometry.py` (the bridges family's lines)

- [x] 4. Floors, sills and covers move to `mesh/floors.py`
  - Card: [cards/04-floors.md](cards/04-floors.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: `generators/mesh/floors.py`, `generators/geometry.py` (the floors family's lines)

- [x] 5. Liquids move to `mesh/liquids.py`
  - Card: [cards/05-liquids.md](cards/05-liquids.md)
  - Type: agent · Size: S · Depends: 2, 3, 4
  - Owns: `generators/mesh/liquids.py`, `generators/geometry.py` (the liquids family's lines)

- [x] 6. Feature solids move to `mesh/features.py`
  - Card: [cards/06-features.md](cards/06-features.md)
  - Type: agent · Size: S · Depends: 2, 3, 4
  - Owns: `generators/mesh/features.py`, `generators/geometry.py` (the features family's lines)

- [x] 7. Stairs and spirals move to `mesh/stairs.py`
  - Card: [cards/07-stairs.md](cards/07-stairs.md)
  - Type: agent · Size: S · Depends: 2, 3, 4
  - Owns: `generators/mesh/stairs.py`, `generators/geometry.py` (the stairs family's lines)

- [x] 8. Breaches and doors move to `mesh/openings.py`
  - Card: [cards/08-openings.md](cards/08-openings.md)
  - Type: agent · Size: S · Depends: 5, 6, 7
  - Owns: `generators/mesh/openings.py`, `generators/geometry.py` (the openings family's lines)

- [ ] 9. Corridor legs and junctions move to `mesh/corridors.py`
  - Card: [cards/09-corridors.md](cards/09-corridors.md)
  - Type: agent · Size: S · Depends: 5, 6, 7
  - Owns: `generators/mesh/corridors.py`, `generators/geometry.py` (the corridors family's lines)

- [ ] 10. Rooms and walls move to `mesh/rooms.py`
  - Card: [cards/10-rooms.md](cards/10-rooms.md)
  - Type: agent · Size: S · Depends: 5, 6, 7
  - Owns: `generators/mesh/rooms.py`, `generators/geometry.py` (the rooms family's lines)

- [ ] 11. A fresh session checks the step
  - Card: [cards/11-step-check.md](cards/11-step-check.md)
  - Type: agent · Size: S · Depends: 8, 9, 10
  - Owns: this slice's `archive.md`

- [ ] 12. Close
  - Card: [cards/12-close.md](cards/12-close.md)
  - Type: agent · Size: S · Depends: 11
  - Owns: ROADMAP.md, OPEN.md, README.md, AGENTS.md, docs/pillars/, docs/ARCHITECTURE.md, this slice
  - Where: MAIN checkout
