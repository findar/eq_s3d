# Tasks — S-73 Rebuild and edits (roadmap step 73)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-73-rebuild-edits/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. set_topology
  - Card: [cards/01-topology.md](cards/01-topology.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py, ai/ (its feedback words only), server/app.py (`_edited_request` and `_build_edit` only), tests/test_edits*.py

- [x] 2. Rebuild correctness
  - Card: [cards/02-rebuild.md](cards/02-rebuild.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/rebuild.py, generators/layout.py (the shaft region only), tests/test_partial_rebuild.py

- [x] 3. Acceptance section
  - Card: [cards/03-acceptance.md](cards/03-acceptance.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: docs/acceptance/S-73-rebuild-edits.md, its row in docs/acceptance/README.md

- [x] 4. HUMAN: look
  - Card: [cards/04-look.md](cards/04-look.md)
  - Type: human · Depends: 3

- [x] 5. Close
  - Card: [cards/05-close.md](cards/05-close.md)
  - Type: agent · Size: S · Depends: 1, 2, 3, 4
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
