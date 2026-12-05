# Tasks — S-251 Glowing lava (roadmap step 251)

Index only; cards in `cards/`. Rules: [`AGENTS.md`](../../../../../AGENTS.md), "Slices and cards". Trailer
`Task: S-251-glowing-lava/<n>`. A `Type: human` task is a validation: it waits on the user and blocks only what lists it in
`Depends`.

## Tasks

- [x] 1. Emissive lava
  - Card: [cards/01-emissive.md](cards/01-emissive.md)
  - Type: agent · Size: S · Depends: —
  - Owns: core/eqg.py (`write_glb`'s material only), its tests

- [ ] 2. Close
  - Card: [cards/02-close.md](cards/02-close.md)
  - Type: agent · Size: S · Depends: 1
  - Owns: ROADMAP.md, OPEN.md, docs/pillars/ (the pillars this slice touches), this slice
  - Where: MAIN checkout
