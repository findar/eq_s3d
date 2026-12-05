# Tasks — S-230 Grid contains (roadmap step 230)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-230-grid-contains/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Scanline
  - Card: [cards/01-scan.md](cards/01-scan.md)
  - Type: agent · Size: M · Depends: —
  - Owns: generators/outline.py (a grid form of contains only), analyzer/traverse.py (`check_features`' grid read only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
