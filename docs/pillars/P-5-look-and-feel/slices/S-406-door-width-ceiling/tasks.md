# Tasks — S-406 Door width and ceiling (roadmap step 406)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-406-door-width-ceiling/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Door width by race
  - Card: [cards/01-doors.md](cards/01-doors.md)
  - Type: agent · Size: M · Depends: —
  - Owns: a per-race `DOOR_WIDTH_H` table beside `ROOM_HEIGHT_CENTRE` in `generators/semantics.py`, the door cut in `generators/layout.py`, the mouth in `generators/transitions.py`, their tests; goldens and room fixtures re-recorded

- [x] 2. Ceiling profile by race
  - Card: [cards/02-ceiling.md](cards/02-ceiling.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: a per-race ceiling table in `generators/semantics.py`, the room's ceiling relief (`add_relief`'s drop in `generators/outline.py`, `rules/walls/*.toml`'s ceiling tune read per race), their tests; goldens and room fixtures re-recorded

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-406-door-width-ceiling.md, its row in docs/acceptance/README.md

- [ ] 6. A warren's roofs rise and fall
  - Card: [cards/06-warren-roofs.md](cards/06-warren-roofs.md)
  - Type: agent · Size: M · Depends: —
  - Owns: the room's ceiling relief (`add_relief` in `generators/outline.py`), `generators/wall_styles.py` (widened by the lead, 2026-12-23), `tests/test_texel_density.py` (widened by the lead, 2026-12-23), `rules/walls/*.toml`'s ceiling tune, their tests, the 406.1 and 406.3 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3, 6

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
