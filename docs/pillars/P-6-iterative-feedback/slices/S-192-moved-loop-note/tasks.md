# Tasks — S-192 Moved loop note (roadmap step 192)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-192-moved-loop-note/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Say it
  - Card: [cards/01-note.md](cards/01-note.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/edits.py (the replay's note and warnings only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
