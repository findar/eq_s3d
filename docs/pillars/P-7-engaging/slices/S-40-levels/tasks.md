# Tasks — S-40 Three Levels and the cross move (roadmap step 40)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-40-levels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Dramatic reaches three Levels
  - Card: [cards/01-three-levels.md](cards/01-three-levels.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout_engine.py (`GraphEngine._descending` and the graph choice), generators/stages.py (Level depth only), tests/test_layout_engine.py, tests/test_outdoor_dungeon*.py

- [x] 2. The layout moves across to meet the face
  - Card: [cards/02-cross-move.md](cards/02-cross-move.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/outdoor_dungeon.py (the move toward the way in, `_cliff_shortfall`), tests/test_outdoor_dungeon*.py

- [x] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: fixes only where a failure is new (stop and report first)

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-40-levels.md, its row in docs/acceptance/README.md

- [x] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [x] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
