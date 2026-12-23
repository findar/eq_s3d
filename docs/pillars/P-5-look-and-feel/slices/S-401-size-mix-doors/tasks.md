# Tasks — S-401 Size mix and door places (roadmap step 401)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-401-size-mix-doors/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Size mix and door places by race
  - Card: [cards/01-mix-doors.md](cards/01-mix-doors.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the size class draw (`ai/rule_planner.py`, `generators/layout.py`'s size draw), `generators/layout.py` (`_wall_point`), a per-race table beside `ROOM_HEIGHT_CENTRE` in `generators/semantics.py`, their tests; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-401-size-mix-doors.md, its row in docs/acceptance/README.md

- [x] 5. A warren's size mix under the great hall
  - Card: [cards/05-warren-size-mix.md](cards/05-warren-size-mix.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the size class draw (`ai/rule_planner.py`, `generators/layout.py`'s size draw), `rules/rooms/scales.toml`, `rules/topology/warren.toml`, `generators/topology/embed.py` (widened by the lead, 2026-12-23), `generators/room_context.py` (widened by the lead, 2026-12-23), their tests, the 401.1 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [ ] 6. A warren's second hall stands clear
  - Card: [cards/06-second-hall.md](cards/06-second-hall.md)
  - Type: agent · Size: M · Depends: 5
  - Owns: `generators/topology/embed.py` (`crown_hall`, `second_hall`), `generators/layout_engine.py` or `generators/layout.py` (only where a pass after the crown loses the lead; name it in the commit), `tests/test_size_mix_doors.py`, `tests/test_topology_embed.py`, the step 401 section of `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2, 5, 6

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
