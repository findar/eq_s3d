# Tasks — S-212 Room faces (roadmap step 212)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-212-room-faces/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Faces once
  - Card: [cards/01-faces.md](cards/01-faces.md)
  - Type: agent · Size: S · Depends: —
  - Owns: analyzer/traverse.py (`_faces_in_room` and its callers in `outline_checks` only), its tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
