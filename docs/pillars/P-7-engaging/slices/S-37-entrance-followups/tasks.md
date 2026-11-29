# Tasks — S-37 Entrance follow-ups (roadmap step 37)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-37-entrance-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what
lists it in `Depends`.

## Tasks

- [ ] 1. The Tunnel retry plans in bounded time
  - Card: [cards/01-retry-time.md](cards/01-retry-time.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (`plan_dungeon`'s retry), generators/layout_engine.py (only if the tries need it), generators/layout.py (rejecting an Envelope draw before its corridors; widened by the lead, archive decision 2), tests/test_outdoor_dungeon*.py, tests/test_layout*.py (the tests that change needs)
  - Reqs: 1, 3

- [ ] 2. A giant's scarp host gets a cliff opening
  - Card: [cards/02-giant-cliff.md](cards/02-giant-cliff.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/outdoor_dungeon.py (the move toward the way in, the Entrance choice), generators/stages.py (Level depth only), tests/test_outdoor_dungeon*.py, tests/test_layout_engine.py (outdoor golden only)
  - Reqs: 2, 3

- [ ] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: fixes only where a failure is new (stop and report first)
  - Reqs: 3

- [ ] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-37-entrance-followups.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close step 37
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-7, P-9 PLAN, DESIGN and OPEN), this slice
