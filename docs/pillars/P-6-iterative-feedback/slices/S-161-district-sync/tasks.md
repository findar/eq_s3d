# Tasks — S-161 District sync (roadmap step 161)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-161-district-sync/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Sync after edits
  - Card: [cards/01-sync.md](cards/01-sync.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/edits.py (`_sync_districts` and the room edits' bookkeeping only), tests/test_edits.py or its own test file

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
