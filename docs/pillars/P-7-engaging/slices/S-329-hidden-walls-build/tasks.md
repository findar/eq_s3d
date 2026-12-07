# Tasks — S-329 Hidden walls build (roadmap step 329)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-329-hidden-walls-build/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Place and build the panels
  - Card: [cards/01-panels.md](cards/01-panels.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/zone_spec.py (`HiddenWall`, `CorridorSpec.hidden`), generators/layout.py (`_place_hidden_walls`), generators/geometry.py (the panel slab), generators/builder.py and generators/textures/ (`hidden_` materials), analyzer/rof2check.py (`collision_policy`), their tests

- [x] 2. One way
  - Card: [cards/02-oneway.md](cards/02-oneway.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (`gate_oneway` takes one-way panels), generators/geometry.py (one winding for kind 2), generators/edits.py (`solvable`), their tests

- [x] 3. Maps, sidecar and words
  - Card: [cards/03-maps.md](cards/03-maps.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/eqmap.py, generators/mapview.py, generators/eqg.py (sidecar `hidden_walls`), ai/schema.py, ai/rule_planner.py, server/app.py, web/src/, their tests

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-329-hidden-walls-build.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
