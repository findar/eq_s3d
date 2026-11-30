# Tasks — S-39 Walk surface fixes (roadmap step 39)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-39-walk-surface/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Seed 1020's wall across the throat
  - Card: [cards/01-throat.md](cards/01-throat.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/layout.py (room stage, the throat), generators/room_layouts.py, generators/outdoor_dungeon.py (only if the cause is the Entrance), tests/test_room*.py, tests/test_outdoor_dungeon*.py (not analyzer/traverse.py: step 38 owns it; stop and report if the cause is there); widened by the lead 2026-11-29 to generators/outline.py, where the cause is (archive Decision 2), and the goldens its fix moves

- [x] 2. No thin dead-end floor fingers
  - Card: [cards/02-fingers.md](cards/02-fingers.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/outline.py, tests/test_outline*.py, goldens it changes

- [x] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2, 7
  - Owns: fixes only where a failure is new (stop and report first); widened by the lead 2026-11-29 to generators/room_context.py (edge-row sampling) and tests/test_room_context.py (the framed-corridor exception; archive Decisions 5 and 6)

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-39-walk-surface.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice

- [x] 7. Decor drops a prop that cuts floor
  - Card: [cards/07-drop-prop.md](cards/07-drop-prop.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/builder.py (``decor_for``, where the build accepts placed Props), tests/test_decor_cut_drop.py (not analyzer/: the gate's footprint_cut stays as it is)
