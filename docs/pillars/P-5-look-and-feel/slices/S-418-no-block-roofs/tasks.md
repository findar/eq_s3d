# Tasks — S-418 No block roofs (roadmap step 418)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-418-no-block-roofs/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Remove the panel roofs
  - Card: [cards/01-roofs.md](cards/01-roofs.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/geometry.py` (the roof code step 409 added: `box_roof`, `outline_roof`, `_add_panel_steps`, the Outline room's ceiling loop), `generators/wall_styles.py` (`_draw_rooms`), `tests/test_ceiling_panels.py` and any test that pins the panels, goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-418-no-block-roofs.md, its row in docs/acceptance/README.md

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
