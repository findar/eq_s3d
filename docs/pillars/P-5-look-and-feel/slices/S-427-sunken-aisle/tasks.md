# Tasks — S-427 Sunken aisle and bare dais rooms (roadmap step 427)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-427-sunken-aisle/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The sunken aisle form
  - Card: [cards/01-aisle.md](cards/01-aisle.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `generators/room_layouts.py`, `rules/rooms/layouts.toml`, `docs/ROOM_RULES.md` if it documents the keys, their tests; goldens and room fixtures re-recorded

- [x] 2. Dais rooms get their dais
  - Card: [cards/02-bare.md](cards/02-bare.md)
  - Type: agent · Size: S · Depends: —
  - Owns: `generators/room_layouts.py`, `generators/layout.py` or wherever step 426's dais draw lives (`_dais_rooms`), their tests

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-427-sunken-aisle.md, its row in docs/acceptance/README.md

- [x] 6. A raised side reaches the wall, in one piece
  - Card: [cards/06-aisle-sides-reach.md](cards/06-aisle-sides-reach.md)
  - Type: agent · Size: M · Depends: S-505/7
  - Held: allowed by the lead: `generators/room_layouts.py`
  - Owns: `generators/room_layouts.py`, their tests, the 427.1 text in `docs/acceptance/LOOKS.md`; goldens, room fixtures and the equiv corpus re-recorded in `Behaviour:` commits

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3, 6, S-426/6

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
