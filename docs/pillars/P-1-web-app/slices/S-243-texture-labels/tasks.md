# Tasks — S-243 Texture labels (roadmap step 243)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-243-texture-labels/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Labels
  - Card: [cards/01-labels.md](cards/01-labels.md)
  - Type: agent · Size: S · Depends: —
  - Owns: web/index.html (the Textures boxes and their comment only), main.py (`--textures` help only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
