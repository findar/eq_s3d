# Tasks — S-41 Web follow-ups (roadmap step 41)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-41-web-followups/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. The stale banner and the Controls' place
  - Card: [cards/01-banner.md](cards/01-banner.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/src/ (banner and layout), web/index.html (layout only), web/src/*.css

- [x] 2. The Controls read their lists from the server
  - Card: [cards/02-controls.md](cards/02-controls.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: web/index.html (the selects), web/src/ (the Controls), server/app.py (`/api/controls` only), ai/rule_planner.py ("bare" only), tests/test_server.py, tests/test_rule_planner*.py, tests/test_hygiene.py (the Element id only), tests/test_decor_controls.py (the "bare" case only)

- [x] 3. Gate, bands and time
  - Card: [cards/03-gate.md](cards/03-gate.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: fixes only where a failure is new (stop and report first)

- [x] 4. Acceptance section
  - Card: [cards/04-acceptance.md](cards/04-acceptance.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: docs/acceptance/S-41-web-followups.md, its row in docs/acceptance/README.md

- [ ] 5. HUMAN: look
  - Card: [cards/05-look.md](cards/05-look.md)
  - Type: human · Depends: 4

- [ ] 6. Close
  - Card: [cards/06-close.md](cards/06-close.md)
  - Type: agent · Size: S · Depends: 5 · Where: MAIN checkout
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice

- [x] 7. The Controls from the address
  - Card: [cards/07-address.md](cards/07-address.md)
  - Type: agent · Size: M · Depends: 2
  - Owns: web/src/ and web/index.html (only what this needs), docs/acceptance/S-41-web-followups.md (one case)
