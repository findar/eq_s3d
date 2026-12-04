# Tasks — S-186 Outline speed 3 (roadmap step 186)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-186-outline-speed-3/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Outline checks
  - Card: [cards/01-outline.md](cards/01-outline.md)
  - Type: agent · Size: M · Depends: —
  - Owns: analyzer/traverse.py (`_local_reach`, `_open_seam` and what only they call), generators/outline.py (`Outline.contains` only), their tests

- [x] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
