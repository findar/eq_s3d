# Tasks — S-426 Dais rooms read important (roadmap step 426)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-426-dais-halls/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Decide the dais first; dais rooms large and tall; the stage form
  - Card: [cards/01-dais.md](cards/01-dais.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/room_layouts.py`, `rules/rooms/layouts.toml`, the room-size and height draw that must know about the dais (find it: `generators/layout_engine.py`, `generators/topology/embed.py` or `generators/layout.py`; name it in the commit), `docs/ROOM_RULES.md` if it documents the keys, their tests; goldens and room fixtures re-recorded

- [x] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-426-dais-halls.md, its row in docs/acceptance/README.md

- [x] 5. Seed 1's throne room gets its stage back
  - Card: [cards/05-stage-back.md](cards/05-stage-back.md)
  - Type: agent · Size: M · Depends: S-505/7, S-427/6
  - Held: allowed by the lead: `generators/room_layouts.py`
  - Owns: `generators/room_layouts.py`, `rules/rooms/layouts.toml`, their tests, the 426.2 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [x] 6. A throne is what the room is about
  - Card: [cards/06-throne.md](cards/06-throne.md)
  - Type: agent · Size: M · Depends: 5
  - Held: allowed by the lead: `generators/room_layouts.py`
  - Owns: `generators/room_layouts.py`, `generators/decor/placement.py`, the rule data that places and sizes a throne (name it in the commit), their tests, the 426.2 and 427.3 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [x] 7. Fires, banners and a runner lead to the throne
  - Card: [cards/07-throne-dressing.md](cards/07-throne-dressing.md)
  - Type: agent · Size: M · Depends: 6
  - Owns: `generators/decor/placement.py`, `rules/decor/rooms.toml`, the fixture pack where a runner needs a model, their tests, the 426.2 text in `docs/acceptance/LOOKS.md`; the corpus and pins, re-recorded

- [x] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2, 5, 6, 7

- [x] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
