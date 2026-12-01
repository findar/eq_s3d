# Tasks — S-61 More edit ops (roadmap step 61)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-61-edit-ops/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Three edit ops
  - Card: [cards/01-ops.md](cards/01-ops.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, generators/rebuild.py, ai/ (the feedback words for these ops only), tests/test_edits*.py, tests/test_partial_rebuild.py, server/app.py (`_edited_request` and `_build_edit`, and the saved plan passed to `apply_edits` in `_edit_locked`; widened by the lead, 2026-11-30)

- [ ] 2. Acceptance section
  - Card: [cards/02-acceptance.md](cards/02-acceptance.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: docs/acceptance/S-61-edit-ops.md, its row in docs/acceptance/README.md

- [ ] 3. HUMAN: look
  - Card: [cards/03-look.md](cards/03-look.md)
  - Type: human · Depends: 2

- [ ] 4. Close
  - Card: [cards/04-close.md](cards/04-close.md)
  - Type: agent · Size: S · Depends: 3
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
