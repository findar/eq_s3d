# Tasks — S-417 Rule editor (roadmap step 417)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-417-rule-editor/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Rule schemas and routes
  - Card: [cards/01-schema.md](cards/01-schema.md)
  - Type: agent · Size: M · Depends: —
  - Owns: new `generators/rule_schema.py`, `server/app.py` (rule routes only), `tests/test_rule_schema.py`

- [x] 2. Rule editor page
  - Card: [cards/02-page.md](cards/02-page.md)
  - Type: agent · Size: M · Depends: 1
  - Owns: `web/` (a new rule editor page and its entry), no change to the main page's controls

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-417-rule-editor.md, its row in docs/acceptance/README.md

- [x] 6. A save you can see
  - Card: [cards/06-save-sign.md](cards/06-save-sign.md)
  - Type: agent · Size: M · Depends: —
  - Owns: `web/src/rules.ts`, `web/src/rules.css`, `web/rules.html`, `web/src/browser/` (only if the save fails there), `scripts/pages_smoke.py`, the 417.3 text in `docs/acceptance/LOOKS.md`

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3, 6

- [ ] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4, 6
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
