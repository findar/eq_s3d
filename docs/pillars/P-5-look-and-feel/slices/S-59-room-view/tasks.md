# Tasks — S-59 Room view follow-ups (roadmap step 59)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-59-room-view/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. One redraw with the cut check
  - Card: [cards/01-redraw.md](cards/01-redraw.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/decor/room_view.py, server/app.py (the room view route only), scripts/decor_room.py, tests/test_room_tools.py, room view tests

- [ ] 2. Sites in the page's room list
  - Card: [cards/02-sites.md](cards/02-sites.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: web/src/roomview.ts, its tests

- [ ] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-59-room-view.md, its row in docs/acceptance/README.md

- [ ] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
