# Tasks — S-326 Zone walls build (roadmap step 326)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-326-zone-walls-build/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Walls on shared edges
  - Card: [cards/01-gate.md](cards/01-gate.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (the wall test on welded joins), tests/test_traverse*.py

- [x] 2. Build the walls
  - Card: [cards/02-walls.md](cards/02-walls.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/wilderness/bowl.py, generators/wilderness/build.py, generators/wilderness/matrix.py, generators/wilderness/synth.py, generators/textures/library.py (one hidden material), analyzer/rof2check.py, their tests

- [x] 3. Maps and sidecar
  - Card: [cards/03-maps.md](cards/03-maps.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/eqmap.py, generators/mapview.py, generators/mapgeom.py, generators/builder.py, generators/export.py (the sidecar's `invisible_walls`), their tests

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: docs/acceptance/S-326-zone-walls-build.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 5
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
