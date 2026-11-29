# Tasks — S-36 Area follow-ups (roadmap step 36)

Index only; cards in `cards/`. Rules: "Card-format specs" in the project rules (`AGENTS.md` once the docs
refactor lands; `.kiro/steering/project.md` until then). Trailer `Task: S-36-area-followups/<n>`.
A `Type: human` task is a validation: it waits on the user and blocks only what lists it in `Depends`.

## Tasks

- [ ] 1. The scarp stands at the dungeon's reach
  - Card: [cards/01-scarp-reach.md](cards/01-scarp-reach.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/wilderness/matrix.py (the scarp's placement), generators/outdoor_dungeon.py (`toward_approach` and the Entrance's Tunnel choice; widened 2026-11-29), generators/layout_engine.py (only if the move needs it), tests/test_outdoor_dungeon*.py, tests/test_wilderness*.py, tests/test_layout_engine.py (outdoor golden only)
  - Reqs: 1, 4

- [ ] 2. Cliff openings stand tall for their width
  - Card: [cards/02-tall-cliff.md](cards/02-tall-cliff.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: generators/wilderness/matrix.py (the scarp's height), generators/outdoor_dungeon.py (cliff opening height), tests/test_outdoor_dungeon*.py, tests/test_layout_engine.py (outdoor golden only)
  - Reqs: 2, 4

- [ ] 3. An unpinned generate redraws a stranded area
  - Card: [cards/03-retry-stranded.md](cards/03-retry-stranded.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/outdoor_dungeon.py (`PLAN_ERRORS` only), generators/pipeline.py (the retry, if the wilderness path needs it), tests/test_pipeline*.py, tests/test_server.py
  - Reqs: 3

- [ ] 4. Gate, bands and time
  - Card: [cards/04-gate.md](cards/04-gate.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: fixes only where a failure is new (stop and report first)
  - Reqs: 4

- [ ] 5. Acceptance section
  - Card: [cards/05-acceptance.md](cards/05-acceptance.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: the acceptance doc for this slice (`docs/acceptance/` once the docs refactor lands, else `docs/ACCEPTANCE.md`)

- [ ] 6. HUMAN: look
  - Card: [cards/06-look.md](cards/06-look.md)
  - Type: human · Depends: 5

- [ ] 7. Close step 36
  - Card: [cards/07-close.md](cards/07-close.md)
  - Type: agent · Size: S · Depends: 6 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (P-7, P-8, P-9 PLAN, DESIGN and OPEN), this slice
