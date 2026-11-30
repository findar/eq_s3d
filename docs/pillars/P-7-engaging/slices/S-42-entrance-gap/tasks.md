# Tasks — S-42 Entrance gap (roadmap step 42)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-42-entrance-gap/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Measure stock's entrance gap
  - Card: [cards/01-survey.md](cards/01-survey.md)
  - Type: agent · Size: M · Depends: —
  - Owns: scripts/entrance_gap_survey.py, styles/ (an `entrance_gap` block only), tests/test_entrance_gap_survey.py

- [ ] 2. The area keeps the gap, the Spawn at the approach's far end
  - Card: [cards/02-gap.md](cards/02-gap.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/wilderness/matrix.py (`host_zone_size`, `draw_outdoor_zone_extent`, the host's placement and Spawn), generators/outdoor_dungeon.py (the Spawn only), tests/test_outdoor_dungeon*.py, tests/test_matrix*.py

- [ ] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 2
  - Owns: fixes only where a failure is new (stop and report first)

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-42-entrance-gap.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
