# Tasks — S-229 Texture reach (roadmap step 229)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-229-texture-reach/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [ ] 1. Everywhere
  - Card: [cards/01-everywhere.md](cards/01-everywhere.md)
  - Type: agent · Size: M · Depends: —
  - Owns: web/src/ (Describe mode's textures and the readout row only), web/index.html (the Describe box only), main.py (a `--textures` flag only), their tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
