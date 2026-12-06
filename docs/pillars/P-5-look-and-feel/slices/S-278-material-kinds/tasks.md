# Tasks — S-278 Material kinds (roadmap step 278)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-278-material-kinds/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Kind every material
  - Card: [cards/01-kinds.md](cards/01-kinds.md)
  - Type: agent · Size: S · Depends: —
  - Owns: generators/textures/library.py (a kind per surface), generators/wilderness/build.py (`ground_blend`'s guard only), their tests

- [ ] 2. Design caused transitions
  - Card: [cards/02-design.md](cards/02-design.md)
  - Type: agent · Size: M · Depends: —
  - Owns: docs/pillars/P-5-look-and-feel/slices/S-278-material-kinds/design.md

- [ ] 3. Close
  - Card: [cards/03-close.md](cards/03-close.md)
  - Type: agent · Size: S · Depends: 1, 2
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
